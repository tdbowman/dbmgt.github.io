# Planning a Database-Backed Web Application

Assignment 2 asks you to **plan** a web site or application that runs on PostgreSQL: what data it needs, a 3NF ERD, SQL for each CRUD operation, a description of the interface, and your concerns. This chapter walks through a complete example plan, in the same order, so you can see what each part looks like. Your own project can be anything (e-commerce, music, art, a club, a small business); the process is the same.

**The example: a makerspace equipment booking app for PLPL.** Patrons reserve 3D printers, sewing machines, and laptops at their branch; staff check equipment out and back in.

## Step 1: Goals and users

Start with people, not tables. Who uses the app, and what must each of them be able to do?

| User | Needs to... |
|---|---|
| **Patron** | Browse equipment at a branch; see when it's free; book a time slot; cancel a booking; see their bookings |
| **Staff** | See today's bookings; check equipment out and in; record required training; mark equipment out of service |
| **Manager** | See usage by branch and equipment type; spot equipment that's never used |

Write each need as a short **user story**: *"As a patron, I want to see which sewing machines are free on Saturday so I can book one."* Every story will need data, and that tells you what to store.

## Step 2: What the data must contain

List the facts the app needs, story by story:

- **Equipment**: type (3D printer...), which branch, an asset tag, status (in service or not), whether training is required.
- **Patrons**: already in `library.patrons`, so reuse them rather than duplicating names and cards.
- **Bookings**: who, which piece of equipment, start and end time, status (booked, checked out, returned, cancelled, no-show).
- **Training**: which patrons are trained on which equipment types, and when.

And, just as important, what you will **not** store. The app doesn't need patrons' addresses, birth dates, or what they made with the 3D printer.

## Step 3: The ERD (3NF)

```{mermaid}
erDiagram
    BRANCHES ||--o{ EQUIPMENT : "houses"
    EQUIPMENT_TYPES ||--o{ EQUIPMENT : "classifies"
    EQUIPMENT ||--o{ BOOKINGS : "is reserved in"
    PATRONS ||--o{ BOOKINGS : "makes"
    PATRONS ||--o{ TRAININGS : "completes"
    EQUIPMENT_TYPES ||--o{ TRAININGS : "requires"
    EQUIPMENT_TYPES {
        int equipment_type_id PK
        varchar name UK
        boolean requires_training
        smallint max_hours
    }
    EQUIPMENT {
        int equipment_id PK
        int equipment_type_id FK
        int branch_id FK
        varchar asset_tag UK
        boolean in_service
    }
    BOOKINGS {
        int booking_id PK
        int equipment_id FK
        int patron_id FK
        tstzrange during
        varchar status
    }
    TRAININGS {
        int patron_id PK, FK
        int equipment_type_id PK, FK
        date completed_on
    }
```

Design notes, the kind your write-up should include:

