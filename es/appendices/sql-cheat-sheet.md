# SQL Cheat Sheet

A quick reference to common SQL in PostgreSQL. Generic templates use names like `table_name`; worked examples use the PLPL `library` schema (`SET search_path TO library;`).

## Data Definition Language (DDL)

### CREATE TABLE

```sql
CREATE TABLE table_name (
    column1 datatype constraints,
    column2 datatype constraints,
    ...
    PRIMARY KEY (column1),
    FOREIGN KEY (column2) REFERENCES other_table(column)
);
```

### Common Data Types

| Type | Description | Example |
|------|-------------|---------|
| `INTEGER` / `INT` | Whole numbers | `42` |
| `INTEGER GENERATED ALWAYS AS IDENTITY` | Auto-numbered id (use instead of the older `SERIAL`) | `1, 2, 3...` |
| `NUMERIC(p,s)` / `DECIMAL(p,s)` | Exact numeric, for money | `19.99` |
| `VARCHAR(n)` | Variable-length string | `'Hello'` |
| `TEXT` | Unlimited string | Long text |
| `DATE` | Date only | `'2024-01-15'` |
| `TIME` | Time only | `'14:30:00'` |
| `TIMESTAMPTZ` | A moment in time (preferred over `TIMESTAMP`) | `'2026-11-30 14:30:00-06'` |
| `BOOLEAN` | True/False | `TRUE`, `FALSE` |

### Common Constraints

| Constraint | Description |
|------------|-------------|
| `PRIMARY KEY` | Unique identifier for the row |
| `FOREIGN KEY` | References another table |
| `NOT NULL` | Cannot be empty |
| `UNIQUE` | Must be unique across all rows |
| `CHECK` | Must satisfy a condition |
| `DEFAULT` | Default value if none provided |

### ALTER TABLE

```sql
-- Add column
ALTER TABLE table_name ADD column_name datatype;

-- Drop column
ALTER TABLE table_name DROP COLUMN column_name;

-- Rename column
ALTER TABLE table_name RENAME COLUMN old_name TO new_name;

-- Add constraint
ALTER TABLE table_name ADD CONSTRAINT constraint_name CHECK (condition);
```

### DROP TABLE

```sql
DROP TABLE table_name;
DROP TABLE IF EXISTS table_name;
```

---

## Data Manipulation Language (DML)

### SELECT

```sql
SELECT [DISTINCT] column1, column2, ...
FROM table_name
[WHERE condition]
[GROUP BY column]
[HAVING condition]
[ORDER BY column [ASC|DESC]]
[LIMIT n [OFFSET m]];
```

### INSERT

```sql
-- Single row
INSERT INTO table_name (column1, column2)
VALUES (value1, value2);

-- Multiple rows
INSERT INTO table_name (column1, column2)
VALUES 
    (value1a, value2a),
    (value1b, value2b);
```

### UPDATE

```sql
UPDATE table_name
SET column1 = value1, column2 = value2
WHERE condition;
```

### DELETE

```sql
DELETE FROM table_name
WHERE condition;
```

---

## WHERE Clause Operators

### Comparison Operators

| Operator | Meaning |
|----------|---------|
| `=` | Equal |
| `<>` or `!=` | Not equal |
| `<` | Less than |
| `>` | Greater than |
| `<=` | Less than or equal |
| `>=` | Greater than or equal |

### Logical Operators

```sql
WHERE condition1 AND condition2
WHERE condition1 OR condition2
WHERE NOT condition
```

### Special Operators

```sql
-- Range (inclusive)
WHERE column BETWEEN value1 AND value2

-- List membership
WHERE column IN (value1, value2, value3)

-- Pattern matching (% = any chars, _ = single char)
WHERE column LIKE 'pattern%'
WHERE column ILIKE 'pattern%'  -- case-insensitive

-- Null check
WHERE column IS NULL
WHERE column IS NOT NULL
```

---

## JOIN Operations

```sql
-- Inner Join (matching rows only)
SELECT * FROM table1
INNER JOIN table2 ON table1.col = table2.col;

-- Left Join (all from left, matching from right)
SELECT * FROM table1
LEFT JOIN table2 ON table1.col = table2.col;

-- Right Join (all from right, matching from left)
SELECT * FROM table1
RIGHT JOIN table2 ON table1.col = table2.col;

-- Full Outer Join (all from both)
SELECT * FROM table1
FULL OUTER JOIN table2 ON table1.col = table2.col;
```

---

## Aggregate Functions

| Function | Description |
|----------|-------------|
| `COUNT(*)` | Number of rows |
| `COUNT(column)` | Number of non-null values |
| `SUM(column)` | Sum of values |
| `AVG(column)` | Average of values |
| `MIN(column)` | Minimum value |
| `MAX(column)` | Maximum value |

```sql
SELECT format,
       count(*)                                  AS titles,
       count(*) FILTER (WHERE audience = 'teen') AS teen_titles,
       min(publication_year)                     AS oldest
FROM titles
GROUP BY format
HAVING count(*) > 50
ORDER BY titles DESC;
```

---

## Subqueries

```sql
-- In WHERE
SELECT barcode, cost FROM items
WHERE cost > (SELECT avg(cost) FROM items);

-- In FROM (needs an alias)
SELECT avg(n) FROM (SELECT patron_id, count(*) AS n FROM loans GROUP BY patron_id) AS per_patron;

-- EXISTS / NOT EXISTS (NULL-safe, unlike NOT IN)
SELECT count(*) FROM patrons AS p
WHERE NOT EXISTS (SELECT 1 FROM loans AS l WHERE l.patron_id = p.patron_id);
```

---

## Window Functions

```sql
SELECT checkout_branch_id,
       count(*)                                                   AS loans,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1)         AS pct_of_total,
       rank() OVER (ORDER BY count(*) DESC)                       AS rnk
FROM loans
GROUP BY checkout_branch_id;

-- Running total and change from the previous row
-- sum(x) OVER (ORDER BY month)      x - lag(x) OVER (ORDER BY month)
-- Top N per group: rank() OVER (PARTITION BY group ORDER BY measure DESC), then filter in an outer query
```

---

## Useful Modern Extras

```sql
-- See what you inserted (or updated, or deleted)
-- INSERT INTO t (...) VALUES (...) RETURNING id;

-- Skip rows that would violate a UNIQUE/PK constraint (idempotent loads)
-- INSERT INTO t (...) SELECT ... ON CONFLICT DO NOTHING;

-- Divide safely: NULLIF turns a 0 divisor into NULL instead of an error
SELECT 100.0 * 5 / NULLIF(0, 0) AS safe_ratio;

-- First non-NULL value
SELECT COALESCE(NULL, 'fallback') AS value;

-- Measure a query
EXPLAIN ANALYZE SELECT * FROM loans WHERE patron_id = 42;
```

---

## Common Table Expressions (CTEs)

```sql
WITH cte_name AS (
    SELECT column1, column2
    FROM table_name
    WHERE condition
)
SELECT * FROM cte_name;
```

---

## Transaction Control

```sql
BEGIN;  -- Start transaction
-- SQL statements here
COMMIT;  -- Save changes

-- Or
ROLLBACK;  -- Undo changes
```

---

## Useful PostgreSQL Commands

```sql
-- List all tables
\dt

-- Describe table structure
\d table_name

-- List databases
\l

-- Connect to database
\c database_name

-- (Lines starting with \ are psql commands; they don't work in DBeaver.)

-- Show current user
SELECT current_user;

-- Show current database
SELECT current_database();
```
