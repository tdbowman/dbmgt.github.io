# Introduction to SQL

## What is SQL?

**SQL (Structured Query Language)** is the standard language for working with relational databases. People pronounce it "sequel" or "S-Q-L"; both are fine.

With SQL, you can:

- **Retrieve** data (queries)
- **Insert, update, and delete** data
- **Create and change** database structures
- **Control** who can see and change what

## A brief history

| Year | Milestone |
|------|-----------|
| 1970 | E. F. Codd proposes the relational model at IBM |
| 1974 | IBM researchers develop SEQUEL, which becomes SQL |
| 1979 | Oracle releases the first commercial SQL database |
| 1986 | SQL becomes an ANSI standard (ISO follows in 1987) |
| 1996 | PostgreSQL gets its name; it descends from Berkeley's POSTGRES project (1986) |
| Today | SQL is still the most widely used data language, more than 50 years on |

## Categories of SQL commands

| Category | Purpose | Commands |
|---|---|---|
| **DDL**: Data Definition Language | Define structure | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| **DML**: Data Manipulation Language | Work with data | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| **DCL**: Data Control Language | Control access | `GRANT`, `REVOKE` |
| **TCL**: Transaction Control Language | Group changes together | `BEGIN`, `COMMIT`, `ROLLBACK` |

The four DML commands are often called **CRUD**: **C**reate (`INSERT`), **R**ead (`SELECT`), **U**pdate (`UPDATE`), **D**elete (`DELETE`). Almost every application, from a library catalog to Canvas, is CRUD underneath.

## SQL is declarative

SQL is **declarative**: you describe *what* you want, not *how* to get it.

**Imperative (Python):** you write the loop.

```python
results = []
for loan in loans:
    if loan.returned_at is None:
        results.append(loan)
```

**Declarative (SQL):** you describe the result.

```sql
SELECT * FROM loans WHERE returned_at IS NULL;
```

PostgreSQL's **query planner** decides how to find those rows: whether to read the whole table, use an index, and so on. (You'll learn to see its decisions in Module 8.)

## Syntax basics

All examples use the course database (see [The Course Database](../module01/course-database.md)):

```sql
SET search_path TO library;
```

**Keywords aren't case-sensitive.** These are identical:

```sql
SELECT * FROM branches;
select * from branches;
```

The usual convention, used in this book, is UPPERCASE for keywords and lowercase_with_underscores for table and column names.

**Statements end with a semicolon.** In DBeaver, Ctrl+Enter runs the statement under your cursor; Alt+X runs the whole script.

**Comments** explain your intent to the next reader, who is often you, a month later:

```sql
-- A single-line comment

/* A comment
   over several lines */

SELECT name FROM branches;   -- a comment at the end of a line
```

**Whitespace doesn't matter**, so use it to make queries readable:

```sql
SELECT name, public_computers
FROM branches
WHERE public_computers > 20
ORDER BY public_computers DESC;
```

**Text goes in single quotes; names can go in double quotes.** `'Southside Branch'` is a string value. `"Branch Name"` is an identifier (a column or table name), needed only if the name has spaces or capitals. Mixing them up is one of the most common beginner errors.

## CRUD in four statements

The best way to learn these is to try them in a table of your own. Make a practice schema so you don't change the library data:

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;

CREATE TABLE reading_list (
    entry_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    author     VARCHAR(120),
    pages      INTEGER CHECK (pages > 0),
    finished   BOOLEAN NOT NULL DEFAULT false
);
```

`GENERATED ALWAYS AS IDENTITY` tells PostgreSQL to number the rows for you: 1, 2, 3, and so on. You'll learn more in [DDL Basics](../module06/ddl-basics.md).

### Create: `INSERT`

```sql
-- One row; list the columns you're providing
INSERT INTO reading_list (title, author, pages)
VALUES ('Parable of the Sower', 'Octavia E. Butler', 345);

-- Several rows in one statement (faster than one at a time)
INSERT INTO reading_list (title, author, pages)
VALUES ('The Name of the Rose', 'Umberto Eco', 536),
       ('Braiding Sweetgrass', 'Robin Wall Kimmerer', 408),
       ('Klara and the Sun', 'Kazuo Ishiguro', 303),
       ('The Library Book', 'Susan Orlean', 336);

-- RETURNING shows you what was just created, including the new id
INSERT INTO reading_list (title, author)
VALUES ('Data Feminism', 'Catherine D''Ignazio and Lauren F. Klein')
RETURNING entry_id, title;
```

Note the two single quotes in `D''Ignazio`: that's how you put an apostrophe inside a text value.

### Read: `SELECT`

```sql
SELECT * FROM reading_list;

