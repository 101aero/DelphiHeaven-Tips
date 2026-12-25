# Delphi 18 — PC Shop: buscar nombres de productos con %, _ y ~

Ejemplo aislado de búsqueda parcial por nombre y exacta por código, basado en qryBuscarProductos de PC Shop (Data Module FireDAC y SQLite). El operador LIKE trata % y _ como comodines incluso si el patrón llega mediante un parámetro. Esta mejora aplica ESCAPE '~' y convierte los caracteres introducidos en literales antes de construir el patrón de búsqueda (escapa ~ primero, después % y _).

## Uso
Añade PCShopBusquedaLiteral.pas a una aplicación Delphi con una conexión SQLite FireDAC abierta. Llama a BuscarProductosLiterales(Conexion, Texto); consume la consulta de solo lectura y libérala en finally. La proyección Codigo, Nombre, Precio, Stock permite reutilizar el modelo actual. Para integrar en el Data Module, cambia la consulta existente y pasa Trim(ABusqueda) a ambos parámetros, **sin añadir porcentajes en Delphi** (ya los añade SQL). Mantén el comportamiento de la interfaz para una búsqueda vacía.

Se conserva el orden por código y límite 100; no se garantiza que el código exacto aparezca entre los primeros 100 cuando la búsqueda coincide con muchos nombres. El LIKE estándar sigue sin plegado universal de mayúsculas Unicode: no promete ignorar acentos ni equivalencias lingüísticas. No se añade índice ni se cambia la base. El uso de % inicial puede requerir explorar filas en búsquedas grandes.

## Pruebas
`python3 test_sqlite.py` extrae el SQL real de la unidad y ejecuta 11 regresiones sobre SQLite con datos sintéticos. Los parámetros se vinculan como texto. El test de texto vacío llama directamente al SQL (el método Delphi usa Trim). 
[SQLite: expresiones, LIKE y ESCAPE](https://sqlite.org/lang_expr.html).
