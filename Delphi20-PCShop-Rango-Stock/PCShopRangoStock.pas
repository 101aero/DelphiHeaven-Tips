unit PCShopRangoStock;

interface

uses
  System.SysUtils, FireDAC.Comp.Client, FireDAC.Stan.Param;

// Solo actualiza Stock. El llamador posee la transaccion y registra
// exactamente un movimiento antes del COMMIT. False: no modifica filas.
function ActualizarStockEnRango(const AConnection: TFDConnection;
  const ACodigo: string; ACantidad: Integer): Boolean;

implementation

const
  SQLStock =
    'UPDATE PRODUCTOS ' +
    'SET Stock = Stock + :Cantidad ' +
    'WHERE Codigo = :CodigoProducto ' +
    '  AND typeof(Stock) = ''integer'' ' +
    '  AND Stock BETWEEN 0 AND 2147483647 ' +
    '  AND typeof(:Cantidad) = ''integer'' ' +
    '  AND :Cantidad BETWEEN -2147483648 AND 2147483647 ' +
    '  AND :Cantidad <> 0 ' +
    '  AND Stock + :Cantidad BETWEEN 0 AND 2147483647';

function ActualizarStockEnRango(const AConnection: TFDConnection;
  const ACodigo: string; ACantidad: Integer): Boolean;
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
    Q.ParamBindMode := pbByName;
    Q.SQL.Text := SQLStock;
    Q.ParamByName('CodigoProducto').AsString := ACodigo;
    Q.ParamByName('Cantidad').AsInteger := ACantidad;
    Q.ExecSQL;
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
