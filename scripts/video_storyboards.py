"""Storyboards for scripts/make_videos.py. Every number comes from the PLPL data."""

GOLD = (242, 184, 75)
GREEN = (108, 214, 140)
RED = (240, 113, 103)
BLUE = (125, 196, 250)
TEAL = (94, 210, 200)
MUTED = (125, 136, 166)


def row(*cells, style=None, cell=None):
    r = {"cells": list(cells)}
    if style:
        r["style"] = style
    if cell:
        r["cell"] = cell
    return r


# ------------------------------------------------------------------ Module 2: keys
LOANS = ["loan_id", "item_id", "patron_id", "checked_out"]
loans_rows = [(13319, 1842, 36, "2024-11-12"), (39100, 1018, 36, "2026-02-16"), (59816, 184, 36, "2026-10-24")]
PATRONS = ["patron_id", "display_name"]
ITEMS = ["item_id", "title_id", "branch_id"]


def loans_table(style=None, cell=None):
    return {"kind": "table", "label": "loans", "sub": "one row per checkout", "cols": LOANS,
            "rows": [row(*r, style=style, cell=cell) for r in loans_rows], "dot": BLUE}


keys = {
    "module": 2, "title": "One Fact, One Place",
    "blurb": "How keys connect tables so that each fact is stored exactly once.",
    "steps": [
        {"pill": "Rows and ids", "layout": "lr",
         "caption": "Each row in loans is one checkout. It doesn't store the patron's name or the book's title, only ids that point to other tables.",
         "panels": [loans_table(),
                    {"kind": "bullets", "label": "what a loan needs", "items": ["Who borrowed it?", "Which copy?", "When?"]}]},
        {"pill": "Follow the key", "layout": "l2r",
         "caption": "patron_id is a foreign key. It points to exactly one row in patrons, where each patron's name is stored once.",
         "panels": [loans_table(cell={2: "hl"}),
                    {"kind": "table", "label": "patrons", "cols": PATRONS,
                     "rows": [row(35, "Fatima Novak", style="dim"), row(36, "Mateo Kowalski", style="hl"), row(37, "Ava Chen", style="dim")]},
                    {"kind": "table", "label": "items", "cols": ITEMS,
                     "rows": [row(184, 67, 6, style="dim"), row(1018, 381, 6, style="dim"), row(1842, 753, 6, style="dim")]}]},
        {"pill": "Follow the key", "layout": "l2r",
         "caption": "item_id points to items, which records which title each copy is and which branch owns it. Each hop follows a foreign key to a primary key.",
         "panels": [loans_table(cell={1: "hl"}),
                    {"kind": "table", "label": "patrons", "cols": PATRONS,
                     "rows": [row(35, "Fatima Novak", style="dim"), row(36, "Mateo Kowalski"), row(37, "Ava Chen", style="dim")]},
                    {"kind": "table", "label": "items", "cols": ITEMS,
                     "rows": [row(184, 67, 6, style="hl"), row(1018, 381, 6, style="hl"), row(1842, 753, 6, style="hl")]}]},
        {"pill": "Change one row", "layout": "l2r",
         "caption": "Mateo asks the library to use his preferred name. One row changes, and every one of his loans reflects it immediately.",
         "panels": [loans_table(style="new"),
                    {"kind": "table", "label": "patrons", "cols": PATRONS,
                     "rows": [row(35, "Fatima Novak", style="dim"), row(36, "Matt Kowalski", style="new", cell={1: "new"}), row(37, "Ava Chen", style="dim")]},
                    {"kind": "table", "label": "items", "cols": ITEMS,
                     "rows": [row(184, 67, 6, style="dim"), row(1018, 381, 6, style="dim"), row(1842, 753, 6, style="dim")]}]},
        {"pill": "The copy-paste version", "layout": "full",
         "caption": "Now imagine a design that copies the patron's name into every loan instead of storing an id.",
         "panels": [{"kind": "table", "label": "loans_with_names", "sub": "a poor design", "dot": RED,
                     "cols": ["loan_id", "item_id", "patron_name", "checked_out"],
                     "rows": [row(13319, 1842, "Mateo Kowalski", "2024-11-12"), row(39100, 1018, "Mateo Kowalski", "2026-02-16"),
                              row(59816, 184, "Mateo Kowalski", "2026-10-24")]}]},
        {"pill": "The copy-paste version", "layout": "full",
         "caption": "Update two copies and miss the third, and the database contradicts itself. Which name is right? There's no way to tell.",
         "panels": [{"kind": "table", "label": "loans_with_names", "sub": "a poor design", "dot": RED,
                     "cols": ["loan_id", "item_id", "patron_name", "checked_out"],
                     "rows": [row(13319, 1842, "Matt Kowalski", "2024-11-12", cell={2: "new"}),
                              row(39100, 1018, "Matt Kowalski", "2026-02-16", cell={2: "new"}),
                              row(59816, 184, "Mateo Kowalski", "2026-10-24", style="bad", cell={2: "bad"})],
                     "note": "An update anomaly: the same fact, stored three times, now disagrees.", "note_color": RED}]},
        {"key": "Store each fact once, and connect tables with keys.",
         "sub": "Primary keys identify rows; foreign keys point to them. That's what keeps a relational database consistent when things change."},
    ],
}

