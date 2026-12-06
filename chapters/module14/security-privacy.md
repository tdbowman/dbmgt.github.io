# Database Security and Privacy

**Security** keeps data away from people who shouldn't have it and keeps it from being changed or destroyed. **Privacy** asks a prior question: should we have this data at all, and what may we do with it? Libraries care deeply about both. Reading records reveal health worries, religious questions, immigration concerns, and political interests, and librarians have defended readers' privacy for generations.

This chapter covers both, using the PLPL database.

```sql
SET search_path TO library;
```

## Why it matters

- **Breaches harm people.** Leaked names, addresses, and reading histories can expose patrons to embarrassment, discrimination, stalking, or worse.
- **Laws apply.** In Illinois, the Library Records Confidentiality Act makes a library's registration and circulation records confidential (more below).
- **Trust is the library's currency.** People stop borrowing, searching, and asking questions if they think someone is watching.

## Authentication and authorization

| | Question | PostgreSQL tools |
|---|---|---|
| **Authentication** | Who are you? | Passwords (`scram-sha-256`), certificates, single sign-on |
| **Authorization** | What may you do? | Roles, `GRANT` / `REVOKE`, views, row-level security |

### Password authentication

PostgreSQL stores and checks passwords using the method set in `pg_hba.conf`. Use **`scram-sha-256`**, the default since PostgreSQL 14. The older `md5` method is deprecated: since PostgreSQL 19, a successful `md5` login produces a warning, and the method will be removed in a future release. (See [Setting Up PostgreSQL](../module01/setup-postgresql.md).)

## Roles and privileges

In PostgreSQL, users and groups are both **roles**. A role with `LOGIN` can connect; a role without it works as a group. Grant privileges to group roles, then make people members. When someone changes jobs, you change one membership instead of dozens of grants.

```sql
BEGIN;   -- try everything below, then ROLLBACK at the end

-- Group roles (no login)
CREATE ROLE circ_staff NOLOGIN;      -- circulation desk
CREATE ROLE volunteer  NOLOGIN;      -- program volunteers

-- A person (can log in), who belongs to a group
CREATE ROLE southside_clerk LOGIN PASSWORD 'change-me-123' IN ROLE circ_staff;

-- Let the groups see the schema at all
GRANT USAGE ON SCHEMA library TO circ_staff, volunteer;

-- Circulation staff run checkouts and holds, and can read the catalog
GRANT SELECT, INSERT, UPDATE ON loans, holds TO circ_staff;
GRANT SELECT ON items, titles, branches TO circ_staff;
```

The **principle of least privilege**: give each role only what its job requires. Circulation staff can't `DELETE` loans, and nobody but administrators can `DROP` anything.

```sql
-- Take a privilege away
REVOKE UPDATE ON holds FROM circ_staff;
```

### Column-level privileges

Circulation staff need to identify patrons, but not to read their email or birth year:

```sql
GRANT SELECT (patron_id, display_name, card_number, home_branch_id, card_status)
    ON patrons TO circ_staff;
```

Asking for any other column is refused:

```sql
SAVEPOINT before_test;                    -- the error below would otherwise abort our transaction
SET ROLE southside_clerk;                 -- act as the clerk
SELECT email FROM patrons LIMIT 1;
-- ERROR:  permission denied for table patrons
ROLLBACK TO before_test;                  -- recover from the error (this also undoes SET ROLE)
```

Because we're inside a transaction, the error would cancel everything we've done so far. `SAVEPOINT` / `ROLLBACK TO` lets us recover from just this one statement.

### Views as a security boundary

Volunteers get no access to `patrons` at all, only to a view that shows what their job needs (recall [Views](../module08/views-indexes.md)):

```sql
CREATE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id
FROM patrons;

GRANT SELECT ON patron_directory TO volunteer;
```

### Row-level security

Column privileges control *which columns* a role sees. **Row-level security (RLS)** controls *which rows*. Suppose branch staff should see only patrons whose home branch is theirs:

```sql
CREATE TABLE staff_branches (
    role_name  text    PRIMARY KEY,
    branch_id  integer NOT NULL REFERENCES branches (branch_id)
);
INSERT INTO staff_branches VALUES ('southside_clerk', 6);
GRANT SELECT ON staff_branches TO circ_staff;

ALTER TABLE patrons ENABLE ROW LEVEL SECURITY;

CREATE POLICY branch_patrons ON patrons
    FOR SELECT TO circ_staff
    USING (home_branch_id = (SELECT branch_id FROM staff_branches WHERE role_name = current_user));

SET ROLE southside_clerk;
SELECT count(*) FROM patrons;             -- only Southside's 1,028 patrons, not all 4,000
RESET ROLE;

ROLLBACK;
```

Table owners and superusers bypass RLS, so test policies by switching to the role that's restricted (`SET ROLE`), as above.

## SQL injection

**SQL injection** is one of the most common and damaging attacks on database-backed applications. It happens when a program builds SQL by gluing user input into a string.

```python
# NEVER DO THIS
card = input("Card number: ")
cur.execute(f"SELECT * FROM library.patrons WHERE card_number = '{card}'")
```

If someone types `' OR '1'='1`, the query becomes:

```sql
SELECT * FROM library.patrons WHERE card_number = '' OR '1'='1';
```

`'1'='1'` is always true, so the program returns **every patron**. Other inputs can delete tables or read passwords.

### Prevention: parameterized queries

Send the SQL and the values **separately**. The database treats the value as data, never as code:

```python
import psycopg

with psycopg.connect("dbname=library_db user=postgres") as conn:
    card = input("Card number: ")
    rows = conn.execute(
        "SELECT display_name FROM library.patrons WHERE card_number = %s",
        (card,),                     # the value travels separately
    ).fetchall()
```

Every database library has an equivalent; SQLAlchemy's `text("... WHERE card_number = :card")` with `{"card": card}` works the same way. Also: validate input (a card number is 14 digits), connect as a role with minimal privileges, and never show raw database errors to users. See [Python and PostgreSQL](../module10/python-postgresql.md).

## Passwords: hash, don't encrypt

