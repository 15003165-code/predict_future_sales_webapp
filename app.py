"""Web app de Predict Future Sales.

Ejecutar con:
    streamlit run app.py
"""

import streamlit as st

from components.estilo import aplicar_estilo
from components.menu import dibujar_menu
from views.dashboard import mostrar_dashboard
from views.prediccion import mostrar_prediccion

st.set_page_config(
    page_title="Predict Future Sales",
    page_icon="📈",
    layout="wide",
)

aplicar_estilo()
seccion = dibujar_menu()

if seccion == "Dashboard":
    mostrar_dashboard()
else:
    mostrar_prediccion()
