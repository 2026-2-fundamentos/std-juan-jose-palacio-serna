import os

import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")

RANGOS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def _rango_descuento(descuento):
    if descuento == 0:
        return RANGOS[0]
    if descuento <= 0.05:
        return RANGOS[1]
    if descuento <= 0.10:
        return RANGOS[2]
    return RANGOS[3]


def _leer_pedidos():
    ruta = os.path.join(BASE, "data", "superstore_orders.csv.gz")
    df = pd.read_csv(ruta, sep=";", decimal=",", encoding="utf-8-sig")

    # se redondea para que 0.05 y 0.10 queden exactos al compararlos
    df["discount_band"] = df["Discount"].round(4).map(_rango_descuento)
    df["es_perdida"] = df["Profit"] < 0
    df["perdida"] = -df["Profit"].where(df["es_perdida"], 0)
    return df


def _resumir(df, columnas):
    resumen = df.groupby(columnas, as_index=False).agg(
        lines=("Profit", "size"),
        sales=("Sales", "sum"),
        profit=("Profit", "sum"),
        loss_lines=("es_perdida", "sum"),
        loss_line_rate=("es_perdida", "mean"),
        lost_profit=("perdida", "sum"),
    )
    resumen["profit_margin"] = resumen["profit"] / resumen["sales"]
    return resumen


def _resumen_general(df):
    ventas = df["Sales"].sum()
    utilidad = df["Profit"].sum()
    return pd.DataFrame(
        [
            {
                "lines": len(df),
                "orders": df["Order ID"].nunique(),
                "sales": ventas,
                "profit": utilidad,
                "profit_margin": utilidad / ventas,
                "loss_lines": df["es_perdida"].sum(),
                "loss_line_rate": df["es_perdida"].mean(),
                "lost_profit": df["perdida"].sum(),
            }
        ]
    )


def _resumen_descuentos(df):
    resumen = _resumir(df, ["discount_band"])
    resumen = resumen.sort_values("discount_band", key=lambda s: s.map(RANGOS.index))
    columnas = [
        "discount_band",
        "lines",
        "sales",
        "profit",
        "profit_margin",
        "loss_line_rate",
        "lost_profit",
    ]
    return resumen[columnas].reset_index(drop=True)


def _segmentos_prioritarios(df):
    resumen = _resumir(df, ["Customer Segment", "Product Category"])
    resumen = resumen[resumen["lines"] >= 100]
    resumen = resumen.sort_values("lost_profit", ascending=False).head(5)
    columnas = [
        "Customer Segment",
        "Product Category",
        "lines",
        "sales",
        "profit",
        "profit_margin",
        "lost_profit",
    ]
    return resumen[columnas].reset_index(drop=True)


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """
    df = _leer_pedidos()

    general = _resumen_general(df)
    descuentos = _resumen_descuentos(df)
    segmentos = _segmentos_prioritarios(df)

    salida = os.path.join(BASE, "submission")
    os.makedirs(salida, exist_ok=True)
    general.to_csv(os.path.join(salida, "profitability_summary.csv"), index=False)
    descuentos.to_csv(os.path.join(salida, "discount_summary.csv"), index=False)
    segmentos.to_csv(os.path.join(salida, "priority_segments.csv"), index=False)

    return general, descuentos, segmentos
