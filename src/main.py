
from time import perf_counter
import sys

from extract import (
    extract_customers,
    extract_orders,
    extract_products,
    extract_order_items,
    extract_order_payments
)

from transform import (
    transform_customers,
    transform_orders,
    transform_products,
    transform_order_items,
    transform_order_payments
)

from load import (
    load_customers,
    load_orders,
    load_products,
    load_order_items,
    load_order_payments
)


# ==========================================
# ORQUESTADOR PRINCIPAL DEL PIPELINE ETL
# ==========================================

def main():

    start_total = perf_counter()
    phase = "EXTRACT"

    print("\n--- INICIO DEL PIPELINE ETL ---")

    try:

        # ==================================
        # 1. EXTRACCIÓN
        # ==================================

        print("\n--- EXTRACT ---")

        start_extract = perf_counter()

        df_customers = extract_customers()
        df_orders = extract_orders()
        df_products = extract_products()
        df_items = extract_order_items()
        df_payments = extract_order_payments()

        print(f"Clientes extraídos: {len(df_customers)}")
        print(f"Pedidos extraídos: {len(df_orders)}")
        print(f"Productos extraídos: {len(df_products)}")
        print(f"Artículos extraídos: {len(df_items)}")
        print(f"Pagos extraídos: {len(df_payments)}")

        extract_time = perf_counter() - start_extract

        # ==================================
        # 2. TRANSFORMACIÓN
        # ==================================

        phase = "TRANSFORM"

        print("\n--- TRANSFORM ---")

        start_transform = perf_counter()

        df_customers = transform_customers(df_customers)
        df_orders = transform_orders(df_orders, df_customers)
        df_products = transform_products(df_products)

        df_items = transform_order_items(
            df_items, df_orders, df_products
        )

        df_payments = transform_order_payments(
            df_payments, df_orders
        )

        transform_time = perf_counter() - start_transform

        # ==================================
        # 3. CARGA
        # ==================================

        phase = "LOAD"

        print("\n--- LOAD ---")

        start_load = perf_counter()

        load_customers(df_customers)
        load_orders(df_orders)
        load_products(df_products)
        load_order_items(df_items)
        load_order_payments(df_payments)

        load_time = perf_counter() - start_load

        # ==================================
        # 4. RESUMEN DE EJECUCIÓN
        # ==================================

        phase = "SUMMARY"

        total_records = (
            len(df_customers)
            + len(df_orders)
            + len(df_products)
            + len(df_items)
            + len(df_payments)
        )

        total_time = perf_counter() - start_total

        print("\n--- RESUMEN DE EJECUCIÓN ---")
        print("Datasets procesados: 5")
        print(f"Registros procesados: {total_records:,}")
        print(f"Tiempo de extracción: {extract_time:.2f} s")
        print(f"Tiempo de transformación: {transform_time:.2f} s")
        print(f"Tiempo de carga: {load_time:.2f} s")
        print(f"Tiempo total: {total_time:.2f} s")
        print("Estado: EXITOSO")

        print("\n--- PIPELINE FINALIZADO EXITOSAMENTE ---")

        return 0

    except (Exception, SystemExit) as e:

        total_time = perf_counter() - start_total

        print("\n--- ERROR EN EL PIPELINE ---", file=sys.stderr)
        print(f"Fase del error: {phase}", file=sys.stderr)
        print(f"Detalle: {e}", file=sys.stderr)
        print(f"Tiempo transcurrido: {total_time:.2f} s")
        print("Estado: FALLIDO")

        return 1


# ==========================================
# PUNTO DE ENTRADA
# ==========================================

if __name__ == "__main__":
    sys.exit(main())





