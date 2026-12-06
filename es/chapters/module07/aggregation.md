# Agregación

## ¿Qué es la agregación?

La **agregación** resume muchas filas en un solo valor: cuántos préstamos, la multa promedio, el préstamo más antiguo. Combinada con `GROUP BY`, produce una fila de resumen por grupo: préstamos *por sucursal*, sesiones *por mes*. Casi todas las preguntas que hace el consejo directivo de una biblioteca son preguntas de agregación.

```sql
SET search_path TO library;
```

## Funciones de agregación

| Función | Devuelve |
|---|---|
| `count(*)` | El número de filas |
| `count(columna)` | El número de valores no `NULL` de la columna |
| `count(DISTINCT columna)` | El número de valores distintos no `NULL` |
| `sum(columna)` | El total |
| `avg(columna)` | La media |
| `min(columna)`, `max(columna)` | El menor y el mayor (funciona con números, fechas y texto) |
| `string_agg(columna, ', ')` | Los valores unidos en una sola cadena |

```sql
SELECT count(*)                         AS total_loans,
       count(returned_at)               AS returned,          -- los NULL (todavía prestados) no se cuentan
       count(DISTINCT patron_id)        AS different_borrowers,
       min(checked_out_at)::date        AS first_loan,
       max(checked_out_at)::date        AS latest_loan,
       round(avg(renewals), 2)          AS avg_renewals
FROM loans;
```

```sql
SELECT count(*)            AS fines,
       sum(amount)         AS total_assessed,
       round(avg(amount), 2) AS average_fine,
       max(amount)         AS largest_fine
FROM fines;
```

## `GROUP BY`

`GROUP BY` divide las filas en grupos y calcula los agregados **para cada grupo**:

```sql
-- Ejemplares por sucursal
SELECT branch_id, count(*) AS items
FROM items
GROUP BY branch_id
ORDER BY items DESC;
```

**La regla:** cada columna del `SELECT` debe estar dentro de una función de agregación o aparecer en `GROUP BY`. Si no, PostgreSQL no puede saber cuál de los muchos valores del grupo mostrar:

```sql
-- Error: column "items.barcode" must appear in the GROUP BY clause or be used in an aggregate function
SELECT branch_id, barcode, count(*) FROM items GROUP BY branch_id;
```

### Agrupar por varias columnas

```sql
-- Títulos por formato y público
SELECT format, audience, count(*) AS titles
FROM titles
GROUP BY format, audience
ORDER BY format, audience;
```

### Agrupar por un valor calculado

```sql
-- Préstamos por mes
SELECT date_trunc('month', checked_out_at)::date AS month,
       count(*) AS loans
FROM loans
GROUP BY month
ORDER BY month;
```

`date_trunc('month', ...)` redondea una marca de tiempo hacia abajo al primer día de su mes. Es la forma estándar de agrupar por mes, por semana (`'week'`), por año (`'year'`), etc.

### Agrupar con un JOIN

Para mostrar nombres en lugar de identificadores, primero combina y después agrupa:

```sql
SELECT b.name AS branch, count(*) AS loans
FROM loans AS l
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
GROUP BY b.name
ORDER BY loans DESC;
```

## Filtrar grupos con `HAVING`

`WHERE` filtra **filas** antes de agrupar. `HAVING` filtra **grupos** después de agregar:

```sql
-- Usuarios con 50 préstamos o más
SELECT patron_id, count(*) AS loans
FROM loans
GROUP BY patron_id
HAVING count(*) >= 50
ORDER BY loans DESC;
```

```sql
-- Con ambos: solo entre los préstamos de 2026 (WHERE), las sucursales con más de 6,000 (HAVING)
SELECT checkout_branch_id, count(*) AS loans_2026
FROM loans
WHERE checked_out_at >= '2026-01-01'
GROUP BY checkout_branch_id
HAVING count(*) > 6000;
```

| | `WHERE` | `HAVING` |
|---|---|---|
| Filtra | Filas | Grupos |
| Se ejecuta | Antes de `GROUP BY` | Después de `GROUP BY` |
| ¿Puede usar agregados? | No | Sí |

Si una condición no usa un agregado, ponla en `WHERE`: es más claro y se agrupan menos filas.

## Conteos condicionales con `FILTER`

A menudo quieres varios conteos lado a lado, cada uno con su propia condición. `FILTER (WHERE ...)` aplica una condición a un solo agregado:

```sql
SELECT b.name AS branch,
       count(*)                                                  AS loans,
       count(*) FILTER (WHERE l.returned_at IS NULL)             AS still_out,
       count(*) FILTER (WHERE l.returned_at::date > l.due_on)    AS returned_late,
       round(100.0 * count(*) FILTER (WHERE l.returned_at::date > l.due_on)
                   / count(*), 1)                                AS pct_late
FROM loans AS l
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
GROUP BY b.name
ORDER BY pct_late DESC;
```

