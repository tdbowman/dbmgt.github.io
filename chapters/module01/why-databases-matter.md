# Why Databases Matter

Before we learn how to build databases, it's worth asking why anyone outside the IT department should care about them. The short answer: databases quietly decide a great deal about people's lives, and the people who design them make choices that most others never see.

## Databases are everywhere you are

Think about the last 24 hours. You probably appeared in a dozen databases without noticing:

- **Your phone carrier** logged which tower your phone connected to.
- **Your bank** recorded every card purchase, and a fraud model checked each one against your history.
- **Canvas** stored every page you opened and every assignment you submitted.
- **A library** (maybe this one) recorded what you borrowed, or, if it's careful about privacy, deliberately forgot it once you returned it.
- **A store's loyalty program** linked today's purchases to everything you've bought before.

None of these are exotic. They are ordinary relational databases, built with the same tables, keys, and SQL you'll learn in this course.

## Databases make decisions, or make them possible

A database doesn't just store facts. Other systems read those facts and act on them:

| A database record says... | ...so a system or a person... |
|---|---|
| Your card has $15 in unpaid fines | ...blocks you from borrowing more books |
| Your address is in a certain ZIP code | ...sets your insurance rate or shows you different job ads |
| You're listed as a member of a group | ...treats you differently at a traffic stop or a border |
| Your income is under a threshold | ...approves or denies public benefits |
| Your test result is in the system | ...lets your doctor treat you without repeating it |

When the record is right, this is enormously useful. When the record is wrong, out of date, or built on a flawed category, the system acts on the error just as confidently. People often can't see the record, don't know it exists, and have no way to fix it.

```{admonition} A real case
:class: note
In April 2019, the City of Chicago's Office of Inspector General reviewed the Chicago Police Department's so-called "gang database." It found that there wasn't one database at all: gang designations were scattered across at least 18 different forms, data warehouses, and computer platforms. The department had no process for regularly reviewing or purging outdated designations, no internal way to correct inaccurate ones, and weak controls over how the data was created, stored, and shared. More than 134,000 people had been designated gang members, often after arrests for minor offenses, and being on the list could follow a person into bail hearings, housing, and immigration proceedings.

Every one of those findings is a **database design problem**: integration, data quality, constraints, access control, and auditing. You'll learn the technical tools for each of them in this course, and we'll come back to cases like this in Module 13.
```

## Design is never neutral

Every database starts with someone deciding:

- **What to record.** A library that records every loan forever can answer more questions, and can also be forced to hand over a reader's history.
- **What categories to allow.** A `gender` column that allows only two values, or a `race` column with five fixed options, tells some people they don't fit.
- **What's required.** If `last_name` is `NOT NULL`, a person with one name can't get a library card without lying to the system.
- **Who can see and change what.** That decides whether a person can find and correct a mistake about them.

These are technical decisions, made with the SQL you're about to learn. They are also ethical decisions. Throughout this book, boxes like the one below connect a technical topic to the people affected by it.

```{admonition} Data & Society
:class: seealso
As you work through each module, keep one question in mind: **who is in this data, who is missing from it, and who decided?** Module 13 is devoted to these questions, and by then you'll have the skills to investigate them with SQL.
```

## Why this matters for information professionals

Librarians and information professionals have long-standing commitments to access, privacy, intellectual freedom, and equity. Those values used to live mainly in policy and practice: reference interviews, collection development, confidentiality rules. Today they also live in databases. If you can read an ERD, write a query, and understand a schema, you can:

- check whether a system actually does what its policies promise;
- ask vendors precise questions about what they store and for how long;
- find the evidence that a service isn't reaching part of your community;
- design systems that collect only what they need.

That's the goal of this course: to make you someone who can build databases **and** judge them.

```{admonition} AI check
:class: tip
**What AI tools do here.** AI systems are built on databases. A recommendation, a risk score, or a chatbot answer usually rests on records someone decided to collect.

**What you need to know to check them.** Who chose what to record, and who is missing from it. Those questions apply to the data behind an AI system just as much as to a library catalog.

**Try it.** Pick one AI feature you use (recommendations, autocomplete, a "smart" inbox). What records does it probably depend on, and who decided what they hold? (Not for graded work; see the course's AI Use Policy.)
```

## Check your understanding

1. Name three databases you've appeared in this week that weren't listed above. For one of them, what decision might be made using your record?
2. A library wants to add a "reason for visit" field to its patron table. List one benefit and one risk.
3. Why is making a column `NOT NULL` both a technical and an ethical decision? Give an example.

## Optional Readings

- City of Chicago Office of Inspector General. (2019, April 11). *Review of the Chicago Police Department's "gang database."* [igchicago.org](https://igchicago.org/publications/review-of-cpds-gang-database/)
- D'Ignazio, C., & Klein, L. F. (2020). *Data feminism*, Chapter 1, "The Power Chapter." MIT Press. Free online at [data-feminism.mitpress.mit.edu](https://data-feminism.mitpress.mit.edu/)
