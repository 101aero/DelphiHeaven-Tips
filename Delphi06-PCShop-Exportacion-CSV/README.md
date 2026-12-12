# Delphi 06: exportar el inventario de PC Shop a CSV

Ejemplo aislado para Delphi 12.1, VCL, FireDAC y SQLite. No contiene datos reales ni se ha incorporado a PcshopPV.

- Exporta `Codigo;Nombre;Stock` desde `PRODUCTOS`, sin datos de clientes.
- `-1` exporta todo; `0` solo stock agotado (supone inventario no negativo); `N >= 0` incluye existencias hasta N.
- CSV con punto y coma, textos entre comillas y comillas dobles escapadas, UTF-8. Importa `Codigo` como texto para conservar ceros iniciales. El prefijo de apóstrofo para valores con aspecto de fórmula es una defensa parcial; no garantiza seguridad al reexportar ni en todos los visores.
- Escribe un temporal junto al destino y lo mueve después de cerrar el escritor. No sustituye un CSV existente. Usa una carpeta privada y no compartas inventario real sin autorización.
- No cambia el esquema ni escribe en la base. Ejecuta el informe fuera de una venta en curso; usa la conexión del Data Module en su hilo propietario.

## Prueba reproducible

```sh
python3 test_inventario_sql.py
```

Las seis pruebas ejecutan el SELECT exacto de la unidad Pascal contra SQLite en memoria. No validan el CSV generado por Delphi, la codificación, FireDAC ni el movimiento de archivos.

## Integración y prueba de aceptación en Windows

Añade la unidad al proyecto. Desde el Data Module, con la conexión SQLite abierta, llama a `ExportarInventarioCSV(Conexion, RutaElegida, 5)`. Haz que VCL seleccione el destino mediante un diálogo de guardado y muestre el número de filas o el error. La unidad no sobrescribe; si el archivo existe, elige otro nombre.

Con datos sintéticos, prueba un inventario vacío (solo cabecera); acentos y cero inicial; punto y coma, comillas y saltos de línea en nombres; un nombre que comience por `=`; umbral 5 inclusivo; destino existente (debe quedar idéntico), ruta sin permisos y limpieza de temporales tras error. Importa como texto al revisar. Pendiente compilar Delphi 12.1 y ejecutar estas comprobaciones en Windows.
