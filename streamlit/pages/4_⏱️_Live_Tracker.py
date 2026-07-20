"""
⏱️ Live Tracker — Accelerated race simulation with real-time gap and positioning on Interlagos.
"""

import sys, os
import json
import streamlit as st
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.db import query
from utils.components import setup_page, render_footer
from utils.i18n import t
from utils.theme import COLORS, TEAM_COLORS

# Page setup
st.set_page_config(page_title="Live Tracker — 6H São Paulo Analysis", page_icon="⏱️", layout="wide", initial_sidebar_state="collapsed")
lang = setup_page("live_tracker")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    f"<div style='margin-bottom:8px'><span style='font-size:1.35rem;font-weight:700'>{t('lt_title', lang)}</span>"
    f"&nbsp;&nbsp;<span style='color:#8B8B9A;font-size:0.85rem'>{t('lt_subtitle', lang)}</span></div>"
    f"<hr style='margin:0 0 12px 0;border:none;height:1px;background:rgba(255,255,255,0.08)'>",
    unsafe_allow_html=True
)

# Scenarios definition
scenarios = {
    "scen1": {
        "title": t("lt_scen1_title", lang),
        "desc": t("lt_scen1_desc", lang),
        "laps": (148, 154),
        "play_speed": 0.04,
        "insights": [
            {"start": 0.15, "end": 0.35, "text": t("lt_scen1_in1", lang)},
            {"start": 0.70, "end": 0.90, "text": t("lt_scen1_in2", lang)}
        ]
    },
    "scen2": {
        "title": t("lt_scen2_title", lang),
        "desc": t("lt_scen2_desc", lang),
        "laps": (194, 209),
        "play_speed": 0.03,
        "insights": [
            {"start": 0.05, "end": 0.20, "text": t("lt_scen2_in1", lang)},
            {"start": 0.50, "end": 0.70, "text": t("lt_scen2_in2", lang)},
            {"start": 0.75, "end": 0.95, "text": t("lt_scen2_in3", lang)}
        ]
    },
    "scen3": {
        "title": t("lt_scen3_title", lang),
        "desc": t("lt_scen3_desc", lang),
        "laps": (209, 214),
        "play_speed": 0.04,
        "insights": [
            {"start": 0.05, "end": 0.25, "text": t("lt_scen3_in1", lang)},
            {"start": 0.70, "end": 0.95, "text": t("lt_scen3_in2", lang)}
        ]
    }
}

# ---------------------------------------------------------------------------
# Data Loading & Checkpoint Computation
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def load_scenario_data(laps):
    q_str = f"""
    WITH lap_ranks AS (
        SELECT 
            car_number,
            lap_number,
            RANK() OVER (PARTITION BY lap_number ORDER BY elapsed_s ASC) as pos
        FROM {os.getenv("DBT_SCHEMA_STAGING", "staging_staging")}.stg_laps
    )
    select 
        t.car_number,
        t.lap_number,
        t.lap_time_s,
        t.s1_s,
        t.s2_s,
        t.s3_s,
        t.elapsed_s,
        t.kph,
        t.pit_time_s,
        r.pos
    from {os.getenv("DBT_SCHEMA_MARTS", "staging_marts")}.fct_stints t
    left join lap_ranks r on t.car_number = r.car_number and t.lap_number = r.lap_number
    where t.car_number in ('35', '15')
      and t.lap_number between {laps[0]} and {laps[1]}
    order by t.car_number, t.lap_number
    """
    try:
        df = query(q_str)
    except Exception:
        # Fallback to staging schema if marts doesn't have it
        q_str = f"""
        WITH lap_ranks AS (
            SELECT 
                car_number,
                lap_number,
                RANK() OVER (PARTITION BY lap_number ORDER BY elapsed_s ASC) as pos
            FROM {os.getenv("DBT_SCHEMA_STAGING", "staging_staging")}.stg_laps
        )
        select 
            t.car_number,
            t.lap_number,
            t.lap_time_s,
            t.s1_s,
            t.s2_s,
            t.s3_s,
            t.elapsed_s,
            t.kph,
            t.pit_time_s,
            r.pos
        from {os.getenv("DBT_SCHEMA_STAGING", "staging_staging")}.stg_laps t
        left join lap_ranks r on t.car_number = r.car_number and t.lap_number = r.lap_number
        where t.car_number in ('35', '15')
          and t.lap_number between {laps[0]} and {laps[1]}
        order by t.car_number, t.lap_number
        """
        df = query(q_str)
    return df

