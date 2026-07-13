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


def load_pit_stops(engine):
    """Load pit stop data from the extracted PDF text.

    Format per line:
      stop_num time_in(hh:mm:ss.mmm) DRIVER_IN time_out(hh:mm:ss.mmm) DRIVER_OUT duration(m:ss.mmm) cumulative(m:ss.mmm)

    Car numbers appear as standalone lines between blocks.
    Some driver names span multiple lines (e.g. "FÉLIX DA" / "COSTA").
    """
    import re
    filepath = os.path.join(DATA_DIR, "race", "06_hour_6", "20_PitStops_Race_Hour_6.txt")
    if not os.path.exists(filepath):
        print("  [SKIP] Pit Stops text not found")
        return 0

    # Regex: stop_num  time_in(h:mm:ss.mmm)  DRIVER_IN  time_out(h:mm:ss.mmm)  DRIVER_OUT  duration(m:ss.mmm or ss.mmm)  cumulative(m:ss.mmm or h:mm:ss.mmm)
    # Time formats: "12:32:31.016" (h:mm:ss), "1:16.681" (m:ss), "23.993" (ss)
    pit_line_re = re.compile(
        r'^(\d+)\s+'                          # stop number
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'   # time_in (hh:mm:ss.mmm)
        r'(.+?)\s+'                            # driver_in (greedy minimal)
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'   # time_out (hh:mm:ss.mmm)
        r'(.+?)\s+'                            # driver_out (greedy minimal)
        r'(\d{1,2}:\d{2}\.\d{3})\s+'          # duration (m:ss.mmm or mm:ss.mmm)
        r'(\d{1,2}:\d{2}\.\d{3})'             # cumulative (m:ss.mmm or mm:ss.mmm)
    )

    # Some short durations like "23.993" or "52.342"
    pit_line_short_re = re.compile(
        r'^(\d+)\s+'                          # stop number
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'   # time_in
        r'(.+?)\s+'                            # driver_in
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'   # time_out
        r'(.+?)\s+'                            # driver_out
        r'(\d{2}\.\d{3})\s+'                   # duration (ss.mmm — under 1 min)
        r'(\d{1,2}:\d{2}\.\d{3})'             # cumulative
    )

    # Even shorter cumulative for first stops like "52.342 52.342"
    pit_line_both_short_re = re.compile(
        r'^(\d+)\s+'
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'
        r'(.+?)\s+'
        r'(\d{1,2}:\d{2}:\d{2}\.\d{3})\s+'
        r'(.+?)\s+'
        r'(\d{2}\.\d{3})\s+'
        r'(\d{2}\.\d{3})'
    )

    # Driver-to-car mapping for orphaned pit stops (PDF page split lost the car number header)
    # These were manually identified from the extracted PDF text
    driver_to_car = {
        "B. KEATING": "33", "N. VARRONE": "33", "J. EDGAR": "33",       # TF Sport
        "S. YOLUÇ": "34", "P. DEMPSEY": "34", "C. EASTWOOD": "34",     # Racing Team Turkey
        "F. MAKOWIECKI": "36", "V. MARTINS": "36", "J. GOUNON": "36",  # Alpine #36
        "P. UMBRÄRESCU": "87", "C. SCHMID": "87", "J. LÓPEZ": "87",   # Akkodis ASP
        "R. ANDRADE": "61", "M. MARTIN": "61", "M. BERRY": "61",      # AF Corse #61
    }

    rows = []
    current_car = None

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line.startswith("---"):
                continue  # Skip page headers but DON'T reset current_car
            if not line:
                current_car = None  # Blank line = end of car block
                continue

            # Car number line — standalone number (or "007"/"009")
            if re.match(r'^\d{1,3}$', line):
                current_car = line
                continue

            # Skip continuation lines like "COSTA" from "FÉLIX DA\nCOSTA"
            if not line[0].isdigit():
                continue

            # Try each regex pattern
            match = pit_line_re.match(line)
            if not match:
                match = pit_line_short_re.match(line)
            if not match:
                match = pit_line_both_short_re.match(line)

            if match:
                stop_num, time_in, driver_in, time_out, driver_out, duration, cumulative = match.groups()

                # If we lost the car number (PDF page split), look up from driver name
                car = current_car
                if car is None:
                    car = driver_to_car.get(driver_in.strip())
                    if car:
                        current_car = car  # Set for subsequent stops of this car

                if car is None:
                    continue  # Skip if we can't identify the car

                rows.append({
                    "car_number": car,
                    "stop_number": int(stop_num),
                    "time_in_raw": time_in,
                    "driver_in": driver_in.strip(),
                    "time_out_raw": time_out,
                    "driver_out": driver_out.strip(),
                    "pit_duration_s": parse_time_to_seconds(duration),
                    "cumulative_s": parse_time_to_seconds(cumulative),
                })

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
