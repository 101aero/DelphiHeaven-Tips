from pathlib import Path
import re
import sqlite3
import unittest

ROOT = Path(__file__).resolve().parent
pascal = (ROOT / "PCShopHistorialPorDia.pas").read_text()
sql_literal = pascal.split("SQLVentas = ", 1)[1].split(";", 1)[0]
QUERY = "".join(re.findall(r"'([^']*)'", sql_literal))
MIGRATION = (ROOT / "indice.sql").read_text()

class HistorialTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("""CREATE TABLE Ventas (
          Id INTEGER PRIMARY KEY, Fecha TEXT NOT NULL,
          CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL, Total REAL NOT NULL
        )""")
        self.db.executemany("INSERT INTO Ventas VALUES (?, ?, 'P01', 1, 10)", [
          (1, "2026-12-15 23:59:59"), (2, "2026-12-16 00:00:00"),
          (3, "2026-12-16 23:59:59"), (4, "2026-12-16 23:59:59"),
          (5, "2026-12-17 00:00:00"),
        ])
        self.db.execute(MIGRATION)

    def ids(self, inicio="2026-12-16", fin="2026-12-17", limite=200):
        p = dict(Inicio=inicio + " 00:00:00", Fin=fin + " 00:00:00", Limite=limite)
        return [row[0] for row in self.db.execute(QUERY, p)]

    def test_limites_y_orden(self):
        self.assertEqual(self.ids(), [4, 3, 2])

    def test_limite(self):
        self.assertEqual(self.ids(limite=1), [4])

    def test_dia_sin_ventas(self):
        self.assertEqual(self.ids("2026-12-18", "2026-12-19"), [])

    def test_fin_de_ano(self):
        self.db.execute("INSERT INTO Ventas VALUES (6, '2026-12-31 23:59:59', 'P01', 1, 10)")
        self.db.execute("INSERT INTO Ventas VALUES (7, '2027-01-01 00:00:00', 'P01', 1, 10)")
        self.assertEqual(self.ids("2026-12-31", "2027-01-01"), [6])

    def test_migracion_repetible(self):
        self.db.execute(MIGRATION)
        self.assertEqual(self.ids(), [4, 3, 2])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM Ventas").fetchone()[0], 5)

    def test_plan_usa_indice_sin_orden_temporal(self):
        p = dict(Inicio="2026-12-16 00:00:00", Fin="2026-12-17 00:00:00", Limite=200)
        plan = " ".join(row[3] for row in self.db.execute("EXPLAIN QUERY PLAN " + QUERY, p))
        self.assertIn("SEARCH", plan)
        self.assertIn("IDX_VENTAS_FECHA_ID", plan)
        self.assertNotIn("TEMP B-TREE", plan)

if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, flush=True)
    unittest.main(verbosity=2)
