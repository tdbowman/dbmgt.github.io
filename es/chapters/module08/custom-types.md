# Tipos de datos personalizados

Los tipos integrados de PostgreSQL (`INTEGER`, `VARCHAR`, `DATE`, `NUMERIC`, `BOOLEAN`, `JSONB`...) cubren la mayoría de las necesidades. Pero a veces quieres un tipo que diga más sobre tus datos: "un ISBN", "un código postal de EE. UU.", "el estado de conservación de un ejemplar", "una dirección postal". PostgreSQL te permite definir los tuyos. La Tarea 3 te pide crear al menos uno.

Hay tres clases que usarás más:

| Clase | Qué es | Ejemplo |
|---|---|---|
| **ENUM** | Una lista fija y ordenada de etiquetas permitidas | `item_condition`: new, good, worn, damaged |
| **DOMAIN** | Un tipo existente más unas reglas (restricciones) | `us_zip`: `VARCHAR(5)` con exactamente cinco dígitos |
| **Compuesto** | Varios campos agrupados en un solo valor | `postal_address`: calle, ciudad, estado, código postal |

```sql
SET search_path TO library;
```

## Tipos ENUM

Un **tipo enumerado** solo permite las etiquetas que enumeras, en el orden en que las enumeras.

```sql
CREATE TYPE item_condition AS ENUM ('new', 'good', 'worn', 'damaged');

CREATE TABLE item_inspections (
    inspection_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    item_id        INTEGER        NOT NULL REFERENCES items(item_id),
    inspected_on   DATE           NOT NULL,
    condition      item_condition NOT NULL
);

INSERT INTO item_inspections (item_id, inspected_on, condition)
VALUES (1, '2026-11-01', 'good'),
       (2, '2026-11-01', 'damaged'),
       (3, '2026-11-02', 'worn');
```

Como las etiquetas tienen un orden, las comparaciones y el ordenamiento lo siguen, no el orden alfabético:

```sql
-- Todo lo que está en estado 'worn' o peor
SELECT * FROM item_inspections
WHERE condition >= 'worn'
ORDER BY condition;
```

Lo que no está en la lista se rechaza:

```sql
INSERT INTO item_inspections (item_id, inspected_on, condition)
VALUES (4, '2026-11-02', 'excellent');
-- ERROR:  invalid input value for enum item_condition: "excellent"
```

Puedes agregar etiquetas después, pero no es fácil quitarlas ni cambiarles el nombre:

```sql
ALTER TYPE item_condition ADD VALUE 'missing pages' AFTER 'worn';
SELECT enum_range(NULL::item_condition);
-- {new,good,worn,"missing pages",damaged}
```

```{note}
Si ejecutas `ADD VALUE` dentro de una transacción, no puedes usar la nueva etiqueta hasta que esa transacción se confirme.
```

### ¿ENUM, `CHECK` o tabla de búsqueda?

El esquema de la PLPL guarda `card_status` como `VARCHAR` con `CHECK (card_status IN ('active', 'expired', 'blocked'))`. Podría haber sido un ENUM, o una tabla aparte `card_statuses` con una clave foránea. Cómo elegir:

| Usa... | Cuando... |
|---|---|
| **ENUM** | La lista es corta, estable y tiene un orden natural; no necesitarás quitar valores |
| **`CHECK (... IN (...))`** | La lista es corta y estable, y quieres que sea fácil de cambiar |
| **Tabla de búsqueda + clave foránea** | La lista cambia, necesita información adicional (una descripción, una marca de "activo") o la administran personas que no programan a través de una interfaz |

## Tipos DOMAIN

Un **dominio** es un tipo existente con restricciones añadidas. Defines una regla una vez y la usas en todas las tablas que la necesiten.

```sql
CREATE DOMAIN isbn13_text AS VARCHAR(13)
    CHECK (VALUE ~ '^97[89][0-9]{10}$');     -- 978 o 979, y luego 10 dígitos más

CREATE DOMAIN us_zip AS VARCHAR(5)
    CHECK (VALUE ~ '^[0-9]{5}$');

SELECT '9780306406157'::isbn13_text, '60629'::us_zip;   -- bien
SELECT '6062'::us_zip;
-- ERROR:  value for domain us_zip violates check constraint "us_zip_check"
```

Ahora cualquier tabla puede usar `us_zip` como tipo de columna y obtener la regla gratis. Si la regla cambia, la cambias en un solo lugar. Los dominios encajan de forma natural con los identificadores que este curso insiste en que guardes como texto: ISBN, códigos postales, números de teléfono, números de tarjeta.

```{admonition} Datos y sociedad
:class: seealso
Un dominio es una regla sobre cómo es un valor *válido*, y toda regla excluye a alguien. `us_zip` rechaza los códigos postales canadienses y todas las direcciones internacionales. Un dominio de teléfono que exige diez dígitos de EE. UU. rechaza a un usuario con un celular mexicano. Antes de escribir la regla, pregúntate quiénes son en realidad tus usuarios.
```

## Tipos compuestos

Un **tipo compuesto** agrupa varios campos en un solo valor, como una fila pequeña. Es útil cuando el mismo grupo de campos aparece en varios lugares:

