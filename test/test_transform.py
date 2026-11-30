
import unittest
import pandas as pd
from decimal import Decimal

from transform import transform_order_payments


class TestOrderPayments(unittest.TestCase):

    def setUp(self):

        self.df_orders = pd.DataFrame({
            "order_id": ["a" * 32]
        })

        self.df = pd.DataFrame({
            "order_id": ["a" * 32],
            "payment_sequential": [1],
            "payment_type": ["credit_card"],
            "payment_installments": [2],
            "payment_value": ["58.90"]
        })

    # 1. Pago válido
    def test_valid_payment(self):

        result = transform_order_payments(
            self.df, self.df_orders
        )

        self.assertEqual(
            result["payment_value"].iloc[0],
            Decimal("58.90")
        )

    # 2. Clave primaria duplicada
    def test_duplicate_payment(self):

        df = pd.concat(
            [self.df, self.df],
            ignore_index=True
        )

        with self.assertRaises(ValueError):
            transform_order_payments(df, self.df_orders)

    # 3. Pedido inexistente
    def test_invalid_reference(self):

        self.df.loc[0, "order_id"] = "b" * 32

        with self.assertRaises(ValueError):
            transform_order_payments(
                self.df, self.df_orders
            )

    # 4. Pago negativo
    def test_negative_payment(self):

        self.df.loc[0, "payment_value"] = "-50.00"

        with self.assertRaises(ValueError):
            transform_order_payments(
                self.df, self.df_orders
            )

    # 5. Precisión monetaria incorrecta
    def test_invalid_precision(self):

        self.df.loc[0, "payment_value"] = "58.999"

        with self.assertRaises(ValueError):
            transform_order_payments(
                self.df, self.df_orders
            )


if __name__ == "__main__":
    unittest.main()
