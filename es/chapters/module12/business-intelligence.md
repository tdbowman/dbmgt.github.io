# Inteligencia de negocios y almacenes de datos

## ¿Qué es la inteligencia de negocios?

La **inteligencia de negocios** (*business intelligence*, BI) es la práctica de convertir los datos de una organización en información con la que las personas puedan actuar: informes, tableros y análisis que responden preguntas como *¿Está creciendo la circulación? ¿Qué sucursales necesitan más computadoras? ¿Eliminar las multas hizo que volvieran los usuarios?*

"Negocios" es un término histórico. Las bibliotecas, los hospitales, las escuelas y los gobiernos también hacen BI; las bibliotecas a menudo lo llaman *evaluación* o *toma de decisiones basada en datos*.

## OLTP frente a OLAP

La base de datos de la PLPL que has usado todo el semestre está hecha para **operar** la biblioteca: registrar cada préstamo, devolución y reserva en el momento en que ocurren. Los informes tienen necesidades distintas.

| | **OLTP** (procesamiento de transacciones en línea) | **OLAP** (procesamiento analítico en línea) |
|---|---|---|
| Propósito | Operar el día a día | Analizar e informar |
| Consulta típica | "Prestar el ejemplar 12 al usuario 42" | "Préstamos por sucursal y por trimestre, 2024–2026" |
| Filas que toca | Unas cuantas, por clave | Millones, recorridas y resumidas |
| Escrituras | Constantes y pequeñas | Cargas masivas periódicas |
| Diseño | Normalizado (3FN): sin redundancia | Desnormalizado (esquema en estrella): rápido de resumir |
| Usuarios | Personal, usuarios, aplicaciones | Analistas, gerentes, consejos directivos |
| Ejemplo | El esquema `library` | Un almacén de datos |

Ejecutar informes pesados directamente sobre la base de datos OLTP hace más lento el trabajo de quienes prestan libros. Por eso las organizaciones copian los datos en un **almacén de datos** (*data warehouse*) aparte, diseñado para el análisis.

## Almacenes de datos

Un **almacén de datos** es una base de datos hecha para el análisis. Es:

- **integrado**: combina datos de muchas fuentes (el catálogo, el sistema de reserva de computadoras, los contadores de las puertas, las inscripciones a programas) en un solo lugar, con nombres y códigos coherentes;
- **histórico**: conserva años de historia, incluso después de que el sistema operativo haya seguido adelante o borrado los detalles;
- **orientado a temas**: se organiza en torno a temas como *circulación* o *programas*, no en torno a aplicaciones;
- **de lectura casi siempre**: se carga por lotes y luego se consulta.

Un **lago de datos** (*data lake*) es un pariente menos estructurado: archivos crudos de todo tipo (CSV, JSON, registros, imágenes) guardados a bajo costo para estructurarlos después. Muchas organizaciones usan ambos.

## ETL: extraer, transformar, cargar

Los datos pasan de los sistemas operativos al almacén mediante un proceso **ETL** (*Extract, Transform, Load*):

1. **Extraer**: leer los datos de sus fuentes.
2. **Transformar**: limpiarlos, hacer coherentes los códigos, combinarlos y reorganizarlos, calcular valores como "días en préstamo". Las técnicas de [Cargar, limpiar y exportar datos](../module04/loading-data.md) son técnicas de ETL.
3. **Cargar**: insertarlos en el almacén, normalmente según un calendario (cada noche, cada hora).

Los almacenes modernos en la nube a menudo hacen **ELT**: primero cargan los datos crudos y luego los transforman dentro del almacén con SQL.

## Modelado dimensional: el esquema en estrella

Los almacenes suelen organizarse como un **esquema en estrella** (*star schema*):

- Una **tabla de hechos** en el centro registra eventos o mediciones: una fila por préstamo, con **medidas** numéricas (días en préstamo, renovaciones) y claves foráneas hacia las dimensiones.
- Las **tablas de dimensiones** a su alrededor describen el contexto: *cuándo* (fecha), *dónde* (sucursal), *qué* (título). Están desnormalizadas a propósito: la fila de una sucursal incluye el nombre y el ingreso de su barrio, para que los informes no necesiten combinaciones adicionales.

