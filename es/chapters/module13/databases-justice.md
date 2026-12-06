# Bases de datos, equidad y justicia

Durante todo el semestre, los recuadros de *Datos y sociedad* han hecho una pregunta: **¿quién está en estos datos, quién falta y quién lo decidió?** Este capítulo la responde directamente. Se organiza en torno a cinco temas y, para cada uno, nombra los conceptos de bases de datos que ya conoces y que lo convierten en un problema técnico además de social.

| Tema | Los conceptos de bases de datos que hay debajo |
|---|---|
| 1. Quién cuenta y cómo | Diseño del esquema, tipos de datos, restricciones, categorías, `NULL` |
| 2. La brecha digital | Acceso, interfaces, rendimiento, dónde se recogen los datos |
| 3. El sesgo en los datos y en los algoritmos | Datos históricos, variables sustitutas, agregación, combinaciones |
| 4. La desinformación y la alfabetización informacional | Procedencia, calidad de los datos, bitácoras de auditoría, autoridad |
| 5. Las políticas que clasifican a las personas | Reglas codificadas como consultas, umbrales, disparadores |

En el [Laboratorio de justicia](justice-lab.md) que sigue investigarás cada uno de estos temas con SQL en la base de datos de Prairie Lakes.

## 1. Quién cuenta y cómo

> Los sistemas de clasificación se vuelven "invisibles, borrados por su propio éxito". (Paráfrasis de Bowker y Star, *Sorting Things Out*, 1999).

Cada tabla es un sistema de clasificación. Cuando eliges las columnas, los tipos y los valores permitidos, decides qué clases de personas y de cosas puede reconocer el sistema. Las personas que encajan en las categorías se vuelven fáciles de contar y de atender; las que no encajan se convierten en errores, excepciones o se vuelven invisibles.

### Los nombres

En el módulo 1 viste que la PLPL guarda `given_name` y `family_name` (ambos opcionales) más un `display_name` obligatorio. Es intencional. Muchos sistemas reales suponen que:

- todo el mundo tiene exactamente un nombre y un apellido;
- los nombres solo contienen las letras de la A a la Z;
- el apellido va al final;
- los nombres caben en 20 caracteres.