```sql
CREATE TYPE postal_address AS (
    street  VARCHAR(120),
    city    VARCHAR(60),
    state   CHAR(2),
    zip     VARCHAR(5)
);

CREATE TABLE vendors (
    vendor_id        INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name             VARCHAR(80) NOT NULL,
    billing_address  postal_address,
    shipping_address postal_address
);

INSERT INTO vendors (name, billing_address, shipping_address)
VALUES ('Lakeshore Book Supply',
        ROW('120 Wacker Dr', 'Chicago', 'IL', '60606'),
        ROW('77 Dock St',    'Gary',    'IN', '46402'));

-- Fíjate en los paréntesis que hacen falta para llegar a un campo
SELECT name,
       (billing_address).city  AS billing_city,
       (shipping_address).state AS ships_to_state
FROM vendors;
```

```{warning}
Las columnas compuestas meten varios valores en una sola columna, lo que no se lleva bien con la primera forma normal y hace más difícil indexar y restringir esos campos. Úsalas con moderación. Un tipo compuesto es más útil como **tipo de retorno de una función**, como abajo, o para un valor que realmente es una unidad, como un par de coordenadas.
```

### Resultados compuestos de funciones

Las funciones a menudo devuelven varias columnas. `RETURNS TABLE (...)` define la forma compuesta en la misma línea:

```sql
CREATE FUNCTION branch_summary(p_branch_id integer)
RETURNS TABLE (branch text, items bigint, loans_2026 bigint)
LANGUAGE sql
AS $$
    SELECT b.name,
           (SELECT count(*) FROM items AS i WHERE i.branch_id = b.branch_id),
           (SELECT count(*) FROM loans AS l
             WHERE l.checkout_branch_id = b.branch_id
               AND l.checked_out_at >= DATE '2026-01-01')
    FROM branches AS b
    WHERE b.branch_id = p_branch_id;
$$;

SELECT * FROM branch_summary(6);
```

| branch | items | loans_2026 |
|---|---:|---:|
| Southside Branch | 151 | 7049 |

(range-types-a-built-in-bonus)=
## Tipos de rango (un extra integrado)

PostgreSQL también tiene tipos de **rango** integrados, como `daterange` y `tstzrange`, que guardan un inicio y un fin como un solo valor. Combinados con una **restricción de exclusión**, pueden impedir reservaciones que se traslapen, algo muy difícil de lograr con restricciones normales:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE room_bookings (
    booking_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    branch_id  INTEGER NOT NULL REFERENCES branches(branch_id),
    room       VARCHAR(40) NOT NULL,
    during     TSTZRANGE NOT NULL,
    EXCLUDE USING gist (branch_id WITH =, room WITH =, during WITH &&)   -- && significa "se traslapa"
);

INSERT INTO room_bookings (branch_id, room, during)
VALUES (6, 'Community Room', '[2027-02-10 10:00, 2027-02-10 12:00)');

INSERT INTO room_bookings (branch_id, room, during)
VALUES (6, 'Community Room', '[2027-02-10 11:00, 2027-02-10 13:00)');
-- ERROR:  conflicting key value violates exclusion constraint
```

## Administrar los tipos

```sql
-- Listar tus tipos personalizados
SELECT t.typname,
       CASE t.typtype WHEN 'e' THEN 'enum' WHEN 'd' THEN 'domain' ELSE 'composite' END AS kind
FROM pg_type AS t
LEFT JOIN pg_class AS c ON c.oid = t.typrelid
WHERE t.typnamespace = 'library'::regnamespace
  AND (t.typtype IN ('e', 'd') OR (t.typtype = 'c' AND c.relkind = 'c'));

DROP DOMAIN IF EXISTS us_zip;
```

No puedes eliminar un tipo mientras una columna todavía lo use:

```sql
DROP TYPE item_condition;
-- ERROR:  cannot drop type item_condition because other objects depend on it
-- Primero elimina o cambia la columna, o usa DROP TYPE item_condition CASCADE
-- (¡que también elimina la columna!).
```

## Para la Tarea 3

Elige un tipo personalizado que **resuelva un problema de tu escenario** y explica el problema. "Hice un ENUM porque la tarea lo pedía" vale menos que "El personal escribía las notas de estado de forma inconsistente ('ok', 'Good', 'gd'); un ENUM las limita a cuatro valores acordados que además se ordenan del mejor al peor". Muestra la definición del tipo, una tabla que lo use y la evidencia de que rechaza un valor incorrecto.

## Práctica

1. Crea un dominio `card_number_text` para los números de tarjeta de la PLPL (14 dígitos que empiezan con `2`). Comprueba que todos los `patrons.card_number` existentes lo cumplan.
2. Crea un ENUM para los grupos de edad de los programas (`'all_ages'`, `'children'`, `'teens'`, `'adults'`, `'seniors'`). ¿Sería mejor aquí una tabla de búsqueda? ¿Por qué?
3. Usa `room_bookings` para reservar tres eventos que no se traslapen y uno que sí. Después escribe una consulta que liste las reservaciones de un día usando el operador `@>` ("contiene").

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA elige tipos y categorías por ti: aquí un enum, allá una lista `CHECK`.

**Lo que necesitas saber para revisarlas.** Los tipos personalizados imponen categorías, y cada lista de categorías decide quién cabe. Además, los enums son difíciles de cambiar después.

**Pruébalo.** Pídele a una IA un tipo de columna para el género o los pronombres de un usuario. ¿Qué categorías supuso, y quién no cabe? (El Módulo 13 vuelve sobre esto.) (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Enumerated Types](https://www.postgresql.org/docs/current/datatype-enum.html), [CREATE DOMAIN](https://www.postgresql.org/docs/current/sql-createdomain.html), [Composite Types](https://www.postgresql.org/docs/current/rowtypes.html), [Range Types](https://www.postgresql.org/docs/current/rangetypes.html) (en inglés)
