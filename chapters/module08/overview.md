# Module 8: Advanced SQL II

## Overview

This module covers the features that make a database fast, safe, and self-maintaining: views and materialized views, indexes and performance tuning with evidence, transactions, stored procedures, triggers, and custom data types. Take it slowly; Exercise 5 and Assignments 1 and 3 depend on it.

## Watch: All or Nothing

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module08-transactions.html
:width: 100%
:label: module08-transactions-animation

**Module 8 animation (1:14).** A checkout is three changes that must succeed or fail together. Watch a transaction commit, then watch one roll back. Pause anytime.
:::

:::{dropdown} Text version of the animation
**Three changes**

- Checking out a book someone had on hold takes three changes: record the loan, mark the item as out, and fill the hold. All three must happen, or none.

**Step 1**

- BEGIN starts a transaction. The new loan row exists, but only inside this transaction. Nobody else can see it yet.

**Step 2**

- The item is marked as on loan, still inside the same transaction.

**Step 3**

- The patron's hold is marked as filled.

**COMMIT**

- COMMIT makes all three changes permanent and visible to everyone at the same moment.

**What if it fails?**

- Now run it again, but suppose the power fails after step 2. The loan and the item have changed. The hold has not.

**ROLLBACK**

- The transaction never committed, so PostgreSQL undoes all of it: no loan, the item is still available, the hold still waits. Never half done.

**Key idea:** A transaction is all or nothing. BEGIN, make the changes, then COMMIT to keep them all or ROLLBACK to undo them all. Atomicity protects the data, and the patron at the desk.
:::

## Watch: Finding 15 Rows in 44,491

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module08-indexes.html
:width: 100%
:label: module08-indexes-animation

**Module 8 animation (1:11).** Why a sequential scan is slow, how an index helps, and how to prove it with EXPLAIN ANALYZE. Pause anytime.
:::

:::{dropdown} Text version of the animation
**The question**

- Patron 42's public-computer sessions are somewhere in a table of 44,491 rows. Each dot stands for about 90 rows.

**Sequential scan**

- With no index on patron_id, PostgreSQL has to read the table from start to finish, checking every row.
- It read 44,491 rows to keep 15. EXPLAIN ANALYZE shows the evidence: 44,476 rows removed by the filter, 1.88 milliseconds.

**Create an index**

- An index is a sorted lookup list of patron_id values, each pointing to where its rows live, like the index at the back of a book.

**Index scan**

- Now PostgreSQL looks up 42 in the index and jumps straight to those 15 rows. 1.88 milliseconds becomes 0.09: about 20 times faster.

**The trade-off**

- Indexes aren't free. Index the columns your queries filter, join, and sort on, then measure, and report both sides of the trade.

**Key idea:** Indexes trade a little write speed for much faster reads. Add one when a query reads many rows to keep a few, then prove it helped with EXPLAIN ANALYZE, before and after.
:::

## Learning Objectives

By the end of this module, you will be able to:

- Create views and materialized views, and refresh them
- Choose indexes and prove their effect with EXPLAIN ANALYZE
- Rewrite slow queries and partition large tables
- Use BEGIN, COMMIT, ROLLBACK, and savepoints
- Write functions, procedures, and triggers, avoiding the common mistakes
- Create ENUM, DOMAIN, and composite types

## Topics Covered

1. Views, materialized views, and indexes
2. Performance tuning
3. Transactions
4. Stored procedures and functions
5. Triggers
6. Custom data types
7. Practice notebook

## Required Reading

Everything you need is in this book:

- [Views, Materialized Views, and Indexes](views-indexes.md)
- [Performance Tuning: Measure, Change, Measure Again](performance-tuning.md)
- [Transactions](transactions.md)
- [Stored Procedures and Functions](stored-procedures.md)
- [Triggers](triggers.md)
- [Custom Data Types](custom-types.md)
- [Hands-On: Advanced SQL Practice (notebook)](../../notebooks/08-advanced-practice.ipynb)

## This Module's Work

```{note}
Due dates are on Canvas. Everything you need for these is in this book; see the [Assignment Guide](../../appendices/assignment-guide.md) for which chapters each one uses.
```

- **Assignment 1** due
- Continue **Exercise 5**
- **Weekly Discussion**

## Foundations First: AI and This Module

AI recommends indexes, rewrites queries, and writes triggers. `EXPLAIN ANALYZE` and an understanding of transactions are how you prove whether any of it works. Each chapter in this module ends with an **AI check**.

## Optional Readings

These offer another explanation or more depth. They're not required.

- Rob & Coronel, Chapter 8, "Advanced SQL," and Chapter 10, "Transaction Management and Concurrency Control." (On Canvas.)
- Silberschatz et al., Chapter 5, "Advanced SQL." (On Canvas.)
- Prakash, J. (2023). Indexing in Postgres. *Geek Culture.* (On Canvas.)
- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- Rogov, E. (2023). [*PostgreSQL 14 internals*](https://edu.postgrespro.com/postgresql_internals-14_en.pdf). Postgres Professional. (Advanced.)

---

Begin with [Views, Materialized Views, and Indexes](views-indexes.md).
