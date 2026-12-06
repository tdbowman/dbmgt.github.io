# Introduction to Database Management

```{image} images/cover.jpg
:alt: Database Management by Timothy D. Bowman. INF 251 / IM 751 / LIS 751, Spring 2027
:width: 340px
:align: center
```

Welcome to **Introduction to Database Management**, an interactive online textbook for INF 251 / IM 751 / LIS 751 at the School of Information Studies.

```{admonition} Leer en español
:class: note
This book is also available in Spanish, with the same SQL, tables, and data: **[Leer este libro en español](https://tdbowman.github.io/dbmgt.github.io/es/)**.
```

```{admonition} Course Information
:class: tip
**Instructor:** Dr. Timothy D Bowman  
**Term:** Spring 2027  
**Format:** Hybrid (Online + In-Person Sessions)
```

## About This Textbook

This textbook provides a comprehensive introduction to database concepts, design, and implementation. Whether you're an undergraduate just beginning your journey into data management or a graduate student looking to apply database principles in information retrieval and processing, this book will guide you through the fundamental concepts and practical skills you need.

## What You'll Learn

By the end of this course, you will be able to:

::::{grid} 2

:::{grid-item-card} 📊 Data Modeling
Understand data modeling and database structures, including Entity-Relationship diagrams and normalization techniques.
:::

:::{grid-item-card} 🗄️ RDBMS Implementation
Comprehend relational database management systems and implement them using PostgreSQL.
:::

:::{grid-item-card} 💻 SQL Mastery
Write SQL queries from basic SELECT statements to advanced JOINs, subqueries, triggers, and stored procedures.
:::

:::{grid-item-card} 🌐 Web Integration
Build database-driven web applications using Python and Flask.
:::

::::

## Foundations First: Databases and AI

AI assistants can now design schemas, write SQL, tune queries, and build database applications. They are fast, fluent, and often wrong in ways only someone who knows the foundations will notice: a primary key that excludes people, a join that drops the neighborhoods with no branch, an index that makes nothing faster, a script that builds SQL from user input.

That is why this book teaches the foundations first. You have to understand database management to make full use of AI database tools, and to know when not to trust them. Every chapter ends with an **AI check**: what AI tools do with that chapter's topic, what you need to know to check their work, and a short exercise to try. See the course's AI Use Policy for what is allowed in graded work.

## Course Structure

The course is organized into **14 modules** that build upon each other progressively:

| Part | Modules | Topics |
|------|---------|--------|
| **Foundations** | 1-4 | Introduction, why databases matter, Relational Model, ER Modeling, Normalization, loading data |
| **SQL in Practice** | 5-8 | SQL Basics, DDL, Advanced SQL, window functions, views, triggers, performance tuning |
| **Applications** | 9-12 | Cloud DBs, Python and Flask, planning a web application, NoSQL, vector databases, business intelligence |
| **Databases and Society** | 13-14 | Equity and justice, security, and privacy |

```{note}
This course starts slowly and gradually increases pace. If you have previous database experience, the first modules may be review—use this time to experiment beyond the assignments!
```

## This Book Is Your Required Reading

Everything you need to complete the exercises and assignments is in this book. Each module page ends with **Optional Readings** from other textbooks and the web; read them if you want another explanation or want to go deeper, but you are not required to.

Not sure which chapters an assignment depends on? See the [Assignment Guide](appendices/assignment-guide.md).

```{admonition} Data & Society
:class: seealso
Throughout the book, boxes like this one connect the technical material to the people the data describes. Module 13 brings these threads together.
```

## How to Use This Book

This interactive textbook combines:

- **📖 Conceptual Content**: Theory and explanations in readable MyST Markdown
- **💻 Interactive Notebooks**: Hands-on SQL practice with executable code cells
- **📝 Exercises**: Practice problems to reinforce your learning
- **🔗 External Resources**: Links to documentation and supplementary materials

### Running the Code Examples

Every SQL example in the chapters runs in **DBeaver** (or `psql`) against the course database on your own computer.

The hands-on notebooks run in two places, and their setup cells detect which one you are using:

1. **On your own computer** (Jupyter, JupyterLab, or VS Code), using the PostgreSQL server you installed in Module 1. The setup cell asks for your PostgreSQL password, creates the notebook's own practice database, and everything it creates is visible in DBeaver. Use this for exercises and assignments.
2. **On Google Colab**: click **Open in Colab** at the top of any notebook. The setup cell installs a temporary PostgreSQL server inside your Colab session (about a minute). Nothing is installed on your computer, but DBeaver can't see that database, and it disappears when the session ends.

## Required Software

Throughout this course, you'll use:

- **PostgreSQL** - Our relational database management system
- **DBeaver** - A free database administration tool
- **Jupyter Notebooks** - For interactive SQL practice
- **Python** (later modules) - For web integration

```{seealso}
See [Setting Up PostgreSQL](chapters/module01/setup-postgresql.md) and [Setting Up DBeaver](chapters/module01/setup-dbeaver.md) for detailed installation instructions.
```

## Sample Data

We'll work with several datasets throughout the course, including:

- **Prairie Lakes Public Library** (our running example) - branches, patrons, items, loans, holds, programs, and public computer sessions. You build, query, tune, and audit this database across the whole course. See [The Course Database](chapters/module01/course-database.md).
- **Coffee Shop Database** - Transactions, customers, products, and staff from a multi-location coffee chain, used for business intelligence
- **Real public datasets** - San Francisco Public Library usage (Assignment 1), Goodreads books (Exercise 4), and others you choose yourself

## Let's Get Started!

Ready to begin? Start with the [Module 1 Overview](chapters/module01/overview.md).

---

*This textbook was created using [Jupyter Book](https://jupyterbook.org/) with [MyST Markdown](https://myst-parser.readthedocs.io/).*
