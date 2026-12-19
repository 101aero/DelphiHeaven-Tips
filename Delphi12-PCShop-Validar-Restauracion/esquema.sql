WITH requerido(tabla,columna) AS (VALUES
 ('PRODUCTOS','CODIGO'),('PRODUCTOS','NOMBRE'),('PRODUCTOS','PRECIO'),('PRODUCTOS','STOCK'),
 ('VENTAS','ID'),('VENTAS','FECHA'),('VENTAS','CODIGOPRODUCTO'),
 ('VENTAS','CANTIDAD'),('VENTAS','PRECIOUNITARIO'),('VENTAS','TOTAL')
), tablas AS (
 SELECT upper(name) AS nombre FROM main.sqlite_master WHERE type='table'
), columnas AS (
 SELECT 'PRODUCTOS' AS tabla, upper(name) AS columna FROM pragma_table_info('PRODUCTOS')
 UNION ALL
 SELECT 'VENTAS', upper(name) FROM pragma_table_info('VENTAS')
)
SELECT r.tabla, r.columna FROM requerido r
WHERE NOT EXISTS (SELECT 1 FROM tablas t WHERE t.nombre=r.tabla)
   OR NOT EXISTS (SELECT 1 FROM columnas c WHERE c.tabla=r.tabla AND c.columna=r.columna)
ORDER BY r.tabla,r.columna;
