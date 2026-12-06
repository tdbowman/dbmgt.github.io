# Subqueries and CTEs

## What is a subquery?

A **subquery** is a query inside another query. It lets you use the answer to one question as part of another:

> "Which items cost more than **the average item**?"

```sql
SET search_path TO library;

SELECT barcode, cost
FROM items
WHERE cost > (SELECT avg(cost) FROM items);   -- the subquery runs first and returns one number
```

A subquery always goes in parentheses.

## Three shapes of subquery

What a subquery returns decides where you can use it.

### 1. Scalar: one value

```sql
-- The most recent checkout date
SELECT max(checked_out_at) FROM loans;
```

Use it anywhere a single value fits, such as a comparison or a `SELECT` column.

### 2. Column: a list of values

```sql
-- Branch ids in neighborhoods with median income under $60,000
SELECT b.branch_id
FROM branches AS b
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
WHERE n.median_household_income < 60000;
```

Use it with `IN`, `ANY`, or `ALL`.

### 3. Table: rows and columns

Use it in `FROM`, as if it were a table. It needs an alias.

## Where subqueries go

### In `WHERE`

```sql
-- Patrons whose home branch is in a lower-income neighborhood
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

### In `SELECT`

```sql
-- Each branch with its share of all items
SELECT b.name,
       (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id) AS items,
       round(100.0 * (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id)
                    / (SELECT count(*) FROM items), 1)                    AS pct_of_collection
FROM branches AS b
ORDER BY items DESC;
```

### In `FROM` (a derived table)

```sql
-- Average number of loans per patron, by card status
SELECT p.card_status, round(avg(per_patron.loans), 1) AS avg_loans
FROM (SELECT patron_id, count(*) AS loans FROM loans GROUP BY patron_id) AS per_patron
JOIN patrons AS p ON p.patron_id = per_patron.patron_id
GROUP BY p.card_status;
```

### In `HAVING`

```sql
-- Branches that ran more programs than the average branch
SELECT branch_id, count(*) AS programs
FROM programs
GROUP BY branch_id
HAVING count(*) > (SELECT count(*)::numeric / count(DISTINCT branch_id) FROM programs);
```

## Subquery operators

### `IN` and `NOT IN`

```sql
-- Titles that have at least one Spanish-language subject heading attached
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
**`NOT IN` and `NULL` don't mix.** If the subquery's list contains even one `NULL`, `x NOT IN (list)` is never true, and the query returns **no rows**, with no error. `computer_sessions.patron_id` is `NULL` for guest passes, so this returns nothing:

`SELECT count(*) FROM patrons WHERE patron_id NOT IN (SELECT patron_id FROM computer_sessions);`

Use `NOT EXISTS` instead (below), or filter out the `NULL`s inside the subquery.
```

### `EXISTS` and `NOT EXISTS`

`EXISTS` asks "is there at least one matching row?" It doesn't care what the row contains, so people write `SELECT 1`.

```sql
-- Patrons who have used a public computer
SELECT count(*)
FROM patrons AS p
WHERE EXISTS (SELECT 1 FROM computer_sessions AS s WHERE s.patron_id = p.patron_id);

-- Patrons who have never used one (NULL-safe, unlike NOT IN)
SELECT count(*)
FROM patrons AS p
WHERE NOT EXISTS (SELECT 1 FROM computer_sessions AS s WHERE s.patron_id = p.patron_id);
```

### `ANY` and `ALL`

```sql
-- Items that cost more than ANY item at Southside (more than the cheapest one there)
SELECT count(*) FROM items
WHERE cost > ANY (SELECT cost FROM items WHERE branch_id = 6);

