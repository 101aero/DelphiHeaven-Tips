# Delphi 05 · Reposición por producto en PC Shop

Política opcional por SKU: si `stock <= punto de pedido`, se sugiere `objetivo - stock`. No genera compras ni modifica existencias. Los productos sin política no se incluyen; a igualdad de unidades, se ordenan por código. No confundir con el filtro de stock bajo que ya existe en PC Shop.

## Validación reproducible
```sh
python3 test_reposicion.py
```
Las pruebas extraen las consultas de la misma unidad Object Pascal y usan una base sintética en memoria. No compilan Delphi ni prueban FireDAC o VCL. Se necesita SQLite 3.24 o posterior para UPSERT.

## Integración propuesta (no aplicada en PC Shop)
1. Usa una copia desechable y comprueba el esquema real: PRODUCTOS(Codigo clave de texto, Nombre, Stock entero). Verifica con `PRAGMA table_info(PRODUCTOS)` y revisa colación, unicidad y longitud del código. No apliques la migración si esos supuestos no se cumplen.
2. En la conexión SQLite abierta, ejecuta `PRAGMA foreign_keys = ON` **fuera de cualquier transacción** y verifica que devuelve 1 al consultar el ajuste. Configúralo en cada conexión que escriba PRODUCTOS. Haz primero las pruebas de regresión de conexiones existentes al activar claves externas.
3. Añade la unidad al Data Module. Llama a `PrepararPoliticas` desde la migración, sin alterar la tabla PRODUCTOS. Guarda la configuración mediante `GuardarPolitica`; enlaza el resultado de `SugerirReposicion(Conexion, 100)` al formulario VCL. No uses la tupla como una compra confirmada.
4. En Delphi 12.1/Windows verifica el SQLite efectivo, compila la unidad, prueba un SKU existente y otro ausente, el caso en el umbral, la edición de la política, un borrado en copia de pruebas y que abrir la lista no cambia el stock ni las ventas. Captura mensajes de error en el mecanismo habitual de la aplicación.
5. Comprueba con EXPLAIN QUERY PLAN y datos sintéticos representativos antes de optimizar. LIMIT limita la salida, no la cantidad de filas visitadas ni el coste de ordenar. Si se permite renombrar SKU en el flujo real, acuerda primero cómo migrar sus políticas; este ejemplo no propaga cambios de código.

Demuestra análisis funcional, SQL parametrizado y regresión, competencias del perfil Delphi/ERP. No es una demostración de Oracle/PLSQL.
