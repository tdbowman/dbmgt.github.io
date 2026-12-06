# Views, Materialized Views, and Indexes

This chapter covers three tools that change how you *use* your tables without changing what's stored in them:

- A **view** saves a query under a name, so you can use it like a table.
- A **materialized view** saves a query's *results*, so reading them is fast.
- An **index** is a lookup structure that helps PostgreSQL find rows without reading the whole table.

```sql
SET search_path TO library;
```

```{note}
**About "today."** The PLPL data ends on **November 30, 2026**. When a query needs today's date (to find overdue items, say), this book uses `DATE '2026-11-30'` instead of `CURRENT_DATE`, so your results match the book whenever you run them. In a live system you would use `CURRENT_DATE`.
```

## Views

A **view** is a named, stored `SELECT`. It holds no data of its own: every time you query the view, PostgreSQL runs the underlying query.

Library staff constantly need to see what's checked out right now. That takes a four-table join, which nobody wants to retype:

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

Now the view works like a table:

```sql
-- Overdue items by branch
SELECT branch, count(*) AS overdue
FROM current_loans
WHERE days_overdue > 0
GROUP BY branch
ORDER BY overdue DESC;
```

### Why use views?

| Purpose | Example |
|---|---|
| **Simplify** | Hide a complicated join behind one name, like `current_loans` |
| **Consistency** | Everyone uses the same definition of "overdue" or "active patron" |
| **Security** | Give some users access to a view that leaves out sensitive columns |
| **Stability** | Change the underlying tables while keeping the view's columns the same, so reports don't break |

The security use matters a great deal in a library. A volunteer scheduling programs needs to know who a patron is, but not their phone number, email, or birth year:

```sql
CREATE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id, card_status
FROM patrons;

-- In Module 14 you'll learn to grant access to the view but not the table:
-- GRANT SELECT ON patron_directory TO volunteer_role;
```

### Changing and dropping views

```sql
-- Change the definition (you can add columns at the end, but not remove or rename them)
CREATE OR REPLACE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id, card_status, registered_on
FROM patrons;

DROP VIEW IF EXISTS patron_directory;
```

### Updatable views and `WITH CHECK OPTION`

A simple view (one table, no `GROUP BY`, `DISTINCT`, aggregates, or set operations) is automatically **updatable**: an `UPDATE` on the view changes the underlying table. Add `WITH CHECK OPTION` and PostgreSQL refuses any change that would make the row fall outside the view:

```sql
CREATE VIEW blocked_patrons AS
SELECT patron_id, display_name, card_status
FROM patrons
WHERE card_status = 'blocked'
WITH CHECK OPTION;

-- This fails: the row would no longer be 'blocked', so it would vanish from the view
UPDATE blocked_patrons
SET card_status = 'active'
WHERE patron_id = (SELECT min(patron_id) FROM blocked_patrons);
-- ERROR:  new row violates check option for view "blocked_patrons"
```

## Materialized views

A regular view re-runs its query every time. If that query scans 64,000 loans and the report is opened a hundred times a day, the work gets repeated a hundred times. A **materialized view** runs the query once and **stores the results** like a table.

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

The 64,000 loans are summarized into a couple of hundred rows. Dashboards and reports read the summary instead:

```sql
SELECT branch, sum(loans) AS loans_2026
FROM branch_monthly_stats
WHERE month >= DATE '2026-01-01'
GROUP BY branch
ORDER BY loans_2026 DESC;
```

On our test machine, `EXPLAIN ANALYZE` (next chapter) showed this query taking **0.08 ms** against the materialized view and **10.2 ms** against the `loans` table: over 100 times faster. On a real library system with millions of loans, the difference is between a report that loads instantly and one that times out.

### The catch: refreshing

A materialized view is a snapshot. New loans don't appear until you **refresh** it:

```sql
REFRESH MATERIALIZED VIEW branch_monthly_stats;
```

A plain refresh locks the view, so nobody can read it until the refresh finishes. If the view has a **unique index**, you can refresh it without blocking readers:

```sql
CREATE UNIQUE INDEX ON branch_monthly_stats (branch_id, month);

REFRESH MATERIALIZED VIEW CONCURRENTLY branch_monthly_stats;
```

Libraries typically refresh summary views overnight, or with a scheduled job every hour.

