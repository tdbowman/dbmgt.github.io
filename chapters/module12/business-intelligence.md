# Business Intelligence and Data Warehousing

## What is business intelligence?

**Business intelligence (BI)** is the practice of turning an organization's data into information people can act on: reports, dashboards, and analyses that answer questions like *Is circulation growing? Which branches need more computers? Did going fine-free bring patrons back?*

"Business" is a historical term. Libraries, hospitals, schools, and governments do BI too; libraries often call it *assessment* or *data-driven decision-making*.

## OLTP vs. OLAP

The PLPL database you've used all semester is built for **running** the library: recording each checkout, return, and hold as it happens. Reports have different needs.

| | **OLTP** (online transaction processing) | **OLAP** (online analytical processing) |
|---|---|---|
| Purpose | Run daily operations | Analyze and report |
| Typical query | "Check out item 12 to patron 42" | "Loans per branch per quarter, 2024–2026" |
| Rows touched | A few, by key | Millions, scanned and summarized |
| Writes | Constant, small | Periodic bulk loads |
| Design | Normalized (3NF): no redundancy | Denormalized (star schema): fast to summarize |
| Users | Staff, patrons, applications | Analysts, managers, boards |
| Example | `library` schema | A data warehouse |

Running heavy reports directly on the OLTP database slows down the people checking out books. So organizations copy data into a separate **data warehouse** designed for analysis.

## Data warehouses

A **data warehouse** is a database built for analysis. It's:

- **integrated**: data from many sources (the catalog, the computer-booking system, door counters, program sign-ups) combined in one place, with consistent names and codes;
- **historical**: it keeps years of history, even after the operational system has moved on or deleted details;
- **subject-oriented**: organized around topics like *circulation* or *programs*, not around applications;
- **read-mostly**: loaded in batches, then queried.

A **data lake** is a looser cousin: raw files of all kinds (CSV, JSON, logs, images) stored cheaply, to be structured later. Many organizations use both.

## ETL: Extract, Transform, Load

Data moves from operational systems into the warehouse through **ETL**:

1. **Extract**: read the data from its sources.
2. **Transform**: clean it, make codes consistent, join and reshape it, compute values like "days on loan." The techniques from [Loading, Cleaning, and Exporting Data](../module04/loading-data.md) are ETL techniques.
3. **Load**: insert it into the warehouse, usually on a schedule (nightly, hourly).

Modern cloud warehouses often do **ELT** instead: load raw data first, then transform it inside the warehouse with SQL.

## Dimensional modeling: the star schema

Warehouses are usually organized as a **star schema**:

- A **fact table** in the center records events or measurements: one row per loan, with numeric **measures** (days on loan, renewals) and foreign keys to dimensions.
- **Dimension tables** around it describe the context: *when* (date), *where* (branch), *what* (title). They're deliberately denormalized: a branch row includes its neighborhood's name and income, so reports don't need extra joins.

```{mermaid}
erDiagram
    DIM_DATE   ||--o{ FACT_LOANS : "when"
    DIM_BRANCH ||--o{ FACT_LOANS : "where"
    DIM_TITLE  ||--o{ FACT_LOANS : "what"
    FACT_LOANS {
        int loan_id
        int date_key
        int branch_key
        int title_key
        int loan_days
        bool returned_late
        int renewals
    }
```

A **snowflake schema** normalizes the dimensions (e.g., a separate `dim_neighborhood`). It saves a little space but needs more joins; star schemas are more common.

## Building a small warehouse from PLPL

Let's build a star schema in a new `warehouse` schema, filling it from `library` with `INSERT ... SELECT` (a small ETL job).

```sql
CREATE SCHEMA IF NOT EXISTS warehouse;
SET search_path TO warehouse, library;

-- Date dimension: one row per calendar day, with handy attributes precomputed
CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,          -- e.g. 20261130
    full_date    DATE NOT NULL UNIQUE,
    year         SMALLINT,
    quarter      SMALLINT,
    month        SMALLINT,
    month_name   TEXT,
    day_of_week  TEXT,
    is_weekend   BOOLEAN
);

INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int,
       d,
       extract(year FROM d),
       extract(quarter FROM d),
       extract(month FROM d),
       to_char(d, 'FMMonth'),
       to_char(d, 'FMDay'),
       extract(isodow FROM d) >= 6
FROM generate_series(DATE '2024-01-01', DATE '2026-12-31', INTERVAL '1 day') AS d;

-- Branch dimension, denormalized with neighborhood attributes
CREATE TABLE dim_branch (
    branch_key            INTEGER PRIMARY KEY,
    branch_name           TEXT,
    neighborhood          TEXT,
    median_income         NUMERIC,
    pct_no_home_internet  NUMERIC
);

INSERT INTO dim_branch
SELECT b.branch_id, b.name, n.name, n.median_household_income, n.pct_no_home_internet
FROM library.branches AS b
JOIN library.neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id;

-- Title dimension
CREATE TABLE dim_title (
    title_key      INTEGER PRIMARY KEY,
    title          TEXT,
    format         TEXT,
    audience       TEXT,
    language_code  TEXT
);

INSERT INTO dim_title
SELECT title_id, title, format, audience, language_code
FROM library.titles;

-- Fact table: one row per loan, with measures computed during the load
CREATE TABLE fact_loans (
    loan_id        INTEGER PRIMARY KEY,
    date_key       INTEGER NOT NULL REFERENCES dim_date,
    branch_key     INTEGER NOT NULL REFERENCES dim_branch,
    title_key      INTEGER NOT NULL REFERENCES dim_title,
    loan_days      INTEGER,                    -- NULL while still out
    returned_late  BOOLEAN,
    renewals       SMALLINT
);

INSERT INTO fact_loans
SELECT l.loan_id,
       to_char(l.checked_out_at, 'YYYYMMDD')::int,
       l.checkout_branch_id,
       i.title_id,
       l.returned_at::date - l.checked_out_at::date,
       l.returned_at::date > l.due_on,
       l.renewals
FROM library.loans AS l
JOIN library.items AS i ON i.item_id = l.item_id;
```

