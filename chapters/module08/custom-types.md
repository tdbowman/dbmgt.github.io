# Custom Data Types

PostgreSQL's built-in types (`INTEGER`, `VARCHAR`, `DATE`, `NUMERIC`, `BOOLEAN`, `JSONB`...) cover most needs. But sometimes you want a type that says more about your data: "an ISBN," "a U.S. ZIP code," "an item's condition," "a mailing address." PostgreSQL lets you define your own. Assignment 3 asks you to create at least one.

There are three kinds you'll use most:

| Kind | What it is | Example |
|---|---|---|
| **ENUM** | A fixed, ordered list of allowed labels | `item_condition`: new, good, worn, damaged |
| **DOMAIN** | An existing type plus rules (constraints) | `us_zip`: `VARCHAR(5)` containing exactly five digits |
| **Composite** | Several fields bundled into one value | `postal_address`: street, city, state, zip |

```sql
SET search_path TO library;
```

## ENUM types

An **enumerated type** allows only the labels you list, in the order you list them.

```sql
CREATE TYPE item_condition AS ENUM ('new', 'good', 'worn', 'damaged');

CREATE TABLE item_inspections (
    inspection_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_id        INTEGER        NOT NULL REFERENCES items(item_id),
    inspected_on   DATE           NOT NULL,
    condition      item_condition NOT NULL
);

INSERT INTO item_inspections (item_id, inspected_on, condition)
VALUES (1, '2026-11-01', 'good'),
       (2, '2026-11-01', 'damaged'),
       (3, '2026-11-02', 'worn');
```

Because the labels have an order, comparisons and sorting follow it, not the alphabet:

```sql
-- Everything in 'worn' condition or worse
SELECT * FROM item_inspections
WHERE condition >= 'worn'
ORDER BY condition;
```

Anything not on the list is rejected:

```sql
INSERT INTO item_inspections (item_id, inspected_on, condition)
VALUES (4, '2026-11-02', 'excellent');
-- ERROR:  invalid input value for enum item_condition: "excellent"
```

You can add labels later, but not easily remove or rename them:

```sql
ALTER TYPE item_condition ADD VALUE 'missing pages' AFTER 'worn';
SELECT enum_range(NULL::item_condition);
-- {new,good,worn,"missing pages",damaged}
```

```{note}
If you run `ADD VALUE` inside a transaction, you can't use the new label until that transaction is committed.
```

### ENUM, `CHECK`, or lookup table?

The PLPL schema stores `card_status` as `VARCHAR` with `CHECK (card_status IN ('active', 'expired', 'blocked'))`. That could have been an ENUM, or a separate `card_statuses` table with a foreign key. How to choose:

| Use... | When... |
|---|---|
| **ENUM** | The list is short, stable, and has a natural order; you won't need to remove values |
| **`CHECK (... IN (...))`** | The list is short and stable, and you want it easy to change |
| **Lookup table + foreign key** | The list changes, needs extra information (a description, an "active" flag), or is managed by non-programmers through an interface |

## DOMAIN types

A **domain** is an existing type with constraints attached. Define a rule once, then use it in every table that needs it.

```sql
CREATE DOMAIN isbn13_text AS VARCHAR(13)
    CHECK (VALUE ~ '^97[89][0-9]{10}$');     -- 978 or 979, then 10 more digits

CREATE DOMAIN us_zip AS VARCHAR(5)
    CHECK (VALUE ~ '^[0-9]{5}$');

SELECT '9780306406157'::isbn13_text, '60629'::us_zip;   -- fine
SELECT '6062'::us_zip;
-- ERROR:  value for domain us_zip violates check constraint "us_zip_check"
```

Now any table can use `us_zip` as a column type and get the rule for free. If the rule changes, you change it in one place. Domains are a natural fit for the identifiers this course keeps warning you to store as text: ISBNs, ZIP codes, phone numbers, card numbers.

```{admonition} Data & Society
:class: seealso
A domain is a rule about what a *valid* value looks like, and every rule excludes someone. `us_zip` rejects Canadian postal codes and every international address. A phone domain that demands ten U.S. digits rejects a patron with a Mexican cell phone. Before you write the rule, ask who your patrons actually are.
```

## Composite types

A **composite type** groups several fields into one value, like a small row. It's useful when the same group of fields appears in several places:

```sql
CREATE TYPE postal_address AS (
    street  VARCHAR(120),
    city    VARCHAR(60),
    state   CHAR(2),
    zip     VARCHAR(5)
);

CREATE TABLE vendors (
    vendor_id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name             VARCHAR(80) NOT NULL,
    billing_address  postal_address,
    shipping_address postal_address
);

INSERT INTO vendors (name, billing_address, shipping_address)
VALUES ('Lakeshore Book Supply',
        ROW('120 Wacker Dr', 'Chicago', 'IL', '60606'),
        ROW('77 Dock St',    'Gary',    'IN', '46402'));

-- Note the parentheses needed to reach a field
SELECT name,
       (billing_address).city  AS billing_city,
       (shipping_address).state AS ships_to_state
FROM vendors;
```

