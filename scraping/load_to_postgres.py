"""
EnduroMetrics — CSV to PostgreSQL Loader
Reads the Al Kamel CSVs and loads them into the raw schema.

Usage:
    python scraping/load_to_postgres.py
"""
import os
import csv
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://enduro:enduro2026@localhost:5432/endurometrics")


def parse_time_to_seconds(time_str):
    """Convert Al Kamel timing format (m:ss.mmm or h:mm:ss.mmm) to float seconds."""
    if not time_str or time_str.strip() == "":
        return None
    time_str = time_str.strip()
    parts = time_str.split(":")
    try:
        if len(parts) == 2:
            return round(float(parts[0]) * 60 + float(parts[1]), 3)
        elif len(parts) == 3:
            return round(float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2]), 3)
        else:
            return round(float(time_str), 3)
    except (ValueError, IndexError):
        return None


def safe_float(value):
    """Safely convert a string to float, returning None on failure."""
    if not value or value.strip() == "":
        return None
    try:
        return float(value.strip().replace(",", "."))
    except ValueError:
        return None


def safe_int(value):
    """Safely convert a string to int, returning None on failure."""
    if not value or value.strip() == "":
        return None
    try:
        return int(value.strip())
    except ValueError:
        return None


def clean_key(key):
    """Strip BOM and whitespace from CSV column names."""
    return key.strip().lstrip("\ufeff").replace("\xef\xbb\xbf", "").replace("ï»¿", "")


def fix_double_encoding(text):
    """Fix double-encoded UTF-8 strings from Al Kamel CSVs.

    The CSV contains names like 'AntÃ³nio FÃ‰LIX DA COSTA' where
    the original UTF-8 bytes were re-encoded through Latin-1.
    This function reverses that double encoding.
    """
    if not text:
        return text
    try:
        # Encode back to Latin-1 (reversing the wrong decode) then decode as UTF-8
        fixed = text.encode("latin-1").decode("utf-8")
        return fixed
    except (UnicodeDecodeError, UnicodeEncodeError):
        return text  # Return original if it's not double-encoded