If your application stores user passwords (Assignment 2's login page, for example), store a **hash**, never the password itself, and never an encrypted copy that could be decrypted.

A good password hash is:

- **one-way**: you can check a password against it, but not recover the password;
- **salted**: a random value is mixed in, so two users with the same password get different hashes;
- **slow**: deliberately expensive, so attackers can't try billions of guesses. Use **bcrypt**, **scrypt**, or **Argon2**, not MD5 or plain SHA-256.

Usually your application does the hashing. PostgreSQL's `pgcrypto` extension can also do it:

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE practice_accounts (
    account_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username       VARCHAR(60) NOT NULL UNIQUE,
    password_hash  TEXT        NOT NULL
);

-- Store: bcrypt with a fresh random salt
INSERT INTO practice_accounts (username, password_hash)
VALUES ('maya', crypt('correct horse battery staple', gen_salt('bf')));

-- Check a login attempt: re-hash the attempt using the stored hash as the salt
SELECT username,
       password_hash = crypt('correct horse battery staple', password_hash) AS password_ok
FROM practice_accounts
WHERE username = 'maya';
```

## Encryption

| | Protects against | How |
|---|---|---|
| **In transit** | Someone reading network traffic | TLS/SSL connections (`sslmode=require` in connection settings; cloud databases require it) |
| **At rest** | A stolen disk or backup | Disk or file-system encryption, encrypted backups; cloud providers do this by default |
| **Column-level** | A database user or attacker who can read the table | Encrypt specific values (e.g. `pgcrypto`'s `pgp_sym_encrypt`), keeping the key outside the database |

Encryption protects data from outsiders; it doesn't help if the data never needed to be collected. That's privacy's question.

## Privacy

### Library records in Illinois

Illinois's **Library Records Confidentiality Act** (75 ILCS 70) declares that a library's **registration records** (information a person must provide to be eligible to borrow) and **circulation records** (information identifying who borrowed particular materials) are confidential. It applies to public libraries and to libraries of educational and other institutions, including Dominican's. Libraries may publish statistical reports only when no individual can be identified, and the Act strictly limits what may be given to law enforcement without a court order. Most U.S. states have a similar law, and the ALA's *Library Bill of Rights* treats privacy as essential to intellectual freedom.

For database designers, the Act's line is clear: **counts by branch are fine; anything that links a person to what they read is protected.**

### Data minimization and retention

The most effective privacy measure is not storing data at all:

- **Collect only what you need.** Does the library need a patron's full birth date, or only whether they're under 18?
- **Keep it only as long as you need it.** Many libraries delete the link between a patron and a loan once the item is returned (unless the patron opts into keeping their reading history).
- **Aggregate or de-identify for analysis.** Monthly loan counts per branch answer most planning questions without identifying anyone.

In SQL, "forget who borrowed it" might look like this. (PLPL's schema requires `patron_id`, so a real design would make it nullable or move loan history to a separate, anonymized table.)

```text
-- Break the link between returned loans and patrons after 30 days
UPDATE loans SET patron_id = NULL
WHERE returned_at < now() - INTERVAL '30 days';
```

```{admonition} Data & Society
:class: seealso
Privacy and equity can pull in opposite directions. Module 13's Justice Lab needed neighborhood-level data on fines and computer use to show who was being underserved. Deleting everything would have hidden those inequities; keeping everything about everyone would expose patrons. The usual resolution is to keep **aggregated or de-identified** data for planning and equity analysis, and to delete **individual** reading records quickly. Decide on purpose, write it down as policy, and enforce it in the schema.
```

### Privacy laws beyond libraries

| Law | Where | Key ideas |
|---|---|---|
| **GDPR** | European Union | Lawful basis for processing; data minimization; rights to access, correct, and erase; breach notification within 72 hours |
| **CCPA / CPRA** | California | Right to know, delete, correct, and opt out of the sale or sharing of personal information |
| **FERPA** | U.S. education | Protects student education records, relevant to school and academic libraries |
| **HIPAA** | U.S. health care | Protects health information held by providers and insurers |

Each turns into database requirements: knowing **where** personal data lives, being able to **find and export** one person's data, being able to **delete** it everywhere (including backups and replicas), and keeping an **audit trail**.

## Audit logging

An audit log records who did what, and when. The [Triggers](../module08/triggers.md) chapter built one for patron changes. For security, also log:

- logins and failed logins (PostgreSQL's `log_connections` setting);
- changes to roles and privileges;
- **access** to sensitive data, not just changes (the `pgaudit` extension can log `SELECT`s).

Remember the trade-off from Module 8: an audit log is itself sensitive data. Protect it, limit who can read it, and decide how long to keep it.

## Security checklist

**Database:** strong `scram-sha-256` passwords; least-privilege roles; no shared accounts; RLS or views for sensitive data; TLS for connections; patches applied (PostgreSQL releases security fixes regularly); encrypted, tested backups.

**Application:** parameterized queries everywhere; hashed passwords; input validation; minimal database privileges for the app's own login; no secrets in source code.

**Organization:** written retention and privacy policies; staff training; regular access reviews; an incident response plan.

## Practice

1. Create a `reference_staff` role that can read `titles`, `items`, and `subjects` but nothing about patrons. Test it with `SET ROLE`.
2. Write an RLS policy so circulation staff can see only loans checked out at their own branch.
3. Which PLPL columns would you classify as "registration records" and which as "circulation records" under the Illinois Act? Which reports could the library publish?
4. Design a retention policy for `computer_sessions`. What should be kept, for how long, and in what form?

```{admonition} AI check
:class: tip
**What AI tools do here.** AI agents can now read and change databases on someone's behalf, and attackers can hide instructions in text the agent reads (*prompt injection*).

**What you need to know to check them.** Roles, least privilege, and confidentiality law. An AI tool should never hold more database access than its job needs, and patron records must never be pasted into a public AI tool.

**Try it.** List the PLPL columns you would never paste into an AI chat, then write the `GRANT` statements for a read-only role an AI reporting tool could safely use. (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Illinois Compiled Statutes, [75 ILCS 70: Library Records Confidentiality Act](https://ilga.gov/legislation/ilcs/ilcs3.asp?ActID=1004)
- American Library Association, [Library Bill of Rights](https://www.ala.org/advocacy/intfreedom/librarybill) and *Privacy: An Interpretation of the Library Bill of Rights*
- PostgreSQL Documentation: [Database Roles](https://www.postgresql.org/docs/current/user-manag.html), [Privileges](https://www.postgresql.org/docs/current/ddl-priv.html), [Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [pgcrypto](https://www.postgresql.org/docs/current/pgcrypto.html)
- OWASP. [SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

---

**End of the course.** Thank you for working through this book!
