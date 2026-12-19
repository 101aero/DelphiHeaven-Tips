import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

sql = Path(__file__).with_name("esquema.sql").read_text(encoding="utf-8")
legacy = """
CREATE TABLE productos(codigo TEXT PRIMARY KEY, nombre TEXT, precio REAL, stock INTEGER);
CREATE TABLE ventas(id INTEGER PRIMARY KEY, fecha TEXT, codigoproducto TEXT,
                    cantidad INTEGER, preciounitario REAL, total REAL);
INSERT INTO productos VALUES ('P01','Teclado',25,10);
INSERT INTO ventas VALUES (1,'2026-10-01','P01',2,25,50);
"""

def crear(path, script):
    with sqlite3.connect(path) as db:
        db.executescript(script)

def consultar(path):
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    try:
        assert db.execute('PRAGMA integrity_check').fetchone() == ('ok',)
        return db.execute(sql).fetchall()
    finally:
        db.close()

with TemporaryDirectory() as d:
    root = Path(d)
    old = root / 'historica.sqlite'
    crear(old, legacy)
    original = old.read_bytes()
    assert consultar(old) == []
    print('OK copia histórica sin IdCliente ni lineas')
    foreign = root / 'ajena.sqlite'
    crear(foreign, "CREATE TABLE agenda(id, nombre);")
    assert len(consultar(foreign)) == 10
    print('OK copia íntegra de otra aplicación rechazada')
    half = root / 'incompleta.sqlite'
    crear(half, legacy.replace('total REAL','importe REAL'))
    assert consultar(half) == [('VENTAS','TOTAL')]
    print('OK columna obligatoria ausente')
    view = root / 'vista.sqlite'
    crear(view, legacy + "ALTER TABLE ventas RENAME TO origen; CREATE VIEW ventas AS SELECT * FROM origen;")
    assert len(consultar(view)) == 6
    print('OK una vista no sustituye la tabla requerida')
    assert old.read_bytes() == original
    print('OK la consulta no modifica la copia sintética')
print('Cinco comprobaciones:', sqlite3.sqlite_version)
