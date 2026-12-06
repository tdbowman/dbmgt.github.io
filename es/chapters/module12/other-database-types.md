# Más allá de un servidor y más allá de las tablas

El capítulo anterior presentó las cuatro familias de bases de datos NoSQL y el teorema CAP. Este capítulo examina dos piezas más del panorama:

1. **Las bases de datos distribuidas**: qué cambia cuando una base de datos se ejecuta en muchas máquinas.
2. **Las funciones no relacionales dentro de PostgreSQL**: documentos (`JSONB`), búsqueda de texto completo, consultas sobre grafos y búsqueda por similitud vectorial. No siempre necesitas un producto NoSQL aparte; muchas veces PostgreSQL puede hacer el trabajo.

```sql
SET search_path TO library;
```

## Parte 1: Bases de datos distribuidas

Hasta ahora, tu base de datos ha vivido en una sola computadora. Las organizaciones grandes (un consorcio nacional de bibliotecas, un banco, un servicio de streaming) superan la capacidad de una máquina, o no pueden permitirse que la falla de una máquina lo tire todo. Una **base de datos distribuida** guarda y procesa los datos en varias computadoras (**nodos**) que trabajan juntas y, para el usuario, parecen una sola base de datos.

### Replicación: copias de los mismos datos

La **replicación** mantiene copias de los datos en varios nodos.

- **Primaria–réplica** (líder–seguidora): todas las escrituras van a un nodo primario; las réplicas reciben una copia de cada cambio y atienden las lecturas. Si el primario falla, una réplica puede ascender. PostgreSQL lo admite de forma nativa con la *replicación en streaming*.
- **Por qué**: para sobrevivir a fallas del hardware (disponibilidad) y repartir el tráfico de lectura entre máquinas (escala).
- **El inconveniente**: las réplicas pueden ir atrasadas respecto del primario por milisegundos o más. Un usuario que hace una reserva y recarga la página de inmediato podría leer de una réplica que todavía no recibe la reserva. (PostgreSQL 19 agregó un comando `WAIT FOR LSN` para que una aplicación pueda esperar a que una réplica se ponga al día, lo que da consistencia de "leer tus propias escrituras").

### Sharding: dividir los datos

El **sharding** (particionamiento horizontal entre máquinas) reparte las filas entre los nodos: los usuarios de la A a la M en un servidor y de la N a la Z en otro, o cada sistema de bibliotecas de un consorcio en su propio servidor. Es la misma idea que el particionamiento de tablas que viste en [Ajuste del rendimiento](../module08/performance-tuning.md), pero entre computadoras.

- **Por qué**: ninguna máquina tiene que guardar ni procesar todos los datos.
- **El inconveniente**: las consultas que necesitan datos de varios *shards* son más lentas y complejas, y una transacción que cambia datos en dos *shards* necesita un protocolo de coordinación (como la *confirmación en dos fases*, *two-phase commit*) para seguir siendo atómica.

### Ventajas y desventajas

| Aspecto | Un servidor | Distribuida |
|---|---|---|
| Sencillez | Sencilla | Muchas piezas móviles |
| Sobrevive a la falla de una máquina | No (a menos que esté replicada) | Sí |
| Escala de lectura | Limitada | Agregar réplicas |
| Escala de escritura y almacenamiento | Limitada | Agregar *shards* |
| Consistencia | Fácil: una sola copia de la verdad | Hay que elegir entre consistencia y disponibilidad durante las fallas de red (CAP) |

La mayoría de los sistemas con los que trabajarás, incluida la mayoría de los sistemas de bibliotecas, funcionan sin problemas en un solo servidor PostgreSQL bien ajustado, con una réplica por seguridad. Recurre al sharding solo cuando hayas medido que lo necesitas.

## Parte 2: Documentos en PostgreSQL con `JSONB`

Las bases de datos de documentos como MongoDB guardan cada registro como un documento JSON autocontenido. El tipo `JSONB` de PostgreSQL te da la misma flexibilidad dentro de una base de datos relacional.

Los registros del catálogo encajan de forma natural. Cada formato tiene detalles distintos (un DVD tiene duración y clasificación, un audiolibro tiene narrador y duración, un punto de acceso Wi-Fi tiene una compañía telefónica), y los estándares bibliotecarios como MARC tienen cientos de campos opcionales. Construyamos una versión en documento de cada título:

```sql
CREATE TABLE catalog_records (
    title_id  INTEGER PRIMARY KEY REFERENCES titles(title_id),
    record    JSONB NOT NULL
);

INSERT INTO catalog_records
SELECT t.title_id,
       jsonb_build_object(
           'title',    t.title,
           'format',   t.format,
           'year',     t.publication_year,
           'language', t.language_code,
           'creators', COALESCE((SELECT jsonb_agg(jsonb_build_object('name', a.display_name, 'role', ta.role))
                                 FROM title_authors AS ta JOIN authors AS a ON a.author_id = ta.author_id
                                 WHERE ta.title_id = t.title_id), '[]'::jsonb),
           'subjects', COALESCE((SELECT jsonb_agg(s.heading)
                                 FROM title_subjects AS ts JOIN subjects AS s ON s.subject_id = ts.subject_id
                                 WHERE ts.title_id = t.title_id), '[]'::jsonb)
       )
FROM titles AS t;
-- COALESCE(..., '[]') les da a los títulos sin creadores (como los puntos de acceso) un arreglo
-- vacío en lugar de un null de JSON, para que las funciones de arreglos de abajo funcionen en todas las filas.

SELECT jsonb_pretty(record)
FROM catalog_records
WHERE record ->> 'language' = 'spa'
LIMIT 1;
```

```json
{
    "year": 1976,
    "title": "The Small Bridge",
    "format": "ebook",
    "creators": [ { "name": "Zainab Ramírez-Flores", "role": "author" } ],
    "language": "spa",
    "subjects": [ "Chicago (Ill.)", "Spanish language materials" ]
}
```

### Consultar JSONB

| Operador | Significado | Ejemplo |
|---|---|---|
| `->` | Obtiene un campo como JSON | `record -> 'creators'` |
| `->>` | Obtiene un campo como texto | `record ->> 'title'` |
| `@>` | Contiene | `record @> '{"format": "dvd"}'` |
| `jsonb_array_elements()` | Convierte un arreglo JSON en filas | ver abajo |

```sql
-- Títulos con la materia "Immigration"; un índice GIN hace rápido a @>
CREATE INDEX ON catalog_records USING gin (record jsonb_path_ops);

SELECT record ->> 'title' AS title
FROM catalog_records
WHERE record @> '{"subjects": ["Immigration"]}';

-- Todos los traductores, una fila por creador
SELECT record ->> 'title' AS title,
       c ->> 'name'       AS translator
FROM catalog_records,
     jsonb_array_elements(record -> 'creators') AS c
WHERE c ->> 'role' = 'translator';
```

### Cuándo usar JSONB y cuándo no

Usa `JSONB` para los datos cuya forma varía o que casi siempre guardas y devuelves completos: registros de metadatos, configuraciones, respuestas de API web. No lo uses para evitar diseñar un esquema. Si vas a combinar por un valor, necesitas una clave foránea hacia él o una restricción sobre él, ese valor debe estar en una columna de verdad. Un buen patrón es el híbrido: columnas normales para lo que consultas y restringes, más una columna `JSONB` para todo lo demás.

## Búsqueda de texto completo

Las bibliotecas se dedican a la búsqueda. `LIKE '%garden%'` encuentra las letras "garden", pero no encuentra "gardening" ni "gardens", no puede clasificar los resultados y no puede usar un índice común. PostgreSQL tiene **búsqueda de texto completo** integrada:

- `to_tsvector()` convierte un texto en una lista de palabras normalizadas (**lexemas**), sin las palabras comunes y sin las terminaciones: "The Gardening Seasons" se convierte en `'garden':2 'season':3`.
- `websearch_to_tsquery()` convierte lo que escribe un usuario en una consulta de búsqueda, con una sintaxis parecida a la de Google (`"frase exacta"`, `-excluir`, `or`).
- `@@` significa "coincide", y `ts_rank()` califica qué tan bien coincide.

