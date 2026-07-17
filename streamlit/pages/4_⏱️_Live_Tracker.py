"""
⏱️ Live Tracker — Accelerated race simulation with real-time gap and positioning on Interlagos.
"""

import sys, os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.db import query
from utils.charts import apply_theme, get_team_color
from utils.components import setup_page, render_footer
from utils.i18n import t
from utils.track_data import TRACK_POINTS

# Page setup
st.set_page_config(page_title="Live Tracker — 6H São Paulo Analysis", page_icon="⏱️", layout="wide", initial_sidebar_state="collapsed")
lang = setup_page("live_tracker")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(f"## {t('lt_title', lang)}")
st.markdown(f"*{t('lt_subtitle', lang)}*")
st.markdown("---")

# ---------------------------------------------------------------------------
# Track Spline Definition (Autódromo de Interlagos Layout from SVG)
# ---------------------------------------------------------------------------
pts = np.array(TRACK_POINTS)
# Ensure closed
if not np.array_equal(pts[0], pts[-1]):
    pts = np.vstack([pts, pts[0]])

dx = np.diff(pts[:, 0])
dy = np.diff(pts[:, 1])
distances = np.sqrt(dx**2 + dy**2)
cum_dist = np.concatenate(([0], np.cumsum(distances)))
total_length = cum_dist[-1]
normalized_dist = cum_dist / total_length

def get_track_xy(fraction):
    """Return (x, y) coordinates for a fraction [0, 1) along the track."""
    fraction = fraction % 1.0
    idx = np.searchsorted(normalized_dist, fraction) - 1
    idx = max(0, min(idx, len(normalized_dist) - 2))
    
    t0 = normalized_dist[idx]
    t1 = normalized_dist[idx+1]
    p0 = pts[idx]
    p1 = pts[idx+1]
    
    alpha = (fraction - t0) / (t1 - t0)
    coord = p0 + alpha * (p1 - p0)
    return coord[0], coord[1]

# Dynamic track labels based on circuit fractions
track_labels = [
    {"name": "Start / Finish", "frac": 0.0, "offset": (0.8, 0.2), "align": "middle right"},
    {"name": "S do Senna", "frac": 0.05, "offset": (-0.8, 0.4), "align": "middle left"},
    {"name": "Curva do Sol", "frac": 0.16, "offset": (-0.8, -0.4), "align": "middle left"},
    {"name": "Reta Oposta", "frac": 0.28, "offset": (-0.8, -0.2), "align": "middle left"},
    {"name": "Descida do Lago", "frac": 0.38, "offset": (0.8, -0.4), "align": "middle right"},
    {"name": "Ferradura", "frac": 0.52, "offset": (0.8, 0.4), "align": "middle right"},
    {"name": "Laranjinha", "frac": 0.62, "offset": (0.8, -0.4), "align": "middle right"},
    {"name": "Pinheirinho", "frac": 0.70, "offset": (-0.8, -0.4), "align": "middle left"},
    {"name": "Bico de Pato", "frac": 0.80, "offset": (0.8, 0.4), "align": "middle right"},
    {"name": "Mergulho", "frac": 0.88, "offset": (-0.8, -0.4), "align": "middle left"},
    {"name": "Junção", "frac": 0.93, "offset": (-0.8, 0.4), "align": "middle left"},
    {"name": "Subida dos Boxes", "frac": 0.97, "offset": (0.8, 0.2), "align": "middle right"},
]

# Calculate actual label positions
label_positions = []
for label in track_labels:
    tx, ty = get_track_xy(label["frac"])
    label_positions.append({
        "name": label["name"],
        "x": tx + label["offset"][0],
        "y": ty + label["offset"][1],
        "align": label["align"]
    })

