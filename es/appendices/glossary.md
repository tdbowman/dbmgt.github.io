# Glosario

Los términos clave y sus definiciones, tal como se usan en este libro. Están ordenados alfabéticamente según el término en inglés, que aparece entre paréntesis, porque es el que encontrarás en las herramientas, la documentación y los mensajes de error.

**ACID**
: Un conjunto de propiedades que garantizan que las transacciones de una base de datos se procesen de manera confiable: **A**tomicidad, **C**onsistencia, a**I**slamiento y **D**urabilidad (por sus siglas en inglés: *Atomicity, Consistency, Isolation, Durability*).

**Atomicidad** (*Atomicity*)
: La propiedad que garantiza que una transacción se trate como una unidad única e indivisible: o todas las operaciones se completan con éxito, o ninguna.

**Atributo** (*Attribute*)
: Una columna de una relación (tabla) que representa una propiedad o característica de una entidad. También se le llama campo.

**Forma normal de Boyce-Codd (FNBC)** (*Boyce-Codd Normal Form, BCNF*)
: Una versión más estricta de la tercera forma normal en la que cada determinante es una clave candidata.

**Clave candidata** (*Candidate Key*)
: Una columna o combinación de columnas que podría identificar de forma única las filas de una tabla. Una de las claves candidatas se elige como clave primaria.

**Cardinalidad** (*Cardinality*)
: El número de elementos de un conjunto; en las bases de datos, suele referirse al número de filas de una tabla o al tipo de relación (1:1, 1:N, M:N).

**Expresión de tabla común (CTE)** (*Common Table Expression*)
: Una subconsulta con nombre que se introduce con `WITH` y sirve para construir una consulta en pasos legibles. Una CTE recursiva (`WITH RECURSIVE`) puede seguir cadenas de relaciones.

**Clave compuesta** (*Composite Key*)
: Una clave primaria formada por dos o más columnas.

**Concurrencia** (*Concurrency*)
: La capacidad de una base de datos de manejar varias transacciones al mismo tiempo.

**Restricción** (*Constraint*)
: Una regla que limita los valores que se pueden guardar en una tabla (p. ej., NOT NULL, UNIQUE, CHECK).

**Lenguaje de definición de datos (DDL)** (*Data Definition Language*)
: Los comandos de SQL que se usan para definir y modificar la estructura de una base de datos (CREATE, ALTER, DROP).

**Lenguaje de manipulación de datos (DML)** (*Data Manipulation Language*)
: Los comandos de SQL que se usan para consultar y modificar los datos (SELECT, INSERT, UPDATE, DELETE).

**Minimización de datos** (*Data Minimization*)
: El principio de privacidad de recoger y conservar solo los datos necesarios para un propósito declarado.

**Base de datos** (*Database*)
: Una colección organizada de datos estructurados, que normalmente se almacenan y se consultan de forma electrónica.

**Sistema de gestión de bases de datos (SGBD)** (*Database Management System, DBMS*)
: El software que ofrece a los usuarios y a las aplicaciones una interfaz para trabajar con las bases de datos.

**Desnormalización** (*Denormalization*)
: El proceso de agregar redundancia a propósito a una base de datos para mejorar el rendimiento de las lecturas.

**Brecha digital** (*Digital Divide*)
: La distancia entre las personas que tienen acceso confiable a internet, dispositivos y habilidades digitales y las que no.

**Desagregación** (*Disaggregation*)
: Descomponer una cifra general por grupos (por ejemplo, por barrio) para revelar las diferencias que oculta un promedio.

**Entidad** (*Entity*)
: Un objeto o concepto del mundo real que se puede identificar de forma distinta; en una base de datos relacional se representa como una tabla.

**Diagrama entidad-relación (DER)** (*Entity-Relationship Diagram, ERD*)
: Una representación visual de las entidades y sus relaciones, que se usa en el diseño de bases de datos.

**EXPLAIN ANALYZE**
: Un comando de PostgreSQL que ejecuta una consulta e informa el plan que usó y el tiempo que tardó cada paso; la evidencia de las afirmaciones sobre el rendimiento.

**Primera forma normal (1FN)** (*First Normal Form, 1NF*)
: Una tabla está en 1FN si todas sus columnas contienen valores atómicos, no hay grupos repetidos y cada fila es única.

**Clave foránea** (*Foreign Key*)
: Una columna que hace referencia a la clave primaria de otra tabla y establece una relación entre las tablas.

**Dependencia funcional** (*Functional Dependency*)
: Una relación en la que un atributo determina de forma única a otro (A → B).

**Columna de identidad** (*Identity Column*)
: Una columna cuyos valores genera PostgreSQL automáticamente (`GENERATED ALWAYS AS IDENTITY`); el reemplazo estándar de `SERIAL`.

