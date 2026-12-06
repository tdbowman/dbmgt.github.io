# Seguridad y privacidad de las bases de datos

La **seguridad** mantiene los datos lejos de quienes no deben tenerlos e impide que se modifiquen o se destruyan. La **privacidad** hace una pregunta previa: ¿deberíamos tener estos datos en absoluto, y qué podemos hacer con ellos? A las bibliotecas les importan profundamente ambas. Los registros de lectura revelan preocupaciones de salud, preguntas religiosas, inquietudes migratorias e intereses políticos, y los bibliotecarios han defendido la privacidad de los lectores durante generaciones.

Este capítulo trata ambas, usando la base de datos de la PLPL.

```sql
SET search_path TO library;
```

## Por qué importa

- **Las filtraciones dañan a las personas.** Los nombres, las direcciones y los historiales de lectura filtrados pueden exponer a los usuarios a la vergüenza, la discriminación, el acoso o algo peor.
- **Hay leyes que aplican.** En Illinois, la Ley de Confidencialidad de los Registros de Bibliotecas (*Library Records Confidentiality Act*) hace confidenciales los registros de inscripción y de circulación de una biblioteca (más abajo).
- **La confianza es la moneda de la biblioteca.** La gente deja de tomar libros, de buscar y de hacer preguntas si cree que alguien la está vigilando.

## Autenticación y autorización

| | Pregunta | Herramientas de PostgreSQL |
|---|---|---|
| **Autenticación** | ¿Quién eres? | Contraseñas (`scram-sha-256`), certificados, inicio de sesión único |
| **Autorización** | ¿Qué puedes hacer? | Roles, `GRANT` / `REVOKE`, vistas, seguridad a nivel de fila |

### Autenticación con contraseña

PostgreSQL guarda y comprueba las contraseñas con el método que se configura en `pg_hba.conf`. Usa **`scram-sha-256`**, el predeterminado desde PostgreSQL 14. El método `md5`, más antiguo, está obsoleto: desde PostgreSQL 19, un inicio de sesión exitoso con `md5` produce una advertencia, y el método se eliminará en una versión futura. (Consulta [Instalar PostgreSQL](../module01/setup-postgresql.md)).

## Roles y privilegios

En PostgreSQL, tanto los usuarios como los grupos son **roles**. Un rol con `LOGIN` puede conectarse; un rol sin él funciona como grupo. Otorga los privilegios a los roles de grupo y luego haz miembros a las personas. Cuando alguien cambia de puesto, cambias una sola pertenencia en lugar de docenas de permisos.

```sql
BEGIN;   -- prueba todo lo de abajo y luego haz ROLLBACK al final

-- Roles de grupo (sin inicio de sesión)
CREATE ROLE circ_staff NOLOGIN;      -- mostrador de circulación
CREATE ROLE volunteer  NOLOGIN;      -- voluntarios de los programas

-- Una persona (puede iniciar sesión) que pertenece a un grupo
CREATE ROLE southside_clerk LOGIN PASSWORD 'change-me-123' IN ROLE circ_staff;

-- Permitir que los grupos vean el esquema
GRANT USAGE ON SCHEMA library TO circ_staff, volunteer;

-- El personal de circulación gestiona los préstamos y las reservas, y puede leer el catálogo
GRANT SELECT, INSERT, UPDATE ON loans, holds TO circ_staff;
GRANT SELECT ON items, titles, branches TO circ_staff;
```

El **principio de privilegios mínimos**: dale a cada rol solo lo que requiere su trabajo. El personal de circulación no puede hacer `DELETE` sobre los préstamos, y nadie salvo los administradores puede hacer `DROP` de nada.

```sql
-- Quitar un privilegio
REVOKE UPDATE ON holds FROM circ_staff;
```

### Privilegios a nivel de columna

El personal de circulación necesita identificar a los usuarios, pero no leer su correo ni su año de nacimiento:

```sql
GRANT SELECT (patron_id, display_name, card_number, home_branch_id, card_status)
    ON patrons TO circ_staff;
```

Pedir cualquier otra columna se rechaza:

```sql
SAVEPOINT before_test;                    -- si no, el error de abajo abortaría nuestra transacción
SET ROLE southside_clerk;                 -- actuar como la persona del mostrador
SELECT email FROM patrons LIMIT 1;
-- ERROR:  permission denied for table patrons
ROLLBACK TO before_test;                  -- recuperarse del error (esto también deshace el SET ROLE)
```

