# Modelado entidad-relación

## ¿Qué es el modelado entidad-relación?

El **modelado entidad-relación (ER)** es una técnica para diseñar bases de datos de forma visual antes de implementarlas. Te ayuda a:

- Entender qué datos se necesitan
- Identificar las entidades y sus relaciones
- Comunicar el diseño a las personas interesadas
- Evitar rediseños costosos más adelante

Piénsalo como hacer el plano antes de construir una casa.

---

## Conceptos básicos

### Entidades

Una **entidad** es una "cosa" sobre la que queremos guardar datos.

**Ejemplos:**
- Cliente
- Producto
- Pedido
- Empleado
- Tienda

**Instancia de una entidad:** un caso concreto de una entidad
- Entidad: Cliente
- Instancia: "John Smith, cliente n.º 1234"

### Atributos

Los **atributos** son las propiedades que describen una entidad.

**Ejemplo: la entidad Cliente (Customer):**
- customer_id
- first_name
- last_name
- email
- phone
- address

#### Tipos de atributos

| Tipo | Descripción | Ejemplo |
|------|-------------|---------|
| **Simple** | No se puede dividir | first_name |
| **Compuesto** | Se puede dividir en partes | address → street, city, state, zip |
| **Derivado** | Se calcula a partir de otros atributos | la edad (a partir de la fecha de nacimiento) |
| **Multivaluado** | Puede tener varios valores | phone_numbers |

```{note}
En las bases de datos relacionales, normalmente evitamos los atributos multivaluados creando tablas separadas.
```

### Relaciones

Una **relación** muestra cómo se conectan las entidades.

**Ejemplos:**
- Un cliente **hace** un pedido
- Un empleado **trabaja en** un departamento
- Un producto **pertenece a** una categoría

#### Grado de una relación

| Grado | Entidades que participan | Ejemplo |
|--------|-------------------|---------|
| Unaria | 1 (autorreferencial) | Un empleado **supervisa** a otro empleado |
| Binaria | 2 | Un cliente **hace** un pedido |
| Ternaria | 3 | Un médico **receta** un medicamento **a** un paciente |

La mayoría de las relaciones son binarias.

---

## Cardinalidad

La **cardinalidad** define con cuántas instancias de una entidad se relaciona cada instancia de otra.

### Uno a uno (1:1)

Una instancia de A se relaciona exactamente con una instancia de B.

**Ejemplo:** cada empleado tiene un lugar de estacionamiento; cada lugar de estacionamiento pertenece a un empleado.

```
[Employee] 1 -------- 1 [ParkingSpot]
```

### Uno a muchos (1:N)

Una instancia de A se relaciona con muchas instancias de B.

**Ejemplo:** un departamento tiene muchos empleados; cada empleado pertenece a un departamento.

```
[Department] 1 -------- N [Employee]
```

### Muchos a muchos (M:N)

Muchas instancias de A se relacionan con muchas instancias de B.

**Ejemplo:** cada estudiante se inscribe en muchos cursos; cada curso tiene muchos estudiantes.

```
[Student] M -------- N [Course]
```

```{important}
Las relaciones de muchos a muchos requieren una **tabla de unión** (también llamada tabla puente o entidad asociativa) cuando se implementan en una base de datos.
```

---

## Participación

La **participación** define si todas las instancias deben participar en una relación.

### Participación total (obligatoria)

Cada instancia DEBE participar en la relación.

**Ejemplo:** cada pedido debe tener un cliente.

### Participación parcial (opcional)

Las instancias PUEDEN participar en la relación.

**Ejemplo:** un empleado puede supervisar o no a otros empleados.

---

## Relaciones identificadoras y no identificadoras

### Relación identificadora

La existencia de la entidad hija depende de la entidad padre. La clave del padre pasa a formar parte de la clave primaria del hijo.

**Ejemplo:** Order y OrderItem (pedido y línea del pedido)
- Un OrderItem no puede existir sin un Order
- La clave primaria de OrderItem podría ser (order_id, line_number)

### Relación no identificadora

La entidad hija puede existir de forma independiente. La clave del padre es solo una clave foránea.

**Ejemplo:** Employee y Department (empleado y departamento)
- Un empleado hace referencia a un departamento
- Pero employee_id por sí solo identifica al empleado

---

## Pasos para el modelado entidad-relación

1. **Identifica las entidades**
   - ¿Qué "cosas" necesitamos registrar?
   - Busca los sustantivos en los requisitos

2. **Identifica los atributos**
   - ¿Qué necesitamos saber de cada entidad?
   - Determina la clave primaria

3. **Identifica las relaciones**
   - ¿Cómo se conectan las entidades?
   - Busca los verbos en los requisitos

4. **Determina la cardinalidad**
   - ¿Cuántos de cada uno?
   - ¿1:1, 1:N o M:N?

5. **Determina la participación**
   - ¿La participación es obligatoria u opcional?

6. **Dibuja el diagrama**
   - Usa una notación estándar
   - Revísalo con las personas interesadas

---

## Ejemplo: una cafetería

**Requisitos del negocio:**
- Tenemos varias tiendas en distintas ciudades
- Cada tienda tiene empleados que trabajan en ella
- Los empleados tienen una tienda base, pero pueden trabajar en otras
- Vendemos productos organizados en categorías
- Los clientes hacen compras (transacciones)
- Algunos clientes tienen tarjeta de lealtad

**Entidades identificadas:**
- Tienda (Store)
- Empleado (Employee)
- Producto (Product)
- Categoría (Category)
- Cliente (Customer)
- Transacción (Transaction)

**Relaciones:**
- Una tienda **emplea** a empleados (1:N)
- Un producto **pertenece a** una categoría (N:1)
- Un cliente **hace** transacciones (1:N)
- Una transacción **incluye** productos (M:N → necesita una tabla de unión)

```{admonition} Datos y sociedad
:class: seealso
Elegir las entidades es elegir lo que el sistema puede ver. Una biblioteca que modela PATRON pero no HOUSEHOLD (hogar) no puede ofrecer tarjetas familiares; una que solo modela BOOK no puede registrar los puntos de acceso Wi-Fi y las laptops de las que dependen muchos usuarios. Antes de dibujar los recuadros, pregúntate quién usará el sistema y qué necesidades dejan fuera esos recuadros.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Dale a una IA un párrafo sobre una biblioteca y te listará entidades y relaciones, a menudo sin las que el párrafo solo da a entender.

**Lo que necesitas saber para revisarlas.** Cómo leer una descripción en busca de entidades, relaciones y las distinciones que importan, como un *título* frente a los *ejemplares* físicos en el estante.

**Pruébalo.** Describe a una IA las reservas de PLPL en unas cuantas oraciones. ¿Su modelo separa TITLE de ITEM? ¿La reserva apunta a la entidad correcta? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Rob & Coronel, *Database Systems*, capítulo 4, "Entity Relationship (ER) Modeling" (en Canvas)
- Vidhya, Jeyaram e Ishwarya, *Database Management Systems*, capítulo 2, "Data Models" ([ProQuest Ebook Central](https://ebookcentral.proquest.com/lib/dom/reader.action?docID=5248352&ppg=10#ppg=36))

---

**Siguiente:** [Dibujar diagramas entidad-relación](er-diagrams.md)
