"""
🔍 Alpine Case Study — How Alpine #35 led 102 laps but finished P10.
The centerpiece of the EnduroMetrics dashboard.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.db import get_gap_evolution, get_stints, get_pit_stops_raw, get_dim_cars
from utils.charts import (
    apply_theme, get_team_color, ALPINE_HIGHLIGHT, BMW_HIGHLIGHT,
    PIT_MARKER_COLOR, FCY_COLOR, GRID_COLOR, PLOT_BG,
    format_time, format_gap,
)

st.set_page_config(page_title="Alpine Case Study — EnduroMetrics", page_icon="🔍", layout="wide")

# ---------------------------------------------------------------------------
# CSS for this page
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .alpine-hero {
        background: linear-gradient(135deg, #001830 0%, #003366 40%, #0085CA 100%);
        border-radius: 16px;
        padding: 32px;
        margin-bottom: 24px;
        border: 1px solid rgba(0,133,202,0.3);
    }
    .alpine-hero h2 {
        color: white;
        margin: 0;
        font-size: 2rem;
    }
    .alpine-hero p {
        color: rgba(255,255,255,0.7);
        font-size: 1.1rem;
        margin-top: 8px;
    }
    .phase-card {
        background: linear-gradient(135deg, #1A1D29 0%, #1E2235 100%);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid #2A2D3A;
        margin-bottom: 12px;
    }
    .phase-card h4 {
        margin: 0 0 8px 0;
    }
    .phase-card p {
        color: #B0B0B0;
        margin: 0;
        font-size: 0.9rem;
    }
    .verdict-box {
        background: linear-gradient(135deg, #1A0A0A 0%, #2D0A0A 100%);
        border: 2px solid #E63946;
        border-radius: 16px;
        padding: 28px;
        text-align: center;
        margin: 24px 0;
    }
    .verdict-box h2 {
        color: #E63946;
        font-size: 1.8rem;
        margin: 0;
    }
    .verdict-box p {
        color: #B0B0B0;
        font-size: 1rem;
        margin-top: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
gap_alpine = get_gap_evolution(["35"])
gap_bmw = get_gap_evolution(["15"])
stints_alpine = get_stints(["35"])
stints_bmw = get_stints(["15"])
pits_alpine = get_pit_stops_raw()
pits_alpine = pits_alpine[pits_alpine["car_number"] == "35"].sort_values("stop_number")
pits_bmw = get_pit_stops_raw()
pits_bmw = pits_bmw[pits_bmw["car_number"] == "15"].sort_values("stop_number")
cars = get_dim_cars()

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
st.markdown("""
<div class="alpine-hero">
    <h2>🔍 Alpine A424 #35 — The Race That Got Away</h2>
    <p>Led 102 of 242 laps. Finished P10, +57 seconds behind the winner.
    A data-driven autopsy of one of the most dramatic strategy collapses in WEC 2026.</p>
