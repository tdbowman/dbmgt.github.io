# Flask Basics

**Flask** is a lightweight Python web framework. A few lines of Python turn functions into web pages, and with psycopg (previous chapter) those pages can read from and write to PostgreSQL. In this chapter you'll build a small **PLPL catalog**: search titles, see which branches have copies, and place a hold.

## Installation

```bash
pip install flask "psycopg[binary]"
```

## Hello, library

Save this as `app.py`:

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to the Prairie Lakes Public Library catalog!"

if __name__ == "__main__":
    app.run(debug=True)
```

Run `python app.py` and visit <http://localhost:5000>.

`@app.route("/")` connects a **URL** to a **view function**: when a browser asks for `/`, Flask runs `home()` and sends back what it returns. `debug=True` reloads the app when you save changes and shows detailed errors. Never use it on a public server.

## Routes with variables and methods

```python
from flask import request

@app.route("/titles/<int:title_id>")          # /titles/42 calls title(42)
def title(title_id):
    return f"Title number {title_id}"

@app.route("/search")                          # /search?q=garden
def search():
    q = request.args.get("q", "")
    return f"You searched for {q}"

@app.route("/holds", methods=["POST"])         # only accepts form submissions
def place_hold():
    card = request.form["card_number"]
    return f"Hold requested for card {card}"
```

| HTTP method | Used for | CRUD |
|---|---|---|
| `GET` | Showing a page (the default) | Read |
| `POST` | Submitting a form that changes something | Create, Update, Delete |

## Templates

Building HTML in Python strings gets messy fast. Flask uses **Jinja2 templates**: HTML files with placeholders, kept in a `templates/` folder.

`templates/search.html`:

```html
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>PLPL Catalog</title></head>
<body>
  <h1>Search the catalog</h1>
  <form action="/search">
    <label for="q">Title contains</label>
    <input id="q" name="q" value="{{ q }}">
    <button>Search</button>
  </form>

  {% if q %}
    <p>{{ results|length }} result{{ '' if results|length == 1 else 's' }} for “{{ q }}”</p>
    <ul>
      {% for t in results %}
        <li><a href="/titles/{{ t.title_id }}">{{ t.title }}</a> ({{ t.format }}, {{ t.publication_year or 'n.d.' }})</li>
      {% endfor %}
    </ul>
  {% endif %}
</body>
</html>
```

- `{{ ... }}` inserts a value, **automatically escaped**, so a title containing `<script>` can't run code in the browser.
- `{% ... %}` is logic: `if`, `for`.
- Use real `<label>`s on form fields so screen-reader users know what each box is for.

## Connecting to PostgreSQL

A helper opens a connection for each request (fine for learning; real apps use a **connection pool**, such as `psycopg_pool`):

```python
import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request, redirect, url_for, abort

DSN = "host=localhost dbname=library_db user=postgres options='-c search_path=library'"

app = Flask(__name__)

def db():
    # dict_row lets templates write t.title instead of t[1]
    return psycopg.connect(DSN, row_factory=dict_row)
```

As in the last chapter, the password comes from the `PGPASSWORD` environment variable, not from your code.

## Read: search and detail pages

```python
@app.route("/search")
def search():
    q = request.args.get("q", "").strip()
    results = []
    if q:
        with db() as conn:
            results = conn.execute(
                """SELECT title_id, title, format, publication_year
                   FROM titles
                   WHERE title ILIKE %s
                   ORDER BY title
                   LIMIT 50""",
                (f"%{q}%",),                 # the wildcards go in the VALUE, not in the SQL
            ).fetchall()
    return render_template("search.html", q=q, results=results)


@app.route("/titles/<int:title_id>")
def title_detail(title_id):
    with db() as conn:
        t = conn.execute("SELECT * FROM titles WHERE title_id = %s", (title_id,)).fetchone()
        if t is None:
            abort(404)                        # "Not Found"
        copies = conn.execute(
            """SELECT b.name AS branch,
                      count(*)                                         AS copies,
                      count(*) FILTER (WHERE i.status = 'available')   AS available
               FROM items AS i
               JOIN branches AS b ON b.branch_id = i.branch_id
               WHERE i.title_id = %s
               GROUP BY b.name
               ORDER BY b.name""",
            (title_id,),
        ).fetchall()
        branches = conn.execute("SELECT branch_id, name FROM branches ORDER BY name").fetchall()
    return render_template("title.html", t=t, copies=copies, branches=branches)
```

`templates/title.html`:

```html
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>{{ t.title }}</title></head>
<body>
  <p><a href="/search">← Back to search</a></p>
  <h1>{{ t.title }}</h1>
  <p>{{ t.format|capitalize }} · {{ t.publication_year or 'n.d.' }}</p>

  <h2>Copies</h2>
  <table>
    <tr><th>Branch</th><th>Copies</th><th>Available</th></tr>
    {% for c in copies %}
      <tr><td>{{ c.branch }}</td><td>{{ c.copies }}</td><td>{{ c.available }}</td></tr>
    {% else %}
      <tr><td colspan="3">No physical copies.</td></tr>
    {% endfor %}
  </table>

  <h2>Place a hold</h2>
  <form method="post" action="/titles/{{ t.title_id }}/holds">
    <label for="card">Library card number</label>
    <input id="card" name="card_number" inputmode="numeric" pattern="[0-9]{14}" required>
    <label for="branch">Pick up at</label>
    <select id="branch" name="pickup_branch_id">
      {% for b in branches %}<option value="{{ b.branch_id }}">{{ b.name }}</option>{% endfor %}
    </select>
    <button>Place hold</button>
  </form>
