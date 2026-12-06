# Disparadores

Un **disparador** (*trigger*) le dice a PostgreSQL: *cada vez que le pase esto a esta tabla, ejecuta también esta función.* Los disparadores permiten que la propia base de datos haga cumplir reglas y lleve registros, sin importar qué aplicación, script o persona hizo el cambio.

Usos típicos:

- **Llenar valores automáticamente**: fijar la fecha de vencimiento de un préstamo según el formato del ejemplar.
- **Mantener sincronizados los datos relacionados**: marcar un ejemplar como `on_loan` cuando se presta y como `available` cuando se devuelve.
- **Llevar una bitácora de auditoría**: registrar quién cambió el registro de un usuario, cuándo y cómo estaba antes.
- **Hacer cumplir reglas demasiado complejas para una restricción `CHECK`.**

```sql
SET search_path TO library;
```

```{tip}
Prueba los ejemplos de este capítulo dentro de una transacción (`BEGIN;` ... `ROLLBACK;`) para que los disparadores y los cambios de prueba desaparezcan cuando termines. Si no, vuelve a cargar `library_db.sql` después.
```

## Dos partes: una función y un disparador

En PostgreSQL un disparador tiene dos piezas:

1. Una **función de disparador**, escrita en PL/pgSQL, que `RETURNS trigger`.
2. Una sentencia **`CREATE TRIGGER`** que vincula la función a una tabla y dice *cuándo* se activa.

Dentro de una función de disparador tienes variables especiales:

| Variable | Significado |
|---|---|
| `NEW` | La fila tal como quedará después de un `INSERT` o un `UPDATE` (NULL en un `DELETE`) |
| `OLD` | La fila tal como estaba antes de un `UPDATE` o un `DELETE` (NULL en un `INSERT`) |
| `TG_OP` | Qué operación lo activó: `'INSERT'`, `'UPDATE'` o `'DELETE'` |
| `TG_TABLE_NAME` | Qué tabla |

Y tú eliges **cuándo** se activa:

| Elección | Opciones |
|---|---|
| Momento | `BEFORE` (puede cambiar o cancelar la fila) o `AFTER` (ve el cambio ya hecho) |
| Evento | `INSERT`, `UPDATE` (opcionalmente `UPDATE OF columna`), `DELETE`, o varios con `OR` |
| Nivel | `FOR EACH ROW` (una vez por fila) o `FOR EACH STATEMENT` (una vez por sentencia) |

## Ejemplo 1: un disparador `BEFORE` que llena un valor

El personal no debería tener que calcular las fechas de vencimiento. Los DVD se prestan por 7 días, los puntos de acceso Wi-Fi por 84 y todo lo demás por 21. Un disparador `BEFORE INSERT` puede fijar `due_on` siempre que se deje vacío:

```sql
CREATE FUNCTION set_due_date()
RETURNS trigger
LANGUAGE plpgsql
AS $$
DECLARE
    loan_days integer;
BEGIN
    IF NEW.due_on IS NULL THEN
        SELECT CASE t.format
                   WHEN 'dvd'     THEN 7
                   WHEN 'hotspot' THEN 84
                   ELSE 21
               END
        INTO loan_days
        FROM items  AS i
        JOIN titles AS t ON t.title_id = i.title_id
        WHERE i.item_id = NEW.item_id;

        NEW.due_on := NEW.checked_out_at::date + loan_days;
    END IF;
    RETURN NEW;          -- un disparador BEFORE debe devolver la fila que se va a guardar
END;
$$;

CREATE TRIGGER trg_loans_set_due_date
BEFORE INSERT ON loans
FOR EACH ROW
EXECUTE FUNCTION set_due_date();
```

Ahora funciona una inserción sin fecha de vencimiento, aunque `due_on` sea `NOT NULL`, porque los disparadores `BEFORE` se ejecutan antes de que se comprueben las restricciones:

```sql
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at)
VALUES (12, 42, 1, '2026-11-30 14:00')
RETURNING loan_id, due_on;
```

En un disparador `BEFORE`, lo que devuelves decide lo que pasa:

- `RETURN NEW;` guarda la fila (con cualquier cambio que le hayas hecho a `NEW`).
- `RETURN NULL;` **omite sin avisar** la operación para esta fila.

## Ejemplo 2: un disparador `AFTER` que mantiene sincronizadas las tablas

`items.status` debería decir `on_loan` mientras un ejemplar está prestado. En lugar de confiar en que cada programa lo recuerde, deja que lo haga la base de datos:

```sql
CREATE FUNCTION sync_item_status()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.returned_at IS NULL THEN
        UPDATE items SET status = 'on_loan'   WHERE item_id = NEW.item_id;
    ELSE
        UPDATE items SET status = 'available' WHERE item_id = NEW.item_id;
    END IF;
    RETURN NULL;         -- el valor que devuelve un disparador AFTER se ignora
END;
$$;

CREATE TRIGGER trg_loans_sync_item
AFTER INSERT OR UPDATE OF returned_at ON loans
FOR EACH ROW
EXECUTE FUNCTION sync_item_status();
```

`UPDATE OF returned_at` significa que el disparador se activa solo cuando esa columna forma parte del `UPDATE`, no cuando alguien renueva un préstamo.

Pruébalo: presta un ejemplar, mira su estado, devuélvelo y vuelve a mirar.

```sql
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at)
VALUES (12, 42, 1, '2026-11-30 14:00')
RETURNING loan_id;

SELECT status FROM items WHERE item_id = 12;     -- on_loan

UPDATE loans SET returned_at = '2026-12-05 10:00'
WHERE item_id = 12 AND returned_at IS NULL;

SELECT status FROM items WHERE item_id = 12;     -- available
```

## Ejemplo 3: una bitácora de auditoría

Cuando se bloquea la tarjeta de un usuario, tanto el personal como el usuario querrán saber: ¿quién lo hizo, cuándo y qué decía el registro antes? Un disparador de auditoría registra cada cambio en una tabla aparte. Guardar las filas completas como `JSONB` significa que la tabla de auditoría no tiene que cambiar cuando `patrons` gana una columna.

```sql
CREATE TABLE patron_audit (
    audit_id    BIGINT      GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    patron_id   INTEGER     NOT NULL,
    action      TEXT        NOT NULL,
    changed_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    changed_by  TEXT        NOT NULL DEFAULT current_user,
    old_row     JSONB,
    new_row     JSONB
);

CREATE FUNCTION audit_patrons()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        INSERT INTO patron_audit (patron_id, action, old_row)
        VALUES (OLD.patron_id, TG_OP, to_jsonb(OLD));
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO patron_audit (patron_id, action, old_row, new_row)
        VALUES (NEW.patron_id, TG_OP, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        INSERT INTO patron_audit (patron_id, action, new_row)
        VALUES (NEW.patron_id, TG_OP, to_jsonb(NEW));
        RETURN NEW;
    END IF;
END;
$$;

CREATE TRIGGER trg_patrons_audit
AFTER INSERT OR UPDATE OR DELETE ON patrons
FOR EACH ROW
EXECUTE FUNCTION audit_patrons();
```

```sql
UPDATE patrons SET card_status = 'blocked' WHERE patron_id = 42;

SELECT patron_id, action, changed_by, changed_at,
       old_row ->> 'card_status' AS old_status,
       new_row ->> 'card_status' AS new_status
FROM patron_audit;
```

| patron_id | action | changed_by | old_status | new_status |
|---|---|---|---|---|
| 42 | UPDATE | postgres | active | blocked |

```{admonition} Datos y sociedad
:class: seealso
Una bitácora de auditoría es una herramienta de **rendición de cuentas**: permite que un usuario impugne un bloqueo y que la biblioteca averigüe si alguien del personal consultó registros que no debía. Pero una bitácora de auditoría también es una copia de datos personales que vive para siempre, a menos que decidas otra cosa. Copiar filas completas significa copiar nombres, correos y números de teléfono. Decide qué necesita realmente la bitácora y cuánto tiempo conservarla. (Recuerda la "base de datos de pandillas" de Chicago del módulo 1: no tenía forma de revisar ni corregir los registros. Una bitácora de auditoría es parte de lo que hace posible la corrección).
```

## Dos errores que debes evitar

Estos dos errores aparecieron una y otra vez en las entregas del Ejercicio 5 de semestres anteriores.

### Error 1: devolver `NEW` en un disparador de `DELETE`

Durante un `DELETE` no hay fila nueva, así que `NEW` es `NULL`. En un disparador `BEFORE DELETE`, devolver `NULL` significa "omite esta fila". Así que este disparador **cancela sin avisar todas las eliminaciones**:

```sql
CREATE TABLE demo (id int PRIMARY KEY);
INSERT INTO demo VALUES (1), (2);

CREATE FUNCTION bad_delete() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RETURN NEW;      -- INCORRECTO para DELETE: NEW es NULL, así que se omite la eliminación
END;
$$;

CREATE TRIGGER trg_bad BEFORE DELETE ON demo
FOR EACH ROW EXECUTE FUNCTION bad_delete();

DELETE FROM demo WHERE id = 1;     -- informa DELETE 0, sin error
SELECT count(*) FROM demo;         -- siguen siendo 2
```

