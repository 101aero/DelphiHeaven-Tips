unit PCShopFichaProducto;

interface

uses FireDAC.Comp.Client;

function GuardarFichaProducto(AConexion: TFDConnection;
  const ACodigo, ANombre: string; APrecio: Currency): Boolean;

implementation

uses System.SysUtils, FireDAC.Stan.Param;

const
  SQL_FICHA =
    'UPDATE Productos' + #10 +
    'SET Nombre = :Nombre, Precio = :Precio' + #10 +
    'WHERE Codigo = :Codigo';

function GuardarFichaProducto(AConexion: TFDConnection;
  const ACodigo, ANombre: string; APrecio: Currency): Boolean;
var
  Q: TFDQuery;
begin
  if not Assigned(AConexion) then
    raise EArgumentNilException.Create('AConexion');
  if not AConexion.Connected then
    raise EInvalidOpException.Create('La conexión debe estar abierta');
  if (Trim(ACodigo) = '') or (Trim(ANombre) = '') then
    raise EArgumentException.Create('Código y nombre son obligatorios');
  if APrecio < 0 then
    raise EArgumentOutOfRangeException.Create('Precio negativo');

  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.SQL.Text := SQL_FICHA;
    Q.ParamByName('Nombre').AsString := Trim(ANombre);
    Q.ParamByName('Precio').AsCurrency := APrecio;
    Q.ParamByName('Codigo').AsString := Trim(ACodigo);
    Q.ExecSQL;
    Result := Q.RowsAffected = 1;
  finally
    Q.Free;
  end;
end;

end.
