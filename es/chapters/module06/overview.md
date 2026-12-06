# Módulo 6: Crear y modificar tablas

## Descripción general

Este módulo trata el lenguaje de definición de datos (DDL): cómo elegir los tipos de datos, generar identificadores con columnas de identidad, escribir restricciones y crear, modificar y eliminar tablas, esquemas y bases de datos.

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Elegir los tipos de datos adecuados en PostgreSQL, incluido el texto para los identificadores
- Usar GENERATED ALWAYS AS IDENTITY para las claves sustitutas
- Escribir restricciones NOT NULL, UNIQUE, PRIMARY KEY, FOREIGN KEY, CHECK y DEFAULT
- Elegir de manera deliberada las acciones ON DELETE de las claves foráneas
- Escribir un script de construcción que se pueda volver a ejecutar

## Temas

1. Tipos de datos, columnas de identidad, restricciones
2. CREATE, ALTER, DROP, TRUNCATE
3. Bases de datos y esquemas

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [Fundamentos del DDL](ddl-basics.md)
- [CREATE, ALTER, DROP](create-alter-drop.md)
- [Práctica: DDL (cuaderno)](../../notebooks/06-ddl-practice.ipynb)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- Continúa el **Ejercicio 4** y la **Tarea 1**
- **Foro de discusión semanal**

## Primero los fundamentos: la IA y este módulo

La IA escribe scripts `CREATE TABLE` al instante. Los tipos de datos, las restricciones y las decisiones de `ON DELETE` son donde sus valores por defecto necesitan tu criterio. Cada capítulo de este módulo termina con una **comprobación de IA**.

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- [PostgreSQL: CREATE TABLE](https://www.postgresql.org/docs/current/sql-createtable.html) (en inglés)
- [PostgreSQL: Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html)
- PostgreSQL Tutorial: [ALTER TABLE](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-alter-table/) y [Temporary Tables](https://www.postgresqltutorial.com/postgresql-tutorial/postgresql-temporary-table/)
- dev.to. (2023, 6 de agosto). [Postgres temporary tables: A guide to data manipulation](https://dev.to/0xog_pg/postgres-temporary-tables-a-guide-to-data-manipulation-2c7d)
- EDUCBA. (2023, 3 de mayo). [PostgreSQL database vs schema](https://www.educba.com/postgresql-database-vs-schema/)

---

Comienza con [Fundamentos del DDL](ddl-basics.md).
