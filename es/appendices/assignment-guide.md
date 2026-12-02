# Guía de tareas

Todo lo que necesitas para cada ejercicio y cada tarea está en este libro. Esta página te dice dónde. Las instrucciones completas, las fechas de entrega y las rúbricas están en Canvas.

## Ejercicios

### Ejercicio 1: Configuración básica de una base de datos PostgreSQL
*Instala PostgreSQL y DBeaver; crea una tabla, inserta filas, selecciónalas; escribe sobre tu experiencia.*

| Necesitas... | Lee |
|---|---|
| Instalar PostgreSQL | [Instalar PostgreSQL](../chapters/module01/setup-postgresql.md) |
| Instalar DBeaver y conectarte | [Instalar DBeaver](../chapters/module01/setup-dbeaver.md) |
| Crear una tabla, insertar, seleccionar | [Introducción a SQL](../chapters/module05/sql-intro.md) (primeras secciones), [La base de datos del curso](../chapters/module01/course-database.md) |

### Ejercicio 2: Diseño de diagramas entidad-relación para PostgreSQL
*Construye un diagrama entidad-relación con notación de pata de gallo para el escenario de las películas; tradúcelo a un esquema de PostgreSQL.*

| Necesitas... | Lee |
|---|---|
| Identificar entidades, atributos y relaciones | [Modelado entidad-relación](../chapters/module03/er-modeling.md) |
| Dibujar con la notación de pata de gallo y la cardinalidad | [Dibujar diagramas entidad-relación](../chapters/module03/er-diagrams.md) |
| Elegir las claves y las tablas de unión de muchos a muchos | [Claves y restricciones](../chapters/module02/keys-constraints.md) |
| Elegir los tipos de datos de PostgreSQL | [Fundamentos del DDL](../chapters/module06/ddl-basics.md) |
| Describir cómo se crea un esquema | [La base de datos del curso](../chapters/module01/course-database.md) (esquemas), [CREATE, ALTER, DROP](../chapters/module06/create-alter-drop.md) |

### Ejercicio 3: Normalización en PostgreSQL
*Normaliza los datos del hospital y los terapeutas hasta la 3FN; crea las tablas; carga filas de ejemplo; exporta el esquema.*

