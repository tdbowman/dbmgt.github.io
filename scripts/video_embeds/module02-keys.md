:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/module02-keys.html
:width: 100%
:label: module02-keys-animation

**Module 2 animation (1:11).** How keys connect tables so that each fact is stored exactly once. Pause anytime.
:::

:::{dropdown} Text version of the animation
**Rows and ids**

- Each row in loans is one checkout. It doesn't store the patron's name or the book's title, only ids that point to other tables.

**Follow the key**

- patron_id is a foreign key. It points to exactly one row in patrons, where each patron's name is stored once.
- item_id points to items, which records which title each copy is and which branch owns it. Each hop follows a foreign key to a primary key.

**Change one row**

- Mateo asks the library to use his preferred name. One row changes, and every one of his loans reflects it immediately.

**The copy-paste version**

- Now imagine a design that copies the patron's name into every loan instead of storing an id.
- Update two copies and miss the third, and the database contradicts itself. Which name is right? There's no way to tell.

**Key idea:** Store each fact once, and connect tables with keys. Primary keys identify rows; foreign keys point to them. That's what keeps a relational database consistent when things change.
:::
