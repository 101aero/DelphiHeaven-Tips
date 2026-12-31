unit PCShopPrecioVigente;

interface

uses FireDAC.Comp.Client;

{ Sustituye solo el descuento existente. El llamador posee la transaccion,
  debe hacer rollback si Result=False o si hay excepcion. }
function DescontarStockPrecioVigente(AConexion: TFDConnection;
  const ACodigo: string; ACantidad: Integer; APrecioEsperado: Double): Boolean;

implementation

uses System.SysUtils, System.Math, FireDAC.Stan.Param;

function DescontarStockPrecioVigente(AConexion: TFDConnection;
  const ACodigo: string; ACantidad: Integer; APrecioEsperado: Double): Boolean;
var
  Q: TFDQuery;
begin
  if AConexion = nil then
    raise EArgumentException.Create('Conexion no asignada.');
  if not AConexion.InTransaction then
    raise Exception.Create('Se requiere la transaccion de venta activa.');
  if (ACantidad <= 0) or IsNan(APrecioEsperado) or
    IsInfinite(APrecioEsperado) or (APrecioEsperado < 0) then
    raise EArgumentException.Create('Cantidad o precio no validos.');
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.ParamBindMode := pbByName;
    Q.SQL.Text :=
      'UPDATE PRODUCTOS ' +
      'SET Stock = Stock - :Cantidad ' +
      'WHERE Codigo = :CodigoProducto ' +
      'AND typeof(Stock) = ''integer'' AND Stock BETWEEN 0 AND 2147483647 ' +
      'AND :Cantidad BETWEEN 1 AND 2147483647 ' +
      'AND Stock >= :Cantidad ' +
      'AND typeof(Precio) IN (''integer'', ''real'') ' +
      'AND Precio >= 0 AND Precio = :PrecioEsperado';
    Q.ParamByName('CodigoProducto').AsString := ACodigo;
    Q.ParamByName('Cantidad').AsInteger := ACantidad;
    Q.ParamByName('PrecioEsperado').AsFloat := APrecioEsperado;
    Q.ExecSQL;
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
