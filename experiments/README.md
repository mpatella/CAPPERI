# CAPPERI evaluation experiments

This directory contains the reproducible synthetic evaluation added during peer review.
It is designed to isolate the mechanisms implemented by CAPPERI rather than emulate a
particular downstream ML workload.

## Metrics

- catalog retrieval latency as catalog size increases;
- cold catalog construction + first lookup vs warm indexed lookup;
- a **type-only baseline** that ignores context and scans the global algorithm set;
- context-inappropriate candidate exposures prevented by CAPPERI;
- candidate-choice burden (number of alternatives exposed per decision);
- reuse-through-specialization (inherited vs locally configured components).

The type-only baseline is intentionally simple and directly isolates the contribution of
context scoping. FlowPilot, HAIPipe, CtxPipe and DiffPrep solve different recommendation
or automated-search objectives and are therefore discussed conceptually rather than treated
as interchangeable runtime baselines.

## Run

From the repository root:

```bash
python experiments/benchmark_evaluation.py
```

Raw CSV results and environment metadata are written to `experiments/results/`.
The default random seed is fixed. Timing experiments should be repeated on the machine
reported in the manuscript before publication; do not compare absolute latency values
across different hardware environments.
