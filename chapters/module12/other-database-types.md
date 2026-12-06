# Beyond One Server and Beyond Tables

The previous chapter introduced the four families of NoSQL databases and the CAP theorem. This chapter looks at two more pieces of the landscape:

1. **Distributed databases**: what changes when one database runs on many machines.
2. **Non-relational features inside PostgreSQL**: documents (`JSONB`), full-text search, graph queries, and vector similarity search. You don't always need a separate NoSQL product; often PostgreSQL can do the job.

```sql
SET search_path TO library;
```

## Part 1: Distributed databases

So far, your database has lived on one computer. Large organizations (a national library consortium, a bank, a streaming service) outgrow one machine, or can't afford for one machine's failure to take everything down. A **distributed database** stores and processes data across several computers (**nodes**) that work together and look like one database to the user.

### Replication: copies of the same data

**Replication** keeps copies of the data on several nodes.

- **Primary–replica** (leader–follower): all writes go to one primary; replicas receive a copy of every change and handle reads. If the primary fails, a replica can be promoted. PostgreSQL supports this natively with *streaming replication*.
- **Why**: survive hardware failure (availability), and spread read traffic across machines (scale).
- **The catch**: replicas can lag behind the primary by milliseconds or more. A patron who places a hold and immediately refreshes the page might read from a replica that hasn't received the hold yet. (PostgreSQL 19 added a `WAIT FOR LSN` command so an application can wait until a replica has caught up, giving "read-your-writes" consistency.)

### Sharding: splitting the data

**Sharding** (horizontal partitioning across machines) splits rows among nodes: patrons A–M on one server, N–Z on another, or each library system in a consortium on its own server. It's the same idea as the table partitioning you saw in [Performance Tuning](../module08/performance-tuning.md), but across computers.

- **Why**: no single machine has to hold or process all the data.
- **The catch**: queries that need data from several shards are slower and more complex, and a transaction that changes data on two shards needs a coordination protocol (such as *two-phase commit*) to stay atomic.

### Trade-offs

| Concern | One server | Distributed |
|---|---|---|
| Simplicity | Simple | Many moving parts |
| Survives a machine failure | No (unless replicated) | Yes |
| Scale for reads | Limited | Add replicas |
| Scale for writes and storage | Limited | Add shards |
| Consistency | Easy: one copy of the truth | Must choose between consistency and availability during network failures (CAP) |

Most systems you'll work with, including most library systems, run comfortably on one well-tuned PostgreSQL server with a replica for safety. Reach for sharding only when you've measured that you need it.

## Part 2: Documents in PostgreSQL with `JSONB`

Document databases like MongoDB store each record as a self-contained JSON document. PostgreSQL's `JSONB` type gives you the same flexibility inside a relational database.

Catalog records are a natural fit. Different formats carry different details (a DVD has a runtime and a rating, an audiobook has a narrator and a length, a hotspot has a carrier), and library standards like MARC have hundreds of optional fields. Let's build a document version of each title:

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
-- COALESCE(..., '[]') gives titles with no creators (like hotspots) an empty
-- array instead of JSON null, so the array functions below work on every row.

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

### Querying JSONB

| Operator | Meaning | Example |
|---|---|---|
| `->` | Get a field as JSON | `record -> 'creators'` |
| `->>` | Get a field as text | `record ->> 'title'` |
| `@>` | Contains | `record @> '{"format": "dvd"}'` |
| `jsonb_array_elements()` | Turn a JSON array into rows | see below |

```sql
-- Titles with the subject "Immigration"; a GIN index makes @> fast
CREATE INDEX ON catalog_records USING gin (record jsonb_path_ops);

SELECT record ->> 'title' AS title
FROM catalog_records
WHERE record @> '{"subjects": ["Immigration"]}';

-- Every translator, one row per creator
SELECT record ->> 'title' AS title,
       c ->> 'name'       AS translator
FROM catalog_records,
     jsonb_array_elements(record -> 'creators') AS c
WHERE c ->> 'role' = 'translator';
```

### When to use JSONB, and when not to

Use `JSONB` for data whose shape varies or that you mostly store and return whole: metadata records, settings, responses from web APIs. Don't use it to avoid designing a schema. If you'll join on a value, need a foreign key to it, or need a constraint on it, it belongs in a real column. A good pattern is a hybrid: normal columns for what you query and constrain, plus a `JSONB` column for everything else.

## Full-text search

Libraries are in the search business. `LIKE '%garden%'` finds the letters "garden," but it misses "gardening" and "gardens," can't rank results, and can't use an ordinary index. PostgreSQL has built-in **full-text search**:

- `to_tsvector()` turns text into a list of normalized words (**lexemes**), with common words removed and endings stripped: "The Gardening Seasons" becomes `'garden':2 'season':3`.
- `websearch_to_tsquery()` turns what a user types into a search query, with Google-like syntax (`"exact phrase"`, `-exclude`, `or`).
- `@@` means "matches", and `ts_rank()` scores how well it matches.

