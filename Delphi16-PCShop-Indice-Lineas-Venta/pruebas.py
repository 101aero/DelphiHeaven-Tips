import re, sqlite3, statistics, time, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PAS = (ROOT/"uIndiceLineasVenta.pas").read_text()
def sql(name):
 raw = PAS.split(name+" =",1)[1].split(";",1)[0]
 return "".join(s.replace("''","'") for s in re.findall(r"'((?:[^']|'')*)'",raw))
HAS_INDEX, CREATE_INDEX = sql("SQLExisteIndice"), sql("SQLCrearIndice")
SCHEMA = (ROOT/"lineas.sql").read_text()
BACKFILL = (ROOT/"backfill-referencia.sql").read_text()
def seed(n):
 db=sqlite3.connect(":memory:")
 db.execute("CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL, PrecioUnitario REAL NOT NULL, Total REAL NOT NULL)")
 db.executescript(SCHEMA)
 db.executemany("INSERT INTO VENTAS VALUES(?, 'P01',1,5,5)",((i,) for i in range(1,n+1)))
 db.executemany("INSERT INTO LINEAS_VENTA(IdVenta,CodigoProducto,Cantidad,PrecioUnitario,TotalLinea) VALUES(?,'P01',1,5,5)",((i,) for i in range(1,n)))
 db.execute("INSERT INTO LINEAS_VENTA(IdVenta,CodigoProducto,Cantidad,PrecioUnitario,TotalLinea) VALUES(1,'P02',1,2,2)")
 db.commit()
 return db
def ensure(db):
 if not db.execute(HAS_INDEX).fetchone()[0]:
  db.execute(CREATE_INDEX)
  if not db.execute(HAS_INDEX).fetchone()[0]:
   raise RuntimeError("No se pudo verificar el indice")
def totals(db):
 return db.execute("SELECT COUNT(*),SUM(TotalLinea),(SELECT COUNT(*) FROM LINEAS_VENTA WHERE IdVenta=1) FROM LINEAS_VENTA").fetchone()

class IndexTest(unittest.TestCase):
 def setUp(self):
  self.db=seed(100)
  self.addCleanup(self.db.close)
 def test_repetible_y_permite_varias_lineas(self):
  ensure(self.db);ensure(self.db)
  self.assertEqual(self.db.execute(HAS_INDEX).fetchone(),(1,))
  self.assertEqual(len(self.db.execute("PRAGMA index_list('LINEAS_VENTA')").fetchall()),1)
  self.assertEqual(totals(self.db)[2],2)
 def test_reutiliza_indice_compuesto_equivalente(self):
  self.db.execute("CREATE INDEX existente ON LINEAS_VENTA(IdVenta,CodigoProducto)")
  ensure(self.db)
  self.assertEqual(self.db.execute("PRAGMA index_list('LINEAS_VENTA')").fetchone()[1],"existente")
  self.assertEqual(len(self.db.execute("PRAGMA index_list('LINEAS_VENTA')").fetchall()),1)
 def test_indice_parcial_no_sirve_al_backfill_general(self):
  self.db.execute("CREATE INDEX parcial ON LINEAS_VENTA(IdVenta) WHERE Cantidad=1")
  self.assertEqual(self.db.execute(HAS_INDEX).fetchone(),(0,))
  ensure(self.db)
  self.assertEqual(self.db.execute(HAS_INDEX).fetchone(),(1,))
 def test_nombre_conflictivo_no_se_declara_exito(self):
  self.db.execute("CREATE INDEX IX_LINEAS_VENTA_IDVENTA ON LINEAS_VENTA(CodigoProducto)")
  with self.assertRaises(RuntimeError): ensure(self.db)
 def test_indice_no_modifica_filas(self):
  before=self.db.execute("SELECT * FROM LINEAS_VENTA ORDER BY IdLinea").fetchall()
  ensure(self.db)
  self.assertEqual(self.db.execute("SELECT * FROM LINEAS_VENTA ORDER BY IdLinea").fetchall(),before)
 def test_backfill_resultados_equivalentes(self):
  copy=sqlite3.connect(":memory:");self.addCleanup(copy.close);self.db.backup(copy)
  ensure(copy)
  for db in (self.db,copy):
   self.assertEqual(db.execute(BACKFILL).rowcount,1)
   self.assertEqual(db.execute(BACKFILL).rowcount,0)
   self.assertEqual(totals(db),(101,502.0,2))
  plan=" ".join(r[-1] for r in copy.execute("EXPLAIN QUERY PLAN "+BACKFILL))
  self.assertIn("IX_LINEAS_VENTA_IDVENTA",plan)

def medir():
 n=10000
 src=seed(n)
 try:
  for indexed in (False,True):
   db=sqlite3.connect(":memory:")
   try:
    src.backup(db)
    if indexed: ensure(db)
    print("index",indexed,"automatic_index",db.execute("PRAGMA automatic_index").fetchone()[0])
    print("plan",db.execute("EXPLAIN QUERY PLAN "+BACKFILL).fetchall())
    t=time.perf_counter();assert db.execute(BACKFILL).rowcount==1;db.commit()
    print("first_ms",round((time.perf_counter()-t)*1000,3))
    times=[]
    for _ in range(5):
     t=time.perf_counter();assert db.execute(BACKFILL).rowcount==0;db.commit();times.append((time.perf_counter()-t)*1000)
    assert totals(db)==(10001,50002.0,2)
    print("median_ms",round(statistics.median(times),3),"totals",totals(db))
   finally: db.close()
 finally: src.close()

if __name__=="__main__":
 import sys
 print("SQLite",sqlite3.sqlite_version,flush=True)
 if "--medir" in sys.argv: medir()
 else: unittest.main(verbosity=2)
