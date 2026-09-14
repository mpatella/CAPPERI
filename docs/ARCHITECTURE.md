# CAPPERI software architecture

CAPPERI separates interactive composition from domain/runtime models and persistence.

## Components

### Streamlit frontend (`user_interface.py`)
Provides context selection, catalog management, saved-pipeline inspection, and step-wise pipeline composition. The frontend does not implement the core validity rules; it invokes the backend REST API.

### FastAPI orchestration layer (`main.py`, `API/`)
Exposes REST endpoints for Contexts, ObjectTypes, Algorithms, and Pipelines. `PipelineAPI.py` maintains temporary composition sessions and applies the implemented composition constraints.

### Runtime model (`Models/`)
Contains immutable-style runtime abstractions for ObjectType and Algorithm and the ordered Pipeline/PipelineStep representation. `Pipeline.add_step()` enforces exact input/output type compatibility.

### Algorithm catalog (`catalog/algorithm_catalog.py`)
Stores the Algorithms visible in the active context hierarchy and indexes them by input and output ObjectType. The input index supports repeated next-step queries without a global linear scan.

### Persistence (`DB/`)
Uses SQLAlchemy and SQLite for Contexts, ObjectTypes, Algorithms, Pipelines, and Pipeline steps. The context hierarchy is traversed from the active context to its ancestors to implement inheritance/visibility.

### Schemas (`Schemas/`)
Pydantic schemas validate API requests and responses.

## Composition flow

1. The user chooses an active context, source ObjectType, and target ObjectType.
2. The backend checks that both endpoints are visible in the active context hierarchy.
3. A context-specific Algorithm catalog is built or retrieved from cache.
4. For the current ObjectType, the catalog returns Algorithms with matching input type.
5. The user chooses one of the locally valid transformations. Repeated ObjectTypes and Algorithms are permitted.
6. The selected Algorithm is appended to the finite typed walk and its output becomes the current ObjectType.
7. The process continues until the target is reached and the user chooses to terminate, or no local continuation remains.

The architecture intentionally isolates composition from execution. Algorithm descriptors can later be bound to executable functions/services without changing the basic Context/ObjectType/Pipeline abstractions.
