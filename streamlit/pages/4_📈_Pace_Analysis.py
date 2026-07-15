"""
📈 Pace Analysis — Lap times, sector performance, and stint degradation.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

from utils.db import get_lap_times, get_stints, get_dim_cars
from utils.charts import (
    apply_theme, get_team_color, CLASS_COLORS,
    GRID_COLOR, PLOT_BG, format_time, format_gap,
)
from utils.components import setup_page, render_footer

st.set_page_config(page_title="Pace Analysis — 6H São Paulo Analysis", page_icon="📈", layout="wide", initial_sidebar_state="collapsed")

lang = setup_page("pace")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown("## Pace Analysis")
st.markdown("*Deep-dive into lap times, sector performance, and tire degradation*")
st.markdown("---")

# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
cars = get_dim_cars()
hyper_cars = cars[cars["class"] == "HYPERCAR"]["car_number"].tolist()
gt3_cars = cars[cars["class"] == "LMGT3"]["car_number"].tolist()

# ---------------------------------------------------------------------------
# Car Selector
# ---------------------------------------------------------------------------
class_filter = st.radio("Class", ["Hypercar", "LMGT3"], horizontal=True)
available_cars = hyper_cars if class_filter == "Hypercar" else gt3_cars

default_cars = ["15", "35", "51"] if class_filter == "Hypercar" else available_cars[:3]
selected_cars = st.multiselect(
    "Select cars to analyze",
    available_cars,
    default=default_cars,
    format_func=lambda x: f"#{x} — {cars.loc[cars['car_number']==x, 'team'].values[0]}",
)

if not selected_cars:
    st.warning("Please select at least one car to continue.")
    st.stop()

laps = get_lap_times(selected_cars)
stints = get_stints(selected_cars)

st.markdown("---")

# ---------------------------------------------------------------------------
# 1. Lap Time Scatter Plot
# ---------------------------------------------------------------------------
st.markdown("### Lap Times")

# Filter options
show_clean_only = st.checkbox("Show clean laps only (hide pit in/out, FCY, formation)", value=True)

if show_clean_only:
    plot_laps = laps[laps["is_clean_lap"]].copy()
else:
    plot_laps = laps.copy()

fig_scatter = go.Figure()

for car in selected_cars:
    car_laps = plot_laps[plot_laps["car_number"] == car]
    team = cars.loc[cars["car_number"] == car, "team"].values[0]

    fig_scatter.add_trace(go.Scatter(
        x=car_laps["lap_number"],
        y=car_laps["lap_time_s"],
        mode="markers",
        name=f"#{car} {team}",
        marker=dict(
            color=get_team_color(car),
            size=5,
            opacity=0.5,
        ),
        hovertemplate=(
            f"<b>#{car}</b> {team}<br>"
            "Lap %{x}<br>"
            "Time: %{y:.3f}s<br>"
            f"<extra></extra>"
        ),
    ))

    # Add rolling average
    rolling = car_laps.set_index("lap_number")["lap_time_s"].rolling(7, center=True).mean()
    fig_scatter.add_trace(go.Scatter(
        x=rolling.index,
        y=rolling.values,
        mode="lines",
        name=f"#{car} trend",
        line=dict(color=get_team_color(car), width=2.5),
        showlegend=False,
    ))

fig_scatter = apply_theme(fig_scatter)

# Dynamic y-axis based on data
y_min = plot_laps["lap_time_s"].quantile(0.01) - 1
y_max = plot_laps["lap_time_s"].quantile(0.95) + 2

fig_scatter.update_layout(
    height=500,
    xaxis=dict(title="Lap Number", range=[0, 245]),
    yaxis=dict(title="Lap Time (seconds)", range=[y_min, y_max]),
)

st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 2. Stint Degradation Analysis
# ---------------------------------------------------------------------------
st.markdown("### Stint Degradation")
st.markdown("*Positive = getting slower (tire degradation). Negative = getting faster (fuel burn / grip improvement).*")

fig_deg = go.Figure()

for car in selected_cars:
    car_stints = stints[stints["car_number"] == car]
    team = cars.loc[cars["car_number"] == car, "team"].values[0]

    fig_deg.add_trace(go.Bar(
        x=[f"S{int(s)}" for s in car_stints["stint_number"]],
        y=car_stints["degradation_s"],
        name=f"#{car} {team}",
        marker=dict(
            color=[
                "#4CAF50" if d <= 0 else "#E63946"
                for d in car_stints["degradation_s"]
            ],
            pattern_shape=[
                "" if car == selected_cars[0] else "/"
                for _ in car_stints["degradation_s"]
            ] if len(selected_cars) > 1 else None,
            line=dict(width=1, color="rgba(255,255,255,0.2)"),
            opacity=0.85,
        ),
        text=[f"{d:+.3f}s" for d in car_stints["degradation_s"]],
        textposition="outside",
        textfont=dict(size=10),
        hovertemplate=(
            f"<b>#{car}</b> Stint %{{x}}<br>"
            "Driver: %{customdata[0]}<br>"
            "Degradation: %{y:.3f}s<br>"
            "Laps: %{customdata[1]}<extra></extra>"
        ),
        customdata=list(zip(car_stints["driver"], car_stints["clean_laps"].astype(int))),
    ))

fig_deg = apply_theme(fig_deg)
fig_deg.update_layout(
    height=400,
    barmode="group",
    xaxis=dict(title="Stint"),
    yaxis=dict(title="Degradation (seconds)", zeroline=True, zerolinecolor="#FFFFFF", zerolinewidth=1),
)

st.plotly_chart(fig_deg, use_container_width=True)

st.markdown("---")

# ---------------------------------------------------------------------------
# 3. Sector Analysis
# ---------------------------------------------------------------------------
st.markdown("### Sector Performance")

# Calculate best sectors per car (clean laps only)
clean_laps = laps[laps["is_clean_lap"]].copy()

sector_stats = []
for car in selected_cars:
    car_data = clean_laps[clean_laps["car_number"] == car]
    team = cars.loc[cars["car_number"] == car, "team"].values[0]

    if len(car_data) > 0:
        sector_stats.append({
            "car_number": car,
            "team": team,
            "best_s1": car_data["s1_s"].min() if car_data["s1_s"].notna().any() else None,
            "best_s2": car_data["s2_s"].min() if car_data["s2_s"].notna().any() else None,
            "best_s3": car_data["s3_s"].min() if car_data["s3_s"].notna().any() else None,
            "avg_s1": car_data["s1_s"].mean() if car_data["s1_s"].notna().any() else None,
            "avg_s2": car_data["s2_s"].mean() if car_data["s2_s"].notna().any() else None,
            "avg_s3": car_data["s3_s"].mean() if car_data["s3_s"].notna().any() else None,
            "best_lap": car_data["lap_time_s"].min(),
            "avg_lap": car_data["lap_time_s"].mean(),
        })

sector_df = pd.DataFrame(sector_stats)

if len(sector_df) > 0 and sector_df["best_s1"].notna().any():
    tab_best, tab_avg = st.tabs(["Best Sectors", "Average Sectors"])

    with tab_best:
        fig_sectors = go.Figure()

        for _, row in sector_df.iterrows():
            car = row["car_number"]
            fig_sectors.add_trace(go.Bar(
                x=["S1", "S2", "S3"],
                y=[row["best_s1"], row["best_s2"], row["best_s3"]],
                name=f"#{car} {row['team']}",
                marker=dict(color=get_team_color(car)),
                text=[
                    format_time(row["best_s1"]) if pd.notna(row["best_s1"]) else "—",
                    format_time(row["best_s2"]) if pd.notna(row["best_s2"]) else "—",
                    format_time(row["best_s3"]) if pd.notna(row["best_s3"]) else "—",
                ],
                textposition="outside",
                textfont=dict(size=10),
            ))

        fig_sectors = apply_theme(fig_sectors)
        fig_sectors.update_layout(
            height=400,
            barmode="group",
            xaxis=dict(title="Sector"),
            yaxis=dict(title="Time (seconds)"),
        )
        st.plotly_chart(fig_sectors, use_container_width=True)

        # Summary table
        display_sectors = sector_df.copy()
        display_sectors["Car"] = display_sectors["car_number"].apply(lambda x: f"#{x}")
        display_sectors["Team"] = display_sectors["team"]
        display_sectors["Best S1"] = display_sectors["best_s1"].apply(lambda x: format_time(x) if pd.notna(x) else "—")
        display_sectors["Best S2"] = display_sectors["best_s2"].apply(lambda x: format_time(x) if pd.notna(x) else "—")
        display_sectors["Best S3"] = display_sectors["best_s3"].apply(lambda x: format_time(x) if pd.notna(x) else "—")
        display_sectors["Theoretical Best"] = display_sectors.apply(
            lambda r: format_time(
                (r["best_s1"] if pd.notna(r["best_s1"]) else 0) +
                (r["best_s2"] if pd.notna(r["best_s2"]) else 0) +
                (r["best_s3"] if pd.notna(r["best_s3"]) else 0)
            ), axis=1
        )
        display_sectors["Actual Best"] = display_sectors["best_lap"].apply(format_time)

        st.dataframe(
            display_sectors[["Car", "Team", "Best S1", "Best S2", "Best S3",
                              "Theoretical Best", "Actual Best"]],
            use_container_width=True,
            hide_index=True,
        )

    with tab_avg:
        fig_avg = go.Figure()

        for _, row in sector_df.iterrows():
            car = row["car_number"]
            fig_avg.add_trace(go.Bar(
                x=["S1", "S2", "S3"],
                y=[row["avg_s1"], row["avg_s2"], row["avg_s3"]],
                name=f"#{car} {row['team']}",
                marker=dict(color=get_team_color(car)),
            ))

        fig_avg = apply_theme(fig_avg)
        fig_avg.update_layout(
            height=400,
            barmode="group",
            xaxis=dict(title="Sector"),
            yaxis=dict(title="Avg Time (seconds)"),
        )
        st.plotly_chart(fig_avg, use_container_width=True)
else:
    st.info("Sector data not available for the selected cars.")

st.markdown("---")

# ---------------------------------------------------------------------------
# 4. Speed Analysis
# ---------------------------------------------------------------------------
st.markdown("### Speed Analysis")

clean_with_speed = clean_laps[clean_laps["top_speed_kph"].notna()].copy()

if len(clean_with_speed) > 0:
    col_speed1, col_speed2 = st.columns(2)

    with col_speed1:
        st.markdown("#### Top Speed per Car")

        speed_stats = []
        for car in selected_cars:
            car_data = clean_with_speed[clean_with_speed["car_number"] == car]
            if len(car_data) > 0:
                team = cars.loc[cars["car_number"] == car, "team"].values[0]
                speed_stats.append({
                    "car_number": car,
                    "team": team,
                    "max_speed": car_data["top_speed_kph"].max(),
                    "avg_speed": car_data["kph"].mean(),
                })

        speed_df = pd.DataFrame(speed_stats).sort_values("max_speed", ascending=True)

        fig_speed = go.Figure()
        fig_speed.add_trace(go.Bar(
            y=[f"#{row['car_number']} {row['team']}" for _, row in speed_df.iterrows()],
            x=speed_df["max_speed"],
            orientation="h",
            marker=dict(color=[get_team_color(c) for c in speed_df["car_number"]]),
            text=[f"{s:.1f} km/h" for s in speed_df["max_speed"]],
            textposition="outside",
            textfont=dict(size=11),
        ))

        fig_speed = apply_theme(fig_speed)
        fig_speed.update_layout(
            height=max(250, len(speed_df) * 50),
            xaxis=dict(title="Top Speed (km/h)"),
            yaxis=dict(title=""),
            showlegend=False,
            margin=dict(l=200, r=80),
        )
        st.plotly_chart(fig_speed, use_container_width=True)

    with col_speed2:
        st.markdown("#### Avg Lap Speed per Car")

        speed_df_avg = pd.DataFrame(speed_stats).sort_values("avg_speed", ascending=True)

        fig_avg_speed = go.Figure()
        fig_avg_speed.add_trace(go.Bar(
            y=[f"#{row['car_number']} {row['team']}" for _, row in speed_df_avg.iterrows()],
            x=speed_df_avg["avg_speed"],
            orientation="h",
            marker=dict(color=[get_team_color(c) for c in speed_df_avg["car_number"]]),
            text=[f"{s:.1f} km/h" for s in speed_df_avg["avg_speed"]],
            textposition="outside",
            textfont=dict(size=11),
        ))

        fig_avg_speed = apply_theme(fig_avg_speed)
        fig_avg_speed.update_layout(
            height=max(250, len(speed_df_avg) * 50),
            xaxis=dict(title="Avg Speed (km/h)"),
            yaxis=dict(title=""),
            showlegend=False,
            margin=dict(l=200, r=80),
        )
        st.plotly_chart(fig_avg_speed, use_container_width=True)
else:
    st.info("Speed data not available for the selected cars.")

st.markdown("---")

# ---------------------------------------------------------------------------
# 5. Stint Performance Summary
# ---------------------------------------------------------------------------
st.markdown("### Stint Performance Summary")

stint_display = stints[stints["car_number"].isin(selected_cars)].copy()
stint_display["Car"] = stint_display["car_number"].apply(lambda x: f"#{x}")
stint_display["Stint"] = stint_display["stint_number"].apply(lambda x: f"S{int(x)}")
stint_display["Laps"] = stint_display.apply(
    lambda r: f"V{int(r['stint_start_lap'])}–V{int(r['stint_end_lap'])} ({int(r['clean_laps'])}/{int(r['total_laps'])})",
    axis=1
)
stint_display["Avg Pace"] = stint_display["avg_pace_s"].apply(format_time)
stint_display["Best Lap"] = stint_display["best_lap_s"].apply(format_time)
stint_display["Deg."] = stint_display["degradation_s"].apply(lambda x: f"{x:+.3f}s")

st.dataframe(
    stint_display[["Car", "Stint", "driver", "Laps", "Avg Pace", "Best Lap", "Deg.", "fcy_laps"]].rename(
        columns={"driver": "Driver", "fcy_laps": "FCY Laps"}
    ),
    use_container_width=True,
    hide_index=True,
    height=500,
)

render_footer(lang)
