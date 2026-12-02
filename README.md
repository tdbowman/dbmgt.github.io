# Introduction to Database Management

The online textbook for INF 251 / IM 751 / LIS 751 at Dominican University's School of Information Studies, by Timothy D. Bowman.

**Read it at <https://tdbowman.github.io/dbmgt.github.io/>**

The book is the course's required reading: every exercise and assignment can be completed from it (see `appendices/assignment-guide.md`). Other textbooks are listed as optional readings at the end of each chapter.

## What's here

```
├── myst.yml                 # Book settings and table of contents (Jupyter Book 2)
├── intro.md                 # Landing page
├── chapters/moduleNN/       # One folder per course module (MyST Markdown)
├── notebooks/               # Hands-on Jupyter notebooks (ipython-sql + psycopg 3)
├── appendices/              # Assignment guide, technical reports, cheat sheet, glossary, resources
├── data/
│   ├── library/             # Prairie Lakes Public Library: the book's running example
│   │   ├── library_db.sql   #   schema + data; the one file students load
│   │   ├── schema.sql       #   table definitions only
│   │   ├── csv/             #   every table as CSV, for import practice
│   │   └── patron_signups_messy.csv   # deliberately dirty data (Module 4)
│   └── coffee_shop_data.csv # extra practice data (Module 5 notebook, BI practice)
├── images/                  # Cover, logo, favicon
├── videos/                  # Short chapter animations
├── scripts/
│   ├── generate_library_data.py   # rebuilds data/library (seeded, reproducible)
│   ├── test_sql_blocks.py         # runs every ```sql block in the book against PostgreSQL
│   └── make_cover.py              # draws the cover and logo
└── .github/workflows/deploy.yml   # builds and publishes the site on every push to main
```

## The course database

**Prairie Lakes Public Library (PLPL)** is a fictional six-branch library system with 4,000 patrons, 900 titles, 64,000 loans, holds, fines, programs, and public-computer sessions (January 2024 to November 2026). The data is synthetic but built with realistic patterns (unequal collections, a digital divide, a fine-free policy change in July 2025) that students investigate in Module 13.

To change the data, edit `scripts/generate_library_data.py` and run it; it's seeded, so the output is the same every time. Chapters quote specific numbers from this data, so rerun the test script and check quoted figures after any change.

## Building the site

The site is built by GitHub Actions on every push to `main` (`.github/workflows/deploy.yml`). To build locally:

```bash
npm install -g jupyter-book        # Jupyter Book 2 (needs Node.js 20+)
jupyter-book start                 # live preview at http://localhost:3000
jupyter-book build --html          # static site in _build/html
```

## Testing the SQL

Every SQL example in the book can be checked against a real database. Load `data/library/library_db.sql` into a database named `library_db`, then:

```bash
pip install -r requirements.txt
PGHOST=localhost PGUSER=postgres PGPASSWORD=... python3 scripts/test_sql_blocks.py
```

Each chapter runs in a fresh copy of `library_db`, with its blocks executed in order in one session, the way a student works through the page. Blocks whose comments start with `-- ERROR` are expected to fail.

## For students

1. Install PostgreSQL and DBeaver (Module 1).
2. Load `data/library/library_db.sql` (see *The Course Database* chapter).
3. For notebooks: `pip install -r requirements.txt`, then `jupyter lab`, and update the password in each notebook's connection cell.
