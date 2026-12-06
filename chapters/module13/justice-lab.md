# Justice Lab: Auditing the Prairie Lakes Public Library

In this lab you're an analyst for the PLPL Board of Trustees. A trustee has asked a simple question: **"Does our library serve every neighborhood equally well?"** You'll answer it with SQL, using everything from joins and aggregates (Module 7) to window functions, `FILTER`, and CTEs.

There are six investigations. Each gives you a starting query, the result it produces, and questions to think through. The questions matter more than the queries: data can show a pattern, but deciding what it means, and what to do about it, takes judgment.

```sql
SET search_path TO library;
```

```{important}
**A note on what this data can and can't tell you.** PLPL's data is synthetic, but it was built to behave like real library data, and real library systems have found patterns like these. Even so, every result below shows a **pattern**, not a **cause**. Neighborhoods differ in many ways at once: income, internet access, distance to a branch, age, language, work schedules. Part of your job is to say what else could explain what you see.
```

## Investigation 1: Is the collection shared fairly?

A library's collection is its core resource. Where is it?

```sql
SELECT n.name                    AS neighborhood,
       n.median_household_income AS median_income,
       (SELECT count(*) FROM patrons AS p WHERE p.neighborhood_id = n.neighborhood_id) AS patrons,
       count(i.item_id)          AS local_items,
       round(count(i.item_id)::numeric
             / (SELECT count(*) FROM patrons AS p WHERE p.neighborhood_id = n.neighborhood_id), 2)
                                 AS items_per_patron
FROM neighborhoods AS n
LEFT JOIN branches AS b ON b.neighborhood_id = n.neighborhood_id
LEFT JOIN items    AS i ON i.branch_id = b.branch_id
GROUP BY n.neighborhood_id
ORDER BY n.median_household_income DESC;
```

| neighborhood | median_income | patrons | local_items | items_per_patron |
|---|---:|---:|---:|---:|
| Northfield | 138,500 | 509 | 448 | 0.88 |
| Old Town | 112,000 | 321 | 934 | 2.91 |
| Harbor Heights | 96,100 | 327 | 0 | 0.00 |
| Westlake | 83,600 | 476 | 275 | 0.58 |
| Riverbend | 71,200 | 582 | 259 | 0.45 |
| Cedar Park | 52,300 | 471 | 0 | 0.00 |
| Eastgate | 41,900 | 669 | 153 | 0.23 |
| Southside | 38,700 | 645 | 151 | 0.23 |

**Think about it**

