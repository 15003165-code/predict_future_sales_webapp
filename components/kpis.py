"""Tarjetas de indicadores (KPIs) del Dashboard."""

import streamlit as st


def porcentaje(parte: float, total: float) -> str:
    """Calcula qué porcentaje del total representa una parte.

    Args:
        parte: Valor con filtros.
        total: Valor sin filtros.

    Returns:
        Texto como "35.2% del total".
    """
    if total == 0:
        return "0% del total"
    return f"{parte / total * 100:.1f}% del total"


def variacion(valor: float, total: float) -> str:
    """Calcula la variación porcentual de un valor contra el total.

    Args:
        valor: Valor con filtros.
        total: Valor sin filtros.

    Returns:
        Texto como "-12.5% vs. total".
    """
    if total == 0:
        return "0% vs. total"
    return f"{(valor / total - 1) * 100:+.1f}% vs. total"


def dibujar_kpis(filtrado: dict, total: dict, hay_filtros: bool) -> None:
    """Dibuja los cuatro indicadores principales.

    Con filtros activos, cada indicador muestra su comparación
    porcentual contra el total sin filtros.

    Args:
        filtrado: KPIs de los datos filtrados.
        total: KPIs de todos los datos.
        hay_filtros: True si hay algún filtro activo.
    """
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Unidades vendidas",
        f"{filtrado['unidades']:,.0f}",
        porcentaje(filtrado["unidades"], total["unidades"])
        if hay_filtros else None,
        delta_color="off",
        border=True,
    )
    col2.metric(
        "Ingresos (rublos)",
        f"{filtrado['ingresos'] / 1e6:,.1f} M",
        porcentaje(filtrado["ingresos"], total["ingresos"])
        if hay_filtros else None,
        delta_color="off",
        border=True,
    )
    col3.metric(
        "Promedio mensual",
        f"{filtrado['promedio_mensual']:,.0f}",
        variacion(filtrado["promedio_mensual"], total["promedio_mensual"])
        if hay_filtros else None,
        delta_color="off",
        border=True,
        help="Unidades vendidas promedio por mes",
    )
    col4.metric(
        "Tienda líder",
        "Tienda " + filtrado["mejor_tienda"].split(" - ")[0]
        if filtrado["mejor_tienda"] != "-" else "-",
        porcentaje(filtrado["unidades_mejor_tienda"], total["unidades"])
        if hay_filtros else None,
        delta_color="off",
        border=True,
        help=filtrado["mejor_tienda"],
    )
    st.caption(f"Tienda con más ventas: {filtrado['mejor_tienda']}")
