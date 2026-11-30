import argparse
from pathlib import Path

import pandas as pd


# ==========================================
# RUTAS Y EXTRACCIÓN GENERAL
# ==========================================

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def extract_csv(filename, dtype=None):
    return pd.read_csv(RAW_DIR / filename, dtype=dtype)


def extract_customers():
    return extract_csv(
        "olist_customers_dataset.csv",
        dtype={"customer_zip_code_prefix": str}
    )


def extract_orders():
    return extract_csv("olist_orders_dataset.csv")


def extract_products():
    return extract_csv("olist_products_dataset.csv")


def extract_order_items():
    return extract_csv(
        "olist_order_items_dataset.csv",
        dtype={"price": str, "freight_value": str}
    )


def extract_order_payments():
    return extract_csv(
        "olist_order_payments_dataset.csv",
        dtype={"payment_value": str}
    )


# ==========================================
# FUNCIONES REUTILIZABLES DE PERFILAMIENTO
# ==========================================


def profile_general(df):
    print("\n--- EXPLORACIÓN GENERAL ---")
    print(df.head())
    print("Dimensiones:", df.shape)
    print("Columnas:", df.columns.tolist())
    print("Tipos de datos:")
    print(df.dtypes)

    print("\n--- VALORES NULOS ---")
    print(df.isnull().sum())

    print("\n--- DUPLICADOS ---")
    print("Filas duplicadas:", df.duplicated().sum())


def profile_numeric(df, columns):
    # Conversión temporal: no modifica el DataFrame original.
    numeric = df[columns].apply(pd.to_numeric, errors="coerce")

    print("\n--- ESTADÍSTICAS NUMÉRICAS ---")
    print(numeric.describe().T)
    print("\n--- VALORES NO CONVERTIBLES ---")
    print((df[columns].notna() & numeric.isna()).sum())
    print("\n--- VALORES NEGATIVOS ---")
    print(numeric.lt(0).sum())
    print("\n--- VALORES EN CERO ---")
    print(numeric.eq(0).sum())

    return numeric


def profile_monetary_format(df, columns):
    print("\n--- PRECISIÓN MONETARIA ---")
    for column in columns:
        valid = df[column].astype("string").str.fullmatch(
            r"[0-9]+(?:\.[0-9]{1,2})?", na=False
        )
        print(column, "Valores fuera del formato:", (~valid).sum())


# ==========================================
# PERFILAMIENTO DE CLIENTES
# ==========================================
def profile_customers(df):
    profile_general(df)
    print("Customer ID duplicados:",
          df["customer_id"].duplicated().sum())
    print("Customer Unique ID duplicados:",
          df["customer_unique_id"].duplicated().sum())
    # Análisis de cardinalidad y distribución

    print("\n--- VALORES ÚNICOS POR COLUMNA ---")
    print(df.nunique())
    print("\nTop 5 ciudades:")
    print(df["customer_city"].value_counts().head(5))
    print("\nTop 5 estados:")
    print(df["customer_state"].value_counts().head(5))
    # Validación de formatos

    print("\n--- VALIDACIÓN DE FORMATOS ---")
    print("Códigos de estados:")
    print(df["customer_state"].unique())
    print("\nLongitud de los códigos postales:")
    print(df["customer_zip_code_prefix"].str.len().value_counts())
    print("Prefijos no numéricos:",
          (~df["customer_zip_code_prefix"].astype("string").str.isdigit().fillna(False)).sum())