En SQL más antiguo se escribe lo mismo como `sum(CASE WHEN ... THEN 1 ELSE 0 END)`. Lo verás en otros libros y bases de datos. `FILTER` es más claro y forma parte del estándar SQL.

## Porcentajes y promedios: darles sentido a los números

Un conteo a secas rara vez le dice mucho a quien lo lee. Compáralo con algo:

```sql
-- La proporción de cada formato en el total de títulos
SELECT format,
       count(*) AS titles,
       round(100.0 * count(*) / (SELECT count(*) FROM titles), 1) AS pct
FROM titles
GROUP BY format
ORDER BY titles DESC;
```

Acuérdate del `100.0`. `100 * count(*) / total` es división entera en PostgreSQL, así que 2/3 se vuelve 0. Las funciones de ventana ofrecen otra manera de calcular proporciones; consulta [Funciones de ventana](window-functions.md).

## Subtotales con `ROLLUP`

`GROUP BY ROLLUP (...)` agrega filas de subtotal y de total general:

```sql
SELECT format, audience, count(*) AS titles
FROM titles
GROUP BY ROLLUP (format, audience)
ORDER BY format, audience;
```

Las filas donde `audience` es `NULL` son el subtotal de ese formato; la fila donde ambos son `NULL` es el total general.

## Listas con `string_agg`

```sql
-- Cada título con todas sus materias en una línea
SELECT t.title,
       string_agg(s.heading, '; ' ORDER BY s.heading) AS subjects
FROM titles AS t
JOIN title_subjects AS ts ON ts.title_id  = t.title_id
JOIN subjects       AS s  ON s.subject_id = ts.subject_id
GROUP BY t.title_id, t.title
LIMIT 10;
```

## Los agregados y `NULL`

- `count(*)` cuenta filas; `count(columna)` omite los `NULL`.
- `sum`, `avg`, `min` y `max` ignoran los `NULL`.
- Si **todos** los valores son `NULL` (o no hay filas), `sum` devuelve `NULL`, no 0. Usa `COALESCE(sum(x), 0)` cuando necesites un 0.

```sql
-- avg() ignora la asistencia NULL (programas que todavía no se han realizado)
SELECT category,
       count(*)                 AS programs,
       count(attendance)        AS with_attendance,
       round(avg(attendance))   AS avg_attendance
FROM programs
GROUP BY category
ORDER BY avg_attendance DESC;
```

Ignorar los `NULL` suele ser lo correcto, pero piénsalo: si los valores faltantes no son aleatorios (por ejemplo, programas pequeños donde nadie registró la asistencia), el promedio estará sesgado.

## El orden en que se ejecutan las cláusulas

| Paso | Cláusula |
|---:|---|
| 1 | `FROM`, `JOIN` |
| 2 | `WHERE` |
| 3 | `GROUP BY` |
| 4 | `HAVING` |
| 5 | `SELECT` (se calculan los agregados y los alias) |
| 6 | `ORDER BY` |
| 7 | `LIMIT` |

Por eso `HAVING count(*) > 50` funciona, pero `HAVING loans > 50` (con el alias) no funciona en SQL estándar, mientras que `ORDER BY loans` sí.

## Práctica

1. ¿Cuántos usuarios hay en cada `card_status`? ¿Qué porcentaje representa cada uno?
2. El importe total y promedio de las multas por año (`date_trunc('year', assessed_on)`).
3. Para cada sucursal, el número de sesiones de computadora y el total de horas de uso (`sum(minutes) / 60.0`).
4. Las materias asignadas a más de 100 títulos.
5. Para cada barrio, la proporción de usuarios sin correo electrónico registrado.

```{admonition} Datos y sociedad
:class: seealso
Un promedio describe a todos y a nadie. La espera promedio por una reserva en todo el sistema de la PLPL es de unos 18 días, lo cual no suena alarmante, pero `GROUP BY pickup_branch_id` muestra que los usuarios de Eastgate y Southside esperan más de tres semanas, mientras que los de Central Library esperan nueve días. **Desagregar** (descomponer un número por grupos) es la manera de hacer visibles las desigualdades. Siempre que reportes una cifra general, pregúntate cómo se ve grupo por grupo.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA resume los datos con un solo número global: un total, un promedio, una tasa.

**Lo que necesitas saber para revisarlas.** `GROUP BY`, `HAVING`, `FILTER` y el hábito de desglosar un resumen por los grupos a los que sirves.

**Pruébalo.** Pídele a una IA el promedio de días que tarda en cumplirse una reserva. Luego agrúpalo por sucursal de recogida. ¿Qué escondía el número único? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Aggregate Functions (tutorial)](https://www.postgresql.org/docs/current/tutorial-agg.html), [Aggregate Functions (reference)](https://www.postgresql.org/docs/current/functions-aggregate.html), [GROUPING SETS, CUBE, and ROLLUP](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUPING-SETS) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 7, secciones sobre funciones de agregación y agrupamiento (en Canvas)

---

**Siguiente:** [Funciones de ventana](window-functions.md)
