# Redactar informes técnicos

Las Tareas 1 y 3 piden un **informe técnico**. Un informe técnico no es un ensayo ni una bitácora de laboratorio. Es un documento escrito para un lector concreto que necesita **entender lo que encontraste y actuar en consecuencia**, y que no tiene tiempo de volver a hacer tu trabajo.

## Conoce a tu lector

Antes de escribir cualquier cosa, responde dos preguntas:

1. **¿Quién lo lee?** En la Tarea 1 es el consejo directivo de una biblioteca: personas inteligentes, ocupadas y que no son expertas en bases de datos. En la Tarea 3 es una líder técnica que sabe SQL y quiere pruebas de que tus cambios ayudaron.
2. **¿Qué hará con él?** ¿Decidir en qué gastar el dinero? ¿Aprobar un diseño? ¿Cambiar una política?

Escribe para esa persona. Un miembro del consejo necesita leer "Las visitas de fin de semana a la sucursal Mission crecieron 18% en dos años, más rápido que en cualquier otra sucursal", no una captura de pantalla con 40 filas de resultados de una consulta.

## Estructura

Usa encabezados. Alguien que lea solo los encabezados debería conocer la historia completa.

| Sección | Qué contiene | Extensión |
|---|---|---|
| **Portada** | Título, tu nombre, el curso, la fecha | |
| **Resumen ejecutivo** | Los 3 a 5 hallazgos más importantes y lo que recomiendas, en lenguaje claro. Escríbelo **al final**. | ½ página |
| **Introducción** | La pregunta o el problema, el conjunto de datos (fuente, tamaño, periodo) y el escenario | ½ página |
| **Datos y diseño** | Tu diagrama entidad-relación, cómo normalizaste (y hasta qué forma normal), las decisiones importantes de tipos y claves, y cada decisión de limpieza de datos | 1 página + diagrama |
| **Métodos** | Cómo respondiste cada pregunta: el enfoque, las tablas que intervienen, los supuestos | breve |
| **Hallazgos** | Una subsección por pregunta: la respuesta, la evidencia (una tabla o una gráfica) y el SQL en un apéndice o bloque de código | la mayor parte del informe |
| **Optimización** | Lo que ajustaste, con evidencia de `EXPLAIN ANALYZE` antes y después (consulta [Ajuste del rendimiento](../chapters/module08/performance-tuning.md)) | según haga falta |
| **Limitaciones** | Lo que los datos no pueden decirte y lo que podría estar mal | breve |
| **Recomendaciones / siguientes pasos** | Lo que debería hacer quien lee, con base en los hallazgos | breve |
| **Referencias** | En estilo APA, para todo lo que cites | |
| **Apéndice** | El SQL completo, tablas y capturas de pantalla adicionales | |

## Haz que los números signifiquen algo

Los conteos crudos rara vez significan algo para quien lee. Dale algo con qué compararlos:

| Débil | Fuerte |
|---|---|
| "Southside tuvo 15,188 préstamos". | "Southside atendió el 23.7% de todos los préstamos, más que cualquier otra sucursal, con la colección más pequeña del sistema". |
| "Hubo 3,179 multas". | "Las multas recayeron sobre los barrios de menores ingresos: los usuarios de Cedar Park recibieron unas 7 veces más multas por usuario que los de Old Town". |
| "La consulta ahora es más rápida". | "La consulta bajó de 1.88 ms a 0.09 ms (unas 20× más rápida) después de indexar `patron_id`". |

**Calcula en SQL, no a mano ni en Excel.** Usa `count()`, `sum()`, `avg()`, los porcentajes con funciones de ventana (`100.0 * count(*) / sum(count(*)) OVER ()`) y `round()`. Tu SQL es tu evidencia: cualquiera puede volver a ejecutarlo y obtener el mismo número.

**Ancla cada afirmación en un número.** "El uso aumentó mucho" invita a la pregunta "¿cuánto?". Respóndela antes de que quien lee la haga.

## Muestra bien la evidencia

- **Tablas de resultados**: recórtalas a las filas que importan, dales a las columnas nombres legibles (`AS "Loans per patron"`) y redondea con sensatez.
- **Gráficas**: una idea por gráfica; etiqueta los ejes y las unidades; ponle como título el hallazgo ("Las esperas de las reservas son más largas en Eastgate y Southside"), no el tema ("Esperas de las reservas por sucursal").
- **Capturas de pantalla**: solo cuando demuestren algo (una importación exitosa, un plan, un disparador que se activa). Asegúrate de que el texto sea **legible**: recorta de cerca y haz zoom. Una captura que obliga a quien lee a entrecerrar los ojos es peor que ninguna.
- **SQL**: dale un formato coherente, con una cláusula por línea y comentarios que expliquen el *porqué*. Pon las consultas largas en un apéndice y remite a ellas ("Consulta 3, Apéndice A").

## Escribe con honestidad sobre las limitaciones

Todo conjunto de datos tiene vacíos. Decirlo hace que tu informe sea **más** creíble, no menos:

- *Cobertura:* "El conjunto de datos incluye solo a los usuarios que se registraron después de 2003".
- *Definiciones:* "Una 'visita' es un préstamo; no se cuenta a las personas que solo fueron a usar las computadoras".
- *Calidad:* "312 registros no tenían sucursal y se excluyeron (0.4% del total)".
- *Causalidad:* "El uso aumentó después de la renovación, pero al mismo tiempo ocurrieron otros cambios, así que no podemos decir que la renovación causó el aumento".

## Lista de comprobación antes de entregar

- [ ] El resumen ejecutivo presenta hallazgos y recomendaciones que una persona no experta puede entender.
- [ ] Cada pregunta que planteaste tiene una respuesta con un número.
- [ ] Los conteos crudos van acompañados de porcentajes, promedios o comparaciones.
- [ ] Incluiste tu diagrama entidad-relación y coincide con tus tablas reales.
- [ ] Enumeraste cada decisión de limpieza.
- [ ] Las afirmaciones sobre el rendimiento tienen evidencia de antes y después.
- [ ] Todo el SQL se ejecuta de principio a fin en una base de datos **nueva** (¡pruébalo!).
- [ ] Las capturas de pantalla son legibles.
- [ ] Señalaste las limitaciones.
- [ ] Las citas y las referencias siguen el estilo APA.

## Lecturas opcionales

- The Institution of Engineering and Technology. *Technical report writing* (guía en PDF). [theiet.org](https://www.theiet.org/media/5182/technical-report-writing.pdf) (en inglés)
- American Psychological Association. *APA Style for beginners.* [apastyle.apa.org/beginners](https://apastyle.apa.org/beginners)
- Knaflic, C. N. (2015). *Storytelling with data: A data visualization guide for business professionals.* Wiley. (Publicado en español como *Storytelling con datos*).
