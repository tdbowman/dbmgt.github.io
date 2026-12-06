# Python y PostgreSQL

Hasta ahora te has comunicado con PostgreSQL a través de DBeaver y psql. Las aplicaciones reales (el sitio web de una biblioteca, un quiosco de autopréstamo, un informe nocturno) se comunican con él desde el código. Este capítulo conecta **Python** con la base de datos de la PLPL.

| Biblioteca | Qué es | Úsala para |
|---|---|---|
| **psycopg** (versión 3) | El controlador (*driver*) estándar de PostgreSQL para Python | Ejecutar SQL directamente desde Python |
| **SQLAlchemy** | Un conjunto de herramientas y un ORM construidos sobre un controlador | Aplicaciones más grandes; Flask (siguiente capítulo) |
| **pandas** | Biblioteca de análisis de datos | Llevar los resultados de las consultas a una tabla para analizarlos y graficarlos |

```{note}
Los tutoriales antiguos usan **psycopg2**. Su sucesor, **psycopg 3** (que se importa como `psycopg`), es el que debe usar el código nuevo, y el que usa el libro *Programming in Python*. Los dos se ven casi iguales; abajo se señalan las diferencias principales.
```

## Configuración

```bash
pip install "psycopg[binary]" sqlalchemy pandas
```

(Con Anaconda: `conda install -c conda-forge psycopg sqlalchemy pandas`).

Todos los ejemplos se conectan a la base de datos del curso con esta **cadena de conexión**:

```python
DSN = "host=localhost dbname=library_db user=postgres options='-c search_path=library'"
# options='-c search_path=library' equivale a ejecutar SET search_path TO library
```

Fíjate en que no tiene contraseña. Nunca escribas una contraseña en tu código, donde termina en cada archivo que compartes o entregas. En su lugar, ponla en la **variable de entorno `PGPASSWORD`** antes de iniciar Python o Jupyter, y la biblioteca cliente de PostgreSQL la tomará automáticamente:

- macOS/Linux: `export PGPASSWORD=yourpassword`
- Windows (Símbolo del sistema): `set PGPASSWORD=yourpassword`

