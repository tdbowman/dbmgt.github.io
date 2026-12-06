# Loading, Cleaning, and Exporting Data

Designing a normalized schema is half the job. The other half is getting real data, which is almost always messy, into it without losing or corrupting anything, and then handing your work to someone else. Every exercise and assignment from here on asks you to do this, so this chapter walks through the whole process:

1. **Load** the raw file into a *staging table*, exactly as it is.
2. **Inspect** it with SQL to find the problems.
3. **Clean** it with SQL.
4. **Populate** your normalized tables from the cleaned data.
5. **Export** your schema (without data) to submit.

We'll use a deliberately messy file: [`patron_signups_messy.csv`](https://github.com/tdbowman/dbmgt.github.io/raw/main/data/library/patron_signups_messy.csv), 63 rows of new library-card signups typed in by staff at different branches.

## Step 1: Load into a staging table

A **staging table** is a temporary landing spot whose columns are all `TEXT`. Nothing gets rejected for having the wrong type, so you see the data exactly as it arrived and can clean it with SQL instead of by hand.

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;

CREATE TABLE signups_raw (
    card_number  TEXT,
    full_name    TEXT,
    phone        TEXT,
    zip          TEXT,
    email        TEXT,
    signup_date  TEXT,
    home_branch  TEXT,
    fav_isbn     TEXT
);
```

```{tip}
Notice the `practice` schema. Keep your experiments out of the `library` schema, because reloading `library_db.sql` deletes and rebuilds `library`.
```

Now load the file. There are two ways.

### Option A: DBeaver's import wizard

1. In the Database Navigator, expand `library_db → Schemas → practice → Tables`, right-click `signups_raw`, and choose **Import Data**.
2. Choose **CSV** and select the file.
3. On the **Importer settings** page, check that the delimiter is `,`, the header is **top**, and the quote character is `"`.
4. On the **Tables mapping** page, make sure each CSV column maps to the right table column, with mapping set to **existing**. Because the target columns are all `TEXT`, DBeaver won't try to guess types.
5. Click **Proceed**.

```{warning}
If you let DBeaver create a *new* table during import, it guesses column types from the first rows and may choose `VARCHAR(50)`, `INTEGER`, or `BIGINT`. Then a long value or a stray letter further down the file makes the import fail, or a ZIP code like `02134` silently becomes `2134`. Creating the staging table yourself first, with `TEXT` columns, avoids both problems. (Exercise 4's instructions to "remove the limits on VARCHAR" and "change INT to BIGINT" are fixing exactly this.)
```

### Option B: `\copy` in psql

```text
\copy practice.signups_raw FROM 'patron_signups_messy.csv' WITH (FORMAT csv, HEADER true)
```

`\copy` reads the file from *your* computer. (The similar-looking SQL command `COPY ... FROM` reads from the *server's* disk, which usually isn't what you want.)

Either way, confirm the row count matches the file:

```sql
SELECT count(*) FROM signups_raw;   -- 63
```

## Step 2: Inspect

Before changing anything, ask the data questions. Each of these queries finds a different problem in this file.

```sql
-- How many different ways did staff type the branch name?
SELECT home_branch, count(*)
FROM signups_raw
GROUP BY home_branch
ORDER BY home_branch;
```

You'll see `Eastgate Branch`, `EASTGATE BRANCH`, `Eastgate`, and ` Eastgate Branch` (with a leading space). To a database those are four different values.

```sql
-- Which date formats are in use?
SELECT signup_date FROM signups_raw LIMIT 10;
```

Three formats: `2014-04-25`, `12/03/2013`, and `27-Jun-2014`.

```sql
-- Duplicate card numbers?
SELECT card_number, count(*)
FROM signups_raw
GROUP BY card_number
HAVING count(*) > 1;

-- Rows with no card number at all?
SELECT * FROM signups_raw WHERE card_number IS NULL OR card_number = '';
```

```sql
-- What happened to these ISBNs?
SELECT fav_isbn FROM signups_raw WHERE fav_isbn LIKE '%E+%';
```

Values like `9.780034E+12` are what Excel does to a 13-digit number: it converts it to scientific notation and **throws away the last seven digits**. No SQL can recover them. The only fix is to go back to the original source. This is why identifiers such as ISBNs, phone numbers, and card numbers must be stored as text, and why you should be careful about opening a CSV in Excel and saving it again.

## Step 3: Clean with SQL

