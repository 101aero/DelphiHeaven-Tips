"""SQL exacto extraído de la unidad; casos sintéticos, no FireDAC."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

source = Path(__file__).with_name("PCShopPrecioVigente.pas").read_text()
block = source.split("Q.SQL.Text :=", 1)[1].split(";", 1)[0]
SQL = "".join(x.replace("''", "'") for x in re.findall(r"'((?:[^']|'')*)'", block))

class PrecioVigente(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        path = str(Path(self.tmp.name) / "test.db")
        self.a = sqlite3.connect(path)
        self.b = sqlite3.connect(path)
        self.a.executescript("""
        CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY, Precio REAL NOT NULL, Stock INTEGER NOT NULL);
        CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, CodigoProducto TEXT, Cantidad INTEGER, PrecioUnitario REAL, Total REAL);
        CREATE TABLE LINEAS_VENTA(IdVenta INTEGER, CodigoProducto TEXT, Cantidad INTEGER CHECK(Cantidad>0), PrecioUnitario REAL, TotalLinea REAL);
        CREATE TABLE MOVIMIENTOS_STOCK(IdVenta INTEGER, CodigoProducto TEXT, Cantidad INTEGER, Tipo TEXT);
        INSERT INTO PRODUCTOS VALUES('P01',10.25,10),('P02',20,8);
        """)
        self.a.commit()
    def tearDown(self):
        self.a.close()
        self.b.close()
        self.tmp.cleanup()
    def sale(self, price=10.25, qty=2, code="P01", fail=False):
        self.a.execute("BEGIN")
        try:
            v = self.a.execute("INSERT INTO VENTAS(CodigoProducto,Cantidad,PrecioUnitario,Total) VALUES(?,?,?,?)",(code,qty,price,qty*price)).lastrowid
            self.a.execute("INSERT INTO LINEAS_VENTA VALUES(?,?,?,?,?)",(v,code,qty,price,qty*price))
            n = self.a.execute(SQL,dict(CodigoProducto=code,Cantidad=qty,PrecioEsperado=price)).rowcount
            if n != 1 or fail:
                self.a.rollback()
                return False
            self.a.execute("INSERT INTO MOVIMIENTOS_STOCK VALUES(?,?,?,'SALIDA')",(v,code,-qty))
            self.a.commit()
            return True
        except Exception:
            self.a.rollback()
            raise
    def counts(self):
        return tuple(self.a.execute("SELECT COUNT(*) FROM "+t).fetchone()[0] for t in ("VENTAS","LINEAS_VENTA","MOVIMIENTOS_STOCK"))
    def stock(self):
        return self.a.execute("SELECT Stock FROM PRODUCTOS WHERE Codigo='P01'").fetchone()[0]
    def test_precio_vigente(self):
        self.assertTrue(self.sale())
        self.assertEqual((self.stock(),self.counts()),(8,(1,1,1)))
        self.assertEqual(self.a.execute("SELECT Total FROM VENTAS").fetchone()[0],20.5)
        self.assertEqual(self.a.execute("SELECT Cantidad FROM MOVIMIENTOS_STOCK").fetchone()[0],-2)
    def test_precio_cambiado_segunda_conexion(self):
        expected = self.a.execute("SELECT Precio FROM PRODUCTOS WHERE Codigo='P01'").fetchone()[0]
        self.b.execute("UPDATE PRODUCTOS SET Precio=11.50 WHERE Codigo='P01'")
        self.b.commit()
        self.assertFalse(self.sale(expected))
        self.assertEqual((self.stock(),self.counts()),(10,(0,0,0)))
        self.assertTrue(self.sale(11.50))
        self.assertEqual((self.stock(),self.counts()),(8,(1,1,1)))
    def test_stock_insuficiente(self):
        self.assertFalse(self.sale(qty=11))
        self.assertEqual((self.stock(),self.counts()),(10,(0,0,0)))
    def test_producto_inexistente(self):
        self.assertFalse(self.sale(code="NO"))
        self.assertEqual((self.stock(),self.counts()),(10,(0,0,0)))
    def test_stock_exacto(self):
        self.assertTrue(self.sale(qty=10))
        self.assertEqual((self.stock(),self.counts()),(0,(1,1,1)))
    def test_cantidad_no_positiva_sql(self):
        for qty in (0,-1):
            self.assertEqual(self.a.execute(SQL,dict(CodigoProducto="P01",Cantidad=qty,PrecioEsperado=10.25)).rowcount,0)
        self.assertEqual(self.stock(),10)
    def test_otro_producto_intacto(self):
        self.assertTrue(self.sale())
        self.assertEqual(self.a.execute("SELECT Precio,Stock FROM PRODUCTOS WHERE Codigo='P02'").fetchone(),(20.0,8))
    def test_reversion_tras_descuento(self):
        self.assertFalse(self.sale(fail=True))
        self.assertEqual((self.stock(),self.counts()),(10,(0,0,0)))
    def test_precio_cero_permitido(self):
        self.b.execute("UPDATE PRODUCTOS SET Precio=0 WHERE Codigo='P01'")
        self.b.commit()
        self.assertTrue(self.sale(0))
        self.assertEqual((self.stock(),self.counts()),(8,(1,1,1)))

if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