Como estamos dentro de una transacción, el error cancelaría todo lo que hemos hecho hasta ahora. `SAVEPOINT` / `ROLLBACK TO` nos permite recuperarnos solo de esta sentencia.

### Las vistas como frontera de seguridad

Los voluntarios no tienen ningún acceso a `patrons`, solo a una vista que muestra lo que su trabajo necesita (recuerda [Vistas](../module08/views-indexes.md)):

```sql
CREATE VIEW patron_directory AS
SELECT patron_id, display_name, home_branch_id
FROM patrons;

GRANT SELECT ON patron_directory TO volunteer;
```

### Seguridad a nivel de fila

Los privilegios de columna controlan *qué columnas* ve un rol. La **seguridad a nivel de fila** (*row-level security*, RLS) controla *qué filas*. Supón que el personal de cada sucursal solo debe ver a los usuarios cuya sucursal principal es la suya:

```sql
CREATE TABLE staff_branches (
    role_name  text    PRIMARY KEY,
    branch_id  integer NOT NULL REFERENCES branches (branch_id)
);
INSERT INTO staff_branches VALUES ('southside_clerk', 6);
GRANT SELECT ON staff_branches TO circ_staff;

ALTER TABLE patrons ENABLE ROW LEVEL SECURITY;

CREATE POLICY branch_patrons ON patrons
    FOR SELECT TO circ_staff
    USING (home_branch_id = (SELECT branch_id FROM staff_branches WHERE role_name = current_user));

SET ROLE southside_clerk;
SELECT count(*) FROM patrons;             -- solo los 1,028 usuarios de Southside, no los 4,000
RESET ROLE;

ROLLBACK;
```

Los propietarios de las tablas y los superusuarios se saltan la RLS, así que prueba las políticas cambiando al rol restringido (`SET ROLE`), como arriba.

## Inyección de SQL

La **inyección de SQL** es uno de los ataques más comunes y dañinos contra las aplicaciones respaldadas por bases de datos. Ocurre cuando un programa construye el SQL pegando lo que escribe el usuario dentro de una cadena.

```python
# NUNCA HAGAS ESTO
card = input("Card number: ")
cur.execute(f"SELECT * FROM library.patrons WHERE card_number = '{card}'")
```

Si alguien escribe `' OR '1'='1`, la consulta se convierte en:

```sql
SELECT * FROM library.patrons WHERE card_number = '' OR '1'='1';
```

`'1'='1'` siempre es verdadero, así que el programa devuelve **todos los usuarios**. Otras entradas pueden eliminar tablas o leer contraseñas.

### Prevención: consultas parametrizadas

Envía el SQL y los valores **por separado**. La base de datos trata el valor como datos, nunca como código:

```python
import psycopg

with psycopg.connect("dbname=library_db user=postgres") as conn:
    card = input("Card number: ")
    rows = conn.execute(
        "SELECT display_name FROM library.patrons WHERE card_number = %s",
        (card,),                     # el valor viaja por separado
    ).fetchall()
```

Todas las bibliotecas de bases de datos tienen un equivalente; `text("... WHERE card_number = :card")` de SQLAlchemy con `{"card": card}` funciona igual. Además: valida la entrada (un número de tarjeta tiene 14 dígitos), conéctate con un rol de privilegios mínimos y nunca muestres a los usuarios los errores crudos de la base de datos. Consulta [Python y PostgreSQL](../module10/python-postgresql.md).

(passwords-hash-dont-encrypt)=
## Contraseñas: hash, no cifrado

Si tu aplicación guarda las contraseñas de los usuarios (por ejemplo, la página de inicio de sesión de la Tarea 2), guarda un **hash**, nunca la contraseña misma, y nunca una copia cifrada que se pueda descifrar.

Un buen hash de contraseña es:

- **de un solo sentido**: puedes comprobar una contraseña contra él, pero no recuperar la contraseña;
- **con sal**: se mezcla un valor aleatorio, para que dos usuarios con la misma contraseña obtengan hashes distintos;
- **lento**: costoso a propósito, para que los atacantes no puedan probar miles de millones de intentos. Usa **bcrypt**, **scrypt** o **Argon2**, no MD5 ni SHA-256 simple.

