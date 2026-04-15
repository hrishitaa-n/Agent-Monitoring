import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not set in the environment.")

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


def ensure_columns_exist():
    """
    Safely adds missing columns to existing tables.
    Useful for development and schema migrations without Alembic.
    """
    inspector = inspect(engine)

    # Define columns to add: (table_name, column_name, column_definition)
    columns_to_check = [
        ("tickets", "email", "VARCHAR"),
        ("tickets", "category", "VARCHAR"),
        ("tickets", "urgency", "VARCHAR"),
        ("tickets", "status", "VARCHAR DEFAULT 'open'"),
        ("tickets", "draft_reply", "TEXT"),
        ("tickets", "created_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"),
    ]

    with engine.connect() as connection:
        for table_name, column_name, column_def in columns_to_check:
            # Check if table exists
            if table_name not in inspector.get_table_names():
                continue

            # Check if column exists
            columns = {col['name']
                       for col in inspector.get_columns(table_name)}
            if column_name not in columns:
                try:
                    alter_sql = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}"
                    connection.execute(text(alter_sql))
                    connection.commit()
                    print(
                        f"✓ Added missing column: {column_name} to {table_name}")
                except Exception as e:
                    print(
                        f"⚠ Could not add column {column_name} to {table_name}: {e}")
            else:
                print(f"✓ Column {column_name} already exists in {table_name}")
