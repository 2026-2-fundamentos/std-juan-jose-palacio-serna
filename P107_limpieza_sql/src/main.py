import csv
import sqlite3
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
DATABASE_FILE = ACTIVITY_DIR / "temp" / "ventas.db"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"

COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]

# Paso 1: quitar espacios y convertir las celdas vacías o con N/A en NULL.
TRIMMED_SQL = """
CREATE TABLE trimmed_sales AS
SELECT
    row_id,
    TRIM(supplier_id) AS supplier_id,
    -- dos reemplazos bastan para dejar un solo espacio entre palabras
    REPLACE(REPLACE(TRIM(supplier), '  ', ' '), '  ', ' ') AS supplier,
    TRIM(country) AS country,
    TRIM(city) AS city,
    TRIM(purchase_date) AS purchase_date,
    NULLIF(NULLIF(TRIM(amount), ''), 'N/A') AS amount,
    NULLIF(NULLIF(TRIM(discount), ''), 'N/A') AS discount,
    NULLIF(NULLIF(LOWER(TRIM(weight)), ''), 'n/a') AS weight,
    NULLIF(NULLIF(TRIM(units), ''), 'N/A') AS units,
    REPLACE(REPLACE(TRIM(unit_price), '$', ''), ',', '') AS unit_price,
    TRIM(contact_email) AS contact_email
FROM raw_sales;
"""

