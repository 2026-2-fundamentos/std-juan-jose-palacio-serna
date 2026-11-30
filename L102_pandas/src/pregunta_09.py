import os

import pandas as pd


def _leer_tabla(nombre):
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", nombre)
    return pd.read_csv(ruta, sep="\t")


def pregunta_09():
    """
    Retorne la tabla `data/tbl0.tsv` completa con una columna adicional
    llamada `year`, al final, que contenga el año de la fecha de la columna
    `c3` como un texto de cuatro caracteres.

    Ejemplo del formato de la respuesta:

            c0 c1  c2          c3  year
        0    0  E   1  1999-02-28  1999
        1    1  A   2  1999-10-28  1999
        2    2  B   5  1998-05-02  1998
        ...
    """
    tbl0 = _leer_tabla("tbl0.tsv")
    tbl0["year"] = tbl0["c3"].str[:4]
    return tbl0
