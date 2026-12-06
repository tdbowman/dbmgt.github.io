# Stored Procedures and Functions

## What are they?

**Functions** and **stored procedures** are named blocks of code stored *in* the database. Instead of every application re-implementing "renew a loan" or "how many items does this patron have out?", you write the logic once in the database and call it by name.

| | Function | Procedure |
|---------|----------|-----------|
| Created with | `CREATE FUNCTION` | `CREATE PROCEDURE` |
| Called with | `SELECT my_function(...)`, or anywhere an expression fits | `CALL my_procedure(...)` |
| Returns | A value, a row, or a set of rows (required) | Nothing (it can use `OUT` parameters) |
| Can `COMMIT` / `ROLLBACK` inside? | No | Yes, but only when called at the top level, not from a trigger or function |
| Typical use | Calculations, lookups, reusable queries, trigger functions | Multi-step operations: "process a return," "run the nightly cleanup" |

Most are written in **PL/pgSQL**, PostgreSQL's procedural language, which adds variables, `IF`, loops, and error handling to SQL. Simple functions can be written in plain SQL.

```sql
SET search_path TO library;
```

```{tip}
Run this chapter's examples in a `BEGIN; ... ROLLBACK;` block, or in your `practice` schema, so you can experiment freely.
```

## Functions

### Structure

```sql
CREATE OR REPLACE FUNCTION function_name(parameter_name type, ...)
RETURNS return_type
LANGUAGE plpgsql
AS $$
DECLARE
    -- variables
BEGIN
    -- statements
    RETURN value;
END;
$$;
```

The `$$ ... $$` marks the start and end of the function's code, so you don't have to escape the quotes inside it.

### A simple function

```sql
-- How many items does a patron have checked out right now?
CREATE OR REPLACE FUNCTION items_out(p_patron_id integer)
RETURNS integer
LANGUAGE plpgsql
AS $$
DECLARE
    n integer;
BEGIN
    SELECT count(*) INTO n
    FROM loans
    WHERE patron_id = p_patron_id AND returned_at IS NULL;
    RETURN n;
END;
$$;

SELECT items_out(42);

-- Functions work anywhere an expression does
SELECT display_name, items_out(patron_id) AS out_now
FROM patrons
WHERE home_branch_id = 6
ORDER BY out_now DESC
LIMIT 5;
```

Prefixing parameters with `p_` avoids confusing them with column names, a common source of bugs.

### Defaults and plain-SQL functions

A function that's just one query can be written in SQL, which is shorter and lets the planner optimize it:

```sql
-- Loan period in days for a format, with a default for anything unexpected
CREATE OR REPLACE FUNCTION loan_days(p_format text, p_default integer DEFAULT 21)
RETURNS integer
LANGUAGE sql
IMMUTABLE                -- same input always gives the same output
AS $$
    SELECT CASE p_format
               WHEN 'dvd'     THEN 7
               WHEN 'hotspot' THEN 84
               ELSE p_default
           END;
$$;

SELECT loan_days('dvd'), loan_days('book'), loan_days('book', 28);
```

### Returning a table

```sql
-- A patron's current loans
CREATE OR REPLACE FUNCTION patron_current_loans(p_patron_id integer)
RETURNS TABLE (title text, due_on date, days_overdue integer)
LANGUAGE sql
AS $$
    SELECT t.title, l.due_on, GREATEST(DATE '2026-11-30' - l.due_on, 0)
    FROM loans AS l
    JOIN items  AS i ON i.item_id  = l.item_id
    JOIN titles AS t ON t.title_id = i.title_id
    WHERE l.patron_id = p_patron_id AND l.returned_at IS NULL
    ORDER BY l.due_on;
$$;

SELECT * FROM patron_current_loans(42);
```

## Procedures

A procedure performs an action. This one renews a loan, enforcing PLPL's rules:

```sql
CREATE OR REPLACE PROCEDURE renew_loan(p_loan_id integer)
LANGUAGE plpgsql
AS $$
DECLARE
    v_renewals smallint;
    v_returned timestamptz;
    v_title_id integer;
BEGIN
    SELECT l.renewals, l.returned_at, i.title_id
    INTO v_renewals, v_returned, v_title_id
    FROM loans AS l
    JOIN items AS i ON i.item_id = l.item_id
    WHERE l.loan_id = p_loan_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Loan % does not exist', p_loan_id;
    ELSIF v_returned IS NOT NULL THEN
        RAISE EXCEPTION 'Loan % was already returned', p_loan_id;
    ELSIF v_renewals >= 3 THEN
        RAISE EXCEPTION 'Loan % has reached the renewal limit', p_loan_id;
    ELSIF EXISTS (SELECT 1 FROM holds
                  WHERE title_id = v_title_id AND filled_at IS NULL AND cancelled_at IS NULL) THEN
        RAISE EXCEPTION 'Another patron is waiting for this title';
    END IF;

    UPDATE loans
    SET due_on   = due_on + 21,
        renewals = renewals + 1
    WHERE loan_id = p_loan_id;

    RAISE NOTICE 'Loan % renewed', p_loan_id;
END;
$$;
```

```sql
-- Find an open loan that nobody is waiting for, then renew it
SELECT l.loan_id, l.due_on, l.renewals
FROM loans AS l
JOIN items AS i ON i.item_id = l.item_id
WHERE l.returned_at IS NULL AND l.renewals = 0
  AND NOT EXISTS (SELECT 1 FROM holds AS h
                  WHERE h.title_id = i.title_id AND h.filled_at IS NULL AND h.cancelled_at IS NULL)
ORDER BY l.loan_id
LIMIT 1;
```

