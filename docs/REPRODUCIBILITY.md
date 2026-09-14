# Reproducibility and release procedure

## Reference setup

The revised manuscript should report the exact software tag/commit used for experiments. The proposed stable software version is `1.0.0`.

Before resubmission:

1. replace the public repository contents with the reviewed package;
2. create a Git commit containing the final code/documentation;
3. create an annotated tag, e.g. `v1.0.0`;
4. create a GitHub Release from that tag;
5. record the immutable commit SHA in the revised manuscript and response to reviewers;
6. optionally archive the GitHub release on Zenodo to obtain a DOI.

## Database initialization

To reproduce the supplied case study, initialize the schema and load the seed data:

```bash
python -m DB.create_database
python -m DB.seed_database
```

The seed data include the healthcare context hierarchy described in the paper.

## Cache behavior

Algorithm catalogs are cached in memory using the active context hierarchy as cache key. A process restart produces a cold cache. Repeated requests for the same hierarchy within the same backend process use a warm cache until invalidation.

For cold/warm-cache measurements in the revised paper, the benchmark procedure should explicitly state whether the backend process/cache is reset between repetitions.

## Tests

```bash
python -m unittest discover -s tests -v
python scripts/smoke_test.py
```