Now write one query that fixes everything you found, and save the result as a new table. The raw table stays untouched, so you can always start over.

```sql
CREATE TABLE signups_clean AS
SELECT DISTINCT ON (r.card_number)                       -- keep one row per card
    r.card_number,
    trim(r.full_name)                                       AS full_name,
    NULLIF(regexp_replace(r.phone, '[^0-9]', '', 'g'), '')  AS phone_digits,  -- keep digits only
    left(r.zip, 5)                                          AS zip5,          -- 60629-9257 -> 60629
    NULLIF(lower(trim(r.email)), '')                        AS email,
    CASE
        WHEN r.signup_date ~ '^\d{4}-\d{2}-\d{2}$'         THEN to_date(r.signup_date, 'YYYY-MM-DD')
        WHEN r.signup_date ~ '^\d{2}/\d{2}/\d{4}$'         THEN to_date(r.signup_date, 'MM/DD/YYYY')
        WHEN r.signup_date ~ '^\d{2}-[A-Za-z]{3}-\d{4}$'   THEN to_date(r.signup_date, 'DD-Mon-YYYY')
    END                                                     AS signup_date,
    b.branch_id,
    CASE WHEN r.fav_isbn ~ '^\d{13}$' THEN r.fav_isbn END   AS fav_isbn       -- damaged ISBNs -> NULL
FROM signups_raw AS r
LEFT JOIN library.branches AS b
       ON lower(b.name) = lower(trim(r.home_branch))
       OR lower(b.name) = lower(trim(r.home_branch)) || ' branch'
WHERE r.card_number <> ''
ORDER BY r.card_number, signup_date;
```

A few techniques worth naming:

| Technique | What it does |
|---|---|
| `trim()`, `lower()` | Remove stray spaces; compare text case-insensitively |
| `regexp_replace(x, '[^0-9]', '', 'g')` | Delete every character that isn't a digit |
| `NULLIF(x, '')` | Turn an empty string into a real `NULL` |
| `CASE WHEN x ~ 'pattern' THEN ...` | Handle each format separately (`~` means "matches this regular expression") |
| `to_date(text, format)` | Convert text to a `DATE`, using the format you describe |
| `DISTINCT ON (key) ... ORDER BY key, ...` | Keep the first row for each key, a PostgreSQL way to remove duplicates |
| Joining to a lookup table | Replace a typed name with the correct foreign key |

Now check your work. Every row should have a branch and a date. The ISBN count will be lower, because we deliberately turned the damaged ones into `NULL`.

```sql
SELECT count(*)            AS rows,
       count(branch_id)    AS with_branch,
       count(signup_date)  AS with_date,
       count(fav_isbn)     AS with_isbn
FROM signups_clean;
```

```{admonition} Document your decisions
:class: important
Every cleaning step is a decision: you decided that `Eastgate` means Eastgate Branch, that the first duplicate wins, and that damaged ISBNs become `NULL` instead of being guessed. In your exercise write-ups, **list each decision and why you made it**. A reader can't trust cleaned data without knowing what was changed.
```

## Step 4: Populate normalized tables

Your normalized design usually splits one wide staging table into several narrow ones. The pattern is `INSERT INTO ... SELECT ...`, filling **lookup (parent) tables first**, then the tables that reference them.

Here's a small example. Suppose your design has a table of phone numbers, because a patron can have more than one:

```sql
CREATE TABLE signup_patrons (
    signup_patron_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card_number      VARCHAR(14) NOT NULL UNIQUE,
    full_name        VARCHAR(120) NOT NULL,
    home_branch_id   INTEGER NOT NULL REFERENCES library.branches(branch_id),
    signup_date      DATE NOT NULL
);

CREATE TABLE signup_phones (
    signup_patron_id INTEGER NOT NULL REFERENCES signup_patrons(signup_patron_id),
    phone            VARCHAR(20) NOT NULL,
    PRIMARY KEY (signup_patron_id, phone)
);

-- Parent table first
INSERT INTO signup_patrons (card_number, full_name, home_branch_id, signup_date)
SELECT card_number, full_name, branch_id, signup_date
FROM signups_clean
ON CONFLICT (card_number) DO NOTHING;

-- Child table second: look up the new id by joining on the natural key
INSERT INTO signup_phones (signup_patron_id, phone)
SELECT p.signup_patron_id, c.phone_digits
FROM signups_clean AS c
JOIN signup_patrons AS p ON p.card_number = c.card_number
WHERE c.phone_digits IS NOT NULL
ON CONFLICT DO NOTHING;
```

