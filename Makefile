# Makefile commands

# These targets are intended for local development on the timezonefinder project.

# Available targets:
#   install    - install all dependencies using uv sync for the current project
#   bootstrap  - populate the packaged boundary data from the published
#                timezonefinder-data wheel (idempotent; re-fetches when the checkout
#                moves to a commit declaring a different data version)
#   check-data - fail with the `make bootstrap` hint if that data is missing or stale
#   update     - update dependency pins and refresh pre-commit hooks
#   lock       - lock dependencies from pyproject.toml to uv.lock
#   force_update - force update dependencies by removing the lock file
#   outdated   - check for outdated packages excluding constrained dependencies
#   data       - regenerate timezone data under tmp with the full dataset
#   parse      - run the file converter on the downloaded combined dataset
#   testparse  - run the file converter on the test fixture JSON input
#   benchmark-fixtures - regenerate the committed, seeded benchmark input fixtures
#                        (already run by `data`/update_data.sh after a data update;
#                        run this directly only if just the fixtures need refreshing)
#   test       - execute unit tests excluding integration and slow tests
#   testint    - execute integration tests only
#   testall    - execute all tests including slow ones
#   speedtest  - run just the tracked core pytest-benchmark subset (quick, no JSON output)
#   benchmarks - run the full pytest-benchmark suite (benchmarks/) on the plain-install
#                configuration, writing tmp/benchmark.json
#   benchmarks-ci - the exact core-subset measurement the benchmark CI workflow records
#   benchmark-noise - repeat benchmarks-ci on unchanged code and report the noise floor
#   shortcut-calibration - fit ordering costs and validate them over every ambiguous cell
#   shortcut-calibration-record - record a reviewed calibration run in the model file
#   latency    - measure the per-query latency distribution (p50/p90/p99/p99.9)
#   acceleration-paths - compare all three point-in-polygon paths (clang / numba /
#                        pure Python), one environment per measurable pair
#   batch-break-even - sweep the batched lookup against a scalar loop over a ladder of
#                      batch sizes: where batching starts paying, and where it stops
#                      improving
#   memory     - measure the memory footprint of each finder configuration
#   memory-ci  - the exact memory measurement the benchmark CI workflow records
#   memory-noise - repeat memory-ci on unchanged code and report the noise floor
#   reports    - benchmarks + latency + memory + acceleration-paths + batch-break-even
#                + render docs/benchmark_results_*.rst + the data report; REPORTS=
#                suite,memory,acceleration,break-even,data limits it to those groups
#   tzfpy-agreement - how often this package and tzfpy answer differently, and why
#   shortcut-index-figure - redraw the shortcut index figure in docs/architecture.rst
#   hero-banner         - redraw the README banner and the border-town figure
#   tox        - run tox for all configured environments
#   hook       - install and run pre-commit hooks on all files
#   hookup     - update pre-commit hooks, then update dependencies
#   hook3      - clean pre-commit hook state
#   clean      - remove build/test caches and tox artifacts
#   flatbuf    - compile FlatBuffers schemas to Python bindings
#   builsdist  - build a single source distribution tarball
#   build      - build wheels for supported Python versions
#   release    - tag the current commit with the version number and push it
#   release-recover - dispatch trusted publishing for an existing code-release tag
#                     whose GitHub assets exist but whose PyPI upload did not run
#   rmtag      - remove the current version tag locally and remotely
#   changelog  - preview the unreleased changelog section assembled from changelog.d/
#   changelog-assemble - fold changelog.d/ into CHANGELOG.md and consume the fragments
#                        (release preparation only)
#   docs       - build Sphinx HTML documentation from docs/

# https://stackoverflow.com/questions/38878088/activate-anaconda-python-environment-from-makefile
# By default make uses sh to execute commands, and sh doesn't know `source`
SHELL=/bin/bash

install:
	@echo "installing all specified dependencies..."
	# NOTE: root package needs to be installed for CLI tests to work!
	@uv sync --all-groups

# The packaged boundary data is ~62 MB and is obtained rather than carried: this fetches
# the `timezonefinder-data` release `packages/timezonefinder-data/pyproject.toml`
# declares, verifies it against the digest PyPI publishes for it, and unpacks only the
# dataset. Running it again does nothing; running it after moving to a commit that
# declares a different data version re-fetches, which is the case a bare "is the
# directory there" check cannot see.
bootstrap:
	@uv run python -m scripts.bootstrap_data

