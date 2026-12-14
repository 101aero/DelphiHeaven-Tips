unit PCShopEstadoCompras;

interface

uses FireDAC.Comp.Client;

procedure AbrirEstadoCompra(AQuery: TFDQuery; AIdPedido: Int64);

implementation

uses System.SysUtils, Data.DB, FireDAC.Stan.Param;

const
  SQL_ESTADO =
    'WITH Totales AS (' + #10 +
    '  SELECT L.IdLinea, L.Producto, L.Unidades AS Pedidas,' + #10 +
    '         COALESCE(SUM(R.Unidades), 0) AS Recibidas' + #10 +
    '  FROM CompraLinea L' + #10 +
    '  LEFT JOIN CompraRecepcion R ON R.IdLinea = L.IdLinea' + #10 +
    '  WHERE L.IdPedido = :Pedido' + #10 +
    '  GROUP BY L.IdLinea, L.Producto, L.Unidades' + #10 +
    ')' + #10 +
    'SELECT IdLinea, Producto, Pedidas, Recibidas,' + #10 +
    '       MAX(Pedidas - Recibidas, 0) AS Pendientes,' + #10 +
    '       MAX(Recibidas - Pedidas, 0) AS Exceso,' + #10 +
    '       CASE WHEN Recibidas > Pedidas THEN ''EXCESO''' + #10 +
    '            WHEN Recibidas = Pedidas THEN ''COMPLETA''' + #10 +
    '            WHEN Recibidas = 0 THEN ''PENDIENTE''' + #10 +
    '            ELSE ''PARCIAL'' END AS Estado' + #10 +
    'FROM Totales' + #10 +
    'ORDER BY IdLinea';

procedure AbrirEstadoCompra(AQuery: TFDQuery; AIdPedido: Int64);
begin
  if not Assigned(AQuery) then
    raise EArgumentNilException.Create('AQuery');
  if AIdPedido <= 0 then
    raise EArgumentOutOfRangeException.Create('AIdPedido debe ser positivo');
  AQuery.Close;
  AQuery.ParamCheck := True;
  AQuery.SQL.Text := SQL_ESTADO;
  AQuery.ParamByName('Pedido').AsLargeInt := AIdPedido;
  AQuery.Open;
end;

end.
