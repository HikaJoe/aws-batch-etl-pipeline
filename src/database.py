

#This module:
# - Loads credentials from .env.
# - Checks that required connection details exist.
# - Builds a PostgreSQL connection URL safely.
# - Creates a reusable SQLAlchemy engine.


import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

# Load environment variables from the project root
load_dotenv()


def get_database_url():
    """Build the PostgreSQL connection URL."""

    required_variables = [
        "SUPABASE_HOST",
        "SUPABASE_USER",
        "SUPABASE_PASSWORD",
    ]

    missing_variables = [
        variable
        for variable in required_variables
        if not os.getenv(variable)
    ]

    if missing_variables:
        raise ValueError(
            "Missing environment variables: "
            + ", ".join(missing_variables)
        )

    return URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("SUPABASE_USER"),
        password=os.getenv("SUPABASE_PASSWORD"),
        host=os.getenv("SUPABASE_HOST"),
        port=int(os.getenv("SUPABASE_PORT", "5432")),
        database=os.getenv("SUPABASE_DATABASE", "postgres"),
    )


def get_database_engine():
    """Create a SQLAlchemy engine."""

    return create_engine(
        get_database_url(),
        pool_pre_ping=True,
    )


# Create a reusable database engine
engine = get_database_engine() if all(
    os.getenv(variable)
    for variable in [
        "SUPABASE_HOST",
        "SUPABASE_USER",
        "SUPABASE_PASSWORD",
    ]
) else None


# Create a reusable session factory when configured
SessionLocal = (
    sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )
    if engine is not None
    else None
)


def get_db_session():
    """Provide a database session and close it after use."""

    if SessionLocal is None:
        raise RuntimeError(
            "Database is not configured. Check your .env file."
        )

    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()
