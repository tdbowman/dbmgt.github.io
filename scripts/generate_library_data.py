"""Generate the synthetic Prairie Lakes Public Library (PLPL) data.

Writes:
  data/library/library_db.sql        schema + data in one file (the file students load)
  data/library/csv/<table>.csv       every table as CSV (for import practice)
  data/library/patron_signups_messy.csv  a deliberately dirty file for Module 4

The data is fictional. A few patterns are built in on purpose so that
students have something real to find in Modules 7, 8, 12, and 13:
  * Collections are not spread evenly: branches in higher-income
    neighborhoods hold more items per resident.
  * Public computer use is heaviest where fewer homes have internet.
  * Overdue fines fell hardest on lower-income neighborhoods, and many
    cards there were blocked, until PLPL went fine-free on 2025-07-01.
  * Holds take longer to fill at branches with smaller collections.
  * Borrowing in lower-income neighborhoods rises after the fine-free change.

Run from the repository root:  python3 scripts/generate_library_data.py
"""
import csv
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

random.seed(251)
OUT = Path("data/library")
(OUT / "csv").mkdir(parents=True, exist_ok=True)
CT = timezone(timedelta(hours=-6))
START, END = date(2024, 1, 2), date(2026, 11, 30)
FINE_FREE = date(2025, 7, 1)

# ---------------------------------------------------------------- reference data
NEIGHBORHOODS = [  # name, zip, median income, % households without home internet
    ("Old Town",       "60601", 112000, 4.5),
    ("Northfield",     "60614", 138500, 3.1),
    ("Riverbend",      "60618",  71200, 11.8),
    ("Eastgate",       "60623",  41900, 27.4),
    ("Westlake",       "60634",  83600, 8.9),
    ("Southside",      "60628",  38700, 31.2),
    ("Cedar Park",     "60629",  52300, 19.6),
    ("Harbor Heights", "60640",  96100, 7.2),
]
BRANCHES = [  # name, neighborhood index, address, opened, computers, collection weight
    ("Central Library",   0, "400 State Street",       "1962-09-15", 60, 3.2),
    ("Northfield Branch", 1, "2210 Lincoln Avenue",    "1998-04-11", 16, 1.6),
    ("Riverbend Branch",  2, "3555 River Road",        "1974-06-01", 18, 1.0),
    ("Eastgate Branch",   3, "1840 Ogden Avenue",      "1981-02-20", 24, 0.6),
    ("Westlake Branch",   4, "5170 Irving Park Road",  "2005-10-03", 14, 1.1),
    ("Southside Branch",  5, "9301 Halsted Street",    "1969-11-08", 26, 0.55),
]
# where patrons live (index into NEIGHBORHOODS), roughly by population
HOME_WEIGHTS = [0.08, 0.13, 0.14, 0.17, 0.12, 0.16, 0.12, 0.08]
NEAREST_BRANCH = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 5, 7: 1}

SUBJECTS = ["Fiction", "Mystery", "Science fiction", "Fantasy", "Romance", "Historical fiction",
            "Graphic novels", "Poetry", "Biography", "History", "Chicago (Ill.)", "Cooking",
            "Health", "Science", "Computers", "Business", "Job hunting", "Immigration",
            "English language--Study and teaching", "Spanish language materials",
            "Picture books", "Young adult fiction", "Parenting", "Gardening", "Travel",
            "Civil rights", "Climate change", "Music", "Sports", "Self-help"]

# Name parts. Includes names that break the "first name + last name" assumption
# on purpose (see Module 13): mononyms, family-name-first, two surnames,
# hyphens, apostrophes, particles, and non-ASCII letters.
GIVEN = ["Maria", "José", "Aaliyah", "Wei", "Olumide", "Siobhan", "Priya", "Mateo", "Fatima",
         "Darnell", "Hana", "Jakub", "Nguyen", "Ana Lucía", "Kwame", "Yuki", "Tomás", "Imani",
         "Lars", "Zainab", "Dmitri", "Lupe", "Jamal", "Mei", "Chiara", "Andrés", "Keisha",
         "Bogdan", "Rosa", "Tariq", "Emily", "Michael", "Sarah", "David", "Grace", "Ethan",
         "Sofía", "Noah", "Ava", "Liam", "Zoë", "Ngozi", "Ximena", "Hyun-woo", "Ayşe", "Søren"]
