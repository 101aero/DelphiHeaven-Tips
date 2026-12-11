unit PCShopReposicion;

interface

uses FireDAC.Comp.Client;

type
  TLineaReposicion = record
    Codigo, Nombre: string;
    Stock, PuntoPedido, StockObjetivo, UnidadesSugeridas: Int64;
  end;

procedure PrepararPoliticas(AConexion: TFDConnection);
procedure GuardarPolitica(AConexion: TFDConnection; const ACodigo: string;
  APuntoPedido, AStockObjetivo: Integer);
function SugerirReposicion(AConexion: TFDConnection;
  AMaxFilas: Integer): TArray<TLineaReposicion>;

implementation

uses System.SysUtils, System.Generics.Collections;

const
  SqlCreatePolicy =
    'CREATE TABLE IF NOT EXISTS POLITICAS_REPOSICION (' + sLineBreak +
    '  Codigo TEXT NOT NULL PRIMARY KEY REFERENCES PRODUCTOS(Codigo) ON DELETE CASCADE,' + sLineBreak +
    '  PuntoPedido INTEGER NOT NULL CHECK(typeof(PuntoPedido)=''integer'' AND PuntoPedido BETWEEN 0 AND 2147483647),' + sLineBreak +
    '  StockObjetivo INTEGER NOT NULL CHECK(typeof(StockObjetivo)=''integer'' AND StockObjetivo BETWEEN 1 AND 2147483647 AND StockObjetivo > PuntoPedido)' + sLineBreak +
    ')';

  SqlPutPolicy =
    'INSERT INTO POLITICAS_REPOSICION (Codigo, PuntoPedido, StockObjetivo)' + sLineBreak +
    'SELECT Codigo, :PuntoPedido, :StockObjetivo FROM PRODUCTOS WHERE Codigo = :Codigo' + sLineBreak +
    'ON CONFLICT(Codigo) DO UPDATE SET' + sLineBreak +
    '  PuntoPedido=excluded.PuntoPedido, StockObjetivo=excluded.StockObjetivo';

  SqlReport =
    'SELECT p.Codigo, p.Nombre, p.Stock, r.PuntoPedido, r.StockObjetivo,' + sLineBreak +
    '       r.StockObjetivo - p.Stock AS UnidadesSugeridas' + sLineBreak +
    'FROM POLITICAS_REPOSICION r JOIN PRODUCTOS p ON p.Codigo=r.Codigo' + sLineBreak +
    'WHERE p.Stock <= r.PuntoPedido' + sLineBreak +
    'ORDER BY UnidadesSugeridas DESC, p.Codigo COLLATE BINARY ASC' + sLineBreak +
    'LIMIT :MaxFilas';

procedure ComprobarConexion(AConexion: TFDConnection);
begin
  if not Assigned(AConexion) then
    raise EArgumentNilException.Create('AConexion');
  if not AConexion.Connected then
    raise EArgumentException.Create('Se requiere una conexion SQLite abierta');
end;

procedure ComprobarClaves(AConexion: TFDConnection);
var
  Q: TFDQuery;
begin
  ComprobarConexion(AConexion);
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.Open('PRAGMA foreign_keys');
    if Q.IsEmpty or (Q.Fields[0].AsInteger <> 1) then
      raise EInvalidOpException.Create('Activa foreign_keys al abrir la conexion');
  finally
    Q.Free;
  end;
end;

procedure PrepararPoliticas(AConexion: TFDConnection);
begin
  ComprobarClaves(AConexion);
  AConexion.ExecSQL(SqlCreatePolicy);
end;

procedure GuardarPolitica(AConexion: TFDConnection; const ACodigo: string;
  APuntoPedido, AStockObjetivo: Integer);
var
  Q: TFDQuery;
begin
  if (Trim(ACodigo) = '') or (APuntoPedido < 0) or
     (AStockObjetivo <= APuntoPedido) then
    raise EArgumentException.Create('Codigo, punto de pedido u objetivo no validos');
  ComprobarClaves(AConexion);
  Q := TFDQuery.Create(nil);
  try
    Q.Connection := AConexion;
    Q.SQL.Text := SqlPutPolicy;
    Q.ParamByName('Codigo').AsString := ACodigo;
    Q.ParamByName('PuntoPedido').AsInteger := APuntoPedido;
    Q.ParamByName('StockObjetivo').AsInteger := AStockObjetivo;
    Q.ExecSQL;
    if Q.RowsAffected = 0 then
      raise EArgumentException.Create('No existe el codigo de producto');
  finally
    Q.Free;
  end;
end;

function SugerirReposicion(AConexion: TFDConnection;
  AMaxFilas: Integer): TArray<TLineaReposicion>;
var
  Q: TFDQuery;
  Lista: TList<TLineaReposicion>;
  Fila: TLineaReposicion;
begin
  if (AMaxFilas < 1) or (AMaxFilas > 500) then
    raise EArgumentException.Create('Maximo de filas: entre 1 y 500');
  ComprobarConexion(AConexion);
  Q := TFDQuery.Create(nil);
  try
    Lista := TList<TLineaReposicion>.Create;
    try
      Q.Connection := AConexion;
      Q.SQL.Text := SqlReport;
      Q.ParamByName('MaxFilas').AsInteger := AMaxFilas;
      Q.Open;
      while not Q.Eof do
      begin
        Fila.Codigo := Q.FieldByName('Codigo').AsString;
        Fila.Nombre := Q.FieldByName('Nombre').AsString;
        Fila.Stock := Q.FieldByName('Stock').AsLargeInt;
        Fila.PuntoPedido := Q.FieldByName('PuntoPedido').AsLargeInt;
        Fila.StockObjetivo := Q.FieldByName('StockObjetivo').AsLargeInt;
        Fila.UnidadesSugeridas := Q.FieldByName('UnidadesSugeridas').AsLargeInt;
        Lista.Add(Fila);
        Q.Next;
      end;
      Result := Lista.ToArray;
    finally
      Lista.Free;
    end;
  finally
    Q.Free;
  end;
end;

end.