# ---------------------------------------------------------------------------
# Scenarios Selector
# ---------------------------------------------------------------------------
scenarios = {
    "scen1": {
        "title": t("lt_scen1_title", lang),
        "desc": t("lt_scen1_desc", lang),
        "laps": (148, 153),
        "step": 1.5,
        "play_speed": 0.08
    },
    "scen2": {
        "title": t("lt_scen2_title", lang),
        "desc": t("lt_scen2_desc", lang),
        "laps": (194, 209),
        "step": 3.0,
        "play_speed": 0.05
    },
    "scen3": {
        "title": t("lt_scen3_title", lang),
        "desc": t("lt_scen3_desc", lang),
        "laps": (209, 214),
        "step": 1.5,
        "play_speed": 0.08
    }
}

selected_scen_id = st.selectbox(
    t("lt_scenario", lang),
    options=list(scenarios.keys()),
    format_func=lambda k: scenarios[k]["title"]
)

scen = scenarios[selected_scen_id]
st.markdown(f"*{scen['desc']}*")

# ---------------------------------------------------------------------------
# Data Loading & Checkpoint Computation
# ---------------------------------------------------------------------------
@st.cache_data(ttl=300, show_spinner=False)
def load_scenario_data(laps):
    q_str = f"""
    select 
        car_number,
        lap_number,
        lap_time_s,
        s1_s,
        s2_s,
        s3_s,
        elapsed_s,
        kph,
        pit_time_s
    from {os.getenv("DBT_SCHEMA_MARTS", "staging_marts")}.fct_stints
    where car_number in ('35', '15')
      and lap_number between {laps[0]} and {laps[1]}
    order by car_number, lap_number
    """
    try:
        df = query(q_str)
    except Exception:
        # Fallback to staging schema if marts doesn't have it
        q_str = f"""
        select 
            car_number,
            lap_number,
            lap_time_s,
            s1_s,
            s2_s,
            s3_s,
            elapsed_s,
            kph,
            pit_time_s
        from {os.getenv("DBT_SCHEMA_STAGING", "staging_staging")}.stg_laps
        where car_number in ('35', '15')
          and lap_number between {laps[0]} and {laps[1]}
        order by car_number, lap_number
        """
        df = query(q_str)
    return df

df_laps = load_scenario_data(scen["laps"])

# Build continuous time checkpoints for Alpine #35 and BMW #15
car_checkpoints = {}
for car in ['35', '15']:
    sub = df_laps[df_laps['car_number'] == car].sort_values('lap_number')
    
    t_points = []
    laps_points = []
    kph_points = []
    s1_points = []
    s2_points = []
    s3_points = []
    
    for _, row in sub.iterrows():
        l_num = row['lap_number']
        l_time = row['lap_time_s']
        s1 = row['s1_s']
        s2 = row['s2_s']
        s3 = row['s3_s']
        el = row['elapsed_s']
        kph = row['kph']
        
        # Checkpoint: Start of lap
        t_points.append(el - l_time)
        laps_points.append(l_num - 1.0)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # Checkpoint: End of S1 (approx 33% of lap length)
        t_points.append(el - l_time + s1)
        laps_points.append(l_num - 1.0 + 0.33)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # Checkpoint: End of S2 (approx 66% of lap length)
        t_points.append(el - l_time + s1 + s2)
        laps_points.append(l_num - 1.0 + 0.66)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # Checkpoint: End of S3 (End of Lap)
        t_points.append(el)
        laps_points.append(float(l_num))
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
    car_checkpoints[car] = {
        'times': np.array(t_points),
        'laps': np.array(laps_points),
        'kph': np.array(kph_points),
        's1': np.array(s1_points),
        's2': np.array(s2_points),
        's3': np.array(s3_points)
    }

# Find common time window
t_min = max(car_checkpoints['35']['times'][0], car_checkpoints['15']['times'][0])
t_max = min(car_checkpoints['35']['times'][-1], car_checkpoints['15']['times'][-1])
duration_seconds = int(np.floor(t_max - t_min))

# ---------------------------------------------------------------------------
# Simulation Controls
# ---------------------------------------------------------------------------
col_play, col_slider = st.columns([1, 4])

