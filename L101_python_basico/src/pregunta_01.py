import csv
import gzip
import os


def pregunta_01():
    """
    Calcule la suma de los valores de la segunda columna (`value`) del
    archivo `data/data.csv.gz` y retorne el resultado como un número entero.

    Ejemplo del formato de la respuesta:

        214
    """
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", "data.csv.gz")

    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        contenido = f.read().splitlines()

    sep = "\t" if "\t" in contenido[0] else ","
    total = 0
    for fila in csv.reader(contenido, delimiter=sep):
        try:
            total += int(fila[1])
        except (ValueError, IndexError):
            continue  # se salta el encabezado o filas vacías

    return total