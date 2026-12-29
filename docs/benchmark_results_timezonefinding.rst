

Timezone Finding Performance Benchmark
======================================


**~970ns per lookup, ~1.03M/s** - ``TimezoneFinder.timezone_at()`` over uniformly random query points in memory, the workload closest to a real query mix.

This page describes one point-in-polygon implementation. The other two are measured against it in :doc:`benchmark_results_acceleration_paths` - which is where the ranking between them is stated, since it is a measurement that moves and a claim repeated in prose would not.

*Measured on Linux x86_64, AMD EPYC 9V74 80-Core Processor @ 3.6977 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.* This is the configuration continuous integration tracks - what a plain ``pip install timezonefinder`` gives you. See :doc:`benchmarking_methodology`.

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
     - 12.0ms
     - 12.1ms
     - 237µs
     - 11.7ms
     - 12.4ms
     - 15
     - 4.81µs
     - 208k/s
   * - on-land points, in-memory
     - 3.09ms
     - 3.07ms
     - 45.0µs
     - 3.04ms
     - 3.22ms
     - 15
     - 1.24µs
     - 809k/s
   * - random points, in-memory
     - 2.43ms
     - 2.40ms
     - 82.2µs
     - 2.37ms
     - 2.70ms
     - 15
     - 970ns
     - 1.03M/s
   * - unique-shortcut points, in-memory
     - 1.93ms
     - 1.93ms
     - 14.7µs
     - 1.91ms
     - 1.96ms
     - 15
     - 771ns
     - 1.30M/s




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
     - 3.34ms
     - 3.33ms
     - 52.0µs
     - 3.29ms
     - 3.51ms
     - 15
     - 1.34µs
     - 749k/s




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
     - 12.1ms
     - 12.2ms
     - 189µs
     - 11.6ms
     - 12.4ms
     - 15
     - 4.84µs
     - 207k/s
   * - on-land points, file-based
     - 3.51ms
     - 3.08ms
     - 783µs
     - 2.95ms
     - 4.93ms
     - 15
     - 1.40µs
     - 713k/s
   * - random points, file-based
     - 2.45ms
     - 2.42ms
     - 56.0µs
     - 2.39ms
     - 2.61ms
     - 15
     - 978ns
     - 1.02M/s
   * - unique-shortcut points, file-based
     - 1.94ms
     - 1.93ms
     - 26.9µs
     - 1.90ms
     - 1.99ms
     - 15
     - 774ns
     - 1.29M/s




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
     - 3.40ms
     - 3.37ms
     - 91.5µs
     - 3.29ms
     - 3.61ms
     - 15
     - 1.36µs
     - 736k/s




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
     - 9.61ms
     - 9.56ms
     - 179µs
     - 9.39ms
     - 9.99ms
     - 15
     - 3.84µs
     - 260k/s
   * - random points, file-based
     - 451µs
     - 444µs
     - 29.7µs
     - 416µs
     - 532µs
     - 15
     - 181ns
     - 5.54M/s
   * - unique-shortcut points, file-based
     - 57.2µs
     - 54.0µs
     - 7.59µs
     - 53.2µs
     - 80.3µs
     - 15
     - 22.9ns
     - 43.7M/s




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
     - 10.1ms
     - 10.1ms
     - 407µs
     - 9.72ms
     - 11.4ms
     - 15
     - 4.05µs
     - 247k/s
   * - random points, file-based
     - 468µs
     - 467µs
     - 26.2µs
     - 439µs
     - 535µs
     - 15
     - 187ns
     - 5.34M/s
   * - unique-shortcut points, file-based
     - 87.7µs
     - 78.7µs
     - 13.8µs
     - 76.8µs
     - 118µs
     - 15
     - 35.1ns
     - 28.5M/s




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
     - 4.22ms
     - 4.16ms
     - 162µs
     - 4.10ms
     - 4.71ms
     - 15
     - 1.69µs
     - 593k/s




Performance Summary
~~~~~~~~~~~~~~~~~~~


**In-memory vs file-based** (``TimezoneFinder.timezone_at()``):

* Random points: **in-memory** and **file-based** perform about the same (2.43ms vs 2.45ms, 0.8% difference)

* On-land points: **in-memory** is 14% faster (1.14x) than **file-based** (3.09ms vs 3.51ms)

* Unique-shortcut points: **in-memory** and **file-based** perform about the same (1.93ms vs 1.94ms, 0.4% difference)

* Ambiguous-shortcut points: **in-memory** and **file-based** perform about the same (12.0ms vs 12.1ms, 0.6% difference)

* TimezoneFinder.timezone_at_land(): **in-memory** and **file-based** perform about the same (3.34ms vs 3.40ms, 1.8% difference)

**Scalar vs batch lookups** (file-based):

* Random points, ids: **TimezoneFinder.timezone_ids_at()** is 442% faster (5.42x) than **TimezoneFinder.timezone_at()** (451µs vs 2.45ms)

* Random points, names: **TimezoneFinder.timezone_names_at()** is 422% faster (5.22x) than **TimezoneFinder.timezone_at()** (468µs vs 2.45ms)

* Unique-shortcut points, ids: **TimezoneFinder.timezone_ids_at()** is 3281% faster (33.8x) than **TimezoneFinder.timezone_at()** (57.2µs vs 1.94ms)

* Unique-shortcut points, names: **TimezoneFinder.timezone_names_at()** is 2108% faster (22.1x) than **TimezoneFinder.timezone_at()** (87.7µs vs 1.94ms)

* Ambiguous-shortcut points, ids: **TimezoneFinder.timezone_ids_at()** is 26% faster (1.26x) than **TimezoneFinder.timezone_at()** (9.61ms vs 12.1ms)

* Ambiguous-shortcut points, names: **TimezoneFinder.timezone_names_at()** is 19% faster (1.19x) than **TimezoneFinder.timezone_at()** (10.1ms vs 12.1ms)

* Ambiguous-shortcut points are 6.2x slower than unique-shortcut points (in-memory): a unique shortcut resolves directly from the index, while an ambiguous one falls through to the full point-in-polygon check.

* Overall: fastest is **TimezoneFinder.timezone_ids_at() - unique-shortcut points, file-based** (57.2µs), slowest is **TimezoneFinder.timezone_at() - ambiguous-shortcut points, file-based** (12.1ms) - 21026% faster (211x)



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
     - 851ns
     - 1.17µs
     - 6.05µs
     - 9.46µs
     - 1.07µs
     - 11.9µs
   * - on-land points
     - 861ns
     - 1.35µs
     - 6.17µs
     - 7.94µs
     - 1.31µs
     - 11.2µs
   * - unique-shortcut points
     - 821ns
     - 962ns
     - 1.24µs
     - 1.33µs
     - 849ns
     - 1.38µs
   * - ambiguous-shortcut points
     - 4.76µs
     - 5.87µs
     - 7.80µs
     - 10.2µs
     - 4.80µs
     - 12.2µs
