import re, sqlite3, tempfile, unittest
from pathlib import Path

SOURCE = Path(__file__).with_name("uLineasHuerfanas.pas").read_text()
def sql(name):
 text=SOURCE.split(name+" =",1)[1].split(";",1)[0]
 return "".join(re.findall(r"'([^']*)'",text))
AUDIT=sql("SQLLineasSinVenta")
FK=sql("SQLControlFK")
SCHEMA="""CREATE TABLE VENTAS(Id INTEGER PRIMARY KEY);
CREATE TABLE LINEAS_VENTA(IdLinea INTEGER PRIMARY KEY, IdVenta INTEGER NOT NULL,
 CodigoProducto TEXT NOT NULL, Cantidad INTEGER NOT NULL, TotalLinea REAL NOT NULL,
 FOREIGN KEY(IdVenta) REFERENCES VENTAS(Id));"""
class Auditoria(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory()
  self.addCleanup(self.tmp.cleanup)
  self.path=Path(self.tmp.name)/"test.sqlite"
  self.db=sqlite3.connect(self.path)
  self.addCleanup(self.db.close)
  self.db.execute("PRAGMA foreign_keys=OFF")
  self.db.executescript(SCHEMA)
 def line(self,line_id,sale_id):
  self.db.execute("INSERT INTO LINEAS_VENTA VALUES(?,?,?,2,10.0)",(line_id,sale_id,"P01"))
 def audit(self):
  return [tuple(r) for r in self.db.execute(AUDIT)]
 def test_no_confundir_detalle_valido_con_huerfano(self):
  self.db.execute("INSERT INTO VENTAS VALUES(1)")
  self.line(1,1)
  self.line(2,9)
  self.assertEqual(self.audit(),[(2,9,"P01",2,10.0)])
 def test_varias_lineas_mismo_ticket(self):
  self.line(4,99)
  self.line(8,99)
  self.assertEqual([r[0] for r in self.audit()],[4,8])
 def test_fk_activo_no_repara_datos_anteriores(self):
  self.line(1,9)
  self.db.commit()
  self.db.execute("PRAGMA foreign_keys=ON")
  self.assertEqual(self.db.execute(FK).fetchone(),(1,))
  self.assertEqual([r[0] for r in self.audit()],[1])
  self.assertEqual(self.db.execute("PRAGMA foreign_key_check(LINEAS_VENTA)").fetchone()[:3],("LINEAS_VENTA",1,"VENTAS"))
  with self.assertRaises(sqlite3.IntegrityError):
   self.line(2,9)
 def test_fk_es_por_conexion(self):
  self.db.execute("PRAGMA foreign_keys=ON")
  other=sqlite3.connect(self.path)
  try:
   other.execute("PRAGMA foreign_keys=OFF")
   self.assertEqual(other.execute(FK).fetchone(),(0,))
   self.assertEqual(self.db.execute(FK).fetchone(),(1,))
  finally:
   other.close()
 def test_sin_fk_declarada_tambien_detecta(self):
  self.db.executescript("DROP TABLE LINEAS_VENTA;"+SCHEMA.split(";",1)[1].replace(",\n FOREIGN KEY(IdVenta) REFERENCES VENTAS(Id)",""))
  self.line(1,8)
  self.assertEqual(self.db.execute("PRAGMA foreign_key_check").fetchall(),[])
  self.assertEqual([r[0] for r in self.audit()],[1])
 def test_id_64_bits_y_no_modifica(self):
  self.line(2147483649,2147483650)
  before=self.db.total_changes
  self.db.execute("PRAGMA query_only=ON")
  self.assertEqual(self.audit()[0][:2],(2147483649,2147483650))
  self.assertEqual(self.db.total_changes,before)
 def test_no_confundir_tabla_ausente_con_resultado_limpio(self):
  self.db.execute("DROP TABLE LINEAS_VENTA")
  with self.assertRaises(sqlite3.OperationalError):
   self.audit()

if __name__=="__main__":
 print("SQLite",sqlite3.sqlite_version)
 unittest.main(verbosity=2)
