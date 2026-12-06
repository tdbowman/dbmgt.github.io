# Instalar PostgreSQL

## ¿Qué es PostgreSQL?

PostgreSQL (a menudo llamado "Postgres") es un sistema de gestión de bases de datos relacionales potente y de código abierto. Lo usan empresas como Apple, Netflix, Spotify e Instagram.

### ¿Por qué PostgreSQL?

- **Gratuito y de código abierto**: no hay que pagar licencias
- **Apegado a los estándares**: sigue muy de cerca los estándares de SQL
- **Lleno de funciones**: admite funciones avanzadas como JSON, búsqueda de texto completo y SIG
- **Confiable**: más de 30 años de desarrollo
- **Muy usado**: lo que aprendas te servirá en cualquier trabajo

---

## Guía de instalación

### Windows

1. **Descarga el instalador**
   - Ve a [postgresql.org/download/windows](https://www.postgresql.org/download/windows/)
   - Haz clic en "Download the installer"
   - Elige la versión más reciente (**PostgreSQL 19**, publicada en noviembre de 2026). La versión 18 también sirve para todo lo que hay en este libro.

2. **Ejecuta el instalador**
   - Haz doble clic en el archivo `.exe` que descargaste
   - Haz clic en "Next" en las pantallas de bienvenida

3. **Elige la carpeta de instalación**
   - La opción predeterminada suele estar bien: `C:\Program Files\PostgreSQL\19`
   - Haz clic en "Next"

4. **Selecciona los componentes**
   - Deja seleccionados todos los componentes:
     - ✅ PostgreSQL Server
     - ✅ pgAdmin 4 (opcional; usamos DBeaver, pero no estorba)
     - ✅ Stack Builder (opcional)
     - ✅ Command Line Tools (**obligatorio**: te da `psql` y `pg_dump`)
   - Haz clic en "Next"

5. **Elige la carpeta de datos**
   - La opción predeterminada está bien
   - Haz clic en "Next"

6. **Define la contraseña**
   - **IMPORTANTE:** ¡elige una contraseña que vayas a recordar!
   - Es la contraseña del superusuario `postgres`
   - Anótala en un lugar seguro
   - Haz clic en "Next"

7. **Elige el puerto**
   - Puerto predeterminado: `5432`
   - Déjalo así, a menos que tengas un conflicto
   - Haz clic en "Next"

8. **Termina la instalación**
   - Haz clic en "Next" en las pantallas restantes
   - Haz clic en "Finish"

```{warning}
¡Recuerda tu contraseña! La necesitarás para conectarte a PostgreSQL.
```
<br>
<br>
### macOS

#### Opción 1: Postgres.app (recomendada)

1. **Descarga Postgres.app**
   - Ve a [postgresapp.com](https://postgresapp.com/)
   - Haz clic en "Download"
   - Muévela a tu carpeta Aplicaciones (Applications)

2. **Abre Postgres.app**
   - Ábrela desde Aplicaciones
   - Haz clic en "Initialize" para crear un servidor nuevo
   - Haz clic en "Start" para poner en marcha el servidor

3. **Configura la línea de comandos (opcional)**
   ```bash
   sudo mkdir -p /etc/paths.d && echo /Applications/Postgres.app/Contents/Versions/latest/bin | sudo tee /etc/paths.d/postgresapp
   ```

#### Opción 2: Homebrew

```bash
# Si hace falta, instala primero Homebrew: https://brew.sh
brew search postgresql          # busca el número de la versión más reciente
brew install postgresql@19
brew services start postgresql@19
```
<br>
<br>
### Linux (Ubuntu/Debian)

```bash
# Actualizar la lista de paquetes
sudo apt update

# Instalar PostgreSQL
sudo apt install postgresql postgresql-contrib

# Iniciar el servicio
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Definir una contraseña para el usuario postgres
sudo -u postgres psql
ALTER USER postgres PASSWORD 'your_password';
\q
```

---

## Verificar la instalación

### Windows
1. Abre "SQL Shell (psql)" desde el menú Inicio
2. Presiona Enter para aceptar los valores predeterminados de Server, Database, Port y Username
3. Escribe tu contraseña cuando te la pida
4. Deberías ver el indicador `postgres=#`

### macOS/Linux
1. Abre la Terminal
2. Escribe: `psql -U postgres`
3. Escribe tu contraseña
4. Deberías ver el indicador `postgres=#`

### Comandos de prueba

Una vez conectado, prueba estos comandos:

```sql
-- Mostrar la versión de PostgreSQL
SELECT version();

-- Listar todas las bases de datos
\l

-- Salir
\q
```

---

## Crear tu primera base de datos

Creemos una base de datos para este curso:

Primero, conéctate desde tu terminal (o abre **SQL Shell (psql)** en Windows):

```bash
psql -U postgres
```

Después, en el indicador `postgres=#`:

```sql
-- Crear la base de datos que usamos a lo largo del libro
CREATE DATABASE library_db;

-- Listar las bases de datos para confirmar
\l

-- Conectarse a la nueva base de datos
\c library_db
-- Deberías ver: You are now connected to database "library_db"
```

```{note}
Las líneas que empiezan con `\` (como `\l` y `\c`) son **metacomandos de psql**, no SQL. Funcionan en psql, pero no en DBeaver. En DBeaver creas bases de datos y cambias de una a otra con el ratón, como muestra el siguiente capítulo.
```

En [La base de datos del curso](course-database.md) cargarás en `library_db` el ejemplo principal del curso, la base de datos de la Biblioteca Pública Prairie Lakes.

---

## Parámetros de conexión comunes

Para conectarte a PostgreSQL normalmente necesitarás:

| Parámetro | Valor predeterminado |
|---------|--------------|
| Host | `localhost` |
| Puerto (Port) | `5432` |
| Base de datos (Database) | `postgres` (predeterminada) o el nombre de tu base de datos |
| Usuario (Username) | `postgres` |
| Contraseña (Password) | La que definiste durante la instalación |

---

## Solución de problemas

### Error "Connection refused"
- Asegúrate de que el servicio de PostgreSQL esté en ejecución
- Windows: busca "postgresql-x64-19" en la aplicación Servicios
- macOS: asegúrate de que Postgres.app esté abierta
- Linux: `sudo systemctl status postgresql`

### "Password authentication failed"
- Revisa bien tu contraseña
- Asegúrate de usar el nombre de usuario correcto (`postgres`)

### "Port already in use"
- Otra aplicación está usando el puerto 5432
- Cierra esa aplicación o usa otro puerto

### ¿Necesitas restablecer la contraseña?

**Windows:**
1. Edita `pg_hba.conf` (en la carpeta de datos de PostgreSQL)
2. Cambia temporalmente `scram-sha-256` por `trust` (solo en las líneas de `127.0.0.1` y `::1`)
3. Reinicia el servicio de PostgreSQL
4. Conéctate y define una contraseña nueva: `ALTER USER postgres PASSWORD 'newpassword';`
5. Vuelve a poner `scram-sha-256` en `pg_hba.conf`
6. Reinicia PostgreSQL

```{warning}
Nunca dejes `trust` configurado. Permite que cualquier persona en tu computadora se conecte como superusuario sin contraseña.
```

### Una nota sobre las contraseñas `md5`

Los tutoriales antiguos te dicen que uses `md5` en `pg_hba.conf`. No lo hagas. El método moderno de contraseñas de PostgreSQL es **`scram-sha-256`**, que es el predeterminado desde la versión 14. En PostgreSQL 19, iniciar sesión con una contraseña `md5` ahora genera una advertencia, porque `md5` está obsoleto y se eliminará en una versión futura. Si ves esa advertencia, restablece tu contraseña (paso 4 de arriba) y asegúrate de que `pg_hba.conf` diga `scram-sha-256`. Volvemos al *porqué* de esto en el [módulo 14](../module14/security-privacy.md).

---

## Resumen

Ya instalaste PostgreSQL y puedes:
- ✅ Iniciar el servidor de PostgreSQL
- ✅ Conectarte con psql
- ✅ Crear una base de datos nueva

---

**Siguiente:** [Instalar DBeaver](setup-dbeaver.md)

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los asistentes de IA escriben pasos de instalación en segundos, a menudo para otro sistema operativo, una versión anterior de PostgreSQL o una configuración que no es la tuya.

**Lo que necesitas saber para revisarlas.** Qué hace cada paso de este capítulo: la versión que instalaste, dónde está `psql`, el puerto 5432 y qué protege la contraseña de `postgres`.

**Pruébalo.** Pregúntale a una IA cómo instalar PostgreSQL en tu computadora. Compara sus pasos con este capítulo y anota uno que haya hecho mal, omitido o agregado. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

