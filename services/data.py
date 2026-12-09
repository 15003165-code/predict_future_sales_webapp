"""Carga de datos (con caché), filtros, agregaciones y variables.

Este módulo no dibuja nada: solo obtiene y prepara datos.
"""

import pandas as pd
import streamlit as st

from core.config import CARPETA_DATOS, MES_TEST, MESES_ES, PRIMER_ANIO


# ------------------------------------------------------------- fechas
def nombre_periodo(periodo: int) -> str:
    """Convierte un date_block_num en texto, por ejemplo "Nov 2015".

    Args:
        periodo: Número de mes (0 = enero de 2013).

    Returns:
        Mes abreviado y año.
    """
    anio = PRIMER_ANIO + periodo // 12
    return f"{MESES_ES[periodo % 12][:3]} {anio}"


# ------------------------------------------------------------- carga
@st.cache_data
def cargar_tiendas() -> pd.DataFrame:
    """Lee el catálogo de tiendas.

    Returns:
        Tiendas con nombre, ciudad y bandera de tienda en línea.
    """
    tiendas = pd.read_csv(CARPETA_DATOS / "tiendas.csv")
    tiendas["tienda"] = (
        tiendas["shop_id"].astype(str) + " - " + tiendas["nombre"]
    )
    return tiendas


@st.cache_data
def cargar_categorias() -> pd.DataFrame:
    """Lee el catálogo de categorías.

    Returns:
        Categorías con su grupo en ruso y en español.
    """
    return pd.read_csv(CARPETA_DATOS / "categorias.csv")


@st.cache_data
def cargar_productos() -> pd.DataFrame:
    """Lee el catálogo de productos con su categoría.

    Returns:
        Productos con nombre, grupo y mes de la primera venta.
    """
    productos = pd.read_parquet(CARPETA_DATOS / "productos.parquet")
    categorias = cargar_categorias()[
        ["item_category_id", "grupo", "grupo_es"]
    ]
    productos = productos.merge(categorias, on="item_category_id")
    productos["producto"] = (
        productos["item_id"].astype(str) + " - " + productos["nombre"]
    )
    return productos


@st.cache_data
def cargar_ventas() -> pd.DataFrame:
    """Lee las ventas mensuales y les agrega nombres en español.

    Returns:
        Ventas por mes, tienda y producto, con tienda, ciudad,
        producto, categoría, año y mes del año.
    """
    ventas = pd.read_parquet(CARPETA_DATOS / "ventas_mensuales.parquet")
    tiendas = cargar_tiendas()[["shop_id", "tienda", "ciudad_es"]]
    productos = cargar_productos()[["item_id", "producto", "grupo_es"]]
    ventas = ventas.merge(tiendas, on="shop_id").merge(
        productos, on="item_id"
    )
    ventas["anio"] = PRIMER_ANIO + ventas["date_block_num"] // 12
    ventas["mes"] = ventas["date_block_num"] % 12 + 1
    return ventas


@st.cache_data
def cargar_promedio_tienda() -> pd.DataFrame:
    """Lee la venta promedio de cada tienda por mes.

    Returns:
        Tabla con date_block_num, shop_id y venta_tienda.
    """
    return pd.read_parquet(CARPETA_DATOS / "promedio_tienda.parquet")


@st.cache_data
def cargar_promedio_producto() -> pd.DataFrame:
    """Lee la venta promedio de cada producto por mes.

    Returns:
        Tabla con date_block_num, item_id y venta_producto.
    """
    return pd.read_parquet(CARPETA_DATOS / "promedio_producto.parquet")


# ------------------------------------------------------------- filtros
def filtrar_ventas(
    ventas: pd.DataFrame,
    tiendas: list[int],
    categorias: list[str],
    rango: tuple[int, int],
) -> pd.DataFrame:
    """Aplica los filtros del Dashboard.

    Args:
        ventas: Ventas mensuales completas.
        tiendas: IDs de tienda elegidos (vacío = todas).
        categorias: Categorías elegidas (vacío = todas).
        rango: Primer y último date_block_num.

    Returns:
        Ventas que cumplen los filtros.
    """
    filtro = ventas["date_block_num"].between(rango[0], rango[1])
    if tiendas:
        filtro = filtro & ventas["shop_id"].isin(tiendas)
    if categorias:
        filtro = filtro & ventas["grupo_es"].isin(categorias)
    return ventas[filtro]


