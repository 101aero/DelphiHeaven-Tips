# Delphi 24 · PC Shop: comprobar el precio antes de confirmar la venta

Ejemplo aislado para una política de TPV que exige reconfirmar si cambia el precio del catálogo. En [Datos.pas](https://github.com/101aero/PcshopPV/blob/main/Datos.pas) RegistrarVenta utiliza AProducto.Precio para cabecera y línea; [Datos.dfm](https://github.com/101aero/PcshopPV/blob/main/Datos.dfm) qryDescontarStock solo comprueba existencias. No es un incidente reproducido, ni exige cambiar las reglas de descuentos autorizados.

La unidad sustituye exclusivamente el paso de descuento. Conserva StartTransaction/Commit/Rollback, cabecera, línea y movimiento en RegistrarVenta, que sigue siendo el único propietario. Dentro de la transacción, en lugar de qryDescontarStock.ExecSQL y su comprobación:
```pascal
if not DescontarStockPrecioVigente(FDConnection1, AProducto.Codigo,
  ACantidad, AProducto.Precio) then
begin
  FDConnection1.Rollback;
  FUltimoError := 'El precio o las existencias han cambiado. Actualice la ficha y confirme la venta.';
  Exit;
end;
```
Añade PCShopPrecioVigente al uses. No vuelvas a descontar stock ni registres otro movimiento. Mantén el tratamiento de excepciones y rollback exterior; una excepción de conexión no significa precio cambiado. Si no se afecta exactamente una fila, cancela toda la operación, recarga y pide confirmar. No reemplaces automáticamente el precio del carrito. No utilices para promociones que permitan una diferencia deliberada. Debe pasarse el Double original leído del catálogo, no reconstruido de un texto formateado; comparación exacta del valor persistido, sin convertir este ejemplo en un modelo contable de céntimos. Para otra política de precios define una versión/tarifa autorizada.

## Comprobaciones
`python3 test_sqlite.py` ejecuta la sentencia exacta extraída de Pascal contra SQLite, con dos conexiones y datos sintéticos. Nueve casos: venta correcta, precio cambiado y reconfirmación, falta de stock, producto inexistente, stock exacto, cantidad no positiva, otro producto intacto, rollback tras descuento y precio cero. Las tablas de prueba simulan el subconjunto de las tablas reales. 

Referencias: [SQLite UPDATE](https://www.sqlite.org/lang_update.html), [FireDAC ejecución de comandos](https://docwiki.embarcadero.com/RADStudio/Athens/en/Executing_Commands_%28FireDAC%29).
