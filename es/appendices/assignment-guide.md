# Assignment Guide

Everything you need for each exercise and assignment is in this book. This page tells you where. Full instructions, due dates, and rubrics are on Canvas.

## Exercises

### Exercise 1: Basic PostgreSQL Database Setup
*Install PostgreSQL and DBeaver; create a table, insert rows, select them; write up your experience.*

| You need to... | Read |
|---|---|
| Install PostgreSQL | [Setting Up PostgreSQL](../chapters/module01/setup-postgresql.md) |
| Install DBeaver and connect | [Setting Up DBeaver](../chapters/module01/setup-dbeaver.md) |
| Create a table, insert, select | [Introduction to SQL](../chapters/module05/sql-intro.md) (first sections), [The Course Database](../chapters/module01/course-database.md) |

### Exercise 2: Designing ER Diagrams for PostgreSQL
*Build a crow's-foot ERD for the movies scenario; translate it into a PostgreSQL schema.*

| You need to... | Read |
|---|---|
| Identify entities, attributes, relationships | [ER Modeling](../chapters/module03/er-modeling.md) |
| Draw crow's-foot notation and cardinality | [ER Diagrams and Notation](../chapters/module03/er-diagrams.md) |
| Choose keys and many-to-many junction tables | [Keys and Constraints](../chapters/module02/keys-constraints.md) |
| Choose PostgreSQL data types | [DDL Basics](../chapters/module06/ddl-basics.md) |
| Describe creating a schema | [The Course Database](../chapters/module01/course-database.md) (schemas), [Create, Alter, Drop](../chapters/module06/create-alter-drop.md) |

### Exercise 3: Normalization in PostgreSQL
*Normalize the hospital/therapist data to 3NF; create the tables; load sample rows; export the schema.*

| You need to... | Read |
|---|---|
| Find functional dependencies; reach 3NF | [Normalization Basics](../chapters/module04/normalization-basics.md), [Normal Forms](../chapters/module04/normal-forms.md) |
| Load the CSVs and fill normalized tables | [Loading, Cleaning, and Exporting Data](../chapters/module04/loading-data.md) |
| Export the database with no data | [Loading, Cleaning, and Exporting Data](../chapters/module04/loading-data.md#step-5-export-your-schema-no-data) |

### Exercise 4: SQL Query Writing in PostgreSQL
*Clean and import the Goodreads data; build a 3NF design; CRUD; joins; GROUP BY, ORDER BY, LIMIT.*

| You need to... | Read |
|---|---|
| Fix shifted rows, import with the right types | [Loading, Cleaning, and Exporting Data](../chapters/module04/loading-data.md) |
| `INSERT`, `UPDATE`, `DELETE` | [Introduction to SQL](../chapters/module05/sql-intro.md), [Create, Alter, Drop](../chapters/module06/create-alter-drop.md) |
| `SELECT`, `WHERE`, `ORDER BY`, `LIMIT` | [SELECT Statements](../chapters/module05/select-statements.md) |
| `INNER JOIN`, `LEFT JOIN` | [Joins](../chapters/module07/joins.md) |
| `GROUP BY` and aggregates | [Aggregation](../chapters/module07/aggregation.md) |

### Exercise 5: Advanced Table Operations in PostgreSQL
*Your own dataset (500+ rows); 3NF; indexes with justification; a trigger; a stored procedure; COMMIT and ROLLBACK.*

| You need to... | Read |
|---|---|
| Find, clean, and load your dataset | [Loading, Cleaning, and Exporting Data](../chapters/module04/loading-data.md) |
| Junction tables, PKs, FKs | [Keys and Constraints](../chapters/module02/keys-constraints.md) |
| Choose and justify indexes | [Views, Materialized Views, and Indexes](../chapters/module08/views-indexes.md), [Performance Tuning](../chapters/module08/performance-tuning.md) |
| Write a trigger | [Triggers](../chapters/module08/triggers.md) |
| Write a stored procedure | [Stored Procedures and Functions](../chapters/module08/stored-procedures.md) |
| `BEGIN`, `COMMIT`, `ROLLBACK` | [Transactions](../chapters/module08/transactions.md) |

## Assignments

### Assignment 1: SQL Data Manipulation and Querying
*SF Public Library usage data; 3NF ERD; database; 4+ questions answered with JOINs, operators, and aggregates; optimized; technical report.*

| You need to... | Read |
|---|---|
| Load and clean a large real dataset | [Loading, Cleaning, and Exporting Data](../chapters/module04/loading-data.md) |
| Design to 3NF | Module 3 and Module 4 chapters |
| Joins, aggregates, percentages, trends over time | [Joins](../chapters/module07/joins.md), [Aggregation](../chapters/module07/aggregation.md), [Window Functions](../chapters/module07/window-functions.md) |
| Optimize and prove it | [Performance Tuning](../chapters/module08/performance-tuning.md) |
| Write the report | [Writing Technical Reports](technical-reports.md) |

### Assignment 2: Planning a Web Interface with PostgreSQL
*Plan a database-backed site: data needs, 3NF ERD, one SQL example of each CRUD operation, interface description, concerns.*

| You need to... | Read |
|---|---|
| CRUD SQL | [Introduction to SQL](../chapters/module05/sql-intro.md), [Create, Alter, Drop](../chapters/module06/create-alter-drop.md) |
| How a web app talks to PostgreSQL | [Python and PostgreSQL](../chapters/module10/python-postgresql.md), [Flask Basics](../chapters/module10/flask-basics.md) |
| Plan the application | [Web-based Application Project](../chapters/module11/web-app-project.md) |
| Store passwords and personal data safely | [Database Security and Privacy](../chapters/module14/security-privacy.md) |
| Think about who your design includes or excludes | [Databases, Equity, and Justice](../chapters/module13/databases-justice.md) |

### Assignment 3: Advanced Database Features and Performance Tuning
*Your own dataset with a many-to-many relationship; a view, a window function, a custom data type; tune two operations; technical report.*

| You need to... | Read |
|---|---|
| A bridge (junction) table | [Keys and Constraints](../chapters/module02/keys-constraints.md), [ER Diagrams and Notation](../chapters/module03/er-diagrams.md) |
| Views and materialized views | [Views, Materialized Views, and Indexes](../chapters/module08/views-indexes.md) |
| Window functions | [Window Functions](../chapters/module07/window-functions.md) |
| Custom data types | [Custom Data Types](../chapters/module08/custom-types.md) |
| Tune the database and CRUD queries, with evidence | [Performance Tuning](../chapters/module08/performance-tuning.md) |
| Write the report, with APA citations | [Writing Technical Reports](technical-reports.md) |

## Personal Reflections

Your reflections respond to **this book's chapters** and your own practice. Any chapter's *Check your understanding* questions or *Data & Society* boxes make good starting points.
