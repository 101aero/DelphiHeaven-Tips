# Delphi 20 — PC Shop: mantener Stock dentro del rango Integer

Ejemplo integrable aislado para la ruta general de movimientos de inventario (no recepciones de pedidos). PRODUCTOS.Stock en SQLite acepta enteros de 64 bits, pero TProducto.Stock y TMovimientoStock.Cantidad son Integer de Delphi. El UPDATE condicionado comprueba almacenamiento entero, rango actual y resultado de la suma; no acepta cero ni repara filas antiguas fuera de rango.

## Uso
En una copia desechable, añadir PCShopRangoStock.pas. Ejecutar ActualizarStockEnRango mediante la misma conexión y dentro de la transacción de AplicarMovimientoStock. El propietario de la transacción valida tipo, signo y motivo como en la ruta existente; si se afecta una fila, registra exactamente un movimiento mediante la rutina que solo inserta trazabilidad. No llamar a otra rutina que vuelva a sumar stock. Confirmar ambas operaciones juntas, revertir si alguna falla. Cero filas significa código inexistente, cantidad no válida, saldo fuera de rango o stock incompatible; una excepción de motor es distinta.

La consulta no arregla filas antiguas ni cambia el esquema. Si el negocio necesita stocks mayores, migrar modelo y todos los campos/controles a Int64 de extremo a extremo en otro trabajo. Revisar todos los escritores antes de afirmar una restricción global; esta práctica refuerza la ruta de movimiento general concreta. No se modifican precios ni ventas.

## Pruebas
`python3 test_sqlite.py` extrae el SQL exacto, 10 regresiones sobre una base temporal con columnas relevantes. Incluye paso 10→14, máximo inclusivo, overflow, saldo cero, negativo, cantidad cero, código inexistente, tipo inválido, stock histórico fuera de rango/fraccionario, mínimo Integer y rollback ante fallo de INSERT simulado. No usar datos reales.

Referencias: [SQLite tipos](https://www.sqlite.org/datatype3.html), [Delphi Integer](https://docwiki.embarcadero.com/Libraries/Alexandria/en/System.Integer).
