# Procedimientos almacenados y funciones

## ¿Qué son?

Las **funciones** y los **procedimientos almacenados** son bloques de código con nombre que se guardan *dentro* de la base de datos. En lugar de que cada aplicación vuelva a implementar "renovar un préstamo" o "¿cuántos ejemplares tiene prestados este usuario?", escribes la lógica una vez en la base de datos y la llamas por su nombre.

| | Función | Procedimiento |
|---------|----------|-----------|
| Se crea con | `CREATE FUNCTION` | `CREATE PROCEDURE` |
| Se llama con | `SELECT mi_funcion(...)`, o en cualquier lugar donde quepa una expresión | `CALL mi_procedimiento(...)` |
| Devuelve | Un valor, una fila o un conjunto de filas (obligatorio) | Nada (puede usar parámetros `OUT`) |
| ¿Puede hacer `COMMIT` / `ROLLBACK` adentro? | No | Sí, pero solo cuando se llama en el nivel superior, no desde un disparador ni desde una función |
| Uso típico | Cálculos, búsquedas, consultas reutilizables, funciones de disparador | Operaciones de varios pasos: "procesar una devolución", "ejecutar la limpieza nocturna" |

La mayoría se escriben en **PL/pgSQL**, el lenguaje procedimental de PostgreSQL, que agrega a SQL variables, `IF`, ciclos y manejo de errores. Las funciones sencillas se pueden escribir en SQL puro.

```sql
SET search_path TO library;
```

```{tip}
Ejecuta los ejemplos de este capítulo en un bloque `BEGIN; ... ROLLBACK;` o en tu esquema `practice`, para que puedas experimentar con libertad.
```

## Funciones

### Estructura

```sql
CREATE OR REPLACE FUNCTION function_name(parameter_name type, ...)
RETURNS return_type
LANGUAGE plpgsql
AS $$
DECLARE
    -- variables
BEGIN
    -- sentencias
    RETURN value;
END;
$$;
```

Los `$$ ... $$` marcan el principio y el final del código de la función, para que no tengas que escapar las comillas que hay adentro.

### Una función sencilla

```sql
-- ¿Cuántos ejemplares tiene prestados un usuario en este momento?
CREATE OR REPLACE FUNCTION items_out(p_patron_id integer)
RETURNS integer
LANGUAGE plpgsql
AS $$
DECLARE
    n integer;
BEGIN
    SELECT count(*) INTO n
    FROM loans
    WHERE patron_id = p_patron_id AND returned_at IS NULL;
    RETURN n;
END;
$$;

SELECT items_out(42);

-- Las funciones sirven en cualquier lugar donde sirve una expresión
SELECT display_name, items_out(patron_id) AS out_now
FROM patrons
WHERE home_branch_id = 6
ORDER BY out_now DESC
LIMIT 5;
```

Anteponer `p_` a los parámetros evita confundirlos con los nombres de las columnas, una fuente común de errores.

### Valores predeterminados y funciones en SQL puro

Una función que es solo una consulta se puede escribir en SQL, lo que es más corto y permite que el planificador la optimice:

```sql
-- Periodo de préstamo en días para un formato, con un valor predeterminado para cualquier caso inesperado
CREATE OR REPLACE FUNCTION loan_days(p_format text, p_default integer DEFAULT 21)
RETURNS integer
LANGUAGE sql
IMMUTABLE                -- la misma entrada siempre da la misma salida
AS $$
    SELECT CASE p_format
               WHEN 'dvd'     THEN 7
               WHEN 'hotspot' THEN 84
               ELSE p_default
           END;
$$;

SELECT loan_days('dvd'), loan_days('book'), loan_days('book', 28);
```

### Devolver una tabla

```sql
-- Los préstamos actuales de un usuario
CREATE OR REPLACE FUNCTION patron_current_loans(p_patron_id integer)
RETURNS TABLE (title text, due_on date, days_overdue integer)
LANGUAGE sql
AS $$
    SELECT t.title, l.due_on, GREATEST(DATE '2026-11-30' - l.due_on, 0)
    FROM loans AS l
    JOIN items  AS i ON i.item_id  = l.item_id
    JOIN titles AS t ON t.title_id = i.title_id
    WHERE l.patron_id = p_patron_id AND l.returned_at IS NULL
    ORDER BY l.due_on;
$$;

SELECT * FROM patron_current_loans(42);
```

