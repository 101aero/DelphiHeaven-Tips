unit PCShopVentaSegura;

interface

uses System.SysUtils, FireDAC.Comp.Client;

type
  TResultadoVenta = (rvRegistrada, rvYaRegistrada);

procedure ConfigurarSQLite(AConn: TFDConnection; const ADatabase: string);
function RegistrarVenta(AConn: TFDConnection; const AToken: string;
  AProducto, ACantidad: Integer): TResultadoVenta;

implementation

procedure ConfigurarSQLite(AConn: TFDConnection; const ADatabase: string);
begin
  if AConn.Connected then
    raise EInvalidOp.Create('Configura antes de abrir la conexión');
  AConn.LoginPrompt := False;
  AConn.Params.Clear;
  AConn.Params.Values['DriverID'] := 'SQLite';
  AConn.Params.Values['Database'] := ADatabase;
  AConn.Params.Values['OpenMode'] := 'ReadWrite';
  AConn.Params.Values['LockingMode'] := 'Normal';
  AConn.Params.Values['ForeignKeys'] := 'On';
  AConn.Params.Values['BusyTimeout'] := '1200';
  AConn.UpdateOptions.LockWait := True;
end;

function RegistrarVenta(AConn: TFDConnection; const AToken: string;
  AProducto, ACantidad: Integer): TResultadoVenta;
var
  Q: TFDQuery;
  Insertadas: Integer;
begin
  if not AConn.Connected or AConn.InTransaction then
    raise EInvalidOp.Create('Usa una conexión abierta sin transacción previa');
  if (Trim(AToken) = '') or (AProducto <= 0) or (ACantidad <= 0) then
    raise EArgumentException.Create('Token, producto o cantidad inválidos');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConn;
    AConn.StartTransaction;
    try
      Q.SQL.Text := 'INSERT INTO venta(token, producto_id, cantidad) ' +
        'VALUES (:t, :p, :n) ON CONFLICT(token) DO NOTHING';
      Q.ParamByName('t').AsString := AToken;
      Q.ParamByName('p').AsInteger := AProducto;
      Q.ParamByName('n').AsInteger := ACantidad;
      Q.ExecSQL;
      Insertadas := Q.RowsAffected;
      if Insertadas = 0 then
      begin
        Q.SQL.Text := 'SELECT producto_id, cantidad FROM venta WHERE token = :t';
        Q.ParamByName('t').AsString := AToken;
        Q.Open;
        if Q.Eof then
          raise EInvalidOp.Create('No se pudo conciliar la venta');
        if (Q.FieldByName('producto_id').AsInteger <> AProducto) or
          (Q.FieldByName('cantidad').AsInteger <> ACantidad) then
          raise EInvalidOp.Create('El identificador ya pertenece a otra operación');
        Q.Close;
        Result := rvYaRegistrada;
      end
      else
      begin
        if Insertadas <> 1 then
          raise EInvalidOp.Create('Resultado inesperado al registrar la venta');
        Q.SQL.Text := 'UPDATE producto SET stock = stock - :n1 ' +
          'WHERE id = :p AND stock >= :n2';
        Q.ParamByName('n1').AsInteger := ACantidad;
        Q.ParamByName('p').AsInteger := AProducto;
        Q.ParamByName('n2').AsInteger := ACantidad;
        Q.ExecSQL;
        if Q.RowsAffected <> 1 then
          raise EInvalidOp.Create('No hay stock suficiente');
        Q.SQL.Text := 'INSERT INTO movimiento(token, delta) VALUES (:t, :d)';
        Q.ParamByName('t').AsString := AToken;
        Q.ParamByName('d').AsInteger := -ACantidad;
        Q.ExecSQL;
        Result := rvRegistrada;
      end;
      AConn.Commit;
    except
      Q.Close;
      if AConn.InTransaction then
      begin
        try
          AConn.Rollback;
        except
          on ERollback: Exception do
            raise EInvalidOp.Create('No se pudo revertir: descarta la conexión y concilia por token. ' +
              ERollback.Message);
        end;
      end;
      raise; { El servicio no vuelve a ejecutar una venta automáticamente. }
    end;
  finally
    Q.Free;
  end;
end;

end.
