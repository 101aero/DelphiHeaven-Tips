"""Ejecuta el SQL exacto del ejemplo con sqlite3; no ejecuta Delphi."""
import re
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
SQL = dict(re.findall(r"\b(SQLAdd|SQLIndex|SQLVersion) = '([^']+)';",
                      (HERE / "MigracionVentas.pas").read_text()))
assert set(SQL) == {"SQLAdd", "SQLIndex", "SQLVersion"}
FIXTURE = (HERE / "fixture.sql").read_text()
ROWS = [(1, 2590), (2, 7400)]

def create(path):
    if path.exists():
        raise FileExistsError(path)
    with closing(sqlite3.connect(path)) as db:
        db.executescript(FIXTURE)

def migrate(path, fail=False):
    with closing(sqlite3.connect(path, isolation_level=None)) as db:
        db.execute("BEGIN")
        try:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 1:
                for name in ("SQLAdd", "SQLIndex", "SQLVersion"):
                    db.execute(SQL[name])
                if fail:
                    raise RuntimeError("Fallo simulado")
            elif version != 2:
                raise ValueError(f"Version no admitida: {version}")
            db.execute("COMMIT")
        except Exception:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise

def snapshot(path):
    with closing(sqlite3.connect(path)) as db:
        return (
            db.execute("PRAGMA user_version").fetchone()[0],
            [r[1] for r in db.execute("PRAGMA table_info(ventas)")],
            db.execute("SELECT * FROM ventas ORDER BY id").fetchall(),
            [(r[1], bool(r[2])) for r in db.execute("PRAGMA index_list(ventas)")],
        )

class MigracionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "demo.sqlite"
        create(self.path)

    def test_01_migra_y_conserva_ventas(self):
        migrate(self.path)
        self.assertEqual(snapshot(self.path), (
            2, ["id", "total_centimos", "referencia_externa"],
            [(*r, None) for r in ROWS], [("ux_ventas_referencia", True)]))
        with closing(sqlite3.connect(self.path)) as db:
            db.execute("UPDATE ventas SET referencia_externa='A' WHERE id=1")
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE ventas SET referencia_externa='A' WHERE id=2")

    def test_02_repeticion_sin_cambios(self):
        migrate(self.path)
        before = snapshot(self.path)
        migrate(self.path, fail=True)
        self.assertEqual(before, snapshot(self.path))

    def test_03_rollback_reabriendo_bd(self):
        before = snapshot(self.path)
        with self.assertRaises(RuntimeError):
            migrate(self.path, fail=True)
        self.assertEqual(before, snapshot(self.path))

    def test_04_rechaza_versiones_no_admitidas(self):
        for version in (0, 3):
            with self.subTest(version=version):
                with closing(sqlite3.connect(self.path)) as db:
                    db.execute(f"PRAGMA user_version = {version}")
                before = snapshot(self.path)
                with self.assertRaises(ValueError):
                    migrate(self.path)
                self.assertEqual(before, snapshot(self.path))

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] in ("crear", "inspeccionar"):
        path = Path(sys.argv[2])
        if sys.argv[1] == "crear":
            create(path)
        else:
            if not path.is_file():
                raise FileNotFoundError(path)
            print(snapshot(path))
    else:
        print("SQLite:", sqlite3.sqlite_version, flush=True)
        unittest.main(verbosity=2)
