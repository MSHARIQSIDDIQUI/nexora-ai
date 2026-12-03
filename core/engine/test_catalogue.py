import unittest
from catalogue import Catalogue, Selection, price_cart
class CatalogueTests(unittest.TestCase):
    def setUp(self):
        self.product={"name":"Shirt","category":"Clothing","variants":[{"sku":"S","label":"Small","price":"20.00","stock":3},{"sku":"L","label":"Large","price":"25.00","stock":2}]}
        self.catalogue=Catalogue(products=[self.product])
    def test_variant_pricing(self):
        self.assertEqual(price_cart(self.catalogue,[Selection(sku="S",quantity=2),Selection(sku="L",quantity=1)])["total"],"65.00")
    def test_stock_aggregate(self):
        with self.assertRaises(ValueError):
            price_cart(self.catalogue,[Selection(sku="S",quantity=2),Selection(sku="S",quantity=2)])
    def test_unknown_sku(self):
        with self.assertRaises(ValueError):
            price_cart(self.catalogue,[Selection(sku="missing",quantity=1)])
    def test_duplicate_sku(self):
        with self.assertRaises(ValueError):
            Catalogue(products=[self.product,self.product])