with col_play:
    # Auto Play checkbox
    auto_play = st.checkbox("▶ Auto Play", value=False)
    # Speed modifier
    speed = st.select_slider("Simulation Speed", options=["1x", "2x", "5x", "10x"], value="5x")
    speed_multiplier = {"1x": 1.0, "2x": 2.0, "5x": 5.0, "10x": 10.0}[speed]

# Initialize or load current second from Session State
if "sim_second" not in st.session_state or st.session_state.get("last_scen") != selected_scen_id:
    st.session_state.sim_second = 0.0
    st.session_state.last_scen = selected_scen_id

with col_slider:
    # Interactive scrubbing slider
    current_sec = st.slider(
        "Race Timeline (Seconds)",
        min_value=0.0,
        max_value=float(duration_seconds),
        value=float(st.session_state.sim_second),
        step=float(scen["step"]),
        key="scrub_slider"
    )
    st.session_state.sim_second = current_sec

# Calculate physical target time
target_t = t_min + st.session_state.sim_second

# ── Interpolate values at target_t ──
pos_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['laps'])
pos_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['laps'])

xy_35 = get_track_xy(pos_35)
xy_15 = get_track_xy(pos_15)

# Speed and sector times
kph_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['kph'])
kph_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['kph'])

s1_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s1'])
s2_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s2'])
s3_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s3'])

s1_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s1'])
s2_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s2'])
s3_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s3'])

# Real-time Gap Calculation (Time delta to reach current leader position)
if pos_35 >= pos_15:
    # Alpine leads. Find when BMW #15 reached Alpine's current track fraction
    t_15_reached = np.interp(pos_35, car_checkpoints['15']['laps'], car_checkpoints['15']['times'])
    gap_val = t_15_reached - target_t
    gap_str = f"+{gap_val:.2f}s"
    gap_color = "#00BCD4"  # Alpine leads
    leader_car = "#35"
else:
    # BMW leads. Find when Alpine #35 reached BMW's current track fraction
    t_35_reached = np.interp(pos_15, car_checkpoints['35']['laps'], car_checkpoints['35']['times'])
    gap_val = t_35_reached - target_t
    gap_str = f"+{gap_val:.2f}s"
    gap_color = "#FFD700"  # BMW leads
    leader_car = "#15"

# Calculate current sector name
frac_35 = pos_35 % 1.0
sector_35 = "S1" if frac_35 < 0.33 else "S2" if frac_35 < 0.66 else "S3"

frac_15 = pos_15 % 1.0
sector_15 = "S1" if frac_15 < 0.33 else "S2" if frac_15 < 0.66 else "S3"

# ---------------------------------------------------------------------------
# Layout: Track Visualization & Telemetry Board
# ---------------------------------------------------------------------------
col_map, col_telemetry = st.columns([2, 1])

