# Módulo 2: Fundamentos de las bases de datos relacionales

## Descripción general

El modelo relacional organiza los datos en tablas conectadas mediante claves. Este módulo explica cómo funciona el modelo, el vocabulario que usarás todo el semestre y las claves y restricciones que hacen que los datos sean confiables.

## Video: Un dato, un lugar

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module02-keys.html
:width: 100%
:label: module02-keys-animation

**Animación del módulo 2 (1:16).** Cómo las claves conectan las tablas para que cada dato se guarde exactamente una vez. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**Filas e identificadores**

- Cada fila de loans es un préstamo. No guarda el nombre del usuario ni el título del libro, solo identificadores (id) que apuntan a otras tablas.

**Sigue la clave**

- patron_id es una clave foránea. Apunta exactamente a una fila de patrons, donde el nombre de cada usuario se guarda una sola vez.
- item_id apunta a items, que registra de qué título es cada ejemplar y qué sucursal lo posee. Cada salto sigue una clave foránea hasta una clave primaria.

**Cambia una fila**

- Mateo le pide a la biblioteca que use su nombre preferido. Cambia una sola fila, y todos sus préstamos lo reflejan de inmediato.

**La versión de copiar y pegar**

- Ahora imagina un diseño que copia el nombre del usuario en cada préstamo en lugar de guardar un id.
- Si actualizas dos copias y se te pasa la tercera, la base de datos se contradice. ¿Cuál es el nombre correcto? No hay forma de saberlo.

**Idea clave:** guarda cada dato una vez y conecta las tablas con claves. Las claves primarias identifican las filas; las claves foráneas apuntan a ellas. Eso es lo que mantiene coherente una base de datos relacional cuando las cosas cambian.
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Explicar las tablas, filas, columnas y dominios en términos relacionales
- Identificar claves primarias, foráneas, candidatas, compuestas, naturales y sustitutas
- Explicar la integridad de entidad, la integridad referencial y la integridad de dominio
- Leer el esquema de la PLPL y explicar cómo se conectan sus tablas

## Temas

1. El modelo relacional
2. Claves
3. Restricciones de integridad

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [El modelo relacional](relational-model.md)
- [Claves y restricciones](keys-constraints.md)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- Entrega del **Ejercicio 1**
- Comienza el **Ejercicio 2**: Diseño de diagramas entidad-relación para PostgreSQL
- **Foro de discusión semanal**

## Primero los fundamentos: la IA y este módulo

Las herramientas de IA diseñan tablas y eligen claves sin preguntar. Las claves y reglas de integridad de este módulo son la forma de juzgar lo que eligen, y a quién dejan fuera. Cada capítulo de este módulo termina con una **comprobación de IA**.

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- Watt, A. (2014). *Database design* (2.ª ed.), capítulo 7, "The Relational Data Model". BCcampus. [Gratis en línea](https://opentextbc.ca/dbdesign01/chapter/chapter-7-the-relational-data-model/) (en inglés)
- Garcia-Molina, H., Ullman, J. D., & Widom, J. (2008). *Database systems: The complete book*, capítulo 1. (En Canvas).
- Rob & Coronel, capítulo 3, "The Relational Database Model". (En Canvas).
- Silberschatz, A., Korth, H. F., & Sudarshan, S. (2020). *Database system concepts* (7.ª ed.), capítulo 2. (En Canvas).

---

Comienza con [El modelo relacional](relational-model.md).
