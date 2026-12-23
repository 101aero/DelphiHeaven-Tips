# Delphi 16: acelerar la búsqueda de líneas de venta con un índice SQLite

Ejemplo de migración de mantenimiento para PC Shop. El Data Module ejecuta un INSERT ... SELECT con NOT EXISTS, que busca LINEAS_VENTA por IdVenta en el arranque y al preparar una restauración. El índice es **no único**, para permitir varios productos en el mismo ticket. 

En copia de pruebas y una conexión abierta, crea primero la tabla LINEAS_VENTA. Después llama a AsegurarIndiceLineasVenta(FDConnection1), antes del código que busca líneas existentes. La función detecta un índice no único y no parcial con IdVenta como primera columna; no crea duplicados si ya existe uno y verifica su presencia tras ejecutar DDL. Si el nombre está ocupado y no hay un índice adecuado, avisa en lugar de simular éxito. Requiere SQLite 3.16 o posterior (PRAGMA de tabla). El llamador gestiona la transacción de migración y sus errores; no abrir la venta al mismo tiempo.

No ejecutar el backfill de referencia sobre datos reales por probar este ejemplo: está incluido únicamente para medir el SQL actual de PcshopPV. El índice no repara tickets, no activa claves foráneas y no modifica la lógica de las ventas. La decisión de qué versiones antiguas convertir es un asunto aparte.

`python3 pruebas.py`: seis pruebas funcionales SQL en memoria. `python3 pruebas.py --medir`: dos copias idénticas, 10.000 tickets, cinco ejecuciones repetidas, plan y mediana. Es la consulta aislada, no el tiempo de arranque del TPV ni una prueba de escritorio.

Esquema y SQL de referencia: https://github.com/101aero/PcshopPV/blob/c8b36c57bd55d458f98e6ad9ef494cd6b1f46ec0/Datos.dfm#L725-L753. Documentación: https://sqlite.org/eqp.html y https://sqlite.org/foreignkeys.html#fk_indexes.

Resultado del ensayo del 23/12/2026, SQLite 3.55.0 y automatic_index=1. Mediana 2.434,667 ms sin índice y 3,225 ms con índice. Ambos casos: 10.001 líneas, suma 50.002 €, dos líneas del ticket 1; una inserción inicial y cero en las cinco repeticiones. El coste inicial de crear y mantener el índice no está incluido; no extrapolar a un equipo, disco o tamaño real del TPV.
