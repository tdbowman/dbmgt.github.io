# SELECT Statements

`SELECT` retrieves data from one or more tables. It's the SQL command you'll write most often, and the one this chapter covers in depth. All examples use the PLPL library database:

```sql
SET search_path TO library;
```

## Basic syntax

```sql
SELECT columns
FROM table
WHERE conditions
ORDER BY columns
LIMIT number;
```

Only `SELECT` and `FROM` are required. The clauses must appear in this order.

## Choosing columns

```sql
-- Every column (handy for exploring; avoid it in finished queries)
SELECT * FROM titles;

-- Specific columns
SELECT title, publication_year FROM titles;
```

### Calculations and aliases

You can calculate new values, and name them with `AS`:

```sql
SELECT title,
       publication_year,
       2026 - publication_year AS age_in_years
FROM titles;

SELECT barcode   AS "Item barcode",       -- double quotes allow spaces and capitals
       cost,
       cost * 1.1 AS replacement_estimate
FROM items;
```

## Filtering with `WHERE`

### Comparison operators

| Operator | Meaning |
|----------|---------|
| `=` | Equal to |
| `<>` or `!=` | Not equal to |
| `<`, `>` | Less than, greater than |
| `<=`, `>=` | Less than or equal, greater than or equal |

```sql
SELECT title, publication_year FROM titles WHERE publication_year >= 2020;
SELECT title FROM titles WHERE format = 'dvd';
SELECT name FROM branches WHERE public_computers <> 16;
```

### `AND`, `OR`, `NOT`

```sql
-- Both conditions: Spanish-language books
SELECT title FROM titles
WHERE language_code = 'spa' AND format = 'book';

-- Either condition: audiobooks or ebooks
SELECT title, format FROM titles
WHERE format = 'audiobook' OR format = 'ebook';

-- Negation
SELECT title, audience FROM titles
WHERE NOT audience = 'adult';
```

`AND` is evaluated before `OR`, so **use parentheses** whenever you mix them:

```sql
-- Teen or juvenile titles that are ALSO in Spanish
SELECT title, audience FROM titles
WHERE (audience = 'teen' OR audience = 'juvenile')
  AND language_code = 'spa';
```

Without the parentheses, that query would return every teen title in any language, plus Spanish juvenile titles.

## Special operators

### `BETWEEN`

```sql
-- Published 2000 through 2009 (BETWEEN includes both ends)
SELECT title, publication_year FROM titles
WHERE publication_year BETWEEN 2000 AND 2009;
```

```{warning}
With timestamps, `BETWEEN '2026-03-01' AND '2026-03-31'` *misses* almost all of March 31, because `'2026-03-31'` means midnight at the start of that day. For dates and times, use `>= start AND < day_after_end`:
`WHERE checked_out_at >= '2026-03-01' AND checked_out_at < '2026-04-01'`
```

### `IN`

```sql
SELECT title, format FROM titles
WHERE format IN ('dvd', 'audiobook', 'hotspot');
```

### `LIKE` and `ILIKE` (pattern matching)

| Pattern | Matches |
|---------|---------|
| `%` | Any sequence of characters, including none |
| `_` | Exactly one character |

```sql
SELECT title FROM titles WHERE title LIKE 'The %';         -- starts with "The "
SELECT title FROM titles WHERE title LIKE '%: A Novel';    -- ends with ": A Novel"
SELECT title FROM titles WHERE title LIKE '%River%';       -- contains "River"
SELECT title FROM titles WHERE title ILIKE '%river%';      -- ILIKE ignores case (PostgreSQL)
```

`LIKE` matches characters, not meaning: `'%garden%'` finds "Gardening" but `'%gardens%'` doesn't. Module 12 shows full-text search, which does better.

### `IS NULL` and `IS NOT NULL`

`NULL` means **unknown or missing**, not zero and not an empty string. You can't test it with `=`:

```sql
-- Wrong: returns nothing, because NULL = NULL is not true (it's unknown)
SELECT * FROM loans WHERE returned_at = NULL;

-- Right: items still checked out
SELECT loan_id, item_id, due_on FROM loans
WHERE returned_at IS NULL;

-- Patrons who gave an email address
SELECT display_name, email FROM patrons
WHERE email IS NOT NULL;
```

## Sorting with `ORDER BY`

