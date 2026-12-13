CREATE TABLE IF NOT EXISTS PCSHOP_RECEPCIONES (
  Id INTEGER PRIMARY KEY,
  Proveedor TEXT NOT NULL CHECK (length(trim(Proveedor)) > 0),
  Albaran TEXT NOT NULL CHECK (length(trim(Albaran)) > 0),
  Codigo TEXT NOT NULL CHECK (length(trim(Codigo)) > 0),
  Cantidad INTEGER NOT NULL
    CHECK (typeof(Cantidad) = 'integer' AND Cantidad BETWEEN 1 AND 2147483647),
  CreadaUTC TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (Proveedor, Albaran, Codigo)
);
