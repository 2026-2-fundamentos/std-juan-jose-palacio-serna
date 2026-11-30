import os

import pandas as pd


def _leer_tabla(nombre):
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", nombre)
    return pd.read_csv(ruta, sep="\t")


def pregunta_06():
    """
    Usando `data/tbl1.tsv`, obtenga los valores distintos de la columna `c4`,
    conviértalos a mayúsculas y retórnelos como una lista ordenada
    alfabéticamente.

    Ejemplo del formato de la respuesta:

        ["A", "B", "C", "D", "E", "F", "G"]
    """
    tbl1 = _leer_tabla("tbl1.tsv")
    return sorted(tbl1["c4"].str.upper().unique())
