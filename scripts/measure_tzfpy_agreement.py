#!/usr/bin/env python3

"""How far from a timezone border this package and ``tzfpy`` stop agreeing.

What this answers
-----------------

``docs/alternatives.rst`` states that ``tzfpy`` ships simplified polygons and
trades accuracy near borders for size and speed. Nothing in this repository
said what that trade *costs*, which is the question `issue #542
<https://github.com/jannikmi/timezonefinder/issues/542>`__ has to answer before
the polygon encoding can be chosen: this package spends ~1.1 cm of coordinate
resolution and there is no evidence anywhere about what that resolution buys.

Ask it the obvious way - run both packages over a uniform sample of the globe
and count - and the answer is zero disagreements, which is true and useless. A
uniformly drawn coordinate is hundreds of kilometres from the nearest timezone
border, so such a sample measures how much of the world is nowhere near a
border. The committed point fixtures have the same problem in a milder form:
even ``ambiguous_shortcut_points``, the closest thing to a near-border sample
this repository has, only guarantees that a point's H3 cell holds more than one
candidate zone - and a resolution 4 cell is tens of kilometres across.

So the measurement is taken at a *stated distance from a border*, sweeping the
distance, over points drawn without bias in where on the globe they land. How
those points are produced - and the two ways an obvious implementation of it
goes wrong - is :mod:`scripts.border_sampling`.

Reading the curve
-----------------

The primary number is paired by border location: draw one site uniformly by
border length, verify probes exactly this far away on both sides, and ask
whether either probe gets a different zone from the two packages. Its ceiling
is therefore 100 %: every sampled border location can be affected even when a
boundary displacement changes answers on only one of its two sides. The
individual-point rate is retained in the machine-readable run and report as a
secondary probability over the full two-sided offset locus.

``tzfpy``'s maintainer gives that boundary's maximum *displacement* as roughly
111 m. The sweep therefore continues to 1 km rather than assuming the bound;
the committed run finds no attributable disagreement beyond 100 m and reports
the empty groups as statistical upper bounds rather than as proof of zero.

The secondary report keeps the overlapping-zone rate separate. It is about
zone naming rather than geometry and is a useful check that the sweep works.

Two things make the numbers attributable, and without either they would not be
-----------------------------------------------------------------------------

**The boundary release has to match.** Both packages compile
timezone-boundary-builder output, and a disagreement between two *releases*
says nothing about geometry - a border genuinely moved. So this refuses to
report unless ``tzfpy.data_version()`` equals the release this repository
packages. When they match, this package answers from the source polygons and
``tzfpy`` from a simplification of the same polygons, which is what makes a
disagreement attributable to the simplification.

**Overlapping zones have to be separated out.** The dataset ships genuinely
overlapping polygons - ``Asia/Urumqi`` inside ``Asia/Shanghai`` is the large
one - and each package picks one answer from the overlap by its own rule.
Comparing ``timezone_at`` against ``tzfpy.get_tz`` counts every such point as a
disagreement, and on a uniform sample they are *all* of them, while saying
nothing about geometry. Asking instead whether our answer appears in
``tzfpy.get_tzs`` - the full set of zones it holds over that point - is the
rate that describes the geometry, and it is the one to quote.

Usage::

    make tzfpy-agreement
    uv run --group compare --group benchmark python -m scripts.measure_tzfpy_agreement --help
"""

import argparse
import io
import json
import sys
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path
from typing import NamedTuple

import numpy as np

from scripts.benchmark_utils import TZFPY_DISTRIBUTION, tzfpy_version
from scripts.border_sampling import BorderGeometry, Candidate, CandidatePair
from scripts.configs import DOC_ROOT, PROJECT_ROOT, read_data_version
from scripts.utils import write_json
from tests.auxiliaries import (
    AMBIGUOUS_SHORTCUT_POINTS_FIXTURE,
    ON_LAND_POINTS_FIXTURE,
    RANDOM_POINTS_FIXTURE,
    UNIQUE_SHORTCUT_POINTS_FIXTURE,
    load_benchmark_points,
)
from timezonefinder import TimezoneFinder
from timezonefinder.utils import is_ocean_timezone

# The distances swept, in metres: one decade apart, starting at this package's
# own coordinate resolution. ~1.1 cm is the quantization step of the stored
# int32 coordinates, so a point nearer than that to a border is not something
# this package can represent.
#
# The far end tests the stated limit rather than assuming it. `tzfpy`'s
# maintainer gives a maximum *displacement* of ~111 m; the sweep found no
# attributable disagreement beyond 100 m, so the empty groups are reported as
# upper bounds rather than as proof that the true rate is zero.
DEFAULT_DISTANCES_M: tuple[float, ...] = (
    0.01,
    0.05,
    0.1,
    0.5,
    1.0,
    5.0,
    10.0,
    50.0,
    100.0,
    500.0,
    1_000.0,
)

# Accepted points per distance. Large enough to resolve the 100 m rate, not for
# precision at the near end: a run of 2,000 found nothing there and made the
# knee appear one decade earlier than it is. A full sweep costs around half an
# hour, which is why the run is saved and the chart can be redrawn from it
# without measuring again.
DEFAULT_POINTS = 20_000

# Border locations for the primary paired metric. Each accepted location costs
# two verified probes, one on either side. Kept equal to the point count so the
# paired rate has the same rule-of-three upper bound when no difference appears.
DEFAULT_PAIRS = 20_000

# Fixed so that two runs are comparable; there is nothing to tune here, and a
# wandering sample would be mistaken for a `tzfpy` release.
DEFAULT_SEED = 20260824

# The committed point fixtures, in the order the secondary report prints them.
POINT_CLASSES: tuple[str, ...] = (
    RANDOM_POINTS_FIXTURE,
    ON_LAND_POINTS_FIXTURE,
    UNIQUE_SHORTCUT_POINTS_FIXTURE,
    AMBIGUOUS_SHORTCUT_POINTS_FIXTURE,
)

