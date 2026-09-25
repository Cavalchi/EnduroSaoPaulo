"""
EnduroMetrics — Alpine #35 Deep Dive Analysis
Lap-by-lap comparison: Alpine #35 vs BMW #15 (winner)
Goal: Understand exactly what cost Alpine the victory at the 6H São Paulo 2026
"""
import csv
import os
from collections import defaultdict

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
ANALYSIS_CSV = os.path.join(DATA_DIR, "race", "06_hour_6", "23_Analysis_Race_Hour_6.CSV")


def parse_time_to_seconds(time_str):
    """Convert timing string (m:ss.mmm or h:mm:ss.mmm) to total seconds."""
    if not time_str or time_str.strip() == "":
        return None
    time_str = time_str.strip()
    parts = time_str.split(":")
    try:
        if len(parts) == 2:
            return float(parts[0]) * 60 + float(parts[1])
        elif len(parts) == 3:
            return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
        else:
            return float(time_str)
    except ValueError:
        return None


def clean_row(row):
    """Strip whitespace and BOM characters from all keys and values in a CSV row."""
    return {k.strip().lstrip("\ufeff").replace("ï»¿", ""): (v.strip() if v else "") for k, v in row.items()}


def load_car_data(filepath, car_number):
    """Load all laps for a specific car from the Analysis CSV."""
    laps = []
    with open(filepath, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for raw_row in reader:
            row = clean_row(raw_row)
            if row.get("NUMBER", "") == car_number:
                lap = {
                    "lap": int(row["LAP_NUMBER"]),
                    "driver": row.get("DRIVER_NAME", ""),
                    "lap_time_raw": row.get("LAP_TIME", ""),
                    "lap_time_s": parse_time_to_seconds(row.get("LAP_TIME", "")),
                    "s1": parse_time_to_seconds(row.get("S1", "")),
                    "s2": parse_time_to_seconds(row.get("S2", "")),
                    "s3": parse_time_to_seconds(row.get("S3", "")),
                    "pit_entry": row.get("CROSSING_FINISH_LINE_IN_PIT", "") == "B",
                    "pit_time_raw": row.get("PIT_TIME", ""),
                    "pit_time_s": parse_time_to_seconds(row.get("PIT_TIME", "")),
                    "flag": row.get("FLAG_AT_FL", ""),
                    "kph": row.get("KPH", ""),
                    "top_speed": row.get("TOP_SPEED", ""),
                    "elapsed": row.get("ELAPSED", ""),
                }
                laps.append(lap)
    return sorted(laps, key=lambda x: x["lap"])


def identify_stints(laps):
    """Group laps into stints (sequences between pit stops)."""
    stints = []
    current_stint = {"laps": [], "driver": None, "number": 0}
    stint_num = 1

    for lap in laps:
        if lap["pit_time_s"] is not None and lap["pit_time_s"] > 30:
            # This lap has pit exit — start of new stint
            if current_stint["laps"]:
                current_stint["number"] = stint_num
                stints.append(current_stint)
                stint_num += 1
            current_stint = {"laps": [lap], "driver": lap["driver"], "number": 0}
        else:
            current_stint["laps"].append(lap)
            if current_stint["driver"] is None:
                current_stint["driver"] = lap["driver"]

        if lap["pit_entry"]:
            # Mark that this stint ends with a pit entry
            current_stint["ends_in_pit"] = True

    # Don't forget the last stint
    if current_stint["laps"]:
        current_stint["number"] = stint_num
        stints.append(current_stint)

    return stints


def analyze_stint(stint):
    """Calculate stats for a single stint."""
    clean_laps = [
        lap for lap in stint["laps"]
        if lap["lap_time_s"] is not None
        and lap["flag"] not in ("FCY",)
        and lap["lap"] > 1  # Skip formation lap
        and not lap["pit_entry"]  # Skip pit entry laps (inflated S3)
        and lap["pit_time_s"] is None  # Skip pit exit laps (inflated S1)
        and lap["lap_time_s"] < 150  # Filter outliers (SC restarts, etc.)
    ]

    if not clean_laps:
        return None

    times = [lap["lap_time_s"] for lap in clean_laps]
    first_laps = times[:3] if len(times) >= 3 else times
    last_laps = times[-3:] if len(times) >= 3 else times

    return {
        "stint_num": stint["number"],
        "driver": stint["driver"],
        "total_laps": len(stint["laps"]),
        "clean_laps": len(clean_laps),
        "first_lap": stint["laps"][0]["lap"],
        "last_lap": stint["laps"][-1]["lap"],
        "avg_pace": sum(times) / len(times),
        "best_lap": min(times),
        "worst_lap": max(times),
        "avg_first_3": sum(first_laps) / len(first_laps),
        "avg_last_3": sum(last_laps) / len(last_laps),
        "degradation": (sum(last_laps) / len(last_laps)) - (sum(first_laps) / len(first_laps)),
        "fcy_laps": sum(1 for lap in stint["laps"] if lap["flag"] == "FCY"),
    }


def format_time(seconds):
    """Format seconds as m:ss.mmm"""
    if seconds is None:
        return "N/A"
    minutes = int(seconds // 60)
    secs = seconds % 60
    return f"{minutes}:{secs:06.3f}"


def print_separator(char="=", width=120):
    print(char * width)


def main():
    print_separator()
    print("  ENDUROMETRICS — ALPINE #35 DEEP DIVE ANALYSIS")
    print("  6 Hours of Sao Paulo 2026 — Lap-by-Lap Breakdown")
    print_separator()

    # Load data for both cars
    alpine_laps = load_car_data(ANALYSIS_CSV, "35")
    bmw_laps = load_car_data(ANALYSIS_CSV, "15")

    print(f"\n  Alpine #35: {len(alpine_laps)} laps loaded")
    print(f"  BMW #15:    {len(bmw_laps)} laps loaded")

    # ================================================================
    # STINT ANALYSIS
    # ================================================================
    alpine_stints = identify_stints(alpine_laps)
    bmw_stints = identify_stints(bmw_laps)

    print(f"\n  Alpine #35: {len(alpine_stints)} stints")
    print(f"  BMW #15:    {len(bmw_stints)} stints")

    # ALPINE STINT BREAKDOWN
    print_separator()
    print("  ALPINE #35 — STINT-BY-STINT BREAKDOWN")
    print_separator()
    print(f"  {'Stint':>5} | {'Driver':<22} | {'Laps':>8} | {'Range':>10} | {'Avg Pace':>10} | {'Best':>10} | {'Deg (L3-F3)':>12} | {'FCY':>4}")
    print("-" * 120)

    alpine_total_clean = 0
    for stint in alpine_stints:
        stats = analyze_stint(stint)
        if stats:
            alpine_total_clean += stats["clean_laps"]
            deg_str = f"{stats['degradation']:+.3f}s" if abs(stats['degradation']) > 0.001 else "0.000s"
            print(f"  {stats['stint_num']:>5} | {stats['driver']:<22} | {stats['clean_laps']:>3}/{stats['total_laps']:<3} | "
                  f"V{stats['first_lap']:>3}-V{stats['last_lap']:<3} | "
                  f"{format_time(stats['avg_pace']):>10} | {format_time(stats['best_lap']):>10} | "
                  f"{deg_str:>12} | {stats['fcy_laps']:>4}")

    # BMW STINT BREAKDOWN
    print_separator()
    print("  BMW #15 — STINT-BY-STINT BREAKDOWN")
    print_separator()
    print(f"  {'Stint':>5} | {'Driver':<22} | {'Laps':>8} | {'Range':>10} | {'Avg Pace':>10} | {'Best':>10} | {'Deg (L3-F3)':>12} | {'FCY':>4}")
    print("-" * 120)

    for stint in bmw_stints:
        stats = analyze_stint(stint)
        if stats:
            deg_str = f"{stats['degradation']:+.3f}s" if abs(stats['degradation']) > 0.001 else "0.000s"
            print(f"  {stats['stint_num']:>5} | {stats['driver']:<22} | {stats['clean_laps']:>3}/{stats['total_laps']:<3} | "
                  f"V{stats['first_lap']:>3}-V{stats['last_lap']:<3} | "
                  f"{format_time(stats['avg_pace']):>10} | {format_time(stats['best_lap']):>10} | "
                  f"{deg_str:>12} | {stats['fcy_laps']:>4}")

    # ================================================================
    # GAP EVOLUTION — Where did Alpine lose time?
    # ================================================================
    print_separator()
    print("  GAP EVOLUTION — Alpine #35 vs BMW #15 (cumulative time)")
    print_separator()

    # Build cumulative time for both cars (excluding pit laps for a "pure" comparison)
    alpine_cumulative = {}
    bmw_cumulative = {}

    cum_time = 0
    for lap in alpine_laps:
        if lap["lap_time_s"]:
            cum_time += lap["lap_time_s"]
            alpine_cumulative[lap["lap"]] = cum_time

    cum_time = 0
    for lap in bmw_laps:
        if lap["lap_time_s"]:
            cum_time += lap["lap_time_s"]
            bmw_cumulative[lap["lap"]] = cum_time

    # Print gap at key moments
    print(f"\n  {'Lap':>5} | {'Alpine Cum.':>12} | {'BMW Cum.':>12} | {'Gap (A-B)':>12} | {'Event':<40}")
    print("-" * 100)

    key_laps = [1, 10, 20, 30, 41, 45, 50, 60, 69, 70, 80, 85, 90, 100,
                111, 112, 120, 127, 130, 140, 152, 153, 160, 169, 170, 180,
                190, 194, 200, 210, 212, 213, 220, 230, 232, 235, 240, 242]

    events = {
        1: "Race start",
        41: "Cadillac #12 loses lead",
        45: "Alpine takes P1 (V46)",
        69: "Alpine pit -> BMW leads (V70)",
        85: "BMW pit -> Alpine leads (V87)",
        111: "Alpine pit -> BMW leads (V112)",
        127: "BMW pit -> Alpine leads (V128)",
        152: "Alpine pit -> BMW leads (V153)",
        169: "BMW pit -> Alpine leads (V170)",
        194: "Alpine last clean lead lap",
        200: "Ferrari #51 leads briefly (V195-200)",
        210: "Alpine retakes lead (V210)",
        212: "Alpine's LAST lap in P1",
        213: "BMW takes lead FOREVER",
        232: "Alpine's UNPLANNED 6th pit",
        242: "FINISH",
    }

    for lap_num in key_laps:
        if lap_num in alpine_cumulative and lap_num in bmw_cumulative:
            a_time = alpine_cumulative[lap_num]
            b_time = bmw_cumulative[lap_num]
            gap = a_time - b_time
            event = events.get(lap_num, "")
            gap_str = f"{gap:+.3f}s"
            marker = " <<<" if lap_num in events else ""
            print(f"  V{lap_num:>3} | {format_time(a_time):>12} | {format_time(b_time):>12} | {gap_str:>12} | {event:<40}{marker}")

    # ================================================================
    # FCY / SAFETY CAR IMPACT
    # ================================================================
    print_separator()
    print("  FCY (FULL COURSE YELLOW) ANALYSIS")
    print_separator()

    alpine_fcy = [lap for lap in alpine_laps if lap["flag"] == "FCY"]
    bmw_fcy = [lap for lap in bmw_laps if lap["flag"] == "FCY"]

    print(f"\n  Alpine #35 FCY laps: {len(alpine_fcy)}")
    print(f"  BMW #15 FCY laps:    {len(bmw_fcy)}")

    if alpine_fcy:
        fcy_ranges = []
        current_start = alpine_fcy[0]["lap"]
        current_end = alpine_fcy[0]["lap"]
        for fcy_lap in alpine_fcy[1:]:
            if fcy_lap["lap"] == current_end + 1:
                current_end = fcy_lap["lap"]
            else:
                fcy_ranges.append((current_start, current_end))
                current_start = fcy_lap["lap"]
                current_end = fcy_lap["lap"]
        fcy_ranges.append((current_start, current_end))

        print(f"\n  FCY Periods:")
        for start, end in fcy_ranges:
            duration = end - start + 1
            print(f"    Laps {start}-{end} ({duration} laps)")

    # ================================================================
    # PIT STOP TIMING — When did each car stop?
    # ================================================================
    print_separator()
    print("  PIT STOP TIMING COMPARISON")
    print_separator()

    print(f"\n  {'':>5} | {'Alpine #35':>30} | {'BMW #15':>30}")
    print(f"  {'Stop':>5} | {'Lap':>5} {'Time':>12} {'Driver Out':<12} | {'Lap':>5} {'Time':>12} {'Driver Out':<12}")
    print("-" * 80)

    alpine_pits = [lap for lap in alpine_laps if lap["pit_time_s"] is not None and lap["pit_time_s"] > 30]
    bmw_pits = [lap for lap in bmw_laps if lap["pit_time_s"] is not None and lap["pit_time_s"] > 30]

    max_stops = max(len(alpine_pits), len(bmw_pits))
    for i in range(max_stops):
        a_str = ""
        b_str = ""
        if i < len(alpine_pits):
            a = alpine_pits[i]
            a_str = f"V{a['lap']:>3} {format_time(a['pit_time_s']):>12} {a['driver']:<12}"
        else:
            a_str = f"{'---':>5} {'---':>12} {'---':<12}"
        if i < len(bmw_pits):
            b = bmw_pits[i]
            b_str = f"V{b['lap']:>3} {format_time(b['pit_time_s']):>12} {b['driver']:<12}"
        else:
            b_str = f"{'---':>5} {'---':>12} {'---':<12}"

        print(f"  {i+1:>5} | {a_str} | {b_str}")

    alpine_total_pit = sum(p["pit_time_s"] for p in alpine_pits)
    bmw_total_pit = sum(p["pit_time_s"] for p in bmw_pits)
    print(f"\n  Total pit time: Alpine = {format_time(alpine_total_pit)} | BMW = {format_time(bmw_total_pit)} | Delta = {alpine_total_pit - bmw_total_pit:+.1f}s")

    # ================================================================
    # LAST HOUR DEEP DIVE (Lap 200+)
    # ================================================================
    print_separator()
    print("  LAST HOUR — LAP-BY-LAP (V200+)")
    print("  This is where it all fell apart for Alpine")
    print_separator()

    print(f"\n  {'Lap':>5} | {'Alpine Time':>12} {'Flag':>5} {'Pit':>5} {'Driver':<18} | {'BMW Time':>12} {'Flag':>5} {'Pit':>5} {'Driver':<18}")
    print("-" * 120)

    alpine_dict = {lap["lap"]: lap for lap in alpine_laps}
    bmw_dict = {lap["lap"]: lap for lap in bmw_laps}

    max_lap = max(
        max(lap["lap"] for lap in alpine_laps),
        max(lap["lap"] for lap in bmw_laps)
    )

    for lap_num in range(200, max_lap + 1):
        a = alpine_dict.get(lap_num)
        b = bmw_dict.get(lap_num)

        a_time = format_time(a["lap_time_s"]) if a and a["lap_time_s"] else "---"
        a_flag = a["flag"] if a else ""
        a_pit = "PIT" if a and a["pit_entry"] else ("OUT" if a and a["pit_time_s"] and a["pit_time_s"] > 30 else "")
        a_driver = a["driver"][:18] if a else ""

        b_time = format_time(b["lap_time_s"]) if b and b["lap_time_s"] else "---"
        b_flag = b["flag"] if b else ""
        b_pit = "PIT" if b and b["pit_entry"] else ("OUT" if b and b["pit_time_s"] and b["pit_time_s"] > 30 else "")
        b_driver = b["driver"][:18] if b else ""

        marker = ""
        if a_pit: marker = " <<<"
        if b_pit: marker = " <<<"

        print(f"  V{lap_num:>3} | {a_time:>12} {a_flag:>5} {a_pit:>5} {a_driver:<18} | {b_time:>12} {b_flag:>5} {b_pit:>5} {b_driver:<18}{marker}")

    # ================================================================
    # WHAT-IF SCENARIO — What if Alpine didn't need the 6th pit?
    # ================================================================
    print_separator()
    print("  WHAT-IF SCENARIO: What if Alpine only needed 5 stops?")
    print_separator()

    alpine_6th_pit_time = alpine_pits[-1]["pit_time_s"] if len(alpine_pits) >= 6 else 0
    # The 6th pit added pit_time PLUS a slow out-lap (lost ~30s in pace)
    estimated_loss_from_6th_pit = alpine_6th_pit_time + 25  # pit time + slow outlap vs normal lap

    final_gap = 56.996  # from classification

    scenario_gap = final_gap - estimated_loss_from_6th_pit
    print(f"\n  Actual result:        P10, +{final_gap:.3f}s behind P1")
    print(f"  6th pit time lost:    ~{estimated_loss_from_6th_pit:.1f}s (pit time + slow outlap)")
    print(f"  Without 6th pit:      Gap would be ~{scenario_gap:+.1f}s")
    print(f"  P5 gap was:           +32.351s (Ferrari #83)")
    print(f"  P4 gap was:           +12.666s (Cadillac #38)")
    print(f"  P3 gap was:           +6.687s (Cadillac #12)")
    print(f"  P2 gap was:           +2.254s (Ferrari #51)")

    if scenario_gap < 32.351:
        print(f"\n  >>> WITHOUT THE 6TH PIT, ALPINE COULD HAVE FINISHED TOP 5!")
    if scenario_gap < 2.254:
        print(f"  >>> THEY COULD HAVE WON THE RACE!")

    print_separator()
    print("  ANALYSIS COMPLETE")
    print_separator()


if __name__ == "__main__":
    main()
