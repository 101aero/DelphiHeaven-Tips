# Delphi 02: migrar SQLite de v1 a v2 sin dejar el esquema a medias

[Artículo en DelphiHeaven](https://delphiheaven.com/2026/12/08/delphi-firedac-migrar-sqlite-v1-v2/)


Una aplicación antigua puede abrir bien su base y, aun así, fallar al consultar una columna que todavía no existe. El problema no es solo añadir esa columna: es actualizar los datos, el esquema y la versión sin dejar la instalación a medias si la operación falla. El [caso de PC Shop](https://informatoli.org/delphi-sqlite-del-crud-al-mantenimiento-real-con-trazabilidad-transacciones-y-auditoria/) ilustra el contexto. Aquí usamos una base ficticia y probamos específicamente el cambio de versión y la vuelta atrás.

## Un cambio pequeño con tres pasos inseparables

La v1 tiene dos ventas: 25,90 € y 74,00 €, guardados como céntimos enteros. La v2 añade una referencia externa opcional y un índice único. Las ventas antiguas conservan sus importes y quedan con una referencia nula: no inventamos identificadores de un sistema externo.

En una única transacción se añade la columna, se crea el índice y se escribe `PRAGMA user_version = 2`. Solo entonces se confirma. `user_version` lo administra la aplicación; no es lo mismo que el `schema_version` interno. Si ya se está en v2 no se repite el cambio. Si se encuentra v0 o una versión posterior, se detiene el arranque: v0 puede ser una instalación legada que requiere identificación, y una base futura no se debe degradar a ciegas.

## Reproduce el caso

En una carpeta de trabajo, con Python 3 y sin bibliotecas adicionales, ejecuta `python verificar.py`. El script lee las tres sentencias del código Pascal y las ejecuta en SQLite dentro de una transacción explícita. Fuerza además un fallo justo después de escribir la versión y vuelve a abrir el fichero: deben conservarse la v1, las dos ventas, el esquema original y la ausencia del índice. Ese es el fallo que no detectaría una prueba limitada al camino feliz.

Para comprobarlo en Delphi 12.1, abre `DemoMigracion.dpr` y compila para Windows con FireDAC y el controlador SQLite disponibles. Ejecuta en una carpeta desechable:

```text
python verificar.py crear demo.sqlite
DemoMigracion.exe demo.sqlite --fallo
python verificar.py inspeccionar demo.sqlite
DemoMigracion.exe demo.sqlite
python verificar.py inspeccionar demo.sqlite
DemoMigracion.exe demo.sqlite
```

La primera ejecución de Delphi debe devolver error y dejar v1; la segunda debe llegar a v2; la tercera no debe cambiar nada. Antes de migrar una instalación real, haz una copia recuperable, valida el esquema esperado, coordina una ventana sin escritores y ejecuta la migración al arrancar, antes de abrir los datasets. La demo no cubre migraciones concurrentes ni bases de producción.

## Lo que se ha verificado

Cuatro pruebas del SQL en SQLite: conservación de ventas e índice efectivo, segundo arranque sin cambios, reversión tras fallo y rechazo de versiones no admitidas. No se compiló ni ejecutó Delphi/FireDAC en Windows.

Fuentes: [SQLite: PRAGMA user_version](https://www.sqlite.org/pragma.html#pragma_user_version), [SQLite: ALTER TABLE](https://www.sqlite.org/lang_altertable.html) y [Embarcadero: transacciones FireDAC](https://docwiki.embarcadero.com/RADStudio/Athens/en/Managing_Transactions_(FireDAC)).
