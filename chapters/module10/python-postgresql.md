# Python and PostgreSQL

So far you've talked to PostgreSQL through DBeaver and psql. Real applications (a library's website, a self-checkout kiosk, a nightly report) talk to it from code. This chapter connects **Python** to the PLPL database.

| Library | What it is | Use it for |
|---|---|---|
| **psycopg** (version 3) | The standard PostgreSQL driver for Python | Running SQL directly from Python |
| **SQLAlchemy** | A toolkit and ORM built on top of a driver | Larger applications; Flask (next chapter) |
| **pandas** | Data analysis library | Pulling query results into a table for analysis and charts |

```{note}
Older tutorials use **psycopg2**. Its successor, **psycopg 3** (imported as `psycopg`), is what new code should use, and what the *Programming in Python* textbook uses. The two look almost the same; the main differences are noted below.
```

## Setup

```bash
pip install "psycopg[binary]" sqlalchemy pandas
```

(With Anaconda: `conda install -c conda-forge psycopg sqlalchemy pandas`.)

Every example connects to the course database with this **connection string**:

```python
DSN = "host=localhost dbname=library_db user=postgres options='-c search_path=library'"
# options='-c search_path=library' is the same as running SET search_path TO library
```

Notice there's no password in it. Never type a password into your code, where it ends up in every file you share or submit. Instead, put it in the **`PGPASSWORD` environment variable** before starting Python or Jupyter, and PostgreSQL's client library picks it up automatically:

- macOS/Linux: `export PGPASSWORD=yourpassword`
- Windows (Command Prompt): `set PGPASSWORD=yourpassword`