</body>
</html>
```

## Create: placing a hold

```python
@app.route("/titles/<int:title_id>/holds", methods=["POST"])
def place_hold(title_id):
    card = request.form.get("card_number", "").strip()
    branch_id = request.form.get("pickup_branch_id", type=int)

    with db() as conn:
        patron = conn.execute(
            "SELECT patron_id, card_status FROM patrons WHERE card_number = %s", (card,)
        ).fetchone()
        if patron is None:
            return "We couldn't find that card number.", 400
        if patron["card_status"] != "active":
            return "This card isn't active. Please see a librarian.", 403

        hold_id = conn.execute(
            """INSERT INTO holds (title_id, patron_id, pickup_branch_id, placed_at)
               VALUES (%s, %s, %s, now())
               RETURNING hold_id""",
            (title_id, patron["patron_id"], branch_id),
        ).fetchone()["hold_id"]

    return redirect(url_for("hold_confirmation", hold_id=hold_id))


@app.route("/holds/<int:hold_id>")
def hold_confirmation(hold_id):
    return f"Your hold is placed. Confirmation number {hold_id}."
```

The **POST → redirect → GET** pattern means refreshing the confirmation page doesn't submit the form again and place a second hold.

## Update and delete

The pattern is the same: a form `POST`s to a route that runs a parameterized `UPDATE` or `DELETE` and redirects. For example, cancelling a hold:

```python
@app.route("/holds/<int:hold_id>/cancel", methods=["POST"])
def cancel_hold(hold_id):
    card = request.form.get("card_number", "")
    with db() as conn:
        cancelled = conn.execute(
            """UPDATE holds AS h
               SET cancelled_at = now()
               FROM patrons AS p
               WHERE h.hold_id = %s
                 AND p.patron_id = h.patron_id
                 AND p.card_number = %s           -- only the hold's owner can cancel it
                 AND h.filled_at IS NULL AND h.cancelled_at IS NULL
               RETURNING h.hold_id""",
            (hold_id, card),
        ).fetchone()
    if cancelled is None:
        return "That hold can't be cancelled.", 400
    return redirect(url_for("hold_confirmation", hold_id=hold_id))
```

Notice the check that the card number matches the hold's patron. Without it, anyone could cancel anyone's hold by guessing numbers.

## Flask-SQLAlchemy (optional)

Many Flask tutorials use the **Flask-SQLAlchemy** extension and its ORM instead of writing SQL. It's the same idea as the SQLAlchemy ORM in the previous chapter:

```python
from flask_sqlalchemy import SQLAlchemy

app.config["SQLALCHEMY_DATABASE_URI"] = "postgresql+psycopg://postgres@localhost/library_db"
orm = SQLAlchemy(app)

class Branch(orm.Model):
    __tablename__ = "branches"
    __table_args__ = {"schema": "library"}
    branch_id = orm.Column(orm.Integer, primary_key=True)
    name = orm.Column(orm.String(80))
```

Either approach is fine for Assignment 2. Writing SQL directly keeps you close to what you've learned; an ORM saves typing in larger apps.

## Practice

1. Add a `/branches` page listing each branch with its number of items and public computers.
2. On the search page, add a drop-down to filter by format.
3. Add a "My holds" page: the patron enters their card number and sees their open holds, each with a Cancel button.

```{admonition} Data & Society
:class: seealso
Small interface choices decide who can use a library's website: labels for screen readers, forms that work on a cheap phone and a slow connection, error messages in plain language (and in Spanish, for a library where 13% of titles are Spanish-language). The database behind the site can be perfect, and the service can still be out of reach. Test your pages the way your least-advantaged patrons will use them.
```

```{admonition} AI check
:class: tip
**What AI tools do here.** AI generates whole Flask apps in one reply.

**What you need to know to check them.** Parameters, POST-redirect-GET, and settings that must never reach a public server, such as `debug=True` and secret keys written into the code.

**Try it.** Ask an AI for a Flask route that places a hold. Check it for parameters, `debug=True`, and a redirect after the POST. (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- Flask documentation: [Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) and [Tutorial](https://flask.palletsprojects.com/en/stable/tutorial/)
- DigitalOcean: [How to use a PostgreSQL database in a Flask application](https://www.digitalocean.com/community/tutorials/how-to-use-a-postgresql-database-in-a-flask-application) (uses psycopg2, but the ideas carry over)
- W3C Web Accessibility Initiative: [Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)

---

**Next:** [Flask and PostgreSQL - Jupyter Notebook](../../notebooks/10-flask-postgres.ipynb)
