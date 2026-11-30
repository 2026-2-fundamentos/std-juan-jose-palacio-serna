import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

HORA = "scheduled_departure_hour"
AEROLINEA = "reporting_airline"
OPERADOS = "operated_flights"
DEMORADOS = "delayed_departure_15_flights"

MINIMO_VUELOS = 100_000


def _leer_vuelos():
    ruta = os.path.join(BASE, "data", "flights_by_carrier_day_hour.csv.gz")
    return pd.read_csv(ruta, usecols=[HORA, AEROLINEA, OPERADOS, DEMORADOS])


def _tasas_por_hora(df):
    horas = df.groupby(HORA, as_index=False)[[OPERADOS, DEMORADOS]].sum()
    # los vuelos vienen como decimales (17.0), pero son conteos
    horas = horas.astype({OPERADOS: int, DEMORADOS: int})
    horas["delay_rate"] = horas[DEMORADOS] / horas[OPERADOS]
    return horas.sort_values(HORA).reset_index(drop=True)


def _posicion(serie):
    # 1 es la peor aerolínea, es decir, la de mayor valor
    return serie.rank(ascending=False, method="min").astype(int)


def _ranking_aerolineas(df, horas):
    # la tasa nacional de cada hora se asigna a cada fila según su hora
    tasa_nacional = df[HORA].map(horas.set_index(HORA)["delay_rate"])
    df = df.assign(expected_delayed_flights=df[OPERADOS] * tasa_nacional)

    aerolineas = df.groupby(AEROLINEA, as_index=False)[
        [OPERADOS, DEMORADOS, "expected_delayed_flights"]
    ].sum()
    aerolineas = aerolineas.astype({OPERADOS: int, DEMORADOS: int})

    # se filtra al final: la tasa nacional usa los vuelos de todas las aerolíneas
    aerolineas = aerolineas[aerolineas[OPERADOS] >= MINIMO_VUELOS].copy()

    aerolineas["delay_rate"] = aerolineas[DEMORADOS] / aerolineas[OPERADOS]
    aerolineas["observed_to_expected_ratio"] = (
        aerolineas[DEMORADOS] / aerolineas["expected_delayed_flights"]
    )
    aerolineas["crude_rank"] = _posicion(aerolineas["delay_rate"])
    aerolineas["adjusted_rank"] = _posicion(aerolineas["observed_to_expected_ratio"])

    columnas = [
        AEROLINEA,
        OPERADOS,
        DEMORADOS,
        "delay_rate",
        "expected_delayed_flights",
        "observed_to_expected_ratio",
        "crude_rank",
        "adjusted_rank",
    ]
    return aerolineas.sort_values("adjusted_rank")[columnas].reset_index(drop=True)


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Una autoridad aeronáutica publica cada año un ranking de aerolíneas según
    su tasa de demora, y algunas aerolíneas se quejan de que es injusto: las
    demoras se acumulan a lo largo del día, de modo que una aerolínea con
    muchos vuelos en la tarde y la noche parece peor aunque opere igual de
    bien que las demás. Su tarea es construir un ranking que tenga en cuenta
    la mezcla de horarios de cada aerolínea.

    El archivo `data/flights_by_carrier_day_hour.csv.gz` tiene los vuelos
    nacionales entre 2006 y 2008, agregados por año, mes, día de la semana,
    hora programada de salida (`scheduled_departure_hour`) y aerolínea
    (`reporting_airline`). Use las columnas `operated_flights` (vuelos
    operados) y `delayed_departure_15_flights` (vuelos que salieron con 15
    minutos o más de demora).

    Siga estos pasos:

    1. Calcule la tasa nacional de demora de cada hora programada de salida:
       vuelos demorados sobre vuelos operados, con todas las aerolíneas
       juntas.
    2. Para cada aerolínea, calcule las demoras esperadas: en cada hora,
       multiplique sus vuelos operados por la tasa nacional de esa hora, y
       sume sobre todas las horas. Son las demoras que tendría si en cada hora
       se comportara como el promedio nacional.
    3. Divida las demoras observadas entre las esperadas. Un valor mayor que 1
       significa que la aerolínea se demora más de lo que explican sus
       horarios.

    Genere dos archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `hourly_delay_rates.csv`, con una fila por hora, de 0 a 23:
       `scheduled_departure_hour`, `operated_flights`,
       `delayed_departure_15_flights` y `delay_rate`.

    2. `carrier_adjusted_delays.csv`, con una fila por aerolínea:
       `reporting_airline`, `operated_flights`,
       `delayed_departure_15_flights`, `delay_rate` (la tasa sin ajustar),
       `expected_delayed_flights`, `observed_to_expected_ratio`, `crude_rank`
       y `adjusted_rank`. Incluya solamente aerolíneas con al menos 100 000
       vuelos operados. `crude_rank` es la posición según `delay_rate` y
       `adjusted_rank` la posición según `observed_to_expected_ratio`; en
       ambos, 1 es la peor aerolínea. Ordene la tabla por `adjusted_rank`.

    Compare los dos rankings: las aerolíneas que cambian de posición son las
    que el ranking sin ajustar juzga mal por sus horarios.

    La función también debe retornar las dos tablas, en el mismo orden.

    Ejemplo del formato de `carrier_adjusted_delays.csv`:

        reporting_airline,operated_flights,...,crude_rank,adjusted_rank
        EV,819223,...,1,1
        ...
    """
    df = _leer_vuelos()

    horas = _tasas_por_hora(df)
    aerolineas = _ranking_aerolineas(df, horas)

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    horas.to_csv(os.path.join(salida, "hourly_delay_rates.csv"), index=False)
    aerolineas.to_csv(os.path.join(salida, "carrier_adjusted_delays.csv"), index=False)

    return horas, aerolineas