# Paso 2: unificar los valores de cada columna.
CLEAN_SQL = """
CREATE TABLE clean_sales AS
SELECT
    row_id,
    supplier_id,

    -- LOWER de SQLite solo cambia letras sin tilde; por eso aparece 'postobÓn'
    CASE LOWER(supplier)
        WHEN 'abb colombia ltda.' THEN 'ABB Colombia Ltda.'
        WHEN 'amazon web services colombia' THEN 'Amazon Web Services Colombia'
        WHEN 'bancolombia s.a.' THEN 'Bancolombia S.A.'
        WHEN 'cementos argos s.a.' THEN 'Cementos Argos S.A.'
        WHEN 'cementos argos sa' THEN 'Cementos Argos S.A.'
        WHEN 'corona s.a.s.' THEN 'Corona S.A.S.'
        WHEN 'corona sas' THEN 'Corona S.A.S.'
        WHEN 'ecopetrol s.a.' THEN 'Ecopetrol S.A.'
        WHEN 'google colombia ltda.' THEN 'Google Colombia Ltda.'
        WHEN 'ibm colombia s.a.s.' THEN 'IBM Colombia S.A.S.'
        WHEN 'ibm colombia sas.' THEN 'IBM Colombia S.A.S.'
        WHEN 'microsoft colombia inc.' THEN 'Microsoft Colombia Inc.'
        WHEN 'nutresa s.a.' THEN 'Nutresa S.A.'
        WHEN 'nutresa sa' THEN 'Nutresa S.A.'
        WHEN 'oracle colombia ltda.' THEN 'Oracle Colombia Ltda.'
        WHEN 'postobÓn s.a.' THEN 'Postobon S.A.'
        WHEN 'postobon s.a.' THEN 'Postobon S.A.'
        WHEN 'sap colombia s.a.s.' THEN 'SAP Colombia S.A.S.'
        WHEN 'sap colombia sas' THEN 'SAP Colombia S.A.S.'
        WHEN 'siemens s.a.s.' THEN 'Siemens S.A.S.'
        ELSE supplier
    END AS supplier,

    CASE
        WHEN LOWER(country) IN ('co', 'col', 'colombia') THEN 'COL'
        ELSE country
    END AS country,

    CASE
        WHEN city IN ('bogotá', 'Bogotá', 'BOGOTÁ') THEN 'Bogotá'
        WHEN city IN ('medellín', 'Medellín', 'MEDELLÍN', 'Medellin') THEN 'Medellín'
        ELSE city
    END AS city,

    CASE
        -- AAAA-MM-DD y AAAA/MM/DD
        WHEN purchase_date GLOB '[0-9][0-9][0-9][0-9][-/][0-9][0-9][-/][0-9][0-9]'
            THEN SUBSTR(purchase_date, 1, 4) || '-' ||
                 SUBSTR(purchase_date, 6, 2) || '-' ||
                 SUBSTR(purchase_date, 9, 2)
        -- DD-MM-AA
        WHEN purchase_date GLOB '[0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
            THEN '20' || SUBSTR(purchase_date, 7, 2) || '-' ||
                 SUBSTR(purchase_date, 4, 2) || '-' ||
                 SUBSTR(purchase_date, 1, 2)
        -- MM/DD/AAAA: solo es seguro cuando el valor del medio es mayor que 12
        WHEN purchase_date GLOB '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'
             AND CAST(SUBSTR(purchase_date, 4, 2) AS INTEGER) > 12
            THEN SUBSTR(purchase_date, 7, 4) || '-' ||
                 SUBSTR(purchase_date, 1, 2) || '-' ||
                 SUBSTR(purchase_date, 4, 2)
        -- DD/MM/AAAA y DD.MM.AAAA
        WHEN purchase_date GLOB '[0-9][0-9][./][0-9][0-9][./][0-9][0-9][0-9][0-9]'
            THEN SUBSTR(purchase_date, 7, 4) || '-' ||
                 SUBSTR(purchase_date, 4, 2) || '-' ||
                 SUBSTR(purchase_date, 1, 2)
        ELSE purchase_date
    END AS purchase_date,

    CASE
        -- 250.00K -> 250000
        WHEN UPPER(amount) LIKE '%K'
            THEN CAST(ROUND(CAST(amount AS REAL) * 1000) AS INTEGER)
        -- $480,000 / COP 980,000 / 1.250.000
        ELSE CAST(
            REPLACE(REPLACE(REPLACE(REPLACE(
                amount, 'COP', ''), '$', ''), ',', ''), '.', '')
            AS INTEGER)
    END AS amount,

    CASE
        -- 20% y 20 son lo mismo que 0.2
        WHEN discount LIKE '%\\%' ESCAPE '\\' THEN CAST(discount AS REAL) / 100
        WHEN CAST(discount AS REAL) > 1 THEN CAST(discount AS REAL) / 100
        ELSE CAST(discount AS REAL)
    END AS discount,

    CASE
        -- todo queda en kilogramos; sin unidad se asume que ya lo está
        WHEN weight LIKE '%ton' THEN CAST(REPLACE(weight, ',', '.') AS REAL) * 1000
        WHEN weight LIKE '%kg' THEN CAST(REPLACE(weight, ',', '.') AS REAL)
        WHEN weight LIKE '%g' THEN CAST(REPLACE(weight, ',', '.') AS REAL) / 1000
        ELSE CAST(REPLACE(weight, ',', '.') AS REAL)
    END AS weight,

    CAST(units AS INTEGER) AS units,

    -- el último punto separa los decimales; los anteriores son de miles
    CAST(
        REPLACE(SUBSTR(unit_price, 1, LENGTH(unit_price) - 3), '.', '') ||
        SUBSTR(unit_price, -3)
        AS REAL) AS unit_price,

    contact_email
FROM trimmed_sales;
"""


def load_raw_sales(connection):
    # todo se carga como texto; los nombres limpios reemplazan el encabezado
    with open(INPUT_FILE, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file))[1:]

    definitions = ", ".join(f"{column} TEXT" for column in COLUMNS)
    connection.execute(
        f"CREATE TABLE raw_sales (row_id INTEGER PRIMARY KEY, {definitions})"
    )

    names = ", ".join(COLUMNS)
    placeholders = ", ".join("?" for _ in COLUMNS)
    connection.executemany(
        f"INSERT INTO raw_sales ({names}) VALUES ({placeholders})", rows
    )


def save_clean_sales(connection):
    names = ", ".join(COLUMNS)
    rows = connection.execute(f"SELECT {names} FROM clean_sales ORDER BY row_id")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows)


def main():
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)

    for table in ["raw_sales", "trimmed_sales", "clean_sales"]:
        connection.execute(f"DROP TABLE IF EXISTS {table}")

    load_raw_sales(connection)
    connection.execute(TRIMMED_SQL)
    connection.execute(CLEAN_SQL)
    connection.commit()

    save_clean_sales(connection)
    connection.close()


if __name__ == "__main__":
    main()
