"""Validaciones de coherencia entre las variables del formulario.

El API no revisa si las columnas tienen sentido entre sí, así que la
web app evita combinaciones imposibles antes de enviarlas.
"""


def lags_permitidos(periodo: int, primera: int | None) -> dict[str, bool]:
    """Indica qué lags pueden tener ventas.

    Un lag es de un mes anterior a la primera venta del producto, o
    anterior a enero de 2013, no puede tener ventas (debe ser 0).

    Args:
        periodo: date_block_num que se predice.
        primera: Mes de la primera venta del producto (None = nunca).

    Returns:
        Diccionario {lag: True si puede ser mayor a 0}.
    """
    permitidos = {}
    for k in [1, 2, 3]:
        mes_del_lag = periodo - k
        if primera is None:
            permitidos[f"lag_{k}"] = False
        else:
            permitidos[f"lag_{k}"] = mes_del_lag >= max(primera, 0)
    return permitidos


def revisar_coherencia(fila: dict) -> list[str]:
    """Busca combinaciones imposibles entre las variables de un par.

    Args:
        fila: Variables del par tal como se enviarán al API.

    Returns:
        Lista de mensajes de error (vacía si todo es coherente).
    """
    errores = []
    if fila["lag_1"] > 0 and fila["venta_producto_lag_1"] == 0:
        errores.append(
            "Si el par vendió el mes anterior, la venta promedio del "
            "producto el mes anterior no puede ser 0."
        )
    if fila["lag_1"] > 0 and not fila["venta_tienda_lag_1"]:
        errores.append(
            "Si el par vendió el mes anterior, la venta promedio de la "
            "tienda el mes anterior no puede ser 0 ni No disponible."
        )
    return errores
