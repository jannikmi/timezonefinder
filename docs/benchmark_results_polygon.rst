

Point-in-Polygon Algorithm Performance Benchmark
================================================


**~408ns per check on a small polygon, ~1.10µs on the largest** (2.70x) - the kernel a lookup reaches, which skips the parts of a ring a horizontal ray cannot cross and is therefore nearly flat in polygon size.

The same check over an unindexed coordinate array is ~79.9µs on the largest polygon (72.3x the packed cost) - which is what the stratification below is for, and what the latitude block index removed.

This page describes one point-in-polygon implementation. The other two are measured against it in :doc:`benchmark_results_acceleration_paths` - which is where the ranking between them is stated, since it is a measurement that moves and a claim repeated in prose would not.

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
     - 200ms
     - 200ms
     - 2.01ms
     - 195ms
     - 203ms
     - 15
     - 12.5k/s
   * - medium polygons
     - 7.25ms
     - 6.56ms
     - 2.01ms
     - 6.46ms
     - 14.0ms
     - 15
     - 345k/s
   * - small polygons
     - 2.59ms
     - 2.56ms
     - 103µs
     - 2.50ms
     - 2.92ms
     - 15
     - 964k/s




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
     - 2.76ms
     - 2.75ms
     - 21.1µs
     - 2.74ms
     - 2.81ms
     - 15
     - 906k/s
   * - medium polygons
     - 1.14ms
     - 1.14ms
     - 11.8µs
     - 1.13ms
     - 1.17ms
     - 15
     - 2.19M/s
   * - small polygons
     - 1.02ms
     - 1.02ms
     - 6.06µs
     - 1.01ms
     - 1.03ms
     - 15
     - 2.45M/s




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
     - 12.4s
     - 12.4s
     - 53.3ms
     - 12.3s
     - 12.4s
     - 5
     - 202/s
   * - medium polygons
     - 831ms
     - 832ms
     - 37.7ms
     - 780ms
     - 895ms
     - 15
     - 3.01k/s
   * - small polygons
     - 25.2ms
     - 25.0ms
     - 966µs
     - 24.8ms
     - 28.6ms
     - 15
     - 99.0k/s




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
     - 299ms
     - 290ms
     - 18.2ms
     - 283ms
     - 330ms
     - 15
     - 8.36k/s
   * - medium polygons
     - 98.4ms
     - 98.2ms
     - 1.11ms
     - 97.4ms
     - 102ms
     - 15
     - 25.4k/s
   * - small polygons
     - 4.17ms
     - 4.16ms
     - 27.0µs
     - 4.14ms
     - 4.24ms
     - 15
     - 599k/s




Performance Summary
~~~~~~~~~~~~~~~~~~~


**What the stored index and payload buy**, per polygon-size stratum - the same C predicate over the same pairs, reading the packed collection against reading a plain coordinate array with nothing in front of it:

* Small polygons: **packed kernel (C/clang)** is 154% faster (2.54x) than **bare kernel (C/clang)** (1.02ms vs 2.59ms)

* Medium polygons: **packed kernel (C/clang)** is 535% faster (6.35x) than **bare kernel (C/clang)** (1.14ms vs 7.25ms)

* Large polygons: **packed kernel (C/clang)** is 7132% faster (72.3x) than **bare kernel (C/clang)** (2.76ms vs 200ms)

**The C extension against pure Python**, on the kernel a lookup reaches. Which of the two interpreted implementations these rows describe is decided by the measuring environment, not by the benchmark - see :doc:`benchmark_results_acceleration_paths`, which measures all three against each other:

* Small polygons: **packed kernel (C/clang)** is 309% faster (4.09x) than **packed kernel (pure Python)** (1.02ms vs 4.17ms)

* Medium polygons: **packed kernel (C/clang)** is 8521% faster (86.2x) than **packed kernel (pure Python)** (1.14ms vs 98.4ms)

* Large polygons: **packed kernel (C/clang)** is 10739% faster (108x) than **packed kernel (pure Python)** (2.76ms vs 299ms)

* Overall: fastest is **packed kernel (C/clang) - small polygons** (1.02ms), slowest is **packed kernel (pure Python) - large polygons** (299ms) - 29216% faster (293x)
