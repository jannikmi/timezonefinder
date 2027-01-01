#!/usr/bin/env python3

"""Compare two benchmark measurements taken on the *same* machine.

Why this exists
---------------

The obvious way to judge a pull request is to compare its measurement against
the stored ``master`` baseline, which is what
``benchmark-action/github-action-benchmark`` does. On GitHub-hosted runners
that comparison is worthless: ``runs-on: ubuntu-latest`` pins the runner
*image*, not the hardware. Measured on this project's tracked core set,
repeated runs of **identical code** landed on AMD EPYC 9V74, AMD EPYC 7763 and
Intel Xeon Platinum 8573C parts at 2.30-3.69 GHz and spread up to ~1.58x -
larger than almost any change worth reviewing. A real 1.5x improvement once
showed up as a 21% *regression* purely because the two runs drew different
CPUs.

So the benchmark workflow measures the merge base and the pull request head in
the same job, on the same runner, minutes apart, and this script compares those
two directly. The machine term cancels because it is literally the same
machine - and rather than assuming that, the script *checks* it and says so in
the report.

``github-action-benchmark`` has no "compare these two files" mode, hence a
script rather than a configuration flag.

Usage::

    uv run python -m scripts.compare_benchmark_runs \\
        --base base-report/pass-1.json base-report/pass-2.json \\
        --head benchmark-report/benchmark-report.json \\
        --markdown-out "$GITHUB_STEP_SUMMARY"

Several reports may be given per side; they are reduced elementwise by
``min``, for the same reason the tracked estimator within a run is the min
(see :mod:`scripts.normalize_benchmark_json`). The workflow uses this to
sandwich the head measurement between two base passes, so a machine that
drifts over the job's lifetime does not masquerade as a code change.
"""

import argparse
import re
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from scripts.benchmark_noise import collect_estimator_values
from scripts.benchmark_utils import (
    BENCHMARK_ESTIMATORS,
    COMPARABILITY_KEYS,
    DEFAULT_BENCHMARK_ESTIMATOR,
    DEFAULT_METRIC_KEY,
    METRIC_SPECS,
    BenchmarkEstimator,
    MetricSpec,
    comparability_info,
    cpu_model,
    load_benchmark_json,
    machine_label,
)
from scripts.normalize_benchmark_json import ESTIMATOR_KEY

# How far head may drift from base before a row is called out. Same-runner
# measurement removes the machine term but not the runner's own moment-to-
# moment jitter, and that residual has never been measured on CI in isolation.
# 110% comes from the closest thing there is: a five-run study that spread only
# 106.8%, against a pool that spreads up to 158% across machines - so those
# five must have drawn near-identical hardware, which makes their spread a
# reasonable stand-in for single-machine jitter (and an upper bound on it
# regardless, since a cross-machine sample can only be wider than a
# within-machine one). Tighten it once a run of `make benchmark-noise` on a
# single CI runner says what the floor really is.
REGRESSION_THRESHOLD_PCT = 110.0

# Benchmark names reach this script from the pull request's own code and are
# rendered into a comment on the base repository, so they are quoted, stripped
# of markdown-significant characters and bounded in length.
MAX_RENDERED_NAME_LEN = 120

# The second estimator every row is also reported on. A single estimator cannot
# express "no effect": comparing shortcut structures, the tracked ``min`` said
# +0.5% where a round-level count said 26 of 61, and the disagreement was the
# correct answer. ``median`` is the corroborating statistic because it assumes
# a different thing about the noise than ``min`` does - and because
# ``scripts.normalize_benchmark_json`` overwrites ``mean`` with the tracked
# value, leaving ``median`` the only untouched estimator in a stored report.
CORROBORATING_ESTIMATORS: dict[str, BenchmarkEstimator] = {
    "min": "median",
    "mean": "median",
    "median": "min",
}

# RSS is sensitive to page-fault and filesystem-cache state. In CI the head
# memory probe always runs before the base probe, and recent artifacts showed
# the import-RSS minimum moving from ~3.4 MiB in the first position to ~4.3 MiB
# in the second while the medians agreed at ~4.6 MiB. Use the robust centre for
# memory comments; the heap-only trend chart remains on its near-deterministic
# minimum and is unaffected by this renderer choice.
DEFAULT_MEMORY_ESTIMATOR: BenchmarkEstimator = "median"


