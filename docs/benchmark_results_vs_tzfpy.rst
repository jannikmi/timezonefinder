

Speed and Startup against tzfpy
===============================


**~726ns per lookup here against ~172ns for tzfpy 2.2.0** - 4.22x slower, over uniformly random query points answered by both packages in the same process on the same machine. That gap is what full-resolution boundary polygons cost; :doc:`alternatives` is where the trade is argued rather than measured.

**For bulk lookups, ~141ns per point here against ~68.3ns for tzfpy** - 2.06x slower, the same 2,500 points answered by one ``timezone_names_at()`` call and one ``get_tz_batch()`` call. See *Bulk Lookups* below, and :doc:`benchmark_results_batch_break_even` for the batch size from which batching pays here.

*Measured on Linux x86_64, Intel(R) Xeon(R) 6973P-C @ 4.0991 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.* This is the configuration continuous integration tracks - what a plain ``pip install timezonefinder`` gives you. See :doc:`benchmarking_methodology`.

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
     - 172ns
     - 726ns
     - 622ns
     - 4.22x slower
   * - on-land points
     - 189ns
     - 928ns
     - 697ns
     - 4.92x slower
   * - unique-shortcut points
     - 132ns
     - 600ns
     - 598ns
     - 4.56x slower
   * - ambiguous-shortcut points
     - 666ns
     - 3.48µs
     - 1.24µs
     - 5.22x slower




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
     - 68.3ns
     - 141ns
     - 2.06x slower
   * - on-land points
     - 103ns
     - 298ns
     - 2.89x slower
   * - unique-shortcut points
     - 52.9ns
     - 25.0ns
     - 2.11x faster
   * - ambiguous-shortcut points
     - 591ns
     - 2.76µs
     - 4.66x slower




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
     - 9.02ms
     - 8.88ms
     - 506µs
     - 8.69ms
     - 12.9ms
     - 100
     - 3.48µs
     - 288k/s
   * - on-land points
     - 2.37ms
     - 2.36ms
     - 34.3µs
     - 2.32ms
     - 2.53ms
     - 100
     - 928ns
     - 1.08M/s
   * - random points
     - 1.89ms
     - 1.85ms
     - 148µs
     - 1.82ms
     - 3.05ms
     - 100
     - 726ns
     - 1.38M/s
   * - unique-shortcut points
     - 1.56ms
     - 1.53ms
     - 65.3µs
     - 1.50ms
     - 1.86ms
     - 100
     - 600ns
     - 1.67M/s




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
     - 7.45ms
     - 7.16ms
     - 564µs
     - 6.89ms
     - 9.01ms
     - 100
     - 2.76µs
     - 363k/s
   * - on-land points
     - 778µs
     - 774µs
     - 25.4µs
     - 745µs
     - 906µs
     - 100
     - 298ns
     - 3.36M/s
   * - random points
     - 368µs
     - 366µs
     - 14.4µs
     - 352µs
     - 445µs
     - 100
     - 141ns
     - 7.11M/s
   * - unique-shortcut points
     - 64.9µs
     - 63.4µs
     - 4.68µs
     - 62.6µs
     - 92.0µs
     - 100
     - 25.0ns
     - 40.0M/s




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
     - 3.14ms
     - 3.13ms
     - 35.9µs
     - 3.09ms
     - 3.38ms
     - 100
     - 1.24µs
     - 808k/s
   * - on-land points
     - 1.80ms
     - 1.80ms
     - 32.5µs
     - 1.74ms
     - 1.97ms
     - 100
     - 697ns
     - 1.43M/s
   * - random points
     - 1.59ms
     - 1.58ms
     - 53.6µs
     - 1.56ms
     - 1.95ms
     - 100
     - 622ns
     - 1.61M/s
   * - unique-shortcut points
     - 1.53ms
     - 1.52ms
     - 16.2µs
     - 1.50ms
     - 1.60ms
     - 100
     - 598ns
     - 1.67M/s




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
     - 1.71ms
     - 1.70ms
     - 62.9µs
     - 1.67ms
     - 2.17ms
     - 100
     - 666ns
     - 1.50M/s
   * - on-land points
     - 530µs
     - 546µs
     - 40.5µs
     - 472µs
     - 621µs
     - 100
     - 189ns
     - 5.30M/s
   * - random points
     - 457µs
     - 449µs
     - 24.7µs
     - 431µs
     - 595µs
     - 100
     - 172ns
     - 5.80M/s
   * - unique-shortcut points
     - 341µs
     - 338µs
     - 9.73µs
     - 329µs
     - 389µs
     - 100
     - 132ns
     - 7.60M/s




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
     - 1.51ms
     - 1.50ms
     - 61.4µs
     - 1.48ms
     - 1.93ms
     - 100
     - 591ns
     - 1.69M/s
   * - on-land points
     - 274µs
     - 269µs
     - 17.0µs
     - 258µs
     - 407µs
     - 100
     - 103ns
     - 9.68M/s
   * - random points
     - 181µs
     - 176µs
     - 13.0µs
     - 171µs
     - 270µs
     - 100
     - 68.3ns
     - 14.6M/s
   * - unique-shortcut points
     - 140µs
     - 137µs
     - 9.11µs
     - 132µs
     - 188µs
     - 100
     - 52.9ns
     - 18.9M/s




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
     - 17.2ms
     - 17.1ms
     - 417µs
     - 16.9ms
     - 18.9ms
     - 20
   * - timezonefinder, file-based
     - 129ms
     - 127ms
     - 5.60ms
     - 125ms
     - 143ms
     - 20
   * - timezonefinder, in-memory
     - 142ms
     - 141ms
     - 5.91ms
     - 136ms
     - 153ms
     - 20
   * - TimezoneFinderL
     - 120ms
     - 117ms
     - 6.70ms
     - 113ms
     - 133ms
     - 20
   * - tzfpy
     - 52.2ms
     - 52.0ms
     - 847µs
     - 51.0ms
     - 53.9ms
     - 20


Net of that baseline:

* **tzfpy**: 34.1ms to a first answer

* **TimezoneFinderL**: 96.4ms to a first answer

* **timezonefinder, file-based**: 108ms to a first answer

* **timezonefinder, in-memory**: 119ms to a first answer



What This Page Does Not Measure
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


* **Accuracy.** This page times the two packages, not their answers. On uniformly drawn points they agree; near a border they differ, because tzfpy's simplified polygons move it, and :doc:`border_accuracy_vs_tzfpy` measures how often by distance from the border.

* **Memory footprint and distribution size.** :doc:`benchmark_results_memory` measures this package only: the harness behind it (``scripts/measure_memory.py``) constructs finders from this repository and has no tzfpy configuration.

* **Any other machine.** One CPU, one Python build, one acceleration path, all named above. The *ratio* survives a change of machine far better than the absolute numbers do, but neither is a promise - see :doc:`benchmarking_methodology`.
