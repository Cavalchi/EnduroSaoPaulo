# EnduroMetrics Design System
COLORS = {
    "bg": "#0A0A0F",
    "surface": "#141419",
    "surface_hover": "#1E1E26",
    "border": "#2A2A35",
    "text_primary": "#FFFFFF",
    "text_secondary": "#8B8B9A",
    "accent": "#FF6B35",        # Laranja endurance
    "accent_secondary": "#00D4AA",
    "danger": "#FF3366",
    "warning": "#FFD700",
}

# Cores por equipe (17 carros)
TEAM_COLORS = {
    "Alpine #35": "#FF6B35",
    "BMW #15": "#0066B1",
    "Porsche #6": "#D4AF37",
    "Ferrari #51": "#DC0000",
    "Toyota #7": "#EF3340",
    "Cadillac #12": "#FFD700",
    "Cadillac #38": "#FFC107",
    "Aston Martin #007": "#006847",
    "Ferrari #83": "#FF2D2D",
    "Ferrari #50": "#8B0000",
    "BMW #20": "#42A5F5",
    "Aston Martin #009": "#00A651",
    "Alpine #36": "#00AEEF",
    "Genesis #19": "#9C27B0",
    "Peugeot #94": "#FF8F00",
    "Genesis #17": "#7B1FA2",
    "Peugeot #93": "#FF6F00",
    "Toyota #8": "#CC0000"
}

# Tipografia
FONT_DATA = "'JetBrains Mono', monospace"   # Todos os números: tempos, gaps, voltas
FONT_TEXT = "'Inter', sans-serif"            # Títulos e descrições

# Mapeamento para os gráficos de número do carro -> cor
CAR_NUMBER_COLORS = {
    "15":  TEAM_COLORS["BMW #15"],
    "35":  TEAM_COLORS["Alpine #35"],
    "36":  TEAM_COLORS["Alpine #36"],
    "51":  TEAM_COLORS["Ferrari #51"],
    "83":  TEAM_COLORS["Ferrari #83"],
    "12":  TEAM_COLORS["Cadillac #12"],
    "38":  TEAM_COLORS["Cadillac #38"],
    "007": TEAM_COLORS["Aston Martin #007"],
    "009": TEAM_COLORS["Aston Martin #009"],
    "7":   TEAM_COLORS["Toyota #7"],
    "8":   TEAM_COLORS["Toyota #8"],
    "50":  TEAM_COLORS["Ferrari #50"],
    "20":  TEAM_COLORS["BMW #20"],
    "17":  TEAM_COLORS["Genesis #17"],
    "19":  TEAM_COLORS["Genesis #19"],
    "93":  TEAM_COLORS["Peugeot #93"],
    "94":  TEAM_COLORS["Peugeot #94"],
    "6":   TEAM_COLORS["Porsche #6"],
}

def get_team_color(car_number: str) -> str:
    """Retorna a cor associada ao número do carro com fallback."""
    return CAR_NUMBER_COLORS.get(car_number, "#8E8E93")
