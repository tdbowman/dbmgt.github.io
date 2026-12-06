# The Relational Model

## Where it came from

In 1970, Edgar F. Codd, a mathematician at IBM, published "A Relational Model of Data for Large Shared Data Banks." At the time, programs found data by following pointers through complicated file structures. If the structure changed, the programs broke. Codd's idea was to store data in simple **tables** and let people ask for what they want by describing it, leaving the system to work out how to find it.

More than fifty years later, that idea still runs most of the world's data: banks, airlines, hospitals, Canvas, and nearly every library catalog. PostgreSQL, Oracle, SQL Server, MySQL, and SQLite are all relational database management systems (RDBMSs).

## Tables, rows, and columns

A **relation** is what most people call a **table**: rows and columns of data about one kind of thing. Here's part of PLPL's `branches` table:

| branch_id | name | neighborhood_id | opened_on | public_computers |
|---:|---|---:|---|---:|
| 1 | Central Library | 1 | 1962-09-15 | 60 |
| 2 | Northfield Branch | 2 | 1998-04-11 | 16 |
| 3 | Riverbend Branch | 3 | 1974-06-01 | 18 |
| 6 | Southside Branch | 6 | 1969-11-08 | 26 |

- Each **row** (formally, a **tuple**) describes one branch.
- Each **column** (an **attribute**) is one property every branch has.
- Each column has a **domain**: the set of values allowed in it. `public_computers` holds non-negative whole numbers; `opened_on` holds dates.

| Everyday term | Formal term | In PLPL |
|---|---|---|
| Table | Relation | `branches` |
| Row, record | Tuple | Southside Branch's row |
| Column, field | Attribute | `public_computers` |
| Column's type and rules | Domain | `SMALLINT`, `CHECK (public_computers >= 0)` |
| Number of columns | Degree | `branches` has degree 6 |
| Number of rows | Cardinality | `branches` has cardinality 6 |

## Properties of a relation

A table is a proper relation only if:

1. **Every row is unique.** No two rows are identical; a **primary key** guarantees it (next chapter).
2. **Order doesn't matter.** Rows and columns have no meaningful order. If you need an order, ask for it with `ORDER BY`.
3. **Every cell holds one value.** No lists like `"Fiction; Mystery; Poetry"` in a single cell. That's the rule behind First Normal Form (Module 4).
4. **Every column has a unique name**, and every value in a column comes from that column's domain.

A spreadsheet looks like a table but follows none of these rules: it can have duplicate rows, meaningful row order, merged cells, lists in a cell, and a column that's numbers in some rows and notes in others. That freedom is exactly why spreadsheets break down as data grows.

## One fact, one place

The relational model's central design idea is that each fact is stored **once**, in the table it belongs to, and tables are connected by **keys**.

A loan doesn't copy the patron's name or the book's title. It stores ids that point to them:

**loans**

| loan_id | item_id | patron_id | checked_out_at |
|---:|---:|---:|---|
| 1 | 1011 | 2976 | 2024-01-02 10:00 |
| 2 | 1601 | 3067 | 2024-01-02 10:08 |

`patron_id` points to a row in `patrons`; `item_id` points to a row in `items`, which in turn points to `titles` and `branches`. If a patron changes their name, it changes in one row, and every loan reflects it immediately. Copying the name into each loan would mean updating hundreds of rows, and missing one leaves the database contradicting itself.

This is what makes relational databases trustworthy, and it's why you'll spend Modules 3 and 4 learning to design tables this way.

## Schema vs. instance

- The **schema** is the structure: table names, columns, types, keys, and rules. It changes rarely. ([`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql) is PLPL's schema.)
- An **instance** (or *state*) is the data in the tables at a given moment. It changes constantly: every checkout changes the instance.

## Missing values: `NULL`

Sometimes a value is unknown or doesn't apply: a loan that hasn't been returned has no `returned_at`; a patron may not give an email. The relational model represents this with **`NULL`**, a marker meaning *no value here*.

`NULL` is not zero and not an empty string. Comparisons with `NULL` are neither true nor false but **unknown**, which surprises everyone at first: `NULL = NULL` isn't true. You'll learn to handle it with `IS NULL` in Module 5.

## Operations on relations

Codd defined a small set of operations (**relational algebra**) that take tables in and produce tables out. SQL is built on them:

| Operation | What it does | In SQL |
|---|---|---|
| **Selection** (σ) | Keep only rows that meet a condition | `WHERE public_computers > 20` |
| **Projection** (π) | Keep only some columns | `SELECT name, opened_on` |
| **Join** (⋈) | Combine rows from two tables that match | `JOIN branches ON ...` |
| **Union, intersection, difference** | Combine or compare two results | `UNION`, `INTERSECT`, `EXCEPT` |

Because every operation returns a table, you can feed one result into the next. That's why SQL queries can be built up in layers.

## Why relational databases still matter

- **Integrity**: keys and constraints let the database itself refuse bad data.
- **Flexibility**: you can ask questions nobody planned for, because the data isn't locked into one program's structure.
- **Independence**: you can add an index or reorganize storage without changing the queries.
- **Concurrency and safety**: many people can work at once, and transactions keep changes all-or-nothing (Module 8).
- **A shared language**: SQL works, with small differences, across nearly every relational product.

Other kinds of databases (document, graph, vector) solve problems relational databases handle poorly; you'll meet them in Module 12. But most of the world's important data, including nearly every library's, still lives in tables.

```{admonition} AI check
:class: tip
**What AI tools do here.** Asked to "make a table for library loans," an AI will produce one quickly, often repeating titles and patron names in every row.

**What you need to know to check them.** One fact, one place. A design that repeats facts will eventually disagree with itself.

**Try it.** Ask an AI to design a table for library loans. Does it store the title or the patron's name in the loans table? What goes wrong when a title is corrected? (Not for graded work; see the course's AI Use Policy.)
```

## Check your understanding

1. In PLPL's `items` table, what is a tuple? An attribute? What's the domain of `status`?
2. Give two reasons a library catalog in a spreadsheet would break down as the collection grows.
3. Why does `loans` store `patron_id` instead of the patron's name?
4. What's the difference between a schema and an instance? Which one does a checkout change?

```{admonition} Data & Society
:class: seealso
"Every cell holds one value" sounds like a technical rule, but it forces decisions about people. Does a patron have *one* phone number? *One* home neighborhood? *One* preferred language? Whenever a design assumes one value, ask who has more than one, and whether the design should store them in a separate table instead.
```

## Optional Readings

- Codd, E. F. (1970). A relational model of data for large shared data banks. *Communications of the ACM, 13*(6), 377–387. (The original paper, which is surprisingly readable.)
- Watt, A. (2014). *Database design* (2nd ed.), Chapter 7, "The Relational Data Model." BCcampus. [Free online](https://opentextbc.ca/dbdesign01/chapter/chapter-7-the-relational-data-model/)
- Rob & Coronel, *Database Systems*, Chapter 3, "The Relational Database Model" (on Canvas)
- Silberschatz, Korth, & Sudarshan, *Database System Concepts* (7th ed.), Chapter 2 (on Canvas)

---

**Next:** [Keys and Constraints](keys-constraints.md)
