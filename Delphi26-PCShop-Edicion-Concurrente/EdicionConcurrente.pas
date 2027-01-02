unit EdicionConcurrente;

interface

uses
  System.SysUtils, System.Math, Data.DB, FireDAC.Comp.Client;

type
  TFichaOriginal = record
    Codigo: string;
    Nombre: string;
    Precio: Double;
  end;

// Original = copia por valor obtenida al abrir la ficha, no objeto de la rejilla.
// Devuelve False si el contexto o los datos ya no coinciden. No hace INSERT.
function GuardarFicha(const Conn: TFDConnection;
  const Original: TFichaOriginal; const CodigoVisible, NombreNuevo: string;
  const PrecioNuevo: Double): Boolean;

implementation

function GuardarFicha(const Conn: TFDConnection;
  const Original: TFichaOriginal; const CodigoVisible, NombreNuevo: string;
  const PrecioNuevo: Double): Boolean;
var
  Q: TFDQuery;
begin
  Result := False;
  if (Original.Codigo = '') or (CodigoVisible <> Original.Codigo) then
    Exit;
  if Trim(NombreNuevo) = '' then
    raise EArgumentException.Create('Nombre obligatorio');
  if IsNan(PrecioNuevo) or IsInfinite(PrecioNuevo) or (PrecioNuevo < 0) then
    raise EArgumentException.Create('Precio no valido');
  if (Conn = nil) or not Conn.Connected then
    raise EDatabaseError.Create('Conexion abierta requerida');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := Conn;
    Q.SQL.Text :=
      'UPDATE PRODUCTOS SET Nombre = :NombreNuevo, Precio = :PrecioNuevo ' +
      'WHERE Codigo COLLATE BINARY = :CodigoOriginal ' +
      'AND Codigo COLLATE BINARY = :CodigoVisible ' +
      'AND Nombre COLLATE BINARY = :NombreOriginal ' +
      'AND Precio = :PrecioOriginal';
    Q.ParamByName('NombreNuevo').AsString := Trim(NombreNuevo);
    Q.ParamByName('PrecioNuevo').AsFloat := PrecioNuevo;
    Q.ParamByName('CodigoOriginal').AsString := Original.Codigo;
    Q.ParamByName('CodigoVisible').AsString := CodigoVisible;
    Q.ParamByName('NombreOriginal').AsString := Original.Nombre;
    Q.ParamByName('PrecioOriginal').AsFloat := Original.Precio;
    Q.ExecSQL;
    if (Q.RowsAffected < 0) or (Q.RowsAffected > 1) then
      raise EDatabaseError.Create('Resultado de actualizacion inesperado');
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
