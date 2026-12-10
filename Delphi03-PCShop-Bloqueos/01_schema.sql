CREATE TABLE producto (id INTEGER PRIMARY KEY, stock INTEGER NOT NULL CHECK (stock >= 0));
CREATE TABLE venta (
  token TEXT PRIMARY KEY NOT NULL,
  producto_id INTEGER NOT NULL REFERENCES producto(id),
  cantidad INTEGER NOT NULL CHECK (cantidad > 0)
);
CREATE TABLE movimiento (
  token TEXT PRIMARY KEY NOT NULL REFERENCES venta(token), delta INTEGER NOT NULL
);
INSERT INTO producto (id, stock) VALUES (1, 10);
