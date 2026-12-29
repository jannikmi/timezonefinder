

Point-in-Polygon Acceleration Paths
===================================


**Fastest measured: the C extension, with no demonstrable difference to Numba JIT**, on ``TimezoneFinder.timezone_at()`` over uniformly random points.

**Numba JIT and the C extension are indistinguishable** on ``TimezoneFinder.timezone_at()`` over uniformly random points (no difference).

**The C extension is 32.2x faster than pure Python** on ``TimezoneFinder.timezone_at()`` over uniformly random points.

*Measured on Linux x86_64, AMD EPYC 9V74 80-Core Processor @ 3.6926 GHz, Python 3.13.18, across 2 environments on one machine.*

The three point-in-polygon implementations, measured against each other rather than across commits. ``timezonefinder/utils.py`` binds one of them at import time, so which one a process runs is decided by its environment: the C extension wherever it loaded, the Numba-compiled function where it did not and ``numba`` is importable, and the plain Python function where neither is available. The rows below are therefore measured by rebinding the kernel rather than by installing a different environment. See :doc:`benchmarking_methodology`.

.. note::

   Nothing on this page is on the continuous-integration trend chart, which tracks the C extension alone - what a plain ``pip install timezonefinder`` runs. These are on-demand measurements, taken by ``make acceleration-paths``.



How this is measured
--------------------


Numba and pure Python are one source decorated or not, so **no process holds both**: what a process does hold is the C extension plus whichever of the two its environment produced. Each row below is therefore a paired comparison inside one process - the same random draw handed to both candidates, the order alternating round by round, and two estimators reported so that a difference neither can demonstrate reads as ``unresolved`` rather than as a number (``benchmarks/candidate_comparison.py``).

That also fixes what this page will **not** do: divide one environment's column into the other's. Two runs in two processes can alternate nothing and share no draw, so a Numba-against-pure-Python ratio taken that way would rest on the single estimator this repository has already been misled by (:doc:`benchmarking_methodology`). The two measured pairs are published; the third ratio is not derived from them.



The kernel a lookup reaches
---------------------------


``PolygonArray.pip`` over the packed payload, one pass over 2,500 committed (point, ring) pairs per round, split by polygon size so the largest rings are not hidden behind an average over a mostly-small population.



Numba JIT against the C extension
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 16 20 10 33 21

   * - Workload
     - C extension (clang)
     - Numba JIT
     - Result
     - Rounds Numba JIT won
   * - small polygons
     - 1.33ms
     - 2.00ms
     - The C extension is 1.50x faster
     - 0 of 61
   * - medium polygons
     - 1.44ms
     - 2.19ms
     - The C extension is 1.53x faster
     - 0 of 61
   * - large polygons
     - 2.32ms
     - 3.74ms
     - The C extension is 1.61x faster
     - 0 of 61




pure Python against the C extension
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 15 19 11 33 22

   * - Workload
     - C extension (clang)
     - pure Python
     - Result
     - Rounds pure Python won
   * - small polygons
     - 1.32ms
     - 3.86ms
     - The C extension is 2.92x faster
     - 0 of 15
   * - medium polygons
     - 1.52ms
     - 99.5ms
     - The C extension is 65.6x faster
     - 0 of 15
   * - large polygons
     - 2.38ms
     - 341ms
     - The C extension is 144x faster
     - 0 of 15




What a caller actually pays
---------------------------


``TimezoneFinder.timezone_at()`` in memory, over the same committed point fixtures the other pages use. The kernel ratio above **bounds** these and does not predict them: the shortcut index answers a unique-shortcut query outright, so no point-in-polygon test runs at all and the two paths are measuring the same code.



Numba JIT against the C extension
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 24 18 9 30 19

   * - Workload
     - C extension (clang)
     - Numba JIT
     - Result
     - Rounds Numba JIT won
   * - random points
     - 2.44ms
     - 2.49ms
     - no difference
     - 30 of 61
   * - unique-shortcut points
     - 2.04ms
     - 2.02ms
     - unresolved
     - 41 of 61
   * - ambiguous-shortcut points
     - 11.8ms
     - 13.1ms
     - The C extension is 1.11x faster
     - 1 of 61




pure Python against the C extension
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 23 18 10 29 20

   * - Workload
     - C extension (clang)
     - pure Python
     - Result
     - Rounds pure Python won
   * - random points
     - 2.43ms
     - 78.1ms
     - The C extension is 32.2x faster
     - 0 of 15
   * - unique-shortcut points
     - 1.98ms
     - 1.99ms
     - no difference
     - 8 of 15
   * - ambiguous-shortcut points
     - 12.1ms
     - 2.69s
     - The C extension is 223x faster
     - 0 of 15




What installing Numba costs before any query
--------------------------------------------


