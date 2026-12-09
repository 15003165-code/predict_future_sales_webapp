"""Genera los archivos ligeros de la carpeta data/ a partir del dataset.

sales_train.csv pesa más de 100 MB y no se sube a GitHub. Este script
lo resume y guarda archivos pequeños que usan el Dashboard y el
formulario de Predicción. Se ejecuta una sola vez:

    python preparar_datos.py ruta/a/la/carpeta/raw

La carpeta raw debe tener los archivos de Kaggle: sales_train.csv,
items.csv, item_categories.csv, shops.csv y test.csv.
"""

import sys
from pathlib import Path

import pandas as pd

from core.config import CARPETA_DATOS, CIUDADES_ES, GRUPOS_ES

# Tiendas repetidas que se unieron en el EDA (proyecto 1)
TIENDAS_REPETIDAS = {0: 57, 1: 58, 11: 10}
TIENDAS_ONLINE = [12, 55]


def cargar_ventas(carpeta_raw: Path) -> pd.DataFrame:
    """Lee sales_train.csv y aplica la misma limpieza del EDA.

    Args:
        carpeta_raw: Carpeta con los archivos de Kaggle.

    Returns:
        Tabla de ventas diarias limpia.
    """
    ventas = pd.read_csv(carpeta_raw / "sales_train.csv")
    ventas = ventas.drop_duplicates()
    ventas = ventas[ventas["item_price"] > 0].copy()
    ventas["shop_id"] = ventas["shop_id"].replace(TIENDAS_REPETIDAS)
    ventas["ingresos"] = ventas["item_price"] * ventas["item_cnt_day"]
    return ventas


def crear_ventas_mensuales(ventas: pd.DataFrame) -> pd.DataFrame:
    """Suma las ventas por mes, tienda y producto.

    Args:
        ventas: Ventas diarias limpias.

    Returns:
        Tabla con unidades e ingresos por mes, tienda y producto.
    """
    mensual = ventas.groupby(
        ["date_block_num", "shop_id", "item_id"], as_index=False
    ).agg(unidades=("item_cnt_day", "sum"), ingresos=("ingresos", "sum"))
    mensual["date_block_num"] = mensual["date_block_num"].astype("int16")
    mensual["shop_id"] = mensual["shop_id"].astype("int16")
    mensual["item_id"] = mensual["item_id"].astype("int32")
    mensual["unidades"] = mensual["unidades"].astype("float32")
    mensual["ingresos"] = mensual["ingresos"].astype("float32")
    return mensual


def crear_promedios(mensual: pd.DataFrame) -> tuple:
    """Calcula los promedios mensuales de tienda y de producto.

    Son los mismos del notebook 02: la tabla de entrenamiento tenía,
    para cada mes, todas las combinaciones de tiendas y productos que
    vendieron ese mes, con las ventas recortadas a [0, 20].

    Args:
        mensual: Ventas por mes, tienda y producto.

    Returns:
        Tupla (promedio_tienda, promedio_producto).
    """
    datos = mensual.copy()
    datos["venta"] = datos["unidades"].clip(0, 20)

    tiendas_por_mes = datos.groupby("date_block_num")["shop_id"].nunique()
    productos_por_mes = datos.groupby("date_block_num")["item_id"].nunique()

    # Promedio de la tienda = suma de sus ventas / productos del mes
    tienda = datos.groupby(
        ["date_block_num", "shop_id"], as_index=False
    )["venta"].sum()
    tienda["venta_tienda"] = (
        tienda["venta"] / tienda["date_block_num"].map(productos_por_mes)
    )

    # Promedio del producto = suma de sus ventas / tiendas del mes
    producto = datos.groupby(
        ["date_block_num", "item_id"], as_index=False
    )["venta"].sum()
    producto["venta_producto"] = (
        producto["venta"] / producto["date_block_num"].map(tiendas_por_mes)
    )

    return (
        tienda.drop(columns="venta"),
        producto.drop(columns="venta"),
    )


