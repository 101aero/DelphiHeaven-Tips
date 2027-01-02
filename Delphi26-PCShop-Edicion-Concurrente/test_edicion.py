"""Ejecuta el UPDATE exacto extraido de la unidad Object Pascal."""
from pathlib import Path
import re, sqlite3, tempfile, unittest

pas = Path(__file__).with_name("EdicionConcurrente.pas").read_text()
block = pas.split("Q.SQL.Text :=", 1)[1].split(";", 1)[0]
SQL = "".join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block))

class TestEdicion(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = Path(tmp.name) / "demo.sqlite"
        self.a = sqlite3.connect(db)
        self.b = sqlite3.connect(db)
        self.addCleanup(self.a.close)
        self.addCleanup(self.b.close)
        self.a.execute("""CREATE TABLE PRODUCTOS (
            Codigo TEXT PRIMARY KEY NOT NULL, Nombre TEXT NOT NULL,
            Precio REAL NOT NULL CHECK(Precio >= 0),
            Stock INTEGER NOT NULL CHECK(Stock >= 0))""")
        self.a.executemany("INSERT INTO PRODUCTOS VALUES(?,?,?,?)",
                          [("P01","Uno",10.25,10),("P02","Dos",8.0,20)])
        self.a.commit()

    def update(self, conn=None, **changes):
        p = dict(CodigoOriginal="P01", CodigoVisible="P01",
                 NombreOriginal="Uno", PrecioOriginal=10.25,
                 NombreNuevo="Uno editado", PrecioNuevo=12.50)
        p.update(changes)
        c = self.a if conn is None else conn
        n = c.execute(SQL, p).rowcount
        c.commit()
        return n

    def row(self, code="P01"):
        return self.a.execute("SELECT * FROM PRODUCTOS WHERE Codigo=?", (code,)).fetchone()

    def concurrent(self, sql, args=()):
        self.b.execute(sql, args)
        self.b.commit()

    def test_normal(self):
        self.assertEqual(self.update(), 1)
        self.assertEqual(self.row(), ("P01","Uno editado",12.5,10))

    def test_precio_concurrente(self):
        self.concurrent("UPDATE PRODUCTOS SET Precio=11.50 WHERE Codigo='P01'")
        self.assertEqual(self.update(), 0)
        self.assertEqual(self.row(), ("P01","Uno",11.5,10))

    def test_nombre_concurrente(self):
        self.concurrent("UPDATE PRODUCTOS SET Nombre='Otro operador' WHERE Codigo='P01'")
        self.assertEqual(self.update(), 0)
        self.assertEqual(self.row()[1], "Otro operador")

    def test_ambos_editores(self):
        self.assertEqual(self.update(self.b, PrecioNuevo=11.50), 1)
        self.assertEqual(self.update(), 0)
        self.assertEqual(self.row()[1:3], ("Uno editado",11.5))

    def test_stock_independiente(self):
        self.concurrent("UPDATE PRODUCTOS SET Stock=Stock+4 WHERE Codigo='P01'")
        self.assertEqual(self.update(), 1)
        self.assertEqual(self.row()[3], 14)

    def test_fila_cambiada(self):
        before = (self.row(),self.row("P02"))
        self.assertEqual(self.update(CodigoVisible="P02"), 0)
        self.assertEqual((self.row(),self.row("P02")), before)

    def test_eliminado(self):
        self.concurrent("DELETE FROM PRODUCTOS WHERE Codigo='P01'")
        self.assertEqual(self.update(), 0)
        self.assertIsNone(self.row())

    def test_codigo_exacto(self):
        self.assertEqual(self.update(CodigoVisible="p01"), 0)
        self.assertEqual(self.row(), ("P01","Uno",10.25,10))

    def test_relectura_explicita(self):
        self.concurrent("UPDATE PRODUCTOS SET Nombre='Revisado', Precio=11.50 WHERE Codigo='P01'")
        self.assertEqual(self.update(), 0)
        current = self.row()
        self.assertEqual(self.update(NombreOriginal=current[1],PrecioOriginal=current[2]),1)
        self.assertEqual(self.row(), ("P01","Uno editado",12.5,10))
        self.assertEqual(self.row("P02"), ("P02","Dos",8.0,20))

    def test_mismos_valores(self):
        self.assertEqual(self.update(NombreNuevo="Uno", PrecioNuevo=10.25), 1)
        self.assertEqual(self.row(), ("P01","Uno",10.25,10))

if __name__ == "__main__":
    print("SQLite",sqlite3.sqlite_version,flush=True)
    unittest.main(verbosity=2)