# ==========================================
# PERFILAMIENTO DE PEDIDOS
# ==========================================
def profile_orders(df):
    profile_general(df)

    print("Order ID duplicados:",
          df["order_id"].duplicated().sum())
    print("Customer ID duplicados:",
          df["customer_id"].duplicated().sum())
    # 4. Análisis de estados

    print("\n--- ESTADOS DE LOS PEDIDOS ---")
    print(df["order_status"].value_counts())
    # 5. Pedidos sin fecha de entrega

    print("\n--- PEDIDOS SIN FECHA DE ENTREGA ---")
    print(
        df[df["order_delivered_customer_date"].isnull()]
        ["order_status"].value_counts()
    )
    # 6. Validación de longitudes

    print("\n--- LONGITUDES ---")
    print("Order ID:")
    print(df["order_id"].str.len().value_counts())
    print("Customer ID:")
    print(df["customer_id"].str.len().value_counts())
    print("Longitud máxima del estado:")
    print(df["order_status"].str.len().max())
    # 7. Análisis de cardinalidad

    print("\n--- VALORES ÚNICOS ---")
    print(df.nunique())
    # 8. Integridad referencial

    print("\n--- INTEGRIDAD REFERENCIAL ---")
    df_customers = extract_customers()
    orders_without_customer = df[
        ~df["customer_id"].isin(df_customers["customer_id"])
    ]
    print("Pedidos sin cliente asociado:",
          len(orders_without_customer))
    # 9. Análisis de fechas

    print("\n--- ANÁLISIS DE FECHAS ---")
    purchase_dates = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce"
    )
    print("Primera compra:", purchase_dates.min())
    print("Última compra:", purchase_dates.max())
    print("Fechas inválidas o ausentes:",
          purchase_dates.isna().sum())
    print("Tipo de dato:", purchase_dates.dtype)
    # 10. Validación de todas las fechas

    print("\n--- VALIDACIÓN DE FECHAS ---")
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
    for column in date_columns:
        dates = pd.to_datetime(
            df[column],
            errors="coerce"
        )
        invalid_dates = (
            df[column].notna() & dates.isna()
        ).sum()
        print(f"{column}: {invalid_dates} fechas inválidas")


# ==========================================
# PERFILAMIENTO DE PRODUCTOS
# ==========================================
def profile_products(df):
    profile_general(df)


    print("\n--- VALIDACIÓN DE IDENTIFICADORES ---")
    print("ID duplicados:", df["product_id"].duplicated().sum())
    print("Longitud de los ID:")
    print(df["product_id"].str.len().value_counts())

    print("\n--- COINCIDENCIA DE VALORES NULOS ---")
    metadata_columns = [
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty"
    ]
    print("Productos con algún dato descriptivo nulo:")
    print(df[metadata_columns].isnull().any(axis=1).sum())
    print("Productos con todos los datos descriptivos nulos:")
    print(df[metadata_columns].isnull().all(axis=1).sum())

    print("\n--- ESTADÍSTICAS NUMÉRICAS ---")
    print(df.describe().T)

    print("\n--- VALORES NEGATIVOS ---")
    numeric_columns = df.select_dtypes(include="number")
    print((numeric_columns < 0).sum())

    print("\n--- VALORES CON DECIMALES ---")
    print((numeric_columns % 1 != 0).where(
        numeric_columns.notna(), False
    ).sum())

    print("\n--- ANÁLISIS DE CATEGORÍAS ---")
    print("Categorías únicas:", df["product_category_name"].nunique())
    print("Longitud máxima:")
    print(df["product_category_name"].str.len().max())
    print("Top 5 categorías:")
    print(df["product_category_name"].value_counts().head(5))


