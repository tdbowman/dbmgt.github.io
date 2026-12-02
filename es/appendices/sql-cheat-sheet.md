# Guía rápida de SQL

Una referencia rápida del SQL más común en PostgreSQL. Las plantillas genéricas usan nombres como `table_name`; los ejemplos resueltos usan el esquema `library` de la PLPL (`SET search_path TO library;`).

## Lenguaje de definición de datos (DDL)

### CREATE TABLE

```sql
CREATE TABLE table_name (
    column1 datatype constraints,
    column2 datatype constraints,
    ...
    PRIMARY KEY (column1),
    FOREIGN KEY (column2) REFERENCES other_table(column)
);
```

### Tipos de datos comunes

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| `INTEGER` / `INT` | Números enteros | `42` |
| `INTEGER GENERATED ALWAYS AS IDENTITY` | Id numerado automáticamente (úsalo en lugar del antiguo `SERIAL`) | `1, 2, 3...` |
| `NUMERIC(p,s)` / `DECIMAL(p,s)` | Numérico exacto, para el dinero | `19.99` |
| `VARCHAR(n)` | Cadena de longitud variable | `'Hello'` |
| `TEXT` | Cadena sin límite | Texto largo |
| `DATE` | Solo la fecha | `'2024-01-15'` |
| `TIME` | Solo la hora | `'14:30:00'` |
| `TIMESTAMPTZ` | Un momento en el tiempo (preferible a `TIMESTAMP`) | `'2026-11-30 14:30:00-06'` |
| `BOOLEAN` | Verdadero/falso | `TRUE`, `FALSE` |

### Restricciones comunes

| Restricción | Descripción |
|------------|-------------|
| `PRIMARY KEY` | Identificador único de la fila |
| `FOREIGN KEY` | Hace referencia a otra tabla |
| `NOT NULL` | No puede estar vacío |
| `UNIQUE` | Debe ser único en todas las filas |
| `CHECK` | Debe cumplir una condición |
| `DEFAULT` | Valor predeterminado si no se proporciona ninguno |

### ALTER TABLE

```sql
-- Agregar una columna
ALTER TABLE table_name ADD column_name datatype;

-- Eliminar una columna
ALTER TABLE table_name DROP COLUMN column_name;

-- Cambiar el nombre de una columna
ALTER TABLE table_name RENAME COLUMN old_name TO new_name;

-- Agregar una restricción
ALTER TABLE table_name ADD CONSTRAINT constraint_name CHECK (condition);
```

### DROP TABLE

```sql
DROP TABLE table_name;
DROP TABLE IF EXISTS table_name;
```

---

## Lenguaje de manipulación de datos (DML)

### SELECT

```sql
SELECT [DISTINCT] column1, column2, ...
FROM table_name
[WHERE condition]
[GROUP BY column]
[HAVING condition]
[ORDER BY column [ASC|DESC]]
[LIMIT n [OFFSET m]];
```

### INSERT

```sql
-- Una sola fila
INSERT INTO table_name (column1, column2)
VALUES (value1, value2);

-- Varias filas
INSERT INTO table_name (column1, column2)
VALUES 
    (value1a, value2a),
    (value1b, value2b);
```

### UPDATE

```sql
UPDATE table_name
SET column1 = value1, column2 = value2
WHERE condition;
```

### DELETE

```sql
DELETE FROM table_name
WHERE condition;
```

---

## Operadores de la cláusula WHERE

### Operadores de comparación

| Operador | Significado |
|----------|---------|
| `=` | Igual |
| `<>` o `!=` | Distinto |
| `<` | Menor que |
| `>` | Mayor que |
| `<=` | Menor o igual que |
| `>=` | Mayor o igual que |

### Operadores lógicos

```sql
WHERE condition1 AND condition2
WHERE condition1 OR condition2
WHERE NOT condition
```

### Operadores especiales

```sql
-- Rango (incluye los extremos)
WHERE column BETWEEN value1 AND value2

-- Pertenencia a una lista
WHERE column IN (value1, value2, value3)

-- Coincidencia de patrones (% = cualquier cantidad de caracteres, _ = un solo carácter)
WHERE column LIKE 'pattern%'
WHERE column ILIKE 'pattern%'  -- sin distinguir mayúsculas y minúsculas

-- Comprobar si es nulo
WHERE column IS NULL
WHERE column IS NOT NULL
```

