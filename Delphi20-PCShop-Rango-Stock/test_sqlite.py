"""Regresiones del SQL real de la unidad sobre una base desechable."""
import re
import sqlite3
import unittest
from pathlib import Path
source = Path(__file__).with_name('PCShopRangoStock.pas').read_text(encoding='utf-8')
block = re.search(r'SQLStock\s*=\s*(.*?);', source, re.S).group(1)
SQL = ''.join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block))
MAX = 2147483647

class StockTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.executescript('''
CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY NOT NULL, Stock INTEGER NOT NULL CHECK(Stock>=0));
CREATE TABLE MOVIMIENTOS_STOCK(Id INTEGER PRIMARY KEY, CodigoProducto TEXT NOT NULL,
 Cantidad INTEGER NOT NULL CHECK(Cantidad<>0));
INSERT INTO PRODUCTOS VALUES ('P01',10),('MAX',2147483647),('CERCA',2147483646),
 ('ZERO',0),('EXCESO',2147483648),('FRACCION',1.5);
''')
    def tearDown(self):
        self.db.close()
    def cambio(self, codigo, cantidad):
        return self.db.execute(SQL, {'CodigoProducto':codigo,'Cantidad':cantidad}).rowcount
    def stock(self, codigo):
        return self.db.execute('SELECT Stock FROM PRODUCTOS WHERE Codigo=?',(codigo,)).fetchone()[0]
    def aplicar(self, codigo, cantidad, fallar=False):
        try:
            with self.db:
                if self.cambio(codigo,cantidad) != 1:
                    return False
                # Simula el INSERT del movimiento del llamador, no un segundo UPDATE.
                self.db.execute('INSERT INTO MOVIMIENTOS_STOCK(CodigoProducto,Cantidad) VALUES (?,?)',
                                (codigo,0 if fallar else cantidad))
            return True
        except sqlite3.IntegrityError:
            return False

    def test_01_entrada(self):
        self.assertTrue(self.aplicar('P01',4))
        self.assertEqual(self.stock('P01'),14)
        self.assertEqual(self.db.execute('SELECT Cantidad FROM MOVIMIENTOS_STOCK').fetchall(),[(4,)])

    def test_02_limite_inclusivo(self):
        self.assertTrue(self.aplicar('CERCA',1))
        self.assertEqual(self.stock('CERCA'),MAX)

    def test_03_desbordamiento_rechazado(self):
        self.assertFalse(self.aplicar('MAX',1))
        self.assertEqual(self.stock('MAX'),MAX)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM MOVIMIENTOS_STOCK').fetchone(),(0,))

    def test_04_salida_a_cero(self):
        self.assertTrue(self.aplicar('P01',-10))
        self.assertEqual(self.stock('P01'),0)

    def test_05_stock_negativo_rechazado(self):
        self.assertEqual(self.cambio('P01',-11),0)
        self.assertEqual(self.stock('P01'),10)

    def test_06_cero_e_inexistente(self):
        self.assertEqual(self.cambio('P01',0),0)
        self.assertEqual(self.cambio('INEXISTENTE',1),0)

    def test_07_legacy_no_se_recorta(self):
        self.assertEqual(self.cambio('EXCESO',-1),0)
        self.assertEqual(self.stock('EXCESO'),MAX+1)
        self.assertEqual(self.cambio('FRACCION',1),0)
        self.assertEqual(self.stock('FRACCION'),1.5)

    def test_08_tipo_y_limite_parametro(self):
        for bad in (1.5,'1',MAX+1,-2147483649):
            self.assertEqual(self.cambio('P01',bad),0)
        self.assertEqual(self.stock('P01'),10)

    def test_09_minimo_integer(self):
        self.assertEqual(self.cambio('MAX',-2147483648),0)
        self.assertEqual(self.stock('MAX'),MAX)

    def test_10_rollback_movimiento(self):
        self.assertFalse(self.aplicar('P01',4,fallar=True))
        self.assertEqual(self.stock('P01'),10)
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM MOVIMIENTOS_STOCK').fetchone(),(0,))

if __name__ == '__main__':
    print('SQLite', sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
