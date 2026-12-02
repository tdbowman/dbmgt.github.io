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
