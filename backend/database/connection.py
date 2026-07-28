from sqlalchemy import create_engine
import pandas as pd
import os

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:securepassword@db:5432/ifrs9_db")
engine = create_engine(DATABASE_URL)

def get_db_engine():
    return engine

def fetch_data(query: str) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(query, conn)
