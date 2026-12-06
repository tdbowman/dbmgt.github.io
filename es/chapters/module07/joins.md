# Combinaciones en SQL (JOIN)

## ¿Por qué combinar tablas?

Una base de datos normalizada reparte la información entre varias tablas para que cada dato se guarde una sola vez. Una fila de préstamo no contiene el nombre del usuario ni el título del libro. Contiene `patron_id` e `item_id`, que apuntan a filas de otras tablas:

```sql
SET search_path TO library;

SELECT loan_id, item_id, patron_id, checked_out_at
FROM loans
LIMIT 3;
```

Para responder "¿quién tomó prestado qué?", **combinas** (*join*) las tablas de nuevo, haciendo coincidir cada clave foránea con la clave primaria a la que hace referencia.

## Los tipos de JOIN de un vistazo

| Combinación | Devuelve |
|---|---|
| `INNER JOIN` | Solo las filas con coincidencia en ambas tablas |
| `LEFT JOIN` | Todas las filas de la tabla izquierda, más las coincidencias de la derecha (o `NULL`) |
| `RIGHT JOIN` | Todas las filas de la tabla derecha, más las coincidencias de la izquierda |
| `FULL JOIN` | Todas las filas de ambas, emparejadas donde se pueda |
| `CROSS JOIN` | Todas las combinaciones de filas |

Imagina la tabla izquierda como un círculo y la derecha como otro. `INNER` es la intersección; `LEFT` es todo el círculo izquierdo; `FULL` son los dos círculos.

## `INNER JOIN`

```sql
-- Cada préstamo con el nombre del usuario
SELECT l.loan_id,
       p.display_name,
       l.checked_out_at::date AS checked_out
FROM loans   AS l
INNER JOIN patrons AS p ON p.patron_id = l.patron_id
LIMIT 10;
```

`INNER` es el valor predeterminado, así que `JOIN` a secas significa `INNER JOIN`. Las filas sin coincidencia en el otro lado se descartan.

`AS l` y `AS p` son **alias de tabla**: nombres cortos que hacen legible la consulta y dejan claro de qué tabla viene cada columna.

```{important}
**Combina por la clave foránea, no por dos claves primarias.** `ON p.patron_id = l.patron_id` empareja la *clave foránea* del préstamo con la *clave primaria* del usuario. Un error común es `ON p.patron_id = l.loan_id`, que empareja dos claves primarias que no tienen relación. PostgreSQL lo ejecuta sin quejarse, porque ambas son enteros, y devuelve disparates: el usuario 5 "tomó prestado" el préstamo 5. Revisa cada cláusula `ON`: un lado debe ser una clave foránea que apunte a la clave del otro lado.
```

### Varias condiciones

```sql
-- Préstamos hechos en la propia sucursal principal del usuario
SELECT p.display_name, l.checkout_branch_id
FROM loans AS l
JOIN patrons AS p
  ON p.patron_id = l.patron_id
 AND p.home_branch_id = l.checkout_branch_id
LIMIT 10;
```

## `LEFT JOIN` (combinación externa izquierda)

Un `LEFT JOIN` conserva **todas las filas de la tabla izquierda**, aunque no tengan coincidencia. Los valores faltantes vuelven como `NULL`.

```sql
-- Cada barrio y su sucursal, incluidos los barrios que no tienen
SELECT n.name AS neighborhood,
       b.name AS branch
FROM neighborhoods AS n
LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id
ORDER BY n.name;
```

| neighborhood | branch |
|---|---|
| Cedar Park | *NULL* |
| Eastgate | Eastgate Branch |
| Harbor Heights | *NULL* |
| ... | ... |

Con un `INNER JOIN`, Cedar Park y Harbor Heights simplemente desaparecerían, y un informe basado en esa consulta nunca mencionaría que dos barrios no tienen biblioteca.

### Encontrar filas sin coincidencia

`LEFT JOIN ... WHERE derecha.clave IS NULL` encuentra las filas que **no** tienen pareja. Es uno de los patrones más útiles de SQL:

```sql
-- Títulos que nadie ha tomado en préstamo en 2026
SELECT DISTINCT t.title, t.format
FROM titles AS t
LEFT JOIN items AS i ON i.title_id = t.title_id
LEFT JOIN loans AS l ON l.item_id  = i.item_id
                    AND l.checked_out_at >= '2026-01-01'   -- la condición de fecha va en ON...
WHERE l.loan_id IS NULL;                                   -- ...para que los títulos sin coincidencia lleguen hasta aquí
```

