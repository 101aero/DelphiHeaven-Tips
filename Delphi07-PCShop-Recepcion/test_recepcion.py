import re
import sqlite3
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (HERE / "PCShopRecepcion.pas").read_text(encoding="utf-8")
SCHEMA = (HERE / "schema.sql").read_text(encoding="utf-8")
MAX_INT = 2147483647


def sql(name):
    pattern = rf"\b{name}\s*=\s*((?:'(?:''|[^'])*'\s*(?:\+\s*)?)+);"
    body = re.search(pattern, SOURCE).group(1)
    return "".join(s.replace("''", "'") for s in re.findall(r"'((?:''|[^'])*)'", body))


class Recepcion(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript(
            "CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY, Stock INTEGER NOT NULL);"
            "INSERT INTO PRODUCTOS VALUES ('P01',10),('P02',3),('FULL',2147483646);"
        )
        self.db.executescript(SCHEMA)

    def receive(self, proveedor="PROV-01", albaran="A-001", codigo="P01", cantidad=4):
        params = dict(proveedor=proveedor, albaran=albaran, codigo=codigo,
                      cantidad=cantidad, maximo_anterior=MAX_INT-cantidad)
        # Replica la frontera de transaccion usando exactamente el SQL de la unidad.
        with self.db:
            self.db.execute(sql("CInsertar"), params)
            if self.db.execute(sql("CActualizar"), params).rowcount != 1:
                raise ValueError("Producto inexistente o stock fuera de rango")

    def check(self, stock, rows, code="P01"):
        self.assertEqual(self.db.execute("SELECT Stock FROM PRODUCTOS WHERE Codigo=?",
                                         (code,)).fetchone(), (stock,))
        self.assertEqual(self.db.execute("SELECT count(*) FROM PCSHOP_RECEPCIONES")
                         .fetchone(), (rows,))

    def test_reception(self):
        self.receive()
        self.check(14, 1)
        self.assertEqual(self.db.execute(
            "SELECT Proveedor,Albaran,Codigo,Cantidad FROM PCSHOP_RECEPCIONES"
        ).fetchone(), ("PROV-01", "A-001", "P01", 4))

    def test_duplicate(self):
        self.receive()
        with self.assertRaises(sqlite3.IntegrityError):
            self.receive(cantidad=100)
        self.check(14, 1)

    def test_same_document_other_supplier(self):
        self.receive()
        self.receive(proveedor="PROV-02")
        self.check(18, 2)

    def test_same_document_other_product(self):
        self.receive()
        self.receive(codigo="P02")
        self.check(14, 2)
        self.check(7, 2, "P02")

    def test_missing_product_rolls_back(self):
        with self.assertRaises(ValueError):
            self.receive(codigo="NO-EXISTE")
        self.check(10, 0)

    def test_zero_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.receive(cantidad=0)
        self.check(10, 0)

    def test_overflow_rolls_back(self):
        with self.assertRaises(ValueError):
            self.receive(codigo="FULL", cantidad=2)
        self.check(MAX_INT-1, 0, "FULL")

    def test_integer_limit_inclusive(self):
        self.receive(codigo="FULL", cantidad=1)
        self.check(MAX_INT, 1, "FULL")

    def test_migration_can_run_twice(self):
        self.receive()
        self.db.executescript(SCHEMA)
        self.check(14, 1)


if __name__ == "__main__":
    print(f"SQLite {sqlite3.sqlite_version}", flush=True)
    unittest.main(verbosity=2)