```{mermaid}
erDiagram
    DIM_DATE   ||--o{ FACT_LOANS : "cuándo"
    DIM_BRANCH ||--o{ FACT_LOANS : "dónde"
    DIM_TITLE  ||--o{ FACT_LOANS : "qué"
    FACT_LOANS {
        int loan_id
        int date_key
        int branch_key
        int title_key
        int loan_days
        bool returned_late
        int renewals
    }
```

Un **esquema en copo de nieve** (*snowflake*) normaliza las dimensiones (p. ej., una tabla `dim_neighborhood` aparte). Ahorra un poco de espacio, pero necesita más combinaciones; los esquemas en estrella son más comunes.

## Construir un pequeño almacén a partir de la PLPL

Construyamos un esquema en estrella en un nuevo esquema `warehouse`, llenándolo desde `library` con `INSERT ... SELECT` (un pequeño trabajo de ETL).

```sql
CREATE SCHEMA IF NOT EXISTS warehouse;
SET search_path TO warehouse, library;

-- Dimensión de fechas: una fila por día del calendario, con atributos útiles ya calculados
CREATE TABLE dim_date (
    date_key     INTEGER PRIMARY KEY,          -- p. ej. 20261130
    full_date    DATE NOT NULL UNIQUE,
    year         SMALLINT,
    quarter      SMALLINT,
    month        SMALLINT,
    month_name   TEXT,
    day_of_week  TEXT,
    is_weekend   BOOLEAN
);

INSERT INTO dim_date
SELECT to_char(d, 'YYYYMMDD')::int,
       d,
       extract(year FROM d),
       extract(quarter FROM d),
       extract(month FROM d),
       to_char(d, 'FMMonth'),
       to_char(d, 'FMDay'),
       extract(isodow FROM d) >= 6
FROM generate_series(DATE '2024-01-01', DATE '2026-12-31', INTERVAL '1 day') AS d;

-- Dimensión de sucursales, desnormalizada con los atributos del barrio
CREATE TABLE dim_branch (
    branch_key            INTEGER PRIMARY KEY,
    branch_name           TEXT,
    neighborhood          TEXT,
    median_income         NUMERIC,
    pct_no_home_internet  NUMERIC
);

INSERT INTO dim_branch
SELECT b.branch_id, b.name, n.name, n.median_household_income, n.pct_no_home_internet
FROM library.branches AS b
JOIN library.neighborhoods AS n ON n.neighborhood_id = b.neighborhood_id;

-- Dimensión de títulos
CREATE TABLE dim_title (
    title_key      INTEGER PRIMARY KEY,
    title          TEXT,
    format         TEXT,
    audience       TEXT,
    language_code  TEXT
);

INSERT INTO dim_title
SELECT title_id, title, format, audience, language_code
FROM library.titles;

-- Tabla de hechos: una fila por préstamo, con las medidas calculadas durante la carga
CREATE TABLE fact_loans (
    loan_id        INTEGER PRIMARY KEY,
    date_key       INTEGER NOT NULL REFERENCES dim_date,
    branch_key     INTEGER NOT NULL REFERENCES dim_branch,
    title_key      INTEGER NOT NULL REFERENCES dim_title,
    loan_days      INTEGER,                    -- NULL mientras siga prestado
    returned_late  BOOLEAN,
    renewals       SMALLINT
);

INSERT INTO fact_loans
SELECT l.loan_id,
       to_char(l.checked_out_at, 'YYYYMMDD')::int,
       l.checkout_branch_id,
       i.title_id,
       l.returned_at::date - l.checked_out_at::date,
       l.returned_at::date > l.due_on,
       l.renewals
FROM library.loans AS l
JOIN library.items AS i ON i.item_id = l.item_id;
```

## Consultas OLAP

Las consultas analíticas combinan la tabla de hechos con las dimensiones que necesite la pregunta y luego agrupan.

### Tendencias en el tiempo, con subtotales

`ROLLUP` agrega un subtotal por año y un total general:

```sql
SELECT d.year, d.quarter, count(*) AS loans
FROM fact_loans AS f
JOIN dim_date AS d ON d.date_key = f.date_key
GROUP BY ROLLUP (d.year, d.quarter)
ORDER BY d.year, d.quarter;
```

### Rebanar y cortar en cubos

**Rebanar** (*slice*): fijar una dimensión (solo los DVD). **Cortar en cubos** (*dice*): seleccionar un subcubo (DVD y audiolibros, en dos sucursales). **Profundizar** (*drill down*): del año al trimestre y al mes. **Agregar** (*roll up*): lo contrario.