@dataclass(frozen=True)
class BenchmarkComparison:
    """One benchmark's tracked duration on either side of a change."""

    name: str
    base: float
    head: float
    #: the same benchmark reduced by :data:`CORROBORATING_ESTIMATORS`, or
    #: ``None`` when the reports do not carry a usable second estimator
    base_corroborating: float | None = None
    head_corroborating: float | None = None

    @property
    def corroborating_ratio_pct(self) -> float | None:
        """:attr:`ratio_pct` under the corroborating estimator, if recorded."""
        if self.base_corroborating is None or self.head_corroborating is None:
            return None
        return self.head_corroborating / self.base_corroborating * 100.0

    @property
    def corroborating_change_pct(self) -> float | None:
        """:attr:`change_pct` under the corroborating estimator, if recorded."""
        ratio_pct = self.corroborating_ratio_pct
        return None if ratio_pct is None else ratio_pct - 100.0

    @property
    def ratio_pct(self) -> float:
        """``head / base`` as a percentage - >100% means head is slower.

        Directly comparable to ``github-action-benchmark``'s
        ``alert-threshold``, which uses the same convention.
        """
        return self.head / self.base * 100.0

    @property
    def change_pct(self) -> float:
        """Signed change in duration; negative means head got faster."""
        return self.ratio_pct - 100.0

    @property
    def factor(self) -> float:
        """``base / head``: >1 means head is that many times faster."""
        return self.base / self.head


def tracked_estimator(
    runs: Sequence[dict[str, Any]], fallback: BenchmarkEstimator
) -> BenchmarkEstimator:
    """Return the estimator ``runs`` were normalised to track.

    ``scripts.normalize_benchmark_json`` stamps every report it writes, so the
    reader does not have to be told out of band which statistic the numbers
    represent.

    :raises ValueError: if the reports disagree, which would mean comparing a
        min against a mean.
    """
    recorded = {run[ESTIMATOR_KEY] for run in runs if ESTIMATOR_KEY in run}
    if len(recorded) > 1:
        raise ValueError(
            f"the given reports were normalized to track different estimators "
            f"({sorted(recorded)}), so their numbers are not comparable"
        )
    return recorded.pop() if recorded else fallback


def comparison_estimator(
    runs: Sequence[dict[str, Any]],
    timing_fallback: BenchmarkEstimator,
    metric_key: str,
) -> BenchmarkEstimator:
    """Choose the statistic the comment should compare.

    Timing keeps following the report's tracked statistic. Memory deliberately
    defaults to the median because its RSS minima depend on whether that source
    tree's imports were the first or second ones faulted into the runner cache.
    The CLI estimator remains the fallback for unstamped timing reports.
    """
    if metric_key == "memory":
        return DEFAULT_MEMORY_ESTIMATOR
    return tracked_estimator(runs, timing_fallback)


def reduce_side(
    runs: Iterable[dict[str, Any]], estimator: BenchmarkEstimator
) -> dict[str, float]:
    """Collapse repeated passes of one side into one value per benchmark.

    ``collect_estimator_values`` already rejects passes that do not contain
    the same benchmarks, so a partial pass cannot quietly halve the sample.
    """
    return {
        name: min(values)
        for name, values in collect_estimator_values(runs, estimator).items()
    }


def reduce_side_optional(
    runs: Sequence[dict[str, Any]], estimator: BenchmarkEstimator
) -> dict[str, float]:
    """:func:`reduce_side` for an estimator the reports may not carry.

    The corroborating estimator is a courtesy column, so a report written by
    an older pipeline (or a metric that only records one statistic, such as
    :mod:`scripts.measure_memory`) drops the column instead of failing the
    comparison the workflow actually depends on.
    """
    if any(
        estimator not in bench["stats"]
        for run in runs
        for bench in run.get("benchmarks") or ()
    ):
        return {}
    reduced = reduce_side(runs, estimator)
    return reduced if all(value > 0 for value in reduced.values()) else {}


