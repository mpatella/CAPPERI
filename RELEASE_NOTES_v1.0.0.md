# CAPPERI v1.0.0 — revision release candidate

This release candidate accompanies the revised manuscript *CAPPERI: Context-Aware and Human-Guided Composition of Data Preparation Pipelines*.

## Main changes
- Formalized pipelines as finite typed walks; repeated ObjectTypes and Algorithms are permitted.
- Removed the previous visited-ObjectType exclusion from guided composition.
- Clarified local validity, compositional validity, goal reachability, and optimality.
- Optimized Algorithm Catalog duplicate membership with hash-based tracking while retaining ordered access.
- Added English documentation, API overview, user guide, architecture notes, validity/limitations, and reproducibility instructions.
- Added MIT LICENSE and CITATION.cff.
- Added unit/regression tests; current suite: 5 tests passing.
- Added reproducible experimental harness, three-seed raw results, aggregate tables, environment metadata, and publication figures for catalogs up to 100,000 Algorithms.

## Before publishing the GitHub release
1. Commit the release candidate to the public repository.
2. Create annotated tag `v1.0.0`.
3. Record the immutable commit SHA in the manuscript/response.
4. Optionally archive the GitHub release with Zenodo and add the DOI to `CITATION.cff` and the manuscript Data Availability Statement.

## Codebase naming

The public v1.0.0 codebase uses English module/file names throughout, including `user_interface.py`, `catalog/algorithm_catalog.py`, and English persistence-module names.
