unit PCShopHistorialPorDia;

interface

uses
  System.SysUtils, System.DateUtils, Data.DB, FireDAC.Comp.Client;

procedure AbrirVentasDelDia(AQuery: TFDQuery; ADia: TDateTime; ALimite: Integer = 200);

implementation

const
  SQLVentas = 'SELECT Id, Fecha, CodigoProducto, Cantidad, Total ' +
    'FROM Ventas ' +
    'WHERE Fecha >= :Inicio AND Fecha < :Fin ' +
    'ORDER BY Fecha DESC, Id DESC LIMIT :Limite';

function FechaISO(ADia: TDateTime): string;
begin
  Result := FormatDateTime('yyyy"-"mm"-"dd" 00:00:00"', ADia);
end;

procedure AbrirVentasDelDia(AQuery: TFDQuery; ADia: TDateTime; ALimite: Integer);
var
  Dia: TDateTime;
  Inicio, Fin: string;
begin
  if not Assigned(AQuery) then
    raise EArgumentNilException.Create('AQuery');
  if (ALimite < 1) or (ALimite > 1000) then
    raise EArgumentOutOfRangeException.Create('El límite debe estar entre 1 y 1000');
  Dia := DateOf(ADia);
  Inicio := FechaISO(Dia);
  Fin := FechaISO(IncDay(Dia));
  AQuery.Close;
  AQuery.UpdateOptions.ReadOnly := True;
  AQuery.SQL.Text := SQLVentas;
  AQuery.ParamByName('Inicio').AsString := Inicio;
  AQuery.ParamByName('Fin').AsString := Fin;
  AQuery.ParamByName('Limite').AsInteger := ALimite;
  AQuery.Open;
end;

end.