# ------------------------------------------------------------- agregaciones
def calcular_kpis(ventas: pd.DataFrame) -> dict:
    """Calcula los indicadores principales.

    Args:
        ventas: Ventas (filtradas o completas).

    Returns:
        Diccionario con unidades, ingresos, promedio mensual de
        unidades y la tienda con más unidades vendidas.
    """
    if ventas.empty:
        return {"unidades": 0, "ingresos": 0, "promedio_mensual": 0,
                "mejor_tienda": "-", "unidades_mejor_tienda": 0}
    por_tienda = ventas.groupby("tienda")["unidades"].sum()
    meses = ventas["date_block_num"].nunique()
    return {
        "unidades": float(ventas["unidades"].sum()),
        "ingresos": float(ventas["ingresos"].sum()),
        "promedio_mensual": float(ventas["unidades"].sum() / meses),
        "mejor_tienda": por_tienda.idxmax(),
        "unidades_mejor_tienda": float(por_tienda.max()),
    }


def ventas_por_mes(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma unidades e ingresos por mes (serie de tiempo).

    Args:
        ventas: Ventas filtradas.

    Returns:
        Tabla con una fila por mes.
    """
    tabla = ventas.groupby("date_block_num", as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    tabla["periodo"] = tabla["date_block_num"].map(nombre_periodo)
    return tabla


def ventas_por_tienda(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma las unidades por tienda, de mayor a menor.

    Args:
        ventas: Ventas filtradas.

    Returns:
        Tabla con tienda, ciudad y unidades.
    """
    tabla = ventas.groupby(["tienda", "ciudad_es"], as_index=False)[
        "unidades"
    ].sum()
    return tabla.sort_values("unidades", ascending=False)


def ventas_por_categoria(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma las unidades por categoría, de mayor a menor.

    Args:
        ventas: Ventas filtradas.

    Returns:
        Tabla con categoría y unidades.
    """
    tabla = ventas.groupby("grupo_es", as_index=False)["unidades"].sum()
    return tabla.sort_values("unidades", ascending=False)


def productos_mas_vendidos(
    ventas: pd.DataFrame, cantidad: int = 10
) -> pd.DataFrame:
    """Obtiene los productos con más unidades vendidas.

    Args:
        ventas: Ventas filtradas.
        cantidad: Número de productos a mostrar.

    Returns:
        Tabla con producto, categoría y unidades.
    """
    tabla = ventas.groupby(["producto", "grupo_es"], as_index=False)[
        "unidades"
    ].sum()
    return tabla.nlargest(cantidad, "unidades")


def ventas_tienda_mes(ventas: pd.DataFrame) -> pd.DataFrame:
    """Arma la tabla tienda x mes para el heatmap.

    Args:
        ventas: Ventas filtradas.

    Returns:
        Tabla con tiendas en filas, meses en columnas y unidades.
    """
    tabla = ventas.pivot_table(
        index="tienda", columns="date_block_num", values="unidades",
        aggfunc="sum", fill_value=0,
    )
    tabla.columns = [nombre_periodo(periodo) for periodo in tabla.columns]
    return tabla


def estacionalidad(ventas: pd.DataFrame) -> pd.DataFrame:
    """Promedio de unidades e ingresos por mes del año.

    Primero suma cada mes y después promedia los meses iguales de
    distintos años (por ejemplo, los tres eneros).

    Args:
        ventas: Ventas filtradas.

    Returns:
        Tabla con mes del año, unidades e ingresos promedio.
    """
    por_mes = ventas.groupby(["date_block_num", "mes"], as_index=False)[
        ["unidades", "ingresos"]
    ].sum()
    tabla = por_mes.groupby("mes", as_index=False)[
        ["unidades", "ingresos"]
    ].mean()
    tabla["nombre_mes"] = tabla["mes"].map(lambda m: MESES_ES[m - 1])
    return tabla


# ------------------------------------------------------------- predicción
@st.cache_data
def combinacion_tipica() -> tuple[int, int]:
    """Busca la tienda y el producto más frecuentes en el historial.

    Returns:
        Tupla (shop_id, item_id) más frecuente.
    """
    ventas = cargar_ventas()
    tienda = int(ventas["shop_id"].mode()[0])
    producto = int(ventas["item_id"].mode()[0])
    return tienda, producto


@st.cache_data
def rangos_observados() -> dict[str, float]:
    """Calcula el máximo observado de las variables continuas.

    Returns:
        Diccionario {variable: máximo} para los sliders.
    """
    return {
        "venta_tienda_lag_1": float(
            cargar_promedio_tienda()["venta_tienda"].max()
        ),
        "venta_producto_lag_1": float(
            cargar_promedio_producto()["venta_producto"].max()
        ),
    }


def meses_validos(item_id: int) -> list[int]:
    """Lista los meses que se pueden predecir para un producto.

    No se puede predecir un mes anterior a la primera venta del
    producto. Un producto que nunca se vendió solo se puede predecir
    en noviembre de 2015 (es un producto nuevo de test.csv).

    Args:
        item_id: ID del producto.

    Returns:
        Lista de date_block_num válidos, del más reciente al más
        antiguo.
    """
    productos = cargar_productos().set_index("item_id")
    primera = productos.loc[item_id, "primera_venta"]
    inicio = MES_TEST if pd.isna(primera) else int(primera)
    return list(range(MES_TEST, inicio - 1, -1))


def primera_venta(item_id: int) -> int | None:
    """Devuelve el mes de la primera venta de un producto.

    Args:
        item_id: ID del producto.

    Returns:
        date_block_num de la primera venta o None si nunca se vendió.
    """
    valor = cargar_productos().set_index("item_id").loc[
        item_id, "primera_venta"
    ]
    return None if pd.isna(valor) else int(valor)


def calcular_variables(shop_id: int, item_id: int, periodo: int) -> dict:
    """Calcula las 10 variables del modelo desde el historial.

    Se calculan igual que en el notebook 02 del proyecto 2, usando
    solo los meses anteriores al mes que se predice.

    Args:
        shop_id: ID de la tienda.
        item_id: ID del producto.
        periodo: date_block_num que se quiere predecir.

    Returns:
        Diccionario con las variables que espera el API.
    """
    ventas = cargar_ventas()
    tienda = cargar_tiendas().set_index("shop_id").loc[shop_id]
    producto = cargar_productos().set_index("item_id").loc[item_id]

    # Ventas del par (recortadas a [0, 20]) en cada mes anterior
    del_par = ventas[
        (ventas["shop_id"] == shop_id) & (ventas["item_id"] == item_id)
    ].set_index("date_block_num")["unidades"].clip(0, 20)
    lags = {
        f"lag_{k}": float(del_par.get(periodo - k, 0.0))
        for k in [1, 2, 3]
    }

    # Promedio de la tienda el mes anterior (puede no existir)
    prom_tienda = cargar_promedio_tienda()
    fila_tienda = prom_tienda[
        (prom_tienda["date_block_num"] == periodo - 1)
        & (prom_tienda["shop_id"] == shop_id)
    ]
    venta_tienda = (
        None if fila_tienda.empty
        else float(fila_tienda["venta_tienda"].iloc[0])
    )

    # Promedio del producto el mes anterior (0 si no se vendió)
    prom_producto = cargar_promedio_producto()
    fila_producto = prom_producto[
        (prom_producto["date_block_num"] == periodo - 1)
        & (prom_producto["item_id"] == item_id)
    ]
    venta_producto = (
        0.0 if fila_producto.empty
        else float(fila_producto["venta_producto"].iloc[0])
    )

    primera = primera_venta(item_id)
    return {
        **lags,
        "ciudad": tienda["ciudad"],
        "tienda_online": int(tienda["tienda_online"]),
        "venta_tienda_lag_1": venta_tienda,
        "grupo_categoria": producto["grupo"],
        "venta_producto_lag_1": venta_producto,
        "meses_desde_primera_venta": (
            0 if primera is None else periodo - primera
        ),
        "mes": periodo % 12 + 1,
    }
