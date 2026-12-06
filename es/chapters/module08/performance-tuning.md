# Ajuste del rendimiento: medir, cambiar, volver a medir

"Agregué un índice, así que la consulta ahora es más rápida" es una afirmación. "`EXPLAIN ANALYZE` mostró que la consulta tardaba 1.9 ms con un recorrido secuencial, y 0.09 ms con un recorrido por índice después de agregar el índice" es **evidencia**. Las Tareas 1 y 3 piden evidencia. Este capítulo te muestra cómo producirla.

El método es siempre el mismo:

1. **Mide** la consulta tal como está.
2. **Lee el plan** para averiguar *por qué* es lenta.
3. **Cambia una sola cosa**: agrega un índice, reescribe la consulta, particiona la tabla.
4. **Vuelve a medir** y compara.

```sql
SET search_path TO library;
```

## `EXPLAIN` y `EXPLAIN ANALYZE`

`EXPLAIN` muestra el **plan**: los pasos que PostgreSQL piensa seguir para ejecutar tu consulta. `EXPLAIN ANALYZE` **ejecuta** realmente la consulta e informa lo que pasó de verdad, incluido el tiempo que tardó cada paso.

```sql
EXPLAIN ANALYZE
SELECT started_at, minutes
FROM computer_sessions
WHERE patron_id = 42;
```

```text
 Seq Scan on computer_sessions  (cost=0.00..875.14 rows=9 width=10) (actual time=0.061..1.811 rows=15 loops=1)
   Filter: (patron_id = 42)
   Rows Removed by Filter: 44476
 Planning Time: 0.431 ms
 Execution Time: 1.876 ms
```

Cómo leerlo:

| Parte | Significado |
|---|---|
| `Seq Scan on computer_sessions` | El paso: leer toda la tabla, fila por fila |
| `cost=0.00..875.14` | La *estimación* del trabajo que hace PostgreSQL, en unidades arbitrarias (inicio..total). Sirve para comparar planes, no como tiempo |
| `rows=9` (en la parte `cost`) | Cuántas filas *esperaba* |
| `actual time=0.061..1.811` | Milisegundos hasta la primera fila..hasta la última fila |
| `rows=15` (en la parte `actual`) | Cuántas filas devolvió *en realidad* |
| `Rows Removed by Filter: 44476` | Leyó 44,491 filas para quedarse con 15. **Esta es la señal de alarma.** |
| `Execution Time` | El tiempo total de ejecución de la consulta. Este es el número que debes reportar |

Los planes son árboles: los pasos con más sangría se ejecutan primero y pasan sus resultados al paso de arriba. Lee desde la línea con más sangría hacia afuera.

```{warning}
`EXPLAIN ANALYZE` realmente ejecuta la sentencia. En un `UPDATE` o un `DELETE`, realmente cambia los datos. Envuélvelo en una transacción que reviertas:

`BEGIN; EXPLAIN ANALYZE DELETE FROM ...; ROLLBACK;`
```

### Pasos comunes de un plan

| Paso | Qué significa | Normalmente... |
|---|---|---|
| **Seq Scan** | Leer todas las filas de la tabla | Está bien en tablas pequeñas o cuando necesitas la mayoría de las filas; es un problema cuando necesitas unas pocas filas de una tabla grande |
| **Index Scan** | Usar un índice para encontrar las filas y luego leerlas de la tabla | Bueno cuando necesitas una fracción pequeña de las filas |
| **Index Only Scan** | Todo lo necesario está en el índice; no se toca la tabla | Muy rápido |
| **Bitmap Index / Heap Scan** | Usar un índice para reunir las ubicaciones que coinciden y luego leerlas en el orden del disco | Bueno para una cantidad media de filas |
| **Nested Loop** | Por cada fila de un lado, buscar las coincidencias en el otro | Rápido cuando un lado es pequeño y el otro está indexado |
| **Hash Join** | Construir una tabla hash con un lado y sondearla con el otro | Bueno para combinar conjuntos grandes con `=` |
| **Sort**, **HashAggregate** | Ordenar para `ORDER BY`; agrupar para `GROUP BY` | Cuidado con los ordenamientos que se desbordan al disco con muchos datos |

