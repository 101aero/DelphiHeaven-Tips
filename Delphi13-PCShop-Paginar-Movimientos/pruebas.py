import re, sqlite3, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PAS = (ROOT/'uPaginaMovimientos.pas').read_text()
FIRST, NEXT = (re.search(r"SQL"+p+r" = '([^']+)';", PAS).group(1)
               for p in ('Primera','Siguiente'))
INDEX = (ROOT/'indice.sql').read_text()
SCHEMA = """CREATE TABLE MOVIMIENTOS_STOCK(
 IdMovimiento INTEGER PRIMARY KEY AUTOINCREMENT, Fecha TEXT NOT NULL,
 CodigoProducto TEXT NOT NULL, Tipo TEXT NOT NULL, Cantidad INTEGER NOT NULL,
 Motivo TEXT NOT NULL, IdVenta INTEGER)"""
class Paginacion(unittest.TestCase):
 def setUp(self):
  self.tmp = tempfile.TemporaryDirectory()
  self.addCleanup(self.tmp.cleanup)
  self.path = Path(self.tmp.name)/'test.sqlite'
  self.db = sqlite3.connect(self.path)
  self.addCleanup(self.db.close)
  self.db.execute(SCHEMA)
  self.db.executescript(INDEX)
  for c in ('A','B','A','A','B','A','A'):
   self.insert(self.db,c)
  self.db.commit()
 def insert(self,db,c):
  return db.execute("INSERT INTO MOVIMIENTOS_STOCK(Fecha,CodigoProducto,Tipo,Cantidad,Motivo) VALUES ('2026-12-20 10:00:00',?,'ENTRADA',1,'Prueba')",(c,)).lastrowid
 def page(self,c='A',n=2,before=0):
  rows=self.db.execute(NEXT if before else FIRST,dict(codigo=c,tope=n+1,antes=before)).fetchall()
  shown=[r[0] for r in rows[:n]]
  return shown, shown[-1] if len(rows)>n else None
 def test_paginas_y_ultima_incompleta(self):
  self.assertEqual(self.page(),([7,6],6))
  self.assertEqual(self.page(before=6),([4,3],3))
  self.assertEqual(self.page(before=3),([1],None))
 def test_alta_concurrente_no_desplaza_paginas(self):
  p,cursor=self.page()
  with sqlite3.connect(self.path) as other:
   new=self.insert(other,'A')
  self.assertEqual(p,[7,6])
  self.assertEqual(self.page(before=cursor),([4,3],3))
  self.assertEqual(self.page()[0],[new,7])
 def test_cantidad_exacta_sin_pagina_extra(self):
  self.assertEqual(self.page(c='B'),([5,2],None))
 def test_sin_movimientos(self):
  self.assertEqual(self.page(c='Z'),([],None))
 def test_cursor_superior_a_int32(self):
  self.db.execute("INSERT INTO MOVIMIENTOS_STOCK VALUES(2147483649,'2026-12-20','A','ENTRADA',1,'Prueba',NULL)")
  self.assertEqual(self.page(n=1),([2147483649],2147483649))
  self.assertEqual(self.page(n=1,before=2147483649)[0],[7])
 def test_indice_repetible_y_plan(self):
  self.db.executescript(INDEX)
  for sql in (FIRST,NEXT):
   plan=' '.join(str(r[-1]) for r in self.db.execute('EXPLAIN QUERY PLAN '+sql,dict(codigo='A',tope=3,antes=6)))
   self.assertIn('IX_MOV_STOCK_COD_ID',plan)
   self.assertNotIn('TEMP B-TREE',plan)
if __name__=='__main__':
 print('SQLite',sqlite3.sqlite_version)
 unittest.main(verbosity=2)
