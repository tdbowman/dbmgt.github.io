# Keys and Constraints

## Why keys matter

In a relational database, **keys** are how we:

- uniquely identify each row,
- connect tables to each other, and
- protect the data's integrity.

Without keys, there's no reliable way to say "*this* patron" or "the branch that owns *this* copy."

The examples use the Prairie Lakes Public Library database from [The Course Database](../module01/course-database.md).

## Types of keys

### Primary key

A **primary key** uniquely identifies each row in a table.

**Rules for primary keys:**

- unique for every row;
- never `NULL`;
- rarely, ideally never, changes;
- one per table (though it may span several columns).

The `branches` table:

| **branch_id** | name | public_computers |
|---:|---|---:|
| 1 | Central Library | 60 |
| 2 | Northfield Branch | 16 |
| 6 | Southside Branch | 26 |

```sql
-- (simplified; the full definition is in schema.sql)
CREATE TABLE branches (
    branch_id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              VARCHAR(80) NOT NULL UNIQUE,
    public_computers  SMALLINT    NOT NULL
);
```

### Foreign key

A **foreign key** links a row to a row in another table by storing that row's primary key.

**branches**

| **branch_id** | name |
|---:|---|
| 1 | Central Library |
| 6 | Southside Branch |

**items**

| item_id | barcode | **branch_id** |
|---:|---|---:|
| 101 | 30000000000101 | 1 |
| 102 | 30000000000102 | 6 |
| 103 | 30000000000103 | 6 |

`items.branch_id` is a foreign key referencing `branches.branch_id`: it says which branch owns each copy.

```sql
-- (simplified; the full definition is in schema.sql)
CREATE TABLE items (
    item_id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    barcode    VARCHAR(14) NOT NULL UNIQUE,
    branch_id  INTEGER NOT NULL REFERENCES branches (branch_id)
);
```

### Candidate keys

A **candidate key** is any column, or set of columns, that *could* serve as the primary key: unique and never null. In `patrons`, both `patron_id` and `card_number` are candidate keys. We chose `patron_id` as the primary key and made `card_number` `UNIQUE`, because cards get lost and replaced, and a primary key shouldn't change.

### Composite keys

A **composite key** uses several columns together. Junction tables (also called bridge tables), which represent many-to-many relationships, almost always have one.

A title can have several subjects, and a subject applies to many titles. `title_subjects` links them:

| **title_id** | **subject_id** |
|---:|---:|
| 14 | 3 |
| 14 | 11 |
| 15 | 3 |

Neither column is unique on its own, but the **pair** is: a title can't have the same subject twice.

```sql
-- (simplified; the full definition is in schema.sql)
CREATE TABLE title_subjects (
    title_id   INTEGER NOT NULL REFERENCES titles (title_id),
    subject_id INTEGER NOT NULL REFERENCES subjects (subject_id),
    PRIMARY KEY (title_id, subject_id)
);
```

```{important}
**Junction tables: put a composite primary key on both foreign key columns, and make both `NOT NULL`.** A junction table with its own `id` column and no constraint on the pair will happily store the same link twice, and every count you run afterward will be wrong. (A primary key implies `NOT NULL`, but writing it out makes your intent clear.)
```

### Natural vs. surrogate keys

| | **Natural key** | **Surrogate key** |
|---|---|---|
| What it is | Real-world data that happens to be unique: ISBN, email, card number | A generated value with no meaning: 1, 2, 3... or a UUID |
| Pros | Already exists; meaningful to people | Never needs to change; reveals nothing |
| Cons | Can change (people change emails); may be missing (DVDs have no ISBN); may expose private information | An extra column; meaningless to people |

PLPL uses surrogate primary keys everywhere and keeps natural keys as `UNIQUE` columns (`card_number`, `barcode`, `isbn13`). That's the most common pattern, and a good default.

```{warning}
Never use a Social Security number or other government ID as a key. It's sensitive, it's a target for theft, and many people don't have one. If you don't need it, don't collect it at all (Module 14).
```

## Integrity rules

### Entity integrity

Every primary key value is unique and not null, so every row can be identified.

### Referential integrity

Every foreign key value matches an existing primary key (or is `NULL`, if allowed). You can't record a loan for patron 99999 if there's no patron 99999.

```sql
-- Fails: there's no branch 42
INSERT INTO library.items (title_id, branch_id, barcode, acquired_on)
VALUES (1, 42, '39999999999999', '2026-11-30');
-- ERROR:  insert or update on table "items" violates foreign key constraint "items_branch_id_fkey"
```

What should happen if someone deletes a branch that items still refer to? You decide when you create the foreign key:

| Option | Behavior |
|--------|----------|
| `NO ACTION` / `RESTRICT` (default) | Refuse the delete |
| `CASCADE` | Delete the referring rows too |
| `SET NULL` | Set the foreign key to `NULL` |
| `SET DEFAULT` | Set it to its default value |

For PLPL, refusing is right: you shouldn't be able to delete a branch while it still owns 900 items. Details are in [Create, Alter, Drop](../module06/create-alter-drop.md).

### Domain integrity

Every value fits its column's **domain**: the data type plus any rules.

```sql
CREATE TABLE loans_demo (
    loan_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    renewals     SMALLINT    NOT NULL DEFAULT 0 CHECK (renewals BETWEEN 0 AND 3),
    due_on       DATE        NOT NULL,
    returned_at  TIMESTAMPTZ
);
```

| Constraint | Purpose |
|------------|---------|
| `NOT NULL` | A value is required |
| `UNIQUE` | No duplicates |
| `CHECK` | A custom rule |
| `DEFAULT` | A value used when none is given |

## Summary

| Key type | Purpose |
|----------|---------|
| Primary key | Uniquely identifies each row |
| Foreign key | Links to a row in another table |
| Candidate key | Could serve as the primary key |
| Composite key | Several columns together as the key; standard for junction tables |
| Natural / surrogate | Real-world value vs. generated value |

| Integrity rule | Guarantees |
|------------|---------|
| Entity | Every row can be identified |
| Referential | Every link points to something real |
| Domain | Every value is the right kind |

```{admonition} Data & Society
:class: seealso
Choosing a natural key is a claim that everyone *has* that value. Make email the patron key, and people without email can't get a card. Make a government ID the key, and people without one, or who are afraid to share it, are shut out. A surrogate key makes no assumptions about the person.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI tools propose primary keys without asking, frequently a natural key such as an email address.

**What you need to know to check them.** Keys and integrity rules, and the claim every natural key makes: that everyone has that value.

**Try it.** Ask an AI to design a `patron` table. What did it choose as the primary key, and who would that key leave out? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Watt, A. (2014). *Database design* (2nd ed.), Chapter 8, "The Entity Relationship Data Model," and Chapter 9, "Integrity Rules and Constraints." BCcampus. [opentextbc.ca/dbdesign01](https://opentextbc.ca/dbdesign01/)
- Rob & Coronel, *Database Systems*, Chapter 3, "The Relational Database Model" (on Canvas)
- Silberschatz, Korth, & Sudarshan, *Database System Concepts* (7th ed.), Chapter 2 (on Canvas)

---

**Next Module:** [Data & Database Modeling](../module03/overview.md)
