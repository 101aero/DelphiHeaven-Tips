unit PCShopUltimaVenta;

interface

uses FireDAC.Comp.Client;

// Reutiliza una conexion ya abierta, sin modificar consultas de historial.
function ObtenerUltimaVentaResumen(AConnection: TFDConnection): string;

implementation

uses System.SysUtils;

function ObtenerUltimaVentaResumen(AConnection: TFDConnection): string;
var
  Q: TFDQuery;
begin
  if AConnection = nil then
    raise EArgumentException.Create('Se requiere una conexion.');
  if not AConnection.Connected then
    raise EArgumentException.Create('Se requiere una conexion abierta.');
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConnection;
    Q.UpdateOptions.ReadOnly := True;
    Q.SQL.Text :=
      'SELECT Id AS IdVenta, CodigoProducto, Cantidad, Total ' +
      'FROM VENTAS ORDER BY Id DESC LIMIT 1';
    Q.Open;
    if Q.Eof then
      Result := 'No hay ventas registradas.'
    else
      Result := 'Id: ' + Q.FieldByName('IdVenta').AsString +
        ' | Producto: ' + Q.FieldByName('CodigoProducto').AsString +
        ' | Cantidad: ' + Q.FieldByName('Cantidad').AsString +
        ' | Total: ' + FormatFloat('0.00', Q.FieldByName('Total').AsFloat) +
        ' ' + #8364;
  finally
    Q.Free;
  end;
end;

end.