## Solución 1: agregar un índice

El plan anterior lee 44,491 filas para encontrar 15. Ese es el trabajo de un índice:

```sql
CREATE INDEX idx_sessions_patron ON computer_sessions (patron_id);
ANALYZE computer_sessions;   -- actualizar las estadísticas que usa el planificador

EXPLAIN ANALYZE
SELECT started_at, minutes
FROM computer_sessions
WHERE patron_id = 42;
```

```text
 Bitmap Heap Scan on computer_sessions  (cost=4.36..35.94 rows=9 width=10) (actual time=0.031..0.074 rows=15 loops=1)
   Recheck Cond: (patron_id = 42)
   Heap Blocks: exact=13
   ->  Bitmap Index Scan on idx_sessions_patron  (cost=0.00..4.36 rows=9 width=0) (actual time=0.017..0.018 rows=15 loops=1)
         Index Cond: (patron_id = 42)
 Execution Time: 0.092 ms
```

**Resultado:** de 1.88 ms (recorrido secuencial de 44,491 filas) a 0.09 ms (búsqueda por índice de 15 filas), unas 20 veces más rápido. El costo estimado bajó de 875 a 36. Esa oración, con esos números, es lo que va en tu informe.

## Solución 2: escribir la consulta para que pueda usar el índice

Un índice sobre `checked_out_at` guarda las marcas de tiempo en orden. Envolver la columna en una función la oculta del índice:

```sql
CREATE INDEX idx_loans_checked_out ON loans (checked_out_at);

-- No puede usar el índice: primero hay que calcular date() para cada fila
EXPLAIN ANALYZE
SELECT count(*) FROM loans
WHERE date(checked_out_at) = DATE '2026-03-14';
--  Seq Scan on loans ... Rows Removed by Filter: 63934
--  Execution Time: 5.035 ms

-- La misma pregunta, escrita como un rango sobre la columna sin modificar: usa el índice
EXPLAIN ANALYZE
SELECT count(*) FROM loans
WHERE checked_out_at >= DATE '2026-03-14'
  AND checked_out_at <  DATE '2026-03-15';
--  Index Only Scan using idx_loans_checked_out on loans ...
--  Execution Time: 0.062 ms
```

El índice existía en ambos casos. Solo la segunda consulta pudo usarlo, y se ejecutó unas 80 veces más rápido. Otros patrones que ocultan una columna de su índice: `lower(email) = ...` (solución: un índice sobre `lower(email)`), `LIKE '%término'` con un comodín al principio, y comparar una columna con un valor de otro tipo.

## Solución 3: reescribir una consulta lenta

Los índices no son la única herramienta. Esta consulta pregunta "¿cuántas reservas tiene cada usuario?" con una **subconsulta correlacionada**, que se ejecuta una vez por cada fila de la consulta externa:

```sql
EXPLAIN ANALYZE
SELECT p.patron_id,
       p.display_name,
       (SELECT count(*) FROM holds AS h WHERE h.patron_id = p.patron_id) AS holds
FROM patrons AS p;
```

```text
 Seq Scan on patrons p  (cost=0.00..558180.00 rows=4000 width=26) (actual rows=4000 loops=1)
   SubPlan 1
     ->  Aggregate  (... loops=4000)
           ->  Seq Scan on holds h  (... loops=4000)
                 Filter: (patron_id = p.patron_id)
                 Rows Removed by Filter: 6998
 Execution Time: 924.534 ms
```

`loops=4000` es la pista: toda la tabla `holds` se recorrió 4,000 veces. Reescrita como un JOIN y un `GROUP BY`, el trabajo se hace una sola vez:

```sql
EXPLAIN ANALYZE
SELECT p.patron_id, p.display_name, count(h.hold_id) AS holds
FROM patrons AS p
LEFT JOIN holds AS h ON h.patron_id = p.patron_id
GROUP BY p.patron_id;
--  Hash Right Join ...
--  Execution Time: 5.152 ms
```

