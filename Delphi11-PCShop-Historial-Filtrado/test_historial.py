from pathlib import Path
import sqlite3

sql = Path(__file__).with_name("historial.sql").read_text(encoding="utf-8")
con = sqlite3.connect(":memory:")
con.executescript("""
CREATE TABLE ventas_demo(
 id INTEGER PRIMARY KEY, cliente_id INTEGER, producto TEXT NOT NULL,
 unidades INTEGER NOT NULL CHECK(unidades >= 0),
 total_centimos INTEGER NOT NULL CHECK(total_centimos >= 0)
);
INSERT INTO ventas_demo VALUES
 (1,1,'P01',2,5000), (2,1,'P02',1,2500),
 (3,2,'P01',3,15000), (4,NULL,'P03',1,2500);
""")

def vista(todos, cliente, texto):
    texto = texto.strip()
    rows = con.execute(sql, dict(todos=todos, cliente=cliente,
                                buscar=bool(texto), texto=texto)).fetchall()
    return [r[0] for r in rows], sum(r[3] for r in rows), sum(r[4] for r in rows)

cases = [
    ("todos incluye venta anónima", (1,0,""), ([1,2,3,4],7,25000)),
    ("cliente A", (0,1,""), ([1,2],3,7500)),
    ("producto y cliente a la vez", (0,1,"P01"), ([1],2,5000)),
    ("búsqueda global explícita", (1,0,"P01"), ([1,3],5,20000)),
    ("sin coincidencias", (0,1,"P03"), ([],0,0)),
    ("restablecer filtros", (1,0,"  "), ([1,2,3,4],7,25000)),
    ("símbolo literal, no comodín", (1,0,"%"), ([],0,0)),
]
for name, args, expected in cases:
    assert vista(*args) == expected, name
    print("OK:", name)
print("7 comprobaciones SQL:", sqlite3.sqlite_version)