def compare_runs(
    base_runs: Sequence[dict[str, Any]],
    head_runs: Sequence[dict[str, Any]],
    estimator: BenchmarkEstimator,
) -> list[BenchmarkComparison]:
    """Compare two sides benchmark by benchmark, worst regression first.

    New or removed benchmarks are omitted because they have no ratio; the
    caller reports them through :func:`benchmark_set_warnings`.

    :raises ValueError: if the two sides contain no common benchmarks, as in a
        pure rename where every trend-history join key changed.
    """
    base = reduce_side(base_runs, estimator)
    head = reduce_side(head_runs, estimator)
    shared_names = set(base) & set(head)
    if not shared_names:
        raise ValueError(
            "base and head contain no common benchmarks, so no ratio can be "
            "computed. Renaming every benchmark also resets its trend history "
            "- see tests/test_benchmark_names.py."
        )
    for name in shared_names:
        for side, value in (("base", base[name]), ("head", head[name])):
            if value > 0:
                continue
            raise ValueError(
                f"benchmark {name!r} reports a non-positive {side} "
                f"'{estimator}' of {value!r}s, so a ratio cannot be derived from it"
            )
    corroborating = CORROBORATING_ESTIMATORS[estimator]
    base_second = reduce_side_optional(base_runs, corroborating)
    head_second = reduce_side_optional(head_runs, corroborating)
    comparisons = [
        BenchmarkComparison(
            name=name,
            base=base[name],
            head=head[name],
            base_corroborating=base_second.get(name),
            head_corroborating=head_second.get(name),
        )
        for name in shared_names
    ]
    return sorted(comparisons, key=lambda c: c.ratio_pct, reverse=True)


def benchmark_set_warnings(
    base_runs: Sequence[dict[str, Any]], head_runs: Sequence[dict[str, Any]]
) -> list[str]:
    """Explain measurements present on only one side of the comparison."""
    base_names = set(collect_estimator_values(base_runs, "min"))
    head_names = set(collect_estimator_values(head_runs, "min"))
    warnings = []
    only_base = sorted(base_names - head_names)
    only_head = sorted(head_names - base_names)
    if only_head:
        names = ", ".join(_render_name(name) for name in only_head)
        warnings.append(
            f"new head benchmark(s) have no merge-base measurement and are not "
            f"ratioed in this run: {names}. Their trend history starts here."
        )
    if only_base:
        names = ", ".join(_render_name(name) for name in only_base)
        warnings.append(
            f"merge-base benchmark(s) are absent from the head and are not ratioed: "
            f"{names}. Confirm that removing or renaming their trend history was intended."
        )
    return warnings


def comparability_warnings(
    base_runs: Sequence[dict[str, Any]], head_runs: Sequence[dict[str, Any]]
) -> list[str]:
    """List the reasons the two sides may not actually be comparable.

    The point of the whole exercise is that both sides ran on one machine, so
    that is verified rather than assumed; the rest are workload changes that
    make the durations describe different amounts of work.
    """
    warnings: list[str] = []

    models = {cpu_model(run) or "unknown" for run in (*base_runs, *head_runs)}
    if len(models) > 1:
        warnings.append(
            "the two sides were **not measured on the same machine** "
            f"({', '.join(sorted(models))}), which is exactly the confound "
            "this comparison exists to remove. Treat the numbers below as "
            "meaningless and re-run the workflow."
        )

    base_info = [comparability_info(run) for run in base_runs]
    head_info = [comparability_info(run) for run in head_runs]
    for key in COMPARABILITY_KEYS:
        values = {info[key] for info in (*base_info, *head_info)}
        if len(values) > 1:
            base_values = sorted({str(info[key]) for info in base_info})
            head_values = sorted({str(info[key]) for info in head_info})
            warnings.append(
                f"`{key}` differs between the two sides "
                f"(base: {', '.join(base_values)}; head: {', '.join(head_values)}), "
                "so the two measurements do not describe the same workload."
            )
    return warnings


