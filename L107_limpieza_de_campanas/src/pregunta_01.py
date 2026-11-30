import glob
import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

MESES = {
    "jan": "01",
    "feb": "02",
    "mar": "03",
    "apr": "04",
    "may": "05",
    "jun": "06",
    "jul": "07",
    "aug": "08",
    "sep": "09",
    "oct": "10",
    "nov": "11",
    "dec": "12",
}


def _leer_archivos():
    patron = os.path.join(BASE, "data", "bank-marketing-campaing-*.csv.gz")
    # pandas reconoce la compresión por la extensión .gz
    tablas = [pd.read_csv(ruta) for ruta in sorted(glob.glob(patron))]
    return pd.concat(tablas, ignore_index=True)


def _binaria(serie, valor):
    return (serie == valor).astype(int)


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """
    df = _leer_archivos()

    df["job"] = (
        df["job"].str.replace(".", "", regex=False).str.replace("-", "_", regex=False)
    )

    educacion = df["education"].str.replace(".", "_", regex=False)
    df["education"] = educacion.mask(educacion == "unknown")

    df["credit_default"] = _binaria(df["credit_default"], "yes")
    df["mortgage"] = _binaria(df["mortgage"], "yes")
    df["previous_outcome"] = _binaria(df["previous_outcome"], "success")
    df["campaign_outcome"] = _binaria(df["campaign_outcome"], "yes")

    mes = df["month"].str.lower().map(MESES)
    dia = df["day"].astype(str).str.zfill(2)
    df["last_contact_date"] = "2022-" + mes + "-" + dia

    client = df[
        [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage",
        ]
    ]
    campaign = df[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date",
        ]
    ]
    economics = df[["client_id", "cons_price_idx", "euribor_three_months"]]

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    client.to_csv(os.path.join(salida, "client.csv"), index=False)
    campaign.to_csv(os.path.join(salida, "campaign.csv"), index=False)
    economics.to_csv(os.path.join(salida, "economics.csv"), index=False)

    return client, campaign, economics
