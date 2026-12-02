:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module07-joins.html
:width: 100%
:label: module07-joins-animation

**Module 7 animation (0:52).** An inner join quietly drops rows with no match; a left join keeps them, and shows who is missing. Pause anytime.
:::

:::{dropdown} Text version of the animation
**Two tables**

- Eight neighborhoods, six branches. Which neighborhood does each branch serve?

**INNER JOIN**

- An INNER JOIN keeps only rows that have a match on both sides. Six rows come back.

**Who's missing?**

- Cedar Park and Harbor Heights have no branch, so they simply vanished. A report built on this query would never mention them.

**LEFT JOIN**

- A LEFT JOIN keeps every row from the left table. Where there's no match, the branch columns come back NULL.

**Find the gaps**

- Add WHERE b.branch_id IS NULL and the query returns exactly the neighborhoods without a library.

**Key idea:** INNER JOIN shows who matched. LEFT JOIN shows who didn't. When the rows with no match are part of the story, use a LEFT JOIN and look closely at the NULLs.
:::
