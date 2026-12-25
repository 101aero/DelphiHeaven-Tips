"""Comprueba el SQL exacto de la unidad con un catálogo sintético."""
import re
import sqlite3
import unittest
from pathlib import Path
source = Path(__file__).with_name('PCShopBusquedaLiteral.pas').read_text(encoding='utf-8')
literal = re.search(r'SQLBusqueda\s*=\s*(.*?);', source, re.S).group(1)
SQL = ''.join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", literal))

class BusquedaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.execute('CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY NOT NULL, Nombre TEXT NOT NULL, Precio REAL NOT NULL, Stock INTEGER NOT NULL)')
        catalogo = [
            ('P01','Descuento 10%',12.0,3),('P02','Descuento 100',10.0,7),
            ('P03','Cable USB_C',6.0,3),('P04','Cable USB-C',7.0,9),
            ('P05','Pack ~ especial',5.0,0),('P06','Pack normal',9.0,3),
            ('P07','Combo %_~',11.0,4),('P08','Combo abc',10.0,6),
            ('P09',"O'Reilly",20.0,2),('REF_1','Teclado',30.0,4),
            ('REFX1','Ratón',18.0,1),('P10','Árbol',2.0,0)]
        self.db.executemany('INSERT INTO PRODUCTOS VALUES (?,?,?,?)', catalogo)

    def tearDown(self):
        self.db.close()

    def buscar(self, texto):
        return self.db.execute(SQL, {'Codigo': texto, 'Nombre': texto}).fetchall()

    def codigos(self, texto):
        return [r[0] for r in self.buscar(texto)]

    def test_01_texto_normal(self):
        self.assertEqual(self.codigos('CABLE'), ['P03','P04'])

    def test_02_porcentaje_literal(self):
        self.assertEqual(self.codigos('10%'), ['P01'])
        self.assertEqual(self.codigos('%'), ['P01','P07'])

    def test_03_guion_bajo_literal(self):
        self.assertEqual(self.codigos('USB_'), ['P03'])
        self.assertEqual(self.codigos('_'), ['P03','P07'])

    def test_04_escape_literal(self):
        self.assertEqual(self.codigos('~'), ['P05','P07'])

    def test_05_combinados(self):
        self.assertEqual(self.codigos('%_~'), ['P07'])

    def test_06_codigo_exacto(self):
        self.assertEqual(self.codigos('REF_1'), ['REF_1'])

    def test_07_apostrofo(self):
        self.assertEqual(self.codigos("O'Reilly"), ['P09'])
        self.assertEqual(self.codigos("' OR 1=1 --"), [])

    def test_08_sin_coincidencia(self):
        self.assertEqual(self.codigos('NO-EXISTE'), [])

    def test_09_limite_y_orden(self):
        self.db.executemany('INSERT INTO PRODUCTOS VALUES (?,?,?,?)',
                            [(f'A{i:03d}', 'Accesorio', 5.0, 1) for i in range(125,-1,-1)])
        self.assertEqual(self.codigos(''), [f'A{i:03d}' for i in range(100)])

    def test_10_unicode_alcance(self):
        self.assertEqual(self.codigos('Árbol'), ['P10'])
        self.assertEqual(self.codigos('árbol'), []) # LIKE estándar de SQLite

    def test_11_proyeccion_sin_escritura(self):
        antes = self.db.total_changes
        self.assertEqual(self.buscar('P01'), [('P01','Descuento 10%',12.0,3)])
        self.assertEqual(self.db.total_changes, antes)

if __name__ == '__main__':
    print('SQLite', sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