</div>
""", unsafe_allow_html=True)

# Key metrics row
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric("Laps Led", "102", "Most in the race")
with c2:
    st.metric("Final Position", "P10", "+57.0s")
with c3:
    st.metric("Pit Stops", "6", "1 more than rivals", delta_color="inverse")
with c4:
    st.metric("Total Pit Time", format_time(428.3), "+40.8s vs P1", delta_color="inverse")
with c5:
    best_lap = stints_alpine["best_lap_s"].min()
    st.metric("Best Lap", format_time(best_lap), "2nd fastest theoretical")

st.markdown("---")

# ---------------------------------------------------------------------------
# 1. THE MAIN CHART — Gap Evolution Alpine #35 vs BMW #15
# ---------------------------------------------------------------------------
st.markdown("### 📈 Gap Evolution: Alpine #35 vs BMW #15")
st.markdown("*Negative = Alpine AHEAD. The moment the gap turns positive, Alpine loses the race.*")

fig_gap = go.Figure()

# Gap to BMW line
fig_gap.add_trace(go.Scatter(
    x=gap_alpine["lap_number"],
    y=gap_alpine["gap_to_bmw15_s"],
    mode="lines",
    name="Gap to BMW #15",
    line=dict(color=ALPINE_HIGHLIGHT, width=2.5),
    fill="tozeroy",
    fillcolor="rgba(0,133,202,0.08)",
    hovertemplate=(
        "<b>Lap %{x}</b><br>"
        "Gap: %{y:.1f}s<br>"
        "<extra>Alpine #35 vs BMW #15</extra>"
    ),
))

# Zero line (the tipping point)
fig_gap.add_hline(
    y=0, line_dash="solid", line_color="#FFFFFF", line_width=1.5,
    annotation_text="EQUAL",
    annotation_position="bottom right",
    annotation_font_color="#FFFFFF",
    annotation_font_size=10,
)

# Shade regions: Alpine leading (below 0) vs BMW leading (above 0)
# Add subtle annotations for who's leading
fig_gap.add_annotation(
    x=120, y=-12,
    text="← ALPINE LEADS",
    showarrow=False,
    font=dict(color=ALPINE_HIGHLIGHT, size=11, family="Inter"),
    opacity=0.6,
)
fig_gap.add_annotation(
    x=230, y=45,
    text="BMW LEADS →",
    showarrow=False,
    font=dict(color=BMW_HIGHLIGHT, size=11, family="Inter"),
    opacity=0.6,
)

# Mark Alpine pit stops
alpine_pit_laps = gap_alpine[gap_alpine["is_pit_in"]]["lap_number"].tolist()
for i, lap in enumerate(alpine_pit_laps):
    gap_at_pit = gap_alpine.loc[gap_alpine["lap_number"] == lap, "gap_to_bmw15_s"].values[0]
    is_fatal = (i == len(alpine_pit_laps) - 1)  # Last pit = the fatal one

    fig_gap.add_trace(go.Scatter(
        x=[lap], y=[gap_at_pit],
        mode="markers",
        marker=dict(
            color=PIT_MARKER_COLOR if is_fatal else ALPINE_HIGHLIGHT,
            size=14 if is_fatal else 10,
            symbol="x" if is_fatal else "triangle-down",
            line=dict(width=2, color="white") if is_fatal else dict(width=1, color="white"),
        ),
        name=f"PIT {i+1}" + (" 💀" if is_fatal else ""),
        showlegend=True,
        hovertemplate=(
            f"<b>{'💀 FATAL ' if is_fatal else ''}PIT STOP #{i+1}</b><br>"
            f"Lap {lap}<br>"
            f"Gap: {gap_at_pit:.1f}s<extra></extra>"
        ),
    ))

# Mark BMW pit stops
bmw_pit_laps = gap_bmw[gap_bmw["is_pit_in"]]["lap_number"].tolist()
for i, lap in enumerate(bmw_pit_laps):
    fig_gap.add_trace(go.Scatter(
        x=[lap], y=[0],  # BMW is the reference, always at 0 from their perspective
        mode="markers",
        marker=dict(
            color=BMW_HIGHLIGHT,
            size=8,
            symbol="triangle-down",
            line=dict(width=1, color="white"),
        ),
        name=f"BMW PIT {i+1}" if i == 0 else None,
        showlegend=(i == 0),
        hovertemplate=f"<b>BMW #15 PIT #{i+1}</b><br>Lap {lap}<extra></extra>",
    ))

# Fatal pit annotation
if len(alpine_pit_laps) >= 6:
    fatal_lap = alpine_pit_laps[5]
    fatal_gap = gap_alpine.loc[gap_alpine["lap_number"] == fatal_lap, "gap_to_bmw15_s"].values[0]
    fig_gap.add_annotation(
        x=fatal_lap, y=fatal_gap,
        text="<b>THE FATAL PIT</b><br>Lap 213 — Only 29 min<br>after previous stop",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.5,
        arrowcolor=PIT_MARKER_COLOR,
        ax=80, ay=-60,
        font=dict(color=PIT_MARKER_COLOR, size=12),
        bordercolor=PIT_MARKER_COLOR,
        borderwidth=1,
        borderpad=6,
        bgcolor="rgba(230,57,70,0.15)",
    )

# What-if projection (dashed line without the 6th pit)
# Calculate: without 6th pit, gap would decrease by ~71s (pit time + outlap loss)
if len(alpine_pit_laps) >= 6:
    whatif_start_lap = alpine_pit_laps[5]  # Lap 213
    whatif_data = gap_alpine[gap_alpine["lap_number"] >= whatif_start_lap].copy()
    # The 6th pit cost ~71s total (46s pit + 25s outlap delta)
    whatif_data["projected_gap"] = whatif_data["gap_to_bmw15_s"] - 71.2

    fig_gap.add_trace(go.Scatter(
        x=whatif_data["lap_number"],
        y=whatif_data["projected_gap"],
        mode="lines",
        name="What-If (no 6th pit)",
        line=dict(color="#4CAF50", width=2, dash="dash"),
        opacity=0.7,
        hovertemplate=(
            "<b>WHAT-IF Lap %{x}</b><br>"
            "Projected gap: %{y:.1f}s<br>"
            "<extra>Without 6th pit stop</extra>"
        ),
    ))

    # Final what-if annotation
    final_projected = whatif_data.iloc[-1]["projected_gap"]
    fig_gap.add_annotation(
        x=242, y=final_projected,
        text=f"<b>PROJECTED: {final_projected:.1f}s</b><br>Alpine WINS! 🏆",
        showarrow=True,
        arrowhead=2,
        arrowcolor="#4CAF50",
        ax=-70, ay=-30,
        font=dict(color="#4CAF50", size=12),
        bordercolor="#4CAF50",
        borderwidth=1,
        borderpad=6,
        bgcolor="rgba(76,175,80,0.15)",
    )

# FCY laps shading
fcy_laps = gap_alpine[gap_alpine["flag"] == "FCY"]["lap_number"].tolist()
if fcy_laps:
    for fcy_start in fcy_laps:
        fig_gap.add_vrect(
            x0=fcy_start - 0.5, x1=fcy_start + 0.5,
            fillcolor=FCY_COLOR, opacity=0.08,
            line_width=0,
        )

fig_gap = apply_theme(fig_gap)
fig_gap.update_layout(
    height=600,
    xaxis=dict(title="Lap Number", range=[0, 245], dtick=20),
    yaxis=dict(title="Gap to BMW #15 (seconds)"),
    legend=dict(
        orientation="h",
        yanchor="top",
        y=-0.12,
        xanchor="center",
        x=0.5,
        font=dict(size=11),
    ),
)

st.plotly_chart(fig_gap, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 2. Race Phases — Narrative
# ---------------------------------------------------------------------------
st.markdown("### 📖 Race Phases — The Complete Story")

phase_col1, phase_col2, phase_col3 = st.columns(3)

with phase_col1:
    st.markdown("""
    <div class="phase-card">
        <h4>🟢 Phase 1: The Genius Strategy (V1-V194)</h4>
        <p>Alpine used an aggressive "stop first, lead longer" approach.
        Stopping ~14 laps before BMW gave them fresh tires while rivals ran on old rubber.
        The pattern was clockwork: Alpine leads ~25 laps → pits → BMW leads ~16 laps → Alpine retakes.
        <br><br><strong style="color: #0085CA;">This worked perfectly for 194 laps.</strong></p>
    </div>
    """, unsafe_allow_html=True)

with phase_col2:
    st.markdown("""
    <div class="phase-card">
        <h4>🟡 Phase 2: The Crumble (V195-V213)</h4>
        <p>Alpine's 5th pit at V195 seemed routine. Milesi came out flying —
        best lap of 1:25.718, faster than BMW's Vanthoor.
        He retook the lead at V210 for 3 glorious laps.
        <br><br><strong style="color: #FFD700;">But at V213, disaster: an unplanned 6th pit.</strong></p>
    </div>
    """, unsafe_allow_html=True)

with phase_col3:
    st.markdown("""
    <div class="phase-card">
        <h4>🔴 Phase 3: The Collapse (V214-V242)</h4>
        <p>The 6th pit lasted 46s — likely an emergency fuel splash.
        Milesi returned with a 2:10 outlap and never recovered.
        The gap ballooned from -2.9s (LEADING) to +57s (P10).
        <br><br><strong style="color: #E63946;">29 laps of agony. Race lost.</strong></p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 3. Stint Comparison Table