```text
CALL renew_loan(<that loan_id>);
-- NOTICE:  Loan ... renewed
```

The rules live in one place. A web app, a self-checkout kiosk, and a staff tool can all `CALL renew_loan(...)`, and none of them can skip a check.

### Transaction control in procedures

A procedure **can** `COMMIT` partway through, which is useful for long batch jobs that should save progress as they go:

```sql
CREATE OR REPLACE PROCEDURE expire_inactive_cards()
LANGUAGE plpgsql
AS $$
DECLARE
    b record;
BEGIN
    FOR b IN SELECT branch_id FROM branches ORDER BY branch_id LOOP
        UPDATE patrons AS p
        SET card_status = 'expired'
        WHERE p.home_branch_id = b.branch_id
          AND p.card_status = 'active'
          AND NOT EXISTS (SELECT 1 FROM loans AS l
                          WHERE l.patron_id = p.patron_id
                            AND l.checked_out_at >= DATE '2026-11-30' - INTERVAL '3 years');
        COMMIT;      -- save each branch's work before moving to the next
    END LOOP;
END;
$$;
```

But it can do this **only when you `CALL` it directly** (not inside your own `BEGIN ... COMMIT` block, and never from a trigger or function). Otherwise you get `invalid transaction termination`. When in doubt, leave transaction control to the caller; see [Triggers](triggers.md#mistake-2-commit-inside-a-trigger-or-a-procedure-a-trigger-calls).

## PL/pgSQL building blocks

### Variables

```text
DECLARE
    v_count   integer := 0;          -- with a starting value
    v_name    text;
    v_loan    loans%ROWTYPE;          -- a whole row shaped like the loans table
    v_due     loans.due_on%TYPE;      -- same type as a column
```

Put a query's result into variables with `SELECT ... INTO`. After it, `FOUND` is true if a row was found.

### `IF` and `CASE`

```text
IF v_count = 0 THEN
    ...
ELSIF v_count < 5 THEN
    ...
ELSE
    ...
END IF;

CASE v_format
    WHEN 'dvd' THEN v_days := 7;
    WHEN 'hotspot' THEN v_days := 84;
    ELSE v_days := 21;
END CASE;
```

### Loops

```text
FOR i IN 1..10 LOOP ... END LOOP;

FOR r IN SELECT * FROM branches LOOP
    RAISE NOTICE '%', r.name;
END LOOP;

WHILE v_remaining > 0 LOOP ... END LOOP;
```

Before you write a loop, ask whether one SQL statement could do the job. `UPDATE ... WHERE` on 1,000 rows is far faster than a loop that updates them one at a time.

### Errors and messages

```text
RAISE NOTICE 'Processed % rows', v_count;         -- informational message
RAISE EXCEPTION 'Patron % not found', p_id;       -- stop with an error (and roll back)

BEGIN
    ...                                           -- risky statements
EXCEPTION
    WHEN unique_violation THEN
        RAISE NOTICE 'Already exists, skipping';
    WHEN others THEN
        RAISE;                                    -- re-raise anything unexpected
END;
```

## Managing functions and procedures

```sql
-- List your functions and procedures
SELECT p.proname AS name,
       CASE p.prokind WHEN 'f' THEN 'function' WHEN 'p' THEN 'procedure' END AS kind
FROM pg_proc AS p
WHERE p.pronamespace = 'library'::regnamespace
ORDER BY name;

-- See the code: in psql, \sf items_out   (in DBeaver: open it under Schemas → library → Functions)

-- Remove them (include the parameter types if several share a name)
DROP FUNCTION IF EXISTS items_out(integer);
DROP PROCEDURE IF EXISTS renew_loan(integer);
```

## For Exercise 5

Pick a stored procedure that does a real job for the user group in your scenario, and explain: what the user needs, which rules it enforces, how you tested it (show both a successful call and one that's correctly refused), and why the logic belongs in the database rather than in an application.

## Practice

1. Write a function `branch_items(p_branch_id)` that returns the number of items a branch owns.
2. Write a procedure `return_item(p_loan_id)` that sets `returned_at` and makes the item `'available'`, refusing loans that are already returned.
3. Change `renew_loan` so the renewal period depends on the format (use `loan_days()`).

```{admonition} Data & Society
:class: seealso
Putting rules like "no renewal if someone is waiting" into the database makes them consistent: every patron gets the same treatment. It also makes them invisible: patrons and front-line staff may never see the rule, only the refusal. Good systems pair enforced rules with clear messages ("Another patron is waiting for this title") and a way for staff to make humane exceptions.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes PL/pgSQL functions and procedures quickly, sometimes building SQL from strings inside them.

**What you need to know to check them.** What belongs in the database, and why dynamic SQL built by concatenation opens the door to injection.

**Try it.** Ask an AI for a function that searches titles by keyword. Does it use `EXECUTE` with string concatenation? How would you fix it? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [PL/pgSQL](https://www.postgresql.org/docs/current/plpgsql.html), [CREATE FUNCTION](https://www.postgresql.org/docs/current/sql-createfunction.html), [CREATE PROCEDURE](https://www.postgresql.org/docs/current/sql-createprocedure.html)
- Rob & Coronel, *Database Systems*, Chapter 8, sections on procedural SQL (on Canvas)

---

**Next:** [Triggers](triggers.md)
