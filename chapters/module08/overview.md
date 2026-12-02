# Module 8: Advanced SQL II

## Overview

This module covers the features that make a database fast, safe, and self-maintaining: views and materialized views, indexes and performance tuning with evidence, transactions, stored procedures, triggers, and custom data types. Take it slowly; Exercise 5 and Assignments 1 and 3 depend on it.

## Learning Objectives

By the end of this module, you will be able to:

- Create views and materialized views, and refresh them
- Choose indexes and prove their effect with EXPLAIN ANALYZE
- Rewrite slow queries and partition large tables
- Use BEGIN, COMMIT, ROLLBACK, and savepoints
- Write functions, procedures, and triggers, avoiding the common mistakes
- Create ENUM, DOMAIN, and composite types

## Topics Covered

1. Views, materialized views, and indexes
2. Performance tuning
3. Transactions
4. Stored procedures and functions
5. Triggers
6. Custom data types
7. Practice notebook

## Required Reading

Everything you need is in this book:

- [Views, Materialized Views, and Indexes](views-indexes.md)
- [Performance Tuning: Measure, Change, Measure Again](performance-tuning.md)
- [Transactions](transactions.md)
- [Stored Procedures and Functions](stored-procedures.md)
- [Triggers](triggers.md)
- [Custom Data Types](custom-types.md)
- [Hands-On: Advanced SQL Practice (notebook)](../../notebooks/08-advanced-practice.ipynb)

## This Module's Work

```{note}
Due dates are on Canvas. Everything you need for these is in this book; see the [Assignment Guide](../../appendices/assignment-guide.md) for which chapters each one uses.
```

- **Assignment 1** due
- Continue **Exercise 5**
- **Weekly Discussion**

## Optional Readings

These offer another explanation or more depth. They're not required.

- Rob & Coronel, Chapter 8, "Advanced SQL," and Chapter 10, "Transaction Management and Concurrency Control." (On Canvas.)
- Silberschatz et al., Chapter 5, "Advanced SQL." (On Canvas.)
- Prakash, J. (2023). Indexing in Postgres. *Geek Culture.* (On Canvas.)
- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html)
- Rogov, E. (2023). [*PostgreSQL 14 internals*](https://edu.postgrespro.com/postgresql_internals-14_en.pdf). Postgres Professional. (Advanced.)

---

Begin with [Views, Materialized Views, and Indexes](views-indexes.md).
