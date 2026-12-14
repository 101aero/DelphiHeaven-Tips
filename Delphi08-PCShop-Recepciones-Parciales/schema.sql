PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS CompraLinea (
  IdLinea INTEGER PRIMARY KEY,
  IdPedido INTEGER NOT NULL CHECK (typeof(IdPedido) = 'integer' AND IdPedido > 0),
  Producto TEXT NOT NULL CHECK (length(trim(Producto)) > 0),
  Unidades INTEGER NOT NULL CHECK (typeof(Unidades) = 'integer' AND Unidades BETWEEN 1 AND 2147483647)
);
CREATE INDEX IF NOT EXISTS IX_CompraLinea_Pedido ON CompraLinea(IdPedido);
CREATE TABLE IF NOT EXISTS CompraRecepcion (
  IdLinea INTEGER NOT NULL REFERENCES CompraLinea(IdLinea),
  Albaran TEXT NOT NULL CHECK (length(trim(Albaran)) > 0),
  Unidades INTEGER NOT NULL CHECK (typeof(Unidades) = 'integer' AND Unidades BETWEEN 1 AND 2147483647),
  PRIMARY KEY (IdLinea, Albaran)
);
