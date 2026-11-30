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


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """
    conteo = {}
    for fila in _leer_filas():
        for par in fila[4].split(","):
            clave = par.split(":")[0]
            conteo[clave] = conteo.get(clave, 0) + 1

    return dict(sorted(conteo.items()))