# ------------------------------------------------------------------ Module 4: normalization
SIGN = ["card_number", "name", "phones", "home_branch", "branch_address"]
sign_rows = [("…0042", "Rosa Ali", "312-555-5547; 773-555-0198", "Southside", "9301 Halsted St"),
             ("…0099", "Nakula", "312-555-9703", "Riverbend", "3555 River Rd"),
             ("…0149", "José Yamamoto", "312-555-8346", "Southside", "9301 Halsted St"),
             ("…0150", "Lu Mensah", None, "Southside", "9310 Halsted St")]


def signups(cols=SIGN, rows=sign_rows, styles=None, cells=None, label="signups", sub="one row per new patron", size=26):
    out = []
    for k, r in enumerate(rows):
        out.append(row(*[r[SIGN.index(c)] for c in cols], style=(styles or {}).get(k), cell=(cells or {}).get(k)))
    return {"kind": "table", "label": label, "sub": sub, "cols": cols, "rows": out, "size": size}


normalize = {
    "module": 4, "title": "Taking Apart a Messy Table",
    "blurb": "A wide sign-up table is normalized, step by step, into tables that each store one kind of fact.",
    "steps": [
        {"pill": "The messy table",
         "caption": "Library card sign-ups, one row per patron. It looks tidy. Let's look closer.",
         "panels": [signups()]},
        {"pill": "Problem 1",
         "caption": "Rosa has two phone numbers in one cell. You can't search, sort, or check them one by one. That breaks First Normal Form: one value per cell.",
         "panels": [signups(cells={0: {2: "bad"}})]},
        {"pill": "Fix 1: 1NF", "layout": "rl",
         "caption": "Move phones to their own table: one phone per row, linked to the patron by card number. A patron can now have any number of phones.",
         "panels": [signups(cols=["card_number", "name", "home_branch", "branch_address"], size=25),
                    {"kind": "table", "label": "patron_phones", "cols": ["card_number", "phone"], "dot": GREEN,
                     "rows": [row("…0042", "312-555-5547", style="new"), row("…0042", "773-555-0198", style="new"),
                              row("…0099", "312-555-9703", style="new"), row("…0149", "312-555-8346", style="new")]}]},
        {"pill": "Problem 2", "layout": "rl",
         "caption": "The branch address repeats for every patron, and one copy already disagrees. The address depends on the branch, not on the patron.",
         "panels": [signups(cols=["card_number", "name", "home_branch", "branch_address"], size=25,
                            cells={0: {3: "hl"}, 2: {3: "hl"}, 3: {3: "bad"}}),
                    {"kind": "table", "label": "patron_phones", "cols": ["card_number", "phone"], "dot": GREEN,
                     "rows": [row("…0042", "312-555-5547"), row("…0042", "773-555-0198"),
                              row("…0099", "312-555-9703"), row("…0149", "312-555-8346")]}]},
        {"pill": "Fix 2: 3NF", "layout": "three",
         "caption": "Give branches their own table. Each address is stored once, and patrons simply point to their branch with a foreign key.",
         "panels": [{"kind": "table", "label": "patrons", "cols": ["card", "name", "branch_id"], "size": 24,
                     "rows": [row("…0042", "Rosa Ali", 6, cell={2: "new"}), row("…0099", "Nakula", 3, cell={2: "new"}),
                              row("…0149", "José Yamamoto", 6, cell={2: "new"}), row("…0150", "Lu Mensah", 6, cell={2: "new"})]},
                    {"kind": "table", "label": "patron_phones", "cols": ["card", "phone"], "size": 24, "dot": GREEN,
                     "rows": [row("…0042", "312-555-5547"), row("…0042", "773-555-0198"),
                              row("…0099", "312-555-9703"), row("…0149", "312-555-8346")]},
                    {"kind": "table", "label": "branches", "cols": ["branch_id", "name", "address"], "size": 22, "dot": BLUE,
                     "rows": [row(3, "Riverbend", "3555 River Rd", style="new"), row(6, "Southside", "9301 Halsted St", style="new")]}]},
        {"pill": "The result", "layout": "three",
         "caption": "Three small tables, each about one thing. Nothing is lost: a join puts the original view back together whenever you need it.",
         "panels": [{"kind": "table", "label": "patrons", "cols": ["card", "name", "branch_id"], "size": 24,
                     "rows": [row("…0042", "Rosa Ali", 6), row("…0099", "Nakula", 3), row("…0149", "José Yamamoto", 6), row("…0150", "Lu Mensah", 6)]},
                    {"kind": "table", "label": "patron_phones", "cols": ["card", "phone"], "size": 24, "dot": GREEN,
                     "rows": [row("…0042", "312-555-5547"), row("…0042", "773-555-0198"), row("…0099", "312-555-9703"), row("…0149", "312-555-8346")]},
                    {"kind": "table", "label": "branches", "cols": ["branch_id", "name", "address"], "size": 22, "dot": BLUE,
                     "rows": [row(3, "Riverbend", "3555 River Rd"), row(6, "Southside", "9301 Halsted St")]}]},
        {"key": "Normalize so that every fact lives in exactly one place.",
         "sub": "One value per cell (1NF). Every column depends on the whole key (2NF), and on nothing but the key (3NF)."},
    ],
}

