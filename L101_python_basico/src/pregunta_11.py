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


def pregunta_11():
    """
    La cuarta columna (`codes`) contiene letras minúsculas separadas por
    comas. Para cada una de esas letras, sume los valores de la segunda
    columna (`value`) de los registros en los que aparece. Retorne un
    diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"a": 122, "b": 49, "c": 91, ...}
    """
    sumas = {}
    for fila in _leer_filas():
        valor = int(fila[1])
        for letra in fila[3].split(","):
            sumas[letra] = sumas.get(letra, 0) + valor

    return dict(sorted(sumas.items()))
