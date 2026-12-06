# Cargar, limpiar y exportar datos

Diseñar un esquema normalizado es la mitad del trabajo. La otra mitad es meter en él datos reales, que casi siempre están desordenados, sin perder ni corromper nada, y después entregarle tu trabajo a otra persona. Todos los ejercicios y tareas de aquí en adelante te piden hacer esto, así que este capítulo recorre el proceso completo:

1. **Carga** el archivo original en una *tabla de preparación* (*staging table*), tal como está.
2. **Inspecciónalo** con SQL para encontrar los problemas.
3. **Límpialo** con SQL.
4. **Puebla** tus tablas normalizadas con los datos limpios.
5. **Exporta** tu esquema (sin datos) para entregarlo.

Usaremos un archivo desordenado a propósito: [`patron_signups_messy.csv`](https://github.com/tdbowman/dbmgt.github.io/raw/main/data/library/patron_signups_messy.csv), 63 filas de inscripciones para nuevas tarjetas de la biblioteca capturadas por el personal de distintas sucursales.

## Paso 1: Cargar en una tabla de preparación

Una **tabla de preparación** es un lugar de llegada temporal cuyas columnas son todas `TEXT`. No se rechaza nada por tener el tipo equivocado, así que ves los datos exactamente como llegaron y puedes limpiarlos con SQL en lugar de a mano.

```sql
CREATE SCHEMA IF NOT EXISTS practice;
SET search_path TO practice, library;

CREATE TABLE signups_raw (
    card_number  TEXT,
    full_name    TEXT,
    phone        TEXT,
    zip          TEXT,
    email        TEXT,
    signup_date  TEXT,
    home_branch  TEXT,
    fav_isbn     TEXT
);
```

```{tip}
Fíjate en el esquema `practice`. Mantén tus experimentos fuera del esquema `library`, porque al volver a cargar `library_db.sql` se borra y se reconstruye `library`.
```

Ahora carga el archivo. Hay dos maneras.

### Opción A: el asistente de importación de DBeaver

1. En el Database Navigator, despliega `library_db → Schemas → practice → Tables`, haz clic derecho en `signups_raw` y elige **Import Data**.
2. Elige **CSV** y selecciona el archivo.
3. En la página **Importer settings**, comprueba que el delimitador sea `,`, que el encabezado (*header*) esté en **top** y que el carácter de comillas sea `"`.
4. En la página **Tables mapping**, asegúrate de que cada columna del CSV corresponda a la columna correcta de la tabla, con el mapeo en **existing**. Como todas las columnas de destino son `TEXT`, DBeaver no intentará adivinar los tipos.
5. Haz clic en **Proceed**.

```{warning}
Si dejas que DBeaver cree una tabla *nueva* durante la importación, adivina los tipos de las columnas a partir de las primeras filas y puede elegir `VARCHAR(50)`, `INTEGER` o `BIGINT`. Entonces un valor largo o una letra perdida más abajo en el archivo hace que la importación falle, o un código postal como `02134` se convierte sin aviso en `2134`. Crear tú primero la tabla de preparación, con columnas `TEXT`, evita ambos problemas. (Las instrucciones del Ejercicio 4 de "quitar los límites de VARCHAR" y "cambiar INT por BIGINT" corrigen justamente esto).
```

### Opción B: `\copy` en psql

```text
\copy practice.signups_raw FROM 'patron_signups_messy.csv' WITH (FORMAT csv, HEADER true)
```

`\copy` lee el archivo desde *tu* computadora. (El comando SQL parecido `COPY ... FROM` lee desde el disco del *servidor*, que normalmente no es lo que quieres).

De cualquier manera, confirma que el número de filas coincida con el archivo:

```sql
SELECT count(*) FROM signups_raw;   -- 63
```

## Paso 2: Inspeccionar

Antes de cambiar nada, hazles preguntas a los datos. Cada una de estas consultas encuentra un problema distinto en este archivo.

```sql
-- ¿De cuántas maneras distintas escribió el personal el nombre de la sucursal?
SELECT home_branch, count(*)
FROM signups_raw
GROUP BY home_branch
ORDER BY home_branch;
```

Verás `Eastgate Branch`, `EASTGATE BRANCH`, `Eastgate` y ` Eastgate Branch` (con un espacio al principio). Para una base de datos, esos son cuatro valores distintos.

```sql
-- ¿Qué formatos de fecha se usan?
SELECT signup_date FROM signups_raw LIMIT 10;
```

Tres formatos: `2014-04-25`, `12/03/2013` y `27-Jun-2014`.

```sql
-- ¿Números de tarjeta duplicados?
SELECT card_number, count(*)
FROM signups_raw
GROUP BY card_number
HAVING count(*) > 1;

-- ¿Filas sin número de tarjeta?
SELECT * FROM signups_raw WHERE card_number IS NULL OR card_number = '';
```

```sql
-- ¿Qué les pasó a estos ISBN?
SELECT fav_isbn FROM signups_raw WHERE fav_isbn LIKE '%E+%';
```

Valores como `9.780034E+12` son lo que Excel le hace a un número de 13 dígitos: lo convierte a notación científica y **desecha los últimos siete dígitos**. Ningún SQL puede recuperarlos. La única solución es volver a la fuente original. Por eso los identificadores como los ISBN, los números de teléfono y los números de tarjeta deben guardarse como texto, y por eso debes tener cuidado al abrir un CSV en Excel y volver a guardarlo.

## Paso 3: Limpiar con SQL

Ahora escribe una consulta que corrija todo lo que encontraste y guarda el resultado como una tabla nueva. La tabla original queda intacta, así que siempre puedes empezar de nuevo.

```sql
CREATE TABLE signups_clean AS
SELECT DISTINCT ON (r.card_number)                       -- conservar una fila por tarjeta
    r.card_number,
    trim(r.full_name)                                       AS full_name,
    NULLIF(regexp_replace(r.phone, '[^0-9]', '', 'g'), '')  AS phone_digits,  -- conservar solo los dígitos
    left(r.zip, 5)                                          AS zip5,          -- 60629-9257 -> 60629
    NULLIF(lower(trim(r.email)), '')                        AS email,
    CASE
        WHEN r.signup_date ~ '^\d{4}-\d{2}-\d{2}$'         THEN to_date(r.signup_date, 'YYYY-MM-DD')
        WHEN r.signup_date ~ '^\d{2}/\d{2}/\d{4}$'         THEN to_date(r.signup_date, 'MM/DD/YYYY')
        WHEN r.signup_date ~ '^\d{2}-[A-Za-z]{3}-\d{4}$'   THEN to_date(r.signup_date, 'DD-Mon-YYYY')
    END                                                     AS signup_date,
    b.branch_id,
    CASE WHEN r.fav_isbn ~ '^\d{13}$' THEN r.fav_isbn END   AS fav_isbn       -- ISBN dañados -> NULL
FROM signups_raw AS r
LEFT JOIN library.branches AS b
       ON lower(b.name) = lower(trim(r.home_branch))
       OR lower(b.name) = lower(trim(r.home_branch)) || ' branch'
WHERE r.card_number <> ''
ORDER BY r.card_number, signup_date;
```

Algunas técnicas que vale la pena nombrar:

| Técnica | Qué hace |
|---|---|
| `trim()`, `lower()` | Quitan espacios sobrantes; permiten comparar texto sin distinguir mayúsculas y minúsculas |
| `regexp_replace(x, '[^0-9]', '', 'g')` | Borra todos los caracteres que no son dígitos |
| `NULLIF(x, '')` | Convierte una cadena vacía en un `NULL` real |
| `CASE WHEN x ~ 'pattern' THEN ...` | Trata cada formato por separado (`~` significa "coincide con esta expresión regular") |
| `to_date(text, format)` | Convierte texto en `DATE`, usando el formato que describes |
| `DISTINCT ON (key) ... ORDER BY key, ...` | Conserva la primera fila de cada clave; una manera propia de PostgreSQL de eliminar duplicados |
| Combinar con una tabla de búsqueda | Reemplaza un nombre escrito a mano por la clave foránea correcta |

Ahora revisa tu trabajo. Cada fila debería tener una sucursal y una fecha. El conteo de ISBN será menor, porque convertimos a propósito los dañados en `NULL`.

```sql
SELECT count(*)            AS rows,
       count(branch_id)    AS with_branch,
       count(signup_date)  AS with_date,
       count(fav_isbn)     AS with_isbn
FROM signups_clean;
```

```{admonition} Documenta tus decisiones
:class: important
Cada paso de limpieza es una decisión: decidiste que `Eastgate` significa Eastgate Branch, que gana el primer duplicado y que los ISBN dañados se vuelven `NULL` en lugar de adivinarlos. En los informes de tus ejercicios, **enumera cada decisión y por qué la tomaste**. Nadie puede confiar en datos limpiados sin saber qué se cambió.
```

## Paso 4: Poblar las tablas normalizadas

Tu diseño normalizado normalmente divide una tabla de preparación ancha en varias tablas angostas. El patrón es `INSERT INTO ... SELECT ...`, llenando **primero las tablas de búsqueda (padre)** y después las tablas que hacen referencia a ellas.

Este es un ejemplo pequeño. Supón que tu diseño tiene una tabla de números de teléfono, porque un usuario puede tener más de uno:

```sql
CREATE TABLE signup_patrons (
    signup_patron_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    card_number      VARCHAR(14) NOT NULL UNIQUE,
    full_name        VARCHAR(120) NOT NULL,
    home_branch_id   INTEGER NOT NULL REFERENCES library.branches(branch_id),
    signup_date      DATE NOT NULL
);

CREATE TABLE signup_phones (
    signup_patron_id INTEGER NOT NULL REFERENCES signup_patrons(signup_patron_id),
    phone            VARCHAR(20) NOT NULL,
    PRIMARY KEY (signup_patron_id, phone)
);

-- Primero la tabla padre
INSERT INTO signup_patrons (card_number, full_name, home_branch_id, signup_date)
SELECT card_number, full_name, branch_id, signup_date
FROM signups_clean
ON CONFLICT (card_number) DO NOTHING;

-- Después la tabla hija: busca el nuevo id combinando por la clave natural
INSERT INTO signup_phones (signup_patron_id, phone)
SELECT p.signup_patron_id, c.phone_digits
FROM signups_clean AS c
JOIN signup_patrons AS p ON p.card_number = c.card_number
WHERE c.phone_digits IS NOT NULL
ON CONFLICT DO NOTHING;
```

### `ON CONFLICT DO NOTHING` hace que la carga se pueda repetir

Ejecuta por segunda vez los dos `INSERT` de arriba. No cambia nada y nada falla, porque se omiten las filas que violarían una restricción `UNIQUE` o de clave primaria. Un script de carga que puedes ejecutar sin riesgo más de una vez se llama **idempotente**. Cuando construyes una base de datos paso a paso y vuelves a ejecutar tu script después de cada corrección, esto te ahorra muchísima frustración.

### La trampa de `SELECT DISTINCT`

Un error muy común al dividir una tabla ancha es algo como esto:

```sql
-- NO HAGAS ESTO: estas dos listas se construyen por separado
INSERT INTO lookup_names  SELECT DISTINCT full_name FROM signups_clean;
INSERT INTO lookup_phones SELECT DISTINCT phone_digits FROM signups_clean;
```

Cada lista `DISTINCT` es correcta por sí sola, pero nada registra **qué nombre iba con qué teléfono**. Se pierde la conexión entre las dos columnas, que era la razón de ser de la fila. Lleva siempre la clave contigo: construye la tabla padre y luego vuelve a combinarla por una clave natural (como `card_number` arriba) para llenar la tabla hija.

(step-5-export-your-schema-no-data)=
## Paso 5: Exportar tu esquema (sin datos)

La mayoría de las tareas te piden entregar tu base de datos **sin datos**: solo las sentencias `CREATE`, para que otra persona pueda reconstruir tu diseño. Hay dos maneras.

### Con `pg_dump` (recomendada)

`pg_dump` viene con PostgreSQL (asegúrate de haber instalado las Command Line Tools). En una terminal:

```bash
pg_dump -U postgres --schema-only --no-owner -d library_db -n practice -f my_schema.sql
```

| Opción | Significado |
|---|---|
| `--schema-only` | Definiciones de tablas, claves, índices, vistas, funciones y disparadores; ninguna fila |
| `--no-owner` | Omite las líneas `ALTER ... OWNER TO`, para que el archivo funcione en cualquier computadora |
| `-d library_db` | Qué base de datos |
| `-n practice` | Solo este esquema (omítelo para exportar todos los esquemas) |
| `-f my_schema.sql` | El archivo de salida |

### En DBeaver

1. En el Database Navigator, selecciona el esquema (o selecciona varias tablas con Ctrl/Cmd-clic).
2. Haz clic derecho y elige **Generate SQL → DDL**.
3. Revisa el resultado, haz clic en **Copy** y pégalo en un archivo `.sql` nuevo.

### Prueba tu exportación

Antes de entregar, comprueba que el archivo funcione: crea una base de datos vacía, ejecuta tu archivo en ella y verifica que todas las tablas aparezcan sin errores.

```sql
CREATE DATABASE export_test;
-- conéctate a export_test, ejecuta my_schema.sql, revisa las tablas y después:
-- DROP DATABASE export_test;
```

Si tu script falla en una base de datos nueva, también le fallará a tu profesor. Pruébalo con la exportación de `practice` de arriba y verás un ejemplo real:

```text
ERROR:  schema "library" does not exist
```

La tabla `signup_patrons` tiene una clave foránea hacia `library.branches`, pero solo exportamos el esquema `practice`. La solución es exportar todos los esquemas de los que dependen tus tablas (`-n practice -n library`), o diseñar la base de datos de tu tarea para que sea autosuficiente.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe rápido scripts de importación y limpieza, incluidas las listas separadas con `SELECT DISTINCT` que rompen las conexiones entre columnas.

**Lo que necesitas saber para revisarlas.** Las tablas de preparación (*staging*), la limpieza con SQL, la trampa de `SELECT DISTINCT` y las cargas que se pueden ejecutar dos veces sin peligro.

**Pruébalo.** Pídele a una IA que cargue un CSV en tablas normalizadas. ¿Mantiene juntos los valores de cada fila? ¿Se puede ejecutar el script dos veces sin peligro? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Comprueba lo que aprendiste

1. ¿Por qué cargar en una tabla de preparación con todas las columnas `TEXT` en lugar de cargar directamente en tus tablas finales?
2. Un colega abrió en Excel un CSV de ISBN y lo guardó. ¿Qué pudo haber pasado y cómo lo detectarías con SQL?
3. Escribe un `INSERT ... SELECT` que llene una tabla `branches_seen` con los id de sucursal limpios y distintos de `signups_clean`, y que se pueda ejecutar dos veces sin problemas.
4. Explícale a un compañero por qué un `SELECT DISTINCT` sobre dos columnas por separado arruina una carga normalizada.

```{admonition} Datos y sociedad
:class: seealso
Las decisiones de limpieza no son neutrales. Nuestra consulta trata el nombre como una sola cadena, pero supón que la importación tuviera una columna obligatoria de "apellido": los usuarios con un solo nombre (como *Elif* o *Nakula* en este archivo) serían rechazados, o el personal escribiría algo falso para poder pasar el formulario. Los datos limpios se verían ordenados y estarían equivocados. Cuando limpies datos, pregúntate qué les hacen tus reglas a las personas que no encajan en ellas.
```

## Lecturas opcionales

- Documentación de PostgreSQL: [COPY](https://www.postgresql.org/docs/current/sql-copy.html) y [psql `\copy`](https://www.postgresql.org/docs/current/app-psql.html#APP-PSQL-META-COMMANDS-COPY) (en inglés)
- Documentación de PostgreSQL: [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
- Documentación de PostgreSQL: [INSERT ... ON CONFLICT](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
- Broman, K. W., & Woo, K. H. (2018). Data organization in spreadsheets. *The American Statistician, 72*(1), 2–10.
