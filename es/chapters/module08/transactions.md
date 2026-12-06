# Transacciones

## ¿Qué es una transacción?

Una **transacción** es un grupo de cambios que deben tener éxito o fallar **juntos**.

Prestar un libro que un usuario tenía reservado implica varios cambios:

1. Registrar el préstamo (`INSERT INTO loans`).
2. Marcar el ejemplar como prestado (`UPDATE items`).
3. Marcar como cumplida la reserva del usuario (`UPDATE holds`).

Si el sistema falla después del paso 1, la biblioteca tiene un préstamo de un ejemplar que todavía aparece como *disponible*, y una reserva que sigue esperando. Alguien más podría llevarse el mismo ejemplar. Una transacción garantiza que ocurran los tres cambios o ninguno.

```sql
SET search_path TO library;
```

## ACID

Las transacciones ofrecen cuatro garantías, conocidas por las siglas en inglés **ACID**:

| Propiedad | Significado | En el ejemplo del préstamo |
|---|---|---|
| **Atomicidad** (*Atomicity*) | Todo o nada | El préstamo, el estado del ejemplar y la reserva cambian juntos o no cambian |
| **Consistencia** (*Consistency*) | Cada transacción lleva la base de datos de un estado válido a otro; las restricciones siempre se cumplen | Un préstamo no puede hacer referencia a un usuario que no existe |
| **Aislamiento** (*Isolation*) | Las transacciones simultáneas no ven el trabajo a medias de las demás | Dos personas del personal no pueden prestar las dos el último ejemplar |
| **Durabilidad** (*Durability*) | Una vez confirmados, los cambios sobreviven a fallas y cortes de luz | El préstamo sigue ahí después de reiniciar |

## Los comandos

| Comando | Qué hace |
|---|---|
| `BEGIN` (o `START TRANSACTION`) | Inicia una transacción |
| `COMMIT` | Hace permanentes todos sus cambios y los vuelve visibles para los demás |
| `ROLLBACK` | Deshace todos los cambios desde el `BEGIN` |
| `SAVEPOINT nombre` | Marca un punto al que puedes regresar |
| `ROLLBACK TO nombre` | Deshace hasta el punto de guardado, conservando los cambios anteriores |

## Un préstamo bien hecho

```sql
BEGIN;

-- 1. Registrar el préstamo; RETURNING muestra el nuevo loan_id
INSERT INTO loans (item_id, patron_id, checkout_branch_id, checked_out_at, due_on)
VALUES (12, 42, 1, '2026-11-30 15:00', '2026-12-21')
RETURNING loan_id;

-- 2. El ejemplar ahora está prestado
UPDATE items SET status = 'on_loan' WHERE item_id = 12;

-- 3. Dar por cumplida la reserva abierta más antigua del usuario 42 para este título, si la hay
UPDATE holds
SET filled_at = '2026-11-30 15:00'
WHERE hold_id = (
    SELECT h.hold_id
    FROM holds AS h
    JOIN items AS i ON i.title_id = h.title_id
    WHERE i.item_id = 12 AND h.patron_id = 42
      AND h.filled_at IS NULL AND h.cancelled_at IS NULL
    ORDER BY h.placed_at
    LIMIT 1
);

COMMIT;
```

Hasta el `COMMIT`, las demás sesiones no ven ninguno de estos cambios. Después, los ven todos a la vez.

## Cambiar de opinión: `ROLLBACK`

```sql
BEGIN;

DELETE FROM programs WHERE category = 'author_talk';   -- uy, quería eliminar un solo programa

SELECT count(*) FROM programs WHERE category = 'author_talk';   -- 0: ya no están (en esta transacción)

ROLLBACK;

SELECT count(*) FROM programs WHERE category = 'author_talk';   -- todos de vuelta
```

Esta es la red de seguridad que se describe en [Introducción a SQL](../module05/sql-intro.md): cuando estés por ejecutar un `UPDATE` o un `DELETE` arriesgado, empieza con `BEGIN`, revisa el resultado y solo entonces haz `COMMIT`.

## Puntos de guardado

Un punto de guardado (*savepoint*) te permite deshacer parte de una transacción:

```sql
BEGIN;

UPDATE items SET status = 'withdrawn' WHERE item_id = 20;
SAVEPOINT after_first;

UPDATE items SET status = 'withdrawn' WHERE item_id = 21;   -- ejemplar equivocado
ROLLBACK TO after_first;                                    -- deshacer solo este

UPDATE items SET status = 'withdrawn' WHERE item_id = 22;
COMMIT;                                                     -- los ejemplares 20 y 22 quedan dados de baja; el 21 no se toca
```

## Cuando algo falla

En PostgreSQL, en cuanto falla cualquier sentencia de una transacción, **toda la transacción queda abortada**. Todas las sentencias posteriores se rechazan hasta que la termines:

```sql
BEGIN;
UPDATE items SET cost = 25.00 WHERE item_id = 1;
UPDATE items SET cost = -5   WHERE item_id = 2;   -- viola CHECK (cost >= 0)
-- ERROR:  new row for relation "items" violates check constraint "items_cost_check"
UPDATE items SET cost = 30.00 WHERE item_id = 3;
-- ERROR:  current transaction is aborted, commands ignored until end of transaction block
ROLLBACK;
```

Eso es la atomicidad en acción: el primer `UPDATE` también se deshace. Aunque escribas `COMMIT`, PostgreSQL hace un rollback.

## Autocommit: transacciones que no sabías que tenías

Sin `BEGIN`, PostgreSQL ejecuta **cada sentencia como su propia transacción** y la confirma de inmediato. Esto se llama **autocommit** (confirmación automática), y es el comportamiento predeterminado en psql y en DBeaver.

