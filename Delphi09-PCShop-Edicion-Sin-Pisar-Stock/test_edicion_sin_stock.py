from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
import unittest

SRC = Path(__file__).with_name('PCShopFichaProducto.pas').read_text(encoding='utf-8')
CONST = SRC.split('  SQL_FICHA =\n', 1)[1].split('\n\nfunction ', 1)[0]
SQL = '\n'.join(re.findall(r"'([^']*)'", CONST))
ANTERIOR = 'UPDATE Productos SET Nombre=:Nombre, Precio=:Precio, Stock=:Stock WHERE Codigo=:Codigo'


class EdicionProducto(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / 'fixture.sqlite'
        self.ficha = sqlite3.connect(path)
        self.addCleanup(self.ficha.close)
        self.ficha.executescript("""
            CREATE TABLE Productos (Codigo TEXT PRIMARY KEY, Nombre TEXT NOT NULL,
                Precio NUMERIC NOT NULL CHECK (Precio >= 0), Stock INTEGER NOT NULL);
            CREATE TABLE Movimientos (Id INTEGER PRIMARY KEY, Codigo TEXT, Variacion INTEGER);
            INSERT INTO Productos VALUES ('P01','Adaptador',10,10), ('P02','Cable',3,2);
        """)
        self.almacen = sqlite3.connect(path)
        self.addCleanup(self.almacen.close)
        self.datos = dict(Codigo='P01', Nombre="Adaptador d'USB", Precio=12.5)

    def abrir_ficha(self):
        return self.ficha.execute("SELECT Stock FROM Productos WHERE Codigo='P01'").fetchone()[0]

    def ajustar(self):
        with self.almacen:
            self.almacen.execute("UPDATE Productos SET Stock=Stock+4 WHERE Codigo='P01'")
            self.almacen.execute("INSERT INTO Movimientos(Codigo,Variacion) VALUES ('P01',4)")

    def guardar(self, datos=None):
        with self.ficha:
            return self.ficha.execute(SQL, self.datos if datos is None else datos).rowcount

    def test_reproduce_consulta_antigua(self):
        viejo = self.abrir_ficha()
        self.ajustar()
        with self.ficha:
            self.ficha.execute(ANTERIOR, dict(self.datos, Stock=viejo))
        self.assertEqual(self.abrir_ficha(), 10)
        self.assertEqual(self.ficha.execute('SELECT Variacion FROM Movimientos').fetchall(), [(4,)])

    def test_respeta_ajuste_tras_abrir_ficha(self):
        self.assertEqual(self.abrir_ficha(), 10)
        self.ajustar()
        self.assertEqual(self.guardar(), 1)
        self.assertEqual(self.abrir_ficha(), 14)
        self.assertEqual(self.ficha.execute('SELECT Variacion FROM Movimientos').fetchall(), [(4,)])

    def test_edicion_normal_y_nombre_parametrizado(self):
        self.assertEqual(self.guardar(), 1)
        self.assertEqual(self.ficha.execute(
            "SELECT Nombre,Precio,Stock FROM Productos WHERE Codigo='P01'").fetchone(),
            ("Adaptador d'USB", 12.5, 10))
        self.assertEqual(self.ficha.execute('SELECT COUNT(*) FROM Movimientos').fetchone(), (0,))

    def test_respeta_otro_producto(self):
        self.guardar()
        self.assertEqual(self.ficha.execute(
            "SELECT Nombre,Precio,Stock FROM Productos WHERE Codigo='P02'").fetchone(), ('Cable',3,2))

    def test_codigo_inexistente_y_sin_alta_implicita(self):
        self.assertEqual(self.guardar(dict(self.datos, Codigo='X01')), 0)
        self.assertEqual(self.ficha.execute('SELECT COUNT(*) FROM Productos').fetchone(), (2,))

    def test_precio_negativo_sql_no_modifica_fila(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.guardar(dict(self.datos, Precio=-1))
        self.assertEqual(self.ficha.execute(
            "SELECT Precio,Stock FROM Productos WHERE Codigo='P01'").fetchone(), (10,10))


if __name__ == '__main__':
    unittest.main(verbosity=2)