# The guard the data-consuming targets below depend on. Separate from `bootstrap` so a
# missing dataset is reported rather than silently downloaded in the middle of a test
# run - which would make `make test` occasionally take a 50 MB detour and hide the fact
# that the checkout was stale.
check-data:
	@uv run python -m scripts.bootstrap_data --check

update: hookup
	@echo "updating and pinning the dependencies specified in 'pyproject.toml':"
	@uv lock --upgrade

lock:
	@echo "locking the dependencies specified in 'pyproject.toml':"
	@uv lock


# when dependency resolving gets stuck:
# --all-groups, matching `install`: `uv sync` is *exact*, so a bare one prunes every
# package outside the default groups - numba, pytest, tzfpy - and leaves a checkout
# whose next `make test` cannot even spawn pytest. `uv run` never prunes, so this
# target is the only one here that can empty the development environment.
force_update:
	@echo "force updating the requirements. removing lock file"
	@uv cache clean
	@rm -f uv.lock
	@echo "pinning the dependencies specified in 'pyproject.toml':"
	@uv sync --all-groups --refresh

outdated:
	@echo "Checking for outdated packages (excluding those constrained by dependencies)..."
	@bash scripts/check_upgradeable.sh


data:
	rm -rf tmp
	bash update_data.sh --dataset=full --with-oceans

# Invoke the converter as a module, never by path: `python ./scripts/file_converter.py`
# puts scripts/ on sys.path[0] instead of the repository root, and the script's own
# `from scripts.timezone_data import ...` then raises ModuleNotFoundError before any
# work starts. update_data.sh uses the same `-m` form for the same reason.
# no -inp: the converter defaults to the release DATA_VERSION names, which is what
# update_data.sh leaves in tmp/. Pass -inp explicitly to parse anything else.
parse:
	uv run python -m scripts.file_converter

# The report lands in ./tmp/parsed_data/ alongside the binaries it describes:
# parse_data() writes the committed docs/data_report.rst only for the packaged
# data directory, so this target leaves the checkout clean.
testparse:
	uv run python -m scripts.file_converter -inp ./tests/test_input.json -out ./tmp/parsed_data

# NOTE: `data` (update_data.sh) already regenerates these fixtures automatically
# since they are pinned to DATA_VERSION; only run this target directly when just
# the fixtures (not the boundary data) need refreshing.
benchmark-fixtures:
	uv run python -m scripts.generate_benchmark_fixtures

test: check-data
# 	@uv run pytest
	@uv run pytest -m "not integration and not slow"

testint: check-data
	@uv run pytest -m "integration"

# includes slow tests
testall: check-data
	@uv run pytest

# path is relative to the repo root; tmp/ is already gitignored build/data scratch space
BENCHMARK_JSON := tmp/benchmark.json
LATENCY_JSON := tmp/latency.json
MEMORY_JSON := tmp/memory.json
# One per environment, because numba and pure Python are the same source decorated or
# not: no process holds both, so the two measurable pairs are taken separately and the
# renderer composes them. Named by the path each run measured against clang.
ACCELERATION_JSON_NUMBA := tmp/acceleration-numba.json
ACCELERATION_JSON_PYTHON := tmp/acceleration-python.json
BATCH_BREAK_EVEN_JSON := tmp/batch-break-even.json
# a footprint has no run-to-run variance worth averaging out the way a timing
# does; these repetitions exist to catch a measurement that failed to settle,
# not to build a distribution
MEMORY_REPETITIONS := 3

# quick local sanity check: just the small, high-signal core subset, no JSON output
speedtest:
	uv run pytest benchmarks -m benchmark_core -v

# The environment the committed reports are measured in: the plain install,
# plus `tzfpy` for the cross-package comparison.
#
# --isolated, rather than this checkout's .venv, because `make install` syncs
# --all-groups and that puts numba in it - and timezonefinder/utils.py binds the
# point-in-polygon backend at *import* time, preferring numba whenever it is
# importable. Measuring in the dev environment therefore silently publishes numba
# numbers for a package whose plain install has no numba, and it is not only the
# lookup timings that move: importing numba costs a few hundred milliseconds, an
# order of magnitude more than everything benchmarks/test_comparison.py's
# time-to-first-answer rows are meant to compare.
#
# --group compare installs the alternative that suite measures against. Its own
# group so that the CI-tracked measurement below cannot pick it up.
BENCHMARK_ENV := --isolated --group test --group compare

