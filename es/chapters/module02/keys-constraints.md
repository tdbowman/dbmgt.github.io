# Claves y restricciones

## Por qué importan las claves

En una base de datos relacional, las **claves** (*keys*) son la manera de:

- identificar de forma única cada fila,
- conectar las tablas entre sí, y
- proteger la integridad de los datos.

Sin claves, no hay una forma confiable de decir "*este* usuario" o "la sucursal a la que pertenece *este* ejemplar".

Los ejemplos usan la base de datos de la Biblioteca Pública Prairie Lakes de [La base de datos del curso](../module01/course-database.md).

## Tipos de claves

### Clave primaria

Una **clave primaria** (*primary key*) identifica de forma única cada fila de una tabla.

**Reglas para las claves primarias:**

- es única para cada fila;
- nunca es `NULL`;
- cambia rara vez, idealmente nunca;
- hay una por tabla (aunque puede abarcar varias columnas).

La tabla `branches`:

| **branch_id** | name | public_computers |
|---:|---|---:|
| 1 | Central Library | 60 |
| 2 | Northfield Branch | 16 |
| 6 | Southside Branch | 26 |

```sql
-- (simplificado; la definición completa está en schema.sql)
CREATE TABLE branches (
    branch_id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              VARCHAR(80) NOT NULL UNIQUE,
    public_computers  SMALLINT    NOT NULL
);
```

### Clave foránea

Una **clave foránea** (*foreign key*) vincula una fila con una fila de otra tabla guardando la clave primaria de esa fila.

**branches**

| **branch_id** | name |
|---:|---|
| 1 | Central Library |
| 6 | Southside Branch |

**items**

| item_id | barcode | **branch_id** |
|---:|---|---:|
| 101 | 30000000000101 | 1 |
| 102 | 30000000000102 | 6 |
| 103 | 30000000000103 | 6 |

`items.branch_id` es una clave foránea que hace referencia a `branches.branch_id`: indica qué sucursal posee cada ejemplar.

```sql
-- (simplificado; la definición completa está en schema.sql)
CREATE TABLE items (
    item_id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    barcode    VARCHAR(14) NOT NULL UNIQUE,
    branch_id  INTEGER NOT NULL REFERENCES branches (branch_id)
);
```

### Claves candidatas

Una **clave candidata** es cualquier columna, o conjunto de columnas, que *podría* servir como clave primaria: única y nunca nula. En `patrons`, tanto `patron_id` como `card_number` son claves candidatas. Elegimos `patron_id` como clave primaria e hicimos `card_number` `UNIQUE`, porque las tarjetas se pierden y se reponen, y una clave primaria no debería cambiar.

### Claves compuestas

Una **clave compuesta** usa varias columnas juntas. Las tablas de unión (también llamadas tablas puente), que representan relaciones de muchos a muchos, casi siempre tienen una.

Un título puede tener varias materias, y una materia se aplica a muchos títulos. `title_subjects` los vincula:

| **title_id** | **subject_id** |
|---:|---:|
| 14 | 3 |
| 14 | 11 |
| 15 | 3 |

Ninguna de las dos columnas es única por sí sola, pero el **par** sí lo es: un título no puede tener la misma materia dos veces.

```sql
-- (simplificado; la definición completa está en schema.sql)
CREATE TABLE title_subjects (
    title_id   INTEGER NOT NULL REFERENCES titles (title_id),
    subject_id INTEGER NOT NULL REFERENCES subjects (subject_id),
    PRIMARY KEY (title_id, subject_id)
);
```

```{important}
**Tablas de unión: pon una clave primaria compuesta sobre las dos columnas de clave foránea y haz que ambas sean `NOT NULL`.** Una tabla de unión con su propia columna `id` y sin restricción sobre el par guardará tranquilamente el mismo vínculo dos veces, y todos los conteos que hagas después estarán mal. (Una clave primaria implica `NOT NULL`, pero escribirlo deja clara tu intención).
```

### Claves naturales frente a claves sustitutas

| | **Clave natural** | **Clave sustituta** |
|---|---|---|
| Qué es | Datos del mundo real que resultan ser únicos: ISBN, correo electrónico, número de tarjeta | Un valor generado sin significado: 1, 2, 3... o un UUID |
| Ventajas | Ya existe; tiene significado para las personas | Nunca necesita cambiar; no revela nada |
| Desventajas | Puede cambiar (la gente cambia de correo); puede faltar (los DVD no tienen ISBN); puede exponer información privada | Una columna más; no significa nada para las personas |