(Un [archivo `.pgpass`](https://www.postgresql.org/docs/current/libpq-pgpass.html) es una opción más permanente).

## Fundamentos de psycopg

### Conectarse, consultar, obtener resultados

```python
import psycopg

with psycopg.connect(DSN) as conn:
    rows = conn.execute(
        "SELECT name, public_computers FROM branches ORDER BY name"
    ).fetchall()

for name, computers in rows:
    print(f"{name}: {computers} public computers")
```

```text
Central Library: 60 public computers
Eastgate Branch: 24 public computers
...
```

El bloque `with` cierra la conexión cuando termina y **confirma** si no hubo errores (o revierte si los hubo).

| Método | Devuelve |
|---|---|
| `.fetchone()` | Una fila (una tupla), o `None` |
| `.fetchmany(n)` | Hasta `n` filas |
| `.fetchall()` | Todas las filas restantes, como una lista de tuplas |

Por defecto, las filas son tuplas. Para obtener diccionarios (`row["name"]`), usa una fábrica de filas (*row factory*):

```python
from psycopg.rows import dict_row

with psycopg.connect(DSN, row_factory=dict_row) as conn:
    branch = conn.execute("SELECT * FROM branches WHERE branch_id = 6").fetchone()
    print(branch["name"], branch["opened_on"])
```

### Parámetros: siempre

Pasa los valores **por separado** del SQL, usando marcadores `%s`. Nunca construyas SQL con f-strings o con `+`:

```python
card = input("Card number: ")

# INCORRECTO: inyección de SQL (consulta el módulo 14)
# conn.execute(f"SELECT * FROM patrons WHERE card_number = '{card}'")

# CORRECTO
with psycopg.connect(DSN) as conn:
    patron = conn.execute(
        "SELECT patron_id, display_name FROM patrons WHERE card_number = %s",
        (card,),                       # una tupla, incluso para un solo valor: fíjate en la coma
    ).fetchone()
```

El marcador siempre es `%s`, sea cual sea el tipo: números, fechas y texto por igual. psycopg convierte por ti los valores de Python (`int`, `str`, `datetime`, `Decimal`, `None`) a tipos de SQL.

### Insertar, actualizar, eliminar

```python
from datetime import date

with psycopg.connect(DSN) as conn:
    # INSERT ... RETURNING te da el nuevo id
    loan_id = conn.execute(
        """INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at, due_on)
           VALUES (%s, %s, %s, now(), %s)
           RETURNING loan_id""",
        (12, 42, 1, date(2026, 12, 21)),
    ).fetchone()[0]

    conn.execute("UPDATE items SET status = 'on_loan' WHERE item_id = %s", (12,))
    # al salir del bloque with se confirman los dos cambios juntos
```

Todo lo que está dentro de un bloque `with psycopg.connect(...)` es **una sola transacción**. Si alguna sentencia produce un error, no se confirma nada: la misma atomicidad que viste en [Transacciones](../module08/transactions.md).

### Manejar los errores

```python
import psycopg
from psycopg import errors

try:
    with psycopg.connect(DSN) as conn:
        conn.execute(
            "INSERT INTO patrons (card_number, display_name, home_branch_id, registered_on) "
            "VALUES (%s, %s, %s, current_date)",
            ("20000000000042", "Duplicate Card", 1),
        )
except errors.UniqueViolation:
    print("That card number is already in use.")
except psycopg.OperationalError as e:
    print("Could not connect to the database:", e)
```

Muestra a los usuarios un mensaje útil, no el error crudo de la base de datos, que puede revelar los nombres de las tablas y columnas a un atacante.

## Análisis con pandas

Para informes y gráficas, lleva una consulta directamente a un **DataFrame** de pandas:

```python
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

df = pd.read_sql(
    """SELECT b.name AS branch,
              date_trunc('month', s.started_at)::date AS month,
              count(*) AS sessions
       FROM library.computer_sessions AS s
       JOIN library.branches AS b ON b.branch_id = s.branch_id
       GROUP BY 1, 2
       ORDER BY 1, 2""",
    engine,
)

monthly = df.pivot(index="month", columns="branch", values="sessions")
print(monthly.tail())
monthly.plot(title="Public computer sessions per month")   # requiere matplotlib
```

Deja que la base de datos haga el trabajo pesado (combinar, filtrar, agrupar) y usa pandas para el último paso: reorganizar, graficar y calcular estadísticas.

## SQLAlchemy

**SQLAlchemy** funciona sobre psycopg. Tiene dos capas:

- **Core**: escribe SQL (o constrúyelo en Python) y ejecútalo con un grupo de conexiones (*connection pooling*) y otras comodidades.
- **ORM** (*object-relational mapper*, mapeador objeto-relacional): asocia las tablas con clases de Python, para que las filas se conviertan en objetos.

Las URL de conexión nombran el controlador: `postgresql+psycopg://usuario:contraseña@host/base_de_datos`.

### Core: SQL simple con parámetros con nombre

```python
from sqlalchemy import create_engine, text

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

with engine.connect() as conn:
    result = conn.execute(
        text("SELECT title, publication_year FROM library.titles "
             "WHERE language_code = :lang ORDER BY publication_year DESC LIMIT 5"),
        {"lang": "spa"},
    )
    for title, year in result:
        print(year, title)
```

### ORM: las tablas como clases (estilo de SQLAlchemy 2.0)

```python
from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Branch(Base):
    __tablename__ = "branches"
    __table_args__ = {"schema": "library"}

    branch_id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    public_computers: Mapped[int]
    items: Mapped[list["Item"]] = relationship(back_populates="branch")

class Item(Base):
    __tablename__ = "items"
    __table_args__ = {"schema": "library"}

    item_id: Mapped[int] = mapped_column(primary_key=True)
    barcode: Mapped[str] = mapped_column(String(14))
    status: Mapped[str]
    branch_id: Mapped[int] = mapped_column(ForeignKey("library.branches.branch_id"))
    branch: Mapped[Branch] = relationship(back_populates="items")

engine = create_engine("postgresql+psycopg://postgres@localhost/library_db")

with Session(engine) as session:
    southside = session.get(Branch, 6)
    print(southside.name, "owns", len(southside.items), "items")

    busy = session.scalars(
        select(Branch).where(Branch.public_computers > 20).order_by(Branch.name)
    ).all()
    print([b.name for b in busy])
```

El ORM escribe el SQL por ti. Es cómodo, pero aun así necesitas entender lo que genera, porque un ciclo descuidado del ORM puede enviar cientos de consultas donde bastaría un JOIN. Activa `create_engine(..., echo=True)` para ver el SQL.

```{note}
El código antiguo usa `from sqlalchemy.ext.declarative import declarative_base` y `session.query(Model)`. Ambos siguen funcionando, pero son heredados (*legacy*) en SQLAlchemy 2.x. El código nuevo usa `DeclarativeBase`, `Mapped` y `select()`, como se muestra.
```

## Un ejemplo pequeño y completo: un servicio de renovación

Esto junta las piezas: una función que una aplicación o un quiosco podría llamar para renovar un préstamo, reutilizando el procedimiento `renew_loan` de [Procedimientos almacenados](../module08/stored-procedures.md) si lo creaste, o haciendo el trabajo directamente:

```python
import psycopg
from psycopg import errors

def renew(card_number: str, loan_id: int) -> str:
    """Renew a loan if it belongs to this card. Returns a message for the patron."""
    with psycopg.connect(DSN) as conn:
        owner = conn.execute(
            """SELECT p.card_number
               FROM loans AS l JOIN patrons AS p ON p.patron_id = l.patron_id
               WHERE l.loan_id = %s AND l.returned_at IS NULL""",
            (loan_id,),
        ).fetchone()
        if owner is None or owner[0] != card_number:
            return "We couldn't find that loan on your card."
        try:
            conn.execute("CALL renew_loan(%s)", (loan_id,))
        except errors.RaiseException as e:
            return f"Sorry, this item can't be renewed: {e.diag.message_primary}"
        new_due = conn.execute("SELECT due_on FROM loans WHERE loan_id = %s", (loan_id,)).fetchone()[0]
        return f"Renewed! New due date: {new_due:%B %d, %Y}."
```

Fíjate en que se comprueba el número de tarjeta del usuario antes de hacer nada, para que un usuario no pueda renovar el préstamo de otro adivinando los identificadores de los préstamos.

## De psycopg2 a psycopg 3 de un vistazo

| psycopg2 | psycopg 3 |
|---|---|
| `import psycopg2` | `import psycopg` |
| `psycopg2.connect(database="x")` | `psycopg.connect(dbname="x")` o una cadena de conexión |
| `cur = conn.cursor(); cur.execute(...)` | Igual, o simplemente `conn.execute(...)` |
| `with conn:` confirma pero **no cierra** | `with psycopg.connect(...)` confirma **y** cierra |
| URL de SQLAlchemy `postgresql://` (usa psycopg2 por defecto) | `postgresql+psycopg://` |

## Práctica

1. Escribe una función de Python `branch_report()` que imprima el nombre de cada sucursal, su número de ejemplares y su número de préstamos de 2026.
2. Escribe `place_hold(card_number, title_id, pickup_branch_id)` que inserte una reserva, usando parámetros, y devuelva el nuevo `hold_id`.
3. Usa pandas para cargar los préstamos mensuales por `format` y graficar una línea por formato.

```{admonition} Datos y sociedad
:class: seealso
En el código es donde las políticas de privacidad funcionan o fracasan. Una base de datos puede restringir quién lee la tabla `patrons`, pero si la aplicación se conecta como superusuario y registra cada consulta (incluidos los números de tarjeta) en un archivo, las protecciones desaparecen. Conéctate con un rol de privilegios mínimos, no registres datos personales y mantén los secretos, como las contraseñas, fuera de tu código fuente.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los asistentes de programación con IA escriben código de bases de datos en Python. Mucho de lo que aprendieron usa psycopg2 y construye SQL con f-strings.

**Lo que necesitas saber para revisarlas.** Las consultas parametrizadas, psycopg 3 y la conexión con un rol que tenga solo los permisos que el programa necesita.

**Pruébalo.** Pídele a una IA código en Python que busque a un usuario por número de credencial. ¿Se pasa el número como parámetro? ¿Qué biblioteca importa? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de psycopg 3: [Getting started](https://www.psycopg.org/psycopg3/docs/basic/usage.html), [Passing parameters](https://www.psycopg.org/psycopg3/docs/basic/params.html), [Differences from psycopg2](https://www.psycopg.org/psycopg3/docs/basic/from_pg2.html) (en inglés)
- SQLAlchemy: [Unified Tutorial](https://docs.sqlalchemy.org/en/20/tutorial/index.html)
- pandas: [read_sql](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html)
- Rob & Coronel, *Database Systems*, capítulo 15, "Database Connectivity and Web Technologies" (en Canvas)

---

**Siguiente:** [Fundamentos de Flask](flask-basics.md)
