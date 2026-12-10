unit PCShopBackupSQLite;

interface

procedure CrearCopiaVerificada(const Origen, Destino: string);

implementation

uses
  System.SysUtils, System.Classes, System.IOUtils, Winapi.Windows,
  FireDAC.Comp.Client, FireDAC.Phys.SQLite;

procedure AbrirSoloLectura(C: TFDConnection; const Ruta: string);
begin
  C.LoginPrompt := False;
  C.Params.Values['DriverID'] := 'SQLite';
  C.Params.Values['Database'] := Ruta;
  C.Params.Values['OpenMode'] := 'ReadOnly';
  C.Params.Values['BusyTimeout'] := '1500';
  C.UpdateOptions.LockWait := True;
  C.Connected := True;
end;

procedure CrearCopiaVerificada(const Origen, Destino: string);
var
  Original, Final, Temporal: string;
  Id: TGUID;
  C, V: TFDConnection;
  Q: TFDQuery;
begin
  Original := ExpandFileName(Origen);
  Final := ExpandFileName(Destino);
  if not TFile.Exists(Original) then
    raise EArgumentException.Create('No existe la base de origen');
  if SameText(Original, Final) or TFile.Exists(Final) or TDirectory.Exists(Final) then
    raise EArgumentException.Create('Elige un nombre nuevo para la copia');
  if not TDirectory.Exists(ExtractFileDir(Final)) then
    raise EArgumentException.Create('No existe el directorio de destino');
  if CreateGUID(Id) <> 0 then
    raise EInvalidOp.Create('No se pudo reservar el nombre temporal');
  Temporal := Final + '.' + GUIDToString(Id) + '.tmp';

  C := TFDConnection.Create(nil);
  V := nil;
  Q := nil;
  try
    V := TFDConnection.Create(nil);
    Q := TFDQuery.Create(nil);
    AbrirSoloLectura(C, Original);
    Q.Connection := C;
    Q.SQL.Text := 'VACUUM INTO :ruta';
    Q.ParamByName('ruta').AsString := Temporal;
    Q.ExecSQL;
    C.Close;

    AbrirSoloLectura(V, Temporal);
    Q.Connection := V;
    Q.SQL.Text := 'PRAGMA integrity_check';
    Q.Open;
    if Q.Eof or not SameText(Q.Fields[0].AsString, 'ok') then
      raise EInvalidOp.Create('La comprobación de integridad no ha pasado');
    Q.Next;
    if not Q.Eof then
      raise EInvalidOp.Create('Se detectaron errores de integridad adicionales');
    Q.Close;
    Q.SQL.Text := 'PRAGMA foreign_key_check';
    Q.Open;
    if not Q.Eof then
      raise EInvalidOp.Create('La copia contiene referencias incoherentes');
    Q.Close;
    V.Close;

    // En el mismo directorio, sin fallar silenciosamente ni reemplazar otro archivo.
    if not MoveFile(PChar(Temporal), PChar(Final)) then
      RaiseLastOSError;
  finally
    Q.Free;
    V.Free;
    C.Free;
    if TFile.Exists(Temporal) then
      DeleteFile(PChar(Temporal)); // Solo el temporal de esta operación.
  end;
end;

end.
