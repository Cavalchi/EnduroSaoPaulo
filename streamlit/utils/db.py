"""
EnduroMetrics — Database connection & query utilities.
All dashboard pages use this module to access dbt marts.
"""

import os
import sys

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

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
# Database engine (cached to avoid re-creating on every rerun)
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_engine():
    """Create a SQLAlchemy engine from DATABASE_URL or individual vars."""
    url = os.getenv("DATABASE_URL")
    if not url:
        url = (
            f"postgresql://{os.getenv('POSTGRES_USER', 'enduro')}:"
            f"{os.getenv('POSTGRES_PASSWORD', 'enduro2026')}@"
            f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
            f"{os.getenv('POSTGRES_PORT', '5433')}/"
            f"{os.getenv('POSTGRES_DB', 'endurometrics')}"
        )
    return create_engine(url, pool_pre_ping=True)


# ---------------------------------------------------------------------------
# Generic query helper
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def query(sql: str) -> pd.DataFrame:
    """Run a SQL query against the database and return a DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn)


# ---------------------------------------------------------------------------
# Pre-built queries for each mart
# ---------------------------------------------------------------------------
def get_dim_cars() -> pd.DataFrame:
    """All cars with team info, final position, and pit summary."""
    return query("""
        SELECT car_number, team, class, manufacturer, drivers,
               final_position, total_laps, gap_first,
               total_pit_stops, total_pit_time_s, driver_changes
        FROM staging_marts.dim_cars
        ORDER BY final_position
    """)


def get_stints(car_numbers: list[str] | None = None) -> pd.DataFrame:
    """Stint-level data. Optionally filter by car numbers."""
    where = ""
    if car_numbers:
        car_list = ",".join(f"'{c}'" for c in car_numbers)
        where = f"WHERE car_number IN ({car_list})"
    return query(f"""
        SELECT car_number, stint_number, driver, team, class,
               stint_start_lap, stint_end_lap, total_laps, clean_laps,
               avg_pace_s, best_lap_s, worst_lap_s, fcy_laps,
               pit_exit_time_s, degradation_s
        FROM staging_marts.fct_stints
        {where}
        ORDER BY car_number, stint_number
    """)


def get_gap_evolution(car_numbers: list[str] | None = None) -> pd.DataFrame:
    """Lap-by-lap gap evolution. Optionally filter by car numbers."""
    where = ""
    if car_numbers:
        car_list = ",".join(f"'{c}'" for c in car_numbers)
        where = f"WHERE car_number IN ({car_list})"
    return query(f"""
        SELECT car_number, lap_number, driver_name, lap_time_s,
               flag, is_clean_lap, is_pit_in, is_pit_out,
               team, class, cumulative_s, gap_to_leader_s, gap_to_bmw15_s
        FROM staging_marts.fct_gap_evolution
        {where}
        ORDER BY car_number, lap_number
    """)


def get_pit_strategy() -> pd.DataFrame:
    """Pit strategy comparison for Hypercar entries."""
    return query("""
        SELECT car_number, team, class, final_position,
               total_pit_stops, driver_changes,
               total_pit_time_s, avg_pit_duration_s,
               fastest_pit_s, slowest_pit_s,
               pit_time_delta_vs_p1_s, total_laps
        FROM staging_marts.fct_pit_strategy
        ORDER BY final_position
    """)


def get_classification_hourly() -> pd.DataFrame:
    """Hourly classification snapshots."""
    return query("""
        SELECT hour, car_number, position, team, class, laps, gap_first
        FROM staging_staging.stg_classification
        ORDER BY hour, position
    """)


def get_lap_times(car_numbers: list[str] | None = None) -> pd.DataFrame:
    """Raw lap times with sector data from staging."""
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
        FROM staging_staging.stg_laps
        {where}
        ORDER BY car_number, lap_number
    """)


def get_pit_stops_raw() -> pd.DataFrame:
    """Raw pit stop records from the PDF extraction."""
    return query("""
        SELECT car_number, stop_number, time_in_raw, driver_in,
               time_out_raw, driver_out, pit_duration_s, cumulative_s
        FROM staging_staging.stg_pit_stops
        ORDER BY car_number, stop_number
    """)
