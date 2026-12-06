# Módulo 8: SQL avanzado II

## Descripción general

Este módulo trata las funciones que hacen que una base de datos sea rápida, segura y capaz de mantenerse a sí misma: vistas y vistas materializadas, índices y ajuste del rendimiento basado en evidencia, transacciones, procedimientos almacenados, disparadores y tipos de datos personalizados. Tómatelo con calma; el Ejercicio 5 y las Tareas 1 y 3 dependen de él.

## Video: Todo o nada

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module08-transactions.html
:width: 100%
:label: module08-transactions-animation

**Animación del módulo 8 (1:18).** Un préstamo consiste en tres cambios que deben tener éxito o fallar juntos. Observa cómo se confirma una transacción y luego cómo se revierte otra. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**Tres cambios**

- Prestar un libro que alguien tenía reservado requiere tres cambios: registrar el préstamo, marcar el ejemplar como prestado y dar por cumplida la reserva. Deben ocurrir los tres, o ninguno.

**Paso 1**

- BEGIN inicia una transacción. La nueva fila de préstamo existe, pero solo dentro de esta transacción. Nadie más puede verla todavía.

**Paso 2**

- El ejemplar se marca como prestado, todavía dentro de la misma transacción.

**Paso 3**

- La reserva del usuario se marca como cumplida.

**COMMIT**

- COMMIT hace permanentes los tres cambios y los vuelve visibles para todos en el mismo instante.

**¿Y si falla?**

- Ahora ejecútalo de nuevo, pero supón que se va la luz después del paso 2. El préstamo y el ejemplar cambiaron. La reserva no.

**ROLLBACK**

- La transacción nunca se confirmó, así que PostgreSQL la deshace por completo: no hay préstamo, el ejemplar sigue disponible y la reserva sigue esperando. Nunca queda a medias.

**Idea clave:** una transacción es todo o nada. BEGIN, haz los cambios y luego COMMIT para conservarlos todos o ROLLBACK para deshacerlos todos. La atomicidad protege los datos, y a la persona que está en el mostrador.
:::

## Video: Encontrar 15 filas entre 44,491

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module08-indexes.html
:width: 100%
:label: module08-indexes-animation

**Animación del módulo 8 (1:18).** Por qué un recorrido secuencial es lento, cómo ayuda un índice y cómo demostrarlo con EXPLAIN ANALYZE. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**La pregunta**

- Las sesiones en computadoras públicas del usuario 42 están en algún lugar de una tabla de 44,491 filas. Cada punto representa unas 90 filas.

**Recorrido secuencial**

- Sin un índice en patron_id, PostgreSQL tiene que leer la tabla de principio a fin y revisar cada fila.
- Leyó 44,491 filas para quedarse con 15. EXPLAIN ANALYZE muestra la evidencia: 44,476 filas descartadas por el filtro, 1.88 milisegundos.

**Crear un índice**

- Un índice es una lista de búsqueda ordenada de los valores de patron_id, cada uno con un apuntador a dónde viven sus filas, como el índice al final de un libro.

**Recorrido por índice**

- Ahora PostgreSQL busca el 42 en el índice y salta directamente a esas 15 filas. 1.88 milisegundos se convierten en 0.09: unas 20 veces más rápido.

**El costo**

- Los índices no son gratis. Indexa las columnas por las que tus consultas filtran, combinan y ordenan; después mide, y reporta los dos lados de la balanza.

**Idea clave:** los índices sacrifican un poco de velocidad de escritura a cambio de lecturas mucho más rápidas. Agrega uno cuando una consulta lea muchas filas para quedarse con pocas, y demuestra que ayudó con EXPLAIN ANALYZE, antes y después.
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Crear vistas y vistas materializadas, y actualizarlas
- Elegir índices y demostrar su efecto con EXPLAIN ANALYZE
- Reescribir consultas lentas y particionar tablas grandes
- Usar BEGIN, COMMIT, ROLLBACK y puntos de guardado
- Escribir funciones, procedimientos y disparadores, evitando los errores comunes
- Crear tipos ENUM, DOMAIN y compuestos

## Temas

1. Vistas, vistas materializadas e índices
2. Ajuste del rendimiento
3. Transacciones
4. Procedimientos almacenados y funciones
5. Disparadores
6. Tipos de datos personalizados
7. Cuaderno de práctica

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [Vistas, vistas materializadas e índices](views-indexes.md)
- [Ajuste del rendimiento: medir, cambiar, volver a medir](performance-tuning.md)
- [Transacciones](transactions.md)
- [Procedimientos almacenados y funciones](stored-procedures.md)
- [Disparadores](triggers.md)
- [Tipos de datos personalizados](custom-types.md)
- [Práctica: SQL avanzado (cuaderno)](../../notebooks/08-advanced-practice.ipynb)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- Entrega de la **Tarea 1**
- Continúa el **Ejercicio 5**
- **Foro de discusión semanal**

## Primero los fundamentos: la IA y este módulo

La IA recomienda índices, reescribe consultas y escribe disparadores. `EXPLAIN ANALYZE` y la comprensión de las transacciones son la forma de demostrar si algo de eso funciona. Cada capítulo de este módulo termina con una **comprobación de IA**.

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- Rob & Coronel, capítulo 8, "Advanced SQL", y capítulo 10, "Transaction Management and Concurrency Control". (En Canvas).
- Silberschatz et al., capítulo 5, "Advanced SQL". (En Canvas).
- Prakash, J. (2023). Indexing in Postgres. *Geek Culture*. (En Canvas).
- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) (en inglés)
- Rogov, E. (2023). [*PostgreSQL 14 internals*](https://edu.postgrespro.com/postgresql_internals-14_en.pdf). Postgres Professional. (Avanzado; en inglés).

---

Comienza con [Vistas, vistas materializadas e índices](views-indexes.md).
