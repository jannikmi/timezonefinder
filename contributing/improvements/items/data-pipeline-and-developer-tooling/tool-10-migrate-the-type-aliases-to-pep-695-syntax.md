# TOOL-10 — migrate the type aliases and generic functions to PEP 695 syntax

- **Status:** open — requested by the maintainer.
- **Size:** S — about 30 changed lines in five Python files, almost all of them from ruff's fixer.
- **Location:** the `TypeAlias` declarations in `timezonefinder/configs.py` (8) and `scripts/configs.py` (15); `ON_INVALID_POLICIES` in `timezonefinder/utils.py`; the generic functions `compare_candidates` and `_time_batch` in `benchmarks/candidate_comparison.py` and `offset_locus_measure` in `scripts/border_sampling.py`; `ignore` in `[tool.ruff.lint]` in `pyproject.toml`.

## The finding

`typing.TypeAlias` is deprecated in favour of the `type` statement, which every supported Python version has. No removal is scheduled and the present aliases work, so the gain is one current typing style, not a fix. Ruff's `UP040` and `UP047` report these sites and are ignored only because their fix cannot be applied unattended.

## What to do

1. Remove `UP040` and `UP047` from `ignore`, and run `uv run ruff check --fix --unsafe-fixes` followed by `uv run ruff format`.
2. **Change `ON_INVALID_POLICIES` to `get_args(OnInvalid.__value__)` by hand.** A `type` alias is a `TypeAliasType`, for which `get_args` returns `()`. The tuple is then empty, every batch lookup rejects its `on_invalid` policy, and mypy still passes; the tests in `tests/test_batch_lookup.py` are what fail.
3. Check every other run-time use of an alias, such as `get_args`, `isinstance` or a call. `BenchmarkEstimator` and `AccelerationPath` also go through `get_args`, but they are plain assignments that `UP040` does not report, so leave them alone or change both lines together.
4. Delete `T` in `benchmarks/candidate_comparison.py` and `Measure` in `scripts/border_sampling.py` only if nothing else uses them: the fixer leaves both in place, and the `Candidate` alias still needs `T`.
5. Probe both rules in `SELECTED_RULE_PROBES` in `tests/test_lint_configuration.py`, and rewrite the `UP040`/`UP047` refusal in the [lint tooling decisions](../../decisions/ruff-version-and-lint-rule-selection-decisions.md).

## Compatibility

The aliases live in `timezonefinder.configs`, which is not part of the documented API, but outside code can import them. An annotation using one keeps working; `isinstance(x, IntegerLike)` and `get_args(OnInvalid)` do not. Confirm against the [public API contract](../../../project/public-api-and-compatibility-contract.md) that no exported name is affected before shipping.
