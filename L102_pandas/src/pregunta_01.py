import os

import pandas as pd


def _leer_tabla(nombre):
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", nombre)
    return pd.read_csv(ruta, sep="\t")


def pregunta_01():
    """
    ¿Cuántos registros tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
    como un número entero.

    Ejemplo del formato de la respuesta:

        40
    """
    return len(_leer_tabla("tbl0.tsv"))
