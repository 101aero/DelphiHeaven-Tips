# Delphi 17 — PC Shop: impedir el borrado de productos con historial

Ejemplo aislado para Delphi 12.1 / FireDAC / SQLite, basado en las tablas PRODUCTOS, VENTAS, LINEAS_VENTA y MOVIMIENTOS_STOCK de PC Shop. La política propuesta permite borrar únicamente un producto con stock cero y sin referencias en esas tres tablas. No elimina ni modifica su historial. No es una baja lógica: para retirar productos históricos del catálogo conviene diseñar un estado Activo en otra evolución.

## Uso
- En una copia de pruebas sin datos reales, llama a `EliminarProductoSinHistorial(FDConnection1, Codigo)` desde el Data Module dentro de una transacción propia del llamador. Confirma únicamente tras éxito; revierte en caso de excepción o si el llamador decide no continuar. Cero filas implica que no se ha borrado (inexistente, stock no cero o historial); no lo confundas con un error del motor. No hagas una consulta previa como única protección.
- No normalices ni cambies el código seleccionado; la comparación coincide con la clave de las tablas. El ejemplo supone el esquema actual, sin tablas nuevas de compras u otras referencias. Si se añaden, amplía la política y coordina todos los escritores antes de autorizar bajas. El método no impide el alta futura con un código antiguo ya borrado ni sustituye restricciones referenciales, ni garantiza que otro escritor no cree referencias posteriores.
- Para restaurar datos históricos o intervenir sobre un catálogo real, trabaja primero en una copia desechable. No se purga historial.
- `python3 test_sqlite.py` extrae el SQL de la unidad Pascal y ejecuta nueve regresiones sobre una base temporal con las columnas relevantes del esquema.
- Pruebas: stock cero y sin historial, stock positivo, referencia en cabecera, línea, movimiento, inexistente, parámetro literal, rollback y stock cambiado por otra conexión.

Documentación: [SQLite DELETE](https://www.sqlite.org/lang_delete.html), [transacciones](https://www.sqlite.org/lang_transaction.html).
