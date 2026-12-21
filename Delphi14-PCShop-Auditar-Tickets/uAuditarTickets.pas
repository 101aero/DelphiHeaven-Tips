unit uAuditarTickets;

interface
uses FireDAC.Comp.Client;

procedure AbrirIncidenciasTickets(Q: TFDQuery; const Dia: TDateTime);

implementation
uses System.SysUtils, System.DateUtils;

const
  Consulta =
    'WITH tickets AS ( ' +
    ' SELECT v.Id, v.Fecha, ROUND(v.Total, 2) AS TotalTicket, ' +
    '        COUNT(l.IdLinea) AS Lineas, ' +
    '        ROUND(SUM(ROUND(l.TotalLinea, 2)), 2) AS TotalLineas ' +
    ' FROM VENTAS v ' +
    ' LEFT JOIN LINEAS_VENTA l ON l.IdVenta = v.Id ' +
    ' WHERE v.Fecha >= :inicio AND v.Fecha < :fin ' +
    ' GROUP BY v.Id, v.Fecha, v.Total ' +
    ') ' +
    'SELECT Id, Fecha, TotalTicket, Lineas, TotalLineas, ' +
    '       CASE WHEN Lineas = 0 THEN ''SIN_LINEAS'' ELSE ''DESCUADRE'' END AS Incidencia ' +
    'FROM tickets ' +
    'WHERE Lineas = 0 OR TotalTicket <> TotalLineas ' +
    'ORDER BY Fecha, Id ';

procedure AbrirIncidenciasTickets(Q: TFDQuery; const Dia: TDateTime);
var
  Inicio: TDateTime;
begin
  if not Assigned(Q) then
    raise EArgumentNilException.Create('Consulta');
  if not Assigned(Q.Connection) then
    raise EArgumentException.Create('Asigna la conexión FireDAC primero');

  Inicio := DateOf(Dia);
  Q.Close;
  Q.UpdateOptions.ReadOnly := True;
  Q.SQL.Text := Consulta;
  Q.ParamByName('inicio').AsString := FormatDateTime('yyyy-mm-dd', Inicio);
  Q.ParamByName('fin').AsString := FormatDateTime('yyyy-mm-dd', IncDay(Inicio));
  Q.Open;
end;

end.
