# Funciones de ventana

`GROUP BY` responde preguntas como "¿cuántos préstamos tuvo cada sucursal?" colapsando muchas filas en una fila por grupo. Pero algunas preguntas necesitan el detalle *y* el resumen al mismo tiempo:

- ¿Cuáles fueron los **3 títulos más prestados** de cada sucursal?
- ¿Cuál es la **proporción** de cada sucursal en el total de préstamos?
- ¿Cuál es el **total acumulado** de préstamos mes a mes, y cuánto **cambió** cada mes respecto del anterior?
- ¿Cuántos días pasaron entre un préstamo de un usuario y su préstamo **anterior**?

Las **funciones de ventana** responden estas preguntas. Una función de ventana calcula sobre un conjunto de filas relacionadas con la fila actual (su *ventana*), pero, a diferencia de `GROUP BY`, **todas las filas permanecen en el resultado**.

Todos los ejemplos usan la base de datos del curso:

```sql
SET search_path TO library;
```

## La cláusula `OVER`

Una función se convierte en función de ventana cuando le agregas `OVER (...)`. Compara:

```sql
-- GROUP BY: una fila por sucursal
SELECT checkout_branch_id, count(*) AS loans
FROM loans
GROUP BY checkout_branch_id;
```

```sql
-- Ventana: todas las filas de préstamos se conservan, y cada una también muestra el total de su sucursal
SELECT loan_id,
       checkout_branch_id,
       count(*) OVER (PARTITION BY checkout_branch_id) AS branch_total
FROM loans
LIMIT 5;
```

Dentro de `OVER (...)` hay tres partes opcionales:

| Parte | Qué hace | Es como... |
|---|---|---|
| `PARTITION BY` | Divide las filas en grupos; la función vuelve a empezar en cada grupo | `GROUP BY`, pero sin colapsar |
| `ORDER BY` | Ordena las filas dentro de cada partición | `ORDER BY`, pero solo para el cálculo |
| Marco (`ROWS BETWEEN ...`) | Qué filas cercanas incluir, p. ej. "las 2 filas anteriores y esta" | Una ventana deslizante |

`OVER ()` sin nada adentro significa "todo el resultado es una sola ventana".

## Porcentaje del total

Un uso clásico: la proporción de cada sucursal en el total de préstamos. El `count(*)` interno es el conteo normal de `GROUP BY`; `sum(count(*)) OVER ()` suma esos conteos de todas las sucursales.

```sql
SELECT b.name,
       count(*) AS loans,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct_of_all_loans
FROM loans AS l
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
GROUP BY b.name
ORDER BY loans DESC;
```

| name | loans | pct_of_all_loans |
|---|---:|---:|
| Southside Branch | 15188 | 23.7 |
| Northfield Branch | 14049 | 22.0 |
| Central Library | 9324 | 14.6 |
| ... | | |

```{tip}
Porcentajes como este son exactamente lo que necesita un informe técnico. "Southside atendió 15,188 préstamos" significa poco por sí solo; "Southside atendió casi la cuarta parte de todos los préstamos del sistema" le dice algo a quien lee. (Fíjate en el `100.0`: con `100`, PostgreSQL haría división entera y redondearía todo hacia abajo).
```

## Clasificación: los N primeros de cada grupo

"Los 3 primeros de cada sucursal" no se puede hacer con `LIMIT`, que limita todo el resultado, no cada grupo. En su lugar, clasifica dentro de cada partición y después filtra:

```sql
SELECT branch, title, loans, rnk
FROM (
    SELECT b.name  AS branch,
           t.title,
           count(*) AS loans,
           rank() OVER (PARTITION BY b.branch_id ORDER BY count(*) DESC) AS rnk
    FROM loans    AS l
    JOIN items    AS i ON i.item_id   = l.item_id
    JOIN titles   AS t ON t.title_id  = i.title_id
    JOIN branches AS b ON b.branch_id = l.checkout_branch_id
    GROUP BY b.branch_id, b.name, t.title_id, t.title
) AS ranked
WHERE rnk <= 3
ORDER BY branch, rnk;
```

¿Por qué la subconsulta? Las funciones de ventana se calculan *después* del `WHERE`, así que no puedes escribir `WHERE rank() ... <= 3` directamente. Calcula la clasificación en una consulta interna y filtra en la externa. (Una CTE, `WITH ranked AS (...)`, funciona igual de bien y a menudo es más fácil de leer).

Hay tres funciones de clasificación, que solo se distinguen en cómo manejan los empates:

| Valores | `row_number()` | `rank()` | `dense_rank()` |
|---|---|---|---|
| 50 | 1 | 1 | 1 |
| 40 | 2 | 2 | 2 |
| 40 | 3 | 2 | 2 |
| 30 | 4 | 4 | 3 |

Usa `row_number()` cuando necesites exactamente N filas, `rank()` para una clasificación tipo competencia (los empates comparten lugar y el siguiente lugar se salta) y `dense_rank()` cuando no quieras huecos.