# How a single point's two answers relate. `OVERLAP_POLICY` is the case the
# module docstring exists for: both packages hold our zone over the point and
# merely disagree about which of the overlapping zones to name.
AGREE = "agree"
OVERLAP_POLICY = "overlap_policy"
SUBSTANTIVE = "substantive"
NOT_ATTRIBUTED = "not_attributed"


# How many substantive disagreements to keep per group. A bare count is
# unattributable - three points out of twenty thousand could be a coastline, a
# pole, or a bug in this script - so the report names them.
#
# High enough that the sparse groups are captured *exhaustively*: past the
# simplification tolerance there are only tens of disagreements in twenty
# thousand points, and those are the ones a reader has any hope of checking by
# hand. `docs/border_accuracy_vs_tzfpy.rst` publishes that list, so it has to
# be the whole list rather than a sample of it.
MAX_EXAMPLES = 60

# Below this the report prints every example it kept rather than a sample. Above
# it the list is far from complete and printing sixty coordinates would bury the
# rates they are meant to attribute.
EXHAUSTIVE_EXAMPLE_LIMIT = 20

# Where the rendered chart goes. Declared here because this module writes it;
# docs/border_accuracy_vs_tzfpy.rst is the only reader, and the Makefile passes
# `--chart` with no argument rather than retyping the path.
CHART_PATH = DOC_ROOT / "tzfpy_agreement_by_distance.svg"

# The same run drawn for the JOSS paper, which `paper/paper.md` embeds. The
# Makefile passes `--paper-chart` with no argument, as for `--chart`.
PAPER_CHART_PATH = PROJECT_ROOT / "paper" / "tzfpy_agreement_by_distance.pdf"

# The run itself, committed next to the chart it draws.
#
# Committed rather than left in `tmp/` for two reasons. The chart and the prose
# quote figures that are otherwise unverifiable without a forty-minute re-run,
# and every disagreement the sweep found is recorded here by coordinate - a
# reader who wants to check one, or a later pass wanting a regression set for a
# lookup defect, needs the numbers in a form a program can read rather than a
# table in a document. It is also what makes the chart reproducible from a
# tracked input: `--from-json` redraws it in seconds.
MEASUREMENT_PATH = DOC_ROOT / "tzfpy_agreement.json"


class AgreementCounts(NamedTuple):
    """One group of points, counted four ways, with the cases named."""

    total: int
    overlap_policy: int
    substantive: int
    # Disagreements the comparison cannot attribute to the other package.
    #
    # `timezone_at` answers by elimination from the shortcut index's candidate
    # list, so it can return a zone without testing that the zone contains the
    # point. `certain_timezone_at` does test, but `None` establishes only that no
    # candidate contains the *quantized* point. At an exact stored boundary an
    # exhaustive scan can find no containing polygon either; calling that an
    # index omission was the attribution bug this field must not repeat.
    #
    # Counted apart because a comparison may charge only answers this package
    # can stand behind to the other implementation.
    not_attributed: int = 0
    examples: tuple[tuple[float, float, str | None, tuple[str, ...]], ...] = ()
    # Published too, so a reader can distinguish boundary ambiguity from an
    # actual missing candidate by checking the packaged polygons exhaustively.
    not_attributed_examples: tuple[
        tuple[float, float, str | None, tuple[str, ...]], ...
    ] = ()

    @property
    def first_answer_disagreements(self) -> int:
        """What comparing ``timezone_at`` against ``get_tz`` alone would report."""
        return self.overlap_policy + self.substantive

    def rate(self, count: int) -> float:
        return 100.0 * count / self.total if self.total else 0.0

    @property
    def substantive_rate(self) -> float:
        return self.rate(self.substantive)

    @property
    def upper_bound_rate(self) -> float:
        """What "none observed" is worth as a number, by the rule of three.

        Seeing nothing in ``n`` tries does not mean the rate is zero, it means
        it is below roughly ``3 / n`` with 95 % confidence. Reporting the zero
        instead is what would let a reader conclude that beyond some distance
        the two packages simply agree - and they do not.
        """
        return 300.0 / self.total if self.total else 0.0


class PairedAgreementCounts(NamedTuple):
    """Outcomes for verified probes on both sides of sampled border sites."""

    total: int
    affected_one_side: int
    affected_both_sides: int
    overlap_policy: int
    not_attributed: int

    @property
    def affected(self) -> int:
        return self.affected_one_side + self.affected_both_sides

    def rate(self, count: int) -> float:
        return 100.0 * count / self.total if self.total else 0.0

    @property
    def affected_rate(self) -> float:
        return self.rate(self.affected)

    @property
    def upper_bound_rate(self) -> float:
        return 300.0 / self.total if self.total else 0.0


class DistanceResult(NamedTuple):
    """One column of the sweep."""

    distance_m: float
    drawn: int
    all_borders: AgreementCounts
    land_borders: AgreementCounts
    paired_drawn: int
    paired_all_borders: PairedAgreementCounts
    paired_land_borders: PairedAgreementCounts

    @property
    def acceptance_rate(self) -> float:
        return 100.0 * self.all_borders.total / self.drawn if self.drawn else 0.0

    @property
    def paired_acceptance_rate(self) -> float:
        return (
            100.0 * self.paired_all_borders.total / self.paired_drawn
            if self.paired_drawn
            else 0.0
        )


def classify(
    ours: str | None, theirs_first: str | None, theirs_all: Sequence[str]
) -> str:
    """Relate one point's two answers.

    Split out from the measurement loops because it is the whole of the
    interpretation, and it needs no ``tzfpy`` to test: everything else here is
    counting.
    """
    if ours == theirs_first:
        return AGREE
    if ours is not None and ours in theirs_all:
        # they hold our zone over this point too, and picked a different one of
        # the zones overlapping there
        return OVERLAP_POLICY
    return SUBSTANTIVE


