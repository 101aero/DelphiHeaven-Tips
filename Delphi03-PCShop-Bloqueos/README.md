# Delphi 03 / PC Shop: una venta, una sola vez

Demostración aislada para una venta de un producto. No aplica un parche directo sobre el esquema real ni ejecuta cobros externos. La venta de varias líneas se adapta usando cabecera por token, líneas y movimientos dentro de la misma transacción; en ese caso compara todos los datos inmutables antes de aceptar un token repetido.

1. En Ubuntu o Windows: `python3 test_sqlite.py` para verificar las cinco pruebas SQL en una base temporal.
2. En Windows: crea una base SQLite desechable con `01_schema.sql`, añade `PCShopVentaSegura.pas` a una aplicación de consola Delphi 12.1 y registra el controlador `FireDAC.Phys.SQLite` (o añade un TFDPhysSQLiteDriverLink). Crea y abre dos TFDConnection configuradas mediante `ConfigurarSQLite`.
3. En la primera conexión abre una transacción y ejecuta una escritura sin confirmarla. En la segunda invoca RegistrarVenta; comprueba el tiempo de espera y el error que el controlador devuelve, luego libera la primera y usa el mismo token en la segunda. Inspecciona cantidad de ventas, stock y movimientos. Repite el mismo token: debe devolver rvYaRegistrada y no cambiar el stock.
4. En PC Shop genera y conserva un token por intento del usuario, incluso si la confirmación queda incierta. Tras un error no repitas el cobro ni fabriques un token nuevo para la misma venta: consulta el resultado por token con una conexión sana. Si hay terminal de pago externo, concilia ese sistema aparte; SQLite no garantiza la unicidad del cobro externo.
5. Antes de integrar, revisa columnas y restricciones reales en una copia sin datos personales, adapta los errores de la interfaz al resultado real de FireDAC y no hagas esperas largas en el hilo de interfaz. Confirma la versión de SQLite enlazada (se usa ON CONFLICT, disponible a partir de SQLite 3.24).

Pruebas ejecutadas: cinco escenarios sobre SQLite real mediante Python. Pendiente: compilación con Delphi 12.1 y equivalencia en el controlador FireDAC instalado.
