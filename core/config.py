"""Configuración de la web app: rutas, URL del API, menú y nombres."""

import os
from pathlib import Path

# ---------------------------------------------------------------- rutas
RAIZ = Path(__file__).resolve().parents[1]
CARPETA_DATOS = RAIZ / "data"

# ---------------------------------------------------------------- API
# Se puede cambiar con la variable de entorno SALES_API_URL
URL_API = os.getenv("SALES_API_URL", "http://127.0.0.1:8000")
TIEMPO_ESPERA = 10  # segundos antes de avisar que el API tardó demasiado

# ---------------------------------------------------------------- menú
MENU = [
    {
        "nombre": "Dashboard",
        "icono": "📊",
        "frase": "Analítica de las ventas históricas",
    },
    {
        "nombre": "Predicción",
        "icono": "🔮",
        "frase": "Estimación con el API, una o varias combinaciones "
        "tienda-producto",
    },
]

# ---------------------------------------------------------------- fechas
# date_block_num 0 = enero de 2013
PRIMER_ANIO = 2013
MES_TEST = 34  # noviembre de 2015, el mes que se predice en Kaggle
MESES_ES = [
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
    "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]

# ---------------------------------------------------------------- nombres
# Columnas con nombres en español para el equipo de negocio
COLUMNAS_ES = {
    "periodo": "Mes",
    "anio": "Año",
    "mes": "Mes del año",
    "shop_id": "ID tienda",
    "tienda": "Tienda",
    "ciudad_es": "Ciudad",
    "item_id": "ID producto",
    "producto": "Producto",
    "grupo_es": "Categoría",
    "unidades": "Unidades vendidas",
    "ingresos": "Ingresos (rublos)",
}

# Mismos diccionarios del Mapper del proyecto 2 (ruso -> español)
CIUDADES_ES = {
    "Москва": "Moscú", "Якутск": "Yakutsk", "Воронеж": "Voronezh",
    "РостовНаДону": "Rostov del Don", "Тюмень": "Tiumén",
    "Жуковский": "Zhukovski", "Казань": "Kazán",
    "Красноярск": "Krasnoyarsk", "Н.Новгород": "Nizhni Nóvgorod",
    "Новосибирск": "Novosibirsk", "СПб": "San Petersburgo",
    "Самара": "Samara", "Уфа": "Ufá", "Адыгея": "Adigueya",
    "Балашиха": "Balashija", "Волжский": "Volzhski",
    "Вологда": "Vólogda", "Калуга": "Kaluga", "Коломна": "Kolomna",
    "Курск": "Kursk", "Мытищи": "Mytishchi", "Омск": "Omsk",
    "Сергиев": "Sérguiev Posad", "Сургут": "Surgut", "Томск": "Tomsk",
    "Химки": "Jimki", "Чехов": "Chéjov", "Ярославль": "Yaroslavl",
    "Выездная": "Ventas fuera de tienda",
    "Интернет-магазин": "Tienda en línea",
    "Цифровой": "Almacén digital",
}

GRUPOS_ES = {
    "Книги": "Libros", "Подарки": "Regalos",
    "Игровые консоли": "Consolas", "Игры": "Juegos de consola",
    "Аксессуары": "Accesorios", "Музыка": "Música",
    "Программы": "Programas", "Кино": "Cine", "Игры PC": "Juegos de PC",
    "Карты оплаты": "Tarjetas de pago", "Служебные": "Servicio interno",
    "PC": "Audífonos de PC", "Билеты (Цифра)": "Boletos digitales",
    "Доставка товара": "Envíos", "Игры Android": "Juegos Android",
    "Игры MAC": "Juegos MAC",
    "Карты оплаты (Кино, Музыка, Игры)":
        "Tarjetas de pago (cine, música, juegos)",
    "Чистые носители (шпиль)": "Discos vírgenes (paquete)",
    "Чистые носители (штучные)": "Discos vírgenes (unidad)",
    "Элементы питания": "Baterías",
}

# ---------------------------------------------------------------- modelo
# Variables que espera el API, agrupadas como en el formulario
SECCIONES_FORMULARIO = {
    "Tienda y producto": ["ciudad", "tienda_online", "grupo_categoria"],
    "Mes a predecir": ["mes", "meses_desde_primera_venta"],
    "Historial de ventas": [
        "lag_1", "lag_2", "lag_3", "venta_tienda_lag_1",
        "venta_producto_lag_1",
    ],
}

ETIQUETAS_VARIABLES = {
    "ciudad": "Ciudad de la tienda",
    "tienda_online": "¿Tienda en línea?",
    "grupo_categoria": "Categoría del producto",
    "mes": "Mes del año",
    "meses_desde_primera_venta": "Meses desde la primera venta",
    "lag_1": "Ventas del par hace 1 mes",
    "lag_2": "Ventas del par hace 2 meses",
    "lag_3": "Ventas del par hace 3 meses",
    "venta_tienda_lag_1": "Venta promedio de la tienda (mes anterior)",
    "venta_producto_lag_1": "Venta promedio del producto (mes anterior)",
}

MAXIMO_PARES = 8
OPCION_NO_DISPONIBLE = "NA"