-- Items that cost more than ALL items at Southside (more than the most expensive one)
SELECT count(*) FROM items
WHERE cost > ALL (SELECT cost FROM items WHERE branch_id = 6);
```

`> ANY` means the same as `> min(...)`, and `> ALL` means the same as `> max(...)`. Many people find `min` and `max` clearer.

## Correlated subqueries

The subqueries so far run once. A **correlated** subquery refers to the outer query, so it runs once *for each outer row*:

```sql
-- Each patron's most recent loan date
SELECT p.display_name,
       (SELECT max(l.checked_out_at)
        FROM loans AS l
        WHERE l.patron_id = p.patron_id) AS last_loan     -- p comes from the outer query
FROM patrons AS p
LIMIT 10;
```

Correlated subqueries are easy to write and read, but on large tables they can be very slow: in [Performance Tuning](../module08/performance-tuning.md), rewriting one as a join made a query about 180 times faster. If a query with a correlated subquery is slow, try a `JOIN` with `GROUP BY`, or a window function.

## Common table expressions (`WITH`)

Nesting subqueries inside subqueries quickly gets hard to read. A **common table expression** (CTE) names a subquery up front, so you can build a query in readable steps:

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

Read it top to bottom like a recipe: first count loans per patron, then keep the heavy borrowers, then count them by branch. Each step can be tested on its own. CTEs are used throughout the rest of this book; Module 12 also shows **recursive** CTEs, which can follow chains of relationships.

## Subquery or JOIN?

Many questions can be answered either way:

```sql
-- Subquery
SELECT display_name FROM patrons
WHERE home_branch_id IN (SELECT branch_id FROM branches WHERE public_computers > 20);

-- Join
SELECT p.display_name
FROM patrons AS p
JOIN branches AS b ON b.branch_id = p.home_branch_id
WHERE b.public_computers > 20;
```

| Use a subquery or CTE when... | Use a join when... |
|---|---|
| You're filtering by a list or checking existence (`IN`, `EXISTS`) | You need columns from both tables in the output |
| You need an aggregate first, then a comparison | Performance matters on large tables and the subquery is correlated |
| Step-by-step logic is easier to read | The relationship is a simple foreign key |

PostgreSQL's planner often turns `IN` and `EXISTS` subqueries into joins internally, so for those, choose whichever reads more clearly.

## Common patterns

### The row with the maximum value

```sql
-- The single most expensive item
SELECT barcode, cost FROM items
WHERE cost = (SELECT max(cost) FROM items);
```

### Top N per group

```sql
-- The most recent program at each branch (PostgreSQL's DISTINCT ON)
SELECT DISTINCT ON (branch_id) branch_id, title, starts_at
FROM programs
ORDER BY branch_id, starts_at DESC;
```

For top *N* per group (not just top 1), use `rank()` in a window function; see [Window Functions](window-functions.md).

## Practice

1. Find patrons who have placed a hold but never borrowed anything. Write it once with `NOT EXISTS` and once with `LEFT JOIN ... IS NULL`.
2. Which titles have more copies than the average title?
3. Using a CTE, find each branch's busiest month for computer sessions.
4. Show the `NOT IN` trap: count patrons `NOT IN` the patron ids from `computer_sessions`. Then fix it two different ways.

```{admonition} Data & Society
:class: seealso
The `NOT IN` trap is a small example of a big pattern: **`NULL`s represent people too.** The `NULL` patron ids in `computer_sessions` are guest-pass users: often people without a library card, and often the people the library most wants to reach. A query that mishandles `NULL` doesn't just return a wrong number; it erases them from the analysis.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes nested subqueries and CTEs that look correct and sometimes return nothing at all.

**What you need to know to check them.** How `NOT IN` behaves when the list contains a `NULL`, and why `NOT EXISTS` is safer.

**Try it.** Ask an AI for "patrons who never used a library computer." If it uses `NOT IN` on `computer_sessions.patron_id`, run it. How many rows come back? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Subquery Expressions](https://www.postgresql.org/docs/current/functions-subquery.html), [WITH Queries (Common Table Expressions)](https://www.postgresql.org/docs/current/queries-with.html)
- Rob & Coronel, *Database Systems*, Chapter 8, sections on subqueries (on Canvas)

---

**Next:** [Aggregation](aggregation.md)