def trim_examples(counts: AgreementCounts) -> AgreementCounts:
    """Keep every named case where the list is complete, three otherwise.

    A group with thousands of disagreements yields an arbitrary sixty of them,
    which is neither evidence nor a sample anyone can use - and it is what would
    dominate the committed run, churning wildly between sweeps for no gain. A
    group small enough to have been captured whole is the opposite: that list is
    the finding, and it is what a later pass needs to check a fix against.
    """

    def keep(
        cases: tuple[tuple[float, float, str | None, tuple[str, ...]], ...],
        total: int,
    ) -> tuple[tuple[float, float, str | None, tuple[str, ...]], ...]:
        return cases if len(cases) == total else cases[:3]

    return counts._replace(
        examples=keep(counts.examples, counts.substantive),
        not_attributed_examples=keep(
            counts.not_attributed_examples, counts.not_attributed
        ),
    )


def count_agreement(
    points: Iterable[tuple[float, float]],
    ours: Callable[[float, float], str | None],
    theirs_first: Callable[[float, float], str | None],
    theirs_all: Callable[[float, float], Sequence[str]],
    ours_is_attributable: Callable[[float, float], bool] | None = None,
) -> AgreementCounts:
    """Count a group of points, splitting off what this package cannot claim.

    ``ours_is_attributable`` is consulted only where the two packages already
    disagree, so it costs a second lookup on a minority of points and none at
    all on the ones that agree.
    """
    total = overlap = substantive = not_attributed = 0
    examples: list[tuple[float, float, str | None, tuple[str, ...]]] = []
    unclaimed: list[tuple[float, float, str | None, tuple[str, ...]]] = []
    for lng, lat in points:
        total += 1
        our_answer = ours(lng, lat)
        their_zones = tuple(theirs_all(lng, lat))
        verdict = classify(our_answer, theirs_first(lng, lat), their_zones)
        if verdict == OVERLAP_POLICY:
            overlap += 1
        elif verdict == SUBSTANTIVE:
            if ours_is_attributable is not None and not ours_is_attributable(lng, lat):
                not_attributed += 1
                if len(unclaimed) < MAX_EXAMPLES:
                    unclaimed.append((lng, lat, our_answer, their_zones))
                continue
            substantive += 1
            if len(examples) < MAX_EXAMPLES:
                examples.append((lng, lat, our_answer, their_zones))
    return trim_examples(
        AgreementCounts(
            total=total,
            overlap_policy=overlap,
            substantive=substantive,
            not_attributed=not_attributed,
            examples=tuple(examples),
            not_attributed_examples=tuple(unclaimed),
        )
    )


def count_paired_agreement(
    pairs: Iterable[CandidatePair],
    ours: Callable[[float, float], str | None],
    theirs_first: Callable[[float, float], str | None],
    theirs_all: Callable[[float, float], Sequence[str]],
    ours_is_attributable: Callable[[float, float], bool],
) -> PairedAgreementCounts:
    """Count border locations affected on neither, one, or both sides."""

    def verdict(candidate: Candidate) -> str:
        their_zones = tuple(theirs_all(candidate.lng, candidate.lat))
        relation = classify(
            ours(candidate.lng, candidate.lat),
            theirs_first(candidate.lng, candidate.lat),
            their_zones,
        )
        if relation == SUBSTANTIVE and not ours_is_attributable(
            candidate.lng, candidate.lat
        ):
            return NOT_ATTRIBUTED
        return relation

    total = one_side = both_sides = overlap = not_attributed = 0
    for pair in pairs:
        total += 1
        relations = (verdict(pair.positive), verdict(pair.negative))
        attributable_sides = relations.count(SUBSTANTIVE)
        if attributable_sides == 2:
            both_sides += 1
        elif attributable_sides == 1:
            one_side += 1
        elif NOT_ATTRIBUTED in relations:
            not_attributed += 1
        elif OVERLAP_POLICY in relations:
            overlap += 1

    return PairedAgreementCounts(
        total=total,
        affected_one_side=one_side,
        affected_both_sides=both_sides,
        overlap_policy=overlap,
        not_attributed=not_attributed,
    )


def borders_a_land_zone(
    candidate: Candidate | CandidatePair, ocean_ring: np.ndarray
) -> bool:
    """Whether the border this point sits by belongs to a real timezone.

    The ocean zones are lunes of longitude and the border between two of them
    is a meridian - a definition, which no simplification can move and which
    both packages therefore reproduce exactly. They are a large share of the
    packaged boundary length, so a curve over every border is diluted by them.
    Reported both ways rather than filtered, since "any border" is the honest
    global answer and "a border of a land zone" is the one users are near.

    A coastline qualifies: it is stored in the land polygon as well as in the
    ocean polygon around it, so one of the rings at the point is a land one.
    """
    return any(not ocean_ring[ring_id] for ring_id in candidate.rings_at_distance)


class Measurement(NamedTuple):
    """One run: which data both sides answered from, and the counts."""

    data_version: str
    tzfpy_version: str | None
    by_distance: tuple[DistanceResult, ...]
    by_point_class: dict[str, AgreementCounts]

    def as_json(self) -> dict:
        return {
            "data_version": self.data_version,
            "tzfpy_version": self.tzfpy_version,
            "by_distance_m": [
                {
                    "distance_m": result.distance_m,
                    "drawn": result.drawn,
                    "all_borders": result.all_borders._asdict(),
                    "land_borders": result.land_borders._asdict(),
                    "paired_border_locations": {
                        "drawn": result.paired_drawn,
                        "all_borders": result.paired_all_borders._asdict(),
                        "land_borders": result.paired_land_borders._asdict(),
                    },
                }
                for result in self.by_distance
            ],
            "by_point_class": {
                name: counts._asdict() for name, counts in self.by_point_class.items()
            },
        }

    @classmethod
    def from_json(cls, payload: dict) -> "Measurement":
        """Rebuild a run from what :meth:`as_json` wrote.

        Measuring and rendering are decoupled here for the same reason they are
        for the benchmark reports (``CONTRIBUTING.md``): a full sweep takes
        around twenty minutes, and changing how the chart *looks* should not
        cost that - nor should it arrive buried in a fresh set of numbers.
        """
        return cls(
            data_version=payload["data_version"],
            tzfpy_version=payload["tzfpy_version"],
            by_distance=tuple(
                DistanceResult(
                    distance_m=result["distance_m"],
                    drawn=result["drawn"],
                    all_borders=_counts_from_json(result["all_borders"]),
                    land_borders=_counts_from_json(result["land_borders"]),
                    paired_drawn=result["paired_border_locations"]["drawn"],
                    paired_all_borders=_paired_counts_from_json(
                        result["paired_border_locations"]["all_borders"]
                    ),
                    paired_land_borders=_paired_counts_from_json(
                        result["paired_border_locations"]["land_borders"]
                    ),
                )
                for result in payload["by_distance_m"]
            ),
            by_point_class={
                name: _counts_from_json(counts)
                for name, counts in payload["by_point_class"].items()
            },
        )


