# Delphi 04 · Copia y restauración SQLite para PC Shop

Ejemplo aislado: no usa una base real ni está integrado en PC Shop. Uso de SQLite 3.27 o superior. La copia contiene datos de la base original: protégela y restringe el acceso. El ejemplo no cifra la copia.

Ejecuta `python3 test_backup.py` para crear bases temporales y reproducir los cinco casos. No requiere dependencias externas. En Windows, añade la unidad a un proyecto Delphi 12.1 con FireDAC SQLite y registra el controlador. Usa una base sintética, una ruta de destino nueva y un directorio controlado por la aplicación. Invoca `CrearCopiaVerificada(Origen, Destino)` fuera de la transacción de una venta; llama desde un proceso de trabajo, no desde el hilo de la interfaz. Comprueba en una copia separada que las consultas de negocio esperadas mantienen sus resultados.

La prueba en Linux usa `link` para comprobar una publicación sin sobreescritura; Delphi usa `MoveFile` en el mismo directorio. La compilación de la unidad y las pruebas sobre FireDAC/Windows no se han realizado. No sustituyas la base en uso. Ante un fallo, conserva el origen y la última copia válida. Una comprobación de integridad no es una política de retención ni una simulación de pérdida eléctrica.

Documentación: https://www.sqlite.org/lang_vacuum.html y https://www.sqlite.org/pragma.html#pragma_integrity_check
