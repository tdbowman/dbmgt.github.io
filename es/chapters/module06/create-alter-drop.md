# CREATE, ALTER, DROP

Este capítulo construye una pequeña base de datos desde cero y después la modifica. Nuestro escenario: la PLPL quiere permitir que los usuarios **se inscriban en programas** (hora del cuento, círculos de conversación de inglés, sesiones de ayuda para buscar empleo) y prestar **equipo del makerspace** (impresoras 3D, máquinas de coser, laptops). Lo construiremos en un esquema `practice`, junto a los datos del curso.

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;
```

## `CREATE TABLE`

### Sintaxis

```sql
CREATE TABLE table_name (
    column_name  data_type  column_constraints,
    ...
    table_constraints
);
```

### Una tabla sencilla

```sql
CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    loan_days          SMALLINT    NOT NULL DEFAULT 7 CHECK (loan_days BETWEEN 1 AND 30),
    requires_training  BOOLEAN     NOT NULL DEFAULT false
);
```

### Una tabla con todo tipo de restricciones

Las restricciones de columna van después de la columna; las restricciones de tabla van al final y pueden abarcar varias columnas. Ponerles nombre (`CONSTRAINT nombre ...`) produce errores más claros.

```sql
CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY,
    equipment_type_id  INTEGER      NOT NULL,
    branch_id          INTEGER      NOT NULL,
    asset_tag          VARCHAR(12)  NOT NULL,
    purchased_on       DATE         NOT NULL,
    cost               NUMERIC(8,2),
    retired            BOOLEAN      NOT NULL DEFAULT false,

    CONSTRAINT pk_equipment        PRIMARY KEY (equipment_id),
    CONSTRAINT uq_equipment_tag    UNIQUE (asset_tag),
    CONSTRAINT fk_equipment_type   FOREIGN KEY (equipment_type_id)
                                   REFERENCES equipment_types (equipment_type_id),
    CONSTRAINT fk_equipment_branch FOREIGN KEY (branch_id)
                                   REFERENCES library.branches (branch_id),
    CONSTRAINT chk_equipment_cost  CHECK (cost >= 0)
);
```

### Una tabla de unión para una relación de muchos a muchos

Un usuario puede inscribirse en muchos programas, y un programa tiene muchas personas inscritas. Es una relación de muchos a muchos, así que necesita una **tabla de unión (tabla puente)** cuya clave primaria combine las dos claves foráneas:

```sql
CREATE TABLE program_registrations (
    program_id     INTEGER     NOT NULL REFERENCES library.programs (program_id) ON DELETE CASCADE,
    patron_id      INTEGER     NOT NULL REFERENCES library.patrons  (patron_id),
    registered_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    attended       BOOLEAN,                         -- NULL hasta que se realice el programa
    PRIMARY KEY (program_id, patron_id)             -- clave compuesta: una inscripción por usuario por programa
);
```

La clave primaria compuesta cumple dos funciones: identifica cada fila e **impide los duplicados**: el mismo usuario no puede inscribirse dos veces en el mismo programa.

### `IF NOT EXISTS`

```sql
CREATE TABLE IF NOT EXISTS equipment_types (
    equipment_type_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(60) NOT NULL UNIQUE
);
-- NOTICE:  relation "equipment_types" already exists, skipping
```

Es útil en scripts que ejecutas más de una vez. Ten en cuenta que *no* comprueba si la tabla existente tiene las mismas columnas.

### `CREATE TABLE ... AS`: una tabla a partir de una consulta

```sql
-- Una instantánea de los préstamos de 2026 para analizarlos
CREATE TABLE loans_2026 AS
SELECT * FROM library.loans
WHERE checked_out_at >= '2026-01-01';

