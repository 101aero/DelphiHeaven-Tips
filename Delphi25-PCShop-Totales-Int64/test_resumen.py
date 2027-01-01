"""Prueba exactamente el SELECT de la unidad Pascal contra SQLite."""
from pathlib import Path
import re
import sqlite3
import unittest

pas = Path(__file__).with_name("ResumenVentasInt64.pas").read_text()
block = pas.split("Q.SQL.Text :=", 1)[1].split(";", 1)[0]
SQL = "".join(s.replace("''", "'") for s in re.findall(r"'((?:[^']|'')*)'", block))

class TestResumen(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE VENTAS (Id INTEGER PRIMARY KEY, Cantidad INTEGER NOT NULL, Total REAL NOT NULL)")

    def add(self, rows):
        self.db.executemany("INSERT INTO VENTAS(Cantidad, Total) VALUES (?,?)", rows)

    def summary(self):
        return self.db.execute(SQL).fetchone()

    def test_vacio(self):
        self.assertEqual(self.summary(), ("0", "0", 0))

    def test_normal(self):
        self.add([(2, 20.25), (3, 10.50)])
        self.assertEqual(self.summary(), ("2", "5", 30.75))

    def test_limite_int32(self):
        self.add([(2147483647, 0)])
        self.assertEqual(self.summary(), ("1", "2147483647", 0))

    def test_primero_fuera_int32(self):
        self.add([(2147483647, 0), (1, 0)])
        self.assertEqual(self.summary(), ("2", "2147483648", 0))

    def test_dos_cantidades_int32(self):
        self.add([(2147483647, 0), (2147483647, 0)])
        self.assertEqual(self.summary(), ("2", "4294967294", 0))

    def test_no_redondea_a_double(self):
        # Ensayo del motor fuera del dominio de una venta: exactitud de serializacion.
        self.add([(9007199254740992, 0), (1, 0)])
        self.assertEqual(self.summary()[1], "9007199254740993")

    def test_limite_int64(self):
        # Ensayo sintetico del motor, no cantidades permitidas por el TPV.
        self.add([(9223372036854775807, 0)])
        self.assertEqual(self.summary()[1], "9223372036854775807")

    def test_overflow_int64(self):
        self.add([(9223372036854775807, 0), (1, 0)])
        with self.assertRaisesRegex(sqlite3.OperationalError, "integer overflow"):
            self.summary()

    def test_solo_lectura(self):
        self.add([(2, 3.5), (4, 8.25)])
        before = self.db.execute("SELECT * FROM VENTAS ORDER BY Id").fetchall()
        self.db.commit()
        self.db.execute("PRAGMA query_only=ON")
        self.assertEqual(self.summary(), ("2", "6", 11.75))
        self.assertEqual(self.db.execute("SELECT * FROM VENTAS ORDER BY Id").fetchall(), before)

if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