---

## Operaciones JOIN

```sql
-- Inner Join (solo las filas que coinciden)
SELECT * FROM table1
INNER JOIN table2 ON table1.col = table2.col;

-- Left Join (todas las de la izquierda, las coincidentes de la derecha)
SELECT * FROM table1
LEFT JOIN table2 ON table1.col = table2.col;

-- Right Join (todas las de la derecha, las coincidentes de la izquierda)
SELECT * FROM table1
RIGHT JOIN table2 ON table1.col = table2.col;

-- Full Outer Join (todas las de ambas)
SELECT * FROM table1
FULL OUTER JOIN table2 ON table1.col = table2.col;
```

---

## Funciones de agregación

| Función | Descripción |
|----------|-------------|
| `COUNT(*)` | Número de filas |
| `COUNT(columna)` | Número de valores no nulos |
| `SUM(columna)` | Suma de los valores |
| `AVG(columna)` | Promedio de los valores |
| `MIN(columna)` | Valor mínimo |
| `MAX(columna)` | Valor máximo |

```sql
SELECT format,
       count(*)                                  AS titles,
       count(*) FILTER (WHERE audience = 'teen') AS teen_titles,
       min(publication_year)                     AS oldest
FROM titles
GROUP BY format
HAVING count(*) > 50
ORDER BY titles DESC;
```

---

## Subconsultas

```sql
-- En WHERE
SELECT barcode, cost FROM items
WHERE cost > (SELECT avg(cost) FROM items);

-- En FROM (necesita un alias)
SELECT avg(n) FROM (SELECT patron_id, count(*) AS n FROM loans GROUP BY patron_id) AS per_patron;

-- EXISTS / NOT EXISTS (seguro ante NULL, a diferencia de NOT IN)
SELECT count(*) FROM patrons AS p
WHERE NOT EXISTS (SELECT 1 FROM loans AS l WHERE l.patron_id = p.patron_id);
```

---

## Funciones de ventana

```sql
SELECT checkout_branch_id,
       count(*)                                                   AS loans,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1)         AS pct_of_total,
       rank() OVER (ORDER BY count(*) DESC)                       AS rnk
FROM loans
GROUP BY checkout_branch_id;

-- Total acumulado y cambio respecto de la fila anterior
-- sum(x) OVER (ORDER BY month)      x - lag(x) OVER (ORDER BY month)
-- Los N primeros por grupo: rank() OVER (PARTITION BY group ORDER BY measure DESC), y luego filtrar en una consulta externa
```

---

## Extras modernos útiles

```sql
-- Ver lo que insertaste (o actualizaste, o eliminaste)
-- INSERT INTO t (...) VALUES (...) RETURNING id;

-- Omitir las filas que violarían una restricción UNIQUE o de clave primaria (cargas idempotentes)
-- INSERT INTO t (...) SELECT ... ON CONFLICT DO NOTHING;

-- Dividir sin riesgo: NULLIF convierte un divisor 0 en NULL en lugar de producir un error
SELECT 100.0 * 5 / NULLIF(0, 0) AS safe_ratio;

-- El primer valor que no sea NULL
SELECT COALESCE(NULL, 'fallback') AS value;

-- Medir una consulta
EXPLAIN ANALYZE SELECT * FROM loans WHERE patron_id = 42;
```

---

## Expresiones de tabla comunes (CTE)

```sql
WITH cte_name AS (
    SELECT column1, column2
    FROM table_name
    WHERE condition
)
SELECT * FROM cte_name;
```

---

## Control de transacciones

```sql
BEGIN;  -- Iniciar la transacción
-- Aquí van las sentencias SQL
COMMIT;  -- Guardar los cambios

-- O
ROLLBACK;  -- Deshacer los cambios
```

---

## Comandos útiles de PostgreSQL

```sql
-- Listar todas las tablas
\dt

-- Describir la estructura de una tabla
\d table_name

-- Listar las bases de datos
\l

-- Conectarse a una base de datos
\c database_name

-- (Las líneas que empiezan con \ son comandos de psql; no funcionan en DBeaver).

-- Mostrar el usuario actual
SELECT current_user;

-- Mostrar la base de datos actual
SELECT current_database();
```