# The same environment plus numba, which is the *only* way to have the JIT kernel at
# all: it exists by being importable, never by a flag. `compare` is left out because
# nothing in the acceleration-path comparison measures tzfpy, and the two environments
# should differ in exactly one thing - whether numba is installed.
BENCHMARK_ENV_NUMBA := --isolated --group test --group numba
BENCHMARK_ENV_PLAIN := --isolated --group test

# the full benchmark suite (all of benchmarks/), producing the JSON that
# scripts/render_benchmark_reports.py turns into docs/benchmark_results_*.rst.
# never combine with pytest-run-parallel's `--parallel-threads` (see
# contributing/development/benchmarking-and-performance-validation.md)
#
# The path is asserted rather than assumed, for the same reason the benchmark
# workflow asserts it: a lockfile change that made numba importable here would
# otherwise rewrite every committed figure with numbers from a different
# implementation, and nothing in the diff would say so.
benchmarks:
	@mkdir -p tmp
	uv run $(BENCHMARK_ENV) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV) pytest benchmarks -m benchmark \
		--benchmark-min-rounds=$(BENCHMARK_REPORT_ROUNDS) --benchmark-max-time=0 \
		--benchmark-json=$(BENCHMARK_JSON)

# the memory counterpart of `benchmarks`. Separate because pytest-benchmark
# measures wall clock only, and running tracemalloc across its rounds would
# distort the very timings above (see scripts/measure_memory.py).
# Same $(BENCHMARK_ENV) and the same asserted acceleration path as `benchmarks`,
# so the pages `reports` writes all describe one configuration: importing numba
# costs resident memory too, and a footprint page measured with it sits beside
# timing pages measured without it.
memory:
	@mkdir -p tmp
	uv run $(BENCHMARK_ENV) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV) python -m scripts.measure_memory --output=$(MEMORY_JSON) \
		--repetitions=$(MEMORY_REPETITIONS)

# the per-query distribution, which the batch suite above cannot express: one round
# there is one pass over a whole batch, so a tail is averaged away before the tracked
# estimator sees it. Same $(BENCHMARK_ENV) and the same asserted acceleration path, so
# the distribution and the batch tables on the same page describe one configuration.
latency:
	@mkdir -p tmp
	uv run $(BENCHMARK_ENV) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV) python -m scripts.measure_query_latency --output=$(LATENCY_JSON)

# All three point-in-polygon paths against each other, which no single environment can
# measure: numba and pure Python are one source decorated or not, so no process holds
# both, and the two pairs are taken in two environments and anchored on clang, the one
# path both of them hold. Paired inside each process - see
# scripts/measure_acceleration_paths.py for why a cross-process pair would not be.
#
# Both environments now *bind* clang, which outranks the other two wherever it loaded,
# so what distinguishes them is which kernel they hold rather than which one they
# selected: `--expect-interpreted` is the assertion that says so, and the comparison
# rebinds that kernel itself. Asserting both halves for the reason `benchmarks` asserts
# the path at all - the whole page is about which implementation produced which column,
# so an environment that quietly held a different one would mislabel every row rather
# than fail.
acceleration-paths:
	@mkdir -p tmp
	uv run $(BENCHMARK_ENV_PLAIN) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV_PLAIN) python -m scripts.measure_acceleration_paths \
		--output=$(ACCELERATION_JSON_PYTHON)
	uv run $(BENCHMARK_ENV_NUMBA) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) --expect-interpreted numba
	uv run $(BENCHMARK_ENV_NUMBA) python -m scripts.measure_acceleration_paths \
		--output=$(ACCELERATION_JSON_NUMBA)

# Where the batched lookup starts beating a scalar loop, and where growing the batch
# stops helping. Neither is expressible by the suites above: they measure the batch API
# at one fixed size, which is a single point on the curve this sweeps. One environment
# only - the question is about batch size, not about backends - but the path is still
# asserted, because the committed page sits beside pages measured on clang and a run
# that quietly bound numba would mislabel rather than fail.
batch-break-even:
	@mkdir -p tmp
	uv run $(BENCHMARK_ENV) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV) python -m scripts.measure_batch_break_even \
		--output=$(BATCH_BREAK_EVEN_JSON)