1. Why does this query use `LEFT JOIN`? What would happen to Harbor Heights and Cedar Park with an inner join, and why would that be dangerous in a report?
2. Old Town has the Central Library, which serves the whole city. Is it fair to count its items as Old Town's? How would you change the query to leave Central out?
3. Two neighborhoods have **no branch**. Which one is more worrying, and why? (Look at income *and* at the next investigations.)
4. We divided by *patrons*, not by *residents*. Why might that make lower-income neighborhoods look better served than they are? (Hint: who doesn't get a library card in the first place?)

## Investigation 2: Who waits longest?

A small collection means longer waits for popular titles. Let's measure hold wait times by the branch where patrons pick them up.

```sql
SELECT b.name                    AS branch,
       n.median_household_income AS median_income,
       round(avg(EXTRACT(epoch FROM h.filled_at - h.placed_at) / 86400)::numeric, 1) AS avg_wait_days
FROM holds AS h
JOIN branches      AS b ON b.branch_id = h.pickup_branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
WHERE h.filled_at IS NOT NULL
GROUP BY b.name, n.median_household_income
ORDER BY avg_wait_days DESC;
```

| branch | median_income | avg_wait_days |
|---|---:|---:|
| Eastgate Branch | 41,900 | 23.6 |
| Southside Branch | 38,700 | 23.3 |
| Riverbend Branch | 71,200 | 16.1 |
| Westlake Branch | 83,600 | 15.4 |
| Northfield Branch | 138,500 | 11.7 |
| Central Library | 112,000 | 9.4 |

PostgreSQL can measure how closely two columns move together with `corr()`, the correlation coefficient (from −1 to 1):

```sql
SELECT round(corr(avg_wait, income)::numeric, 2) AS r
FROM (
    SELECT avg(EXTRACT(epoch FROM h.filled_at - h.placed_at) / 86400) AS avg_wait,
           n.median_household_income::float                         AS income
    FROM holds AS h
    JOIN branches      AS b ON b.branch_id = h.pickup_branch_id
    JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
    WHERE h.filled_at IS NOT NULL
    GROUP BY b.branch_id, n.median_household_income
) AS per_branch;
-- r = -0.92: the lower the income, the longer the wait
```

**Think about it**

5. Patrons at Eastgate and Southside wait about two and a half times as long as patrons at the Central Library. In practical terms, what does a three-week wait mean for a student who needs a book for an assignment due in two weeks?
6. A correlation of −0.92 across only **six** branches sounds strong. Why should you be cautious about it?
7. `holds` also has `cancelled_at`. Do patrons at some branches give up waiting more often? Write the query.

## Investigation 3: Who was locked out by fines?

Before July 1, 2025, PLPL blocked any card with $10 or more in unpaid fines. All unpaid fines were waived that day, so today's data shows no one blocked. To see who *was* blocked, reconstruct what each patron owed on **June 30, 2025**: fines assessed by then and not yet paid by then.

```sql
WITH owed AS (
    SELECT l.patron_id, sum(f.amount) AS owed
    FROM fines AS f
    JOIN loans AS l ON l.loan_id = f.loan_id
    WHERE f.assessed_on <= DATE '2025-06-30'
      AND (f.paid_on IS NULL OR f.paid_on > DATE '2025-06-30')
    GROUP BY l.patron_id
)
SELECT n.name                    AS neighborhood,
       n.median_household_income AS median_income,
       count(*)                                         AS patrons,
       count(*) FILTER (WHERE o.owed >= 10)             AS blocked,
       round(100.0 * count(*) FILTER (WHERE o.owed >= 10) / count(*), 1) AS pct_blocked
FROM patrons AS p
JOIN neighborhoods AS n ON n.neighborhood_id = p.neighborhood_id
LEFT JOIN owed     AS o ON o.patron_id = p.patron_id
WHERE p.registered_on <= DATE '2025-06-30'
GROUP BY n.name, n.median_household_income
ORDER BY n.median_household_income;
```

| neighborhood | median_income | patrons | blocked | pct_blocked |
|---|---:|---:|---:|---:|
| Southside | 38,700 | 589 | 30 | 5.1 |
| Eastgate | 41,900 | 628 | 45 | 7.2 |
| Cedar Park | 52,300 | 442 | 27 | 6.1 |
| Riverbend | 71,200 | 542 | 9 | 1.7 |
| Westlake | 83,600 | 442 | 3 | 0.7 |
| Harbor Heights | 96,100 | 297 | 4 | 1.3 |
| Old Town | 112,000 | 294 | 4 | 1.4 |
| Northfield | 138,500 | 474 | 9 | 1.9 |

Patrons in the three lower-income neighborhoods were roughly **four times as likely** to be blocked as patrons elsewhere. (In 2019, Chicago Public Library found that about 30% of South Side residents had hit its $10 limit, a far starker version of the same pattern.)

Did going fine-free change anything? Compare average loans per month in the year before and the year after:

```sql
WITH tagged AS (
    SELECT l.checked_out_at,
           CASE WHEN n.median_household_income < 60000
                THEN 'lower-income' ELSE 'higher-income' END AS income_group
    FROM loans AS l
    JOIN patrons       AS p ON p.patron_id = l.patron_id
    JOIN neighborhoods AS n ON n.neighborhood_id = p.neighborhood_id
)
SELECT income_group,
       round(count(*) FILTER (WHERE checked_out_at >= DATE '2024-07-01'
                                AND checked_out_at <  DATE '2025-07-01') / 12.0) AS per_month_year_before,
       round(count(*) FILTER (WHERE checked_out_at >= DATE '2025-07-01'
                                AND checked_out_at <  DATE '2026-07-01') / 12.0) AS per_month_year_after
FROM tagged
GROUP BY income_group;
```

| income_group | per_month_year_before | per_month_year_after |
|---|---:|---:|
| higher-income | 802 | 1043 |
| lower-income | 590 | 1047 |

**Think about it**

8. Borrowing rose in **both** groups after July 2025: about 30% for higher-income neighborhoods and 77% for lower-income ones. Why can't you credit the whole increase to going fine-free? What else changed over time? (Hint: look at `items.acquired_on` and `patrons.registered_on`.)
9. Using the higher-income group as a rough comparison, what's a fairer estimate of the effect of going fine-free? This comparison is called a *difference-in-differences*.
10. Our "blocked" query assumes patrons were blocked at exactly $10. Real systems often have grace periods or staff overrides. How would that change your confidence in the numbers?

## Investigation 4: The digital divide at the library

Where fewer homes have internet, how hard do the library's public computers work?

```sql
SELECT n.name                 AS neighborhood,
       n.pct_no_home_internet,
       b.public_computers,
       count(*)                                         AS sessions,
       round(count(*)::numeric / b.public_computers)    AS sessions_per_computer,
       round(avg(s.minutes))                            AS avg_minutes
FROM computer_sessions AS s
JOIN branches      AS b ON b.branch_id = s.branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
GROUP BY n.name, n.pct_no_home_internet, b.public_computers
ORDER BY n.pct_no_home_internet;
```

| neighborhood | pct_no_home_internet | public_computers | sessions | sessions_per_computer | avg_minutes |
|---|---:|---:|---:|---:|---:|
| Northfield | 3.1 | 16 | 1901 | 119 | 57 |
| Old Town | 4.5 | 60 | 11332 | 189 | 59 |
| Westlake | 8.9 | 14 | 2632 | 188 | 63 |
| Riverbend | 11.8 | 18 | 4983 | 277 | 66 |
| Eastgate | 27.4 | 24 | 10112 | 421 | 82 |
| Southside | 31.2 | 26 | 13531 | 520 | 86 |

Each computer at Southside handles more than **four times** as many sessions as one at Northfield, and the sessions are half again as long.

Now look at what each branch offers:

```sql
SELECT pr.category,
       round(avg(pr.attendance) FILTER (WHERE n.median_household_income <  60000)) AS lower_income_branches,
       round(avg(pr.attendance) FILTER (WHERE n.median_household_income >= 60000)) AS higher_income_branches
FROM programs AS pr
JOIN branches      AS b ON b.branch_id = pr.branch_id
JOIN neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id
GROUP BY pr.category
ORDER BY pr.category;
```

**Think about it**

11. If you had budget for 20 new public computers, how would you use these numbers to decide where they go? What *else* would you want to know?
12. 22% of sessions are guest passes (`patron_id IS NULL`). Who might use a guest pass instead of a library card? What do we lose by not knowing who they are, and what do they gain?
13. Digital skills, ESL, and job-help programs run only at lower-income branches, and they draw the biggest crowds. Is it a problem that *higher*-income branches don't offer them? Why or why not?

## Investigation 5: Who fits the schema?

PLPL's patron table allows one-part names and accented letters. Many systems don't. How many PLPL patrons would a "simple" rule, *two words made only of the letters A–Z*, have rejected?

```sql
SELECT count(*) AS patrons,
       count(*) FILTER (WHERE given_name IS NULL OR family_name IS NULL)  AS missing_a_name_part,
       count(*) FILTER (WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$')    AS fails_simple_rule,
       round(100.0 * count(*) FILTER (WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$') / count(*), 1)
                                                                          AS pct_fails
FROM patrons;
```

| patrons | missing_a_name_part | fails_simple_rule | pct_fails |
|---:|---:|---:|---:|
| 4000 | 77 | 1649 | 41.2 |

```sql
-- Who are they?
SELECT display_name
FROM patrons
WHERE display_name !~ '^[A-Za-z]+ [A-Za-z]+$'
LIMIT 20;
```

**Think about it**

14. Four in ten patrons would have been rejected or forced to misspell their own names. Which names fail, and why? (José, Ana Lucía, van der Berg, Hernández López, St. John, O'Brien...)
15. Rewrite the rule so it accepts every real name in the table. Is *any* rule safe? What would you check instead?
16. The schema has no `gender` or `race` column. Write a short argument for one side: should PLPL add them?

## Investigation 6: Changing a harmful label

The subject heading `Immigration` is attached to 60 titles. Suppose a community group asks PLPL to replace an outdated heading with one they consider more accurate and respectful, as the Library of Congress did with "Illegal aliens" in 2021. In a normalized design, the change is one row:

```sql
BEGIN;

UPDATE subjects
SET heading = 'Immigration and emigration'
WHERE heading = 'Immigration';

-- Every linked title now shows the new heading
SELECT t.title, s.heading
FROM title_subjects AS ts
JOIN titles   AS t ON t.title_id = ts.title_id
JOIN subjects AS s ON s.subject_id = ts.subject_id
WHERE s.heading = 'Immigration and emigration'
LIMIT 5;

ROLLBACK;   -- undo, since this is only a demonstration
```

**Think about it**

17. Imagine a design where the heading text was copied into a `subjects` text column on every title. How many rows would you have to change, and what could go wrong?
18. Should the old heading be kept anywhere, so that patrons searching with the old term still find the books? How would you design that? (Hint: libraries call these *see references*.)
19. Who should get to decide what a subject heading says?

## Your deliverable

Write a **one-page memo to the PLPL Board** answering the trustee's question, "Does our library serve every neighborhood equally well?"

- Lead with your answer in two or three sentences.
- Support it with **three findings**, each anchored to a number from your queries (percentages and ratios, not raw counts; see [Writing Technical Reports](../../appendices/technical-reports.md)).
- State at least **one limitation** of the data.
- Make **two recommendations**, and say what data PLPL should collect, or stop collecting, to track progress.
- Put your SQL in an appendix.

```{admonition} Data & Society
:class: seealso
Notice what made this lab possible: PLPL records neighborhoods, keeps fine history, and logs computer sessions. Every one of those choices also has privacy costs (Module 14). Equity analysis needs data; privacy asks us to collect less. Holding both values at once, and making the trade-off on purpose, is a large part of responsible database work.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** An AI could write every query in this lab.

**What you need to know to check them.** Which comparison is fair, which limitation to state, and what the numbers do and don't show. No tool can decide those for you.

**Try it.** After you write your memo, ask an AI to answer the trustee's question from a single summary number. Compare its answer with your findings. (Not for graded work; see the course's AI Use Policy.)
```

