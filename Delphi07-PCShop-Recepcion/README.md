# Delphi 07 · Recepción de mercancía con FireDAC y SQLite

Ejemplo para un TPV: registrar una línea de albarán y aumentar las existencias en una sola transacción. La combinación proveedor + albarán + código solo se acepta una vez. Si el mismo producto viene en varias líneas del mismo albarán, consolida sus cantidades antes de registrar. Usa identificadores estables tal como se almacenan; la comparación de códigos es exacta, incluidas mayúsculas y minúsculas. No sustituye un módulo de compras, facturación o proveedores.

## Pruebas SQL reproducibles

```sh
python3 test_recepcion.py
```

Las nueve pruebas ejecutan las sentencias de la unidad en SQLite 3.53.1, con datos sintéticos: registro, duplicado, otro proveedor, otro producto, producto inexistente, cantidad cero, desbordamiento, límite inclusivo y migración repetida. El arnés reproduce la frontera de transacción en Python.

## Uso en una base de prueba

1. Prepara una copia sintética con `PRODUCTOS(Codigo, Stock)` y una fila `P01` con stock 10. Aplica `schema.sql` como migración, no dentro de la operación.
2. Añade `PCShopRecepcion.pas` a un proyecto Delphi con FireDAC. Desde el Data Module llama a `RegistrarRecepcion(Conexion, 'PROV-01', 'A-001', 'P01', 4)` con la conexión SQLite abierta, en su hilo propietario y sin transacción externa.
3. Comprueba el resultado esperado: stock 14 y una recepción. Si se repite la llamada, debe rechazarse y conservar ambos valores. Si la conexión queda en un estado incierto, no generes una referencia nueva para reintentar: consulta antes la recepción por su clave.
4. Antes de adaptar el ejemplo al TPV, revisa la identidad estable del producto y proveedor, la compatibilidad de la migración y la escritura en el historial de movimientos existente dentro de la misma transacción. Esta tabla conserva el código histórico como texto, no configura catálogos ni un flujo de facturas.

Referencias: [SQLite: transacciones](https://www.sqlite.org/lang_transaction.html), [Embarcadero: transacciones en FireDAC](https://docwiki.embarcadero.com/RADStudio/Athens/en/Managing_Transactions_(FireDAC)).
