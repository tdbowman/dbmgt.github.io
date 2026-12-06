# CREATE, ALTER, DROP

This chapter builds a small database from scratch, then changes it. Our scenario: PLPL wants to let patrons **register for programs** (storytimes, ESL circles, job-help sessions) and to lend **makerspace equipment** (3D printers, sewing machines, laptops). We'll build it in a `practice` schema next to the course data.

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;
```

## `CREATE TABLE`

### Syntax

```sql
CREATE TABLE table_name (
    column_name  data_type  column_constraints,
    ...
    table_constraints
);
```

### A simple table

```sql
CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    loan_days          SMALLINT    NOT NULL DEFAULT 7 CHECK (loan_days BETWEEN 1 AND 30),
    requires_training  BOOLEAN     NOT NULL DEFAULT false
);
```

### A table with every kind of constraint

Column constraints go after the column; table constraints go at the end and can involve several columns. Naming them (`CONSTRAINT name ...`) gives clearer errors.

```sql
CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY,
    equipment_type_id  INTEGER      NOT NULL,
    branch_id          INTEGER      NOT NULL,
    asset_tag          VARCHAR(12)  NOT NULL,
    purchased_on       DATE         NOT NULL,
    cost               NUMERIC(8,2),
    retired            BOOLEAN      NOT NULL DEFAULT false,

    CONSTRAINT pk_equipment        PRIMARY KEY (equipment_id),
    CONSTRAINT uq_equipment_tag    UNIQUE (asset_tag),
    CONSTRAINT fk_equipment_type   FOREIGN KEY (equipment_type_id)
                                   REFERENCES equipment_types (equipment_type_id),
    CONSTRAINT fk_equipment_branch FOREIGN KEY (branch_id)
                                   REFERENCES library.branches (branch_id),
    CONSTRAINT chk_equipment_cost  CHECK (cost >= 0)
);
```

### A junction table for a many-to-many relationship

A patron can register for many programs, and a program has many registrants. That's many-to-many, so it needs a **junction (bridge) table** whose primary key combines both foreign keys:

```sql
CREATE TABLE program_registrations (
    program_id     INTEGER     NOT NULL REFERENCES library.programs (program_id) ON DELETE CASCADE,
    patron_id      INTEGER     NOT NULL REFERENCES library.patrons  (patron_id),
    registered_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    attended       BOOLEAN,                         -- NULL until the program happens
    PRIMARY KEY (program_id, patron_id)             -- composite key: one registration per patron per program
);
```

The composite primary key does two jobs: it identifies each row, and it **prevents duplicates**: the same patron can't register for the same program twice.

### `IF NOT EXISTS`

```sql
CREATE TABLE IF NOT EXISTS equipment_types (
    equipment_type_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE
);
-- NOTICE:  relation "equipment_types" already exists, skipping
```

Useful in scripts you run more than once. Note that it *doesn't* check whether the existing table has the same columns.

### `CREATE TABLE ... AS`: a table from a query

```sql
-- A snapshot of 2026 loans for analysis
CREATE TABLE loans_2026 AS
SELECT * FROM library.loans
WHERE checked_out_at >= '2026-01-01';

-- Same columns, no rows
CREATE TABLE loans_empty AS
SELECT * FROM library.loans
WITH NO DATA;
```

`CREATE TABLE AS` copies columns and data, but **not** primary keys, foreign keys, indexes, defaults, or identity settings. To copy a table's full structure, use `CREATE TABLE new_table (LIKE old_table INCLUDING ALL);`.

## Foreign key actions

What should happen to a registration if its program is deleted? You decide with `ON DELETE` (and, less often, `ON UPDATE`):

| Option | When the referenced row is deleted... |
|--------|----------|
| `NO ACTION` (the default) | ...the delete fails if anything still refers to it |
| `RESTRICT` | ...the delete fails, checked immediately (almost the same as `NO ACTION`) |
| `CASCADE` | ...the referring rows are deleted too |
| `SET NULL` | ...the foreign key is set to `NULL` |
| `SET DEFAULT` | ...the foreign key is set to its default |

Above, deleting a program **cascades** to its registrations (they mean nothing without the program), but deleting a patron who has registrations is **blocked** (the default). Choose deliberately: `CASCADE` on the wrong relationship can silently delete far more than you meant.

## `ALTER TABLE`

Real requirements change. `ALTER TABLE` changes a table without losing its data.

```sql
-- Add a column (existing rows get NULL, or the default)
ALTER TABLE equipment ADD COLUMN serial_number VARCHAR(40);
ALTER TABLE equipment ADD COLUMN condition_notes TEXT DEFAULT '';

-- Remove a column (and its data)
ALTER TABLE equipment DROP COLUMN condition_notes;

-- Rename a column or a table
ALTER TABLE equipment RENAME COLUMN asset_tag TO tag_number;
ALTER TABLE equipment RENAME TO makerspace_equipment;

