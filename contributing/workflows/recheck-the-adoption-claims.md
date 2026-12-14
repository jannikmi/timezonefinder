# Recheck the adoption claims

The *Used by* and *Citing* sections in `README.md` and `docs/3_about.rst` make claims that the outside world can falsify without a commit here, so recheck them while preparing every [code release](prepare-and-publish-code-release.md), before opening its pull request:

- **Named dependents.** Each must still list `timezonefinder` in its own manifest (`pyproject.toml`, `setup.py`, a requirements file or its PyPI metadata), not merely appear in GitHub's dependency graph, which keeps stale entries. A repository that dropped it, was archived or moved comes out or is repointed. A replacement name needs the same manifest evidence; `prototypes/dependents_analysis.py` finds candidates. Its `--pypi-module timezonefinder` lists the PyPI projects whose latest release imports it (py-code.org), each with the file and line of the import: evidence a package really uses the library, and a source GitHub's roughly 2,000-entry cap does not limit. It is a different measure from the dependency graph, so it supports a named dependent but never replaces the magnitude.
- **Magnitudes.** "Thousands of repositories and hundreds of published packages" must still hold on the [dependency graph](https://github.com/jannikmi/timezonefinder/network/dependents). Never replace a magnitude with a count.
- **`CITATION.cff`** carries no version or date on purpose, so it cannot go stale; recheck only that the author, URLs and the Zenodo concept DOI (which names every version, not one) are still right.

A stale claim is fixed in its own pull request before the release pull request, edited in both copies; it never rides in the version commit, whose file list that workflow fixes.
