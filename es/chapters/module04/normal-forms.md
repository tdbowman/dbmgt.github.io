# Formas normales

## Descripción general

Las formas normales son una serie de pruebas para las tablas de una base de datos. Cada forma elimina un tipo concreto de redundancia.

```
Unnormalized → 1NF → 2NF → 3NF → BCNF
                ↓      ↓      ↓
            Atomic  No Partial  No Transitive
            Values  Dependencies Dependencies
```

---

## Primera forma normal (1FN)

### Regla
> Cada celda contiene solo valores **atómicos** (indivisibles), y cada registro es único.

### Violaciones de la 1FN

**Atributos multivaluados:**
| order_id | products |
|----------|----------|
| 1 | Café, Muffin, Scone |

**Grupos repetidos:**
| student_id | course1 | grade1 | course2 | grade2 |
|------------|---------|--------|---------|--------|
| 101 | Matemáticas | A | Inglés | B |

### Cómo llevar a la 1FN

**Multivaluado → filas separadas:**
| order_id | product |
|----------|---------|
| 1 | Café |
| 1 | Muffin |
| 1 | Scone |

**Grupos repetidos → tabla separada:**

**Students (estudiantes):**
| student_id | name |
|------------|------|
| 101 | Alice |

**Enrollments (inscripciones):**
| student_id | course | grade |
|------------|--------|-------|
| 101 | Matemáticas | A |
| 101 | Inglés | B |

### Lista de comprobación de la 1FN
- ✅ Todas las columnas tienen valores atómicos
- ✅ No hay grupos repetidos
- ✅ Cada fila es única (tiene clave primaria)

---

## Segunda forma normal (2FN)

### Regla
> Debe estar en 1FN Y no tener **dependencias parciales**.

Existe una dependencia parcial cuando una columna que no es clave depende solo de UNA PARTE de una clave primaria compuesta.

### ¿Cuándo se aplica la 2FN?
Solo importa cuando tienes una **clave primaria compuesta** (de varias columnas).

### Ejemplo de violación

**OrderItems** (PK: order_id, product_id)

| order_id | product_id | quantity | **product_name** | **product_price** |
|----------|------------|----------|------------------|-------------------|
| 1 | 101 | 2 | Café | 3.50 |
| 1 | 102 | 1 | Muffin | 2.50 |
| 2 | 101 | 1 | Café | 3.50 |

**Problema:**
- product_name depende solo de product_id, no de toda la clave primaria
- product_price depende solo de product_id

### Cómo llevar a la 2FN

**OrderItems:**
| order_id | product_id | quantity |
|----------|------------|----------|
| 1 | 101 | 2 |
| 1 | 102 | 1 |
| 2 | 101 | 1 |

**Products:**
| product_id | product_name | product_price |
|------------|--------------|---------------|
| 101 | Café | 3.50 |
| 102 | Muffin | 2.50 |

### Lista de comprobación de la 2FN
- ✅ Está en 1FN
- ✅ Todas las columnas que no son clave dependen de TODA la clave primaria
- ✅ (Solo importa con claves compuestas)

---

## Tercera forma normal (3FN)

### Regla
> Debe estar en 2FN Y no tener **dependencias transitivas**.

Una dependencia transitiva es A → B → C, donde A es la clave primaria y C depende de B en lugar de depender directamente de A.

### Ejemplo de violación

**Employees** (PK: emp_id)

| emp_id | emp_name | dept_id | **dept_name** | **dept_location** |
|--------|----------|---------|---------------|-------------------|
| 1 | Alice | 10 | Ventas | Edificio A |
| 2 | Bob | 10 | Ventas | Edificio A |
| 3 | Carol | 20 | Mercadotecnia | Edificio B |

**Problema:**
- emp_id → dept_id → dept_name (¡transitiva!)
- emp_id → dept_id → dept_location (¡transitiva!)

dept_name y dept_location dependen de dept_id, no directamente de emp_id.

### Cómo llevar a la 3FN

**Employees:**
| emp_id | emp_name | dept_id |
|--------|----------|---------|
| 1 | Alice | 10 |
| 2 | Bob | 10 |
| 3 | Carol | 20 |

**Departments (departamentos):**
| dept_id | dept_name | dept_location |
|---------|-----------|---------------|
| 10 | Ventas | Edificio A |
| 20 | Mercadotecnia | Edificio B |

### Lista de comprobación de la 3FN
- ✅ Está en 2FN
- ✅ Ninguna columna que no es clave depende de otra columna que no es clave
- ✅ Todas las columnas que no son clave dependen DIRECTAMENTE de la clave primaria

