from sqlalchemy import create_engine  # SQLAlchemy engine factory.
from sqlalchemy.orm import sessionmaker  # SQLAlchemy session factory.
from sqlalchemy.orm import declarative_base  # Declarative base for ORM models.
import os  # Environment-variable access.

print("\n\t*** DB PATH:", os.path.abspath("CAPPERI.db"), "***\n")

SQLALCHEMY_DATABASE_URL = os.getenv(  # Configurable database URL.
    "DATABASE_URL",  # Optional environment variable.
    "sqlite:///./CAPPERI.db"  # Default: local SQLite database.
)

engine = create_engine(  # Create the SQLAlchemy engine.
    SQLALCHEMY_DATABASE_URL,  # Connection URL.
    connect_args={"check_same_thread": False},  # Required for SQLite in FastAPI multi-threaded use.
    echo=False  # Set to True for SQL debugging.
)

SessionLocal = sessionmaker(  # SQLAlchemy session factory.
    autocommit=False,  # Transactions are committed explicitly.
    autoflush=False,   # Disable automatic flush.
    bind=engine        # Bind sessions to the engine.
)

Base = declarative_base()  # Base class for all ORM models.


def get_db():  # FastAPI dependency that provides a database session.
    db = SessionLocal()  # Create a database session.
    try:
        yield db  # Yield the database session.
    finally:
        db.close()  # Always close the session to avoid resource leaks.


def init_db():  # Initialize the database by creating all tables.
    Base.metadata.create_all(bind=engine)  # Create tables if they do not exist.