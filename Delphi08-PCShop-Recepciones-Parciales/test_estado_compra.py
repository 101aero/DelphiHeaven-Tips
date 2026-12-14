import re
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = (ROOT / 'PCShopEstadoCompras.pas').read_text(encoding='utf-8')
LITERALS = SOURCE.split('  SQL_ESTADO =\n', 1)[1].split("\n\nprocedure", 1)[0]
SQL = "\n".join(x.replace("''", "'") for x in re.findall(r"'((?:[^']|'')*)'", LITERALS))


class EstadoCompra(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.executescript((ROOT / 'schema.sql').read_text(encoding='utf-8'))
        self.db.executemany('INSERT INTO CompraLinea VALUES (?,?,?,?)',
                            [(1, 10, 'P01', 10), (2, 10, 'P01', 5), (3, 11, 'P01', 17)])

    def entradas(self, *rows):
        self.db.executemany('INSERT INTO CompraRecepcion VALUES (?,?,?)', rows)

    def informe(self, pedido=10):
        return self.db.execute(SQL, {'Pedido': pedido}).fetchall()

    def test_sin_recepcion(self):
        self.assertEqual(self.informe()[0], (1, 'P01', 10, 0, 10, 0, 'PENDIENTE'))

    def test_recepciones_parciales(self):
        self.entradas((1, 'A-001', 4), (1, 'A-002', 3))
        self.assertEqual(self.informe()[0], (1, 'P01', 10, 7, 3, 0, 'PARCIAL'))

    def test_recepcion_exacta(self):
        self.entradas((1, 'A-001', 4), (1, 'A-002', 6))
        self.assertEqual(self.informe()[0], (1, 'P01', 10, 10, 0, 0, 'COMPLETA'))

    def test_exceso_visible(self):
        self.entradas((2, 'A-001', 6))
        self.assertEqual(self.informe()[1], (2, 'P01', 5, 6, 0, 1, 'EXCESO'))

    def test_aislamiento_de_pedido_y_linea_del_mismo_producto(self):
        self.entradas((1, 'A-001', 4), (2, 'A-001', 2), (3, 'A-001', 15))
        self.assertEqual([r[3] for r in self.informe()], [4, 2])
        self.assertEqual([r[3] for r in self.informe(11)], [15])

    def test_pedido_inexistente(self):
        self.assertEqual(self.informe(99), [])

    def test_albaran_repetido_no_duplica(self):
        self.entradas((1, 'A-001', 4))
        with self.assertRaises(sqlite3.IntegrityError):
            self.entradas((1, 'A-001', 4))
        self.assertEqual(self.informe()[0][3], 4)

    def test_rechaza_recepcion_huerfana_y_no_entera(self):
        for values in [(99, 'A-001', 4), (1, 'A-002', 1.5), (1, 'A-003', 0)]:
            with self.subTest(values=values), self.assertRaises(sqlite3.IntegrityError):
                self.entradas(values)
        self.assertEqual(self.informe()[0][3], 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
