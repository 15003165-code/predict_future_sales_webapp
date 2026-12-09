"""Formularios de predicción: un par y matriz de varios pares.

Las variables del modelo se calculan desde el historial según la
tienda, el producto y el mes elegidos. El usuario puede cambiar las
ventas previas; las variables que dependen solo de la tienda o del
producto (ciudad, tienda en línea, categoría, mes del año y meses desde
la primera venta) se muestran pero no se pueden editar, para evitar
combinaciones imposibles.
"""

from typing import Any, Callable

import streamlit as st

from core.config import ETIQUETAS_VARIABLES, MES_TEST, MESES_ES, PRIMER_ANIO
from services.data import (
    calcular_variables,
    cargar_productos,
    cargar_tiendas,
    combinacion_tipica,
    meses_validos,
    primera_venta,
    rangos_observados,
)
from services.validaciones import lags_permitidos

ET = ETIQUETAS_VARIABLES


def etiqueta_periodo(periodo: int) -> str:
    """Texto de un mes para las listas, por ejemplo "Noviembre 2015".

    Args:
        periodo: date_block_num.

    Returns:
        Nombre del mes, año y número de mes.
    """
    anio = PRIMER_ANIO + periodo // 12
    texto = f"{MESES_ES[periodo % 12]} {anio} (mes {periodo})"
    if periodo == MES_TEST:
        texto += " - a predecir"
    return texto


def catalogos() -> tuple[dict, dict, dict]:
    """Prepara los textos de tiendas y productos para las listas.

    Returns:
        Tupla (nombres de tienda, nombres de producto, datos de
        tienda y producto en español).
    """
    tiendas = cargar_tiendas()
    productos = cargar_productos()
    nombres_tienda = dict(zip(tiendas["shop_id"], tiendas["tienda"]))
    nombres_producto = dict(zip(productos["item_id"], productos["producto"]))
    extra = {
        "ciudad_es": dict(zip(tiendas["shop_id"], tiendas["ciudad_es"])),
        "grupo_es": dict(zip(productos["item_id"], productos["grupo_es"])),
    }
    return nombres_tienda, nombres_producto, extra