**DBeaver** muestra el modo en su barra de herramientas principal: **Auto** (autocommit) o **Manual** (tienes que confirmar tú). En modo manual, DBeaver muestra los botones **Commit** y **Rollback**, y tus cambios son invisibles para las demás conexiones, y se pierden si cierras DBeaver, hasta que los confirmes.

```{tip}
**Para el Ejercicio 5:** para demostrar `COMMIT` y `ROLLBACK`, escribe `BEGIN;` explícitamente y ejecuta tus sentencias en el modo de script de DBeaver (Alt+X), o cambia la barra de herramientas al modo de confirmación **Manual**. Toma capturas de pantalla que muestren los datos *antes*, *durante* (dentro de la transacción) y *después* de un `ROLLBACK`, y lo mismo para un `COMMIT`; luego explica qué muestra cada una.
```

## Aislamiento: cuando las transacciones se traslapan

Mucha gente usa la base de datos al mismo tiempo. Los **niveles de aislamiento** controlan qué puede ver una transacción del trabajo de otra:

| Nivel | Evita | Notas sobre PostgreSQL |
|---|---|---|
| Read Uncommitted | Nada | En PostgreSQL se comporta exactamente como Read Committed |
| **Read Committed** (predeterminado) | Lecturas sucias | Cada sentencia ve los datos confirmados antes de que empezara *esa sentencia* |
| Repeatable Read | + lecturas no repetibles, fantasmas | Toda la transacción ve una sola instantánea |
| Serializable | + todas las anomalías | Como si las transacciones se ejecutaran de una en una; puede fallar con un error y tendrás que reintentar |

Las anomalías:

- **Lectura sucia** (*dirty read*): ver los cambios de otra transacción antes de que se confirmen. PostgreSQL nunca lo permite.
- **Lectura no repetible** (*non-repeatable read*): leer la misma fila dos veces en una transacción y obtener valores distintos, porque alguien confirmó un cambio en medio.
- **Lectura fantasma** (*phantom read*): ejecutar la misma consulta dos veces y obtener filas nuevas la segunda vez.

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM loans WHERE returned_at IS NULL;
-- ...aunque otras sesiones presten ejemplares ahora, esta transacción sigue viendo la misma instantánea
SELECT count(*) FROM loans WHERE returned_at IS NULL;
COMMIT;
```

Para los informes que ejecutan varias consultas que deben concordar entre sí, `REPEATABLE READ` es una buena opción. Para el trabajo de todos los días, el nivel predeterminado está bien.

## Bloqueos e interbloqueos

Cuando una transacción actualiza una fila, **bloquea** esa fila hasta que se confirma o se revierte. Otra transacción que quiera actualizar la misma fila espera.

Un **interbloqueo** (*deadlock*) ocurre cuando dos transacciones se esperan mutuamente:

| Momento | Sesión A | Sesión B |
|---|---|---|
| 1 | `BEGIN; UPDATE items SET status='on_loan' WHERE item_id = 1;` (bloquea el ejemplar 1) | |
| 2 | | `BEGIN; UPDATE items SET status='on_loan' WHERE item_id = 2;` (bloquea el ejemplar 2) |
| 3 | `UPDATE items ... WHERE item_id = 2;` espera a B | |
| 4 | | `UPDATE items ... WHERE item_id = 1;` espera a A: **interbloqueo** |

PostgreSQL lo detecta en más o menos un segundo y cancela una de las transacciones con `ERROR: deadlock detected`. La otra continúa.

**Prevención:** haz que todas las transacciones bloqueen las filas en el mismo orden (por ejemplo, siempre por `item_id` ascendente) y mantén las transacciones cortas.

## ¿Quién controla la transacción?

Una transacción pertenece a quien la inició: tu script SQL, DBeaver o tu programa en Python. Las funciones y los disparadores se ejecutan *dentro* de esa transacción y no deben intentar terminarla. Consulta la sección "Error 2" de [Disparadores](triggers.md): un `COMMIT` dentro de un procedimiento llamado por un disparador provoca `invalid transaction termination`.

## Práctica

1. En una transacción, renueva el préstamo 500 (suma 21 días a `due_on` y 1 a `renewals`) y luego reviértela. Demuestra que nada cambió.
2. Escribe una transacción para "devolver un ejemplar": pon `returned_at` en el préstamo abierto y cambia el estado del ejemplar a `'available'`. ¿Qué debería pasar si no hay un préstamo abierto?
3. Abre dos editores SQL de DBeaver en modo Manual. En el primero, actualiza el `public_computers` de una sucursal sin confirmar. ¿Qué ve el segundo editor? ¿Qué pasa si el segundo intenta actualizar la misma fila?

```{admonition} Datos y sociedad
:class: seealso
La atomicidad protege a las personas además de a los datos. Un préstamo hecho a medias podría dejar a un usuario con un ejemplar que el sistema dice que no tiene, lo que después puede convertirse en un cargo por "ejemplar perdido" o en una tarjeta bloqueada. Cuando los registros de un sistema están mal, normalmente lo paga la persona que está del otro lado del mostrador.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los scripts escritos por IA suelen ejecutar cada sentencia por separado, así que una falla a la mitad deja los datos cambiados a medias.

**Lo que necesitas saber para revisarlas.** La atomicidad: qué sentencias deben tener éxito o fallar juntas.

**Pruébalo.** Pídele a una IA el SQL que registra el pago de una multa y desbloquea la credencial del usuario. ¿Están ambos cambios dentro de una sola transacción? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [Transactions (tutorial)](https://www.postgresql.org/docs/current/tutorial-transactions.html), [Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html), [Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 10, "Transaction Management and Concurrency Control" (en Canvas)

---

**Siguiente:** [Procedimientos almacenados y funciones](stored-procedures.md)