with col_map:
    # Construct the Plotly figure
    fig = go.Figure()
    
    # Trace 1: The track line (Dark metallic look from SVG coordinates)
    fig.add_trace(go.Scatter(
        x=pts[:, 0],
        y=pts[:, 1],
        mode='lines',
        line=dict(color='rgba(255, 255, 255, 0.15)', width=8),
        hoverinfo='skip',
        showlegend=False
    ))
    
    # Trace 2: Neon track boundary glow
    fig.add_trace(go.Scatter(
        x=pts[:, 0],
        y=pts[:, 1],
        mode='lines',
        line=dict(color='rgba(0, 188, 212, 0.05)', width=18),
        hoverinfo='skip',
        showlegend=False
    ))
    
    # Trace 3: Track labels positioned relative to spline fractions
    fig.add_trace(go.Scatter(
        x=[item["x"] for item in label_positions],
        y=[item["y"] for item in label_positions],
        mode='text+markers',
        text=[item["name"] for item in label_positions],
        textposition=[item["align"] for item in label_positions],
        textfont=dict(color='#8A8F98', size=9, family='Outfit, sans-serif'),
        marker=dict(color='rgba(255, 255, 255, 0.15)', size=4, symbol='circle'),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Trace 4: BMW #15 Position
    fig.add_trace(go.Scatter(
        x=[xy_15[0]],
        y=[xy_15[1]],
        mode='markers+text',
        marker=dict(color='#FFD700', size=15, symbol='circle', line=dict(color='#0F121C', width=2)),
        text=["#15"],
        textposition="top center",
        textfont=dict(color='#FFD700', size=11, family='JetBrains Mono, monospace', weight='bold'),
        name=t("lt_legend_bmw", lang)
    ))
    
    # Trace 5: Alpine #35 Position
    fig.add_trace(go.Scatter(
        x=[xy_35[0]],
        y=[xy_35[1]],
        mode='markers+text',
        marker=dict(color='#00BCD4', size=15, symbol='circle', line=dict(color='#0F121C', width=2)),
        text=["#35"],
        textposition="top center",
        textfont=dict(color='#00BCD4', size=11, family='JetBrains Mono, monospace', weight='bold'),
        name=t("lt_legend_alpine", lang)
    ))
    
    # Title / HUD Annotation on the map
    fig.add_annotation(
        x=0.0, y=0.0,
        text=f"<b>GAP: {gap_str}</b><br><span style='color:#B0B0B0'>Leader: {leader_car}</span>",
        showarrow=False,
        font=dict(size=14, color=gap_color, family="JetBrains Mono, monospace"),
        bgcolor="rgba(15, 18, 28, 0.85)",
        bordercolor="rgba(255, 255, 255, 0.1)",
        borderwidth=1,
        borderpad=8
    )

    fig.update_layout(
        plot_bgcolor='rgb(15, 18, 28)',
        paper_bgcolor='rgb(15, 18, 28)',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-8.5, 8.5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-11.5, 11.5], scaleanchor="x", scaleratio=1),
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=0.98,
            xanchor="left",
            x=0.02,
            font=dict(color='#B0B0B0', size=10)
        ),
        height=520,
        dragmode=False
    )
    
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with col_telemetry:
    # Styled Glassmorphic Telemetry Board
    st.markdown(
        f"""
        <div style="background: rgba(30, 41, 59, 0.4); backdrop-filter: blur(10px); 
                    border: 1px solid rgba(255, 255, 255, 0.05); padding: 1.5rem; border-radius: 12px;">
            <h4 style="margin-top:0; color:#F1F5F9; font-family:'Outfit'; text-align:center;">
                ⏱️ LIVE TELEMETRY BOARD
            </h4>
            <div style="display: flex; justify-content: space-around; margin: 1rem 0;">
                <div style="text-align: center;">
                    <div style="font-size: 0.8rem; color: #8A8F98; text-transform: uppercase;">{t('lt_lap', lang)}</div>
                    <div style="font-size: 1.5rem; font-family: 'JetBrains Mono'; color: #00BCD4; font-weight: bold;">
                        #{int(np.floor(pos_35)) + 1}
                    </div>
                    <div style="font-size: 0.75rem; color: #8A8F98;">Alpine #35</div>
                </div>
                <div style="border-left: 1px solid rgba(255,255,255,0.1); height: 40px; margin-top: 10px;"></div>
                <div style="text-align: center;">
                    <div style="font-size: 0.8rem; color: #8A8F98; text-transform: uppercase;">{t('lt_lap', lang)}</div>
                    <div style="font-size: 1.5rem; font-family: 'JetBrains Mono'; color: #FFD700; font-weight: bold;">
                        #{int(np.floor(pos_15)) + 1}
                    </div>
                    <div style="font-size: 0.75rem; color: #8A8F98;">BMW #15</div>
                </div>
            </div>
            
            <div style="margin-bottom: 1.2rem;">
                <div style="font-size: 0.8rem; color: #8A8F98; text-transform: uppercase; margin-bottom: 0.3rem;">{t('lt_gap', lang)}</div>
                <div style="background: rgba(15, 18, 28, 0.5); padding: 0.6rem; border-radius: 6px; 
                            text-align: center; border: 1px solid rgba(255,255,255,0.03); 
                            font-size: 1.6rem; font-family: 'JetBrains Mono'; color: {gap_color}; font-weight: bold;">
                    {gap_str}
                </div>
            </div>
            
            <div style="margin-bottom: 1rem;">
                <div style="font-size: 0.8rem; color: #8A8F98; text-transform: uppercase; margin-bottom: 0.5rem;">{t('lt_speed', lang)} (KPH)</div>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                    <span style="color: #00BCD4; font-family: 'JetBrains Mono';">Alpine #35</span>
                    <span style="font-family: 'JetBrains Mono'; color: #F1F5F9; font-weight: bold;">{int(kph_35)} km/h</span>
                </div>
                <div style="background: rgba(255,255,255,0.05); height: 4px; border-radius: 2px; overflow: hidden; margin-bottom: 0.8rem;">
                    <div style="background: #00BCD4; width: {min(100, int(kph_35 * 100 / 300))}%; height: 100%;"></div>
                </div>
                
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
                    <span style="color: #FFD700; font-family: 'JetBrains Mono';">BMW #15</span>
                    <span style="font-family: 'JetBrains Mono'; color: #F1F5F9; font-weight: bold;">{int(kph_15)} km/h</span>
                </div>
                <div style="background: rgba(255,255,255,0.05); height: 4px; border-radius: 2px; overflow: hidden;">
                    <div style="background: #FFD700; width: {min(100, int(kph_15 * 100 / 300))}%; height: 100%;"></div>
                </div>
            </div>
            
            <div style="margin-top: 1.2rem; border-top: 1px solid rgba(255,255,255,0.05); padding-top: 0.8rem;">
                <div style="font-size: 0.8rem; color: #8A8F98; text-transform: uppercase; margin-bottom: 0.5rem;">{t('lt_sec', lang)} (Last Lap)</div>
                <table style="width: 100%; border-collapse: collapse; font-family: 'JetBrains Mono'; font-size: 0.85rem; color: #F1F5F9;">
                    <thead>
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.08); text-align: left; color: #8A8F98;">
                            <th style="padding: 0.3rem 0;">Sector</th>
                            <th style="color: #00BCD4; padding: 0.3rem 0;">#35</th>
                            <th style="color: #FFD700; padding: 0.3rem 0;">#15</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td style="padding: 0.4rem 0;">S1</td>
                            <td style="padding: 0.4rem 0;">{s1_35:.3f}s</td>
                            <td style="padding: 0.4rem 0;">{s1_15:.3f}s</td>
                        </tr>
                        <tr>
                            <td style="padding: 0.4rem 0;">S2</td>
                            <td style="padding: 0.4rem 0;">{s2_35:.3f}s</td>
                            <td style="padding: 0.4rem 0;">{s2_15:.3f}s</td>
                        </tr>
                        <tr>
                            <td style="padding: 0.4rem 0;">S3</td>
                            <td style="padding: 0.4rem 0;">{s3_35:.3f}s</td>
                            <td style="padding: 0.4rem 0;">{s3_15:.3f}s</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# Auto Play Execution Loop
# ---------------------------------------------------------------------------
if auto_play:
    # Increment the second index based on step and multiplier
    next_sec = st.session_state.sim_second + (scen["step"] * speed_multiplier)
    if next_sec > duration_seconds:
        st.session_state.sim_second = 0.0  # Loop back
    else:
        st.session_state.sim_second = next_sec
        
    # Synchronize the slider's session state key so the UI widget moves
    st.session_state.scrub_slider = float(st.session_state.sim_second)
        
    # Pause between steps
    time.sleep(scen["play_speed"])
    st.rerun()

st.markdown("---")
render_footer(lang)
