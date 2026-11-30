import csv
import gzip
import os
import re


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


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """
    conteo = {}
    for fila in _leer_filas():
        partes = re.split(r"[-/]", fila[2].strip())
        mes = partes[1].zfill(2)  # sirve para 1999-02-28 y para 28/02/1999
        conteo[mes] = conteo.get(mes, 0) + 1

    return sorted(conteo.items())