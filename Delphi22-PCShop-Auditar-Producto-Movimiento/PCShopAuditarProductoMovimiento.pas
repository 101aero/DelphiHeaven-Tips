unit PCShopAuditarProductoMovimiento;

interface

uses FireDAC.Comp.Client;

// AQuery debe ser una consulta dedicada de solo lectura.
procedure AbrirProductosIncoherentes(AQuery: TFDQuery);

implementation

procedure AbrirProductosIncoherentes(AQuery: TFDQuery);
begin
  AQuery.Close;
  AQuery.UpdateOptions.ReadOnly := True;
  AQuery.SQL.Text :=
    'SELECT v.Id AS IdVenta, m.IdMovimiento, ' +
    'v.CodigoProducto AS ProductoVenta, ' +
    'm.CodigoProducto AS ProductoMovimiento, ' +
    'v.Cantidad AS CantidadVenta, m.Cantidad AS CantidadMovimiento ' +
    'FROM VENTAS v INNER JOIN MOVIMIENTOS_STOCK m ON m.IdVenta = v.Id ' +
    'WHERE v.Trazable = 1 AND m.Tipo = ''SALIDA'' AND m.Motivo = ''Venta'' ' +
    'AND m.CodigoProducto COLLATE BINARY IS NOT v.CodigoProducto ' +
    'ORDER BY v.Id, m.IdMovimiento';
  AQuery.Open;
end;

end.
