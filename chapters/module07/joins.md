# SQL JOINs

## Why JOINs?

A normalized database spreads information across tables so that each fact is stored once. A loan row doesn't contain the patron's name or the book's title. It contains `patron_id` and `item_id`, which point to rows in other tables:

```sql
SET search_path TO library;

SELECT loan_id, item_id, patron_id, checked_out_at
FROM loans
LIMIT 3;
```

To answer "who borrowed what?", you **join** the tables back together, matching each foreign key to the primary key it refers to.

## JOIN types at a glance

| Join | Returns |
|---|---|
| `INNER JOIN` | Only rows with a match in both tables |
| `LEFT JOIN` | Every row from the left table, plus matches from the right (or `NULL`s) |
| `RIGHT JOIN` | Every row from the right table, plus matches from the left |
| `FULL JOIN` | Every row from both, matched where possible |
| `CROSS JOIN` | Every combination of rows |

Picture the left table as one circle and the right as another. `INNER` is the overlap; `LEFT` is the whole left circle; `FULL` is both circles.

## `INNER JOIN`

```sql
-- Each loan with the patron's name
SELECT l.loan_id,
       p.display_name,
       l.checked_out_at::date AS checked_out
FROM loans   AS l
INNER JOIN patrons AS p ON p.patron_id = l.patron_id
LIMIT 10;
```

`INNER` is the default, so `JOIN` alone means `INNER JOIN`. Rows without a match on the other side are dropped.

`AS l` and `AS p` are **table aliases**: short names that keep the query readable and make clear which table each column comes from.

```{important}
**Join on the foreign key, not on two primary keys.** `ON p.patron_id = l.patron_id` matches the loan's *foreign key* to the patron's *primary key*. A common mistake is `ON p.patron_id = l.loan_id`, matching two unrelated primary keys. PostgreSQL runs it without complaint, because both are integers, and returns nonsense: patron 5 "borrowed" loan 5. Check every `ON` clause: one side should be a foreign key that points at the other side's key.
```

### Several conditions

```sql
-- Loans checked out at the patron's own home branch
SELECT p.display_name, l.checkout_branch_id
FROM loans AS l
JOIN patrons AS p
  ON p.patron_id = l.patron_id
 AND p.home_branch_id = l.checkout_branch_id
LIMIT 10;
```

## `LEFT JOIN` (left outer join)

A `LEFT JOIN` keeps **every row from the left table**, even when there's no match. Missing values come back as `NULL`.

```sql
-- Every neighborhood and its branch, including neighborhoods without one
SELECT n.name AS neighborhood,
       b.name AS branch
FROM neighborhoods AS n
LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id
ORDER BY n.name;
```

| neighborhood | branch |
|---|---|
| Cedar Park | *NULL* |
| Eastgate | Eastgate Branch |
| Harbor Heights | *NULL* |
| ... | ... |

With an `INNER JOIN`, Cedar Park and Harbor Heights would simply vanish, and a report built on that query would never mention that two neighborhoods have no library.

### Finding rows with no match

`LEFT JOIN ... WHERE right.key IS NULL` finds rows that have **no** partner. It's one of the most useful patterns in SQL:

```sql
-- Titles that haven't been borrowed at all in 2026
SELECT DISTINCT t.title, t.format
FROM titles AS t
LEFT JOIN items AS i ON i.title_id = t.title_id
LEFT JOIN loans AS l ON l.item_id  = i.item_id
                    AND l.checked_out_at >= '2026-01-01'   -- the date test goes in ON...
WHERE l.loan_id IS NULL;                                   -- ...so unmatched titles survive to here
```

Notice where the date condition goes. In the `ON` clause, it limits *which loans can match*, and titles with no 2026 loans keep a row of `NULL`s. Move it to the `WHERE` clause and it would throw away those `NULL` rows, turning your `LEFT JOIN` back into an inner join, so the query would return nothing.

```sql
-- Patrons who have never borrowed anything
SELECT p.display_name, p.registered_on
FROM patrons AS p
LEFT JOIN loans AS l ON l.patron_id = p.patron_id
WHERE l.loan_id IS NULL;
```

## `RIGHT JOIN`

`RIGHT JOIN` is a `LEFT JOIN` with the tables swapped. These two queries are equivalent:

```sql
SELECT n.name, b.name FROM branches AS b RIGHT JOIN neighborhoods AS n ON b.neighborhood_id = n.neighborhood_id;
SELECT n.name, b.name FROM neighborhoods AS n LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id;
```

Most people write `LEFT JOIN` consistently and put the "keep everything" table first; it's easier to read.

## `FULL JOIN`

`FULL JOIN` keeps unmatched rows from **both** sides. It's handy for comparing two lists:

```sql
-- Compare which branches have public-computer sessions with which host programs
SELECT COALESCE(s.branch_id, pr.branch_id) AS branch_id,
       s.sessions,
       pr.programs
FROM (SELECT branch_id, count(*) AS sessions FROM computer_sessions GROUP BY branch_id) AS s
FULL JOIN (SELECT branch_id, count(*) AS programs FROM programs GROUP BY branch_id) AS pr
       ON pr.branch_id = s.branch_id
ORDER BY branch_id;
```

`COALESCE(a, b)` returns the first value that isn't `NULL`, so the branch id shows up whichever side it came from.

## `CROSS JOIN`

A `CROSS JOIN` pairs **every** row of one table with **every** row of the other. With 6 branches and 5 formats, you get 30 rows. That's useful for building a complete grid, then filling it in:

