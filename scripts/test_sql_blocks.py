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
SKIP_PATTERNS = [r"\btable_name\b", r"FROM table\b", r"\btable1\b", r"\bcte_name\b", r"^\\", r"-- (DON.T|NO )", r"-- \(simplifi", r"\$1\b", r"CREATE EXTENSION vector", r"\bDATABASE\b",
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
    # Run the whole chapter in ONE session, the way a student works through a page in a
    # single DBeaver editor: transactions and SET ROLE carry over from block to block.
    script, kept = ["\\set ON_ERROR_STOP 0", "SET search_path TO practice, library, public;"], []
    for i, b in enumerate(blocks, 1):
        if ";" not in b or any(re.search(p, b, re.M) for p in SKIP_PATTERNS):
            continue
        sql = b
        if "CREATE TABLE signups_raw" in sql:
            sql += f"\n\\copy practice.signups_raw FROM '{MESSY}' WITH (FORMAT csv, HEADER true)\n"
        script.append(f"\\echo @@BLOCK {i}")
        script.append(sql)
        kept.append((i, b))
    env = dict(os.environ)
    # merge stderr into stdout so each error lands after its block's @@BLOCK marker
    merged = subprocess.run(["bash", "-c", f'psql -X -q -d "{db}" 2>&1'], input="\n".join(script),
                            capture_output=True, text=True, env=env).stdout
    errors_by_block, current = {}, None
    for line in merged.splitlines():
        m = re.match(r"@@BLOCK (\d+)$", line)
        if m:
            current = int(m.group(1))
        elif "ERROR:" in line and current is not None:
            errors_by_block.setdefault(current, []).append(line.split("ERROR:", 1)[1].strip())
    problems, ran = [], len(kept)
    for i, b in kept:
        expect_error = bool(re.search(r"--\s*(ERROR|Error)\b", b))
        errs = errors_by_block.get(i, [])
        if expect_error and not errs:
            problems.append(f"block {i}: expected an error but it succeeded\n{b[:200]}")
        elif not expect_error and errs:
            problems.append(f"block {i}: {errs[0]}\n{b[:300]}")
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
