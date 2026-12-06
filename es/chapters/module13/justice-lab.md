# Laboratorio de justicia: auditar la Biblioteca Pública Prairie Lakes

En este laboratorio trabajas como analista para el Consejo de Administración (*Board of Trustees*) de la PLPL. Una consejera hizo una pregunta sencilla: **"¿Nuestra biblioteca atiende igual de bien a todos los barrios?"**. La responderás con SQL, usando todo lo que has aprendido, desde las combinaciones y los agregados (módulo 7) hasta las funciones de ventana, `FILTER` y las CTE.

Hay seis investigaciones. Cada una te da una consulta inicial, el resultado que produce y preguntas para reflexionar. Las preguntas importan más que las consultas: los datos pueden mostrar un patrón, pero decidir qué significa, y qué hacer al respecto, requiere criterio.

```sql
SET search_path TO library;
```

```{important}
**Una nota sobre lo que estos datos pueden y no pueden decirte.** Los datos de la PLPL son sintéticos, pero se construyeron para comportarse como datos reales de bibliotecas, y los sistemas de bibliotecas reales han encontrado patrones como estos. Aun así, cada resultado de abajo muestra un **patrón**, no una **causa**. Los barrios difieren en muchas cosas a la vez: ingreso, acceso a internet, distancia a una sucursal, edad, idioma, horarios de trabajo. Parte de tu trabajo es decir qué más podría explicar lo que ves.
```

## Investigación 1: ¿La colección se reparte de manera justa?

La colección de una biblioteca es su recurso central. ¿Dónde está?

```sql
SELECT n.name                    AS neighborhood,
       n.median_household_income AS median_income,
       (SELECT count(*) FROM patrons AS p WHERE p.neighborhood_id = n.neighborhood_id) AS patrons,
       count(i.item_id)          AS local_items,
       round(count(i.item_id)::numeric
             / (SELECT count(*) FROM patrons AS p WHERE p.neighborhood_id = n.neighborhood_id), 2)
                                 AS items_per_patron
FROM neighborhoods AS n
LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id
LEFT JOIN items    AS i ON i.branch_id = b.branch_id
GROUP BY n.neighborhood_id
ORDER BY n.median_household_income DESC;
```

| neighborhood | median_income | patrons | local_items | items_per_patron |
|---|---:|---:|---:|---:|
| Northfield | 138,500 | 509 | 448 | 0.88 |
| Old Town | 112,000 | 321 | 934 | 2.91 |
| Harbor Heights | 96,100 | 327 | 0 | 0.00 |
| Westlake | 83,600 | 476 | 275 | 0.58 |
| Riverbend | 71,200 | 582 | 259 | 0.45 |
| Cedar Park | 52,300 | 471 | 0 | 0.00 |
| Eastgate | 41,900 | 669 | 153 | 0.23 |
| Southside | 38,700 | 645 | 151 | 0.23 |

**Piénsalo**

1. ¿Por qué esta consulta usa `LEFT JOIN`? ¿Qué les pasaría a Harbor Heights y Cedar Park con una combinación interna, y por qué eso sería peligroso en un informe?
2. Old Town tiene la Central Library, que atiende a toda la ciudad. ¿Es justo contar sus ejemplares como de Old Town? ¿Cómo cambiarías la consulta para dejar fuera a Central?
3. Dos barrios **no tienen sucursal**. ¿Cuál es más preocupante y por qué? (Mira el ingreso *y* las siguientes investigaciones).
4. Dividimos entre *usuarios*, no entre *residentes*. ¿Por qué eso podría hacer que los barrios de menores ingresos parezcan mejor atendidos de lo que están? (Pista: ¿quién no saca una tarjeta de la biblioteca en primer lugar?)

## Investigación 2: ¿Quién espera más?

Una colección pequeña implica esperas más largas por los títulos populares. Midamos los tiempos de espera de las reservas según la sucursal donde los usuarios las recogen.

```sql
SELECT b.name                    AS branch,
       n.median_household_income AS median_income,
       round(avg(EXTRACT(epoch FROM h.filled_at - h.placed_at) / 86400)::numeric, 1) AS avg_wait_days
FROM holds AS h
JOIN branches      AS b ON b.branch_id = h.pickup_branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
WHERE h.filled_at IS NOT NULL
GROUP BY b.name, n.median_household_income
ORDER BY avg_wait_days DESC;
```

