# Delphi 19 — PC Shop: distinguir una venta sin cliente de una referencia no disponible

Ejemplo aislado FireDAC/SQLite con las mismas columnas que qryListarVentas y qryBuscarVentas del Data Module de PC Shop. No cambia el esquema ni recupera datos personales. Un LEFT JOIN sin coincidencia produce NULL en las columnas de CLIENTES. El CASE considera antes el IdCliente de VENTAS para diferenciar un ticket sin cliente asignado (NULL) de otro con identificador no disponible en el catálogo. No permite inferir por qué falta esa referencia; podría deberse a datos históricos, una baja o una importación.

## Uso
Añadir PCShopClienteHistorico.pas; en una conexión SQLite abierta ejecutar ListarVentasConCliente(Conexion, 0) (0 significa todos; filtro positivo por IdCliente) o BuscarVentasConCliente(Conexion, Texto). Liberar la consulta en finally. Conserva la búsqueda de ventas por código exacto y nombre LIKE que utiliza el proyecto; no cambia sus comodines ni el orden. Para trasladar al Data Module, sustituir la proyección Cliente en ambas consultas por el CASE; conservar los demás campos, filtros, parámetros y orden. El nombre mostrado cuando el cliente existe sigue siendo el del catálogo actual, no una captura histórica. No mostrar datos borrados ni intentar reconstruir nombres; IdCliente persistido no NULL se conserva. En el modelo actual 0 representa NULL para la interfaz, pero la etiqueta del SELECT respeta un posible 0 almacenado.

## Pruebas
`python3 test_sqlite.py` extrae las consultas SQL de la unidad y ejecuta diez regresiones con un catálogo sintético: asignado, NULL, referencia ausente, cero persistido, baja de cliente en fixture, producto ausente, filtros, búsqueda, totales y ausencia de escritura. Los cinco tickets suman ocho unidades y 85 €.

Referencias: [SQLite SELECT](https://sqlite.org/lang_select.html), [FireDAC consultas parametrizadas](https://docwiki.embarcadero.com/RADStudio/Athens/en/Executing_Commands_%28FireDAC%29).
