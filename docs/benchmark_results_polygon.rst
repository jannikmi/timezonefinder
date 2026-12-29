

Point-in-Polygon Algorithm Performance Benchmark
================================================


**~509ns per check on a small polygon, ~914ns on the largest** (1.79x) - the kernel a lookup reaches, which skips the parts of a ring a horizontal ray cannot cross and is therefore nearly flat in polygon size.

The same check over an unindexed coordinate array is ~31.2µs on the largest polygon (34.1x the packed cost) - which is what the stratification below is for, and what the latitude block index removed.

This page describes one point-in-polygon implementation. The other two are measured against it in :doc:`benchmark_results_acceleration_paths` - which is where the ranking between them is stated, since it is a measurement that moves and a claim repeated in prose would not.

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

**Polygon Strata**: small / medium / large (by vertex count percentile)

Each benchmark times one pass over 2,500 fixed, committed (point, polygon) pairs drawn from a single polygon-size stratum, so the cost of the largest polygons isn't hidden behind an unweighted average. Mean/Median/StdDev/Min/Max are for the full 2,500-pair batch; Throughput is queries/second for that batch.

.. note::

   The point and the polygon in each pair are drawn independently, so many pairs put the point nowhere near the polygon. That does not matter for the bare kernel, which scans the whole ring either way, but it means a share of the block-filtered checks are rejections rather than scans - cheapest on the small stratum, where a rejection is most of what is left. A real lookup reaches this stage only after a bounding-box check has passed, so read the block-filtered figures as a floor and :doc:`benchmark_results_timezonefinding` for what a query actually pays.



Results
~~~~~~~




bare kernel (C/clang)
^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 24 10 10 10 10 10 10 16

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Throughput
   * - large polygons
     - 78.0ms
     - 77.8ms
     - 372µs
     - 77.6ms
     - 79.0ms
     - 15
     - 32.1k/s
   * - medium polygons
     - 9.76ms
     - 9.69ms
     - 179µs
     - 9.53ms
     - 10.1ms
     - 15
     - 256k/s
   * - small polygons
     - 3.41ms
     - 3.27ms
     - 340µs
     - 3.19ms
     - 4.52ms
     - 15
     - 734k/s




packed kernel (C/clang)
^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 24 10 10 10 10 10 10 16

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Throughput
   * - large polygons
     - 2.28ms
     - 2.28ms
     - 44.1µs
     - 2.23ms
     - 2.37ms
     - 15
     - 1.09M/s
   * - medium polygons
     - 1.38ms
     - 1.38ms
     - 9.14µs
     - 1.37ms
     - 1.40ms
     - 15
     - 1.81M/s
   * - small polygons
     - 1.27ms
     - 1.27ms
     - 12.0µs
     - 1.26ms
     - 1.31ms
     - 15
     - 1.96M/s




bare kernel (pure Python)
^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 24 10 10 10 10 10 10 16

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Throughput
   * - large polygons
     - 14.3s
     - 14.3s
     - 41.9ms
     - 14.3s
     - 14.4s
     - 5
     - 174/s
   * - medium polygons
     - 935ms
     - 934ms
     - 5.24ms
     - 928ms
     - 948ms
     - 15
     - 2.67k/s
   * - small polygons
     - 32.9ms
     - 33.0ms
     - 149µs
     - 32.7ms
     - 33.2ms
     - 15
     - 75.9k/s




packed kernel (pure Python)
^^^^^^^^^^^^^^^^^^^^^^^^^^^



.. list-table::
   :header-rows: 1
   :widths: 24 10 10 10 10 10 10 16

   * - Configuration
     - Mean
     - Median
     - StdDev
     - Min
     - Max
     - Rounds
     - Throughput
   * - large polygons
     - 365ms
     - 367ms
     - 4.37ms
     - 359ms
     - 371ms
     - 15
     - 6.85k/s
   * - medium polygons
     - 133ms
     - 132ms
     - 2.52ms
     - 131ms
     - 141ms
     - 15
     - 18.8k/s
   * - small polygons
     - 5.61ms
     - 5.61ms
     - 27.6µs
     - 5.57ms
     - 5.66ms
     - 15
     - 446k/s




Performance Summary
~~~~~~~~~~~~~~~~~~~


**What the stored index and payload buy**, per polygon-size stratum - the same C predicate over the same pairs, reading the packed collection against reading a plain coordinate array with nothing in front of it:

* Small polygons: **packed kernel (C/clang)** is 168% faster (2.68x) than **bare kernel (C/clang)** (1.27ms vs 3.41ms)

* Medium polygons: **packed kernel (C/clang)** is 607% faster (7.07x) than **bare kernel (C/clang)** (1.38ms vs 9.76ms)

* Large polygons: **packed kernel (C/clang)** is 3313% faster (34.1x) than **bare kernel (C/clang)** (2.28ms vs 78.0ms)

**The C extension against pure Python**, on the kernel a lookup reaches. Which of the two interpreted implementations these rows describe is decided by the measuring environment, not by the benchmark - see :doc:`benchmark_results_acceleration_paths`, which measures all three against each other:

* Small polygons: **packed kernel (C/clang)** is 341% faster (4.41x) than **packed kernel (pure Python)** (1.27ms vs 5.61ms)

* Medium polygons: **packed kernel (C/clang)** is 9516% faster (96.2x) than **packed kernel (pure Python)** (1.38ms vs 133ms)

* Large polygons: **packed kernel (C/clang)** is 15870% faster (160x) than **packed kernel (pure Python)** (2.28ms vs 365ms)

* Overall: fastest is **packed kernel (C/clang) - small polygons** (1.27ms), slowest is **packed kernel (pure Python) - large polygons** (365ms) - 28545% faster (286x)