| branch | median_income | avg_wait_days |
|---|---:|---:|
| Eastgate Branch | 41,900 | 23.6 |
| Southside Branch | 38,700 | 23.3 |
| Riverbend Branch | 71,200 | 16.1 |
| Westlake Branch | 83,600 | 15.4 |
| Northfield Branch | 138,500 | 11.7 |
| Central Library | 112,000 | 9.4 |

PostgreSQL puede medir qué tanto se mueven juntas dos columnas con `corr()`, el coeficiente de correlación (de −1 a 1):

```sql
SELECT round(corr(avg_wait, income)::numeric, 2) AS r
FROM (
    SELECT avg(EXTRACT(epoch FROM h.filled_at - h.placed_at) / 86400) AS avg_wait,
           n.median_household_income::float                         AS income
    FROM holds AS h
    JOIN branches      AS b ON b.branch_id = h.pickup_branch_id
    JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
    WHERE h.filled_at IS NOT NULL
    GROUP BY b.branch_id, n.median_household_income
) AS per_branch;
-- r = -0.92: cuanto menor el ingreso, más larga la espera
```

**Piénsalo**

5. Los usuarios de Eastgate y Southside esperan unas dos veces y media lo que esperan los usuarios de Central Library. En términos prácticos, ¿qué significa una espera de tres semanas para un estudiante que necesita un libro para una tarea que entrega en dos semanas?
6. Una correlación de −0.92 entre solo **seis** sucursales suena fuerte. ¿Por qué deberías tomarla con cautela?
7. `holds` también tiene `cancelled_at`. ¿Los usuarios de algunas sucursales se cansan de esperar con más frecuencia? Escribe la consulta.

## Investigación 3: ¿A quién dejaron fuera las multas?

Antes del 1 de julio de 2025, la PLPL bloqueaba cualquier tarjeta con $10 o más en multas sin pagar. Ese día se perdonaron todas las multas sin pagar, así que los datos de hoy no muestran a nadie bloqueado. Para ver quién *estaba* bloqueado, reconstruye lo que debía cada usuario el **30 de junio de 2025**: las multas impuestas hasta esa fecha y que todavía no se habían pagado para entonces.

```sql
WITH owed AS (
    SELECT l.patron_id, sum(f.amount) AS owed
    FROM fines AS f
    JOIN loans AS l ON l.loan_id = f.loan_id
    WHERE f.assessed_on <= DATE '2025-06-30'
      AND (f.paid_on IS NULL OR f.paid_on > DATE '2025-06-30')
    GROUP BY l.patron_id
)
SELECT n.name                    AS neighborhood,
       n.median_household_income AS median_income,
       count(*)                                         AS patrons,
       count(*) FILTER (WHERE o.owed >= 10)             AS blocked,
       round(100.0 * count(*) FILTER (WHERE o.owed >= 10) / count(*), 1) AS pct_blocked
FROM patrons AS p
JOIN neighborhoods AS n ON n.neighborhood_id = p.neighborhood_id
LEFT JOIN owed     AS o ON o.patron_id = p.patron_id
WHERE p.registered_on <= DATE '2025-06-30'
GROUP BY n.name, n.median_household_income
ORDER BY n.median_household_income;
```

| neighborhood | median_income | patrons | blocked | pct_blocked |
|---|---:|---:|---:|---:|
| Southside | 38,700 | 589 | 30 | 5.1 |
| Eastgate | 41,900 | 628 | 45 | 7.2 |
| Cedar Park | 52,300 | 442 | 27 | 6.1 |
| Riverbend | 71,200 | 542 | 9 | 1.7 |
| Westlake | 83,600 | 442 | 3 | 0.7 |
| Harbor Heights | 96,100 | 297 | 4 | 1.3 |
| Old Town | 112,000 | 294 | 4 | 1.4 |
| Northfield | 138,500 | 474 | 9 | 1.9 |

Los usuarios de los tres barrios de menores ingresos tenían aproximadamente **cuatro veces más probabilidades** de estar bloqueados que los usuarios de otros barrios. (En 2019, la Biblioteca Pública de Chicago encontró que cerca del 30% de los residentes del South Side habían llegado a su límite de $10, una versión mucho más marcada del mismo patrón).

¿Eliminar las multas cambió algo? Compara el promedio de préstamos por mes en el año anterior y en el año posterior:

```sql
WITH tagged AS (
    SELECT l.checked_out_at,
           CASE WHEN n.median_household_income < 60000
                THEN 'lower-income' ELSE 'higher-income' END AS income_group
    FROM loans AS l
    JOIN patrons       AS p ON p.patron_id = l.patron_id
    JOIN neighborhoods AS n ON n.neighborhood_id = p.neighborhood_id
)
SELECT income_group,
       round(count(*) FILTER (WHERE checked_out_at >= DATE '2024-07-01'
                                AND checked_out_at <  DATE '2025-07-01') / 12.0) AS per_month_year_before,
       round(count(*) FILTER (WHERE checked_out_at >= DATE '2025-07-01'
                                AND checked_out_at <  DATE '2026-07-01') / 12.0) AS per_month_year_after
FROM tagged
GROUP BY income_group;
```

| income_group | per_month_year_before | per_month_year_after |
|---|---:|---:|
| higher-income | 802 | 1043 |
| lower-income | 590 | 1047 |

**Piénsalo**

8. Los préstamos aumentaron en **ambos** grupos después de julio de 2025: cerca de 30% en los barrios de mayores ingresos y 77% en los de menores ingresos. ¿Por qué no puedes atribuir todo el aumento a la eliminación de las multas? ¿Qué más cambió con el tiempo? (Pista: mira `items.acquired_on` y `patrons.registered_on`).
9. Usando el grupo de mayores ingresos como comparación aproximada, ¿cuál es una estimación más justa del efecto de eliminar las multas? Esta comparación se llama *diferencia en diferencias*.
10. Nuestra consulta de "bloqueados" supone que los usuarios se bloqueaban exactamente en $10. Los sistemas reales a menudo tienen periodos de gracia o excepciones que autoriza el personal. ¿Cómo cambiaría eso tu confianza en los números?

## Investigación 4: La brecha digital en la biblioteca

Donde menos hogares tienen internet, ¿cuánto trabajan las computadoras públicas de la biblioteca?

```sql
SELECT n.name                 AS neighborhood,
       n.pct_no_home_internet,
       b.public_computers,
       count(*)                                         AS sessions,
       round(count(*)::numeric / b.public_computers)    AS sessions_per_computer,
       round(avg(s.minutes))                            AS avg_minutes
FROM computer_sessions AS s
JOIN branches      AS b ON b.branch_id = s.branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
GROUP BY n.name, n.pct_no_home_internet, b.public_computers
ORDER BY n.pct_no_home_internet;
```

| neighborhood | pct_no_home_internet | public_computers | sessions | sessions_per_computer | avg_minutes |
|---|---:|---:|---:|---:|---:|
| Northfield | 3.1 | 16 | 1901 | 119 | 57 |
| Old Town | 4.5 | 60 | 11332 | 189 | 59 |
| Westlake | 8.9 | 14 | 2632 | 188 | 63 |
| Riverbend | 11.8 | 18 | 4983 | 277 | 66 |
| Eastgate | 27.4 | 24 | 10112 | 421 | 82 |
| Southside | 31.2 | 26 | 13531 | 520 | 86 |

Cada computadora de Southside atiende más de **cuatro veces** las sesiones que una de Northfield, y las sesiones duran la mitad más.

Ahora mira lo que ofrece cada sucursal:

```sql
SELECT pr.category,
       round(avg(pr.attendance) FILTER (WHERE n.median_household_income <  60000)) AS lower_income_branches,
       round(avg(pr.attendance) FILTER (WHERE n.median_household_income >= 60000)) AS higher_income_branches
FROM programs AS pr
JOIN branches      AS b ON b.branch_id = pr.branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
GROUP BY pr.category
ORDER BY pr.category;
```

**Piénsalo**

11. Si tuvieras presupuesto para 20 computadoras públicas nuevas, ¿cómo usarías estos números para decidir dónde ponerlas? ¿Qué *más* querrías saber?
12. El 22% de las sesiones son pases de invitado (`patron_id IS NULL`). ¿Quién podría usar un pase de invitado en lugar de una tarjeta de la biblioteca? ¿Qué perdemos al no saber quiénes son, y qué ganan ellos?
13. Los programas de habilidades digitales, de inglés como segundo idioma y de ayuda para buscar empleo solo se ofrecen en las sucursales de menores ingresos, y son los que más gente atraen. ¿Es un problema que las sucursales de *mayores* ingresos no los ofrezcan? ¿Por qué sí o por qué no?

## Investigación 5: ¿Quién encaja en el esquema?

