import unittest
from commerce import CheckoutInput,quote
class CommerceTests(unittest.TestCase):
    def test_tax_modes(self):
        data={"lines":[{"sku":"A","quantity":2,"unit_price":"100"}],"discount":"10","tax_rate":"15","shipping":"10"}
        self.assertEqual(quote(CheckoutInput(**data))["total"],"217.00")
        q=quote(CheckoutInput(**data,tax_mode="inclusive"))
        self.assertEqual(q["total"],"190.00")
        self.assertEqual(q["tax"],"23.48")
        self.assertEqual(q["payment_status"],"not_processed")
    def test_fixed_discount_cap(self):
        q=quote(CheckoutInput(lines=[{"sku":"A","quantity":1,"unit_price":"5"}],discount_type="fixed",discount=10))
        self.assertEqual(q["total"],"0.00")
    def test_invalid_percent(self):
        with self.assertRaises(ValueError):
            quote(CheckoutInput(lines=[{"sku":"A","quantity":1,"unit_price":"5"}],discount=101))