Ni error ni advertencia: la fila simplemente no desaparece. **En un `DELETE`, devuelve `OLD`.** Si una función maneja varias operaciones, revisa `TG_OP`, como hace la función de auditoría de arriba.

(mistake-2-commit-inside-a-trigger-or-a-procedure-a-trigger-calls)=
### Error 2: `COMMIT` dentro de un disparador (o de un procedimiento que llama un disparador)

Un disparador se ejecuta **dentro** de la transacción de la sentencia que lo activó. No puede terminar esa transacción, porque la sentencia todavía no ha terminado. Si un disparador llama a un procedimiento que contiene `COMMIT`:

```sql
CREATE PROCEDURE log_it() LANGUAGE plpgsql AS $$
BEGIN
    -- ...insertar una fila en la bitácora...
    COMMIT;          -- INCORRECTO cuando se llama desde un disparador
END;
$$;

CREATE FUNCTION calls_proc() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    CALL log_it();
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_c AFTER INSERT ON demo
FOR EACH ROW EXECUTE FUNCTION calls_proc();

INSERT INTO demo VALUES (3);
-- ERROR:  invalid transaction termination
```

La regla: **quien inicia la transacción decide cuándo termina.** Deja `COMMIT` y `ROLLBACK` a quien hace la llamada (tu aplicación o tu bloque `BEGIN ... COMMIT`). Los procedimientos que confirman están bien cuando tú los llamas con `CALL` en el nivel superior, pero no cuando se llaman desde un disparador o una función.

## Cuándo *no* usar un disparador

Los disparadores son invisibles: alguien que ejecuta `INSERT INTO loans ...` puede no saber que otras tres tablas también están cambiando. Úsalos para las reglas que deben cumplirse **siempre** y que pertenecen a los datos mismos (sincronización, auditoría, integridad). Prefiere las restricciones simples (`CHECK`, `FOREIGN KEY`, `DEFAULT`, columnas generadas) cuando puedan hacer el trabajo, porque son más sencillas y más rápidas. Evita las cadenas largas de disparadores que activan otros disparadores.

## Administrar los disparadores

```sql
-- Listar los disparadores de una tabla
SELECT tgname, tgenabled
FROM pg_trigger
WHERE tgrelid = 'library.loans'::regclass AND NOT tgisinternal;

-- Desactivar uno temporalmente (por ejemplo, durante una carga masiva) y luego reactivarlo
ALTER TABLE loans DISABLE TRIGGER trg_loans_sync_item;
ALTER TABLE loans ENABLE TRIGGER trg_loans_sync_item;

-- Eliminar un disparador y luego su función
DROP TRIGGER IF EXISTS trg_loans_sync_item ON loans;
DROP FUNCTION IF EXISTS sync_item_status();
```

## Para el Ejercicio 5

Cuando agregues un disparador a tu propia base de datos, tu informe debe indicar:

1. **El escenario**: qué usuario lo necesita y qué sale mal sin él.
2. **El momento y el evento** que elegiste (`BEFORE`/`AFTER`, qué operaciones) y por qué.
3. **Una prueba**: la sentencia que ejecutaste y la evidencia (resultados de consultas) de que el disparador hizo su trabajo.

## Práctica

1. Escribe un disparador `BEFORE UPDATE` sobre `loans` que rechace una renovación (lanza una excepción) si `renewals` pasara de 3. (Después fíjate: una restricción `CHECK` ya hace esto. ¿Cuándo seguiría siendo útil el disparador?)
2. Escribe un disparador `AFTER INSERT` sobre `holds` que cambie el `card_status` del usuario a `'active'` si estaba en `'expired'`. ¿Es buena idea? ¿Quién podría oponerse?
3. Amplía `patron_audit` para que registre solo las columnas que cambiaron. (Pista: compara `to_jsonb(OLD)` y `to_jsonb(NEW)` clave por clave).

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA escribe disparadores que compilan y parecen razonables, incluidos los dos errores contra los que advierte este capítulo.

**Lo que necesitas saber para revisarlas.** Cuándo existen `NEW` y `OLD`, y qué hace el valor que devuelve un disparador `BEFORE`.

**Pruébalo.** Pídele a una IA un disparador `BEFORE DELETE` que registre los préstamos eliminados. ¿Devuelve `OLD`? Pruébalo: ¿se siguen eliminando las filas? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Triggers](https://www.postgresql.org/docs/current/triggers.html) y [Trigger Functions in PL/pgSQL](https://www.postgresql.org/docs/current/plpgsql-trigger.html) (en inglés)
- Documentación de PostgreSQL: [CREATE TRIGGER](https://www.postgresql.org/docs/current/sql-createtrigger.html)
- Rob & Coronel, *Database Systems*, capítulo 8, sección sobre disparadores (en Canvas)