Fíjate dónde va la condición de fecha. En la cláusula `ON`, limita *qué préstamos pueden coincidir*, y los títulos sin préstamos en 2026 conservan una fila de `NULL`. Si la pasas a la cláusula `WHERE`, descartaría esas filas de `NULL` y convertiría tu `LEFT JOIN` otra vez en una combinación interna, así que la consulta no devolvería nada.

```sql
-- Usuarios que nunca han tomado nada en préstamo
SELECT p.display_name, p.registered_on
FROM patrons AS p
LEFT JOIN loans AS l ON l.patron_id = p.patron_id
WHERE l.loan_id IS NULL;
```

## `RIGHT JOIN`

`RIGHT JOIN` es un `LEFT JOIN` con las tablas intercambiadas. Estas dos consultas son equivalentes:

```sql
SELECT n.name, b.name FROM branches AS b RIGHT JOIN neighborhoods AS n ON b.neighborhood_id = n.neighborhood_id;
SELECT n.name, b.name FROM neighborhoods AS n LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id;
```

La mayoría de la gente escribe siempre `LEFT JOIN` y pone primero la tabla de la que quiere "conservar todo"; es más fácil de leer.

## `FULL JOIN`

`FULL JOIN` conserva las filas sin coincidencia de **ambos** lados. Es útil para comparar dos listas:

```sql
-- Comparar qué sucursales tienen sesiones en computadoras públicas con cuáles organizan programas
SELECT COALESCE(s.branch_id, pr.branch_id) AS branch_id,
       s.sessions,
       pr.programs
FROM (SELECT branch_id, count(*) AS sessions FROM computer_sessions GROUP BY branch_id) AS s
FULL JOIN (SELECT branch_id, count(*) AS programs FROM programs GROUP BY branch_id) AS pr
       ON pr.branch_id = s.branch_id
ORDER BY branch_id;
```

`COALESCE(a, b)` devuelve el primer valor que no sea `NULL`, así que el id de la sucursal aparece venga del lado que venga.

## `CROSS JOIN`

Un `CROSS JOIN` empareja **cada** fila de una tabla con **cada** fila de la otra. Con 6 sucursales y 5 formatos, obtienes 30 filas. Es útil para construir una cuadrícula completa y después llenarla:

```sql
-- ¿Cuántos títulos de cada formato tiene cada sucursal? Incluye los ceros.
SELECT b.name, f.format, count(i.item_id) AS items
FROM branches AS b
CROSS JOIN (SELECT DISTINCT format FROM titles) AS f
LEFT JOIN titles AS t ON t.format = f.format
LEFT JOIN items  AS i ON i.title_id = t.title_id AND i.branch_id = b.branch_id
GROUP BY b.name, f.format
ORDER BY b.name, f.format;
```

Sin el `CROSS JOIN`, las combinaciones de sucursal y formato sin ejemplares no aparecerían en absoluto. Pero ten cuidado: un producto cruzado accidental (una condición `ON` que falta) entre dos tablas grandes puede producir miles de millones de filas.

## Autocombinación (*self-join*)

Una tabla puede combinarse **consigo misma**, usando dos alias distintos. ¿Qué parejas de autores han escrito un título juntos?

```sql
SELECT a1.display_name AS author,
       a2.display_name AS coauthor,
       t.title
FROM title_authors AS ta1
JOIN title_authors AS ta2 ON ta2.title_id = ta1.title_id
                         AND ta2.author_id > ta1.author_id      -- cada pareja una vez, nunca un autor consigo mismo
JOIN authors AS a1 ON a1.author_id = ta1.author_id
JOIN authors AS a2 ON a2.author_id = ta2.author_id
JOIN titles  AS t  ON t.title_id   = ta1.title_id
WHERE ta1.role = 'author' AND ta2.role = 'author'
LIMIT 10;
```

## Combinar muchas tablas

Las preguntas reales a menudo cruzan cuatro o cinco tablas. Sigue las claves foráneas paso a paso: préstamo → ejemplar → título, y préstamo → sucursal.

```sql
-- Los 10 préstamos más recientes: quién, qué y dónde
SELECT l.checked_out_at,
       p.display_name,
       t.title,
       b.name AS branch
FROM loans    AS l
JOIN patrons  AS p ON p.patron_id = l.patron_id
JOIN items    AS i ON i.item_id   = l.item_id
JOIN titles   AS t ON t.title_id  = i.title_id
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
ORDER BY l.checked_out_at DESC
LIMIT 10;
```

