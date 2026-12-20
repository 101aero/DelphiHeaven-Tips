# Delphi 13: paginar los movimientos de inventario sin repetir filas

Ejemplo aislado de Object Pascal para abrir una página de movimientos en un TFDQuery dedicado. Replica los nombres y orden por ID del histórico de PC Shop, con filtro exacto por producto.

1. Aplica `indice.sql` una vez mediante la migración del Data Module, en una copia de prueba primero. No modifica los movimientos existentes.
2. Abre la primera página con `AbrirPaginaMovimientos(qryPagina, 'A', 25)`. En una lista temporal copia hasta 25 filas y conserva el último IdMovimiento **mostrado** como Int64. Si no hay una fila 26, deshabilita Siguiente. No enlaces la grid directamente a un dataset con la fila de sondeo.
3. Para avanzar pasa ese ID a `AbrirPaginaMovimientos`. Reinicia al cambiar de producto o pulsar Actualizar. Usa una consulta dedicada, no la de registro de movimientos. No mantengas una transacción de lectura abierta durante la navegación.

Orden de inserción, no cronológico por fecha editable. Supone IDs positivos generados por la tabla y movimientos conservados; no constituye una instantánea frente a borrados o cambios históricos. Mide el coste del índice en una copia representativa antes de migrar producción.

`python3 pruebas.py` ejecuta seis pruebas con SQLite y una base temporal sintética. Extrae del PAS las dos consultas que usa FireDAC; comprueba los límites, el alta con otra conexión, el cursor Int64 y el plan, no un benchmark.
