"""
EnduroMetrics — Database connection & query utilities.
All dashboard pages use this module to access dbt marts.
"""

import os
import sys

import pandas as pd
import streamlit as st


# ---------------------------------------------------------------------------
# Load .env from project root (two levels up from streamlit/)
# ---------------------------------------------------------------------------
try:
    from dotenv import load_dotenv

    env_path = os.path.join(os.path.dirname(__file__), "..", "..", ".env")
    load_dotenv(env_path)
except ImportError:
    pass  # python-dotenv is optional if env vars are set externally


# ---------------------------------------------------------------------------
# Schema names (set by dbt — update here if dbt config changes)
# ---------------------------------------------------------------------------
SCHEMA_STAGING = os.getenv("DBT_SCHEMA_STAGING", "staging_staging")
SCHEMA_MARTS = os.getenv("DBT_SCHEMA_MARTS", "staging_marts")


# ---------------------------------------------------------------------------
# Database engine (cached to avoid re-creating on every rerun)
# ---------------------------------------------------------------------------
import sqlite3

# ---------------------------------------------------------------------------
# Database engine
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_engine():
    """Create a connection to the local SQLite database for production."""
    db_path = os.path.join(os.path.dirname(__file__), "data", "endurometrics.db")
    # For relative path compatibility depending on where Streamlit runs
    if not os.path.exists(db_path):
        db_path = os.path.join(os.getcwd(), "data", "endurometrics.db")
        if not os.path.exists(db_path):
            db_path = os.path.join(os.getcwd(), "streamlit", "data", "endurometrics.db")
    return sqlite3.connect(db_path, check_same_thread=False)

# ---------------------------------------------------------------------------
# Generic query helper
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def query(sql: str) -> pd.DataFrame:
    """Run a SQL query against the SQLite database and return a DataFrame."""
    conn = get_engine()
    df = pd.read_sql(sql, conn)
    
    # SQLite converts Postgres booleans to 0/1 integers. Convert them back for Pandas indexing.
    bool_cols = ["is_clean_lap", "is_pit_in", "is_pit_out"]
    for col in bool_cols:
        if col in df.columns:
            df[col] = df[col].astype(bool)
            
    return df


# ---------------------------------------------------------------------------
# Pre-built queries for each mart
# ---------------------------------------------------------------------------
def get_dim_cars() -> pd.DataFrame:
    return query("""
        SELECT car_number, team, class, manufacturer, drivers,
               final_position, total_laps, gap_first,
               total_pit_stops, total_pit_time_s, driver_changes
        FROM dim_cars
        ORDER BY final_position
    """)

def get_stints(car_numbers: list[str] | None = None) -> pd.DataFrame:
    where = ""
    if car_numbers:
        car_list = ",".join(f"'{c}'" for c in car_numbers)
        where = f"WHERE car_number IN ({car_list})"
    return query(f"""
        SELECT car_number, stint_number, driver, team, class,
               stint_start_lap, stint_end_lap, total_laps, clean_laps,
               avg_pace_s, best_lap_s, worst_lap_s, fcy_laps,
               pit_exit_time_s, degradation_s
        FROM fct_stints
        {where}
        ORDER BY car_number, stint_number
    """)

def get_gap_evolution(car_numbers: list[str] | None = None) -> pd.DataFrame:
    where = ""
    if car_numbers:
        car_list = ",".join(f"'{c}'" for c in car_numbers)
        where = f"WHERE car_number IN ({car_list})"
    return query(f"""
        SELECT car_number, lap_number, driver_name, lap_time_s,
               flag, is_clean_lap, is_pit_in, is_pit_out,
               team, class, cumulative_s, gap_to_leader_s, gap_to_bmw15_s
        FROM fct_gap_evolution
        {where}
        ORDER BY car_number, lap_number
    """)

def get_pit_strategy() -> pd.DataFrame:
    return query("""
        SELECT car_number, team, class, final_position,
               total_pit_stops, driver_changes,
               total_pit_time_s, avg_pit_duration_s,
               fastest_pit_s, slowest_pit_s,
               pit_time_delta_vs_p1_s, total_laps
        FROM fct_pit_strategy
        ORDER BY final_position
    """)

def get_classification_hourly() -> pd.DataFrame:
    return query("""
        SELECT hour, car_number, position, team, class, laps, gap_first
        FROM stg_classification
        ORDER BY hour, position
    """)

def get_lap_times(car_numbers: list[str] | None = None) -> pd.DataFrame:
    where = ""
    if car_numbers:
        car_list = ",".join(f"'{c}'" for c in car_numbers)
        where = f"WHERE car_number IN ({car_list})"
    return query(f"""
        SELECT car_number, lap_number, driver_name,
               lap_time_s, s1_s, s2_s, s3_s,
               kph, top_speed_kph,
               flag, is_clean_lap, is_pit_in, is_pit_out,
               class, team
        FROM stg_laps
        {where}
        ORDER BY car_number, lap_number
    """)

def get_pit_stops_raw() -> pd.DataFrame:
    return query("""
        SELECT car_number, stop_number, time_in_raw, driver_in,
               time_out_raw, driver_out, pit_duration_s, cumulative_s
        FROM stg_pit_stops
        ORDER BY car_number, stop_number
    """)
