"""Filtros del Dashboard en una fila horizontal."""

import pandas as pd
import streamlit as st

from services.data import nombre_periodo


def dibujar_filtros(
    tiendas: pd.DataFrame, categorias: list[str], periodos: list[int]
) -> tuple[list[int], list[str], tuple[int, int]]:
    """Dibuja los filtros de tienda, categoría y rango de meses.

    Args:
        tiendas: Catálogo de tiendas.
        categorias: Nombres de las categorías en español.
        periodos: Lista de date_block_num disponibles.

    Returns:
        Tupla (IDs de tienda, categorías, (mes inicial, mes final)).
    """
    nombres = dict(zip(tiendas["shop_id"], tiendas["tienda"]))
    col_tienda, col_categoria, col_fecha = st.columns([2, 2, 3])

    with col_tienda:
        elegidas = st.multiselect(
            "Tienda",
            options=list(nombres),
            format_func=lambda shop_id: nombres[shop_id],
            placeholder="Todas las tiendas",
        )
    with col_categoria:
        categorias_elegidas = st.multiselect(
            "Categoría de producto",
            options=categorias,
            placeholder="Todas las categorías",
        )
    with col_fecha:
        rango = st.select_slider(
            "Rango de meses",
            options=periodos,
            value=(periodos[0], periodos[-1]),
            format_func=nombre_periodo,
        )

    return elegidas, categorias_elegidas, rango
