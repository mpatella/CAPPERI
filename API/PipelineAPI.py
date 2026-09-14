from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from DB.database_config import get_db
from DB import object_type_repository, algorithm_repository, pipeline_repository
from Models.ObjectType import ObjectType
from catalog.algorithm_catalog import AlgorithmCatalog
from Schemas.Pipeline_schema import PipelineBuildRequest, PipelineResponse, SelectStepRequest, SavePipelineRequest
import uuid 
from Models.Pipeline import Pipeline
from Models.Algorithm import Algorithm
from DB.entities import PipelineDB
from DB.context_repository import get_context_hierarchy
from threading import Lock

catalog_lock = Lock()
active_sessions = {}
router = APIRouter()
catalog_cache = {}


@router.get("/{pipeline_id}", response_model=PipelineResponse) # Retrieve one saved pipeline.
def get_pipeline_endpoint(pipeline_id: int, context_id: int, db: Session = Depends(get_db)): # Receive the pipeline identifier and database session.

    db_pipeline = db.query(PipelineDB).filter(
        PipelineDB.ID_P == pipeline_id
    ).first()

    if not db_pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    context_ids = get_context_hierarchy(db, context_id)

    if db_pipeline.CONTEXT_ID_P not in context_ids:
        raise HTTPException(status_code=403, detail="Access denied")

    pipeline = pipeline_repository.get_pipeline(db, pipeline_id)

    steps = [
        {
            "input_type": step.input_type.name,
            "algorithm": step.algorithm.name,
            "output_type": step.output_type.name
        }
        for step in pipeline.steps
    ]

    return PipelineResponse(
        id=pipeline_id,
        name=db_pipeline.PIPELINE_NAME,
        start_type=db_pipeline.start_type.name,
        end_type=db_pipeline.end_type.name,
        total_cost=db_pipeline.TOTAL_COST_P,
        steps=steps,
        context_id=db_pipeline.CONTEXT_ID_P,
        context_name=db_pipeline.CONTEXT_NAME_P
    )


@router.post("/start-composition") # Start a new pipeline-composition session.
def start_composition(start_type: str, end_type: str, context_id: int, db: Session = Depends(get_db)): # Receives source and target ObjectTypes.

    context_hierarchy = get_context_hierarchy(db, context_id)
    db_objects = object_type_repository.get_object_types_by_contexts(db, context_hierarchy)
    valid_names = {obj.name for obj in db_objects}
    
    if start_type not in valid_names: raise HTTPException(status_code=404, detail="Start type not found in context")
    if end_type not in valid_names: raise HTTPException(status_code=404, detail="End type not found in context")
    
    # ===== BUILD CONTEXT-SCOPED CATALOG =====
    catalog = get_cached_catalog(db, context_hierarchy)

    session_id = str(uuid.uuid4()) # Generate a unique session identifier.

    active_sessions[session_id] = {
        "start_type": start_type,
        "end_type": end_type,
        "context_id": context_id,
        "selected_algorithms": []
    }

    return { # Return the composition-session identifier.
        "session_id": session_id
    }


@router.get("/next-steps/{session_id}") # Return locally admissible Algorithms for the current step.
def get_next_steps(session_id: str, db: Session = Depends(get_db)): # Receive the composition session identifier.

    if session_id not in active_sessions: # Check that the composition session exists.
        raise HTTPException(status_code=404, detail="Session not found") # Session does not exist.

    session = active_sessions[session_id] # Retrieve the composition session.

    context_id = session["context_id"]
    context_hierarchy = get_context_hierarchy(db, context_id)
    catalog = get_cached_catalog(db, context_hierarchy)

    pipeline = rebuild_pipeline(session, catalog.db_algorithms)
    current_type = pipeline.get_last_output()

    # A Pipeline is a finite typed walk: repeated ObjectTypes and Algorithms are allowed.
    # Local admissibility depends only on context visibility (already enforced by the
    # context-scoped catalog) and exact input-type compatibility.
    next_algorithms = list(catalog.get_by_input(current_type))

    # ===== DEAD-END CHECK =====
    is_stuck = False
    if not next_algorithms and current_type.name != session["end_type"]:
        is_stuck = True

    return {
        "current_type": current_type.name,
        "pipeline": [str(step) for step in pipeline.steps],
        "next_algorithms": [
            {
                "name": alg.name,
                "output_type": alg.output_type.name,
                "cost": alg.cost
            }
            for alg in next_algorithms
        ],
        "is_complete": current_type.name == session["end_type"],
        "is_stuck": is_stuck,
        "total_cost": pipeline.get_total_cost()
    }