FAMILY = ["García", "Johnson", "Kowalski", "Okafor", "Nguyen", "Patel", "O'Brien", "Smith",
          "Hernández López", "Kim", "Washington", "Rossi", "Abdullah", "Novak", "Jackson",
          "Chen", "Mensah", "Martínez", "Wiśniewski", "Brown", "Yamamoto", "Davis",
          "St. John", "Ramírez-Flores", "Ali", "van der Berg", "Haddad", "Williams",
          "Pérez", "Lee", "Thompson", "Muñoz", "Adeyemi", "Zhang", "Murphy", "Ivanova"]
MONONYMS = ["Sukarno", "Aung", "Nakula", "Wirawan", "Tenzin", "Elif"]

WORDS_A = ["Silent", "Last", "Hidden", "Northern", "Broken", "Small", "Bright", "Long", "Lost",
           "Quiet", "Wild", "Paper", "Iron", "Golden", "Distant", "Little", "Second", "Open"]
WORDS_B = ["River", "Garden", "Archive", "Harbor", "Season", "Library", "Prairie", "Kitchen",
           "Map", "Signal", "Orchard", "Station", "Lantern", "Bridge", "Window", "Index", "Shore"]
NONFIC = ["A Field Guide to {}", "Understanding {}", "The Story of {}", "{} for Everyone",
          "Getting Started with {}", "{}: A History"]
NONFIC_TOPIC = ["Data", "Gardening", "the Great Lakes", "Personal Finance", "Chicago Neighborhoods",
                "Immigration Law", "Python", "Small Business", "Healthy Cooking", "Civil Rights",
                "Climate", "Job Interviews", "Spanish Grammar", "Jazz", "Baseball", "Parenting"]


def ts(d: date, hour_lo=9, hour_hi=20):
    return datetime(d.year, d.month, d.day, random.randint(hour_lo, hour_hi),
                    random.randint(0, 59), random.randint(0, 59), tzinfo=CT)


def rand_date(a: date, b: date):
    return a + timedelta(days=random.randint(0, (b - a).days))


def isbn13(n):
    core = f"978{n:09d}"
    total = sum((1 if i % 2 == 0 else 3) * int(c) for i, c in enumerate(core))
    return core + str((10 - total % 10) % 10)


# ---------------------------------------------------------------- build rows
tables = {}

tables["neighborhoods"] = [(i + 1, n, z, inc, net) for i, (n, z, inc, net) in enumerate(NEIGHBORHOODS)]
tables["branches"] = [(i + 1, n, nb + 1, addr, opened, pcs)
                      for i, (n, nb, addr, opened, pcs, _) in enumerate(BRANCHES)]

tables["subjects"] = [(i + 1, s) for i, s in enumerate(SUBJECTS)]

# authors
authors, seen = [], set()
while len(authors) < 520:
    r = random.random()
    if r < 0.03:
        g, f = None, None
        disp = sort = random.choice(MONONYMS) + random.choice(["", " Putra", " Dewi"]).strip()
    else:
        g, f = random.choice(GIVEN), random.choice(FAMILY)
        disp, sort = f"{g} {f}", f"{f}, {g}"
    if disp in seen:
        continue
    seen.add(disp)
    authors.append((len(authors) + 1, disp, sort))
tables["authors"] = authors

