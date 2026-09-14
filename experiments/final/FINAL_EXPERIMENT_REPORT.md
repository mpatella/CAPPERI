# CAPPERI final experimental evaluation

## Frozen protocol
Three independent deterministic seeds; global catalogs of 100, 1000, 10000, 50000, 100000 Algorithms; four context levels; active context at level 1 for filtering experiments; 500 sampled input-type queries per seed and catalog size. Cold SQLite measurements include context-hierarchy resolution, database retrieval, in-memory catalog construction, indexing, and the first lookup. Warm measurements isolate indexed next-step retrieval.

## Main results
At 100,000 Algorithms, context scoping reduced the visible catalog by **50.10%** and prevented **50.22%** of candidate exposures produced by the global type-only baseline. Median warm indexed retrieval was **3.07 us**, compared with **11.07 ms** for a global linear type-only scan. Median cold in-memory catalog construction plus first lookup was **53.64 ms**; the more complete SQLite-to-catalog path required **602.08 ms**.

At the deepest level of the four-level hierarchy, **74.95%** of visible Algorithms were inherited on average, leaving **25.04%** to be declared locally. This corresponds to approximately **74955** duplicate Algorithm definitions avoided at the 100,000-Algorithm scale.

## Interpretation
Candidate exposure is an objective proxy for decision burden and opportunities for context-inappropriate selection; it is not a measured human error rate or completion-time result. The synthetic workload isolates CAPPERI mechanisms and does not claim to reproduce a particular production workload. Absolute latency values are machine-dependent; scaling trends and relative behavior are the primary evidence.

## Files
- `evaluation_summary.csv`
- `reuse_summary.csv`
- `retrieval_scalability.png`
- `cold_end_to_end_scalability.png`
- `candidate_exposure_reduction.png`
- per-seed raw CSV files remain under `experiments/results_seed_*` and `experiments/sqlite_seed_*`.
