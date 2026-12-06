# Introducción a la Gestión de Bases de Datos

```{image} images/cover.jpg
:alt: Gestión de Bases de Datos, de Timothy D. Bowman. INF 251 / IM 751 / LIS 751, primavera de 2027. Edición en español
:width: 340px
:align: center
```

Te damos la bienvenida a **Introducción a la Gestión de Bases de Datos**, un libro de texto interactivo en línea para los cursos INF 251 / IM 751 / LIS 751 de la Escuela de Estudios de la Información (School of Information Studies).

```{admonition} Edición en español
:class: note
Esta es la edición en español del libro. El código SQL, los nombres de las tablas y columnas y los datos de ejemplo son idénticos a los de la [edición en inglés](https://tdbowman.github.io/dbmgt.github.io/), así que puedes trabajar con cualquiera de las dos o pasar de una a otra. Esta traducción está en revisión; si encuentras un error o algo que no se entiende, avísale a tu profesor.
```

```{admonition} Información del curso
:class: tip
**Profesor:** Dr. Timothy D. Bowman  
**Semestre:** primavera de 2027  
**Modalidad:** híbrida (en línea y sesiones presenciales)
```

## Acerca de este libro

Este libro ofrece una introducción completa a los conceptos, el diseño y la implementación de bases de datos. Ya sea que estés comenzando tus estudios de licenciatura en la gestión de datos o que seas estudiante de posgrado y quieras aplicar los principios de las bases de datos a la recuperación y el procesamiento de información, este libro te guiará por los conceptos fundamentales y las habilidades prácticas que necesitas.

## Lo que aprenderás

Al terminar este curso, podrás:

::::{grid} 2

:::{grid-item-card} 📊 Modelado de datos
Comprender el modelado de datos y las estructuras de las bases de datos, incluidos los diagramas entidad-relación y las técnicas de normalización.
:::

:::{grid-item-card} 🗄️ Implementación de un SGBD relacional
Comprender los sistemas de gestión de bases de datos relacionales e implementarlos con PostgreSQL.
:::

:::{grid-item-card} 💻 Dominio de SQL
Escribir consultas SQL, desde sentencias SELECT básicas hasta JOIN avanzados, subconsultas, disparadores (triggers) y procedimientos almacenados.
:::

:::{grid-item-card} 🌐 Integración web
Crear aplicaciones web basadas en bases de datos con Python y Flask.
:::

::::

## Primero los fundamentos: bases de datos e IA

Los asistentes de IA ya pueden diseñar esquemas, escribir SQL, ajustar consultas y construir aplicaciones de bases de datos. Son rápidos, fluidos y a menudo se equivocan de maneras que solo nota quien conoce los fundamentos: una clave primaria que excluye a personas, un JOIN que descarta los vecindarios sin sucursal, un índice que no acelera nada, un script que construye SQL con lo que escribe el usuario.

Por eso este libro enseña primero los fundamentos. Tienes que entender la gestión de bases de datos para aprovechar al máximo las herramientas de IA para bases de datos, y para saber cuándo no confiar en ellas. Cada capítulo termina con una **comprobación de IA** (*AI check*): qué hacen las herramientas de IA con el tema del capítulo, qué necesitas saber para revisar su trabajo y un breve ejercicio para probar. Consulta la política de uso de IA del curso para saber qué está permitido en los trabajos calificados.

## Estructura del curso

El curso está organizado en **14 módulos**, y cada uno se apoya en los anteriores:

| Parte | Módulos | Temas |
|------|---------|--------|
| **Fundamentos** | 1-4 | Introducción, por qué importan las bases de datos, modelo relacional, modelado entidad-relación, normalización, carga de datos |
| **SQL en la práctica** | 5-8 | SQL básico, DDL, SQL avanzado, funciones de ventana, vistas, disparadores, ajuste del rendimiento |
| **Aplicaciones** | 9-12 | Bases de datos en la nube, Python y Flask, planificación de una aplicación web, NoSQL, bases de datos vectoriales, inteligencia de negocios |
| **Bases de datos y sociedad** | 13-14 | Equidad y justicia, seguridad y privacidad |

