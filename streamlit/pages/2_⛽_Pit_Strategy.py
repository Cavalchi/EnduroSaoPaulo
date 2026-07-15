"""
⛽ Pit Strategy — Pit stop comparison, timeline, and driver changes.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

from utils.db import get_pit_strategy, get_pit_stops_raw, get_dim_cars, get_gap_evolution
from utils.charts import (
    apply_theme, get_team_color, CLASS_COLORS,
    ALPINE_HIGHLIGHT, BMW_HIGHLIGHT, PIT_MARKER_COLOR,
    GRID_COLOR, format_time, format_gap,
)
from utils.components import setup_page, render_footer

st.set_page_config(page_title="Pit Strategy — 6H São Paulo Analysis", page_icon="⛽", layout="wide", initial_sidebar_state="collapsed")

lang = setup_page("strategy")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("## Pit Strategy Comparison")
st.markdown("*How pit stop strategy defined the race outcome*")
st.markdown("---")

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
strategy = get_pit_strategy()
pit_raw = get_pit_stops_raw()
cars = get_dim_cars()

# ---------------------------------------------------------------------------
# Key Metrics
# ---------------------------------------------------------------------------
st.markdown("### Hypercar Pit Strategy Overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_stops = strategy["total_pit_stops"].mean()
    st.metric("Avg Pit Stops", f"{avg_stops:.1f}", help="Average across all Hypercar entries")

with col2:
    avg_time = strategy["total_pit_time_s"].mean()
    st.metric("Avg Total Pit Time", format_time(avg_time))

with col3:
    fastest = strategy["fastest_pit_s"].min()
    fastest_car = strategy.loc[strategy["fastest_pit_s"].idxmin(), "car_number"]
    st.metric("Fastest Single Pit", format_time(fastest), f"#{fastest_car}")

with col4:
    alpine_delta = strategy.loc[strategy["car_number"] == "35", "pit_time_delta_vs_p1_s"].values[0]
    st.metric("Alpine #35 Δ vs P1", f"+{alpine_delta:.1f}s", delta=f"{alpine_delta:.0f}s penalty", delta_color="inverse")

st.markdown("---")

# ---------------------------------------------------------------------------
# 1. Total Pit Time — Horizontal Bar Chart
# ---------------------------------------------------------------------------
st.markdown("### Total Pit Time by Car")

# Filter out Toyota #8 (extreme outlier with 23min pit)
strategy_clean = strategy[strategy["car_number"] != "8"].copy()
strategy_clean = strategy_clean.sort_values("total_pit_time_s", ascending=True)

fig_pit_time = go.Figure()

fig_pit_time.add_trace(go.Bar(
    y=[f"#{row['car_number']} {row['team']}" for _, row in strategy_clean.iterrows()],
    x=strategy_clean["total_pit_time_s"],
    orientation="h",
    marker=dict(
        color=[get_team_color(car) for car in strategy_clean["car_number"]],
        line=dict(width=0),
    ),
    text=[
        f"{format_time(t)}  ({int(s)} stops)"
        for t, s in zip(strategy_clean["total_pit_time_s"], strategy_clean["total_pit_stops"])
    ],
    textposition="outside",
    textfont=dict(size=11, color="#B0B0B0"),
    hovertemplate=(
        "<b>%{y}</b><br>"
        "Total: %{x:.1f}s<br>"
        "<extra></extra>"
    ),
))

# Add P1 reference line
p1_time = strategy.loc[strategy["final_position"] == 1, "total_pit_time_s"].values[0]
fig_pit_time.add_vline(
    x=p1_time, line_dash="dash", line_color=BMW_HIGHLIGHT, line_width=2,
    annotation_text=f"P1 (BMW #15): {format_time(p1_time)}",
    annotation_position="top right",
    annotation_font_color=BMW_HIGHLIGHT,
)

fig_pit_time = apply_theme(fig_pit_time)
fig_pit_time.update_layout(
    height=max(400, len(strategy_clean) * 42),
    xaxis=dict(title="Total Pit Time (seconds)"),
    yaxis=dict(title=""),
    showlegend=False,
    margin=dict(l=250, r=120),
)

st.plotly_chart(fig_pit_time, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 2. Pit Stop Timeline — When each Hypercar stopped
# ---------------------------------------------------------------------------
st.markdown("### Pit Stop Timeline")
st.markdown("*When each car made their pit stops during the race*")

# Get pit entry laps from gap evolution
gap_all = get_gap_evolution()
pit_entries = gap_all[gap_all["is_pit_in"]].copy()

# Focus on Hypercar
hyper_cars = cars[cars["class"] == "HYPERCAR"]["car_number"].tolist()
pit_hyper = pit_entries[pit_entries["car_number"].isin(hyper_cars)].copy()

# Sort cars by final position
car_order = cars[cars["class"] == "HYPERCAR"].sort_values("final_position")["car_number"].tolist()

fig_timeline = go.Figure()

for i, car in enumerate(car_order):
    car_pits = pit_hyper[pit_hyper["car_number"] == car].sort_values("lap_number")
    team = car_pits["team"].iloc[0] if len(car_pits) > 0 else ""

    for j, (_, pit) in enumerate(car_pits.iterrows()):
        fig_timeline.add_trace(go.Scatter(
            x=[pit["lap_number"]],
            y=[f"P{cars.loc[cars['car_number']==car, 'final_position'].values[0]} #{car}"],
            mode="markers",
            marker=dict(
                color=get_team_color(car),
                size=14,
                symbol="diamond",
                line=dict(width=1, color="white"),
            ),
            name=f"#{car}" if j == 0 else None,
            showlegend=(j == 0),
            hovertemplate=(
                f"<b>#{car}</b> {team}<br>"
                f"Pit Stop #{j+1}<br>"
                f"Lap {pit['lap_number']}<extra></extra>"
            ),
        ))

# Highlight Alpine #35 6th pit
alpine_6th = pit_hyper[(pit_hyper["car_number"] == "35")].sort_values("lap_number")
if len(alpine_6th) >= 6:
    sixth_pit_lap = alpine_6th.iloc[5]["lap_number"]
    fig_timeline.add_annotation(
        x=sixth_pit_lap, y=f"P10 #35",
        text="FATAL 6th Pit",
        showarrow=True, arrowhead=2,
        arrowcolor=PIT_MARKER_COLOR,
        font=dict(color=PIT_MARKER_COLOR, size=12, family="Inter"),
        ax=50, ay=-30,
    )

fig_timeline = apply_theme(fig_timeline)
fig_timeline.update_layout(
    height=650,
    xaxis=dict(title="Lap Number", range=[0, 245]),
    yaxis=dict(title=""),
    showlegend=False,
    margin=dict(l=100),
)

st.plotly_chart(fig_timeline, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 3. Pit Stop Duration Breakdown
# ---------------------------------------------------------------------------
st.markdown("### Individual Pit Stop Durations")

# Car selector
selected_cars = st.multiselect(
    "Select cars to compare",
    sorted(hyper_cars),
    default=["15", "35", "51"],
    format_func=lambda x: f"#{x} — {cars.loc[cars['car_number']==x, 'team'].values[0]}",
)

if selected_cars:
    fig_pits = go.Figure()

    for car in selected_cars:
        car_pits = pit_raw[pit_raw["car_number"] == car].sort_values("stop_number")
        team = cars.loc[cars["car_number"] == car, "team"].values[0]

        fig_pits.add_trace(go.Bar(
            x=[f"Stop {int(s)}" for s in car_pits["stop_number"]],
            y=car_pits["pit_duration_s"],
            name=f"#{car} {team}",
            marker=dict(
                color=get_team_color(car),
                line=dict(width=1, color="rgba(255,255,255,0.1)"),
            ),
            text=[format_time(t) for t in car_pits["pit_duration_s"]],
            textposition="outside",
            textfont=dict(size=10),
            hovertemplate=(
                f"<b>#{car}</b> {team}<br>"
                "Stop %{x}<br>"
                "Duration: %{y:.1f}s (%{text})<br>"
                "<extra></extra>"
            ),
        ))

    fig_pits = apply_theme(fig_pits)
    fig_pits.update_layout(
        height=450,
        barmode="group",
        xaxis=dict(title="Pit Stop"),
        yaxis=dict(title="Duration (seconds)"),
    )

    st.plotly_chart(fig_pits, use_container_width=True)

    # Driver changes table
    st.markdown("#### Driver Rotations")

    for car in selected_cars:
        car_pits = pit_raw[pit_raw["car_number"] == car].sort_values("stop_number")
        team = cars.loc[cars["car_number"] == car, "team"].values[0]

        with st.expander(f"#{car} — {team}", expanded=(car == "35")):
            display_pits = car_pits[["stop_number", "driver_in", "driver_out",
                                      "pit_duration_s", "cumulative_s"]].copy()
            display_pits.columns = ["Stop #", "Driver In", "Driver Out",
                                     "Duration (s)", "Cumulative (s)"]
            display_pits["Duration"] = display_pits["Duration (s)"].apply(format_time)
            display_pits["Cumulative"] = display_pits["Cumulative (s)"].apply(format_time)
            display_pits["Driver Change"] = display_pits.apply(
                lambda r: "Yes" if r["Driver In"] != r["Driver Out"] else "—",
                axis=1
            )
            st.dataframe(
                display_pits[["Stop #", "Driver In", "Driver Out", "Duration",
                               "Cumulative", "Driver Change"]],
                use_container_width=True,
                hide_index=True,
            )

st.markdown("---")

# ---------------------------------------------------------------------------
# 4. Strategy Summary Table
# ---------------------------------------------------------------------------
st.markdown("### Strategy Comparison Table")

display_strat = strategy_clean[["final_position", "car_number", "team",
                                 "total_pit_stops", "total_pit_time_s",
                                 "avg_pit_duration_s", "fastest_pit_s",
                                 "slowest_pit_s", "pit_time_delta_vs_p1_s"]].copy()
display_strat.columns = ["Pos", "Car #", "Team", "Stops", "Total Time (s)",
                           "Avg Duration (s)", "Fastest (s)", "Slowest (s)", "Δ vs P1 (s)"]
display_strat["Total Time"] = display_strat["Total Time (s)"].apply(format_time)
display_strat["Avg"] = display_strat["Avg Duration (s)"].apply(format_time)
display_strat["Fastest"] = display_strat["Fastest (s)"].apply(format_time)
display_strat["Slowest"] = display_strat["Slowest (s)"].apply(format_time)
display_strat["Δ vs P1"] = display_strat["Δ vs P1 (s)"].apply(
    lambda x: f"+{x:.1f}s" if x > 0 else ("—" if x == 0 else f"{x:.1f}s")
)

st.dataframe(
    display_strat[["Pos", "Car #", "Team", "Stops", "Total Time",
                     "Avg", "Fastest", "Slowest", "Δ vs P1"]].sort_values("Pos"),
    use_container_width=True,
    hide_index=True,
)

render_footer(lang)
