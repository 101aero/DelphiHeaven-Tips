unit Logger;

interface

uses
  System.SysUtils,
  System.Classes,
  System.IOUtils;

procedure RegistrarExcepcion(
  const Operacion: string;
  E: Exception
);

function ObtenerRutaLog: string;

implementation

function ObtenerRutaLog: string;
begin
  Result := TPath.Combine(
    ExtractFilePath(ParamStr(0)),
    'application.log'
  );
end;

procedure RegistrarExcepcion(
  const Operacion: string;
  E: Exception
);
var
  LogFile: string;
  Lineas: TStringList;
begin
  LogFile := ObtenerRutaLog;

  Lineas := TStringList.Create;
  try
    if TFile.Exists(LogFile) then
      Lineas.LoadFromFile(LogFile);

    Lineas.Add(FormatDateTime('dd/mm/yyyy hh:nn:ss', Now));
    Lineas.Add('Exception: ' + E.ClassName);
    Lineas.Add('Message: ' + E.Message);
    Lineas.Add('Operation: ' + Operacion);
    Lineas.Add('----------------------------------------');

    Lineas.SaveToFile(LogFile);
  finally
    Lineas.Free;
  end;
end;

end.
