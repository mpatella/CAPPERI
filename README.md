# CAPPERI

**CAPPERI** (*Context-Aware data Preparation Pipelines through Explicit Reuse and human Interaction*) is an open-source prototype for the guided construction and reuse of data-preparation pipelines.

CAPPERI models data preparation as navigation through a typed transformation graph. An explicit hierarchical application **Context** determines which **ObjectTypes** and **Algorithms** are visible during composition. At each step, only transformations whose input type matches the current data state and that belong to the active context or one of its ancestors are offered to the user. This design separates automatic validity enforcement from human choice.

## Main concepts

- **Context** — hierarchical application scope. Elements declared in an ancestor are inherited by descendants.
- **ObjectType** — logical representation or state of data (for example, `RawData`, `MedicalImage`, or `Report`).
- **Algorithm** — typed transformation `s -> t` with a non-negative informational cost.
- **Pipeline** — ordered sequence of locally type-compatible Algorithms.

The current release is a **composition environment**, not a pipeline execution engine. Algorithms are descriptors and are not yet bound to executable functions or external services. Type compatibility is currently based on exact ObjectType equality.

## Repository structure

```text
API/                                  FastAPI endpoints
catalog/algorithm_catalog.py          In-memory indexed Algorithm catalog
DB/                                   SQLAlchemy persistence and seed data
Models/                               Runtime ObjectType, Algorithm, Pipeline models
Schemas/                              Pydantic request/response schemas
user_interface.py                      Streamlit user interface
main.py                               FastAPI application entry point
docs/                                 English project documentation
tests/                                Lightweight unit tests
scripts/                              Reproducibility/smoke-test utilities
```

The v1.0.0 release uses English module and file names throughout the public codebase. The preferred Windows entry points are `setup_windows.bat` and `start_windows.bat`.

## Requirements

The reference environment used for the paper is:

- Python 3.10.11
- FastAPI 0.136.3
- Uvicorn 0.48.0
- Streamlit 1.58.0
- SQLAlchemy 2.0.50
- Pydantic 2.13.4
- Requests 2.34.2
- SQLite 3.40.1

Exact Python package versions are listed in `requirements.txt`.

## Quick start

### Windows

1. Clone or download the repository.
2. From the project root, run:

```bat
setup_windows.bat
```

The script creates a Python 3.10 virtual environment, installs the pinned dependencies, creates the SQLite schema, and optionally loads the example data.

3. Start the application with:

```bat
start_windows.bat
```

### macOS/Linux (manual setup)

```bash
python3.10 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m DB.create_database
python -m DB.seed_database   # optional: load the example case study
```

Start the backend:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

In another shell, with the same virtual environment activated, start the frontend:

```bash
python -m streamlit run user_interface.py
```

## Endpoints

- User interface: <http://localhost:8501>
- OpenAPI/Swagger documentation: <http://127.0.0.1:8000/docs>

## Example case study

The optional seed database provides the hierarchy used in the paper:

```text
Hospital
├── Diagnostics
│   ├── CTscan
│   └── MRI
└── Monitoring
    └── Sport
```

Generic preparation elements are defined in `Hospital` and inherited by descendants. More specialized ObjectTypes and Algorithms are declared only in the contexts where they are intended to be meaningful.

## Validity semantics in this release

CAPPERI guarantees **local and compositional validity** under the implemented rules:

1. the active Context determines the visible catalog (active Context plus ancestors);
2. the next Algorithm must be visible in that Context hierarchy;
3. the next Algorithm must accept the pipeline's current ObjectType under exact ObjectType equality.

A Pipeline is a **finite typed walk**, not necessarily a simple path: repeated ObjectTypes and repeated Algorithms are permitted. These checks do **not** guarantee that a continuation to the requested target exists and do not imply cost optimality. Goal reachability and optimization are therefore distinct from the validity guarantee.

See `docs/VALIDITY_AND_LIMITATIONS.md` for the precise scope of the guarantee.

## Tests

Core model and catalog tests use Python's standard `unittest` package:

```bash
python -m unittest discover -s tests -v
```

A lightweight import/syntax check can also be run with:

```bash
python scripts/smoke_test.py
```

## Reproducibility

See `docs/REPRODUCIBILITY.md` for environment, database initialization, cache behavior, and instructions for recording a stable release identifier for the revised manuscript.

## Documentation

- `docs/USER_GUIDE.md` — end-user workflow
- `docs/ARCHITECTURE.md` — software architecture and component responsibilities
- `docs/VALIDITY_AND_LIMITATIONS.md` — formal scope of the implemented checks
- `docs/REPRODUCIBILITY.md` — reproducibility and release procedure
- `docs/API_OVERVIEW.md` — main REST endpoints
- `CONTRIBUTORS.md` — attribution and acknowledgments
- `CHANGELOG.md` — release history

## Citation

Citation metadata are provided in `CITATION.cff`. For the revision, the repository should be tagged with a stable release (proposed tag: `v1.0.0`) and the corresponding tag/commit identifier should be reported in the manuscript and response to reviewers.

## License

This release includes the MIT License; see `LICENSE`.

## Acknowledgment

The CAPPERI prototype was developed within the PRIN 2022 project **S-PIC4CHU — Semantics-based Provenance, Integrity, and Curation for Consistent, High-quality, and Unbiased Data Science**. Samuele Mazziotti is acknowledged for his contribution to the software implementation of the prototype under the supervision of Ilaria Bartolini and Marco Patella.