```{warning}
Composite columns pack several values into one column, which sits uneasily with First Normal Form and makes those fields harder to index and constrain. Use them sparingly. A composite type is most useful as the **return type of a function**, as below, or for a value that really is one unit, such as a pair of coordinates.
```

### Composite results from functions

Functions often return several columns. `RETURNS TABLE (...)` defines the composite shape inline:

```sql
CREATE FUNCTION branch_summary(p_branch_id integer)
RETURNS TABLE (branch text, items bigint, loans_2026 bigint)
LANGUAGE sql
AS $$
    SELECT b.name,
           (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id),
           (SELECT count(*) FROM loans AS l
             WHERE l.checkout_branch_id = b.branch_id
               AND l.checked_out_at >= DATE '2026-01-01')
    FROM branches AS b
    WHERE b.branch_id = p_branch_id;
$$;

SELECT * FROM branch_summary(6);
```

| branch | items | loans_2026 |
|---|---:|---:|
| Southside Branch | 151 | 7049 |

## Range types (a built-in bonus)

PostgreSQL also has built-in **range** types, such as `daterange` and `tstzrange`, which store a start and an end as one value. Combined with an **exclusion constraint**, they can prevent overlapping bookings, something that's very hard to do with ordinary constraints:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE room_bookings (
    booking_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch_id  INTEGER NOT NULL REFERENCES branches(branch_id),
    room       VARCHAR(40) NOT NULL,
    during     TSTZRANGE NOT NULL,
    EXCLUDE USING gist (branch_id WITH =, room WITH =, during WITH &&)   -- && means "overlaps"
);

INSERT INTO room_bookings (branch_id, room, during)
VALUES (6, 'Community Room', '[2027-02-10 10:00, 2027-02-10 12:00)');

INSERT INTO room_bookings (branch_id, room, during)
VALUES (6, 'Community Room', '[2027-02-10 11:00, 2027-02-10 13:00)');
-- ERROR:  conflicting key value violates exclusion constraint
```

## Managing types

```sql
-- List your custom types
SELECT t.typname,
       CASE t.typtype WHEN 'e' THEN 'enum' WHEN 'd' THEN 'domain' ELSE 'composite' END AS kind
FROM pg_type AS t
LEFT JOIN pg_class AS c ON c.oid = t.typrelid
WHERE t.typnamespace = 'library'::regnamespace
  AND (t.typtype IN ('e', 'd') OR (t.typtype = 'c' AND c.relkind = 'c'));

DROP DOMAIN IF EXISTS us_zip;
```

You can't drop a type while a column still uses it:

```sql
DROP TYPE item_condition;
-- ERROR:  cannot drop type item_condition because other objects depend on it
-- Drop or change the column first, or use DROP TYPE item_condition CASCADE
-- (which drops the column too!).
```

## For Assignment 3

Pick a custom type that **solves a problem in your scenario**, and explain the problem. "I made an ENUM because the assignment required it" earns less than "Staff kept typing condition notes inconsistently ('ok', 'Good', 'gd'); an ENUM limits them to four agreed values that also sort from best to worst." Show the type definition, a table that uses it, and evidence that it rejects a bad value.

## Practice

1. Create a domain `card_number_text` for PLPL card numbers (14 digits starting with `2`). Check that every existing `patrons.card_number` passes.
2. Create an ENUM for program age groups (`'all_ages'`, `'children'`, `'teens'`, `'adults'`, `'seniors'`). Would a lookup table be better here? Why?
3. Use `room_bookings` to book three non-overlapping events and one overlapping one. Then write a query listing bookings for one day using the `@>` ("contains") operator.

```{admonition} AI check
:class: tip
**What AI tools do here.** AI picks types and categories for you: an enum here, a `CHECK` list there.

**What you need to know to check them.** Custom types enforce categories, and every category list decides who fits. Enums are also hard to change later.

**Try it.** Ask an AI for a column type for a patron's gender or pronouns. What categories did it assume, and who doesn't fit? (Module 13 returns to this.) (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Enumerated Types](https://www.postgresql.org/docs/current/datatype-enum.html), [CREATE DOMAIN](https://www.postgresql.org/docs/current/sql-createdomain.html), [Composite Types](https://www.postgresql.org/docs/current/rowtypes.html), [Range Types](https://www.postgresql.org/docs/current/rangetypes.html)