```{note}
El curso empieza despacio y aumenta el ritmo poco a poco. Si ya tienes experiencia con bases de datos, los primeros módulos pueden servirte de repaso: ¡aprovecha ese tiempo para experimentar más allá de las tareas!
```

## Este libro es tu lectura obligatoria

Todo lo que necesitas para completar los ejercicios y las tareas está en este libro. Cada página de módulo termina con **Lecturas opcionales** de otros libros y de la web; léelas si quieres otra explicación o profundizar, pero no son obligatorias.

¿No sabes de qué capítulos depende una tarea? Consulta la [Guía de tareas](appendices/assignment-guide.md).

```{admonition} Datos y sociedad
:class: seealso
A lo largo del libro, recuadros como este conectan el material técnico con las personas a quienes describen los datos. El módulo 13 reúne todos estos hilos.
```

## Cómo usar este libro

Este libro interactivo combina:

- **📖 Contenido conceptual**: teoría y explicaciones en MyST Markdown
- **💻 Cuadernos interactivos**: práctica de SQL con celdas de código que puedes ejecutar
- **📝 Ejercicios**: problemas para reforzar lo que aprendes
- **🔗 Recursos externos**: enlaces a documentación y materiales complementarios

### Cómo ejecutar los ejemplos de código

Todos los ejemplos de SQL de los capítulos se ejecutan en **DBeaver** (o en `psql`) sobre la base de datos del curso en tu propia computadora.

Los cuadernos prácticos funcionan en dos lugares, y sus celdas de configuración detectan cuál estás usando:

1. **En tu propia computadora** (Jupyter, JupyterLab o VS Code), con el servidor PostgreSQL que instalaste en el Módulo 1. La celda de configuración te pide tu contraseña de PostgreSQL, crea la base de datos de práctica del cuaderno, y todo lo que crea se ve en DBeaver. Usa esta opción para los ejercicios y las tareas.
2. **En Google Colab**: haz clic en **Open in Colab** al principio de cualquier cuaderno. La celda de configuración instala un servidor PostgreSQL temporal dentro de tu sesión de Colab (alrededor de un minuto). No se instala nada en tu computadora, pero DBeaver no puede ver esa base de datos, y desaparece cuando termina la sesión.

## Software necesario

Durante el curso usarás:

- **PostgreSQL**: nuestro sistema de gestión de bases de datos relacionales
- **DBeaver**: una herramienta gratuita de administración de bases de datos
- **Jupyter Notebooks**: para practicar SQL de forma interactiva
- **Python** (en los últimos módulos): para la integración web

```{seealso}
Consulta [Instalar PostgreSQL](chapters/module01/setup-postgresql.md) e [Instalar DBeaver](chapters/module01/setup-dbeaver.md) para ver las instrucciones de instalación detalladas.
```

## Datos de ejemplo

A lo largo del curso trabajaremos con varios conjuntos de datos, entre ellos:

- **Biblioteca Pública Prairie Lakes** (nuestro ejemplo principal): sucursales, usuarios, ejemplares, préstamos, reservas, programas y sesiones en computadoras públicas. Construirás, consultarás, optimizarás y auditarás esta base de datos durante todo el curso. Consulta [La base de datos del curso](chapters/module01/course-database.md).
- **Base de datos de una cafetería**: transacciones, clientes, productos y personal de una cadena de cafeterías con varias sucursales, que usamos para la inteligencia de negocios
- **Conjuntos de datos públicos reales**: el uso de la Biblioteca Pública de San Francisco (Tarea 1), libros de Goodreads (Ejercicio 4) y otros que elegirás tú

## ¡Comencemos!

¿Todo listo? Empieza con la [descripción general del Módulo 1](chapters/module01/overview.md).

---

*Este libro se creó con [Jupyter Book](https://jupyterbook.org/) y [MyST Markdown](https://myst-parser.readthedocs.io/).*
