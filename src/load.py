
import os
import psycopg
from psycopg import sql
from dotenv import load_dotenv


# ==========================================
# CONFIGURACIÓN Y CONEXIÓN
# ==========================================

load_dotenv()


def get_connection():
    try:
        conn = psycopg.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )

        print("Conexión exitosa a PostgreSQL")
        return conn

    except psycopg.Error as e:
        print(f"Error de conexión: {e}")
        raise SystemExit(1)


# ==========================================
# FUNCIÓN GENERAL DE CARGA
# ==========================================

def load_table(df, table_name, columns, conflict_columns, label):

    # 1. Seleccionar y ordenar las columnas
    data = df[columns].astype(object)
    data = data.where(data.notna(), None)

    # 2. Preparar registros
    records = list(data.itertuples(index=False, name=None))

    # 3. Construir consulta SQL segura
    query = sql.SQL("""
        INSERT INTO {} ({})
        VALUES ({})
        ON CONFLICT ({}) DO NOTHING;
    """).format(
        sql.Identifier(table_name),
        sql.SQL(", ").join(
            sql.Identifier(column) for column in columns
        ),
        sql.SQL(", ").join(
            sql.Placeholder() for column in columns
        ),
        sql.SQL(", ").join(
            sql.Identifier(column) for column in conflict_columns
        )
    )

    # 4. Establecer conexión
    conn = get_connection()

    # 5. Insertar registros
    try:
        with conn.cursor() as cursor:
            cursor.executemany(query, records)
            inserted = cursor.rowcount
            conn.commit()

        print(f"{label}: {inserted}")

    except psycopg.Error as e:
        conn.rollback()
        print(f"Error durante la inserción en {table_name}: {e}")
        raise

    finally:
        conn.close()
        print("Conexión cerrada")


# ==========================================
# CARGA DE CLIENTES
# ==========================================

def load_customers(df):

    columns = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state"
    ]

    load_table(
        df,
        "customers",
        columns,
        ["customer_id"],
        "Registros insertados"
    )


# ==========================================
# CARGA DE PEDIDOS
# ==========================================

def load_orders(df):

    columns = [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    load_table(
        df,
        "orders",
        columns,
        ["order_id"],
        "Pedidos insertados"
    )


# ==========================================
# CARGA DE PRODUCTOS
# ==========================================

def load_products(df):

    columns = [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    load_table(
        df,
        "products",
        columns,
        ["product_id"],
        "Productos insertados"
    )


# ==========================================
# CARGA DE ARTÍCULOS
# ==========================================

def load_order_items(df):

    columns = [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value"
    ]

    load_table(
        df,
        "order_items",
        columns,
        ["order_id", "order_item_id"],
        "Artículos insertados"
    )


# ==========================================
# CARGA DE PAGOS
# ==========================================

def load_order_payments(df):

    columns = [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value"
    ]

    load_table(
        df,
        "order_payments",
        columns,
        ["order_id", "payment_sequential"],
        "Pagos insertados"
    )