```sql
-- Una columna generada mantiene actualizado automáticamente el documento de búsqueda
ALTER TABLE titles
    ADD COLUMN search_doc tsvector
    GENERATED ALWAYS AS (to_tsvector('english', title)) STORED;

CREATE INDEX idx_titles_search ON titles USING gin (search_doc);

SELECT title, ts_rank(search_doc, q) AS rank
FROM titles, websearch_to_tsquery('english', 'gardens history') AS q
WHERE search_doc @@ q
ORDER BY rank DESC
LIMIT 10;
```

La búsqueda de "gardens history" encuentra *Gardening: A History*, aunque ninguna de las dos palabras aparece exactamente como se escribió.

```{admonition} Datos y sociedad
:class: seealso
Fíjate en el `'english'` de cada llamada. Las reglas para quitar terminaciones dependen del idioma, así que un título en español buscado con reglas del inglés da malos resultados. Cerca del 13% de los títulos de la PLPL están en español. Un catálogo que busca todo con reglas del inglés atiende peor, sin que nadie lo note, a los usuarios hispanohablantes. PostgreSQL tiene una configuración `'spanish'`; ¿cómo elegirías la correcta para cada título?
```

## Consultas sobre grafos con CTE recursivas

Las bases de datos de grafos se especializan en seguir relaciones: amigos de amigos, cadenas de citas, "los usuarios que tomaron prestado esto también tomaron prestado". PostgreSQL puede seguir relaciones con una **expresión de tabla común recursiva** (`WITH RECURSIVE`), que sigue combinando un resultado consigo mismo hasta que ya no encuentra nada nuevo.

Esta es una red de coautoría: dos autores están conectados si escribieron un título juntos. Empezando por el autor 1, ¿a cuántos autores podemos llegar en uno, dos o tres pasos?

```sql
WITH RECURSIVE
coauthors AS (            -- las aristas del grafo
    SELECT DISTINCT a1.author_id AS a, a2.author_id AS b
    FROM title_authors AS a1
    JOIN title_authors AS a2
      ON a1.title_id = a2.title_id AND a1.author_id <> a2.author_id
),
reach (author_id, depth, path) AS (
    SELECT 1, 0, ARRAY[1]                       -- inicio: el autor 1
    UNION ALL
    SELECT c.b, r.depth + 1, r.path || c.b      -- paso: seguir una arista más
    FROM reach AS r
    JOIN coauthors AS c ON c.a = r.author_id
    WHERE r.depth < 3
      AND NOT c.b = ANY (r.path)                -- no dar vueltas en círculo
)
SELECT depth, count(DISTINCT author_id) AS authors
FROM reach
GROUP BY depth
ORDER BY depth;
```

| depth | authors |
|---:|---:|
| 0 | 1 |
| 1 | 3 |
| 2 | 7 |
| 3 | 14 |

El estándar SQL ya incluye un lenguaje de consulta de grafos dedicado (SQL/PGQ). Se agregó a PostgreSQL 19 durante las pruebas, pero se retiró antes de la versión final; puede volver en PostgreSQL 20. Mientras tanto, las herramientas son las CTE recursivas o una base de datos de grafos dedicada, como Neo4j.

## Bases de datos vectoriales y búsqueda con IA

Las aplicaciones de IA, como los chatbots que responden preguntas a partir de los documentos de una biblioteca, necesitan encontrar texto por su **significado**, no por coincidencia de palabras. La técnica:

1. Un modelo de IA convierte cada fragmento de texto en un ***embedding***: una lista de varios cientos de números (un *vector*) que representa su significado. Los textos con significados parecidos obtienen vectores que apuntan en direcciones parecidas.
2. Los vectores se guardan en una base de datos.
3. La pregunta del usuario también se convierte en un vector, y la base de datos encuentra los vectores guardados **más cercanos** a él.

Una **base de datos vectorial** está optimizada para el paso 3: la búsqueda de los vecinos más cercanos entre millones de vectores. Existen productos dedicados (Pinecone, Weaviate, Milvus, Qdrant), pero muchas veces la opción más común es una extensión de una base de datos que ya tienes: **pgvector** para PostgreSQL.

