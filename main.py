from fastapi import FastAPI

from API.api_router import router
from DB.database_config import Base, engine


app = FastAPI(
    title="CAPPERI API",
    description=(
        "REST API for context-aware, human-guided construction and management "
        "of data-preparation pipelines"
    ),
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    """Create the database schema if it does not already exist."""
    Base.metadata.create_all(bind=engine)


app.include_router(router)