```sql
-- Rebanada: tasa de devoluciones tardías por sucursal, solo DVD
SELECT b.branch_name,
       round(100.0 * count(*) FILTER (WHERE f.returned_late) / count(*), 1) AS pct_late
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_title  AS t ON t.title_key  = f.title_key
WHERE t.format = 'dvd'
GROUP BY b.branch_name
ORDER BY pct_late DESC;
```

### Todas las combinaciones con `CUBE`

`CUBE` calcula subtotales para **todas las combinaciones** de las columnas agrupadas, que es lo que muestra una tabla dinámica:

```sql
SELECT b.branch_name, t.format, count(*) AS loans
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_title  AS t ON t.title_key  = f.title_key
GROUP BY CUBE (b.branch_name, t.format)
ORDER BY b.branch_name NULLS LAST, t.format NULLS LAST;
```

### Preguntas que las dimensiones facilitan

Como `dim_branch` incluye los atributos del barrio, una pregunta de equidad no necesita combinaciones adicionales:

```sql
SELECT CASE WHEN b.median_income < 60000 THEN 'lower-income' ELSE 'higher-income' END AS area,
       d.year,
       count(*) AS loans
FROM fact_loans AS f
JOIN dim_branch AS b ON b.branch_key = f.branch_key
JOIN dim_date   AS d ON d.date_key   = f.date_key
GROUP BY area, d.year
ORDER BY area, d.year;
```

## Herramientas y tableros de BI

Poca gente lee la salida de SQL. Las herramientas de BI se conectan a un almacén y convierten las consultas en gráficas y tableros interactivos:

| Herramienta | Notas |
|---|---|
| **Power BI** (Microsoft), **Tableau** (Salesforce), **Looker** (Google) | Líderes comerciales |
| **Metabase**, **Apache Superset** | De código abierto; ambas se conectan a PostgreSQL |
| Tablas dinámicas de **Excel / Google Sheets** | Siguen siendo la herramienta de BI más usada de todas |
| **Python** (pandas, matplotlib, Plotly) y **R** | Para analistas que programan; consulta el módulo 10 |

Un buen tablero responde unas cuantas preguntas concretas para un público concreto, muestra comparaciones y tendencias en lugar de conteos crudos, e indica de dónde vienen sus datos y cuándo se actualizaron por última vez. Los consejos de [Redactar informes técnicos](../../appendices/technical-reports.md) también se aplican a los tableros.

## Práctica

1. Agrega una dimensión `dim_patron_area` (nombre del barrio, rango de ingresos) y una columna `patron_area_key` a `fact_loans`. ¿Qué preguntas de privacidad plantea eso? (Consulta el módulo 14).
2. Construye `fact_computer_sessions` con `dim_date` y `dim_branch`. ¿Qué sucursal tiene la duración promedio de sesión más alta los fines de semana?
3. Para practicar más, construye un esquema en estrella para el conjunto de datos de la **cafetería** (`data/coffee_shop_data.csv`): ¿cuál es el hecho y cuáles son las dimensiones?

```{admonition} Datos y sociedad
:class: seealso
Los tableros moldean las decisiones, y lo que es fácil de medir es lo que se administra. Un tablero de circulación cuenta los préstamos, pero no al usuario que pasó tres horas en una computadora pública buscando empleo, ni a la persona que aprende inglés y nunca toma un libro en préstamo. Antes de confiar en un tablero, pregúntate qué *no* mide y a quién deja fuera de lo que cuenta como uso de la biblioteca.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Las herramientas de BI ya permiten que cualquiera "le pregunte a los datos" en lenguaje natural y reciba una gráfica.

**Lo que necesitas saber para revisarlas.** Los hechos, las dimensiones y lo que realmente cuenta una medida. Una respuesta fluida puede comparar meses con datos faltantes o sucursales que estuvieron cerradas.

**Pruébalo.** Pregúntale a una IA si la circulación está creciendo, con un resumen mensual de préstamos. ¿Su respuesta toma en cuenta los meses o sucursales sin datos? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Kimball, R., & Ross, M. (2013). *The data warehouse toolkit: The definitive guide to dimensional modeling* (3.ª ed.). Wiley.
- Documentación de PostgreSQL: [GROUPING SETS, CUBE, and ROLLUP](https://www.postgresql.org/docs/current/queries-table-expressions.html#QUERIES-GROUPING-SETS) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 13, "Business Intelligence and Data Warehouses" (en Canvas)