## OLAP queries

Analytical queries join the fact table to whichever dimensions the question needs, then group.

### Trends over time, with subtotals

`ROLLUP` adds a subtotal for each year and a grand total:

```sql
SELECT d.year, d.quarter, count(*) AS loans
FROM fact_loans AS f
JOIN dim_date AS d ON d.date_key = f.date_key
GROUP BY ROLLUP (d.year, d.quarter)
ORDER BY d.year, d.quarter;
```

### Slicing and dicing

**Slice**: fix one dimension (only DVDs). **Dice**: select a sub-cube (DVDs and audiobooks, at two branches). **Drill down**: from year to quarter to month. **Roll up**: the reverse.

```sql
-- Slice: late-return rate by branch, DVDs only
SELECT b.branch_name,
       round(100.0 * count(*) FILTER (WHERE f.returned_late) / count(*), 1) AS pct_late
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_title  AS t ON t.title_key  = f.title_key
WHERE t.format = 'dvd'
GROUP BY b.branch_name
ORDER BY pct_late DESC;
```

### Every combination with `CUBE`

`CUBE` computes subtotals for **every combination** of the grouped columns, which is what a pivot table shows:

```sql
SELECT b.branch_name, t.format, count(*) AS loans
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_title  AS t ON t.title_key  = f.title_key
GROUP BY CUBE (b.branch_name, t.format)
ORDER BY b.branch_name NULLS LAST, t.format NULLS LAST;
```

### Questions the dimensions make easy

Because `dim_branch` carries neighborhood attributes, an equity question needs no extra joins:

```sql
SELECT CASE WHEN b.median_income < 60000 THEN 'lower-income' ELSE 'higher-income' END AS area,
       d.year,
       count(*) AS loans
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_date   AS d ON d.date_key   = f.date_key
GROUP BY area, d.year
ORDER BY area, d.year;
```

## BI tools and dashboards

Few people read SQL output. BI tools connect to a warehouse and turn queries into charts and interactive dashboards:

| Tool | Notes |
|---|---|
| **Power BI** (Microsoft), **Tableau** (Salesforce), **Looker** (Google) | Commercial leaders |
| **Metabase**, **Apache Superset** | Open-source; both connect to PostgreSQL |
| **Excel / Google Sheets** pivot tables | Still the most widely used BI tool of all |
| **Python** (pandas, matplotlib, Plotly) and **R** | For analysts who code; see Module 10 |

A good dashboard answers a few specific questions for a specific audience, shows comparisons and trends rather than raw counts, and states where its data came from and when it was last refreshed. The advice in [Writing Technical Reports](../../appendices/technical-reports.md) applies to dashboards too.

## Practice

1. Add a `dim_patron_area` dimension (neighborhood name, income band) and a `patron_area_key` to `fact_loans`. What privacy questions does that raise? (See Module 14.)
2. Build `fact_computer_sessions` with `dim_date` and `dim_branch`. Which branch has the highest average session length on weekends?
3. For more practice, build a star schema for the **coffee shop** dataset (`data/coffee_shop_data.csv`): what's the fact, and what are the dimensions?

```{admonition} Data & Society
:class: seealso
Dashboards shape decisions, and what's easy to measure gets managed. A circulation dashboard counts checkouts, but not the patron who spent three hours at a public computer applying for jobs, or the ESL learner who never borrows a book. Before trusting a dashboard, ask what it *doesn't* measure, and whose use of the library that leaves out.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** BI tools now let anyone "ask the data" in plain English and get a chart back.

**What you need to know to check them.** Facts, dimensions, and what a measure actually counts. A fluent answer can compare months with missing data or branches that were closed.

**Try it.** Ask an AI whether circulation is growing, using a monthly loans summary. Does its answer account for months or branches with no data? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3rd ed.). Wiley.
- PostgreSQL Documentation: [GROUPING SETS, CUBE, and ROLLUP](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUPING-SETS)
- Rob & Coronel, *Database Systems*, Chapter 13, "Business Intelligence and Data Warehouses" (on Canvas)