## Procedimientos

Un procedimiento realiza una acción. Este renueva un préstamo y hace cumplir las reglas de la PLPL:

```sql
CREATE OR REPLACE PROCEDURE renew_loan(p_loan_id integer)
LANGUAGE plpgsql
AS $$
DECLARE
    v_renewals smallint;
    v_returned timestamptz;
    v_title_id integer;
BEGIN
    SELECT l.renewals, l.returned_at, i.title_id
    INTO v_renewals, v_returned, v_title_id
    FROM loans AS l
    JOIN items AS i ON i.item_id = l.item_id
    WHERE l.loan_id = p_loan_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Loan % does not exist', p_loan_id;
    ELSIF v_returned IS NOT NULL THEN
        RAISE EXCEPTION 'Loan % was already returned', p_loan_id;
    ELSIF v_renewals >= 3 THEN
        RAISE EXCEPTION 'Loan % has reached the renewal limit', p_loan_id;
    ELSIF EXISTS (SELECT 1 FROM holds
                  WHERE title_id = v_title_id AND filled_at IS NULL AND cancelled_at IS NULL) THEN
        RAISE EXCEPTION 'Another patron is waiting for this title';
    END IF;

    UPDATE loans
    SET due_on   = due_on + 21,
        renewals = renewals + 1
    WHERE loan_id = p_loan_id;

    RAISE NOTICE 'Loan % renewed', p_loan_id;
END;
$$;
```

```sql
-- Encontrar un préstamo abierto por el que nadie esté esperando y luego renovarlo
SELECT l.loan_id, l.due_on, l.renewals
FROM loans AS l
JOIN items AS i ON i.item_id = l.item_id
WHERE l.returned_at IS NULL AND l.renewals = 0
  AND NOT EXISTS (SELECT 1 FROM holds AS h
                  WHERE h.title_id = i.title_id AND h.filled_at IS NULL AND h.cancelled_at IS NULL)
ORDER BY l.loan_id
LIMIT 1;
```

```text
CALL renew_loan(<that loan_id>);
-- NOTICE:  Loan ... renewed
```

Las reglas viven en un solo lugar. Una aplicación web, un quiosco de autopréstamo y una herramienta para el personal pueden hacer `CALL renew_loan(...)`, y ninguno puede saltarse una comprobación.

### Control de transacciones en los procedimientos

Un procedimiento **puede** hacer `COMMIT` a la mitad, lo cual es útil en los trabajos por lotes largos que deben ir guardando su avance:

```sql
CREATE OR REPLACE PROCEDURE expire_inactive_cards()
LANGUAGE plpgsql
AS $$
DECLARE
    b record;
BEGIN
    FOR b IN SELECT branch_id FROM branches ORDER BY branch_id LOOP
        UPDATE patrons AS p
        SET card_status = 'expired'
        WHERE p.home_branch_id = b.branch_id
          AND p.card_status = 'active'
          AND NOT EXISTS (SELECT 1 FROM loans AS l
                          WHERE l.patron_id = p.patron_id
                            AND l.checked_out_at >= DATE '2026-11-30' - INTERVAL '3 years');
        COMMIT;      -- guardar el trabajo de cada sucursal antes de pasar a la siguiente
    END LOOP;
END;
$$;
```