-- Las mismas columnas, ninguna fila
CREATE TABLE loans_empty AS
SELECT * FROM library.loans
WITH NO DATA;
```

`CREATE TABLE AS` copia las columnas y los datos, pero **no** las claves primarias, las claves foráneas, los índices, los valores predeterminados ni la configuración de identidad. Para copiar la estructura completa de una tabla, usa `CREATE TABLE new_table (LIKE old_table INCLUDING ALL);`.

## Acciones de las claves foráneas

¿Qué debería pasarle a una inscripción si se elimina su programa? Lo decides con `ON DELETE` (y, con menos frecuencia, con `ON UPDATE`):

| Opción | Cuando se elimina la fila referenciada... |
|--------|----------|
| `NO ACTION` (la predeterminada) | ...la eliminación falla si algo todavía hace referencia a ella |
| `RESTRICT` | ...la eliminación falla, y se comprueba de inmediato (casi igual que `NO ACTION`) |
| `CASCADE` | ...también se eliminan las filas que hacen referencia |
| `SET NULL` | ...la clave foránea se pone en `NULL` |
| `SET DEFAULT` | ...la clave foránea se pone en su valor predeterminado |

Arriba, eliminar un programa se propaga **en cascada** a sus inscripciones (no significan nada sin el programa), pero eliminar a un usuario que tiene inscripciones queda **bloqueado** (lo predeterminado). Elige de manera deliberada: un `CASCADE` en la relación equivocada puede eliminar sin aviso mucho más de lo que pretendías.

## `ALTER TABLE`

Los requisitos reales cambian. `ALTER TABLE` modifica una tabla sin perder sus datos.

```sql
-- Agregar una columna (las filas existentes reciben NULL o el valor predeterminado)
ALTER TABLE equipment ADD COLUMN serial_number VARCHAR(40);
ALTER TABLE equipment ADD COLUMN condition_notes TEXT DEFAULT '';

-- Quitar una columna (y sus datos)
ALTER TABLE equipment DROP COLUMN condition_notes;

-- Cambiar el nombre de una columna o de una tabla
ALTER TABLE equipment RENAME COLUMN asset_tag TO tag_number;
ALTER TABLE equipment RENAME TO makerspace_equipment;

-- Cambiar un tipo (PostgreSQL convierte los valores existentes; USING indica cómo hacerlo cuando no puede adivinarlo)
ALTER TABLE makerspace_equipment ALTER COLUMN tag_number TYPE VARCHAR(20);
ALTER TABLE equipment_types ALTER COLUMN loan_days TYPE INTEGER USING loan_days::integer;

-- Exigir un valor o dejar de exigirlo
ALTER TABLE makerspace_equipment ALTER COLUMN cost SET NOT NULL;   -- falla si alguna fila tiene NULL
ALTER TABLE makerspace_equipment ALTER COLUMN cost DROP NOT NULL;

-- Definir o quitar un valor predeterminado
ALTER TABLE equipment_types ALTER COLUMN loan_days SET DEFAULT 14;
ALTER TABLE equipment_types ALTER COLUMN loan_days DROP DEFAULT;

-- Agregar y quitar restricciones
ALTER TABLE makerspace_equipment
    ADD CONSTRAINT chk_purchased_not_future CHECK (purchased_on <= DATE '2027-12-31');
ALTER TABLE makerspace_equipment
    DROP CONSTRAINT chk_purchased_not_future;
```

Agregar una restricción comprueba **todas las filas existentes**. Si alguna fila viola la nueva regla, el `ALTER` falla, lo cual es una razón más para encontrar y corregir primero los datos desordenados.

## `DROP TABLE`

```sql
DROP TABLE loans_empty;
DROP TABLE IF EXISTS loans_empty;            -- no da error si ya no existe
DROP TABLE IF EXISTS loans_2026, loans_empty; -- varias a la vez
```

Si otros objetos dependen de una tabla (una clave foránea de otra tabla, una vista), `DROP` falla. `CASCADE` también elimina esos objetos dependientes:

```sql
DROP TABLE equipment_types CASCADE;
-- NOTICE:  drop cascades to constraint fk_equipment_type on table makerspace_equipment
```

Lee el `NOTICE` con atención. Aquí `CASCADE` eliminó solo la *restricción*, no la otra tabla; pero con las vistas, elimina la vista completa.

## `TRUNCATE`

`TRUNCATE` quita todas las filas, mucho más rápido que `DELETE` en una tabla grande:

```sql
TRUNCATE TABLE program_registrations;
TRUNCATE TABLE makerspace_equipment RESTART IDENTITY;   -- además reinicia los identificadores en 1
```

| | `DELETE FROM t` | `TRUNCATE t` |
|---|---|---|
| Cláusula `WHERE` | Sí | No, siempre todas las filas |
| Velocidad en tablas grandes | Más lento (fila por fila) | Rápido |
| Activa los disparadores de fila | Sí | No |
| Se puede revertir | Sí | Sí, en PostgreSQL |
| Reinicia la identidad | No | Opcional (`RESTART IDENTITY`) |

## Todo junto: un script que puedes volver a ejecutar

Las tareas piden un script que construya tu base de datos desde cero. Haz que **se pueda volver a ejecutar**: primero elimina (las hijas antes que las padres) y después crea (las padres antes que las hijas).

```sql
-- build_makerspace.sql
BEGIN;

