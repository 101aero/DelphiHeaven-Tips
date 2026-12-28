unit PCShopClienteValido;

interface

uses System.SysUtils, Data.DB, FireDAC.Comp.Client, FireDAC.Stan.Param;

// Solo inserta la cabecera. La transaccion pertenece a RegistrarVenta.
function InsertarCabeceraVenta(
  AConnection: TFDConnection; const AFecha, ACodigo: string;
  AIdCliente, ACantidad: Integer; APrecio, ATotal: Double): Boolean;

implementation

function InsertarCabeceraVenta(
  AConnection: TFDConnection; const AFecha, ACodigo: string;
  AIdCliente, ACantidad: Integer; APrecio, ATotal: Double): Boolean;
var
  Q: TFDQuery;
begin
  if not AConnection.InTransaction then
    raise Exception.Create('Se requiere la transaccion de venta.');
  if AIdCliente < 0 then
    raise EArgumentException.Create('Identificador de cliente incorrecto.');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConnection;
    Q.ParamBindMode := pbByName;
    Q.SQL.Text :=
      'INSERT INTO VENTAS (Fecha, IdCliente, CodigoProducto, ' +
      'Cantidad, PrecioUnitario, Total, Trazable) ' +
      'SELECT :Fecha, :IdCliente, :CodigoProducto, :Cantidad, ' +
      ':PrecioUnitario, :Total, 1 ' +
      'WHERE :IdCliente IS NULL OR ' +
      '(:IdCliente > 0 AND EXISTS (SELECT 1 FROM CLIENTES c ' +
      'WHERE c.IdCliente = :IdCliente))';
    Q.ParamByName('Fecha').AsString := AFecha;
    Q.ParamByName('CodigoProducto').AsString := ACodigo;
    Q.ParamByName('IdCliente').DataType := ftInteger;
    if AIdCliente = 0 then
      Q.ParamByName('IdCliente').Clear
    else
      Q.ParamByName('IdCliente').AsInteger := AIdCliente;
    Q.ParamByName('Cantidad').AsInteger := ACantidad;
    Q.ParamByName('PrecioUnitario').AsFloat := APrecio;
    Q.ParamByName('Total').AsFloat := ATotal;
    Q.ExecSQL;
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
