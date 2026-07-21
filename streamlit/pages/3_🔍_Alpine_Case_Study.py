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

from utils.db import get_gap_evolution, get_stints, get_pit_stops_raw, get_dim_cars, query, SCHEMA_STAGING, SCHEMA_MARTS
from utils.theme import COLORS, TEAM_COLORS, CAR_NUMBER_COLORS
from utils.charts import (
    apply_theme, get_team_color, ALPINE_HIGHLIGHT, BMW_HIGHLIGHT,
    PIT_MARKER_COLOR, FCY_COLOR, GRID_COLOR, PLOT_BG,
    format_time, format_gap,
)
from utils.components import setup_page, render_footer
from utils.i18n import t

st.set_page_config(page_title="Alpine Case Study — 6H São Paulo Analysis", page_icon="🔍", layout="wide", initial_sidebar_state="collapsed")

lang = setup_page("alpine")

# ---------------------------------------------------------------------------
# Narrative Translations Override / Support
# ---------------------------------------------------------------------------
narrative_highlights = {
    "en": {
        "p1_title": "PHASE 1: THE STRATEGY",
        "p1_desc": "Alpine pitted on lap 142. The bet: clean track = recovered time.",
        "p2_title": "PHASE 2: THE HUNT",
        "p2_desc": "BMW closes the gap under damp conditions. Adjust the slider below to witness the chase up to the critical moment.",
        "p3_title": "PHASE 3: THE FALSE HOPE",
        "p3_desc": "Milesi builds a massive 15s lead, but pushes the fuel consumption too high.",
        "p4_title": "PHASE 4: THE COLLAPSE",
        "p4_desc": "The 6th pit stop was a splash-and-dash fuel top-up. A victory projected becomes defeat.",
        "slider_hunt": "Visualize chase up to lap:",
        "overtake_ann": "BMW OVERTAKE POINT (Lap 152)",
        "whatif_title": "WHAT-IF SIMULATION: ELIMINATE THE EXTRA PIT STOP",
        "whatif_desc": "Adjust the slider to simulate the impact of avoiding or reducing the time lost in the 6th splash pit stop.",
        "whatif_slider": "Time saved by avoiding the 6th pit (seconds)",
        "win_projected": "Projected Victory:",
        "loss_projected": "Projected Defeat:",
        "ahead_winner": "ahead of BMW #15",
        "behind_winner": "behind BMW #15",
        "gap_pre_pit_title": "Pre-Pit Gap Evolution (Laps 100-142)",
        "gap_hunt_title": "Chase Gap Evolution (Laps 130-180)",
    },
    "pt": {
        "p1_title": "FASE 1: A ESTRATÉGIA",
        "p1_desc": "Alpine parou na volta 142. A aposta: pista limpa = tempo recuperado.",
        "p2_title": "FASE 2: A CAÇADA",
        "p2_desc": "BMW reduz a diferença sob pista úmida. Ajuste o controle abaixo para acompanhar a caçada até o momento crítico.",
        "p3_title": "FASE 3: A FALSA ESPERANÇA",
        "p3_desc": "Milesi constrói uma liderança massiva de 15s, mas eleva demais o consumo de combustível.",
        "p4_title": "FASE 4: O COLAPSO",
        "p4_desc": "O 6º pit stop foi apenas um splash rápido de combustível. Uma vitória projetada que se tornou derrota.",
        "slider_hunt": "Visualizar caçada até a volta:",
        "overtake_ann": "PONTO DE ULTRAPASSAGEM DA BMW (Volta 152)",
        "whatif_title": "SIMULAÇÃO WHAT-IF: ELIMINAR A PARADA EXTRA",
        "whatif_desc": "Ajuste o controle para simular o impacto de evitar ou reduzir o tempo perdido no 6º pit stop (splash).",
        "whatif_slider": "Tempo economizado ao evitar a 6ª parada (segundos)",
        "win_projected": "Vitória projetada:",
        "loss_projected": "Derrota projetada:",
        "ahead_winner": "à frente da BMW #15",
        "behind_winner": "atrás da BMW #15",
        "gap_pre_pit_title": "Evolução do Gap Pré-Pit (Voltas 100-142)",
        "gap_hunt_title": "Evolução do Gap na Caçada (Voltas 130-180)",
    }
}

n_texts = narrative_highlights.get(lang if lang in narrative_highlights else "en")

# ---------------------------------------------------------------------------
# Data Loading
# ---------------------------------------------------------------------------
gap_alpine = get_gap_evolution(["35"])
gap_bmw = get_gap_evolution(["15"])
stints_alpine = get_stints(["35"])
stints_bmw = get_stints(["15"])
all_pits = get_pit_stops_raw()
pits_alpine = all_pits[all_pits["car_number"] == "35"].sort_values("stop_number")
pits_bmw = all_pits[all_pits["car_number"] == "15"].sort_values("stop_number")
cars = get_dim_cars()