Normalmente tu aplicación calcula el hash. La extensión `pgcrypto` de PostgreSQL también puede hacerlo:

```sql
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE practice_accounts (
    account_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username       VARCHAR(60) NOT NULL UNIQUE,
    password_hash  TEXT        NOT NULL
);

-- Guardar: bcrypt con una sal aleatoria nueva
INSERT INTO practice_accounts (username, password_hash)
VALUES ('maya', crypt('correct horse battery staple', gen_salt('bf')));

-- Comprobar un intento de inicio de sesión: volver a calcular el hash del intento usando el hash guardado como sal
SELECT username,
       password_hash = crypt('correct horse battery staple', password_hash) AS password_ok
FROM practice_accounts
WHERE username = 'maya';
```

## Cifrado

| | Protege contra | Cómo |
|---|---|---|
| **En tránsito** | Alguien que lee el tráfico de la red | Conexiones TLS/SSL (`sslmode=require` en los parámetros de conexión; las bases de datos en la nube lo exigen) |
| **En reposo** | Un disco o un respaldo robados | Cifrado del disco o del sistema de archivos, respaldos cifrados; los proveedores de la nube lo hacen por defecto |
| **A nivel de columna** | Un usuario de la base de datos o un atacante que puede leer la tabla | Cifrar valores específicos (p. ej., `pgp_sym_encrypt` de `pgcrypto`), guardando la clave fuera de la base de datos |

El cifrado protege los datos de las personas externas; no ayuda si los datos nunca debieron recogerse. Esa es la pregunta de la privacidad.

## Privacidad

### Los registros de las bibliotecas en Illinois

La **Ley de Confidencialidad de los Registros de Bibliotecas** de Illinois (75 ILCS 70) declara confidenciales los **registros de inscripción** de una biblioteca (la información que una persona debe dar para poder tomar materiales en préstamo) y sus **registros de circulación** (la información que identifica quién tomó prestados determinados materiales). Se aplica a las bibliotecas públicas y a las bibliotecas de instituciones educativas y de otro tipo, incluida la de Dominican. Las bibliotecas solo pueden publicar informes estadísticos cuando no se pueda identificar a ninguna persona, y la ley limita estrictamente lo que se puede entregar a las autoridades sin una orden judicial. La mayoría de los estados de EE. UU. tienen una ley parecida, y la *Library Bill of Rights* de la ALA considera la privacidad esencial para la libertad intelectual.

Para quienes diseñan bases de datos, la línea de la ley es clara: **los conteos por sucursal están bien; cualquier cosa que vincule a una persona con lo que lee está protegida.**

### Minimización y retención de datos

La medida de privacidad más eficaz es no guardar los datos en absoluto:

- **Recoge solo lo que necesitas.** ¿La biblioteca necesita la fecha de nacimiento completa de un usuario, o solo saber si es menor de 18 años?
- **Consérvalo solo mientras lo necesites.** Muchas bibliotecas borran el vínculo entre un usuario y un préstamo en cuanto se devuelve el ejemplar (a menos que el usuario elija conservar su historial de lectura).
- **Agrega o desidentifica los datos para el análisis.** Los conteos mensuales de préstamos por sucursal responden la mayoría de las preguntas de planificación sin identificar a nadie.

En SQL, "olvidar quién lo tomó prestado" podría verse así. (El esquema de la PLPL exige `patron_id`, así que un diseño real lo haría admitir nulos o pasaría el historial de préstamos a una tabla aparte y anonimizada).

```text
-- Break the link between returned loans and patrons after 30 days
UPDATE loans SET patron_id = NULL
WHERE returned_at < now() - INTERVAL '30 days';
```

```{admonition} Datos y sociedad
:class: seealso
La privacidad y la equidad pueden tirar en direcciones opuestas. El Laboratorio de justicia del módulo 13 necesitaba datos por barrio sobre las multas y el uso de las computadoras para mostrar a quién se estaba atendiendo mal. Borrarlo todo habría ocultado esas desigualdades; conservarlo todo sobre todos expondría a los usuarios. La solución habitual es conservar datos **agregados o desidentificados** para la planificación y el análisis de equidad, y borrar pronto los registros de lectura **individuales**. Decídelo de manera deliberada, ponlo por escrito como política y hazlo cumplir en el esquema.
```

### Leyes de privacidad más allá de las bibliotecas

