import sqlite3
import unittest
from datetime import date
from crm import CRM,Customer,Opportunity
class CRMTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(":memory:")
        self.crm=CRM(self.db)
        self.customer=self.crm.add_customer(Customer(name="Synthetic client"))
    def tearDown(self): self.db.close()
    def test_pipeline(self):
        a=self.crm.add_opportunity(Opportunity(customer_id=self.customer,title="Demo",amount="100.25"))
        self.crm.add_opportunity(Opportunity(customer_id=self.customer,title="Demo 2",amount="20.75"))
        self.assertEqual(self.crm.pipeline()[0]["amount"],"121.00")
        self.crm.change_stage(a,"Won")
        self.assertEqual(len(self.crm.pipeline()),2)
    def test_follow_up(self):
        a=self.crm.add_opportunity(Opportunity(customer_id=self.customer,title="Demo",amount=10,follow_up=date(2026,12,3)))
        self.assertEqual(len(self.crm.due(date(2026,12,3))),1)
        self.crm.change_stage(a,"Lost")
        self.assertEqual(self.crm.due(date(2026,12,3)),[])
    def test_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.crm.add_opportunity(Opportunity(customer_id="missing",title="Demo",amount=1))
    def test_currency_separation(self):
        for currency in ("USD","PKR"):
            self.crm.add_opportunity(Opportunity(customer_id=self.customer,title="Demo",amount=10,currency=currency))
        self.assertEqual(len(self.crm.pipeline()),2)

    def test_search_edit(self):
        self.crm.update_customer(self.customer,Customer(name="Updated client",company="Example 100%"))
        self.assertEqual(self.crm.customers("100%")[0]["id"],self.customer)
        self.assertEqual(self.crm.customers("Synthetic"),[])
        self.assertEqual(self.crm.customers("_"),[])
        with self.assertRaises(ValueError):
            self.crm.update_customer("missing",Customer(name="Unknown"))