# ------------------------------------------------------------------ Module 7: joins
NB = ["Old Town", "Northfield", "Riverbend", "Eastgate", "Westlake", "Southside", "Cedar Park", "Harbor Heights"]
BR = ["Central Library", "Northfield Branch", "Riverbend Branch", "Eastgate Branch", "Westlake Branch", "Southside Branch"]


def join_code(kind, where=False, hl=()):
    lines = ["SELECT n.name AS neighborhood,", "       b.name AS branch", "FROM neighborhoods AS n",
             f"{kind} JOIN branches AS b", "  ON b.neighborhood_id = n.neighborhood_id"]
    if where:
        lines.append("WHERE b.branch_id IS NULL")
    lines[-1] += ";"
    return {"kind": "code", "label": "query", "lines": lines, "hl": list(hl), "size": 29}


joins = {
    "module": 7, "title": "Who Disappears in a JOIN?",
    "blurb": "An inner join quietly drops rows with no match; a left join keeps them, and shows who is missing.",
    "steps": [
        {"pill": "Two tables", "layout": "half",
         "caption": "Eight neighborhoods, six branches. Which neighborhood does each branch serve?",
         "panels": [{"kind": "table", "label": "neighborhoods", "cols": ["id", "name"], "rows": [row(i + 1, n) for i, n in enumerate(NB)]},
                    {"kind": "table", "label": "branches", "cols": ["name", "neighborhood_id"], "dot": BLUE,
                     "rows": [row(b, i + 1) for i, b in enumerate(BR)]}]},
        {"pill": "INNER JOIN", "layout": "half",
         "caption": "An INNER JOIN keeps only rows that have a match on both sides. Six rows come back.",
         "panels": [join_code("INNER", hl=[4, 5]),
                    {"kind": "table", "label": "result", "sub": "6 rows", "cols": ["neighborhood", "branch"], "dot": GREEN,
                     "rows": [row(NB[i], BR[i]) for i in range(6)]}]},
        {"pill": "Who's missing?", "layout": "half",
         "caption": "Cedar Park and Harbor Heights have no branch, so they simply vanished. A report built on this query would never mention them.",
         "panels": [{"kind": "table", "label": "neighborhoods", "cols": ["id", "name"],
                     "rows": [row(i + 1, n, style="bad" if i >= 6 else "dim") for i, n in enumerate(NB)]},
                    {"kind": "table", "label": "result", "sub": "6 rows", "cols": ["neighborhood", "branch"], "dot": GREEN,
                     "rows": [row(NB[i], BR[i]) for i in range(6)]}]},
        {"pill": "LEFT JOIN", "layout": "half",
         "caption": "A LEFT JOIN keeps every row from the left table. Where there's no match, the branch columns come back NULL.",
         "panels": [join_code("LEFT", hl=[4]),
                    {"kind": "table", "label": "result", "sub": "8 rows", "cols": ["neighborhood", "branch"], "dot": GREEN,
                     "rows": [row(NB[i], BR[i] if i < 6 else None, style="hl" if i >= 6 else None) for i in range(8)]}]},
        {"pill": "Find the gaps", "layout": "half",
         "caption": "Add WHERE b.branch_id IS NULL and the query returns exactly the neighborhoods without a library.",
         "panels": [join_code("LEFT", where=True, hl=[6]),
                    {"kind": "table", "label": "result", "sub": "2 rows", "cols": ["neighborhood", "branch"], "dot": GREEN,
                     "rows": [row("Cedar Park", None, style="hl"), row("Harbor Heights", None, style="hl")]}]},
        {"key": "INNER JOIN shows who matched. LEFT JOIN shows who didn't.",
         "sub": "When the rows with no match are part of the story, use a LEFT JOIN and look closely at the NULLs."},
    ],
}

