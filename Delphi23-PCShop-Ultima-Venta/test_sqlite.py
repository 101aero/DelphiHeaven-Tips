"""Prueba la sentencia SQL exacta del resumen de ultima venta."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path
src = Path(__file__).with_name("PCShopUltimaVenta.pas").read_text(encoding="utf-8")
sql = "".join(s.replace("''","'") for s in re.findall(
    r"'((?:[^']|'')*)'", src.split("Q.SQL.Text :=",1)[1].split(";",1)[0]))
old = """SELECT v.Id AS IdVenta,v.CodigoProducto,v.Cantidad,v.Total
FROM VENTAS v LEFT JOIN PRODUCTOS p ON p.Codigo=v.CodigoProducto
LEFT JOIN CLIENTES c ON c.IdCliente=v.IdCliente
WHERE (:IdClienteFiltro=0 OR v.IdCliente=:IdClienteFiltro)
ORDER BY v.Id DESC"""

class TestUltimaVenta(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"sintetica.sqlite"
        self.db=sqlite3.connect(self.path)
        self.db.executescript("""
            CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY NOT NULL,Nombre TEXT);
            CREATE TABLE CLIENTES(IdCliente INTEGER PRIMARY KEY,Nombre TEXT);
            CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY AUTOINCREMENT,Fecha TEXT NOT NULL,
                CodigoProducto TEXT NOT NULL,Cantidad INTEGER NOT NULL,
                PrecioUnitario REAL NOT NULL,Total REAL NOT NULL,IdCliente INTEGER);
            INSERT INTO PRODUCTOS VALUES('P01','Teclado');
            INSERT INTO CLIENTES VALUES(1,'Cliente ficticio');
        """)
    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()
    def add(self,id=1,fecha="2026-12-30 10:00:00",codigo="P01",cantidad=2,total=10.0,cliente=1):
        self.db.execute("INSERT INTO VENTAS VALUES(?,?,?,?,?,?,?)",
             (id,fecha,codigo,cantidad,total/cantidad,total,cliente))
    def rows(self):
        return self.db.execute(sql).fetchall()
    def test_empty(self):
        self.assertEqual(self.rows(),[])
    def test_single(self):
        self.add()
        self.assertEqual(self.rows(),[(1,"P01",2,10.0)])
    def test_id_not_date(self):
        self.add(7,"2026-12-30 12:00:00")
        self.add(8,"2026-12-29 12:00:00")
        self.assertEqual(self.rows()[0][0],8)
    def test_historical_without_catalog(self):
        self.add(9,codigo="P999",cliente=99)
        self.assertEqual(self.rows(),[(9,"P999",2,10.0)])
    def test_anonymous(self):
        self.add(10,cliente=None)
        self.assertEqual(self.rows(),[(10,"P01",2,10.0)])
    def test_same_as_previous_projection_and_bounded(self):
        for i in range(1,10001):
            self.add(i,codigo="P01" if i%2 else "P999",cliente=None if i%3==0 else 1)
        previous=self.db.execute(old,{"IdClienteFiltro":0}).fetchall()
        self.assertEqual(len(previous),10000)
        self.assertEqual(self.rows(),previous[:1])
    def test_high_id_and_readonly(self):
        self.add(2147483651)
        self.db.commit()
        before=list(self.db.iterdump())
        self.db.execute("PRAGMA query_only=ON")
        self.assertEqual(self.rows(),[(2147483651,"P01",2,10.0)])
        self.assertEqual(list(self.db.iterdump()),before)
    def test_fresh_commit_other_connection(self):
        self.add(1)
        self.db.commit()
        self.assertEqual(self.rows()[0][0],1)
        with sqlite3.connect(self.path) as another:
            another.execute("INSERT INTO VENTAS VALUES(2,'2026-12-30','P01',1,5,5,NULL)")
        self.assertEqual(self.rows()[0][0],2)

if __name__=="__main__":
    print("SQLite",sqlite3.sqlite_version,flush=True)
    unittest.main(verbosity=2)