| Necesitas... | Lee |
|---|---|
| Encontrar las dependencias funcionales; llegar a la 3FN | [Fundamentos de la normalización](../chapters/module04/normalization-basics.md), [Formas normales](../chapters/module04/normal-forms.md) |
| Cargar los CSV y llenar las tablas normalizadas | [Cargar, limpiar y exportar datos](../chapters/module04/loading-data.md) |
| Exportar la base de datos sin datos | [Cargar, limpiar y exportar datos](../chapters/module04/loading-data.md#step-5-export-your-schema-no-data) |

### Ejercicio 4: Escritura de consultas SQL en PostgreSQL
*Limpia e importa los datos de Goodreads; construye un diseño en 3FN; CRUD; combinaciones; GROUP BY, ORDER BY, LIMIT.*

| Necesitas... | Lee |
|---|---|
| Corregir filas desplazadas, importar con los tipos correctos | [Cargar, limpiar y exportar datos](../chapters/module04/loading-data.md) |
| `INSERT`, `UPDATE`, `DELETE` | [Introducción a SQL](../chapters/module05/sql-intro.md), [CREATE, ALTER, DROP](../chapters/module06/create-alter-drop.md) |
| `SELECT`, `WHERE`, `ORDER BY`, `LIMIT` | [Sentencias SELECT](../chapters/module05/select-statements.md) |
| `INNER JOIN`, `LEFT JOIN` | [Combinaciones (JOIN)](../chapters/module07/joins.md) |
| `GROUP BY` y agregados | [Agregación](../chapters/module07/aggregation.md) |

### Ejercicio 5: Operaciones avanzadas con tablas en PostgreSQL
*Tu propio conjunto de datos (más de 500 filas); 3FN; índices justificados; un disparador; un procedimiento almacenado; COMMIT y ROLLBACK.*

| Necesitas... | Lee |
|---|---|
| Encontrar, limpiar y cargar tu conjunto de datos | [Cargar, limpiar y exportar datos](../chapters/module04/loading-data.md) |
| Tablas de unión, claves primarias y foráneas | [Claves y restricciones](../chapters/module02/keys-constraints.md) |
| Elegir y justificar los índices | [Vistas, vistas materializadas e índices](../chapters/module08/views-indexes.md), [Ajuste del rendimiento](../chapters/module08/performance-tuning.md) |
| Escribir un disparador | [Disparadores](../chapters/module08/triggers.md) |
| Escribir un procedimiento almacenado | [Procedimientos almacenados y funciones](../chapters/module08/stored-procedures.md) |
| `BEGIN`, `COMMIT`, `ROLLBACK` | [Transacciones](../chapters/module08/transactions.md) |

## Tareas

### Tarea 1: Manipulación y consulta de datos con SQL
*Datos de uso de la Biblioteca Pública de San Francisco; diagrama entidad-relación en 3FN; base de datos; al menos 4 preguntas respondidas con JOIN, operadores y agregados; optimización; informe técnico.*

| Necesitas... | Lee |
|---|---|
| Cargar y limpiar un conjunto de datos real y grande | [Cargar, limpiar y exportar datos](../chapters/module04/loading-data.md) |
| Diseñar en 3FN | Los capítulos de los módulos 3 y 4 |
| Combinaciones, agregados, porcentajes, tendencias en el tiempo | [Combinaciones (JOIN)](../chapters/module07/joins.md), [Agregación](../chapters/module07/aggregation.md), [Funciones de ventana](../chapters/module07/window-functions.md) |
| Optimizar y demostrarlo | [Ajuste del rendimiento](../chapters/module08/performance-tuning.md) |
| Redactar el informe | [Redactar informes técnicos](technical-reports.md) |

### Tarea 2: Planificación de una interfaz web con PostgreSQL
*Planifica un sitio respaldado por una base de datos: necesidades de datos, diagrama entidad-relación en 3FN, un ejemplo de SQL de cada operación CRUD, descripción de la interfaz, riesgos y preocupaciones.*

| Necesitas... | Lee |
|---|---|
| SQL para CRUD | [Introducción a SQL](../chapters/module05/sql-intro.md), [CREATE, ALTER, DROP](../chapters/module06/create-alter-drop.md) |
| Cómo se comunica una aplicación web con PostgreSQL | [Python y PostgreSQL](../chapters/module10/python-postgresql.md), [Fundamentos de Flask](../chapters/module10/flask-basics.md) |
| Planificar la aplicación | [Planificar una aplicación web](../chapters/module11/web-app-project.md) |
| Guardar contraseñas y datos personales de forma segura | [Seguridad y privacidad de las bases de datos](../chapters/module14/security-privacy.md) |
| Pensar a quién incluye o excluye tu diseño | [Bases de datos, equidad y justicia](../chapters/module13/databases-justice.md) |

### Tarea 3: Funciones avanzadas de bases de datos y ajuste del rendimiento
*Tu propio conjunto de datos con una relación de muchos a muchos; una vista, una función de ventana, un tipo de datos personalizado; ajusta dos operaciones; informe técnico.*

| Necesitas... | Lee |
|---|---|
| Una tabla puente (de unión) | [Claves y restricciones](../chapters/module02/keys-constraints.md), [Dibujar diagramas entidad-relación](../chapters/module03/er-diagrams.md) |
| Vistas y vistas materializadas | [Vistas, vistas materializadas e índices](../chapters/module08/views-indexes.md) |
| Funciones de ventana | [Funciones de ventana](../chapters/module07/window-functions.md) |
| Tipos de datos personalizados | [Tipos de datos personalizados](../chapters/module08/custom-types.md) |
| Ajustar la base de datos y las consultas CRUD, con evidencia | [Ajuste del rendimiento](../chapters/module08/performance-tuning.md) |
| Redactar el informe, con citas en APA | [Redactar informes técnicos](technical-reports.md) |

## Reflexiones personales

Tus reflexiones responden a **los capítulos de este libro** y a tu propia práctica. Las preguntas de *Comprueba lo que aprendiste* o los recuadros de *Datos y sociedad* de cualquier capítulo son buenos puntos de partida.