# titles
titles, title_authors, title_subjects = [], [], []
for tid in range(1, 901):
    fmt = random.choices(["book", "ebook", "audiobook", "dvd", "hotspot"], [70, 14, 9, 6, 1])[0]
    aud = random.choices(["adult", "teen", "juvenile"], [64, 14, 22])[0]
    if fmt == "hotspot":
        name = "Wi-Fi Hotspot (12-week loan)"
        aud = "adult"
    elif random.random() < 0.6:
        name = f"The {random.choice(WORDS_A)} {random.choice(WORDS_B)}"
        if random.random() < 0.25:
            name += f": A Novel"
    else:
        name = random.choice(NONFIC).format(random.choice(NONFIC_TOPIC))
    lang = random.choices(["eng", "spa", "pol", "chi", "ara"], [82, 12, 2, 2, 2])[0]
    year = None if fmt == "hotspot" else random.randint(1955, 2026)
    isbn = None if fmt in ("dvd", "hotspot") or random.random() < 0.03 else isbn13(tid * 7919)
    titles.append((tid, name, isbn, year, fmt, lang, aud))
    if fmt != "hotspot":
        for aid in random.sample(range(1, len(authors) + 1), random.choices([1, 2, 3], [80, 16, 4])[0]):
            title_authors.append((tid, aid, "author"))
        if lang != "eng" and random.random() < 0.5:
            title_authors.append((tid, random.randint(1, len(authors)), "translator"))
        if fmt == "audiobook":
            title_authors.append((tid, random.randint(1, len(authors)), "narrator"))
        subs = set(random.sample(range(1, len(SUBJECTS) + 1), random.choice([1, 2, 2, 3])))
        if lang == "spa":
            subs.add(SUBJECTS.index("Spanish language materials") + 1)
        if aud == "juvenile":
            subs.add(SUBJECTS.index("Picture books") + 1)
        title_subjects += [(tid, s) for s in sorted(subs)]
# de-duplicate (title, author, role)
title_authors = sorted(set(title_authors))
tables["titles"], tables["title_authors"], tables["title_subjects"] = titles, title_authors, title_subjects

# items: copies per title, distributed by branch collection weight
items, iid = [], 0
weights = [b[5] for b in BRANCHES]
popularity = {}
for t in titles:
    tid, fmt = t[0], t[4]
    pop = min(random.paretovariate(1.6), 10.0)
    popularity[tid] = pop
    copies = 1 if fmt == "ebook" else min(14, max(1, int(pop * 1.5)))
    for _ in range(copies):
        iid += 1
        br = random.choices(range(1, 7), weights)[0] if fmt != "ebook" else 1
        acq = rand_date(date(2005, 1, 1), date(2026, 10, 31))
        if t[3] and acq.year < t[3]:
            acq = rand_date(date(t[3], 1, 1), date(2026, 10, 31)) if t[3] < 2026 else date(2026, 6, 1)
        cost = {"book": 18, "ebook": 45, "audiobook": 55, "dvd": 22, "hotspot": 120}[fmt]
        items.append([iid, tid, br, f"3{iid:013d}", acq, round(cost * random.uniform(0.7, 1.4), 2), "available"])
items_by_branch = {b: [i for i in items if i[2] == b] for b in range(1, 7)}
item_pop = [popularity[i[1]] for i in items]

# patrons
patrons = []
for pid in range(1, 4001):
    nb = random.choices(range(8), HOME_WEIGHTS)[0]
    r = random.random()
    if r < 0.02:
        g, f = None, random.choice(MONONYMS)
        disp = f
    elif r < 0.05:  # family name first, as written in Chinese, Japanese, Korean, Hungarian...
        g, f = random.choice(["Wei", "Mei", "Yuki", "Hyun-woo", "Hana"]), random.choice(["Chen", "Zhang", "Kim", "Yamamoto", "Lee"])
        disp = f"{f} {g}"
    else:
        g, f = random.choice(GIVEN), random.choice(FAMILY)
        disp = f"{g} {f}"
    pref = random.choice(["Maggie", "Joe", "Ali", "Sam", "Lu", "Alex"]) if random.random() < 0.07 else None
    if pref:
        disp = f"{pref} {f}"
    email = None if random.random() < 0.16 else \
        f"{(g or f).split()[0].lower()}.{pid}@example.com".replace("é", "e").replace("í", "i").replace("ó", "o").replace("á", "a").replace("ñ", "n").replace("ö", "o").replace("ü", "u").replace("ş", "s").replace("ø", "o").replace("ë", "e")
    phone = None if random.random() < 0.1 else f"(312) 555-{random.randint(0, 9999):04d}"
    by = None if random.random() < 0.04 else random.randint(1938, 2021)
    home = NEAREST_BRANCH[nb] + 1 if random.random() < 0.8 else random.randint(1, 6)
    reg = rand_date(date(2009, 1, 1), date(2026, 11, 15))
    patrons.append([pid, f"2{pid:013d}", g, f, pref, disp, email, phone, by, nb + 1, home, reg, "active"])