**Índice** (*Index*)
: Una estructura de datos que acelera la recuperación de datos de una tabla.

**Combinación interna** (*Inner Join*)
: Una combinación que devuelve solo las filas que tienen coincidencia en ambas tablas.

**Integridad** (*Integrity*)
: La exactitud y la coherencia de los datos durante todo su ciclo de vida.

**Combinación** (*Join*)
: Una operación que une filas de dos o más tablas a partir de columnas relacionadas.

**Tabla de unión** (*Junction Table*)
: Una tabla que resuelve una relación de muchos a muchos; contiene claves foráneas hacia las dos tablas relacionadas y, normalmente, una clave primaria compuesta sobre ellas. También se le llama tabla puente o tabla asociativa.

**Vista materializada** (*Materialized View*)
: Una vista cuyos resultados se guardan como una tabla, lo que hace rápidas las lecturas; hay que actualizarla para que muestre los datos nuevos.

**Metadatos** (*Metadata*)
: Datos sobre los datos: información que describe la estructura, las propiedades y las características de los datos almacenados.

**Normalización** (*Normalization*)
: El proceso de organizar los datos para reducir la redundancia y mejorar su integridad.

**Nulo** (*Null*)
: Una marca especial que indica que un valor no existe o se desconoce.

**Combinación externa** (*Outer Join*)
: Una combinación que devuelve todas las filas de una o de ambas tablas, con valores NULL donde no hay coincidencia.

**Dependencia parcial** (*Partial Dependency*)
: Cuando un atributo que no es clave depende solo de una parte de una clave primaria compuesta (viola la 2FN).

**Clave primaria** (*Primary Key*)
: Una columna o combinación de columnas que identifica de forma única cada fila de una tabla.

**Procedencia** (*Provenance*)
: El registro de dónde vienen los datos, quién los creó o modificó y cuándo.

**Consulta** (*Query*)
: Una solicitud de datos a una base de datos, normalmente escrita en SQL.

**Redundancia** (*Redundancy*)
: La duplicación innecesaria de datos dentro de una base de datos.

**Relación** (*Relation*)
: Una tabla de una base de datos relacional, formada por filas (tuplas) y columnas (atributos).

**Base de datos relacional** (*Relational Database*)
: Una base de datos organizada según el modelo relacional, en la que los datos se guardan en tablas relacionadas entre sí.

**Seguridad a nivel de fila (RLS)** (*Row-Level Security*)
: Una función de PostgreSQL que limita, mediante políticas, qué filas puede ver o cambiar un rol.

**Esquema** (*Schema*)
: La estructura u organización de una base de datos, incluidas las tablas, las columnas, los tipos de datos y las relaciones.

**Segunda forma normal (2FN)** (*Second Normal Form, 2NF*)
: Una tabla está en 2FN si está en 1FN y no tiene dependencias parciales.

**SQL** (*Structured Query Language*, lenguaje de consulta estructurado)
: El lenguaje estándar para administrar y manipular bases de datos relacionales.

**Tabla de preparación** (*Staging Table*)
: Una tabla temporal, normalmente con todas sus columnas de texto, que se usa para cargar los datos crudos antes de limpiarlos y pasarlos a las tablas finales.

**Esquema en estrella** (*Star Schema*)
: Un diseño de almacén de datos con una tabla de hechos central rodeada de tablas de dimensiones desnormalizadas.

**Procedimiento almacenado** (*Stored Procedure*)
: Código SQL preparado que se puede guardar y reutilizar, y que a menudo acepta parámetros.

**Subconsulta** (*Subquery*)
: Una consulta anidada dentro de otra consulta.

**Clave sustituta** (*Surrogate Key*)
: Una clave artificial, normalmente un número generado automáticamente, que se usa como clave primaria.

**Tercera forma normal (3FN)** (*Third Normal Form, 3NF*)
: Una tabla está en 3FN si está en 2FN y no tiene dependencias transitivas.

**Transacción** (*Transaction*)
: Una secuencia de operaciones sobre la base de datos que se trata como una sola unidad lógica de trabajo.

**Dependencia transitiva** (*Transitive Dependency*)
: Cuando un atributo que no es clave depende de otro atributo que no es clave (viola la 3FN).

**Disparador** (*Trigger*)
: Un procedimiento almacenado que se ejecuta automáticamente en respuesta a ciertos eventos en una tabla.

**Tupla** (*Tuple*)
: Una fila de una relación (tabla); un solo registro.

**Vista** (*View*)
: Una tabla virtual basada en el resultado de una consulta guardada.

**Función de ventana** (*Window Function*)
: Una función que se calcula sobre un conjunto de filas relacionadas con la fila actual (definido con `OVER`) sin colapsarlas; se usa para clasificaciones, totales acumulados y proporciones de un total.
