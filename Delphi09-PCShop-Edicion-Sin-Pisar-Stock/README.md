# Delphi 09 · Editar la ficha sin pisar existencias

Ejemplo aislado de mantenimiento de un TPV. `GuardarFichaProducto` actualiza nombre y precio con parámetros; no recibe ni escribe el stock. Usa una conexión FireDAC abierta del llamador. Si hay una transacción activa, el llamador decide cuándo confirmar o revertir; el método no la cierra. La consulta no registra un movimiento porque no modifica cantidades.

En un formulario VCL, en modo edición muestra las existencias como solo lectura. Para modificarlas usa el flujo de ajuste auditado. El alta conserva su stock inicial. Aplica el contrato también al Data Module, quitando cualquier parámetro Stock sobrante del UPDATE.

```pascal
if GuardarFichaProducto(dmDatos.FDConnection1, 'P01', 'Adaptador USB', 12.50) then
  RefrescarVistaProductos;
```

Ejecuta `python3 test_edicion_sin_stock.py`. Las pruebas extraen la sentencia de la unidad Pascal; con una base desechable y dos conexiones, simulan la ficha que muestra 10, un ajuste confirmado a 14 y la edición posterior de precio. Reproducen el efecto de la forma anterior en ese esquema y comparan el resultado con la consulta acotada. El ejemplo no resuelve cambios simultáneos de precio entre dos operadores; eso requiere control de versiones si el negocio lo necesita.
