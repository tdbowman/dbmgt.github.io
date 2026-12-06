# Performance Tuning: Measure, Change, Measure Again

"I added an index, so the query is faster now" is a claim. "`EXPLAIN ANALYZE` showed the query taking 1.9 ms with a sequential scan, and 0.09 ms with an index scan after I added the index" is **evidence**. Assignments 1 and 3 ask for evidence. This chapter shows you how to produce it.

The method is always the same:

1. **Measure** the query as it is now.
2. **Read the plan** to find out *why* it's slow.
3. **Change one thing**: add an index, rewrite the query, partition the table.
4. **Measure again**, and compare.

```sql
SET search_path TO library;
```

## `EXPLAIN` and `EXPLAIN ANALYZE`

`EXPLAIN` shows the **plan**: the steps PostgreSQL intends to take to run your query. `EXPLAIN ANALYZE` actually **runs** the query and reports what really happened, including the time each step took.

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

How to read it:

| Part | Meaning |
|---|---|
| `Seq Scan on computer_sessions` | The step: read the whole table, row by row |
| `cost=0.00..875.14` | PostgreSQL's *estimate* of the work, in arbitrary units (startup..total). Useful for comparing plans, not as a time |
| `rows=9` (in the `cost` part) | How many rows it *expected* |
| `actual time=0.061..1.811` | Milliseconds to the first row..to the last row |
| `rows=15` (in the `actual` part) | How many rows it *actually* returned |
| `Rows Removed by Filter: 44476` | It read 44,491 rows to keep 15. **This is the red flag.** |
| `Execution Time` | Total time to run the query. This is the number to report |

Plans are trees: indented steps run first and feed their results up to the step above them. Read from the most-indented line outward.

```{warning}
`EXPLAIN ANALYZE` really runs the statement. On an `UPDATE` or `DELETE`, it really changes data. Wrap it in a transaction you roll back:

`BEGIN; EXPLAIN ANALYZE DELETE FROM ...; ROLLBACK;`
```

### Common plan steps

| Step | What it means | Usually... |
|---|---|---|
| **Seq Scan** | Read every row in the table | Fine for small tables or when you need most rows; a problem when you need a few rows from a big table |
| **Index Scan** | Use an index to find rows, then read them from the table | Good when you need a small fraction of rows |
| **Index Only Scan** | Everything needed is in the index; the table isn't touched | Very fast |
| **Bitmap Index / Heap Scan** | Use an index to collect matching locations, then read them in disk order | Good for a medium number of rows |
| **Nested Loop** | For each row on one side, look up matches on the other | Fast when one side is small and the other side is indexed |
| **Hash Join** | Build a hash table from one side, probe it with the other | Good for joining large sets with `=` |
| **Sort**, **HashAggregate** | Sorting for `ORDER BY`; grouping for `GROUP BY` | Watch for sorts that spill to disk on large data |

## Fix 1: Add an index

The plan above reads 44,491 rows to find 15. That's the job of an index:

```sql
CREATE INDEX idx_sessions_patron ON computer_sessions (patron_id);
ANALYZE computer_sessions;   -- refresh the statistics the planner uses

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

**Result:** from 1.88 ms (sequential scan of 44,491 rows) to 0.09 ms (index lookup of 15 rows), about 20 times faster. The estimated cost dropped from 875 to 36. That sentence, with those numbers, is what belongs in your report.

## Fix 2: Write the query so the index can be used

An index on `checked_out_at` stores timestamps in order. Wrapping the column in a function hides it from the index:

```sql
CREATE INDEX idx_loans_checked_out ON loans (checked_out_at);

-- Can't use the index: date() must be calculated for every row first
EXPLAIN ANALYZE
SELECT count(*) FROM loans
WHERE date(checked_out_at) = DATE '2026-03-14';
--  Seq Scan on loans ... Rows Removed by Filter: 63934
--  Execution Time: 5.035 ms

-- Same question, written as a range on the bare column: uses the index
EXPLAIN ANALYZE
SELECT count(*) FROM loans
WHERE checked_out_at >= DATE '2026-03-14'
  AND checked_out_at <  DATE '2026-03-15';
