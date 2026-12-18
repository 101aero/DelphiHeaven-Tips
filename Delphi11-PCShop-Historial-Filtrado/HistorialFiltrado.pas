unit HistorialFiltrado;
interface
uses System.SysUtils, System.Classes, Data.DB, FireDAC.Comp.Client;
type
  TVentaVista = record
    Id, Unidades, TotalCentimos: Int64;
    Producto: string;
  end;
  TResumenVentas = record
    Filas, Unidades, TotalCentimos: Int64;
  end;
procedure CargarHistorial(const Conexion: TFDConnection; const Consulta: string;
  Todos: Boolean; Cliente: Int64; const Texto: string;
  out Ventas: TArray<TVentaVista>; out Resumen: TResumenVentas);
implementation
uses System.Generics.Collections;

procedure SumarNoNegativo(var Destino: Int64; Valor: Int64);
begin
  if (Valor < 0) or (Destino < 0) then
    raise ERangeError.Create('El ejemplo admite solo ventas no negativas');
  if Destino > High(Int64) - Valor then
    raise ERangeError.Create('El resumen supera el rango admitido');
  Inc(Destino, Valor);
end;

procedure CargarHistorial(const Conexion: TFDConnection; const Consulta: string;
  Todos: Boolean; Cliente: Int64; const Texto: string;
  out Ventas: TArray<TVentaVista>; out Resumen: TResumenVentas);
var
  Q: TFDQuery;
  Lista: TList<TVentaVista>;
  V: TVentaVista;
  R: TResumenVentas;
  Filtro: string;
begin
  Ventas := nil;
  Resumen := Default(TResumenVentas);
  R := Default(TResumenVentas);
  Filtro := Trim(Texto);
  Lista := TList<TVentaVista>.Create;
  try
    Q := TFDQuery.Create(nil);
    try
      Q.Connection := Conexion;
      Q.SQL.Text := Consulta;
      Q.ParamByName('todos').AsInteger := Ord(Todos);
      Q.ParamByName('cliente').AsLargeInt := Cliente;
      Q.ParamByName('buscar').AsInteger := Ord(Filtro <> '');
      Q.ParamByName('texto').AsString := Filtro;
      Q.Open;
      while not Q.Eof do
      begin
        V.Id := Q.FieldByName('id').AsLargeInt;
        V.Producto := Q.FieldByName('producto').AsString;
        V.Unidades := Q.FieldByName('unidades').AsLargeInt;
        V.TotalCentimos := Q.FieldByName('total_centimos').AsLargeInt;
        SumarNoNegativo(R.Unidades, V.Unidades);
        SumarNoNegativo(R.TotalCentimos, V.TotalCentimos);
        Lista.Add(V);
        Q.Next;
      end;
      R.Filas := Lista.Count;
      Ventas := Lista.ToArray;
      Resumen := R;
    finally
      Q.Free;
    end;
  finally
    Lista.Free;
  end;
end;
end.
