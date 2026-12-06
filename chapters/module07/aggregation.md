# Aggregation

## What is aggregation?

**Aggregation** summarizes many rows into one value: how many loans, the average fine, the earliest checkout. Combined with `GROUP BY`, it produces one summary row per group: loans *per branch*, sessions *per month*. Nearly every question a library board asks is an aggregation question.

```sql
SET search_path TO library;
```

## Aggregate functions

| Function | Returns |
|---|---|
| `count(*)` | Number of rows |
| `count(column)` | Number of non-`NULL` values in the column |
| `count(DISTINCT column)` | Number of different non-`NULL` values |
| `sum(column)` | Total |
| `avg(column)` | Mean |
| `min(column)`, `max(column)` | Smallest, largest (works for numbers, dates, and text) |
| `string_agg(column, ', ')` | Values joined into one string |

```sql
SELECT count(*)                         AS total_loans,
       count(returned_at)               AS returned,          -- NULLs (still out) aren't counted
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

`GROUP BY` splits rows into groups and calculates the aggregates **for each group**:

```sql
-- Items per branch
SELECT branch_id, count(*) AS items
FROM items
GROUP BY branch_id
ORDER BY items DESC;
```

**The rule:** every column in `SELECT` must either be inside an aggregate function or be listed in `GROUP BY`. Otherwise PostgreSQL can't know which of the group's many values to show:

```sql
-- Error: column "items.barcode" must appear in the GROUP BY clause or be used in an aggregate function
SELECT branch_id, barcode, count(*) FROM items GROUP BY branch_id;
```

### Grouping by several columns

```sql
-- Titles by format and audience
SELECT format, audience, count(*) AS titles
FROM titles
GROUP BY format, audience
ORDER BY format, audience;
```

### Grouping by a calculated value

```sql
-- Loans per month
SELECT date_trunc('month', checked_out_at)::date AS month,
       count(*) AS loans
FROM loans
GROUP BY month
ORDER BY month;
```

`date_trunc('month', ...)` rounds a timestamp down to the first of its month. It's the standard way to group by month, week (`'week'`), year (`'year'`), and so on.

### Grouping with a join

To show names rather than ids, join first, then group:

```sql
SELECT b.name AS branch, count(*) AS loans
FROM loans AS l
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
GROUP BY b.name
ORDER BY loans DESC;
```

## Filtering groups with `HAVING`

`WHERE` filters **rows** before grouping. `HAVING` filters **groups** after aggregating:

```sql
-- Patrons with 50 or more loans
SELECT patron_id, count(*) AS loans
FROM loans
GROUP BY patron_id
HAVING count(*) >= 50
ORDER BY loans DESC;
```

```sql
-- Using both: among 2026 loans only (WHERE), branches with over 6,000 (HAVING)
SELECT checkout_branch_id, count(*) AS loans_2026
FROM loans
WHERE checked_out_at >= '2026-01-01'
GROUP BY checkout_branch_id
HAVING count(*) > 6000;
```

| | `WHERE` | `HAVING` |
|---|---|---|
| Filters | Rows | Groups |
| Runs | Before `GROUP BY` | After `GROUP BY` |
| Can use aggregates? | No | Yes |

If a condition doesn't involve an aggregate, put it in `WHERE`: it's clearer, and fewer rows get grouped.

## Conditional counts with `FILTER`

Often you want several counts side by side, each with its own condition. `FILTER (WHERE ...)` applies a condition to one aggregate:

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

Older SQL writes the same thing as `sum(CASE WHEN ... THEN 1 ELSE 0 END)`. You'll see that in other books and databases. `FILTER` is clearer and is part of the SQL standard.

## Percentages and averages: making numbers meaningful

A raw count rarely tells a reader much. Compare it to something:

```sql
-- Each format's share of all titles
SELECT format,
       count(*) AS titles,
       round(100.0 * count(*) / (SELECT count(*) FROM titles), 1) AS pct
