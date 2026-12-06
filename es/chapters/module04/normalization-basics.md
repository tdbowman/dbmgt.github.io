# Fundamentos de la normalización

## ¿Qué es la normalización?

La **normalización** es el proceso de organizar una base de datos para:
- Reducir la redundancia de datos (los datos duplicados)
- Eliminar las anomalías (problemas al insertar, actualizar o eliminar)
- Garantizar la integridad de los datos

Piénsalo como ordenar un clóset desordenado: cada cosa encuentra su lugar.

---

## ¿Por qué normalizar?

### El problema: las anomalías

Observa esta tabla mal diseñada:

| order_id | customer_name | customer_email | product | price | qty |
|----------|--------------|----------------|---------|-------|-----|
| 1 | John Smith | john@email.com | Café | 3.50 | 2 |
| 2 | John Smith | john@email.com | Muffin | 2.50 | 1 |
| 3 | Jane Doe | jane@email.com | Café | 3.50 | 1 |

**Problemas:**

#### Anomalía de inserción
- No puedes agregar un cliente nuevo hasta que haga un pedido
- No puedes agregar un producto nuevo hasta que alguien lo pida

#### Anomalía de actualización
- ¿John cambia su correo? Hay que actualizar TODAS sus filas
- ¿Cambia el precio del café? Hay que actualizar cada fila que tenga café
- ¿Se te pasa una? ¡Datos inconsistentes!

#### Anomalía de eliminación
- ¿Eliminas el único pedido de Jane? Pierdes por completo su información de cliente

### La solución: la normalización

Divide la tabla en tablas separadas:

**Customers (clientes):**
| customer_id | name | email |
|-------------|------|-------|
| 1 | John Smith | john@email.com |
| 2 | Jane Doe | jane@email.com |

**Products (productos):**
| product_id | name | price |
|------------|------|-------|
| 1 | Café | 3.50 |
| 2 | Muffin | 2.50 |

**Orders (pedidos):**
| order_id | customer_id | product_id | qty |
|----------|-------------|------------|-----|
| 1 | 1 | 1 | 2 |
| 2 | 1 | 2 | 1 |
| 3 | 2 | 1 | 1 |

Ahora:
- ✅ Puedes agregar clientes sin pedidos
- ✅ El correo se actualiza en UN solo lugar
- ✅ Puedes eliminar pedidos sin perder clientes

---

## Dependencias funcionales

Para entender la normalización necesitamos las **dependencias funcionales**.

### Definición

Si conocer el valor de A te dice el valor de B, entonces:
> **A → B** (A determina funcionalmente a B)

### Ejemplos

- **student_id → student_name** (conocer el ID te da el nombre)
- **employee_id → salary** (cada empleado tiene un solo salario)
- **order_id, product_id → quantity** (la combinación determina la cantidad)

### Tipos de dependencias

**Dependencia completa:**
Se necesita la clave entera.
- (order_id, product_id) → quantity ✅

**Dependencia parcial:**
Solo se necesita una parte de la clave.
- (order_id, product_id) → customer_name ❌
- En realidad: order_id → customer_name

**Dependencia transitiva:**
A → B → C (A determina a C a través de B)
- employee_id → dept_id → dept_name
- El problema: employee_id → dept_name es transitiva

---

## Redundancia de datos

**Redundancia** = los mismos datos guardados varias veces

### Síntomas de la redundancia

- El mismo valor aparece en muchas filas
- Se desperdicia espacio de almacenamiento
- Las actualizaciones obligan a cambiar varias filas
- Hay riesgo de inconsistencia

### Un ejemplo de redundancia

| emp_id | emp_name | dept_id | dept_name | dept_location |
|--------|----------|---------|-----------|---------------|
| 1 | Alice | 10 | Ventas | Edificio A |
| 2 | Bob | 10 | Ventas | Edificio A |
| 3 | Carol | 20 | Mercadotecnia | Edificio B |
| 4 | Dave | 10 | Ventas | Edificio A |

¡"Ventas" y "Edificio A" se repiten 3 veces!

### Después de normalizar

**Employees (empleados):**
| emp_id | emp_name | dept_id |
|--------|----------|---------|
| 1 | Alice | 10 |
| 2 | Bob | 10 |
| 3 | Carol | 20 |
| 4 | Dave | 10 |

**Departments (departamentos):**
| dept_id | dept_name | dept_location |
|---------|-----------|---------------|
| 10 | Ventas | Edificio A |
| 20 | Mercadotecnia | Edificio B |

¡Ahora "Ventas" y "Edificio A" se guardan una sola vez!

---

## Las formas normales

La normalización avanza por **formas normales**, y cada una elimina problemas concretos:

| Forma normal | Elimina |
|-------------|------------|
| 1FN (1NF) | Grupos repetidos, columnas con varios valores |
| 2FN (2NF) | Dependencias parciales |
| 3FN (3NF) | Dependencias transitivas |
| FNBC (BCNF) | Las anomalías que quedan por las claves candidatas |

Cada forma se apoya en la anterior:
> **1FN → 2FN → 3FN → FNBC**

```{tip}
La mayoría de las bases de datos apuntan a la **3FN** o a la **FNBC** (forma normal de Boyce-Codd). Ir más allá (4FN, 5FN) rara vez hace falta.
```

---

## Cuándo NO normalizar

A veces la **desnormalización** (volver a agregar redundancia) tiene sentido:

- **Rendimiento:** los JOIN son costosos; la redundancia puede acelerar las lecturas
- **Reportes:** las tablas planas son más fáciles de analizar
- **Sencillez:** normalizar de más crea demasiadas tablas

La clave es entender las ventajas y desventajas:
- Más normalización = mejor integridad, consultas más lentas
- Menos normalización = consultas más rápidas, riesgo de anomalías

---

## Resumen

- La normalización reduce la redundancia y las anomalías
- Las dependencias funcionales muestran cómo se relacionan los atributos
- Las formas normales (1FN → 2FN → 3FN → FNBC) mejoran el diseño de manera progresiva
- La 3FN es el objetivo habitual de la mayoría de las bases de datos

```{admonition} Datos y sociedad
:class: seealso
Las anomalías de actualización lastiman a personas, no solo a tablas. Si la dirección de un usuario se copia en cada registro de préstamo y se muda, una actualización que no alcance algunas filas hace que los avisos de retraso lleguen a la dirección vieja, el usuario nunca los ve y las multas (y una tarjeta bloqueada) lo siguen. La normalización es una práctica de calidad de los datos, y la calidad de los datos es una cuestión de justicia.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA puede explicar las anomalías y encontrar dependencias, pero solo ve las filas que le muestras.

**Lo que necesitas saber para revisarlas.** Las dependencias funcionales salen de cómo funciona el mundo, no de una muestra. Un patrón en cinco filas no es una regla.

**Pruébalo.** Muéstrale a una IA cinco filas inventadas en las que cada usuario tiene, por casualidad, un solo número de teléfono. ¿Concluye que el teléfono depende del usuario? ¿Es cierto para personas reales? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Watt, A. (2014). *Database design* (2.ª ed.), capítulo 12, "Normalization". [Gratis en línea](https://opentextbc.ca/dbdesign01/chapter/chapter-12-normalization/) (en inglés)
- Rob & Coronel, *Database Systems*, capítulo 6, "Normalization of Database Tables" (en Canvas)

---

**Siguiente:** [Formas normales](normal-forms.md)
