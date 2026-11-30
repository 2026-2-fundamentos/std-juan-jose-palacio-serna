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


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """
    sumas = {}
    for fila in _leer_filas():
        letra = fila[0]
        sumas[letra] = sumas.get(letra, 0) + int(fila[1])

    return sorted(sumas.items())