# ==========================================
# PERFILAMIENTO PEDIDO DE ARTICULOS
# ==========================================
def profile_order_items(df):
    profile_general(df)


    print("\n--- VALIDACIÓN DE IDENTIFICADORES ---")
    print("Order Item ID duplicados:", df["order_item_id"].duplicated().sum())
    print("Order ID duplicados:", df["order_id"].duplicated().sum())
    print("Product ID duplicados:", df["product_id"].duplicated().sum())

    print("\n--- CLAVE PRIMARIA COMPUESTA ---")
    print("Duplicados de clave compuesta:",
      df.duplicated(
          subset=["order_id", "order_item_id"]
      ).sum())

    print("\n--- INTEGRIDAD REFERENCIAL ---")
    df_orders = extract_orders()
    df_products = extract_products()
    print("Pedidos sin referencia:",
          (~df["order_id"].isin(
              df_orders["order_id"]
          )).sum())
    print("Productos sin referencia:",
          (~df["product_id"].isin(
              df_products["product_id"]
          )).sum())
    # Perfilamiento avanzado

    print("\n--- LONGITUD DE IDENTIFICADORES ---")
    for column in ["order_id", "product_id", "seller_id"]:
        print(column)
        print(df[column].str.len().value_counts())

    print("\n--- VALIDACIÓN DE FECHAS ---")
    dates = pd.to_datetime(
        df["shipping_limit_date"], errors="coerce"
    )
    print("Fechas inválidas:", dates.isnull().sum())
    print("Fecha mínima:", dates.min())
    print("Fecha máxima:", dates.max())
    profile_numeric(df, ["order_item_id", "price", "freight_value"])
    profile_monetary_format(df, ["price", "freight_value"])


# ==========================================
# PERFILAMIENTO ORDEN DE PAGO
# ==========================================
def profile_order_payments(df):
    profile_general(df)


    print("\n--- VALIDACIÓN DE IDENTIFICADORES ---")
    print("Order ID duplicados:", df["order_id"].duplicated().sum())

    print("\n--- CLAVE PRIMARIA COMPUESTA ---")
    print("Duplicados de clave compuesta:",
          df.duplicated(
              subset=["order_id", "payment_sequential"]
          ).sum())

    print("\n--- INTEGRIDAD REFERENCIAL ---")
    df_orders = extract_orders()
    print("Pagos sin pedido asociado:",
          (~df["order_id"].isin(df_orders["order_id"])).sum())
    # Perfilamiento avanzado

    print("\n--- LONGITUD DE IDENTIFICADORES ---")
    print(df["order_id"].str.len().value_counts())

    print("\n--- MÉTODOS DE PAGO ---")
    print(df["payment_type"].value_counts())

    print("\n--- LONGITUD MÉTODO DE PAGO ---")
    print(df["payment_type"].str.len().max())
    numeric = profile_numeric(df, [
        "payment_sequential", "payment_installments", "payment_value"
    ])

    print("\n--- PAGOS CON CUOTAS EN CERO ---")
    print(df[df["payment_installments"] == 0].to_string(index=False))

    print("\n--- PAGOS CON VALOR EN CERO ---")
    print(df[numeric["payment_value"].eq(0)].to_string(index=False))

    print("\n--- MÉTODOS DE PAGO NO DEFINIDOS ---")
    print(df[df["payment_type"] == "not_defined"].to_string(index=False))

    print("\n--- ESTADO DE PEDIDOS CON PAGOS ATÍPICOS ---")
    anomalies = df[
        (numeric["payment_value"].eq(0)) |
        (df["payment_installments"] == 0) |
        (df["payment_type"] == "not_defined")
    ]
    result = anomalies.merge(
        df_orders[["order_id", "order_status"]],
        on="order_id",
        how="left"
    )
    print(result.to_string(index=False))
    profile_monetary_format(df, ["payment_value"])


# ==========================================
# EJECUCIÓN INDEPENDIENTE
# ==========================================

if __name__ == "__main__":
    datasets = {
        "customers": (extract_customers, profile_customers),
        "orders": (extract_orders, profile_orders),
        "products": (extract_products, profile_products),
        "order_items": (extract_order_items, profile_order_items),
        "order_payments": (extract_order_payments, profile_order_payments)
    }

    parser = argparse.ArgumentParser(description="Perfilamiento de datasets Olist")
    parser.add_argument(
        "dataset", nargs="?", default="order_payments",
        choices=[*datasets, "all"]
    )
    args = parser.parse_args()
    selected = datasets if args.dataset == "all" else [args.dataset]

    for name in selected:
        extract, profile = datasets[name]
        print(f"\n=== {name.upper()} ===")
        profile(extract())