# loans, fines
nb_income = {i + 1: n[2] for i, n in enumerate(NEIGHBORHOODS)}
loans, fines, lid, fid = [], [], 0, 0
patron_activity = [random.paretovariate(1.3) for _ in patrons]
unpaid_before_fine_free = {}
while lid < 64000:
    p = random.choices(patrons, patron_activity)[0]
    br = p[10] if random.random() < 0.75 else random.choices(range(1, 7), weights)[0]
    pool = items_by_branch[br]
    it = random.choices(pool, [popularity[i[1]] ** 0.3 for i in pool])[0]
    if it[4] > END:
        continue
    d = rand_date(max(START, it[4], p[11]), END)
    # Fines kept some lower-income patrons away; borrowing recovers after fine-free
    if d < FINE_FREE and nb_income[p[9]] < 60000 and random.random() < 0.25:
        continue
    out = ts(d)
    fmt = titles[it[1] - 1][4]
    period = 84 if fmt == "hotspot" else 7 if fmt == "dvd" else 21
    due = d + timedelta(days=period)
    renew = random.choices([0, 1, 2, 3], [70, 18, 8, 4])[0]
    due += timedelta(days=period * renew)
    income = nb_income[p[9]]
    late_p = 0.07 + (0.15 if income < 60000 else 0.03 if income < 90000 else 0)
    if fmt == "ebook":
        back = due
    elif random.random() < late_p:
        back = due + timedelta(days=int(random.expovariate(1 / 12)) + 1)
    else:
        back = d + timedelta(days=random.randint(1, (due - d).days))
    lid += 1
    returned = None if back > END else ts(back, 8, 21)
    if returned is None and random.random() < 0.6:
        returned = None
    loans.append([lid, it[0], p[0], br, out, due, returned, renew])
    # fines accrue only on items due before the fine-free date
    if fmt != "ebook" and due < FINE_FREE and back > due:
        days_late = min((back - due).days, 40)
        amount = round(days_late * (1.00 if fmt == "dvd" else 0.25), 2)
        if amount > 0:
            fid += 1
            assessed = min(back, FINE_FREE - timedelta(days=1))
            paid = None
            if random.random() < (0.75 if income >= 60000 else 0.30):
                paid = rand_date(assessed, min(assessed + timedelta(days=90), FINE_FREE - timedelta(days=1)))
            waived = paid is None  # on 2025-07-01 all unpaid fines were waived
            fines.append([fid, lid, amount, assessed, paid, waived])
            if paid is None:
                unpaid_before_fine_free[p[0]] = unpaid_before_fine_free.get(p[0], 0) + amount
loans.sort(key=lambda r: r[4])
renum = {}
for n, r in enumerate(loans, 1):
    renum[r[0]] = n
    r[0] = n
for f in fines:
    f[1] = renum[f[1]]
fines.sort(key=lambda r: (r[3], r[1]))
for n, f in enumerate(fines, 1):
    f[0] = n

# item status from open loans; a few lost / withdrawn
open_items = {l[1] for l in loans if l[6] is None}
for it in items:
    if it[0] in open_items:
        it[6] = "on_loan"
    elif random.random() < 0.012:
        it[6] = "lost"
    elif it[5] and it[4] < date(2010, 1, 1) and random.random() < 0.08:
        it[6] = "withdrawn"

# card status: expired if inactive and old; a few still blocked (fine-free left a residue
# of blocks for lost items, which is realistic and good discussion material)
last_loan = {}
for l in loans:
    last_loan[l[2]] = l[4].date()
for p in patrons:
    if p[11] < date(2023, 1, 1) and last_loan.get(p[0], p[11]) < date(2023, 6, 1):
        p[12] = "expired"
    elif unpaid_before_fine_free.get(p[0], 0) > 10 and random.random() < 0.12:
        p[12] = "blocked"

