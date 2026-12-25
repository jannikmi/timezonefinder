

Speed and Startup against tzfpy
===============================


**~978ns per lookup here against ~169ns for tzfpy 2.2.0** - 5.80x slower, over uniformly random query points answered by both packages in the same process on the same machine. That gap is what full-resolution boundary polygons cost; :doc:`alternatives` is where the trade is argued rather than measured.

**For bulk lookups, ~169ns per point here against ~66.6ns for tzfpy** - 2.53x slower, the same 2,500 points answered by one ``timezone_names_at()`` call and one ``get_tz_batch()`` call. See *Bulk Lookups* below, and :doc:`benchmark_results_batch_break_even` for the batch size from which batching pays here.

*Measured on Linux x86_64, AMD EPYC 9V74 80-Core Processor @ 3.6913 GHz, Python 3.13.18, using the C extension (clang) point-in-polygon path.* This is the configuration continuous integration tracks - what a plain ``pip install timezonefinder`` gives you. See :doc:`benchmarking_methodology`.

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
     - 169ns
     - 978ns
     - 853ns
     - 5.80x slower
   * - on-land points
     - 202ns
     - 1.27µs
     - 916ns
     - 6.30x slower
   * - unique-shortcut points
     - 148ns
     - 800ns
     - 789ns
     - 5.41x slower
   * - ambiguous-shortcut points
     - 644ns
     - 4.40µs
     - 1.71µs
     - 6.84x slower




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
     - 66.6ns
     - 169ns
     - 2.53x slower
   * - on-land points
     - 86.8ns
     - 359ns
     - 4.14x slower
   * - unique-shortcut points
     - 54.9ns
     - 28.9ns
     - 1.90x faster
   * - ambiguous-shortcut points
     - 545ns
     - 3.18µs
     - 5.85x slower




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
     - 11.4ms
     - 11.3ms
     - 313µs
     - 11.0ms
     - 13.5ms
     - 100
     - 4.40µs
     - 227k/s
   * - on-land points
     - 3.24ms
     - 3.23ms
     - 38.4µs
     - 3.18ms
     - 3.49ms
     - 100
     - 1.27µs
     - 785k/s
   * - random points
     - 2.52ms
     - 2.49ms
     - 176µs
     - 2.45ms
     - 3.99ms
     - 100
     - 978ns
     - 1.02M/s
   * - unique-shortcut points
     - 2.05ms
     - 2.03ms
     - 142µs
     - 2.00ms
     - 3.05ms
     - 100
     - 800ns
     - 1.25M/s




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
     - 8.19ms
     - 8.18ms
     - 150µs
     - 7.96ms
     - 8.71ms
     - 100
     - 3.18µs
     - 314k/s
   * - on-land points
     - 922µs
     - 917µs
     - 19.2µs
     - 898µs
     - 1.02ms
     - 100
     - 359ns
     - 2.78M/s
   * - random points
     - 437µs
     - 435µs
     - 11.7µs
     - 422µs
     - 514µs
     - 100
     - 169ns
     - 5.93M/s
   * - unique-shortcut points
     - 74.9µs
     - 73.4µs
     - 4.57µs
     - 72.3µs
     - 99.1µs
     - 100
     - 28.9ns
     - 34.6M/s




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
     - 4.34ms
     - 4.33ms
     - 84.2µs
     - 4.28ms
     - 5.03ms
     - 100
     - 1.71µs
     - 585k/s
   * - on-land points
     - 2.33ms
     - 2.31ms
     - 56.4µs
     - 2.29ms
     - 2.80ms
     - 100
     - 916ns
     - 1.09M/s
   * - random points
     - 2.28ms
     - 2.30ms
     - 82.3µs
     - 2.13ms
     - 2.67ms
     - 100
     - 853ns
     - 1.17M/s
   * - unique-shortcut points
     - 2.00ms
     - 1.99ms
     - 28.9µs
     - 1.97ms
     - 2.18ms
     - 100
     - 789ns
     - 1.27M/s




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
     - 1.67ms
     - 1.64ms
     - 123µs
     - 1.61ms
     - 2.62ms
     - 100
     - 644ns
     - 1.55M/s
   * - on-land points
     - 535µs
     - 528µs
     - 21.5µs
     - 506µs
     - 637µs
     - 100
     - 202ns
     - 4.95M/s
   * - random points
     - 454µs
     - 441µs
     - 33.5µs
     - 422µs
     - 555µs
     - 100
     - 169ns
     - 5.93M/s
   * - unique-shortcut points
     - 398µs
     - 387µs
     - 32.7µs
     - 370µs
     - 571µs
     - 100
     - 148ns
     - 6.76M/s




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
     - 1.43ms
     - 1.39ms
     - 123µs
     - 1.36ms
     - 2.00ms
     - 100
     - 545ns
     - 1.84M/s
   * - on-land points
     - 237µs
     - 226µs
     - 29.7µs
     - 217µs
     - 370µs
     - 100
     - 86.8ns
     - 11.5M/s
   * - random points
     - 177µs
     - 171µs
     - 16.5µs
     - 167µs
     - 261µs
     - 100
     - 66.6ns
     - 15.0M/s
   * - unique-shortcut points
     - 143µs
     - 140µs
     - 10.3µs
     - 137µs
     - 211µs
     - 100
     - 54.9ns
     - 18.2M/s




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
     - 22.5ms
     - 22.4ms
     - 531µs
     - 21.6ms
     - 24.5ms
     - 20
   * - timezonefinder, file-based
     - 159ms
     - 158ms
     - 1.50ms
     - 157ms
     - 162ms
     - 20
   * - timezonefinder, in-memory
     - 167ms
     - 167ms
     - 2.09ms
     - 164ms
     - 172ms
     - 20
   * - TimezoneFinderL
     - 141ms
     - 141ms
     - 1.86ms
     - 138ms
     - 145ms
     - 20
   * - tzfpy
     - 61.9ms
     - 62.0ms
     - 311µs
     - 61.1ms
     - 62.4ms
     - 20


Net of that baseline:

* **tzfpy**: 39.6ms to a first answer

* **TimezoneFinderL**: 116ms to a first answer

* **timezonefinder, file-based**: 135ms to a first answer

* **timezonefinder, in-memory**: 142ms to a first answer



What This Page Does Not Measure
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~


* **Accuracy.** This page times the two packages, not their answers. On uniformly drawn points they agree; near a border they differ, because tzfpy's simplified polygons move it, and :doc:`border_accuracy_vs_tzfpy` measures how often by distance from the border.

* **Memory footprint and distribution size.** :doc:`benchmark_results_memory` measures this package only: the harness behind it (``scripts/measure_memory.py``) constructs finders from this repository and has no tzfpy configuration.

* **Any other machine.** One CPU, one Python build, one acceleration path, all named above. The *ratio* survives a change of machine far better than the absolute numbers do, but neither is a promise - see :doc:`benchmarking_methodology`.
