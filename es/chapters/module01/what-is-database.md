# ¿Qué es una base de datos?

## El problema: el caos de los datos

Imagina que tienes una cafetería. Necesitas llevar el registro de:
- **Productos**: qué vendes, los precios, el inventario
- **Empleados**: quién trabaja para ti, sus horarios y lo que se les paga por hora
- **Clientes**: programas de lealtad, historial de compras
- **Transacciones**: cada venta, todos los días

En los primeros tiempos de la computación, todos estos datos se guardaban en **archivos**. Cada departamento podía tener sus propios archivos:
- `products.txt`
- `employees.xlsx`
- `sales_jan.csv`, `sales_feb.csv`, ...

### Problemas de los sistemas basados en archivos

Este enfoque provoca problemas serios:

| Problema | Descripción |
|---------|-------------|
| **Redundancia de datos** | Los mismos datos se guardan en varios lugares |
| **Inconsistencia de datos** | Las distintas versiones no coinciden |
| **Actualizaciones difíciles** | Cambias un archivo y olvidas otro |
| **Sin datos compartidos** | Los archivos quedan atados a un solo usuario |
| **Problemas de seguridad** | Es difícil controlar quién ve qué |
| **Falta de estándares** | Cada quien usa formatos distintos |

```{admonition} Un ejemplo real
:class: tip

Un cliente cambia su número de teléfono. En un sistema basado en archivos, quizá tengas que actualizar 5 archivos distintos en 3 departamentos. Si se te olvida uno, ¡tus datos quedan inconsistentes!
```

---

## La solución: las bases de datos

Una **base de datos** es una colección organizada de datos estructurados que se almacenan y se consultan de forma electrónica.

Pero, sobre todo, un **sistema de gestión de bases de datos (SGBD)** (en inglés, *Database Management System*, DBMS) es un software que:
- Almacena los datos de forma organizada
- Permite que varios usuarios accedan a los datos al mismo tiempo
- Mantiene la integridad y la consistencia de los datos
- Ofrece controles de seguridad
- Permite buscar y recuperar datos de forma eficiente

### Sistemas de gestión de bases de datos populares

| SGBD | Tipo | Usos comunes |
|------|------|-------------|
| **PostgreSQL** | Relacional | Aplicaciones web, analítica, SIG |
| **MySQL** | Relacional | Aplicaciones web, WordPress |
| **Microsoft SQL Server** | Relacional | Aplicaciones empresariales |
| **Oracle** | Relacional | Grandes empresas, bancos |
| **MongoDB** | NoSQL (de documentos) | Datos flexibles, desarrollo rápido |
| **SQLite** | Relacional (integrada) | Aplicaciones móviles, navegadores |

```{note}
En este curso usamos **PostgreSQL** porque es potente, gratuito, de código abierto y sigue muy de cerca los estándares de SQL.
```

---

## Ventajas de un SGBD

### 1. Independencia de los datos
Las aplicaciones no necesitan saber cómo se almacenan físicamente los datos. Puedes cambiar la estructura de almacenamiento sin que las aplicaciones dejen de funcionar.

### 2. Acceso eficiente a los datos
Los SGBD usan técnicas sofisticadas para almacenar y recuperar datos rápidamente, incluso con millones de registros.

### 3. Integridad de los datos
Hay reglas (restricciones) que garantizan que los datos sean correctos:
- Un precio no puede ser negativo
- Cada empleado debe pertenecer a un departamento
- Cada transacción debe tener un cliente válido

### 4. Acceso concurrente
Varios usuarios pueden trabajar con los mismos datos al mismo tiempo sin conflictos.

### 5. Seguridad
Controla exactamente quién puede ver y modificar qué datos:
- Los cajeros pueden ver los precios, pero no cambiarlos
- Los gerentes pueden actualizar el inventario
- Solo Recursos Humanos puede ver la información salarial

### 6. Respaldo y recuperación
Los SGBD ofrecen herramientas para respaldar los datos y recuperarse de fallas.

---

## Terminología de bases de datos

Fijemos un poco de vocabulario:

**Base de datos (BD)**
: Una colección de datos relacionados, organizada para recuperarlos de forma eficiente

**Sistema de gestión de bases de datos (SGBD)**
: El software que administra las bases de datos (PostgreSQL, MySQL, etc.)

**Esquema** (*schema*)
: La estructura o el diseño de una base de datos (tablas, columnas, relaciones)

**Tabla** (o relación)
: Una colección de datos relacionados organizada en filas y columnas

**Fila** (o registro, tupla)
: Una sola entrada de una tabla (un cliente, un producto, una transacción)

**Columna** (o campo, atributo)
: Un dato concreto sobre cada registro (nombre, precio, fecha)

**Consulta** (*query*)
: Una solicitud de datos a una base de datos (con SQL)

---

## Las bases de datos en la vida cotidiana

Interactúas con bases de datos todo el tiempo:

- **Banca**: el saldo de tu cuenta, el historial de transacciones
- **Compras**: catálogos de productos, inventario, pedidos
- **Redes sociales**: publicaciones, amistades, "me gusta", comentarios
- **Salud**: expedientes médicos, citas, recetas
- **Educación**: expedientes de estudiantes, calificaciones, inscripciones a cursos
- **Streaming**: películas, listas de reproducción, historial de lo que has visto

```{admonition} Piénsalo
:class: tip

¿Con cuántas bases de datos has interactuado hoy? Tu correo, los contactos de tu teléfono, cada sitio web que visitaste, tu tarjeta de transporte, la aplicación de lealtad de tu cafetería...
```

---

## Tipos de bases de datos

### Bases de datos relacionales
- Organizan los datos en **tablas** con filas y columnas
- Las tablas se conectan mediante **relaciones**
- Usan **SQL** (*Structured Query Language*, lenguaje de consulta estructurado)
- Ejemplos: PostgreSQL, MySQL, Oracle

### Bases de datos NoSQL
- No usan la estructura tradicional de tablas
- Funcionan mejor con datos no estructurados o que cambian rápidamente
- Hay varios tipos: de documentos, clave-valor, de grafos, de familias de columnas
- Ejemplos: MongoDB, Redis, Neo4j

### En este curso
Nos centramos en las **bases de datos relacionales** porque:
- Son las más usadas en las organizaciones
- Las habilidades en SQL son muy valoradas
- Entender los conceptos relacionales te ayuda a aprender los otros tipos
- PostgreSQL es gratuito y de nivel profesional

---

## Resumen

- Las bases de datos resuelven los problemas del almacenamiento basado en archivos
- Un SGBD ofrece almacenamiento organizado, seguridad y acceso eficiente
- Las bases de datos están en todas partes en la vida moderna
- Este curso se centra en las bases de datos relacionales y en PostgreSQL

---

**Siguiente:** [Por qué importan las bases de datos](why-databases-matter.md)

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Un asistente de IA define *base de datos*, *SGBD* y *esquema* con soltura, y a menudo los confunde.

**Lo que necesitas saber para revisarlas.** Las distinciones de este capítulo: una base de datos son los datos, un SGBD es el software que los gestiona, y una hoja de cálculo no es ninguna de las dos cosas.

**Pruébalo.** Pregúntale a un asistente de IA: "¿Una hoja de cálculo es una base de datos?". Compara su respuesta con las secciones "Problemas de los sistemas basados en archivos" y "Ventajas de un SGBD" de este capítulo. ¿En qué lo contradirías? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