# holds
holds = []
branch_copies = {b: len(items_by_branch[b]) for b in range(1, 7)}
popular_titles = sorted(popularity, key=popularity.get, reverse=True)[:250]
for hid in range(1, 7001):
    p = random.choices(patrons, patron_activity)[0]
    tid = random.choice(popular_titles)
    pick = p[10]
    placed_d = rand_date(max(START, p[11]), END)
    placed = ts(placed_d)
    scarcity = 900 / branch_copies[pick]
    wait = int(random.expovariate(1 / (6 + scarcity * 3)))
    filled = cancelled = None
    fill_d = placed_d + timedelta(days=wait + 1)
    if fill_d <= END:
        if random.random() < 0.88:
            filled = ts(fill_d)
        else:
            cancelled = ts(fill_d)
    holds.append((hid, tid, p[0], pick, placed, filled, cancelled))
holds.sort(key=lambda r: r[4])
holds = [(n,) + h[1:] for n, h in enumerate(holds, 1)]

# programs
programs, prid = [], 0
CAT_BY_INCOME = {
    "high": ["storytime", "book_club", "author_talk", "maker", "teen", "storytime"],
    "low":  ["digital_skills", "esl", "job_help", "storytime", "digital_skills", "teen"],
}
PROGRAM_NAMES = {"storytime": "Family Storytime", "digital_skills": "Computer Basics Lab",
                 "esl": "English Conversation Circle", "job_help": "Résumé and Job Search Help",
                 "book_club": "Monthly Book Club", "maker": "Makerspace Open Lab",
                 "teen": "Teen Game Night", "author_talk": "Local Author Talk"}
for b in range(1, 7):
    inc = NEIGHBORHOODS[BRANCHES[b - 1][1]][2]
    cats = CAT_BY_INCOME["high" if inc >= 80000 else "low"]
    for _ in range(85):
        prid += 1
        c = random.choice(cats)
        d = rand_date(START, END)
        att = None if d > date(2026, 11, 28) else max(0, int(random.gauss(22 if c in ("esl", "digital_skills", "job_help") and inc < 60000 else 14, 6)))
        programs.append([prid, b, PROGRAM_NAMES[c], c, ts(d, 10, 18), att])
programs.sort(key=lambda r: r[4])
for n, p in enumerate(programs, 1):
    p[0] = n

# computer sessions
sessions = []
nb_net = {i + 1: n[3] for i, n in enumerate(NEIGHBORHOODS)}
by_nb = {}
for p in patrons:
    by_nb.setdefault(p[9], []).append(p)
branch_weight = [BRANCHES[b][4] * (1 + nb_net[BRANCHES[b][1] + 1] / 8) * f
                 for b, f in zip(range(6), [1.18, 0.86, 1.12, 0.93, 0.88, 1.04])]
for _ in range(48000):
    b = random.choices(range(1, 7), branch_weight)[0]
    nb = BRANCHES[b - 1][1] + 1
    if random.random() < 0.22:
        pid = None
    else:
        local = by_nb.get(nb) or patrons
        pid = random.choice(local)[0] if random.random() < 0.85 else random.choice(patrons)[0]
    d = rand_date(START, END)
    if d.weekday() == 6 and random.random() < 0.5:
        continue
    mins = max(1, min(240, int(random.gauss(55 + nb_net[nb], 25))))
    sessions.append((None, b, pid, ts(d, 9, 19), mins))
sessions.sort(key=lambda r: r[3])
sessions = [(n,) + s[1:] for n, s in enumerate(sessions, 1)]

tables["patrons"] = patrons
tables["items"] = items
tables["loans"] = loans
tables["holds"] = holds
tables["fines"] = fines
tables["programs"] = programs
tables["computer_sessions"] = sessions

