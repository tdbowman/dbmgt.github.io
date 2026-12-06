# Module 2: Relational Database Foundations

## Overview

The relational model organizes data into tables connected by keys. This module covers how the model works, the vocabulary you'll use all semester, and the keys and constraints that keep data trustworthy.

## Watch: One Fact, One Place

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module02-keys.html
:width: 100%
:label: module02-keys-animation

**Module 2 animation (1:11).** How keys connect tables so that each fact is stored exactly once. Pause anytime.
:::

:::{dropdown} Text version of the animation
**Rows and ids**

- Each row in loans is one checkout. It doesn't store the patron's name or the book's title, only ids that point to other tables.

**Follow the key**

- patron_id is a foreign key. It points to exactly one row in patrons, where each patron's name is stored once.
- item_id points to items, which records which title each copy is and which branch owns it. Each hop follows a foreign key to a primary key.

**Change one row**

- Mateo asks the library to use his preferred name. One row changes, and every one of his loans reflects it immediately.

**The copy-paste version**

- Now imagine a design that copies the patron's name into every loan instead of storing an id.
- Update two copies and miss the third, and the database contradicts itself. Which name is right? There's no way to tell.

**Key idea:** Store each fact once, and connect tables with keys. Primary keys identify rows; foreign keys point to them. That's what keeps a relational database consistent when things change.
:::

## Learning Objectives

By the end of this module, you will be able to:

- Explain tables, rows, columns, and domains in relational terms
- Identify primary, foreign, candidate, composite, natural, and surrogate keys
- Explain entity, referential, and domain integrity
- Read the PLPL schema and explain how its tables connect

## Topics Covered

1. The relational model
2. Keys
3. Integrity constraints

## Required Reading

Everything you need is in this book:

- [The Relational Model](relational-model.md)
- [Keys and Constraints](keys-constraints.md)

## This Module's Work

```{note}
Due dates are on Canvas. Everything you need for these is in this book; see the [Assignment Guide](../../appendices/assignment-guide.md) for which chapters each one uses.
```

- **Exercise 1** due
- Begin **Exercise 2**: Designing ER Diagrams for PostgreSQL
- **Weekly Discussion**

## Foundations First: AI and This Module

AI tools design tables and pick keys without asking. This module's keys and integrity rules are how you judge what they choose, and who their choices leave out. Each chapter in this module ends with an **AI check**.

## Optional Readings

These offer another explanation or more depth. They're not required.

- Watt, A. (2014). *Database design* (2nd ed.), Chapter 7, "The Relational Data Model." BCcampus. [Free online](https://opentextbc.ca/dbdesign01/chapter/chapter-7-the-relational-data-model/)
- Garcia-Molina, H., Ullman, J. D., & Widom, J. (2008). *Database systems: The complete book*, Chapter 1. (On Canvas.)
- Rob & Coronel, Chapter 3, "The Relational Database Model." (On Canvas.)
- Silberschatz, A., Korth, H. F., & Sudarshan, S. (2020). *Database system concepts* (7th ed.), Chapter 2. (On Canvas.)

---

Begin with [The Relational Model](relational-model.md).
