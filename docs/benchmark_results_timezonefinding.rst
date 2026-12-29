

Timezone Finding Performance Benchmark
======================================


**~736ns per lookup, ~1.36M/s** - ``TimezoneFinder.timezone_at()`` over uniformly random query points in memory, the workload closest to a real query mix.

This page describes one point-in-polygon implementation. The other two are measured against it in :doc:`benchmark_results_acceleration_paths` - which is where the ranking between them is stated, since it is a measurement that moves and a claim repeated in prose would not.

*Measured on Linux x86_64, Intel(R) Xeon(R) 6973P-C @ 4.0991 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.* This is the configuration continuous integration tracks - what a plain ``pip install timezonefinder`` gives you. See :doc:`benchmarking_methodology`.

Continuous integration records the ``min`` estimator for these rows: ``TimezoneFinder.timezone_at() - ambiguous-shortcut points, in-memory``, ``TimezoneFinder.timezone_at() - random points, in-memory``, ``TimezoneFinder.timezone_at() - unique-shortcut points, in-memory``, ``TimezoneFinder.timezone_ids_at() - ambiguous-shortcut points, file-based``, ``TimezoneFinder.timezone_ids_at() - random points, file-based``, ``TimezoneFinder.timezone_ids_at() - unique-shortcut points, file-based``, ``TimezoneFinder.timezone_names_at() - ambiguous-shortcut points, file-based``, ``TimezoneFinder.timezone_names_at() - random points, file-based``, ``TimezoneFinder.timezone_names_at() - unique-shortcut points, file-based``. This published table leads with ``Mean`` and includes the full suite, so its values answer a different question from the trend chart.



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

Each benchmark times one pass over 2,500 fixed, committed query points (see benchmarks/conftest.py). Mean/Median/StdDev/Min/Max below are for the full 2,500-query batch; Time/Query and Throughput divide and scale that out to a per-query figure.



In-Memory Mode
~~~~~~~~~~~~~~




TimezoneFinder.timezone_at()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 36 7 7 7 7 7 7 11 11

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - ambiguous-shortcut points, in-memory
     - 8.80ms
     - 8.75ms
     - 144µs
     - 8.68ms
     - 9.23ms
     - 15
     - 3.52µs
     - 284k/s
   * - on-land points, in-memory
     - 2.41ms
     - 2.37ms
     - 130µs
     - 2.28ms
     - 2.68ms
     - 15
     - 964ns
     - 1.04M/s
   * - random points, in-memory
     - 1.84ms
     - 1.84ms
     - 28.1µs
     - 1.81ms
     - 1.92ms
     - 15
     - 736ns
     - 1.36M/s
   * - unique-shortcut points, in-memory
     - 1.52ms
     - 1.51ms
     - 9.89µs
     - 1.50ms
     - 1.54ms
     - 15
     - 606ns
     - 1.65M/s




TimezoneFinder.timezone_at_land()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 18 9 9 9 9 9 9 14 14

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - in-memory
     - 2.52ms
     - 2.51ms
     - 20.4µs
     - 2.48ms
     - 2.55ms
     - 15
     - 1.01µs
     - 994k/s




File-Based Mode
~~~~~~~~~~~~~~~




TimezoneFinder.timezone_at()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 42 6 6 6 6 6 6 11 11

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - ambiguous-shortcut points, file-based
     - 8.82ms
     - 8.80ms
     - 118µs
     - 8.69ms
     - 9.15ms
     - 15
     - 3.53µs
     - 283k/s
   * - on-land points, file-based
     - 2.32ms
     - 2.32ms
     - 25.7µs
     - 2.29ms
     - 2.38ms
     - 15
     - 930ns
     - 1.08M/s
   * - random points, file-based
     - 1.84ms
     - 1.83ms
     - 23.2µs
     - 1.81ms
     - 1.88ms
     - 15
     - 734ns
     - 1.36M/s
   * - unique-shortcut points, file-based
     - 1.51ms
     - 1.50ms
     - 9.03µs
     - 1.49ms
     - 1.52ms
     - 15
     - 602ns
     - 1.66M/s




TimezoneFinder.timezone_at_land()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 18 9 9 9 9 9 9 14 14

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - file-based
     - 2.54ms
     - 2.53ms
     - 23.9µs
     - 2.50ms
     - 2.58ms
     - 15
     - 1.01µs
     - 985k/s




TimezoneFinder.timezone_ids_at()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 42 6 6 6 6 6 6 11 11

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - ambiguous-shortcut points, file-based
     - 7.09ms
     - 7.06ms
     - 79.9µs
     - 7.03ms
     - 7.36ms
     - 15
     - 2.84µs
     - 353k/s
   * - random points, file-based
     - 367µs
     - 353µs
     - 33.6µs
     - 337µs
     - 463µs
     - 15
     - 147ns
     - 6.82M/s
   * - unique-shortcut points, file-based
     - 53.8µs
     - 48.1µs
     - 11.5µs
     - 47.1µs
     - 90.6µs
     - 15
     - 21.5ns
     - 46.5M/s