# ---------------------------------------------------------------------------
st.markdown("### 📊 Stint-by-Stint Comparison")

tab_alpine, tab_bmw, tab_sidebyside = st.tabs(["Alpine #35", "BMW #15", "Side by Side"])

def format_stint_table(stints_df):
    """Prepare stint dataframe for display."""
    df = stints_df.copy()
    df["Stint"] = df["stint_number"].apply(lambda x: f"Stint {int(x)}")
    df["Laps"] = df.apply(lambda r: f"V{int(r['stint_start_lap'])}–V{int(r['stint_end_lap'])}", axis=1)
    df["Clean/Total"] = df.apply(lambda r: f"{int(r['clean_laps'])}/{int(r['total_laps'])}", axis=1)
    df["Avg Pace"] = df["avg_pace_s"].apply(format_time)
    df["Best Lap"] = df["best_lap_s"].apply(format_time)
    df["Degradation"] = df["degradation_s"].apply(
        lambda x: f"+{x:.3f}s" if x > 0 else f"{x:.3f}s"
    )
    df["FCY"] = df["fcy_laps"].apply(lambda x: int(x))
    return df[["Stint", "driver", "Laps", "Clean/Total", "Avg Pace",
               "Best Lap", "Degradation", "FCY"]].rename(columns={"driver": "Driver"})