SELECT title, pages
FROM reading_list
WHERE pages > 350;
```

The next chapter, [SELECT Statements](select-statements.md), covers `SELECT` in depth.

### Update: `UPDATE`

```sql
-- Change one row: identify it by its primary key
UPDATE reading_list
SET finished = true
WHERE entry_id = 1;

-- Change several rows at once
UPDATE reading_list
SET finished = true
WHERE pages < 340;
```

### Delete: `DELETE`

```sql
-- Delete one row
DELETE FROM reading_list
WHERE entry_id = 6;

-- Delete several rows
DELETE FROM reading_list
WHERE finished = true;
```

```{danger}
**`UPDATE` and `DELETE` without `WHERE` change every row in the table.** `DELETE FROM reading_list;` empties it with no confirmation. Two habits prevent disasters:

1. **Write the `WHERE` first, as a `SELECT`.** Run `SELECT * FROM reading_list WHERE finished = true;`, check that the rows are the ones you mean, then change `SELECT *` to `DELETE`.
2. **Use a transaction** when you're unsure: `BEGIN;`, run the change, check the result, then `COMMIT;` to keep it or `ROLLBACK;` to undo it. (More in [Transactions](../module08/transactions.md).)
```

## Exploring a database

In **psql**:

| Command | Shows |
|---|---|
| `\dn` | Schemas |
| `\dt library.*` | Tables in the `library` schema |
| `\d library.loans` | Columns, types, keys, and indexes of one table |

These are psql commands, not SQL, so they don't work in DBeaver. In DBeaver, expand the Database Navigator, or double-click a table and open its **Properties** and **ER Diagram** tabs. In any tool, this SQL works:

```sql
-- Columns of the loans table
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'library' AND table_name = 'loans'
ORDER BY ordinal_position;
```

## Best practices

1. **Use meaningful names**: `checked_out_at`, not `cdt` or `x1`.
2. **Be consistent**: UPPERCASE keywords, lowercase_with_underscores names.
3. **One clause per line** for anything longer than a line.
4. **Comment the why**, not the what: `-- exclude ebooks, which can't be overdue`.
5. **Use table aliases** when joining: `FROM loans AS l JOIN patrons AS p ON ...`.
6. **Run your whole script top to bottom on a fresh database** before you submit it.

## Common errors

| Error | Usual cause | Fix |
|-------|-------|-----|
| `relation "loans" does not exist` | Misspelled table, or wrong schema | `SET search_path TO library;` or write `library.loans` |
| `column "Southside Branch" does not exist` | Text in double quotes | Use single quotes for values |
| `syntax error at or near ...` | A missing comma or parenthesis just *before* the spot named | Check the line above |
| `null value in column ... violates not-null constraint` | A required column was left out | Provide a value, or check the column's default |
| `duplicate key value violates unique constraint` | A value that must be unique already exists | Check with a `SELECT` first, or use `ON CONFLICT` |
| `permission denied` | Your user can't do that | See Module 14 |

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes `UPDATE` and `DELETE` statements that run immediately and do exactly what they say.

**What you need to know to check them.** Write the `WHERE` as a `SELECT` first, and wrap risky changes in a transaction. An AI-written `DELETE` deserves the same habit as your own.

**Try it.** Ask an AI to "delete expired patrons." Before running it, turn its `WHERE` into a `SELECT`. Then run the `DELETE` inside `BEGIN` ... `ROLLBACK`. (Not for graded work; see the course's AI Use Policy.)
```

## Check your understanding

1. Classify each as DDL, DML, DCL, or TCL: `ALTER TABLE`, `INSERT`, `ROLLBACK`, `GRANT`, `TRUNCATE`.
2. Write an `INSERT` that adds three books to `reading_list` in one statement.
3. Write the `SELECT` you would run before `DELETE FROM reading_list WHERE author IS NULL;`. Why?
4. What does `RETURNING` add, and when would an application need it?

```{admonition} Data & Society
:class: seealso
`DELETE` removes a row from the table, but not necessarily from the world: backups, logs, replicas, and exports may still hold it. When a patron asks a library to delete their record, "we ran a `DELETE`" may not be the whole truth. Module 14 returns to this.
```

## Optional Readings

- PostgreSQL Documentation: [The SQL Language: Getting Started](https://www.postgresql.org/docs/current/tutorial-sql.html) and [Data Manipulation](https://www.postgresql.org/docs/current/dml.html)
- Rob & Coronel, *Database Systems*, Chapter 7, "Introduction to Structured Query Language" (on Canvas)
- Vidhya, Jeyaram, & Ishwarya, *Database Management Systems*, Chapter 4, "SQL Fundamentals" ([ProQuest Ebook Central](https://ebookcentral.proquest.com/lib/dom/detail.action?docID=5248352))
- W3Schools: [PostgreSQL Tutorial](https://www.w3schools.com/postgresql/postgresql_intro.php)

---

**Next:** [SELECT Statements](select-statements.md)