# The report groups a render can be limited to, one per measurement - see REPORT_GROUPS
# in scripts/benchmark_report_artifact.py, which names the same groups and maps each to
# the pages it writes. `make reports` renders all of them; `make reports
# REPORTS=break-even,data` measures and renders only those, leaving every other page as
# it is. A group is never split: `suite`'s one pytest JSON feeds four pages, and the
# timezone-finding page embeds the latency distribution.
REPORT_GROUPS := suite memory acceleration break-even data
REPORTS ?= all
comma := ,
SELECTED_REPORTS := $(if $(filter all,$(REPORTS)),$(REPORT_GROUPS),$(subst $(comma), ,$(REPORTS)))
UNKNOWN_REPORTS := $(filter-out $(REPORT_GROUPS),$(SELECTED_REPORTS))
ifneq ($(UNKNOWN_REPORTS),)
$(error unknown report group(s) "$(UNKNOWN_REPORTS)" in REPORTS; choose from $(REPORT_GROUPS) or all)
endif
selected = $(filter $(1),$(SELECTED_REPORTS))
REPORT_TARGETS := \
	$(if $(call selected,suite),benchmarks latency) \
	$(if $(call selected,memory),memory) \
	$(if $(call selected,acceleration),acceleration-paths) \
	$(if $(call selected,break-even),batch-break-even)
RENDER_ARGS := \
	$(if $(call selected,suite),--benchmark-json=$(BENCHMARK_JSON) --latency-json=$(LATENCY_JSON)) \
	$(if $(call selected,memory),--memory-json=$(MEMORY_JSON)) \
	$(if $(call selected,acceleration),--acceleration-json=$(ACCELERATION_JSON_PYTHON) \
		--acceleration-json=$(ACCELERATION_JSON_NUMBA)) \
	$(if $(call selected,break-even),--batch-break-even-json=$(BATCH_BREAK_EVEN_JSON))

# --group benchmark: drawing the sweep needs seaborn, which is deliberately absent from
# the measurement environments above so that no measured process ever imports it.
reports: check-data $(REPORT_TARGETS)
	$(if $(strip $(RENDER_ARGS)),uv run --group benchmark python -m scripts.render_benchmark_reports $(strip $(RENDER_ARGS)))
	$(if $(call selected,data),uv run python -m scripts.reporting)

# Correctness, not speed, so it is not part of `benchmarks` and writes no report
# page: the rate depends on which `tzfpy` release is installed, and a committed
# figure that moves when someone else ships is the same trap that keeps the
# comparison benchmarks off the trend chart (benchmarks/test_comparison.py).
# Run it, read it, and quote it with both versions attached.
# --group compare supplies tzfpy; --group benchmark supplies matplotlib for the
# committed chart. Nothing here is timed, so the acceleration path does not matter and
# carrying the plotting stack cannot contaminate the result.
tzfpy-agreement:
	uv run --group compare --group benchmark python -m scripts.measure_tzfpy_agreement --chart --paper-chart --json-out

# The shortcut index figure docs/architecture.rst embeds, drawn from the packaged data.
# --group benchmark supplies matplotlib. Redraw it after a data update: the cells and the
# vertex counts it states come from the data.
shortcut-index-figure: check-data
	uv run --group benchmark python -m scripts.shortcut_index_figure

# The banner README.md and docs/index.rst show, and the border-town figure of
# docs/why_no_simplification.rst, drawn from the packaged data over the committed
# OpenStreetMap excerpt. Redraw after a data update: the border, its vertex count and the
# answers come from the data. The tzfpy counts are a committed measurement; rewrite it
# with `uv run --group compare --group benchmark python -m scripts.hero_banner_figure --measure`.
hero-banner: check-data
	uv run --group benchmark python -m scripts.hero_banner_figure

# --- CI benchmarking (.github/workflows/benchmark.yml) ------------------------
# These paths/flags are declared here only; the workflow asks make for them
# (`make -s print-ci-benchmark-json`) instead of repeating the literals.