```sql
-- How many titles in each format does each branch own? Include zeros.
SELECT b.name, f.format, count(i.item_id) AS items
FROM branches AS b
CROSS JOIN (SELECT DISTINCT format FROM titles) AS f
LEFT JOIN titles AS t ON t.format = f.format
LEFT JOIN items  AS i ON i.title_id = t.title_id AND i.branch_id = b.branch_id
GROUP BY b.name, f.format
ORDER BY b.name, f.format;
```

Without the `CROSS JOIN`, branch/format pairs with zero items wouldn't appear at all. Be careful, though: an accidental cross join (a missing `ON` condition) on two large tables can produce billions of rows.

## Self-join

A table can be joined to **itself**, using two different aliases. Which pairs of authors have written a title together?

```sql
SELECT a1.display_name AS author,
       a2.display_name AS coauthor,
       t.title
FROM title_authors AS ta1
JOIN title_authors AS ta2 ON ta2.title_id = ta1.title_id
                         AND ta2.author_id > ta1.author_id      -- each pair once, never with itself
JOIN authors AS a1 ON a1.author_id = ta1.author_id
JOIN authors AS a2 ON a2.author_id = ta2.author_id
JOIN titles  AS t  ON t.title_id   = ta1.title_id
WHERE ta1.role = 'author' AND ta2.role = 'author'
LIMIT 10;
```

## Joining many tables

Real questions often cross four or five tables. Follow the foreign keys one step at a time: loan → item → title, and loan → branch.

```sql
-- The 10 most recent loans: who, what, where
SELECT l.checked_out_at,
       p.display_name,
       t.title,
       b.name AS branch
FROM loans    AS l
JOIN patrons  AS p ON p.patron_id = l.patron_id
JOIN items    AS i ON i.item_id   = l.item_id
JOIN titles   AS t ON t.title_id  = i.title_id
JOIN branches AS b ON b.branch_id = l.checkout_branch_id
ORDER BY l.checked_out_at DESC
LIMIT 10;
```

### Watch for row multiplication

Joining a "one" row to "many" rows repeats the "one" row once per match. That's correct, but it can quietly inflate totals:

```sql
-- WRONG: each item's cost is repeated once per loan, so the "total value" is far too high
SELECT b.name, sum(i.cost) AS collection_value
FROM branches AS b
JOIN items AS i ON i.branch_id = b.branch_id
JOIN loans AS l ON l.item_id   = i.item_id
GROUP BY b.name;

-- RIGHT: don't join tables you don't need
SELECT b.name, sum(i.cost) AS collection_value
FROM branches AS b
JOIN items AS i ON i.branch_id = b.branch_id
GROUP BY b.name;
```

If a number looks too big, check whether a join multiplied your rows.

## Syntax variations

```sql
-- Explicit JOIN ... ON (preferred: the join condition is next to the join)
SELECT p.display_name, b.name
FROM patrons AS p JOIN branches AS b ON b.branch_id = p.home_branch_id
LIMIT 3;

-- USING: shorthand when both columns have the same name
SELECT name, count(*)
FROM items JOIN branches USING (branch_id)
GROUP BY name;

-- Old style: tables listed with commas, condition in WHERE. Works, but forget
-- the WHERE condition and you get a cross join. Avoid it.
SELECT p.display_name, b.name
FROM patrons AS p, branches AS b
WHERE b.branch_id = p.home_branch_id
LIMIT 3;
```

**Avoid `NATURAL JOIN`.** It joins on *every* column with the same name in both tables. `patrons NATURAL JOIN branches` would match on `neighborhood_id` (both tables have it) instead of the home branch, silently giving wrong results, and it breaks if someone later adds a same-named column.

## Best practices

1. Use explicit `JOIN ... ON`.
2. Alias every table, and prefix every column (`p.display_name`, not `display_name`).
3. Check each `ON`: foreign key = the key it references.
4. Use `LEFT JOIN` when missing matches matter, and remember `INNER JOIN` hides them.
5. Index foreign key columns you join on (Module 8).
6. Sanity-check counts after joining.

## Practice

1. List every hold with the patron's display name, the title, and the pickup branch name.
2. Find branches that have hosted no `'author_talk'` programs. (Hint: `LEFT JOIN` with the condition in `ON`.)
3. Which subjects are attached to no titles?
4. For each loan in November 2026, show the title and whether it was checked out at the patron's home branch.

```{admonition} Data & Society
:class: seealso
The choice between `INNER JOIN` and `LEFT JOIN` decides who appears in your results. An inner join from neighborhoods to branches makes the two neighborhoods with no library disappear from the report, and with them the strongest evidence for building one. When the people or places with *no* match are part of the story, use a `LEFT JOIN` and look at the `NULL`s.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI-written reports default to `INNER JOIN`, which silently drops the rows with no match.

**What you need to know to check them.** Join types, and when the unmatched rows are the story.

**Try it.** Ask an AI for "loans per neighborhood." Do neighborhoods with no branch appear? Rewrite the query so they do. (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Joins Between Tables](https://www.postgresql.org/docs/current/tutorial-join.html), [Joined Tables](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-JOIN)
- Rob & Coronel, *Database Systems*, Chapter 8, "Advanced SQL," sections on joins (on Canvas)
- Silberschatz, Korth, & Sudarshan, *Database System Concepts* (7th ed.), Section 4.1, "Join Expressions" (on Canvas)

---

**Next:** [Subqueries](subqueries.md)
