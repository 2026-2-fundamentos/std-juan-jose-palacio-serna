import os

import matplotlib
import pandas as pd

matplotlib.use("Agg")  # guarda la figura sin necesitar una ventana

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import PercentFormatter  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..")


def _leer_ventas():
    ruta = os.path.join(BASE, "data", "sales.csv.gz")
    df = pd.read_csv(ruta, usecols=["CustomerID", "OrderDate"])
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    return df


def _tabla_retencion(df):
    primera_compra = df.groupby("CustomerID")["OrderDate"].transform("min")
    meses = (df["OrderDate"].dt.year - primera_compra.dt.year) * 12 + (
        df["OrderDate"].dt.month - primera_compra.dt.month
    )
    df = df.assign(
        cohort_month=primera_compra.dt.strftime("%Y-%m"), period_index=meses
    )

    # groupby ordena por cohorte y período
    tabla = df.groupby(["cohort_month", "period_index"], as_index=False).agg(
        active_customers=("CustomerID", "nunique")
    )

    inicio = tabla[tabla["period_index"] == 0]
    tamanos = inicio.set_index("cohort_month")["active_customers"]
    tabla["cohort_size"] = tabla["cohort_month"].map(tamanos)
    tabla["retention_rate"] = tabla["active_customers"] / tabla["cohort_size"]
    return tabla


def _guardar_mapa(tabla, ruta):
    # los períodos que no se pueden observar quedan como NaN, no como cero
    matriz = tabla.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    # el período 0 siempre es 100 %, así que la escala se ajusta a los demás
    maximo = tabla.loc[tabla["period_index"] > 0, "retention_rate"].max()

    figura, ejes = plt.subplots(figsize=(10, 6))
    imagen = ejes.imshow(matriz, cmap="Blues", aspect="auto", vmin=0, vmax=maximo)

    ejes.set_xticks(range(len(matriz.columns)), labels=matriz.columns)
    ejes.set_yticks(range(len(matriz.index)), labels=matriz.index)
    ejes.set_xlabel("Meses desde la primera compra")
    ejes.set_ylabel("Cohorte (mes de la primera compra)")
    ejes.set_title("Retención de clientes por cohorte")

    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            valor = matriz.iloc[i, j]
            if pd.notna(valor):
                color = "white" if valor > 0.6 * maximo else "black"
                ejes.text(j, i, f"{valor:.0%}", ha="center", va="center", color=color)

    barra = figura.colorbar(imagen, ax=ejes, extend="max")
    barra.ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
    barra.set_label("Tasa de retención")

    figura.tight_layout()
    figura.savefig(ruta, dpi=150)
    plt.close(figura)


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """
    tabla = _tabla_retencion(_leer_ventas())

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    tabla.to_csv(os.path.join(salida, "cohort_retention.csv"), index=False)
    _guardar_mapa(tabla, os.path.join(salida, "cohort_retention_heatmap.png"))

    return tabla
