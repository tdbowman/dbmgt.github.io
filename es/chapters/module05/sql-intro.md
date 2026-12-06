# Introducción a SQL

## ¿Qué es SQL?

**SQL (*Structured Query Language*, lenguaje de consulta estructurado)** es el lenguaje estándar para trabajar con bases de datos relacionales. En inglés se pronuncia "sequel" o "S-Q-L"; en español es común decir "ese-cu-ele". Todas las formas son válidas.

Con SQL puedes:

- **Recuperar** datos (consultas)
- **Insertar, actualizar y eliminar** datos
- **Crear y modificar** las estructuras de la base de datos
- **Controlar** quién puede ver y cambiar qué

## Un poco de historia

| Año | Hito |
|------|-----------|
| 1970 | E. F. Codd propone el modelo relacional en IBM |
| 1974 | Investigadores de IBM crean SEQUEL, que se convierte en SQL |
| 1979 | Oracle lanza la primera base de datos SQL comercial |
| 1986 | SQL se convierte en un estándar ANSI (ISO lo adopta en 1987) |
| 1996 | PostgreSQL recibe su nombre; desciende del proyecto POSTGRES de Berkeley (1986) |
| Hoy | SQL sigue siendo el lenguaje de datos más usado, más de 50 años después |

## Categorías de comandos de SQL

| Categoría | Propósito | Comandos |
|---|---|---|
| **DDL**: lenguaje de definición de datos (*Data Definition Language*) | Definir la estructura | `CREATE`, `ALTER`, `DROP`, `TRUNCATE` |
| **DML**: lenguaje de manipulación de datos (*Data Manipulation Language*) | Trabajar con los datos | `SELECT`, `INSERT`, `UPDATE`, `DELETE` |
| **DCL**: lenguaje de control de datos (*Data Control Language*) | Controlar el acceso | `GRANT`, `REVOKE` |
| **TCL**: lenguaje de control de transacciones (*Transaction Control Language*) | Agrupar cambios | `BEGIN`, `COMMIT`, `ROLLBACK` |

A los cuatro comandos DML se les suele llamar **CRUD**, por sus siglas en inglés: **C**reate (crear, `INSERT`), **R**ead (leer, `SELECT`), **U**pdate (actualizar, `UPDATE`), **D**elete (eliminar, `DELETE`). Casi todas las aplicaciones, desde un catálogo de biblioteca hasta Canvas, son CRUD por dentro.

## SQL es declarativo

SQL es **declarativo**: describes *qué* quieres, no *cómo* obtenerlo.

**Imperativo (Python):** tú escribes el ciclo.

```python
results = []
for loan in loans:
    if loan.returned_at is None:
        results.append(loan)
```

**Declarativo (SQL):** tú describes el resultado.

```sql
SELECT * FROM loans WHERE returned_at IS NULL;
```

El **planificador de consultas** (*query planner*) de PostgreSQL decide cómo encontrar esas filas: si leer toda la tabla, usar un índice, etc. (En el módulo 8 aprenderás a ver sus decisiones).

## Fundamentos de la sintaxis

Todos los ejemplos usan la base de datos del curso (consulta [La base de datos del curso](../module01/course-database.md)):

```sql
SET search_path TO library;
```

**Las palabras clave no distinguen entre mayúsculas y minúsculas.** Estas consultas son idénticas:

```sql
SELECT * FROM branches;
select * from branches;
```

La convención habitual, que usa este libro, es escribir las palabras clave en MAYÚSCULAS y los nombres de tablas y columnas en minúsculas_con_guiones_bajos.

**Las sentencias terminan en punto y coma.** En DBeaver, Ctrl+Enter ejecuta la sentencia donde está el cursor; Alt+X ejecuta todo el script.

Los **comentarios** le explican tu intención a la siguiente persona que lea el código, que muchas veces eres tú mismo un mes después:

```sql
-- Un comentario de una línea

/* A comment
   over several lines */

SELECT name FROM branches;   -- un comentario al final de una línea
```

**Los espacios en blanco no importan**, así que úsalos para que las consultas se lean bien:

```sql
SELECT name, public_computers
FROM branches
WHERE public_computers > 20
ORDER BY public_computers DESC;
```

**El texto va entre comillas simples; los nombres pueden ir entre comillas dobles.** `'Southside Branch'` es un valor de texto. `"Branch Name"` es un identificador (el nombre de una columna o tabla), que solo se necesita si el nombre tiene espacios o mayúsculas. Confundirlas es uno de los errores más comunes de quienes empiezan.

## CRUD en cuatro sentencias

La mejor manera de aprenderlas es probarlas en una tabla propia. Crea un esquema de práctica para no cambiar los datos de la biblioteca:

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;

CREATE TABLE reading_list (
    entry_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title      VARCHAR(200) NOT NULL,
    author     VARCHAR(120),
    pages      INTEGER CHECK (pages > 0),
    finished   BOOLEAN NOT NULL DEFAULT false
);
```

`GENERATED ALWAYS AS IDENTITY` le dice a PostgreSQL que numere las filas por ti: 1, 2, 3, etc. Aprenderás más en [Fundamentos del DDL](../module06/ddl-basics.md).

### Crear: `INSERT`

```sql
-- Una fila; enumera las columnas a las que les das valor
INSERT INTO reading_list (title, author, pages)
VALUES ('Parable of the Sower', 'Octavia E. Butler', 345);

-- Varias filas en una sola sentencia (más rápido que de una en una)
INSERT INTO reading_list (title, author, pages)
VALUES ('The Name of the Rose', 'Umberto Eco', 536),
       ('Braiding Sweetgrass', 'Robin Wall Kimmerer', 408),
       ('Klara and the Sun', 'Kazuo Ishiguro', 303),
       ('The Library Book', 'Susan Orlean', 336);

-- RETURNING te muestra lo que se acaba de crear, incluido el nuevo id
INSERT INTO reading_list (title, author)
VALUES ('Data Feminism', 'Catherine D''Ignazio and Lauren F. Klein')
RETURNING entry_id, title;
```

Fíjate en las dos comillas simples de `D''Ignazio`: así se pone un apóstrofo dentro de un valor de texto.

### Leer: `SELECT`

```sql
SELECT * FROM reading_list;

SELECT title, pages
FROM reading_list
WHERE pages > 350;
```

El siguiente capítulo, [Sentencias SELECT](select-statements.md), trata `SELECT` a fondo.

### Actualizar: `UPDATE`

```sql
-- Cambiar una fila: identifícala por su clave primaria
UPDATE reading_list
SET finished = true
WHERE entry_id = 1;

-- Cambiar varias filas a la vez
UPDATE reading_list
SET finished = true
WHERE pages < 340;
```

### Eliminar: `DELETE`

```sql
-- Eliminar una fila
DELETE FROM reading_list
WHERE entry_id = 6;

-- Eliminar varias filas
DELETE FROM reading_list
WHERE finished = true;
```

```{danger}
**`UPDATE` y `DELETE` sin `WHERE` cambian todas las filas de la tabla.** `DELETE FROM reading_list;` la vacía sin pedir confirmación. Dos hábitos evitan desastres:

1. **Escribe primero el `WHERE`, como un `SELECT`.** Ejecuta `SELECT * FROM reading_list WHERE finished = true;`, comprueba que las filas sean las que quieres y después cambia `SELECT *` por `DELETE`.
2. **Usa una transacción** cuando no estés seguro: `BEGIN;`, ejecuta el cambio, revisa el resultado y luego `COMMIT;` para conservarlo o `ROLLBACK;` para deshacerlo. (Más en [Transacciones](../module08/transactions.md)).
```

## Explorar una base de datos

En **psql**:

| Comando | Muestra |
|---|---|
| `\dn` | Los esquemas |
| `\dt library.*` | Las tablas del esquema `library` |
| `\d library.loans` | Las columnas, tipos, claves e índices de una tabla |

Son comandos de psql, no SQL, así que no funcionan en DBeaver. En DBeaver, despliega el Database Navigator, o haz doble clic en una tabla y abre sus pestañas **Properties** y **ER Diagram**. En cualquier herramienta funciona este SQL:

```sql
-- Columnas de la tabla loans
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'library' AND table_name = 'loans'
ORDER BY ordinal_position;
```

## Buenas prácticas

1. **Usa nombres con significado**: `checked_out_at`, no `cdt` ni `x1`.
2. **Sé coherente**: palabras clave en MAYÚSCULAS, nombres en minúsculas_con_guiones_bajos.
3. **Una cláusula por línea** en todo lo que ocupe más de una línea.
4. **Comenta el porqué**, no el qué: `-- excluir los libros electrónicos, que no pueden tener retraso`.
5. **Usa alias de tabla** al combinar tablas: `FROM loans AS l JOIN patrons AS p ON ...`.
6. **Ejecuta todo tu script de principio a fin en una base de datos nueva** antes de entregarlo.

## Errores comunes

| Error | Causa habitual | Solución |
|-------|-------|-----|
| `relation "loans" does not exist` | Nombre de tabla mal escrito o esquema equivocado | `SET search_path TO library;` o escribe `library.loans` |
| `column "Southside Branch" does not exist` | Texto entre comillas dobles | Usa comillas simples para los valores |
| `syntax error at or near ...` | Falta una coma o un paréntesis justo *antes* del lugar que se indica | Revisa la línea de arriba |
| `null value in column ... violates not-null constraint` | Se omitió una columna obligatoria | Proporciona un valor o revisa el valor predeterminado de la columna |
| `duplicate key value violates unique constraint` | Ya existe un valor que debe ser único | Compruébalo antes con un `SELECT` o usa `ON CONFLICT` |
| `permission denied` | Tu usuario no puede hacer eso | Consulta el módulo 14 |

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe sentencias `UPDATE` y `DELETE` que se ejecutan de inmediato y hacen exactamente lo que dicen.

**Lo que necesitas saber para revisarlas.** Escribe primero el `WHERE` como un `SELECT`, y envuelve los cambios riesgosos en una transacción. Un `DELETE` escrito por una IA merece el mismo hábito que uno tuyo.

**Pruébalo.** Pídele a una IA que "elimine a los usuarios con credencial vencida". Antes de ejecutarlo, convierte su `WHERE` en un `SELECT`. Luego ejecuta el `DELETE` dentro de `BEGIN` ... `ROLLBACK`. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Comprueba lo que aprendiste

1. Clasifica cada uno como DDL, DML, DCL o TCL: `ALTER TABLE`, `INSERT`, `ROLLBACK`, `GRANT`, `TRUNCATE`.
2. Escribe un `INSERT` que agregue tres libros a `reading_list` en una sola sentencia.
3. Escribe el `SELECT` que ejecutarías antes de `DELETE FROM reading_list WHERE author IS NULL;`. ¿Por qué?
4. ¿Qué agrega `RETURNING` y cuándo lo necesitaría una aplicación?

```{admonition} Datos y sociedad
:class: seealso
`DELETE` quita una fila de la tabla, pero no necesariamente del mundo: los respaldos, los registros (*logs*), las réplicas y las exportaciones todavía pueden conservarla. Cuando un usuario le pide a una biblioteca que borre su registro, "ejecutamos un `DELETE`" puede no ser toda la verdad. El módulo 14 vuelve a este tema.
```

## Lecturas opcionales

- Documentación de PostgreSQL: [The SQL Language: Getting Started](https://www.postgresql.org/docs/current/tutorial-sql.html) y [Data Manipulation](https://www.postgresql.org/docs/current/dml.html) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 7, "Introduction to Structured Query Language" (en Canvas)
- Vidhya, Jeyaram e Ishwarya, *Database Management Systems*, capítulo 4, "SQL Fundamentals" ([ProQuest Ebook Central](https://ebookcentral.proquest.com/lib/dom/detail.action?docID=5248352))
- W3Schools: [PostgreSQL Tutorial](https://www.w3schools.com/postgresql/postgresql_intro.php) (en inglés)

---

**Siguiente:** [Sentencias SELECT](select-statements.md)
