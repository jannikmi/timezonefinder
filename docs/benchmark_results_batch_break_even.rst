

When Batched Lookups Pay
========================


**uniformly random points: batching starts paying between 20 and 50 points per call** for ``timezone_names_at()``, and stops improving beyond ~50,000 (6.33x the scalar loop, faster).

**unique-shortcut points: batching starts paying between 20 and 50 points per call** for ``timezone_names_at()``, and stops improving beyond ~50,000 (40.5x the scalar loop, faster).

*Measured on Linux x86_64, Intel(R) Xeon(R) 6973P-C @ 3.6000 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.*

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
     - 956ns
     - 2.73µs
     - 0.35x
     - 0 of 61
     - slower
   * - 20
     - 880ns
     - 1.54µs
     - 0.57x
     - 0 of 61
     - slower
   * - 50
     - 846ns
     - 753ns
     - 1.12x
     - 60 of 61
     - faster
   * - 100
     - 851ns
     - 471ns
     - 1.81x
     - 61 of 61
     - faster
   * - 127
     - 842ns
     - 408ns
     - 2.06x
     - 61 of 61
     - faster
   * - 128
     - 846ns
     - 387ns
     - 2.19x
     - 61 of 61
     - faster
   * - 500
     - 837ns
     - 208ns
     - 4.03x
     - 61 of 61
     - faster
   * - 1,000
     - 837ns
     - 177ns
     - 4.74x
     - 61 of 61
     - faster
   * - 5,000
     - 839ns
     - 143ns
     - 5.86x
     - 61 of 61
     - faster
   * - 10,000
     - 832ns
     - 141ns
     - 5.91x
     - 61 of 61
     - faster
   * - 50,000
     - 835ns
     - 132ns
     - 6.33x
     - 61 of 61
     - faster
   * - 100,000
     - 832ns
     - 127ns
     - 6.56x
     - 61 of 61
     - faster


Check: the loop's per-point time, which should not depend on the batch size, varied **15.0 %** across batch sizes from 10 up (limit 15 %).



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
     - 730ns
     - 2.35µs
     - 0.31x
     - 0 of 61
     - slower
   * - 20
     - 716ns
     - 1.29µs
     - 0.55x
     - 0 of 61
     - slower
   * - 50
     - 702ns
     - 562ns
     - 1.25x
     - 61 of 61
     - faster
   * - 100
     - 700ns
     - 308ns
     - 2.27x
     - 61 of 61
     - faster
   * - 127
     - 696ns
     - 253ns
     - 2.75x
     - 61 of 61
     - faster
   * - 128
     - 698ns
     - 223ns
     - 3.13x
     - 61 of 61
     - faster
   * - 500
     - 695ns
     - 67.6ns
     - 10.3x
     - 61 of 61
     - faster
   * - 1,000
     - 691ns
     - 42.7ns
     - 16.2x
     - 61 of 61
     - faster
   * - 5,000
     - 690ns
     - 19.7ns
     - 35.0x
     - 61 of 61
     - faster
   * - 10,000
     - 692ns
     - 18.1ns
     - 38.2x
     - 61 of 61
     - faster
   * - 50,000
     - 693ns
     - 17.1ns
     - 40.5x
     - 61 of 61
     - faster
   * - 100,000
     - 692ns
     - 17.2ns
     - 40.3x
     - 61 of 61
     - faster


Check: the loop's per-point time, which should not depend on the batch size, varied **5.9 %** across batch sizes from 10 up (limit 15 %).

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
