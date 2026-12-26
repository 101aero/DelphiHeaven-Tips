"""Ejecuta exactamente las dos consultas de la unidad Pascal."""
import re
import sqlite3
import unittest
from pathlib import Path
source = Path(__file__).with_name('PCShopClienteHistorico.pas').read_text(encoding='utf-8')
def sql(name):
    block = re.search(r'\b' + name + r'\s*=\s*(.*?);', source, re.S).group(1)
    return ''.join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block))
BASE = sql('SQLBase')
LIST = BASE + sql('SQLListado')
SEARCH = BASE + sql('SQLBuscar')

class ClienteTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
CREATE TABLE CLIENTES(IdCliente INTEGER PRIMARY KEY, Nombre TEXT NOT NULL);
CREATE TABLE PRODUCTOS(Codigo TEXT PRIMARY KEY NOT NULL, Nombre TEXT NOT NULL);
CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, IdCliente INTEGER, Fecha TEXT NOT NULL,
 CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL, PrecioUnitario REAL NOT NULL, Total REAL NOT NULL);
INSERT INTO CLIENTES VALUES (1,'Cliente A'),(2,'Cliente B');
INSERT INTO PRODUCTOS VALUES ('P01','Teclado');
INSERT INTO VENTAS VALUES
 (1,1,'2026-12-26','P01',1,10,10),
 (2,NULL,'2026-12-26','P01',2,10,20),
 (3,99,'2026-12-26','P01',3,10,30),
 (4,2,'2026-12-26','P02',1,15,15),
 (5,0,'2026-12-26','P01',1,10,10);
''')
    def tearDown(self):
        self.db.close()
    def listar(self, filtro=0):
        return self.db.execute(LIST, {'IdClienteFiltro':filtro}).fetchall()
    def buscar(self, texto):
        return self.db.execute(SEARCH, {'Codigo':texto,'Nombre':'%'+texto+'%'}).fetchall()
    def byid(self):
        return {r['IdVenta']:r for r in self.listar()}

    def test_01_cliente_existente(self):
        self.assertEqual(self.byid()[1]['Cliente'], 'Cliente A')

    def test_02_null_asignacion(self):
        r = self.byid()[2]
        self.assertEqual(r['Cliente'], '(sin cliente asignado)')
        self.assertIsNone(r['IdCliente'])

    def test_03_referencia_ausente(self):
        r = self.byid()[3]
        self.assertEqual((r['Cliente'],r['IdCliente']), ('(cliente no disponible)',99))

    def test_04_cero_persistido_distinto_de_null(self):
        self.assertEqual(self.byid()[5]['Cliente'], '(cliente no disponible)')

    def test_05_cliente_borrado_solo_fixture(self):
        self.db.execute('DELETE FROM CLIENTES WHERE IdCliente=1')
        r = self.byid()[1]
        self.assertEqual((r['Cliente'],r['IdCliente'],r['Total']), ('(cliente no disponible)',1,10.0))

    def test_06_producto_ausente_no_borra_venta(self):
        r = self.byid()[4]
        self.assertEqual((r['Producto'],r['Cliente']), ('(producto no disponible)','Cliente B'))

    def test_07_filtro(self):
        self.assertEqual([r['IdVenta'] for r in self.listar(1)], [1])
        self.assertEqual([r['IdVenta'] for r in self.listar(99)], [3])
        self.assertEqual(self.listar(777), [])

    def test_08_buscar_codigo_y_nombre(self):
        for t in ('P01','Tecla'):
            rows = self.buscar(t)
            self.assertEqual([r['IdVenta'] for r in rows], [5,3,2,1])
            self.assertEqual([r['Cliente'] for r in rows],
                             ['(cliente no disponible)','(cliente no disponible)','(sin cliente asignado)','Cliente A'])
        self.assertEqual(self.buscar('P02')[0]['Producto'], '(producto no disponible)')

    def test_09_balance_y_orden(self):
        rows = self.listar()
        self.assertEqual([r['IdVenta'] for r in rows], [5,4,3,2,1])
        self.assertEqual(sum(r['Total'] for r in rows),85.0)
        self.assertEqual(sum(r['Cantidad'] for r in rows),8)

    def test_10_solo_lectura(self):
        before = self.db.total_changes
        self.listar()
        self.buscar('P01')
        self.assertEqual(self.db.total_changes, before)

if __name__ == '__main__':
    print('SQLite', sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
