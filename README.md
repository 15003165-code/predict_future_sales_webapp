# Web app - Predict Future Sales

Web app hecha con **Streamlit** para el equipo de negocio de las tiendas 1C.
Tiene dos secciones:

- **Dashboard**: analítica de las ventas históricas (enero de 2013 a octubre
  de 2015). Funciona sin el API.
- **Predicción**: estima las unidades que venderá un producto en una tienda en
  un mes, para una o varias combinaciones tienda-producto. Usa el
  [API de predicción](https://github.com/15003165-code/predict_future_sales_api), que debe estar corriendo.

La web app **no carga el modelo**: solo lo usa a través del API.

| Pieza | Repositorio |
|---|---|
| Investigación (proyectos 1 y 2) | [Proyecto-1](https://github.com/15003165-code/Proyecto-1) |
| API de predicción | [predict_future_sales_api](https://github.com/15003165-code/predict_future_sales_api) |
| Web app | este repositorio |

## Cómo ejecutar la web app

Requiere **Python 3.12**.

```bash
cd predict_future_sales_webapp
python -m venv .venv
# Windows: .venv\Scripts\activate    |    Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py                 # http://localhost:8501
```

Si el puerto 8501 ya está ocupado por otra aplicación, se puede usar otro
solo para esa ejecución:

```bash
streamlit run app.py --server.port 8510   # http://localhost:8510
```

Para la sección de Predicción, levantar antes el API en otra terminal
(ver el README del API):

```bash
cd predict_future_sales_api
uvicorn app.main:app --reload        # http://127.0.0.1:8000
```

La URL del API se configura en `core/config.py` o con la variable de entorno
`SALES_API_URL` (por defecto `http://127.0.0.1:8000`):

```bash
# Windows (PowerShell)
$env:SALES_API_URL = "http://127.0.0.1:8000"
# Linux/Mac
export SALES_API_URL=http://127.0.0.1:8000
```

## Datos

`sales_train.csv` pesa más de 100 MB y no se sube a GitHub. El script
`preparar_datos.py` lo resume en archivos ligeros (unos 8 MB en total) que ya
están en la carpeta `data/`:

| Archivo | Contenido |
|---|---|
| `ventas_mensuales.parquet` | Unidades e ingresos por mes, tienda y producto |
| `promedio_tienda.parquet` | Venta promedio de cada tienda por mes |
| `promedio_producto.parquet` | Venta promedio de cada producto por mes |
| `tiendas.csv` | Tiendas con ciudad (en ruso y español) y bandera de tienda en línea |
| `categorias.csv` | Categorías con su grupo (en ruso y español) |
| `productos.parquet` | Productos con categoría y mes de su primera venta |

Solo hace falta volver a generarlos si cambian los datos de Kaggle:

```bash
python preparar_datos.py ruta/a/la/carpeta/raw
```

Se aplica la misma limpieza del EDA (proyecto 1): sin filas duplicadas, sin
precios negativos y con las tiendas repetidas unidas (0 → 57, 1 → 58,
11 → 10).

## Dashboard

- **Filtros** en una fila: tienda (varias), categoría de producto (varias) y
  rango de meses.
- **KPIs**: unidades vendidas, ingresos, unidades promedio por mes y tienda
  con más ventas. Con filtros activos, cada KPI muestra su porcentaje o
  variación contra el total.
- **Gráficas** (una por fila): evolución mensual, ventas por tienda, ventas
  por categoría y productos más vendidos, heatmap tienda x mes y
  estacionalidad (unidades e ingresos en dos paneles, sin doble eje Y).
- **Tabla** desplegable con los datos filtrados.
- Columnas y categorías en español. Los nombres de tienda y producto se
  muestran en ruso junto con su ID, por ejemplo `25 - Москва ТРК "Атриум"`.
- La "categoría de producto" es el **grupo** de la categoría traducido al
  español (20 grupos, por ejemplo Juegos de PC o Cine), el mismo que usa el
  modelo.

## Predicción

### Decisión sobre los lags y demás variables

El modelo usa 10 variables (ver el README del API). Se tomó esta decisión,
siguiendo la sugerencia de la consigna:

- El usuario solo elige **tienda, producto y mes**.
- La app **calcula automáticamente** las demás variables desde el historial,
  igual que en el notebook 02 del proyecto 2: ventas del par en los 3 meses
  anteriores (lags), venta promedio de la tienda y del producto el mes
  anterior, meses desde la primera venta, ciudad, tienda en línea, categoría
  y mes del año.
- Las ventas previas (lags y promedios) se pueden **modificar** para simular
  otros escenarios.
- Las variables que dependen solo de la tienda, del producto o del mes
  (ciudad, tienda en línea, categoría, mes del año y meses desde la primera
  venta) se muestran pero **no se pueden editar**, para evitar combinaciones
  imposibles.
- Se verificó que las variables calculadas por la app son iguales a las del
  notebook 02.

### Controles

| Variable | Control |
|---|---|
| Tienda, producto | Lista con búsqueda: muestra el nombre y envía el ID |
| Mes a predecir | Lista con los meses válidos para el producto |
| Lags (unidades de meses anteriores, 0 a 20) | Campo numérico con flechas |
| Venta promedio de la tienda y del producto | Slider con el rango observado (campo numérico en la matriz de varios pares) |
| Ciudad, tienda en línea, categoría, mes del año, meses desde la primera venta | Se muestran calculados, sin edición |

- **Valores iniciales**: la tienda y el producto más frecuentes del historial
  (combinación típica) en noviembre de 2015, con sus variables calculadas.
- **No disponible**: si la tienda no vendió el mes anterior, su venta promedio
  no existe. Se marca la casilla "No disponible" y se envía como `null` (el
  API la imputa con la mediana).
- **Una combinación**: botón "Predecir" → `/predict_one_row` → modal con la
  predicción, la fecha y hora (dd/mm/aaaa - HH:mm:ss) y el UUID.
- **Varias combinaciones**: matriz (filas = variables, columnas = pares) con
  botones para agregar y quitar pares (1 a 8). Botón "Predecir n pares" →
  `/predict_multiple_rows` → modal con una tabla por par.

### Validaciones de coherencia

Como el API no revisa la coherencia entre columnas, la app evita:

- Meses anteriores a la primera venta del producto (no aparecen en la lista).
  Un producto que nunca se vendió solo se puede predecir en noviembre de 2015.
- Lags con ventas en meses anteriores a la primera venta del producto (se
  bloquean en 0).
- Ciudad, tienda en línea o categoría que no corresponden a la tienda o al
  producto (se calculan solas).
- Que el par haya vendido el mes anterior (`lag_1` mayor a 0) pero la venta
  promedio del producto o de la tienda ese mes sea 0 o No disponible (se
  muestra un error y se desactiva el botón).

### Mensajes de error

Se distinguen tres casos, con un mensaje en español: el API no está corriendo
(error de conexión), tardó demasiado (más de 10 segundos) o rechazó los datos
(422, con la causa que devuelve el API).

## Estructura del código

```
app.py                  # Entrada: configuración de página, menú y vista activa
.streamlit/config.toml  # Tema claro y oscuro
core/config.py          # Rutas, URL del API, menú, nombres en español
services/data.py        # Carga de datos (con caché), filtros, agregaciones y variables
services/api.py         # Cliente HTTP del API y manejo de errores
services/validaciones.py  # Validaciones de coherencia del formulario
components/             # Estilo, menú, filtros, KPIs, gráficas, formularios y modales
views/dashboard.py      # Vista Dashboard
views/prediccion.py     # Vista Predicción
data/                   # Datos agregados para el dashboard y el formulario
preparar_datos.py       # Genera los archivos de data/
```

Regla de capas: `views/` arma la pantalla, `components/` dibuja piezas
reutilizables, `services/` obtiene datos (archivo o API) sin dibujar nada y
`core/` guarda la configuración.

## Identidad visual

Estilo tecnológico definido por el grupo, con solo dos colores de acento
(cian y violeta) para mantener una paleta sobria:

- Tema **oscuro** (fondo azul noche) y tema **claro** (fondo blanco azulado)
  en `.streamlit/config.toml`. El tema se cambia en el menú de la esquina
  superior derecha (Settings).
- Títulos con la tipografía Orbitron y texto con Exo 2 (Google Fonts).
- Fondo tecnológico: cuadrícula, patrón de circuitos con pulso lento y
  resplandores cian y violeta.
- Tarjetas de KPIs, secciones y gráficas con borde luminoso
  (`components/estilo.py`).
- Las gráficas cambian sus colores según el tema activo.
