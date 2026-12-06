# Bases de datos en la nube

## ¿Por qué bases de datos en la nube?

Las bases de datos tradicionales en las instalaciones propias (*on-premises*) requieren:
- Comprar y mantener el hardware
- Instalar y actualizar el software
- Administrar los respaldos
- Planificar la recuperación ante desastres
- Escalar para el crecimiento

Las **bases de datos en la nube** se encargan de todo esto por ti.

---

## Beneficios de las bases de datos en la nube

| Beneficio | Descripción |
|---------|-------------|
| **Sin hardware** | El proveedor administra los servidores |
| **Escalabilidad** | Crecen o se reducen según la demanda |
| **Alta disponibilidad** | Replicación automática |
| **Respaldo y recuperación** | Respaldos automatizados |
| **Pago por uso** | Pagas solo lo que usas |
| **Alcance global** | Puedes desplegarlas en cualquier parte del mundo |

---

## Principales proveedores de bases de datos en la nube

### Amazon Web Services (AWS)

**Amazon RDS (Relational Database Service)**
- Admite PostgreSQL, MySQL, SQL Server y Oracle
- Respaldos y actualizaciones automáticos
- Despliegue Multi-AZ para alta disponibilidad

**Amazon Aurora**
- Compatible con MySQL y PostgreSQL
- 5 veces más rápido que MySQL estándar
- Almacenamiento que escala automáticamente

### Google Cloud Platform (GCP)

**Cloud SQL**
- Admite PostgreSQL, MySQL y SQL Server
- Migración sencilla desde las instalaciones propias
- Replicación automática

**Cloud Spanner**
- Distribuida globalmente
- Escalable horizontalmente
- Consistencia fuerte

### Microsoft Azure

**Azure SQL Database**
- Compatible con SQL Server
- Optimización integrada con IA
- Opción sin servidor

**Azure Database for PostgreSQL**
- PostgreSQL administrado
- Opciones de servidor flexibles

---

## Base de datos como servicio (DBaaS)

A las bases de datos en la nube a menudo se les llama **DBaaS** (*Database as a Service*); el proveedor administra:

| El proveedor administra | Tú administras |
|------------------|------------|
| El hardware | El diseño del esquema |
| El sistema operativo | Los datos |
| El software de la base de datos | Las consultas |
| Los respaldos | Las políticas de seguridad |
| Las actualizaciones | El código de la aplicación |
| La supervisión | El control de acceso |

---

## Conectarse a bases de datos en la nube

La conexión es parecida a la de las bases de datos locales, pero a través de internet:

```python
# Ejemplo: conectarse a PostgreSQL en AWS RDS
import psycopg2

conn = psycopg2.connect(
    host="mydb.123456789.us-east-1.rds.amazonaws.com",
    database="myapp",
    user="admin",
    password="secretpassword",
    port=5432
)
```

### Consideraciones de seguridad

- Usa **SSL/TLS** para cifrar las conexiones
- Configura **reglas de firewall** (Security Groups, listas de IP permitidas)
- Usa **contraseñas robustas** o autenticación IAM
- Activa los **registros de auditoría**

---

## Consideraciones de costo

El precio de las bases de datos en la nube normalmente incluye:

| Componente | Descripción |
|-----------|-------------|
| **Horas de instancia** | Tiempo de cómputo |
| **Almacenamiento** | GB por mes |
| **E/S** | Operaciones de lectura y escritura |
| **Almacenamiento de respaldos** | Lo que exceda la cantidad incluida |
| **Transferencia de datos** | Tráfico de salida |

### Consejos para optimizar el costo

1. **Elige el tamaño adecuado de las instancias**: no aprovisiones de más
2. **Usa instancias reservadas**: comprométete a cambio de descuentos
3. **Pausa automática**: detenlas cuando no se usen
4. **Supervisa el uso**: dale seguimiento y ajusta

---

## Estrategias de migración

### Trasladar sin cambios (*lift and shift*)
Mover la base de datos existente tal como está a la nube.
- El enfoque más rápido
- Requiere cambios mínimos

### Cambiar de plataforma (*re-platform*)
Hacer optimizaciones menores durante la migración.
- Usar servicios administrados
- Actualizar las cadenas de conexión

### Rediseñar (*re-architect*)
Rediseñar para aprovechar las funciones propias de la nube.
- Arquitectura de microservicios
- Bases de datos sin servidor
- El mayor esfuerzo y el mayor beneficio

---

## Enfoques híbridos

Muchas organizaciones usan un modelo **híbrido**:
- Los datos críticos en las instalaciones propias
- El desarrollo y las pruebas en la nube
- La recuperación ante desastres en la nube
- Las aplicaciones nuevas, nativas de la nube

---

## Resumen

- Las bases de datos en la nube eliminan la administración de la infraestructura
- Proveedores principales: AWS, Google Cloud, Azure
- Beneficios: escalabilidad, disponibilidad, eficiencia de costos
- Considera la seguridad, el cumplimiento normativo y los factores de costo
- La migración puede ser gradual o de una sola vez

```{admonition} Datos y sociedad
:class: seealso
Trasladar la base de datos de usuarios de una biblioteca a la nube la lleva al edificio de otra organización, a veces en otro estado o país, bajo un contrato que los usuarios nunca ven. Preguntas para cualquier proveedor: ¿Dónde se guardan los datos? ¿Quién en la empresa puede leerlos? ¿Qué pasa con ellos si termina el contrato? ¿Nos avisarán si las autoridades los solicitan? (El módulo 14 trata la Ley de Confidencialidad de los Registros de Bibliotecas de Illinois).
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los servicios de bases de datos en la nube ya incluyen asistentes de IA, ajuste automático y consultas en lenguaje natural.

**Lo que necesitas saber para revisarlas.** A dónde van los datos. Una función de IA puede enviar tu esquema, tus consultas o tus datos al modelo de otra empresa.

**Pruébalo.** Agrega preguntas sobre IA a tu lista para un proveedor de nube: ¿qué se envía al modelo, se guarda y se usa para entrenarlo? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Rob & Coronel, *Database Systems*, capítulo 15, "Database Connectivity and Web Technologies" (en Canvas)
- WeAreBrain. [Cloud-based vs traditional databases: Which one should you choose?](https://wearebrain.com/blog/cloud-based-vs-traditional-databases-comparison) (en inglés)

---

**Siguiente módulo:** [Integración de Python y PostgreSQL](../module10/overview.md)
