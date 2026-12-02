:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module04-normalization.html
:width: 100%
:label: module04-normalization-animation

**Module 4 animation (1:12).** A wide sign-up table is normalized, step by step, into tables that each store one kind of fact. Pause anytime.
:::

:::{dropdown} Text version of the animation
**The messy table**

- Library card sign-ups, one row per patron. It looks tidy. Let's look closer.

**Problem 1**

- Rosa has two phone numbers in one cell. You can't search, sort, or check them one by one. That breaks First Normal Form: one value per cell.

**Fix 1: 1NF**

- Move phones to their own table: one phone per row, linked to the patron by card number. A patron can now have any number of phones.

**Problem 2**

- The branch address repeats for every patron, and one copy already disagrees. The address depends on the branch, not on the patron.

**Fix 2: 3NF**

- Give branches their own table. Each address is stored once, and patrons simply point to their branch with a foreign key.

**The result**

- Three small tables, each about one thing. Nothing is lost: a join puts the original view back together whenever you need it.

**Key idea:** Normalize so that every fact lives in exactly one place. One value per cell (1NF). Every column depends on the whole key (2NF), and on nothing but the key (3NF).
:::
