"""Pruebas de la sentencia SQL literal de la unidad Pascal."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

source = Path(__file__).with_name("PCShopClienteValido.pas").read_text(encoding="utf-8")
block = source.split("Q.SQL.Text :=", 1)[1].split(";", 1)[0]
SQL = "".join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block))

class TestCliente(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "lab.sqlite"
        self.db = sqlite3.connect(self.path)
        self.db.executescript("""
            CREATE TABLE CLIENTES(IdCliente INTEGER PRIMARY KEY AUTOINCREMENT, Nombre TEXT NOT NULL);
            CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY AUTOINCREMENT, Fecha TEXT NOT NULL,
                 CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL, PrecioUnitario REAL NOT NULL,
                 Total REAL NOT NULL, IdCliente INTEGER, Trazable INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY, Stock INTEGER NOT NULL);
            CREATE TABLE LINEAS_VENTA(IdVenta INTEGER, Cantidad INTEGER CHECK(Cantidad>0));
            CREATE TABLE MOVIMIENTOS_STOCK(IdVenta INTEGER, Cantidad INTEGER CHECK(Cantidad<0));
            INSERT INTO CLIENTES VALUES(7,'Cliente ficticio');
            INSERT INTO PRODUCTOS VALUES('P01',10);
        """)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def insert(self, client):
        return self.db.execute(SQL, dict(Fecha="2026-12-28 10:00:00", IdCliente=client,
            CodigoProducto="P01", Cantidad=2, PrecioUnitario=5.0, Total=10.0))

    def amounts(self):
        return (self.db.execute("SELECT COUNT(*) FROM VENTAS").fetchone()[0],
                self.db.execute("SELECT COUNT(*) FROM LINEAS_VENTA").fetchone()[0],
                self.db.execute("SELECT Stock FROM PRODUCTOS").fetchone()[0],
                self.db.execute("SELECT COUNT(*) FROM MOVIMIENTOS_STOCK").fetchone()[0])

    def test_existing(self):
        self.assertEqual(self.insert(7).rowcount, 1)
        self.assertEqual(self.db.execute("SELECT IdCliente,Trazable,Total FROM VENTAS").fetchone(), (7,1,10.0))

    def test_anonymous(self):
        self.assertEqual(self.insert(None).rowcount, 1)
        self.assertEqual(self.db.execute("SELECT IdCliente IS NULL FROM VENTAS").fetchone(), (1,))

    def test_missing(self):
        self.assertEqual(self.insert(99).rowcount, 0)
        self.assertEqual(self.amounts(), (0,0,10,0))

    def test_negative(self):
        self.assertEqual(self.insert(-7).rowcount, 0)

    def test_zero_sql_not_null(self):
        self.assertEqual(self.insert(0).rowcount, 0)

    def test_stale_client_two_connections(self):
        with sqlite3.connect(self.path) as other:
            other.execute("DELETE FROM CLIENTES WHERE IdCliente=7")
        self.db.execute("BEGIN")
        self.assertEqual(self.insert(7).rowcount, 0)
        self.db.rollback()
        self.assertEqual(self.amounts(), (0,0,10,0))

    def test_no_reuse_previous_id(self):
        first = self.insert(7)
        self.assertGreater(first.lastrowid, 0)
        self.assertEqual(self.insert(99).rowcount, 0)
        self.assertEqual(self.amounts(), (1,0,10,0))

    def test_commit_all_simulated(self):
        with self.db:
            sale = self.insert(7)
            self.assertEqual(sale.rowcount, 1)
            self.db.execute("INSERT INTO LINEAS_VENTA VALUES(?,2)", (sale.lastrowid,))
            self.db.execute("UPDATE PRODUCTOS SET Stock=Stock-2 WHERE Codigo='P01'")
            self.db.execute("INSERT INTO MOVIMIENTOS_STOCK VALUES(?,-2)", (sale.lastrowid,))
        self.assertEqual(self.amounts(), (1,1,8,1))

    def test_rollback_simulated(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.db:
                sale = self.insert(7)
                self.assertEqual(sale.rowcount, 1)
                self.db.execute("INSERT INTO LINEAS_VENTA VALUES(?,2)", (sale.lastrowid,))
                self.db.execute("UPDATE PRODUCTOS SET Stock=Stock-2 WHERE Codigo='P01'")
                self.db.execute("INSERT INTO MOVIMIENTOS_STOCK VALUES(?,2)", (sale.lastrowid,))
        self.assertEqual(self.amounts(), (0,0,10,0))

if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