| Ley | Dónde | Ideas clave |
|---|---|---|
| **RGPD (GDPR)** | Unión Europea | Base legal para el tratamiento; minimización de datos; derechos de acceso, rectificación y supresión; notificación de filtraciones en 72 horas |
| **CCPA / CPRA** | California | Derecho a saber, eliminar, corregir y oponerse a la venta o al intercambio de la información personal |
| **FERPA** | Educación en EE. UU. | Protege los expedientes educativos de los estudiantes; importa a las bibliotecas escolares y académicas |
| **HIPAA** | Salud en EE. UU. | Protege la información de salud que tienen los proveedores y las aseguradoras |

Cada una se traduce en requisitos para la base de datos: saber **dónde** viven los datos personales, poder **encontrar y exportar** los datos de una persona, poder **eliminarlos** en todas partes (incluidos los respaldos y las réplicas) y llevar una **bitácora de auditoría**.

## Registros de auditoría

Un registro de auditoría anota quién hizo qué y cuándo. El capítulo de [Disparadores](../module08/triggers.md) construyó uno para los cambios a los usuarios. Para la seguridad, registra también:

- los inicios de sesión y los intentos fallidos (la configuración `log_connections` de PostgreSQL);
- los cambios a los roles y a los privilegios;
- el **acceso** a los datos sensibles, no solo los cambios (la extensión `pgaudit` puede registrar los `SELECT`).

Recuerda la concesión del módulo 8: un registro de auditoría es en sí mismo un conjunto de datos sensibles. Protégelo, limita quién puede leerlo y decide cuánto tiempo conservarlo.

## Lista de comprobación de seguridad

**Base de datos:** contraseñas `scram-sha-256` robustas; roles con privilegios mínimos; nada de cuentas compartidas; RLS o vistas para los datos sensibles; TLS en las conexiones; parches aplicados (PostgreSQL publica correcciones de seguridad con regularidad); respaldos cifrados y probados.

**Aplicación:** consultas parametrizadas en todas partes; contraseñas con hash; validación de la entrada; privilegios mínimos en la base de datos para el inicio de sesión de la propia aplicación; ningún secreto en el código fuente.

**Organización:** políticas escritas de retención y de privacidad; capacitación del personal; revisiones periódicas de los accesos; un plan de respuesta a incidentes.

## Práctica

1. Crea un rol `reference_staff` que pueda leer `titles`, `items` y `subjects`, pero nada sobre los usuarios. Pruébalo con `SET ROLE`.
2. Escribe una política de RLS para que el personal de circulación solo pueda ver los préstamos hechos en su propia sucursal.
3. ¿Qué columnas de la PLPL clasificarías como "registros de inscripción" y cuáles como "registros de circulación" según la ley de Illinois? ¿Qué informes podría publicar la biblioteca?
4. Diseña una política de retención para `computer_sessions`. ¿Qué se debe conservar, por cuánto tiempo y en qué forma?

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los agentes de IA ya pueden leer y modificar bases de datos en nombre de alguien, y los atacantes pueden esconder instrucciones en el texto que lee el agente (*inyección de instrucciones*, o *prompt injection*).

**Lo que necesitas saber para revisarlas.** Los roles, el mínimo privilegio y las leyes de confidencialidad. Una herramienta de IA nunca debe tener más acceso a la base de datos del que su tarea requiere, y los registros de usuarios nunca deben pegarse en una herramienta de IA pública.

**Pruébalo.** Enumera las columnas de PLPL que nunca pegarías en un chat de IA y luego escribe las sentencias `GRANT` para un rol de solo lectura que una herramienta de informes con IA pueda usar sin peligro. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Illinois Compiled Statutes, [75 ILCS 70: Library Records Confidentiality Act](https://ilga.gov/legislation/ilcs/ilcs3.asp?ActID=1004) (en inglés)
- American Library Association, [Library Bill of Rights](https://www.ala.org/advocacy/intfreedom/librarybill) y *Privacy: An Interpretation of the Library Bill of Rights*
- Documentación de PostgreSQL: [Database Roles](https://www.postgresql.org/docs/current/user-manag.html), [Privileges](https://www.postgresql.org/docs/current/ddl-priv.html), [Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), [pgcrypto](https://www.postgresql.org/docs/current/pgcrypto.html)
- OWASP. [SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)

---

**Fin del curso.** ¡Gracias por recorrer este libro!
