"""Regresión del SQL exacto de la unidad; solo bases temporales."""
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
source = (ROOT / 'PCShopBorradoProducto.pas').read_text(encoding='utf-8')
block = re.search(r'SQLBorrado\s*=\s*(.*?);', source, re.S).group(1)
SQL = ''.join(re.findall(r"'([^']*)'", block))

SCHEMA = '''
CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY NOT NULL, Stock INTEGER NOT NULL CHECK(Stock>=0));
CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, CodigoProducto TEXT NOT NULL);
CREATE TABLE LINEAS_VENTA(IdLinea INTEGER PRIMARY KEY, IdVenta INTEGER NOT NULL, CodigoProducto TEXT NOT NULL);
CREATE TABLE MOVIMIENTOS_STOCK(IdMovimiento INTEGER PRIMARY KEY, CodigoProducto TEXT NOT NULL);
'''
class BorradoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'fixture.sqlite'
        self.db = sqlite3.connect(self.path)
        self.db.executescript(SCHEMA)
        self.db.executemany('INSERT INTO PRODUCTOS VALUES (?,?)',
                            [('P01',0),('P02',3),('P03',0),('P04',0),('P05',0),("O'REILLY",0)])
        self.db.execute("INSERT INTO VENTAS VALUES (1,'P03')")
        self.db.execute("INSERT INTO LINEAS_VENTA VALUES (1,1,'P04')")
        self.db.execute("INSERT INTO MOVIMIENTOS_STOCK VALUES (1,'P05')")
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def borrar(self, codigo):
        return self.db.execute(SQL, {'Codigo': codigo}).rowcount

    def existe(self, codigo):
        return self.db.execute('SELECT Stock FROM PRODUCTOS WHERE Codigo=?', (codigo,)).fetchone()

    def test_01_sin_historial(self):
        self.assertEqual(self.borrar('P01'), 1)
        self.db.commit()
        self.assertIsNone(self.existe('P01'))

    def test_02_stock_positivo(self):
        self.assertEqual(self.borrar('P02'), 0)
        self.assertEqual(self.existe('P02'), (3,))

    def test_03_venta_previa(self):
        self.assertEqual(self.borrar('P03'), 0)
        self.assertEqual(self.existe('P03'), (0,))
        self.assertEqual(self.db.execute('SELECT * FROM VENTAS').fetchall(), [(1,'P03')])

    def test_04_linea_previa(self):
        self.assertEqual(self.borrar('P04'), 0)
        self.assertEqual(self.existe('P04'), (0,))

    def test_05_movimiento_previo(self):
        self.assertEqual(self.borrar('P05'), 0)
        self.assertEqual(self.existe('P05'), (0,))

    def test_06_inexistente(self):
        self.assertEqual(self.borrar('NO-EXISTE'), 0)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM PRODUCTOS').fetchone(), (6,))

    def test_07_parametro_exacto(self):
        self.assertEqual(self.borrar("' OR 1=1 --"), 0)
        self.assertEqual(self.borrar("O'REILLY"), 1)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM PRODUCTOS').fetchone(), (5,))

    def test_08_rollback(self):
        self.assertEqual(self.borrar('P01'), 1)
        self.db.rollback()
        self.assertEqual(self.existe('P01'), (0,))

    def test_09_otro_operador_actualiza_stock(self):
        self.assertEqual(self.existe('P01'), (0,))  # vista anterior, sin transacción abierta
        with sqlite3.connect(self.path) as other:
            other.execute("UPDATE PRODUCTOS SET Stock=4 WHERE Codigo='P01'")
        self.assertEqual(self.borrar('P01'), 0)
        self.assertEqual(self.existe('P01'), (4,))

if __name__ == '__main__':
    print('SQLite', sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