De 925 ms a 5.2 ms, unas 180 veces más rápido, y los resultados son idénticos. (Un índice sobre `holds.patron_id` también salvaría la primera versión. Pruébalo y compara los tres tiempos).

## Solución 4: particionar una tabla grande

El **particionamiento** divide una tabla grande en piezas físicas más pequeñas, mientras que las consultas siguen viendo una sola tabla. Cuando la cláusula `WHERE` de una consulta abarca solo algunas particiones, PostgreSQL se salta por completo las demás; esto se llama **poda de particiones** (*partition pruning*). Particionar por fecha es lo más común, porque la mayoría de las preguntas son sobre datos recientes y los datos viejos se pueden archivar de una partición a la vez.

```sql
CREATE TABLE sessions_by_year (
    session_id  INTEGER     NOT NULL,
    branch_id   INTEGER     NOT NULL,
    patron_id   INTEGER,
    started_at  TIMESTAMPTZ NOT NULL,
    minutes     SMALLINT    NOT NULL,
    PRIMARY KEY (session_id, started_at)     -- debe incluir la clave de partición
) PARTITION BY RANGE (started_at);

CREATE TABLE sessions_2024 PARTITION OF sessions_by_year
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');
CREATE TABLE sessions_2025 PARTITION OF sessions_by_year
    FOR VALUES FROM ('2025-01-01') TO ('2026-01-01');
CREATE TABLE sessions_2026 PARTITION OF sessions_by_year
    FOR VALUES FROM ('2026-01-01') TO ('2027-01-01');

INSERT INTO sessions_by_year SELECT * FROM computer_sessions;
ANALYZE sessions_by_year;

EXPLAIN
SELECT branch_id, sum(minutes)
FROM sessions_by_year
WHERE started_at >= '2026-06-01' AND started_at < '2026-07-01'
GROUP BY branch_id;
```

```text
 HashAggregate
   Group Key: sessions_by_year.branch_id
   ->  Seq Scan on sessions_2026 sessions_by_year
         Filter: ((started_at >= ...) AND (started_at < ...))
```

Solo se leyó `sessions_2026`; las particiones de 2024 y 2025 se podaron. Con 44,000 filas, el tiempo que se ahorra es mínimo. Con 44 millones de filas, el particionamiento suele ser lo que mantiene usable un sistema.

```{note}
El particionamiento tiene costos: la clave primaria debe incluir la columna de partición, tienes que crear las particiones nuevas antes de que lleguen sus datos (o agregar una partición `DEFAULT`), y las consultas que *no* filtran por la clave de partición pueden volverse más lentas. No particiones una tabla solo porque puedes. Particiona cuando una tabla es muy grande y la mayoría de las consultas filtran por la misma columna.
```

## Acelerar también los cambios (la "C", la "U" y la "D" de CRUD)

La Tarea 3 te pide optimizar tus consultas CRUD, no solo tus `SELECT`:

- **Inserciones por lotes.** Un solo `INSERT ... VALUES (...), (...), (...)` con 1,000 filas, o `COPY`, es muchísimo más rápido que 1,000 `INSERT` separados.
- **Agrupa muchos cambios en una sola transacción.** Cada `COMMIT` tiene que esperar al disco; un `COMMIT` para 1,000 cambios es mucho más rápido que 1,000 confirmaciones.
- **Haz que `UPDATE` y `DELETE` encuentren rápido sus filas.** `UPDATE loans SET ... WHERE patron_id = 42` necesita un índice sobre `patron_id`, igual que un `SELECT`. Compruébalo con `BEGIN; EXPLAIN ANALYZE UPDATE ...; ROLLBACK;`.
- **Recuerda que los índices hacen más lentas las escrituras.** Si agregaste cinco índices para acelerar las lecturas, mide también tus inserciones antes y después, y reporta el costo.

## Mantener al día las estadísticas: `ANALYZE` y `VACUUM`

El planificador elige entre los planes usando **estadísticas** sobre tus datos: conteos de filas, valores comunes, cómo se distribuyen los valores. Si cargas muchos datos y ejecutas consultas de inmediato, esas estadísticas pueden estar desactualizadas y el planificador puede elegir mal. Ejecuta:

