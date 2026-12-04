"""
EnduroMetrics — Build the static site's dataset.

Reads the SQLite export of the dbt marts and writes site/data/race.json:
every chart and every number quoted in the Alpine #35 narrative comes
from this file, so the story cannot drift away from the data.

Usage:
    python scripts/build_site_data.py
"""
import csv
import json
import math
import os
import re
import sqlite3

import numpy as np
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(PROJECT_ROOT, "db", "endurometrics.db")
WEATHER_CSV = os.path.join(PROJECT_ROOT, "data", "race", "06_hour_6", "26_Weather_Race_Hour_6.CSV")
OUT_PATH = os.path.join(PROJECT_ROOT, "site", "data", "race.json")

ALPINE, BMW = "35", "15"
RACE_LAPS = 242
EXTRA_STOP_LAP = 213


def parse_gap(gap) -> float | None:
    """Al Kamel gap strings ('56.996', "1'17.818", '') to seconds; None if lapped."""
    if gap is None or str(gap).strip() == "":
        return 0.0
    gap = str(gap).strip()
    if "lap" in gap.lower():
        return None
    m = re.match(r"^(?:(\d+)')?(\d+(?:\.\d+)?)$", gap)
    if not m:
        return None
    return int(m.group(1) or 0) * 60 + float(m.group(2))


