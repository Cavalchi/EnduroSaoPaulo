"""
EnduroMetrics — Chart styling & color palette.
Single source of truth for all Plotly visuals in the dashboard.
"""

import plotly.graph_objects as go
import plotly.io as pio

# =====================================================================
# Color Palette — Motorsport-inspired (Design System integrated)
# =====================================================================
from utils.theme import COLORS, TEAM_COLORS, CAR_NUMBER_COLORS

# Primary team colors (key cars)
TEAM_COLORS = CAR_NUMBER_COLORS

# Fallback for unknown cars
DEFAULT_COLOR = "#8E8E93"

# Special highlight colors
ALPINE_HIGHLIGHT = CAR_NUMBER_COLORS["35"]
BMW_HIGHLIGHT = CAR_NUMBER_COLORS["15"]
PIT_MARKER_COLOR = COLORS["danger"]
FCY_COLOR = COLORS["warning"]
GRID_COLOR = COLORS["border"]
ANNOTATION_COLOR = COLORS["text_primary"]

# Class colors
CLASS_COLORS = {
    "HYPERCAR": COLORS["danger"],
    "LMGT3": COLORS["accent_secondary"],
}

# Background colors (matching Streamlit dark theme)
BG_COLOR = COLORS["bg"]
PAPER_COLOR = COLORS["bg"]
PLOT_BG = COLORS["surface"]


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
    if seconds is None or seconds < 0:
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