# ================================================================ un par
def formulario_un_par() -> dict:
    """Dibuja el formulario de una combinación tienda-producto.

    Returns:
        Diccionario con "fila" (variables para el API) y "descripcion"
        (tienda, producto y mes elegidos).
    """
    nombres_tienda, nombres_producto, extra = catalogos()
    tienda_tipica, producto_tipico = combinacion_tipica()
    ids_tienda = list(nombres_tienda)
    ids_producto = list(nombres_producto)

    with st.expander("Tienda y producto", expanded=True):
        shop_id = st.selectbox(
            "Tienda", ids_tienda, index=ids_tienda.index(tienda_tipica),
            format_func=lambda x: nombres_tienda[x],
        )
        item_id = st.selectbox(
            "Producto (escriba para buscar)", ids_producto,
            index=ids_producto.index(producto_tipico),
            format_func=lambda x: nombres_producto[x],
        )

    with st.expander("Mes a predecir", expanded=True):
        periodo = st.selectbox(
            "Mes", meses_validos(item_id), format_func=etiqueta_periodo,
            help="Solo aparecen los meses desde la primera venta del "
            "producto.",
        )

    base = calcular_variables(shop_id, item_id, periodo)
    clave = f"{shop_id}_{item_id}_{periodo}"
    permitidos = lags_permitidos(periodo, primera_venta(item_id))
    rangos = rangos_observados()

    with st.expander("Datos de la tienda y del producto", expanded=True):
        col1, col2, col3 = st.columns(3)
        col1.text_input(ET["ciudad"], extra["ciudad_es"][shop_id],
                        disabled=True)
        col2.text_input(ET["tienda_online"],
                        "Sí" if base["tienda_online"] else "No",
                        disabled=True)
        col3.text_input(ET["grupo_categoria"], extra["grupo_es"][item_id],
                        disabled=True)
        col4, col5 = st.columns(2)
        col4.number_input(ET["mes"], value=base["mes"], disabled=True)
        col5.number_input(ET["meses_desde_primera_venta"],
                          value=base["meses_desde_primera_venta"],
                          disabled=True)

    with st.expander("Historial de ventas", expanded=True):
        st.caption("Calculado desde el historial. Puede cambiarlo para "
                   "simular otros escenarios.")
        lags = {}
        columnas = st.columns(3)
        for k, columna in zip([1, 2, 3], columnas):
            nombre = f"lag_{k}"
            lags[nombre] = columna.number_input(
                ET[nombre], min_value=0, max_value=20, step=1,
                value=int(base[nombre]), key=f"uno_{nombre}_{clave}",
                disabled=not permitidos[nombre],
                help=None if permitidos[nombre] else
                "Ese mes es anterior a la primera venta del producto.",
            )
        sin_tienda = st.checkbox(
            "Venta promedio de la tienda: No disponible",
            value=base["venta_tienda_lag_1"] is None,
            key=f"uno_na_{clave}",
            help="La tienda no vendió el mes anterior. El API la rellena "
            "con la mediana del entrenamiento.",
        )
        venta_tienda = st.slider(
            ET["venta_tienda_lag_1"], 0.0,
            round(rangos["venta_tienda_lag_1"], 2),
            value=float(base["venta_tienda_lag_1"] or 0.0),
            step=0.01, key=f"uno_vt_{clave}", disabled=sin_tienda,
        )
        venta_producto = st.slider(
            ET["venta_producto_lag_1"], 0.0,
            round(rangos["venta_producto_lag_1"], 2),
            value=float(base["venta_producto_lag_1"]),
            step=0.01, key=f"uno_vp_{clave}",
        )

    fila = {
        **base,
        **{nombre: float(valor) for nombre, valor in lags.items()},
        "venta_tienda_lag_1": None if sin_tienda else venta_tienda,
        "venta_producto_lag_1": venta_producto,
    }
    descripcion = {
        "Tienda": nombres_tienda[shop_id],
        "Producto": nombres_producto[item_id],
        "Mes": etiqueta_periodo(periodo),
    }
    return {"fila": fila, "descripcion": descripcion}


# ================================================================ varios
def fila_matriz(
    etiqueta: str, cantidad: int, crear: Callable[[int], Any]
) -> list:
    """Dibuja una fila de la matriz: etiqueta y un control por par.

    Args:
        etiqueta: Nombre de la variable.
        cantidad: Número de pares.
        crear: Función que recibe el número de par y dibuja su control.

    Returns:
        Lista con el valor de cada par.
    """
    columnas = st.columns([1.3] + [1] * cantidad)
    columnas[0].markdown(f"**{etiqueta}**")
    valores = []
    for i in range(cantidad):
        with columnas[i + 1]:
            valores.append(crear(i))
    return valores


def reiniciar_par(numero: int) -> None:
    """Borra los valores guardados de un par para que vuelva al típico.

    Args:
        numero: Posición del par (0 = Par 1).
    """
    prefijo = f"par{numero}_"
    for llave in list(st.session_state):
        if llave.startswith(prefijo):
            del st.session_state[llave]