def load_analysis_csv(engine):
    """Load the main Analysis CSV (8000+ rows of lap-by-lap data)."""
    filepath = os.path.join(DATA_DIR, "race", "06_hour_6", "23_Analysis_Race_Hour_6.CSV")
    if not os.path.exists(filepath):
        print("  [SKIP] Analysis CSV not found")
        return 0

    rows = []
    with open(filepath, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for raw_row in reader:
            row = {clean_key(k): v.strip() if v else "" for k, v in raw_row.items()}

            if not row.get("NUMBER") or not row.get("LAP_NUMBER"):
                continue

            lap_time_s = parse_time_to_seconds(row.get("LAP_TIME", ""))
            pit_time_s = parse_time_to_seconds(row.get("PIT_TIME", ""))
            elapsed_s = parse_time_to_seconds(row.get("ELAPSED", ""))

            rows.append({
                "car_number": row.get("NUMBER", ""),
                "driver_number": safe_int(row.get("DRIVER_NUMBER", "")),
                "lap_number": int(row["LAP_NUMBER"]),
                "lap_time_raw": row.get("LAP_TIME", ""),
                "lap_time_s": lap_time_s,
                "lap_improvement": row.get("LAP_IMPROVEMENT", ""),
                "pit_entry": row.get("CROSSING_FINISH_LINE_IN_PIT", "") == "B",
                "s1_raw": row.get("S1", ""),
                "s1_seconds": safe_float(row.get("S1_SECONDS", "")),
                "s2_raw": row.get("S2", ""),
                "s2_seconds": safe_float(row.get("S2_SECONDS", "")),
                "s3_raw": row.get("S3", ""),
                "s3_seconds": safe_float(row.get("S3_SECONDS", "")),
                "kph": safe_float(row.get("KPH", "")),
                "elapsed_raw": row.get("ELAPSED", ""),
                "elapsed_s": elapsed_s,
                "hour": row.get("HOUR", ""),
                "top_speed": safe_float(row.get("TOP_SPEED", "")),
                "driver_name": fix_double_encoding(row.get("DRIVER_NAME", "")),
                "pit_time_raw": row.get("PIT_TIME", ""),
                "pit_time_s": pit_time_s,
                "class": row.get("CLASS", ""),
                "team": fix_double_encoding(row.get("TEAM", "")),
                "manufacturer": fix_double_encoding(row.get("MANUFACTURER", "")),
                "flag_at_fl": row.get("FLAG_AT_FL", ""),
            })

    if not rows:
        print("  [SKIP] No data rows found in Analysis CSV")
        return 0

    # Bulk insert
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.laps RESTART IDENTITY"))
        conn.execute(
            text("""
                INSERT INTO raw.laps (
                    car_number, driver_number, lap_number, lap_time_raw, lap_time_s,
                    lap_improvement, pit_entry, s1_raw, s1_seconds, s2_raw, s2_seconds,
                    s3_raw, s3_seconds, kph, elapsed_raw, elapsed_s, hour, top_speed,
                    driver_name, pit_time_raw, pit_time_s, class, team, manufacturer, flag_at_fl
                ) VALUES (
                    :car_number, :driver_number, :lap_number, :lap_time_raw, :lap_time_s,
                    :lap_improvement, :pit_entry, :s1_raw, :s1_seconds, :s2_raw, :s2_seconds,
                    :s3_raw, :s3_seconds, :kph, :elapsed_raw, :elapsed_s, :hour, :top_speed,
                    :driver_name, :pit_time_raw, :pit_time_s, :class, :team, :manufacturer, :flag_at_fl
                )
            """),
            rows,
        )

    return len(rows)


def load_classification_csvs(engine):
    """Load classification CSVs from all 6 hours."""
    total = 0

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.classification RESTART IDENTITY"))

    for hour in range(1, 7):
        folder = f"0{hour}_hour_{hour}" if hour < 6 else "06_hour_6"
        filename = f"03_Classification_Race_Hour_{hour}.CSV"
        filepath = os.path.join(DATA_DIR, "race", folder, filename)

        if not os.path.exists(filepath):
            print(f"  [SKIP] Hour {hour} classification not found")
            continue

        rows = []
        with open(filepath, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f, delimiter=";")
            for raw_row in reader:
                row = {clean_key(k): v.strip() if v else "" for k, v in raw_row.items()}

                if not row.get("NUMBER"):
                    continue

                rows.append({
                    "hour": hour,
                    "position": safe_int(row.get("POSITION", "")),
                    "car_number": row.get("NUMBER", ""),
                    "team": row.get("TEAM", ""),
                    "driver_1": row.get("DRIVER_1", ""),
                    "driver_2": row.get("DRIVER_2", ""),
                    "driver_3": row.get("DRIVER_3", ""),
                    "vehicle": row.get("VEHICLE", ""),
                    "class": row.get("CLASS", ""),
                    "status": row.get("STATUS", ""),
                    "laps": safe_int(row.get("LAPS", "")),
                    "total_time_raw": row.get("TOTAL_TIME", ""),
                    "gap_first": row.get("GAP_FIRST", ""),
                    "gap_previous": row.get("GAP_PREVIOUS", ""),
                    "fl_lapnum": safe_int(row.get("FL_LAPNUM", "")),
                    "fl_time_raw": row.get("FL_TIME", ""),
                })

        if rows:
            with engine.begin() as conn:
                conn.execute(
                    text("""
                        INSERT INTO raw.classification (
                            hour, position, car_number, team, driver_1, driver_2, driver_3,
                            vehicle, class, status, laps, total_time_raw, gap_first,
                            gap_previous, fl_lapnum, fl_time_raw
                        ) VALUES (
                            :hour, :position, :car_number, :team, :driver_1, :driver_2, :driver_3,
                            :vehicle, :class, :status, :laps, :total_time_raw, :gap_first,
                            :gap_previous, :fl_lapnum, :fl_time_raw
                        )
                    """),
                    rows,
                )
            total += len(rows)
            print(f"  [OK] Hour {hour}: {len(rows)} entries")

    return total


def initial_name(full):
    """'António FÉLIX DA COSTA' -> 'A. FÉLIX DA COSTA' (the format of the official pit-stop sheet)."""
    first, _, last = full.partition(" ")
    return f"{first[:1]}. {last}" if last else full


def pit_stops_from_analysis(filepath):
    """One row per stop, from the Analysis CSV: the lap carrying PIT_TIME is the out-lap.

    The pit-stop PDF loses stops when its columns wrap across pages (4 cars lost one);
    the lap CSV holds every stop and matches the PDF durations to the millisecond.
    """
    laps = {}
    with open(filepath, "r", encoding="utf-8-sig") as f:
        for raw_row in csv.DictReader(f, delimiter=";"):
            row = {clean_key(k): v.strip() if v else "" for k, v in raw_row.items() if k}
            if row.get("NUMBER") and row.get("LAP_NUMBER"):
                laps.setdefault(row["NUMBER"], []).append(row)
    rows = []
    for car, car_laps in laps.items():
        car_laps.sort(key=lambda x: int(x["LAP_NUMBER"]))
        cumulative, stop = 0.0, 0
        for prev, lap in zip(car_laps, car_laps[1:]):
            duration = parse_time_to_seconds(lap.get("PIT_TIME", ""))
            if not duration:
                continue
            cumulative, stop = round(cumulative + duration, 3), stop + 1
            rows.append({
                "car_number": car,
                "stop_number": stop,
                "time_in_raw": prev.get("HOUR", ""),   # in-lap line crossing (pit lane)
                "driver_in": initial_name(fix_double_encoding(prev.get("DRIVER_NAME", ""))),
                "time_out_raw": lap.get("HOUR", ""),   # out-lap line crossing
                "driver_out": initial_name(fix_double_encoding(lap.get("DRIVER_NAME", ""))),
                "pit_duration_s": duration,
                "cumulative_s": cumulative,
            })
    return rows


def load_pit_stops(engine):
    """Load pit stops derived from the lap-by-lap Analysis CSV."""
    filepath = os.path.join(DATA_DIR, "race", "06_hour_6", "23_Analysis_Race_Hour_6.CSV")
    if not os.path.exists(filepath):
        print("  [SKIP] Analysis CSV not found")
        return 0
    rows = pit_stops_from_analysis(filepath)

    if not rows:
        print("  [SKIP] No pit stop data parsed")
        return 0

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.pit_stops RESTART IDENTITY"))
        conn.execute(
            text("""
                INSERT INTO raw.pit_stops (
                    car_number, stop_number, time_in_raw, driver_in,
                    time_out_raw, driver_out, pit_duration_s, cumulative_s
                ) VALUES (
                    :car_number, :stop_number, :time_in_raw, :driver_in,
                    :time_out_raw, :driver_out, :pit_duration_s, :cumulative_s
                )
            """),
            rows,
        )

    return len(rows)


def main():
    print("=" * 60)
    print("EnduroMetrics - CSV to PostgreSQL Loader")
    print("=" * 60)

    print(f"\nConnecting to: {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else DATABASE_URL}")

    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print("  Database connection: OK")
    except Exception as e:
        print(f"\n  [ERROR] Cannot connect to database: {e}")
        print("  Make sure PostgreSQL is running (docker compose up -d)")
        sys.exit(1)

    print("\n--- Loading Analysis CSV (lap-by-lap) ---")
    laps_count = load_analysis_csv(engine)
    print(f"  Loaded: {laps_count} laps")

    print("\n--- Loading Classification CSVs (hours 1-6) ---")
    class_count = load_classification_csvs(engine)
    print(f"  Loaded: {class_count} classification entries")

    print("\n--- Loading Pit Stops (from PDF text) ---")
    pits_count = load_pit_stops(engine)
    print(f"  Loaded: {pits_count} pit stop records")

    print("\n" + "=" * 60)
    print(f"Total: {laps_count + class_count + pits_count} records loaded")
    print("=" * 60)


if __name__ == "__main__":
    main()
