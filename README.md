<div align="center">

# 🏁 EnduroMetrics — 6H São Paulo 2026

**How Alpine #35 led 102 laps and finished tenth — a case study on official FIA WEC timing data**

[![Live site](https://img.shields.io/badge/Live-wecsp.netlify.app-FF6B35?style=for-the-badge)](https://wecsp.netlify.app)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](#architecture)
[![dbt](https://img.shields.io/badge/dbt-FF694B?style=for-the-badge&logo=dbt&logoColor=white)](#architecture)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](#architecture)

*They led 102 laps. They finished +57.0s behind the winner, in P10.*

</div>

---

An end-to-end data project: official Al Kamel Systems timing sheets → Python ETL → PostgreSQL → dbt → a static, bilingual (EN/PT) site with a lap-by-lap race timeline, a what-if simulator and an animated replay on the Interlagos layout.

## The case

Alpine #35 (Habsburg / Félix da Costa / Milesi) led more laps than any other car. The timing data shows the race wasn't lost at the end — the decisive moment was **lap 27**.

| Chapter | Laps | What the data shows |
|---|---|---|
| **1 · The offset** | 1–130 | Alpine made its first stop on **lap 27**; the rest of the Hypercar field ran ~43 laps. Alpine was now 16 laps out of sync: it led for ~25 laps after every BMW stop. That rhythm produced the 102 laps led. |
| **2 · The hunt** | 130–153 | 16 laps deeper into his stint, Félix da Costa saw BMW cut the lead from 4.73s to 0.40s in 22 laps. |
| **3 · False hope** | 154–210 | Milesi rebuilt a 14.8s lead and was 1.6s *faster* than BMW on the clean laps that followed. The lead fell to 1.2s in the pit lane: Alpine's 5th stop took 82.7s, BMW's 68.9s. |
| **4 · The extra stop** | 211–242 | A 46.2s stop on lap 213 — Alpine's 6th, one more than BMW. Gross cost 50.5s (in-lap + out-lap), of which ~41s is the fixed cost of a stop; the rest is energy any strategy needs. Final gap: +57.0s, P10. |

### Why the sixth stop was unavoidable

After the opening stint, **no Hypercar ran more than 43 laps on one stop** (8 of 72 stints reached it). From lap 27, Alpine had 215 laps left: five stops in total required five stints of *exactly* 43 laps. It ran 42, 42, 42, 41 — by lap 69 a sixth stop was mathematically certain.

### Where the 57.0s went

Exact lap-by-lap split of Alpine − BMW (the pipeline asserts it closes on the official gap):

| | Laps | Seconds |
|---|---:|---:|
| Pace — laps where both cars were clean (+0.18 s/lap; Habsburg alone +40.9) | 218 | +39.7 |
| Pit cycles — in-laps and out-laps, six stops vs five | 22 | +39.2 |
| Full Course Yellow (lap 46) | 1 | −22.1 |
| Lap 1 | 1 | +0.2 |
| **Final gap** | 242 | **+57.0** |

### Verdict

The track was dry all race (0 of 311 weather readings recorded rain). The lap-27 stop — an energy-only stop by its pit-lane time (53.6s vs a 77.5s median tyre stop) — made a sixth stop unavoidable. A stop's fixed cost, fitted on 13 energy-only Hypercar stops, is **41.3s** (leave-one-out range 35.3–44.2s). Without it Alpine finishes ≈15.7s behind BMW (+12.8 to +21.7s): **P5, not a podium** (that needed 50.3s). The other half of the deficit was pace, concentrated in Habsburg's opening double stint, and a lucky FCY hid 22s of it. The offset bought 102 laps in the lead; it never cost a podium, because there wasn't one.

A full engineering debrief is on the site, in English at [`/report/`](site/report/index.html) and Portuguese at [`/relatorio/`](site/relatorio/index.html).

> **Erratum (Dec 2026).** Earlier versions said "P3 without the extra stop": that charged the stop's gross 50.5s, including energy any strategy must put in the car. Also fixed: the pit-stop PDF parser dropped stops at page breaks (#36, #33, #34, #23 — 184 → 188 stops); stops now come from the official lap CSV and match the official classification for all 35 cars.

**What the timing data can't tell us:** why Alpine stopped on lap 27 (strategy, damage or tyres look the same in the feed), real fuel/energy use, which stops changed tyres, and how the final 19 + 29 lap split was chosen.

---

## Architecture

```
Al Kamel Systems → Python ETL → PostgreSQL → dbt → SQLite snapshot → JSON → static site
   (CSV / PDF)       (ingest)    (warehouse)  (model)   (export)       (build)   (publish)
```

| Layer | Technology | Role |
|---|---|---|
| Source | Al Kamel Systems | Official FIA WEC timing (CSV + PDF), hour by hour |
| Ingestion | Python — `requests`, `pdfplumber` | Download and parse the timing sheets |
| Warehouse | PostgreSQL 16 (Docker) | Raw schema |
| Modeling | dbt-postgres | Staging views → analytical marts |
| Export | SQLite + one JSON file | Snapshot the marts; compute every number the story quotes |
| Site | HTML / CSS / JS, ECharts | Static, bilingual, no server — hosted on Netlify (`netlify.toml` publishes `site/`) |

### dbt models

| Layer | Model | Rows |
|---|---|---:|
| staging | `stg_laps` — lap and sector times, `is_clean_lap` flag | 8,015 |
| staging | `stg_pit_stops` — pit stops with driver changes (from the lap CSV) | 188 |
| staging | `stg_classification` — hourly classification | 210 |
| marts | `dim_cars` — car dimension with final result and pit summary | 35 |
| marts | `fct_stints` — stints with pace, degradation, clean laps | 215 |
| marts | `fct_gap_evolution` — lap-by-lap gap to leader and to BMW #15 | 8,015 |
| marts | `fct_pit_strategy` — Hypercar pit strategy comparison | 17 |

### Definitions

- **Gap to BMW** — difference in cumulative race time at the end of each lap (negative = Alpine ahead).
- **Clean lap** — green flag, not an in-lap or out-lap, not lap 1.
- **Stop cost** — in-lap + out-lap minus twice the local median clean lap (±8 laps). Fitted on energy-only stops as fixed + k × laps refilled; the fixed part is the cost of one more stop.
- **Stint ceiling** — longest stint any Hypercar ran, excluding opening and final stints (observed, not a published rule).
- **Projection** — removes the fixed cost of the sixth stop (not the energy refilled); everything else unchanged. Range = leave-one-out.

---

## Run it

**Just the site** (uses the committed dataset):

```bash
python -m http.server 8600 --directory site
```

**Full pipeline:**

```bash
cp .env.example .env
pip install -r requirements.txt
docker compose up -d                          # PostgreSQL on port 5433
python scripts/download_race_data.py          # timing sheets → data/race/
python scraping/load_to_postgres.py           # CSV → raw schema
cd dbt && dbt run --profiles-dir . --project-dir . && cd ..
python scripts/export_sqlite.py               # marts → db/endurometrics.db
python scripts/build_site_data.py             # SQLite → site/data/race.json
```

## Project structure

```
├── data/                     # Raw Al Kamel timing sheets (CSV / PDF / extracted text)
├── db/
│   ├── init.sql              # PostgreSQL schemas
│   └── endurometrics.db      # SQLite snapshot of the dbt models
├── dbt/models/               # staging/ and marts/
├── scraping/
│   └── load_to_postgres.py   # CSV → PostgreSQL loader
├── scripts/
│   ├── download_race_data.py # Fetch timing sheets from Al Kamel
│   ├── extract_pdfs.py       # PDF → text
│   ├── export_sqlite.py      # PostgreSQL marts → SQLite
│   ├── build_site_data.py    # SQLite → site/data/race.json (all narrative facts)
│   └── alpine_analysis.py    # Exploratory lap-by-lap analysis
├── site/                     # The published static site
│   ├── index.html
│   ├── report/index.html     # Engineering debrief (EN), served at /report/
│   ├── relatorio/index.html  # Engineering debrief (PT), served at /relatorio/
│   ├── assets/               # styles, i18n (EN/PT), charts, replay, app
│   └── data/race.json
├── docker-compose.yml
├── netlify.toml              # Netlify: publish site/ (no build step)
├── render.yaml               # Render static-site blueprint
└── requirements.txt          # Pipeline dependencies
```

## Author

**João Pedro Cavalchi de Carvalho** — Data Engineer & Race Strategy Analyst
