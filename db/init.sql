-- ============================================
-- EnduroMetrics — Database Initialization
-- Creates the schemas used by the pipeline
-- ============================================

-- Raw data schema (ingested directly from Al Kamel CSVs)
CREATE SCHEMA IF NOT EXISTS raw;

-- Staging schema (cleaned and typed data — dbt staging models)
CREATE SCHEMA IF NOT EXISTS staging;

-- Analytics schema (final marts — race stints, pace, strategy)
CREATE SCHEMA IF NOT EXISTS marts;

-- ============================================
-- RAW TABLES
-- ============================================

-- All lap-by-lap timing data from the Analysis CSV
CREATE TABLE IF NOT EXISTS raw.laps (
    id              SERIAL PRIMARY KEY,
    car_number      VARCHAR(10)   NOT NULL,
    driver_number   INTEGER,
    lap_number      INTEGER       NOT NULL,
    lap_time_raw    VARCHAR(30),
    lap_time_s      NUMERIC(10,3),
    lap_improvement VARCHAR(5),
    pit_entry       BOOLEAN       DEFAULT FALSE,
    s1_raw          VARCHAR(20),
    s1_seconds      NUMERIC(10,3),
    s2_raw          VARCHAR(20),
    s2_seconds      NUMERIC(10,3),
    s3_raw          VARCHAR(20),
    s3_seconds      NUMERIC(10,3),
    kph             NUMERIC(6,1),
    elapsed_raw     VARCHAR(30),
    elapsed_s       NUMERIC(14,3),
    hour            VARCHAR(20),
    top_speed       NUMERIC(6,1),
    driver_name     VARCHAR(100),
    pit_time_raw    VARCHAR(30),
    pit_time_s      NUMERIC(10,3),
    class           VARCHAR(20),
    team            VARCHAR(100),
    manufacturer    VARCHAR(50),
    flag_at_fl      VARCHAR(10),
    created_at      TIMESTAMP     DEFAULT NOW()
);

-- Hourly classification snapshots
CREATE TABLE IF NOT EXISTS raw.classification (
    id              SERIAL PRIMARY KEY,
    hour            INTEGER       NOT NULL,
    position        INTEGER,
    car_number      VARCHAR(10)   NOT NULL,
    team            VARCHAR(100),
    driver_1        VARCHAR(100),
    driver_2        VARCHAR(100),
    driver_3        VARCHAR(100),
    vehicle         VARCHAR(100),
    class           VARCHAR(20),
    status          VARCHAR(50),
    laps            INTEGER,
    total_time_raw  VARCHAR(30),
    gap_first       VARCHAR(30),
    gap_previous    VARCHAR(30),
    fl_lapnum       INTEGER,
    fl_time_raw     VARCHAR(20),
    created_at      TIMESTAMP     DEFAULT NOW()
);

-- Pit stop records (extracted from PDF / inferred from CSV)
CREATE TABLE IF NOT EXISTS raw.pit_stops (
    id              SERIAL PRIMARY KEY,
    car_number      VARCHAR(10)   NOT NULL,
    stop_number     INTEGER       NOT NULL,
    time_in_raw     VARCHAR(20),
    driver_in       VARCHAR(100),
    time_out_raw    VARCHAR(20),
    driver_out      VARCHAR(100),
    pit_duration_s  NUMERIC(10,3),
    cumulative_s    NUMERIC(10,3),
    created_at      TIMESTAMP     DEFAULT NOW()
);

-- Weather data
CREATE TABLE IF NOT EXISTS raw.weather (
    id              SERIAL PRIMARY KEY,
    timestamp_raw   VARCHAR(30),
    air_temp_c      NUMERIC(5,1),
    track_temp_c    NUMERIC(5,1),
    humidity_pct    NUMERIC(5,1),
    pressure_mbar   NUMERIC(7,1),
    wind_speed_kph  NUMERIC(5,1),
    wind_dir_deg    NUMERIC(5,1),
    rain_level      NUMERIC(5,2),
    track_status    VARCHAR(10),
    created_at      TIMESTAMP     DEFAULT NOW()
);

-- Create indexes for common queries
CREATE INDEX IF NOT EXISTS idx_laps_car ON raw.laps (car_number);
CREATE INDEX IF NOT EXISTS idx_laps_car_lap ON raw.laps (car_number, lap_number);
CREATE INDEX IF NOT EXISTS idx_laps_flag ON raw.laps (flag_at_fl);
CREATE INDEX IF NOT EXISTS idx_classification_hour ON raw.classification (hour);
CREATE INDEX IF NOT EXISTS idx_pit_stops_car ON raw.pit_stops (car_number);
