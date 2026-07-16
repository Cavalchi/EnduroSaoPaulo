"""
🏁 EnduroMetrics — FIA WEC 6H São Paulo 2026
Race Analysis & Strategy Dashboard — Landing Page
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st

st.set_page_config(
    page_title="6H São Paulo Analysis — FIA WEC 2026",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from utils.components import setup_page, render_footer
from utils.i18n import t
from utils.icons import icon_search, icon_trophy, icon_cloud_rain

# ── Setup ──
lang = setup_page("home")

# ── Hero ──
st.markdown(f"""
<div class="hero-container">
    <span class="hero-badge">{t('hero_badge', lang)}</span>
    <h1 class="hero-title">6 Hours São Paulo<span class="hero-accent"> Analysis</span></h1>
    <p class="hero-subtitle">{t('hero_subtitle', lang)}</p>
</div>
""", unsafe_allow_html=True)

# ── Stats ──
cols = st.columns(5)
stats = [
    ("35", t("stat_cars", lang)),
    ("242", t("stat_laps", lang)),
    ("8,015", t("stat_data", lang)),
    ("184", t("stat_pits", lang)),
    ("6h", t("stat_duration", lang)),
]
for col, (num, label) in zip(cols, stats):
    with col:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-number">{num}</div>
            <div class="stat-label">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

svg_search = icon_search(22, '#00BCD4')
st.markdown(f"""
<div class="case-study-box">
    <h3>{svg_search} {t('case_study_title', lang)}</h3>
    <p style="color: #94A3B8; font-size: 0.95rem; line-height: 1.7; margin: 0;">
        {t('case_study_text', lang)}
        <br><br>
        <em style="color: #64748B;">{t('case_study_cta', lang)}</em>
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("")

# ── Race Winner + Conditions ──
svg_trophy = icon_trophy(20, '#FFD700')
svg_cloud = icon_cloud_rain(20, '#64B5F6')

col_a, col_b = st.columns(2, gap="medium")

with col_a:
    st.markdown(f"""
    <div class="glass-card">
        <h3>{svg_trophy} {t('winner_title', lang)}</h3>
        <table>
            <tr><td>{t('winner_car', lang)}</td><td>#15 BMW M Hybrid V8</td></tr>
            <tr><td>{t('winner_team', lang)}</td><td>BMW M Team WRT</td></tr>
            <tr><td>{t('winner_drivers', lang)}</td><td>Magnussen / Marciello / Vanthoor</td></tr>
            <tr><td>{t('winner_laps', lang)}</td><td>242</td></tr>
            <tr><td>{t('winner_pits', lang)}</td><td>5 (6:27.5)</td></tr>
            <tr><td>{t('winner_led', lang)}</td><td>90</td></tr>
        </table>
    </div>
    """, unsafe_allow_html=True)

with col_b:
    st.markdown(f"""
    <div class="glass-card">
        <h3>{svg_cloud} {t('conditions_title', lang)}</h3>
        <table>
            <tr><td>{t('cond_circuit', lang)}</td><td>Interlagos (4.309 km)</td></tr>
            <tr><td>{t('cond_track', lang)}</td><td>{t('cond_wet', lang)}</td></tr>
            <tr><td>{t('cond_temp', lang)}</td><td>14–24°C</td></tr>
            <tr><td>{t('cond_humidity', lang)}</td><td>60–92%</td></tr>
            <tr><td>{t('cond_distance', lang)}</td><td>1,042.44 km</td></tr>
            <tr><td>{t('cond_safety', lang)}</td><td>{t('cond_fcy', lang)}</td></tr>
        </table>
    </div>
    """, unsafe_allow_html=True)

# ── Footer ──
render_footer(lang)
