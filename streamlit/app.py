"""
🏁 EnduroMetrics — FIA WEC 6H São Paulo 2026
Race Analysis & Strategy Dashboard

Entry point for the Streamlit application.
"""

import streamlit as st

# ---------------------------------------------------------------------------
# Page config (must be first Streamlit command)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="EnduroMetrics — 6H São Paulo 2026",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS for premium dark theme
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* ── Global ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    html, body, [class*="st-"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* ── Hide Streamlit branding ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0E1117 0%, #151820 100%);
        border-right: 1px solid #2A2D3A;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 0.9rem;
        color: #B0B0B0;
    }

    /* ── Metric cards ── */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1A1D29 0%, #1E2235 100%);
        border: 1px solid #2A2D3A;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }

    [data-testid="stMetric"] label {
        color: #8E8E93 !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    [data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
        color: #FFFFFF !important;
    }

    [data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: 0.85rem !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background: #151820;
        border-radius: 12px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 8px 20px;
        font-weight: 500;
        font-size: 0.9rem;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #E63946 0%, #C62828 100%) !important;
        color: white !important;
    }

    /* ── DataFrames ── */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ── Dividers ── */
    hr {
        border-color: #2A2D3A;
        margin: 1.5rem 0;
    }

    /* ── Hero section ── */
    .hero-title {
        font-size: 3.2rem;
        font-weight: 900;
        background: linear-gradient(135deg, #E63946 0%, #FF6B6B 50%, #FFFFFF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0;
        line-height: 1.1;
    }

    .hero-subtitle {
        font-size: 1.3rem;
        color: #8E8E93;
        font-weight: 300;
        margin-top: 8px;
    }

    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, #E63946 0%, #C62828 100%);
        color: white;
        font-size: 0.75rem;
        font-weight: 700;
        padding: 4px 12px;
        border-radius: 20px;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 12px;
    }

    .stat-card {
        background: linear-gradient(135deg, #1A1D29 0%, #1E2235 100%);
        border: 1px solid #2A2D3A;
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.3);
    }

    .stat-number {
        font-size: 2.8rem;
        font-weight: 900;
        color: #E63946;
        line-height: 1;
    }

    .stat-label {
        font-size: 0.85rem;
        color: #8E8E93;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 8px;
    }

    .case-study-box {
        background: linear-gradient(135deg, #0A1628 0%, #0D1F3C 100%);
        border: 1px solid #0085CA;
        border-left: 4px solid #0085CA;
        border-radius: 12px;
        padding: 24px;
        margin: 20px 0;
    }

    .case-study-box h3 {
        color: #0085CA;
        margin-top: 0;
    }
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🏁 EnduroMetrics")
    st.markdown("**FIA WEC 6H São Paulo 2026**")
    st.markdown("---")
    st.markdown("""
    📊 **Race Overview** — Resultado & Classificação

    ⛽ **Pit Strategy** — Comparativo de paradas

    🔍 **Alpine Case Study** — Deep-dive #35

    📈 **Pace Analysis** — Ritmo & Setores
    """)
    st.markdown("---")
    st.caption("Built with Streamlit + Plotly + dbt + PostgreSQL")
    st.caption("Data source: Al Kamel Systems (FIA WEC)")


# ---------------------------------------------------------------------------
# Hero Section
# ---------------------------------------------------------------------------
st.markdown('<span class="hero-badge">FIA World Endurance Championship</span>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">EnduroMetrics</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">6 Hours of São Paulo 2026 — Race Intelligence Dashboard</p>', unsafe_allow_html=True)

st.markdown("")

# Key stats
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">35</div>
        <div class="stat-label">Cars Classified</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">242</div>
        <div class="stat-label">Laps Completed</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">8,015</div>
        <div class="stat-label">Data Points</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">184</div>
        <div class="stat-label">Pit Stops</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    st.markdown("""
    <div class="stat-card">
        <div class="stat-number">6h</div>
        <div class="stat-label">Race Duration</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")
st.markdown("---")

# ---------------------------------------------------------------------------
# Case Study teaser
# ---------------------------------------------------------------------------
st.markdown("""
<div class="case-study-box">
    <h3>🔍 Featured Case Study: Alpine #35</h3>
    <p style="color: #B0B0B0; font-size: 1rem; line-height: 1.6;">
        The Alpine A424 #35 <strong style="color: #0085CA;">led 102 of 242 laps</strong> — more than any other car —
        yet finished <strong style="color: #E63946;">P10, +57 seconds behind the winner</strong>.
        A single unplanned pit stop on lap 213, caused by a fuel miscalculation in wet conditions,
        turned a certain victory into a mid-pack result.
        <br><br>
        <em>Navigate to the <strong>🔍 Alpine Case Study</strong> page for the full lap-by-lap breakdown.</em>
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Race winner highlight
# ---------------------------------------------------------------------------
st.markdown("")
col_a, col_b = st.columns([1, 1])

with col_a:
    st.markdown("### 🏆 Race Winner")
    st.markdown("""
    | | |
    |---|---|
    | **Car** | #15 BMW M Hybrid V8 |
    | **Team** | BMW M Team WRT |
    | **Drivers** | Magnussen / Marciello / Vanthoor |
    | **Laps** | 242 |
    | **Pit Stops** | 5 |
    | **Total Pit Time** | 6:27.5 |
    | **Laps Led** | 90 |
    """)

with col_b:
    st.markdown("### 🌧️ Race Conditions")
    st.markdown("""
    | | |
    |---|---|
    | **Circuit** | Interlagos (4.309 km) |
    | **Track Status** | WET |
    | **Air Temp** | 14-24°C |
    | **Humidity** | 60-92% |
    | **Total Distance** | 1,042.44 km |
    | **Avg Speed** | 173.6 km/h |
    | **Safety Cars** | FCY deployed |
    """)

st.markdown("---")
st.markdown(
    '<p style="text-align: center; color: #555; font-size: 0.85rem;">'
    '👈 Use the sidebar navigation to explore the analysis pages'
    '</p>',
    unsafe_allow_html=True
)
