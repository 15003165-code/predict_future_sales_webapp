"""Menú lateral con una tarjeta por sección."""

import streamlit as st

from core.config import MENU


def dibujar_menu() -> str:
    """Dibuja el menú en la barra lateral.

    Cada sección es una tarjeta con ícono, nombre, una frase y un
    botón para abrirla.

    Returns:
        Nombre de la sección activa.
    """
    if "seccion" not in st.session_state:
        st.session_state["seccion"] = MENU[0]["nombre"]

    st.sidebar.title("Predict Future Sales")
    st.sidebar.caption("Ventas de tiendas 1C (2013 - 2015)")

    for opcion in MENU:
        activa = st.session_state["seccion"] == opcion["nombre"]
        with st.sidebar.container(border=True):
            st.markdown(f"#### {opcion['icono']} {opcion['nombre']}")
            st.caption(opcion["frase"])
            if st.button(
                "Abierta" if activa else "Abrir",
                key=f"menu_{opcion['nombre']}",
                disabled=activa,
                width="stretch",
                type="primary" if activa else "secondary",
            ):
                st.session_state["seccion"] = opcion["nombre"]
                st.rerun()

    return st.session_state["seccion"]
