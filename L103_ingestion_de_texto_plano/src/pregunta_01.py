import os
import re

import pandas as pd


def _leer_lineas():
    ruta = os.path.join(os.path.dirname(__file__), "..", "data", "clusters_report.txt")
    with open(ruta, encoding="utf-8") as f:
        return f.read().splitlines()


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """
    # una fila nueva empieza con: cluster, cantidad, porcentaje y palabras clave
    inicio = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s*(.*)$")

    filas = []
    for linea in _leer_lineas():
        coincide = inicio.match(linea)
        if coincide:
            cluster, cantidad, porcentaje, texto = coincide.groups()
            filas.append(
                {
                    "cluster": int(cluster),
                    "cantidad_de_palabras_clave": int(cantidad),
                    "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                    "principales_palabras_clave": texto,
                }
            )
        elif filas:
            # las demás líneas continúan las palabras clave del último clúster
            filas[-1]["principales_palabras_clave"] += " " + linea

    for fila in filas:
        # se quitan los espacios repetidos y el punto final
        texto = " ".join(fila["principales_palabras_clave"].split()).rstrip(".")
        palabras = [palabra.strip() for palabra in texto.split(",")]
        fila["principales_palabras_clave"] = ", ".join(palabras)

    return pd.DataFrame(filas)