@router.post("/select-step/{session_id}") # Endpoint for selecting the next pipeline step.
def select_step(session_id: str, request: SelectStepRequest, db: Session = Depends(get_db)): # Receive the session identifier and request body.

    algorithm_name = request.algorithm_name # Extract the selected Algorithm name from the request body.

    if session_id not in active_sessions: # Check that the composition session exists.
        raise HTTPException(status_code=404, detail="Session not found") # Invalid session.

    session = active_sessions[session_id] # Retrieve the composition session.
    context_id = session["context_id"]
    context_hierarchy = get_context_hierarchy(db, context_id)

    # Reconstruct the current runtime pipeline.
    catalog = get_cached_catalog(db, context_hierarchy)
    pipeline = rebuild_pipeline(session, catalog.db_algorithms)

    current_type = pipeline.get_last_output()

    # Repetition is legal: the same ObjectType or Algorithm may occur more than once
    # in a finite typed walk. Context visibility and local type compatibility define
    # whether an Algorithm is admissible at this step.
    valid_algorithms = [alg.name for alg in catalog.get_by_input(current_type)]

    if algorithm_name not in valid_algorithms:
        raise HTTPException(status_code=400, detail="Invalid algorithm for this step")

    # Add the new step.
    alg_db = next((a for a in catalog.db_algorithms if a.name == algorithm_name), None)
    if not alg_db:
        raise HTTPException(status_code=404, detail="Algorithm not found")

    new_alg = Algorithm( # Recreate the runtime Algorithm.
        name=alg_db.name,
        input_type=ObjectType(alg_db.input_type),
        output_type=ObjectType(alg_db.output_type),
        cost=alg_db.cost
    )

    pipeline.add_step(new_alg) # Add the step to the pipeline.

    session["selected_algorithms"].append(algorithm_name) # Update the composition session.

    # Return immediately when the requested target has been reached.
    if pipeline.get_last_output().name == session["end_type"]:
        return {
            "message": "Pipeline completed",
            "pipeline": [str(step) for step in pipeline.steps],
            "total_cost": pipeline.get_total_cost()
        }

    return {
        "message": "Step added",
        "current_type": pipeline.get_last_output().name,
        "pipeline": [str(step) for step in pipeline.steps] # Current pipeline state.
    }


@router.post("/save-pipeline/{session_id}")
def save_pipeline(session_id: str, request: SavePipelineRequest, db: Session = Depends(get_db)):

    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    session = active_sessions[session_id]
    context_id = session["context_id"]
    context_hierarchy = get_context_hierarchy(db, context_id)
    db_algorithms = algorithm_repository.get_algorithms_by_contexts(db, context_hierarchy)
    pipeline = rebuild_pipeline(session, db_algorithms)

    # Require a completed pipeline before persistence.
    if pipeline.get_last_output().name != session["end_type"]:
        raise HTTPException(status_code=400, detail="Pipeline not complete")

    name = request.name.strip()

    db_pipeline = pipeline_repository.create_pipeline(
        db,
        pipeline,
        name=name,
        context_id=session["context_id"]
    )

    del active_sessions[session_id]
    
    return {
        "message": "Pipeline saved",
        "pipeline_id": db_pipeline.ID_P
    }


@router.get("/", response_model=list[PipelineResponse])
def get_all_pipelines(context_id: int, db: Session = Depends(get_db)):

    context_ids = get_context_hierarchy(db, context_id)
    db_pipelines = db.query(PipelineDB).filter(
        PipelineDB.CONTEXT_ID_P.in_(context_ids)
    ).all()

    results = []

    for db_pipeline in db_pipelines:

        pipeline = pipeline_repository.get_pipeline(db, db_pipeline.id)

        steps = [
            {
                "input_type": step.input_type.name,
                "algorithm": step.algorithm.name,
                "output_type": step.output_type.name
            }
            for step in pipeline.steps
        ]

        results.append(
            PipelineResponse(
                id=db_pipeline.id,
                name=db_pipeline.name,
                start_type=pipeline.start_type.name,
                end_type=db_pipeline.end_type.name,
                total_cost=db_pipeline.TOTAL_COST_P,
                steps=steps,
                context_id=db_pipeline.CONTEXT_ID_P,
                context_name=db_pipeline.CONTEXT_NAME_P 
            )
        )

    return results


@router.delete("/{pipeline_id}")
def delete_pipeline(pipeline_id: int, context_id: int, db: Session = Depends(get_db)):
    pipeline = db.query(PipelineDB).filter(PipelineDB.ID_P == pipeline_id).first()

    if not pipeline:
        raise HTTPException(status_code=404, detail="Pipeline not found")

    if pipeline.CONTEXT_ID_P != context_id:
        raise HTTPException(status_code=403, detail="A pipeline can only be deleted from the context in which it was defined")

    db.delete(pipeline)
    db.commit()

    return {"message": f"Pipeline '{pipeline.PIPELINE_NAME}' deleted"}


######################### Funzioni di supporto #########################

def rebuild_pipeline(session, db_algorithms):
    start = ObjectType(session["start_type"])
    pipeline = Pipeline(start)

    for alg_name in session["selected_algorithms"]:
        alg_db = next((a for a in db_algorithms if a.name == alg_name), None)
        if not alg_db:
            raise HTTPException(status_code=404, detail="Algorithm not found")

        alg = Algorithm(
            name=alg_db.name,
            input_type=ObjectType(alg_db.input_type),
            output_type=ObjectType(alg_db.output_type),
            cost=alg_db.cost
        )

        pipeline.add_step(alg)

    return pipeline

def get_cached_catalog(db: Session, context_hierarchy: list[int]):
    cache_key = tuple(sorted(context_hierarchy))

    with catalog_lock:
        if cache_key in catalog_cache:
            return catalog_cache[cache_key]

        catalog = AlgorithmCatalog()
        db_algorithms = algorithm_repository.get_algorithms_by_contexts(db, context_hierarchy)
        db_objects = object_type_repository.get_object_types_by_contexts(db, context_hierarchy)

        catalog.load_from_db(db_algorithms, db_objects)

        # Retain DB Algorithm records for session reconstruction.
        catalog.db_algorithms = db_algorithms

        catalog_cache[cache_key] = catalog

    return catalog