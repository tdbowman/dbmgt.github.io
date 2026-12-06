# Module 4: Normalization

## Overview

Normalization removes redundancy so that each fact is stored once. This module covers functional dependencies and the normal forms through 3NF, then shows how to load messy real-world data into a normalized design and export your schema.

## Watch: Taking Apart a Messy Table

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

## Learning Objectives

By the end of this module, you will be able to:

- Identify update, insert, and delete anomalies
- Find functional dependencies
- Normalize tables to 1NF, 2NF, and 3NF
- Load a CSV into a staging table and clean it with SQL
- Populate normalized tables without losing relationships
- Export a schema with no data, and test the export

## Topics Covered

1. Why normalize
2. Normal forms (1NF–3NF, and a look beyond)
3. Loading, cleaning, and exporting data

## Required Reading

Everything you need is in this book:

- [Normalization Basics](normalization-basics.md)
- [Normal Forms](normal-forms.md)
- [Loading, Cleaning, and Exporting Data](loading-data.md)

## This Module's Work

```{note}
Due dates are on Canvas. Everything you need for these is in this book; see the [Assignment Guide](../../appendices/assignment-guide.md) for which chapters each one uses.
```

- **Exercise 3**: Normalization in PostgreSQL
- **Weekly Discussion**

## Foundations First: AI and This Module

AI normalizes tables and writes loading scripts, but it only sees the rows you show it. Functional dependencies come from the world, not the sample. Each chapter in this module ends with an **AI check**.

## Optional Readings

These offer another explanation or more depth. They're not required.

- Watt, Chapter 12, "Normalization." [Free online](https://opentextbc.ca/dbdesign01/chapter/chapter-12-normalization/)
- Rob & Coronel, Chapter 6, "Normalization of Database Tables." (On Canvas.)
- Gomede, E. (2023). Understanding database normalization: From first to sixth normal forms. *Medium.* (On Canvas.)

---

Begin with [Normalization Basics](normalization-basics.md).
