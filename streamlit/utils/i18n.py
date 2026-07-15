"""
EnduroMetrics — Internationalization (i18n) module.
Auto-detects browser language and provides translations for all UI strings.
"""

# Supported languages with their translations
TRANSLATIONS = {
    "en": {
        "lang_name": "English",
        "flag": "🇬🇧",
        # Header
        "header_title": "EnduroMetrics",
        "header_subtitle": "Race Intelligence Dashboard",
        "header_event": "FIA WEC 6H São Paulo 2026",
        # Navigation
        "nav_home": "Home",
        "nav_overview": "Race Overview",
        "nav_strategy": "Pit Strategy",
        "nav_alpine": "Alpine Case Study",
        "nav_pace": "Pace Analysis",
        # Landing page
        "hero_badge": "FIA World Endurance Championship",
        "hero_subtitle": "6 Hours of São Paulo 2026 — Race Intelligence Dashboard",
        "stat_cars": "Cars Classified",
        "stat_laps": "Laps Completed",
        "stat_data": "Data Points",
        "stat_pits": "Pit Stops",
        "stat_duration": "Race Duration",
        "case_study_title": "Featured Case Study: Alpine #35",
        "case_study_text": (
            "The Alpine A424 #35 <strong style='color: #00BCD4;'>led 102 of 242 laps</strong> — "
            "more than any other car — yet finished "
            "<strong style='color: #E63946;'>P10, +57 seconds behind the winner</strong>. "
            "Under pressure from BMW, they pushed too hard on a wet track, burned through "
            "their fuel budget, and were forced into a fatal 6th pit stop."
        ),
        "case_study_cta": "Navigate to <strong style='color: #00BCD4;'>Alpine Case Study</strong> for the full data-driven autopsy.",
        "winner_title": "Race Winner",
        "conditions_title": "Race Conditions",
        "winner_car": "Car",
        "winner_team": "Team",
        "winner_drivers": "Drivers",
        "winner_laps": "Laps",
        "winner_pits": "Pit Stops",
        "winner_led": "Laps Led",
        "cond_circuit": "Circuit",
        "cond_track": "Track Status",
        "cond_temp": "Air Temp",
        "cond_humidity": "Humidity",
        "cond_distance": "Total Distance",
        "cond_safety": "Safety Cars",
        "cond_wet": "WET",
        "cond_fcy": "FCY deployed",
        "footer_nav": "Use the sidebar to navigate between analysis pages",
        "footer_built": "Built with",
        "footer_data": "Data source",
        # Tech stack
        "tech_stack": "Tech Stack",
    },
    "pt": {
        "lang_name": "Português",
        "flag": "🇧🇷",
        "header_title": "EnduroMetrics",
        "header_subtitle": "Painel de Inteligência de Corrida",
        "header_event": "FIA WEC 6H São Paulo 2026",
        "nav_home": "Início",
        "nav_overview": "Visão da Corrida",
        "nav_strategy": "Estratégia de Pit",
        "nav_alpine": "Case Study Alpine",
        "nav_pace": "Análise de Ritmo",
        "hero_badge": "Campeonato Mundial de Endurance da FIA",
        "hero_subtitle": "6 Horas de São Paulo 2026 — Painel de Inteligência de Corrida",
        "stat_cars": "Carros Classificados",
        "stat_laps": "Voltas Completadas",
        "stat_data": "Pontos de Dados",
        "stat_pits": "Paradas no Pit",
        "stat_duration": "Duração da Corrida",
        "case_study_title": "Case Study em Destaque: Alpine #35",
        "case_study_text": (
            "A Alpine A424 #35 <strong style='color: #00BCD4;'>liderou 102 das 242 voltas</strong> — "
            "mais que qualquer outro carro — mas terminou "
            "<strong style='color: #E63946;'>P10, +57 segundos atrás do vencedor</strong>. "
            "Sob pressão da BMW, aceleraram demais em pista molhada, queimaram o orçamento "
            "de combustível e foram forçados a uma 6ª parada fatal."
        ),
        "case_study_cta": "Navegue até <strong style='color: #00BCD4;'>Case Study Alpine</strong> para a análise completa.",
        "winner_title": "Vencedor da Corrida",
        "conditions_title": "Condições da Corrida",
        "winner_car": "Carro",
        "winner_team": "Equipe",
        "winner_drivers": "Pilotos",
        "winner_laps": "Voltas",
        "winner_pits": "Paradas",
        "winner_led": "Voltas na Liderança",
        "cond_circuit": "Circuito",
        "cond_track": "Pista",
        "cond_temp": "Temperatura",
        "cond_humidity": "Umidade",
        "cond_distance": "Distância Total",
        "cond_safety": "Safety Cars",
        "cond_wet": "MOLHADA",
        "cond_fcy": "FCY acionado",
        "footer_nav": "Use a barra lateral para navegar entre as páginas",
        "footer_built": "Feito com",
        "footer_data": "Fonte dos dados",
        "tech_stack": "Stack Técnica",
    },
    "it": {
        "lang_name": "Italiano",
        "flag": "🇮🇹",
        "header_title": "EnduroMetrics",
        "header_subtitle": "Dashboard di Intelligence di Gara",
        "header_event": "FIA WEC 6H San Paolo 2026",
        "nav_home": "Home",
        "nav_overview": "Panoramica Gara",
        "nav_strategy": "Strategia Pit",
        "nav_alpine": "Caso Studio Alpine",
        "nav_pace": "Analisi Ritmo",
        "hero_badge": "Campionato Mondiale Endurance FIA",
        "hero_subtitle": "6 Ore di San Paolo 2026 — Dashboard di Intelligence di Gara",
        "stat_cars": "Auto Classificate",
        "stat_laps": "Giri Completati",
        "stat_data": "Punti Dati",
        "stat_pits": "Soste ai Box",
        "stat_duration": "Durata Gara",
        "case_study_title": "Caso Studio in Evidenza: Alpine #35",
        "case_study_text": (
            "L'Alpine A424 #35 <strong style='color: #00BCD4;'>ha guidato 102 dei 242 giri</strong> — "
            "più di qualsiasi altra auto — eppure ha concluso "
            "<strong style='color: #E63946;'>P10, +57 secondi dal vincitore</strong>. "
            "Sotto pressione dalla BMW, hanno spinto troppo su pista bagnata, bruciando "
            "il budget carburante e costretti a una fatale 6ª sosta."
        ),
        "case_study_cta": "Vai a <strong style='color: #00BCD4;'>Caso Studio Alpine</strong> per l'analisi completa.",
        "winner_title": "Vincitore della Gara",
        "conditions_title": "Condizioni di Gara",
        "winner_car": "Auto",
        "winner_team": "Squadra",
        "winner_drivers": "Piloti",
        "winner_laps": "Giri",
        "winner_pits": "Soste",
        "winner_led": "Giri in Testa",
        "cond_circuit": "Circuito",
        "cond_track": "Stato Pista",
        "cond_temp": "Temperatura",
        "cond_humidity": "Umidità",
        "cond_distance": "Distanza Totale",
        "cond_safety": "Safety Cars",
        "cond_wet": "BAGNATO",
        "cond_fcy": "FCY attivata",
        "footer_nav": "Usa la barra laterale per navigare tra le pagine",
        "footer_built": "Costruito con",
        "footer_data": "Fonte dati",
        "tech_stack": "Stack Tecnologico",
    },
    "de": {
        "lang_name": "Deutsch",
        "flag": "🇩🇪",
        "header_title": "EnduroMetrics",
        "header_subtitle": "Renn-Intelligence-Dashboard",
        "header_event": "FIA WEC 6H São Paulo 2026",
        "nav_home": "Startseite",
        "nav_overview": "Rennübersicht",
        "nav_strategy": "Pit-Strategie",
        "nav_alpine": "Alpine Fallstudie",
        "nav_pace": "Pace-Analyse",
        "hero_badge": "FIA Langstrecken-Weltmeisterschaft",
        "hero_subtitle": "6 Stunden von São Paulo 2026 — Renn-Intelligence-Dashboard",
        "stat_cars": "Klassifizierte Autos",
        "stat_laps": "Gefahrene Runden",
        "stat_data": "Datenpunkte",
        "stat_pits": "Boxenstopps",
        "stat_duration": "Renndauer",
        "case_study_title": "Fallstudie: Alpine #35",
        "case_study_text": (
            "Der Alpine A424 #35 <strong style='color: #00BCD4;'>führte 102 von 242 Runden</strong> — "
            "mehr als jedes andere Auto — beendete aber das Rennen "
            "<strong style='color: #E63946;'>P10, +57 Sekunden hinter dem Sieger</strong>. "
            "Unter Druck von BMW drückten sie auf nasser Strecke zu stark, verbrauchten "
            "zu viel Treibstoff und mussten einen fatalen 6. Boxenstopp einlegen."
        ),
        "case_study_cta": "Gehe zu <strong style='color: #00BCD4;'>Alpine Fallstudie</strong> für die vollständige Analyse.",
        "winner_title": "Rennsieger",
        "conditions_title": "Rennbedingungen",
        "winner_car": "Auto",
        "winner_team": "Team",
        "winner_drivers": "Fahrer",
        "winner_laps": "Runden",
        "winner_pits": "Boxenstopps",
        "winner_led": "Führungsrunden",
        "cond_circuit": "Strecke",
        "cond_track": "Streckenzustand",
        "cond_temp": "Lufttemperatur",
        "cond_humidity": "Luftfeuchtigkeit",
        "cond_distance": "Gesamtdistanz",
        "cond_safety": "Safety Cars",
        "cond_wet": "NASS",
        "cond_fcy": "FCY eingesetzt",
        "footer_nav": "Nutze die Seitenleiste zur Navigation",
        "footer_built": "Gebaut mit",
        "footer_data": "Datenquelle",
        "tech_stack": "Technologie-Stack",
    },
    "es": {
        "lang_name": "Español",
        "flag": "🇪🇸",
        "header_title": "EnduroMetrics",
        "header_subtitle": "Panel de Inteligencia de Carrera",
        "header_event": "FIA WEC 6H São Paulo 2026",
        "nav_home": "Inicio",
        "nav_overview": "Visión de Carrera",
        "nav_strategy": "Estrategia de Pit",
        "nav_alpine": "Caso de Estudio Alpine",
        "nav_pace": "Análisis de Ritmo",
        "hero_badge": "Campeonato Mundial de Resistencia FIA",
        "hero_subtitle": "6 Horas de São Paulo 2026 — Panel de Inteligencia de Carrera",
        "stat_cars": "Coches Clasificados",
        "stat_laps": "Vueltas Completadas",
        "stat_data": "Puntos de Datos",
        "stat_pits": "Paradas en Boxes",
        "stat_duration": "Duración de Carrera",
        "case_study_title": "Caso de Estudio: Alpine #35",
        "case_study_text": (
            "El Alpine A424 #35 <strong style='color: #00BCD4;'>lideró 102 de 242 vueltas</strong> — "
            "más que cualquier otro coche — pero terminó "
            "<strong style='color: #E63946;'>P10, +57 segundos detrás del ganador</strong>. "
            "Bajo presión de BMW, aceleraron demasiado en pista mojada, quemaron "
            "su presupuesto de combustible y fueron forzados a una 6ª parada fatal."
        ),
        "case_study_cta": "Ve a <strong style='color: #00BCD4;'>Caso Alpine</strong> para el análisis completo.",
        "winner_title": "Ganador de la Carrera",
        "conditions_title": "Condiciones de Carrera",
        "winner_car": "Coche",
        "winner_team": "Equipo",
        "winner_drivers": "Pilotos",
        "winner_laps": "Vueltas",
        "winner_pits": "Paradas",
        "winner_led": "Vueltas Lideradas",
        "cond_circuit": "Circuito",
        "cond_track": "Estado de Pista",
        "cond_temp": "Temperatura",
        "cond_humidity": "Humedad",
        "cond_distance": "Distancia Total",
        "cond_safety": "Safety Cars",
        "cond_wet": "MOJADA",
        "cond_fcy": "FCY desplegado",
        "footer_nav": "Usa la barra lateral para navegar entre las páginas",
        "footer_built": "Construido con",
        "footer_data": "Fuente de datos",
        "tech_stack": "Stack Técnico",
    },
    "fr": {
        "lang_name": "Français",
        "flag": "🇫🇷",
        "header_title": "EnduroMetrics",
        "header_subtitle": "Tableau de Bord d'Intelligence de Course",
        "header_event": "FIA WEC 6H São Paulo 2026",
        "nav_home": "Accueil",
        "nav_overview": "Aperçu de la Course",
        "nav_strategy": "Stratégie de Pit",
        "nav_alpine": "Étude de Cas Alpine",
        "nav_pace": "Analyse de Rythme",
        "hero_badge": "Championnat du Monde d'Endurance FIA",
        "hero_subtitle": "6 Heures de São Paulo 2026 — Tableau de Bord d'Intelligence de Course",
        "stat_cars": "Voitures Classées",
        "stat_laps": "Tours Complétés",
        "stat_data": "Points de Données",
        "stat_pits": "Arrêts aux Stands",
        "stat_duration": "Durée de Course",
        "case_study_title": "Étude de Cas: Alpine #35",
        "case_study_text": (
            "L'Alpine A424 #35 <strong style='color: #00BCD4;'>a mené 102 des 242 tours</strong> — "
            "plus que toute autre voiture — mais a terminé "
            "<strong style='color: #E63946;'>P10, +57 secondes derrière le vainqueur</strong>. "
            "Sous pression de BMW, ils ont trop poussé sur piste mouillée, épuisant "
            "leur budget carburant et contraints à un fatal 6ème arrêt."
        ),
        "case_study_cta": "Allez à <strong style='color: #00BCD4;'>Étude Alpine</strong> pour l'analyse complète.",
        "winner_title": "Vainqueur de la Course",
        "conditions_title": "Conditions de Course",
        "winner_car": "Voiture",
        "winner_team": "Équipe",
        "winner_drivers": "Pilotes",
        "winner_laps": "Tours",
        "winner_pits": "Arrêts",
        "winner_led": "Tours en Tête",
        "cond_circuit": "Circuit",
        "cond_track": "État de Piste",
        "cond_temp": "Température",
        "cond_humidity": "Humidité",
        "cond_distance": "Distance Totale",
        "cond_safety": "Safety Cars",
        "cond_wet": "MOUILLÉ",
        "cond_fcy": "FCY déployé",
        "footer_nav": "Utilisez la barre latérale pour naviguer",
        "footer_built": "Construit avec",
        "footer_data": "Source des données",
        "tech_stack": "Stack Technique",
    },
    "ja": {
        "lang_name": "日本語",
        "flag": "🇯🇵",
        "header_title": "EnduroMetrics",
        "header_subtitle": "レースインテリジェンスダッシュボード",
        "header_event": "FIA WEC サンパウロ6時間 2026",
        "nav_home": "ホーム",
        "nav_overview": "レース概要",
        "nav_strategy": "ピット戦略",
        "nav_alpine": "アルピーヌケーススタディ",
        "nav_pace": "ペース分析",
        "hero_badge": "FIA世界耐久選手権",
        "hero_subtitle": "サンパウロ6時間 2026 — レースインテリジェンスダッシュボード",
        "stat_cars": "分類車両",
        "stat_laps": "完走周回",
        "stat_data": "データポイント",
        "stat_pits": "ピットストップ",
        "stat_duration": "レース時間",
        "case_study_title": "注目ケーススタディ: アルピーヌ #35",
        "case_study_text": (
            "アルピーヌ A424 #35は<strong style='color: #00BCD4;'>242周中102周をリード</strong>—"
            "どの車よりも多く—しかし"
            "<strong style='color: #E63946;'>P10、優勝者から+57秒遅れ</strong>で終了。"
            "BMWからのプレッシャーの中、ウェットトラックで攻めすぎ、燃料予算を使い切り、"
            "致命的な6回目のピットストップを強いられた。"
        ),
        "case_study_cta": "<strong style='color: #00BCD4;'>アルピーヌケーススタディ</strong>で完全分析を見る。",
        "winner_title": "レース優勝者",
        "conditions_title": "レースコンディション",
        "winner_car": "車両",
        "winner_team": "チーム",
        "winner_drivers": "ドライバー",
        "winner_laps": "周回",
        "winner_pits": "ピット回数",
        "winner_led": "リード周回",
        "cond_circuit": "サーキット",
        "cond_track": "路面状況",
        "cond_temp": "気温",
        "cond_humidity": "湿度",
        "cond_distance": "総走行距離",
        "cond_safety": "セーフティカー",
        "cond_wet": "ウェット",
        "cond_fcy": "FCY発動",
        "footer_nav": "サイドバーでページ間を移動",
        "footer_built": "構築技術",
        "footer_data": "データソース",
        "tech_stack": "技術スタック",
    },
}

# Default fallback
DEFAULT_LANG = "en"


def get_lang(lang_code: str | None = None) -> str:
    """Normalize a language code to one we support."""
    if not lang_code:
        return DEFAULT_LANG
    code = lang_code.lower().strip()[:2]
    return code if code in TRANSLATIONS else DEFAULT_LANG


def t(key: str, lang: str = DEFAULT_LANG) -> str:
    """Get a translated string. Falls back to English if key missing."""
    lang = get_lang(lang)
    val = TRANSLATIONS.get(lang, {}).get(key)
    if val is None:
        val = TRANSLATIONS[DEFAULT_LANG].get(key, key)
    return val


def get_available_languages() -> list[tuple[str, str, str]]:
    """Return list of (code, flag, name) for all supported languages."""
    return [
        (code, data["flag"], data["lang_name"])
        for code, data in TRANSLATIONS.items()
    ]