# Build continuous time checkpoints for Alpine #35 and BMW #15 across all scenarios
scenarios_data = {}
for scen_id, scen_info in scenarios.items():
    df_laps = load_scenario_data(scen_info["laps"])
    car_data = {}
    
    for car in ['35', '15']:
        sub = df_laps[df_laps['car_number'] == car].sort_values('lap_number')
        
        times = []
        laps = []
        kph = []
        s1 = []
        s2 = []
        s3 = []
        pos_list = []
        
        for _, row in sub.iterrows():
            l_num = row['lap_number']
            l_time = row['lap_time_s']
            s1_val = row['s1_s']
            s2_val = row['s2_s']
            s3_val = row['s3_s']
            el = row['elapsed_s']
            kph_val = row['kph']
            pos_val = row['pos']
            
            # Start of lap
            times.append(el - l_time)
            laps.append(l_num - 1.0)
            kph.append(kph_val)
            s1.append(s1_val)
            s2.append(s2_val)
            s3.append(s3_val)
            pos_list.append(pos_val)
            
            # End of S1 (~33%)
            times.append(el - l_time + s1_val)
            laps.append(l_num - 1.0 + 0.33)
            kph.append(kph_val)
            s1.append(s1_val)
            s2.append(s2_val)
            s3.append(s3_val)
            pos_list.append(pos_val)
            
            # End of S2 (~66%)
            times.append(el - l_time + s1_val + s2_val)
            laps.append(l_num - 1.0 + 0.66)
            kph.append(kph_val)
            s1.append(s1_val)
            s2.append(s2_val)
            s3.append(s3_val)
            pos_list.append(pos_val)
            
            # End of lap
            times.append(el)
            laps.append(float(l_num))
            kph.append(kph_val)
            s1.append(s1_val)
            s2.append(s2_val)
            s3.append(s3_val)
            pos_list.append(pos_val)
            
        car_data[car] = {
            "times": times,
            "laps": laps,
            "kph": kph,
            "s1": s1,
            "s2": s2,
            "s3": s3,
            "pos": pos_list
        }
        
    # Calculate relative timeline start
    all_times = car_data['35']['times'] + car_data['15']['times']
    if len(all_times) > 0:
        min_time = min(all_times)
        max_time = max(all_times)
        duration = max_time - min_time
        
        for car in ['35', '15']:
            car_data[car]['times'] = [t_pt - min_time for t_pt in car_data[car]['times']]
    else:
        duration = 100.0
        
    scenarios_data[scen_id] = {
        "title": scen_info["title"],
        "desc": scen_info["desc"],
        "duration": duration,
        "car_data": car_data,
        "play_speed": scen_info["play_speed"],
        "pos1": scen_info.get("pos1", "P-"),
        "pos2": scen_info.get("pos2", "P-"),
        "insights": scen_info.get("insights", [])
    }

scenarios_json = json.dumps(scenarios_data)

# i18n translation texts dictionary for client-side JS
i18n_data = {
    "lt_lap": t("lt_lap", lang),
    "lt_gap": t("lt_gap", lang),
    "lt_speed": t("lt_speed", lang),
    "lt_sec": t("lt_sec", lang),
    "lt_telemetry": (
        "TELEMETRIA EM TEMPO REAL" if lang == "pt"
        else "LIVE TELEMETRY" if lang == "en"
        else "TELEMETRIA IN TEMPO REALE" if lang == "it"
        else "LIVE-TELEMETRIE" if lang == "de"
        else "TELEMETRÍA EN VIVO" if lang == "es"
        else "TÉLÉMÉTRIE EN DIRECT" if lang == "fr"
        else "ライブテレメトリー"
    ),
    "scen_context": "Strategist Notes"
}
i18n_json = json.dumps(i18n_data)

