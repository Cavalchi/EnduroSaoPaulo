# 🏁 EnduroMetrics — FIA WEC 6H São Paulo 2026

A **data engineering case study** analyzing the FIA World Endurance Championship 6 Hours of São Paulo 2026, with a deep-dive into how Alpine #35 led 102 laps but finished P10 due to a strategic fuel miscalculation.

## 📊 The Case Study

Alpine Endurance Team's car #35 (Habsburg / Félix da Costa / Milesi) dominated the race, leading **102 out of 242 laps** — more than any other car. Yet they finished **P10**, 57 seconds behind the winner.

**What happened?** Our lap-by-lap analysis proves that an unplanned 6th pit stop (a fuel splash) on lap 213 cost them the race. Without it, they would have won by ~14 seconds.

| Metric | Alpine #35 | BMW #15 (Winner) |
|--------|-----------|------------------|
| Laps Led | 102 | — |
| Total Pit Stops | 6 | 5 |
| Total Pit Time | 428.3s | 387.5s |
| Gap at Lap 210 | **LEADING by 1.2s** | — |
| Gap at Lap 214 (post-pit) | +47.5s | — |
| Final Position | P10 (+57.0s) | P1 |

## 🏗️ Architecture

```
Al Kamel PDF/CSV → Python ETL → PostgreSQL → dbt → Streamlit Dashboard
```

### Tech Stack
- **Data Collection**: Python (requests, pdfplumber)
- **Storage**: PostgreSQL 16 (Docker)
- **Transformation**: dbt-postgres
- **Visualization**: Streamlit + Plotly (interactive dashboard)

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

| Layer | Model | Description | Rows |
|-------|-------|-------------|------|
| **staging** | `stg_laps` | Cleaned lap timing + `is_clean_lap` flag | 8,015 |
| **staging** | `stg_pit_stops` | Normalized pit stops + driver change detection | 184 |
| **staging** | `stg_classification` | Hourly classification with numeric gaps | 210 |
| **marts** | `dim_cars` | Car dimension (team, position, pit summary) | 35 |
| **marts** | `fct_stints` | Race stints with pace & degradation analysis | 215 |
| **marts** | `fct_gap_evolution` | Lap-by-lap gap to leader & BMW #15 | 8,015 |
| **marts** | `fct_pit_strategy` | Hypercar pit strategy comparison | 17 |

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

# 5. Run dbt
cd dbt
pip install dbt-postgres
dbt run --profiles-dir . --project-dir .
```

## 📁 Project Structure

```
EnduroSaoPaulo/
├── data/
│   ├── race/
│   │   ├── 01_hour_1/          # Classification CSVs + PDFs
│   │   ├── 02_hour_2/
│   │   ├── ...
│   │   └── 06_hour_6/          # Full race data (Analysis, Pit Stops, Weather, etc.)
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
│   └── alpine_analysis.py      # Standalone lap-by-lap analysis script
├── streamlit/
│   ├── app.py                  # Landing page
│   ├── pages/
│   │   ├── 1_📊_Race_Overview.py
│   │   ├── 2_⛽_Pit_Strategy.py
│   │   └── 3_🔍_Alpine_Case_Study.py
│   └── utils/                  # db, charts, components, i18n, icons
├── download_race_data.py       # Al Kamel data downloader
├── extract_pdfs.py             # PDF → text extractor
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## 📈 Key Findings

1. **Alpine's pace was elite** — 2nd fastest average clean lap pace (86.8s) across the field
2. **Milesi pushed too hard** — His stint 6 average of 86.771s was faster than Vanthoor's BMW, burning excess fuel
3. **The 6th pit was only 46s** — No tire change, pure fuel splash. Confirming fuel miscalculation
4. **Only 19 laps between pit 5 and 6** — vs 40+ lap stints earlier. They ran out of fuel window
5. **Wet conditions amplified the error** — Track was wet, increasing fuel consumption beyond simulations

## 📝 License

This project is for educational and portfolio purposes. Race data © Al Kamel Systems / FIA WEC.