```sql
ANALYZE loans;          -- actualizar las estadísticas de una tabla
ANALYZE;                -- ...o de toda la base de datos
```

Cuando se actualizan o eliminan filas, PostgreSQL conserva las versiones viejas hasta que se limpian. `VACUUM` recupera ese espacio. El proceso de fondo **autovacuum** hace ambos trabajos automáticamente, así que rara vez necesitas ejecutarlos a mano, salvo justo después de una carga grande o de una eliminación grande. (`VACUUM FULL` reescribe toda la tabla y la bloquea mientras trabaja; no lo uses a la ligera).

## Reportar tus resultados

Para cada optimización, tu informe técnico debe incluir:

1. **La consulta** (el SQL).
2. **El problema**: las líneas relevantes del plan "antes" y lo que revelan ("el recorrido secuencial descartó 44,476 filas para devolver 15").
3. **El cambio** que hiciste y por qué esperabas que ayudara.
4. **El plan "después"** y su tiempo.
5. **La comparación**: antes y después, en números y como razón ("de 1.88 ms a 0.09 ms, unas 20× más rápido").
6. **El costo**, si lo hay (inserciones más lentas, más espacio en disco, un resumen que puede quedar desactualizado).

```{tip}
Los tiempos varían de una ejecución a otra, y la primera suele ser más lenta porque los datos todavía no están en memoria. Ejecuta cada consulta **tres veces** y reporta el valor de en medio (la mediana). Indica qué versión de PostgreSQL y qué tipo de computadora usaste.
```

Una manera compacta de presentar la evidencia:

| Consulta | Cambio | Antes | Después | Aceleración |
|---|---|---:|---:|---:|
| Sesiones de un usuario | Índice sobre `computer_sessions(patron_id)` | 1.88 ms | 0.09 ms | ~20× |
| Préstamos de un día | Reescribí `date(col) =` como un rango | 5.04 ms | 0.06 ms | ~80× |
| Reservas por usuario | Subconsulta correlacionada → `LEFT JOIN` + `GROUP BY` | 924.5 ms | 5.2 ms | ~180× |

Consulta el apéndice [Informes técnicos](../../appendices/technical-reports.md) para saber cómo redactar el resto.

## Práctica

1. Ejecuta `EXPLAIN ANALYZE` sobre: todas las reservas hechas por el usuario 100. Agrega un índice sobre `holds(patron_id)`, ejecuta `ANALYZE` y vuelve a medir. Reporta ambos números.
2. Busca en tu trabajo del Ejercicio 5 una consulta que filtre con una función alrededor de una columna. Reescríbela para que se pueda usar un índice y demuéstralo con `EXPLAIN ANALYZE`.
3. Crea un índice compuesto sobre `loans (patron_id, checked_out_at)`. Muestra una consulta que se beneficie de él y otra que filtre solo por `checked_out_at` y no se beneficie.

```{admonition} Datos y sociedad
:class: seealso
El rendimiento también es una cuestión de equidad. Una búsqueda en el catálogo que tarda ocho segundos con una conexión rápida en casa puede agotar el tiempo de espera en la computadora pública más usada de la biblioteca, o en un teléfono con poca señal, y esos suelen ser los usuarios que no tienen otra opción. "Suficientemente rápido" depende de con quién lo pruebes.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA reescribe consultas lentas y promete que ahora son más rápidas.

**Lo que necesitas saber para revisarlas.** Cómo medir: `EXPLAIN ANALYZE` antes y después, un cambio a la vez. Una afirmación no es evidencia.

**Pruébalo.** Pídele a una IA que acelere una consulta lenta de PLPL. Mide antes y después. ¿Tenía razón, y por cuánto? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) (en inglés)
- Documentación de PostgreSQL: [Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)
- Documentación de PostgreSQL: [Populating a Database](https://www.postgresql.org/docs/current/populate.html) (carga rápida)
- Rogov, E. (2023). *PostgreSQL 14 Internals*, parte IV, "Query Execution". Postgres Professional. PDF gratuito en [postgrespro.com](https://edu.postgrespro.com/postgresql_internals-14_en.pdf) (en inglés)