La PLPL usa claves primarias sustitutas en todas partes y conserva las claves naturales como columnas `UNIQUE` (`card_number`, `barcode`, `isbn13`). Es el patrón más común y un buen punto de partida.

```{warning}
Nunca uses un número de Seguro Social (SSN) ni otra identificación oficial como clave. Es información sensible, es blanco de robos y mucha gente no la tiene. Si no la necesitas, no la recojas en absoluto (módulo 14).
```

## Reglas de integridad

### Integridad de entidad

Cada valor de clave primaria es único y no nulo, así que cada fila se puede identificar.

### Integridad referencial

Cada valor de clave foránea coincide con una clave primaria existente (o es `NULL`, si se permite). No puedes registrar un préstamo para el usuario 99999 si no existe el usuario 99999.

```sql
-- Falla: no existe la sucursal 42
INSERT INTO library.items (title_id, branch_id, barcode, acquired_on)
VALUES (1, 42, '39999999999999', '2026-11-30');
-- ERROR:  insert or update on table "items" violates foreign key constraint "items_branch_id_fkey"
```

¿Qué debería pasar si alguien elimina una sucursal a la que todavía hacen referencia algunos ejemplares? Lo decides cuando creas la clave foránea:

| Opción | Comportamiento |
|--------|----------|
| `NO ACTION` / `RESTRICT` (predeterminada) | Rechaza la eliminación |
| `CASCADE` | Elimina también las filas que hacen referencia |
| `SET NULL` | Pone la clave foránea en `NULL` |
| `SET DEFAULT` | La pone en su valor predeterminado |

Para la PLPL, rechazar es lo correcto: no deberías poder eliminar una sucursal mientras todavía posee 900 ejemplares. Los detalles están en [Crear, modificar y eliminar](../module06/create-alter-drop.md).

### Integridad de dominio

Cada valor se ajusta al **dominio** de su columna: el tipo de datos más las reglas que tenga.

```sql
CREATE TABLE loans_demo (
    loan_id      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    renewals     SMALLINT    NOT NULL DEFAULT 0 CHECK (renewals BETWEEN 0 AND 3),
    due_on       DATE        NOT NULL,
    returned_at  TIMESTAMPTZ
);
```

| Restricción | Propósito |
|------------|---------|
| `NOT NULL` | El valor es obligatorio |
| `UNIQUE` | No se permiten duplicados |
| `CHECK` | Una regla personalizada |
| `DEFAULT` | Un valor que se usa cuando no se proporciona ninguno |

## Resumen

| Tipo de clave | Propósito |
|----------|---------|
| Clave primaria | Identifica de forma única cada fila |
| Clave foránea | Vincula con una fila de otra tabla |
| Clave candidata | Podría servir como clave primaria |
| Clave compuesta | Varias columnas juntas forman la clave; lo habitual en las tablas de unión |
| Natural / sustituta | Valor del mundo real frente a valor generado |

| Regla de integridad | Garantiza |
|------------|---------|
| De entidad | Cada fila se puede identificar |
| Referencial | Cada vínculo apunta a algo que existe |
| De dominio | Cada valor es del tipo correcto |

```{admonition} Datos y sociedad
:class: seealso
Elegir una clave natural es afirmar que todo el mundo *tiene* ese valor. Si haces del correo electrónico la clave de los usuarios, las personas sin correo no pueden obtener una tarjeta. Si la clave es una identificación oficial, quedan fuera las personas que no la tienen o que temen compartirla. Una clave sustituta no hace suposiciones sobre la persona.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Las herramientas de IA proponen claves primarias sin preguntar, con frecuencia una clave natural como el correo electrónico.

**Lo que necesitas saber para revisarlas.** Las claves, las reglas de integridad y lo que afirma toda clave natural: que todo el mundo tiene ese valor.

**Pruébalo.** Pídele a una IA que diseñe una tabla `patron`. ¿Qué eligió como clave primaria, y a quién dejaría fuera esa clave? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Watt, A. (2014). *Database design* (2.ª ed.), capítulo 8, "The Entity Relationship Data Model", y capítulo 9, "Integrity Rules and Constraints". BCcampus. [opentextbc.ca/dbdesign01](https://opentextbc.ca/dbdesign01/) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 3, "The Relational Database Model" (en Canvas)
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), capítulo 2 (en Canvas)

---

**Siguiente módulo:** [Modelado de datos y bases de datos](../module03/overview.md)
