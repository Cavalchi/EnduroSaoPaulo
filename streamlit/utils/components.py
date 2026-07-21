"""
EnduroMetrics — Reusable UI components.
Architecture: Header with nav + lang | Content | Footer.
No sidebar. Navigation lives in the header bar.
"""

import streamlit as st
from utils.i18n import t, get_available_languages, get_lang
from utils.icons import icon_flag


# ═════════════════════════════════════════════════════════════════════════════
# CSS
# ═════════════════════════════════════════════════════════════════════════════

def inject_global_css():
    """Inject the premium global CSS. Must be called by every page."""
    st.markdown("""
<style>
    /* ── EnduroMetrics Design System Base ── */
    .stApp { background-color: #0A0A0F; }

    /* ── Typography ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, .stMarkdown, .stMarkdownContainer, p, h1, h2, h3, h4, h5, h6, span, div, td, th, label {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* ── Hide ALL Streamlit chrome ── */
    #MainMenu, footer { visibility: hidden; }
    .stDeployButton, [data-testid="stToolbar"],
    .stAppDeployButton, button[title="Deploy"] { display: none !important; }
    header[data-testid="stHeader"] { background: transparent !important; height: 0 !important; min-height: 0 !important; }

    /* ── Hide sidebar completely (prevent flash on page transition) ── */
    [data-testid="stSidebar"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        min-width: 0 !important;
        max-width: 0 !important;
        overflow: hidden !important;
        position: fixed !important;
        left: -9999px !important;
        transition: none !important;
        transform: none !important;
    }
    [data-testid="stSidebarNav"],
    [data-testid="stSidebarContent"],
    button[data-testid="stSidebarCollapseButton"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarNavSeparator"],
    section[data-testid="stSidebar"],
    div[data-testid="stSidebarCollapsedControl"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        min-width: 0 !important;
        transition: none !important;
    }
    /* Prevent main content from shifting when sidebar tries to open */
    .stAppViewBlockContainer, [data-testid="stAppViewContainer"] {
        margin-left: 0 !important;
        transition: none !important;
    }

    /* ── Smooth scroll ── */
    html { scroll-behavior: smooth; }

    /* ── Style page_link as nav items ── */
    [data-testid="stPageLink"],
    [data-testid="stPageLink"]:hover,
    [data-testid="stPageLink"]:active,
    [data-testid="stPageLink"]:focus,
    [data-testid="stPageLink"]:focus-within {
        background: transparent !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
        border-radius: 10px !important;
        transition: none !important;
        height: 38px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        padding: 0 !important;
        margin: 0 !important;
    }
    [data-testid="stPageLink"] a,
    [data-testid="stPageLink"] a:hover,
    [data-testid="stPageLink"] a:active,
    [data-testid="stPageLink"] a:focus {
        background: transparent !important;
    }
    [data-testid="stPageLink"] a {
        color: #94A3B8 !important;
        font-weight: 600 !important;
        font-size: 0.82rem !important;
        text-decoration: none !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        height: 100% !important;
        padding: 0 16px !important;
        margin: 0 !important;
        white-space: nowrap !important;
    }
    [data-testid="stPageLink"]:hover a { color: #F1F5F9 !important; }

    /* Reset inner margins/paddings inside page links */
    [data-testid="stPageLink"] span,
    [data-testid="stPageLink"] div,
    [data-testid="stPageLink"] p {
        margin: 0 !important;
        padding: 0 !important;
        display: inline-block !important;
        line-height: 1 !important;
        white-space: nowrap !important;
    }

    /* ── Navigation Header Alignment & Spacing ── */
    /* Target the navigation block containing page links */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) {
        align-items: flex-start !important;
        margin-top: 18px !important; /* Push buttons down from the brand bar */
        margin-bottom: 24px !important;
        border-bottom: none !important; /* Remove the line completely */
        padding-bottom: 0 !important;
    }
    /* Force columns in the nav bar to align their contents by the top edge */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) div[data-testid="column"] {
        display: flex !important;
        align-items: flex-start !important;
        justify-content: center !important;
    }
    /* Reset margins/paddings on the vertical block inside nav bar columns */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) div[data-testid="column"] > div {
        margin: 0 !important;
        padding: 0 !important;
    }
    /* Reset margins/paddings on element wrappers in nav bar to prevent vertical shift */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) div[data-testid="stElementContainer"] {
        margin: 0 !important;
        padding: 0 !important;
    }
    /* Align selectbox widget and page links to the top and reset margins */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) [data-testid="stPageLink"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        padding-top: 0 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) [data-testid="stSelectbox"] {
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        padding-top: 0 !important;
    }
    /* Hide selectbox widget labels completely */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) [data-testid="stSelectbox"] label,
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) [data-testid="stSelectbox"] [data-testid="stWidgetLabel"] {
        display: none !important;
        margin: 0 !important;
        padding: 0 !important;
        height: 0 !important;
        min-height: 0 !important;
    }
    /* Match selectbox height to page links & shift up by exactly 4px to align top edges */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stPageLink"]) .e152jjix0 {
        height: 38px !important;
        min-height: 38px !important;
        margin-top: -4px !important; /* Shift up by exactly 4px to align top edges */
        margin-bottom: 0 !important;
        padding: 0 !important;
        display: flex !important;
        align-items: center !important;
    }

    /* ── Container ── */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
        max-width: 1200px;
        margin: 0 auto;
    }

    /* ── Navigation Header ── */
    .site-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 16px 0;
        margin-bottom: 12px;
        border-bottom: 1px solid rgba(255,255,255,0.06);
        flex-wrap: wrap;
        gap: 10px;
    }
    .site-header-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.2rem;
        font-weight: 900;
        color: #F1F5F9;
        text-decoration: none;
        white-space: nowrap;
    }
    .site-header-brand span {
        background: linear-gradient(135deg, #FF6B35, #FF8F6B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .site-nav {
        display: flex;
        align-items: center;
        gap: 4px;
    }
    .site-nav a {
        color: #94A3B8;
        text-decoration: none;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 8px 16px;
        border-radius: 10px;
        transition: all 0.2s ease;
        white-space: nowrap;
    }
    .site-nav a:hover {
        color: #F1F5F9;
        background: rgba(255,255,255,0.04);
    }
    .site-nav a.active {
        color: #F1F5F9;
        background: rgba(255,107,53,0.12);
        border: 1px solid rgba(255,107,53,0.2);
    }
    .site-header-right {
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .site-badge {
        background: rgba(255,107,53,0.12);
        color: #FF6B35;
        font-size: 0.6rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 6px;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        border: 1px solid rgba(255,107,53,0.2);
    }

    /* ── Metric cards — Premium ── */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #141419, #1E1E26);
        border: 1px solid #2A2A35;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        border-color: #FF6B35;
        box-shadow: 0 8px 30px rgba(255, 107, 53, 0.15);
    }
    div[data-testid="stMetric"] label {
        color: #8B8B9A !important; font-size: 0.72rem !important;
        text-transform: uppercase; letter-spacing: 0.08em; font-weight: 600 !important;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.2rem;
        color: #FF6B35;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.2rem !important;
        color: #FF6B35 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] { font-size: 0.82rem !important; }

    /* ── Dark Plotly charts background ── */
    .js-plotly-plot .plotly {
        background-color: #141419 !important;
    }


    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px; background: rgba(15,18,28,0.8);
        border-radius: 14px; padding: 4px; border: 1px solid rgba(255,255,255,0.04);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px; padding: 10px 24px; font-weight: 600; font-size: 0.85rem;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #FF6B35 0%, #FF8F6B 100%) !important;
        color: white !important; box-shadow: 0 4px 16px rgba(255,107,53,0.3);
    }

    /* ── DataFrames ── */
    [data-testid="stDataFrame"] {
        border-radius: 14px; overflow: hidden; border: 1px solid rgba(255,255,255,0.04);
    }

    /* ── Expanders ── */
    [data-testid="stExpander"] {
        border: 1px solid rgba(255,255,255,0.06); border-radius: 14px;
        background: rgba(30,34,53,0.3);
    }

    /* ── Dividers ── */
    hr {
        border: none; height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
        margin: 2rem 0;
    }

    /* ── Liquid Glass card ── */
    .glass-card {
        background: linear-gradient(135deg, rgba(30,34,53,0.5) 0%, rgba(20,24,40,0.65) 100%);
        backdrop-filter: blur(20px) saturate(1.4);
        -webkit-backdrop-filter: blur(20px) saturate(1.4);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 20px; padding: 28px;
        box-shadow: 0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.08),
                    inset 0 -1px 0 rgba(0,0,0,0.2);
        position: relative; overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .glass-card::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
    }
    .glass-card:hover {
        border-color: rgba(255,255,255,0.15);
        box-shadow: 0 12px 48px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.12),
                    0 0 20px rgba(0,188,212,0.05);
        transform: translateY(-2px);
    }
    .glass-card h3 { font-size: 1.1rem; font-weight: 700; color: #F1F5F9; margin-top: 0; }
    .glass-card table { width: 100%; border-collapse: collapse; }
    .glass-card td {
        padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.04);
        font-size: 0.9rem; color: #CBD5E1;
    }
    .glass-card td:first-child { color: #64748B; font-weight: 500; width: 40%; }
    .glass-card td:last-child { color: #F1F5F9; font-weight: 600; }
    .glass-card tr:last-child td { border-bottom: none; }

    /* ── Stat cards ── */
    .stat-card {
        background: linear-gradient(145deg, rgba(30,34,53,0.55) 0%, rgba(18,22,38,0.7) 100%);
        backdrop-filter: blur(24px) saturate(1.5);
        -webkit-backdrop-filter: blur(24px) saturate(1.5);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px; padding: 28px 20px; text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.06);
        position: relative; overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .stat-card::before {
        content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.12), transparent);
    }
    .stat-card::after {
        content: ''; position: absolute; top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle at 30% 30%, rgba(255,107,53,0.04) 0%, transparent 60%);
        pointer-events: none;
    }
    .stat-card:hover {
        transform: translateY(-4px); border-color: rgba(255,107,53,0.25);
        box-shadow: 0 16px 48px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.1),
                    0 0 30px rgba(255,107,53,0.06);
    }
    .stat-number {
        font-size: 2.6rem; font-weight: 900;
        background: linear-gradient(135deg, #FF6B35 0%, #FFA07A 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1;
    }
    .stat-label {
        font-size: 0.72rem; color: #64748B; text-transform: uppercase;
        letter-spacing: 0.1em; margin-top: 10px; font-weight: 600;
    }

    /* ── Case study card ── */
    .case-study-box {
        background: linear-gradient(135deg, rgba(0,188,212,0.04) 0%, rgba(0,188,212,0.08) 100%);
        border: 1px solid rgba(0,188,212,0.2); border-left: 3px solid #00BCD4;
        border-radius: 16px; padding: 28px 32px; margin: 24px 0;
    }
    .case-study-box h3 { color: #00BCD4; margin-top: 0; font-weight: 700; }

    /* ── Footer ── */
    .site-footer {
        margin-top: 64px; padding: 32px 0 24px 0;
        border-top: 1px solid rgba(255,255,255,0.06);
    }
    .site-footer-inner {
        display: flex; align-items: center; justify-content: space-between;
        flex-wrap: wrap; gap: 16px;
    }
    .footer-brand {
        font-size: 0.85rem; font-weight: 700; color: #FFFFFF;
        display: flex; align-items: center; gap: 8px;
    }
    .footer-brand span { color: #FFFFFF; }
    .footer-meta {
        font-size: 0.72rem; color: #FFFFFF; text-align: center;
    }
    .footer-meta a { color: #FFFFFF; text-decoration: none; }
    .footer-meta a:hover { color: #00BCD4; }
    .footer-stack { display: flex; gap: 6px; flex-wrap: wrap; }
    .footer-tag {
        background: #00BCD4; border: 1px solid #00BCD4;
        border-radius: 6px; padding: 3px 8px; font-size: 0.65rem; color: #FFFFFF; font-weight: 600;
    }

    /* ── Alpine page specific ── */
    .alpine-hero {
        background: linear-gradient(135deg, #001830 0%, #003366 40%, #00838F 100%);
        border-radius: 16px; padding: 32px; margin-bottom: 24px;
        border: 1px solid rgba(0,188,212,0.2);
    }
    .alpine-hero h2 { color: white; margin: 0; font-size: 2rem; }
    .alpine-hero p { color: rgba(255,255,255,0.7); font-size: 1.1rem; margin-top: 8px; }

    .phase-card {
        background: rgba(30,34,53,0.5); backdrop-filter: blur(8px);
        border-radius: 14px; padding: 22px;
        border: 1px solid rgba(255,255,255,0.06); margin-bottom: 12px;
    }
    .phase-card h4 { margin: 0 0 8px 0; }
    .phase-card p { color: #94A3B8; margin: 0; font-size: 0.9rem; line-height: 1.6; }

    .verdict-box {
        background: linear-gradient(135deg, #141419 0%, #1E1E26 100%);
        border: 2px solid #FF3366; border-radius: 16px;
        padding: 28px; text-align: center; margin: 24px 0;
        box-shadow: 0 0 40px rgba(255,51,102,0.1);
    }
    .verdict-box h2 { color: #FF3366; font-size: 1.8rem; margin: 0; }
    .verdict-box p { color: #94A3B8; font-size: 1rem; margin-top: 12px; line-height: 1.7; }

    /* ── Mobile responsive ── */
    @media (max-width: 768px) {
        .block-container { padding: 0.5rem 1rem !important; }
        .site-header { flex-direction: column; align-items: flex-start; }
        .site-nav { flex-wrap: wrap; }
        .site-nav a { font-size: 0.75rem; padding: 6px 12px; }
        .hero-title, .hero-accent { font-size: 2.2rem !important; }
        .hero-subtitle { font-size: 0.95rem !important; }
        .stat-card { padding: 16px 12px; }
        .stat-number { font-size: 1.8rem; }
        .stat-label { font-size: 0.65rem; }
        .glass-card { padding: 16px; }
        .case-study-box { padding: 16px 20px; }
        .site-footer-inner { flex-direction: column; text-align: center; }
        .phase-card { padding: 14px; }
    }

    /* ── Hero styles ── */
    .hero-container { padding: 20px 0 24px 0; }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, #FF6B35 0%, #D45B25 100%);
        color: white; font-size: 0.65rem; font-weight: 700;
        padding: 5px 14px; border-radius: 24px;
        text-transform: uppercase; letter-spacing: 0.14em; margin-bottom: 16px;
        box-shadow: 0 4px 12px rgba(255,107,53,0.25);
    }
    .hero-title {
        font-size: 3.8rem; font-weight: 900;
        background: linear-gradient(135deg, #F1F5F9 0%, #94A3B8 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin: 0; line-height: 1.05; letter-spacing: -0.03em;
    }
    .hero-accent {
        font-size: 3.8rem; font-weight: 900;
        background: linear-gradient(135deg, #FF6B35 0%, #FF8F6B 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin: 0; line-height: 1.05;
    }
    .hero-subtitle {
        font-size: 1.15rem; color: #64748B; font-weight: 400; margin-top: 12px;
    }

    /* ── Language pills (prevent typing) ── */
    [data-testid="stSelectbox"] input {
        pointer-events: none !important;
        caret-color: transparent !important;
    }
</style>
""", unsafe_allow_html=True)


