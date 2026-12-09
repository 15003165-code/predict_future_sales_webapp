"""Vista Dashboard: analítica de las ventas históricas."""

import streamlit as st

from components import graficas
from components.estilo import dibujar_encabezado
from components.filtros import dibujar_filtros
from components.kpis import dibujar_kpis
from core.config import COLUMNAS_ES
from services import data


def mostrar_dashboard() -> None:
    """Arma la pantalla del Dashboard (no necesita el API)."""
    dibujar_encabezado(
        "ANALÍTICA DE VENTAS",
        "Dashboard de ventas",
        "Enero de 2013 a octubre de 2015 · Las unidades incluyen "
        "devoluciones (valores negativos)",
    )

    ventas = data.cargar_ventas()
    tiendas = data.cargar_tiendas()
    categorias = sorted(ventas["grupo_es"].unique())
    periodos = sorted(ventas["date_block_num"].unique().tolist())

    elegidas, categorias_elegidas, rango = dibujar_filtros(
        tiendas, categorias, periodos
    )
    filtradas = data.filtrar_ventas(
        ventas, elegidas, categorias_elegidas, rango
    )
    hay_filtros = bool(
        elegidas or categorias_elegidas
        or rango != (periodos[0], periodos[-1])
    )

    if filtradas.empty:
        st.warning("No hay ventas con los filtros elegidos.")
        return

    dibujar_kpis(
        data.calcular_kpis(filtradas), data.calcular_kpis(ventas),
        hay_filtros,
    )

    graficas.dibujar(
        graficas.grafica_serie_mensual(data.ventas_por_mes(filtradas))
    )
    graficas.dibujar(
        graficas.grafica_tiendas(data.ventas_por_tienda(filtradas))
    )
    graficas.dibujar(graficas.grafica_categorias(
        data.ventas_por_categoria(filtradas),
        data.productos_mas_vendidos(filtradas),
    ))
    graficas.dibujar(
        graficas.grafica_heatmap(data.ventas_tienda_mes(filtradas))
    )
    graficas.dibujar(
        graficas.grafica_estacionalidad(data.estacionalidad(filtradas))
    )

    with st.expander(f"Ver datos filtrados ({len(filtradas):,} filas)"):
        tabla = filtradas.copy()
        tabla["periodo"] = tabla["date_block_num"].map(data.nombre_periodo)
        columnas = ["periodo", "tienda", "ciudad_es", "producto",
                    "grupo_es", "unidades", "ingresos"]
        st.dataframe(
            tabla[columnas].rename(columns=COLUMNAS_ES),
            hide_index=True, width="stretch",
        )
