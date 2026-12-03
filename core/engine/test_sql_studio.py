import unittest
import sqlite3
from sql_studio import generate_schema

class SchemaTests(unittest.TestCase):
    def test_relationship(self):
        tables=[{"name":"customers","columns":[{"name":"id","type":"INTEGER","primary_key":True}]},{"name":"orders","columns":[{"name":"id","type":"INTEGER","primary_key":True},{"name":"customer_id","type":"INTEGER","references":{"table":"customers","column":"id"}}]}]
        with sqlite3.connect(":memory:") as db:
            db.executescript(generate_schema(tables))
            db.execute("INSERT INTO customers VALUES (1)")
            db.execute("INSERT INTO orders VALUES (1,1)")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO orders VALUES (2,99)")
    def test_invalid(self):
        for name in ("bad;drop","sqlite_test",""):
            with self.assertRaises(ValueError):
                generate_schema([{"name":name,"columns":[{"name":"id","type":"INTEGER","primary_key":True}]}])
