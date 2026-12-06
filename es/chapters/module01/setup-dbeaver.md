# Instalar DBeaver

## ¿Qué es DBeaver?

DBeaver es una herramienta universal y gratuita para gestionar bases de datos. Aunque puedes trabajar con PostgreSQL desde la línea de comandos (`psql`), DBeaver ofrece una interfaz gráfica que facilita:

- Explorar la estructura de las bases de datos
- Escribir y ejecutar consultas SQL
- Ver y editar datos
- Exportar resultados
- Administrar varias bases de datos

---

## Instalación

### Descargar DBeaver

1. Ve a [dbeaver.io/download](https://dbeaver.io/download/)
2. Descarga **DBeaver Community** (la versión gratuita)
3. Elige el instalador para tu sistema operativo

### Instalación en Windows

1. Ejecuta el archivo `.exe` que descargaste
2. Sigue el asistente de instalación
3. Acepta el acuerdo de licencia
4. Elige la carpeta de instalación (la predeterminada está bien)
5. Termina la instalación
6. Abre DBeaver

### Instalación en macOS

1. Abre el archivo `.dmg` que descargaste
2. Arrastra DBeaver a tu carpeta Aplicaciones
3. Abre DBeaver desde Aplicaciones
4. Si aparece un aviso de seguridad, ve a Configuración del Sistema → Privacidad y seguridad y haz clic en "Abrir de todos modos" ("Open Anyway")

### Instalación en Linux

**Ubuntu/Debian:**
```bash
# Agregar el repositorio
sudo add-apt-repository ppa:serge-rider/dbeaver-ce

# Actualizar e instalar
sudo apt update
sudo apt install dbeaver-ce
```

**O descarga el archivo .deb:**
```bash
# Descargar e instalar
wget https://dbeaver.io/files/dbeaver-ce_latest_amd64.deb
sudo dpkg -i dbeaver-ce_latest_amd64.deb
```

---

## Conectarse a PostgreSQL

### Paso 1: Crear una conexión nueva

1. Abre DBeaver
2. Haz clic en **Database** → **New Database Connection** (o en el ícono del enchufe)
3. Selecciona **PostgreSQL** en la lista
4. Haz clic en **Next**

### Paso 2: Escribir los datos de conexión

Completa los parámetros de conexión:

| Campo | Valor |
|-------|-------|
| Host | `localhost` |
| Port | `5432` |
| Database | `postgres` (o `coffee_shop_db` si ya la creaste) |
| Username | `postgres` |
| Password | Tu contraseña de PostgreSQL |

```{tip}
Marca "Save password locally" para no tener que escribirla cada vez.
```

### Paso 3: Probar la conexión

1. Haz clic en **Test Connection**
2. Si te pide descargar controladores (*drivers*), haz clic en **Download**
3. Deberías ver el mensaje "Connected"
4. Haz clic en **Finish**

### Paso 4: Explorar la conexión

En el panel izquierdo verás tu conexión. Despliégala para ver:
- **Databases**: la lista de todas las bases de datos
- **Schemas**: la organización dentro de cada base de datos
- **Tables**: tus tablas de datos
- **Views**: tablas virtuales (vistas)

---

## Recorrido por la interfaz de DBeaver

### Database Navigator (panel izquierdo)
- Explora todos los objetos de tu base de datos
- Haz clic derecho para ver los menús contextuales
- Arrastra tablas para ver sus relaciones

### Editor SQL (centro)
- Escribe consultas SQL
- Ejecútalas con Ctrl+Enter (Cmd+Enter en Mac)
- Usa varias pestañas para distintas consultas

### Panel de resultados (abajo)
- Consulta los resultados
- Edita los datos directamente
- Exporta a CSV, Excel, etc.

### Panel de propiedades (derecha, si está activado)
- Ve los detalles de cada objeto
- Revisa la estructura de las tablas
- Consulta las restricciones

---

## Ejecutar tu primera consulta

### Crear un script SQL

1. Haz clic derecho en tu conexión
2. Selecciona **SQL Editor** → **New SQL Script**
3. Se abre una nueva pestaña del editor

### Escribir y ejecutar SQL

Escribe esto en el editor:

```sql
-- Mostrar todas las bases de datos
SELECT datname FROM pg_database;
```

Ejecútalo:
- Presionando **Ctrl+Enter** (Cmd+Enter en Mac)
- O haciendo clic en el botón **Execute** (el ícono de reproducir)

### Ver los resultados

Los resultados aparecen en el panel debajo del editor.

---

## Funciones útiles de DBeaver

### Ejecutar varias sentencias

Escribe varias consultas separadas por punto y coma:

```sql
SELECT 1 + 1 AS sum;
SELECT NOW() AS current_time;
SELECT 'Hello, Database!' AS greeting;
```

- **Ctrl+Enter**: ejecuta la sentencia donde está el cursor
- **Alt+X**: ejecuta todas las sentencias

### Autocompletado

Mientras escribes, DBeaver sugiere:
- Nombres de tablas
- Nombres de columnas
- Palabras clave de SQL
- Funciones

Presiona **Tab** para aceptar una sugerencia.

### Dar formato al SQL

¿Tu SQL está desordenado? Selecciona el código y presiona **Ctrl+Shift+F** para darle un formato limpio.

### Exportar resultados

Después de ejecutar una consulta:
1. Haz clic derecho en el panel de resultados
2. Selecciona **Export Data**
3. Elige el formato (CSV, Excel, SQL, etc.)
4. Sigue el asistente

---

## Crear tablas con DBeaver

Además de escribir SQL, puedes crear tablas de forma visual:

1. Haz clic derecho en **Tables** en el navegador
2. Selecciona **Create New Table**
3. Agrega columnas con la interfaz gráfica
4. Define los tipos de datos y las restricciones
5. Haz clic en **Save** para crear la tabla

```{note}
En este curso usaremos ambos métodos. Escribir SQL es más rápido una vez que lo dominas, pero la interfaz gráfica te ayuda a aprender la estructura.
```

---

## Atajos de teclado

| Acción | Windows/Linux | macOS |
|--------|---------------|-------|
| Ejecutar la sentencia | Ctrl+Enter | Cmd+Enter |
| Ejecutar todo | Alt+X | Option+X |
| Nuevo script SQL | Ctrl+] | Cmd+] |
| Dar formato al SQL | Ctrl+Shift+F | Cmd+Shift+F |
| Autocompletar | Ctrl+Space | Ctrl+Space |
| Guardar | Ctrl+S | Cmd+S |
| Buscar | Ctrl+F | Cmd+F |

