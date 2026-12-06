# Triggers

A **trigger** tells PostgreSQL: *whenever this happens to this table, also run this function.* Triggers let the database enforce rules and keep records itself, no matter which application, script, or person made the change.

Typical uses:

- **Fill in values automatically**: set a loan's due date from the item's format.
- **Keep related data in sync**: mark an item `on_loan` when it's checked out and `available` when it's returned.
- **Keep an audit trail**: record who changed a patron's record, when, and what it looked like before.
- **Enforce rules too complex for a `CHECK` constraint.**

```sql
SET search_path TO library;
```

```{tip}
Try this chapter's examples inside a transaction (`BEGIN;` ... `ROLLBACK;`) so the triggers and test changes disappear when you're done. Otherwise, reload `library_db.sql` afterward.
```

## Two parts: a function and a trigger

In PostgreSQL a trigger has two pieces:

1. A **trigger function**, written in PL/pgSQL, that `RETURNS trigger`.
2. A **`CREATE TRIGGER`** statement that attaches the function to a table and says *when* it fires.

Inside a trigger function you get special variables:

| Variable | Meaning |
|---|---|
| `NEW` | The row as it will be after an `INSERT` or `UPDATE` (NULL for `DELETE`) |
| `OLD` | The row as it was before an `UPDATE` or `DELETE` (NULL for `INSERT`) |
| `TG_OP` | Which operation fired it: `'INSERT'`, `'UPDATE'`, or `'DELETE'` |
| `TG_TABLE_NAME` | Which table |

And you choose **when** it fires:

| Choice | Options |
|---|---|
| Timing | `BEFORE` (can change or cancel the row) or `AFTER` (sees the finished change) |
| Event | `INSERT`, `UPDATE` (optionally `UPDATE OF column`), `DELETE`, or several with `OR` |
| Level | `FOR EACH ROW` (once per row) or `FOR EACH STATEMENT` (once per statement) |

## Example 1: A `BEFORE` trigger that fills in a value

Staff shouldn't have to calculate due dates. DVDs go out for 7 days, hotspots for 84, everything else for 21. A `BEFORE INSERT` trigger can set `due_on` whenever it's left empty:

```sql
CREATE FUNCTION set_due_date()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    loan_days integer;
BEGIN
    IF NEW.due_on IS NULL THEN
        SELECT CASE t.format
                   WHEN 'dvd'     THEN 7
                   WHEN 'hotspot' THEN 84
                   ELSE 21
               END
        INTO loan_days
        FROM items  AS i
        JOIN titles AS t ON t.title_id = i.title_id
        WHERE i.item_id = NEW.item_id;

        NEW.due_on := NEW.checked_out_at::date + loan_days;
    END IF;
    RETURN NEW;          -- a BEFORE trigger must return the row to be saved
END;
$$;

CREATE TRIGGER trg_loans_set_due_date
BEFORE INSERT ON loans
FOR EACH ROW
EXECUTE FUNCTION set_due_date();
```

Now an insert without a due date works, even though `due_on` is `NOT NULL`, because `BEFORE` triggers run before constraints are checked:

```sql
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at)
VALUES (12, 42, 1, '2026-11-30 14:00')
RETURNING loan_id, due_on;
```

In a `BEFORE` trigger, what you return decides what happens:

- `RETURN NEW;` saves the row (including any changes you made to `NEW`).
- `RETURN NULL;` **silently skips** the operation for this row.

## Example 2: An `AFTER` trigger that keeps tables in sync

`items.status` should say `on_loan` while an item is checked out. Instead of trusting every program to remember, let the database do it:

```sql
CREATE FUNCTION sync_item_status()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.returned_at IS NULL THEN
        UPDATE items SET status = 'on_loan'   WHERE item_id = NEW.item_id;
    ELSE
        UPDATE items SET status = 'available' WHERE item_id = NEW.item_id;
    END IF;
    RETURN NULL;         -- the return value of an AFTER trigger is ignored
END;
$$;

CREATE TRIGGER trg_loans_sync_item
AFTER INSERT OR UPDATE OF returned_at ON loans
FOR EACH ROW
EXECUTE FUNCTION sync_item_status();
```

