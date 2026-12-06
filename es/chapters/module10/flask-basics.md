# Fundamentos de Flask

**Flask** es un marco de trabajo (*framework*) web ligero para Python. Unas cuantas líneas de Python convierten funciones en páginas web y, con psycopg (capítulo anterior), esas páginas pueden leer y escribir en PostgreSQL. En este capítulo construirás un pequeño **catálogo de la PLPL**: buscar títulos, ver qué sucursales tienen ejemplares y hacer una reserva.

## Instalación

```bash
pip install flask "psycopg[binary]"
```

## Hola, biblioteca

Guarda esto como `app.py`:

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Welcome to the Prairie Lakes Public Library catalog!"

if __name__ == "__main__":
    app.run(debug=True)
```

Ejecuta `python app.py` y visita <http://localhost:5000>.

`@app.route("/")` conecta una **URL** con una **función de vista**: cuando un navegador pide `/`, Flask ejecuta `home()` y devuelve lo que esta regresa. `debug=True` recarga la aplicación cuando guardas cambios y muestra errores detallados. Nunca lo uses en un servidor público.

## Rutas con variables y métodos

```python
from flask import request

@app.route("/titles/<int:title_id>")          # /titles/42 llama a title(42)
def title(title_id):
    return f"Title number {title_id}"

@app.route("/search")                          # /search?q=garden
def search():
    q = request.args.get("q", "")
    return f"You searched for {q}"

@app.route("/holds", methods=["POST"])         # solo acepta envíos de formularios
def place_hold():
    card = request.form["card_number"]
    return f"Hold requested for card {card}"
```

| Método HTTP | Se usa para | CRUD |
|---|---|---|
| `GET` | Mostrar una página (el predeterminado) | Leer |
| `POST` | Enviar un formulario que cambia algo | Crear, actualizar, eliminar |

## Plantillas

Construir HTML con cadenas de Python se vuelve un desorden muy rápido. Flask usa **plantillas Jinja2**: archivos HTML con marcadores, guardados en una carpeta `templates/`.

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

- `{{ ... }}` inserta un valor, **escapado automáticamente**, para que un título que contenga `<script>` no pueda ejecutar código en el navegador.
- `{% ... %}` es lógica: `if`, `for`.
- Usa `<label>` de verdad en los campos de los formularios para que los usuarios de lectores de pantalla sepan para qué sirve cada casilla.

## Conectarse a PostgreSQL

Una función auxiliar abre una conexión en cada solicitud (está bien para aprender; las aplicaciones reales usan un **grupo de conexiones**, como `psycopg_pool`):

```python
import psycopg
from psycopg.rows import dict_row
from flask import Flask, render_template, request, redirect, url_for, abort

DSN = "host=localhost dbname=library_db user=postgres options='-c search_path=library'"

app = Flask(__name__)

def db():
    # dict_row permite que las plantillas escriban t.title en lugar de t[1]
    return psycopg.connect(DSN, row_factory=dict_row)
```

Como en el capítulo anterior, la contraseña sale de la variable de entorno `PGPASSWORD`, no de tu código.

## Leer: páginas de búsqueda y de detalle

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
                (f"%{q}%",),                 # los comodines van en el VALOR, no en el SQL
            ).fetchall()
    return render_template("search.html", q=q, results=results)


@app.route("/titles/<int:title_id>")
def title_detail(title_id):
    with db() as conn:
        t = conn.execute("SELECT * FROM titles WHERE title_id = %s", (title_id,)).fetchone()
        if t is None:
            abort(404)                        # "No encontrado"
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

## Crear: hacer una reserva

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

El patrón **POST → redirección → GET** significa que recargar la página de confirmación no vuelve a enviar el formulario ni hace una segunda reserva.

## Actualizar y eliminar

El patrón es el mismo: un formulario hace `POST` a una ruta que ejecuta un `UPDATE` o un `DELETE` parametrizado y redirige. Por ejemplo, cancelar una reserva:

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

Fíjate en la comprobación de que el número de tarjeta coincida con el usuario de la reserva. Sin ella, cualquiera podría cancelar la reserva de cualquier otra persona adivinando números.

## Flask-SQLAlchemy (opcional)

Muchos tutoriales de Flask usan la extensión **Flask-SQLAlchemy** y su ORM en lugar de escribir SQL. Es la misma idea que el ORM de SQLAlchemy del capítulo anterior:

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

Cualquiera de los dos enfoques sirve para la Tarea 2. Escribir SQL directamente te mantiene cerca de lo que has aprendido; un ORM te ahorra escribir en las aplicaciones más grandes.

## Práctica

1. Agrega una página `/branches` que liste cada sucursal con su número de ejemplares y de computadoras públicas.
2. En la página de búsqueda, agrega una lista desplegable para filtrar por formato.
3. Agrega una página "Mis reservas": el usuario escribe su número de tarjeta y ve sus reservas abiertas, cada una con un botón para cancelarla.

```{admonition} Datos y sociedad
:class: seealso
Las pequeñas decisiones de interfaz deciden quién puede usar el sitio web de una biblioteca: etiquetas para los lectores de pantalla, formularios que funcionen en un teléfono barato y con una conexión lenta, mensajes de error en lenguaje claro (y en español, en una biblioteca donde el 13% de los títulos están en español). La base de datos detrás del sitio puede ser perfecta y el servicio, aun así, quedar fuera de alcance. Prueba tus páginas como las usarán tus usuarios con menos ventajas.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA genera aplicaciones Flask completas en una sola respuesta.

**Lo que necesitas saber para revisarlas.** Los parámetros, el patrón POST, redirección, GET y los ajustes que nunca deben llegar a un servidor público, como `debug=True` y las claves secretas escritas en el código.

**Pruébalo.** Pídele a una IA una ruta de Flask que haga una reserva. Revisa los parámetros, `debug=True` y la redirección después del POST. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de Flask: [Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) y [Tutorial](https://flask.palletsprojects.com/en/stable/tutorial/) (en inglés)
- DigitalOcean: [How to use a PostgreSQL database in a Flask application](https://www.digitalocean.com/community/tutorials/how-to-use-a-postgresql-database-in-a-flask-application) (usa psycopg2, pero las ideas se aplican igual)
- W3C Web Accessibility Initiative: [Forms tutorial](https://www.w3.org/WAI/tutorials/forms/)

---

**Siguiente:** [Flask y PostgreSQL: cuaderno de Jupyter](../../notebooks/10-flask-postgres.ipynb)
