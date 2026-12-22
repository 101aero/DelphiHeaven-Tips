# Delphi 15: localizar líneas de venta sin ticket con FireDAC y SQLite

Complemento de Delphi 14: aquel examina tickets que existen y sus líneas; esta consulta parte de las líneas, para encontrar las que no tienen cabecera. Usa las tablas `VENTAS` y `LINEAS_VENTA` del esquema revisado de PC Shop. No confundir con la auditoría de MOVIMIENTOS_STOCK.

En una copia de prueba, configura un TFDQuery dedicado sobre la conexión que quieres comprobar. Llama a `ControlFKActivo` para leer el estado de las claves foráneas de esa conexión, y después a `AbrirLineasSinVenta`. Copia/lee filas con identificadores Int64, mantén la consulta en solo lectura y ciérrala en finally. Si una tabla falta o SQLite devuelve error, el análisis no ha concluido; no muestres "sin incidencias". La selección recorre todas las líneas y conserva tanto las de venta inexistente como posibles valores NULL en esquemas no conformes.

`PRAGMA foreign_keys` informa de la conexión, no retroactivamente de todo el histórico. Comprueba la activación por separado en cada conexión de escritura, fuera de transacciones, una vez planificada la corrección de datos. No cambies la configuración desde este informe ni borres líneas o crees tickets ficticios para cuadrarlo. En bases con la restricción declarada, `PRAGMA foreign_key_check(LINEAS_VENTA)` es otra comprobación útil; no sustituye la consulta si la restricción no existe. Trabaja en una copia preservada antes de cualquier reparación.

`python3 pruebas.py` ejecuta siete pruebas en SQLite con datos sintéticos, extrayendo las consultas de la unidad Object Pascal. Referencias oficiales: https://www.sqlite.org/foreignkeys.html y https://www.sqlite.org/pragma.html#pragma_foreign_key_check.
