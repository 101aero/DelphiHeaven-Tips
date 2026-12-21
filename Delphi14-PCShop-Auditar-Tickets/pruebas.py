import re, sqlite3, unittest
from pathlib import Path
pas = Path(__file__).with_name("uAuditarTickets.pas").read_text()
raw = pas.split("Consulta =", 1)[1].split(";\n", 1)[0]
SQL = "".join(x.replace("''", "'") for x in re.findall(r"'((?:[^']|'')*)'",raw))
class Auditoria(unittest.TestCase):
 def setUp(self):
  self.db = sqlite3.connect(":memory:")
  self.addCleanup(self.db.close)
  self.db.executescript("""CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY, Fecha TEXT NOT NULL, Total REAL NOT NULL);
  CREATE TABLE LINEAS_VENTA(IdLinea INTEGER PRIMARY KEY, IdVenta INT NOT NULL, TotalLinea REAL NOT NULL);""")
 def venta(self,id,total,lineas,fecha="2026-12-21 12:00:00"):
  self.db.execute("INSERT INTO VENTAS VALUES(?,?,?)",(id,fecha,total))
  self.db.executemany("INSERT INTO LINEAS_VENTA(IdVenta,TotalLinea) VALUES(?,?)",[(id,n) for n in lineas])
 def auditar(self):
  return self.db.execute(SQL,dict(inicio="2026-12-21",fin="2026-12-22")).fetchall()
 def test_decimal_y_linea_redondeada(self):
  self.venta(1,0.30,[0.1,0.2])
  self.venta(2,0.02,[0.005,0.005])
  self.assertEqual(self.auditar(),[])
 def test_descuadre_real_de_un_centimo(self):
  self.venta(1,10.01,[4,6])
  self.assertEqual(self.auditar()[0][2:],(10.01,2,10.0,"DESCUADRE"))
 def test_ticket_sin_lineas_no_equivale_a_linea_gratuita(self):
  self.venta(1,0,[])
  self.venta(2,0,[0])
  self.assertEqual([(r[0],r[4],r[5]) for r in self.auditar()],[(1,None,"SIN_LINEAS")])
 def test_intervalo_incluye_inicio_y_excluye_dia_siguiente(self):
  for id,fecha in enumerate(("2026-12-20 23:59:59","2026-12-21 00:00:00","2026-12-21 23:59:59","2026-12-22 00:00:00"),1):
   self.venta(id,1,[],fecha)
  self.assertEqual([r[0] for r in self.auditar()],[2,3])
 def test_lineas_de_tickets_distintos_no_se_mezclan(self):
  self.venta(1,9,[4,5])
  self.venta(2,12,[9])
  self.assertEqual([(r[0],r[4]) for r in self.auditar()],[(2,9.0)])
 def test_operacion_de_solo_lectura(self):
  self.venta(1,10,[9])
  before=self.db.total_changes
  self.db.execute("PRAGMA query_only=ON")
  self.assertEqual(len(self.auditar()),1)
  self.assertEqual(self.db.total_changes,before)
if __name__=="__main__":
 print("SQLite",sqlite3.sqlite_version)
 unittest.main(verbosity=2)