```sql
-- A generated column keeps the search document up to date automatically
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

The search for "gardens history" finds *Gardening: A History* even though neither word appears exactly as typed.

```{admonition} Data & Society
:class: seealso
Notice `'english'` in every call. Stemming rules are language-specific, so a Spanish title searched with English rules gets poor results. About 13% of PLPL's titles are in Spanish. A catalog that searches everything with English rules quietly serves Spanish-speaking patrons worse. PostgreSQL has a `'spanish'` configuration; how would you choose the right one for each title?
```

## Graph queries with recursive CTEs

Graph databases specialize in following relationships: friends of friends, citation chains, "patrons who borrowed this also borrowed." PostgreSQL can follow relationships with a **recursive common table expression** (`WITH RECURSIVE`), which keeps joining a result to itself until nothing new is found.

Here's a co-authorship network: two authors are connected if they wrote a title together. Starting from author 1, how many authors can we reach in one, two, or three steps?

```sql
WITH RECURSIVE
coauthors AS (            -- the edges of the graph
    SELECT DISTINCT a1.author_id AS a, a2.author_id AS b
    FROM title_authors AS a1
    JOIN title_authors AS a2
      ON a1.title_id = a2.title_id AND a1.author_id <> a2.author_id
),
reach (author_id, depth, path) AS (
    SELECT 1, 0, ARRAY[1]                       -- start: author 1
    UNION ALL
    SELECT c.b, r.depth + 1, r.path || c.b      -- step: follow one more edge
    FROM reach AS r
    JOIN coauthors AS c ON c.a = r.author_id
    WHERE r.depth < 3
      AND NOT c.b = ANY (r.path)                -- don't walk in circles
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

The SQL standard now includes a dedicated graph query language (SQL/PGQ). It was added to PostgreSQL 19 during testing, but removed before the final release; it may return in PostgreSQL 20. Until then, recursive CTEs, or a dedicated graph database such as Neo4j, are the tools.

## Vector databases and AI search

AI applications such as chatbots that answer questions from a library's own documents need to find text by **meaning**, not by matching words. The technique:

1. An AI model turns each piece of text into an **embedding**: a list of several hundred numbers (a *vector*) that represents its meaning. Texts with similar meanings get vectors that point in similar directions.
2. The vectors are stored in a database.
3. A user's question is turned into a vector too, and the database finds the stored vectors **closest** to it.

A **vector database** is optimized for step 3: nearest-neighbor search over millions of vectors. Dedicated products exist (Pinecone, Weaviate, Milvus, Qdrant), but the most common choice is often an extension to a database you already have: **pgvector** for PostgreSQL.

```sql
-- Requires the pgvector extension (not installed by default; see its documentation)
CREATE EXTENSION vector;

CREATE TABLE title_embeddings (
    title_id   INTEGER PRIMARY KEY REFERENCES titles(title_id),
    embedding  vector(384)               -- 384 numbers per title, from an embedding model
);

-- An approximate nearest-neighbor index
CREATE INDEX ON title_embeddings USING hnsw (embedding vector_cosine_ops);

-- The 5 titles closest in meaning to a query vector ($1, computed by the same model)
SELECT t.title
FROM title_embeddings AS e
JOIN titles AS t ON t.title_id = e.title_id
ORDER BY e.embedding <=> $1              -- <=> is cosine distance
LIMIT 5;
```

This is the "retrieval" half of **retrieval-augmented generation (RAG)**: find the most relevant passages, then give them to a language model to write an answer from.

```{admonition} Data & Society
:class: seealso
Embedding models learn from huge amounts of web text, and they carry that text's biases into what counts as "similar." A semantic catalog search might place books about one community closer to "crime" or "poverty" than books about another. If a library deploys AI search, someone has to test whose materials surface for which questions, and that someone could be you. Module 13 takes this up.
```

## Choosing the right tool

| You need... | Consider |
|---|---|
| Structured data, integrity, transactions | Relational (PostgreSQL) |
| Records whose shape varies | `JSONB` columns, or a document database at very large scale |
| Searching text by words | PostgreSQL full-text search, or a search engine such as Elasticsearch/OpenSearch |
| Following relationships many steps deep | Recursive CTEs, or a graph database |
| Searching by meaning (AI) | pgvector, or a dedicated vector database |
| Huge analytical queries over history | A data warehouse (next chapter) |
| More traffic than one server can handle | Replication, then sharding |

## Practice

1. Add a `"runtime_minutes"` field to the JSONB record of every DVD (use any value). Write a query that returns DVDs longer than 120 minutes.
2. Search the catalog for "bridge" with full-text search and with `ILIKE '%bridge%'`. Compare the results and the `EXPLAIN ANALYZE` timings.
3. Using a recursive CTE, find the shortest co-authorship path between two authors of your choice.

```{admonition} AI check
:class: tip
**What AI tools do here.** This is where AI and databases meet directly: embeddings, vector search, and retrieval-augmented generation (RAG) are how chatbots answer from an organization's own documents.

**What you need to know to check them.** An AI answer is only as good as the database behind it. If the documents are out of date or missing, the chatbot will be confidently wrong.

**Try it.** Pick one question a library chatbot might get. Which tables, documents, or vectors would it need to answer correctly, and who keeps them accurate? (Not for graded work; see the course's AI Use Policy.)
```

## Optional Readings

- PostgreSQL Documentation: [JSON Types](https://www.postgresql.org/docs/current/datatype-json.html), [Full Text Search](https://www.postgresql.org/docs/current/textsearch.html), [WITH Queries (recursive)](https://www.postgresql.org/docs/current/queries-with.html)
- pgvector: [github.com/pgvector/pgvector](https://github.com/pgvector/pgvector)
- Microsoft. (2024). *What is a vector database?* [learn.microsoft.com](https://learn.microsoft.com/en-us/semantic-kernel/memories/vector-db)
- Rob & Coronel, *Database Systems*, Chapter 12 (Distributed Database Management Systems) and Chapter 14 (Big Data and NoSQL) (on Canvas)
- Garcia-Molina, Ullman, & Widom, *Database Systems: The Complete Book*, Chapter 20 (Parallel and Distributed Databases) (on Canvas)