Speed is only one consequence of installing the ``numba`` extra, and it is the only one the tables above can see: a paired comparison runs both candidates in one process, which has already imported whatever its environment holds. The rows below are therefore not paired - each is a fresh process that imports the package, constructs a default ``TimezoneFinder()`` and answers one query, measured by ``scripts/_startup_probe.py`` and reported as the median of its repetitions. Both environments hold the C extension and both *bind* it, so the two processes run the same kernel and differ in exactly one thing - whether Numba is installed beside it. The last column is therefore what the extra costs an installation that already has a working extension, and since the package imports Numba only where the JIT kernel is what answers queries, the honest answer is expected to be nothing: a row that shows otherwise means something reached into ``utils_numba`` on the way to a lookup again.



Resident memory
~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 56 14 11 19

   * - Step
     - Plain install
     - With Numba
     - Cost of the extra
   * - added by ``import timezonefinder``
     - 4.64 MiB
     - 4.70 MiB
     - +64.0 KiB
   * - added by ``TimezoneFinder()``
     - 28.0 MiB
     - 28.0 MiB
     - +12.0 KiB
   * - added by the first query
     - 80.0 KiB
     - 80.0 KiB
     - 0 B
   * - **the whole process, once the first answer is out**
     - 45.8 MiB
     - 45.8 MiB
     - -32.0 KiB


Every row but the last is what that step added; the last is the whole process, which is the figure a container memory limit is set against. The difference is the Numba and ``llvmlite`` import plus the code it compiles, and it is paid per process - a worker pool pays it once per worker, and it does not shrink for ``TimezoneFinderL`` or for the memory-mapped default mode, because it is not boundary data (:doc:`benchmark_results_memory` measures that part).



Time to the first answer
~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 48 17 13 22

   * - Step
     - Plain install
     - With Numba
     - Cost of the extra
   * - ``import timezonefinder``
     - 27.8ms
     - 27.5ms
     - -357µs
   * - ``TimezoneFinder()``
     - 95.2ms
     - 95.5ms
     - +269µs
   * - the first query
     - 73.7µs
     - 65.7µs
     - -7.99µs
   * - **the whole way to the first answer**
     - 123ms
     - 123ms
     - -96.4µs


Where there is a compilation at all it lands in the construction row rather than in the query one: ``timezonefinder/utils_numba.py`` declares eager signatures, so the kernels are compiled when that module is first imported, which constructing a finder triggers on an installation without the C extension. Numba caches that output on disk beside the installed package, so the figures here are the steady state - the median over repetitions discards the one process that compiled - and the *first* process in a fresh environment pays more. Where the installed package directory is read-only or thrown away between runs, every process pays it. Later queries are what the tables above measure; this is what a process pays before the first of them, and a short-lived process or a cold-started function pays it per invocation.



How comparable the two runs are
-------------------------------


Both runs measure the C extension, so its two timings are the same quantity measured twice and their spread says how much of the gap between the tables above is the environment rather than the point-in-polygon path. Published rather than used as a gate, because nothing here divides one run into the other.



The kernel a lookup reaches
~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 10 34 36 8 12

   * - Workload
     - clang, in the Numba JIT run
     - clang, in the pure Python run
     - Spread
     - Within 3 %
   * - small
     - 1.33ms
     - 1.32ms
     - 0.5 %
     - yes
   * - medium
     - 1.44ms
     - 1.52ms
     - 5.6 %
     - **no**
   * - large
     - 2.32ms
     - 2.38ms
     - 2.4 %
     - yes




What a caller actually pays
~~~~~~~~~~~~~~~~~~~~~~~~~~~



.. list-table::
   :header-rows: 1
   :widths: 20 30 32 7 11

   * - Workload
     - clang, in the Numba JIT run
     - clang, in the pure Python run
     - Spread
     - Within 3 %
   * - random
     - 2.44ms
     - 2.43ms
     - 0.5 %
     - yes
   * - unique shortcut
     - 2.04ms
     - 1.98ms
     - 3.0 %
     - yes
   * - ambiguous shortcut
     - 11.8ms
     - 12.1ms
     - 2.5 %
     - yes


Two things move these rows. The first is ordinary run-to-run variation: the C kernel is the same compiled code in both runs, so wherever its two timings differ that is the floor for comparing anything *across* the two processes - and it is wider than the 3 % a paired comparison inside one process resolves, which is the whole reason this page does not divide one run into the other.

The second used to be specific to the Numba run and is not any more: ``timezonefinder/utils.py`` imports ``utils_numba`` only where the C extension is missing, so a process that merely *has* Numba installed no longer imports it - same kernel, same imports, same resident set as a plain install, which is what the section below now measures. What still differs is everything that reaches into ``utils_numba`` on purpose: the kernel rows on this page, and ``benchmarks/test_inside_polygon.py``'s ``*_python`` rows, which are JIT-compiled wherever Numba is installed.