# raw pytest-benchmark output of the core subset, with the full statistics
RAW_CORE_BENCHMARK_JSON := tmp/benchmark-core-raw.json
# the report actually handed to benchmark-action/github-action-benchmark, with
# the tracked value rewritten from the mean to $(BENCHMARK_ESTIMATOR).
# Overridable on the command line so `benchmark-noise` can collect several runs.
CI_BENCHMARK_JSON := tmp/benchmark-core-tracked.json
# what benchmark-action/github-action-benchmark actually stores for the timing
# chart: the tracked durations re-expressed as lookups/sec under the same
# human-readable names the docs use, for `tool: customBiggerIsBetter`
TIMING_CHART_JSON := tmp/benchmark-chart.json
# min is the least noise-sensitive estimator here - see scripts/benchmark_utils.py
BENCHMARK_ESTIMATOR := min
# Ordinary published rows use a fixed number of rounds instead of inheriting
# different sample counts from pytest-benchmark's time budget. Fifteen keeps
# the slow pure-Python polygon strata practical; suites that explicitly require
# more samples keep their own pinned marker or pedantic count.
BENCHMARK_REPORT_ROUNDS := 15
# enough rounds that pytest-benchmark's calibration has something to work with
# and the tracked min is drawn from a decent sample. The core subset is a few
# milliseconds per round, so this stays far below the CI time budget.
BENCHMARK_MIN_ROUNDS := 50
# the acceleration path CI tracks and the committed reports are measured on:
# what a plain `pip install timezonefinder` gives you. Numbers from the numba
# path are not comparable (see
# contributing/development/benchmarking-and-performance-validation.md).
# $(BENCHMARK_ENV) above is what
# holds `benchmarks`/`latency`/`memory` to it; `benchmarks-ci` and `memory-ci`
# inherit whichever environment they are invoked in and therefore assert this
# value themselves, so a development environment with numba importable refuses
# to measure rather than reporting the wrong kernel's numbers - which is the
# ordinary case here, since `make install` syncs --all-groups.
BENCHMARK_ACCELERATION_PATH := clang

# The second half of that guard, and it is load-bearing on its own: the C extension
# outranks numba, so `--expect clang` passes in an environment that *has* numba and
# would no longer refuse one. What still has to be refused is the numba install
# itself, because the tracked configuration is a process with no numba in it -
# importing it costs resident memory, which `memory` records, and JIT-compiles the
# `utils_numba` kernels that `benchmarks`' `test_pt_in_poly_python*` rows time under
# names the trend chart joins on. Asserting the interpreted path is `python` is how
# that is said now that the active path cannot say it.
BENCHMARK_INTERPRETED_PATH := python
NOISE_RUNS_DIR := tmp/benchmark-noise
NOISE_RUNS := 5

# raw and normalized memory reports, mirroring the two above
RAW_MEMORY_JSON := tmp/memory-raw.json
CI_MEMORY_JSON := tmp/memory-tracked.json
# what benchmark-action/github-action-benchmark actually stores for the memory
# chart: bytes, where a rise is the regression, so the tracked metrics are
# re-shaped for `tool: customSmallerIsBetter`
MEMORY_CHART_JSON := tmp/memory-chart.json
NOISE_MEMORY_RUNS_DIR := tmp/memory-noise

print-ci-benchmark-json:
	@echo $(CI_BENCHMARK_JSON)

print-timing-chart-json:
	@echo $(TIMING_CHART_JSON)

print-ci-memory-json:
	@echo $(CI_MEMORY_JSON)

print-memory-chart-json:
	@echo $(MEMORY_CHART_JSON)

print-benchmark-acceleration-path:
	@echo $(BENCHMARK_ACCELERATION_PATH)

# the other half of the same guard, for the workflow steps that assert it
print-benchmark-interpreted-path:
	@echo $(BENCHMARK_INTERPRETED_PATH)

# Timed, reporting-only: fit the ordering costs and re-run the optimizer over every
# ambiguous cell with them. Never rewrites a coefficient; nothing in CI depends on it.
SHORTCUT_CALIBRATION_JSON := tmp/shortcut-ordering-calibration.json
shortcut-calibration: check-data
	@mkdir -p $(dir $(SHORTCUT_CALIBRATION_JSON))
	uv run $(BENCHMARK_ENV_PLAIN) python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run $(BENCHMARK_ENV_PLAIN) python -m scripts.calibrate_shortcut_ordering \
		--backend $(BENCHMARK_ACCELERATION_PATH) --output=$(SHORTCUT_CALIBRATION_JSON)

# Copy a reviewed run's summary (local, or the workflow artifact) into the model file.
shortcut-calibration-record:
	uv run $(BENCHMARK_ENV_PLAIN) python -m scripts.calibrate_shortcut_ordering --record=$(SHORTCUT_CALIBRATION_JSON)