def _cases(
    payload: list,
) -> tuple[tuple[float, float, str | None, tuple[str, ...]], ...]:
    return tuple((lng, lat, ours, tuple(theirs)) for lng, lat, ours, theirs in payload)


def _counts_from_json(payload: dict) -> AgreementCounts:
    return AgreementCounts(
        total=payload["total"],
        overlap_policy=payload["overlap_policy"],
        substantive=payload["substantive"],
        not_attributed=payload["not_attributed"],
        examples=_cases(payload["examples"]),
        not_attributed_examples=_cases(payload["not_attributed_examples"]),
    )


def _paired_counts_from_json(payload: dict) -> PairedAgreementCounts:
    return PairedAgreementCounts(
        total=payload["total"],
        affected_one_side=payload["affected_one_side"],
        affected_both_sides=payload["affected_both_sides"],
        overlap_policy=payload["overlap_policy"],
        not_attributed=payload["not_attributed"],
    )


def _require_matching_dataset(tzfpy) -> str:
    """The guard the whole measurement rests on - see the module docstring."""
    ours = read_data_version()
    theirs = tzfpy.data_version()
    if ours != theirs:
        raise SystemExit(
            f"{TZFPY_DISTRIBUTION} {tzfpy_version()} packages boundary release "
            f"{theirs!r}, this repository packages {ours!r}. A disagreement "
            "between two releases is a border that moved, not geometry that was "
            "simplified, so there is no measurement to take until the two match."
        )
    return ours


def measure(
    distances_m: Sequence[float] = DEFAULT_DISTANCES_M,
    points: int = DEFAULT_POINTS,
    pairs: int = DEFAULT_PAIRS,
    seed: int = DEFAULT_SEED,
    include_point_classes: bool = True,
) -> Measurement:
    import tzfpy

    from tests.auxiliaries import boundaries

    data_version = _require_matching_dataset(tzfpy)
    point_rng = np.random.default_rng(seed)
    pair_rng = np.random.default_rng(seed + 1)
    geometry = BorderGeometry(boundaries)

    with TimezoneFinder(in_memory=True) as finder:
        ocean_ring = np.array(
            [
                is_ocean_timezone(finder.zone_name_from_boundary_id(ring_id))
                for ring_id in range(geometry.ring_count)
            ]
        )

        def ours(lng: float, lat: float) -> str | None:
            return finder.timezone_at(lng=lng, lat=lat)

        def ours_is_attributable(lng: float, lat: float) -> bool:
            return finder.certain_timezone_at(lng=lng, lat=lat) is not None

        by_distance = []
        for index, distance in enumerate(distances_m, start=1):
            # a full sweep is half an hour of silence otherwise, and the far
            # distances are the slow ones - a reader with no progress cannot
            # tell a long run from a wedged one
            print(
                f"[{index}/{len(distances_m)}] sampling {points:,} points "
                f"and {pairs:,} paired border locations "
                f"{format_distance(distance)} from a border...",
                file=sys.stderr,
                flush=True,
            )
            accepted, drawn = geometry.sample(point_rng, distance, points)
            land = [c for c in accepted if borders_a_land_zone(c, ocean_ring)]
            accepted_pairs, paired_drawn = geometry.sample_pairs(
                pair_rng, distance, pairs
            )
            land_pairs = [
                pair for pair in accepted_pairs if borders_a_land_zone(pair, ocean_ring)
            ]
            by_distance.append(
                DistanceResult(
                    distance_m=distance,
                    drawn=drawn,
                    all_borders=count_agreement(
                        [(c.lng, c.lat) for c in accepted],
                        ours,
                        tzfpy.get_tz,
                        tzfpy.get_tzs,
                        ours_is_attributable,
                    ),
                    land_borders=count_agreement(
                        [(c.lng, c.lat) for c in land],
                        ours,
                        tzfpy.get_tz,
                        tzfpy.get_tzs,
                        ours_is_attributable,
                    ),
                    paired_drawn=paired_drawn,
                    paired_all_borders=count_paired_agreement(
                        accepted_pairs,
                        ours,
                        tzfpy.get_tz,
                        tzfpy.get_tzs,
                        ours_is_attributable,
                    ),
                    paired_land_borders=count_paired_agreement(
                        land_pairs,
                        ours,
                        tzfpy.get_tz,
                        tzfpy.get_tzs,
                        ours_is_attributable,
                    ),
                )
            )

        by_point_class = (
            {
                name: count_agreement(
                    load_benchmark_points(name),
                    ours,
                    tzfpy.get_tz,
                    tzfpy.get_tzs,
                    ours_is_attributable,
                )
                for name in POINT_CLASSES
            }
            if include_point_classes
            else {}
        )

    return Measurement(
        data_version=data_version,
        tzfpy_version=tzfpy_version(),
        by_distance=tuple(by_distance),
        by_point_class=by_point_class,
    )


def _example_lines(label: str, counts: AgreementCounts) -> list[str]:
    """Named disagreements, exhaustively where the group is small enough.

    A group whose every case is listed says so, because that is the difference
    between "here are some" and "here are all of them, go and check".
    """
    complete = len(counts.examples) == counts.substantive
    shown = (
        counts.examples
        if complete and counts.substantive <= EXHAUSTIVE_EXAMPLE_LIMIT
        else counts.examples[:3]
    )
    lines = [
        f"  {label}: ({lng:.5f}, {lat:.5f}) -> {ours!r}, "
        f"{TZFPY_DISTRIBUTION} holds {list(theirs)}"
        for lng, lat, ours, theirs in shown
    ]
    if lines and len(shown) < counts.substantive:
        lines.append(f"  {label}: ... and {counts.substantive - len(shown)} more")
    elif lines:
        lines[-1] += "   [complete]"
    return lines


