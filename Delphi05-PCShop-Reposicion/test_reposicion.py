"""Prueba exactamente las constantes SQL de la unidad Object Pascal."""
import re
import sqlite3
import unittest
from pathlib import Path

SOURCE = Path(__file__).with_name("PCShopReposicion.pas").read_text(encoding="utf-8")


def sql(name):
    match = re.search(r"^  Sql" + name + r" =\n(.*?);\n", SOURCE, re.M | re.S)
    if not match:
        raise ValueError(f"No se encontró Sql{name}")
    return "\n".join(s.replace("''", "'") for s in re.findall(
        r"^    '((?:''|[^'\n])*)'", match[1], re.M))


class ReposicionTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("CREATE TABLE PRODUCTOS(Codigo TEXT NOT NULL PRIMARY KEY, Nombre TEXT NOT NULL, Stock INTEGER NOT NULL)")
        self.db.executemany("INSERT INTO PRODUCTOS VALUES(?,?,?)",
                            [(c, c, n) for c, n in [("A", 2), ("B", 0), ("C", 9),
                                                     ("D", 0), ("Q'1", 1)]])
        self.db.execute(sql("CreatePolicy"))

    def put(self, codigo, punto, objetivo):
        return self.db.execute(sql("PutPolicy"), {"Codigo": codigo,
                               "PuntoPedido": punto, "StockObjetivo": objetivo}).rowcount

    def report(self, n=500):
        return [(r[0], r[-1]) for r in self.db.execute(sql("Report"), {"MaxFilas": n})]

    def test_umbral_inclusivo_y_diferencia(self):
        self.put("A", 2, 8)
        self.assertEqual(self.report(), [("A", 6)])

    def test_excluye_stock_suficiente_y_sin_politica(self):
        self.put("C", 2, 12)
        self.assertEqual(self.report(), [])

    def test_orden_desempate_y_limite(self):
        for c, p, t in [("A", 2, 8), ("B", 1, 6), ("D", 3, 10)]:
            self.put(c, p, t)
        self.assertEqual(self.report(), [("D", 10), ("A", 6), ("B", 6)])
        self.assertEqual(self.report(2), [("D", 10), ("A", 6)])

    def test_upsert_y_codigo_parametrizado(self):
        self.assertEqual(self.put("Q'1", 1, 3), 1)
        self.assertEqual(self.put("Q'1", 1, 8), 1)
        self.assertEqual(self.report(), [("Q'1", 7)])

    def test_codigo_inexistente_no_inserta(self):
        self.assertEqual(self.put("F", 1, 5), 0)

    def test_reglas_rechazan_entradas_invalidas(self):
        for punto, objetivo in [(-1, 1), (2, 2), (2, 1), (1.5, 5), (1, 2147483648)]:
            with self.subTest(punto=punto, objetivo=objetivo):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.put("A", punto, objetivo)

    def test_migracion_repetible_borrado_y_consulta_no_escribe(self):
        self.put("A", 2, 8)
        self.db.execute(sql("CreatePolicy"))
        writes = self.db.total_changes
        self.assertEqual(self.report(), [("A", 6)])
        self.assertEqual(self.db.total_changes, writes)
        self.db.execute("DELETE FROM PRODUCTOS WHERE Codigo=?", ("A",))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM POLITICAS_REPOSICION").fetchone()[0], 0)


if __name__ == "__main__":
    print(f"SQLite {sqlite3.sqlite_version}", flush=True)
    unittest.main(verbosity=2)