# the exact measurement CI records: core subset only, tracked estimator applied
benchmarks-ci:
	@mkdir -p $(dir $(CI_BENCHMARK_JSON))
	uv run python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run pytest benchmarks -m benchmark_core \
		--benchmark-min-rounds=$(BENCHMARK_MIN_ROUNDS) \
		--benchmark-json=$(RAW_CORE_BENCHMARK_JSON)
	uv run python -m scripts.normalize_benchmark_json \
		--benchmark-json=$(RAW_CORE_BENCHMARK_JSON) \
		--output=$(CI_BENCHMARK_JSON) \
		--estimator=$(BENCHMARK_ESTIMATOR)
	uv run python -m scripts.export_timing_chart_json \
		--benchmark-json=$(CI_BENCHMARK_JSON) \
		--output=$(TIMING_CHART_JSON)

# repeat the CI measurement on unchanged code to characterise the noise floor.
# NOTE: locally this captures single-machine jitter only - the residual the
# same-runner pull request comparison has to clear. The trend chart's
# ALERT_THRESHOLD has to clear something much larger, the spread of the whole
# `ubuntu-latest` pool (several CPU models, up to ~1.58x on unchanged code);
# run the `benchmark` workflow via workflow_dispatch for the number that ships.
benchmark-noise:
	@rm -rf $(NOISE_RUNS_DIR)
	@mkdir -p $(NOISE_RUNS_DIR)
	@for i in $$(seq 1 $(NOISE_RUNS)); do \
		echo "--- noise run $$i/$(NOISE_RUNS) ---"; \
		$(MAKE) benchmarks-ci CI_BENCHMARK_JSON=$(NOISE_RUNS_DIR)/run-$$i.json || exit 1; \
	done
	uv run python -m scripts.benchmark_noise $(NOISE_RUNS_DIR)/run-*.json \
		--estimator=$(BENCHMARK_ESTIMATOR) --min-runs=$(NOISE_RUNS)

# the exact memory measurement CI records, plus the chart-shaped export
memory-ci:
	@mkdir -p $(dir $(CI_MEMORY_JSON))
	uv run python -m scripts.assert_acceleration_path \
		--expect $(BENCHMARK_ACCELERATION_PATH) \
		--expect-interpreted $(BENCHMARK_INTERPRETED_PATH)
	uv run python -m scripts.measure_memory \
		--output=$(RAW_MEMORY_JSON) \
		--repetitions=$(MEMORY_REPETITIONS)
	uv run python -m scripts.normalize_benchmark_json \
		--benchmark-json=$(RAW_MEMORY_JSON) \
		--output=$(CI_MEMORY_JSON) \
		--estimator=$(BENCHMARK_ESTIMATOR)
	uv run python -m scripts.export_memory_chart_json \
		--memory-json=$(CI_MEMORY_JSON) \
		--output=$(MEMORY_CHART_JSON)

# the memory analogue of `benchmark-noise`, and the only honest source for the
# memory chart's alert threshold. Unlike timings, the tracked heap metrics come
# from tracemalloc and should barely move at all - a wide spread here means the
# measurement is wrong, not that the machine is busy.
memory-noise:
	@rm -rf $(NOISE_MEMORY_RUNS_DIR)
	@mkdir -p $(NOISE_MEMORY_RUNS_DIR)
	@for i in $$(seq 1 $(NOISE_RUNS)); do \
		echo "--- memory noise run $$i/$(NOISE_RUNS) ---"; \
		$(MAKE) memory-ci CI_MEMORY_JSON=$(NOISE_MEMORY_RUNS_DIR)/run-$$i.json || exit 1; \
	done
	uv run python -m scripts.benchmark_noise $(NOISE_MEMORY_RUNS_DIR)/run-*.json \
		--estimator=$(BENCHMARK_ESTIMATOR) --min-runs=$(NOISE_RUNS) --metric=memory

# A change files one fragment under changelog.d/ rather than editing
# CHANGELOG.md, so two concurrent pull requests never touch the same lines.
# This prints the pending section generated from those fragments;
# tests/test_changelog_fragments.py runs the same validation.
changelog:
	@uv run python -m scripts.changelog_fragments

# Release preparation only: this rewrites CHANGELOG.md and *deletes* the
# fragments it consumed, which is why it is not what `changelog` runs. The
# generated section is curated and dated afterwards.
changelog-assemble:
	@uv run python -m scripts.changelog_fragments --assemble

