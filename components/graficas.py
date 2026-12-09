"""Gráficas del Dashboard con Plotly.

Los colores cambian según el tema activo (claro u oscuro).
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# Paleta del grupo: cian y violeta "neón" (mismos colores del estilo)
PALETAS = {
    "light": {
        "principal": "#0077FF",
        "secundario": "#7C3AED",
        "escala": ["#F5F8FF", "#7FB8FF", "#0077FF", "#4C1D95"],
        "rejilla": "rgba(0, 119, 255, 0.12)",
    },
    "dark": {
        "principal": "#00E5FF",
        "secundario": "#8B5CF6",
        "escala": ["#0A0F1E", "#123B6B", "#00B8D9", "#00E5FF"],
        "rejilla": "rgba(0, 229, 255, 0.12)",
    },
}


def paleta() -> dict:
    """Devuelve la paleta del tema activo.

    Returns:
        Diccionario con los colores principal, secundario y escala.
    """
    tema = st.context.theme.type or "dark"
    return PALETAS.get(tema, PALETAS["dark"])


def dibujar(figura: go.Figure) -> None:
    """Muestra una gráfica a todo el ancho, con fondo transparente.

    Args:
        figura: Gráfica de Plotly.
    """
    rejilla = paleta()["rejilla"]
    figura.update_layout(
        margin={"l": 10, "r": 10, "t": 50, "b": 10},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_family="Exo 2, sans-serif",
        title_font_family="Orbitron, sans-serif",
    )
    figura.update_xaxes(gridcolor=rejilla)
    figura.update_yaxes(gridcolor=rejilla)
    st.plotly_chart(figura, width="stretch", theme="streamlit")


def grafica_serie_mensual(tabla: pd.DataFrame) -> go.Figure:
    """Evolución mensual de las unidades vendidas.

    Args:
        tabla: Ventas por mes (columnas periodo y unidades).

    Returns:
        Gráfica de líneas.
    """
    figura = px.line(
        tabla, x="periodo", y="unidades", markers=True,
        title="1. Evolución mensual de las ventas",
        labels={"periodo": "Mes", "unidades": "Unidades vendidas"},
    )
    figura.update_traces(line_color=paleta()["principal"])
    return figura


def grafica_tiendas(tabla: pd.DataFrame) -> go.Figure:
    """Barras de unidades vendidas por tienda, ordenadas.

    Args:
        tabla: Ventas por tienda.

    Returns:
        Gráfica de barras horizontales.
    """
    figura = px.bar(
        tabla, x="unidades", y="tienda", orientation="h",
        hover_data={"ciudad_es": True},
        title="2. Ventas por tienda",
        labels={"unidades": "Unidades vendidas", "tienda": "Tienda",
                "ciudad_es": "Ciudad"},
    )
    figura.update_traces(marker_color=paleta()["principal"])
    figura.update_layout(
        yaxis={"categoryorder": "total ascending"},
        height=max(400, 22 * len(tabla)),
    )
    return figura


def grafica_categorias(
    categorias: pd.DataFrame, productos: pd.DataFrame
) -> go.Figure:
    """Barras de ventas por categoría y de los productos más vendidos.

    Args:
        categorias: Ventas por categoría.
        productos: Productos más vendidos.

    Returns:
        Gráfica con dos paneles de barras.
    """
    colores = paleta()
    figura = make_subplots(
        rows=2, cols=1, vertical_spacing=0.12,
        subplot_titles=["Ventas por categoría",
                        "10 productos más vendidos"],
    )
    figura.add_trace(go.Bar(
        x=categorias["unidades"], y=categorias["grupo_es"],
        orientation="h", marker_color=colores["principal"],
        name="Categoría",
    ), row=1, col=1)
    # Nombres de producto recortados para que quepan
    nombres = productos["producto"].str.slice(0, 45)
    figura.add_trace(go.Bar(
        x=productos["unidades"], y=nombres, orientation="h",
        marker_color=colores["secundario"], name="Producto",
        customdata=productos[["producto", "grupo_es"]],
        hovertemplate="%{customdata[0]}<br>%{customdata[1]}"
        "<br>Unidades: %{x:,.0f}<extra></extra>",
    ), row=2, col=1)
    figura.update_yaxes(autorange="reversed")
    figura.update_xaxes(title_text="Unidades vendidas")
    figura.update_layout(
        title="3. Ventas por categoría y productos más vendidos",
        showlegend=False, height=900,
    )
    return figura


def grafica_heatmap(tabla: pd.DataFrame) -> go.Figure:
    """Heatmap de unidades vendidas por tienda y mes.

    Args:
        tabla: Tiendas en filas y meses en columnas.

    Returns:
        Heatmap.
    """
    figura = px.imshow(
        tabla, aspect="auto",
        color_continuous_scale=paleta()["escala"],
        title="4. Ventas por tienda y mes",
        labels={"x": "Mes", "y": "Tienda", "color": "Unidades"},
    )
    figura.update_layout(height=max(450, 18 * len(tabla)))
    return figura


def grafica_estacionalidad(tabla: pd.DataFrame) -> go.Figure:
    """Promedio de unidades e ingresos por mes del año.

    Se usan dos paneles (no doble eje Y), como pide la consigna.

    Args:
        tabla: Promedios por mes del año.

    Returns:
        Gráfica con dos paneles de barras.
    """
    colores = paleta()
    figura = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
        subplot_titles=["Unidades promedio", "Ingresos promedio (rublos)"],
    )
    figura.add_trace(go.Bar(
        x=tabla["nombre_mes"], y=tabla["unidades"],
        marker_color=colores["principal"], name="Unidades",
    ), row=1, col=1)
    figura.add_trace(go.Bar(
        x=tabla["nombre_mes"], y=tabla["ingresos"],
        marker_color=colores["secundario"], name="Ingresos",
    ), row=2, col=1)
    figura.update_layout(
        title="5. Estacionalidad: promedio por mes del año",
        showlegend=False, height=600,
    )
    return figura
