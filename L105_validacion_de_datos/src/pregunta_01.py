import json
import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]


def _normalizar_encabezado(nombre):
    return nombre.replace(chr(0xFEFF), "").strip().lower().replace(" ", "_")


def _leer_ventas():
    ruta = os.path.join(BASE, "data", "ventas.csv.gz")
    # todo se lee como texto y sin convertir a NaN, para no modificar los valores
    df = pd.read_csv(ruta, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [_normalizar_encabezado(nombre) for nombre in df.columns]
    return df


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """
    df = _leer_ventas()
    columnas = set(df.columns)
    requeridas = set(COLUMNAS_REQUERIDAS)

    faltantes = {
        columna: int(df[columna].str.strip().isin(["", "N/A"]).sum())
        for columna in df.columns
    }

    emails_validos = df["contact_email"].str.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s.]+")

    # los valores faltantes no son numéricos, así que quedan como NaN y se quitan
    unidades = pd.to_numeric(df["units"], errors="coerce").dropna()
    unidades_invalidas = (unidades <= 0) | (unidades % 1 != 0)

    reporte = {
        "row_count": len(df),
        "column_count": len(df.columns),
        "missing_required_columns": sorted(requeridas - columnas),
        "unexpected_columns": sorted(columnas - requeridas),
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            df["supplier_id"].duplicated(keep=False).sum()
        ),
        "missing_value_count_by_column": faltantes,
        "invalid_email_count": int((~emails_validos).sum()),
        "invalid_unit_count": int(unidades_invalidas.sum()),
        "country_values": sorted(df["country"].unique()),
    }

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    ruta = os.path.join(salida, "data_quality_report.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    return reporte