Pero solo puede hacerlo **cuando lo llamas directamente con `CALL`** (no dentro de tu propio bloque `BEGIN ... COMMIT`, y nunca desde un disparador o una función). Si no, obtienes `invalid transaction termination`. Si tienes dudas, deja el control de la transacción a quien hace la llamada; consulta [Disparadores](triggers.md#mistake-2-commit-inside-a-trigger-or-a-procedure-a-trigger-calls).

## Piezas básicas de PL/pgSQL

### Variables

```text
DECLARE
    v_count   integer := 0;          -- with a starting value
    v_name    text;
    v_loan    loans%ROWTYPE;          -- a whole row shaped like the loans table
    v_due     loans.due_on%TYPE;      -- same type as a column
```

Guarda el resultado de una consulta en variables con `SELECT ... INTO`. Después, `FOUND` es verdadero si se encontró una fila.

### `IF` y `CASE`

```text
IF v_count = 0 THEN
    ...
ELSIF v_count < 5 THEN
    ...
ELSE
    ...
END IF;

CASE v_format
    WHEN 'dvd' THEN v_days := 7;
    WHEN 'hotspot' THEN v_days := 84;
    ELSE v_days := 21;
END CASE;
```

### Ciclos

```text
FOR i IN 1..10 LOOP ... END LOOP;

FOR r IN SELECT * FROM branches LOOP
    RAISE NOTICE '%', r.name;
END LOOP;

WHILE v_remaining > 0 LOOP ... END LOOP;
```

Antes de escribir un ciclo, pregúntate si una sola sentencia SQL podría hacer el trabajo. Un `UPDATE ... WHERE` sobre 1,000 filas es muchísimo más rápido que un ciclo que las actualiza de una en una.

### Errores y mensajes

```text
RAISE NOTICE 'Processed % rows', v_count;         -- informational message
RAISE EXCEPTION 'Patron % not found', p_id;       -- stop with an error (and roll back)

BEGIN
    ...                                           -- risky statements
EXCEPTION
    WHEN unique_violation THEN
        RAISE NOTICE 'Already exists, skipping';
    WHEN others THEN
        RAISE;                                    -- re-raise anything unexpected
END;
```

## Administrar funciones y procedimientos

```sql
-- Listar tus funciones y procedimientos
SELECT p.proname AS name,
       CASE p.prokind WHEN 'f' THEN 'function' WHEN 'p' THEN 'procedure' END AS kind
FROM pg_proc AS p
WHERE p.pronamespace = 'library'::regnamespace
ORDER BY name;

-- Ver el código: en psql, \sf items_out   (en DBeaver: ábrelo en Schemas → library → Functions)

-- Eliminarlos (incluye los tipos de los parámetros si varios comparten nombre)
DROP FUNCTION IF EXISTS items_out(integer);
DROP PROCEDURE IF EXISTS renew_loan(integer);
```

## Para el Ejercicio 5

Elige un procedimiento almacenado que haga un trabajo real para el grupo de usuarios de tu escenario y explica: qué necesitan los usuarios, qué reglas hace cumplir, cómo lo probaste (muestra una llamada exitosa y una que se rechaza correctamente) y por qué la lógica debe estar en la base de datos y no en una aplicación.

## Práctica

1. Escribe una función `branch_items(p_branch_id)` que devuelva el número de ejemplares que posee una sucursal.
2. Escribe un procedimiento `return_item(p_loan_id)` que ponga `returned_at` y deje el ejemplar como `'available'`, y que rechace los préstamos que ya se devolvieron.
3. Modifica `renew_loan` para que el periodo de renovación dependa del formato (usa `loan_days()`).

```{admonition} Datos y sociedad
:class: seealso
Poner reglas como "no se renueva si alguien está esperando" dentro de la base de datos las hace coherentes: todos los usuarios reciben el mismo trato. También las hace invisibles: es posible que los usuarios y el personal de atención nunca vean la regla, solo el rechazo. Los buenos sistemas acompañan las reglas que hacen cumplir con mensajes claros (por ejemplo, "Otro usuario está esperando este título") y con una forma de que el personal haga excepciones con sentido humano.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe funciones y procedimientos en PL/pgSQL con rapidez, a veces construyendo SQL con cadenas de texto dentro de ellos.

**Lo que necesitas saber para revisarlas.** Qué conviene guardar en la base de datos, y por qué el SQL dinámico construido por concatenación abre la puerta a la inyección.

**Pruébalo.** Pídele a una IA una función que busque títulos por palabra clave. ¿Usa `EXECUTE` con concatenación de cadenas? ¿Cómo lo arreglarías? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [PL/pgSQL](https://www.postgresql.org/docs/current/plpgsql.html), [CREATE FUNCTION](https://www.postgresql.org/docs/current/sql-createfunction.html), [CREATE PROCEDURE](https://www.postgresql.org/docs/current/sql-createprocedure.html) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 8, secciones sobre SQL procedimental (en Canvas)

---

**Siguiente:** [Disparadores](triggers.md)
