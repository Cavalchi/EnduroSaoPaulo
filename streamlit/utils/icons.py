"""
SVG Icon library for 6H São Paulo Analysis.
All icons are inline SVGs (Lucide-style) — no emojis.
"""


def _svg(paths: str, size: int = 16, color: str = "currentColor", fill: str = "none") -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="{fill}" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )


# ── Navigation & Branding ──
def icon_flag(size=18, color="#E63946"):
    return _svg('<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/>'
                '<line x1="4" y1="22" x2="4" y2="15"/>', size, color)

def icon_chart_bar(size=16, color="currentColor"):
    return _svg('<rect x="3" y="3" width="18" height="18" rx="2"/>'
                '<path d="M7 17V12M12 17V8M17 17V5"/>', size, color)

def icon_fuel(size=16, color="currentColor"):
    return _svg('<path d="M3 22V6a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v16"/>'
                '<path d="M15 10h2a2 2 0 0 1 2 2v2a2 2 0 0 0 2 2h0a2 2 0 0 0 2-2V9l-3-3"/>'
                '<path d="M3 22h12"/>', size, color)

def icon_search(size=16, color="currentColor"):
    return _svg('<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>', size, color)

def icon_activity(size=16, color="currentColor"):
    return _svg('<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>', size, color)


# ── Section headers ──
def icon_trophy(size=20, color="#FFD700"):
    return _svg('<path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6M18 9h1.5a2.5 2.5 0 0 0 0-5H18"/>'
                '<path d="M4 22h16"/>'
                '<path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20 7 22'
                'M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20 17 22"/>'
                '<path d="M18 2H6v7a6 6 0 0 0 12 0V2Z"/>', size, color)

def icon_cloud_rain(size=20, color="#64B5F6"):
    return _svg('<path d="M4 14.899A7 7 0 1 1 15.71 8h1.79a4.5 4.5 0 0 1 2.5 8.242"/>'
                '<path d="M16 14v6M8 14v6M12 16v6"/>', size, color)

def icon_bar_chart(size=20, color="#E2E8F0"):
    return _svg('<line x1="12" y1="20" x2="12" y2="10"/>'
                '<line x1="18" y1="20" x2="18" y2="4"/>'
                '<line x1="6" y1="20" x2="6" y2="16"/>', size, color)

def icon_trending_up(size=20, color="#4CAF50"):
    return _svg('<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>'
                '<polyline points="17 6 23 6 23 12"/>', size, color)

def icon_trending_down(size=20, color="#E63946"):
    return _svg('<polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/>'
                '<polyline points="17 18 23 18 23 12"/>', size, color)

def icon_clock(size=20, color="#E2E8F0"):
    return _svg('<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>', size, color)

def icon_calendar(size=20, color="#E2E8F0"):
    return _svg('<rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>'
                '<line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/>'
                '<line x1="3" y1="10" x2="21" y2="10"/>', size, color)

def icon_wrench(size=20, color="#E2E8F0"):
    return _svg('<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94'
                'l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>', size, color)

def icon_refresh(size=20, color="#E2E8F0"):
    return _svg('<polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/>'
                '<path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/>', size, color)

def icon_clipboard(size=20, color="#E2E8F0"):
    return _svg('<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
                '<rect x="8" y="2" width="8" height="4" rx="1" ry="1"/>', size, color)

def icon_car(size=20, color="#E2E8F0"):
    return _svg('<path d="M14 16H9m10 0h3v-3.15a1 1 0 0 0-.84-.99L16 11l-2.7-3.6a1 1 0 0 0-.8-.4H5.24'
                'a2 2 0 0 0-1.8 1.1l-.8 1.63A6 6 0 0 0 2 12.42V16h2"/>'
                '<circle cx="6.5" cy="16.5" r="2.5"/><circle cx="16.5" cy="16.5" r="2.5"/>', size, color)

def icon_target(size=20, color="#E2E8F0"):
    return _svg('<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/>'
                '<circle cx="12" cy="12" r="2"/>', size, color)

def icon_zap(size=20, color="#FF9800"):
    return _svg('<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>', size, color)

def icon_alert_triangle(size=20, color="#FF9800"):
    return _svg('<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86'
                'a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/>'
                '<line x1="12" y1="17" x2="12.01" y2="17"/>', size, color)

def icon_x_circle(size=20, color="#E63946"):
    return _svg('<circle cx="12" cy="12" r="10"/>'
                '<line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>', size, color)

def icon_check_circle(size=16, color="#4CAF50"):
    return _svg('<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
                '<polyline points="22 4 12 14.01 9 11.01"/>', size, color)

def icon_link(size=20, color="#E2E8F0"):
    return _svg('<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>'
                '<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>', size, color)

def icon_microscope(size=20, color="#E2E8F0"):
    return _svg('<path d="M6 18h8"/><path d="M3 22h18"/><path d="M14 22a7 7 0 1 0 0-14h-1"/>'
                '<path d="M9 14h2"/><path d="M9 12a2 2 0 0 1-2-2V6h6v4a2 2 0 0 1-2 2Z"/>'
                '<path d="M12 6V3a1 1 0 0 0-1-1H9a1 1 0 0 0-1 1v3"/>', size, color)

def icon_flame(size=20, color="#FF6B6B"):
    return _svg('<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6'
                ' .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>', size, color)

def icon_skull(size=16, color="#E63946"):
    return _svg('<circle cx="9" cy="12" r="1"/><circle cx="15" cy="12" r="1"/>'
                '<path d="M8 20v2h8v-2"/><path d="M12.5 17-.5-1h-1l-.5 1"/>'
                '<path d="M16 20a2 2 0 0 0 1.56-3.25 8 8 0 1 0-11.12 0A2 2 0 0 0 8 20"/>', size, color)

# ── Sector colors ──
def icon_circle(size=12, color="#42A5F5"):
    return _svg('<circle cx="12" cy="12" r="10"/>', size, color, fill=color)

def icon_speedometer(size=20, color="#E2E8F0"):
    return _svg('<path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z"/>'
                '<path d="M12 6v6l4 2"/>', size, color)