`UPDATE OF returned_at` means the trigger fires only when that column is part of the `UPDATE`, not when someone renews a loan.

Test it: check out an item, look at its status, return it, look again.

```sql
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at)
VALUES (12, 42, 1, '2026-11-30 14:00')
RETURNING loan_id;

SELECT status FROM items WHERE item_id = 12;     -- on_loan

UPDATE loans SET returned_at = '2026-12-05 10:00'
WHERE item_id = 12 AND returned_at IS NULL;

SELECT status FROM items WHERE item_id = 12;     -- available
```

## Example 3: An audit trail

When a patron's card is blocked, staff and the patron will both want to know: who did it, when, and what did the record say before? An audit trigger records every change in a separate table. Storing whole rows as `JSONB` means the audit table doesn't need to change when `patrons` gains a column.

```sql
CREATE TABLE patron_audit (
    audit_id    BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    patron_id   INTEGER     NOT NULL,
    action      TEXT        NOT NULL,
    changed_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    changed_by  TEXT        NOT NULL DEFAULT current_user,
    old_row     JSONB,
    new_row     JSONB
);

CREATE FUNCTION audit_patrons()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        INSERT INTO patron_audit (patron_id, action, old_row)
        VALUES (OLD.patron_id, TG_OP, to_jsonb(OLD));
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO patron_audit (patron_id, action, old_row, new_row)
        VALUES (NEW.patron_id, TG_OP, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        INSERT INTO patron_audit (patron_id, action, new_row)
        VALUES (NEW.patron_id, TG_OP, to_jsonb(NEW));
        RETURN NEW;
    END IF;
END;
$$;

CREATE TRIGGER trg_patrons_audit
AFTER INSERT OR UPDATE OR DELETE ON patrons
FOR EACH ROW
EXECUTE FUNCTION audit_patrons();
```

```sql
UPDATE patrons SET card_status = 'blocked' WHERE patron_id = 42;

SELECT patron_id, action, changed_by, changed_at,
       old_row ->> 'card_status' AS old_status,
       new_row ->> 'card_status' AS new_status
FROM patron_audit;
```

| patron_id | action | changed_by | old_status | new_status |
|---|---|---|---|---|
| 42 | UPDATE | postgres | active | blocked |

```{admonition} Data & Society
:class: seealso
An audit log is a tool for **accountability**: it lets a patron challenge a block, and lets the library find out whether a staff member looked up records they shouldn't have. But an audit log is also a copy of personal data that lives forever unless you decide otherwise. Copying full rows means copying names, emails, and phone numbers. Decide what the log really needs, and how long to keep it. (Recall the Chicago "gang database" from Module 1: it had no way to review or correct records. An audit trail is part of what makes correction possible.)
```

## Two mistakes to avoid

These two errors came up again and again in past semesters' Exercise 5 submissions.

### Mistake 1: Returning `NEW` from a `DELETE` trigger

During a `DELETE`, there is no new row, so `NEW` is `NULL`. In a `BEFORE DELETE` trigger, returning `NULL` means "skip this row." So this trigger **silently cancels every delete**:

```sql
CREATE TABLE demo (id int PRIMARY KEY);
INSERT INTO demo VALUES (1), (2);

CREATE FUNCTION bad_delete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RETURN NEW;      -- WRONG for DELETE: NEW is NULL, so the delete is skipped
END;
$$;

CREATE TRIGGER trg_bad BEFORE DELETE ON demo
FOR EACH ROW EXECUTE FUNCTION bad_delete();

DELETE FROM demo WHERE id = 1;     -- reports DELETE 0, no error
SELECT count(*) FROM demo;         -- still 2
```