def crear_tiendas(carpeta_raw: Path) -> pd.DataFrame:
    """Arma el catálogo de tiendas con ciudad y bandera de tienda online.

    Args:
        carpeta_raw: Carpeta con los archivos de Kaggle.

    Returns:
        Catálogo de tiendas (sin las tiendas repetidas 0, 1 y 11).
    """
    tiendas = pd.read_csv(carpeta_raw / "shops.csv")
    tiendas = tiendas[~tiendas["shop_id"].isin(TIENDAS_REPETIDAS)]
    tiendas = tiendas.rename(columns={"shop_name": "nombre"})
    # Ciudad: primera palabra del nombre (sin "!"), como en el notebook 02
    tiendas["ciudad"] = (
        tiendas["nombre"].str.replace("!", "").str.split(" ").str[0]
    )
    tiendas["ciudad_es"] = tiendas["ciudad"].map(CIUDADES_ES)
    tiendas["tienda_online"] = (
        tiendas["shop_id"].isin(TIENDAS_ONLINE).astype(int)
    )
    return tiendas


def crear_categorias(carpeta_raw: Path) -> pd.DataFrame:
    """Arma el catálogo de categorías con su grupo en ruso y español.

    Args:
        carpeta_raw: Carpeta con los archivos de Kaggle.

    Returns:
        Catálogo de categorías.
    """
    categorias = pd.read_csv(carpeta_raw / "item_categories.csv")
    categorias = categorias.rename(
        columns={"item_category_name": "nombre"}
    )
    # Grupo: lo que va antes del " - " en el nombre, como en el notebook 02
    categorias["grupo"] = (
        categorias["nombre"].str.split(" - ").str[0].str.strip()
    )
    categorias["grupo_es"] = categorias["grupo"].map(GRUPOS_ES)
    return categorias


def crear_productos(
    carpeta_raw: Path, mensual: pd.DataFrame
) -> pd.DataFrame:
    """Arma el catálogo de productos que se pueden predecir.

    Incluye los productos con ventas en la historia y los de test.csv.

    Args:
        carpeta_raw: Carpeta con los archivos de Kaggle.
        mensual: Ventas por mes, tienda y producto.

    Returns:
        Catálogo con nombre, categoría y mes de la primera venta.
    """
    productos = pd.read_csv(carpeta_raw / "items.csv")
    productos = productos.rename(columns={"item_name": "nombre"})
    test = pd.read_csv(carpeta_raw / "test.csv")

    primera_venta = mensual.groupby("item_id")["date_block_num"].min()
    productos["primera_venta"] = productos["item_id"].map(primera_venta)

    vendidos = productos["primera_venta"].notna()
    en_test = productos["item_id"].isin(test["item_id"])
    return productos[vendidos | en_test]


def main() -> None:
    """Genera todos los archivos de la carpeta data/."""
    if len(sys.argv) < 2:
        print("Uso: python preparar_datos.py ruta/a/la/carpeta/raw")
        sys.exit(1)
    carpeta_raw = Path(sys.argv[1])
    CARPETA_DATOS.mkdir(exist_ok=True)

    ventas = cargar_ventas(carpeta_raw)
    mensual = crear_ventas_mensuales(ventas)
    promedio_tienda, promedio_producto = crear_promedios(mensual)

    mensual.to_parquet(CARPETA_DATOS / "ventas_mensuales.parquet")
    promedio_tienda.to_parquet(CARPETA_DATOS / "promedio_tienda.parquet")
    promedio_producto.to_parquet(
        CARPETA_DATOS / "promedio_producto.parquet"
    )
    crear_tiendas(carpeta_raw).to_csv(
        CARPETA_DATOS / "tiendas.csv", index=False
    )
    crear_categorias(carpeta_raw).to_csv(
        CARPETA_DATOS / "categorias.csv", index=False
    )
    crear_productos(carpeta_raw, mensual).to_parquet(
        CARPETA_DATOS / "productos.parquet"
    )

    for archivo in sorted(CARPETA_DATOS.iterdir()):
        tamano = archivo.stat().st_size / 1024**2
        print(f"{archivo.name}: {tamano:.1f} MB")


if __name__ == "__main__":
    main()
