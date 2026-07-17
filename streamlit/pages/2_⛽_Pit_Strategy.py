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
from utils.i18n import t

st.set_page_config(page_title="Pit Strategy — 6H São Paulo Analysis", page_icon="⛽", layout="wide", initial_sidebar_state="collapsed")

lang = setup_page("strategy")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(f"## {t('ps_title', lang)}")
st.markdown(f"*{t('ps_subtitle', lang)}*")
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
st.markdown(f"### {t('ps_overview', lang)}")

col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_stops = strategy["total_pit_stops"].mean()
    st.metric(t("ps_avg_stops", lang), f"{avg_stops:.1f}")

with col2:
    avg_time = strategy["total_pit_time_s"].mean()
    st.metric(t("ps_avg_time", lang), format_time(avg_time))

with col3:
    fastest = strategy["fastest_pit_s"].min()
    fastest_car = strategy.loc[strategy["fastest_pit_s"].idxmin(), "car_number"]
    st.metric(t("ps_fastest", lang), format_time(fastest), f"#{fastest_car}")

with col4:
    alpine_delta = strategy.loc[strategy["car_number"] == "35", "pit_time_delta_vs_p1_s"].values[0]
    st.metric(t("ps_alpine_delta", lang), f"+{alpine_delta:.1f}s", delta=f"{alpine_delta:.0f}s {t('ps_penalty', lang)}", delta_color="inverse")

st.markdown("---")

# ---------------------------------------------------------------------------
# 1. Total Pit Time — Horizontal Bar Chart
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ps_total_time', lang)}")

# Filter out Toyota #8 (extreme outlier with 23min pit)
strategy_clean = strategy[strategy["car_number"] != "8"].copy()
strategy_clean = strategy_clean.sort_values("total_pit_time_s", ascending=True)
st.caption(f"ℹ️ {t('ps_toyota_note', lang)}")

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
        f"{format_time(t_val)}  ({int(s)} stops)"
        for t_val, s in zip(strategy_clean["total_pit_time_s"], strategy_clean["total_pit_stops"])
    ],
    textposition="outside",
    textfont=dict(size=11, color="#B0B0B0"),
    hovertemplate=(
        "<b>%{y}</b><br>"
        f"{t('hover_total', lang)}: " + "%{x:.1f}s<br>"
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
    xaxis=dict(title=t("ps_duration_s", lang)),
    yaxis=dict(title=""),
    showlegend=False,
    margin=dict(l=250, r=120),
)

st.plotly_chart(fig_pit_time, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 2. Pit Stop Timeline — When each Hypercar stopped
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ps_timeline', lang)}")
st.markdown(f"*{t('ps_timeline_sub', lang)}*")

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
                f"{t('hover_pit_stop_n', lang)} #{j+1}<br>"
                f"{t('hover_lap', lang)} {pit['lap_number']}<extra></extra>"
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
    xaxis=dict(title=t("ro_lap_number", lang), range=[0, 245]),
    yaxis=dict(title=""),
    showlegend=False,
    margin=dict(l=100),
)

