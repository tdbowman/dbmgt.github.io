# Transactions

## What is a transaction?

A **transaction** is a group of changes that must succeed or fail **together**.

Checking out a book that a patron had on hold is several changes:

1. Record the loan (`INSERT INTO loans`).
2. Mark the item as on loan (`UPDATE items`).
3. Mark the patron's hold as filled (`UPDATE holds`).

If the system crashes after step 1, the library has a loan for an item that still shows as *available*, and a hold that's still waiting. Someone else might check out the same copy. A transaction guarantees that either all three changes happen, or none do.

```sql
SET search_path TO library;
```

## ACID

Transactions provide four guarantees, known by the acronym **ACID**:

| Property | Meaning | In the checkout example |
|---|---|---|
| **Atomicity** | All or nothing | Loan, item status, and hold change together or not at all |
| **Consistency** | Every transaction moves the database from one valid state to another; constraints always hold | A loan can't reference a patron who doesn't exist |
| **Isolation** | Concurrent transactions don't see each other's half-finished work | Two staff members can't both check out the last copy |
| **Durability** | Once committed, changes survive crashes and power failures | The loan is still there after a reboot |

## The commands

| Command | Does |
|---|---|
| `BEGIN` (or `START TRANSACTION`) | Start a transaction |
| `COMMIT` | Make all its changes permanent and visible to others |
| `ROLLBACK` | Undo every change since `BEGIN` |
| `SAVEPOINT name` | Mark a point you can roll back to |
| `ROLLBACK TO name` | Undo back to the savepoint, keeping earlier changes |

## A checkout, done right

```sql
BEGIN;

-- 1. Record the loan; RETURNING shows the new loan_id
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at, due_on)
VALUES (12, 42, 1, '2026-11-30 15:00', '2026-12-21')
RETURNING loan_id;

-- 2. The item is now out
UPDATE items SET status = 'on_loan' WHERE item_id = 12;

-- 3. Fill patron 42's oldest open hold on this title, if there is one
UPDATE holds
SET filled_at = '2026-11-30 15:00'
WHERE hold_id = (
    SELECT h.hold_id
    FROM holds AS h
    JOIN items AS i ON i.title_id = h.title_id
    WHERE i.item_id = 12 AND h.patron_id = 42
      AND h.filled_at IS NULL AND h.cancelled_at IS NULL
    ORDER BY h.placed_at
    LIMIT 1
);

COMMIT;
```

Until `COMMIT`, other sessions don't see any of these changes. After it, they see all of them at once.

## Changing your mind: `ROLLBACK`

```sql
BEGIN;

DELETE FROM programs WHERE category = 'author_talk';   -- oops, meant to delete one program

SELECT count(*) FROM programs WHERE category = 'author_talk';   -- 0: they're gone (in this transaction)

ROLLBACK;

SELECT count(*) FROM programs WHERE category = 'author_talk';   -- all back
```

This is the safety net described in [Introduction to SQL](../module05/sql-intro.md): when you're about to run a risky `UPDATE` or `DELETE`, start with `BEGIN`, check the result, and only then `COMMIT`.

## Savepoints

A savepoint lets you undo part of a transaction:

```sql
BEGIN;

UPDATE items SET status = 'withdrawn' WHERE item_id = 20;
SAVEPOINT after_first;

UPDATE items SET status = 'withdrawn' WHERE item_id = 21;   -- wrong item
ROLLBACK TO after_first;                                    -- undo just this one

UPDATE items SET status = 'withdrawn' WHERE item_id = 22;
COMMIT;                                                     -- items 20 and 22 are withdrawn; 21 is untouched
```

## When something fails

In PostgreSQL, once any statement in a transaction fails, the **whole transaction is aborted**. Every later statement is refused until you end it:

```sql
BEGIN;
UPDATE items SET cost = 25.00 WHERE item_id = 1;
UPDATE items SET cost = -5   WHERE item_id = 2;   -- violates CHECK (cost >= 0)
-- ERROR:  new row for relation "items" violates check constraint "items_cost_check"
UPDATE items SET cost = 30.00 WHERE item_id = 3;
-- ERROR:  current transaction is aborted, commands ignored until end of transaction block
ROLLBACK;
```

That's atomicity at work: the first `UPDATE` is undone too. Even if you type `COMMIT`, PostgreSQL performs a rollback.

## Autocommit: transactions you didn't know you had