La tabla de usuarios de la PLPL permite nombres de una sola parte y letras con acentos. Muchos sistemas no. ¿A cuántos usuarios de la PLPL habría rechazado una regla "simple" de *dos palabras formadas solo por las letras de la A a la Z*?

```sql
SELECT count(*) AS patrons,
       count(*) FILTER (WHERE given_name IS NULL OR family_name IS NULL)  AS missing_a_name_part,
       count(*) FILTER (WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$')    AS fails_simple_rule,
       round(100.0 * count(*) FILTER (WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$') / count(*), 1)
                                                                          AS pct_fails
FROM patrons;
```

| patrons | missing_a_name_part | fails_simple_rule | pct_fails |
|---:|---:|---:|---:|
| 4000 | 77 | 1649 | 41.2 |

```sql
-- ¿Quiénes son?
SELECT display_name
FROM patrons
WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$'
LIMIT 20;
```

**Piénsalo**

14. Cuatro de cada diez usuarios habrían sido rechazados u obligados a escribir mal su propio nombre. ¿Qué nombres fallan y por qué? (José, Ana Lucía, van der Berg, Hernández López, St. John, O'Brien...)
15. Reescribe la regla para que acepte todos los nombres reales de la tabla. ¿Hay *alguna* regla segura? ¿Qué comprobarías en su lugar?
16. El esquema no tiene columnas `gender` ni `race`. Escribe un argumento breve a favor de una de las dos posturas: ¿debería agregarlas la PLPL?

## Investigación 6: Cambiar una etiqueta dañina

El encabezamiento de materia `Immigration` está asignado a 60 títulos. Supón que un grupo comunitario le pide a la PLPL que reemplace un encabezamiento obsoleto por uno que considera más exacto y respetuoso, como hizo la Biblioteca del Congreso con "Illegal aliens" en 2021. En un diseño normalizado, el cambio es una sola fila:

```sql
BEGIN;

UPDATE subjects
SET heading = 'Immigration and emigration'
WHERE heading = 'Immigration';

-- Todos los títulos vinculados muestran ahora el nuevo encabezamiento
SELECT t.title, s.heading
FROM title_subjects AS ts
JOIN titles   AS t ON t.title_id = ts.title_id
JOIN subjects AS s ON s.subject_id = ts.subject_id
WHERE s.heading = 'Immigration and emigration'
LIMIT 5;

ROLLBACK;   -- deshacerlo, porque esto es solo una demostración
```

**Piénsalo**

17. Imagina un diseño donde el texto del encabezamiento se copiara en una columna de texto `subjects` de cada título. ¿Cuántas filas tendrías que cambiar y qué podría salir mal?
18. ¿Debería conservarse en algún lugar el encabezamiento anterior, para que los usuarios que buscan con el término viejo sigan encontrando los libros? ¿Cómo lo diseñarías? (Pista: las bibliotecas los llaman *referencias de véase*).
19. ¿Quién debería poder decidir lo que dice un encabezamiento de materia?

## Tu entregable

Escribe un **memorando de una página para el Consejo de la PLPL** que responda la pregunta de la consejera: "¿Nuestra biblioteca atiende igual de bien a todos los barrios?".

- Empieza con tu respuesta en dos o tres oraciones.
- Respáldala con **tres hallazgos**, cada uno anclado en un número de tus consultas (porcentajes y razones, no conteos crudos; consulta [Redactar informes técnicos](../../appendices/technical-reports.md)).
- Señala al menos **una limitación** de los datos.
- Haz **dos recomendaciones** y di qué datos debería recoger la PLPL, o dejar de recoger, para dar seguimiento al avance.
- Pon tu SQL en un apéndice.

```{admonition} Datos y sociedad
:class: seealso
Fíjate en lo que hizo posible este laboratorio: la PLPL registra los barrios, conserva el historial de multas y lleva un registro de las sesiones de computadora. Cada una de esas decisiones también tiene costos de privacidad (módulo 14). El análisis de equidad necesita datos; la privacidad nos pide recoger menos. Sostener ambos valores a la vez, y hacer la concesión de manera deliberada, es una parte importante del trabajo responsable con bases de datos.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Una IA podría escribir todas las consultas de este laboratorio.

**Lo que necesitas saber para revisarlas.** Qué comparación es justa, qué limitación declarar y qué muestran y no muestran los números. Ninguna herramienta puede decidir eso por ti.

**Pruébalo.** Después de escribir tu memorando, pídele a una IA que responda la pregunta del miembro de la junta a partir de un solo número resumen. Compara su respuesta con tus hallazgos. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