def matriz_pares(cantidad: int) -> list[dict]:
    """Dibuja la matriz: cada fila es una variable y cada columna un par.

    Args:
        cantidad: Número de pares (1 a 8).

    Returns:
        Lista de diccionarios con "fila" y "descripcion" de cada par.
    """
    nombres_tienda, nombres_producto, extra = catalogos()
    tienda_tipica, producto_tipico = combinacion_tipica()
    ids_tienda = list(nombres_tienda)
    ids_producto = list(nombres_producto)
    oculto = "collapsed"

    fila_matriz("Variable", cantidad, lambda i: st.markdown(
        f"**Par {i + 1}**"))

    with st.expander("Tienda y producto", expanded=True):
        tiendas = fila_matriz("Tienda", cantidad, lambda i: st.selectbox(
            "Tienda", ids_tienda, index=ids_tienda.index(tienda_tipica),
            format_func=lambda x: nombres_tienda[x],
            key=f"par{i}_tienda", label_visibility=oculto,
        ))
        productos = fila_matriz("Producto", cantidad, lambda i: st.selectbox(
            "Producto", ids_producto,
            index=ids_producto.index(producto_tipico),
            format_func=lambda x: nombres_producto[x],
            key=f"par{i}_producto", label_visibility=oculto,
        ))

    with st.expander("Mes a predecir", expanded=True):
        periodos = fila_matriz("Mes", cantidad, lambda i: st.selectbox(
            "Mes", meses_validos(productos[i]),
            format_func=etiqueta_periodo,
            key=f"par{i}_periodo_{productos[i]}", label_visibility=oculto,
        ))

    bases = [calcular_variables(t, p, m)
             for t, p, m in zip(tiendas, productos, periodos)]
    claves = [f"{t}_{p}_{m}" for t, p, m in zip(tiendas, productos, periodos)]

    with st.expander("Datos de la tienda y del producto", expanded=True):
        fila_matriz(ET["ciudad"], cantidad, lambda i: st.text_input(
            "c", extra["ciudad_es"][tiendas[i]], disabled=True,
            key=f"par{i}_ciudad_{claves[i]}", label_visibility=oculto,
        ))
        fila_matriz(ET["tienda_online"], cantidad, lambda i: st.text_input(
            "o", "Sí" if bases[i]["tienda_online"] else "No",
            disabled=True, key=f"par{i}_online_{claves[i]}",
            label_visibility=oculto,
        ))
        fila_matriz(ET["grupo_categoria"], cantidad, lambda i: st.text_input(
            "g", extra["grupo_es"][productos[i]], disabled=True,
            key=f"par{i}_grupo_{claves[i]}", label_visibility=oculto,
        ))
        for nombre in ["mes", "meses_desde_primera_venta"]:
            fila_matriz(ET[nombre], cantidad, lambda i: st.number_input(
                nombre, value=bases[i][nombre], disabled=True,
                key=f"par{i}_{nombre}_{claves[i]}",
                label_visibility=oculto,
            ))

    with st.expander("Historial de ventas", expanded=True):
        lags = {}
        for k in [1, 2, 3]:
            nombre = f"lag_{k}"
            lags[nombre] = fila_matriz(
                ET[nombre], cantidad, lambda i: st.number_input(
                    nombre, min_value=0, max_value=20, step=1,
                    value=int(bases[i][nombre]),
                    disabled=not lags_permitidos(
                        periodos[i], primera_venta(productos[i])
                    )[nombre],
                    key=f"par{i}_{nombre}_{claves[i]}",
                    label_visibility=oculto,
                ))
        sin_tienda = fila_matriz(
            "Venta de la tienda no disponible", cantidad,
            lambda i: st.checkbox(
                "No disponible",
                value=bases[i]["venta_tienda_lag_1"] is None,
                key=f"par{i}_na_{claves[i]}",
            ))
        ventas_tienda = fila_matriz(
            ET["venta_tienda_lag_1"], cantidad, lambda i: st.number_input(
                "vt", min_value=0.0,
                value=float(bases[i]["venta_tienda_lag_1"] or 0.0),
                step=0.01, format="%.3f", disabled=sin_tienda[i],
                key=f"par{i}_vt_{claves[i]}", label_visibility=oculto,
            ))
        ventas_producto = fila_matriz(
            ET["venta_producto_lag_1"], cantidad, lambda i: st.number_input(
                "vp", min_value=0.0,
                value=float(bases[i]["venta_producto_lag_1"]),
                step=0.01, format="%.3f",
                key=f"par{i}_vp_{claves[i]}", label_visibility=oculto,
            ))

    pares = []
    for i in range(cantidad):
        fila = {
            **bases[i],
            **{nombre: float(valores[i]) for nombre, valores in lags.items()},
            "venta_tienda_lag_1": None if sin_tienda[i]
            else ventas_tienda[i],
            "venta_producto_lag_1": ventas_producto[i],
        }
        pares.append({
            "fila": fila,
            "descripcion": {
                "Tienda": nombres_tienda[tiendas[i]],
                "Producto": nombres_producto[productos[i]],
                "Mes": etiqueta_periodo(periodos[i]),
            },
        })
    return pares
