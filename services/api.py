"""Cliente HTTP del API de predicción y manejo de errores.

Este módulo no dibuja nada: solo envía datos al API y devuelve la
respuesta o un mensaje de error claro en español.
"""

import requests

from core.config import TIEMPO_ESPERA, URL_API


class ErrorApi(Exception):
    """Error al llamar al API, con un mensaje para el usuario."""


def a_tipos_python(fila: dict) -> dict:
    """Convierte los valores de numpy/pandas a tipos de Python.

    numpy.int64 y numpy.float64 no se pueden enviar como JSON.

    Args:
        fila: Variables de un par tienda-producto.

    Returns:
        La misma fila con int, float, str o None de Python.
    """
    convertida = {}
    for columna, valor in fila.items():
        if valor is None or isinstance(valor, str):
            convertida[columna] = valor
        elif hasattr(valor, "item"):
            convertida[columna] = valor.item()
        else:
            convertida[columna] = valor
    return convertida


def enviar(ruta: str, cuerpo: dict | list) -> dict | list:
    """Envía una solicitud POST al API.

    Args:
        ruta: Ruta del endpoint, por ejemplo "/predict_one_row".
        cuerpo: Datos que se envían como JSON.

    Returns:
        La respuesta del API ya convertida desde JSON.

    Raises:
        ErrorApi: Si el API no responde, tarda demasiado o rechaza
            los datos.
    """
    try:
        respuesta = requests.post(
            URL_API + ruta, json=cuerpo, timeout=TIEMPO_ESPERA
        )
    except requests.exceptions.ConnectionError:
        raise ErrorApi(
            f"No se pudo conectar con el API en {URL_API}. "
            "Revise que esté corriendo (uvicorn app.main:app)."
        )
    except requests.exceptions.Timeout:
        raise ErrorApi(
            f"El API tardó más de {TIEMPO_ESPERA} segundos en responder. "
            "Intente de nuevo."
        )

    if respuesta.status_code == 422:
        detalle = respuesta.json().get("detail", [])
        if isinstance(detalle, list):
            detalle = "; ".join(str(parte) for parte in detalle)
        raise ErrorApi(f"El API rechazó los datos: {detalle}")
    if respuesta.status_code != 200:
        raise ErrorApi(
            f"El API respondió con un error (código "
            f"{respuesta.status_code})."
        )
    return respuesta.json()


def predecir_una(fila: dict) -> dict:
    """Pide la predicción de un par tienda-producto.

    Args:
        fila: Variables del par.

    Returns:
        Respuesta con uuid, item_cnt_month y timestamp.
    """
    return enviar("/predict_one_row", a_tipos_python(fila))


def predecir_varias(filas: list[dict]) -> list[dict]:
    """Pide la predicción de varios pares tienda-producto.

    Args:
        filas: Lista de variables de cada par.

    Returns:
        Lista de resultados en el mismo orden de las filas.
    """
    return enviar(
        "/predict_multiple_rows", [a_tipos_python(f) for f in filas]
    )


def api_activo() -> bool:
    """Revisa si el API está corriendo y con el modelo cargado.

    Returns:
        True si /health responde que el modelo está cargado.
    """
    try:
        respuesta = requests.get(URL_API + "/health", timeout=3)
        return respuesta.status_code == 200
    except requests.exceptions.RequestException:
        return False