### Cuidado con la multiplicación de filas

Combinar una fila del lado "uno" con muchas filas del lado "muchos" repite la fila del lado "uno" una vez por coincidencia. Es correcto, pero puede inflar los totales sin que lo notes:

```sql
-- INCORRECTO: el costo de cada ejemplar se repite una vez por préstamo, así que el "valor total" sale demasiado alto
SELECT b.name, sum(i.cost) AS collection_value
FROM branches AS b
JOIN items AS i ON i.branch_id = b.branch_id
JOIN loans AS l ON l.item_id   = i.item_id
GROUP BY b.name;

-- CORRECTO: no combines tablas que no necesitas
SELECT b.name, sum(i.cost) AS collection_value
FROM branches AS b
JOIN items AS i ON i.branch_id = b.branch_id
GROUP BY b.name;
```

Si un número parece demasiado grande, revisa si un JOIN multiplicó tus filas.

## Variantes de sintaxis

```sql
-- JOIN ... ON explícito (preferido: la condición queda junto a la combinación)
SELECT p.display_name, b.name
FROM patrons AS p JOIN branches AS b ON b.branch_id = p.home_branch_id
LIMIT 3;

-- USING: abreviatura cuando ambas columnas se llaman igual
SELECT name, count(*)
FROM items JOIN branches USING (branch_id)
GROUP BY name;

-- Estilo antiguo: tablas separadas por comas y condición en WHERE. Funciona, pero si olvidas
-- la condición del WHERE obtienes un producto cruzado. Evítalo.
SELECT p.display_name, b.name
FROM patrons AS p, branches AS b
WHERE b.branch_id = p.home_branch_id
LIMIT 3;
```

**Evita `NATURAL JOIN`.** Combina por *todas* las columnas que se llaman igual en ambas tablas. `patrons NATURAL JOIN branches` combinaría por `neighborhood_id` (ambas tablas la tienen) en lugar de por la sucursal principal, lo que da resultados equivocados sin avisar, y se rompe si alguien agrega después una columna con el mismo nombre.

## Buenas prácticas

1. Usa `JOIN ... ON` explícito.
2. Ponle alias a cada tabla y antepón el alias a cada columna (`p.display_name`, no `display_name`).
3. Revisa cada `ON`: clave foránea = la clave a la que hace referencia.
4. Usa `LEFT JOIN` cuando importen las filas sin coincidencia, y recuerda que `INNER JOIN` las oculta.
5. Crea índices en las columnas de clave foránea que usas para combinar (módulo 8).
6. Comprueba que los conteos tengan sentido después de combinar.

## Práctica

1. Enumera todas las reservas con el nombre para mostrar del usuario, el título y el nombre de la sucursal donde se recogerá.
2. Encuentra las sucursales que no han organizado ningún programa `'author_talk'`. (Pista: `LEFT JOIN` con la condición en `ON`).
3. ¿Qué materias no están asignadas a ningún título?
4. Para cada préstamo de noviembre de 2026, muestra el título y si se hizo en la sucursal principal del usuario.

```{admonition} Datos y sociedad
:class: seealso
Elegir entre `INNER JOIN` y `LEFT JOIN` decide quién aparece en tus resultados. Una combinación interna de barrios con sucursales hace desaparecer del informe a los dos barrios sin biblioteca, y con ellos, la evidencia más fuerte para construir una. Cuando las personas o los lugares *sin* coincidencia forman parte de la historia, usa un `LEFT JOIN` y mira los `NULL`.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los informes escritos por IA usan `INNER JOIN` por defecto, que descarta en silencio las filas sin coincidencia.

**Lo que necesitas saber para revisarlas.** Los tipos de JOIN, y cuándo las filas sin coincidencia son justamente la noticia.

**Pruébalo.** Pídele a una IA "los préstamos por vecindario". ¿Aparecen los vecindarios sin sucursal? Reescribe la consulta para que aparezcan. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Joins Between Tables](https://www.postgresql.org/docs/current/tutorial-join.html), [Joined Tables](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 8, "Advanced SQL", secciones sobre combinaciones (en Canvas)
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), sección 4.1, "Join Expressions" (en Canvas)

---

**Siguiente:** [Subconsultas](subqueries.md)
