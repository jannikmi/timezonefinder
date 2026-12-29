

When Batched Lookups Pay
========================


**uniformly random points: batching starts paying between 20 and 50 points per call** for ``timezone_names_at()``, and stops improving beyond ~10,000 (7.78x the scalar loop, faster).

**unique-shortcut points: batching starts paying between 20 and 50 points per call** for ``timezone_names_at()``, and stops improving beyond ~50,000 (58.3x the scalar loop, faster).

*Measured on Linux x86_64, AMD EPYC 9V74 80-Core Processor @ 2.5961 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.*

``timezone_names_at()`` spreads its fixed cost per call over the whole batch, so it beats a ``timezone_at()`` loop only above some batch size, and stops getting faster per point at a larger one. Both depend on the machine and on how clustered the coordinates are - points sharing a shortcut cell are answered together, so a clustered stream pays off sooner than the uniformly random points measured here. Run ``scripts/measure_batch_break_even.py --points your.csv`` (columns ``lng,lat``) to measure your own. How the sweep is taken: :doc:`benchmarking_methodology`.



The sweep
---------


.. image:: batch_break_even_sweep.svg

Speed-up of one batched call over the loop on the same points. The shaded band is where batching starts paying, an arrow marks where it stops improving, and hollow markers are batch sizes with no clear winner. The dotted line at 128 is where ``ZoneNames.names_of`` switches from a Python loop to a numpy gather.



Batch size against speed-up, uniformly random points
----------------------------------------------------



.. list-table::
   :header-rows: 1
   :widths: 11 31 31 9 11 7

   * - Batch size
     - timezone_at() loop, per point
     - timezone_names_at(), per point
     - Speed-up
     - Rounds won
     - Verdict
   * - 10
     - 1.35µs
     - 3.26µs
     - 0.41x
     - 0 of 61
     - slower
   * - 20
     - 1.27µs
     - 1.87µs
     - 0.68x
     - 0 of 61
     - slower
   * - 50
     - 1.28µs
     - 921ns
     - 1.39x
     - 61 of 61
     - faster
   * - 100
     - 1.29µs
     - 582ns
     - 2.22x
     - 61 of 61
     - faster
   * - 127
     - 1.24µs
     - 496ns
     - 2.50x
     - 61 of 61
     - faster
   * - 128
     - 1.28µs
     - 471ns
     - 2.72x
     - 61 of 61
     - faster
   * - 500
     - 1.28µs
     - 251ns
     - 5.10x
     - 61 of 61
     - faster
   * - 1,000
     - 1.23µs
     - 207ns
     - 5.95x
     - 61 of 61
     - faster
   * - 5,000
     - 1.27µs
     - 175ns
     - 7.24x
     - 61 of 61
     - faster
   * - 10,000
     - 1.26µs
     - 162ns
     - 7.78x
     - 61 of 61
     - faster
   * - 50,000
     - 1.27µs
     - 160ns
     - 7.93x
     - 61 of 61
     - faster
   * - 100,000
     - 1.26µs
     - 155ns
     - 8.12x
     - 61 of 61
     - faster


Check: the loop's per-point time, which should not depend on the batch size, varied **9.4 %** across batch sizes from 10 up (limit 15 %).



Batch size against speed-up, unique-shortcut points
---------------------------------------------------



.. list-table::
   :header-rows: 1
   :widths: 11 31 31 9 11 7

   * - Batch size
     - timezone_at() loop, per point
     - timezone_names_at(), per point
     - Speed-up
     - Rounds won
     - Verdict
   * - 10
     - 1.11µs
     - 2.82µs
     - 0.39x
     - 0 of 61
     - slower
   * - 20
     - 1.07µs
     - 1.55µs
     - 0.69x
     - 0 of 61
     - slower
   * - 50
     - 1.08µs
     - 681ns
     - 1.58x
     - 61 of 61
     - faster
   * - 100
     - 1.08µs
     - 368ns
     - 2.93x
     - 61 of 61
     - faster
   * - 127
     - 1.07µs
     - 302ns
     - 3.55x
     - 61 of 61
     - faster
   * - 128
     - 990ns
     - 269ns
     - 3.69x
     - 61 of 61
     - faster
   * - 500
     - 973ns
     - 82.7ns
     - 11.8x
     - 61 of 61
     - faster
   * - 1,000
     - 1.00µs
     - 52.1ns
     - 19.2x
     - 61 of 61
     - faster
   * - 5,000
     - 1.00µs
     - 24.3ns
     - 41.2x
     - 61 of 61
     - faster
   * - 10,000
     - 1.00µs
     - 20.8ns
     - 48.3x
     - 61 of 61
     - faster
   * - 50,000
     - 1.04µs
     - 17.8ns
     - 58.3x
     - 61 of 61
     - faster
   * - 100,000
     - 967ns
     - 17.2ns
     - 56.3x
     - 61 of 61
     - faster


Check: the loop's per-point time, which should not depend on the batch size, varied **15.0 %** across batch sizes from 10 up (limit 15 %).

This page measures name-returning lookups. ``scripts/measure_batch_break_even.py --api ids`` compares ``timezone_ids_at()`` against a ``timezone_id_at()`` loop instead.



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


**Rounds Per Rung**: 61

**Points Per Round**: ~80,000

**Coordinate Access**: memory mapped
