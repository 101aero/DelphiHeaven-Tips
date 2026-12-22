unit uLineasHuerfanas;

interface
uses
  FireDAC.Comp.Client;

procedure AbrirLineasSinVenta(Q: TFDQuery);
function ControlFKActivo(Q: TFDQuery): Boolean;

implementation
uses
  System.SysUtils;

const
  SQLLineasSinVenta =
    'SELECT l.IdLinea, l.IdVenta, l.CodigoProducto, l.Cantidad, l.TotalLinea ' +
    'FROM main.LINEAS_VENTA l ' +
    'WHERE NOT EXISTS (SELECT 1 FROM main.VENTAS v WHERE v.Id = l.IdVenta) ' +
    'ORDER BY l.IdLinea';
  SQLControlFK = 'PRAGMA foreign_keys';

procedure Preparar(Q: TFDQuery);
begin
  if not Assigned(Q) then
    raise EArgumentNilException.Create('Consulta');
  if not Assigned(Q.Connection) then
    raise EArgumentException.Create('Asigna una conexión FireDAC');
  Q.Close;
  Q.UpdateOptions.ReadOnly := True;
end;

procedure AbrirLineasSinVenta(Q: TFDQuery);
begin
  Preparar(Q);
  Q.SQL.Text := SQLLineasSinVenta;
  Q.Open;
end;

function ControlFKActivo(Q: TFDQuery): Boolean;
begin
  Preparar(Q);
  Q.SQL.Text := SQLControlFK;
  Q.Open;
  try
    if Q.IsEmpty then
      raise Exception.Create('SQLite no devuelve el estado de foreign_keys');
    if Q.Fields[0].IsNull then
      raise Exception.Create('Estado de foreign_keys desconocido');
    Result := Q.Fields[0].AsInteger = 1;
  finally
    Q.Close;
  end;
end;

end.
