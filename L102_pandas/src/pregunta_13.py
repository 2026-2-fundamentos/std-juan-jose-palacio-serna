import os

import pandas as pd


def _leer_tabla(nombre):
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", nombre)
    return pd.read_csv(ruta, sep="\t")


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """
    tbl0 = _leer_tabla("tbl0.tsv")
    tbl2 = _leer_tabla("tbl2.tsv")
    union = pd.merge(tbl0, tbl2, on="c0")
    return union.groupby("c1")["c5b"].sum()
