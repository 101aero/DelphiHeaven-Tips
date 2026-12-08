program DemoMigracion;

{$APPTYPE CONSOLE}

uses
  System.SysUtils,
  System.IOUtils,
  FireDAC.Comp.Client,
  FireDAC.Phys.SQLite,
  FireDAC.Stan.Def,
  FireDAC.ConsoleUI.Wait,
  MigracionVentas in 'MigracionVentas.pas';

var
  C: TFDConnection;
  Driver: TFDPhysSQLiteDriverLink;
  DB: string;
begin
  try
    if (ParamCount = 0) or (ParamCount > 2) then
      raise Exception.Create('Uso: DemoMigracion <demo.sqlite> [--fallo]');
    if (ParamCount = 2) and not SameText(ParamStr(2), '--fallo') then
      raise Exception.Create('Opcion desconocida');
    DB := ExpandFileName(ParamStr(1));
    if not TFile.Exists(DB) then
      raise Exception.Create('Crea primero la base sintetica con verificar.py');
    Driver := TFDPhysSQLiteDriverLink.Create(nil);
    try
      C := TFDConnection.Create(nil);
      try
        C.LoginPrompt := False;
        C.Params.Values['DriverID'] := 'SQLite';
        C.Params.Values['Database'] := DB;
        C.Params.Values['OpenMode'] := 'ReadWrite';
        C.Connected := True;
        MigrarVentas(C, ParamCount = 2);
        Writeln('Migracion confirmada: version 2');
      finally
        C.Free;
      end;
    finally
      Driver.Free;
    end;
  except
    on E: Exception do
    begin
      Writeln(E.Message);
      ExitCode := 1;
    end;
  end;
end.
