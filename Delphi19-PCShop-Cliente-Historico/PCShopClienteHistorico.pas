unit PCShopClienteHistorico;

interface

uses
  System.SysUtils, FireDAC.Comp.Client, FireDAC.Stan.Param;

// Consultas abiertas de solo lectura; el llamador debe liberarlas.
function ListarVentasConCliente(const AConnection: TFDConnection;
  AIdClienteFiltro: Integer = 0): TFDQuery;
function BuscarVentasConCliente(const AConnection: TFDConnection;
  const ATexto: string): TFDQuery;

implementation

const
  SQLBase =
    'SELECT v.Id AS IdVenta, v.IdCliente, v.Fecha, v.CodigoProducto, ' +
    '       COALESCE(p.Nombre, ''(producto no disponible)'') AS Producto, ' +
    '       CASE WHEN v.IdCliente IS NULL THEN ''(sin cliente asignado)'' ' +
    '            WHEN c.IdCliente IS NULL THEN ''(cliente no disponible)'' ' +
    '            ELSE c.Nombre END AS Cliente, ' +
    '       v.Cantidad, v.PrecioUnitario, v.Total ' +
    'FROM VENTAS v ' +
    'LEFT JOIN PRODUCTOS p ON p.Codigo = v.CodigoProducto ' +
    'LEFT JOIN CLIENTES c ON c.IdCliente = v.IdCliente ';
  SQLListado =
    'WHERE (:IdClienteFiltro = 0 OR v.IdCliente = :IdClienteFiltro) ' +
    'ORDER BY v.Id DESC';
  SQLBuscar =
    'WHERE v.CodigoProducto = :Codigo OR p.Nombre LIKE :Nombre ' +
    'ORDER BY v.Id DESC';

function CrearConsulta(const AConnection: TFDConnection;
  const ASQL: string): TFDQuery;
begin
  if AConnection = nil then
    raise EArgumentNilException.Create('Falta la conexion');
  if not AConnection.Connected then
    raise EInvalidOp.Create('Conexion cerrada');
  Result := TFDQuery.Create(nil);
  try
    Result.Connection := AConnection;
    Result.UpdateOptions.ReadOnly := True;
    Result.ParamBindMode := pbByName;
    Result.SQL.Text := ASQL;
  except
    Result.Free;
    raise;
  end;
end;

function ListarVentasConCliente(const AConnection: TFDConnection;
  AIdClienteFiltro: Integer): TFDQuery;
begin
  if AIdClienteFiltro < 0 then
    raise EArgumentException.Create('Filtro negativo');
  Result := CrearConsulta(AConnection, SQLBase + SQLListado);
  try
    Result.ParamByName('IdClienteFiltro').AsInteger := AIdClienteFiltro;
    Result.Open;
  except
    Result.Free;
    raise;
  end;
end;

function BuscarVentasConCliente(const AConnection: TFDConnection;
  const ATexto: string): TFDQuery;
var
  Texto: string;
begin
  Texto := Trim(ATexto);
  Result := CrearConsulta(AConnection, SQLBase + SQLBuscar);
  try
    Result.ParamByName('Codigo').AsString := Texto;
    Result.ParamByName('Nombre').AsString := '%' + Texto + '%';
    Result.Open;
  except
    Result.Free;
    raise;
  end;
end;

end.