def format_distance(distance_m: float) -> str:
    """A distance as a reader would say it, not as a float.

    The sweep starts at this package's own ~1.1 cm coordinate resolution, and
    "0.01 m" on an axis is a number rather than a length.
    """
    if distance_m >= 1000.0:
        return f"{distance_m / 1000:g} km"
    if distance_m >= 1.0:
        return f"{distance_m:g} m"
    return f"{round(distance_m * 100, 6):g} cm"


def format_report(measurement: Measurement) -> str:
    lines = [
        f"boundary release {measurement.data_version} on both sides "
        f"({TZFPY_DISTRIBUTION} {measurement.tzfpy_version})",
        "",
        "border locations affected, using verified probes on both sides",
        "(a location is affected when either side has an attributable disagreement)",
        "",
        f"{'distance':>10}{'pairs':>8}{'accepted':>10}"
        f"{'any border':>16}{'land zone border':>20}{'one side':>16}"
        f"{'both sides':>16}{'not attributed':>16}",
    ]
    for result in measurement.by_distance:
        every_pair = result.paired_all_borders
        land_pair = result.paired_land_borders
        lines.append(
            f"{format_distance(result.distance_m):>10}{every_pair.total:>8}"
            f"{result.paired_acceptance_rate:>9.0f}%"
            f"{every_pair.affected:>8} {every_pair.affected_rate:>5.2f}%"
            f"{land_pair.affected:>12} {land_pair.affected_rate:>5.2f}%"
            f"{every_pair.affected_one_side:>9} "
            f"{every_pair.rate(every_pair.affected_one_side):>5.2f}%"
            f"{every_pair.affected_both_sides:>9} "
            f"{every_pair.rate(every_pair.affected_both_sides):>5.2f}%"
            f"{every_pair.not_attributed:>9} "
            f"{every_pair.rate(every_pair.not_attributed):>5.2f}%"
        )

    lines += [
        "",
        "individual point disagreements over the full two-sided offset locus",
        "(secondary: this is a query probability, whose usual displacement ceiling is 50%)",
        "",
        f"{'distance':>10}{'points':>8}{'accepted':>10}"
        f"{'any border':>16}{'land zone border':>20}{'overlap-policy':>17}"
        f"{'not attributed':>16}",
    ]
    for result in measurement.by_distance:
        every = result.all_borders
        land = result.land_borders
        lines.append(
            f"{format_distance(result.distance_m):>10}{every.total:>8}"
            f"{result.acceptance_rate:>9.0f}%"
            f"{every.substantive:>8} {every.rate(every.substantive):>5.2f}%"
            f"{land.substantive:>12} {land.rate(land.substantive):>5.2f}%"
            f"{every.overlap_policy:>10} {every.rate(every.overlap_policy):>5.2f}%"
            f"{every.not_attributed:>9} "
            f"{every.rate(every.not_attributed):>5.2f}%"
        )
    for result in measurement.by_distance:
        lines += _example_lines(format_distance(result.distance_m), result.all_borders)
    unclaimed = [
        line
        for result in measurement.by_distance
        for line in _example_lines(
            f"{format_distance(result.distance_m)} (ours)",
            result.all_borders._replace(
                substantive=result.all_borders.not_attributed,
                examples=result.all_borders.not_attributed_examples,
            ),
        )
    ]
    if unclaimed:
        lines += [
            "",
            "disagreements not attributable to the other package, excluded above:",
            *unclaimed,
        ]

    if measurement.by_point_class:
        lines += [
            "",
            "for contrast, the committed query fixtures - workload-shaped rather than",
            "border-shaped, so they say what a query stream sees and nothing about the",
            "geometry",
            "",
            f"{'point class':<26}{'n':>7}{'substantive':>18}{'overlap-policy':>18}",
        ]
        for name, counts in measurement.by_point_class.items():
            lines.append(
                f"{name:<26}{counts.total:>7}"
                f"{counts.substantive:>11} {counts.rate(counts.substantive):>5.3f}%"
                f"{counts.overlap_policy:>11} {counts.rate(counts.overlap_policy):>5.3f}%"
            )
    return "\n".join(lines)


# --- the chart docs/border_accuracy_vs_tzfpy.rst embeds ---------------------

#: Salt for the element ids matplotlib derives by hashing. Without a fixed salt,
#: otherwise-identical renders differ because the SVG backend uses random ids.
SVG_HASH_SALT = "timezonefinder-tzfpy-agreement"

#: Preserve the hand-written chart's 16:9-ish aspect ratio while expressing it in
#: matplotlib's native inches. SVG output is resolution-independent.
FIGURE_SIZE = (11.0, 6.1875)

# The y axis is logarithmic because the paired impact falls from nearly every
# border location close to the boundary to a rule-of-three upper bound at the
# far end. On a linear axis the latter is indistinguishable from zero.
#
# Its ends are the nearest 1-or-5 step outside the data rather than a fixed
# decade, so the top of the axis is a value the measurement reaches. A 100 %
# ceiling above a 47 % maximum spends a third of the plot on empty space and
# invites the reader to scale the curve against a number nothing produced.
CHART_AXIS_STEPS = (1.0, 5.0)
CHART_Y_MIN_FLOOR_PERCENT = 0.001
CHART_INK = "#28323a"
CHART_MUTED = "#6b7a85"
CHART_GRID = "#dde3e8"
CHART_SERIES_ALL = "#1f6feb"
CHART_SERIES_LAND = "#c2570f"
CHART_TITLE = "Border locations affected by tzfpy simplification"


class ChartSeries(NamedTuple):
    label: str
    colour: str
    linestyle: str
    counts: Callable[[DistanceResult], PairedAgreementCounts]