st.plotly_chart(fig_timeline, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 3. Pit Stop Duration Breakdown
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ps_durations', lang)}")

# Car selector
selected_cars = st.multiselect(
    t("ps_select_compare", lang),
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
            text=[format_time(t_val) for t_val in car_pits["pit_duration_s"]],
            textposition="outside",
            textfont=dict(size=10),
            hovertemplate=(
                f"<b>#{car}</b> {team}<br>"
                f"{t('hover_stop', lang)}" + " %{x}<br>"
                f"{t('hover_duration', lang)}: " + "%{y:.1f}s (%{text})<br>"
                "<extra></extra>"
            ),
        ))

    fig_pits = apply_theme(fig_pits)
    fig_pits.update_layout(
        height=450,
        barmode="group",
        xaxis=dict(title=t("ps_pit_stop", lang)),
        yaxis=dict(title=t("ps_duration_s", lang)),
    )

    st.plotly_chart(fig_pits, use_container_width=True)

    # Driver changes table
    st.markdown(f"#### {t('ps_rotations', lang)}")

    for car in selected_cars:
        car_pits = pit_raw[pit_raw["car_number"] == car].sort_values("stop_number")
        team = cars.loc[cars["car_number"] == car, "team"].values[0]

        with st.expander(f"#{car} — {team}", expanded=(car == "35")):
            display_pits = car_pits[["stop_number", "driver_in", "driver_out",
                                      "pit_duration_s", "cumulative_s"]].copy()
            display_pits.columns = [t("ps_stop_n", lang), t("ps_driver_in", lang),
                                     t("ps_driver_out", lang), f"{t('ps_duration', lang)} (s)",
                                     f"{t('ps_cumulative', lang)} (s)"]
            dur_col = f"{t('ps_duration', lang)} (s)"
            cum_col = f"{t('ps_cumulative', lang)} (s)"
            display_pits[t("ps_duration", lang)] = display_pits[dur_col].apply(format_time)
            display_pits[t("ps_cumulative", lang)] = display_pits[cum_col].apply(format_time)
            display_pits[t("ps_driver_change", lang)] = display_pits.apply(
                lambda r: t("ps_yes", lang) if r[t("ps_driver_in", lang)] != r[t("ps_driver_out", lang)] else "—",
                axis=1
            )
            st.dataframe(
                display_pits[[t("ps_stop_n", lang), t("ps_driver_in", lang), t("ps_driver_out", lang),
                               t("ps_duration", lang), t("ps_cumulative", lang), t("ps_driver_change", lang)]],
                use_container_width=True,
                hide_index=True,
            )

st.markdown("---")

# ---------------------------------------------------------------------------
# 4. Strategy Summary Table
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ps_strategy_table', lang)}")

display_strat = strategy_clean[["final_position", "car_number", "team",
                                 "total_pit_stops", "total_pit_time_s",
                                 "avg_pit_duration_s", "fastest_pit_s",
                                 "slowest_pit_s", "pit_time_delta_vs_p1_s"]].copy()
display_strat.columns = [t("ro_pos", lang), t("ro_car", lang), t("ro_team", lang),
                           t("ps_stops", lang), f"{t('ps_total', lang)} (s)",
                           f"{t('ps_avg', lang)} (s)", f"{t('ps_fastest_col', lang)} (s)",
                           f"{t('ps_slowest', lang)} (s)", f"{t('ps_delta_p1', lang)} (s)"]

total_col = f"{t('ps_total', lang)} (s)"
avg_col = f"{t('ps_avg', lang)} (s)"
fast_col = f"{t('ps_fastest_col', lang)} (s)"
slow_col = f"{t('ps_slowest', lang)} (s)"
delta_col = f"{t('ps_delta_p1', lang)} (s)"

display_strat[t("ps_total", lang)] = display_strat[total_col].apply(format_time)
display_strat[t("ps_avg", lang)] = display_strat[avg_col].apply(format_time)
display_strat[t("ps_fastest_col", lang)] = display_strat[fast_col].apply(format_time)
display_strat[t("ps_slowest", lang)] = display_strat[slow_col].apply(format_time)
display_strat[t("ps_delta_p1", lang)] = display_strat[delta_col].apply(
    lambda x: f"+{x:.1f}s" if x > 0 else ("—" if x == 0 else f"{x:.1f}s")
)

pos_col = t("ro_pos", lang)
st.dataframe(
    display_strat[[pos_col, t("ro_car", lang), t("ro_team", lang), t("ps_stops", lang),
                     t("ps_total", lang), t("ps_avg", lang), t("ps_fastest_col", lang),
                     t("ps_slowest", lang), t("ps_delta_p1", lang)]].sort_values(pos_col),
    use_container_width=True,
    hide_index=True,
)

render_footer(lang)