`ntile(n)` divide las filas en `n` grupos de tamaño parecido, lo que es útil para los cuartiles:

```sql
-- Poner a los usuarios en cuatro grupos según cuánto toman en préstamo
SELECT patron_id,
       loans,
       ntile(4) OVER (ORDER BY loans) AS borrowing_quartile
FROM (SELECT patron_id, count(*) AS loans FROM loans GROUP BY patron_id) AS per_patron;
```

## Totales acumulados, cambios y promedios móviles

Agrega `ORDER BY` dentro de `OVER` y las funciones de agregación se vuelven *acumulativas*. `lag()` mira la fila anterior; `lead()` mira la siguiente.

```sql
SELECT month,
       loans,
       sum(loans) OVER (ORDER BY month)              AS running_total,
       loans - lag(loans) OVER (ORDER BY month)      AS change_from_last_month,
       round(avg(loans) OVER (ORDER BY month
                              ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS moving_avg_3
FROM (
    SELECT date_trunc('month', checked_out_at)::date AS month,
           count(*) AS loans
    FROM loans
    GROUP BY 1
) AS monthly
ORDER BY month;
```

| month | loans | running_total | change_from_last_month | moving_avg_3 |
|---|---:|---:|---:|---:|
| 2024-01-01 | 1198 | 1198 | | 1198 |
| 2024-02-01 | 1234 | 2432 | 36 | 1216 |
| 2024-03-01 | 1291 | 3723 | 57 | 1241 |
| ... | | | | |

El `change` del primer mes es `NULL` porque no hay una fila anterior que `lag()` pueda leer.

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` es un **marco** (*frame*): promedia este mes y los dos anteriores. Los promedios móviles suavizan los datos con mucho ruido para que las tendencias se vean mejor.

## Comparar cada fila con la anterior, por persona

`lag()` con `PARTITION BY` compara cada fila con la fila anterior *del mismo usuario*. La cláusula `WINDOW` te permite nombrar una ventana una vez y reutilizarla:

```sql
SELECT patron_id,
       checked_out_at::date                                     AS checkout_date,
       row_number() OVER w                                      AS nth_loan,
       checked_out_at::date - lag(checked_out_at::date) OVER w  AS days_since_previous
FROM loans
WHERE patron_id = 42
WINDOW w AS (PARTITION BY patron_id ORDER BY checked_out_at);
```

## Dónde van las funciones de ventana

Las funciones de ventana solo pueden aparecer en la lista del `SELECT` y en el `ORDER BY`. El orden en que SQL procesa realmente una consulta explica por qué:

1. `FROM` / `JOIN`
2. `WHERE`
3. `GROUP BY` y agregados
4. `HAVING`
5. **Funciones de ventana**
6. Salida de la lista del `SELECT`, `DISTINCT`
7. `ORDER BY`, `LIMIT`

Por eso puedes poner una función de ventana *alrededor* de un agregado (`sum(count(*)) OVER ()`), y por eso filtrar por el resultado de una función de ventana requiere una subconsulta o una CTE.

## Práctica

1. Para cada sucursal, muestra las sesiones de computadora de cada mes y el total acumulado de la sucursal en el año. (Pista: `PARTITION BY` sucursal, `ORDER BY` mes).
2. Enumera los 5 títulos más prestados de cada `audience` (adult, teen, juvenile). Usa `dense_rank()`.
3. Para cada categoría de programa, muestra la asistencia de cada programa y la asistencia promedio de la categoría en la misma fila. ¿Qué programas superan el promedio de su categoría?
4. Encuentra a los usuarios que en algún momento pasaron más de un año entre dos préstamos consecutivos. ¿Qué podría explicar esos huecos?

```{admonition} Datos y sociedad
:class: seealso
Las clasificaciones y los porcentajes aplanan el contexto. Southside atiende casi la cuarta parte de todos los préstamos con la colección más pequeña del sistema. Una gráfica de "sucursales con más circulación" mostraría a Southside como un caso de éxito; una gráfica de los tiempos de espera de las reservas por sucursal (pruébalo con `avg()` y `rank()` sobre la tabla `holds`) muestra a la misma sucursal bajo presión. Con qué número abre un informe es una decisión.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe clasificaciones y porcentajes para informes, a veces con división entera que redondea todo hacia abajo sin avisar.

**Lo que necesitas saber para revisarlas.** Cómo funciona `OVER`, y por qué `100.0` y `100` dan respuestas distintas.

**Pruébalo.** Pídele a una IA el porcentaje de todos los préstamos que corresponde a cada sucursal. Revisa si multiplica por `100` o por `100.0`, y si los porcentajes suman 100. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Tutorial: Window Functions](https://www.postgresql.org/docs/current/tutorial-window.html) (en inglés)
- Documentación de PostgreSQL: [Window Function Calls](https://www.postgresql.org/docs/current/sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS) y [la lista de funciones de ventana](https://www.postgresql.org/docs/current/functions-window.html)
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), sección 5.5, "Advanced Aggregation Features"
