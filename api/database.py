"""
Database Configuration and Setup
Uses SQLite with SQLAlchemy ORM
"""

import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import StaticPool

# Database configuration
DATABASE_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(DATABASE_DIR, exist_ok=True)

DATABASE_URL = f"sqlite:///{os.path.join(DATABASE_DIR, 'ledger.db')}"

# Create SQLAlchemy engine
# check_same_thread=False allows SQLite to be used in multi-threaded environments
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()


def get_db():
    """
    Dependency for getting database session in FastAPI endpoints
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database by creating all tables and applying lightweight SQLite schema upgrades.
    """
    Base.metadata.create_all(bind=engine)

    if engine.dialect.name == "sqlite":
        with engine.begin() as connection:
            inspector = inspect(connection)
            if "sales" in inspector.get_table_names():
                columns = [column["name"] for column in inspector.get_columns("sales")]
                if "paid_amount" not in columns:
                    connection.execute(
                        text("ALTER TABLE sales ADD COLUMN paid_amount FLOAT NOT NULL DEFAULT 0.0")
                    )
                if "due_amount" not in columns:
                    connection.execute(
                        text("ALTER TABLE sales ADD COLUMN due_amount FLOAT NOT NULL DEFAULT 0.0")
                    )
