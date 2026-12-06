# El modelo relacional

## De dónde viene

En 1970, Edgar F. Codd, un matemático de IBM, publicó "A Relational Model of Data for Large Shared Data Banks" ("Un modelo relacional de datos para grandes bancos de datos compartidos"). En aquella época, los programas encontraban los datos siguiendo punteros a través de estructuras de archivos complicadas. Si la estructura cambiaba, los programas dejaban de funcionar. La idea de Codd fue guardar los datos en **tablas** sencillas y dejar que las personas pidieran lo que querían describiéndolo, mientras el sistema se encargaba de averiguar cómo encontrarlo.

Más de cincuenta años después, esa idea sigue sosteniendo la mayor parte de los datos del mundo: bancos, aerolíneas, hospitales, Canvas y casi todos los catálogos de bibliotecas. PostgreSQL, Oracle, SQL Server, MySQL y SQLite son sistemas de gestión de bases de datos relacionales (SGBDR; en inglés, *RDBMS*).

## Tablas, filas y columnas

Una **relación** es lo que la mayoría de la gente llama una **tabla**: filas y columnas de datos sobre un tipo de cosa. Esta es parte de la tabla `branches` de la PLPL:

| branch_id | name | neighborhood_id | opened_on | public_computers |
|---:|---|---:|---|---:|
| 1 | Central Library | 1 | 1962-09-15 | 60 |
| 2 | Northfield Branch | 2 | 1998-04-11 | 16 |
| 3 | Riverbend Branch | 3 | 1974-06-01 | 18 |
| 6 | Southside Branch | 6 | 1969-11-08 | 26 |

- Cada **fila** (formalmente, una **tupla**) describe una sucursal.
- Cada **columna** (un **atributo**) es una propiedad que tienen todas las sucursales.
- Cada columna tiene un **dominio**: el conjunto de valores permitidos en ella. `public_computers` contiene números enteros no negativos; `opened_on` contiene fechas.

| Término cotidiano | Término formal | En la PLPL |
|---|---|---|
| Tabla | Relación | `branches` |
| Fila, registro | Tupla | La fila de Southside Branch |
| Columna, campo | Atributo | `public_computers` |
| Tipo y reglas de la columna | Dominio | `SMALLINT`, `CHECK (public_computers >= 0)` |
| Número de columnas | Grado | `branches` tiene grado 6 |
| Número de filas | Cardinalidad | `branches` tiene cardinalidad 6 |

## Propiedades de una relación

Una tabla es una relación propiamente dicha solo si:

1. **Cada fila es única.** No hay dos filas idénticas; una **clave primaria** lo garantiza (siguiente capítulo).
2. **El orden no importa.** Las filas y las columnas no tienen un orden con significado. Si necesitas un orden, pídelo con `ORDER BY`.
3. **Cada celda contiene un solo valor.** Nada de listas como `"Fiction; Mystery; Poetry"` en una sola celda. Esa es la regla detrás de la primera forma normal (módulo 4).
4. **Cada columna tiene un nombre único**, y cada valor de una columna pertenece al dominio de esa columna.

Una hoja de cálculo parece una tabla, pero no sigue ninguna de estas reglas: puede tener filas duplicadas, un orden de filas con significado, celdas combinadas, listas dentro de una celda y una columna que tiene números en algunas filas y notas en otras. Esa libertad es justamente la razón por la que las hojas de cálculo se vuelven inmanejables cuando los datos crecen.

## Un dato, un lugar

La idea central de diseño del modelo relacional es que cada dato se guarda **una vez**, en la tabla a la que pertenece, y que las tablas se conectan mediante **claves**.

Un préstamo no copia el nombre del usuario ni el título del libro. Guarda identificadores que apuntan a ellos:

**loans**

| loan_id | item_id | patron_id | checked_out_at |
|---:|---:|---:|---|
| 1 | 1011 | 2976 | 2024-01-02 10:00 |
| 2 | 1601 | 3067 | 2024-01-02 10:08 |

`patron_id` apunta a una fila de `patrons`; `item_id` apunta a una fila de `items`, que a su vez apunta a `titles` y a `branches`. Si un usuario cambia de nombre, el cambio se hace en una fila, y todos sus préstamos lo reflejan de inmediato. Copiar el nombre en cada préstamo obligaría a actualizar cientos de filas, y si se te pasara una, la base de datos se contradiría.

Esto es lo que hace confiables a las bases de datos relacionales, y es la razón por la que pasarás los módulos 3 y 4 aprendiendo a diseñar tablas de esta manera.

## Esquema frente a instancia

