import pathlib
import sqlite3
import tempfile
import unittest

SCHEMA = pathlib.Path(__file__).with_name("01_schema.sql").read_text()

def registrar(db, token, producto, cantidad):
    db.execute("BEGIN")
    try:
        inserted = db.execute(
            "INSERT INTO venta VALUES (?, ?, ?) ON CONFLICT(token) DO NOTHING",
            (token, producto, cantidad),
        ).rowcount
        if not inserted:
            fila = db.execute(
                "SELECT producto_id, cantidad FROM venta WHERE token=?", (token,)
            ).fetchone()
            if fila != (producto, cantidad):
                raise ValueError("Token de otra operación")
        else:
            if db.execute("UPDATE producto SET stock=stock-? WHERE id=? AND stock>=?",
                          (cantidad, producto, cantidad)).rowcount != 1:
                raise ValueError("Stock insuficiente")
            db.execute("INSERT INTO movimiento VALUES (?, ?)", (token, -cantidad))
        db.commit()
        return bool(inserted)
    except Exception:
        db.rollback()
        raise

class SaleTest(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        path = pathlib.Path(d.name) / "prueba.sqlite"
        self.a = sqlite3.connect(path, timeout=.05, isolation_level=None)
        self.b = sqlite3.connect(path, timeout=.05, isolation_level=None)
        self.addCleanup(self.a.close)
        self.addCleanup(self.b.close)
        for c in (self.a, self.b):
            c.execute("PRAGMA foreign_keys=ON")
        self.a.executescript(SCHEMA)

    def state(self):
        return (
            self.b.execute("SELECT stock FROM producto WHERE id=1").fetchone()[0],
            self.b.execute("SELECT count(*) FROM venta").fetchone()[0],
            self.b.execute("SELECT count(*) FROM movimiento").fetchone()[0],
        )

    def test_bloqueo_no_deja_venta_y_reintento_funciona(self):
        self.a.execute("BEGIN IMMEDIATE")
        with self.assertRaises(sqlite3.OperationalError) as err:
            registrar(self.b, "A", 1, 2)
        self.assertEqual(err.exception.sqlite_errorcode & 0xFF, sqlite3.SQLITE_BUSY)
        self.a.rollback()
        self.assertEqual(self.state(), (10, 0, 0))
        self.assertTrue(registrar(self.b, "A", 1, 2))
        self.assertEqual(self.state(), (8, 1, 1))

    def test_token_estable_no_duplica(self):
        self.assertTrue(registrar(self.a, "A", 1, 2))
        self.assertFalse(registrar(self.b, "A", 1, 2))
        self.assertEqual(self.state(), (8, 1, 1))

    def test_no_acepta_cambio_de_payload_con_mismo_token(self):
        registrar(self.a, "A", 1, 2)
        with self.assertRaises(ValueError):
            registrar(self.b, "A", 1, 3)
        self.assertEqual(self.state(), (8, 1, 1))

    def test_stock_insuficiente_revierte_la_venta(self):
        with self.assertRaises(ValueError):
            registrar(self.a, "A", 1, 11)
        self.assertEqual(self.state(), (10, 0, 0))

    def test_fallo_al_escribir_movimiento_revierte_stock_y_venta(self):
        self.a.execute(
            "CREATE TRIGGER fallo_laboratorio BEFORE INSERT ON movimiento "
            "BEGIN SELECT RAISE(ABORT, 'fallo de prueba'); END"
        )
        with self.assertRaises(sqlite3.IntegrityError):
            registrar(self.a, "A", 1, 2)
        self.assertEqual(self.state(), (10, 0, 0))

if __name__ == "__main__":
    unittest.main(verbosity=2)
