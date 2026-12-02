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