-- Change a type (PostgreSQL converts existing values; USING says how when it can't guess)
ALTER TABLE makerspace_equipment ALTER COLUMN tag_number TYPE VARCHAR(20);
ALTER TABLE equipment_types ALTER COLUMN loan_days TYPE INTEGER USING loan_days::integer;

-- Require or stop requiring a value
ALTER TABLE makerspace_equipment ALTER COLUMN cost SET NOT NULL;   -- fails if any row has NULL
ALTER TABLE makerspace_equipment ALTER COLUMN cost DROP NOT NULL;

-- Set or remove a default
ALTER TABLE equipment_types ALTER COLUMN loan_days SET DEFAULT 14;
ALTER TABLE equipment_types ALTER COLUMN loan_days DROP DEFAULT;

-- Add and remove constraints
ALTER TABLE makerspace_equipment
    ADD CONSTRAINT chk_purchased_not_future CHECK (purchased_on <= DATE '2027-12-31');
ALTER TABLE makerspace_equipment
    DROP CONSTRAINT chk_purchased_not_future;
```

Adding a constraint checks **every existing row**. If any row breaks the new rule, the `ALTER` fails, which is one more reason to find and fix messy data first.

## `DROP TABLE`

```sql
DROP TABLE loans_empty;
DROP TABLE IF EXISTS loans_empty;            -- no error if it's already gone
DROP TABLE IF EXISTS loans_2026, loans_empty; -- several at once
```

If other objects depend on a table (a foreign key from another table, a view), `DROP` fails. `CASCADE` drops those dependent objects too:

```sql
DROP TABLE equipment_types CASCADE;
-- NOTICE:  drop cascades to constraint fk_equipment_type on table makerspace_equipment
```

Read the `NOTICE` carefully. Here `CASCADE` dropped only the *constraint*, not the other table, but for views it drops the whole view.

## `TRUNCATE`

`TRUNCATE` removes every row, much faster than `DELETE` on a large table:

```sql
TRUNCATE TABLE program_registrations;
TRUNCATE TABLE makerspace_equipment RESTART IDENTITY;   -- also restart ids at 1
```

| | `DELETE FROM t` | `TRUNCATE t` |
|---|---|---|
| `WHERE` clause | Yes | No, always all rows |
| Speed on large tables | Slower (row by row) | Fast |
| Fires row triggers | Yes | No |
| Can be rolled back | Yes | Yes, in PostgreSQL |
| Restart identity | No | Optional (`RESTART IDENTITY`) |

## Putting it together: a script you can rerun

Assignments ask for a script that builds your database from nothing. Make it **rerunnable**: drop first (children before parents), then create (parents before children).

```sql
-- build_makerspace.sql
BEGIN;

DROP TABLE IF EXISTS equipment_loans;
DROP TABLE IF EXISTS makerspace_equipment;
DROP TABLE IF EXISTS equipment;
DROP TABLE IF EXISTS equipment_types;

CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    loan_days          SMALLINT    NOT NULL DEFAULT 7 CHECK (loan_days BETWEEN 1 AND 30),
    requires_training  BOOLEAN     NOT NULL DEFAULT false
);

CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_type_id  INTEGER     NOT NULL REFERENCES equipment_types (equipment_type_id),
    branch_id          INTEGER     NOT NULL REFERENCES library.branches (branch_id),
    asset_tag          VARCHAR(12) NOT NULL UNIQUE,
    purchased_on       DATE        NOT NULL
);

CREATE TABLE equipment_loans (
    equipment_loan_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id       INTEGER     NOT NULL REFERENCES equipment (equipment_id),
    patron_id          INTEGER     NOT NULL REFERENCES library.patrons (patron_id),
    lent_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    due_on             DATE        NOT NULL,
    returned_at        TIMESTAMPTZ
);

INSERT INTO equipment_types (name, loan_days, requires_training)
VALUES ('3D printer', 1, true), ('Sewing machine', 7, false), ('Laptop', 14, false);

INSERT INTO equipment (equipment_type_id, branch_id, asset_tag, purchased_on)
VALUES (1, 1, 'MK-0001', '2025-09-01'),
       (2, 6, 'MK-0002', '2025-10-15'),
       (3, 6, 'MK-0003', '2026-01-20');

COMMIT;
```

Wrapping it in `BEGIN ... COMMIT` means a mistake halfway through leaves nothing half-built.

## Practice

1. Add a `max_registrations` column to a copy of `programs`, with a `CHECK` that it's positive.
2. Create an `equipment_training` junction table recording which patrons have completed training on which equipment types, and on what date. What's its primary key?
3. Change `equipment.asset_tag` to allow 20 characters. Then try to add `NOT NULL` to a column that has a `NULL` in it, and read the error.

```{admonition} Data & Society
:class: seealso
`ON DELETE CASCADE` and `DROP ... CASCADE` are efficient, and they're also how data disappears without anyone noticing. Think about records that matter to people, such as a patron's registration history or proof that a fine was waived: should deleting one row really erase the rest automatically? Sometimes the more responsible design is to mark a row inactive (`retired = true`) rather than delete it.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI suggests `ALTER` and `DROP` commands, and reaches for `CASCADE` when something is in the way.

**What you need to know to check them.** What `CASCADE` removes, and how to choose `ON DELETE` behavior on purpose.

**Try it.** Ask an AI how to drop a column that a view depends on. Does it suggest `CASCADE`? What else would disappear? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html), [Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html), [Foreign Keys](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK)
- PostgreSQL Tutorial: [ALTER TABLE](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-alter-table/) and [Temporary Tables](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-temporary-table/)

---

**Next:** [DDL Practice - Jupyter Notebook](../../notebooks/06-ddl-practice.ipynb)
