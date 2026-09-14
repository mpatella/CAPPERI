from DB.database_config import Base
from DB.database_config import engine
from DB import entities


def create_database(): # Create all tables defined by the ORM models.
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__": # Initialize the database when the module is executed directly.
    create_database()

    print("\n\t*** Database and tables created ***\n")
