# Delphi 11 — Historial de ventas: el total sigue al filtro

Ejemplo aislado de lectura con FireDAC y SQLite. No cambia stock ni ventas. La consulta de demostración utiliza `ventas_demo`; no apunta a una base real de PC Shop.

## Probar
Ejecuta `python3 test_historial.py`. Las siete comprobaciones usan datos sintéticos en memoria y la consulta exacta de `historial.sql`. Comprueban identificadores de filas, unidades y céntimos. La búsqueda de producto distingue mayúsculas de minúsculas; usa códigos normalizados si deseas otro contrato.

## Llevar el patrón al formulario
1. Adapta exclusivamente los nombres de columnas y el origen a la consulta real de lectura. Pasa el SQL fijo del recurso aprobado, nunca texto SQL introducido por el usuario. En el ejemplo, ejecuta el CREATE/INSERT de la prueba en una base desechable si quieres usar FireDAC contra los mismos datos.
2. En la apertura, el cambio de cliente y Buscar, llama a un único método de recarga. Buscar conserva el cliente; Mostrar ventas limpia texto y selector, y llama una sola vez. Si el selector dispara OnChange al restablecerlo, suspende ese evento durante el cambio programático.
3. Enlaza la rejilla a las filas devueltas y pinta sus totales juntos; conserva el identificador de venta para abrir el ticket, no el índice. Si la carga falla, no mezcles la vista anterior con totales nuevos.
4. Adapta primero la política de importes para devoluciones: el ejemplo admite ventas no negativas en céntimos enteros y rechaza desbordamientos. En una tabla paginada, indica si el total representa la página o todo el filtro.

`HistorialFiltrado.pas` carga filas y acumula el resumen en la misma lectura. `articulo.html` explica el caso y enlaza el ejemplo.