with tab_alpine:
    st.dataframe(format_stint_table(stints_alpine), use_container_width=True, hide_index=True)
    st.info(
        "**Key observation:** Stint 6 (V195-V213) was only 19 laps — just 29 minutes. "
        "Milesi drove at 1:26.771 avg with a best of 1:25.718 (the fastest of all his stints). "
        "This aggressive pace likely burned fuel faster than projected."
    )

with tab_bmw:
    st.dataframe(format_stint_table(stints_bmw), use_container_width=True, hide_index=True)
    st.info(
        "**Key observation:** BMW's stints were remarkably consistent — all between 33-43 laps. "
        "Vanthoor in Stint 5 posted a best of 1:26.173 while managing pace. "
        "No drama, no surprises. Pure execution."
    )

with tab_sidebyside:
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Alpine #35")
        st.markdown(f"**{len(stints_alpine)} stints** (6 pit stops)")
        avg_stint_alpine = stints_alpine["clean_laps"].mean()
        st.markdown(f"**Avg clean stint:** {avg_stint_alpine:.0f} laps")
        best_alpine = stints_alpine["best_lap_s"].min()
        st.markdown(f"**Best lap:** {format_time(best_alpine)}")

    with col_b:
        st.markdown("#### BMW #15")
        st.markdown(f"**{len(stints_bmw)} stints** (5 pit stops)")
        avg_stint_bmw = stints_bmw["clean_laps"].mean()
        st.markdown(f"**Avg clean stint:** {avg_stint_bmw:.0f} laps")
        best_bmw = stints_bmw["best_lap_s"].min()
        st.markdown(f"**Best lap:** {format_time(best_bmw)}")

    # Pace comparison chart
    fig_pace = go.Figure()

    fig_pace.add_trace(go.Bar(
        x=[f"S{int(s)}" for s in stints_alpine["stint_number"]],
        y=stints_alpine["avg_pace_s"],
        name="Alpine #35",
        marker=dict(color=ALPINE_HIGHLIGHT, opacity=0.85),
        text=[format_time(t) for t in stints_alpine["avg_pace_s"]],
        textposition="outside",
        textfont=dict(size=10),
    ))

    fig_pace.add_trace(go.Bar(
        x=[f"S{int(s)}" for s in stints_bmw["stint_number"]],
        y=stints_bmw["avg_pace_s"],
        name="BMW #15",
        marker=dict(color=BMW_HIGHLIGHT, opacity=0.85),
        text=[format_time(t) for t in stints_bmw["avg_pace_s"]],
        textposition="outside",
        textfont=dict(size=10),
    ))

    fig_pace = apply_theme(fig_pace)
    fig_pace.update_layout(
        height=400,
        barmode="group",
        xaxis=dict(title="Stint"),
        yaxis=dict(title="Avg Pace (seconds)", range=[84, 92]),
    )

    st.plotly_chart(fig_pace, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 4. Lap-by-Lap Pace Overlay
# ---------------------------------------------------------------------------
st.markdown("### 🏎️ Lap-by-Lap Pace: Alpine #35 vs BMW #15")

gap_alpine_clean = gap_alpine[gap_alpine["is_clean_lap"]].copy()
gap_bmw_clean = gap_bmw[gap_bmw["is_clean_lap"]].copy()

fig_laps = go.Figure()

fig_laps.add_trace(go.Scatter(
    x=gap_alpine_clean["lap_number"],
    y=gap_alpine_clean["lap_time_s"],
    mode="markers",
    name="Alpine #35",
    marker=dict(color=ALPINE_HIGHLIGHT, size=4, opacity=0.6),
    hovertemplate="<b>Alpine #35</b> Lap %{x}<br>Time: %{y:.3f}s<extra></extra>",
))

fig_laps.add_trace(go.Scatter(
    x=gap_bmw_clean["lap_number"],
    y=gap_bmw_clean["lap_time_s"],
    mode="markers",
    name="BMW #15",
    marker=dict(color=BMW_HIGHLIGHT, size=4, opacity=0.6),
    hovertemplate="<b>BMW #15</b> Lap %{x}<br>Time: %{y:.3f}s<extra></extra>",
))

# Rolling average (5-lap window)
for car_data, color, name in [
    (gap_alpine_clean, ALPINE_HIGHLIGHT, "Alpine #35 (5-lap avg)"),
    (gap_bmw_clean, BMW_HIGHLIGHT, "BMW #15 (5-lap avg)"),
]:
    rolling = car_data.set_index("lap_number")["lap_time_s"].rolling(5, center=True).mean()
    fig_laps.add_trace(go.Scatter(
        x=rolling.index,
        y=rolling.values,
        mode="lines",
        name=name,
        line=dict(color=color, width=2.5),
    ))

# Mark the fatal pit zone
fig_laps.add_vrect(
    x0=195, x1=213,
    fillcolor=PIT_MARKER_COLOR, opacity=0.06,
    line_width=0,
    annotation_text="Stint 6 (19 laps)",
    annotation_position="top left",
    annotation_font_color=PIT_MARKER_COLOR,
    annotation_font_size=10,
)

fig_laps = apply_theme(fig_laps)
fig_laps.update_layout(
    height=450,
    xaxis=dict(title="Lap Number", range=[0, 245]),
    yaxis=dict(title="Lap Time (seconds)", range=[83, 95]),
)

st.plotly_chart(fig_laps, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 5. ROOT CAUSE ANALYSIS — Data-driven forensics
# ---------------------------------------------------------------------------
st.markdown("### 🔬 Root Cause Analysis: Why Did Alpine Need the 6th Pit?")
st.markdown("*The data tells a story far deeper than 'they stopped one extra time'.*")

# ── 5a. Pace Pressure Chart (V140-V213) ──
st.markdown("#### 📉 The Pressure Trap (V140 → V213)")
st.markdown(
    "Around **lap 148-152**, the gap dropped to just **0.4 seconds**. "
    "Under this pressure, Alpine couldn't afford to manage pace — they had to push. "
    "Meanwhile, BMW knew they'd retake the lead at the next pit window and could cruise."
)

from utils.db import query

pressure_data = query("""
    SELECT
        l35.lap_number,
        l35.lap_time_s as alpine_pace,
        l15.lap_time_s as bmw_pace,
        (l15.lap_time_s - l35.lap_time_s) as delta,
        g35.gap_to_bmw15_s as gap,
        l35.driver_name as alpine_driver
    FROM staging_staging.stg_laps l35
    JOIN staging_staging.stg_laps l15
        ON l35.lap_number = l15.lap_number AND l15.car_number = '15'
    JOIN staging_marts.fct_gap_evolution g35
        ON g35.car_number = '35' AND g35.lap_number = l35.lap_number
    WHERE l35.car_number = '35'
      AND l35.lap_number BETWEEN 140 AND 213
      AND l35.is_clean_lap = true AND l15.is_clean_lap = true
    ORDER BY l35.lap_number
""")

fig_pressure = go.Figure()

# Pace delta (positive = Alpine faster)
fig_pressure.add_trace(go.Bar(
    x=pressure_data["lap_number"],
    y=pressure_data["delta"],
    name="Pace Δ (+ = Alpine faster)",
    marker=dict(
        color=[ALPINE_HIGHLIGHT if d > 0 else BMW_HIGHLIGHT for d in pressure_data["delta"]],
        opacity=0.6,
    ),
    hovertemplate="Lap %{x}<br>Alpine %{y:+.3f}s vs BMW<extra></extra>",
))

# Gap overlay on secondary axis
fig_pressure.add_trace(go.Scatter(
    x=pressure_data["lap_number"],
    y=pressure_data["gap"],
    name="Gap to BMW",
    mode="lines",
    line=dict(color="#FFD700", width=2.5),
    yaxis="y2",
    hovertemplate="Lap %{x}<br>Gap: %{y:.1f}s<extra></extra>",
))

# Annotations
fig_pressure.add_annotation(
    x=152, y=-2, text="Gap = 0.4s<br>MAXIMUM PRESSURE",
    showarrow=True, arrowhead=2, arrowcolor=PIT_MARKER_COLOR,
    font=dict(color=PIT_MARKER_COLOR, size=11), ax=0, ay=-40,
)

fig_pressure = apply_theme(fig_pressure)
fig_pressure.update_layout(
    height=420,
    xaxis=dict(title="Lap Number"),
    yaxis=dict(title="Pace Delta (seconds)", zeroline=True, zerolinecolor="#555"),
    yaxis2=dict(title="Gap to BMW (s)", overlaying="y", side="right",
                gridcolor="rgba(255,215,0,0.1)"),
    legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
    barmode="relative",
)

st.plotly_chart(fig_pressure, use_container_width=True)

# ── 5b. The Pushing-Too-Hard Evidence ──
st.markdown("#### 🔥 How Much Did Alpine Over-Push?")
st.markdown(
    "The table below shows Alpine's pace advantage vs BMW in each stint. "
    "**Positive = Alpine was faster than necessary.** "
    "Every tenth of a second faster burns more fuel on a wet track."
)

push_data = query("""
    WITH stint_comparison AS (
        SELECT
            s35.stint_number, s35.driver,
            s35.stint_start_lap, s35.stint_end_lap, s35.clean_laps,
            s35.avg_pace_s as alpine_avg,
            s35.best_lap_s as alpine_best,
            (SELECT avg(l15.lap_time_s)
             FROM staging_staging.stg_laps l15
             WHERE l15.car_number = '15' AND l15.is_clean_lap
               AND l15.lap_number BETWEEN s35.stint_start_lap AND s35.stint_end_lap
            ) as bmw_avg_same_laps
        FROM staging_marts.fct_stints s35
        WHERE s35.car_number = '35'
    )
    SELECT stint_number, driver, stint_start_lap, stint_end_lap,
           clean_laps,
           round(alpine_avg::numeric, 3) as alpine_avg,
           round(bmw_avg_same_laps::numeric, 3) as bmw_avg,
           round((bmw_avg_same_laps - alpine_avg)::numeric, 3) as pace_delta,
           round(((bmw_avg_same_laps - alpine_avg) * clean_laps)::numeric, 1) as cumulative_push
    FROM stint_comparison
    ORDER BY stint_number
""")

push_display = push_data.copy()
push_display["Stint"] = push_display["stint_number"].apply(lambda x: f"S{int(x)}")
push_display["Laps"] = push_display.apply(
    lambda r: f"V{int(r['stint_start_lap'])}–V{int(r['stint_end_lap'])}", axis=1)
push_display["Alpine Avg"] = push_display["alpine_avg"].apply(format_time)
push_display["BMW Avg"] = push_display["bmw_avg"].apply(format_time)
push_display["Delta/Lap"] = push_display["pace_delta"].apply(
    lambda x: f"+{x:.3f}s" if x > 0 else f"{x:.3f}s")
push_display["Total Push"] = push_display["cumulative_push"].apply(
    lambda x: f"+{x:.1f}s" if x > 0 else f"{x:.1f}s")
push_display["Assessment"] = push_display["pace_delta"].apply(
    lambda x: "🔥 PUSHING HARD" if x > 0.3 else
              ("✅ Slightly faster" if x > 0 else
               ("⚠️ BMW catching" if x > -0.3 else "🔴 BMW faster")))

st.dataframe(
    push_display[["Stint", "driver", "Laps", "Alpine Avg", "BMW Avg",
                   "Delta/Lap", "Total Push", "Assessment"]].rename(
        columns={"driver": "Driver"}),
    use_container_width=True, hide_index=True,
)

total_pushed = push_data[push_data["pace_delta"] > 0]["cumulative_push"].sum()
st.warning(
    f"**Total 'unnecessary' time gained by pushing harder than BMW: "
    f"+{total_pushed:.1f}s across {len(push_data[push_data['pace_delta'] > 0])} stints.** "
    f"This pace wasn't needed to win — it was needed to stay ahead on a strategy "
    f"that required constant leadership. But it came at a fuel cost."
)

st.markdown("---")

# ── 5c. The Cause Chain ──
st.markdown("### 🔗 The Complete Cause Chain")

st.markdown("""
<div class="phase-card">
<p style="font-size: 1rem; line-height: 1.8;">

<strong style="color: #FFD700;">1. WET TRACK CONDITIONS</strong><br>
Interlagos was wet (60-92% humidity, 14-24°C air temp).
Wet conditions cause higher fuel consumption due to wheelspin,
traction corrections, and different braking zones.
The team's fuel model was calibrated for dry — the baseline was already wrong.<br><br>

<strong style="color: #0085CA;">2. AGGRESSIVE STRATEGY DESIGN</strong><br>
Alpine chose "stop first, lead longer" — shorter stints, always on fresh rubber.
Brilliant on paper: they led 102 of 242 laps. But this meant Alpine was
<strong>always the car that had to ATTACK</strong>, never the one cruising in clean air behind.<br><br>

<strong style="color: #E63946;">3. THE 0.4s PRESSURE TRAP (V148-V152)</strong><br>
By lap 148, the gap to BMW was just <strong>-1.7s</strong>.
It fell to <strong>-0.4s by V152</strong> — one slow corner from losing P1.
Félix da Costa had no choice: push to defend.
But pushing burns fuel. BMW was on old tires and CHOSE to close slowly,
knowing they'd retake at the next pit window anyway.
<strong>BMW was hunting; Alpine was running.</strong><br><br>

<strong style="color: #FF6F00;">4. MILESI'S ATTACK MODE (V154-V213)</strong><br>
When Milesi took over, he pushed <strong>+0.3-0.5s/lap faster</strong> than Vanthoor across 2 full stints.
His best lap (1:25.718) was the fastest of any Alpine driver all race.
He gained 20+ seconds of unnecessary pace advantage.
On a wet track, this translated directly to extra fuel burned.<br><br>

<strong style="color: #E63946;">5. THE FATAL REALIZATION (V213)</strong><br>
29 minutes after Stop 5, the team called Milesi in.
The pit lasted only <strong>46 seconds</strong> — a splash-and-dash fuel top-up.
They had burned through the fuel budget 19 laps earlier than planned.
<strong>The aggressive pace that kept them ahead also killed them.</strong>

</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── 5d. The Verdict ──
actual_gap = 57.0
pit_cost = 71.2
projected = actual_gap - pit_cost

st.markdown(f"""
<div class="verdict-box">
    <h2>💀 THE VERDICT</h2>
    <p>
        <strong>Result:</strong> P10, +{actual_gap:.1f}s behind BMW #15<br>
        <strong>6th pit cost:</strong> ~{pit_cost:.1f}s (46s stop + slow outlap)<br>
        <strong>Projected without 6th pit:</strong>
        <span style="color: #4CAF50; font-weight: 700;">{projected:.1f}s AHEAD</span><br><br>
        <span style="font-size: 1.2rem; color: #B0B0B0;">
            Alpine didn't lose because they stopped one extra time.<br>
            They stopped one extra time because they <strong style="color:#E63946;">pushed too hard,
            on a wet track, under pressure they created themselves</strong>.
        </span>
    </p>
</div>
""", unsafe_allow_html=True)