Cada suposición falla para millones de personas: personas con un solo nombre (algo común en Indonesia y en partes del sur de la India), personas con dos apellidos (lo habitual en los países hispanohablantes), personas cuyo apellido va primero (en chino, japonés, coreano y húngaro), nombres con acentos o apóstrofos (*José*, *O'Brien*, *Søren*). En el laboratorio contarás cuántos usuarios de la PLPL habría rechazado una regla de validación "simple". La respuesta es una proporción grande.

### Las categorías de identidad

Los campos de género, raza, origen étnico o discapacidad son las categorías de mayores consecuencias que puede contener una base de datos.

- **Una lista fija siempre deja fuera a alguien.** Una columna `gender` que solo admite `'M'` y `'F'` excluye a las personas no binarias. Un campo de raza con cinco opciones obliga a las personas multirraciales a elegir una o "Otra".
- **Las categorías cambian.** En 2024, la Oficina de Administración y Presupuesto de EE. UU. (OMB) revisó sus estándares federales de raza y origen étnico: combinó la raza y el origen hispano o latino en una sola pregunta y agregó una categoría de Medio Oriente o Norte de África. Cada base de datos construida con las categorías anteriores tuvo que decidir qué hacer con sus registros existentes.
- **Recoger los datos es en sí una decisión.** La PLPL no registra en absoluto el género ni la raza. Eso protege la privacidad de los usuarios, pero también significa que la PLPL no puede comprobar si sus servicios llegan por igual a todos los grupos. No hay una opción neutral, solo concesiones que hay que hacer de manera deliberada.

Buenas prácticas cuando debes recoger datos de identidad: hazlos **opcionales**; deja que las personas **se describan a sí mismas** (permite varias selecciones, más una opción de texto libre); explica **por qué** preguntas y quién lo verá; y guárdalos de forma que se puedan **actualizar**.

### Los encabezamientos de materia: las categorías de la propia biblioteca

Las bibliotecas conocen este problema de cerca. Durante décadas, los encabezamientos de materia de la Biblioteca del Congreso (LCSH) usaron "Illegal aliens" ("extranjeros ilegales") para los materiales sobre inmigrantes indocumentados. Después de años de activismo de estudiantes y bibliotecarios, y de una disputa política que llegó al Congreso, la Biblioteca del Congreso anunció en noviembre de 2021 que reemplazaría "Aliens" por "Noncitizens" ("no ciudadanos"), e "Illegal aliens" por la combinación de "Noncitizens" e "Illegal immigration" ("inmigración ilegal").

Fíjate en lo que hace aquí la normalización. En la PLPL, los encabezamientos de materia viven en su propia tabla `subjects` y los títulos se vinculan con ellos mediante `title_subjects`. Cambiar un encabezamiento es un **`UPDATE` de una sola fila**, y todos los títulos vinculados lo siguen automáticamente. En un sistema mal diseñado, donde el texto del encabezamiento se copia en cada registro del catálogo, el mismo cambio implica reescribir miles de filas, y se escapan algunas. Un buen diseño facilita corregir el lenguaje dañino.

## 2. La brecha digital

La **brecha digital** es la distancia entre las personas que tienen acceso confiable a internet, dispositivos y habilidades digitales y las que no. Sigue líneas conocidas: ingreso, edad, discapacidad, idioma y ubicación rural o urbana.

Para las bases de datos, la brecha importa de tres maneras:

1. **Quién puede llegar al sistema.** Un servicio de biblioteca que solo existe en línea, o que necesita una conexión rápida, un teléfono reciente o una dirección de correo, excluye a los usuarios que más necesitan la biblioteca. En la PLPL, el 16% de los usuarios no tiene correo electrónico registrado. Un diseño de "restablece tu contraseña por correo" los deja fuera.
2. **Quién aparece en los datos.** Las personas que rara vez usan servicios en línea dejan menos registros. Las decisiones basadas en datos entonces les dan menos peso. ("El uso de la aplicación móvil es bajo en Southside, así que no invertiremos ahí").
3. **Quién depende de la infraestructura pública.** Donde escasea el internet en casa, la biblioteca *es* el internet. En el laboratorio medirás cuánto más trabajan las computadoras públicas de la PLPL en los barrios con menos internet en casa.

## 3. El sesgo en los datos y en los algoritmos

Los datos describen el mundo tal como se registró, y el mundo es desigual. Los sistemas construidos sobre esos datos tienden a repetir la desigualdad, a menudo con apariencia de objetividad.

- **Sesgo histórico.** Un modelo entrenado con decisiones pasadas de contratación, de préstamos o de vigilancia policial aprende los patrones de la discriminación pasada. En 2016, ProPublica informó que COMPAS, una herramienta de evaluación de riesgos que se usa en los tribunales de EE. UU., señalaba falsamente a los acusados negros como futuros delincuentes casi al doble de la tasa que a los acusados blancos.
- **Sesgo de representación.** En el estudio *Gender Shades* (2018), Joy Buolamwini y Timnit Gebru encontraron que los sistemas comerciales de análisis facial clasificaban mal a las mujeres de piel más oscura con mucha más frecuencia que a los hombres de piel más clara, porque los datos de entrenamiento contenían muchas menos de ellas.
- **Variables sustitutas (*proxies*).** Quitar una columna sensible no quita el sesgo. El código postal, por ejemplo, está muy ligado a la raza en las ciudades de EE. UU. por la historia de la discriminación hipotecaria (*redlining*) y la segregación. Una consulta que combina por barrio y trata de forma distinta a algunas zonas puede discriminar sin mencionar nunca la raza.
- **La agregación oculta las brechas.** Un promedio de todo el sistema puede verse sano mientras un grupo recibe un mal servicio. Por eso el laboratorio desglosa cada medida por barrio: `GROUP BY` es una herramienta de equidad.

Las preguntas que hay que hacerle a cualquier conjunto de datos: ¿Quién lo recogió y por qué? ¿Quién falta o está subcontado? ¿Qué representa en realidad cada columna? ¿Qué les pasa a las personas sobre las que los datos se equivocan?

## 4. La desinformación y la alfabetización informacional

La gente trata las bases de datos como autoridades: "está en el sistema" suele terminar la discusión. Esa confianza solo se gana cuando los datos son exactos, están al día y se pueden rastrear hasta su fuente.

- **Procedencia.** ¿De dónde salió cada valor y cuándo? Un registro sin fuente, fecha ni autor no se puede evaluar. Las columnas `changed_by` y `changed_at` del [disparador de auditoría](../module08/triggers.md) son procedencia.
- **Los errores se propagan.** Una vez que un valor equivocado entra en una base de datos, cada informe, cada exportación y cada sistema conectado lo copian. La "base de datos de pandillas" de Chicago (módulo 1) compartía las designaciones con otras agencias, y los errores se propagaron con ellas.
- **La IA lo empeora, y lo mejora.** Los modelos de lenguaje generan texto fluido que puede incluir hechos inventados y citas que no existen. El remedio es la misma habilidad que los bibliotecarios siempre han enseñado: comprobar las afirmaciones contra **bases de datos autorizadas y curadas**, como los catálogos de las bibliotecas, los índices bibliográficos y los datos gubernamentales. Una base de datos bien mantenida es una de las mejores defensas contra la desinformación, lo que hace aún más importante mantenerla exacta.
- **Vacíos de datos.** Cuando existen pocas fuentes confiables sobre un tema, los primeros resultados de una búsqueda pueden venir de quien haya llenado el hueco, a veces a propósito. Las colecciones y los catálogos que dejan fuera los materiales de algunas comunidades crean sus propios vacíos.

La alfabetización informacional aplicada a las bases de datos significa preguntarle a cualquier dato: *¿Quién lo hizo? ¿Cuándo? ¿Cómo? ¿Qué falta? ¿Puedo comprobarlo con otra fuente?* (Los pasos del método SIFT de "buscar una mejor cobertura" y "rastrear las afirmaciones hasta el original" se aplican a los conjuntos de datos tanto como a los artículos).

## 5. Las políticas que clasifican a las personas: el caso de las multas de las bibliotecas

Las políticas de las bibliotecas se hacen cumplir con consultas a la base de datos. Piensa en una regla común: **un usuario que debe $10 o más no puede tomar libros en préstamo.** En SQL es una sola condición:

```sql
-- ¿A quién bloquea una regla de "$10 o más"?
SELECT p.patron_id, sum(f.amount) AS owed
FROM fines AS f
JOIN loans AS l ON l.loan_id = f.loan_id
JOIN patrons AS p ON p.patron_id = l.patron_id
WHERE f.paid_on IS NULL AND NOT f.waived
GROUP BY p.patron_id
HAVING sum(f.amount) >= 10;
-- Hoy, en la PLPL, esto no devuelve a nadie: todas las multas sin pagar se perdonaron el 1 de julio de 2025.
-- El Laboratorio de justicia reconstruye quién estaba bloqueado justo antes de esa fecha.
```

La regla trata a todos por igual. Sus **efectos** no caen por igual. Una multa de $10 es una molestia para una familia y una barrera real para otra, y los niños que toman libros con la tarjeta de su madre o su padre pueden perder el acceso por algo que no controlaban.

Las bibliotecas se dieron cuenta. En enero de 2019, la American Library Association aprobó una resolución que calificó las multas monetarias como "una forma de inequidad social" e instó a las bibliotecas a avanzar hacia su eliminación. La Biblioteca Pública de Chicago encontró que cerca del 30% de las personas del South Side de la ciudad no podían tomar materiales en préstamo porque habían llegado al límite de $10, y eliminó las multas el 1 de octubre de 2019, perdonando también las deudas pendientes.

La PLPL eliminó las multas el **1 de julio de 2025** y perdonó todas las multas sin pagar. En el laboratorio medirás quién estaba bloqueado antes del cambio y cómo cambiaron los préstamos después.

## Diseñar para la justicia: una lista de comprobación

Usa estas preguntas cuando diseñes o evalúes cualquier base de datos, incluido tu plan para la Tarea 2:

1. **Propósito**: ¿Qué decisiones apoyarán estos datos? ¿Quién se beneficia y quién podría resultar perjudicado?
2. **Minimización**: ¿Recogemos solo lo que necesitamos? ¿Por cuánto tiempo lo conservaremos? (Las bibliotecas tienen una larga tradición en esto: muchas borran el historial de préstamos de un usuario cuando se devuelven los ejemplares).
3. **Categorías**: ¿Quién no encaja en nuestros tipos, restricciones y valores permitidos? ¿Los campos de identidad son opcionales y de autodescripción?
4. **Acceso**: ¿Pueden usar el sistema las personas sin internet en casa, sin correo electrónico o cuya primera lengua no es el inglés?
5. **Corrección**: ¿Pueden las personas ver los datos que hay sobre ellas y corregir los errores? ¿Hay una bitácora de auditoría?
6. **Desagregación**: ¿Revisamos los resultados grupo por grupo, no solo en general?
7. **Documentación**: ¿Está documentado el conjunto de datos: su fuente, su método de recolección, sus vacíos conocidos y sus usos previstos? (Gebru y sus colegas lo llaman *datasheet for datasets*, una ficha técnica para los conjuntos de datos).
8. **Participación**: ¿Las personas a quienes describen los datos tuvieron voz en el diseño?

## Preguntas para la discusión

1. Elige un formulario que hayas llenado hace poco (una solicitud de empleo, un formulario de admisión médica, una solicitud de tarjeta de la biblioteca). ¿Qué campos cambiarías y por qué?
2. La PLPL no registra la raza ni el género. Argumenta a favor y en contra de recogerlos, desde el punto de vista de (a) un usuario y (b) una directora de biblioteca que solicita una subvención para atender a comunidades desatendidas.
3. El proveedor de tu biblioteca ofrece una función de IA de "recomendado para ti" entrenada con el historial de préstamos. ¿Qué querrías saber antes de activarla?
4. ¿En qué parte de tu propio diseño de la Tarea 2 podría quedar excluida alguien por una restricción, un campo obligatorio o un tipo de datos?

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los sistemas de IA recomiendan, clasifican y resumen datos de personas, y aprenden los sesgos que contienen.

**Lo que necesitas saber para revisarlas.** La desagregación, las variables sustitutas (*proxies*) y la procedencia de los datos. Son las herramientas para auditar los datos de un sistema de IA, no solo tus propias consultas.

**Pruébalo.** El proveedor de tu biblioteca ofrece una función de IA "recomendado para ti" entrenada con el historial de préstamos. Con este capítulo, enumera tres cosas que revisarías primero. (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Lecturas opcionales

- Bowker, G. C., & Star, S. L. (1999). *Sorting things out: Classification and its consequences.* MIT Press.
- D'Ignazio, C., & Klein, L. F. (2020). *Data feminism.* MIT Press. Gratis en línea en [data-feminism.mitpress.mit.edu](https://data-feminism.mitpress.mit.edu/) (en inglés)
- Noble, S. U. (2018). *Algorithms of oppression: How search engines reinforce racism.* NYU Press.
- Benjamin, R. (2019). *Race after technology: Abolitionist tools for the New Jim Code.* Polity.
- Eubanks, V. (2018). *Automating inequality: How high-tech tools profile, police, and punish the poor.* St. Martin's Press. (Publicado en español como *La automatización de la desigualdad*, Capitán Swing, 2021).
- Buolamwini, J., & Gebru, T. (2018). Gender shades: Intersectional accuracy disparities in commercial gender classification. *Proceedings of Machine Learning Research, 81*, 77–91.
- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92.
- Angwin, J., Larson, J., Mattu, S., & Kirchner, L. (2016, 23 de mayo). Machine bias. *ProPublica.*
- American Library Association. (2019). *Resolution on monetary library fines as a form of social inequity.*
- Baron, J., & Broadley, S. (Directores). (2019). *Change the subject* [Documental]. Dartmouth Digital Library Program.
- Golebiewski, M., & boyd, d. (2019). *Data voids: Where missing data can easily be exploited.* Data & Society.
- McKenzie, P. (2010). *Falsehoods programmers believe about names.* [kalzumeus.com](https://www.kalzumeus.com/2010/06/17/falsehoods-programmers-believe-about-names/)
