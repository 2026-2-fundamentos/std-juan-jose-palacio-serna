import os

import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

PLAZO = 15

DIAS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def _dias_habiles(entrada, respuesta):
    # busday_count incluye la fecha inicial y excluye la final; al sumar un día
    # a ambas se excluye la fecha de entrada y se incluye la de respuesta
    un_dia = pd.Timedelta(days=1)
    inicio = (entrada + un_dia).to_numpy().astype("datetime64[D]")
    fin = (respuesta + un_dia).to_numpy().astype("datetime64[D]")
    return np.busday_count(inicio, fin)


def _leer_canal(canal):
    ruta = os.path.join(BASE, "data", f"historical_requests_{canal}.csv.gz")
    df = pd.read_csv(ruta, dtype=str).drop_duplicates()
    df["channel"] = canal
    return df


def _leer_solicitudes():
    df = pd.concat([_leer_canal("letter"), _leer_canal("web")], ignore_index=True)
    df["in_date"] = pd.to_datetime(df["in_date"], format="%Y-%m-%d")
    df["out_date"] = pd.to_datetime(df["out_date"], format="%Y-%m-%d")

    df["year"] = df["in_date"].dt.year
    df["answered"] = df["out_date"].notna()
    df["pending"] = ~df["answered"]
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    # las solicitudes pendientes quedan con NaN, así no entran en las medianas
    respondidas = df["answered"]
    df["business_days"] = np.nan
    df.loc[respondidas, "business_days"] = _dias_habiles(
        df.loc[respondidas, "in_date"], df.loc[respondidas, "out_date"]
    )

    # NaN <= 15 es falso, por lo que una pendiente no cumple el plazo
    df["on_time"] = df["business_days"] <= PLAZO
    return df


def _resumen_canales(df):
    return df.groupby("channel", as_index=False).agg(
        requests=("in_date", "size"),
        answered=("answered", "sum"),
        pending=("pending", "sum"),
        median_business_days=("business_days", "median"),
        on_time_rate=("on_time", "mean"),
    )


def _resumen_anual(df):
    return df.groupby(["year", "channel"], as_index=False).agg(
        requests=("in_date", "size"),
        pending=("pending", "sum"),
        on_time_rate=("on_time", "mean"),
    )


def _resumen_dias(df):
    resumen = df.groupby("day_name").agg(
        requests=("in_date", "size"),
        median_calendar_days=("calendar_days", "median"),
        median_business_days=("business_days", "median"),
    )
    return resumen.reindex(DIAS).reset_index()


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """
    df = _leer_solicitudes()

    canales = _resumen_canales(df)
    anual = _resumen_anual(df)
    dias = _resumen_dias(df)

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    canales.to_csv(os.path.join(salida, "channel_summary.csv"), index=False)
    anual.to_csv(os.path.join(salida, "yearly_summary.csv"), index=False)
    dias.to_csv(os.path.join(salida, "entry_day_summary.csv"), index=False)

    return canales, anual, dias
