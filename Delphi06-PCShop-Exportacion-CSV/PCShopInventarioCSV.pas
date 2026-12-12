unit PCShopInventarioCSV;

interface

uses FireDAC.Comp.Client;

function ExportarInventarioCSV(AConexion: TFDConnection;
  const ADestino: string; AStockMaximo: Integer = -1): Integer;

implementation

uses System.SysUtils, System.Classes, System.IOUtils, Winapi.Windows;

const
  SQLInventario =
    'SELECT Codigo, Nombre, Stock FROM PRODUCTOS ' +
    'WHERE (:ActivarFiltro = 0 OR Stock <= :StockMaximo) ' +
    'ORDER BY Codigo COLLATE NOCASE, Codigo COLLATE BINARY';

function CeldaTexto(const Valor: string): string;
var
  Texto, Primero: string;
begin
  Texto := Valor;
  Primero := TrimLeft(Texto);
  if ((Primero <> '') and CharInSet(Primero[1], ['=', '+', '-', '@'])) or
     ((Texto <> '') and CharInSet(Texto[1], [#9, #10, #13])) then
    Texto := '''' + Texto;
  Result := '"' + StringReplace(Texto, '"', '""', [rfReplaceAll]) + '"';
end;

function ExportarInventarioCSV(AConexion: TFDConnection;
  const ADestino: string; AStockMaximo: Integer): Integer;
var
  Q: TFDQuery;
  Escritor: TStreamWriter;
  G: TGUID;
  Temporal, Destino: string;
  Filas: Integer;
begin
  if (AConexion = nil) or not AConexion.Connected then
    raise EArgumentException.Create('Se requiere una conexión FireDAC abierta');
  if (ADestino = '') or (AStockMaximo < -1) then
    raise EArgumentException.Create('Destino o umbral no válido');
  Destino := ExpandFileName(ADestino);
  if CreateGUID(G) <> 0 then
    raise EInOutError.Create('No se pudo crear el nombre temporal');
  Temporal := TPath.Combine(ExtractFilePath(Destino), GUIDToString(G) + '.tmp');
  Filas := 0;
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.SQL.Text := SQLInventario;
    Q.ParamByName('ActivarFiltro').AsInteger := Ord(AStockMaximo >= 0);
    Q.ParamByName('StockMaximo').AsInteger := AStockMaximo;
    Q.Open;
    Escritor := TStreamWriter.Create(Temporal, False, TEncoding.UTF8);
    try
      Escritor.WriteLine('Codigo;Nombre;Stock');
      while not Q.Eof do
      begin
        Escritor.WriteLine(CeldaTexto(Q.FieldByName('Codigo').AsString) + ';' +
          CeldaTexto(Q.FieldByName('Nombre').AsString) + ';' +
          Q.FieldByName('Stock').AsString);
        Inc(Filas);
        Q.Next;
      end;
    finally
      Escritor.Free;
    end;
    Q.Close;
    // En Windows, MoveFile no reemplaza un destino existente.
    if not MoveFile(PChar(Temporal), PChar(Destino)) then
      RaiseLastOSError;
    Result := Filas;
  finally
    Q.Free;
    if FileExists(Temporal) then
      System.SysUtils.DeleteFile(Temporal);
  end;
end;

end.
