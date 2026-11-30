import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")


def _leer_division(division):
    ruta_division = os.path.join(BASE, "data", division)

    filas = []
    for sentimiento in sorted(os.listdir(ruta_division)):
        ruta_sentimiento = os.path.join(ruta_division, sentimiento)
        if not os.path.isdir(ruta_sentimiento):
            continue

        for archivo in sorted(os.listdir(ruta_sentimiento)):
            if not archivo.endswith(".txt"):
                continue
            # los textos tienen caracteres especiales, por eso se fija utf-8
            with open(os.path.join(ruta_sentimiento, archivo), encoding="utf-8") as f:
                filas.append({"phrase": f.read().strip(), "target": sentimiento})

    return pd.DataFrame(filas, columns=["phrase", "target"])


def pregunta_01():
    """
    Las frases de este laboratorio no están en una tabla, sino en miles de
    archivos de texto organizados en carpetas. Dentro de `data/` hay dos
    carpetas, `train/` y `test/`, y cada una contiene las carpetas
    `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
    frase, y la carpeta donde se encuentra indica su sentimiento.

    Su tarea es construir un dataset para cada división y guardarlo en:

    - `submission/train_dataset.csv`
    - `submission/test_dataset.csv`

    Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
    y `target`, con el nombre de la carpeta de sentimiento (`negative`,
    `neutral` o `positive`). Recorra las carpetas y los archivos en orden
    alfabético, de modo que el resultado sea siempre el mismo. No guarde el
    índice de Pandas en el CSV.

    Ejemplo del formato de cada archivo:

        phrase,target
        "The real estate company posted a net loss ...",negative
        ...
        "Cardona slowed her vehicle , turned around ...",neutral
        ...
    """
    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)

    for division in ["train", "test"]:
        ruta = os.path.join(salida, f"{division}_dataset.csv")
        _leer_division(division).to_csv(ruta, index=False, encoding="utf-8")
