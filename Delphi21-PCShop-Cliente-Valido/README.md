# Delphi 21 — PC Shop: validar el cliente al registrar la venta

Una selección del TPV puede haber quedado obsoleta desde que se cargó el listado de clientes. En la revisión de `Datos.pas` y `Datos.dfm`, `RegistrarVenta` guarda un identificador positivo en la cabecera; `VENTAS.IdCliente` no declara una FK a CLIENTES. La consulta de esta unidad impide crear una nueva cabecera con una referencia que no existe en el momento de la inserción.

## Integración propuesta

1. Dentro de la transacción existente de `RegistrarVenta`, sustituir **solo** la preparación/ejecución de qryInsertarVenta por `InsertarCabeceraVenta(FDConnection1, FechaVenta, AProducto.Codigo, AIdCliente, ACantidad, AProducto.Precio, Total)`.
2. Si devuelve False: rollback, informar de cliente ya no disponible y actualizar la lista. No obtener el ID ni registrar líneas o movimientos. Nunca convertir silenciosamente un cliente inexistente en venta anónima.
3. Si devuelve True: continuar inmediatamente con el mecanismo existente de recuperar el identificador en esa misma conexión, insertar línea, descontar stock y registrar movimiento. Commit único al final; rollback en caso de error.
4. El valor 0 del formulario se convierte en NULL tipado; negativos se rechazan. La unidad no abre/cierra transacciones, no repara ventas antiguas ni reemplaza las validaciones de precio, cantidades o stock existentes. El borrado de un cliente después de confirmar una venta constituye una política histórica distinta (Delphi 19).

Ejecutar `python3 test_sqlite.py`. Nueve pruebas de la sentencia extraída literalmente del Pascal en una base sintética temporal: cliente existente, anónimo, ausente, negativo, cero SQL, selección obsoleta entre dos conexiones, resultado sin reutilizar ID, commit y rollback simulados. Las dos últimas usan sentencias sintéticas complementarias al INSERT probado.

Referencias: [SQLite INSERT](https://sqlite.org/lang_insert.html), [FireDAC ParamBindMode](https://docwiki.embarcadero.com/Libraries/Sydney/en/FireDAC.Comp.Client.TFDCustomCommand.ParamBindMode).
