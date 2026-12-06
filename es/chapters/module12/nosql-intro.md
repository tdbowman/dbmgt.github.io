# Introducción a NoSQL

## ¿Qué es NoSQL?

**NoSQL** significa "Not Only SQL" ("no solo SQL"): bases de datos que no usan el modelo relacional tradicional.

### ¿Por qué NoSQL?

A las bases de datos relacionales les cuesta trabajo:
- La escala masiva (miles de millones de registros)
- Los datos no estructurados o semiestructurados
- Los cambios rápidos de esquema
- Los datos de alta velocidad (IoT, tiempo real)

---

## Tipos de bases de datos NoSQL

### 1. Bases de datos de documentos

Guardan los datos como **documentos** (normalmente JSON).

**Ejemplo:** MongoDB

```json
{
  "_id": "12345",
  "name": "Alice Smith",
  "email": "alice@email.com",
  "orders": [
    {"product": "Coffee", "quantity": 2},
    {"product": "Muffin", "quantity": 1}
  ]
}
```

**Casos de uso:**
- Gestión de contenidos
- Perfiles de usuario
- Catálogos de productos

**Opciones populares:** MongoDB, CouchDB, Amazon DocumentDB

### 2. Almacenes clave-valor

El modelo más sencillo: solo claves y valores.

**Ejemplo:** Redis

```
user:1001 → {"name": "Alice", "email": "alice@email.com"}
session:abc123 → {"user_id": 1001, "expires": "2024-01-15"}
```

**Casos de uso:**
- Caché
- Almacenamiento de sesiones
- Carritos de compra

**Opciones populares:** Redis, Amazon DynamoDB, Memcached

### 3. Almacenes de familias de columnas

Los datos se organizan por columnas, no por filas.

**Ejemplo:** Cassandra

```
Row Key: user_1001
  personal:name = "Alice"
  personal:email = "alice@email.com"
  metrics:logins = 150
  metrics:last_active = "2024-01-15"
```

**Casos de uso:**
- Series de tiempo
- Analítica
- Datos de sensores de IoT

**Opciones populares:** Apache Cassandra, HBase, ScyllaDB

### 4. Bases de datos de grafos

Guardan entidades y sus **relaciones**.

**Ejemplo:** Neo4j

```
(Alice)-[:FRIENDS_WITH]->(Bob)
(Alice)-[:PURCHASED]->(Product1)
(Bob)-[:REVIEWED]->(Product1)
```

**Casos de uso:**
- Redes sociales
- Motores de recomendación
- Detección de fraudes

**Opciones populares:** Neo4j, Amazon Neptune, ArangoDB

---

## Comparación entre SQL y NoSQL

| Aspecto | SQL (relacional) | NoSQL |
|--------|------------------|-------|
| Esquema | Fijo, predefinido | Flexible, dinámico |
| Escalamiento | Vertical (un servidor más grande) | Horizontal (más servidores) |
| Relaciones | Excelentes (JOIN) | Limitadas o distintas |
| ACID | Soporte completo | Varía (a menudo consistencia eventual) |
| Lenguaje de consulta | SQL | Varía según la base de datos |
| Ideal para | Consultas complejas, transacciones | Escala, flexibilidad |

---

## El teorema CAP

Las bases de datos distribuidas solo pueden garantizar 2 de 3:

- **Consistencia** (*Consistency*): todos los nodos ven los mismos datos
- **Disponibilidad** (*Availability*): el sistema siempre responde
- **Tolerancia a particiones** (*Partition tolerance*): funciona a pesar de los problemas de red

| Tipo de base de datos | Normalmente prioriza |
|---------------|----------------------|
| Relacional | Consistencia + disponibilidad |
| Muchas NoSQL | Disponibilidad + tolerancia a particiones |

---

## Cuándo usar NoSQL

**Encaja bien con:**
- Requisitos que cambian rápidamente
- La necesidad de una escala masiva
- Datos no estructurados o variados
- Un alto volumen de escrituras
- La distribución geográfica

**No es lo ideal para:**
- Transacciones complejas
- Informes y analítica complejos
- Cuando se requiere consistencia fuerte
- Volúmenes de datos pequeños o medianos

---

## Ejemplo con MongoDB

**Conectarse:**
```python
from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["coffee_shop"]
customers = db["customers"]
```

**Insertar:**
```python
customer = {
    "name": "Alice Smith",
    "email": "alice@email.com",
    "loyalty_points": 150
}
customers.insert_one(customer)
```

**Consultar:**
```python
# Encontrar uno
alice = customers.find_one({"email": "alice@email.com"})

# Encontrar varios
loyal_customers = customers.find({"loyalty_points": {"$gte": 100}})
```

---

## Resumen

| Tipo | Modelo | Ejemplo | Caso de uso |
|------|-------|---------|----------|
| De documentos | Documentos JSON | MongoDB | Contenido flexible |
| Clave-valor | Clave → valor | Redis | Caché |
| Familias de columnas | Grupos de columnas | Cassandra | Series de tiempo |
| De grafos | Nodos + aristas | Neo4j | Relaciones |

**Elige según:**
- La estructura de los datos
- Los patrones de consulta
- Los requisitos de escala
- Las necesidades de consistencia

```{admonition} Datos y sociedad
:class: seealso
Las bases de datos "sin esquema" igual tienen un esquema: solo que está en el código de la aplicación en lugar de en la base de datos, donde menos personas pueden verlo o revisarlo. Los documentos flexibles hacen que sea fácil empezar a recoger un dato nuevo sobre las personas sin que nadie decida si se debería. La revisión del diseño importa tanto con NoSQL como con SQL.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Cuando se les pregunta qué base de datos usar, los asistentes de IA suelen recomendar un sistema NoSQL por "escalabilidad".

**Lo que necesitas saber para revisarlas.** Para qué sirve cada familia de bases de datos, y que la mayoría de los sistemas de biblioteca funcionan bien en un solo servidor relacional.

**Pruébalo.** Pregúntale a una IA qué base de datos debería usar una biblioteca con seis sucursales. Juzga su razonamiento con este capítulo. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Rob & Coronel, *Database Systems*, capítulo 14, "Big Data and NoSQL" (en Canvas)

---

**Siguiente:** [Más allá de un servidor y más allá de las tablas](other-database-types.md)