```sql
-- Requiere la extensión pgvector (no se instala por defecto; consulta su documentación)
CREATE EXTENSION vector;

CREATE TABLE title_embeddings (
    title_id   INTEGER PRIMARY KEY REFERENCES titles(title_id),
    embedding  vector(384)               -- 384 números por título, de un modelo de embeddings
);

-- Un índice aproximado de vecinos más cercanos
CREATE INDEX ON title_embeddings USING hnsw (embedding vector_cosine_ops);

-- Los 5 títulos más cercanos en significado a un vector de consulta ($1, calculado con el mismo modelo)
SELECT t.title
FROM title_embeddings AS e
JOIN titles AS t ON t.title_id = e.title_id
ORDER BY e.embedding <=> $1              -- <=> es la distancia coseno
LIMIT 5;
```

Esta es la mitad de "recuperación" de la **generación aumentada por recuperación (RAG)**: encontrar los pasajes más relevantes y luego dárselos a un modelo de lenguaje para que escriba una respuesta a partir de ellos.

```{admonition} Datos y sociedad
:class: seealso
Los modelos de embeddings aprenden de enormes cantidades de texto de la web y trasladan los sesgos de ese texto a lo que cuenta como "parecido". Una búsqueda semántica en el catálogo podría colocar los libros sobre una comunidad más cerca de "crimen" o "pobreza" que los libros sobre otra. Si una biblioteca implementa búsqueda con IA, alguien tiene que comprobar qué materiales aparecen para qué preguntas, y ese alguien podrías ser tú. El módulo 13 retoma este tema.
```

## Elegir la herramienta adecuada

| Necesitas... | Considera |
|---|---|
| Datos estructurados, integridad, transacciones | Relacional (PostgreSQL) |
| Registros cuya forma varía | Columnas `JSONB`, o una base de datos de documentos a muy gran escala |
| Buscar texto por palabras | La búsqueda de texto completo de PostgreSQL, o un motor de búsqueda como Elasticsearch/OpenSearch |
| Seguir relaciones a muchos pasos de distancia | CTE recursivas, o una base de datos de grafos |
| Buscar por significado (IA) | pgvector, o una base de datos vectorial dedicada |
| Consultas analíticas enormes sobre el historial | Un almacén de datos (siguiente capítulo) |
| Más tráfico del que puede atender un servidor | Replicación y, después, sharding |

## Práctica

1. Agrega un campo `"runtime_minutes"` al registro JSONB de cada DVD (usa cualquier valor). Escribe una consulta que devuelva los DVD de más de 120 minutos.
2. Busca "bridge" en el catálogo con la búsqueda de texto completo y con `ILIKE '%bridge%'`. Compara los resultados y los tiempos de `EXPLAIN ANALYZE`.
3. Con una CTE recursiva, encuentra el camino de coautoría más corto entre dos autores que elijas.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Aquí la IA y las bases de datos se encuentran directamente: los *embeddings*, la búsqueda vectorial y la generación aumentada por recuperación (RAG) son la forma en que los chatbots responden a partir de los documentos de una organización.

**Lo que necesitas saber para revisarlas.** Una respuesta de IA es tan buena como la base de datos que la respalda. Si los documentos están desactualizados o faltan, el chatbot se equivocará con total seguridad.

**Pruébalo.** Elige una pregunta que podría recibir el chatbot de una biblioteca. ¿Qué tablas, documentos o vectores necesitaría para responder bien, y quién los mantiene al día? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Documentación de PostgreSQL: [JSON Types](https://www.postgresql.org/docs/current/datatype-json.html), [Full Text Search](https://www.postgresql.org/docs/current/textsearch.html), [WITH Queries (recursive)](https://www.postgresql.org/docs/current/queries-with.html) (en inglés)
- pgvector: [github.com/pgvector/pgvector](https://github.com/pgvector/pgvector)
- Microsoft. (2024). *What is a vector database?* [learn.microsoft.com](https://learn.microsoft.com/en-us/semantic-kernel/memories/vector-db)
- Rob & Coronel, *Database Systems*, capítulo 12 (Distributed Database Management Systems) y capítulo 14 (Big Data and NoSQL) (en Canvas)
- Garcia-Molina, Ullman y Widom, *Database Systems: The Complete Book*, capítulo 20 (Parallel and Distributed Databases) (en Canvas)
