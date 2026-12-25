unit PCShopBusquedaLiteral;

interface

uses
  System.SysUtils, FireDAC.Comp.Client;

{ Devuelve una consulta abierta de solo lectura.
  El llamador debe liberar la consulta antes de cerrar la conexion. }
function BuscarProductosLiterales(const AConnection: TFDConnection;
  const ATexto: string): TFDQuery;

implementation

const
  SQLBusqueda =
    'SELECT Codigo, Nombre, Precio, Stock ' +
    'FROM PRODUCTOS ' +
    'WHERE Codigo = :Codigo ' +
    '   OR Nombre LIKE (''%'' || replace(replace(replace(:Nombre, ''~'', ''~~''), ''%'', ''~%''), ''_'', ''~_'') || ''%'') ESCAPE ''~'' ' +
    'ORDER BY Codigo ' +
    'LIMIT 100';

function BuscarProductosLiterales(const AConnection: TFDConnection;
  const ATexto: string): TFDQuery;
var
  Q: TFDQuery;
  Texto: string;
begin
  if AConnection = nil then
    raise EArgumentNilException.Create('Falta la conexion');
  if not AConnection.Connected then
    raise EInvalidOp.Create('Conexion cerrada');
  Texto := Trim(ATexto);
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConnection;
    Q.UpdateOptions.ReadOnly := True;
    Q.SQL.Text := SQLBusqueda;
    Q.ParamByName('Codigo').AsString := Texto;
    Q.ParamByName('Nombre').AsString := Texto;
    Q.Open;
    Result := Q;
  except
    Q.Free;
    raise;
  end;
end;

end.
