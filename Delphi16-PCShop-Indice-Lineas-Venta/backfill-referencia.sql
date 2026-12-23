INSERT INTO LINEAS_VENTA
  (IdVenta, CodigoProducto, Cantidad, PrecioUnitario, TotalLinea)
SELECT
  v.Id, v.CodigoProducto, v.Cantidad, v.PrecioUnitario, v.Total
FROM VENTAS v
WHERE NOT EXISTS (
  SELECT 1 FROM LINEAS_VENTA lv WHERE lv.IdVenta = v.Id
);
