# Delphi 14: detectar tickets descuadrados antes del cierre de caja

Ejemplo FireDAC de solo lectura. Usa `VENTAS(Id, Fecha, Total)` y `LINEAS_VENTA(IdLinea, IdVenta, TotalLinea)`, presentes en el esquema revisado. Requiere fechas de texto ISO en la hora del negocio y que el total de la cabecera deba coincidir con los importes finales de línea redondeados a dos decimales. No usar esta regla sin adaptar si existen descuentos, portes, impuestos o ajustes a nivel de cabecera. La moneda del ejemplo es EUR. La ausencia de líneas en una base antigua pide revisión, no reparación automática.

Asigna una conexión a un TFDQuery dedicado y llama a `AbrirIncidenciasTickets(qryAuditoria, Date)`. Presenta Id, motivo, importe de cabecera y total de líneas. Cierra en finally tras copiar las filas. El filtro usa un intervalo semiabierto, sin envolver Fecha en funciones. No corrige importes ni stock.

`python3 pruebas.py` ejecuta las consultas extraídas del PAS en SQLite con datos ficticios.
