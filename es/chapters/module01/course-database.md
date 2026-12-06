# La base de datos del curso: Biblioteca Pública Prairie Lakes

La mayoría de los ejemplos de este libro usan una sola base de datos: la de la **Biblioteca Pública Prairie Lakes (PLPL)**, un sistema de bibliotecas ficticio con seis sucursales que atienden a ocho barrios. Usar una sola base de datos todo el semestre significa que no tienes que aprender un conjunto de datos nuevo cada semana y puedes concentrarte en las ideas. Para el módulo 13 conocerás tan bien los datos de esta biblioteca que podrás hacer preguntas difíciles sobre a quién atiende bien y a quién no.

```{note}
La PLPL es ficticia y sus datos son sintéticos: ninguna persona real aparece en ellos. Pero los patrones de los datos se inspiran en situaciones que han vivido sistemas de bibliotecas reales, y algunos están ahí a propósito para que los encuentres.
```

## Qué contiene

| Tabla | Filas | Qué es una fila |
|---|---:|---|
| `neighborhoods` | 8 | Un barrio al que atiende la biblioteca, con el ingreso mediano de sus hogares y el porcentaje de hogares sin internet en casa |
| `branches` | 6 | Un edificio de la biblioteca (una sucursal) |
| `patrons` | 4,000 | Una persona con tarjeta de la biblioteca (un usuario) |
| `titles` | 900 | Una obra: un libro, libro electrónico, audiolibro, DVD o punto de acceso Wi-Fi portátil |
| `authors` | 520 | Un creador (autor, editor, traductor, narrador...) |
| `title_authors` | 1,280 | Vincula títulos con autores (muchos a muchos) |
| `subjects` | 30 | Un encabezamiento de materia |
| `title_subjects` | 2,091 | Vincula títulos con materias (muchos a muchos) |
| `items` | 2,220 | Un ejemplar físico o con licencia de un título, propiedad de una sucursal |
| `loans` | 64,000 | Un préstamo de un ejemplar a un usuario |
| `holds` | 7,000 | La solicitud de un usuario para tomar en préstamo un título cuando haya un ejemplar libre (una reserva) |
| `fines` | 3,179 | Una multa por retraso (la PLPL eliminó las multas el 1 de julio de 2025) |
| `programs` | 510 | Un evento de la biblioteca: hora del cuento, inglés como segundo idioma, ayuda para buscar empleo... |
| `computer_sessions` | 44,491 | Una sesión en una computadora pública |

Los datos de actividad van de enero de 2024 a noviembre de 2026.

Así se relacionan las tablas principales. No te preocupes si la notación es nueva; aprenderás a leer y dibujar diagramas como este en el [módulo 3](../module03/er-diagrams.md).

```{mermaid}
erDiagram
    NEIGHBORHOODS ||--o{ BRANCHES : "tiene"
    NEIGHBORHOODS ||--o{ PATRONS : "es hogar de"
    BRANCHES ||--o{ PATRONS : "es sucursal principal de"
    BRANCHES ||--o{ ITEMS : "posee"
    TITLES ||--o{ ITEMS : "tiene ejemplares"
    TITLES ||--o{ TITLE_AUTHORS : ""
    AUTHORS ||--o{ TITLE_AUTHORS : ""
    TITLES ||--o{ TITLE_SUBJECTS : ""
    SUBJECTS ||--o{ TITLE_SUBJECTS : ""
    ITEMS ||--o{ LOANS : "se presta en"
    PATRONS ||--o{ LOANS : "toma en préstamo"
    LOANS ||--o{ FINES : "puede generar"
    PATRONS ||--o{ HOLDS : "hace"
    TITLES ||--o{ HOLDS : "se solicita en"
    BRANCHES ||--o{ PROGRAMS : "organiza"
    BRANCHES ||--o{ COMPUTER_SESSIONS : "ofrece"
    PATRONS |o--o{ COMPUTER_SESSIONS : "usa"
```

## Cómo cargarla

Todas las tablas están en un **esquema** (una carpeta con nombre dentro de una base de datos) llamado `library`. Necesitas un solo archivo:

- **[`library_db.sql`](https://github.com/tdbowman/dbmgt.github.io/raw/main/data/library/library_db.sql)** (unos 10 MB): crea el esquema y todas las tablas, y luego carga los datos.

Si quieres leer las definiciones de las tablas sin desplazarte por todos los datos, abre [`schema.sql`](https://github.com/tdbowman/dbmgt.github.io/blob/main/data/library/schema.sql). Cada tabla también está disponible como archivo CSV en [`data/library/csv`](https://github.com/tdbowman/dbmgt.github.io/tree/main/data/library/csv) para practicar importaciones.

### En DBeaver

1. Crea una base de datos llamada `library_db` (clic derecho en **Databases → Create New Database**) si no lo hiciste en el capítulo anterior.
2. Selecciona `library_db` y luego **File → Open File...** y elige `library_db.sql`.
3. Haz clic en **Execute SQL Script** (el botón con una hoja y una flecha verde, o **Alt+X**). No uses **Execute SQL Statement** (Ctrl+Enter); ese solo ejecuta la sentencia donde está el cursor.
4. Cuando termine, haz clic derecho en `library_db` y elige **Refresh**. Deberías ver un esquema `library` con 14 tablas.

### En psql

```bash
psql -U postgres -d library_db -f library_db.sql
```

### Comprobar que funcionó

```sql
SET search_path TO library;

SELECT count(*) FROM loans;   -- debería ser 64000
```

```{tip}
`SET search_path TO library;` le indica a PostgreSQL que busque primero en el esquema `library`, para que puedas escribir `loans` en lugar de `library.loans`. Dura hasta que te desconectes. En DBeaver, en cambio, puedes elegir el esquema `library` en la lista desplegable de la barra de herramientas del editor SQL.
```

Ejecutar el archivo otra vez no causa problemas: empieza con `DROP SCHEMA IF EXISTS library CASCADE`, que borra la copia anterior y la reconstruye. Eso también significa que **cualquier cambio que hayas hecho en las tablas de `library` se pierde al volver a cargarla**. Cuando un ejercicio te pida modificar cosas, trabaja en tu propio esquema o base de datos.

## Un primer vistazo

Prueba estas consultas ahora. En los módulos 5 y 7 aprenderás exactamente cómo funcionan; por ahora, solo léelas, ejecútalas y fíjate en lo parecido que es SQL al inglés.

```sql
-- ¿Qué sucursales hay y cuántas computadoras públicas tiene cada una?
SELECT name, public_computers
FROM branches
ORDER BY public_computers DESC;
```

```sql
-- ¿Cuántos ejemplares tiene cada sucursal?
SELECT b.name, count(*) AS items
FROM items AS i
JOIN branches AS b ON b.branch_id = i.branch_id
GROUP BY b.name
ORDER BY items DESC;
```

```sql
-- ¿Cuántos barrios no tienen ninguna sucursal?
SELECT n.name
FROM neighborhoods AS n
WHERE NOT EXISTS (SELECT 1 FROM branches AS b WHERE b.neighborhood_id = n.neighborhood_id);
```

```{admonition} Datos y sociedad
:class: seealso
Compara los resultados de la segunda consulta con el ingreso y el acceso a internet de cada barrio (`SELECT * FROM neighborhoods;`). ¿La colección está repartida de manera equitativa en la ciudad? Guarda esa pregunta. Para el módulo 7 tendrás el SQL necesario para responderla bien, y la retomaremos en el módulo 13.
```

## Decisiones de diseño que ya puedes ver

El esquema toma algunas decisiones a propósito, y los capítulos siguientes las explican:

- **Los números de teléfono, los códigos postales, los ISBN y los números de tarjeta son texto (`VARCHAR`), no números.** Son identificadores, no cantidades. Nunca sumas dos números de teléfono, y un código postal como `02134` perdería su cero inicial si se guardara como entero. (Módulo 2)
- **Los ID usan `GENERATED ALWAYS AS IDENTITY`**, el reemplazo moderno de `SERIAL`. (Módulo 6)
- **Los títulos y los ejemplares son tablas separadas.** Un título es la obra; un ejemplar es una copia en un estante. Un título, muchos ejemplares. (Módulos 3 y 4)
- **Los autores y los títulos se vinculan mediante una tabla de unión**, `title_authors`, porque un título puede tener varios autores y un autor puede escribir muchos títulos. (Módulo 3)
- **Los usuarios tienen `given_name`, `family_name` y un `display_name` obligatorio**, y los dos primeros pueden estar vacíos. No todos los nombres siguen el formato "nombre, apellido". (Módulo 13)
- **La biblioteca no registra el género ni la raza de sus usuarios.** Lo que un sistema *no* recoge también es una decisión de diseño. (Módulo 13)

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Una IA solo puede escribir SQL para la base de datos de PLPL si se la describes, y adivinará con gusto las tablas que no mencionaste.

**Lo que necesitas saber para revisarlas.** El esquema: qué tablas existen, cómo se conectan y qué significa cada columna. Describirlo bien *es* saber de bases de datos.

**Pruébalo.** Escribe una instrucción (*prompt*) que describa `loans`, `items` y `titles` lo bastante bien como para que una IA escriba una consulta correcta de "títulos más prestados". Fíjate en cuánto tuviste que entender para escribirla. Nunca pegues datos de usuarios en una instrucción. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