def r(x, nd=3):
    """Round for JSON, keeping None/NaN as null."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return None
    return round(float(x), nd)


def load(conn) -> dict[str, pd.DataFrame]:
    q = lambda sql: pd.read_sql(sql, conn)
    laps = q("SELECT * FROM stg_laps ORDER BY car_number, lap_number")
    for col in ("is_clean_lap", "is_pit_in", "is_pit_out"):
        laps[col] = laps[col].astype(bool)
    return {
        "laps": laps,
        "cars": q("SELECT * FROM dim_cars ORDER BY final_position"),
        "stints": q("SELECT * FROM fct_stints ORDER BY car_number, stint_number"),
        "pits": q("SELECT * FROM stg_pit_stops ORDER BY car_number, stop_number"),
        "hourly": q("SELECT hour, position, car_number, class, laps, gap_first_s FROM stg_classification ORDER BY hour, position"),
        "gap": q(f"SELECT lap_number, gap_to_bmw15_s, gap_to_leader_s FROM fct_gap_evolution WHERE car_number = '{ALPINE}' ORDER BY lap_number"),
    }


def weather() -> dict:
    with open(WEATHER_CSV, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f, delimiter=";"))
    col = lambda k: [float(row[k]) for row in rows if row[k]]
    air, track, hum, rain = col("AIR_TEMP"), col("TRACK_TEMP"), col("HUMIDITY"), col("RAIN")
    return {
        "air": [min(air), max(air)], "track": [min(track), max(track)],
        "humidity": [min(hum), max(hum)], "rain_readings": sum(1 for x in rain if x > 0),
        "readings": len(rows), "date": rows[0]["TIME_UTC_STR"].split(" ")[0],
    }


def positions_by_lap(laps: pd.DataFrame) -> pd.DataFrame:
    """Overall running position at the end of each lap (rank by elapsed time)."""
    laps = laps.copy()
    laps["pos"] = laps.groupby("lap_number")["elapsed_s"].rank(method="first").astype(int)
    return laps


def stop_losses(laps: pd.DataFrame, stints: pd.DataFrame, pits: pd.DataFrame, cars: set) -> pd.DataFrame:
    """Time lost by every stop: in-lap + out-lap minus twice the local clean pace (±8 laps)."""
    rows = []
    for car in cars:
        L = laps[laps["car_number"] == car].set_index("lap_number")
        S = stints[stints["car_number"] == car].sort_values("stint_number")["total_laps"].astype(int).tolist()
        P = pits[pits["car_number"] == car].sort_values("stop_number").reset_index(drop=True)
        for i, (lin, p) in enumerate(zip(L.index[L["is_pit_in"]], P.itertuples())):
            if lin + 1 not in L.index or i >= len(S):
                continue
            win = L.loc[lin - 8:lin + 9]
            ref = win[win["is_clean_lap"]]["lap_time_s"].median()
            rows.append({"car": car, "stop": i + 1, "lap": int(lin), "pit": p.pit_duration_s,
                         "loss": L.loc[lin, "lap_time_s"] + L.loc[lin + 1, "lap_time_s"] - 2 * ref,
                         "refill": S[i], "change": bool(p.is_driver_change),
                         "green": set(L.loc[lin - 1:lin + 1, "flag"]) <= {"GF"}})
    return pd.DataFrame(rows)


def stop_cost_model(sl: pd.DataFrame) -> tuple[float, float, int, float, float]:
    """Fit loss = fixed + k * laps_refilled on energy-only stops (green, no driver change,
    40-75s in the pit lane: longer = tyres too, shorter = drive-through). The fixed part is
    what one more stop costs when the total energy put in the car stays the same."""
    e = sl[sl["green"] & ~sl["change"] & sl["pit"].between(40, 75)
           & (sl["loss"] - sl["pit"]).between(0, 15)]  # drop stops whose laps don't match the pit record
    k, fixed = np.polyfit(e["refill"], e["loss"], 1)
    loo = [np.polyfit(e.drop(i)["refill"], e.drop(i)["loss"], 1)[1] for i in e.index]  # leave-one-out range
    return float(fixed), float(k), len(e), float(min(loo)), float(max(loo))


def gap_decomposition(a: pd.DataFrame, b: pd.DataFrame) -> dict:
    """Split Alpine − BMW elapsed time lap by lap into exclusive buckets. Exact: sums to the final gap."""
    j = pd.DataFrame({"d": a["lap_time_s"] - b["lap_time_s"],
                      "pit": a["is_pit_in"] | a["is_pit_out"] | b["is_pit_in"] | b["is_pit_out"],
                      "flag": ~a["flag"].isin(["GF", "FF"]) | ~b["flag"].isin(["GF", "FF"]),  # FF = chequered flag
                      "clean": a["is_clean_lap"] & b["is_clean_lap"], "drv": a["driver_name"]})
    pit = j["pit"]
    lap1 = ~pit & (j.index == 1)
    fcy = ~pit & ~lap1 & j["flag"]
    clean = ~pit & ~lap1 & ~fcy & j["clean"]
    other = ~(pit | lap1 | fcy | clean)
    by_driver = j[clean].groupby("drv")["d"].agg(["count", "mean", "sum"])
    return {
        "pace": float(j.loc[clean, "d"].sum()), "pace_laps": int(clean.sum()),
        "pace_per_lap": float(j.loc[clean, "d"].mean()),
        "pits": float(j.loc[pit, "d"].sum()), "fcy": float(j.loc[fcy, "d"].sum()),
        "fcy_laps": j.index[fcy].astype(int).tolist(),
        "rest": float(j.loc[lap1 | other, "d"].sum()),
        "drivers": [{"driver": drv, "laps": int(x["count"]), "per_lap": r(x["mean"]), "total": r(x["sum"], 1)}
                    for drv, x in by_driver.iterrows()],
    }


def build_facts(d: dict) -> dict:
    laps, cars, stints, pits, gap = d["laps"], d["cars"], d["stints"], d["pits"], d["gap"]
    hyper = set(cars[cars["class"] == "HYPERCAR"]["car_number"])
    cars = cars.assign(gap_s=cars["gap_first"].apply(parse_gap))

    a_laps = laps[laps["car_number"] == ALPINE].set_index("lap_number")
    b_laps = laps[laps["car_number"] == BMW].set_index("lap_number")
    gap = gap.set_index("lap_number")
    a_pits = pits[pits["car_number"] == ALPINE]["pit_duration_s"].tolist()
    b_pits = pits[pits["car_number"] == BMW]["pit_duration_s"].tolist()
    a_st = stints[stints["car_number"] == ALPINE]
    b_st = stints[stints["car_number"] == BMW]
    a_stop_laps = a_st["stint_end_lap"].astype(int).tolist()[:-1]
    b_stop_laps = b_st["stint_end_lap"].astype(int).tolist()[:-1]

    # Refuel ceiling: skip opening stints (start on the grid) and final stints (end at the flag)
    hs = stints[stints["car_number"].isin(hyper)]
    last = hs.groupby("car_number")["stint_number"].transform("max")
    mid = hs[(hs["stint_number"] > 1) & (hs["stint_number"] < last)]
    max_stint = int(mid["total_laps"].max())
    first = hs[(hs["stint_number"] == 1) & (hs["car_number"] != ALPINE)]

    first_stop = a_stop_laps[0]
    laps_after_first = RACE_LAPS - first_stop

    # Cost of the extra stop: in-lap + out-lap vs the clean pace of that stint
    s6 = a_st.iloc[5]
    ref = a_laps.loc[int(s6["stint_start_lap"]):EXTRA_STOP_LAP - 1]
    ref_pace = ref[ref["is_clean_lap"]]["lap_time_s"].median()
    extra_cost = a_laps.loc[EXTRA_STOP_LAP, "lap_time_s"] + a_laps.loc[EXTRA_STOP_LAP + 1, "lap_time_s"] - 2 * ref_pace

    alpine_row = cars[cars["car_number"] == ALPINE].iloc[0]
    final_gap = alpine_row["gap_s"]

    # The gross cost above includes refilling 19 laps of energy, which a five-stop race needs
    # too. The counterfactual removes only the fixed cost of a stop, fitted on the whole field.
    sl = stop_losses(laps, stints, pits, hyper)
    stop_fixed, refill_rate, n_fit, fixed_lo, fixed_hi = stop_cost_model(sl)
    projected_gap = final_gap - stop_fixed
    dec = gap_decomposition(a_laps, b_laps)
    assert abs(dec["pace"] + dec["pits"] + dec["fcy"] + dec["rest"] - final_gap) < 0.01, "gap decomposition must close"
    tyre_stops = sl[sl["green"] & ~sl["change"] & sl["pit"].between(74, 84)]["pit"]
    rivals = cars[(cars["car_number"] != ALPINE) & cars["gap_s"].notna()]
    projected_pos = 1 + int((rivals["gap_s"] < projected_gap).sum())

    # 5th-stop swing: lead before Alpine's 5th stop vs after BMW's 5th stop
    lead_before = -gap.loc[a_stop_laps[4] - 1, "gap_to_bmw15_s"]
    lead_after = -gap.loc[b_stop_laps[4] + 1, "gap_to_bmw15_s"]
    window = range(a_stop_laps[4] - 13, b_stop_laps[4])
    both = pd.DataFrame({"a": a_laps["lap_time_s"], "ac": a_laps["is_clean_lap"],
                         "b": b_laps["lap_time_s"], "bc": b_laps["is_clean_lap"]}).loc[list(window)]
    both = both[both["ac"] & both["bc"]]
    pace_gain = float((both["b"] - both["a"]).sum())

    pit_delta_1_5 = sum(a_pits[:5]) - sum(b_pits[:5])
    on_track = final_gap - (sum(a_pits) - sum(b_pits))

    leaders = laps.loc[laps.groupby("lap_number")["elapsed_s"].idxmin(), ["lap_number", "car_number"]]
    laps_led = int((leaders["car_number"] == ALPINE).sum())

    fastest = laps[laps["car_number"].isin(hyper)].groupby("car_number").agg(
        theo=("s1_s", "min"), s2=("s2_s", "min"), s3=("s3_s", "min"))
    fastest["theo"] = fastest["theo"] + fastest["s2"] + fastest["s3"]
    theo_rank = int(fastest["theo"].rank().loc[ALPINE])

    return {
        "laps_led": laps_led,
        "laps_led_bmw": int((leaders["car_number"] == BMW).sum()),
        "final_position": int(alpine_row["final_position"]),
        "final_gap": r(final_gap),
        "stops_alpine": len(a_pits), "stops_bmw": len(b_pits),
        "pit_total_alpine": r(sum(a_pits), 1), "pit_total_bmw": r(sum(b_pits), 1),
        "alpine_pits": [r(x) for x in a_pits], "bmw_pits": [r(x) for x in b_pits],
        "alpine_stop_laps": a_stop_laps, "bmw_stop_laps": b_stop_laps,
        "alpine_stint_laps": a_st["total_laps"].astype(int).tolist(),
        "bmw_stint_laps": b_st["total_laps"].astype(int).tolist(),
        "first_stop_lap": first_stop,
        "rival_first_stint_median": int(first["total_laps"].median()),
        "offset": b_stop_laps[0] - first_stop,
        "max_stint": max_stint,
        "mid_stints": int(len(mid)),
        "mid_stints_at_max": int((mid["total_laps"] >= max_stint).sum()),
        "mid_stint_lengths": mid["total_laps"].astype(int).tolist(),
        "laps_after_first": laps_after_first,
        "avg_stint_needed": r(laps_after_first / 5, 1),
        "laps_after_stop5": RACE_LAPS - a_stop_laps[4],
        "bmw_last_stint": RACE_LAPS - b_stop_laps[4],
        "extra_stop_pit_lane": r(a_pits[5], 1),
        "extra_stop_cost": r(extra_cost, 1),
        "extra_stop_fixed": r(stop_fixed, 1),
        "extra_stop_energy": r(extra_cost - stop_fixed, 1),
        "refill_rate": r(refill_rate, 2), "stop_model_n": n_fit,
        "extra_stop_fixed_lo": r(fixed_lo, 1), "extra_stop_fixed_hi": r(fixed_hi, 1),
        "projected_gap_lo": r(final_gap - fixed_hi, 1), "projected_gap_hi": r(final_gap - fixed_lo, 1),
        "p4_needs": r(final_gap - rivals["gap_s"].sort_values().iloc[3], 1),
        "projected_gap": r(projected_gap, 1),
        "projected_position": projected_pos,
        "podium_needs": r(final_gap - rivals["gap_s"].sort_values().iloc[2], 1),
        "gap_pace": r(dec["pace"], 1), "gap_pace_laps": dec["pace_laps"], "gap_pace_per_lap": r(dec["pace_per_lap"], 2),
        "gap_pits": r(dec["pits"], 1), "gap_fcy": r(dec["fcy"], 1), "fcy_laps": dec["fcy_laps"],
        "gap_rest": r(dec["rest"], 1),
        "pace_by_driver": dec["drivers"],
        "stop1_pit": r(a_pits[0], 1), "tyre_stop_median": r(tyre_stops.median(), 1),
        "stint2_deg": r(a_st.iloc[1]["degradation_s"], 1),
        "gap_at_130": r(gap.loc[130, "gap_to_bmw15_s"], 2),
        "gap_at_148": r(gap.loc[148, "gap_to_bmw15_s"], 2),
        "gap_at_152": r(gap.loc[152, "gap_to_bmw15_s"], 2),
        "lead_130": r(-gap.loc[130, "gap_to_bmw15_s"], 2),
        "lead_152": r(-gap.loc[152, "gap_to_bmw15_s"], 2),
        "lead_180": r(-gap.loc[180, "gap_to_bmw15_s"], 1),
        "lead_before_stop5": r(lead_before, 1),
        "lead_210": r(lead_after, 1),
        "stop5_alpine": r(a_pits[4], 1), "stop5_bmw": r(b_pits[4], 1),
        "stop5_swing": r(a_pits[4] - b_pits[4], 1),
        "stop5_on_track": r((lead_after - lead_before) + a_pits[4] - b_pits[4], 1),
        "pace_gain": r(abs(pace_gain), 1),
        "gap_pre_extra": r(gap.loc[EXTRA_STOP_LAP - 1, "gap_to_bmw15_s"], 1),
        "gap_post_extra": r(gap.loc[EXTRA_STOP_LAP + 1, "gap_to_bmw15_s"], 1),
        "pit_delta_1_5": r(pit_delta_1_5, 1),
        "pit_gain_1_5": r(abs(pit_delta_1_5), 1),
        "on_track_delta": r(on_track, 1),
        "theoretical_rank": theo_rank,
        "rival_gaps": sorted(r(x) for x in rivals["gap_s"]),
    }


def build(d: dict) -> dict:
    laps, cars, stints, pits = positions_by_lap(d["laps"]), d["cars"], d["stints"], d["pits"]

    # Lap of each pit stop = the n-th in-lap of that car
    in_laps = laps[laps["is_pit_in"]].sort_values(["car_number", "lap_number"])
    in_laps = in_laps.assign(stop_number=in_laps.groupby("car_number").cumcount() + 1)
    pits = pits.merge(in_laps[["car_number", "stop_number", "lap_number"]], on=["car_number", "stop_number"], how="left")

    leaders = laps.loc[laps.groupby("lap_number")["elapsed_s"].idxmin()].sort_values("lap_number")

    classification = [{
        "pos": int(c["final_position"]), "car": c["car_number"], "team": c["team"], "class": c["class"],
        "make": c["manufacturer"], "drivers": c["drivers"], "laps": int(c["total_laps"]),
        "gap": c["gap_first"] or "", "gap_s": r(parse_gap(c["gap_first"])),
        "stops": int(c["total_pit_stops"]), "pit_time": r(c["total_pit_time_s"], 1),
    } for c in cars.to_dict("records")]

    duel = {}
    for car in (ALPINE, BMW):
        sub = laps[laps["car_number"] == car]
        duel[car] = {
            "lap": sub["lap_number"].astype(int).tolist(),
            "t": [r(x) for x in sub["lap_time_s"]],
            "s1": [r(x) for x in sub["s1_s"]], "s2": [r(x) for x in sub["s2_s"]], "s3": [r(x) for x in sub["s3_s"]],
            "el": [r(x) for x in sub["elapsed_s"]],
            "drv": sub["driver_name"].tolist(),
            "pos": sub["pos"].astype(int).tolist(),
            "pin": sub["is_pit_in"].astype(int).tolist(),
            "pout": sub["is_pit_out"].astype(int).tolist(),
            "clean": sub["is_clean_lap"].astype(int).tolist(),
            "flag": sub["flag"].tolist(),
        }
    duel["gap"] = [r(x) for x in d["gap"]["gap_to_bmw15_s"]]

    return {
        "meta": {
            "event": "FIA WEC — 6 Hours of São Paulo 2026",
            "circuit": "Autódromo José Carlos Pace (Interlagos)",
            "lap_km": 4.309, "race_laps": RACE_LAPS, "distance_km": 1042.44,
            "cars": len(cars), "laps_total": int(len(laps)), "pit_stops": int(len(pits)),
            "weather": weather(),
        },
        "facts": build_facts(d),
        "classification": classification,
        "hourly": [{"h": int(x["hour"]), "pos": int(x["position"]), "car": x["car_number"],
                    "class": x["class"], "laps": int(x["laps"])} for x in d["hourly"].to_dict("records")],
        "leaders": leaders["car_number"].tolist(),
        "stints": [{"car": s.car_number, "n": int(s.stint_number), "from": int(s.stint_start_lap),
                    "to": int(s.stint_end_lap), "laps": int(s.total_laps), "driver": s.driver,
                    "pace": r(s.avg_pace_s), "best": r(s.best_lap_s)} for s in stints.itertuples()],
        "pits": [{"car": p.car_number, "n": int(p.stop_number), "lap": None if pd.isna(p.lap_number) else int(p.lap_number),
                  "dur": r(p.pit_duration_s), "change": bool(p.is_driver_change),
                  "din": p.driver_in, "dout": p.driver_out} for p in pits.itertuples()],
        "duel": duel,
    }


def main():
    conn = sqlite3.connect(DB_PATH)
    data = build(load(conn))
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Wrote {OUT_PATH} ({os.path.getsize(OUT_PATH) / 1024:.0f} KB)")
    for k in ("laps_led", "final_gap", "extra_stop_cost", "extra_stop_fixed", "refill_rate", "stop_model_n", "projected_gap", "projected_position", "podium_needs", "gap_pace", "gap_pits", "gap_fcy", "gap_rest", "pace_by_driver", "stop1_pit", "tyre_stop_median", "stint2_deg"):
        print(f"  {k:20s} {data['facts'][k]}")


if __name__ == "__main__":
    main()