- `trainings` is a **junction table** (patrons ↔ equipment types, many-to-many) with a composite primary key.
- `requires_training` and `max_hours` belong to the **type**, not to each machine; storing them on `equipment` would repeat them and break 3NF.
- `during` uses a **range type** so an exclusion constraint can prevent double-booking (see [Custom Data Types](../module08/custom-types.md#range-types-a-built-in-bonus)).

## Step 4: The schema

```sql
CREATE SCHEMA IF NOT EXISTS makerspace;
SET search_path TO makerspace, library;
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    requires_training  BOOLEAN     NOT NULL DEFAULT false,
    max_hours          SMALLINT    NOT NULL DEFAULT 2 CHECK (max_hours BETWEEN 1 AND 8)
);

CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_type_id  INTEGER     NOT NULL REFERENCES equipment_types,
    branch_id          INTEGER     NOT NULL REFERENCES library.branches,
    asset_tag          VARCHAR(12) NOT NULL UNIQUE,
    in_service         BOOLEAN     NOT NULL DEFAULT true
);

CREATE TABLE bookings (
    booking_id    INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id  INTEGER     NOT NULL REFERENCES equipment,
    patron_id     INTEGER     NOT NULL REFERENCES library.patrons,
    during        TSTZRANGE   NOT NULL,
    status        VARCHAR(12) NOT NULL DEFAULT 'booked'
                  CHECK (status IN ('booked', 'checked_out', 'returned', 'cancelled', 'no_show')),
    EXCLUDE USING gist (equipment_id WITH =, during WITH &&) WHERE (status <> 'cancelled')
);

CREATE TABLE trainings (
    patron_id          INTEGER NOT NULL REFERENCES library.patrons,
    equipment_type_id  INTEGER NOT NULL REFERENCES equipment_types,
    completed_on       DATE    NOT NULL,
    PRIMARY KEY (patron_id, equipment_type_id)
);

CREATE INDEX ON bookings (patron_id);
CREATE INDEX ON equipment (branch_id);

INSERT INTO equipment_types (name, requires_training, max_hours)
VALUES ('3D printer', true, 4), ('Sewing machine', false, 2), ('Laptop', false, 3);

INSERT INTO equipment (equipment_type_id, branch_id, asset_tag)
VALUES (1, 1, 'MK-0001'), (2, 6, 'MK-0002'), (2, 6, 'MK-0003'), (3, 3, 'MK-0004');
```

## Step 5: One example of each CRUD operation

For each operation, say what the user does, which tables are involved, and show the SQL.

### Create: a patron books a sewing machine

*The patron picks a machine and a time on the booking page and clicks **Book**.* Tables: `bookings` (insert), checked against `equipment_types` and `trainings`.

```sql
INSERT INTO bookings (equipment_id, patron_id, during)
VALUES (2, 42, '[2027-02-13 10:00, 2027-02-13 12:00)')
RETURNING booking_id;
```

If someone else already has that machine at an overlapping time, the exclusion constraint refuses it, and the app shows "That time is taken; try another slot":

```sql
INSERT INTO bookings (equipment_id, patron_id, during)
VALUES (2, 77, '[2027-02-13 11:00, 2027-02-13 13:00)');
-- ERROR:  conflicting key value violates exclusion constraint "bookings_equipment_id_during_excl"
```

### Read: what's free at a branch on Saturday morning

*The patron chooses a branch and a time window.* Tables: `equipment`, `equipment_types`, `bookings`.

```sql
SELECT e.asset_tag, t.name AS equipment_type
FROM equipment AS e
JOIN equipment_types AS t ON t.equipment_type_id = e.equipment_type_id
WHERE e.branch_id = 6
  AND e.in_service
  AND NOT EXISTS (
        SELECT 1 FROM bookings AS b
        WHERE b.equipment_id = e.equipment_id
          AND b.status <> 'cancelled'
          AND b.during && tstzrange('2027-02-13 09:00', '2027-02-13 12:00')
      )
ORDER BY t.name, e.asset_tag;
```

### Update: staff check equipment out

*At the desk, staff scan the asset tag and click **Check out**.*

```sql
UPDATE bookings
SET status = 'checked_out'
WHERE booking_id = 1 AND status = 'booked'
RETURNING booking_id, status;
```

### Delete (or not): cancelling a booking

*The patron clicks **Cancel** on their bookings page.* Rather than deleting the row, we mark it cancelled. The time slot frees up (the exclusion constraint ignores cancelled bookings) and the library can still count cancellations.

```sql
UPDATE bookings
SET status = 'cancelled'
WHERE booking_id = 1 AND patron_id = 42 AND status = 'booked';
```

Real deletes are for data you've decided not to keep, for example, a retention rule removing bookings older than a year:

```sql
DELETE FROM bookings
WHERE upper(during) < TIMESTAMPTZ '2027-02-01' - INTERVAL '1 year';
```

## Step 6: The interface

Describe each screen in a sentence or two and how it maps to the SQL above. Sketches (even photos of paper drawings) help.

| Screen | Shows | Actions | SQL |
|---|---|---|---|
| **Find equipment** | Branch and date pickers; list of free equipment | Book | Read query; Create |
| **My bookings** | Patron's upcoming bookings | Cancel | Read (by `patron_id`); Update (cancel) |
| **Desk view** (staff) | Today's bookings at this branch | Check out / Check in / No-show | Update `status` |
| **Usage report** (manager) | Bookings per type per branch per month | Export | Aggregate query |

For the **login**, describe the form (card number and PIN), and remember that PINs and passwords are stored only as **salted hashes** (see [Security and Privacy](../module14/security-privacy.md#passwords-hash-dont-encrypt)), and that the form submits over HTTPS.

## Step 7: Concerns

Your plan should close with what could go wrong. For this app:

- **Security**: every query is parameterized; patrons can only see and cancel their own bookings (check `patron_id` in every `UPDATE`); staff pages require a staff role; the app connects to PostgreSQL as a limited role, not as `postgres`.
- **Privacy**: bookings reveal when a patron is at the library and what they're working on. Keep only what's needed, and purge old bookings by policy (the Illinois Library Records Confidentiality Act likely covers this data).
- **Data integrity**: double bookings are prevented by the database itself, not just the app; training requirements could be enforced by a trigger.
- **Accessibility and equity**: the booking page must work on phones and with screen readers. Patrons without internet need a way to book at the desk. If 3D printers sit only at Central Library, is that fair to Southside patrons?
- **Performance**: indexes on `bookings(patron_id)` and the exclusion constraint's index keep lookups fast as bookings accumulate.

## Your Assignment 2 plan: checklist

- [ ] Goals and users, with a few user stories
- [ ] The data your app needs, and what it deliberately won't collect
- [ ] A 3NF ERD with keys, cardinality, and at least one junction table if your design calls for one
- [ ] At least one SQL example of each CRUD operation, each with the user action, the tables involved, and the change it makes
- [ ] A description (and sketch) of the interface
- [ ] Concerns: security, privacy, integrity, accessibility, equity

```{admonition} Data & Society
:class: seealso
Notice that cancelling a booking *updates* a status instead of deleting the row. That choice keeps useful history (how often are bookings cancelled, and by whom?), and it also keeps personal data longer. Most design decisions in a web app are trade-offs like this one. Name them in your plan, and say why you chose what you did.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI drafts user stories, data lists, ERDs, and whole application plans.

**What you need to know to check them.** Data minimization and who your users are. AI plans tend to collect everything that might be useful someday.

**Try it.** Ask an AI what data a room-booking app needs. Strike every field your user stories don't require. What privacy risk did that remove? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Rob & Coronel, *Database Systems*, Chapter 15, "Database Connectivity and Web Technologies" (on Canvas)
- Nielsen Norman Group. [User stories](https://www.nngroup.com/articles/user-stories/) and other articles on planning user-centered interfaces
- W3C Web Accessibility Initiative. [Introduction to Web Accessibility](https://www.w3.org/WAI/fundamentals/accessibility-intro/)
