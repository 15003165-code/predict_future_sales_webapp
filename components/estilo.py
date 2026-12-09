"""Estilo visual futurista de la web app (CSS) y encabezados.

Los colores cambian según el tema activo (claro u oscuro).
"""

import streamlit as st

# Tipografías de Google Fonts: Orbitron (títulos) y Exo 2 (texto)
FUENTES = (
    "https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700"
    "&family=Exo+2:wght@300;400;600&display=swap"
)

# Colores de acento: cian y violeta "neón"
COLORES = {
    "dark": {
        "cian": "#00E5FF",
        "violeta": "#8B5CF6",
        "fondo_tarjeta": "rgba(17, 26, 46, 0.65)",
        "borde": "rgba(0, 229, 255, 0.35)",
        "brillo": "rgba(0, 229, 255, 0.25)",
        "texto_suave": "#8FA3C7",
        "fondo": "radial-gradient(circle at 15% 0%, #13224A 0%, "
                 "#0A0F1E 45%, #070B16 100%)",
    },
    "light": {
        "cian": "#0077FF",
        "violeta": "#7C3AED",
        "fondo_tarjeta": "rgba(255, 255, 255, 0.75)",
        "borde": "rgba(0, 119, 255, 0.30)",
        "brillo": "rgba(0, 119, 255, 0.15)",
        "texto_suave": "#4A5B7A",
        "fondo": "radial-gradient(circle at 15% 0%, #E3ECFF 0%, "
                 "#F5F8FF 50%, #FFFFFF 100%)",
    },
}


def colores_tema() -> dict:
    """Devuelve los colores del tema activo.

    Returns:
        Diccionario con los colores de acento, bordes y fondo.
    """
    tema = st.context.theme.type or "dark"
    return COLORES.get(tema, COLORES["dark"])


def aplicar_estilo() -> None:
    """Agrega el CSS futurista a la página."""
    c = colores_tema()
    st.markdown(f"""
<style>
@import url('{FUENTES}');

/* Fondo con degradado */
.stApp {{ background: {c['fondo']}; }}

/* Tipografía */
html, body, [class*="css"], .stMarkdown, label, p {{
    font-family: 'Exo 2', sans-serif;
}}
h1, h2, h3, h4 {{
    font-family: 'Orbitron', sans-serif !important;
    letter-spacing: 0.04em;
}}

/* Tarjetas de KPI con borde luminoso y efecto vidrio */
[data-testid="stMetric"] {{
    background: {c['fondo_tarjeta']};
    border: 1px solid {c['borde']} !important;
    border-radius: 16px;
    padding: 14px 18px;
    box-shadow: 0 0 18px {c['brillo']};
    backdrop-filter: blur(8px);
}}
[data-testid="stMetricValue"] {{
    font-family: 'Orbitron', sans-serif;
    color: {c['cian']};
}}
[data-testid="stMetricLabel"] p {{
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-size: 0.78rem;
    color: {c['texto_suave']};
}}

/* Secciones plegables y contenedores con borde */
[data-testid="stExpander"] details,
[data-testid="stVerticalBlockBorderWrapper"] {{
    border: 1px solid {c['borde']} !important;
    border-radius: 14px !important;
    background: {c['fondo_tarjeta']};
}}

/* Barra lateral */
[data-testid="stSidebar"] {{
    border-right: 1px solid {c['borde']};
}}

/* Botón principal con degradado */
.stButton button[kind="primary"] {{
    background: linear-gradient(90deg, {c['cian']}, {c['violeta']});
    border: none;
    color: white;
    font-family: 'Orbitron', sans-serif;
    letter-spacing: 0.05em;
    box-shadow: 0 0 14px {c['brillo']};
}}
.stButton button[kind="primary"]:hover {{
    box-shadow: 0 0 24px {c['borde']};
}}

/* Pestañas */
.stTabs [aria-selected="true"] {{
    color: {c['cian']} !important;
}}

/* Gráficas dentro de una tarjeta */
[data-testid="stPlotlyChart"] {{
    background: {c['fondo_tarjeta']};
    border: 1px solid {c['borde']};
    border-radius: 16px;
    padding: 8px;
}}

/* Encabezado de cada vista */
.encabezado {{
    padding: 18px 24px;
    border-radius: 18px;
    border: 1px solid {c['borde']};
    background: {c['fondo_tarjeta']};
    box-shadow: 0 0 30px {c['brillo']};
    margin-bottom: 18px;
}}
.encabezado .titulo {{
    font-family: 'Orbitron', sans-serif;
    font-size: 2.1rem;
    font-weight: 700;
    background: linear-gradient(90deg, {c['cian']}, {c['violeta']});
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}
.encabezado .subtitulo {{
    color: {c['texto_suave']};
    font-size: 0.95rem;
    letter-spacing: 0.03em;
}}
.encabezado .etiqueta {{
    display: inline-block;
    font-family: 'Orbitron', sans-serif;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    color: {c['cian']};
    border: 1px solid {c['borde']};
    border-radius: 999px;
    padding: 2px 10px;
    margin-bottom: 6px;
}}
</style>
""", unsafe_allow_html=True)


def dibujar_encabezado(etiqueta: str, titulo: str, subtitulo: str) -> None:
    """Dibuja el encabezado de una vista con título en degradado.

    Args:
        etiqueta: Texto corto de arriba, por ejemplo "ANALÍTICA".
        titulo: Título principal.
        subtitulo: Frase descriptiva.
    """
    st.markdown(f"""
<div class="encabezado">
  <div class="etiqueta">{etiqueta}</div>
  <div class="titulo">{titulo}</div>
  <div class="subtitulo">{subtitulo}</div>
</div>
""", unsafe_allow_html=True)