(A [`.pgpass` file](https://www.postgresql.org/docs/current/libpq-pgpass.html) is a more permanent option.)

## psycopg basics

### Connect, query, fetch

```python
import psycopg

with psycopg.connect(DSN) as conn:
    rows = conn.execute(
        "SELECT name, public_computers FROM branches ORDER BY name"
    ).fetchall()

for name, computers in rows:
    print(f"{name}: {computers} public computers")
```

```text
Central Library: 60 public computers
Eastgate Branch: 24 public computers
...
```

The `with` block closes the connection when it ends, and **commits** if no error occurred (or rolls back if one did).

| Method | Returns |
|---|---|
| `.fetchone()` | One row (a tuple), or `None` |
| `.fetchmany(n)` | Up to `n` rows |
| `.fetchall()` | All remaining rows, as a list of tuples |

Rows are tuples by default. To get dictionaries (`row["name"]`), use a row factory:

```python
from psycopg.rows import dict_row

with psycopg.connect(DSN, row_factory=dict_row) as conn:
    branch = conn.execute("SELECT * FROM branches WHERE branch_id = 6").fetchone()
    print(branch["name"], branch["opened_on"])
```

### Parameters: always

Pass values **separately** from the SQL, using `%s` placeholders. Never build SQL with f-strings or `+`:

```python
card = input("Card number: ")

# WRONG: SQL injection (see Module 14)
# conn.execute(f"SELECT * FROM patrons WHERE card_number = '{card}'")

# RIGHT
with psycopg.connect(DSN) as conn:
    patron = conn.execute(
        "SELECT patron_id, display_name FROM patrons WHERE card_number = %s",
        (card,),                       # a tuple, even for one value: note the comma
    ).fetchone()
```

The placeholder is always `%s`, whatever the type: numbers, dates, and text alike. psycopg converts Python values (`int`, `str`, `datetime`, `Decimal`, `None`) to SQL types for you.

### Insert, update, delete

```python
from datetime import date

with psycopg.connect(DSN) as conn:
    # INSERT ... RETURNING gives you the new id
    loan_id = conn.execute(
        """INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at, due_on)
           VALUES (%s, %s, %s, now(), %s)
           RETURNING loan_id""",
        (12, 42, 1, date(2026, 12, 21)),
    ).fetchone()[0]

    conn.execute("UPDATE items SET status = 'on_loan' WHERE item_id = %s", (12,))
    # leaving the with-block commits both changes together
```

Everything inside one `with psycopg.connect(...)` block is **one transaction**. If any statement raises an error, nothing is committed: the same atomicity you saw in [Transactions](../module08/transactions.md).

### Handling errors

```python
import psycopg
from psycopg import errors

try:
    with psycopg.connect(DSN) as conn:
        conn.execute(
            "INSERT INTO patrons (card_number, display_name, home_branch_id, registered_on) "
            "VALUES (%s, %s, %s, current_date)",
            ("20000000000042", "Duplicate Card", 1),
        )
except errors.UniqueViolation:
    print("That card number is already in use.")
except psycopg.OperationalError as e:
    print("Could not connect to the database:", e)
```

Show users a helpful message, not the raw database error, which can reveal table and column names to an attacker.

## Analysis with pandas

For reports and charts, pull a query straight into a pandas **DataFrame**:

```python
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

df = pd.read_sql(
    """SELECT b.name AS branch,
              date_trunc('month', s.started_at)::date AS month,
              count(*) AS sessions
       FROM library.computer_sessions AS s
       JOIN library.branches AS b ON b.branch_id = s.branch_id
       GROUP BY 1, 2
       ORDER BY 1, 2""",
    engine,
)

monthly = df.pivot(index="month", columns="branch", values="sessions")
print(monthly.tail())
monthly.plot(title="Public computer sessions per month")   # needs matplotlib
```

Let the database do the heavy lifting (joins, filtering, grouping) and use pandas for the last step: reshaping, charting, and statistics.

## SQLAlchemy

**SQLAlchemy** sits on top of psycopg. It has two layers:

- **Core**: write SQL (or build it in Python) and run it with connection pooling and conveniences.
- **ORM** (object-relational mapper): map tables to Python classes, so rows become objects.

Connection URLs name the driver: `postgresql+psycopg://user:password@host/database`.

### Core: plain SQL with named parameters

```python
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

with engine.connect() as conn:
    result = conn.execute(
        text("SELECT title, publication_year FROM library.titles "
             "WHERE language_code = :lang ORDER BY publication_year DESC LIMIT 5"),
        {"lang": "spa"},
    )
    for title, year in result:
        print(year, title)
```

### ORM: tables as classes (SQLAlchemy 2.0 style)

```python
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Branch(Base):
    __tablename__ = "branches"
    __table_args__ = {"schema": "library"}

    branch_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    public_computers: Mapped[int]
    items: Mapped[list["Item"]] = relationship(back_populates="branch")

class Item(Base):
    __tablename__ = "items"
    __table_args__ = {"schema": "library"}

    item_id: Mapped[int] = mapped_column(primary_key=True)
    barcode: Mapped[str] = mapped_column(String(14))
    status: Mapped[str]
    branch_id: Mapped[int] = mapped_column(ForeignKey("library.branches.branch_id"))
    branch: Mapped[Branch] = relationship(back_populates="items")

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

with Session(engine) as session:
    southside = session.get(Branch, 6)
    print(southside.name, "owns", len(southside.items), "items")

    busy = session.scalars(
        select(Branch).where(Branch.public_computers > 20).order_by(Branch.name)
    ).all()
    print([b.name for b in busy])
```

The ORM writes the SQL for you. That's convenient, but you still need to understand what it generates, because a careless ORM loop can send hundreds of queries where one join would do. Turn on `create_engine(..., echo=True)` to see the SQL.

```{note}
Older code uses `from sqlalchemy.ext.declarative import declarative_base` and `session.query(Model)`. Both still work but are legacy in SQLAlchemy 2.x. New code uses `DeclarativeBase`, `Mapped`, and `select()` as shown.
```

## A small, complete example: a renewal service

This puts the pieces together: a function an app or kiosk could call to renew a loan, reusing the `renew_loan` procedure from [Stored Procedures](../module08/stored-procedures.md) if you created it, or doing the work directly:

```python
import psycopg
from psycopg import errors

def renew(card_number: str, loan_id: int) -> str:
    """Renew a loan if it belongs to this card. Returns a message for the patron."""
    with psycopg.connect(DSN) as conn:
        owner = conn.execute(
            """SELECT p.card_number
               FROM loans AS l JOIN patrons AS p ON p.patron_id = l.patron_id
               WHERE l.loan_id = %s AND l.returned_at IS NULL""",
            (loan_id,),
        ).fetchone()
        if owner is None or owner[0] != card_number:
            return "We couldn't find that loan on your card."
        try:
            conn.execute("CALL renew_loan(%s)", (loan_id,))
        except errors.RaiseException as e:
            return f"Sorry, this item can't be renewed: {e.diag.message_primary}"
        new_due = conn.execute("SELECT due_on FROM loans WHERE loan_id = %s", (loan_id,)).fetchone()[0]
        return f"Renewed! New due date: {new_due:%B %d, %Y}."
```

Notice that the patron's card number is checked before anything happens, so one patron can't renew another's loan by guessing loan ids.

## psycopg2 → psycopg 3 at a glance

| psycopg2 | psycopg 3 |
|---|---|
| `import psycopg2` | `import psycopg` |
| `psycopg2.connect(database="x")` | `psycopg.connect(dbname="x")` or a connection string |
| `cur = conn.cursor(); cur.execute(...)` | Same, or simply `conn.execute(...)` |
| `with conn:` commits but **doesn't close** | `with psycopg.connect(...)` commits **and** closes |
| SQLAlchemy URL `postgresql://` (defaults to psycopg2) | `postgresql+psycopg://` |

## Practice

1. Write a Python function `branch_report()` that prints each branch's name, item count, and 2026 loan count.
2. Write `place_hold(card_number, title_id, pickup_branch_id)` that inserts a hold, using parameters, and returns the new `hold_id`.
3. Use pandas to load monthly loans by `format` and plot one line per format.

```{admonition} Data & Society
:class: seealso
Code is where privacy policies succeed or fail. A database can restrict who reads the `patrons` table, but if the application connects as a superuser and logs every query (including card numbers) to a file, the protections are gone. Connect with a least-privilege role, don't log personal data, and keep secrets like passwords out of your source code.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI coding assistants write database code in Python. Much of what they learned from uses psycopg2 and builds SQL with f-strings.

**What you need to know to check them.** Parameterized queries, psycopg 3, and connecting with a role that has only the permissions the program needs.

**Try it.** Ask an AI for Python that looks up a patron by card number. Is the card number passed as a parameter? Which library does it import? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- psycopg 3 documentation: [Getting started](https://www.psycopg.org/psycopg3/docs/basic/usage.html), [Passing parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html), [Differences from psycopg2](https://www.psycopg.org/psycopg3/docs/basic/from_pg2.html)
- SQLAlchemy: [Unified Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/index.html)
- pandas: [read_sql](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html)
- Rob & Coronel, *Database Systems*, Chapter 15, "Database Connectivity and Web Technologies" (on Canvas)

---

**Next:** [Flask Basics](flask-basics.md)