# ------------------------------------------------------------------ Module 7: window functions
BL = [("Southside Branch", 15188, 23.7, 1), ("Northfield Branch", 14049, 22.0, 2), ("Central Library", 9324, 14.6, 3),
      ("Eastgate Branch", 9190, 14.4, 4), ("Westlake Branch", 9036, 14.1, 5), ("Riverbend Branch", 7213, 11.3, 6)]
WCODE = ["SELECT b.name,", "       count(*) AS loans", "FROM loans AS l", "JOIN branches AS b", "  ON b.branch_id = l.checkout_branch_id",
         "GROUP BY b.name", "ORDER BY loans DESC;"]


def wcode(extra, hl):
    lines = WCODE[:2]
    lines[1] = lines[1] + ","  if extra else lines[1]
    lines = lines + extra + WCODE[2:]
    return {"kind": "code", "label": "query", "lines": lines, "hl": hl, "size": 25}


window = {
    "module": 7, "title": "GROUP BY Collapses, OVER Keeps",
    "blurb": "Window functions add totals, shares, and rankings to every row without collapsing them.",
    "steps": [
        {"pill": "GROUP BY", "layout": "rl",
         "caption": "GROUP BY turns 64,000 loans into one row per branch.",
         "panels": [wcode([], [5]),
                    {"kind": "table", "label": "result", "cols": ["name", "loans"], "dot": GREEN,
                     "rows": [row(n, f"{c:,}") for n, c, _, _ in BL]}]},
        {"pill": "Compared to what?", "layout": "rl",
         "caption": "Southside handled 15,188 loans. Is that a lot? A reader can't tell without knowing the total.",
         "panels": [wcode([], []),
                    {"kind": "table", "label": "result", "cols": ["name", "loans"], "dot": GREEN,
                     "rows": [row(n, f"{c:,}", style="hl" if k == 0 else None) for k, (n, c, _, _) in enumerate(BL)]}]},
        {"pill": "OVER ()", "layout": "rl",
         "caption": "A window function calculates across rows without collapsing them. OVER () means the whole result is one window, so every row gets the total.",
         "panels": [wcode(["       sum(count(*)) OVER () AS total"], [3]),
                    {"kind": "table", "label": "result", "cols": ["name", "loans", "total"], "dot": GREEN,
                     "rows": [row(n, f"{c:,}", "64,000", cell={2: "new"}) for n, c, _, _ in BL]}]},
        {"pill": "Shares", "layout": "rl",
         "caption": "Divide by the window total and every branch gets its share: Southside handled 23.7% of all loans, more than any other branch.",
         "panels": [wcode(["       round(100.0 * count(*)", "             / sum(count(*)) OVER (), 1) AS pct"], [3, 4]),
                    {"kind": "table", "label": "result", "cols": ["name", "loans", "pct"], "dot": GREEN,
                     "rows": [row(n, f"{c:,}", p, cell={2: "new"}, style="hl" if k == 0 else None) for k, (n, c, p, _) in enumerate(BL)]}]},
        {"pill": "Rankings", "layout": "rl",
         "caption": "Put ORDER BY inside OVER to rank rows. Add PARTITION BY to restart the ranking within each group, such as top titles per branch.",
         "panels": [wcode(["       rank() OVER (ORDER BY count(*) DESC)", "         AS rnk"], [3, 4]),
                    {"kind": "table", "label": "result", "cols": ["name", "loans", "rnk"], "dot": GREEN,
                     "rows": [row(n, f"{c:,}", r, cell={2: "new"}) for n, c, _, r in BL]}]},
        {"key": "GROUP BY summarizes. Window functions add context to every row.",
         "sub": "Use OVER () for totals and shares, ORDER BY for rankings and running totals, and PARTITION BY to start over in each group."},
    ],
}

