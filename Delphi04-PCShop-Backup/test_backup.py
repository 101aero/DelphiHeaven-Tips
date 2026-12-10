import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing

def open_ro(path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)

def verify(path):
    with closing(open_ro(path)) as db:
        if db.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
            raise ValueError('integridad')
        if db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('referencias inválidas')

def copy_verified(src, out):
    if not src.is_file():
        raise FileNotFoundError(src)
    if src.resolve() == out.resolve() or out.exists():
        raise FileExistsError(out)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        tmpdb = pathlib.Path(tmp) / 'snapshot.db'
        with closing(open_ro(src)) as db:
            db.execute('VACUUM INTO ?', (str(tmpdb),))
        verify(tmpdb)
        # En Linux, link crea el nombre final sin sobrescribir; Delphi usa MoveFile.
        os.link(tmpdb, out)

class Tests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        base = pathlib.Path(td.name)
        self.src, self.out, self.restore = [base / n for n in ('tpv.db','copia.db','restaurada.db')]
        with closing(sqlite3.connect(self.src)) as db:
            db.executescript('CREATE TABLE producto(id INTEGER PRIMARY KEY, stock);'
                             'CREATE TABLE venta(id INTEGER PRIMARY KEY, producto REFERENCES producto(id));'
                             'INSERT INTO producto VALUES (1, 10); INSERT INTO venta VALUES(1,1);')

    def test_copia_restaurable_y_aislada(self):
        copy_verified(self.src, self.out)
        with closing(sqlite3.connect(self.src)) as db:
            db.execute('UPDATE producto SET stock=1')
            db.commit()
        shutil.copyfile(self.out, self.restore)
        verify(self.restore)
        with closing(open_ro(self.restore)) as db:
            self.assertEqual(db.execute('SELECT stock FROM producto JOIN venta ON producto.id=venta.producto').fetchone(), (10,))

    def test_no_sobrescribe_destino(self):
        self.out.write_bytes(b'intacto')
        with self.assertRaises(FileExistsError):
            copy_verified(self.src, self.out)
        self.assertEqual(self.out.read_bytes(), b'intacto')

    def test_rechaza_origen_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            copy_verified(self.src.with_name('ausente.db'), self.out)
        self.assertFalse(self.out.exists())

    def test_detecta_referencias_invalidas_y_no_entrega_copia(self):
        with closing(sqlite3.connect(self.src)) as db:
            db.execute('INSERT INTO venta VALUES(2, 999)')
            db.commit()
        with self.assertRaises(ValueError):
            copy_verified(self.src, self.out)
        self.assertFalse(self.out.exists())

    def test_recoge_cambios_confirmados_en_wal(self):
        with closing(sqlite3.connect(self.src)) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('PRAGMA wal_autocheckpoint=0')
            db.execute('UPDATE producto SET stock=7')
            db.commit()
            self.assertTrue(self.src.with_name('tpv.db-wal').exists())
            copy_verified(self.src, self.out)
        with closing(open_ro(self.out)) as check:
            self.assertEqual(check.execute('SELECT stock FROM producto').fetchone(), (7,))

if __name__ == '__main__':
    unittest.main(verbosity=2)
