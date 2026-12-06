# Sentencias SELECT

`SELECT` recupera datos de una o más tablas. Es el comando de SQL que más vas a escribir, y este capítulo lo trata a fondo. Todos los ejemplos usan la base de datos de la biblioteca PLPL:

```sql
SET search_path TO library;
```

## Sintaxis básica

```sql
SELECT columns
FROM table
WHERE conditions
ORDER BY columns
LIMIT number;
```

Solo `SELECT` y `FROM` son obligatorias. Las cláusulas deben aparecer en este orden.

## Elegir columnas

```sql
-- Todas las columnas (útil para explorar; evítalo en las consultas terminadas)
SELECT * FROM titles;

-- Columnas específicas
SELECT title, publication_year FROM titles;
```

### Cálculos y alias

Puedes calcular valores nuevos y ponerles nombre con `AS`:

```sql
SELECT title,
       publication_year,
       2026 - publication_year AS age_in_years
FROM titles;

SELECT barcode   AS "Item barcode",       -- las comillas dobles permiten espacios y mayúsculas
       cost,
       cost * 1.1 AS replacement_estimate
FROM items;
```

## Filtrar con `WHERE`

### Operadores de comparación

| Operador | Significado |
|----------|---------|
| `=` | Igual a |
| `<>` o `!=` | Distinto de |
| `<`, `>` | Menor que, mayor que |
| `<=`, `>=` | Menor o igual que, mayor o igual que |

```sql
SELECT title, publication_year FROM titles WHERE publication_year >= 2020;
SELECT title FROM titles WHERE format = 'dvd';
SELECT name FROM branches WHERE public_computers <> 16;
```

### `AND`, `OR`, `NOT`

```sql
-- Las dos condiciones: libros en español
SELECT title FROM titles
WHERE language_code = 'spa' AND format = 'book';

-- Cualquiera de las dos: audiolibros o libros electrónicos
SELECT title, format FROM titles
WHERE format = 'audiobook' OR format = 'ebook';

-- Negación
SELECT title, audience FROM titles
WHERE NOT audience = 'adult';
```

`AND` se evalúa antes que `OR`, así que **usa paréntesis** siempre que los combines:

```sql
-- Títulos juveniles o infantiles que ADEMÁS están en español
SELECT title, audience FROM titles
WHERE (audience = 'teen' OR audience = 'juvenile')
  AND language_code = 'spa';
```

Sin los paréntesis, esa consulta devolvería todos los títulos juveniles en cualquier idioma, más los títulos infantiles en español.

## Operadores especiales

### `BETWEEN`

```sql
-- Publicados de 2000 a 2009 (BETWEEN incluye los dos extremos)
SELECT title, publication_year FROM titles
WHERE publication_year BETWEEN 2000 AND 2009;
```

```{warning}
Con marcas de tiempo, `BETWEEN '2026-03-01' AND '2026-03-31'` *deja fuera* casi todo el 31 de marzo, porque `'2026-03-31'` significa la medianoche al inicio de ese día. Para fechas y horas, usa `>= inicio AND < día_siguiente_al_final`:
`WHERE checked_out_at >= '2026-03-01' AND checked_out_at < '2026-04-01'`
```

### `IN`

```sql
SELECT title, format FROM titles
WHERE format IN ('dvd', 'audiobook', 'hotspot');
```

### `LIKE` e `ILIKE` (coincidencia de patrones)

| Patrón | Coincide con |
|---------|---------|
| `%` | Cualquier secuencia de caracteres, incluso ninguna |
| `_` | Exactamente un carácter |

```sql
SELECT title FROM titles WHERE title LIKE 'The %';         -- empieza con "The "
SELECT title FROM titles WHERE title LIKE '%: A Novel';    -- termina en ": A Novel"
SELECT title FROM titles WHERE title LIKE '%River%';       -- contiene "River"
SELECT title FROM titles WHERE title ILIKE '%river%';      -- ILIKE no distingue mayúsculas y minúsculas (PostgreSQL)
```

`LIKE` compara caracteres, no significados: `'%garden%'` encuentra "Gardening", pero `'%gardens%'` no. El módulo 12 muestra la búsqueda de texto completo, que lo hace mejor.

### `IS NULL` e `IS NOT NULL`

`NULL` significa **desconocido o faltante**, no cero ni cadena vacía. No puedes comprobarlo con `=`:

```sql
-- Incorrecto: no devuelve nada, porque NULL = NULL no es verdadero (es desconocido)
SELECT * FROM loans WHERE returned_at = NULL;

-- Correcto: ejemplares que siguen prestados
SELECT loan_id, item_id, due_on FROM loans
WHERE returned_at IS NULL;

-- Usuarios que dieron un correo electrónico
SELECT display_name, email FROM patrons
WHERE email IS NOT NULL;
```

## Ordenar con `ORDER BY`

```sql
SELECT name, public_computers FROM branches
ORDER BY public_computers DESC;            -- DESC = de mayor a menor; ASC (el predeterminado) = de menor a mayor

-- Ordenar por varias columnas: los más recientes primero y, dentro de cada año, en orden alfabético
SELECT title, publication_year FROM titles
ORDER BY publication_year DESC, title;

-- Puedes ordenar por un alias
SELECT title, 2026 - publication_year AS age
FROM titles
ORDER BY age;
```