def _render_name(name: str) -> str:
    """Quote a benchmark name for a markdown table cell.

    The name originates in the pull request's own code and is rendered into a
    comment on the base repository, so backticks (which would break out of the
    code span), pipes (which would forge table columns) and newlines are
    replaced rather than escaped.
    """
    collapsed = re.sub(r"\s+", " ", name).strip()
    cleaned = collapsed.replace("`", "'").replace("|", "/")
    if len(cleaned) > MAX_RENDERED_NAME_LEN:
        cleaned = cleaned[: MAX_RENDERED_NAME_LEN - 1] + "…"
    return f"`{cleaned}`"


def _direction(ratio_pct: float, threshold_pct: float) -> int:
    """``+1`` slower, ``-1`` faster, ``0`` inside the threshold band.

    Both sides of the band are expressed as a ratio reaching ``threshold_pct``,
    so a change is called out on exactly the same evidence whichever way it
    points.
    """
    if ratio_pct >= threshold_pct:
        return 1
    if 100.0 / ratio_pct * 100.0 >= threshold_pct:
        return -1
    return 0


def _verdict(
    comparison: BenchmarkComparison, threshold_pct: float, metric: MetricSpec
) -> str:
    """The row's verdict, marked when the two estimators do not agree.

    The flag itself stays on the tracked estimator, because that is the number
    the trend chart and ``--fail-on-regression`` use. What the second estimator
    adds is the one answer a single estimator cannot give: that the difference
    is not resolvable, which is what a disagreement means.
    """
    tracked = _direction(comparison.ratio_pct, threshold_pct)
    verdict = {1: f"🔴 {metric.worse}", -1: f"🟢 {metric.better}", 0: "⚪ unchanged"}[
        tracked
    ]
    corroborating = comparison.corroborating_ratio_pct
    if (
        corroborating is not None
        and _direction(corroborating, threshold_pct) != tracked
    ):
        return f"{verdict} ⚠️ unresolved"
    return verdict


def regressions(
    comparisons: Iterable[BenchmarkComparison], threshold_pct: float
) -> list[BenchmarkComparison]:
    """The comparisons whose head is at least ``threshold_pct`` of base."""
    return [c for c in comparisons if c.ratio_pct >= threshold_pct]