# ---------------------------------------------------------------------------
# Hero Header
# ---------------------------------------------------------------------------
st.markdown(f"""
<div class="alpine-hero">
    <h2>{t('cs_hero_title', lang)}</h2>
    <p>{t('cs_hero_text', lang)}</p>
</div>
""", unsafe_allow_html=True)

# Key metrics row
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric(t("ro_laps_led", lang), "102", t("cs_most_race", lang))
with c2:
    st.metric(t("cs_final_pos", lang), "P10", "+57.0s")
with c3:
    st.metric(t("ro_pit_stops", lang), "6", t("cs_one_more", lang), delta_color="inverse")
with c4:
    st.metric(t("cs_total_pit", lang), format_time(428.3), "+40.8s vs P1", delta_color="inverse")
with c5:
    best_lap = stints_alpine["best_lap_s"].min()
    st.metric(t("pa_best_lap", lang), format_time(best_lap), t("cs_2nd_fastest", lang))

st.markdown("---")


# ===========================================================================
# FASE 1: A ESTRATÉGIA
# ===========================================================================
st.markdown(f"### {n_texts['p1_title']}")

col1_p1, col2_p1 = st.columns([1, 1.2])

with col1_p1:
    st.markdown(f"""
    <div class="glass-card" style="margin-bottom: 20px; min-height: 240px; display: flex; flex-direction: column; justify-content: center;">
        <div style="display: flex; align-items: center; gap: 20px;">
            <div style="background: rgba(255, 107, 53, 0.1); border: 1px solid #FF6B35; padding: 18px; border-radius: 12px; display: flex; align-items: center; justify-content: center;">
                <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FF6B35" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="10"/>
                    <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                    <path d="M2 12h20"/>
                </svg>
            </div>
            <div>
                <p style="margin: 0; font-size: 1.15rem; color: #FFFFFF; line-height: 1.6; font-weight: 500;">
                    {n_texts['p1_desc']}
                </p>
                <p style="margin: 10px 0 0 0; font-size: 0.92rem; color: #8B8B9A; line-height: 1.5;">
                    {t('cs_phase1_text', lang)}
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2_p1:
    gap_pre_pit = gap_alpine[(gap_alpine["lap_number"] >= 100) & (gap_alpine["lap_number"] <= 143)]
    
    fig_p1 = go.Figure()
    fig_p1.add_trace(go.Scatter(
        x=gap_pre_pit["lap_number"],
        y=gap_pre_pit["gap_to_bmw15_s"],
        mode="lines",
        name="Gap to BMW #15",
        line=dict(color=ALPINE_HIGHLIGHT, width=3),
        fill="tozeroy",
        fillcolor="rgba(255, 107, 53, 0.08)",
        hovertemplate="<b>Lap %{x}</b><br>Gap: %{y:.1f}s<extra></extra>",
    ))
    
    # Zero line
    fig_p1.add_hline(y=0, line_dash="solid", line_color="#FFFFFF", line_width=1)
    
    fig_p1 = apply_theme(fig_p1)
    fig_p1.update_layout(
        height=260,
        margin=dict(l=40, r=20, t=20, b=40),
        xaxis=dict(title=t("ro_lap_number", lang)),
        yaxis=dict(title=t("cs_axis_gap_bmw", lang)),
        showlegend=False,
    )
    st.plotly_chart(fig_p1, use_container_width=True)

st.markdown("---")


# ===========================================================================
# FASE 2: A CAÇADA
# ===========================================================================
st.markdown(f"### {n_texts['p2_title']}")

gap_hunt_all = gap_alpine[(gap_alpine["lap_number"] >= 130) & (gap_alpine["lap_number"] <= 180)].copy()
overtake_gap = gap_alpine.loc[gap_alpine["lap_number"] == 152, "gap_to_bmw15_s"].values[0]

html_p2 = f"""
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.plot.ly/plotly-2.24.1.min.js"></script>
    <style>
        body {{
            margin: 0;
            font-family: 'Inter', -apple-system, sans-serif;
            background-color: transparent;
            color: white;
            overflow: hidden;
        }}
        .phase-container {{
            display: flex;
            gap: 20px;
            align-items: flex-start;
        }}
        .col1 {{ flex: 1; }}
        .col2 {{ flex: 1.2; }}
        
        .glass-card {{
            background: linear-gradient(135deg, rgba(30,34,53,0.5) 0%, rgba(20,24,40,0.65) 100%);
            backdrop-filter: blur(20px) saturate(1.4);
            -webkit-backdrop-filter: blur(20px) saturate(1.4);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px; padding: 28px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08), inset 0 -1px 0 rgba(0,0,0,0.2);
            transition: all 0.3s ease;
        }}
        .icon-box {{
            padding: 18px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
            background: rgba(0, 212, 170, 0.1); border: 1px solid #00D4AA;
            transition: all 0.3s ease;
        }}
        
        .slider-container {{ margin-bottom: 20px; }}
        .slider-label {{ font-size: 0.85rem; color: #8B8B9A; margin-bottom: 8px; display: block; font-weight: 600; }}
        .slider-val {{ color: #F1F5F9; font-weight: 600; }}
        
        input[type=range] {{
            -webkit-appearance: none;
            width: 100%;
            background: transparent;
            cursor: pointer;
        }}
        input[type=range]::-webkit-slider-runnable-track {{
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
        }}
        input[type=range]::-webkit-slider-thumb {{
            -webkit-appearance: none;
            height: 20px;
            width: 20px;
            border-radius: 50%;
            background: #007BFF;
            margin-top: -7px;
            box-shadow: 0 0 10px rgba(0, 123, 255, 0.5);
            border: 2px solid white;
        }}
        input[type=range]::-moz-range-track {{
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
        }}
        input[type=range]::-moz-range-thumb {{
            height: 20px;
            width: 20px;
            border-radius: 50%;
            background: #007BFF;
            border: 2px solid white;
            box-shadow: 0 0 10px rgba(0, 123, 255, 0.5);
        }}
        
        @media (max-width: 768px) {{
            .phase-container {{ flex-direction: column; }}
        }}
    </style>
</head>
<body>
    <div class="phase-container">
        <div class="col1">
            <div class="glass-card" style="min-height: 240px; display: flex; flex-direction: column; justify-content: center;">
                <div style="display: flex; align-items: center; gap: 20px;">
                    <div class="icon-box">
                        <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#00D4AA" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>
                            <polyline points="17 6 23 6 23 12"/>
                        </svg>
                    </div>
                    <div>
                        <p style="margin: 0; font-size: 1.15rem; color: #FFFFFF; line-height: 1.6; font-weight: 500;">
                            {n_texts['p2_desc']}
                        </p>
                        <p style="margin: 10px 0 0 0; font-size: 0.92rem; color: #8B8B9A; line-height: 1.5;">
                            {t('cs_phase2_text', lang)}
                        </p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="col2">
            <div class="slider-container">
                <label class="slider-label">{n_texts["slider_hunt"]} <span class="slider-val" id="val-display">V180</span></label>
                <input type="range" id="hunt-slider" min="130" max="180" step="1" value="180">
            </div>
            <div id="plotly-chart"></div>
        </div>
    </div>

    <script>
        const laps = {gap_hunt_all["lap_number"].tolist()};
        const gaps = {gap_hunt_all["gap_to_bmw15_s"].tolist()};
        const overtakeLap = 152;
        const overtakeGap = {overtake_gap};

        const slider = document.getElementById('hunt-slider');
        const valDisplay = document.getElementById('val-display');

        function updateChart() {{
            const targetLap = parseInt(slider.value);
            valDisplay.textContent = 'V' + targetLap;

            // Filter data based on selected lap
            const activeLaps = [];
            const activeGaps = [];
            for (let i = 0; i < laps.length; i++) {{
                if (laps[i] <= targetLap) {{
                    activeLaps.push(laps[i]);
                    activeGaps.push(gaps[i]);
                }}
            }}

            // Show overtake point if targetLap >= 152
            const traceMarkerX = targetLap >= 152 ? [overtakeLap] : [];
            const traceMarkerY = targetLap >= 152 ? [overtakeGap] : [];

            Plotly.update('plotly-chart', {{
                x: [activeLaps, traceMarkerX],
                y: [activeGaps, traceMarkerY]
            }});
        }}

        const trace1 = {{
            x: laps,
            y: gaps,
            mode: 'lines',
            name: 'Gap to BMW #15',
            line: {{color: '{ALPINE_HIGHLIGHT}', width: 3}},
            hovertemplate: '<b>Lap %{{x}}</b><br>Gap: %{{y:.3f}}s<extra></extra>'
        }};

        const trace2 = {{
            x: [overtakeLap],
            y: [overtakeGap],
            mode: 'markers',
            marker: {{color: '{COLORS["danger"]}', size: 12, symbol: 'x', line: {{color: 'white', width: 2}}}},
            name: '{n_texts["overtake_ann"]}',
            showlegend: false,
            hovertemplate: '<b>BMW Overtake</b><br>Lap 152<extra></extra>'
        }};

        const layout = {{
            height: 300,
            margin: {{l: 40, r: 20, t: 30, b: 40}},
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            xaxis: {{title: '{t("ro_lap_number", lang)}', range: [130, 180], gridcolor: 'rgba(255,255,255,0.05)', color: '#8B8B9A'}},
            yaxis: {{title: '{t("cs_axis_gap_bmw", lang)}', gridcolor: 'rgba(255,255,255,0.05)', color: '#8B8B9A', tickformat: '.3f'}},
            legend: {{orientation: 'h', yanchor: 'bottom', y: 1.02, xanchor: 'center', x: 0.5, font: {{color: '#8B8B9A'}}}},
            shapes: [{{type: 'line', x0: 130, x1: 180, y0: 0, y1: 0, line: {{color: 'white', width: 1}}}}]
        }};

        Plotly.newPlot('plotly-chart', [trace1, trace2], layout, {{displayModeBar: false, responsive: true}});

        slider.addEventListener('input', updateChart);
        updateChart(); // Initialize
    </script>
</body>
</html>
"""

st.components.v1.html(html_p2, height=440)

st.markdown("---")


# ===========================================================================
# FASE 3: A FALSA ESPERANÇA
# ===========================================================================
st.markdown(f"### {n_texts['p3_title']}")

col1_p3, col2_p3 = st.columns([1, 1.2])

with col1_p3:
    st.markdown(f"""
    <div class="glass-card" style="margin-bottom: 20px; min-height: 240px; display: flex; flex-direction: column; justify-content: center;">
        <div style="display: flex; align-items: center; gap: 20px;">
            <div style="background: rgba(255, 215, 0, 0.1); border: 1px solid #FFD700; padding: 18px; border-radius: 12px; display: flex; align-items: center; justify-content: center;">
                <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FFD700" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>
                </svg>
            </div>
            <div>
                <p style="margin: 0; font-size: 1.15rem; color: #FFFFFF; line-height: 1.6; font-weight: 500;">
                    {n_texts['p3_desc']}
                </p>
                <p style="margin: 10px 0 0 0; font-size: 0.92rem; color: #8B8B9A; line-height: 1.5;">
                    {t('cs_phase3_text', lang)}
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2_p3:
    st.markdown(f"**{t('cs_stint_comparison', lang)}**")
    tab_alpine, tab_bmw, tab_sidebyside = st.tabs(["Alpine #35", "BMW #15", "Side by Side"])
    
    def format_stint_table(stints_df):
        df = stints_df.copy()
        c_stint = t("cs_col_stint", lang)
        c_laps = t("cs_col_laps", lang)
        c_ct = t("cs_col_clean_total", lang)
        c_pace = t("cs_col_avg_pace", lang)
        c_best = t("cs_col_best_lap", lang)
        c_deg = t("cs_col_degradation", lang)
        c_fcy = t("cs_col_fcy", lang)
        c_drv = t("cs_col_driver", lang)
        df[c_stint] = df["stint_number"].apply(lambda x: f"{c_stint} {int(x)}")
        df[c_laps] = df.apply(lambda r: f"V{int(r['stint_start_lap'])}–V{int(r['stint_end_lap'])}", axis=1)
        df[c_ct] = df.apply(lambda r: f"{int(r['clean_laps'])}/{int(r['total_laps'])}", axis=1)
        df[c_pace] = df["avg_pace_s"].apply(format_time)
        df[c_best] = df["best_lap_s"].apply(format_time)
        df[c_deg] = df["degradation_s"].apply(lambda x: f"+{x:.3f}s" if x > 0 else f"{x:.3f}s")
        df[c_fcy] = df["fcy_laps"].apply(lambda x: int(x))
        return df[[c_stint, "driver", c_laps, c_ct, c_pace, c_best, c_deg, c_fcy]].rename(columns={"driver": c_drv})

    with tab_alpine:
        st.dataframe(format_stint_table(stints_alpine), use_container_width=True, hide_index=True)
        st.info(t("cs_obs_alpine", lang))
        
    with tab_bmw:
        st.dataframe(format_stint_table(stints_bmw), use_container_width=True, hide_index=True)
        st.info(t("cs_obs_bmw", lang))
        
    with tab_sidebyside:
        fig_pace = go.Figure()
        fig_pace.add_trace(go.Bar(
            x=[f"S{int(s)}" for s in stints_alpine["stint_number"]],
            y=stints_alpine["avg_pace_s"],
            name="Alpine #35",
            marker=dict(color=ALPINE_HIGHLIGHT, opacity=0.85),
            text=[format_time(t) for t in stints_alpine["avg_pace_s"]],
            textposition="outside",
            textfont=dict(size=9),
        ))
        fig_pace.add_trace(go.Bar(
            x=[f"S{int(s)}" for s in stints_bmw["stint_number"]],
            y=stints_bmw["avg_pace_s"],
            name="BMW #15",
            marker=dict(color=BMW_HIGHLIGHT, opacity=0.85),
            text=[format_time(t) for t in stints_bmw["avg_pace_s"]],
            textposition="outside",
            textfont=dict(size=9),
        ))
        
        fig_pace = apply_theme(fig_pace)
        fig_pace.update_layout(
            height=280,
            barmode="group",
            margin=dict(l=40, r=20, t=10, b=40),
            xaxis=dict(title=t("cs_col_stint", lang)),
            yaxis=dict(title=t("cs_axis_pace_s", lang), range=[84, 92]),
        )
        st.plotly_chart(fig_pace, use_container_width=True)

st.markdown("---")


# ===========================================================================
# FASE 4: O COLAPSO
# ===========================================================================
st.markdown(f"### {n_texts['p4_title']}")

gap_collapse = gap_alpine[(gap_alpine["lap_number"] >= 180) & (gap_alpine["lap_number"] <= 242)].copy()
pit_gap = gap_alpine.loc[gap_alpine["lap_number"] == 213, "gap_to_bmw15_s"].values[0]

win_title = "The 6th pit is avoided. A victory is secured." if lang == "en" else "A 6ª parada é evitada. A vitória está garantida."
win_desc = "By saving this time, Alpine crosses the line ahead of BMW. The aggressive early strategy pays off, securing P1." if lang == "en" else "Economizando esse tempo, o Alpine cruza a linha à frente da BMW. A estratégia agressiva inicial é recompensada com o P1."

html_whatif = f"""
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.plot.ly/plotly-2.24.1.min.js"></script>
    <style>
        body {{
            margin: 0;
            font-family: 'Inter', -apple-system, sans-serif;
            background-color: transparent;
            color: white;
            overflow: hidden;
        }}
        .phase-container {{
            display: flex;
            gap: 20px;
            align-items: flex-start;
        }}
        .col1 {{ flex: 1; }}
        .col2 {{ flex: 1.2; }}
        
        .glass-card {{
            background: linear-gradient(135deg, rgba(30,34,53,0.5) 0%, rgba(20,24,40,0.65) 100%);
            backdrop-filter: blur(20px) saturate(1.4);
            -webkit-backdrop-filter: blur(20px) saturate(1.4);
            border: 1px solid rgba(255,255,255,0.1);
            border-radius: 20px; padding: 28px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08), inset 0 -1px 0 rgba(0,0,0,0.2);
            transition: all 0.3s ease;
        }}
        .icon-box {{
            padding: 18px; border-radius: 12px; display: flex; align-items: center; justify-content: center;
            transition: all 0.3s ease;
        }}
        .icon-box.loss {{
            background: rgba(255, 51, 102, 0.1); border: 1px solid #FF3366;
        }}
        .icon-box.win {{
            background: rgba(0, 212, 170, 0.1); border: 1px solid #00D4AA;
        }}
        
        .slider-container {{ margin-bottom: 20px; }}
        .slider-label {{ font-size: 0.85rem; color: #8B8B9A; margin-bottom: 8px; display: block; font-weight: 600; }}
        .slider-val {{ color: #F1F5F9; font-weight: 600; }}
        
        input[type=range] {{
            -webkit-appearance: none;
            width: 100%;
            background: transparent;
            cursor: pointer;
        }}
        input[type=range]::-webkit-slider-runnable-track {{
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
        }}
        input[type=range]::-webkit-slider-thumb {{
            -webkit-appearance: none;
            height: 20px;
            width: 20px;
            border-radius: 50%;
            background: #007BFF;
            margin-top: -7px;
            box-shadow: 0 0 10px rgba(0, 123, 255, 0.5);
            border: 2px solid white;
        }}
        input[type=range]::-moz-range-track {{
            width: 100%;
            height: 6px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 3px;
        }}
        input[type=range]::-moz-range-thumb {{
            height: 20px;
            width: 20px;
            border-radius: 50%;
            background: #007BFF;
            border: 2px solid white;
            box-shadow: 0 0 10px rgba(0, 123, 255, 0.5);
        }}

        .result-text {{ margin: 5px 0 15px 0; font-size: 1.4rem; font-weight: 700; }}
        .win-text {{ color: #00D4AA; }}
        .loss-text {{ color: #FF3366; }}
        
        @media (max-width: 768px) {{
            .phase-container {{ flex-direction: column; }}
        }}
    </style>
</head>
<body>
    <div class="phase-container">
        <div class="col1">
            <div class="glass-card" id="glass-card" style="min-height: 240px; display: flex; flex-direction: column; justify-content: center;">
                <div style="display: flex; align-items: center; gap: 20px;">
                    <div id="card-icon-box" class="icon-box loss">
                        <svg id="card-icon" width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#FF3366" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="12" cy="12" r="10"/>
                            <line x1="12" y1="8" x2="12" y2="12"/>
                            <line x1="12" y1="16" x2="12.01" y2="16"/>
                        </svg>
                    </div>
                    <div>
                        <p id="card-title" style="margin: 0; font-size: 1.15rem; color: #FFFFFF; line-height: 1.6; font-weight: 500;">
                            {n_texts['p4_desc']}
                        </p>
                        <p id="card-desc" style="margin: 10px 0 0 0; font-size: 0.92rem; color: #8B8B9A; line-height: 1.5;">
                            {t('cs_phase4_text', lang)}
                        </p>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="col2">
            <strong style="font-size: 1rem; color: #F1F5F9;">{n_texts['whatif_title']}</strong><br>
            <small style="color: #8B8B9A; font-size: 0.85rem;">{n_texts['whatif_desc']}</small>
            
            <div class="slider-container" style="margin-top: 15px;">
                <label class="slider-label">{n_texts["whatif_slider"]}: <span class="slider-val" id="val-display">71.2s</span></label>
                <input type="range" id="whatif-slider" min="0" max="80" step="0.5" value="71.2">
            </div>
            <div id="verdict" class="result-text win-text">🏆 {n_texts['win_projected']} 14.2s {n_texts['ahead_winner']}</div>
            <div id="plotly-chart"></div>
        </div>
    </div>

    <script>
        const laps = {gap_collapse["lap_number"].tolist()};
        const actualGaps = {gap_collapse["gap_to_bmw15_s"].tolist()};
        const pitLap = 213;
        const pitGap = {pit_gap};

        const slider = document.getElementById('whatif-slider');
        const valDisplay = document.getElementById('val-display');
        const verdict = document.getElementById('verdict');
        
        const cardIconBox = document.getElementById('card-icon-box');
        const cardIcon = document.getElementById('card-icon');
        const cardTitle = document.getElementById('card-title');
        const cardDesc = document.getElementById('card-desc');
        const glassCard = document.getElementById('glass-card');
        
        const defaultTitle = `{n_texts['p4_desc']}`;
        const defaultDesc = `{t('cs_phase4_text', lang)}`;
        
        const winTitle = `{win_title}`;
        const winDesc = `{win_desc}`;

        function updateChart() {{
            const saved = parseFloat(slider.value);
            valDisplay.textContent = saved.toFixed(1) + 's';

            const projectedFinal = 57.0 - saved;
            if (projectedFinal < 0) {{
                verdict.className = 'result-text win-text';
                verdict.innerHTML = '🏆 {n_texts["win_projected"]} ' + (-projectedFinal).toFixed(1) + 's {n_texts["ahead_winner"]}';
                
                cardIconBox.className = 'icon-box win';
                cardIcon.setAttribute('stroke', '#00D4AA');
                cardIcon.innerHTML = '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>';
                cardTitle.textContent = winTitle;
                cardDesc.textContent = winDesc;
                glassCard.style.borderColor = 'rgba(0, 212, 170, 0.4)';
                
            }} else {{
                verdict.className = 'result-text loss-text';
                verdict.innerHTML = '❌ {n_texts["loss_projected"]} +' + projectedFinal.toFixed(1) + 's {n_texts["behind_winner"]}';
                
                cardIconBox.className = 'icon-box loss';
                cardIcon.setAttribute('stroke', '#FF3366');
                cardIcon.innerHTML = '<circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>';
                cardTitle.textContent = defaultTitle;
                cardDesc.textContent = defaultDesc;
                glassCard.style.borderColor = 'rgba(255, 255, 255, 0.1)';
            }}

            const projGaps = laps.map((lap, i) => lap >= 213 ? actualGaps[i] - saved : actualGaps[i]);

            Plotly.update('plotly-chart', {{
                y: [actualGaps, projGaps, [pitGap]]
            }});
        }}

            const trace1 = {{
                x: laps,
                y: actualGaps,
                mode: 'lines',
                name: 'Actual Gap (with 6th Pit)',
                line: {{color: '#FF3366', width: 2.5}},
                hovertemplate: '<b>Lap %{{x}}</b><br>Actual: %{{y:.1f}}s<extra></extra>'
            }};

            const projGapsInit = laps.map((lap, i) => lap >= 213 ? actualGaps[i] - 71.2 : actualGaps[i]);
            const trace2 = {{
                x: laps,
                y: projGapsInit,
                mode: 'lines',
                name: 'Projected Gap (What-If)',
                line: {{color: '#00D4AA', width: 2.5, dash: 'dash'}},
                hovertemplate: '<b>Lap %{{x}}</b><br>Projected: %{{y:.1f}}s<extra></extra>'
            }};

            const trace3 = {{
                x: [213],
                y: [pitGap],
                mode: 'markers',
                marker: {{color: '#FF3366', size: 12, symbol: 'triangle-down', line: {{color: 'white', width: 1.5}}}},
                name: 'Pit Stop #6',
                showlegend: false,
                hovertemplate: '<b>Fatal Pit #6</b><br>Lap 213<extra></extra>'
            }};

            const layout = {{
                height: 320,
                margin: {{l: 40, r: 20, t: 30, b: 40}},
                paper_bgcolor: 'transparent',
                plot_bgcolor: 'transparent',
                xaxis: {{title: '{t("ro_lap_number", lang)}', range: [180, 245], gridcolor: 'rgba(255,255,255,0.05)', color: '#8B8B9A'}},
                yaxis: {{title: '{t("cs_axis_gap_bmw", lang)}', gridcolor: 'rgba(255,255,255,0.05)', color: '#8B8B9A'}},
                legend: {{orientation: 'h', yanchor: 'bottom', y: 1.02, xanchor: 'center', x: 0.5, font: {{color: '#8B8B9A'}}}},
                shapes: [{{type: 'line', x0: 180, x1: 245, y0: 0, y1: 0, line: {{color: 'white', width: 1}}}}]
            }};

            Plotly.newPlot('plotly-chart', [trace1, trace2, trace3], layout, {{displayModeBar: false, responsive: true}});

            slider.addEventListener('input', updateChart);
            updateChart(); // Initialize correctly based on default slider value
        </script>
    </body>
    </html>
"""

st.components.v1.html(html_whatif, height=460)

st.markdown("---")


# ===========================================================================
# 5. ROOT CAUSE ANALYSIS & FORENSICS
# ===========================================================================
st.markdown(f"### {t('cs_root_cause', lang)}")
st.markdown(f"*{t('cs_root_cause_sub', lang)}*")

# Pace Pressure delta V140-V213
st.markdown(f"#### {t('cs_pressure_title', lang)}")
st.markdown(t("cs_pressure_desc", lang))

pressure_data = query(f"""
    SELECT
        l35.lap_number,
        l35.lap_time_s as alpine_pace,
        l15.lap_time_s as bmw_pace,
        (l15.lap_time_s - l35.lap_time_s) as delta,
        g35.gap_to_bmw15_s as gap,
        l35.driver_name as alpine_driver
    FROM stg_laps l35
    JOIN stg_laps l15
        ON l35.lap_number = l15.lap_number AND l15.car_number = '15'
    JOIN fct_gap_evolution g35
        ON g35.car_number = '35' AND g35.lap_number = l35.lap_number
    WHERE l35.car_number = '35'
      AND l35.lap_number BETWEEN 140 AND 213
      AND l35.is_clean_lap = true AND l15.is_clean_lap = true
    ORDER BY l35.lap_number
""")

fig_pressure = go.Figure()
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
fig_pressure.add_trace(go.Scatter(
    x=pressure_data["lap_number"],
    y=pressure_data["gap"],
    name="Gap to BMW",
    mode="lines",
    line=dict(color="#FFD700", width=2.5),
    yaxis="y2",
    hovertemplate="Lap %{x}<br>Gap: %{y:.3f}s<extra></extra>",
))

# Overtake/pressure Annotation
overtake_gap_pressure = gap_alpine.loc[gap_alpine["lap_number"] == 152, "gap_to_bmw15_s"].values[0]
fig_pressure.add_annotation(
    x=152, y=overtake_gap_pressure, yref="y2",
    text=f"<b>Gap = {overtake_gap_pressure:.3f}s</b><br>{t('cs_ann_pressure', lang)}",
    showarrow=True, arrowhead=2, arrowcolor=COLORS["danger"],
    font=dict(color=COLORS["danger"], size=11), ax=60, ay=-50,
)

fig_pressure = apply_theme(fig_pressure)
fig_pressure.update_layout(
    height=380,
    margin=dict(l=50, r=50, t=10, b=50),
    xaxis=dict(title=t("ro_lap_number", lang)),
    yaxis=dict(title=t("cs_axis_pace_delta", lang), zeroline=True, zerolinecolor="#555", tickformat=".3f"),
    yaxis2=dict(title=t("cs_axis_gap_bmw", lang), overlaying="y", side="right", gridcolor="rgba(255,215,0,0.1)", tickformat=".3f"),
    legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
    barmode="relative",
)
st.plotly_chart(fig_pressure, use_container_width=True)

# 5b. Over-Pushing Table
st.markdown(f"#### {t('cs_push_title', lang)}")
st.markdown(t("cs_push_desc", lang))

push_data = query(f"""
    WITH stint_comparison AS (
        SELECT
            s35.stint_number, s35.driver,
            s35.stint_start_lap, s35.stint_end_lap, s35.clean_laps,
            s35.avg_pace_s as alpine_avg,
            s35.best_lap_s as alpine_best,
            (SELECT avg(l15.lap_time_s)
             FROM stg_laps l15
             WHERE l15.car_number = '15' AND l15.is_clean_lap
               AND l15.lap_number BETWEEN s35.stint_start_lap AND s35.stint_end_lap
            ) as bmw_avg_same_laps
        FROM fct_stints s35
        WHERE s35.car_number = '35'
    )
    SELECT stint_number, driver, stint_start_lap, stint_end_lap,
           clean_laps,
           round(alpine_avg, 3) as alpine_avg,
           round(bmw_avg_same_laps, 3) as bmw_avg,
           round((bmw_avg_same_laps - alpine_avg), 3) as pace_delta,
           round(((bmw_avg_same_laps - alpine_avg) * clean_laps), 1) as cumulative_push
    FROM stint_comparison
    ORDER BY stint_number
""")

push_display = push_data.copy()
c_st = t("cs_col_stint", lang)
c_lp = t("cs_col_laps", lang)
c_aa = t("cs_col_alpine_avg", lang)
c_ba = t("cs_col_bmw_avg", lang)
c_dl = t("cs_col_delta_lap", lang)
c_tp = t("cs_col_total_push", lang)
c_as = t("cs_col_assessment", lang)
c_dr = t("cs_col_driver", lang)

push_display[c_st] = push_display["stint_number"].apply(lambda x: f"S{int(x)}")
push_display[c_lp] = push_display.apply(lambda r: f"V{int(r['stint_start_lap'])}–V{int(r['stint_end_lap'])}", axis=1)
push_display[c_aa] = push_display["alpine_avg"].apply(format_time)
push_display[c_ba] = push_display["bmw_avg"].apply(format_time)
push_display[c_dl] = push_display["pace_delta"].apply(lambda x: f"+{x:.3f}s" if x > 0 else f"{x:.3f}s")
push_display[c_tp] = push_display["cumulative_push"].apply(lambda x: f"+{x:.1f}s" if x > 0 else f"{x:.1f}s")
push_display[c_as] = push_display["pace_delta"].apply(
    lambda x: t("cs_assess_pushing", lang) if x > 0.3 else
              (t("cs_assess_slightly", lang) if x > 0 else
               (t("cs_assess_catching", lang) if x > -0.3 else t("cs_assess_faster", lang))))

st.dataframe(
    push_display[[c_st, "driver", c_lp, c_aa, c_ba, c_dl, c_tp, c_as]].rename(columns={"driver": c_dr}),
    use_container_width=True, hide_index=True,
)

total_pushed = push_data[push_data["pace_delta"] > 0]["cumulative_push"].sum()
st.warning(
    f"**Total 'unnecessary' time gained by pushing harder than BMW: "
    f"+{total_pushed:.1f}s across {len(push_data[push_data['pace_delta'] > 0])} stints.** "
    f"{t('cs_push_warn', lang)}"
)

st.markdown("---")

# 5c. The Cause Chain
st.markdown(f"### {t('cs_cause_chain', lang)}")
st.markdown(f"""
<div class="phase-card">
<p style="font-size: 1rem; line-height: 1.8; margin: 0;">
<strong style="color: #FFD700;">{t('cs_chain_1t', lang)}</strong><br>
{t('cs_chain_1', lang)}<br><br>
<strong style="color: #0085CA;">{t('cs_chain_2t', lang)}</strong><br>
{t('cs_chain_2', lang)}<br><br>
<strong style="color: #E63946;">{t('cs_chain_3t', lang)}</strong><br>
{t('cs_chain_3', lang)}<br><br>
<strong style="color: #FF6F00;">{t('cs_chain_4t', lang)}</strong><br>
{t('cs_chain_4', lang)}<br><br>
<strong style="color: #E63946;">{t('cs_chain_5t', lang)}</strong><br>
{t('cs_chain_5', lang)}
</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# 5d. The Verdict Box
st.markdown(f"""
<div class="verdict-box">
    <h2>{t('cs_verdict_title', lang)}</h2>
    <p style="margin: 15px 0 0 0; line-height: 1.8;">
        <strong>{t('cs_v_result', lang)}</strong> P10, +57.0s {t('cs_v_behind', lang)}<br>
        <strong>{t('cs_v_cost', lang)}</strong> ~71.2s (46s stop + slow outlap)<br>
        <strong>{t('cs_v_proj', lang)}</strong>
        <span style="color: #00D4AA; font-weight: 700;">14.2s {t('cs_v_ahead', lang)}</span><br><br>
        <span style="font-size: 1.15rem; color: #B0B0B0;">
            {t('cs_v_concl1', lang)}<br>
            {t('cs_v_concl2', lang)} <strong style="color:#FF6B35;">{t('cs_v_concl3', lang)}</strong>.
        </span>
    </p>
</div>
""", unsafe_allow_html=True)

render_footer(lang)