### View or materialized view?

| | View | Materialized view |
|---|---|---|
| Stores data? | No, just the query | Yes, the results |
| Always current? | Yes | Only as of the last refresh |
| Speed | Same as running the query | Fast, like reading a small table |
| Can be indexed? | No | Yes |
| Best for | Simplifying, security, consistency | Expensive summaries that are read often and can be a little out of date |

```{admonition} Data & Society
:class: seealso
A materialized view is a decision about **when** the truth gets updated. If a patron pays a fine at 10 a.m. but the "blocked cards" summary refreshes at midnight, a staff member reading the summary at noon will still see the patron as blocked. Whenever you cache data, ask who is affected by the delay.
```

## Indexes

Without an index, finding all loans for patron 42 means reading every one of the 64,000 rows (a **sequential scan**). An **index** works like the index at the back of a book: a sorted list of values with pointers to where each row lives, so PostgreSQL can jump straight to the matching rows.

```sql
-- Single column
CREATE INDEX idx_loans_checked_out_at ON loans (checked_out_at);

-- Multiple columns: helps queries that filter on patron_id, or on patron_id AND checked_out_at
CREATE INDEX idx_loans_patron_date ON loans (patron_id, checked_out_at);

-- Unique index: also enforces that no two rows share the value
CREATE UNIQUE INDEX idx_items_barcode ON items (barcode);
```

### What PostgreSQL indexes for you, and what it doesn't

- **Primary keys and `UNIQUE` constraints**: indexed automatically.
- **Foreign keys: NOT indexed automatically.** This surprises many people. If you join or filter on a foreign key column (and you almost always do), create the index yourself. Look at the end of [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql): that's what those `CREATE INDEX` lines are for.

### When to index

**Good candidates:** foreign key columns; columns you filter on in `WHERE`; columns you join on; columns you sort by, especially with `LIMIT`.

**Poor candidates:** very small tables (reading them is already fast); columns with only a few distinct values, like `card_status`, unless you're looking for a rare one; columns you write to constantly but rarely search.

### Every index has a cost

| Benefit | Cost |
|---|---|
| Faster `SELECT`, `WHERE`, `JOIN`, `ORDER BY` | Slower `INSERT`, `UPDATE`, `DELETE` (every index must be updated too) |
| Can enforce uniqueness | Takes disk space |

So don't index everything. Index what your queries need, then **measure**. The next chapter, [Performance Tuning](performance-tuning.md), shows you how to prove an index helped with `EXPLAIN ANALYZE`, which is exactly the evidence Assignments 1 and 3 ask for.

### Index types

| Type | Use for |
|---|---|
| **B-tree** (default) | Equality and ranges: `=`, `<`, `>`, `BETWEEN`, `ORDER BY` |
| **Hash** | Equality only |
| **GIN** | Values that contain many parts: arrays, `JSONB`, full-text search (Module 12) |
| **GiST** | Geometric and spatial data, ranges |
| **BRIN** | Very large tables whose rows are stored in roughly sorted order, like a log by date |

### Seeing and removing indexes

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE schemaname = 'library' AND tablename = 'loans';

DROP INDEX IF EXISTS idx_loans_checked_out_at;
```

## Practice

1. Create a view `overdue_by_patron` showing each patron with at least one overdue item, how many items, and the oldest due date.
2. Create a materialized view of computer sessions per branch per month (total sessions and total minutes), give it a unique index, and refresh it concurrently.
3. Which of these would you index, and why? `patrons.email`, `patrons.card_status`, `holds.patron_id`, `programs.category`.

```{admonition} AI check
:class: tip
**What AI tools do here.** AI recommends indexes freely, sometimes one for every column.

**What you need to know to check them.** What an index costs (slower writes, more storage) and when a view or materialized view is the better tool.

**Try it.** Ask an AI to index the `loans` table. For each index, name the query it would speed up. Which would you keep? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html), [Materialized Views](https://www.postgresql.org/docs/current/rules-materializedviews.html), [Indexes](https://www.postgresql.org/docs/current/indexes.html)
- Prakash, J. (2023). Indexing in Postgres: What is indexing? *Geek Culture* (Medium). (On Canvas.)
- Rob & Coronel, *Database Systems*, Chapter 8 (Advanced SQL), sections on views (on Canvas)
