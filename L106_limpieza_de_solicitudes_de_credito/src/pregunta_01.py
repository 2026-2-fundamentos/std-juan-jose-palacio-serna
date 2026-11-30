import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

COLUMNAS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]

COLUMNAS_TEXTO = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]


def _limpiar_texto(serie):
    serie = serie.str.lower().str.replace(r"[-_\s]+", " ", regex=True)
    return serie.str.strip()


def _limpiar_fecha(serie):
    # las fechas vienen como DD/MM/AAAA o como AAAA/MM/DD
    fechas = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    otras = pd.to_datetime(serie, format="%Y/%m/%d", errors="coerce")
    return fechas.fillna(otras).dt.strftime("%Y-%m-%d")


def _limpiar_monto(serie):
    # "$ 1,200,000.00" -> 1200000
    return pd.to_numeric(serie.str.replace(r"[$,\s]", "", regex=True))


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """
    ruta = os.path.join(BASE, "data", "solicitudes_de_credito.csv.gz")
    df = pd.read_csv(ruta, sep=";", dtype=str, encoding="utf-8")

    # seleccionar las columnas deja por fuera el índice que no es de los datos
    df = df[COLUMNAS].copy()

    for columna in COLUMNAS_TEXTO:
        df[columna] = _limpiar_texto(df[columna])

    df["fecha_de_beneficio"] = _limpiar_fecha(df["fecha_de_beneficio"])
    df["monto_del_credito"] = _limpiar_monto(df["monto_del_credito"])
    df["estrato"] = pd.to_numeric(df["estrato"])
    # Int64 permite guardar enteros y conservar los faltantes
    df["comuna_ciudadano"] = pd.to_numeric(df["comuna_ciudadano"]).astype("Int64")

    # comuna_ciudadano es la única columna que puede tener faltantes
    obligatorias = [c for c in COLUMNAS if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias)

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)

    # los duplicados se quitan al final, cuando los valores ya están unificados
    df = df.drop_duplicates()

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    ruta = os.path.join(salida, "solicitudes_de_credito.csv")
    df.to_csv(ruta, sep=";", index=False, encoding="utf-8")
