"""Regresiones de la sentencia extraida literalmente de la unidad Pascal."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

source = Path(__file__).with_name("PCShopAuditarProductoMovimiento.pas").read_text(encoding="utf-8")
block = source.split("AQuery.SQL.Text :=", 1)[1].split(";", 1)[0]
SQL = "".join(x.replace("''", "'") for x in re.findall(r"'((?:[^']|'')*)'", block))

class TestAuditoria(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = sqlite3.connect(Path(self.tmp.name) / "sintetica.sqlite")
        self.db.executescript("""
            CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, CodigoProducto TEXT NOT NULL,
                 Cantidad INTEGER NOT NULL, Trazable INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE MOVIMIENTOS_STOCK(IdMovimiento INTEGER PRIMARY KEY,
                CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL,
                Tipo TEXT NOT NULL, Motivo TEXT NOT NULL, IdVenta INTEGER,
                CHECK(Tipo IN ('ENTRADA','SALIDA','AJUSTE')),
                CHECK((Tipo='ENTRADA' AND Cantidad>0) OR
                      (Tipo='SALIDA' AND Cantidad<0) OR
                      (Tipo='AJUSTE' AND Cantidad<>0)));
            CREATE UNIQUE INDEX UX_MOVIMIENTOS_STOCK_IdVenta
                ON MOVIMIENTOS_STOCK(IdVenta) WHERE IdVenta IS NOT NULL;
            INSERT INTO VENTAS VALUES (1,'P01',2,1),(2,'P01',2,1),
                (3,'P01',2,0),(4,'P01',2,1),(5,'P01',2,1),
                (6,'P01',2,1),(7,'P01',2,1);
            INSERT INTO MOVIMIENTOS_STOCK VALUES
                (101,'P01',-2,'SALIDA','Venta',1),
                (102,'P02',-2,'SALIDA','Venta',2),
                (103,'P02',-2,'SALIDA','Venta',3),
                (104,'P02',-2,'SALIDA','Ajuste manual',4),
                (105,'P02',2,'ENTRADA','Venta',5),
                (106,'p01',-2,'SALIDA','Venta',6),
                (109,'P02',-2,'SALIDA','Venta',999),
                (110,'P02',-2,'SALIDA','Venta',NULL);
        """)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def rows(self):
        return self.db.execute(SQL).fetchall()

    def test_same_quantity_wrong_product(self):
        self.assertIn((2,102,'P01','P02',2,-2), self.rows())
        # El control anterior de cantidad no detecta esta fila.
        self.assertEqual(self.db.execute("""
            SELECT COUNT(*) FROM VENTAS v JOIN MOVIMIENTOS_STOCK m
                ON m.IdVenta=v.Id WHERE v.Id=2 AND m.Cantidad<>-v.Cantidad
        """).fetchone()[0], 0)

    def test_correct_product(self):
        self.assertNotIn(1, [x[0] for x in self.rows()])

    def test_legacy(self):
        self.assertNotIn(3, [x[0] for x in self.rows()])

    def test_other_motive_or_type(self):
        self.assertFalse({4,5} & set(x[0] for x in self.rows()))

    def test_exact_code(self):
        self.assertIn((6,106,'P01','p01',2,-2), self.rows())

    def test_missing_or_orphan_other_audit(self):
        self.assertFalse({7,999} & set(x[0] for x in self.rows()))
        self.assertTrue(all(x[1] != 110 for x in self.rows()))

    def test_order_and_repeat(self):
        expected=[(2,102,'P01','P02',2,-2),(6,106,'P01','p01',2,-2)]
        self.assertEqual(self.rows(), expected)
        self.assertEqual(self.rows(), expected)

    def test_read_only(self):
        self.db.commit()
        before=self.db.iterdump()
        before=list(before)
        self.db.execute("PRAGMA query_only=ON")
        self.assertEqual(len(self.rows()),2)
        self.assertEqual(list(self.db.iterdump()),before)

if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
