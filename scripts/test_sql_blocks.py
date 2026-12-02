"""Run every ```sql block in the book against a fresh copy of library_db.

Each chapter gets its own database cloned from library_db (so chapters can't
affect each other); blocks within a chapter run in order, like a student
working through the page.

A block is EXPECTED to fail if it contains a comment that starts with "ERROR"
or "Error" (the book's convention for showing an error message). Such blocks pass only if they fail.

Blocks are skipped when they are templates or need something students supply:
placeholders like `table_name`, `$1`, the pgvector extension, or
CREATE/DROP DATABASE (which can't run here inside a script).

Usage (PostgreSQL connection settings come from the PG* environment variables):
    python3 scripts/test_sql_blocks.py                 # whole book
    python3 scripts/test_sql_blocks.py chapters/module08/triggers.md
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MESSY = ROOT / "data/library/patron_signups_messy.csv"
SKIP_PATTERNS = [r"\btable_name\b", r"FROM table\b", r"-- DON'T", r"-- \(simplified", r"\$1\b", r"CREATE EXTENSION vector", r"\bDATABASE\b",
                 r"\bfunction_name\b", r"\bcolumn1\b", r"\.\.\.\s*$", r"^\s*\.\.\."]


def toc_files():
    files = []
    for line in (ROOT / "myst.yml").read_text().splitlines():
        m = re.match(r"\s*- file: (.+\.md)\s*$", line)
        if m:
            files.append(m.group(1))
    return files


def psql(db, sql):
    env = dict(os.environ)
    r = subprocess.run(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-d", db],
                       input=sql, capture_output=True, text=True, env=env)
    return r.returncode, r.stderr.strip()


def run_file(rel):
    text = (ROOT / rel).read_text(encoding="utf-8")
    blocks = re.findall(r"```sql\n(.*?)```", text, re.S)
    if not blocks:
        return 0, 0, []
    db = "t_" + re.sub(r"\W", "_", rel)[-50:].lower()
    psql("postgres", f'DROP DATABASE IF EXISTS "{db}";')
    code, err = psql("postgres", f'CREATE DATABASE "{db}" TEMPLATE library_db;')
    if code:
        return 0, 0, [f"could not create test database: {err}"]
    problems, ran = [], 0
    for i, b in enumerate(blocks, 1):
        if ";" not in b or any(re.search(p, b, re.M) for p in SKIP_PATTERNS):
            continue
        sql = b
        if "CREATE TABLE signups_raw" in sql:
            sql += f"\n\\copy practice.signups_raw FROM '{MESSY}' WITH (FORMAT csv, HEADER true)\n"
        expect_error = bool(re.search(r"--\s*(ERROR|Error)\b", b))
        # run each statement-block in its own session; search_path persists only via SET in the block,
        # so start every block in the library schema (as the book tells students to)
        code, err = psql(db, "SET search_path TO practice, library, public;\n" + sql)
        ran += 1
        if expect_error and code == 0:
            problems.append(f"block {i}: expected an error but it succeeded\n{b[:200]}")
        elif not expect_error and code != 0:
            first = next((l for l in err.splitlines() if "ERROR" in l), err[:200])
            problems.append(f"block {i}: {first}\n{b[:300]}")
    psql("postgres", f'DROP DATABASE IF EXISTS "{db}";')
    return len(blocks), ran, problems


def main():
    files = sys.argv[1:] or toc_files()
    total_problems = 0
    for rel in files:
        n, ran, problems = run_file(rel)
        if n:
            status = "ok" if not problems else f"{len(problems)} problem(s)"
            print(f"{rel:55s} {ran:3d}/{n:<3d} blocks run  {status}")
        for p in problems:
            print("   - " + p.replace("\n", "\n     "))
        total_problems += len(problems)
    print(f"\n{total_problems} problem(s)")
    sys.exit(1 if total_problems else 0)


if __name__ == "__main__":
    main()
