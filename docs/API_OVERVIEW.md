# REST API overview

The running FastAPI service exposes interactive OpenAPI documentation at:

`http://127.0.0.1:8000/docs`

Important pipeline-composition endpoints include:

- `POST /pipelines/start-composition` — create a temporary composition session from source, target, and context.
- `GET /pipelines/next-steps/{session_id}` — retrieve the current state and locally admissible next Algorithms.
- `POST /pipelines/select-step/{session_id}` — append one admissible Algorithm.
- `POST /pipelines/save-pipeline/{session_id}` — persist a completed pipeline.
- `GET /pipelines/` — list saved pipelines visible from an active context.
- `GET /pipelines/{pipeline_id}` — retrieve a visible saved pipeline.

Additional endpoints manage Contexts, ObjectTypes, and Algorithms. The OpenAPI page is the authoritative endpoint inventory for the running version.