FROM titles
GROUP BY format
ORDER BY titles DESC;
```

Remember the `100.0`. `100 * count(*) / total` is integer division in PostgreSQL, so 2/3 becomes 0. Window functions offer another way to compute shares; see [Window Functions](window-functions.md).

## Subtotals with `ROLLUP`

`GROUP BY ROLLUP (...)` adds subtotal and grand-total rows:

```sql
SELECT format, audience, count(*) AS titles
FROM titles
GROUP BY ROLLUP (format, audience)
ORDER BY format, audience;
```

Rows where `audience` is `NULL` are the subtotal for that format; the row where both are `NULL` is the grand total.

## Lists with `string_agg`

```sql
-- Each title with all its subjects on one line
SELECT t.title,
       string_agg(s.heading, '; ' ORDER BY s.heading) AS subjects
FROM titles AS t
JOIN title_subjects AS ts ON ts.title_id  = t.title_id
JOIN subjects       AS s  ON s.subject_id = ts.subject_id
GROUP BY t.title_id, t.title
LIMIT 10;
```

## Aggregates and `NULL`

- `count(*)` counts rows; `count(column)` skips `NULL`s.
- `sum`, `avg`, `min`, and `max` ignore `NULL`s.
- If **every** value is `NULL` (or there are no rows), `sum` returns `NULL`, not 0. Use `COALESCE(sum(x), 0)` when you need a 0.

```sql
-- avg() ignores NULL attendance (programs that haven't happened yet)
SELECT category,
       count(*)                 AS programs,
       count(attendance)        AS with_attendance,
       round(avg(attendance))   AS avg_attendance
FROM programs
GROUP BY category
ORDER BY avg_attendance DESC;
```

Ignoring `NULL`s is usually right, but think about it: if missing values aren't random (for example, small programs where nobody recorded attendance), the average will be biased.

## The order clauses run

| Step | Clause |
|---:|---|
| 1 | `FROM`, `JOIN` |
| 2 | `WHERE` |
| 3 | `GROUP BY` |
| 4 | `HAVING` |
| 5 | `SELECT` (aggregates and aliases computed) |
| 6 | `ORDER BY` |
| 7 | `LIMIT` |

That's why `HAVING count(*) > 50` works but `HAVING loans > 50` (using the alias) doesn't in standard SQL, while `ORDER BY loans` does.

## Practice

1. How many patrons are in each `card_status`? What percentage is each?
2. Total and average fine amount per year (`date_trunc('year', assessed_on)`).
3. For each branch, the number of computer sessions and total hours of use (`sum(minutes) / 60.0`).
4. Subjects attached to more than 100 titles.
5. For each neighborhood, the share of patrons with no email address on file.

```{admonition} Data & Society
:class: seealso
An average describes everyone and no one. PLPL's system-wide average hold wait is about 18 days, which doesn't sound alarming, but `GROUP BY pickup_branch_id` shows patrons at Eastgate and Southside waiting more than three weeks while Central Library patrons wait nine days. **Disaggregating** (breaking a number down by group) is how inequities become visible. Whenever you report an overall figure, ask what it looks like group by group.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI summarizes data with one overall number: a total, an average, a rate.

**What you need to know to check them.** `GROUP BY`, `HAVING`, `FILTER`, and the habit of breaking a summary down by the groups you serve.

**Try it.** Ask an AI for the average number of days a hold takes to fill. Then group it by pickup branch. What did the single number hide? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Aggregate Functions (tutorial)](https://www.postgresql.org/docs/current/tutorial-agg.html), [Aggregate Functions (reference)](https://www.postgresql.org/docs/current/functions-aggregate.html), [GROUPING SETS, CUBE, and ROLLUP](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUPING-SETS)
- Rob & Coronel, *Database Systems*, Chapter 7, sections on aggregate functions and grouping (on Canvas)

---

**Next:** [Window Functions](window-functions.md)
