# Translation conventions and glossary (for reviewers)

This file is for whoever reviews the Spanish edition. It is not part of the published book.

## Conventions

- **Variety:** Latin American Spanish, neutral (understood across Mexican, Central American, Caribbean, and South American students in Chicago).
- **Register:** *tú* (informal second person), as in most Spanish-language introductory textbooks and in the English book's direct "you."
- **Code stays in English:** SQL keywords, table names, column names, values in the data (`'active'`, `'dvd'`), and identifiers are identical to the English edition, so both editions use the same `library_db.sql`. Comments inside code are translated.
- **English term on first use:** where students will meet the English term in tools, documentation, or jobs, the first use in a chapter gives it in parentheses: *clave foránea* (*foreign key*).
- **Names of things in the interface stay as the interface shows them:** DBeaver menus (**File → Open File...**), button names, PostgreSQL error messages (`ERROR: ...`).
- **Course names stay as on Canvas:** "Exercise 4" → *Ejercicio 4*, "Assignment 2" → *Tarea 2*.
- **Prairie Lakes Public Library** stays as a proper name (*la Biblioteca Pública Prairie Lakes*, PLPL). Branch and neighborhood names stay in English.

## Glossary

| English | Español | Notes |
|---|---|---|
| database | base de datos | |
| database management system (DBMS) | sistema de gestión de bases de datos (SGBD) | |
| relational model | modelo relacional | |
| table / relation | tabla / relación | |
| row / tuple | fila / tupla | |
| column / attribute / field | columna / atributo / campo | |
| domain | dominio | |
| schema | esquema | both the PostgreSQL object and the design |
| instance | instancia | |
| key | clave | not *llave* |
| primary key | clave primaria | |
| foreign key | clave foránea | *clave externa* also common; we use *foránea* |
| candidate key | clave candidata | |
| composite key | clave compuesta | |
| natural / surrogate key | clave natural / clave sustituta | |
| constraint | restricción | |
| junction (bridge) table | tabla de unión (tabla puente) | |
| entity-relationship diagram (ERD) | diagrama entidad-relación (DER) | ERD kept in parentheses on first use |
| cardinality | cardinalidad | |
| participation (total/partial) | participación (total/parcial) | |
| crow's foot notation | notación de pata de gallo | |
| normalization / normal form | normalización / forma normal | 1FN, 2FN, 3FN after first use of 1NF etc. |
| functional dependency | dependencia funcional | |
| anomaly (update/insert/delete) | anomalía (de actualización/inserción/eliminación) | |
| query | consulta | |
| statement | sentencia | |
| join | combinación (JOIN) | the SQL keyword is used most of the time: *un LEFT JOIN* |
| subquery | subconsulta | |
| common table expression (CTE) | expresión de tabla común (CTE) | |
| aggregate function | función de agregación | |
| window function | función de ventana | |
| view / materialized view | vista / vista materializada | |
| index | índice | |
| sequential scan / index scan | recorrido secuencial / recorrido por índice | |
| query plan | plan de consulta | |
| partition / partitioning | partición / particionamiento | |
| transaction | transacción | |
| commit / rollback | confirmar (COMMIT) / revertir (ROLLBACK) | keyword shown in code font |
| savepoint | punto de guardado (SAVEPOINT) | |
| stored procedure | procedimiento almacenado | |
| trigger | disparador (trigger) | *trigger* is widely used; first use gives both |
| identity column | columna de identidad | |
| data type | tipo de datos | |
| staging table | tabla de preparación (staging) | |
| loan / checkout | préstamo | |
| hold | reserva | a library hold |
| patron | usuario (de la biblioteca) | *lector* avoided; *usuario* is standard in Latin American libraries |
| branch (library) | sucursal | |
| item / copy | ejemplar | |
| title (work) | título | |
| fine | multa | |
| card (library card) | tarjeta (de la biblioteca), credencial | |
| subject heading | encabezamiento de materia | standard in Spanish-language cataloging |
| digital divide | brecha digital | |
| disaggregate | desagregar | |
| data minimization | minimización de datos | |
| row-level security | seguridad a nivel de fila | |
| SQL injection | inyección de SQL | |
| hash (password) | hash (función resumen) | *hash* is the usual term |
| technical report | informe técnico | |
| exercise / assignment | ejercicio / tarea | |
| discussion (Canvas) | foro de discusión | |
| personal reflection | reflexión personal | |

## AI terms (added for the "Foundations first" theme)

| English | Español | Notes |
|---|---|---|
| AI / AI assistant | IA / asistente de IA | |
| AI check (box title) | Comprobación de IA | |
| prompt | instrucción (*prompt*) | English term in parentheses on first use |
| text-to-SQL | texto a SQL (*text-to-SQL*) | |
| prompt injection | inyección de instrucciones (*prompt injection*) | |
| retrieval-augmented generation (RAG) | generación aumentada por recuperación (RAG) | |
| proxy variable | variable sustituta (*proxy*) | |