- El **esquema** es la estructura: nombres de tablas, columnas, tipos, claves y reglas. Cambia rara vez. ([`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql) es el esquema de la PLPL).
- Una **instancia** (o *estado*) son los datos que hay en las tablas en un momento dado. Cambia constantemente: cada préstamo cambia la instancia.

## Valores faltantes: `NULL`

A veces un valor se desconoce o no aplica: un préstamo que no se ha devuelto no tiene `returned_at`; un usuario puede no dar su correo electrónico. El modelo relacional representa esto con **`NULL`**, una marca que significa *aquí no hay valor*.

`NULL` no es cero ni una cadena vacía. Las comparaciones con `NULL` no son ni verdaderas ni falsas, sino **desconocidas**, lo cual sorprende a todo el mundo al principio: `NULL = NULL` no es verdadero. En el módulo 5 aprenderás a manejarlo con `IS NULL`.

## Operaciones sobre relaciones

Codd definió un pequeño conjunto de operaciones (el **álgebra relacional**) que reciben tablas y producen tablas. SQL se construye sobre ellas:

| Operación | Qué hace | En SQL |
|---|---|---|
| **Selección** (σ) | Conserva solo las filas que cumplen una condición | `WHERE public_computers > 20` |
| **Proyección** (π) | Conserva solo algunas columnas | `SELECT name, opened_on` |
| **Combinación** (*join*, ⋈) | Une las filas de dos tablas que coinciden | `JOIN branches ON ...` |
| **Unión, intersección, diferencia** | Combinan o comparan dos resultados | `UNION`, `INTERSECT`, `EXCEPT` |

Como cada operación devuelve una tabla, puedes usar un resultado como entrada del siguiente. Por eso las consultas SQL se pueden construir por capas.

## Por qué las bases de datos relacionales siguen importando

- **Integridad**: las claves y las restricciones permiten que la propia base de datos rechace los datos incorrectos.
- **Flexibilidad**: puedes hacer preguntas que nadie había previsto, porque los datos no están atrapados en la estructura de un solo programa.
- **Independencia**: puedes agregar un índice o reorganizar el almacenamiento sin cambiar las consultas.
- **Concurrencia y seguridad**: muchas personas pueden trabajar a la vez, y las transacciones hacen que los cambios se apliquen por completo o no se apliquen (módulo 8).
- **Un lenguaje común**: SQL funciona, con pequeñas diferencias, en casi todos los productos relacionales.

Otros tipos de bases de datos (de documentos, de grafos, vectoriales) resuelven problemas que las bases de datos relacionales manejan mal; los conocerás en el módulo 12. Pero la mayoría de los datos importantes del mundo, incluidos los de casi todas las bibliotecas, siguen viviendo en tablas.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Si le pides "una tabla para los préstamos de la biblioteca", una IA la produce enseguida, a menudo repitiendo títulos y nombres de usuarios en cada fila.

**Lo que necesitas saber para revisarlas.** Un dato, un solo lugar. Un diseño que repite datos tarde o temprano se contradice a sí mismo.

**Pruébalo.** Pídele a una IA que diseñe una tabla de préstamos. ¿Guarda el título o el nombre del usuario en la tabla de préstamos? ¿Qué falla cuando se corrige un título? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Comprueba lo que aprendiste

1. En la tabla `items` de la PLPL, ¿qué es una tupla? ¿Y un atributo? ¿Cuál es el dominio de `status`?
2. Da dos razones por las que un catálogo de biblioteca en una hoja de cálculo se volvería inmanejable a medida que crece la colección.
3. ¿Por qué `loans` guarda `patron_id` en lugar del nombre del usuario?
4. ¿Cuál es la diferencia entre un esquema y una instancia? ¿Cuál de los dos cambia con un préstamo?

```{admonition} Datos y sociedad
:class: seealso
"Cada celda contiene un solo valor" suena a regla técnica, pero obliga a tomar decisiones sobre las personas. ¿Un usuario tiene *un* número de teléfono? ¿*Un* barrio de residencia? ¿*Un* idioma preferido? Siempre que un diseño suponga un solo valor, pregúntate quién tiene más de uno y si el diseño debería guardarlos en una tabla aparte.
```

## Lecturas opcionales

- Codd, E. F. (1970). A relational model of data for large shared data banks. *Communications of the ACM, 13*(6), 377–387. (El artículo original, que se lee con sorprendente facilidad; en inglés).
- Watt, A. (2014). *Database design* (2.ª ed.), capítulo 7, "The Relational Data Model". BCcampus. [Gratis en línea](https://opentextbc.ca/dbdesign01/chapter/chapter-7-the-relational-data-model/) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 3, "The Relational Database Model" (en Canvas)
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), capítulo 2 (en Canvas)

---

**Siguiente:** [Claves y restricciones](keys-constraints.md)
