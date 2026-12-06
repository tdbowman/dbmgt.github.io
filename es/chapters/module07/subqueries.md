# Subconsultas y CTE

## ¿Qué es una subconsulta?

Una **subconsulta** es una consulta dentro de otra consulta. Te permite usar la respuesta a una pregunta como parte de otra:

> "¿Qué ejemplares cuestan más que **el ejemplar promedio**?"

```sql
SET search_path TO library;

SELECT barcode, cost
FROM items
WHERE cost > (SELECT avg(cost) FROM items);   -- la subconsulta se ejecuta primero y devuelve un número
```

Una subconsulta siempre va entre paréntesis.

## Tres formas de subconsulta

Lo que devuelve una subconsulta decide dónde puedes usarla.

### 1. Escalar: un solo valor

```sql
-- La fecha del préstamo más reciente
SELECT max(checked_out_at) FROM loans;
```

Úsala en cualquier lugar donde quepa un solo valor, como una comparación o una columna del `SELECT`.

### 2. De columna: una lista de valores

```sql
-- Los id de las sucursales en barrios con ingreso mediano menor de $60,000
SELECT b.branch_id
FROM branches AS b
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
WHERE n.median_household_income < 60000;
```

Úsala con `IN`, `ANY` o `ALL`.

### 3. De tabla: filas y columnas

Úsala en `FROM`, como si fuera una tabla. Necesita un alias.

## Dónde van las subconsultas

### En `WHERE`

```sql
-- Usuarios cuya sucursal principal está en un barrio de menores ingresos
SELECT display_name
FROM patrons
WHERE home_branch_id IN (
    SELECT b.branch_id
    FROM branches AS b
    JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
    WHERE n.median_household_income < 60000
)
LIMIT 10;
```

### En `SELECT`

```sql
-- Cada sucursal con su proporción del total de ejemplares
SELECT b.name,
       (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id) AS items,
       round(100.0 * (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id)
                    / (SELECT count(*) FROM items), 1)                    AS pct_of_collection
FROM branches AS b
ORDER BY items DESC;
```

### En `FROM` (una tabla derivada)

```sql
-- Promedio de préstamos por usuario, según el estado de la tarjeta
SELECT p.card_status, round(avg(per_patron.loans), 1) AS avg_loans
FROM (SELECT patron_id, count(*) AS loans FROM loans GROUP BY patron_id) AS per_patron
JOIN patrons AS p ON p.patron_id = per_patron.patron_id
GROUP BY p.card_status;
```

### En `HAVING`

```sql
-- Sucursales que organizaron más programas que la sucursal promedio
SELECT branch_id, count(*) AS programs
FROM programs
GROUP BY branch_id
HAVING count(*) > (SELECT count(*)::numeric / count(DISTINCT branch_id) FROM programs);
```

## Operadores de subconsulta

### `IN` y `NOT IN`

```sql
-- Títulos que tienen asignado al menos un encabezamiento de materia en español
SELECT title
FROM titles
WHERE title_id IN (
    SELECT ts.title_id
    FROM title_subjects AS ts
    JOIN subjects AS s ON s.subject_id = ts.subject_id
    WHERE s.heading = 'Spanish language materials'
)
LIMIT 10;
```

```{warning}
**`NOT IN` y `NULL` no se llevan.** Si la lista de la subconsulta contiene aunque sea un `NULL`, `x NOT IN (lista)` nunca es verdadero, y la consulta devuelve **cero filas**, sin ningún error. `computer_sessions.patron_id` es `NULL` en los pases de invitado, así que esto no devuelve nada:

`SELECT count(*) FROM patrons WHERE patron_id NOT IN (SELECT patron_id FROM computer_sessions);`

Usa `NOT EXISTS` en su lugar (abajo), o filtra los `NULL` dentro de la subconsulta.
```

### `EXISTS` y `NOT EXISTS`

`EXISTS` pregunta "¿hay al menos una fila que coincida?". No le importa qué contiene la fila, por eso se suele escribir `SELECT 1`.

```sql
-- Usuarios que han usado una computadora pública
SELECT count(*)
FROM patrons AS p
WHERE EXISTS (SELECT 1 FROM computer_sessions AS s WHERE s.patron_id = p.patron_id);

-- Usuarios que nunca han usado una (seguro ante NULL, a diferencia de NOT IN)
SELECT count(*)
FROM patrons AS p
WHERE NOT EXISTS (SELECT 1 FROM computer_sessions AS s WHERE s.patron_id = p.patron_id);
```

### `ANY` y `ALL`

```sql
-- Ejemplares que cuestan más que ALGÚN ejemplar de Southside (más que el más barato de ahí)
SELECT count(*) FROM items
WHERE cost > ANY (SELECT cost FROM items WHERE branch_id = 6);

-- Ejemplares que cuestan más que TODOS los ejemplares de Southside (más que el más caro)
SELECT count(*) FROM items
WHERE cost > ALL (SELECT cost FROM items WHERE branch_id = 6);
```

`> ANY` significa lo mismo que `> min(...)`, y `> ALL` lo mismo que `> max(...)`. Mucha gente encuentra más claros `min` y `max`.

## Subconsultas correlacionadas

Las subconsultas que hemos visto se ejecutan una vez. Una subconsulta **correlacionada** hace referencia a la consulta externa, así que se ejecuta una vez *por cada fila externa*:

```sql
-- La fecha del préstamo más reciente de cada usuario
SELECT p.display_name,
       (SELECT max(l.checked_out_at)
        FROM loans AS l
        WHERE l.patron_id = p.patron_id) AS last_loan     -- p viene de la consulta externa
FROM patrons AS p
LIMIT 10;
```

Las subconsultas correlacionadas son fáciles de escribir y de leer, pero en tablas grandes pueden ser muy lentas: en [Ajuste del rendimiento](../module08/performance-tuning.md), reescribir una como JOIN hizo una consulta unas 180 veces más rápida. Si una consulta con una subconsulta correlacionada es lenta, prueba un `JOIN` con `GROUP BY` o una función de ventana.

## Expresiones de tabla comunes (`WITH`)

Anidar subconsultas dentro de subconsultas se vuelve difícil de leer muy rápido. Una **expresión de tabla común** (CTE, por sus siglas en inglés) le pone nombre a una subconsulta desde el principio, para que puedas construir una consulta en pasos legibles:

```sql
WITH loans_per_patron AS (
    SELECT patron_id, count(*) AS loans
    FROM loans
    GROUP BY patron_id
),
heavy_borrowers AS (
    SELECT patron_id
    FROM loans_per_patron
    WHERE loans >= 50
)
SELECT b.name AS home_branch, count(*) AS heavy_borrowers
FROM heavy_borrowers AS h
JOIN patrons  AS p ON p.patron_id = h.patron_id
JOIN branches AS b ON b.branch_id = p.home_branch_id
GROUP BY b.name
ORDER BY heavy_borrowers DESC;
```

Léela de arriba hacia abajo como una receta: primero cuenta los préstamos por usuario, luego conserva a quienes toman muchos préstamos y luego cuéntalos por sucursal. Cada paso se puede probar por separado. Las CTE se usan en el resto del libro; el módulo 12 también muestra las CTE **recursivas**, que pueden seguir cadenas de relaciones.

## ¿Subconsulta o JOIN?

Muchas preguntas se pueden responder de las dos maneras:

```sql
-- Subconsulta
SELECT display_name FROM patrons
WHERE home_branch_id IN (SELECT branch_id FROM branches WHERE public_computers > 20);

-- JOIN
SELECT p.display_name
FROM patrons AS p
JOIN branches AS b ON b.branch_id = p.home_branch_id
WHERE b.public_computers > 20;
```

| Usa una subconsulta o CTE cuando... | Usa un JOIN cuando... |
|---|---|
| Filtras por una lista o compruebas si algo existe (`IN`, `EXISTS`) | Necesitas columnas de ambas tablas en la salida |
| Necesitas primero un agregado y luego una comparación | El rendimiento importa en tablas grandes y la subconsulta es correlacionada |
| La lógica paso a paso es más fácil de leer | La relación es una clave foránea sencilla |

El planificador de PostgreSQL a menudo convierte internamente las subconsultas con `IN` y `EXISTS` en combinaciones, así que en esos casos elige la forma que se lea más claro.

## Patrones comunes

### La fila con el valor máximo

```sql
-- El ejemplar más caro
SELECT barcode, cost FROM items
WHERE cost = (SELECT max(cost) FROM items);
```

### Los N primeros de cada grupo

```sql
-- El programa más reciente de cada sucursal (DISTINCT ON de PostgreSQL)
SELECT DISTINCT ON (branch_id) branch_id, title, starts_at
FROM programs
ORDER BY branch_id, starts_at DESC;
```

Para los *N* primeros de cada grupo (no solo el primero), usa `rank()` en una función de ventana; consulta [Funciones de ventana](window-functions.md).

## Práctica

1. Encuentra a los usuarios que han hecho una reserva pero nunca han tomado nada en préstamo. Escríbelo una vez con `NOT EXISTS` y otra con `LEFT JOIN ... IS NULL`.
2. ¿Qué títulos tienen más ejemplares que el título promedio?
3. Con una CTE, encuentra el mes con más sesiones de computadora de cada sucursal.
4. Muestra la trampa de `NOT IN`: cuenta los usuarios `NOT IN` los id de usuario de `computer_sessions`. Después corrígelo de dos maneras distintas.

```{admonition} Datos y sociedad
:class: seealso
La trampa de `NOT IN` es un ejemplo pequeño de un patrón grande: **los `NULL` también representan personas.** Los id de usuario `NULL` en `computer_sessions` son usuarios con pase de invitado: a menudo personas sin tarjeta de la biblioteca, y a menudo las personas a las que la biblioteca más quiere llegar. Una consulta que maneja mal los `NULL` no solo devuelve un número equivocado; las borra del análisis.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe subconsultas y CTE que parecen correctas y a veces no devuelven nada.

**Lo que necesitas saber para revisarlas.** Cómo se comporta `NOT IN` cuando la lista contiene un `NULL`, y por qué `NOT EXISTS` es más seguro.

**Pruébalo.** Pídele a una IA "los usuarios que nunca usaron una computadora de la biblioteca". Si usa `NOT IN` sobre `computer_sessions.patron_id`, ejecútala. ¿Cuántas filas devuelve? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Subquery Expressions](https://www.postgresql.org/docs/current/functions-subquery.html), [WITH Queries (Common Table Expressions)](https://www.postgresql.org/docs/current/queries-with.html) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 8, secciones sobre subconsultas (en Canvas)

---

**Siguiente:** [Agregación](aggregation.md)
