# Vistas, vistas materializadas e índices

Este capítulo trata tres herramientas que cambian la forma en que *usas* tus tablas sin cambiar lo que se guarda en ellas:

- Una **vista** guarda una consulta con un nombre, para que puedas usarla como una tabla.
- Una **vista materializada** guarda los *resultados* de una consulta, para que leerlos sea rápido.
- Un **índice** es una estructura de búsqueda que ayuda a PostgreSQL a encontrar filas sin leer toda la tabla.

```sql
SET search_path TO library;
```

```{note}
**Sobre "hoy".** Los datos de la PLPL terminan el **30 de noviembre de 2026**. Cuando una consulta necesita la fecha de hoy (por ejemplo, para encontrar los ejemplares con retraso), este libro usa `DATE '2026-11-30'` en lugar de `CURRENT_DATE`, para que tus resultados coincidan con los del libro sin importar cuándo los ejecutes. En un sistema real usarías `CURRENT_DATE`.
```

## Vistas

Una **vista** es un `SELECT` guardado con un nombre. No contiene datos propios: cada vez que consultas la vista, PostgreSQL ejecuta la consulta en la que se basa.

El personal de la biblioteca necesita ver constantemente qué está prestado en este momento. Eso requiere combinar cuatro tablas, y nadie quiere volver a escribirlo cada vez:

```sql
CREATE VIEW current_loans AS
SELECT l.loan_id,
       p.display_name               AS patron,
       p.card_number,
       t.title,
       b.name                       AS branch,
       l.checked_out_at::date       AS checked_out,
       l.due_on,
       DATE '2026-11-30' - l.due_on AS days_overdue
FROM loans    AS l
JOIN patrons  AS p ON p.patron_id = l.patron_id
JOIN items    AS i ON i.item_id   = l.item_id
JOIN titles   AS t ON t.title_id  = i.title_id
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
WHERE l.returned_at IS NULL;
```

Ahora la vista funciona como una tabla:

```sql
-- Ejemplares con retraso por sucursal
SELECT branch, count(*) AS overdue
FROM current_loans
WHERE days_overdue > 0
GROUP BY branch
ORDER BY overdue DESC;
```

### ¿Para qué usar vistas?

| Propósito | Ejemplo |
|---|---|
| **Simplificar** | Ocultar una combinación complicada detrás de un nombre, como `current_loans` |
| **Coherencia** | Que todos usen la misma definición de "con retraso" o de "usuario activo" |
| **Seguridad** | Dar a algunos usuarios acceso a una vista que omite las columnas sensibles |
| **Estabilidad** | Cambiar las tablas de fondo manteniendo iguales las columnas de la vista, para que los informes no se rompan |

El uso para la seguridad importa muchísimo en una biblioteca. Un voluntario que programa actividades necesita saber quién es un usuario, pero no su número de teléfono, su correo ni su año de nacimiento:

```sql
CREATE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id, card_status
FROM patrons;

-- En el módulo 14 aprenderás a dar acceso a la vista, pero no a la tabla:
-- GRANT SELECT ON patron_directory TO volunteer_role;
```

### Modificar y eliminar vistas

```sql
-- Cambiar la definición (puedes agregar columnas al final, pero no quitarlas ni cambiarles el nombre)
CREATE OR REPLACE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id, card_status, registered_on
FROM patrons;

DROP VIEW IF EXISTS patron_directory;
```

### Vistas actualizables y `WITH CHECK OPTION`

Una vista sencilla (una sola tabla, sin `GROUP BY`, `DISTINCT`, agregados ni operaciones de conjuntos) es **actualizable** automáticamente: un `UPDATE` sobre la vista cambia la tabla de fondo. Agrega `WITH CHECK OPTION` y PostgreSQL rechaza cualquier cambio que haga que la fila quede fuera de la vista:

```sql
CREATE VIEW blocked_patrons AS
SELECT patron_id, display_name, card_status
FROM patrons
WHERE card_status = 'blocked'
WITH CHECK OPTION;

-- Esto falla: la fila dejaría de estar 'blocked', así que desaparecería de la vista
UPDATE blocked_patrons
SET card_status = 'active'
WHERE patron_id = (SELECT min(patron_id) FROM blocked_patrons);
-- ERROR:  new row violates check option for view "blocked_patrons"
```

## Vistas materializadas

Una vista normal vuelve a ejecutar su consulta cada vez. Si esa consulta recorre 64,000 préstamos y el informe se abre cien veces al día, el trabajo se repite cien veces. Una **vista materializada** ejecuta la consulta una vez y **guarda los resultados** como una tabla.

```sql
CREATE MATERIALIZED VIEW branch_monthly_stats AS
SELECT b.branch_id,
       b.name                                              AS branch,
       date_trunc('month', l.checked_out_at)::date         AS month,
       count(*)                                            AS loans,
       count(DISTINCT l.patron_id)                         AS unique_borrowers,
       count(*) FILTER (WHERE l.returned_at::date > l.due_on) AS returned_late
FROM loans AS l
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
GROUP BY b.branch_id, b.name, month;
```

Los 64,000 préstamos se resumen en un par de cientos de filas. Los tableros y los informes leen el resumen:

```sql
SELECT branch, sum(loans) AS loans_2026
FROM branch_monthly_stats
WHERE month >= DATE '2026-01-01'
GROUP BY branch
ORDER BY loans_2026 DESC;
```

En nuestra máquina de prueba, `EXPLAIN ANALYZE` (siguiente capítulo) mostró que esta consulta tardaba **0.08 ms** sobre la vista materializada y **10.2 ms** sobre la tabla `loans`: más de 100 veces más rápido. En un sistema de bibliotecas real con millones de préstamos, la diferencia es entre un informe que se carga al instante y uno que agota el tiempo de espera.

### El inconveniente: la actualización

Una vista materializada es una instantánea. Los préstamos nuevos no aparecen hasta que la **actualizas** (*refresh*):

```sql
REFRESH MATERIALIZED VIEW branch_monthly_stats;
```

Una actualización simple bloquea la vista, así que nadie puede leerla hasta que termina. Si la vista tiene un **índice único**, puedes actualizarla sin bloquear a quienes la leen:

```sql
CREATE UNIQUE INDEX ON branch_monthly_stats (branch_id, month);

REFRESH MATERIALIZED VIEW CONCURRENTLY branch_monthly_stats;
```

Las bibliotecas suelen actualizar las vistas de resumen durante la noche, o con una tarea programada cada hora.

### ¿Vista o vista materializada?

| | Vista | Vista materializada |
|---|---|---|
| ¿Guarda datos? | No, solo la consulta | Sí, los resultados |
| ¿Siempre al día? | Sí | Solo hasta la última actualización |
| Velocidad | Igual que ejecutar la consulta | Rápida, como leer una tabla pequeña |
| ¿Se puede indexar? | No | Sí |
| Ideal para | Simplificar, seguridad, coherencia | Resúmenes costosos que se leen a menudo y pueden estar un poco desactualizados |

```{admonition} Datos y sociedad
:class: seealso
Una vista materializada es una decisión sobre **cuándo** se actualiza la verdad. Si un usuario paga una multa a las 10 a. m., pero el resumen de "tarjetas bloqueadas" se actualiza a medianoche, una persona del personal que lea el resumen al mediodía seguirá viendo al usuario como bloqueado. Siempre que guardes datos en caché, pregúntate a quién afecta el retraso.
```

## Índices

Sin un índice, encontrar todos los préstamos del usuario 42 implica leer cada una de las 64,000 filas (un **recorrido secuencial**, *sequential scan*). Un **índice** funciona como el índice al final de un libro: una lista ordenada de valores con apuntadores a dónde vive cada fila, para que PostgreSQL pueda saltar directamente a las filas que coinciden.

