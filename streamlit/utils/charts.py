"""
EnduroMetrics — Chart styling & color palette.
Single source of truth for all Plotly visuals in the dashboard.
"""

import plotly.graph_objects as go
import plotly.io as pio

# =====================================================================
# Color Palette — Motorsport-inspired
# =====================================================================

# Primary team colors (key cars)
TEAM_COLORS = {
    "15":  "#1565C0",   # BMW — Deep blue
    "35":  "#00BCD4",   # Alpine — Teal/Cyan (distinct from BMW)
    "36":  "#00AEEF",   # Alpine #36 — Lighter cyan
    "51":  "#DC0000",   # Ferrari — Scuderia red
    "83":  "#FF2D2D",   # Ferrari #83 — Lighter red
    "12":  "#FFD700",   # Cadillac — Gold
    "38":  "#FFC107",   # Cadillac #38 — Amber
    "007": "#006847",   # Aston Martin — British Racing Green
    "009": "#00A651",   # Aston Martin #009 — Lighter green
    "7":   "#EF3340",   # Toyota — Red-orange
    "8":   "#CC0000",   # Toyota #8 — Darker red
    "50":  "#8B0000",   # Ferrari #50 — Dark red
    "20":  "#42A5F5",   # BMW #20 — Lighter blue
    "17":  "#7B1FA2",   # Genesis — Purple
    "19":  "#9C27B0",   # Genesis #19 — Lighter purple
    "93":  "#FF6F00",   # Peugeot — Orange
    "94":  "#FF8F00",   # Peugeot #94 — Lighter orange
}

# Fallback for unknown cars
DEFAULT_COLOR = "#8E8E93"

# Special highlight colors
ALPINE_HIGHLIGHT = "#00BCD4"
BMW_HIGHLIGHT = "#1565C0"
PIT_MARKER_COLOR = "#E63946"
FCY_COLOR = "#FFD700"
GRID_COLOR = "#2A2D3A"
ANNOTATION_COLOR = "#FAFAFA"

# Class colors
CLASS_COLORS = {
    "HYPERCAR": "#E63946",
    "LMGT3": "#4ECDC4",
}

# Background colors (matching Streamlit dark theme)
BG_COLOR = "#0E1117"
PAPER_COLOR = "#0E1117"
PLOT_BG = "#151820"


def get_team_color(car_number: str) -> str:
    """Return the team color for a car, with fallback."""
    return TEAM_COLORS.get(car_number, DEFAULT_COLOR)


# =====================================================================
# Plotly Layout Template — Dark Motorsport Theme
# =====================================================================

LAYOUT_TEMPLATE = dict(
    paper_bgcolor=PAPER_COLOR,
    plot_bgcolor=PLOT_BG,
    font=dict(
        family="Inter, -apple-system, BlinkMacSystemFont, sans-serif",
        size=13,
        color="#E0E0E0",
    ),
    title=None,
    xaxis=dict(
        gridcolor=GRID_COLOR,
        gridwidth=1,
        zerolinecolor=GRID_COLOR,
        showline=True,
        linecolor=GRID_COLOR,
        linewidth=1,
    ),
    yaxis=dict(
        gridcolor=GRID_COLOR,
        gridwidth=1,
        zerolinecolor=GRID_COLOR,
        showline=True,
        linecolor=GRID_COLOR,
        linewidth=1,
    ),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        font=dict(size=12, color="#BDBDBD"),
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
    ),
    margin=dict(l=60, r=30, t=30, b=50),
    hoverlabel=dict(
        bgcolor="#1A1D29",
        font_size=13,
        font_family="Inter, sans-serif",
        bordercolor="#333",
    ),
    hovermode="x unified",
)


def apply_theme(fig: go.Figure) -> go.Figure:
    """Apply the EnduroMetrics dark theme to a Plotly figure."""
    fig.update_layout(**LAYOUT_TEMPLATE)
    fig.update_layout(title_text="")
    return fig


def format_time(seconds: float) -> str:
    """Format seconds to m:ss.mmm race timing format."""
    if seconds is None or seconds <= 0:
        return "—"
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes > 0:
        return f"{minutes}:{secs:06.3f}"
    return f"{secs:.3f}"


def format_gap(seconds: float) -> str:
    """Format gap in seconds with +/- sign."""
    if seconds is None:
        return "—"
    if seconds == 0:
        return "LEADER"
    sign = "+" if seconds > 0 else ""
    if abs(seconds) >= 60:
        minutes = int(abs(seconds) // 60)
        secs = abs(seconds) % 60
        return f"{sign}{minutes}:{secs:05.2f}"
    return f"{sign}{seconds:.3f}s"