# ------------------------------------------------------------------ Module 8: transactions
TX = ["BEGIN;", "INSERT INTO loans (item_id, patron_id, ...)", "  VALUES (1796, 3851, ...);",
      "UPDATE items SET status = 'on_loan'", "  WHERE item_id = 1796;", "UPDATE holds SET filled_at = now()",
      "  WHERE hold_id = 6033;", "COMMIT;"]


def tx_state(loan=None, item="available", hold=None, loan_style=None, item_style=None, hold_style=None):
    return [
        {"kind": "table", "label": "loans", "sub": "newest", "size": 25, "dot": BLUE,
         "cols": ["loan_id", "item_id", "patron_id"],
         "rows": [row(64000, 1696, 252, style="dim")] + ([row(64001, 1796, 3851, style=loan_style)] if loan else [])},
        {"kind": "table", "label": "items", "size": 25, "dot": BLUE, "cols": ["item_id", "status"],
         "rows": [row(1796, item, style=item_style)]},
        {"kind": "table", "label": "holds", "size": 25, "dot": BLUE, "cols": ["hold_id", "patron_id", "filled_at"],
         "rows": [row(6033, 3851, hold, style=hold_style)]},
    ]


def tx_code(hl=(), bad=(), dim=(), lines=TX):
    return {"kind": "code", "label": "checkout", "lines": lines, "hl": list(hl), "bad": list(bad), "dim": list(dim), "size": 25}


TX_CRASH = TX[:5] + ["UPDATE holds SET filled_at = now()", "  -- power failure!", ""]

transactions = {
    "module": 8, "title": "All or Nothing",
    "blurb": "A checkout is three changes that must succeed or fail together. Watch a transaction commit, then watch one roll back.",
    "steps": [
        {"pill": "Three changes", "layout": "l3r",
         "caption": "Checking out a book someone had on hold takes three changes: record the loan, mark the item as out, and fill the hold. All three must happen, or none.",
         "panels": [tx_code()] + tx_state()},
        {"pill": "Step 1", "layout": "l3r",
         "caption": "BEGIN starts a transaction. The new loan row exists, but only inside this transaction. Nobody else can see it yet.",
         "panels": [tx_code(hl=[1, 2, 3])] + tx_state(loan=True, loan_style="new")},
        {"pill": "Step 2", "layout": "l3r",
         "caption": "The item is marked as on loan, still inside the same transaction.",
         "panels": [tx_code(hl=[4, 5])] + tx_state(loan=True, loan_style="new", item="on_loan", item_style="new")},
        {"pill": "Step 3", "layout": "l3r",
         "caption": "The patron's hold is marked as filled.",
         "panels": [tx_code(hl=[6, 7])] + tx_state(loan=True, loan_style="new", item="on_loan", item_style="new", hold="2026-11-30 15:00", hold_style="new")},
        {"pill": "COMMIT", "layout": "l3r",
         "caption": "COMMIT makes all three changes permanent and visible to everyone at the same moment.",
         "panels": [tx_code(hl=[8])] + tx_state(loan=True, item="on_loan", hold="2026-11-30 15:00")},
        {"pill": "What if it fails?", "layout": "l3r",
         "caption": "Now run it again, but suppose the power fails after step 2. The loan and the item have changed. The hold has not.",
         "panels": [tx_code(hl=[1, 2, 3, 4, 5], bad=[7], lines=TX_CRASH)] + tx_state(loan=True, loan_style="new", item="on_loan", item_style="new", hold_style="bad")},
        {"pill": "ROLLBACK", "layout": "l3r",
         "caption": "The transaction never committed, so PostgreSQL undoes all of it: no loan, the item is still available, the hold still waits. Never half done.",
         "panels": [tx_code(dim=[1, 2, 3, 4, 5, 6, 7], lines=TX_CRASH)] + tx_state()},
        {"key": "A transaction is all or nothing.",
         "sub": "BEGIN, make the changes, then COMMIT to keep them all or ROLLBACK to undo them all. Atomicity protects the data, and the patron at the desk."},
    ],
}