tox:
	@uv run tox

hook:
	@uv run pre-commit install
	@uv run pre-commit run --all-files

hookup:
	@echo "updating the pre-commit hooks..."
	@uv run pre-commit autoupdate

hook3:
	@uv run pre-commit clean

clean:
	rm -rf .pytest_cache .coverage coverage.xml tests/__pycache__ .mypy_cache/ .ruff_cache/ .tox

# compile flatbuffers files:
# NOTE: flatc derives the output path from the schema's namespace and writes an empty
# __init__.py at *every* level of it, overwriting existing ones. Generating with `-o .`
# therefore wiped the hand-maintained __all__ in timezonefinder/__init__.py,
# flatbuf/__init__.py and generated/__init__.py - the first of which is the whole public
# API. Generate into a scratch tree instead and copy back only the generated packages.
FLATBUF_GEN_DIR := tmp/flatbuf_generated
FLATBUF_PACKAGES := polygons

flatbuf:
	@echo "Compiling FlatBuffer schemas..."
	@rm -rf $(FLATBUF_GEN_DIR)
	@mkdir -p $(FLATBUF_GEN_DIR)
	@flatc --python --gen-mutable -o $(FLATBUF_GEN_DIR) timezonefinder/flatbuf/schemas/polygons.fbs
	@cp -R $(addprefix $(FLATBUF_GEN_DIR)/timezonefinder/flatbuf/generated/,$(FLATBUF_PACKAGES)) \
		timezonefinder/flatbuf/generated/
	@rm -rf $(FLATBUF_GEN_DIR)
# The committed bindings are flatc output *after* the pre-commit pipeline (ruff-format
# collapses quotes, ruff-check drops the redundant `object` base). Normalising here keeps
# `git diff` after this target readable - otherwise every file churns on formatting alone
# and a real codegen change is invisible. pre-commit exits non-zero when it fixes files.
	@uv run pre-commit run --files timezonefinder/flatbuf/generated/*/*.py > /dev/null || true
	@echo "Regenerated: $(FLATBUF_PACKAGES)"

builsdist:
	@echo "Building single tar.gz distribution..."
	uv build -v --sdist

build:
	rm -rf build dist
	uv build --python cp38
	uv build --python cp310
	uv build --python cp311
	uv build --python cp312
	uv build --python cp313

# in order to release a new package version, the commit needs to be tagged with the version number
# NOTE: do not skip the "non tag" GHA run, otherwise the CICD badge shows "failing"
# Push the release commit to origin before tagging; GitHub Actions uses the workflow file at the tagged SHA.
VERSION := $$(uv version --short)

release:
	@if [ "$$(git branch --show-current)" != "master" ]; then \
		echo "Error: releases can only be tagged from the master branch. Current branch: $$(git branch --show-current)"; \
		exit 1; \
	fi
	@uv run python -m scripts.changelog_fragments --check --require-consumed
	@echo "tagging the current commit with the version number: $(VERSION)"
	@git tag -a "$(VERSION)" -m "Release $(VERSION)"
	@echo "pushing the tag to the remote repository"
	@git push origin "$(VERSION)"

release-recover:
	@if [ -z "$(RELEASE_TAG)" ]; then \
		echo "Error: pass RELEASE_TAG=<existing-version-tag>"; \
		exit 1; \
	fi
	@echo "dispatching trusted-publisher recovery for existing tag $(RELEASE_TAG)"
	@gh workflow run build.yml --ref master -f publish_existing_tag="$(RELEASE_TAG)"

rmtag:
	@echo "removing the tag: $(VERSION)"
	@git tag -d "$(VERSION)"
	@echo "pushing the tag deletion to the remote repository"
	@git push origin --delete "$(VERSION)"

# documentation generation:
# https://docs.readthedocs.io/en/stable/intro/getting-started-with-sphinx.html
docs:
	(cd docs && make html)

.PHONY: clean test testint testall build docs speedtest benchmarks reports \
	bootstrap check-data \
	benchmarks-ci benchmark-noise print-ci-benchmark-json \
	print-benchmark-acceleration-path print-benchmark-interpreted-path latency \
	shortcut-calibration shortcut-calibration-record \
	memory memory-ci memory-noise print-ci-memory-json print-memory-chart-json print-timing-chart-json \
	changelog changelog-assemble acceleration-paths batch-break-even shortcut-index-figure hero-banner

.PHONY: release release-recover
