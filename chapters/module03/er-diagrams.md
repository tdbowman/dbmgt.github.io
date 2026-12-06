# Drawing ER Diagrams

## ER Diagram Notations

Several notations exist for ER diagrams. We'll focus on **Crow's Foot notation** because it's:
- Widely used in industry
- Supported by most database tools
- Clear and intuitive once learned

---

## Crow's Foot Notation

### Entities

Entities are represented as **rectangles** with the entity name at the top.

```
┌─────────────┐
│  CUSTOMER   │
├─────────────┤
│ customer_id │ ← Primary Key
│ first_name  │
│ last_name   │
│ email       │
└─────────────┘
```

### Relationships

Relationships are shown as **lines** connecting entities, with symbols at each end showing cardinality.

### Cardinality Symbols

| Symbol | Meaning |
|--------|---------|
| `──────` (single line) | One (and only one) |
| `──────<` (crow's foot) | Many |
| `──○───` (circle) | Zero (optional) |
| `──│───` (vertical bar) | One (mandatory) |

### Combined Symbols

| Notation | Meaning |
|----------|---------|
| `───│──<` | One or many (1 to N, mandatory) |
| `───○──<` | Zero or many (0 to N, optional) |
| `───│──│` | One and only one (1 to 1, mandatory) |
| `───○──│` | Zero or one (0 to 1, optional) |

---

## Reading ER Diagrams

Read relationships from **each side**:

```
┌──────────┐          ┌──────────┐
│DEPARTMENT│──│─────○<│ EMPLOYEE │
└──────────┘          └──────────┘
```

Reading left to right: "A department has zero or many employees"
Reading right to left: "An employee belongs to one (and only one) department"

---

## Common Relationship Patterns

### One-to-Many (1:N)

Most common relationship type.

```
┌──────────┐          ┌──────────┐
│ CUSTOMER │──│─────○<│  ORDER   │
└──────────┘          └──────────┘
```

- One customer can have zero or many orders
- Each order belongs to exactly one customer

### One-to-One (1:1)

Rare, often indicates entities should be merged.

```
┌──────────┐          ┌──────────┐
│ EMPLOYEE │──│─────○││ PARKING  │
└──────────┘          └──────────┘
```

- Each employee has zero or one parking spot
- Each parking spot belongs to exactly one employee

### Many-to-Many (M:N)

Requires a **junction table** in implementation.

```
┌──────────┐          ┌───────────────┐          ┌──────────┐
│ STUDENT  │──│─────○<│  ENROLLMENT   │>○─────│──│  COURSE  │
└──────────┘          ├───────────────┤          └──────────┘
                      │ student_id FK │
                      │ course_id FK  │
                      │ grade         │
                      │ semester      │
                      └───────────────┘
```

The junction table (ENROLLMENT):
- Resolves the M:N relationship
- Can hold additional attributes (grade, semester)
- Has foreign keys to both entities

---

## Primary and Foreign Keys in Diagrams

**Primary Key (PK):** Usually indicated by:
- Bold text
- Underline
- "PK" label
- Key icon

**Foreign Key (FK):** Usually indicated by:
- "FK" label
- Different color or style

```
┌─────────────────────┐
│     ORDER           │
├─────────────────────┤
│ PK  order_id        │
│ FK  customer_id     │
│     order_date      │
│     total_amount    │
└─────────────────────┘
```

---

## Example: Coffee Shop ER Diagram

Let's design a database for our coffee shop:

```
┌─────────────┐          ┌─────────────┐
│   STORE     │──│─────○<│  EMPLOYEE   │
├─────────────┤          ├─────────────┤
│PK store_id  │          │PK emp_id    │
│  address    │          │  first_name │
│  city       │          │  last_name  │
│  phone      │          │FK store_id  │
└─────────────┘          │  hire_date  │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐
│  CATEGORY   │──│─────○<│  PRODUCT    │
├─────────────┤          ├─────────────┤
│PK cat_id    │          │PK product_id│
│  cat_name   │          │  name       │
│  description│          │  price      │
└─────────────┘          │FK cat_id    │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│  CUSTOMER   │──│─────○<│ TRANSACTION │>○─────│──│  EMPLOYEE   │
├─────────────┤          ├─────────────┤          └─────────────┘
│PK cust_id   │          │PK trans_id  │
│  name       │          │FK cust_id   │
│  email      │          │FK emp_id    │
│  loyalty_num│          │  trans_date │
└─────────────┘          │  total      │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│ TRANSACTION │──│─────○<│ TRANS_ITEM  │>○─────│──│  PRODUCT    │
└─────────────┘          ├─────────────┤          └─────────────┘
                         │FK trans_id  │
                         │FK product_id│
                         │  quantity   │
                         │  price      │
                         └─────────────┘
```

---

## A note on the junction table above

`TRANS_ITEM` shows two foreign keys but no primary key. In the real table, the pair `(trans_id, product_id)` should be the **composite primary key**, with both columns `NOT NULL`. Otherwise the same product can appear twice on one transaction and totals double-count. Mark composite keys on your diagrams as `PK, FK`.

## Worked example: from ERD to PostgreSQL

Exercise 2 asks you to draw an ERD and translate it into a PostgreSQL schema. Here's the process on a slice of the PLPL library: branches own copies of titles, and titles have authors.

**1. The ERD**

```{mermaid}
erDiagram
    BRANCH ||--o{ ITEM : "owns"
    TITLE ||--|{ ITEM : "has copies"
    TITLE ||--o{ TITLE_AUTHOR : ""
    AUTHOR ||--o{ TITLE_AUTHOR : ""
    BRANCH {
        int branch_id PK
        varchar name
        smallint public_computers
    }
    TITLE {
        int title_id PK
        varchar title
        varchar isbn13 UK
        smallint publication_year
    }
    ITEM {
        int item_id PK
        int title_id FK
        int branch_id FK
        varchar barcode UK
    }
    AUTHOR {
        int author_id PK
        varchar display_name
    }
    TITLE_AUTHOR {
        int title_id PK, FK
        int author_id PK, FK
        varchar role
    }
```

Read the relationships aloud to check them: *a branch owns zero or many items; each item belongs to exactly one branch. A title has one or more items. Titles and authors are many-to-many, resolved by `TITLE_AUTHOR`.*

**2. Translation rules**

| ERD | PostgreSQL |
|---|---|
| Entity | `CREATE TABLE` |
| Attribute | Column with a data type: identifiers like ISBNs as `VARCHAR`, money as `NUMERIC`, moments as `TIMESTAMPTZ` |
| Primary key | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` (surrogate), or a natural key |
| 1:N relationship | A foreign key column on the **many** side |
| Mandatory participation | `NOT NULL` on that foreign key |
| M:N relationship | A junction table with two foreign keys and a composite primary key |
| Unique attribute | `UNIQUE` |

**3. The schema**

```sql
CREATE SCHEMA IF NOT EXISTS erd_example;
SET search_path TO erd_example;

CREATE TABLE branch (
    branch_id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              VARCHAR(80) NOT NULL UNIQUE,
    public_computers  SMALLINT    NOT NULL DEFAULT 0 CHECK (public_computers >= 0)
);

CREATE TABLE title (
    title_id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title             VARCHAR(200) NOT NULL,
    isbn13            VARCHAR(13) UNIQUE,
    publication_year  SMALLINT
);

CREATE TABLE item (
    item_id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title_id   INTEGER NOT NULL REFERENCES title (title_id),    -- many side of 1:N, mandatory
    branch_id  INTEGER NOT NULL REFERENCES branch (branch_id),
    barcode    VARCHAR(14) NOT NULL UNIQUE
);

CREATE TABLE author (
    author_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    display_name  VARCHAR(120) NOT NULL
);

CREATE TABLE title_author (                                      -- resolves M:N
    title_id   INTEGER NOT NULL REFERENCES title (title_id),
    author_id  INTEGER NOT NULL REFERENCES author (author_id),
    role       VARCHAR(12) NOT NULL DEFAULT 'author',
    PRIMARY KEY (title_id, author_id, role)
);
```

Parent tables come first, so each foreign key has something to refer to. Compare this with the full PLPL [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql).

**4. In your write-up**, explain each design choice: why a relationship is 1:N or M:N, why a foreign key is or isn't `NOT NULL`, and why you chose each data type.

```{admonition} Data & Society
:class: seealso
Cardinality is a claim about the world. `TITLE ||--|{ ITEM` says every title has at least one copy, which is true of a physical collection but not of a catalog that also lists items on order or available only by interlibrary loan. `PATRON ||--|| HOME_BRANCH` says every patron belongs to exactly one branch, which doesn't fit someone who works near Central and lives near Southside. Diagram the world you actually serve.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI tools draw ER diagrams, often as Mermaid code, that look finished and professional.

**What you need to know to check them.** Cardinality and participation. A clean diagram can still say something false about the world, and the crow's foot marks are where AI errors hide.

**Try it.** Ask an AI to diagram a small event-registration system. Read every relationship aloud in both directions. Which would you change? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Rob & Coronel, *Database Systems*, Chapter 4, "Entity Relationship (ER) Modeling" (on Canvas)
- Silberschatz, Korth, & Sudarshan, *Database System Concepts* (7th ed.), Chapter 6, "Database Design Using the E-R Model" (on Canvas)
- Watt, A. (2014). *Database design* (2nd ed.), Chapter 8, "The Entity Relationship Data Model." [Free online](https://opentextbc.ca/dbdesign01/)

---

## Tools for Creating ER Diagrams

| Tool | Type | Notes |
|------|------|-------|
| **DBeaver** | Database tool | Can generate from existing DB |
| **draw.io** | Free online | Good for learning |
| **Lucidchart** | Online (freemium) | Professional quality |
| **MySQL Workbench** | Database tool | MySQL-focused |
| **pgModeler** | PostgreSQL | Open source |
| **ERDPlus** | Free online | Education-focused |

---

## Best Practices

1. **Use consistent naming**
   - Singular entity names (CUSTOMER, not CUSTOMERS)
   - Lowercase with underscores for attributes
   - Clear, descriptive names

2. **Show only essential attributes**
   - Include PKs and FKs
   - Key business attributes
   - Don't clutter with every column

3. **Arrange logically**
   - Group related entities
   - Minimize crossing lines
   - Flow left-to-right or top-to-bottom

4. **Include a legend**
   - Explain notation used
   - Note any conventions

5. **Version your diagrams**
   - Date your diagrams
   - Track changes over time

---

## From ER Diagram to Tables

Each entity becomes a table:
1. Entity name → Table name
2. Attributes → Columns
3. Primary key → PRIMARY KEY constraint
4. Relationships → FOREIGN KEY constraints
5. M:N relationships → Junction tables

---

## Summary

- ER diagrams visualize database structure
- Crow's foot notation shows cardinality clearly
- Entities become tables; relationships become foreign keys
- Many-to-many needs junction tables
- Use tools like DBeaver or draw.io

---

**Next Module:** [Normalization](../module04/overview.md)
