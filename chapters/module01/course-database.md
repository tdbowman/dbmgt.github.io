# The Course Database: Prairie Lakes Public Library

Most examples in this book use one database: the **Prairie Lakes Public Library (PLPL)**, a fictional library system with six branches serving eight neighborhoods. Using one database all semester means you can stop learning a new dataset every week and concentrate on the ideas. By Module 13 you will know this library's data well enough to ask hard questions about who it serves well and who it doesn't.

```{note}
PLPL is fictional and its data is synthetic: no real person is in it. But the patterns in the data are modeled on things real library systems have seen, and some of them are there on purpose for you to find.
```

## What's in it

| Table | Rows | What one row is |
|---|---:|---|
| `neighborhoods` | 8 | A neighborhood the library serves, with its median household income and the share of households without home internet |
| `branches` | 6 | A library building |
| `patrons` | 4,000 | A library cardholder |
| `titles` | 900 | A work: a book, ebook, audiobook, DVD, or Wi-Fi hotspot |
| `authors` | 520 | A creator (author, editor, translator, narrator...) |
| `title_authors` | 1,280 | Links titles to authors (many-to-many) |
| `subjects` | 30 | A subject heading |
| `title_subjects` | 2,091 | Links titles to subjects (many-to-many) |
| `items` | 2,220 | One physical or licensed copy of a title, owned by a branch |
| `loans` | 64,000 | One checkout of one item by one patron |
| `holds` | 7,000 | A patron's request to borrow a title when a copy is free |
| `fines` | 3,179 | An overdue fine (PLPL went fine-free on July 1, 2025) |
| `programs` | 510 | A library event: storytime, ESL, job help... |
| `computer_sessions` | 44,491 | One session on a public computer |

The activity data runs from January 2024 through November 2026.

Here is how the main tables relate. Don't worry if the notation is new; you will learn to read and draw diagrams like this in [Module 3](../module03/er-diagrams.md).

```{mermaid}
erDiagram
    NEIGHBORHOODS ||--o{ BRANCHES : "has"
    NEIGHBORHOODS ||--o{ PATRONS : "is home to"
    BRANCHES ||--o{ PATRONS : "is home branch of"
    BRANCHES ||--o{ ITEMS : "owns"
    TITLES ||--o{ ITEMS : "has copies"
    TITLES ||--o{ TITLE_AUTHORS : ""
    AUTHORS ||--o{ TITLE_AUTHORS : ""
    TITLES ||--o{ TITLE_SUBJECTS : ""
    SUBJECTS ||--o{ TITLE_SUBJECTS : ""
    ITEMS ||--o{ LOANS : "is borrowed in"
    PATRONS ||--o{ LOANS : "borrows"
    LOANS ||--o{ FINES : "may incur"
    PATRONS ||--o{ HOLDS : "places"
    TITLES ||--o{ HOLDS : "is requested in"
    BRANCHES ||--o{ PROGRAMS : "hosts"
    BRANCHES ||--o{ COMPUTER_SESSIONS : "provides"
    PATRONS |o--o{ COMPUTER_SESSIONS : "uses"
```

## Loading it

All the tables live in a **schema** (a named folder inside a database) called `library`. You need one file:

- **[`library_db.sql`](https://github.com/tdbowman/dbmgt.github.io/raw/main/data/library/library_db.sql)** (about 10 MB): creates the schema and all tables, then loads the data.

If you want to read the table definitions without scrolling past the data, open [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql). Every table is also available as a CSV file in [`data/library/csv`](https://github.com/tdbowman/dbmgt.github.io/tree/main/data/library/csv) for practicing imports.

### In DBeaver

1. Create a database named `library_db` (right-click **Databases → Create New Database**) if you didn't in the previous chapter.
2. Select `library_db`, then **File → Open File...** and choose `library_db.sql`.
3. Click **Execute SQL Script** (the button with the page and green arrow, or **Alt+X**). Don't use **Execute SQL Statement** (Ctrl+Enter); that runs only the statement under your cursor.
4. When it finishes, right-click `library_db` and choose **Refresh**. You should see a `library` schema with 14 tables.

### In psql

```bash
psql -U postgres -d library_db -f library_db.sql
```

### Check that it worked

```sql
SET search_path TO library;

SELECT count(*) FROM loans;   -- should be 64000
```

```{tip}
`SET search_path TO library;` tells PostgreSQL to look in the `library` schema first, so you can write `loans` instead of `library.loans`. It lasts until you disconnect. In DBeaver you can instead pick the `library` schema from the drop-down in the SQL editor's toolbar.
```

Running the file again is safe: it starts with `DROP SCHEMA IF EXISTS library CASCADE`, which deletes the old copy and rebuilds it. That also means **any changes you made to the `library` tables are lost when you reload**. When an exercise asks you to change things, work in your own schema or database.

## A first look

Try these now. You'll learn exactly how they work in Modules 5 and 7; for now, just read them, run them, and notice how close SQL is to English.

```sql
-- Which branches are there, and how many public computers does each have?
SELECT name, public_computers
FROM branches
ORDER BY public_computers DESC;
```

```sql
-- How many items does each branch own?
SELECT b.name, count(*) AS items
FROM items AS i
JOIN branches AS b ON b.branch_id = i.branch_id
GROUP BY b.name
ORDER BY items DESC;
```

```sql
-- How many neighborhoods have no branch at all?
SELECT n.name
FROM neighborhoods AS n
WHERE NOT EXISTS (SELECT 1 FROM branches AS b WHERE b.neighborhood_id = n.neighborhood_id);
```

```{admonition} Data & Society
:class: seealso
Compare the second query's results with each neighborhood's income and internet access (`SELECT * FROM neighborhoods;`). Is the collection spread evenly across the city? Hold on to that question. You'll have the SQL to answer it properly by Module 7, and we'll take it up in Module 13.
```

## Design decisions you can see already

The schema makes some choices on purpose, and later chapters explain them:

- **Phone numbers, ZIP codes, ISBNs, and card numbers are text (`VARCHAR`), not numbers.** They're identifiers, not quantities. You never add two phone numbers, and a ZIP code like `02134` would lose its leading zero if stored as an integer. (Module 2)
- **IDs use `GENERATED ALWAYS AS IDENTITY`**, the modern replacement for `SERIAL`. (Module 6)
- **Titles and items are separate tables.** A title is the work; an item is one copy on a shelf. One title, many items. (Modules 3 and 4)
- **Authors and titles are linked through a junction table**, `title_authors`, because one title can have several authors and one author can write many titles. (Module 3)
- **Patrons have `given_name`, `family_name`, and a required `display_name`**, and the first two may be empty. Not everyone's name is "first name, last name". (Module 13)
- **The library doesn't record patrons' gender or race.** What a system *doesn't* collect is a design decision too. (Module 13)

```{admonition} AI check
:class: tip
**What AI tools do here.** An AI can write SQL for the PLPL database only if you describe the database to it, and it will happily guess at tables you didn't mention.

**What you need to know to check them.** The schema: which tables exist, how they connect, and what each column means. Describing it well *is* the database knowledge.

**Try it.** Write a prompt that describes `loans`, `items`, and `titles` well enough for an AI to write a correct "most borrowed titles" query. Notice how much you had to understand to write it. Never paste patron data into a prompt. (Not for graded work; see the course's AI Use Policy.)
```

