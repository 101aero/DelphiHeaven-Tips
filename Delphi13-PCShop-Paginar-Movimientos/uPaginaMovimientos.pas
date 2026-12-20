unit uPaginaMovimientos;

interface

uses
  FireDAC.Comp.Client;

procedure AbrirPaginaMovimientos(Q: TFDQuery; const Codigo: string;
  Tamano: Integer; AntesDe: Int64 = 0);

implementation

uses
  System.SysUtils;

const
  SQLPrimera = 'SELECT IdMovimiento, Fecha, Tipo, Cantidad, Motivo, IdVenta FROM MOVIMIENTOS_STOCK WHERE CodigoProducto = :codigo ORDER BY IdMovimiento DESC LIMIT :tope';
  SQLSiguiente = 'SELECT IdMovimiento, Fecha, Tipo, Cantidad, Motivo, IdVenta FROM MOVIMIENTOS_STOCK WHERE CodigoProducto = :codigo AND IdMovimiento < :antes ORDER BY IdMovimiento DESC LIMIT :tope';

procedure AbrirPaginaMovimientos(Q: TFDQuery; const Codigo: string;
  Tamano: Integer; AntesDe: Int64);
begin
  if not Assigned(Q) then
    raise EArgumentNilException.Create('Consulta');
  if not Assigned(Q.Connection) then
    raise EArgumentException.Create('Asigna la conexión FireDAC antes de abrir');
  if (Codigo = '') or (Tamano < 1) or (Tamano > 100) or (AntesDe < 0) then
    raise EArgumentException.Create('Código, tamaño de página o cursor inválido');

  Q.Close;
  Q.UpdateOptions.ReadOnly := True;
  if AntesDe = 0 then
    Q.SQL.Text := SQLPrimera
  else
    Q.SQL.Text := SQLSiguiente;
  Q.ParamByName('codigo').AsString := Codigo;
  Q.ParamByName('tope').AsInteger := Tamano + 1;
  if AntesDe > 0 then
    Q.ParamByName('antes').AsLargeInt := AntesDe;
  Q.Open;
end;

end.
