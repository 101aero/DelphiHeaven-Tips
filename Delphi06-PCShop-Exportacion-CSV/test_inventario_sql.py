import re
import sqlite3
import unittest
from pathlib import Path

source = Path(__file__).with_name('PCShopInventarioCSV.pas').read_text(encoding='utf-8')
block = source.split('  SQLInventario =', 1)[1].split('function CeldaTexto', 1)[0]
SQL = ''.join(re.findall(r"'([^']*)'", block))

class InventarioSQL(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY, Nombre TEXT NOT NULL, Stock INTEGER NOT NULL)')
        self.rows = [('B-02', 'Teclado; compacto', 8), ('a-01', 'Ratón "Luz"', 2),
                     ('A-01', 'Cámara', 0), ('Z-99', '=TEXTO', 5)]
        self.db.executemany('INSERT INTO PRODUCTOS VALUES (?,?,?)', self.rows)
        self.db.commit()

    def consulta(self, umbral):
        return self.db.execute(SQL, {'ActivarFiltro': int(umbral >= 0),
                                     'StockMaximo': umbral}).fetchall()

    def test_inventario_completo(self):
        self.assertEqual(self.consulta(-1), [self.rows[i] for i in [2, 1, 0, 3]])

    def test_filtro_inclusivo(self):
        self.assertEqual(self.consulta(5), [self.rows[i] for i in [2, 1, 3]])

    def test_umbral_cero(self):
        self.assertEqual(self.consulta(0), [self.rows[2]])

    def test_textos_no_se_pierden_en_la_consulta(self):
        self.assertEqual([r[1] for r in self.consulta(-1)],
                         ['Cámara', 'Ratón "Luz"', 'Teclado; compacto', '=TEXTO'])

    def test_sin_escrituras(self):
        self.db.execute('PRAGMA query_only=ON')
        prev = self.db.total_changes
        self.consulta(-1)
        self.assertEqual(self.db.total_changes, prev)

    def test_tabla_vacia(self):
        self.db.execute('DELETE FROM PRODUCTOS')
        self.assertEqual(self.consulta(-1), [])

if __name__ == '__main__':
    print('SQLite', sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
