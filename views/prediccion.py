"""Vista Predicción: estimación de ventas con el API."""

import streamlit as st

from components.estilo import dibujar_encabezado
from components.formularios import (
    formulario_un_par,
    matriz_pares,
    reiniciar_par,
)
from components.modales import modal_un_par, modal_varios_pares
from core.config import MAXIMO_PARES, URL_API
from services import api
from services.validaciones import revisar_coherencia


def seccion_un_par() -> None:
    """Formulario y botón para predecir una combinación."""
    par = formulario_un_par()
    errores = revisar_coherencia(par["fila"])
    for error in errores:
        st.error(error)

    if st.button("Predecir", type="primary", disabled=bool(errores)):
        try:
            respuesta = api.predecir_una(par["fila"])
        except api.ErrorApi as error:
            st.error(str(error))
            return
        modal_un_par(respuesta, par["descripcion"])


def seccion_varios_pares() -> None:
    """Matriz de pares y botón para predecir varias combinaciones."""
    if "n_pares" not in st.session_state:
        st.session_state["n_pares"] = 2

    col_menos, col_mas, col_texto = st.columns([1, 1, 6])
    if col_mas.button("➕ Agregar par",
                      disabled=st.session_state["n_pares"] >= MAXIMO_PARES):
        reiniciar_par(st.session_state["n_pares"])
        st.session_state["n_pares"] += 1
        st.rerun()
    if col_menos.button("➖ Quitar par",
                        disabled=st.session_state["n_pares"] <= 1):
        st.session_state["n_pares"] -= 1
        st.rerun()
    cantidad = st.session_state["n_pares"]
    col_texto.caption(f"{cantidad} de {MAXIMO_PARES} pares como máximo")

    pares = matriz_pares(cantidad)

    errores = []
    for numero, par in enumerate(pares, 1):
        for error in revisar_coherencia(par["fila"]):
            errores.append(f"Par {numero}: {error}")
    for error in errores:
        st.error(error)

    if st.button(f"Predecir {cantidad} pares", type="primary",
                 disabled=bool(errores)):
        try:
            respuestas = api.predecir_varias([par["fila"] for par in pares])
        except api.ErrorApi as error:
            st.error(str(error))
            return
        modal_varios_pares(respuestas, pares)


def mostrar_prediccion() -> None:
    """Arma la pantalla de Predicción (necesita el API corriendo)."""
    dibujar_encabezado(
        "MODELO DE FORECASTING",
        "Predicción de ventas",
        "Unidades que venderá un producto en una tienda en un mes · "
        "Modelo Gradient Boosting del proyecto 2 a través del API",
    )

    if api.api_activo():
        st.success(f"API conectado en {URL_API}", icon="✅")
    else:
        st.warning(
            f"El API no responde en {URL_API}. Puede llenar el "
            "formulario, pero para predecir el API debe estar corriendo.",
            icon="⚠️",
        )

    pestana_uno, pestana_varios = st.tabs(
        ["Una combinación", "Varias combinaciones"]
    )
    with pestana_uno:
        seccion_un_par()
    with pestana_varios:
        seccion_varios_pares()
