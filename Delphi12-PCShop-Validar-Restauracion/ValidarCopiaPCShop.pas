unit ValidarCopiaPCShop;
interface
function ComprobarEsquemaCopia(const Ruta, ConsultaFija: string;
  out Diagnostico: string): Boolean;
implementation
uses System.SysUtils, FireDAC.Comp.Client, FireDAC.Phys.SQLite;

function ComprobarEsquemaCopia(const Ruta, ConsultaFija: string;
  out Diagnostico: string): Boolean;
var
  C: TFDConnection;
  Q: TFDQuery;
  Driver: TFDPhysSQLiteDriverLink;
begin
  Result := False;
  Diagnostico := '';
  if not FileExists(Ruta) then
  begin
    Diagnostico := 'No se encuentra el archivo seleccionado.';
    Exit;
  end;
  Driver := TFDPhysSQLiteDriverLink.Create(nil);
  try
   try
    C := TFDConnection.Create(nil);
    try
      C.LoginPrompt := False;
      C.Params.Values['DriverID'] := 'SQLite';
      C.Params.Values['Database'] := ExpandFileName(Ruta);
      C.Params.Values['OpenMode'] := 'ReadOnly';
      C.Connected := True;
      Q := TFDQuery.Create(nil);
      try
        Q.Connection := C;
        Q.SQL.Text := ConsultaFija;
        Q.Open;
        while not Q.Eof do
        begin
          if Diagnostico <> '' then Diagnostico := Diagnostico + ', ';
          Diagnostico := Diagnostico + Q.Fields[0].AsString + '.' +
            Q.Fields[1].AsString;
          Q.Next;
        end;
        Result := Diagnostico = '';
        if not Result then
          Diagnostico := 'Falta el esquema minimo de PC Shop: ' + Diagnostico;
      finally
        Q.Free;
      end;
    finally
      C.Free;
    end;
   except
     on E: Exception do
       Diagnostico := 'No se pudo comprobar el esquema: ' + E.Message;
   end;
  finally
    Driver.Free;
  end;
end;
end.
