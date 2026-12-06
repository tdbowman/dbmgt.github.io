# Window Functions

`GROUP BY` answers questions like "how many loans did each branch have?" by collapsing many rows into one row per group. But some questions need the detail *and* the summary at the same time:

- What were the **top 3** titles at each branch?
- What is each branch's **share** of all loans?
- What's the **running total** of loans month by month, and how much did each month **change** from the last?
- How many days passed between a patron's loan and their **previous** one?

**Window functions** answer these. A window function calculates across a set of rows related to the current row (its *window*), but unlike `GROUP BY`, **every row stays in the result**.

All examples use the course database:

```sql
SET search_path TO library;
```

## The `OVER` clause

A function becomes a window function when you add `OVER (...)`. Compare:

```sql
-- GROUP BY: one row per branch
SELECT checkout_branch_id, count(*) AS loans
FROM loans
GROUP BY checkout_branch_id;
```

```sql
-- Window: every loan row stays, and each one also shows its branch's total
SELECT loan_id,
       checkout_branch_id,
       count(*) OVER (PARTITION BY checkout_branch_id) AS branch_total
FROM loans
LIMIT 5;
```

Inside `OVER (...)` there are three optional parts:

| Part | What it does | Like... |
|---|---|---|
| `PARTITION BY` | Splits rows into groups; the function restarts in each group | `GROUP BY`, but without collapsing |
| `ORDER BY` | Puts rows in order within each partition | `ORDER BY`, but only for the calculation |
| Frame (`ROWS BETWEEN ...`) | Which nearby rows to include, e.g. "the previous 2 rows and this one" | A sliding window |

`OVER ()` with nothing inside means "the whole result is one window."

## Percent of total

A classic use: each branch's share of all loans. The inner `count(*)` is the ordinary `GROUP BY` count; `sum(count(*)) OVER ()` adds up those counts across all branches.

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
Percentages like this are exactly what a technical report needs. "Southside handled 15,188 loans" means little on its own; "Southside handled nearly a quarter of all loans in the system" tells the reader something. (Notice the `100.0`: with `100`, PostgreSQL would do integer division and round everything down.)
```

## Ranking: top N per group

"Top 3 per branch" can't be done with `LIMIT`, which limits the whole result, not each group. Rank inside each partition instead, then filter:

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

Why the subquery? Window functions are calculated *after* `WHERE`, so you can't write `WHERE rank() ... <= 3` directly. Calculate the rank in an inner query, then filter in the outer one. (A CTE, `WITH ranked AS (...)`, works just as well and is often easier to read.)

There are three ranking functions, which differ only in how they handle ties:

| Values | `row_number()` | `rank()` | `dense_rank()` |
|---|---|---|---|
| 50 | 1 | 1 | 1 |
| 40 | 2 | 2 | 2 |
| 40 | 3 | 2 | 2 |
| 30 | 4 | 4 | 3 |

Use `row_number()` when you need exactly N rows, `rank()` for competition-style ranking (ties share a place and the next place is skipped), and `dense_rank()` when you don't want gaps.

`ntile(n)` splits rows into `n` roughly equal buckets, which is handy for quartiles:

```sql
-- Put patrons into four groups by how much they borrow
SELECT patron_id,
       loans,
       ntile(4) OVER (ORDER BY loans) AS borrowing_quartile
FROM (SELECT patron_id, count(*) AS loans FROM loans GROUP BY patron_id) AS per_patron;
```

## Running totals, change, and moving averages

Add `ORDER BY` inside `OVER` and aggregate functions become *cumulative*. `lag()` looks back at the previous row; `lead()` looks ahead.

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

The first month's `change` is `NULL` because there's no previous row for `lag()` to read.

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` is a **frame**: average this month and the two before it. Moving averages smooth out noisy data so trends are easier to see.

## Comparing each row to the one before it, per person

`lag()` with `PARTITION BY` compares each row to the previous row *for the same patron*. The `WINDOW` clause lets you name a window once and reuse it:

```sql
SELECT patron_id,
       checked_out_at::date                                     AS checkout_date,
       row_number() OVER w                                      AS nth_loan,
       checked_out_at::date - lag(checked_out_at::date) OVER w  AS days_since_previous
FROM loans
WHERE patron_id = 42
WINDOW w AS (PARTITION BY patron_id ORDER BY checked_out_at);
```

## Where window functions go

Window functions can appear only in the `SELECT` list and `ORDER BY`. The order SQL actually processes a query explains why:

1. `FROM` / `JOIN`
2. `WHERE`
3. `GROUP BY` and aggregates
4. `HAVING`
5. **Window functions**
6. `SELECT` list output, `DISTINCT`
7. `ORDER BY`, `LIMIT`

That's why you can put a window function *around* an aggregate (`sum(count(*)) OVER ()`), and why filtering on a window function's result needs a subquery or CTE.

## Practice

1. For each branch, show each month's computer sessions and the branch's running total for the year. (Hint: `PARTITION BY` branch, `ORDER BY` month.)
2. List the 5 most-borrowed titles in each `audience` (adult, teen, juvenile). Use `dense_rank()`.
3. For each program category, show each program's attendance and the category's average attendance on the same row. Which programs beat their category average?
4. Find patrons whose gap between consecutive loans was ever more than a year. What might explain these gaps?

```{admonition} Data & Society
:class: seealso
Rankings and percentages flatten context. Southside handles nearly a quarter of all loans with the smallest collection in the system. A "top branches by circulation" chart would show Southside as a success story; a chart of hold wait times by branch (try it with `avg()` and `rank()` on the `holds` table) shows the same branch under strain. Which number a report leads with is a choice.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes rankings and percentages for reports, sometimes with integer division that quietly rounds everything down.

**What you need to know to check them.** How `OVER` works, and why `100.0` and `100` give different answers.

**Try it.** Ask an AI for each branch's share of all loans. Check whether it multiplies by `100` or `100.0`, and whether the shares add up to 100. (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Tutorial: Window Functions](https://www.postgresql.org/docs/current/tutorial-window.html)
- PostgreSQL Documentation: [Window Function Calls](https://www.postgresql.org/docs/current/sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS) and [list of window functions](https://www.postgresql.org/docs/current/functions-window.html)
- Silberschatz, Korth, & Sudarshan, *Database System Concepts* (7th ed.), Section 5.5, "Advanced Aggregation Features"
