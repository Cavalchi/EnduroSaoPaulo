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

svg_search = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#00BCD4" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>'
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
svg_trophy = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#FFD700" stroke-width="2"><path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/><path d="M4 22h16"/><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20 7 22M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20 17 22"/><path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/></svg>'
svg_cloud = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#64B5F6" stroke-width="2"><path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/><path d="M16 14v6M8 14v6M12 16v6"/></svg>'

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
