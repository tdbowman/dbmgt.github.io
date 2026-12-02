:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module07-window-functions.html
:width: 100%
:label: module07-window-functions-animation

**Module 7 animation (0:56).** Window functions add totals, shares, and rankings to every row without collapsing them. Pause anytime.
:::

:::{dropdown} Text version of the animation
**GROUP BY**

- GROUP BY turns 64,000 loans into one row per branch.

**Compared to what?**

- Southside handled 15,188 loans. Is that a lot? A reader can't tell without knowing the total.

**OVER ()**

- A window function calculates across rows without collapsing them. OVER () means the whole result is one window, so every row gets the total.

**Shares**

- Divide by the window total and every branch gets its share: Southside handled 23.7% of all loans, more than any other branch.

**Rankings**

- Put ORDER BY inside OVER to rank rows. Add PARTITION BY to restart the ranking within each group, such as top titles per branch.

**Key idea:** GROUP BY summarizes. Window functions add context to every row. Use OVER () for totals and shares, ORDER BY for rankings and running totals, and PARTITION BY to start over in each group.
:::
