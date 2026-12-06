# Planificar una aplicación web respaldada por una base de datos

La Tarea 2 te pide **planificar** un sitio o una aplicación web que funcione con PostgreSQL: qué datos necesita, un diagrama entidad-relación en 3FN, el SQL de cada operación CRUD, una descripción de la interfaz y tus preocupaciones. Este capítulo recorre un plan de ejemplo completo, en el mismo orden, para que veas cómo se ve cada parte. Tu propio proyecto puede ser cualquier cosa (comercio electrónico, música, arte, un club, un pequeño negocio); el proceso es el mismo.

**El ejemplo: una aplicación para reservar el equipo del makerspace de la PLPL.** Los usuarios reservan impresoras 3D, máquinas de coser y laptops en su sucursal; el personal presta el equipo y registra su devolución.

## Paso 1: Objetivos y usuarios

Empieza por las personas, no por las tablas. ¿Quién usa la aplicación y qué debe poder hacer cada quien?

| Usuario | Necesita... |
|---|---|
| **Usuario de la biblioteca** | Explorar el equipo de una sucursal; ver cuándo está libre; reservar un horario; cancelar una reserva; ver sus reservas |
| **Personal** | Ver las reservas del día; prestar el equipo y registrar su devolución; registrar la capacitación obligatoria; marcar el equipo como fuera de servicio |
| **Gerente** | Ver el uso por sucursal y por tipo de equipo; detectar el equipo que nunca se usa |

Escribe cada necesidad como una breve **historia de usuario**: *"Como usuario, quiero ver qué máquinas de coser están libres el sábado para poder reservar una"*. Cada historia necesitará datos, y eso te dice qué guardar.

## Paso 2: Lo que deben contener los datos

Enumera los datos que necesita la aplicación, historia por historia:

- **Equipo**: tipo (impresora 3D...), qué sucursal, una etiqueta de inventario, estado (en servicio o no), si requiere capacitación.
- **Usuarios**: ya están en `library.patrons`, así que reutilízalos en lugar de duplicar nombres y tarjetas.
- **Reservas**: quién, qué equipo, hora de inicio y de fin, estado (reservada, prestada, devuelta, cancelada, no se presentó).
- **Capacitación**: qué usuarios están capacitados en qué tipos de equipo, y cuándo.

E igual de importante: lo que **no** vas a guardar. La aplicación no necesita las direcciones de los usuarios, sus fechas de nacimiento ni lo que hicieron con la impresora 3D.

## Paso 3: El diagrama entidad-relación (3FN)

```{mermaid}
erDiagram
    BRANCHES ||--o{ EQUIPMENT : "alberga"
    EQUIPMENT_TYPES ||--o{ EQUIPMENT : "clasifica"
    EQUIPMENT ||--o{ BOOKINGS : "se reserva en"
    PATRONS ||--o{ BOOKINGS : "hace"
    PATRONS ||--o{ TRAININGS : "completa"
    EQUIPMENT_TYPES ||--o{ TRAININGS : "requiere"
    EQUIPMENT_TYPES {
        int equipment_type_id PK
        varchar name UK
        boolean requires_training
        smallint max_hours
    }
    EQUIPMENT {
        int equipment_id PK
        int equipment_type_id FK
        int branch_id FK
        varchar asset_tag UK
        boolean in_service
    }
    BOOKINGS {
        int booking_id PK
        int equipment_id FK
        int patron_id FK
        tstzrange during
        varchar status
    }
    TRAININGS {
        int patron_id PK, FK
        int equipment_type_id PK, FK
        date completed_on
    }
```

Notas de diseño, del tipo que debe incluir tu informe:

- `trainings` es una **tabla de unión** (usuarios ↔ tipos de equipo, muchos a muchos) con una clave primaria compuesta.
- `requires_training` y `max_hours` pertenecen al **tipo**, no a cada máquina; guardarlos en `equipment` los repetiría y violaría la 3FN.
- `during` usa un **tipo de rango** para que una restricción de exclusión pueda impedir las reservas dobles (consulta [Tipos de datos personalizados](../module08/custom-types.md#range-types-a-built-in-bonus)).

## Paso 4: El esquema

```sql
CREATE SCHEMA IF NOT EXISTS makerspace;
SET search_path TO makerspace, library;
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE equipment_types (
    equipment_type_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name               VARCHAR(60) NOT NULL UNIQUE,
    requires_training  BOOLEAN     NOT NULL DEFAULT false,
    max_hours          SMALLINT    NOT NULL DEFAULT 2 CHECK (max_hours BETWEEN 1 AND 8)
);

CREATE TABLE equipment (
    equipment_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_type_id  INTEGER     NOT NULL REFERENCES equipment_types,
    branch_id          INTEGER     NOT NULL REFERENCES library.branches,
    asset_tag          VARCHAR(12) NOT NULL UNIQUE,
    in_service         BOOLEAN     NOT NULL DEFAULT true
);

CREATE TABLE bookings (
    booking_id    INTEGER     GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id  INTEGER     NOT NULL REFERENCES equipment,
    patron_id     INTEGER     NOT NULL REFERENCES library.patrons,
    during        TSTZRANGE   NOT NULL,
    status        VARCHAR(12) NOT NULL DEFAULT 'booked'
                  CHECK (status IN ('booked', 'checked_out', 'returned', 'cancelled', 'no_show')),
    EXCLUDE USING gist (equipment_id WITH =, during WITH &&) WHERE (status <> 'cancelled')
);

CREATE TABLE trainings (
    patron_id          INTEGER NOT NULL REFERENCES library.patrons,
    equipment_type_id  INTEGER NOT NULL REFERENCES equipment_types,
    completed_on       DATE    NOT NULL,
    PRIMARY KEY (patron_id, equipment_type_id)
);

CREATE INDEX ON bookings (patron_id);
CREATE INDEX ON equipment (branch_id);

INSERT INTO equipment_types (name, requires_training, max_hours)
VALUES ('3D printer', true, 4), ('Sewing machine', false, 2), ('Laptop', false, 3);

INSERT INTO equipment (equipment_type_id, branch_id, asset_tag)
VALUES (1, 1, 'MK-0001'), (2, 6, 'MK-0002'), (2, 6, 'MK-0003'), (3, 3, 'MK-0004');
```

## Paso 5: Un ejemplo de cada operación CRUD

Para cada operación, di qué hace el usuario, qué tablas intervienen y muestra el SQL.

### Crear: un usuario reserva una máquina de coser

*El usuario elige una máquina y un horario en la página de reservas y hace clic en **Reservar**.* Tablas: `bookings` (inserción), verificada contra `equipment_types` y `trainings`.

```sql
INSERT INTO bookings (equipment_id, patron_id, during)
VALUES (2, 42, '[2027-02-13 10:00, 2027-02-13 12:00)')
RETURNING booking_id;
```

Si otra persona ya tiene esa máquina en un horario que se traslapa, la restricción de exclusión lo rechaza, y la aplicación muestra "Ese horario está ocupado; prueba otro":

```sql
INSERT INTO bookings (equipment_id, patron_id, during)
VALUES (2, 77, '[2027-02-13 11:00, 2027-02-13 13:00)');
-- ERROR:  conflicting key value violates exclusion constraint "bookings_equipment_id_during_excl"
```

### Leer: qué está libre en una sucursal el sábado en la mañana

*El usuario elige una sucursal y un intervalo de tiempo.* Tablas: `equipment`, `equipment_types`, `bookings`.

```sql
SELECT e.asset_tag, t.name AS equipment_type
FROM equipment AS e
JOIN equipment_types AS t ON t.equipment_type_id = e.equipment_type_id
WHERE e.branch_id = 6
  AND e.in_service
  AND NOT EXISTS (
        SELECT 1 FROM bookings AS b
        WHERE b.equipment_id = e.equipment_id
          AND b.status <> 'cancelled'
          AND b.during && tstzrange('2027-02-13 09:00', '2027-02-13 12:00')
      )
ORDER BY t.name, e.asset_tag;
```

### Actualizar: el personal presta el equipo

*En el mostrador, el personal escanea la etiqueta de inventario y hace clic en **Prestar**.*

```sql
UPDATE bookings
SET status = 'checked_out'
WHERE booking_id = 1 AND status = 'booked'
RETURNING booking_id, status;
```

### Eliminar (o no): cancelar una reserva

*El usuario hace clic en **Cancelar** en su página de reservas.* En lugar de eliminar la fila, la marcamos como cancelada. El horario queda libre (la restricción de exclusión ignora las reservas canceladas) y la biblioteca puede seguir contando las cancelaciones.

```sql
UPDATE bookings
SET status = 'cancelled'
WHERE booking_id = 1 AND patron_id = 42 AND status = 'booked';
```

Las eliminaciones reales son para los datos que decidiste no conservar; por ejemplo, una regla de retención que borra las reservas de hace más de un año:

```sql
DELETE FROM bookings
WHERE upper(during) < TIMESTAMPTZ '2027-02-01' - INTERVAL '1 year';
```

## Paso 6: La interfaz

Describe cada pantalla en una o dos oraciones y cómo se relaciona con el SQL de arriba. Los bocetos (incluso fotos de dibujos en papel) ayudan.

| Pantalla | Muestra | Acciones | SQL |
|---|---|---|---|
| **Buscar equipo** | Selectores de sucursal y fecha; lista del equipo libre | Reservar | Consulta de lectura; Crear |
| **Mis reservas** | Las próximas reservas del usuario | Cancelar | Leer (por `patron_id`); Actualizar (cancelar) |
| **Vista del mostrador** (personal) | Las reservas del día en esta sucursal | Prestar / Registrar devolución / No se presentó | Actualizar `status` |
| **Informe de uso** (gerente) | Reservas por tipo, por sucursal y por mes | Exportar | Consulta de agregación |

Para el **inicio de sesión**, describe el formulario (número de tarjeta y NIP) y recuerda que los NIP y las contraseñas solo se guardan como **hashes con sal** (consulta [Seguridad y privacidad](../module14/security-privacy.md#passwords-hash-dont-encrypt)), y que el formulario se envía por HTTPS.

## Paso 7: Riesgos y preocupaciones

Tu plan debe cerrar con lo que podría salir mal. Para esta aplicación:

- **Seguridad**: todas las consultas están parametrizadas; los usuarios solo pueden ver y cancelar sus propias reservas (revisa `patron_id` en cada `UPDATE`); las páginas del personal requieren un rol de personal; la aplicación se conecta a PostgreSQL con un rol limitado, no como `postgres`.
- **Privacidad**: las reservas revelan cuándo está un usuario en la biblioteca y en qué está trabajando. Conserva solo lo necesario y depura las reservas antiguas según una política (es probable que la Ley de Confidencialidad de los Registros de Bibliotecas de Illinois proteja estos datos).
- **Integridad de los datos**: la propia base de datos impide las reservas dobles, no solo la aplicación; los requisitos de capacitación podrían hacerse cumplir con un disparador.
- **Accesibilidad y equidad**: la página de reservas debe funcionar en teléfonos y con lectores de pantalla. Las personas sin internet necesitan una forma de reservar en el mostrador. Si las impresoras 3D solo están en Central Library, ¿es justo para los usuarios de Southside?
- **Rendimiento**: los índices en `bookings(patron_id)` y el índice de la restricción de exclusión mantienen rápidas las búsquedas a medida que se acumulan las reservas.

## Tu plan para la Tarea 2: lista de comprobación

- [ ] Objetivos y usuarios, con algunas historias de usuario
- [ ] Los datos que necesita tu aplicación, y los que deliberadamente no recogerá
- [ ] Un diagrama entidad-relación en 3FN con claves, cardinalidad y al menos una tabla de unión si tu diseño la necesita
- [ ] Al menos un ejemplo de SQL de cada operación CRUD, cada uno con la acción del usuario, las tablas que intervienen y el cambio que produce
- [ ] Una descripción (y un boceto) de la interfaz
- [ ] Riesgos y preocupaciones: seguridad, privacidad, integridad, accesibilidad, equidad

```{admonition} Datos y sociedad
:class: seealso
Fíjate en que cancelar una reserva *actualiza* un estado en lugar de eliminar la fila. Esa decisión conserva un historial útil (¿con qué frecuencia se cancelan las reservas, y quién las cancela?), y también conserva los datos personales por más tiempo. La mayoría de las decisiones de diseño de una aplicación web son concesiones como esta. Nómbralas en tu plan y explica por qué elegiste lo que elegiste.
```

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** La IA redacta historias de usuario, listas de datos, DER y planes de aplicación completos.

**Lo que necesitas saber para revisarlas.** La minimización de datos y quiénes son tus usuarios. Los planes hechos con IA tienden a recopilar todo lo que algún día podría servir.

**Pruébalo.** Pregúntale a una IA qué datos necesita una aplicación de reserva de salas. Tacha cada campo que tus historias de usuario no requieran. ¿Qué riesgo de privacidad eliminaste? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Rob & Coronel, *Database Systems*, capítulo 15, "Database Connectivity and Web Technologies" (en Canvas)
- Nielsen Norman Group. [User stories](https://www.nngroup.com/articles/user-stories/) y otros artículos sobre la planificación de interfaces centradas en el usuario (en inglés)
- W3C Web Accessibility Initiative. [Introducción a la accesibilidad web](https://www.w3.org/WAI/fundamentals/accessibility-intro/es)