No error, no warning: the row just doesn't go away. **For `DELETE`, return `OLD`.** If one function handles several operations, check `TG_OP`, as the audit function above does.

### Mistake 2: `COMMIT` inside a trigger (or a procedure a trigger calls)

A trigger runs **inside** the transaction of the statement that fired it. It can't end that transaction, because the statement isn't finished yet. If a trigger calls a procedure that contains `COMMIT`:

```sql
CREATE PROCEDURE log_it() LANGUAGE plpgsql AS $$
BEGIN
    -- ...insert a log row...
    COMMIT;          -- WRONG when called from a trigger
END;
$$;

CREATE FUNCTION calls_proc() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    CALL log_it();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_c AFTER INSERT ON demo
FOR EACH ROW EXECUTE FUNCTION calls_proc();

INSERT INTO demo VALUES (3);
-- ERROR:  invalid transaction termination
```

The rule: **whoever starts the transaction decides when it ends.** Leave `COMMIT` and `ROLLBACK` to the caller (your application, or your `BEGIN ... COMMIT` block). Procedures that commit are fine when you `CALL` them yourself at the top level, but not when they're called from a trigger or a function.

## When *not* to use a trigger

Triggers are invisible: someone running `INSERT INTO loans ...` may not know that three other tables are changing too. Use them for rules that must **always** hold and that belong to the data itself (sync, auditing, integrity). Prefer plain constraints (`CHECK`, `FOREIGN KEY`, `DEFAULT`, generated columns) when they can do the job, because they're simpler and faster. Avoid long chains of triggers that fire other triggers.

## Managing triggers

```sql
-- List triggers on a table
SELECT tgname, tgenabled
FROM pg_trigger
WHERE tgrelid = 'library.loans'::regclass AND NOT tgisinternal;

-- Turn one off temporarily (for example during a bulk load), then back on
ALTER TABLE loans DISABLE TRIGGER trg_loans_sync_item;
ALTER TABLE loans ENABLE TRIGGER trg_loans_sync_item;

-- Remove a trigger, then its function
DROP TRIGGER IF EXISTS trg_loans_sync_item ON loans;
DROP FUNCTION IF EXISTS sync_item_status();
```

## For Exercise 5

When you add a trigger to your own database, your write-up should say:

1. **The scenario**: which user needs this, and what goes wrong without it.
2. **The timing and event** you chose (`BEFORE`/`AFTER`, which operations) and why.
3. **A test**: the statement you ran, and the evidence (query results) that the trigger did its job.

## Practice

1. Write a `BEFORE UPDATE` trigger on `loans` that refuses a renewal (raise an exception) if `renewals` would go above 3. (Then notice: a `CHECK` constraint already does this. When would the trigger still be useful?)
2. Write an `AFTER INSERT` trigger on `holds` that sets the patron's `card_status` to `'active'` if it was `'expired'`. Is this a good idea? Who might object?
3. Extend `patron_audit` so it records only the columns that changed. (Hint: compare `to_jsonb(OLD)` and `to_jsonb(NEW)` key by key.)

```{admonition} AI check
:class: tip
**What AI tools do here.** AI writes triggers that compile and look reasonable, including the two mistakes this chapter warns about.

**What you need to know to check them.** When `NEW` and `OLD` exist, and what a `BEFORE` trigger's return value does.

**Try it.** Ask an AI for a `BEFORE DELETE` trigger that logs deleted loans. Does it return `OLD`? Test it: do deletes still happen? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Triggers](https://www.postgresql.org/docs/current/triggers.html) and [Trigger Functions in PL/pgSQL](https://www.postgresql.org/docs/current/plpgsql-trigger.html)
- PostgreSQL Documentation: [CREATE TRIGGER](https://www.postgresql.org/docs/current/sql-createtrigger.html)
- Rob & Coronel, *Database Systems*, Chapter 8, section on triggers (on Canvas)
