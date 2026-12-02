# Module 7: Advanced SQL I

## Descripción general

Real questions cross tables and summarize data. This module covers joins, subqueries and common table expressions, aggregation with GROUP BY and FILTER, and window functions for rankings, running totals, and shares of a whole.

## Watch: Who Disappears in a JOIN?

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module07-joins.html
:width: 100%
:label: module07-joins-animation

**Module 7 animation (0:52).** An inner join quietly drops rows with no match; a left join keeps them, and shows who is missing. Pause anytime.
:::

:::{dropdown} Versión en texto de la animación
**Two tables**

- Eight neighborhoods, six branches. Which neighborhood does each branch serve?

**INNER JOIN**

- An INNER JOIN keeps only rows that have a match on both sides. Six rows come back.

**Who's missing?**

- Cedar Park and Harbor Heights have no branch, so they simply vanished. A report built on this query would never mention them.

**LEFT JOIN**

- A LEFT JOIN keeps every row from the left table. Where there's no match, the branch columns come back NULL.

**Find the gaps**

- Add WHERE b.branch_id IS NULL and the query returns exactly the neighborhoods without a library.

**Key idea:** INNER JOIN shows who matched. LEFT JOIN shows who didn't. When the rows with no match are part of the story, use a LEFT JOIN and look closely at the NULLs.
:::

## Watch: GROUP BY Collapses, OVER Keeps

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module07-window-functions.html
:width: 100%
:label: module07-window-functions-animation

**Module 7 animation (0:56).** Window functions add totals, shares, and rankings to every row without collapsing them. Pause anytime.
:::

:::{dropdown} Versión en texto de la animación
**GROUP BY**

- GROUP BY turns 64,000 loans into one row per branch.

**Compared to what?**

- Southside handled 15,188 loans. Is that a lot? A reader can't tell without knowing the total.

**OVER ()**

- A window function calculates across rows without collapsing them. OVER () means the whole result is one window, so every row gets the total.

**Shares**

- Divide by the window total and every branch gets its share: Southside handled 23.7% of all loans, more than any other branch.

**Rankings**

- Put ORDER BY inside OVER to rank rows. Add PARTITION BY to restart the ranking within each group, such as top titles per branch.

**Key idea:** GROUP BY summarizes. Window functions add context to every row. Use OVER () for totals and shares, ORDER BY for rankings and running totals, and PARTITION BY to start over in each group.
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Write INNER, LEFT, FULL, CROSS, and self-joins, and know when each is needed
- Use subqueries and CTEs, and avoid the NOT IN / NULL trap
- Summarize data with aggregates, GROUP BY, HAVING, and FILTER
- Compute rankings, running totals, and percentages with window functions
- Disaggregate results to reveal differences between groups

## Temas

1. Joins
2. Subqueries and CTEs
3. Aggregation
4. Window functions
5. Practice notebook

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [SQL JOINs](joins.md)
- [Subqueries and CTEs](subqueries.md)
- [Aggregation](aggregation.md)
- [Window Functions](window-functions.md)
- [Hands-On: JOINs, Subqueries, and Aggregation (notebook)](../../notebooks/07-joins-subqueries.ipynb)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- **Exercise 4** due
- Continue **Assignment 1**
- Begin **Exercise 5**: Advanced Table Operations in PostgreSQL
- **Weekly Discussion**

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- Rob & Coronel, Chapter 8, "Advanced SQL." (On Canvas.)
- Silberschatz et al., Chapter 5, "Advanced SQL." (On Canvas.)
- [PostgreSQL Tutorial](https://www.postgresqltutorial.com/)
- [PostgreSQL: Window Functions tutorial](https://www.postgresql.org/docs/current/tutorial-window.html)

---

Begin with [SQL JOINs](joins.md).
