

Speed and Startup against tzfpy
===============================


**~966ns per lookup here against ~167ns for tzfpy 2.2.0** - 5.77x slower, over uniformly random query points answered by both packages in the same process on the same machine. That gap is what full-resolution boundary polygons cost; :doc:`alternatives` is where the trade is argued rather than measured.

**For bulk lookups, ~167ns per point here against ~65.3ns for tzfpy** - 2.56x slower, the same 2,500 points answered by one ``timezone_names_at()`` call and one ``get_tz_batch()`` call. See *Bulk Lookups* below, and :doc:`benchmark_results_batch_break_even` for the batch size from which batching pays here.

*Measured on Linux x86_64, AMD EPYC 9V74 80-Core Processor @ 3.6977 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.* This is the configuration continuous integration tracks - what a plain ``pip install timezonefinder`` gives you. See :doc:`benchmarking_methodology`.

Continuous integration tracks none of the rows on this page. This published table leads with ``Mean`` and belongs to the full on-demand suite, while the trend chart records the ``min`` estimator for the smaller ``benchmark_core`` subset.



System Status
-------------




Python Environment
~~~~~~~~~~~~~~~~~~


**Python Version**: 3.13.18 (CPython)

**NumPy Version**: 2.5.2

**Platform**: Linux x86_64



TimezoneFinder Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~~~


**C Implementation Available**: True

**Numba JIT Available**: False



Performance Optimizations
~~~~~~~~~~~~~~~~~~~~~~~~~


* ✓ Compiled C extension for point-in-polygon operations

* ✗ Numba JIT compilation not available



Benchmark Input Provenance
~~~~~~~~~~~~~~~~~~~~~~~~~~


**Fixture Version**: 5

**Timezone Data Version**: 2026f



Benchmark Configuration
~~~~~~~~~~~~~~~~~~~~~~~


**Benchmark Source**: pytest-benchmark

**Batch Size**: 2,500

**Tzfpy Version**: 2.2.0

Both packages answer the **same committed query points** (see benchmarks/conftest.py) in the same process, so the ratios below are a measurement rather than two figures from two machines set side by side. Each is called through its own API - ``timezone_at(lng=, lat=)`` and ``get_tz(lng, lat)`` - with no adapter frame on either side, which at these per-query times would itself be worth tens of percent.

.. note::

   The two packages are not answering quite the same question. This one stores the boundary polygons exactly as the source dataset provides them; tzfpy simplifies them. ``TimezoneFinderL`` is measured alongside as the closest thing in this package to the same bargain - it answers from the shortcut index alone and does not read polygon data at all. A speed ratio between different accuracy classes is a price, not a verdict.



Lookup Throughput
~~~~~~~~~~~~~~~~~


Per-query time, derived from one pass over 2,500 points. The last column states this package against tzfpy, computed from these measurements at render time rather than asserted.

Every figure in this section is the **min** over the measured rounds, not the mean - the estimator this project tracks everywhere, and the only fair one here. Both packages run the identical batch every round, so a slow round is the machine rather than the library; and because tzfpy's rounds are the shorter ones, that noise lands on its mean hardest. Scoring a competitor on the estimator that flatters this package would not be a measurement. The mean, median and spread of every round are in the full statistics below.


.. list-table::
   :header-rows: 1
   :widths: 20 11 32 23 14

   * - Query points
     - tzfpy.get_tz()
     - TimezoneFinder.timezone_at() (in-memory)
     - TimezoneFinderL.timezone_at()
     - vs tzfpy.get_tz()
   * - random points
     - 167ns
     - 966ns
     - 813ns
     - 5.77x slower
   * - on-land points
     - 194ns
     - 1.17µs
     - 891ns
     - 6.04x slower
   * - unique-shortcut points
     - 147ns
     - 769ns
     - 762ns
     - 5.23x slower
   * - ambiguous-shortcut points
     - 641ns
     - 4.40µs
     - 1.62µs
     - 6.86x slower




