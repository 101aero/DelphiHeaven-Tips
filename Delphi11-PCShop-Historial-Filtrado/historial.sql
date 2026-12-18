SELECT id, cliente_id, producto, unidades, total_centimos
FROM ventas_demo
WHERE (:todos = 1 OR cliente_id = :cliente)
  AND (:buscar = 0 OR instr(producto, :texto) > 0)
ORDER BY id;