```sql
SELECT name, public_computers FROM branches
ORDER BY public_computers DESC;            -- DESC = largest first; ASC (the default) = smallest first

-- Sort by several columns: newest first, then alphabetically within each year
SELECT title, publication_year FROM titles
ORDER BY publication_year DESC, title;

-- You can sort by an alias
SELECT title, 2026 - publication_year AS age
FROM titles
ORDER BY age;
```

Without `ORDER BY`, **the order of rows is not guaranteed**, even if it looks consistent. If order matters, say so.

`NULL`s sort *last* in ascending order and *first* in descending order. You can override that with `NULLS FIRST` or `NULLS LAST`:

```sql
SELECT title, publication_year FROM titles
ORDER BY publication_year DESC NULLS LAST;
```

## Limiting results

```sql
-- The 10 most expensive items
SELECT barcode, cost FROM items
ORDER BY cost DESC
LIMIT 10;

-- The next 10 (rows 11–20), the way a web page shows "page 2"
SELECT barcode, cost FROM items
ORDER BY cost DESC
LIMIT 10 OFFSET 10;
```

`LIMIT` without `ORDER BY` gives you *some* 10 rows, not the "top" 10.

## Removing duplicates with `DISTINCT`

```sql
-- Which formats exist?
SELECT DISTINCT format FROM titles ORDER BY format;

-- Which format/audience combinations exist?
SELECT DISTINCT format, audience FROM titles ORDER BY format, audience;
```

## Putting it all together

```sql
-- The 15 newest adult books in Spanish or Polish
SELECT title,
       language_code,
       publication_year
FROM titles
WHERE format = 'book'
  AND audience = 'adult'
  AND language_code IN ('spa', 'pol')
  AND publication_year IS NOT NULL
ORDER BY publication_year DESC, title
LIMIT 15;
```

## The order SQL runs a query

You *write* `SELECT` first, but PostgreSQL *processes* the clauses in a different order:

| Step | Clause | What happens |
|---:|---|---|
| 1 | `FROM` (and `JOIN`) | Pick the table(s) |
| 2 | `WHERE` | Keep only matching rows |
| 3 | `GROUP BY` | Form groups (Module 7) |
| 4 | `HAVING` | Keep only matching groups |
| 5 | `SELECT` | Compute the output columns and aliases |
| 6 | `DISTINCT` | Remove duplicates |
| 7 | `ORDER BY` | Sort |
| 8 | `LIMIT` / `OFFSET` | Cut down the result |

This explains a common error: you **can't** use a `SELECT` alias in `WHERE` (step 2 happens before the alias exists in step 5), but you **can** use it in `ORDER BY` (step 7).

```sql
-- Error: column "age" does not exist
SELECT title, 2026 - publication_year AS age FROM titles WHERE age < 5;

-- Works: repeat the expression
SELECT title, 2026 - publication_year AS age FROM titles WHERE 2026 - publication_year < 5;
```

## Practice

Write a query for each. Try them before checking the [interactive notebook](sql-practice.ipynb).

1. All branches, alphabetically, with their opening dates.
2. Patrons whose `card_status` is `'expired'`, showing display name and registration date.
3. Titles with "Map" anywhere in the title, ignoring case.
4. The 5 oldest items still in the collection (`status` not `'withdrawn'`), by `acquired_on`.
5. Programs in the `'esl'` category with attendance over 20, newest first.
6. Every distinct `language_code` in `titles`.

```{admonition} Data & Society
:class: seealso
`WHERE email IS NOT NULL` looks like a harmless filter. But if a library sends its survey only to patrons with an email address, it silently leaves out the 16% of PLPL patrons without one, who are likely to be the patrons with the least internet access. Every `WHERE` clause decides who is in your results. Ask who it leaves out.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** Text-to-SQL tools turn plain-English questions into queries. The SQL usually runs; the risk is that it answers a slightly different question.

**What you need to know to check them.** `SELECT`, `WHERE`, `NULL`, and the logical order of a query.

**Try it.** Give an AI the `patrons` table definition and ask for "patrons without an email address." Does it use `IS NULL`? Does its count match yours? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Querying a Table](https://www.postgresql.org/docs/current/tutorial-select.html), [SELECT](https://www.postgresql.org/docs/current/sql-select.html), [Pattern Matching](https://www.postgresql.org/docs/current/functions-matching.html)
- Rob & Coronel, *Database Systems*, Chapter 7, sections on `SELECT` (on Canvas)

---

**Next:** [SQL Practice - Jupyter Notebook](sql-practice.ipynb)
