<div align="center">
  <!-- NOTE: Add a really cool cover image here -->
  <!-- <img src="docs/cover.png" alt="EnduroMetrics" width="100%"> -->
  
  <h1>🏁 EnduroMetrics — 6H São Paulo 2026</h1>
  <p><strong>Advanced Race Intelligence Platform & Strategic Forensics</strong></p>

  [![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)](#)
  [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](#)
  [![dbt](https://img.shields.io/badge/dbt-FF694B?style=for-the-badge&logo=dbt&logoColor=white)](#)
  [![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](#)
  [![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)

  <br>
  
  *They led 102 laps. They had the fastest car. They lost by 57 seconds.*
</div>

---

A **data engineering and telemetry forensics case study** built on official FIA WEC timing data. From raw Al Kamel Systems CSVs/PDFs to an interactive, 60fps-animated dashboard that dissects — lap by lap — how Alpine Endurance Team's #35 threw away a race they were destined to win.

**👉 [View Live Dashboard](#) <!-- Put your deployed Render URL here -->**

---

## 🎥 Dashboard Preview

> **[ACTION REQUIRED]** *Record a sleek 15-second screen capture of the Live Tracker running and the Alpine Case Study "What-If" slider moving. Convert it to a GIF or WebM and place it here.*
> 
> `![EnduroMetrics Demo](docs/demo.gif)`

---

## 📊 The Case: Alpine #35 — The Race That Slipped Away

Alpine Endurance Team's #35 (Habsburg / Félix da Costa / Milesi) ran the most aggressive strategy on the grid: **stop first, lead longer**. It worked like clockwork for 130 laps. Then the data tells a different story.

### The Timeline

| Phase | What Happened |
|-------|---------------|
| **V1-V130** | Strategy works perfectly. Alpine leads comfortably, rotating pits ~14 laps before BMW |
| **V130-V152** | BMW closes from **-4.73s to -0.40s** — 22 laps of relentless erosion |
| **V153** | Alpine pits (4th stop), swaps to Milesi. Exits ~P10, 91s behind |
| **V154-V180** | Milesi rebuilds a **15s lead** on fresh tires |
| **V194** | Alpine pits (5th stop). Still leading by ~8s |
| **V209** | BMW finally pits. Alpine leads again... but by only **1.2s** |
| **V210-V212** | Milesi leads for 3 laps. The tank is almost empty |
| **V213** | **6th pit — fuel splash only (46s).** A tire change takes ~80s. This was survival mode |
| **V214-V242** | Gap explodes from -2.9s to +57s. Finishes **P10** |

### The Numbers

| Metric | Alpine #35 | BMW #15 (Winner) |
|--------|-----------|------------------|
| Laps Led | **102** | — |
| Pit Stops | 6 | 5 |
| Total Pit Time | 428.3s | 387.5s |
| Gap at V210 | **Leading by 1.2s** | — |
| Gap at V214 (post-pit) | +47.5s | — |
| Final Result | P10 (+57.0s) | **P1** |

### Root Cause

Milesi pushed **+0.3-0.5s/lap faster than necessary** during stints 5-6. On a wet track (60-92% humidity), that extra pace burned fuel the model didn't account for. By V213, the tank was empty — 19 laps into a stint that should have lasted 30+.

**Without the 6th pit, Alpine wins by ~14 seconds.** The data proves it.

---

## 🏗️ Architecture

```
Al Kamel Systems → Python ETL → PostgreSQL → dbt → SQLite (Local/Cloud) → Streamlit Dashboard
       (CSV/PDF)     (extract)     (store)     (model)    (export)         (visualize)
```

### Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| **Source** | Al Kamel Systems | Official FIA WEC timing data (CSV + PDF) |
| **Ingestion** | Python (requests, pdfplumber) | Download and parse raw timing sheets |
| **Storage** | PostgreSQL 16 (Docker) | Raw data warehouse for ETL |
| **Modeling** | dbt-postgres | Staging views → Analytical marts |
| **Dashboard** | Streamlit + Plotly + SQLite | Interactive race intelligence, lightweight cloud deployment (Render) |

### Data Pipeline

```mermaid
graph LR
    A[Al Kamel Systems] -->|CSV/PDF| B[download_race_data.py]
    B --> C[data/race/]
    C -->|extract| D[extract_pdfs.py]
    C -->|load| E[load_to_postgres.py]
    E --> F[(PostgreSQL)]
    F -->|staging| G[dbt views]
    G -->|marts| H[dbt tables]
    H --> I[Streamlit Dashboard]
```

### dbt Model Lineage

| Layer | Model | What It Does | Rows |
|-------|-------|-------------|------|
| **staging** | `stg_laps` | Clean lap timing, `is_clean_lap` flag (strips pit/FCY/formation laps) | 8,015 |
| **staging** | `stg_pit_stops` | Normalized pit stops with driver change detection | 184 |
| **staging** | `stg_classification` | Hourly classification with numeric gap parsing | 210 |
| **marts** | `dim_cars` | Car dimension — team, class, final position, pit summary | 35 |
| **marts** | `fct_stints` | Race stints with avg pace, degradation rate, and clean lap counts | 215 |
| **marts** | `fct_gap_evolution` | Lap-by-lap gap to leader + gap to BMW #15 (for Alpine analysis) | 8,015 |
| **marts** | `fct_pit_strategy` | Hypercar pit strategy comparison across all LMGT3/Hypercar entries | 17 |

---

## 🖥️ Dashboard Pages

| Page | What You See |
|------|-------------|
| **Home** | Race overview KPIs, featured Alpine case study teaser |
| **Race Overview** | Hourly leader progression, lap-time distributions, position evolution |
| **Pit Strategy** | Side-by-side pit timeline, strategy comparison table across all Hypercars |
| **Alpine Case Study** | 4-phase narrative, gap evolution charts, stint analysis, cause chain, what-if projection |
| **Live Tracker** | Real-time animated track replay on Interlagos SVG spline with interactive telemetry board & physical gap interpolation |

### i18n Support
The entire dashboard supports **7 languages**: 🇬🇧 English, 🇧🇷 Português, 🇮🇹 Italiano, 🇩🇪 Deutsch, 🇪🇸 Español, 🇫🇷 Français, 🇯🇵 日本語

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/Cavalchi/EnduroSaoPaulo.git
cd EnduroSaoPaulo

# 2. Setup environment
cp .env.example .env
pip install -r requirements.txt

# 3. Start PostgreSQL
docker compose up -d

# 4. Load data
python scraping/load_to_postgres.py

# 5. Run dbt models
cd dbt
pip install dbt-postgres
dbt run --profiles-dir . --project-dir .

# 6. Launch dashboard
cd ../streamlit
streamlit run app.py
```

---

## 📁 Project Structure

```
EnduroSaoPaulo/
├── data/
│   ├── race/
│   │   ├── 01_hour_1/          # Hourly classification + timing CSVs
│   │   ├── ...
│   │   └── 06_hour_6/          # Final hour data (Analysis, Pit Stops, Weather)
│   └── championship/           # Championship standings
├── db/
│   └── init.sql                # PostgreSQL schema (raw/staging/marts)
├── dbt/
│   ├── models/
│   │   ├── staging/            # stg_laps, stg_pit_stops, stg_classification
│   │   ├── marts/              # dim_cars, fct_stints, fct_gap_evolution, fct_pit_strategy
│   │   └── sources.yml
│   ├── dbt_project.yml
│   └── profiles.yml
├── scraping/
│   └── load_to_postgres.py     # CSV/PDF → PostgreSQL loader
├── scripts/
│   └── alpine_analysis.py      # Standalone analysis (gap dynamics, stint comparison)
├── streamlit/
│   ├── app.py                  # Landing page with KPIs and case study teaser
│   ├── pages/
│   │   ├── 1_📊_Race_Overview.py   # Leader progression, lap distributions
│   │   ├── 2_⛽_Pit_Strategy.py    # Pit timeline, strategy comparison table
│   │   ├── 3_🔍_Alpine_Case_Study.py  # 4-phase narrative, cause chain, verdict
│   │   └── 4_⏱️_Live_Tracker.py    # High-speed circuit replay & live telemetry
│   └── utils/
│       ├── db.py               # Database connection + query helper
│       ├── charts.py           # Plotly chart builders
│       ├── components.py       # Reusable UI components (header, footer, KPIs)
│       ├── i18n.py             # 7-language translation dictionary
│       └── icons.py            # SVG icon definitions
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

---

## 📈 Key Findings

1. **Alpine's raw pace was elite** — 2nd fastest theoretical lap across the entire field (1:25.718)
2. **The "stop first" strategy worked** — For 130 laps, Alpine's rotation of fresh tires vs old rubber gave them consistent track position
3. **BMW's pressure was the catalyst** — 22 laps of closing 0.2-0.4s/lap forced Alpine into a reactive pit window
4. **15s of advantage evaporated to 1.2s** — Milesi attacked when he should have managed. Every extra tenth burned fuel on a wet track
5. **The 6th pit was fuel-only (46s)** — Not a tire change (~80s). Pure splash-and-dash to survive to the flag
6. **Wet conditions amplified everything** — 60-92% humidity meant higher fuel consumption than the team's dry-calibrated model predicted
7. **Without the 6th pit, Alpine wins by ~14s** — The what-if projection confirms it

---

## 👤 Author

**João Pedro Cavalchi de Carvalho** — Data Engineer & Race Strategy Analyst

---

## 📝 License

This project is for educational and portfolio purposes. Race data © Al Kamel Systems / FIA WEC.