CHART_SERIES = (
    ChartSeries(
        "any timezone border",
        CHART_SERIES_ALL,
        "-",
        lambda r: r.paired_all_borders,
    ),
    ChartSeries(
        "border of a land zone",
        CHART_SERIES_LAND,
        "--",
        lambda r: r.paired_land_borders,
    ),
)


class ChartPoint(NamedTuple):
    """One plotted value, and whether anything was actually observed."""

    percent: float
    is_upper_bound: bool

    @property
    def label(self) -> str:
        # Match the displayed precision to what a 20,000-site sample supports:
        # tenths for ordinary rates, hundredths below 1 %, thousandths below
        # 0.1 %. This retains meaningful trailing zeroes without suggesting
        # precision the sample does not have.
        decimals = 1 if self.percent >= 1.0 else 2 if self.percent >= 0.1 else 3
        prefix = "<" if self.is_upper_bound else ""
        return f"{prefix}{self.percent:.{decimals}f}%"


def chart_point(counts: PairedAgreementCounts) -> ChartPoint:
    """What to plot for one group - never a zero, which a log axis cannot show.

    A group with no disagreement in it is plotted at its 95 % upper bound and
    drawn hollow. That is the honest reading and it is also the one this chart
    exists to give: zero observations bound a rate; they do not prove one.
    """
    if counts.affected:
        return ChartPoint(counts.affected_rate, is_upper_bound=False)
    return ChartPoint(counts.upper_bound_rate, is_upper_bound=True)


def is_decade(distance_m: float) -> bool:
    """Whether a swept distance is a power of ten - 1 cm, 1 m, 100 m.

    ``bool`` rather than whatever numpy hands back: this is a plain predicate
    and a ``np.bool_`` leaking out of it fails an ``is True`` on the far side.
    """
    exponent = np.log10(distance_m)
    return bool(abs(exponent - round(float(exponent))) < 1e-9)


def axis_bound(value: float, upwards: bool) -> float:
    """The nearest 1-or-5 step at or beyond ``value``.

    ``axis_bound(47, upwards=True)`` is 50 and ``axis_bound(0.0265, False)`` is
    0.01, so both ends of the axis are round numbers the reader can hold onto
    without being further from the data than one step.
    """
    exponent = int(np.floor(np.log10(value)))
    candidates = [
        step * 10.0**power
        for power in (exponent - 1, exponent, exponent + 1)
        for step in CHART_AXIS_STEPS
    ]
    if upwards:
        return min(c for c in candidates if c >= value * (1 - 1e-12))
    return max(c for c in candidates if c <= value * (1 + 1e-12))


def axis_ticks(floor_percent: float, top_percent: float) -> list[float]:
    """Every 1-or-5 step from the floor to the top, inclusive."""
    ticks = [floor_percent]
    while ticks[-1] < top_percent * (1 - 1e-12):
        ticks.append(axis_bound(ticks[-1] * 1.0000001, upwards=True))
    return ticks


def _percent_axis_label(percent: float) -> str:
    return f"{percent:.3g}%"


class ChartLayout(NamedTuple):
    """Where one rendering of the chart puts its parts, in figure fractions."""

    figure_size: tuple[float, float]
    left: float
    right: float
    bottom: float
    top: float
    legend_top: float
    #: Whether the half-decade distances (5 cm, 50 m, ...) get a printed label.
    #: At paper width their labels run into the decade labels beside them.
    label_half_decades: bool
    #: The docs page shows the chart on its own, so it carries its title and run
    #: details; the paper states both in the caption beneath it.
    titled: bool


DOCS_LAYOUT = ChartLayout(
    figure_size=FIGURE_SIZE,
    left=0.11,
    right=0.965,
    bottom=0.14,
    top=0.70,
    legend_top=0.84,
    label_half_decades=True,
    titled=True,
)

#: The JOSS PDF sets a figure across a text block about 6.3 in wide. Drawn at
#: about that size, the 8.5 pt labels print at 8.5 pt rather than being scaled
#: down from the docs chart's 11 in to a size nobody can read on paper.
PAPER_LAYOUT = ChartLayout(
    figure_size=(7.0, 4.2),
    left=0.13,
    right=0.975,
    bottom=0.14,
    top=0.87,
    legend_top=0.995,
    label_half_decades=False,
    titled=False,
)

#: Room a value label printed below its marker needs: its 14 pt offset plus one
#: line of 8.5 pt text and a little air. A marker closer than this to the bottom
#: of the axis would push its label onto the distance labels beneath.
LABEL_ROOM_BELOW_PT = 24.0


def _labelled_below(series: ChartSeries) -> bool:
    # Orange labels sit above their markers and the blue ones below, so the two
    # curves, which run close together, never stack their labels on each other.
    return series.colour != CHART_SERIES_LAND


def _floor_with_room_for_labels(
    floor_percent: float,
    top_percent: float,
    labelled_below: Sequence[float],
    layout: ChartLayout,
) -> float:
    """Lower the axis floor until every label set below a marker fits above it.

    Matplotlib only places the text; it does not move a label off the tick
    labels it collides with, so the room is worked out here, from the axis
    height the layout gives. The floor never goes below
    ``CHART_Y_MIN_FLOOR_PERCENT``: where that is still too little, the label
    moves above its marker instead (see ``_draw_chart``).
    """
    axis_height_pt = layout.figure_size[1] * 72.0 * (layout.top - layout.bottom)
    while floor_percent > CHART_Y_MIN_FLOOR_PERCENT:
        points_per_decade = axis_height_pt / (
            np.log10(top_percent) - np.log10(floor_percent)
        )
        room = min(
            (np.log10(percent) - np.log10(floor_percent)) * points_per_decade
            for percent in labelled_below
        )
        if room >= LABEL_ROOM_BELOW_PT:
            break
        floor_percent = max(
            CHART_Y_MIN_FLOOR_PERCENT,
            axis_bound(floor_percent / 1.000001, upwards=False),
        )
    return floor_percent


