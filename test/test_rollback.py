import pandas as pd
import psycopg
import unittest

from load import load_table, get_connection


class TestRollback(unittest.TestCase):

    def test_transaction_rollback(self):

        # 1. Verificar la base de datos
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT current_database()")
                self.assertEqual(
                    cursor.fetchone()[0], "ecommerce_test"
                )

                cursor.execute(
                    "SELECT COUNT(*) FROM etl_rollback_test"
                )
                self.assertEqual(cursor.fetchone()[0], 0)

        # 2. Crear datos válidos e inválidos
        df = pd.DataFrame({
            "id": [1, 2, 3],
            "amount": [100, 200, -50]
        })

        # 3. Provocar un error intencional
        with self.assertRaises(psycopg.errors.CheckViolation):
            load_table(
                df,
                "etl_rollback_test",
                ["id", "amount"],
                ["id"],
                "Registros insertados"
            )

        # 4. Comprobar el rollback
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM etl_rollback_test"
                )

                total = cursor.fetchone()[0]

                self.assertEqual(total, 0)

                print(f"Registros después del rollback: {total}")
                print("Rollback verificado correctamente")


if __name__ == "__main__":
    unittest.main()