_PAGE_LINKS = [
    ("overview",  "pages/1_\U0001f4ca_Race_Overview.py",     "nav_overview"),
    ("strategy",  "pages/2_\u26fd_Pit_Strategy.py",          "nav_strategy"),
    ("alpine",    "pages/3_\U0001f50d_Alpine_Case_Study.py", "nav_alpine"),
    ("live_tracker", "pages/4_\u23f1\ufe0f_Live_Tracker.py", "nav_live_tracker"),
]


def setup_page(active_page: str = "home") -> str:
    """One-call page setup: injects CSS, renders header with nav + lang selector."""
    inject_global_css()

    # ── Persist language in session state ──
    if "selected_lang" not in st.session_state:
        st.session_state.selected_lang = "en"

    # ── Brand bar (full width HTML — never truncated) ──
    st.markdown(f"""
    <div style="display: flex; align-items: center; justify-content: space-between;
                padding: 12px 0 12px 0;">
        <div style="display: flex; align-items: center; gap: 10px;
                    font-size: 1.2rem; font-weight: 900; color: #F1F5F9;">
            {icon_flag()} 6H São Paulo
            <span style="background: linear-gradient(135deg, #FF6B35, #FF8F6B);
                         -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Analysis</span>
        </div>
        <span class="site-badge">RACE DATA</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Resolve language first (so nav labels translate correctly) ──
    languages = get_available_languages()
    lang_display = [f"{flag} {name}" for _, flag, name in languages]
    lang_codes = [code for code, _, _ in languages]

    current_idx = 0
    if st.session_state.selected_lang in lang_codes:
        current_idx = lang_codes.index(st.session_state.selected_lang)

    # ── Navigation row: Home + 4 pages + Language selector (6 columns total) ──
    nav_cols = st.columns([0.6, 1, 1, 1, 1, 0.9])

    # Language selector (column 6 — rightmost, rendered first to get lang)
    with nav_cols[5]:
        selected_display = st.selectbox(
            "Language",
            lang_display,
            index=current_idx,
            key="lang_selector",
            label_visibility="collapsed",
        )
        selected_idx = lang_display.index(selected_display)
        lang = lang_codes[selected_idx]
        st.session_state.selected_lang = lang

    # Home button (column 1)
    with nav_cols[0]:
        st.page_link("app.py", label=t("nav_home", lang))

    # Page links (columns 2–5)
    for i, (page_id, page_file, i18n_key) in enumerate(_PAGE_LINKS):
        with nav_cols[i + 1]:
            st.page_link(page_file, label=t(i18n_key, lang))

    return lang


# ═════════════════════════════════════════════════════════════════════════════
# FOOTER — Professional with tech stack, year, and author
# ═════════════════════════════════════════════════════════════════════════════

def render_footer(lang: str = "en"):
    """Render a professional footer with tech stack, year, and credit."""
    st.markdown(f"""
    <div class="site-footer">
        <div class="site-footer-inner">
            <div class="footer-brand">
                {icon_flag(14, '#FFFFFF')} 6H São Paulo <span>Analysis</span>
            </div>
            <div class="footer-meta">
                {t('footer_data', lang)}: Al Kamel Systems (FIA WEC)
                &nbsp;·&nbsp; Built by <a href="#">João Pedro Cavalchi de Carvalho</a>
                &nbsp;·&nbsp; 2026
            </div>
            <div class="footer-stack">
                <span class="footer-tag">Streamlit</span>
                <span class="footer-tag">Plotly</span>
                <span class="footer-tag">dbt</span>
                <span class="footer-tag">PostgreSQL</span>
                <span class="footer-tag">Docker</span>
                <span class="footer-tag">Python</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