### `ON CONFLICT DO NOTHING` makes loading repeatable

Run the two `INSERT`s above a second time. Nothing changes and nothing fails, because rows that would violate a `UNIQUE` or primary key constraint are skipped. A load script you can safely run more than once is called **idempotent**. When you're building a database step by step, and re-running your script after every fix, this saves a great deal of frustration.

### The `SELECT DISTINCT` trap

A very common mistake when splitting a wide table is something like this:

```sql
-- DON'T: these two lists are built independently
INSERT INTO lookup_names  SELECT DISTINCT full_name FROM signups_clean;
INSERT INTO lookup_phones SELECT DISTINCT phone_digits FROM signups_clean;
```

Each `DISTINCT` list is correct by itself, but nothing records **which name went with which phone**. The connection between the two columns, which was the whole point of the row, is lost. Always carry the key through: build the parent table, then join back to it on a natural key (like `card_number` above) to fill the child table.

## Step 5: Export your schema (no data)

Most assignments ask you to submit your database **with no data**: just the `CREATE` statements, so someone else can rebuild your design. There are two ways.

### With `pg_dump` (recommended)

`pg_dump` comes with PostgreSQL (make sure you installed the Command Line Tools). In a terminal:

```bash
pg_dump -U postgres --schema-only --no-owner -d library_db -n practice -f my_schema.sql
```

| Option | Meaning |
|---|---|
| `--schema-only` | Table definitions, keys, indexes, views, functions, triggers; no rows |
| `--no-owner` | Leave out `ALTER ... OWNER TO` lines, so the file runs on anyone's computer |
| `-d library_db` | Which database |
| `-n practice` | Only this schema (leave it out to export every schema) |
| `-f my_schema.sql` | The output file |

### In DBeaver

1. In the Database Navigator, select the schema (or select several tables with Ctrl/Cmd-click).
2. Right-click and choose **Generate SQL → DDL**.
3. Check the result, click **Copy**, and paste it into a new `.sql` file.

### Test your export

Before you submit, prove the file works: create an empty database, run your file in it, and check that every table appears without errors.

```sql
CREATE DATABASE export_test;
-- connect to export_test, run my_schema.sql, look at the tables, then:
-- DROP DATABASE export_test;
```

If your script fails on a fresh database, it will fail for your instructor too. Try it with the `practice` export above and you'll see a real example:

```text
ERROR:  schema "library" does not exist
```

The `signup_patrons` table has a foreign key to `library.branches`, but we only exported the `practice` schema. The fix is to export every schema your tables depend on (`-n practice -n library`), or to design your assignment database so it's self-contained.

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes import and cleaning scripts quickly, including the separate `SELECT DISTINCT` lists that break the connections between columns.

**What you need to know to check them.** Staging tables, cleaning with SQL, the `SELECT DISTINCT` trap, and loads that are safe to run twice.

**Try it.** Ask an AI to load a CSV into normalized tables. Does it keep each row's values together? Is the script safe to run twice? (Not for graded work; see the course's AI Use Policy.)
```

## Check your understanding

1. Why load into a staging table with all-`TEXT` columns instead of straight into your final tables?
2. A colleague opened a CSV of ISBNs in Excel and saved it. What might have happened, and how would you detect it with SQL?
3. Write an `INSERT ... SELECT` that fills a `branches_seen` table with the distinct cleaned branch ids from `signups_clean`, safe to run twice.
4. Explain to a classmate why `SELECT DISTINCT` on two columns separately breaks a normalized load.

```{admonition} Data & Society
:class: seealso
Cleaning decisions are not neutral. Our query treats a name as one string, but suppose the import had a required "last name" column: patrons with one name (like *Elif* or *Nakula* in this file) would be rejected, or staff would type something fake to get past the form. The cleaned data would then look tidy and be wrong. When you clean, ask what your rules do to the people who don't fit them.
```

## Optional Readings

- PostgreSQL Documentation: [COPY](https://www.postgresql.org/docs/current/sql-copy.html) and [psql `\copy`](https://www.postgresql.org/docs/current/app-psql.html#APP-PSQL-META-COMMANDS-COPY)
- PostgreSQL Documentation: [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- PostgreSQL Documentation: [INSERT ... ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
- Broman, K. W., & Woo, K. H. (2018). Data organization in spreadsheets. *The American Statistician, 72*(1), 2–10.
