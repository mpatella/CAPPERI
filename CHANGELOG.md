## [1.0.0] - 2026-09-14

### Changed
- Renamed public Python modules and files to English names for release consistency.
- Renamed the Streamlit entry point to `user_interface.py`.
- Renamed the runtime catalog module to `catalog/algorithm_catalog.py` and the class to `AlgorithmCatalog` (with a backward-compatible `AlgCatalog` alias).
- Renamed the default SQLite database file to `CAPPERI.db`.

# Changelog

## [1.0.0] - release candidate for revised manuscript

- Renamed/presented the prototype consistently as CAPPERI.
- Replaced the Italian README with comprehensive English documentation.
- Added explicit validity/limitation documentation.
- Added architecture, API, user, and reproducibility guides.
- Added `CITATION.cff`, `VERSION`, `CONTRIBUTORS.md`, and an explicit MIT license.
- Added lightweight unit tests for typed composition and catalog indexing.
- Added a smoke-test utility.
- Standardized remaining user-facing error/warning strings in the Streamlit interface and API to English.
- Corrected minor presentation issues in runtime representations and API messages.

A stable GitHub tag/commit should be created from this package before the revised manuscript is submitted.

## 1.0.1-review (2026-09-06)

- Removed the conservative visited-ObjectType exclusion from guided composition.
- Defined pipelines operationally as finite typed walks: ObjectTypes and Algorithms may repeat.
- Added a regression test covering repeated ObjectTypes and repeated Algorithms.
- Replaced linear duplicate checking in `AlgCatalog` with a hash-set membership check.
- Added a reproducible synthetic evaluation harness for scalability, cold/warm lookup, type-only baseline, context-filtering effort proxies, and reuse-through-specialization.
