unit uIndiceLineasVenta;

interface

uses FireDAC.Comp.Client;

// Llamar desde la migración del Data Module, con LINEAS_VENTA creada.
procedure AsegurarIndiceLineasVenta(C: TFDConnection);

implementation

uses System.SysUtils;

const
  SQLExisteIndice =
    'SELECT COUNT(*) FROM pragma_index_list(''LINEAS_VENTA'', ''main'') AS il ' +
    'JOIN pragma_index_info(il.name, ''main'') AS ii ON ii.seqno = 0 ' +
    'WHERE il.partial = 0 AND il.[unique] = 0 ' +
    'AND ii.name COLLATE NOCASE = ''IdVenta''';
  SQLCrearIndice =
    'CREATE INDEX IF NOT EXISTS main.IX_LINEAS_VENTA_IDVENTA ON LINEAS_VENTA(IdVenta)';

function ExisteIndice(C: TFDConnection): Boolean;
var
  Q: TFDQuery;
begin
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := C;
    Q.UpdateOptions.ReadOnly := True;
    Q.SQL.Text := SQLExisteIndice;
    Q.Open;
    Result := Q.Fields[0].AsInteger > 0;
  finally
    Q.Free;
  end;
end;

procedure AsegurarIndiceLineasVenta(C: TFDConnection);
begin
  if not Assigned(C) then
    raise EArgumentNilException.Create('Conexion');
  if not C.Connected then
    raise EArgumentException.Create('La conexion debe estar abierta');
  if ExisteIndice(C) then
    Exit;
  C.ExecSQL(SQLCrearIndice);
  if not ExisteIndice(C) then
    raise Exception.Create('No se pudo verificar el indice de LINEAS_VENTA');
end;

end.