TimezoneFinder.timezone_names_at()
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 42 6 6 6 6 6 6 11 11

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - ambiguous-shortcut points, file-based
     - 7.16ms
     - 7.16ms
     - 52.8µs
     - 7.10ms
     - 7.31ms
     - 15
     - 2.86µs
     - 349k/s
   * - random points, file-based
     - 374µs
     - 370µs
     - 19.1µs
     - 353µs
     - 427µs
     - 15
     - 150ns
     - 6.69M/s
   * - unique-shortcut points, file-based
     - 66.8µs
     - 63.6µs
     - 7.81µs
     - 61.7µs
     - 91.1µs
     - 15
     - 26.7ns
     - 37.4M/s




TimezoneFinderL (heuristic-only)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


.. note::

   TimezoneFinderL does not support in-memory mode; shortcuts are always loaded from disk.



TimezoneFinderL.timezone_at() (ambiguous-shortcut points)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 18 9 9 9 9 9 9 14 14

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Time/Query
     - Throughput
   * - -
     - 3.11ms
     - 3.10ms
     - 27.3µs
     - 3.06ms
     - 3.16ms
     - 15
     - 1.24µs
     - 805k/s




Performance Summary
~~~~~~~~~~~~~~~~~~~


**In-memory vs file-based** (``TimezoneFinder.timezone_at()``):

* Random points: **file-based** and **in-memory** perform about the same (1.84ms vs 1.84ms, 0.2% difference)

* On-land points: **file-based** is 4% faster (1.04x) than **in-memory** (2.32ms vs 2.41ms)

* Unique-shortcut points: **file-based** and **in-memory** perform about the same (1.51ms vs 1.52ms, 0.7% difference)

* Ambiguous-shortcut points: **in-memory** and **file-based** perform about the same (8.80ms vs 8.82ms, 0.3% difference)

* TimezoneFinder.timezone_at_land(): **in-memory** and **file-based** perform about the same (2.52ms vs 2.54ms, 0.8% difference)

**Scalar vs batch lookups** (file-based):

* Random points, ids: **TimezoneFinder.timezone_ids_at()** is 401% faster (5.01x) than **TimezoneFinder.timezone_at()** (367µs vs 1.84ms)

* Random points, names: **TimezoneFinder.timezone_names_at()** is 391% faster (4.91x) than **TimezoneFinder.timezone_at()** (374µs vs 1.84ms)

* Unique-shortcut points, ids: **TimezoneFinder.timezone_ids_at()** is 2698% faster (28.0x) than **TimezoneFinder.timezone_at()** (53.8µs vs 1.51ms)

* Unique-shortcut points, names: **TimezoneFinder.timezone_names_at()** is 2155% faster (22.6x) than **TimezoneFinder.timezone_at()** (66.8µs vs 1.51ms)

* Ambiguous-shortcut points, ids: **TimezoneFinder.timezone_ids_at()** is 24% faster (1.24x) than **TimezoneFinder.timezone_at()** (7.09ms vs 8.82ms)

* Ambiguous-shortcut points, names: **TimezoneFinder.timezone_names_at()** is 23% faster (1.23x) than **TimezoneFinder.timezone_at()** (7.16ms vs 8.82ms)

* Ambiguous-shortcut points are 5.8x slower than unique-shortcut points (in-memory): a unique shortcut resolves directly from the index, while an ambiguous one falls through to the full point-in-polygon check.

* Overall: fastest is **TimezoneFinder.timezone_ids_at() - unique-shortcut points, file-based** (53.8µs), slowest is **TimezoneFinder.timezone_at() - ambiguous-shortcut points, file-based** (8.82ms) - 16298% faster (164x)



Per-Query Latency Distribution
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


Every table above times one pass over a whole batch of points, so it says what a workload costs on average. This one times each query on its own, in the default memory-mapped mode, and reports the distribution: the slowest queries in this package cost tens of times the median, because a point falling in a very large boundary polygon is answered by one ray cast across that whole ring. A batch mean cannot show that, which is why both are published (``scripts/measure_query_latency.py``, ``make latency``).

5,000 queries per point class, each keeping its fastest of 3 passes.


.. list-table::
   :header-rows: 1
   :widths: 40 10 10 10 10 10 10

   * - Point class
     - p50
     - p90
     - p99
     - p99.9
     - mean
     - max
   * - random points
     - 636ns
     - 845ns
     - 4.12µs
     - 5.75µs
     - 782ns
     - 8.66µs
   * - on-land points
     - 666ns
     - 1.02µs
     - 4.43µs
     - 5.84µs
     - 990ns
     - 7.75µs
   * - unique-shortcut points
     - 630ns
     - 711ns
     - 905ns
     - 969ns
     - 647ns
     - 1.04µs
   * - ambiguous-shortcut points
     - 3.61µs
     - 4.42µs
     - 5.96µs
     - 7.76µs
     - 3.64µs
     - 9.86µs