--  Index Only Scan using idx_loans_checked_out on loans ...
--  Execution Time: 0.062 ms
```

The index existed in both cases. Only the second query could use it, and it ran about 80 times faster. Other patterns that hide a column from its index: `lower(email) = ...` (fix: an index on `lower(email)`), `LIKE '%term'` with a leading wildcard, and comparing a column to a value of a different type.

## Fix 3: Rewrite a slow query

Indexes aren't the only tool. This query asks "how many holds does each patron have?" with a **correlated subquery**, one that runs once for every row of the outer query:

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

`loops=4000` is the clue: the entire `holds` table was scanned 4,000 times. Rewritten as one join and one `GROUP BY`, the work is done once:

```sql
EXPLAIN ANALYZE
SELECT p.patron_id, p.display_name, count(h.hold_id) AS holds
FROM patrons AS p
LEFT JOIN holds AS h ON h.patron_id = p.patron_id
GROUP BY p.patron_id;
--  Hash Right Join ...
--  Execution Time: 5.152 ms
```

From 925 ms to 5.2 ms, about 180 times faster, and the results are identical. (An index on `holds.patron_id` would also rescue the first version. Try it, and compare all three timings.)

## Fix 4: Partition a large table

**Partitioning** splits one large table into smaller physical pieces, while queries still see one table. When a query's `WHERE` clause covers only some partitions, PostgreSQL skips the others entirely; this is called **partition pruning**. Partitioning by date is the most common choice, because most questions are about recent data and old data can be archived a whole partition at a time.

```sql
CREATE TABLE sessions_by_year (
    session_id  INTEGER     NOT NULL,
    branch_id   INTEGER     NOT NULL,
    patron_id   INTEGER,
    started_at  TIMESTAMPTZ NOT NULL,
    minutes     SMALLINT    NOT NULL,
    PRIMARY KEY (session_id, started_at)     -- must include the partition key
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

Only `sessions_2026` was read; the 2024 and 2025 partitions were pruned. With 44,000 rows the time saved is tiny. With 44 million rows, partitioning is often what keeps a system usable.

```{note}
Partitioning has costs: the primary key must include the partition column, you must create new partitions before data for them arrives (or add a `DEFAULT` partition), and queries that *don't* filter on the partition key may get slower. Don't partition a table just because you can. Partition when a table is very large and most queries filter on the same column.
```

## Making changes faster too (the "C, U, D" in CRUD)

Assignment 3 asks you to optimize your CRUD queries, not just your `SELECT`s:

- **Batch inserts.** One `INSERT ... VALUES (...), (...), (...)` with 1,000 rows, or `COPY`, is far faster than 1,000 separate `INSERT`s.
- **Wrap many changes in one transaction.** Each `COMMIT` has to wait for the disk; one `COMMIT` for 1,000 changes is much faster than 1,000 commits.
- **Make `UPDATE` and `DELETE` find their rows quickly.** `UPDATE loans SET ... WHERE patron_id = 42` needs an index on `patron_id` just like a `SELECT` does. Check with `BEGIN; EXPLAIN ANALYZE UPDATE ...; ROLLBACK;`.
- **Remember indexes slow writes.** If you added five indexes to speed up reads, measure your inserts before and after too, and report the trade-off.

## Keeping statistics current: `ANALYZE` and `VACUUM`

The planner chooses between plans using **statistics** about your data: row counts, common values, how values are distributed. If you load a lot of data and immediately run queries, those statistics may be stale and the planner may choose badly. Run:

```sql
ANALYZE loans;          -- refresh statistics for one table
ANALYZE;                -- ...or for the whole database
```

When rows are updated or deleted, PostgreSQL keeps the old versions until they're cleaned up. `VACUUM` reclaims that space. The **autovacuum** background process does both jobs automatically, so you rarely need to run them by hand, except right after a big load or a big delete. (`VACUUM FULL` rewrites the whole table and locks it while it works; don't use it casually.)

## Reporting your results

For each optimization, your technical report should include:

1. **The query** (the SQL).
2. **The problem**: the relevant lines of the "before" plan and what they reveal ("sequential scan removed 44,476 rows to return 15").
3. **The change** you made, and why you expected it to help.
4. **The "after" plan** and timing.
5. **The comparison**: before vs. after, as numbers and as a ratio ("1.88 ms to 0.09 ms, about 20× faster").
6. **The trade-off**, if any (slower inserts, more disk space, a summary that can be out of date).

```{tip}
Timings vary from run to run, and the first run is often slower because data isn't in memory yet. Run each query **three times** and report the middle value (the median). Say which version of PostgreSQL and what kind of computer you used.
```

A compact way to present the evidence:

| Query | Change | Before | After | Speed-up |
|---|---|---:|---:|---:|
| Sessions for one patron | Index on `computer_sessions(patron_id)` | 1.88 ms | 0.09 ms | ~20× |
| Loans on one day | Rewrote `date(col) =` as a range | 5.04 ms | 0.06 ms | ~80× |
| Holds per patron | Correlated subquery → `LEFT JOIN` + `GROUP BY` | 924.5 ms | 5.2 ms | ~180× |

See the [Technical Reports](../../appendices/technical-reports.md) appendix for how to write up the rest.

## Practice

1. Run `EXPLAIN ANALYZE` on: all holds placed by patron 100. Add an index on `holds(patron_id)`, `ANALYZE`, and measure again. Report both numbers.
2. Find a query in your Exercise 5 work that filters with a function around a column. Rewrite it so an index can be used, and prove it with `EXPLAIN ANALYZE`.
3. Create a composite index on `loans (patron_id, checked_out_at)`. Show a query that benefits from it, and one that filters only on `checked_out_at` and doesn't.

```{admonition} Data & Society
:class: seealso
Performance is an equity issue too. A catalog search that takes eight seconds on a fast home connection may time out entirely on a library's busiest public computer, or on a phone with a weak signal, and those are often the users with no other option. "Fast enough" depends on who you test with.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI rewrites slow queries and promises they are faster.

**What you need to know to check them.** How to measure: `EXPLAIN ANALYZE` before and after, one change at a time. A claim is not evidence.

**Try it.** Ask an AI to speed up a slow PLPL query. Measure before and after. Was it right, and by how much? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- PostgreSQL Documentation: [Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)
- PostgreSQL Documentation: [Populating a Database](https://www.postgresql.org/docs/current/populate.html) (fast loading)
- Rogov, E. (2023). *PostgreSQL 14 Internals*, Part IV, "Query Execution." Postgres Professional. Free PDF at [postgrespro.com](https://edu.postgrespro.com/postgresql_internals-14_en.pdf)