# ------------------------------------------------------------------ Module 8: indexes
COLS, ROWS = 32, 15
FOUND = [17, 61, 103, 140, 166, 199, 231, 262, 300, 331, 358, 402, 421, 447, 470]
N = COLS * ROWS
Q = ["SELECT started_at, minutes", "FROM computer_sessions", "WHERE patron_id = 42;"]

indexes = {
    "module": 8, "title": "Finding 15 Rows in 44,491",
    "blurb": "Why a sequential scan is slow, how an index helps, and how to prove it with EXPLAIN ANALYZE.",
    "steps": [
        {"pill": "The question", "layout": "rl",
         "caption": "Patron 42's public-computer sessions are somewhere in a table of 44,491 rows. Each dot stands for about 90 rows.",
         "panels": [{"kind": "code", "label": "query", "lines": Q, "size": 30},
                    {"kind": "dots", "label": "computer_sessions", "sub": "44,491 rows", "cols": COLS, "rows": ROWS, "found": FOUND}]},
        {"pill": "Sequential scan", "layout": "rl",
         "caption": "With no index on patron_id, PostgreSQL has to read the table from start to finish, checking every row.",
         "panels": [{"kind": "code", "label": "query", "lines": Q, "size": 30},
                    {"kind": "dots", "label": "computer_sessions", "sub": "reading…", "cols": COLS, "rows": ROWS, "found": FOUND, "scanned": N // 2}]},
        {"pill": "Sequential scan", "layout": "rl",
         "caption": "It read 44,491 rows to keep 15. EXPLAIN ANALYZE shows the evidence: 44,476 rows removed by the filter, 1.88 milliseconds.",
         "panels": [{"kind": "code", "label": "EXPLAIN ANALYZE", "numbers": False, "size": 25, "hl": [3],
                     "lines": ["Seq Scan on computer_sessions", "  Filter: (patron_id = 42)", "  Rows Removed by Filter: 44476",
                               "Execution Time: 1.88 ms"]},
                    {"kind": "dots", "label": "computer_sessions", "sub": "every row read", "cols": COLS, "rows": ROWS, "found": FOUND, "scanned": N,
                     "note": "15 matches", "note_color": GREEN}]},
        {"pill": "Create an index", "layout": "rl",
         "caption": "An index is a sorted lookup list of patron_id values, each pointing to where its rows live, like the index at the back of a book.",
         "panels": [{"kind": "code", "label": "query", "size": 25,
                     "lines": ["CREATE INDEX idx_sessions_patron", "  ON computer_sessions (patron_id);", "ANALYZE computer_sessions;"], "hl": [1, 2]},
                    {"kind": "table", "label": "idx_sessions_patron", "sub": "sorted", "cols": ["patron_id", "where the rows are"], "dot": GREEN,
                     "rows": [row(40, "rows 812, 9 044, …", style="dim"), row(41, "rows 77, 30 510, …", style="dim"),
                              row(42, "15 rows: 1 507, 5 433, …", style="hl"), row(43, "rows 2 960, …", style="dim"),
                              row(44, "rows 401, 18 222, …", style="dim")]}]},
        {"pill": "Index scan", "layout": "rl",
         "caption": "Now PostgreSQL looks up 42 in the index and jumps straight to those 15 rows. 1.88 milliseconds becomes 0.09: about 20 times faster.",
         "panels": [{"kind": "code", "label": "EXPLAIN ANALYZE", "numbers": False, "size": 25, "hl": [2, 4],
                     "lines": ["Bitmap Heap Scan on computer_sessions", "  -> Bitmap Index Scan on", "     idx_sessions_patron",
                               "Execution Time: 0.09 ms"]},
                    {"kind": "dots", "label": "computer_sessions", "sub": "only 15 rows read", "cols": COLS, "rows": ROWS, "found": FOUND, "touched": FOUND,
                     "note": "15 matches, nothing else touched", "note_color": GREEN}]},
        {"pill": "The trade-off", "layout": "full",
         "caption": "Indexes aren't free. Index the columns your queries filter, join, and sort on, then measure, and report both sides of the trade.",
         "panels": [{"kind": "bullets", "label": "what an index costs", "size": 34,
                     "items": ["Every INSERT, UPDATE, and DELETE must update the index too, so writes get slower.",
                               "Each index takes disk space.",
                               "Small tables and columns with only a few distinct values rarely benefit.",
                               "!Foreign keys are not indexed automatically in PostgreSQL. Add those yourself."]}]},
        {"key": "Indexes trade a little write speed for much faster reads.",
         "sub": "Add one when a query reads many rows to keep a few, then prove it helped with EXPLAIN ANALYZE, before and after."},
    ],
}

# ------------------------------------------------------------------ Module 13: disaggregation
WAITS = [("Eastgate", 23.6, "$41,900"), ("Southside", 23.3, "$38,700"), ("Riverbend", 16.1, "$71,200"),
         ("Westlake", 15.4, "$83,600"), ("Northfield", 11.7, "$138,500"), ("Central Library", 9.4, "$112,000")]


def wait_bars(highlight=False, incomes=False):
    items = []
    for k, (n, v, inc) in enumerate(WAITS):
        colr = BLUE
        if highlight:
            colr = GOLD if k < 2 else MUTED
        items.append({"label": n, "value": v, "text": f"{v} days", "color": colr,
                      **({"note": f"income {inc}"} if incomes else {})})
    return {"kind": "bars", "label": "average hold wait by pickup branch", "items": items, "max": 26,
            "line": 18.2, "line_label": "system average: 18.2 days", "dot": GOLD}


average = {
    "module": 13, "title": "The Average Hides the Gap",
    "blurb": "One system-wide number looks fine; broken down by branch, it reveals who waits longest.",
    "poster": 2,
    "steps": [
        {"pill": "One number",
         "caption": "Across the whole system, a hold takes about 18 days to fill. That sounds acceptable.",
         "panels": [{"kind": "big", "label": "average hold wait, all branches", "text": "18.2 days",
                     "lines": ["SELECT avg(filled_at - placed_at) FROM holds;"]}]},
        {"pill": "GROUP BY branch",
         "caption": "Break the same number down by pickup branch and the picture changes.",
         "panels": [wait_bars()]},
        {"pill": "Who waits",
         "caption": "Patrons at Eastgate and Southside wait more than three weeks: about two and a half times as long as patrons at the Central Library.",
         "panels": [wait_bars(highlight=True)]},
        {"pill": "Add context",
         "caption": "These two branches serve the lowest-income neighborhoods, and they have the smallest collections in the system.",
         "panels": [wait_bars(highlight=True, incomes=True)]},
        {"pill": "Pattern, not proof",
         "caption": "This shows a pattern, not its cause. Collection size, demand, and distance all play a part. But a gap you never measure is a gap you never fix.",
         "panels": [wait_bars(highlight=True, incomes=True)]},
        {"key": "Disaggregate. Averages hide who is left out.",
         "sub": "GROUP BY is an equity tool: break every important measure down by the groups you serve, and look at who is at the bottom."},
    ],
}

VIDEOS = {
    "module02-keys": keys,
    "module04-normalization": normalize,
    "module07-joins": joins,
    "module07-window-functions": window,
    "module08-transactions": transactions,
    "module08-indexes": indexes,
    "module13-averages": average,
}