Bulk Lookups
~~~~~~~~~~~~


The same 2,500 points, answered by one call per pass instead of a loop: each package's own API for answering many points at once, ``timezone_names_at()`` here and ``get_tz_batch()`` in tzfpy. Both return a list of zone names and are passed the same ready ``float64`` arrays; converting Python lists costs extra. Batching pays here only above a few dozen points per call and depends on the batch size: :doc:`benchmark_results_batch_break_even`.


.. list-table::
   :header-rows: 1
   :widths: 18 23 42 17

   * - Query points
     - tzfpy.get_tz_batch(), per point
     - TimezoneFinder.timezone_names_at() (in-memory), per point
     - vs tzfpy.get_tz_batch()
   * - random points
     - 65.3ns
     - 167ns
     - 2.56x slower
   * - on-land points
     - 86.7ns
     - 352ns
     - 4.06x slower
   * - unique-shortcut points
     - 55.2ns
     - 29.0ns
     - 1.90x faster
   * - ambiguous-shortcut points
     - 556ns
     - 3.18µs
     - 5.73x slower




Full Statistics
~~~~~~~~~~~~~~~




TimezoneFinder.timezone_at() (in-memory)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 30 6 6 6 6 6 6 17 17

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query (min)
     - Throughput (min)
   * - ambiguous-shortcut points
     - 11.9ms
     - 11.8ms
     - 714µs
     - 11.0ms
     - 17.0ms
     - 100
     - 4.40µs
     - 228k/s
   * - on-land points
     - 2.98ms
     - 2.97ms
     - 28.7µs
     - 2.93ms
     - 3.07ms
     - 100
     - 1.17µs
     - 855k/s
   * - random points
     - 2.49ms
     - 2.46ms
     - 96.3µs
     - 2.42ms
     - 3.01ms
     - 100
     - 966ns
     - 1.04M/s
   * - unique-shortcut points
     - 2.01ms
     - 1.94ms
     - 258µs
     - 1.92ms
     - 3.24ms
     - 100
     - 769ns
     - 1.30M/s




TimezoneFinder.timezone_names_at() (in-memory)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 30 6 6 6 6 6 6 17 17

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query (min)
     - Throughput (min)
   * - ambiguous-shortcut points
     - 8.52ms
     - 8.51ms
     - 383µs
     - 7.95ms
     - 9.70ms
     - 100
     - 3.18µs
     - 314k/s
   * - on-land points
     - 914µs
     - 909µs
     - 23.3µs
     - 881µs
     - 1.06ms
     - 100
     - 352ns
     - 2.84M/s
   * - random points
     - 437µs
     - 433µs
     - 17.1µs
     - 419µs
     - 557µs
     - 100
     - 167ns
     - 5.97M/s
   * - unique-shortcut points
     - 75.8µs
     - 74.2µs
     - 4.97µs
     - 72.6µs
     - 103µs
     - 100
     - 29.0ns
     - 34.4M/s




TimezoneFinderL.timezone_at()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 30 6 6 6 6 6 6 17 17

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query (min)
     - Throughput (min)
   * - ambiguous-shortcut points
     - 4.20ms
     - 4.11ms
     - 489µs
     - 4.06ms
     - 7.91ms
     - 100
     - 1.62µs
     - 616k/s
   * - on-land points
     - 2.25ms
     - 2.25ms
     - 26.0µs
     - 2.23ms
     - 2.41ms
     - 100
     - 891ns
     - 1.12M/s
   * - random points
     - 2.06ms
     - 2.05ms
     - 17.5µs
     - 2.03ms
     - 2.13ms
     - 100
     - 813ns
     - 1.23M/s
   * - unique-shortcut points
     - 1.94ms
     - 1.93ms
     - 103µs
     - 1.91ms
     - 2.95ms
     - 100
     - 762ns
     - 1.31M/s