```{tip}
**Regla mnemotécnica para la 3FN:** "Cada atributo que no es clave debe decir algo sobre la clave, sobre toda la clave y sobre nada más que la clave".
```

---

## Forma normal de Boyce-Codd (FNBC)

### Regla
> Para cada dependencia funcional A → B, A debe ser una **superclave**.

La FNBC es más estricta que la 3FN. Resuelve casos especiales con varias claves candidatas.

### ¿Cuándo importa la FNBC?

Cuando tienes:
- Varias claves candidatas
- Claves candidatas que se traslapan
- Determinantes que no son claves candidatas

### Ejemplo de violación

**CourseInstructors**

| student | course | instructor |
|---------|--------|------------|
| Alice | Bases de datos | Dr. Smith |
| Bob | Bases de datos | Dr. Smith |
| Alice | Python | Dr. Jones |
| Carol | Python | Dr. Brown |

**Restricciones:**
- Cada estudiante toma cada curso una vez
- Cada instructor imparte UN solo curso
- Un curso puede tener varios instructores

**Claves candidatas:** (student, course) y (student, instructor)

**Problema:** instructor → course, pero instructor no es una superclave

### Cómo llevar a la FNBC

**StudentInstructors:**
| student | instructor |
|---------|------------|
| Alice | Dr. Smith |
| Bob | Dr. Smith |
| Alice | Dr. Jones |
| Carol | Dr. Brown |

**InstructorCourses:**
| instructor | course |
|------------|--------|
| Dr. Smith | Bases de datos |
| Dr. Jones | Python |
| Dr. Brown | Python |

### FNBC frente a 3FN

| Aspecto | 3FN | FNBC |
|--------|-----|------|
| Rigor | Menos estricta | Más estricta |
| Conserva todas las dependencias | Siempre | A veces no |
| Uso práctico | La más común | Cuando hace falta |

---

## Tabla resumen

| FN | Regla | Elimina |
|----|------|------------|
| **1FN** | Valores atómicos, filas únicas | Grupos repetidos |
| **2FN** | 1FN + sin dependencias parciales | Dependencias de una parte de la clave |
| **3FN** | 2FN + sin dependencias transitivas | Dependencias entre columnas que no son clave |
| **FNBC** | Cada determinante es una superclave | Las anomalías restantes |

---

## Pasos prácticos para normalizar

1. **Empieza con todos los datos en una tabla** (sin normalizar)
2. **Aplica la 1FN:** elimina los valores múltiples y los grupos repetidos
3. **Identifica todas las dependencias funcionales**
4. **Aplica la 2FN:** elimina las dependencias parciales (crea tablas nuevas)
5. **Aplica la 3FN:** elimina las dependencias transitivas (crea tablas nuevas)
6. **Comprueba la FNBC:** si quedan problemas con las claves candidatas, descompón más

---

## Guía rápida de decisión

```
¿Los datos son atómicos? ─No→ Corrige para la 1FN
        │
       Sí
        ↓
¿Clave primaria compuesta con dependencias parciales? ─Sí→ Corrige para la 2FN
        │
       No
        ↓
¿Dependencias transitivas? ─Sí→ Corrige para la 3FN
        │
       No
        ↓
¿Determinantes que no son superclaves? ─Sí→ Corrige para la FNBC
        │
       No
        ↓
     ¡Listo! ✓
```

```{admonition} Datos y sociedad
:class: seealso
En el [módulo 13](../module13/databases-justice.md) verás la recompensa de la 3FN en una controversia real: como la PLPL guarda los encabezamientos de materia una sola vez, en su propia tabla, reemplazar un encabezamiento obsoleto o dañino es un cambio de una sola fila que todos los títulos vinculados reflejan de inmediato. En un catálogo desnormalizado, el mismo cambio implica editar miles de registros, y siempre se escapa alguno.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Las herramientas de IA "normalizan a 3FN" y etiquetan las formas normales con seguridad, y a veces se equivocan.

**Lo que necesitas saber para revisarlas.** Qué comprueba cada forma normal. Por ejemplo, una tabla cuya clave es una sola columna no puede violar la 2FN.

**Pruébalo.** Pídele a una IA un ejemplo de violación de la 2FN. Revisa su clave: si es una sola columna, el ejemplo está mal. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Gomede, E. (2023, 30 de noviembre). Understanding database normalization: From first to sixth normal forms. *Medium*. (En Canvas).
- Silberschatz, Korth y Sudarshan, *Database System Concepts* (7.ª ed.), capítulo 7, "Relational Database Design" (en Canvas)

---

**Siguiente:** [Cargar, limpiar y exportar datos](loading-data.md)
