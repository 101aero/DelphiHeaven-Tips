# Delphi 10: historial de ventas por día

Ejemplo VCL/FireDAC para consultar hasta 200 ventas de un día en PC Shop. No es un cierre de caja ni un listado completo si hay más filas que el límite.

1. En una copia de la base, verifica que `Ventas.Fecha` contiene fechas locales de formato uniforme `yyyy-mm-dd hh:mm:ss`, como las que guarda PC Shop. No mezcles UTC ni otros formatos.
2. Tras garantizar que existe `Ventas`, ejecuta `indice.sql` una vez en la migración con `TFDConnection.ExecSQL`. No recrees el índice en cada consulta. Valora espacio y coste de escritura; usa un nombre nuevo si otro índice existente tiene esa denominación y distinta definición.
3. Dedica un TFDQuery al listado, con su Connection asignada. Desde un botón de la VCL, llama a `AbrirVentasDelDia(qryVentasDia, DateTimePicker1.Date)` y enlaza el grid a esa consulta. No reutilices el dataset de edición.

La consulta toma el intervalo [medianoche del día, medianoche siguiente), sin transformar la columna indexada. El desempate por Id conserva un orden estable. Para paginar, usa el último par Fecha/Id como cursor; no calcules el total del día sumando el resultado limitado.

Pruebas con datos ficticios: `python3 test_historial.py`. Ejecutan la sentencia literal de la unidad en SQLite y comprueban límites, orden, máximo de filas, día vacío, cambio de año, repetición de la migración y plan con índice. El plan no mide tiempos de respuesta.
