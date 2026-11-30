import csv
import gzip
import os


def _leer_filas():
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", "data.csv.gz")
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        contenido = f.read().splitlines()

    sep = "\t" if "\t" in contenido[0] else ","
    filas = [fila for fila in csv.reader(contenido, delimiter=sep) if fila]

    # si la primera fila es encabezado (la segunda columna no es número), se quita
    try:
        int(filas[0][1])
    except ValueError:
        filas = filas[1:]
    return filas


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """
    conteo = {}
    for fila in _leer_filas():
        letra = fila[0]
        conteo[letra] = conteo.get(letra, 0) + 1

    return sorted(conteo.items())