Without `BEGIN`, PostgreSQL runs **each statement as its own transaction** and commits it immediately. This is called **autocommit**, and it's the default in psql and DBeaver.

**DBeaver** shows the mode in its main toolbar: **Auto** (autocommit) or **Manual** (you must commit). In manual mode, DBeaver shows **Commit** and **Rollback** buttons, and your changes are invisible to other connections, and lost if you close DBeaver, until you commit.

```{tip}
**For Exercise 5:** to demonstrate `COMMIT` and `ROLLBACK`, write `BEGIN;` explicitly and run your statements in DBeaver's script mode (Alt+X), or switch the toolbar to **Manual** commit mode. Take screenshots showing the data *before*, *during* (inside the transaction), and *after* a `ROLLBACK`, and the same for a `COMMIT`, then explain what each shows.
```

## Isolation: when transactions overlap

Many people use the database at once. **Isolation levels** control what one transaction can see of another's work:

| Level | Prevents | PostgreSQL notes |
|---|---|---|
| Read Uncommitted | Nothing | In PostgreSQL, behaves exactly like Read Committed |
| **Read Committed** (default) | Dirty reads | Each statement sees data committed before *that statement* started |
| Repeatable Read | + non-repeatable reads, phantoms | The whole transaction sees one snapshot |
| Serializable | + all anomalies | As if transactions ran one at a time; may fail with an error you must retry |

The anomalies:

- **Dirty read**: seeing another transaction's changes before it commits. PostgreSQL never allows this.
- **Non-repeatable read**: reading the same row twice in one transaction and getting different values, because someone committed in between.
- **Phantom read**: running the same query twice and getting new rows the second time.

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM loans WHERE returned_at IS NULL;
-- ...even if other sessions check items out now, this transaction keeps seeing the same snapshot
SELECT count(*) FROM loans WHERE returned_at IS NULL;
COMMIT;
```

For reports that run several queries and must agree with each other, `REPEATABLE READ` is a good choice. For ordinary work, the default is fine.

## Locks and deadlocks

When a transaction updates a row, it **locks** that row until it commits or rolls back. Another transaction that wants to update the same row waits.

A **deadlock** happens when two transactions each wait for the other:

| Time | Session A | Session B |
|---|---|---|
| 1 | `BEGIN; UPDATE items SET status='on_loan' WHERE item_id = 1;` (locks item 1) | |
| 2 | | `BEGIN; UPDATE items SET status='on_loan' WHERE item_id = 2;` (locks item 2) |
| 3 | `UPDATE items ... WHERE item_id = 2;` waits for B | |
| 4 | | `UPDATE items ... WHERE item_id = 1;` waits for A: **deadlock** |

PostgreSQL detects this within about a second and cancels one of the transactions with `ERROR: deadlock detected`. The other proceeds.

**Prevention:** have every transaction lock rows in the same order (for example, always by ascending `item_id`), and keep transactions short.

## Who controls the transaction?

A transaction belongs to whoever started it: your SQL script, DBeaver, or your Python program. Functions and triggers run *inside* that transaction and must not try to end it. See the "Mistake 2" section in [Triggers](triggers.md): a `COMMIT` inside a procedure called by a trigger causes `invalid transaction termination`.

## Practice

1. In one transaction, renew loan 500 (add 21 days to `due_on`, add 1 to `renewals`), then roll it back. Show that nothing changed.
2. Write a "return an item" transaction: set `returned_at` on the open loan and set the item's status to `'available'`. What should happen if there's no open loan?
3. Open two DBeaver SQL editors in Manual mode. In the first, update a branch's `public_computers` without committing. What does the second editor see? What happens if the second tries to update the same row?

```{admonition} Data & Society
:class: seealso
Atomicity protects people as well as data. A half-finished checkout could leave a patron with an item the system says they don't have, which can later turn into a "lost item" charge or a blocked card. When a system's records are wrong, the person on the other side of the desk usually pays for it.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI-written scripts often run each statement on its own, so a failure halfway leaves the data half-changed.

**What you need to know to check them.** Atomicity: which statements must succeed or fail together.

**Try it.** Ask an AI for SQL that records a fine payment and unblocks the patron's card. Are both changes inside one transaction? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [Transactions (tutorial)](https://www.postgresql.org/docs/current/tutorial-transactions.html), [Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html), [Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html)
- Rob & Coronel, *Database Systems*, Chapter 10, "Transaction Management and Concurrency Control" (on Canvas)

---

**Next:** [Stored Procedures and Functions](stored-procedures.md)
