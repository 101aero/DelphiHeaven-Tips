unit PCShopBorradoProducto;

interface

uses
  System.SysUtils, FireDAC.Comp.Client;

{ La transacción pertenece al llamador. True indica una fila borrada,
  aún pendiente de COMMIT; False significa bloqueo o código inexistente. }
function EliminarProductoSinHistorial(const AConnection: TFDConnection;
  const ACodigo: string): Boolean;

implementation

const
  SQLBorrado =
    'DELETE FROM PRODUCTOS WHERE Codigo = :Codigo AND Stock = 0 ' +
    'AND NOT EXISTS (SELECT 1 FROM VENTAS v WHERE v.CodigoProducto = PRODUCTOS.Codigo) ' +
    'AND NOT EXISTS (SELECT 1 FROM LINEAS_VENTA l WHERE l.CodigoProducto = PRODUCTOS.Codigo) ' +
    'AND NOT EXISTS (SELECT 1 FROM MOVIMIENTOS_STOCK m WHERE m.CodigoProducto = PRODUCTOS.Codigo)';

function EliminarProductoSinHistorial(const AConnection: TFDConnection;
  const ACodigo: string): Boolean;
var
  Q: TFDQuery;
begin
  if AConnection = nil then
    raise EArgumentNilException.Create('Falta la conexion');
  if not AConnection.Connected then
    raise EInvalidOp.Create('Conexion cerrada');
  if not AConnection.InTransaction then
    raise EInvalidOp.Create('Se requiere una transaccion del llamador');
  if Trim(ACodigo) = '' then
    raise EArgumentException.Create('Codigo vacio');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConnection;
    Q.SQL.Text := SQLBorrado;
    Q.ParamByName('Codigo').AsString := ACodigo;
    Q.ExecSQL;
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