---

## Solución de problemas

### "Cannot connect to database"
- Asegúrate de que PostgreSQL esté en ejecución
- Verifica el host, el puerto, el usuario y la contraseña
- Revisa si un firewall está bloqueando la conexión

### "Driver not found"
- Haz clic en "Download" cuando te lo pida
- O ve a **Database** → **Driver Manager** → **PostgreSQL** → **Download**

### Tiempo de espera agotado (*timeout*)
- Aumenta el tiempo de espera en los parámetros de conexión
- Revisa tu conexión de red

---

## Resumen

Ya configuraste DBeaver y puedes:
- ✅ Conectarte a PostgreSQL
- ✅ Explorar la estructura de la base de datos
- ✅ Escribir y ejecutar consultas SQL
- ✅ Ver y exportar resultados

---

## ¿Qué sigue?

Ahora que tus herramientas están listas, ¡puedes aprender sobre el modelo relacional de datos en el [módulo 2](../module02/overview.md)!

Pero antes, completa el **Ejercicio 1** en Canvas para practicar lo que aprendiste.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Muchas herramientas de SQL ya ofrecen asistentes de IA que escriben consultas a partir de una descripción de lo que quieres.

**Lo que necesitas saber para revisarlas.** Qué envía ese asistente a un servicio externo: nombres de tablas y columnas, tus consultas y, a veces, tus resultados. Sábelo antes de activarlo.

**Pruébalo.** Revisa la configuración de DBeaver en busca de funciones de IA. Si activaras una, ¿qué saldría de tu computadora? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

