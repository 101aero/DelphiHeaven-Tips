unit ResumenVentasInt64;

interface

uses
  System.SysUtils, Data.DB, FireDAC.Comp.Client;

type
  TResumenVentasInt64 = record
    TotalVentas: Int64;
    UnidadesVendidas: Int64;
    ImporteTotal: Double;
  end;

// Consulta general independiente; no modifica la conexion ni el historial.
function LeerResumenVentas(const AConexion: TFDConnection): TResumenVentasInt64;

implementation

function LeerResumenVentas(const AConexion: TFDConnection): TResumenVentasInt64;
var
  Q: TFDQuery;
  R: TResumenVentasInt64;
begin
  if (AConexion = nil) or not AConexion.Connected then
    raise EDatabaseError.Create('Se requiere una conexion abierta');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.UpdateOptions.ReadOnly := True;
    // Texto decimal exacto para evitar inferencia estrecha en los agregados.
    Q.SQL.Text :=
      'SELECT CAST(COUNT(*) AS TEXT) AS TotalVentas, ' +
      'CAST(COALESCE(SUM(Cantidad), 0) AS TEXT) AS UnidadesVendidas, ' +
      'COALESCE(SUM(Total), 0) AS ImporteTotal FROM VENTAS';
    Q.Open;
    if Q.IsEmpty or Q.FieldByName('TotalVentas').IsNull or
       Q.FieldByName('UnidadesVendidas').IsNull or
       Q.FieldByName('ImporteTotal').IsNull then
      raise EDatabaseError.Create('Resumen de ventas incompleto');
    if not TryStrToInt64(Q.FieldByName('TotalVentas').AsString, R.TotalVentas) then
      raise EDatabaseError.Create('Total de ventas fuera de rango entero');
    if not TryStrToInt64(Q.FieldByName('UnidadesVendidas').AsString, R.UnidadesVendidas) then
      raise EDatabaseError.Create('Unidades vendidas fuera de rango entero');
    R.ImporteTotal := Q.FieldByName('ImporteTotal').AsFloat;
    Result := R;
  finally
    Q.Free;
  end;
end;

end.
