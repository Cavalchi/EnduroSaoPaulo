"""
📊 Race Overview — Final classification, position evolution, and leader board.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from utils.db import get_dim_cars, get_classification_hourly, get_gap_evolution
from utils.charts import (
    apply_theme, get_team_color, CLASS_COLORS,
    ALPINE_HIGHLIGHT, BMW_HIGHLIGHT, PIT_MARKER_COLOR,
    GRID_COLOR, PLOT_BG, format_time, format_gap,
)
from utils.components import setup_page, render_footer
from utils.i18n import t

st.set_page_config(page_title="Race Overview — 6H São Paulo Analysis", page_icon="📊", layout="wide", initial_sidebar_state="collapsed")

lang = setup_page("overview")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(f"## {t('ro_title', lang)}")
st.markdown(f"*{t('ro_subtitle', lang)}*")
st.markdown("---")

# ---------------------------------------------------------------------------
# 1. Final Classification
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ro_classification', lang)}")

cars = get_dim_cars()

# Split by class
hyper = cars[cars["class"] == "HYPERCAR"].copy()
gt3 = cars[cars["class"] == "LMGT3"].copy()

tab_hyper, tab_gt3, tab_all = st.tabs(["Hypercar", "LMGT3", t("ro_all_classes", lang)])

def style_classification(df):
    """Prepare classification dataframe for display."""
    display_df = df[["final_position", "car_number", "team", "drivers", "total_laps",
                      "gap_first", "total_pit_stops", "total_pit_time_s"]].copy()
    display_df.columns = [t("ro_pos", lang), t("ro_car", lang), t("ro_team", lang),
                           t("ro_drivers", lang), t("ro_laps", lang), t("ro_gap", lang),
                           t("ro_pit_stops", lang), t("ro_pit_time", lang)]
    pit_time_col = t("ro_pit_time", lang)
    display_df[pit_time_col] = display_df[pit_time_col].apply(
        lambda x: format_time(x) if pd.notna(x) else "—"
    )
    gap_col = t("ro_gap", lang)
    display_df[gap_col] = display_df[gap_col].fillna(t("ro_winner", lang))
    return display_df

with tab_hyper:
    st.dataframe(
        style_classification(hyper),
        use_container_width=True,
        hide_index=True,
        height=620,
    )

with tab_gt3:
    st.dataframe(
        style_classification(gt3),
        use_container_width=True,
        hide_index=True,
        height=650,
    )

with tab_all:
    st.dataframe(
        style_classification(cars),
        use_container_width=True,
        hide_index=True,
        height=800,
    )

st.markdown("---")

# ---------------------------------------------------------------------------
# 2. Position Evolution (Hour by Hour)
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ro_position_evolution', lang)}")

hourly = get_classification_hourly()

# Focus selector
focus_options = [t("ro_top5", lang), t("ro_alpine_bmw", lang), t("ro_all_hyper", lang), t("ro_custom", lang)]
focus = st.selectbox(t("ro_focus", lang), focus_options, index=0)

if focus == t("ro_top5", lang):
    highlight_cars = ["15", "51", "12", "38", "83"]
elif focus == t("ro_alpine_bmw", lang):
    highlight_cars = ["35", "36", "15", "20"]
elif focus == t("ro_all_hyper", lang):
    highlight_cars = hyper["car_number"].tolist()
else:
    all_cars = sorted(cars["car_number"].unique().tolist())
    highlight_cars = st.multiselect(t("ro_select_cars", lang), all_cars, default=["35", "15"])

fig_pos = go.Figure()

# Get all unique cars in the hourly data
all_hourly_cars = hourly["car_number"].unique()

for car in all_hourly_cars:
    car_data = hourly[hourly["car_number"] == car].sort_values("hour")
    is_highlight = car in highlight_cars

    team_name = car_data["team"].iloc[0] if len(car_data) > 0 else ""

    fig_pos.add_trace(go.Scatter(
        x=car_data["hour"],
        y=car_data["position"],
        name=f"#{car} {team_name}",
        mode="lines+markers",
        line=dict(
            color=get_team_color(car) if is_highlight else "#333",
            width=3 if is_highlight else 1,
        ),
        marker=dict(size=8 if is_highlight else 3),
        opacity=1.0 if is_highlight else 0.15,
        hovertemplate=(
            f"<b>#{car}</b> {team_name}<br>"
            f"{t('hover_hour', lang)}" + " %{x}: P%{y}<extra></extra>"
        ),
        showlegend=is_highlight,
    ))

fig_pos = apply_theme(fig_pos)
fig_pos.update_layout(
    height=550,
    yaxis=dict(
        autorange="reversed",
        title=t("ro_position", lang),
        dtick=1,
        range=[0.5, 20.5],
    ),
    xaxis=dict(title=t("ro_hour", lang), dtick=1),
)

st.plotly_chart(fig_pos, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 3. Race Leaders — Who led and for how many laps
# ---------------------------------------------------------------------------
st.markdown(f"### {t('ro_leaders', lang)}")
st.markdown(f"*{t('ro_leaders_sub', lang)}*")

# Calculate laps led from gap_evolution data
gap_data = get_gap_evolution()
# Leader is the car with gap_to_leader_s = 0 or minimum cumulative_s per lap
leader_per_lap = gap_data.loc[
    gap_data.groupby("lap_number")["cumulative_s"].idxmin()
][["lap_number", "car_number", "team"]].copy()

laps_led = leader_per_lap.groupby(["car_number", "team"]).size().reset_index(name="laps_led")
laps_led = laps_led.sort_values("laps_led", ascending=True)

fig_leaders = go.Figure()

laps_led_label = t("ro_laps_led", lang)

fig_leaders.add_trace(go.Bar(
    y=[f"#{row['car_number']} {row['team']}" for _, row in laps_led.iterrows()],
    x=laps_led["laps_led"],
    orientation="h",
    marker=dict(
        color=[get_team_color(car) for car in laps_led["car_number"]],
        line=dict(width=0),
    ),
    text=laps_led["laps_led"].apply(lambda x: f"{x} {t('hover_laps', lang)}"),
    textposition="outside",
    textfont=dict(size=13, color="#E0E0E0"),
    hovertemplate=f"<b>%{{y}}</b><br>{t('hover_led', lang)} %{{x}} {t('hover_laps', lang)}<extra></extra>",
))

fig_leaders = apply_theme(fig_leaders)
fig_leaders.update_layout(
    height=max(300, len(laps_led) * 55),
    xaxis=dict(title=laps_led_label, showgrid=True),
    yaxis=dict(title=""),
    showlegend=False,
    margin=dict(l=250),
)

st.plotly_chart(fig_leaders, use_container_width=True)

# Leader sequence timeline
st.markdown(f"#### {t('ro_leader_timeline', lang)}")
st.markdown(f"*{t('ro_leader_timeline_sub', lang)}*")

leader_timeline = leader_per_lap.copy()
leader_timeline["label"] = leader_timeline["car_number"].apply(lambda x: f"#{x}")

fig_timeline = go.Figure()

for car in leader_timeline["car_number"].unique():
    car_laps = leader_timeline[leader_timeline["car_number"] == car]
    team = car_laps["team"].iloc[0]

    # Find contiguous segments
    segments = []
    start_lap = None
    prev_lap = None

    for _, row in car_laps.iterrows():
        if start_lap is None:
            start_lap = row["lap_number"]
            prev_lap = row["lap_number"]
        elif row["lap_number"] == prev_lap + 1:
            prev_lap = row["lap_number"]
        else:
            segments.append((start_lap, prev_lap))
            start_lap = row["lap_number"]
            prev_lap = row["lap_number"]
    if start_lap is not None:
        segments.append((start_lap, prev_lap))

    for seg_start, seg_end in segments:
        duration = seg_end - seg_start + 1
        fig_timeline.add_trace(go.Bar(
            x=[duration],
            y=[f"#{car}"],
            base=[seg_start],
            orientation="h",
            marker=dict(color=get_team_color(car)),
            name=f"#{car} {team}",
            showlegend=False,
            hovertemplate=(
                f"<b>#{car}</b> {team}<br>"
                f"{t('hover_laps', lang).capitalize()} {seg_start}–{seg_end} ({duration} {t('hover_laps', lang)})<extra></extra>"
            ),
        ))

fig_timeline = apply_theme(fig_timeline)
fig_timeline.update_layout(
    height=250,
    xaxis=dict(title=t("ro_lap_number", lang), range=[0, 245]),
    yaxis=dict(title=""),
    barmode="stack",
    showlegend=False,
    margin=dict(l=80),
)

st.plotly_chart(fig_timeline, use_container_width=True)

render_footer(lang)
