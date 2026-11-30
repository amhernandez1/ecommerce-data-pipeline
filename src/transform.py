import pandas as pd
from decimal import Decimal


# ==========================================
# REGLAS Y FUNCIONES REUTILIZABLES
# ==========================================

VALID_ORDER_STATUSES = [
    "delivered", "shipped", "canceled", "unavailable",
    "invoiced", "processing", "created", "approved"
]

VALID_PAYMENT_TYPES = [
    "credit_card", "boleto", "voucher", "debit_card", "not_defined"
]

MAX_MONEY = Decimal("99999999.99")  # NUMERIC(10,2)
MAX_INTEGER = 2147483647  # INTEGER de PostgreSQL


def validate_required(df, columns, dataset):
    """Comprueba que los campos obligatorios no sean nulos."""
    missing = df[columns].isna().sum()
    invalid = missing[missing > 0]
    if not invalid.empty:
        raise ValueError(f"{dataset}: campos obligatorios nulos: {invalid.to_dict()}")


def validate_unique(df, columns, dataset):
    """Comprueba claves simples, compuestas y restricciones UNIQUE."""
    if df.duplicated(subset=columns).any():
        raise ValueError(f"{dataset}: valores duplicados en {columns}")


def validate_length(df, column, length, dataset, exact=True):
    """Comprueba longitud exacta o máxima; admite nulos opcionales."""
    lengths = df[column].dropna().str.len()
    invalid = lengths.ne(length) if exact else lengths.gt(length)
    if invalid.any():
        rule = "exacta" if exact else "máxima"
        raise ValueError(f"{dataset}: {column} incumple longitud {rule} de {length}")


def validate_allowed(df, column, allowed, dataset):
    """Comprueba que una categoría pertenezca a los valores permitidos."""
    if not df[column].isin(allowed).all():
        raise ValueError(f"{dataset}: valores no permitidos en {column}")


def validate_reference(df, column, parent, parent_column, dataset):
    """Comprueba que cada referencia exista en el dataset padre."""
    if not df[column].isin(parent[parent_column]).all():
        raise ValueError(f"{dataset}: referencias inexistentes en {column}")


def validate_integer_range(df, column, dataset, minimum=0):
    """Comprueba el rango de un entero; conserva nulos opcionales."""
    values = df[column].dropna()
    if values.lt(minimum).any() or values.gt(MAX_INTEGER).any():
        raise ValueError(f"{dataset}: {column} fuera del rango [{minimum}, {MAX_INTEGER}]")


def transform_dates(df, columns, dataset):
    """Convierte fechas; rechaza textos inválidos, conserva fechas ausentes."""
    for column in columns:
        try:
            dates = pd.to_datetime(df[column], errors="raise")
        except (ValueError, TypeError, OverflowError) as error:
            raise ValueError(f"{dataset}: fecha inválida en {column}") from error
        if (df[column].notna() & dates.isna()).any():
            raise ValueError(f"{dataset}: fecha inválida en {column}")
        df[column] = dates


def transform_money(df, columns, dataset):
    """Convierte texto a Decimal sin redondear ni pasar por float."""
    for column in columns:
        values = df[column].astype("string")
        if not values.str.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", na=False).all():
            raise ValueError(f"{dataset}: formato monetario incorrecto en {column}")
        decimals = values.map(Decimal)
        if decimals.gt(MAX_MONEY).any():
            raise ValueError(f"{dataset}: {column} excede NUMERIC(10,2)")
        df[column] = decimals
    print("Precisión monetaria correcta")


# ==========================================
# TRANSFORMACIÓN DE CLIENTES
# ==========================================


def transform_customers(df):
    df = df.copy()
    dataset = "Customers"
    columns = [
        "customer_id", "customer_unique_id", "customer_zip_code_prefix",
        "customer_city", "customer_state"
    ]
    validate_required(df, list(df.columns), dataset)
    df = df.astype({column: "string" for column in columns})

    validate_unique(df, ["customer_id"], dataset)
    validate_length(df, "customer_id", 32, dataset)
    validate_length(df, "customer_unique_id", 32, dataset)
    validate_length(df, "customer_zip_code_prefix", 5, dataset)
    validate_length(df, "customer_city", 100, dataset, exact=False)
    validate_length(df, "customer_state", 2, dataset)

    if not df["customer_zip_code_prefix"].str.isdigit().all():
        raise ValueError("Customers: códigos postales no numéricos")

    print("Transformación y validación exitosas")
    print(f"Registros validados: {len(df)}")
    return df


# ==========================================
# TRANSFORMACIÓN DE PEDIDOS
# ==========================================


