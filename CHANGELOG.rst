=========
Changelog
=========

9.3.0 (2026-12-29)
------------------

Changed:

* Prebuilt wheels for Linux on aarch64, so installing there no longer needs a C compiler (issue #822). Thanks to `johnparkerg <https://github.com/johnparkerg>`__ for the report and test builds.
* The source distribution no longer includes the tests. Run them from a repository checkout.

Bug fixes:

* Type checkers no longer treat the package as untyped when it is built from source with setuptools older than 69.

Documentation:

* New page: `Border Accuracy against tzfpy <https://timezonefinder.readthedocs.io/en/latest/border_accuracy_vs_tzfpy.html>`__.
* New example: `localizing timestamps in a dataset <https://timezonefinder.readthedocs.io/en/latest/2_use_cases.html#localizing-timestamps-in-a-dataset>`__.
* ``timezonefinder`` can now be cited by its Zenodo DOI, `10.5281/zenodo.23579731 <https://doi.org/10.5281/zenodo.23579731>`__.


9.2.0 (2026-10-22)
------------------

Changed:

* On x86_64 Linux, CPython 3.15 and later, free-threaded builds included, installs a prebuilt ``abi3t`` wheel with the C extension; this needs a current pip or uv, otherwise it builds from the sdist.
* Python 3.15 is supported.


9.1.0 (2026-10-20)
------------------

New features:

* ``timezone_id_at()`` and ``timezone_id_at_land()`` return the numeric zone id, which is only valid for the loaded data version.
* ``timezones_at()`` returns every timezone containing a point, with the ``timezone_at()`` answer first.

Changed:

* Dropped support for Python 3.11; Python 3.12 or newer is required.
* The minimum NumPy version is now 2.2.
* The shortcut index is a longitude/latitude grid instead of H3 hexagons (data format 4, ``timezonefinder-data>=4.2026.5,<5``). Regenerate custom compiled data.
* ``h3`` is no longer installed with the package; declare it yourself if your code imports it.
* Where zones overlap, ``timezone_at()`` now answers the smaller, enclaved zone, which changes the answer in Kafia Kingi and Abyei, the West Bank, the Southern Patagonian Ice Field, the Bay of Piran, the Strait of Juan de Fuca and along the Croatia-Serbia, Sint Maarten and Nova Scotia-New Brunswick borders.
* ``TimezoneFinderL`` answers can differ in cells covered by several zones.
* ``lng=-180.0`` is now read as ``180.0``, and ``lat=-90.0`` as just north of the South Pole, so both spellings of these points answer the same zone.
* The C extension is now preferred over Numba, which is only imported and used where the extension is unavailable; ``using_numba()`` reports accordingly.
* Free-threaded CPython is supported.

Documentation:

* New page: `When batched lookups pay <https://timezonefinder.readthedocs.io/en/latest/benchmark_results_batch_break_even.html>`__.
* New page: `Result stability and reproducibility <https://timezonefinder.readthedocs.io/en/latest/result_stability.html>`__.
* New page: `Why timezonefinder doesn't simplify polygons <https://timezonefinder.readthedocs.io/en/latest/why_no_simplification.html>`__.
* Getting Started has a new "Upgrading and pinning" section: pin both ``timezonefinder`` and ``timezonefinder-data`` to keep results reproducible.


9.0.0 (2026-09-10)
------------------

Breaking changes:

* Importing ``timezonefinder`` no longer binds its submodules as attributes. Import a submodule explicitly before using it.
* ``TimezoneFinderL`` no longer accepts the ineffective ``in_memory`` argument.
* The command line requires a subcommand. Replace ``timezonefinder LNG LAT`` with ``timezonefinder query LNG LAT`` and ``--stdin`` with ``timezonefinder rows``.
* The data format changed (format 3, ``timezonefinder-data>=3.2026.3.post1,<4``). Regenerate custom compiled data.

New features:

* Batch lookups ``timezone_ids_at()``, ``timezone_names_at()`` and their ``_land`` variants take arrays of coordinates, with ``on_invalid="skip"`` marking invalid ones with ``NO_ZONE_ID``.
* ``zone_names_from_ids()`` converts an array of zone ids to names.
* ``zoneinfo_at()``, ``utc_offset_at()`` and ``localize()`` go from coordinates to the local timezone; on Windows, install ``tzdata``.
* ``timezonefinder validate-data DIR`` validates custom compiled data.

Changed:

* NumPy arrays held by a finder are read-only.
* ``TimezoneFinderL`` answers can differ in cells covered by several zones.
* ``get_geometry()`` and ``get_polygon()`` return copies rather than views, and a ring may start at another vertex or run in the opposite direction.
* Linux musl wheels now require ``musllinux_1_2``.

Bug fixes:

* Fixed wrong answers caused by missing shortcut candidates, for example near the Lesotho border, the Strait of Malacca, Pacific atolls, the antimeridian and the poles.
* ``cleanup()`` and leaving a finder context now release the data files, and geometry operations afterwards fail.
* Negative zone and boundary ids raise ``ValueError`` instead of indexing from the end.
* Coordinates are rounded rather than truncated to the source precision, which corrects ``get_geometry()`` results.
* ``coord2int`` no longer silently wraps out-of-range values when Numba is installed.
* The C extension no longer overflows on Windows.
* The ``numba`` extra no longer imposes an upper bound on NumPy.

Documentation:

* Explained the inverted sign of ``Etc/GMT`` zone names. Thanks to `badhope <https://github.com/badhope>`__ for PR #538.


8.3.0 (2026-08-19)
------------------

New features:

* ``data_version`` on the finder classes and ``timezonefinder.__version__`` expose the installed data and package versions. Thanks to `MsfPablo <https://github.com/MsfPablo>`__ for PR #521.
* The command line can stream delimited rows from standard input with ``--stdin``. Thanks to `badhope <https://github.com/badhope>`__ for PR #516.

Changed:

* The boundary data is now a separate dependency, ``timezonefinder-data``, so it can be pinned and updated independently of the code.
* The data format changed, and the binary files are now named ``.bin``. Regenerate custom compiled data with ``scripts/file_converter.py``.
* ``get_geometry()`` may return a hole ring starting at another vertex or running in the opposite direction.

Bug fixes:

* Fixed a ``BufferError`` during cleanup while a coordinate array was still referenced (``in_memory=False``).

Documentation:

* New pages: `Architecture <https://timezonefinder.readthedocs.io/en/latest/architecture.html>`__ and a `memory report <https://timezonefinder.readthedocs.io/en/latest/benchmark_results_memory.html>`__.

Contributions:

* Thanks to `Lucas Hemkemeier <https://github.com/hemkdev>`__ (PRs #429, #432, #434 and #436) and `Nice6042 <https://github.com/Nice6042>`__ (PR #518) for automating data updates, and to `Lu Yicheng <https://github.com/01luyicheng>`__ for property-based tests (PRs #431 and #433).


8.2.5 (2026-07-11)
------------------

* Updated the data to `2026c <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2026c>`__.


8.2.4 (2026-05-01)
------------------

* Added a ``manylinux_2_28_x86_64`` wheel, so pip no longer falls back to version 6.0.1 when resolving for that platform. Thanks to `theirix <https://github.com/theirix>`__ for PR #420.


8.2.3 (2026-04-30)
------------------

* Updated the data to `2026b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2026b>`__.
* Added examples and documentation for parallel processing.

Contributions:

* Thanks to `Marco Barbosa <https://github.com/aureliobarbosa>`__ for modernising the type hints.


8.2.2 (2026-03-26)
------------------

* Updated the data to `2026a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2026a>`__.


8.2.1 (2026-01-10)
------------------

* Updated the data to `2025c <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2025c>`__.
* NumPy 2 or newer is required.
* Dropped support for Python 3.9 and 3.10.

Contributions:

* Thanks to `Chase Horton <https://github.com/Chase-Horton>`__ for speeding up the test suite.


8.2.0 (2025-12-23)
------------------

* The data is again the full ``timezones-with-oceans`` dataset with all original timezone names; the reduced ``timezones-now`` dataset remains available through ``parse_data.sh`` (`issue #363 <https://github.com/jannikmi/timezonefinder/issues/363>`__).
* A failed C extension build no longer aborts the installation. Thanks to `theirix <https://github.com/theirix>`__ for PR #369.
* Fixed exceptions while closing resources at interpreter exit. Thanks to `Dave Tapley <https://github.com/davetapley>`__ for PR #375 and `David Park <https://github.com/daphtdazz>`__ for PR #377.
* Python 3.14 is supported.


8.1.0 (2025-09-22)
------------------

* ``TimezoneFinder`` instances can be used as context managers.
* ``certain_timezone_at()`` now tests many more polygons; use ``timezone_at()`` or ``timezone_at_land()`` where possible.
* The shortcut data moved from ``shortcuts.fbs`` to ``hybrid_shortcuts_uint8.fbs`` or ``hybrid_shortcuts_uint16.fbs``. Regenerate custom compiled data, using ``--zone-id-dtype`` to override the default ``uint8`` zone ids.
* The ``cffi`` requirement now allows the 2.x series.
* Wheels use the stable ABI (``abi3``), so one wheel covers Python 3.9 and later. Thanks to `theirix <https://github.com/theirix>`__.

Contributions:

* Thanks to `ARYAN RAJ <https://github.com/a-ryanraj>`__ for validating the GeoJSON input with pydantic and to `Pratyush Kumar <https://github.com/pratyushkumar211>`__ for refactoring the file converter.


8.0.0 (2025-08-11)
------------------

* The data is now the reduced ``timezones-now`` dataset, which merges zones that agree on current timekeeping into about 90 zones instead of more than 440 (`discussion #323 <https://github.com/jannikmi/timezonefinder/discussions/323>`__).
* If you need the original zones, for example for localisation, compile the full dataset yourself with ``parse_data.sh``.


7.0.2 (2025-08-06)
------------------

* The ``tests`` package is no longer installed (issue #330).


7.0.1 (2025-07-24)
------------------

* Re-uploaded the release to add the source distribution missing from 7.0.0.
* Releases up to 3.4.2, the last to support Python 2.7, were deleted from PyPI to free space.


7.0.0 (2025-07-21)
------------------

Breaking changes:

* Renamed "boundary" to "bbox" and "polygon" to "boundary" in the API. Update calls that use the old names.

New features:

* Global functions ``timezone_at()``, ``timezone_at_land()``, ``unique_timezone_at()``, ``certain_timezone_at()`` and ``get_geometry()`` use a shared instance; see the documentation on thread safety.


6.6.3 (2025-07-21)
------------------

* With ``in_memory=True``, polygon arrays are now built once at startup.
* Added a data report to the documentation. Thanks to `ARYAN RAJ <https://github.com/a-ryanraj>`__ for the PR.


6.6.2 (2025-07-19)
------------------

* Fixed ``hole_registry.json`` missing from the distributions.

Contributions:

* Thanks to `theirix <https://github.com/theirix>`__ for adding integration tests.


6.6.1 (2025-07-18)
------------------

* Fixed the ``flatbuf`` module missing from the distributions.


6.6.0 (2025-07-17)
------------------

* The data is stored in a new FlatBuffers format in a single ``data`` folder. Regenerate custom compiled data.
* Dropped support for Python 3.8. Thanks to `ARYAN RAJ <https://github.com/a-ryanraj>`__ for the PR.
* Python 3.12 is supported.

Contributions:

* Thanks to `theirix <https://github.com/theirix>`__ for moving the project from ``poetry`` to ``uv``.


6.5.9 (2025-03-25)
------------------

* Updated the data to `2025b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2025b>`__. Thanks to `WestonReed <https://github.com/WestonReed>`__.


6.5.8 (2025-01-21)
------------------

* Updated the data to `2025a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2025a>`__.


6.5.7 (2024-12-02)
------------------

* Improved the handling of ``ValueError: not enough values to unpack`` (`issue #209 <https://github.com/jannikmi/timezonefinder/issues/209>`__).


6.5.6 (2024-12-02)
------------------

* Added musllinux wheels for Linux. Thanks to `Pxli9130 <https://github.com/Pxli9130>`__.


6.5.5 (2024-11-20)
------------------

* ``setuptools`` is now only a build dependency. Thanks to `Kristian Sloth Lauszus <https://github.com/Lauszus>`__.


6.5.4 (2024-10-22)
------------------

* Requires ``h3>4``. Thanks to `Greg Meyer <https://github.com/gmmeyer>`__.


6.5.3 (2024-09-16)
------------------

* Updated the data to `2024b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2024b>`__.


6.5.2 (2024-06-17)
------------------

* Added support for ``numpy>=2.0`` (issue #234).


6.5.1 (2024-06-14)
------------------

* Prebuilt wheels include the C extension. Thanks to `theirix <https://github.com/theirix>`__.


6.5.0 (2024-03-14)
------------------

* Updated the data to `2024a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2024a>`__.
* Relaxed dependency requirements.


6.4.1 (2024-02-08)
------------------

* Python 3.8 is supported again.


6.4.0 (2024-02-02)
------------------

* Python 3.12 is supported.
* Dropped official support for Python 3.8, because the optional ``numba`` dependency requires Python 3.9.


6.3.0 (2024-02-01)
------------------

* Updated the data to `2023d <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2023d>`__.

Contributions:

* Thanks to `Tyler Huntley <https://github.com/Ty1776>`__ for adding docstrings.


6.2.0 (2023-03-26)
------------------

* Updated the data to `2023b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2023b>`__.


6.1.10 (2023-03-22)
-------------------

* Added a ``pytz`` extra. Thanks to `ringsaturn <https://github.com/ringsaturn>`__ for PR #185.


6.1.9 (2022-12-06)
------------------

* Updated the data to `2022g <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2022g>`__.


6.1.8 (2022-11-25)
------------------

* Requires ``h3>=3.7.6,<4``, which supports Python 3.11.


6.1.7 (2022-11-20)
------------------

* Updated the data to `2022f <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2022f>`__.
* Dependencies are pinned more strictly.


6.1.6 (2022-10-30)
------------------

* Updated the data to `2022d <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2022d>`__.


6.1.5 (2022-10-25)
------------------

* Updated the data to `2022b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2022b>`__.
* C extension build failures are logged as warnings.


6.1.4 (2022-10-23)
------------------

* All dependency requirements, including optional ``numba``, are more permissive, so the latest NumPy can be installed (issue #162).


6.1.3 (2022-09-23)
------------------

* Fixed the package build failing with a broken ``cffi`` installation; the C extension is then skipped (issue #155).


6.1.2 (2022-09-13)
------------------

* Fixed ``pip install`` potentially breaking on mismatched ``cffi`` versions (issue #151).


6.1.1 (2022-08-18)
------------------

* Smaller installation: build scripts, changelog and similar files are no longer installed (issue #151).


6.1.0 (2022-08-15)
------------------

* Added a C implementation of the point-in-polygon test, built during installation where possible, which adds ``cffi`` as a dependency.
* ``numba`` is now optional and no longer recommended.


6.0.2 (2022-07-08)
------------------

* Requires ``numpy>=1.22`` (vulnerability fix).
* Supported Python versions are ``>=3.8,<3.11``.


6.0.1 (2022-05-20)
------------------

* Shipped ``py.typed``, so type checkers use the package's annotations. Thanks to `josteinl <https://github.com/josteinl>`__ and `navignaw <https://github.com/navignaw>`__ for PRs #131 and #138.


6.0.0 (2022-05-09)
------------------

Breaking changes:

* Shortcuts are now indexed with the new dependency `h3 <https://uber.github.io/h3-py/intro.html>`__. Regenerate custom compiled data.
* Removed ``closest_timezone_at()``; with ocean zones every point already lies in a zone.
* Python 3.7 or newer is required.
* Git release tags no longer start with ``v``.

Changed:

* Updated the data to `2021c <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2021c>`__. Zones may overlap; only the first match is returned.

Contributions:

* Thanks to `joshuadavidthomas <https://github.com/joshuadavidthomas>`__ for the initial GitHub Actions workflow.


5.2.0 (2021-02-09)
------------------

* Added ``unique_timezone_at()``, which returns the zone only if it is unique within the shortcut (issue #112).


5.1.1 (2021-02-03)
------------------

* Fixed ``get_geometry()`` for the last zone.


5.1.0 (2021-01-14)
------------------

* The command line interface can be called as ``timezonefinder`` and offers the newer query functions.


5.0.0 (2020-12-23)
------------------

Breaking changes:

* The data includes ocean timezones (``Etc/GMT±XX``) by default, so every point lies within a timezone.
* Use the new ``timezone_at_land()`` to get ``None`` for ocean points, as ``timezone_at()`` returned before.
* Deprecated ``certain_timezone_at()``, which with ocean data gives the same results as ``timezone_at()`` at a higher cost.


4.5.0 (2020-11-06)
------------------

* Updated the data to `2020d <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2020d>`__.
* Fixed the handling of the output destination in ``file_converter.py`` (issue #107).


4.4.1 (2020-08-04)
------------------

* Fixed the handling of longitude 180, which equals -180 and not 0.


4.4.0 (2020-05-14)
------------------

* Added the class ``TimezoneFinderL``, which uses only the shortcuts and no polygon data.
* Added type hints and API documentation.
* Added ``parse_data.sh`` for downloading the latest timezone data, also with oceans.
* ``file_converter.py`` accepts input and output directories as arguments.


4.3.1 (2020-04-29)
------------------

* Fixed the wrong ``timezone_names.json`` being included in the build (issue #99).
* Wheels are specific to Python 3.6, 3.7 and 3.8.


4.3.0 (2020-04-28)
------------------

* Updated the data to `2020a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2020a>`__.
* Added an extra for installing Numba.
* Declared minimum versions for Python and the dependencies.


4.2.0 (2019-12-15)
------------------

* The location of the data files can be specified, for example to use your own compiled data.
* ``importlib_resources`` is no longer required.
* Added the documentation at https://timezonefinder.readthedocs.io/.


4.1.0 (2019-07-07)
------------------

* Updated the data to `2019b <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2019b>`__.


4.0.3 (2019-06-23)
------------------

* No user-facing changes.


4.0.2 (2019-04-01)
------------------

* Updated the data to `2019a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2019a>`__.


4.0.1 (2019-03-12)
------------------

* Fixed a dependency missing from ``setup.py`` (issue #77).


4.0.0 (2019-03-12)
------------------

Breaking changes:

* Dropped Python 2 support; ``six`` is no longer required (issue #72).

New features:

* Added the ``in_memory`` mode. Thanks to `sefiotonomo <https://github.com/sefiotonomo>`__ for PR #75.

Bug fixes:

* Fixed Numba support on Python 3 (issue #74).


3.4.2 (2019-01-15)
------------------

* Fixed Numba support on Python 2.7 (issue #70).


3.4.1 (2019-01-13)
------------------

* No user-facing changes.


3.4.0 (2019-01-06)
------------------

* Updated the data to `2018i <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2018i>`__.


3.3.0 (2018-11-17)
------------------

* Updated the data to `2018g <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2018g>`__.


3.2.1 (2018-10-30)
------------------

* ``importlib_resources`` is now required, which fixes the automatic Conda build.


3.2.0 (2018-10-23)
------------------

* ``kwargs_only`` is no longer required, which enables Conda Forge builds (issue #63).
* Fixed an integer overflow with ``numpy.int32`` (issue #62).


3.1.0 (2018-09-27)
------------------

* Fixed a typo in ``requirements.txt``.


3.0.2 (2018-09-26)
------------------

* `kwargs_only <https://github.com/adamchainz/kwargs-only>`__ is now required.
* ``timezone_at()`` and ``certain_timezone_at()`` no longer have default arguments.
* ``six`` is now listed as a dependency in ``setup.py`` (issue #61).


3.0.1 (2018-05-30)
------------------

* Fixed the readme not rendering on PyPI (issue #58).


3.0.0 (2018-05-17)
------------------

* ``six`` is now required.
* Updated the data to `2018d <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2018d>`__.
* Fixed shortcuts being out of bounds for extreme coordinates (issue #52).
* The command line can choose between ``timezone_at()`` and ``certain_timezone_at()`` with ``-f``.
* Timezone names are stored in a JSON file.


2.1.2 (2017-11-20)
------------------

* Fixed a possibly uninitialized variable in ``closest_timezone_at()``.


2.1.1 (2017-11-20)
------------------

* Updated the data to `2017c <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2017c>`__.


2.1.0 (2017-05-19)
------------------

* Updated the data to `2017a <https://github.com/evansiroky/timezone-boundary-builder/releases/tag/2017a>`__. The new OpenStreetMap-based data is about 40 MB larger and replaces ``tz_world``.
* The polygons now include large parts of the sea, so ``closest_timezone_at()`` results are of little meaning.
* ``timezonefinderL`` is no longer updated.


2.0.1 (2017-04-08)
------------------

* Fixed data files missing from the 2.0.0 package.


2.0.0 (2017-04-07)
------------------

* A separate package, `timezonefinderL <https://github.com/jannikmi/timezonefinderL>`__, offers simplified data that is smaller and faster but less accurate at shorelines; this package keeps the detailed data.
* Added ``get_geometry()`` for querying the geometry of a timezone.
* The data is split into several binary files.
* ``timezonefinder`` can be called as a script.


1.5.7 (2016-07-21)
------------------

* API break: all functions take keyword arguments only, to prevent swapping ``lng`` and ``lat``.


1.5.6 (2016-06-16)
------------------

* The data is stored little-endian.
* Proximity functions gained ``exact_computation``, ``return_distances`` and ``force_evaluation``.


1.5.5 (2016-06-03)
------------------

* Updated to version 2016d of the `tz world data`_.
* Holes in timezone polygons are now handled.


1.5.4 (2016-04-26)
------------------

* Updated to version 2016b of the `tz world data`_.


1.5.3 (2016-04-23)
------------------

* Coordinates are stored as 32-bit integers, roughly halving the data size.


1.5.2 (2016-04-20)
------------------

* Added Python 2.7.6 support.


1.5.1 (2016-04-18)
------------------

* Added Python 2.7.8+ support.


1.5.0 (2016-04-12)
------------------

* Numba is used automatically when installed; ``TimezoneFinder.using_numba()`` reports whether it is.


1.4.0 (2016-04-07)
------------------

* Added ``file_converter.py`` for compiling the data from ``pytzwhere``'s CSV file.

.. _tz world data: <http://efele.net/maps/tz/world/>