def _draw_chart(
    measurement: Measurement, layout: ChartLayout, format: str, metadata: dict
) -> bytes:
    """Draw the sweep with ``layout`` and save it as ``format``.

    matplotlib's plotting stack lives in the ``benchmark`` dependency group rather
    than the ordinary test or measurement environments. Import it only when a chart
    is actually requested, so measuring and reporting the counts retain their small
    dependency surface.
    """
    import matplotlib

    # This must precede pyplot: CI has no display server, and backend auto-detection is
    # environment-dependent even though this function only ever writes files.
    matplotlib.use("Agg")

    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter

    if not measurement.by_distance:
        raise ValueError("cannot draw an agreement chart without distance results")

    distances = [result.distance_m for result in measurement.by_distance]
    plotted = {
        series.label: [
            chart_point(series.counts(result)) for result in measurement.by_distance
        ]
        for series in CHART_SERIES
    }
    values = [point.percent for points in plotted.values() for point in points]
    floor_percent = max(
        CHART_Y_MIN_FLOOR_PERCENT, axis_bound(min(values), upwards=False)
    )
    top_percent = axis_bound(max(values), upwards=True)
    if floor_percent == top_percent:
        floor_percent = max(
            CHART_Y_MIN_FLOOR_PERCENT,
            axis_bound(floor_percent / 1.000001, upwards=False),
        )
        top_percent = axis_bound(top_percent * 1.000001, upwards=True)
    floor_percent = _floor_with_room_for_labels(
        floor_percent,
        top_percent,
        [
            point.percent
            for series in CHART_SERIES
            if _labelled_below(series)
            for result, point in zip(
                measurement.by_distance, plotted[series.label], strict=True
            )
            if is_decade(result.distance_m)
        ]
        or [top_percent],
        layout,
    )
    axis_height_pt = layout.figure_size[1] * 72.0 * (layout.top - layout.bottom)
    points_per_decade = axis_height_pt / (
        np.log10(top_percent) - np.log10(floor_percent)
    )
    any_upper_bound = any(
        point.is_upper_bound for points in plotted.values() for point in points
    )

    rc = {
        "axes.edgecolor": CHART_MUTED,
        "axes.labelcolor": CHART_MUTED,
        # Matplotlib ships DejaVu Sans on every platform it supports. Asking for
        # Helvetica/Arial would use different font metrics on macOS and Linux, moving
        # legend and label geometry even though the emitted SVG keeps text as text.
        "font.family": "DejaVu Sans",
        # Embed the font as TrueType rather than matplotlib's default Type 3, so the
        # paper's PDF keeps searchable, selectable text.
        "pdf.fonttype": 42,
        "svg.fonttype": "none",
        "svg.hashsalt": SVG_HASH_SALT,
        "text.color": CHART_INK,
        "xtick.color": CHART_INK,
        "ytick.color": CHART_MUTED,
    }
    with matplotlib.rc_context():
        # seaborn and other renderers mutate matplotlib's process-wide defaults. Start
        # from matplotlib's own baseline so this chart is byte-identical regardless of
        # which report happened to render before it, then apply only its local theme.
        matplotlib.rcdefaults()
        matplotlib.rcParams.update(rc)
        figure, axis = plt.subplots(figsize=layout.figure_size)
        figure.subplots_adjust(
            left=layout.left,
            right=layout.right,
            bottom=layout.bottom,
            top=layout.top,
        )
        figure.patch.set_facecolor("white")
        axis.set_facecolor("white")
        axis.set_axisbelow(True)

        axis.set_xscale("log")
        axis.set_yscale("log")
        if len(distances) == 1:
            axis.set_xlim(distances[0] / 10.0, distances[0] * 10.0)
        else:
            # Keep endpoint markers and their inward-anchored labels clear of the
            # spines. One percent of the logarithmic span is independent of units and
            # stays visually small across this five-decade sweep.
            log_span = np.log10(max(distances)) - np.log10(min(distances))
            margin = 10.0 ** (0.01 * log_span)
            axis.set_xlim(min(distances) / margin, max(distances) * margin)
        axis.set_ylim(floor_percent, top_percent)
        axis.xaxis.set_major_locator(FixedLocator(distances))
        distance_labels = {
            distance: format_distance(distance)
            for distance in distances
            if layout.label_half_decades or is_decade(distance)
        }
        axis.xaxis.set_major_formatter(
            FuncFormatter(lambda value, _: distance_labels.get(value, ""))
        )
        axis.xaxis.set_minor_formatter(NullFormatter())
        y_ticks = axis_ticks(floor_percent, top_percent)
        axis.yaxis.set_major_locator(FixedLocator(y_ticks))
        axis.yaxis.set_major_formatter(
            FuncFormatter(lambda value, _: _percent_axis_label(value))
        )
        axis.yaxis.set_minor_formatter(NullFormatter())
        axis.grid(axis="y", color=CHART_GRID, linewidth=1.0)
        axis.spines[["top", "right"]].set_visible(False)
        axis.set_xlabel("distance from the nearest timezone border", labelpad=12)
        axis.set_ylabel("border locations affected", labelpad=10)

        legend_handles = []
        for series in CHART_SERIES:
            points = plotted[series.label]
            percentages = [point.percent for point in points]
            axis.plot(
                distances,
                percentages,
                color=series.colour,
                linestyle=series.linestyle,
                linewidth=2.4,
                zorder=2,
            )
            legend_handles.append(
                Line2D(
                    [],
                    [],
                    color=series.colour,
                    linestyle=series.linestyle,
                    linewidth=2.4,
                    label=series.label,
                )
            )

            for index, (result, point) in enumerate(
                zip(measurement.by_distance, points, strict=True)
            ):
                axis.plot(
                    result.distance_m,
                    point.percent,
                    linestyle="none",
                    marker="o",
                    markersize=6.5,
                    markerfacecolor="white" if point.is_upper_bound else series.colour,
                    markeredgecolor=series.colour,
                    markeredgewidth=1.8 if point.is_upper_bound else 0.0,
                    zorder=3,
                )
                # Label the decade positions: a logarithmic axis does not let the
                # intervening values be read accurately by eye, while labelling all
                # markers would obscure the curve. In particular, 500 m stays
                # unlabelled beside the final 1 km upper-bound annotation.
                if not is_decade(result.distance_m):
                    continue
                horizontal_alignment = (
                    "left"
                    if index == 0
                    else "right"
                    if index == len(points) - 1
                    else "center"
                )
                x_offset = (
                    14
                    if (
                        series.colour == CHART_SERIES_LAND
                        and result.distance_m == 100.0
                        and index != len(points) - 1
                    )
                    else 0
                )
                y_offset = -14 if _labelled_below(series) else 8
                room_below = (
                    np.log10(point.percent) - np.log10(floor_percent)
                ) * points_per_decade
                if y_offset < 0 and room_below < LABEL_ROOM_BELOW_PT:
                    # The floor could not drop far enough: put it above instead.
                    y_offset = 11
                axis.annotate(
                    point.label,
                    xy=(result.distance_m, point.percent),
                    xytext=(x_offset, y_offset),
                    textcoords="offset points",
                    color=series.colour,
                    fontsize=8.5,
                    ha=horizontal_alignment,
                    va="bottom" if y_offset > 0 else "top",
                )

        if any_upper_bound:
            # Only explain a hollow marker when one is present on the chart.
            legend_handles.append(
                Line2D(
                    [],
                    [],
                    linestyle="none",
                    marker="o",
                    markerfacecolor="white",
                    markeredgecolor=CHART_MUTED,
                    markeredgewidth=1.8,
                    markersize=6.5,
                    label="hollow: none found, so at most this",
                )
            )

        if layout.titled:
            figure.suptitle(
                CHART_TITLE,
                x=layout.left,
                y=0.965,
                ha="left",
                fontsize=13,
                fontweight="bold",
            )
            figure.text(
                layout.left,
                0.91,
                f"boundary release {measurement.data_version} on both sides, "
                f"{TZFPY_DISTRIBUTION} {measurement.tzfpy_version}, "
                f"{measurement.by_distance[0].paired_all_borders.total} paired "
                "locations per distance; both axes logarithmic",
                color=CHART_MUTED,
                fontsize=9,
                ha="left",
            )
        figure.legend(
            handles=legend_handles,
            loc="upper right",
            bbox_to_anchor=(layout.right, layout.legend_top),
            frameon=False,
            fontsize=8.5,
            ncol=len(legend_handles),
        )

        output = io.BytesIO()
        figure.savefig(output, format=format, metadata=metadata)
        plt.close(figure)

    return output.getvalue()


