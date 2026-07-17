"""
⏱️ Live Tracker — Accelerated race simulation with real-time gap and positioning on Interlagos.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.db import query
from utils.charts import apply_theme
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
# Track Spline Definition (Autodromo de Interlagos Layout from SVG)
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
        "step": 2.0,
        "play_speed": 0.08
    },
    "scen2": {
        "title": t("lt_scen2_title", lang),
        "desc": t("lt_scen2_desc", lang),
        "laps": (194, 209),
        "step": 4.0,
        "play_speed": 0.08
    },
    "scen3": {
        "title": t("lt_scen3_title", lang),
        "desc": t("lt_scen3_desc", lang),
        "laps": (209, 214),
        "step": 2.0,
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
        
        # Start of lap
        t_points.append(el - l_time)
        laps_points.append(l_num - 1.0)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # End of S1 (approx 33% of lap length)
        t_points.append(el - l_time + s1)
        laps_points.append(l_num - 1.0 + 0.33)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # End of S2 (approx 66% of lap length)
        t_points.append(el - l_time + s1 + s2)
        laps_points.append(l_num - 1.0 + 0.66)
        kph_points.append(kph)
        s1_points.append(s1)
        s2_points.append(s2)
        s3_points.append(s3)
        
        # End of S3 (End of Lap)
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
# Construct the Plotly Animation Client-Side
# ---------------------------------------------------------------------------
step = scen["step"]
time_steps = np.arange(0, duration_seconds + 1, step)

# Pre-calculate data for each frame to avoid backend calls during playback
frames = []
for sec in time_steps:
    target_t = t_min + sec
    
    # Position interpolation
    pos_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['laps'])
    pos_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['laps'])
    
    xy_35 = get_track_xy(pos_35)
    xy_15 = get_track_xy(pos_15)
    
    # Telemetry interpolation
    kph_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['kph'])
    kph_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['kph'])
    
    s1_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s1'])
    s2_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s2'])
    s3_35 = np.interp(target_t, car_checkpoints['35']['times'], car_checkpoints['35']['s3'])
    
    s1_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s1'])
    s2_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s2'])
    s3_15 = np.interp(target_t, car_checkpoints['15']['times'], car_checkpoints['15']['s3'])
    
    # Gap calculation
    if pos_35 >= pos_15:
        t_15_reached = np.interp(pos_35, car_checkpoints['15']['laps'], car_checkpoints['15']['times'])
        gap_val = t_15_reached - target_t
        gap_str = f"+{gap_val:.2f}s"
        gap_color = "#00BCD4"
        leader_text = "<span style='color:#00BCD4'><b>ALPINE #35 LEADS</b></span>"
    else:
        t_35_reached = np.interp(pos_15, car_checkpoints['35']['laps'], car_checkpoints['35']['times'])
        gap_val = t_35_reached - target_t
        gap_str = f"+{gap_val:.2f}s"
        gap_color = "#FFD700"
        leader_text = "<span style='color:#FFD700'><b>BMW #15 LEADS</b></span>"

    hud_text = f"""<b>LAP {int(np.floor(pos_35)) + 1}</b><br>
{leader_text}<br>
<b>GAP:</b> <span style='color:{gap_color}'><b>{gap_str}</b></span><br>
<br>
<b>SPEEDS (KPH)</b><br>
<span style='color:#00BCD4'>Alpine #35:</span> {int(kph_35)} km/h<br>
<span style='color:#FFD700'>BMW #15:</span> {int(kph_15)} km/h<br>
<br>
<b>LAST SECTORS (#35 vs #15)</b><br>
<b>S1:</b> {s1_35:.3f}s vs {s1_15:.3f}s<br>
<b>S2:</b> {s2_35:.3f}s vs {s2_15:.3f}s<br>
<b>S3:</b> {s3_35:.3f}s vs {s3_15:.3f}s"""

    frames.append(go.Frame(
        data=[
            go.Scatter(x=[xy_15[0]], y=[xy_15[1]]),  # BMW (Trace 3)
            go.Scatter(x=[xy_35[0]], y=[xy_35[1]]),  # Alpine (Trace 4)
            go.Scatter(text=[hud_text])              # HUD (Trace 5)
        ],
        name=str(int(sec)),
        traces=[3, 4, 5]
    ))

# ---------------------------------------------------------------------------
# Layout: Visual Map & Unified Telemetry Panel
# ---------------------------------------------------------------------------
col_main, col_notes = st.columns([3, 1])

with col_main:
    fig = go.Figure()
    
    # Trace 0: The track line (Dark metallic path from SVG)
    fig.add_trace(go.Scatter(
        x=pts[:, 0],
        y=pts[:, 1],
        mode='lines',
        line=dict(color='rgba(255, 255, 255, 0.15)', width=8),
        hoverinfo='skip',
        showlegend=False
    ))
    
    # Trace 1: Neon track boundary glow
    fig.add_trace(go.Scatter(
        x=pts[:, 0],
        y=pts[:, 1],
        mode='lines',
        line=dict(color='rgba(0, 188, 212, 0.05)', width=18),
        hoverinfo='skip',
        showlegend=False
    ))
    
    # Trace 2: Track labels positioned relative to spline fractions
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
    
    # Get initial positions for Frame 0
    xy_35_init = get_track_xy(car_checkpoints['35']['laps'][0])
    xy_15_init = get_track_xy(car_checkpoints['15']['laps'][0])
    
    # Trace 3: BMW #15 Position
    fig.add_trace(go.Scatter(
        x=[xy_15_init[0]],
        y=[xy_15_init[1]],
        mode='markers+text',
        marker=dict(color='#FFD700', size=15, symbol='circle', line=dict(color='#0F121C', width=2)),
        text=["#15"],
        textposition="top center",
        textfont=dict(color='#FFD700', size=11, family='JetBrains Mono, monospace', weight='bold'),
        name=t("lt_legend_bmw", lang)
    ))
    
    # Trace 4: Alpine #35 Position
    fig.add_trace(go.Scatter(
        x=[xy_35_init[0]],
        y=[xy_35_init[1]],
        mode='markers+text',
        marker=dict(color='#00BCD4', size=15, symbol='circle', line=dict(color='#0F121C', width=2)),
        text=["#35"],
        textposition="top center",
        textfont=dict(color='#00BCD4', size=11, family='JetBrains Mono, monospace', weight='bold'),
        name=t("lt_legend_alpine", lang)
    ))
    
    # Trace 5: Real-time Telemetry HUD Text Trace (Positioned in empty right area of expanded plot)
    fig.add_trace(go.Scatter(
        x=[6.7], y=[8.5],
        mode='text',
        text=["Telemetry Board Initializing..."],
        textposition="bottom right",
        textfont=dict(size=12, color='#F1F5F9', family='JetBrains Mono, monospace'),
        showlegend=False,
        hoverinfo='skip'
    ))

    # Add background panel shape for the HUD telemetry board
    fig.add_shape(
        type="rect",
        x0=6.5, y0=-10.0,
        x1=12.2, y1=10.0,
        fillcolor="rgba(30, 41, 59, 0.45)",
        line=dict(color="rgba(255, 255, 255, 0.05)", width=1),
        layer="below"
    )

    # Attach frames to figure
    fig.frames = frames

    # Play & Pause controls
    play_button = {
        "buttons": [
            {
                "args": [None, {
                    "frame": {"duration": int(scen["play_speed"] * 1000), "redraw": False},
                    "fromcurrent": True,
                    "transition": {"duration": int(scen["play_speed"] * 1000), "easing": "linear"}
                }],
                "label": "▶ Play",
                "method": "animate"
            },
            {
                "args": [[None], {
                    "frame": {"duration": 0, "redraw": False},
                    "mode": "immediate",
                    "transition": {"duration": 0}
                }],
                "label": "⏸ Pause",
                "method": "animate"
            }
        ],
        "direction": "left",
        "pad": {"r": 10, "t": 60},
        "showactive": False,
        "type": "buttons",
        "x": 0.1,
        "xanchor": "right",
        "y": -0.05,
        "yanchor": "top"
    }

    # Timeline Slider
    slider_steps = []
    for sec in time_steps:
        slider_steps.append({
            "args": [
                [str(int(sec))],
                {
                    "frame": {"duration": 0, "redraw": False},
                    "mode": "immediate",
                    "transition": {"duration": 0}
                }
            ],
            "label": f"{int(sec)}s",
            "method": "animate"
        })

    slider = {
        "active": 0,
        "yanchor": "top",
        "xanchor": "left",
        "currentvalue": {
            "font": {"size": 12, "color": "#F1F5F9", "family": "JetBrains Mono, monospace"},
            "prefix": "Timeline: ",
            "visible": True,
            "xanchor": "right"
        },
        "transition": {"duration": 0},
        "pad": {"b": 10, "t": 35},
        "len": 0.82,
        "x": 0.12,
        "y": -0.05,
        "steps": slider_steps,
        "font": {"color": "#8A8F98"}
    }

    fig.update_layout(
        plot_bgcolor='rgb(15, 18, 28)',
        paper_bgcolor='rgb(15, 18, 28)',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-8.5, 12.5]),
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
        height=580,
        dragmode=False,
        updatemenus=[play_button],
        sliders=[slider]
    )
    
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with col_notes:
    # Beautiful strategist notes sidebar
    st.markdown(
        f"""<div style="background: rgba(30, 41, 59, 0.45); backdrop-filter: blur(10px); 
                    border: 1px solid rgba(255, 255, 255, 0.05); padding: 1.5rem; border-radius: 12px; height: 580px;">
            <h4 style="margin-top:0; color:#F1F5F9; font-family:'Outfit'; text-align:center; border-bottom: 1px solid rgba(255,255,255,0.05); padding-bottom: 0.5rem;">
                📋 STRATEGIST NOTES
            </h4>
            <div style="font-size: 0.9rem; line-height: 1.5; color: #E2E8F0; font-family: 'Outfit', sans-serif;">
                <p><b>Scenario Context:</b></p>
                {"<p>🏎️ <b>The Hunt:</b> Interlagos track begins to dry. Alpine #35, struggling on worn slick tires, starts losing ground to the charging BMW #15. Watch the physical gap drop from 4.7s to under 1.0s, forcing a pit stop decision on lap 153.</p>" if selected_scen_id == "scen1" else ""}
                {"<p>🏎️ <b>False Hope:</b> Following their 5th pit stop, Alpine #35 enters clean air and showcases stellar pace, opening a massive 15-second lead as the BMW #15 gets held up in GT3 traffic. However, fuel consumption is dangerously high.</p>" if selected_scen_id == "scen2" else ""}
                {"<p>🏎️ <b>The Collapse:</b> The Alpine is leading, but race strategy calculations confirm they cannot finish the 6 Hours without stopping. Watch them lead comfortably until lap 212 when they dive in for a fatal emergency fuel splash, handing the victory to BMW.</p>" if selected_scen_id == "scen3" else ""}
                <br>
                <p style="color: #8A8F98; font-size: 0.8rem;">💡 <i>Use the <b>Play</b> button on the map to run the fluid client-side simulation, or drag the timeline slider directly to scrub through the positions smoothly.</i></p>
            </div>
        </div>""",
        unsafe_allow_html=True
    )

st.markdown("---")
render_footer(lang)
