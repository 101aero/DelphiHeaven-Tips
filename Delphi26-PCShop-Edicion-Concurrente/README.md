# Delphi 26 — PC Shop: edición optimista de fichas de producto

Dos operadores pueden abrir una ficha al mismo tiempo. Si uno cambia el precio o el nombre, guardar la copia antigua sin comprobarla puede perder el cambio. Este patrón complementa Delphi 09 (no sobrescribir stock) y Delphi 24 (confirmar precio en la venta): protege la edición de datos de catálogo entre operadores.

## Integración propuesta
- Al seleccionar explícitamente el producto, copiar código, nombre y precio Double originales a TFichaOriginal, antes de alterar campos. No conservar una referencia de TObjectList ni reconstruir los originales desde ediciones de texto. Invalidar la edición antes de cualquier recarga o filtro y durante repintado; bloquear Guardar hasta nueva selección explícita o Nuevo. Distinguir estado inválido del modo Alta; no convertir un conflicto en INSERT. El código visible que se pase al helper corresponde al producto realmente seleccionado, no al índice anterior.
- El Data Module llama a GuardarFicha con la conexión SQLite abierta. El UPDATE compara la ficha original y el código de la selección; no escribe stock. La comparación del importe usa el Double leído originalmente, sin volver a convertir el precio formateado.
- Resultado True significa una fila procesada; el guardado será definitivo según la transacción del llamador. El helper no abre/cierra una transacción ni confirma otras operaciones. False indica contexto cambiado o ficha inexistente/alterada: recargar por código, mostrar valores actuales y dejar que el operador confirme otra vez. Los errores de motor se propagan: no confundir bloqueo de SQLite con conflicto de datos.
- Se trata de comparación de valores, no número de revisión: no detecta cambios que vuelven exactamente al valor anterior ni una eliminación y recreación con mismo código y valores. Si se requiere detectar cada modificación o reutilización del código, hace falta identidad permanente y versión explícita. No se altera el esquema actual.
- Mantener alta y ajustes de stock en sus rutas separadas. El helper solo cambia nombre/precio; no ejecuta ventas ni movimientos.

## Reproducir
`python3 test_edicion.py`: diez pruebas sobre una base temporal, con dos conexiones reales SQLite, ejecutando exactamente el UPDATE contenido en la unidad. Las pruebas SQL cubren conflictos, selección de código, stock independiente, eliminación, relectura y valores idénticos.

Referencias: [SQLite UPDATE](https://sqlite.org/lang_update.html) y [Embarcadero: comandos FireDAC](https://docwiki.embarcadero.com/RADStudio/Athens/en/Executing_Commands_%28FireDAC%29).