# ---------------------------------------------------------------------------
# HTML5/SVG client-side application template
# ---------------------------------------------------------------------------
html_code = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;700&family=Outfit:wght@400;600&display=swap" rel="stylesheet">
  <style>
    body {
      background-color: #0A0A0F;
      color: #FFFFFF;
      font-family: 'Inter', sans-serif;
      margin: 0;
      padding: 0;
      overflow: hidden;
    }
    
    .tracker-container {
      display: flex;
      flex-direction: row;
      gap: 16px;
      width: 100%;
      height: 560px;
      box-sizing: border-box;
    }
    
    /* Premium Glassmorphic Panels */
    .map-panel {
      flex: 2.2;
      background: rgba(20, 20, 25, 0.4);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      position: relative;
      box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    .telemetry-panel {
      flex: 1;
      min-width: 220px;
      max-width: 280px;
      background: rgba(20, 20, 25, 0.4);
      backdrop-filter: blur(12px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 16px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      overflow-y: auto;
      box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }
    
    /* Controls row styling */
    .controls-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      background: rgba(10, 10, 15, 0.6);
      padding: 10px 16px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .controls-left {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    
    .controls-right {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
    /* Input aesthetics */
    select {
      background: rgba(30, 30, 38, 0.6);
      color: #FFFFFF;
      border: 1px solid rgba(255, 255, 255, 0.08);
      padding: 8px 16px;
      border-radius: 8px;
      font-family: 'Inter', sans-serif;
      font-size: 0.9rem;
      cursor: pointer;
      transition: all 0.2s ease;
      backdrop-filter: blur(4px);
    }
    
    select:hover {
      border-color: #FF6B35;
      background: rgba(36, 36, 48, 0.8);
    }
    
    select:focus {
      outline: none;
      border-color: #FF6B35;
      box-shadow: 0 0 0 2px rgba(255, 107, 53, 0.2);
    }
    
    button {
      background: rgba(30, 30, 38, 0.6);
      color: #FFFFFF;
      border: 1px solid rgba(255, 255, 255, 0.08);
      padding: 8px 16px;
      border-radius: 8px;
      cursor: pointer;
      font-family: 'Inter', sans-serif;
      font-size: 0.85rem;
      transition: all 0.2s ease;
      backdrop-filter: blur(4px);
    }
    
    button:hover {
      background: #FF6B35;
      color: #0A0A0F;
      border-color: #FF6B35;
      box-shadow: 0 0 12px rgba(255, 107, 53, 0.4);
    }
    
    button.active {
      background: #FF6B35;
      color: #0A0A0F;
      border-color: #FF6B35;
      font-weight: 600;
      box-shadow: 0 0 10px rgba(255, 107, 53, 0.4);
    }
    
    /* Track canvas wrapper */
    .svg-container {
      flex: 1;
      position: relative;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 0;
      background: rgba(10, 10, 15, 0.3);
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.03);
    }
    
    svg {
      width: 100%;
      height: 100%;
      max-height: 400px;
    }
    
    /* Insight overlay card */
    .insight-modal {
      position: absolute;
      top: 24px;
      left: 24px;
      background: rgba(10, 10, 15, 0.90);
      border: 1px solid rgba(0, 188, 212, 0.4);
      border-left: 4px solid #00BCD4;
      padding: 14px 18px;
      border-radius: 8px;
      font-family: 'Inter', sans-serif;
      max-width: 260px;
      pointer-events: none;
      box-shadow: 0 10px 30px rgba(0,0,0,0.7);
      backdrop-filter: blur(10px);
      transition: opacity 0.5s ease-in-out, transform 0.5s ease-in-out;
      opacity: 0;
      transform: translateY(-10px);
      z-index: 10;
    }
    
    .insight-modal.visible {
      opacity: 1;
      transform: translateY(0);
    }
    
    /* Playback Scrub slider */
    .timeline-row {
      margin-top: 15px;
      display: flex;
      align-items: center;
      gap: 15px;
      background: rgba(10, 10, 15, 0.4);
      padding: 10px 16px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.03);
    }
    
    .timeline-slider {
      flex: 1;
      -webkit-appearance: none;
      background: #1E1E26;
      height: 6px;
      border-radius: 3px;
      outline: none;
      transition: background 0.3s;
    }
    
    .timeline-slider::-webkit-slider-thumb {
      -webkit-appearance: none;
      width: 18px;
      height: 18px;
      border-radius: 50%;
      background: #FF6B35;
      cursor: pointer;
      box-shadow: 0 0 10px rgba(255, 107, 53, 0.8);
      transition: transform 0.1s;
    }
    
    .timeline-slider::-webkit-slider-thumb:hover {
      transform: scale(1.2);
    }
    
    .time-display {
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.9rem;
      width: 60px;
      text-align: right;
      color: #8B8B9A;
      font-weight: 500;
    }
    
    /* Premium telemetry list styles */
    .telemetry-title {
      margin-top: 0;
      color: #F1F5F9;
      font-family: 'Outfit', sans-serif;
      font-size: 1.25rem;
      text-align: center;
      border-bottom: 1px solid rgba(255,255,255,0.08);
      padding-bottom: 10px;
      margin-bottom: 20px;
      letter-spacing: 0.5px;
    }
    
    .lap-grid {
      display: flex;
      justify-content: space-around;
      margin-bottom: 25px;
      gap: 10px;
    }
    
    .lap-card {
      text-align: center;
      background: rgba(10, 10, 15, 0.3);
      padding: 10px 15px;
      border-radius: 10px;
      border: 1px solid rgba(255, 255, 255, 0.05);
      flex: 1;
    }
    
    .lap-num {
      font-family: 'JetBrains Mono', monospace;
      font-size: 1.8rem;
      font-weight: 700;
    }
    
    .lap-card.alpine .lap-num { color: #00BCD4; text-shadow: 0 0 10px rgba(0, 188, 212, 0.4); }
    .lap-card.bmw .lap-num { color: #FFD700; text-shadow: 0 0 10px rgba(255, 215, 0, 0.4); }
    
    .lap-lbl {
      font-size: 0.75rem;
      color: #8B8B9A;
      margin-top: 4px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      font-weight: 500;
    }
    
    .gap-box {
      background: rgba(10, 10, 15, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 10px;
      padding: 14px;
      text-align: center;
      margin-bottom: 25px;
      box-shadow: inset 0 2px 4px rgba(0,0,0,0.3);
    }
    
    .gap-val {
      font-family: 'JetBrains Mono', monospace;
      font-size: 2rem;
      font-weight: 700;
    }
    

    table {
      width: 100%;
      border-collapse: collapse;
      font-family: 'JetBrains Mono', monospace;
      font-size: 0.85rem;
      margin-top: 20px;
    }
    
    th {
      border-bottom: 1px solid rgba(255,255,255,0.12);
      text-align: left;
      color: #8B8B9A;
      padding-bottom: 8px;
      font-weight: 600;
      text-transform: uppercase;
      font-size: 0.75rem;
    }
    
    td {
      padding: 8px 0;
      border-bottom: 1px solid rgba(255,255,255,0.03);
    }
    
    .strat-notes {
      margin-top: 20px;
      background: rgba(0, 188, 212, 0.05);
      border-left: 3px solid #00BCD4;
      padding: 12px 16px;
      border-radius: 0 8px 8px 0;
      font-size: 0.85rem;
      line-height: 1.5;
      color: #E2E8F0;
      border-top: 1px solid rgba(255, 255, 255, 0.02);
      border-bottom: 1px solid rgba(255, 255, 255, 0.02);
      border-right: 1px solid rgba(255, 255, 255, 0.02);
    }
  </style>
</head>
<body>
  <div class="controls-row">
    <div class="controls-left">
      <select id="scen-select"></select>
      <button id="play-pause-btn">▶ Play</button>
    </div>
    <div class="controls-right">
      <button id="speed-1x" class="active">1x</button>
      <button id="speed-2x">2x</button>
      <button id="speed-5x">5x</button>
      <button id="speed-10x">10x</button>
    </div>
  </div>

  <div class="tracker-container">
    <!-- Map Canvas Panel -->
    <div class="map-panel">
      
      <div class="svg-container">
        <svg viewBox="-110 30 470 310" id="track-svg">
          <!-- Background track trace (Rotated 90deg CW) -->
          <path d="m115.55 3.2011c-21.623 0.1455-61.465 15.194-75.52 29.486-14.394 14.637-36.83 95.503-36.83 132.75 0 10.019 13.414 70.116 21.922 98.211 1.0826 3.575 6.771 24.725 12.641 47 12.319 46.75 15.103 53.181 23.938 55.291 6.6785 1.5949 8.786 0.61431 16.568-7.7051 10.114-10.812 12.866-11.418 23.293-5.1309 28.646 17.272 68.787 2.2925 77.59-28.955 38.99-138.41 57.16-211.4 54.1-217.39-5.4-10.598-42.21-17.782-62.11-12.125-11.25 3.196-14.98 7.655-69.6 83.245-21.921 30.33-21.917 30.33-39.043 29.58-20.831-0.91-27.446-8.17-31.717-34.8-5.047-31.48-2.031-38.29 12.57-28.37 13.4 9.1001 21.659 9.5851 28.977 1.6992 9.1884-9.902 7.1776-15.864-12.088-35.832-15.614-16.187-24.939-40.431-18.351-47.711 3.9257-4.3378 8.4599-1.6946 19.979 11.643 22.376 25.909 37.664 30.74 57.035 18.023 11.142-7.3148 46.242-62.898 43.508-68.898-2.93-6.43-24.08-16.568-40.79-19.555-1.8-0.321-3.84-0.466-6.07-0.4509z" 
                stroke="rgba(0, 188, 212, 0.08)" stroke-width="18" fill="none" transform="rotate(90, 118.39, 184.87)"></path>
          <!-- Racing line (Rotated 90deg CW) -->
          <path id="track-path" d="m115.55 3.2011c-21.623 0.1455-61.465 15.194-75.52 29.486-14.394 14.637-36.83 95.503-36.83 132.75 0 10.019 13.414 70.116 21.922 98.211 1.0826 3.575 6.771 24.725 12.641 47 12.319 46.75 15.103 53.181 23.938 55.291 6.6785 1.5949 8.786 0.61431 16.568-7.7051 10.114-10.812 12.866-11.418 23.293-5.1309 28.646 17.272 68.787 2.2925 77.59-28.955 38.99-138.41 57.16-211.4 54.1-217.39-5.4-10.598-42.21-17.782-62.11-12.125-11.25 3.196-14.98 7.655-69.6 83.245-21.921 30.33-21.917 30.33-39.043 29.58-20.831-0.91-27.446-8.17-31.717-34.8-5.047-31.48-2.031-38.29 12.57-28.37 13.4 9.1001 21.659 9.5851 28.977 1.6992 9.1884-9.902 7.1776-15.864-12.088-35.832-15.614-16.187-24.939-40.431-18.351-47.711 3.9257-4.3378 8.4599-1.6946 19.979 11.643 22.376 25.909 37.664 30.74 57.035 18.023 11.142-7.3148 46.242-62.898 43.508-68.898-2.93-6.43-24.08-16.568-40.79-19.555-1.8-0.321-3.84-0.466-6.07-0.4509z" 
                stroke="rgba(255, 255, 255, 0.25)" stroke-width="5" fill="none" transform="rotate(90, 118.39, 184.87)"></path>

          <!-- ================================================================
               Static curve markers — all coordinates are pre-rotated
               (90° CW around cx=118.39, cy=184.87) to match the track path.
               Formula used: rx = cx - (y_orig - cy); ry = cy + (x_orig - cx)
               ================================================================ -->

          <!-- Curve names removed as per user preference for a cleaner look -->

          <!-- Cars — posicionados dinamicamente pelo JS na mesma transformação -->
          <circle id="car-35" r="7.5" fill="#00BCD4" stroke="#0F121C" stroke-width="2"
                  style="filter: drop-shadow(0 0 8px rgba(0, 188, 212, 0.8));"/>
          <text id="lbl-35" fill="#00BCD4" font-family="JetBrains Mono" font-weight="bold"
                font-size="11" text-anchor="middle">#35</text>

          <circle id="car-15" r="7.5" fill="#FFD700" stroke="#0F121C" stroke-width="2"
                  style="filter: drop-shadow(0 0 8px rgba(255, 215, 0, 0.8));"/>
          <text id="lbl-15" fill="#FFD700" font-family="JetBrains Mono" font-weight="bold"
                font-size="11" text-anchor="middle">#15</text>
        </svg>
      </div>
        
      <div class="insight-modal" id="insight-modal">
        <b style="color: #00BCD4; font-size: 0.8rem; letter-spacing: 1px;">💡 STRATEGY INSIGHT</b><br>
        <span id="insight-text" style="color:#E2E8F0; font-size: 0.95rem; display: block; margin-top: 6px; line-height: 1.4;"></span>
      </div>
      
      <div class="timeline-row">
        <input type="range" min="0" max="100" step="0.1" value="0" class="timeline-slider" id="timeline-slider">
        <div class="time-display" id="time-display">0.0s</div>
      </div>
    </div>
    
    <!-- Telemetry Information Panel -->
    <div class="telemetry-panel">
      <h4 class="telemetry-title" id="tel-title">⏱️ LIVE TELEMETRY</h4>
      <div style="text-align: center; color: #E2E8F0; font-family: 'JetBrains Mono', monospace; margin-bottom: 20px; font-weight: 700; font-size: 1.25rem; letter-spacing: 1px; text-shadow: 0 0 10px rgba(255,255,255,0.2);" id="global-lap-counter">LAP --</div>
      
      <div class="lap-grid">
        <div class="lap-card alpine">
          <div class="lap-num" id="val-pos-35">P--</div>
          <div class="lap-lbl">Alpine #35</div>
        </div>
        <div class="lap-card bmw">
          <div class="lap-num" id="val-pos-15">P--</div>
          <div class="lap-lbl">BMW #15</div>
        </div>
      </div>
      
      <div class="gap-box">
        <div class="lap-lbl" id="lbl-gap-header">GAP</div>
        <div class="gap-val" id="val-gap">--</div>
      </div>

      <div class="speed-header" style="margin-top: 15px;" id="lbl-sec-header">SECTORS (LAST LAP)</div>
      <table>
        <thead>
          <tr>
            <th>Sector</th>
            <th style="color: #00BCD4;">#35</th>
            <th style="color: #FFD700;">#15</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>S1</td>
            <td id="val-s1-35">--</td>
            <td id="val-s1-15">--</td>
          </tr>
          <tr>
            <td>S2</td>
            <td id="val-s2-35">--</td>
            <td id="val-s2-15">--</td>
          </tr>
          <tr>
            <td>S3</td>
            <td id="val-s3-35">--</td>
            <td id="val-s3-15">--</td>
          </tr>
        </tbody>
      </table>
      
      <!-- Strategist notes box -->
      <div class="strat-notes" id="strat-notes">
        Loading context...
      </div>
    </div>
  </div>

  <script>
    const scenarios = __SCENARIOS_JSON__;
    const i18n = __I18N_JSON__;

    // Element references
    const select = document.getElementById("scen-select");
    const playPauseBtn = document.getElementById("play-pause-btn");
    const slider = document.getElementById("timeline-slider");
    const timeDisplay = document.getElementById("time-display");
    const trackSvg = document.getElementById("track-svg");
    const trackPath = document.getElementById("track-path");
    
    const car35 = document.getElementById("car-35");
    const car15 = document.getElementById("car-15");
    const lbl35 = document.getElementById("lbl-35");
    const lbl15 = document.getElementById("lbl-15");
    
    // Telemetry display panels
    const globalLap = document.getElementById("global-lap-counter");
    const valPos35 = document.getElementById("val-pos-35");
    const valPos15 = document.getElementById("val-pos-15");
    const valGap = document.getElementById("val-gap");

    const valS1_35 = document.getElementById("val-s1-35");
    const valS2_35 = document.getElementById("val-s2-35");
    const valS3_35 = document.getElementById("val-s3-35");
    const valS1_15 = document.getElementById("val-s1-15");
    const valS2_15 = document.getElementById("val-s2-15");
    const valS3_15 = document.getElementById("val-s3-15");
    const insightModal = document.getElementById("insight-modal");
    const insightText = document.getElementById("insight-text");
    const telTitle = document.getElementById("tel-title");
    const lblGapHeader = document.getElementById("lbl-gap-header");

    const lblSecHeader = document.getElementById("lbl-sec-header");
    const stratNotes = document.getElementById("strat-notes");

    // Configure static translations
    telTitle.textContent = "⏱️ " + i18n.lt_telemetry;
    lblGapHeader.textContent = i18n.lt_gap;

    lblSecHeader.textContent = i18n.lt_sec + " (LAST LAP)";

    // Populate scenario selector dropdown
    Object.keys(scenarios).forEach(key => {
      const opt = document.createElement("option");
      opt.value = key;
      opt.textContent = scenarios[key].title;
      select.appendChild(opt);
    });

    const pathLength = trackPath.getTotalLength();

    // Simulation states
    let currentScen = null;
    let simTime = 0.0;
    let isPlaying = false;
    let speedMultiplier = 1.0;

    function setScenario(scenId) {
      currentScen = scenarios[scenId];
      simTime = 0.0;
      slider.max = currentScen.duration;
      slider.value = 0;
      stratNotes.textContent = currentScen.desc;
      updateSimulation();
    }

    select.addEventListener("change", (e) => {
      setScenario(e.target.value);
    });

    // Interpolation Helper
    function interpolate(t, times, values) {
      if (t <= times[0]) {
        const dt = times[1] - times[0];
        if (dt === 0 || isNaN(dt)) return values[0];
        const alpha = (t - times[0]) / dt;
        return values[0] + alpha * (values[1] - values[0]);
      }
      if (t >= times[times.length - 1]) return values[values.length - 1];
      
      let i = 0;
      while (i < times.length - 1 && times[i + 1] < t) {
        i++;
      }
      const t0 = times[i];
      const t1 = times[i + 1];
      const v0 = values[i];
      const v1 = values[i + 1];
      
      const alpha = (t - t0) / (t1 - t0);
      return v0 + alpha * (v1 - v0);
    }



    playPauseBtn.addEventListener("click", () => {
      isPlaying = !isPlaying;
      playPauseBtn.textContent = isPlaying ? "❚❚ Pause" : "▶ Play";
    });
    
    const speeds = [1, 2, 5, 10];
    speeds.forEach(s => {
      const btn = document.getElementById("speed-" + s + "x");
      btn.addEventListener("click", () => {
        speeds.forEach(sp => document.getElementById("speed-" + sp + "x").classList.remove("active"));
        btn.classList.add("active");
        speedMultiplier = parseFloat(s);
      });
    });

    slider.addEventListener("input", (e) => {
      simTime = parseFloat(e.target.value);
      updateSimulation();
    });

    let lastTimestamp = 0;
    function loop(timestamp) {
      if (!lastTimestamp) lastTimestamp = timestamp;
      const dt = (timestamp - lastTimestamp) / 1000.0;
      lastTimestamp = timestamp;
      
      if (isPlaying) {
        simTime += dt * speedMultiplier;
        if (simTime > currentScen.duration) {
          simTime = 0.0;
        }
        slider.value = simTime;
        updateSimulation();
      }
      requestAnimationFrame(loop);
    }
    
    function updateSimulation() {
      timeDisplay.textContent = simTime.toFixed(1) + "s";
      
      const cData = currentScen.car_data;
      
      const pos35 = interpolate(simTime, cData['35'].times, cData['35'].laps);
      const pos15 = interpolate(simTime, cData['15'].times, cData['15'].laps);
      
      const frac35 = pos35 % 1.0;
      const frac15 = pos15 % 1.0;
      
      // O path do SVG não começa na Start/Finish.
      // Offset ajustado para 0.20 (fino ajuste).
      const TRACK_OFFSET = 0.20;
      const visFrac35 = (frac35 + TRACK_OFFSET) % 1.0;
      const visFrac15 = (frac15 + TRACK_OFFSET) % 1.0;
      
      const pt35 = trackPath.getPointAtLength(visFrac35 * pathLength);
      const pt15 = trackPath.getPointAtLength(visFrac15 * pathLength);
      
      const cx = 118.39;
      const cy = 184.87;
      
      const rx35 = cx - (pt35.y - cy);
      const ry35 = cy + (pt35.x - cx);
      car35.setAttribute("cx", rx35);
      car35.setAttribute("cy", ry35);
      lbl35.setAttribute("x", rx35);
      lbl35.setAttribute("y", ry35 - 12);
      
      const rx15 = cx - (pt15.y - cy);
      const ry15 = cy + (pt15.x - cx);
      car15.setAttribute("cx", rx15);
      car15.setAttribute("cy", ry15);
      lbl15.setAttribute("x", rx15);
      lbl15.setAttribute("y", ry15 - 12);
      

      
      const s1_35 = interpolate(simTime, cData['35'].times, cData['35'].s1);
      const s2_35 = interpolate(simTime, cData['35'].times, cData['35'].s2);
      const s3_35 = interpolate(simTime, cData['35'].times, cData['35'].s3);
      
      const s1_15 = interpolate(simTime, cData['15'].times, cData['15'].s1);
      const s2_15 = interpolate(simTime, cData['15'].times, cData['15'].s2);
      const s3_15 = interpolate(simTime, cData['15'].times, cData['15'].s3);
      
      const leaderLap = Math.floor(Math.max(pos35, pos15)) + 1;
      globalLap.textContent = "LAP " + leaderLap;
      
      const racePos35 = Math.round(interpolate(simTime, cData['35'].times, cData['35'].pos));
      const racePos15 = Math.round(interpolate(simTime, cData['15'].times, cData['15'].pos));
      
      valPos35.textContent = isNaN(racePos35) ? "P-" : "P" + racePos35;
      valPos15.textContent = isNaN(racePos15) ? "P-" : "P" + racePos15;
      
      valS1_35.textContent = s1_35.toFixed(3) + "s";
      valS2_35.textContent = s2_35.toFixed(3) + "s";
      valS3_35.textContent = s3_35.toFixed(3) + "s";
      
      valS1_15.textContent = s1_15.toFixed(3) + "s";
      valS2_15.textContent = s2_15.toFixed(3) + "s";
      valS3_15.textContent = s3_15.toFixed(3) + "s";
      
      let gapStr = "";
      let gapColor = "";
      let leaderCar = "";
      
      // Para evitar que o GAP encolha matematicamente após o fim dos dados do cenário:
      const maxTime35 = cData['35'].times[cData['35'].times.length - 1] || 99999;
      const maxTime15 = cData['15'].times[cData['15'].times.length - 1] || 99999;
      const validSimTime = Math.min(simTime, maxTime35, maxTime15);
      
      if (pos35 >= pos15) {
        const t15 = interpolate(pos35, cData['15'].laps, cData['15'].times);
        const gapVal = t15 - validSimTime;
        gapStr = "+" + gapVal.toFixed(2) + "s";
        gapColor = "#00BCD4";
      } else {
        const t35 = interpolate(pos15, cData['35'].laps, cData['35'].times);
        const gapVal = t35 - validSimTime;
        gapStr = "+" + gapVal.toFixed(2) + "s";
        gapColor = "#FFD700";
      }
      
      valGap.textContent = gapStr;
      valGap.style.color = gapColor;
      
      // Insight Modal Logic
      let activeInsight = null;
      if (currentScen.insights && currentScen.duration > 0) {
        const pct = simTime / currentScen.duration;
        for (let ins of currentScen.insights) {
          if (pct >= ins.start && pct <= ins.end) {
            activeInsight = ins.text;
            break;
          }
        }
      }
      
      if (activeInsight) {
        insightText.textContent = activeInsight;
        insightModal.classList.add("visible");
      } else {
        insightModal.classList.remove("visible");
      }
    }
    
    setScenario(select.value);
    requestAnimationFrame(loop);
  </script>
</body>
</html>
""".replace("__SCENARIOS_JSON__", scenarios_json).replace("__I18N_JSON__", i18n_json)

# Render client-side HTML component
st.components.v1.html(html_code, height=720)

st.markdown("---")
render_footer(lang)
