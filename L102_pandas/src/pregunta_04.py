import os

import pandas as pd


def _leer_tabla(nombre):
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", nombre)
    return pd.read_csv(ruta, sep="\t")


def pregunta_04():
    """
    Usando `data/tbl0.tsv`, calcule el promedio de la columna `c2` para cada
    categoría de la columna `c1`. Retorne una Serie de Pandas cuyo índice son
    las categorías, en orden alfabético, y cuyos valores son los promedios.

    Ejemplo del formato de la respuesta:

        c1
        A    4.6250
        B    5.1429
        C    5.4000
        ...
    """
    tbl0 = _leer_tabla("tbl0.tsv")
    return tbl0.groupby("c1")["c2"].mean()
