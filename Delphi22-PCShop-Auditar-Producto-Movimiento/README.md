# Delphi 22 — Auditar el producto del movimiento de una venta

En la versión revisada de PC Shop, `RegistrarVenta` registra una sola referencia de producto y su salida automática. Las consultas de auditoría de `Datos.dfm` comprueban movimientos faltantes, repetidos, huérfanos y cantidad incoherente; no comparan `CodigoProducto` entre cabecera y movimiento. Una salida de −2 para P02 puede superar la comprobación de cantidad aunque la venta fuese de dos P01.

La unidad abre una consulta de diagnóstico de solo lectura. Conserva el alcance de la auditoría actual: ventas con Trazable=1, movimientos SALIDA con motivo Venta. La igualdad del código es exacta (BINARY), conforme al código de producto TEXT del esquema revisado. Devuelve identificadores, ambos códigos y cantidades para revisar cada incidencia. No modifica ni repara registros.

## Integración

Crear una TFDQuery dedicada en el Data Module, asignar FDConnection1, enlazarla a una cuadrícula de revisión mediante TDataSource y llamar a AbrirProductosIncoherentes. El método abre el dataset, por lo que quien usa el informe debe cerrarlo cuando termine. Complementar el informe existente; no reemplazar sus comprobaciones. Añadir un contador con el mismo predicado si se presenta resumen y detalle. Para una evolución multiproducto, diseñar la conciliación por línea y producto antes de reutilizar esta regla basada en cabecera.

## Pruebas

`python3 test_sqlite.py` extrae el SELECT de la unidad Pascal. Ocho comprobaciones con base temporal sintética. El caso principal mantiene cantidad −2, identificador único de movimiento y motivo correcto pero código P02 en vez de P01. El nuevo informe lo encuentra; el antiguo control de cantidad no. Se revisan coincidencia, legado, motivo/tipo, mayúsculas, huérfanos/ausentes, orden y lectura sin cambios.

Referencias: [SQLite, expresiones](https://www.sqlite.org/lang_expr.html); [FireDAC, ReadOnly](https://docwiki.embarcadero.com/Libraries/Sydney/en/FireDAC.Stan.Option.TFDUpdateOptions.ReadOnly).