```sql
-- Una sola columna
CREATE INDEX idx_loans_checked_out_at ON loans (checked_out_at);

-- Varias columnas: ayuda a las consultas que filtran por patron_id, o por patron_id Y checked_out_at
CREATE INDEX idx_loans_patron_date ON loans (patron_id, checked_out_at);

-- Índice único: además garantiza que no haya dos filas con el mismo valor
CREATE UNIQUE INDEX idx_items_barcode ON items (barcode);
```

### Qué indexa PostgreSQL por ti y qué no

- **Las claves primarias y las restricciones `UNIQUE`**: se indexan automáticamente.
- **Las claves foráneas: NO se indexan automáticamente.** Esto sorprende a mucha gente. Si combinas o filtras por una columna de clave foránea (y casi siempre lo haces), crea tú el índice. Mira el final de [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql): para eso están esas líneas `CREATE INDEX`.

### Cuándo indexar

**Buenas candidatas:** las columnas de clave foránea; las columnas por las que filtras en `WHERE`; las columnas por las que combinas; las columnas por las que ordenas, sobre todo con `LIMIT`.

**Malas candidatas:** las tablas muy pequeñas (leerlas ya es rápido); las columnas con pocos valores distintos, como `card_status`, a menos que busques uno poco frecuente; las columnas en las que escribes constantemente, pero por las que rara vez buscas.

### Todo índice tiene un costo

| Beneficio | Costo |
|---|---|
| `SELECT`, `WHERE`, `JOIN` y `ORDER BY` más rápidos | `INSERT`, `UPDATE` y `DELETE` más lentos (también hay que actualizar cada índice) |
| Puede garantizar la unicidad | Ocupa espacio en disco |

Así que no lo indexes todo. Indexa lo que tus consultas necesitan y después **mide**. El siguiente capítulo, [Ajuste del rendimiento](performance-tuning.md), te muestra cómo demostrar con `EXPLAIN ANALYZE` que un índice ayudó, que es exactamente la evidencia que piden las Tareas 1 y 3.

### Tipos de índice

| Tipo | Úsalo para |
|---|---|
| **B-tree** (predeterminado) | Igualdad y rangos: `=`, `<`, `>`, `BETWEEN`, `ORDER BY` |
| **Hash** | Solo igualdad |
| **GIN** | Valores que contienen muchas partes: arreglos, `JSONB`, búsqueda de texto completo (módulo 12) |
| **GiST** | Datos geométricos y espaciales, rangos |
| **BRIN** | Tablas muy grandes cuyas filas se guardan más o menos en orden, como un registro por fecha |

### Ver y quitar índices

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'library' AND tablename = 'loans';

DROP INDEX IF EXISTS idx_loans_checked_out_at;
```

## Práctica

1. Crea una vista `overdue_by_patron` que muestre a cada usuario con al menos un ejemplar con retraso, cuántos ejemplares y la fecha de vencimiento más antigua.
2. Crea una vista materializada de las sesiones de computadora por sucursal y por mes (total de sesiones y total de minutos), dale un índice único y actualízala de forma concurrente.
3. ¿Cuáles de estas columnas indexarías y por qué? `patrons.email`, `patrons.card_status`, `holds.patron_id`, `programs.category`.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA recomienda índices con generosidad, a veces uno para cada columna.

**Lo que necesitas saber para revisarlas.** Lo que cuesta un índice (escrituras más lentas, más almacenamiento) y cuándo una vista o una vista materializada es la mejor herramienta.

**Pruébalo.** Pídele a una IA que indexe la tabla `loans`. Para cada índice, nombra la consulta que aceleraría. ¿Cuáles conservarías? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html), [Materialized Views](https://www.postgresql.org/docs/current/rules-materializedviews.html), [Indexes](https://www.postgresql.org/docs/current/indexes.html) (en inglés)
- Prakash, J. (2023). Indexing in Postgres: What is indexing? *Geek Culture* (Medium). (En Canvas).
- Rob & Coronel, *Database Systems*, capítulo 8 (Advanced SQL), secciones sobre vistas (en Canvas)