def transform_orders(df, df_customers):
    df = df.copy()
    dataset = "Orders"
    required_columns = [
        "order_id", "customer_id", "order_status",
        "order_purchase_timestamp", "order_estimated_delivery_date"
    ]
    validate_required(df, required_columns, dataset)
    df = df.astype({
        "order_id": "string", "customer_id": "string", "order_status": "string"
    })
    date_columns = [
        "order_purchase_timestamp", "order_approved_at",
        "order_delivered_carrier_date", "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
    transform_dates(df, date_columns, dataset)
    validate_required(df, required_columns, dataset)

    validate_unique(df, ["order_id"], dataset)
    validate_unique(df, ["customer_id"], dataset)
    validate_length(df, "order_id", 32, dataset)
    validate_length(df, "customer_id", 32, dataset)
    validate_length(df, "order_status", 30, dataset, exact=False)
    validate_allowed(df, "order_status", VALID_ORDER_STATUSES, dataset)
    validate_reference(df, "customer_id", df_customers, "customer_id", dataset)

    print("Integridad referencial correcta")
    print(f"Pedidos validados: {len(df)}")
    print("Transformación de pedidos exitosa")
    print(df.dtypes)
    return df


# ==========================================
# TRANSFORMACIÓN DE PRODUCTOS
# ==========================================


def transform_products(df):
    df = df.copy()
    dataset = "Products"
    validate_required(df, ["product_id"], dataset)
    df = df.astype({"product_id": "string", "product_category_name": "string"})
    numeric_columns = [
        "product_name_lenght", "product_description_lenght", "product_photos_qty",
        "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"
    ]
    for column in numeric_columns:
        df[column] = df[column].astype("Int64")
        validate_integer_range(df, column, dataset)

    validate_unique(df, ["product_id"], dataset)
    validate_length(df, "product_id", 32, dataset)
    validate_length(df, "product_category_name", 100, dataset, exact=False)

    print("Validación de productos exitosa")
    print(f"Productos validados: {len(df)}")
    print("\n--- TRANSFORMACIÓN DE PRODUCTOS ---")
    print(df.dtypes)
    return df


# ==========================================
# TRANSFORMACIÓN DE ARTÍCULOS
# ==========================================


def transform_order_items(df, df_orders, df_products):
    df = df.copy()
    dataset = "Order Items"
    validate_required(df, list(df.columns), dataset)
    df = df.astype({
        "order_id": "string", "order_item_id": "Int64",
        "product_id": "string", "seller_id": "string"
    })
    transform_dates(df, ["shipping_limit_date"], dataset)
    validate_required(df, ["shipping_limit_date"], dataset)
    transform_money(df, ["price", "freight_value"], dataset)

    validate_unique(df, ["order_id", "order_item_id"], dataset)
    for column in ["order_id", "product_id", "seller_id"]:
        validate_length(df, column, 32, dataset)
    validate_integer_range(df, "order_item_id", dataset, minimum=1)
    validate_reference(df, "order_id", df_orders, "order_id", dataset)
    validate_reference(df, "product_id", df_products, "product_id", dataset)

    print("Integridad referencial de artículos correcta")
    print("Validación de artículos exitosa")
    print(f"Artículos validados: {len(df)}")
    print("\n--- TRANSFORMACIÓN DE ORDER ITEMS ---")
    print(df.dtypes)
    return df


# ==========================================
# TRANSFORMACIÓN DE PAGOS
# ==========================================


def transform_order_payments(df, df_orders):
    df = df.copy()
    dataset = "Order Payments"
    validate_required(df, list(df.columns), dataset)
    df = df.astype({
        "order_id": "string", "payment_sequential": "Int64",
        "payment_type": "string", "payment_installments": "Int64"
    })
    transform_money(df, ["payment_value"], dataset)

    validate_unique(df, ["order_id", "payment_sequential"], dataset)
    validate_length(df, "order_id", 32, dataset)
    validate_allowed(df, "payment_type", VALID_PAYMENT_TYPES, dataset)
    validate_integer_range(df, "payment_sequential", dataset, minimum=1)
    validate_integer_range(df, "payment_installments", dataset)
    validate_reference(df, "order_id", df_orders, "order_id", dataset)

    print("Integridad referencial de pagos correcta")
    print("Validación de pagos exitosa")
    print(f"Pagos validados: {len(df)}")
    print("\n--- TRANSFORMACIÓN DE ORDER PAYMENTS ---")
    print(df.dtypes)
    return df


# ==========================================
# EJECUCIÓN INDEPENDIENTE
# ==========================================

if __name__ == "__main__":
    from extract import extract_orders, extract_order_payments

    df_orders = extract_orders()
    
    
    
    
    
    
    
    
    