def render_chart(measurement: Measurement) -> str:
    """Render the sweep as deterministic, diffable SVG markup for the docs page."""
    # Suppress the current-time RDF field; with the fixed hash salt and real text
    # nodes, two renders of the same measurement are byte-identical.
    svg = _draw_chart(
        measurement,
        DOCS_LAYOUT,
        format="svg",
        metadata={"Date": None, "Title": CHART_TITLE},
    ).decode("utf-8")
    return "\n".join(line.rstrip() for line in svg.splitlines()) + "\n"


def render_paper_chart(measurement: Measurement) -> bytes:
    """Render the sweep as the PDF figure ``paper/paper.md`` embeds.

    PDF rather than the docs SVG: the JOSS build typesets the paper with LaTeX,
    which includes a PDF as vector graphics but cannot read SVG. Without a
    creation date the bytes depend only on the measurement and matplotlib.
    """
    return _draw_chart(
        measurement,
        PAPER_LAYOUT,
        format="pdf",
        metadata={"CreationDate": None, "Title": CHART_TITLE},
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--distances",
        type=float,
        nargs="+",
        default=list(DEFAULT_DISTANCES_M),
        metavar="METRES",
        help="distances from a border to sample at",
    )
    parser.add_argument(
        "--points",
        type=int,
        default=DEFAULT_POINTS,
        help="accepted points per distance",
    )
    parser.add_argument(
        "--pairs",
        type=int,
        default=DEFAULT_PAIRS,
        help="accepted two-sided border locations per distance",
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--no-point-classes",
        action="store_true",
        help="skip the committed query fixtures and report the sweep alone",
    )
    parser.add_argument(
        "--chart",
        nargs="?",
        const=str(CHART_PATH),
        metavar="PATH",
        help=f"write the sweep as an SVG line chart (default: {CHART_PATH})",
    )
    parser.add_argument(
        "--paper-chart",
        nargs="?",
        const=str(PAPER_CHART_PATH),
        metavar="PATH",
        help=f"write the sweep as the paper's PDF figure (default: {PAPER_CHART_PATH})",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit the counts as JSON instead of a table",
    )
    parser.add_argument(
        "--json-out",
        nargs="?",
        const=str(MEASUREMENT_PATH),
        metavar="PATH",
        help=f"save the run so --from-json can redraw it (default: {MEASUREMENT_PATH})",
    )
    parser.add_argument(
        "--from-json",
        nargs="?",
        const=str(MEASUREMENT_PATH),
        metavar="PATH",
        help=(
            "re-report and re-draw a saved run instead of measuring again "
            f"(default: {MEASUREMENT_PATH}); every other option except "
            "--chart, --paper-chart and --json is then ignored"
        ),
    )
    args = parser.parse_args(argv)

    measurement = (
        Measurement.from_json(json.loads(Path(args.from_json).read_text("utf-8")))
        if args.from_json
        else measure(
            distances_m=args.distances,
            points=args.points,
            pairs=args.pairs,
            seed=args.seed,
            include_point_classes=not args.no_point_classes,
        )
    )
    if args.json_out:
        destination = Path(args.json_out)
        destination.parent.mkdir(parents=True, exist_ok=True)
        # through the shared writer, which emits what `pretty-format-json`
        # would impose - a generated file has to come out already clean
        write_json(measurement.as_json(), destination)
    if args.chart:
        Path(args.chart).write_text(render_chart(measurement), encoding="utf-8")
        print(f"wrote {args.chart}", file=sys.stderr)
    if args.paper_chart:
        Path(args.paper_chart).write_bytes(render_paper_chart(measurement))
        print(f"wrote {args.paper_chart}", file=sys.stderr)
    print(
        json.dumps(measurement.as_json(), indent=2)
        if args.json
        else format_report(measurement)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
