unit MigracionVentas;

interface

uses FireDAC.Comp.Client;

procedure MigrarVentas(const C: TFDConnection; const SimularFallo: Boolean = False);

implementation

uses System.SysUtils;

const
  SQLAdd = 'ALTER TABLE ventas ADD COLUMN referencia_externa TEXT';
  SQLIndex = 'CREATE UNIQUE INDEX ux_ventas_referencia ON ventas(referencia_externa)';
  SQLVersion = 'PRAGMA user_version = 2';

procedure MigrarVentas(const C: TFDConnection; const SimularFallo: Boolean);
var
  V: Integer;
  Q: TFDQuery;
begin
  if not Assigned(C) then
    raise EArgumentNilException.Create('C');
  if not C.Connected or C.InTransaction then
    raise Exception.Create('Se necesita una conexion abierta sin transaccion activa');
  C.StartTransaction;
  try
    Q := TFDQuery.Create(nil);
    try
      Q.Connection := C;
      Q.SQL.Text := 'PRAGMA user_version';
      Q.Open;
      V := Q.Fields[0].AsInteger;
      Q.Close;
    finally
      Q.Free;
    end;
    case V of
      1:
        begin
          C.ExecSQL(SQLAdd);
          C.ExecSQL(SQLIndex);
          C.ExecSQL(SQLVersion);
          if SimularFallo then
            raise Exception.Create('Prueba: fallo antes de confirmar');
        end;
      2: ; // La version objetivo ya esta aplicada.
    else
      raise Exception.CreateFmt('Version no admitida: %d', [V]);
    end;
    C.Commit;
  except
    if C.InTransaction then
      C.Rollback;
    raise;
  end;
end;

end.