COLUMNS = {
    "neighborhoods": "neighborhood_id, name, zip_code, median_household_income, pct_no_home_internet",
    "branches": "branch_id, name, neighborhood_id, street_address, opened_on, public_computers",
    "patrons": "patron_id, card_number, given_name, family_name, preferred_name, display_name, email, phone, birth_year, neighborhood_id, home_branch_id, registered_on, card_status",
    "authors": "author_id, display_name, sort_name",
    "subjects": "subject_id, heading",
    "titles": "title_id, title, isbn13, publication_year, format, language_code, audience",
    "title_authors": "title_id, author_id, role",
    "title_subjects": "title_id, subject_id",
    "items": "item_id, title_id, branch_id, barcode, acquired_on, cost, status",
    "loans": "loan_id, item_id, patron_id, checkout_branch_id, checked_out_at, due_on, returned_at, renewals",
    "holds": "hold_id, title_id, patron_id, pickup_branch_id, placed_at, filled_at, cancelled_at",
    "fines": "fine_id, loan_id, amount, assessed_on, paid_on, waived",
    "programs": "program_id, branch_id, title, category, starts_at, attendance",
    "computer_sessions": "session_id, branch_id, patron_id, started_at, minutes",
}
ORDER = list(COLUMNS)
IDENTITY = {t: COLUMNS[t].split(",")[0] for t in ORDER if t not in ("title_authors", "title_subjects")}


def lit(v):
    if v is None:
        return "NULL"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, datetime):
        return "'" + v.isoformat(sep=" ") + "'"
    if isinstance(v, date):
        return f"'{v.isoformat()}'"
    return "'" + str(v).replace("'", "''") + "'"


def csvval(v):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.isoformat(sep=" ")
    return v


lines = ["-- Prairie Lakes Public Library: synthetic data (generated; do not edit by hand)",
         "-- Works in psql (\\i library_db.sql) and in DBeaver (Execute SQL Script, Alt+X).",
         "SET search_path TO library, public;", "BEGIN;"]
for t in ORDER:
    rows = tables[t]
    with open(OUT / "csv" / f"{t}.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([c.strip() for c in COLUMNS[t].split(",")])
        w.writerows([[csvval(v) for v in r] for r in rows])
    over = " OVERRIDING SYSTEM VALUE" if t in IDENTITY else ""
    for i in range(0, len(rows), 1000):
        chunk = rows[i:i + 1000]
        lines.append(f"INSERT INTO {t} ({COLUMNS[t]}){over} VALUES")
        lines.append(",\n".join("(" + ", ".join(lit(v) for v in r) + ")" for r in chunk) + ";")
lines.append("-- We supplied our own ids above, so move each identity counter past them.")
for t, col in IDENTITY.items():
    lines.append(f"SELECT setval(pg_get_serial_sequence('library.{t}', '{col.strip()}'), (SELECT max({col.strip()}) FROM {t}));")
lines.append("COMMIT;")
lines.append("ANALYZE;")
schema = (OUT / "schema.sql").read_text(encoding="utf-8")
(OUT / "library_db.sql").write_text(schema + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- the messy file
messy = [["Card Number", "Name", "Phone", "ZIP", "Email", "Signup Date", "Home Branch", "Fav ISBN"]]
for p in random.sample(patrons, 60):
    phone = p[7] or ""
    style = random.random()
    if phone and style < 0.3:
        phone = phone.replace("(", "").replace(")", "").replace(" ", "-")
    elif phone and style < 0.45:
        phone = "".join(ch for ch in phone if ch.isdigit())
    zipc = NEIGHBORHOODS[p[9] - 1][1]
    if random.random() < 0.1:
        zipc += "-" + f"{random.randint(0, 9999):04d}"
    dt = p[11]
    dstr = random.choice([dt.isoformat(), dt.strftime("%m/%d/%Y"), dt.strftime("%d-%b-%Y")])
    branch = BRANCHES[p[10] - 1][0]
    branch = random.choice([branch, branch.upper(), branch.replace(" Branch", ""), " " + branch])
    isbn = random.choice(titles)[2] or ""
    if isbn and random.random() < 0.3:
        isbn = f"{int(isbn):.6E}"          # what Excel does to a 13-digit number
    messy.append([p[1], p[5], phone, zipc, p[6] or "", dstr, branch, isbn])
messy.append(messy[5][:])                  # an exact duplicate row
dup = messy[9][:]; dup[1] = dup[1].upper(); messy.append(dup)   # a near-duplicate
messy.append(["", "Walk-in Guest", "", "", "", "11/02/2026", "Central Library", ""])  # missing key
with open(OUT / "patron_signups_messy.csv", "w", newline="", encoding="utf-8") as fh:
    csv.writer(fh).writerows(messy)

for t in ORDER:
    print(f"{t:18s} {len(tables[t]):6d}")
