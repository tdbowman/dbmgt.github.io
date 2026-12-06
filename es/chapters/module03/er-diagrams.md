# Dibujar diagramas entidad-relación

## Notaciones para diagramas entidad-relación

Existen varias notaciones para los diagramas entidad-relación. Nos centraremos en la **notación de pata de gallo** (*crow's foot*) porque:
- Se usa mucho en la industria
- La admiten la mayoría de las herramientas de bases de datos
- Es clara e intuitiva una vez que la aprendes

---

## La notación de pata de gallo

### Entidades

Las entidades se representan con **rectángulos** con el nombre de la entidad en la parte superior.

```
┌─────────────┐
│  CUSTOMER   │
├─────────────┤
│ customer_id │ ← Primary Key
│ first_name  │
│ last_name   │
│ email       │
└─────────────┘
```

### Relaciones

Las relaciones se muestran como **líneas** que conectan las entidades, con símbolos en cada extremo que indican la cardinalidad.

### Símbolos de cardinalidad

| Símbolo | Significado |
|--------|---------|
| `──────` (línea simple) | Uno (y solo uno) |
| `──────<` (pata de gallo) | Muchos |
| `──○───` (círculo) | Cero (opcional) |
| `──│───` (barra vertical) | Uno (obligatorio) |

### Símbolos combinados

| Notación | Significado |
|----------|---------|
| `───│──<` | Uno o muchos (1 a N, obligatorio) |
| `───○──<` | Cero o muchos (0 a N, opcional) |
| `───│──│` | Uno y solo uno (1 a 1, obligatorio) |
| `───○──│` | Cero o uno (0 a 1, opcional) |

---

## Cómo leer los diagramas entidad-relación

Lee las relaciones desde **cada lado**:

```
┌──────────┐          ┌──────────┐
│DEPARTMENT│──│─────○<│ EMPLOYEE │
└──────────┘          └──────────┘
```

De izquierda a derecha: "Un departamento tiene cero o muchos empleados"
De derecha a izquierda: "Un empleado pertenece a un (y solo un) departamento"

---

## Patrones de relación comunes

### Uno a muchos (1:N)

El tipo de relación más común.

```
┌──────────┐          ┌──────────┐
│ CUSTOMER │──│─────○<│  ORDER   │
└──────────┘          └──────────┘
```

- Un cliente puede tener cero o muchos pedidos
- Cada pedido pertenece exactamente a un cliente

### Uno a uno (1:1)

Es poco común y a menudo indica que las entidades deberían fusionarse.

```
┌──────────┐          ┌──────────┐
│ EMPLOYEE │──│─────○││ PARKING  │
└──────────┘          └──────────┘
```

- Cada empleado tiene cero o un lugar de estacionamiento
- Cada lugar de estacionamiento pertenece exactamente a un empleado

### Muchos a muchos (M:N)

Requiere una **tabla de unión** en la implementación.

```
┌──────────┐          ┌───────────────┐          ┌──────────┐
│ STUDENT  │──│─────○<│  ENROLLMENT   │>○─────│──│  COURSE  │
└──────────┘          ├───────────────┤          └──────────┘
                      │ student_id FK │
                      │ course_id FK  │
                      │ grade         │
                      │ semester      │
                      └───────────────┘
```

La tabla de unión (ENROLLMENT, la inscripción):
- Resuelve la relación M:N
- Puede contener atributos adicionales (calificación, semestre)
- Tiene claves foráneas hacia ambas entidades

---

## Claves primarias y foráneas en los diagramas

**Clave primaria (PK):** normalmente se indica con:
- Texto en negritas
- Subrayado
- La etiqueta "PK"
- Un ícono de llave

**Clave foránea (FK):** normalmente se indica con:
- La etiqueta "FK"
- Otro color o estilo

```
┌─────────────────────┐
│     ORDER           │
├─────────────────────┤
│ PK  order_id        │
│ FK  customer_id     │
│     order_date      │
│     total_amount    │
└─────────────────────┘
```

---

## Ejemplo: diagrama entidad-relación de una cafetería

Diseñemos una base de datos para nuestra cafetería:

```
┌─────────────┐          ┌─────────────┐
│   STORE     │──│─────○<│  EMPLOYEE   │
├─────────────┤          ├─────────────┤
│PK store_id  │          │PK emp_id    │
│  address    │          │  first_name │
│  city       │          │  last_name  │
│  phone      │          │FK store_id  │
└─────────────┘          │  hire_date  │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐
│  CATEGORY   │──│─────○<│  PRODUCT    │
├─────────────┤          ├─────────────┤
│PK cat_id    │          │PK product_id│
│  cat_name   │          │  name       │
│  description│          │  price      │
└─────────────┘          │FK cat_id    │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│  CUSTOMER   │──│─────○<│ TRANSACTION │>○─────│──│  EMPLOYEE   │
├─────────────┤          ├─────────────┤          └─────────────┘
│PK cust_id   │          │PK trans_id  │
│  name       │          │FK cust_id   │
│  email      │          │FK emp_id    │
│  loyalty_num│          │  trans_date │
└─────────────┘          │  total      │
                         └─────────────┘

┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│ TRANSACTION │──│─────○<│ TRANS_ITEM  │>○─────│──│  PRODUCT    │
└─────────────┘          ├─────────────┤          └─────────────┘
                         │FK trans_id  │
                         │FK product_id│
                         │  quantity   │
                         │  price      │
                         └─────────────┘
```

---

## Una nota sobre la tabla de unión anterior

`TRANS_ITEM` muestra dos claves foráneas, pero ninguna clave primaria. En la tabla real, el par `(trans_id, product_id)` debería ser la **clave primaria compuesta**, con ambas columnas `NOT NULL`. De lo contrario, el mismo producto puede aparecer dos veces en una transacción y los totales lo cuentan doble. En tus diagramas, marca las claves compuestas como `PK, FK`.

## Ejemplo resuelto: del diagrama entidad-relación a PostgreSQL

El Ejercicio 2 te pide dibujar un diagrama entidad-relación y traducirlo a un esquema de PostgreSQL. Este es el proceso con una parte de la biblioteca PLPL: las sucursales poseen ejemplares de títulos, y los títulos tienen autores.

**1. El diagrama entidad-relación**

```{mermaid}
erDiagram
    BRANCH ||--o{ ITEM : "posee"
    TITLE ||--|{ ITEM : "tiene ejemplares"
    TITLE ||--o{ TITLE_AUTHOR : ""
    AUTHOR ||--o{ TITLE_AUTHOR : ""
    BRANCH {
        int branch_id PK
        varchar name
        smallint public_computers
    }
    TITLE {
        int title_id PK
        varchar title
        varchar isbn13 UK
        smallint publication_year
    }
    ITEM {
        int item_id PK
        int title_id FK
        int branch_id FK
        varchar barcode UK
    }
    AUTHOR {
        int author_id PK
        varchar display_name
    }
    TITLE_AUTHOR {
        int title_id PK, FK
        int author_id PK, FK
        varchar role
    }
```

Lee las relaciones en voz alta para comprobarlas: *una sucursal posee cero o muchos ejemplares; cada ejemplar pertenece exactamente a una sucursal. Un título tiene uno o más ejemplares. Los títulos y los autores tienen una relación de muchos a muchos, que resuelve `TITLE_AUTHOR`.*

**2. Reglas de traducción**

| Diagrama entidad-relación | PostgreSQL |
|---|---|
| Entidad | `CREATE TABLE` |
| Atributo | Columna con un tipo de datos: los identificadores como los ISBN, `VARCHAR`; el dinero, `NUMERIC`; los momentos en el tiempo, `TIMESTAMPTZ` |
| Clave primaria | `GENERATED ALWAYS AS IDENTITY PRIMARY KEY` (sustituta) o una clave natural |
| Relación 1:N | Una columna de clave foránea en el lado de **muchos** |
| Participación obligatoria | `NOT NULL` en esa clave foránea |
| Relación M:N | Una tabla de unión con dos claves foráneas y una clave primaria compuesta |
| Atributo único | `UNIQUE` |

**3. El esquema**

```sql
CREATE SCHEMA IF NOT EXISTS erd_example;
SET search_path TO erd_example;

CREATE TABLE branch (
    branch_id         INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name              VARCHAR(80) NOT NULL UNIQUE,
    public_computers  SMALLINT    NOT NULL DEFAULT 0 CHECK (public_computers >= 0)
);

CREATE TABLE title (
    title_id          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title             VARCHAR(200) NOT NULL,
    isbn13            VARCHAR(13) UNIQUE,
    publication_year  SMALLINT
);

CREATE TABLE item (
    item_id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title_id   INTEGER NOT NULL REFERENCES title (title_id),    -- lado de muchos de una relación 1:N, obligatoria
    branch_id  INTEGER NOT NULL REFERENCES branch (branch_id),
    barcode    VARCHAR(14) NOT NULL UNIQUE
);

CREATE TABLE author (
    author_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    display_name  VARCHAR(120) NOT NULL
);

CREATE TABLE title_author (                                      -- resuelve la relación M:N
    title_id   INTEGER NOT NULL REFERENCES title (title_id),
    author_id  INTEGER NOT NULL REFERENCES author (author_id),
    role       VARCHAR(12) NOT NULL DEFAULT 'author',
    PRIMARY KEY (title_id, author_id, role)
);
```

Las tablas padre van primero, para que cada clave foránea tenga a qué hacer referencia. Compara esto con el [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql) completo de la PLPL.

**4. En tu informe**, explica cada decisión de diseño: por qué una relación es 1:N o M:N, por qué una clave foránea es o no es `NOT NULL` y por qué elegiste cada tipo de datos.

```{admonition} Datos y sociedad
:class: seealso
La cardinalidad es una afirmación sobre el mundo. `TITLE ||--|{ ITEM` dice que cada título tiene al menos un ejemplar, lo cual es cierto en una colección física, pero no en un catálogo que también incluye materiales pedidos o disponibles solo por préstamo interbibliotecario. `PATRON ||--|| HOME_BRANCH` dice que cada usuario pertenece exactamente a una sucursal, lo cual no se ajusta a alguien que trabaja cerca de Central y vive cerca de Southside. Haz el diagrama del mundo al que realmente atiendes.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Las herramientas de IA dibujan diagramas ER, a menudo como código Mermaid, que se ven terminados y profesionales.

**Lo que necesitas saber para revisarlas.** La cardinalidad y la participación. Un diagrama limpio puede afirmar algo falso sobre el mundo, y los errores de la IA se esconden en las marcas de pata de gallo.

**Pruébalo.** Pídele a una IA el diagrama de un pequeño sistema de inscripción a eventos. Lee en voz alta cada relación en ambas direcciones. ¿Cuál cambiarías? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Rob & Coronel, *Database Systems*, capítulo 4, "Entity Relationship (ER) Modeling" (en Canvas)
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), capítulo 6, "Database Design Using the E-R Model" (en Canvas)
- Watt, A. (2014). *Database design* (2.ª ed.), capítulo 8, "The Entity Relationship Data Model". [Gratis en línea](https://opentextbc.ca/dbdesign01/) (en inglés)

---

## Herramientas para crear diagramas entidad-relación

| Herramienta | Tipo | Notas |
|------|------|-------|
| **DBeaver** | Herramienta de bases de datos | Puede generarlos a partir de una base de datos existente |
| **draw.io** | Gratuita en línea | Buena para aprender |
| **Lucidchart** | En línea (freemium) | Calidad profesional |
| **MySQL Workbench** | Herramienta de bases de datos | Centrada en MySQL |
| **pgModeler** | PostgreSQL | De código abierto |
| **ERDPlus** | Gratuita en línea | Pensada para la educación |

---

## Buenas prácticas

1. **Usa nombres coherentes**
   - Nombres de entidades en singular (CUSTOMER, no CUSTOMERS)
   - Minúsculas con guiones bajos para los atributos
   - Nombres claros y descriptivos

2. **Muestra solo los atributos esenciales**
   - Incluye las claves primarias y foráneas
   - Los atributos clave del negocio
   - No lo satures con todas las columnas

3. **Organízalo de forma lógica**
   - Agrupa las entidades relacionadas
   - Reduce al mínimo las líneas que se cruzan
   - Que fluya de izquierda a derecha o de arriba hacia abajo

4. **Incluye una leyenda**
   - Explica la notación que usas
   - Anota cualquier convención

5. **Controla las versiones de tus diagramas**
   - Ponles fecha
   - Registra los cambios a lo largo del tiempo

---

## Del diagrama entidad-relación a las tablas

Cada entidad se convierte en una tabla:
1. Nombre de la entidad → nombre de la tabla
2. Atributos → columnas
3. Clave primaria → restricción PRIMARY KEY
4. Relaciones → restricciones FOREIGN KEY
5. Relaciones M:N → tablas de unión

---

## Resumen

- Los diagramas entidad-relación visualizan la estructura de una base de datos
- La notación de pata de gallo muestra la cardinalidad con claridad
- Las entidades se convierten en tablas; las relaciones, en claves foráneas
- Las relaciones de muchos a muchos necesitan tablas de unión
- Usa herramientas como DBeaver o draw.io

---

**Siguiente módulo:** [Normalización](../module04/overview.md)