DROP TABLE IF EXISTS equipment_loans;
DROP TABLE IF EXISTS makerspace_equipment;
DROP TABLE IF EXISTS equipment;
DROP TABLE IF EXISTS equipment_types;

CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    loan_days          SMALLINT    NOT NULL DEFAULT 7 CHECK (loan_days BETWEEN 1 AND 30),
    requires_training  BOOLEAN     NOT NULL DEFAULT false
);

CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_type_id  INTEGER     NOT NULL REFERENCES equipment_types (equipment_type_id),
    branch_id          INTEGER     NOT NULL REFERENCES library.branches (branch_id),
    asset_tag          VARCHAR(12) NOT NULL UNIQUE,
    purchased_on       DATE        NOT NULL
);

CREATE TABLE equipment_loans (
    equipment_loan_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id       INTEGER     NOT NULL REFERENCES equipment (equipment_id),
    patron_id          INTEGER     NOT NULL REFERENCES library.patrons (patron_id),
    lent_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
    due_on             DATE        NOT NULL,
    returned_at        TIMESTAMPTZ
);

INSERT INTO equipment_types (name, loan_days, requires_training)
VALUES ('3D printer', 1, true), ('Sewing machine', 7, false), ('Laptop', 14, false);

INSERT INTO equipment (equipment_type_id, branch_id, asset_tag, purchased_on)
VALUES (1, 1, 'MK-0001', '2025-09-01'),
       (2, 6, 'MK-0002', '2025-10-15'),
       (3, 6, 'MK-0003', '2026-01-20');

COMMIT;
```

Envolverlo en `BEGIN ... COMMIT` significa que, si hay un error a la mitad, no queda nada construido a medias.

## Práctica

1. Agrega una columna `max_registrations` a una copia de `programs`, con un `CHECK` que exija que sea positiva.
2. Crea una tabla de unión `equipment_training` que registre qué usuarios completaron la capacitación en qué tipos de equipo, y en qué fecha. ¿Cuál es su clave primaria?
3. Cambia `equipment.asset_tag` para que admita 20 caracteres. Después intenta agregar `NOT NULL` a una columna que tenga un `NULL` y lee el error.

```{admonition} Datos y sociedad
:class: seealso
`ON DELETE CASCADE` y `DROP ... CASCADE` son eficientes, y también son la forma en que los datos desaparecen sin que nadie se dé cuenta. Piensa en los registros que importan a las personas, como el historial de inscripciones de un usuario o la constancia de que se le perdonó una multa: ¿de verdad eliminar una fila debería borrar todo lo demás de forma automática? A veces el diseño más responsable es marcar una fila como inactiva (`retired = true`) en lugar de eliminarla.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA sugiere comandos `ALTER` y `DROP`, y recurre a `CASCADE` cuando algo estorba.

**Lo que necesitas saber para revisarlas.** Qué elimina `CASCADE` y cómo elegir a propósito el comportamiento `ON DELETE`.

**Pruébalo.** Pregúntale a una IA cómo eliminar una columna de la que depende una vista. ¿Sugiere `CASCADE`? ¿Qué más desaparecería? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html), [Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html), [Foreign Keys](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK) (en inglés)
- PostgreSQL Tutorial: [ALTER TABLE](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-alter-table/) y [Temporary Tables](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-temporary-table/)

---

**Siguiente:** [Práctica de DDL: cuaderno de Jupyter](../../notebooks/06-ddl-practice.ipynb)
