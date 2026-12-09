"""Ventanas (modales) con los resultados de la predicción."""

from datetime import datetime

import pandas as pd
import streamlit as st


def formato_fecha(texto: str) -> str:
    """Convierte la fecha del API al formato dd/mm/aaaa - HH:mm:ss.

    Args:
        texto: Fecha en formato YYYY-MM-DD HH:MM:SS.

    Returns:
        Fecha en formato dd/mm/aaaa - HH:mm:ss.
    """
    fecha = datetime.strptime(texto, "%Y-%m-%d %H:%M:%S")
    return fecha.strftime("%d/%m/%Y - %H:%M:%S")


@st.dialog("Resultado de la predicción", width="medium")
def modal_un_par(respuesta: dict, descripcion: dict) -> None:
    """Muestra la predicción de una combinación tienda-producto.

    Args:
        respuesta: Respuesta del API (uuid, item_cnt_month, timestamp).
        descripcion: Tienda, producto y mes elegidos.
    """
    st.metric(
        "Ventas estimadas del mes",
        f"{respuesta['item_cnt_month']:.2f} unidades",
    )
    for nombre, valor in descripcion.items():
        st.markdown(f"**{nombre}:** {valor}")
    st.markdown(f"**Fecha y hora:** {formato_fecha(respuesta['timestamp'])}")
    st.markdown(f"**UUID de la solicitud:** `{respuesta['uuid']}`")


@st.dialog("Resultado de la predicción", width="large")
def modal_varios_pares(respuestas: list[dict], pares: list[dict]) -> None:
    """Muestra una tabla con la predicción de cada par.

    Args:
        respuestas: Lista de respuestas del API, una por par.
        pares: Lista con la descripción de cada par.
    """
    filas = []
    for numero, (respuesta, par) in enumerate(zip(respuestas, pares), 1):
        prediccion = respuesta["item_cnt_month"]
        filas.append({
            "Par": f"Par {numero}",
            # Nombres recortados para que quepa la columna de error
            "Tienda": par["descripcion"]["Tienda"][:25],
            "Producto": par["descripcion"]["Producto"][:30],
            "Predicción (unidades)": (
                None if prediccion is None else round(prediccion, 2)
            ),
            "Fecha": formato_fecha(respuesta["timestamp"]),
            "UUID": respuesta["uuid"],
            "Error": respuesta["error"] or "",
        })
    st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
