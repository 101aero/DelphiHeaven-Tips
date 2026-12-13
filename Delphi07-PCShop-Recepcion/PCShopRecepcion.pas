unit PCShopRecepcion;

interface

uses FireDAC.Comp.Client;

procedure RegistrarRecepcion(const Conexion: TFDConnection;
  const Proveedor, Albaran, Codigo: string; Cantidad: Integer);

implementation

uses System.SysUtils;

const
  CInsertar =
    'INSERT INTO PCSHOP_RECEPCIONES ' +
    '(Proveedor, Albaran, Codigo, Cantidad) ' +
    'VALUES (:proveedor, :albaran, :codigo, :cantidad)';
  CActualizar =
    'UPDATE PRODUCTOS SET Stock = Stock + :cantidad ' +
    'WHERE Codigo COLLATE BINARY = :codigo AND typeof(Stock) = ''integer'' ' +
    'AND Stock BETWEEN 0 AND :maximo_anterior';

procedure RegistrarRecepcion(const Conexion: TFDConnection;
  const Proveedor, Albaran, Codigo: string; Cantidad: Integer);
var
  Q: TFDQuery;
  P, A, C: string;
begin
  if (Conexion = nil) or not Conexion.Connected then
    raise EArgumentException.Create('Se necesita una conexion SQLite abierta.');
  if Conexion.InTransaction then
    raise EInvalidOp.Create('La recepcion necesita una transaccion propia.');
  P := Trim(Proveedor);
  A := Trim(Albaran);
  C := Trim(Codigo);
  if (P = '') or (A = '') or (C = '') or (Cantidad <= 0) then
    raise EArgumentException.Create('Identificadores y cantidad positiva obligatorios.');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := Conexion;
    Conexion.StartTransaction;
    try
      Q.SQL.Text := CInsertar;
      Q.ParamByName('proveedor').AsString := P;
      Q.ParamByName('albaran').AsString := A;
      Q.ParamByName('codigo').AsString := C;
      Q.ParamByName('cantidad').AsInteger := Cantidad;
      Q.ExecSQL;
      if Q.RowsAffected <> 1 then
        raise EInvalidOp.Create('No se ha registrado la recepcion.');

      Q.SQL.Text := CActualizar;
      Q.ParamByName('cantidad').AsInteger := Cantidad;
      Q.ParamByName('codigo').AsString := C;
      Q.ParamByName('maximo_anterior').AsInteger := High(Integer) - Cantidad;
      Q.ExecSQL;
      if Q.RowsAffected <> 1 then
        raise EInvalidOp.Create('Producto inexistente o stock fuera de rango.');

      Conexion.Commit;
    except
      if Conexion.InTransaction then
        Conexion.Rollback;
      raise;
    end;
  finally
    Q.Free;
  end;
end;

end.