Sin `ORDER BY`, **el orden de las filas no está garantizado**, aunque parezca constante. Si el orden importa, pídelo.

Los `NULL` quedan *al final* en orden ascendente y *al principio* en orden descendente. Puedes cambiarlo con `NULLS FIRST` o `NULLS LAST`:

```sql
SELECT title, publication_year FROM titles
ORDER BY publication_year DESC NULLS LAST;
```

## Limitar los resultados

```sql
-- Los 10 ejemplares más caros
SELECT barcode, cost FROM items
ORDER BY cost DESC
LIMIT 10;

-- Los 10 siguientes (filas 11 a 20), como cuando una página web muestra la "página 2"
SELECT barcode, cost FROM items
ORDER BY cost DESC
LIMIT 10 OFFSET 10;
```

`LIMIT` sin `ORDER BY` te da *unas* 10 filas cualesquiera, no las 10 "primeras".

## Eliminar duplicados con `DISTINCT`

```sql
-- ¿Qué formatos existen?
SELECT DISTINCT format FROM titles ORDER BY format;

-- ¿Qué combinaciones de formato y público existen?
SELECT DISTINCT format, audience FROM titles ORDER BY format, audience;
```

## Todo junto

```sql
-- Los 15 libros para adultos más recientes en español o en polaco
SELECT title,
       language_code,
       publication_year
FROM titles
WHERE format = 'book'
  AND audience = 'adult'
  AND language_code IN ('spa', 'pol')
  AND publication_year IS NOT NULL
ORDER BY publication_year DESC, title
LIMIT 15;
```

## El orden en que SQL ejecuta una consulta

Tú *escribes* `SELECT` primero, pero PostgreSQL *procesa* las cláusulas en otro orden:

| Paso | Cláusula | Qué sucede |
|---:|---|---|
| 1 | `FROM` (y `JOIN`) | Se eligen las tablas |
| 2 | `WHERE` | Se conservan solo las filas que cumplen la condición |
| 3 | `GROUP BY` | Se forman los grupos (módulo 7) |
| 4 | `HAVING` | Se conservan solo los grupos que cumplen la condición |
| 5 | `SELECT` | Se calculan las columnas de salida y los alias |
| 6 | `DISTINCT` | Se eliminan los duplicados |
| 7 | `ORDER BY` | Se ordena |
| 8 | `LIMIT` / `OFFSET` | Se recorta el resultado |

Esto explica un error común: **no puedes** usar un alias del `SELECT` en el `WHERE` (el paso 2 ocurre antes de que el alias exista en el paso 5), pero **sí puedes** usarlo en `ORDER BY` (paso 7).

```sql
-- Error: column "age" does not exist
SELECT title, 2026 - publication_year AS age FROM titles WHERE age < 5;

-- Funciona: repite la expresión
SELECT title, 2026 - publication_year AS age FROM titles WHERE 2026 - publication_year < 5;
```

## Práctica

Escribe una consulta para cada inciso. Inténtalo antes de revisar el [cuaderno interactivo](sql-practice.ipynb).

1. Todas las sucursales, en orden alfabético, con sus fechas de apertura.
2. Los usuarios cuyo `card_status` es `'expired'`, con su nombre para mostrar y su fecha de registro.
3. Los títulos que contienen "Map" en cualquier parte, sin distinguir mayúsculas y minúsculas.
4. Los 5 ejemplares más antiguos que siguen en la colección (`status` distinto de `'withdrawn'`), según `acquired_on`.
5. Los programas de la categoría `'esl'` con asistencia mayor que 20, los más recientes primero.
6. Cada `language_code` distinto de `titles`.

```{admonition} Datos y sociedad
:class: seealso
`WHERE email IS NOT NULL` parece un filtro inofensivo. Pero si una biblioteca envía su encuesta solo a los usuarios con correo electrónico, deja fuera sin decirlo al 16% de los usuarios de la PLPL que no tienen uno, que probablemente son los que menos acceso a internet tienen. Cada cláusula `WHERE` decide quién aparece en tus resultados. Pregúntate a quién deja fuera.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Las herramientas de texto a SQL (*text-to-SQL*) convierten preguntas en lenguaje natural en consultas. El SQL suele ejecutarse; el riesgo es que responda una pregunta ligeramente distinta.

**Lo que necesitas saber para revisarlas.** `SELECT`, `WHERE`, `NULL` y el orden lógico de una consulta.

**Pruébalo.** Dale a una IA la definición de la tabla `patrons` y pídele "los usuarios sin correo electrónico". ¿Usa `IS NULL`? ¿Su conteo coincide con el tuyo? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Querying a Table](https://www.postgresql.org/docs/current/tutorial-select.html), [SELECT](https://www.postgresql.org/docs/current/sql-select.html), [Pattern Matching](https://www.postgresql.org/docs/current/functions-matching.html) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 7, secciones sobre `SELECT` (en Canvas)

---

**Siguiente:** [Práctica de SQL: cuaderno de Jupyter](sql-practice.ipynb)
