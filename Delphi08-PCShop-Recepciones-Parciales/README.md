# Delphi 08 · Recepciones parciales de un pedido

Ejemplo de consulta de compras para un TPV con Delphi, FireDAC y SQLite. Devuelve una fila por línea del pedido, aunque no exista ninguna recepción. Distingue pendiente, parcial, completa y exceso sin actualizar el stock. Los datos del laboratorio son inventados.

1. Crea una base SQLite de demostración y ejecuta `schema.sql`. Activa las claves externas en cada conexión que escriba.
2. En el Data Module, conecta un `TFDQuery` dedicado al informe a la conexión SQLite y llama a `AbrirEstadoCompra(qryEstadoCompra, 10)`. Enlaza su `TDataSource` a un `TDBGrid` de solo lectura.
3. Carga líneas y recepciones de prueba. Si pides 10 y recibes 4 y 3, ves 7 recibidas y 3 pendientes. Si recibes 11, ves 0 pendientes y 1 de exceso.
4. Ejecuta `python3 test_estado_compra.py` desde esta carpeta. Las ocho pruebas extraen el SQL de la unidad Pascal y lo ejecutan en SQLite.

El esquema es deliberadamente aislado. Para adaptarlo, vincula cada recepción contabilizada a su línea de compra con un identificador estable. En el ejemplo cada albarán se consolida en una fila por línea; un sistema que admite varias partidas del mismo albarán debe usar su identificador de detalle. Los excesos se muestran como incidencia, no como autorización para contabilizar más stock.
