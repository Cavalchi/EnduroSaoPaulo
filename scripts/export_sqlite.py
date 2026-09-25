"""
EnduroMetrics — Export the dbt models from PostgreSQL to a SQLite snapshot.

The site build (scripts/build_site_data.py) reads this snapshot, so the
published site never needs a running database.

Usage:
    python scripts/export_sqlite.py
"""
import os
import sqlite3

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://enduro:enduro2026@localhost:5433/endurometrics")
SQLITE_PATH = os.path.join(PROJECT_ROOT, "db", "endurometrics.db")

# dbt writes to "<profile schema>_<model schema>" (profile schema = staging)
SCHEMA_STAGING = os.getenv("DBT_SCHEMA_STAGING", "staging_staging")
SCHEMA_MARTS = os.getenv("DBT_SCHEMA_MARTS", "staging_marts")

MODELS = {
    SCHEMA_STAGING: ["stg_laps", "stg_pit_stops", "stg_classification"],
    SCHEMA_MARTS: ["dim_cars", "fct_stints", "fct_gap_evolution", "fct_pit_strategy"],
}


def main():
    engine = create_engine(DATABASE_URL)
    tmp_path = SQLITE_PATH + ".tmp"
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    with sqlite3.connect(tmp_path) as lite:
        for schema, tables in MODELS.items():
            for table in tables:
                df = pd.read_sql_table(table, engine, schema=schema)
                # SQLite has no boolean type: store flags as 0/1
                for col in df.select_dtypes(include="bool").columns:
                    df[col] = df[col].astype(int)
                df.to_sql(table, lite, index=False)
                print(f"  {schema}.{table:22s} {len(df):>6,} rows")

    os.replace(tmp_path, SQLITE_PATH)
    print(f"Wrote {SQLITE_PATH}")


if __name__ == "__main__":
    main()