def render_markdown(
    comparisons: Sequence[BenchmarkComparison],
    *,
    estimator: BenchmarkEstimator,
    machine: str | None,
    warnings: Sequence[str] = (),
    threshold_pct: float = REGRESSION_THRESHOLD_PCT,
    base_label: str = "base",
    head_label: str = "head",
    metric: MetricSpec = METRIC_SPECS[DEFAULT_METRIC_KEY],
    lookups_per_round: int | None = None,
) -> str:
    """Render the comparison for a job summary or a pull request comment."""
    lines = [
        f"## {metric.heading}: head vs merge base (same runner)",
        "",
        f"Both sides measured in one job on **{machine or 'an unrecorded CPU'}**, "
        f"{metric.estimator_phrase.format(estimator=estimator)}. Comparing on one "
        "machine is what makes these numbers meaningful: `ubuntu-latest` pins the "
        "runner image, not the CPU, and the pool's spread on unchanged code is "
        "larger than most real changes.",
        "",
    ]
    for warning in warnings:
        lines += ["> [!WARNING]", f"> {warning}", ""]
    corroborating = CORROBORATING_ESTIMATORS[estimator]
    throughput = metric.key == "duration" and lookups_per_round is not None
    unit = " (lookups/s)" if throughput else ""
    lines += [
        f"| {metric.row_noun} | {base_label}{unit} | {head_label}{unit} | change | "
        f"{corroborating} change | result |",
        "| --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for c in comparisons:
        second = c.corroborating_change_pct
        base_value = c.base
        head_value = c.head
        change = c.change_pct
        factor = c.factor
        if throughput:
            assert lookups_per_round is not None
            base_value = lookups_per_round / c.base
            head_value = lookups_per_round / c.head
            change = (c.factor - 1.0) * 100.0
            if second is not None:
                assert c.base_corroborating is not None
                assert c.head_corroborating is not None
                second = (c.base_corroborating / c.head_corroborating - 1.0) * 100.0
        format_value = (
            (lambda value: f"{value:,.0f}") if throughput else metric.format_value
        )
        lines.append(
            f"| {_render_name(c.name)} | {format_value(base_value)} | "
            f"{format_value(head_value)} | {change:+.1f}% ({factor:.2f}x) | "
            f"{'n/a' if second is None else f'{second:+.1f}%'} | "
            f"{_verdict(c, threshold_pct, metric)} |"
        )
    lines += [
        "",
        f"{metric.change_help} Rows are flagged at {threshold_pct:.0f}% on the "
        f"`{estimator}`; the `{corroborating} change` column is the same rows "
        f"under a second estimator, and a row marked ⚠️ unresolved is one the "
        "two disagree about - read that as no demonstrable difference rather "
        "than as the tracked verdict.",
        "",
        f"> {metric.noise_note}",
    ]
    return "\n".join(lines) + "\n"


def _load_all(paths: Sequence[Path]) -> list[dict[str, Any]]:
    return [load_benchmark_json(path) for path in paths]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Compare two pytest-benchmark measurements taken on the same "
            "machine (a pull request's merge base and its head) and render the "
            "result as markdown."
        )
    )
    parser.add_argument(
        "--base",
        type=Path,
        nargs="+",
        required=True,
        help="one or more reports for the merge base (reduced elementwise by min)",
    )
    parser.add_argument(
        "--head",
        type=Path,
        nargs="+",
        required=True,
        help="one or more reports for the pull request head",
    )
    parser.add_argument(
        "--estimator",
        choices=BENCHMARK_ESTIMATORS,
        default=DEFAULT_BENCHMARK_ESTIMATOR,
        help=(
            "fallback statistic for an unstamped timing report (default: "
            f"{DEFAULT_BENCHMARK_ESTIMATOR}). Memory reports use "
            f"{DEFAULT_MEMORY_ESTIMATOR} because RSS minima are order-sensitive"
        ),
    )
    parser.add_argument(
        "--threshold-pct",
        type=float,
        default=REGRESSION_THRESHOLD_PCT,
        help=(
            "flag a benchmark whose head/base ratio reaches this percentage "
            f"(default: {REGRESSION_THRESHOLD_PCT:.0f})"
        ),
    )
    parser.add_argument(
        "--metric",
        choices=sorted(METRIC_SPECS),
        default=DEFAULT_METRIC_KEY,
        help=(
            "what the compared numbers measure, which selects the units and "
            f"wording of the rendered table (default: {DEFAULT_METRIC_KEY}). The "
            "comparison itself is unit-agnostic - see scripts/measure_memory.py"
        ),
    )
    parser.add_argument(
        "--markdown-out",
        type=Path,
        help="also append the report to this file (e.g. $GITHUB_STEP_SUMMARY)",
    )
    parser.add_argument(
        "--fail-on-regression",
        action="store_true",
        help=(
            "exit non-zero if any benchmark reaches the threshold. Off by "
            "default: the same-runner noise floor has not been measured yet, "
            "and a gate that fires on noise is one everybody learns to ignore"
        ),
    )
    args = parser.parse_args()

    base_runs = _load_all(args.base)
    head_runs = _load_all(args.head)

    try:
        estimator = comparison_estimator(
            [*base_runs, *head_runs], args.estimator, args.metric
        )
        comparisons = compare_runs(base_runs, head_runs, estimator)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    warnings = [
        *comparability_warnings(base_runs, head_runs),
        *benchmark_set_warnings(base_runs, head_runs),
    ]
    report = render_markdown(
        comparisons,
        estimator=estimator,
        machine=machine_label(head_runs[0]),
        warnings=warnings,
        threshold_pct=args.threshold_pct,
        metric=METRIC_SPECS[args.metric],
        lookups_per_round=(
            comparability_info(head_runs[0])["batch_size"]
            if args.metric == "duration"
            else None
        ),
    )
    print(report)
    if args.markdown_out is not None:
        with open(args.markdown_out, "a") as f:
            f.write(report)

    worse = regressions(comparisons, args.threshold_pct)
    if worse and args.fail_on_regression:
        names = ", ".join(c.name for c in worse)
        print(
            f"ERROR: {METRIC_SPECS[args.metric].row_noun}(s) "
            f"{METRIC_SPECS[args.metric].worse} than the threshold: {names}",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
