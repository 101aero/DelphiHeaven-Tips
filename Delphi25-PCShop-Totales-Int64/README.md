# Delphi 25 — PC Shop: totales de ventas de 64 bits

Ejemplo independiente de consulta general con Object Pascal, FireDAC y SQLite. En PC Shop, `Datos.dfm` ya agrega COUNT(*) y SUM(Cantidad); `ObtenerResumenVentas` y `ActualizarResumenVentas` utilizan Integer. Aunque una cantidad individual cabe en 32 bits, la suma puede superar 2.147.483.647. No es un fallo observado en ventas reales.

## Integración propuesta

1. Añadir ResumenVentasInt64.pas al proyecto y mantener la conexión abierta del Data Module. La función usa un TFDQuery local de solo lectura y no abre ni cierra la conexión.
2. En la declaración y la implementación de ObtenerResumenVentas, cambiar ambos parámetros de salida de Integer a Int64. Usar LeerResumenVentas(FDConnection1) y asignar sus tres campos. No convertir a Integer después.
3. En ActualizarResumenVentas de HistorialVentas.pas cambiar las variables TotalVentas y UnidadesVendidas a Int64. IntToStr tiene sobrecarga Int64; conservar el formato del importe monetario existente. Mantener el sentido general (todas las ventas), no confundirlo con un resumen filtrado.
4. Si la consulta devuelve error, mostrar fallo de carga sin sustituir el resumen por ceros. CAST a TEXT conserva el decimal entero de SQLite y TryStrToInt64 valida su rango, sin depender de una inferencia de tipo estrecha. SUM puede fallar por desbordamiento de 64 bits antes de CAST; ese error debe propagarse.
5. El ejemplo mantiene Double para el importe por compatibilidad; no resuelve precisión monetaria. Presupone cantidades enteras válidas del esquema VENTAS. No altera ventas ni stock.

## Reproducir
`python3 test_resumen.py` ejecuta nueve comprobaciones SQL sobre tablas sintéticas en memoria. Extrae directamente el SELECT de la unidad Pascal. Los ensayos de 2^53 y límite Int64 son pruebas extremas del motor, no datos admisibles de venta en PC Shop.

Referencias: [SQLite, agregados](https://www.sqlite.org/lang_aggfunc.html); [Embarcadero, TryStrToInt64](https://docwiki.embarcadero.com/Libraries/Athens/en/System.SysUtils.TryStrToInt64); [IntToStr](https://docwiki.embarcadero.com/Libraries/Athens/en/System.SysUtils.IntToStr).
