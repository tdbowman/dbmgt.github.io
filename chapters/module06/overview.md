# Module 6: Creating and Changing Tables

## Overview

This module covers Data Definition Language: choosing data types, generating ids with identity columns, writing constraints, and creating, altering, and dropping tables, schemas, and databases.

## Learning Objectives

By the end of this module, you will be able to:

- Choose appropriate PostgreSQL data types, including text for identifiers
- Use GENERATED ALWAYS AS IDENTITY for surrogate keys
- Write NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, CHECK, and DEFAULT constraints
- Choose foreign key ON DELETE actions deliberately
- Write a rerunnable build script

## Topics Covered

1. Data types, identity columns, constraints
2. CREATE, ALTER, DROP, TRUNCATE
3. Databases and schemas

## Required Reading

Everything you need is in this book:

- [DDL Basics](ddl-basics.md)
- [CREATE, ALTER, DROP](create-alter-drop.md)
- [Hands-On: DDL Practice (notebook)](../../notebooks/06-ddl-practice.ipynb)

## This Module's Work

```{note}
Due dates are on Canvas. Everything you need for these is in this book; see the [Assignment Guide](../../appendices/assignment-guide.md) for which chapters each one uses.
```

- Continue **Exercise 4** and **Assignment 1**
- **Weekly Discussion**

## Foundations First: AI and This Module

AI writes `CREATE TABLE` scripts instantly. Data types, constraints, and `ON DELETE` choices are where its defaults need your judgment. Each chapter in this module ends with an **AI check**.

## Optional Readings

These offer another explanation or more depth. They're not required.

- [PostgreSQL: CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html)
- [PostgreSQL: Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html)
- PostgreSQL Tutorial: [ALTER TABLE](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-alter-table/) and [Temporary Tables](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-temporary-table/)
- dev.to. (2023, Aug 6). [Postgres temporary tables: A guide to data manipulation](https://dev.to/0xog_pg/postgres-temporary-tables-a-guide-to-data-manipulation-2c7d)
- EDUCBA. (2023, May 3). [PostgreSQL database vs schema](https://www.educba.com/postgresql-database-vs-schema/)

---

Begin with [DDL Basics](ddl-basics.md).