tzfpy.get_tz()
^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 30 6 6 6 6 6 6 17 17

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query (min)
     - Throughput (min)
   * - ambiguous-shortcut points
     - 1.72ms
     - 1.68ms
     - 145µs
     - 1.60ms
     - 2.76ms
     - 100
     - 641ns
     - 1.56M/s
   * - on-land points
     - 519µs
     - 509µs
     - 30.2µs
     - 484µs
     - 677µs
     - 100
     - 194ns
     - 5.16M/s
   * - random points
     - 453µs
     - 442µs
     - 32.6µs
     - 419µs
     - 643µs
     - 100
     - 167ns
     - 5.97M/s
   * - unique-shortcut points
     - 391µs
     - 385µs
     - 19.9µs
     - 367µs
     - 458µs
     - 100
     - 147ns
     - 6.81M/s




tzfpy.get_tz_batch()
^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 30 6 6 6 6 6 6 17 17

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query (min)
     - Throughput (min)
   * - ambiguous-shortcut points
     - 1.52ms
     - 1.51ms
     - 95.1µs
     - 1.39ms
     - 1.90ms
     - 100
     - 556ns
     - 1.80M/s
   * - on-land points
     - 239µs
     - 224µs
     - 46.8µs
     - 217µs
     - 567µs
     - 100
     - 86.7ns
     - 11.5M/s
   * - random points
     - 183µs
     - 168µs
     - 45.5µs
     - 163µs
     - 507µs
     - 100
     - 65.3ns
     - 15.3M/s
   * - unique-shortcut points
     - 144µs
     - 140µs
     - 8.96µs
     - 138µs
     - 204µs
     - 100
     - 55.2ns
     - 18.1M/s




Time to First Answer
~~~~~~~~~~~~~~~~~~~~


Wall clock of a fresh ``python -c`` that imports one package and answers exactly one lookup. This is the honest form of a *startup time* row, because the two packages spend that time in completely different places: this one imports NumPy and builds its index when a finder is constructed, while tzfpy imports in about a millisecond and deserialises its index inside the **first query**. Timing construction alone would score the second as free.

Every row includes interpreter startup, which the baseline row measures on its own. Process launch has a floor and a long, noisy tail, so the bullets below are again the **min** over the rounds; the mean of a row here can sit tens of percent above its own median, and reading a ranking off it would be reading the scheduler.


.. list-table::
   :header-rows: 1
   :widths: 40 10 10 10 10 10 10

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
   * - bare interpreter (baseline)
     - 24.0ms
     - 23.8ms
     - 628µs
     - 23.3ms
     - 25.6ms
     - 20
   * - timezonefinder, file-based
     - 175ms
     - 176ms
     - 2.67ms
     - 168ms
     - 179ms
     - 20
   * - timezonefinder, in-memory
     - 180ms
     - 180ms
     - 1.92ms
     - 176ms
     - 182ms
     - 20
   * - TimezoneFinderL
     - 156ms
     - 157ms
     - 3.02ms
     - 147ms
     - 159ms
     - 20
   * - tzfpy
     - 63.9ms
     - 63.9ms
     - 765µs
     - 62.9ms
     - 66.8ms
     - 20


Net of that baseline:

* **tzfpy**: 39.6ms to a first answer

* **TimezoneFinderL**: 124ms to a first answer

* **timezonefinder, file-based**: 145ms to a first answer

* **timezonefinder, in-memory**: 153ms to a first answer



What This Page Does Not Measure
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


* **Accuracy.** This page times the two packages, not their answers. On uniformly drawn points they agree; near a border they differ, because tzfpy's simplified polygons move it, and :doc:`border_accuracy_vs_tzfpy` measures how often by distance from the border.

* **Memory footprint and distribution size.** :doc:`benchmark_results_memory` measures this package only: the harness behind it (``scripts/measure_memory.py``) constructs finders from this repository and has no tzfpy configuration.

* **Any other machine.** One CPU, one Python build, one acceleration path, all named above. The *ratio* survives a change of machine far better than the absolute numbers do, but neither is a promise - see :doc:`benchmarking_methodology`.
