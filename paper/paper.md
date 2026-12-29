---
title: 'timezonefinder: A Python package for offline time zone lookup from geographic coordinates'
tags:
  - Python
  - time zones
  - local time
  - geospatial
  - point-in-polygon
authors:
  - name: Jannik Kissinger
    orcid: 0000-0002-1819-6975
    corresponding: true
    affiliation: 1
  - name: Lucas Hemkemeier
    orcid: 0009-0002-6127-717X
    affiliation: 2
  # The author list is provisional: one further contributor may be added as a
  # co-author during the review, once their affiliation is confirmed.
affiliations:
  - name: Independent Researcher, Germany
    index: 1
  - name: Independent Researcher, Brazil
    index: 2
date: 26 December 2026
bibliography: paper.bib
---

# Summary

Each place belongs to a time zone, whose rules, its offset from Coordinated Universal Time (UTC) and its daylight saving time, are recorded in the IANA Time Zone Database [@iana_tzdb] under names such as `Europe/Berlin`. To convert a timestamp to local time, one first has to know which time zone contains the place.

`timezonefinder` is a Python package that answers this question for a latitude and longitude without an internet connection, using the unsimplified boundaries of the timezone-boundary-builder project [@tzbb], derived from OpenStreetMap [@osm; @haklay2008osm]. It has been developed in the open since February 2016, and its [changelog](https://github.com/jannikmi/timezonefinder/blob/master/CHANGELOG.rst) lists 86 releases since April 2016, across nine major versions and at least two in every year.

# Statement of need

Research data often records *when* and *where* something happened as a UTC timestamp and a pair of coordinates, but many research questions depend on local time: the hour at which an exposure occurred, the local date, whether an event happened after dark. Once the IANA time zone of a coordinate is known, standard libraries such as Python's `zoneinfo` [@pep615] apply its rules, including daylight saving time and historical changes. Finding the zone is the step those libraries leave open.

`timezonefinder` closes this gap for researchers who need local time at recorded coordinates, and for the developers of research software that offers this to its own users. This use sets four requirements, and the package is designed around them.

**Accuracy at zone borders.** In published studies the zone often feeds directly into the main variable, such as the hour at which a forecast input is taken [@worsnop2021fire]. A tool that simplifies the zone polygons makes its errors along borders and coastlines, which biases exactly the analyses that compare regions across a border. `timezonefinder` uses the polygons without simplification, so its accuracy is that of the source data, not ground truth: where OpenStreetMap misplaces a border, so does `timezonefinder`.

**Offline and reproducible lookups.** Compute nodes of research clusters often have no internet access, and one study chose `timezonefinder` over a web API because it is not exposed to external failures [@perezparedes2023athletics]. A lookup is a pure function of the coordinates and the installed boundary data, a separately versioned package that reports the timezone-boundary-builder release it comes from, so a study that pins and reports both versions can repeat its lookups exactly.

**Coverage of the whole globe.** The boundary data includes the nautical zones over the oceans, so buoys, ships and aircraft receive a zone too, and researchers who need to tell land from sea can ask for land zones only.

**Whole datasets at once.** One call returns the zones of whole arrays of coordinates, which fits the column-oriented workflows of NumPy [@numpy] and pandas [@pandas].

# State of the field

**Approximations**, one hour per 15 degrees of longitude or one zone per country, fail where zone borders leave the meridians and in countries that span several zones.

**Online services** such as the Google Maps Time Zone API [@google_tz_api], TimeZoneDB [@timezonedb] or GeoNames [@geonames] need network access, accounts and quotas, and neither state nor fix their boundary data, so results cannot be repeated.

**General-purpose GIS tools** such as GeoPandas [@geopandas] or PostGIS [@postgis] can join points against the published boundaries [@tzbb] exactly, but leave the researcher to obtain and version the data, to load and index hundreds of megabytes of geometry, and to resolve overlapping zones, where a spatial join returns every match or an arbitrary one. `timezonefinder` packages these steps.

**Dedicated lookup libraries** answer the question from the timezone-boundary-builder data: 26 libraries in 15 programming languages [@tzbb_libs]. In Python, `pytzwhere` [@pytzwhere] reads the outdated `tz_world` dataset [@tz_world], which has no ocean zones, and has had no release since 2017. `tzfpy` [@tzfpy], a binding of the Rust crate `tzf-rs` [@tzfrs] first released in 2022, is today the main alternative to `timezonefinder`.

**Comparison with `tzfpy`.** The two packages read the same timezone-boundary-builder releases but make opposite trade-offs. The build of `tzfpy` on PyPI ships simplified polygons, so its wheels are about a tenth of the size (about 3 MB, against about 33 MB for `timezonefinder` with its data) and lookups, single or in bulk, are mostly faster by a single-digit factor. Measured on the same boundary release (`tzfpy` 2.2.0, timezone-boundary-builder 2026f), in a sample of 10,000 uniformly random points the answers differed only where zones overlap and each package applies its own rule, but near borders the packages often disagree, up to about 100 m from the border (\autoref{fig:agreement}), in line with the maximum displacement of about 111 m that the maintainer of `tzfpy` states for the simplification [@tzfpy]. In the twin towns of Ponta Porã (Brazil) and Pedro Juan Caballero (Paraguay), whose border is a street and whose clocks differ by an hour, `tzfpy` places [71 of the 1,937 buildings](https://timezonefinder.readthedocs.io/en/latest/why_no_simplification.html#the-error-is-concentrated-not-averaged) within 150 m of that street in the other zone. An experimental `tzfpy` variant with unsimplified polygons, distributed outside PyPI, was not measured. The documentation gives the [border-accuracy](https://timezonefinder.readthedocs.io/en/latest/border_accuracy_vs_tzfpy.html) and [speed](https://timezonefinder.readthedocs.io/en/latest/benchmark_results_vs_tzfpy.html) reports and [the use cases](https://timezonefinder.readthedocs.io/en/latest/alternatives.html) for which `tzfpy` is the better choice.

![Share of sampled border locations at which `tzfpy` and `timezonefinder` answer differently on at least one side of the border, by distance from it; 20,000 locations per distance.\label{fig:agreement}](tzfpy_agreement_by_distance.pdf)

**Why a separate package.** `timezonefinder` started in 2016 from `pytzwhere`, which then rebuilt its search structures from a large text file at every start, at a cost of hundreds of megabytes of memory before the first answer. Fixing this needed a new data format and lookup algorithm, replacing rather than amending the existing ones, hence a new package. Upstream, the first author's bug report was fixed ([#34](https://github.com/pegler/pytzwhere/issues/34)), but the proposed data update was not merged ([#36](https://github.com/pegler/pytzwhere/pull/36)) and the data of `pytzwhere` was never updated ([#42](https://github.com/pegler/pytzwhere/issues/42)). `tzfpy` appeared six years later with a deliberately different trade-off. Neither design can absorb the other without giving up its defining property, so the two coexist, and the maintainer of `tzfpy` has contributed to `timezonefinder`.

# Software design

The design follows from the four requirements, above all from never simplifying the polygons; most of it makes full-resolution geometry affordable in time and memory. The trade-offs and rejected alternatives are recorded with their measurements in [`contributing/improvements/decisions/`](https://github.com/jannikmi/timezonefinder/tree/master/contributing/improvements/decisions), and the [architecture documentation](https://timezonefinder.readthedocs.io/en/latest/architecture.html) describes the implementation.

**No simplification.** The bound that an algorithm such as Douglas–Peucker [@douglas1973] guarantees is not a small error spread over all queries but a possibly wrong answer for every query within the tolerance of a border, the only queries in doubt at all. The size and speed simplification would buy are bought losslessly instead, as described below. The remaining price is accepted: a distribution about an order of magnitude larger, and slower single lookups near borders.

**Exact integer geometry.** Vertices and query points are stored as 32-bit integers in units of 10^-7^ degrees, about 1.1 cm and ten times finer than the published boundaries. This halves the storage against 64-bit floating point and makes the geometric test exact, free of floating-point rounding.

**A precomputed spatial index.** A grid aligned with longitude and latitude, refined only where zones meet, maps every point to the few polygons that can contain it. Most points, in the oceans and the interiors of countries, are answered from the index alone, the rest by testing a handful of candidate polygons. A cell is found with integer arithmetic alone, which vectorises over the arrays of a batch lookup.

**Memory mapping.** The polygon data is stored in the FlatBuffers format [@flatbuffers] and memory-mapped rather than read at start-up. Only the pages a lookup touches become resident, and the operating system can reclaim them, which keeps the package usable in memory-constrained containers and many parallel processes.

**Accelerators that never decide correctness.** The point-in-polygon test exists as a C extension, as a Numba [@numba] compilation and as plain Python, and the package binds one of them at import time. All three return identical answers, so without a compiler and without Numba the package still installs and answers correctly, only more slowly. The test suite compares their answers on the real boundary data.

**Overlapping zones.** Where zones overlap, ordinary lookups return the smaller, enclaved one rather than burden every lookup with a set for this rare case; the rule depends only on the zones, so it survives a rebuilt index, and a separate lookup returns every zone.

**A separately versioned data package.** The boundaries change several times a year, the code on its own schedule, so the data ships separately. Its version names the binary format generation and the upstream release, so a data update needs no code release, and the package installer refuses data the installed code cannot read. A weekly workflow publishes each new upstream release once the test suite passes on it.

# Research impact statement

A literature search across full-text indexes found 40 publications from 2018 onwards that name `timezonefinder` in their text: 20 journal articles, conference papers, books and reports, 5 preprints and 15 theses, 39 of them checked in the full text. The search method and the evidence for each are recorded in [`paper/references/`](https://github.com/jannikmi/timezonefinder/tree/master/paper/references).

The publications span atmospheric science and fire weather [@guevara2019hermes; @bowdalo2024ghost; @patel2023lightning; @worsnop2021fire], ionospheric physics [@dinsmore2021griti; @chakraborty2026pynasonde], ocean remote sensing [@macchi2025milky], solar and building energy [@agyeiagyemang2026solar; @omoyele2026ethos; @john2021thermostat], public health [@romero2022runners], transport safety [@vellimana2023walking; @carey2027darkness], economics [@bahar2023innovation; @ramirez2023essays], scientometrics [@manchin2025collaboration], social science [@dellanegra2026reddit] and spectrum measurement [@sanders2026cbrs]. Every described use maps coordinates to a zone to convert timestamps to local time, to place the sun or twilight in local time, or to take time differences between places.

Research software depends on `timezonefinder` too, so its users rely on the answers indirectly: among others HERMESv3 [@guevara2019hermes], ETHOS.TISED [@omoyele2026ethos], pynasonde [@chakraborty2026pynasonde] and the tooling of a NIST technical note [@sanders2026cbrs]. GitHub's [dependency graph](https://github.com/jannikmi/timezonefinder/network/dependents) listed about 5,000 repositories and 270 published packages that depend on `timezonefinder` on 25 December 2026, among them projects of CERN, Sandia National Laboratories, the US National Laboratory of the Rockies (formerly NREL), the US EPA, NOAA and NASA JPL ([list](https://github.com/jannikmi/timezonefinder#used-by)).

These figures are a lower bound. Only three of the publications list the package in their references, so citation databases miss nearly all of them. The project provides a Zenodo DOI [@tzf_zenodo] and a citation file, and this paper adds a peer-reviewed reference.

# AI usage disclosure

Generative AI was used for the code, tests, documentation and paper text. The tools were Anthropic's Claude Code (Opus 5, 5.5 and 5.6; Sonnet 5 and 5.5; Haiku 4.5), OpenAI Codex (GPT-5.6 Terra) and GitHub Copilot. The co-author and another contributor also used AI assistants, including Claude Code. The models behind GitHub Copilot and their assistants were not recorded. The assistance covered code generation and refactoring, tests, benchmark scripts, documentation, pull-request review, the literature survey, and drafting and revising this paper, for which only Claude Code was used. The human authors reviewed, edited and validated all AI-assisted output and made the core design decisions.

# Acknowledgements

We thank [Evan Siroky](https://github.com/evansiroky) and the contributors of timezone-boundary-builder [@tzbb] and OpenStreetMap [@osm; @haklay2008osm], whose boundary data `timezonefinder` uses, and every `timezonefinder` contributor [listed in the documentation](https://timezonefinder.readthedocs.io/en/latest/5_contributing.html).

`timezonefinder` is supported by the first author's GitHub Sponsors. Han Xiao, the author of `tzfpy`, has sponsored the project in the past, without influence on the software or this paper beyond that of any other contributor. The authors declare no other competing interests.

# References
