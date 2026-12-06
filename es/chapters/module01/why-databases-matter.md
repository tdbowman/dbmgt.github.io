# Por qué importan las bases de datos

Antes de aprender a construir bases de datos, vale la pena preguntarse por qué alguien fuera del departamento de TI debería interesarse en ellas. La respuesta corta: las bases de datos deciden en silencio muchas cosas sobre la vida de las personas, y quienes las diseñan toman decisiones que la mayoría nunca llega a ver.

## Las bases de datos están dondequiera que estés

Piensa en las últimas 24 horas. Lo más probable es que hayas aparecido en una docena de bases de datos sin darte cuenta:

- **Tu compañía de telefonía** registró a qué antena se conectó tu teléfono.
- **Tu banco** registró cada compra con tarjeta, y un modelo de detección de fraude comparó cada una con tu historial.
- **Canvas** guardó cada página que abriste y cada tarea que entregaste.
- **Una biblioteca** (quizá esta misma) registró lo que tomaste en préstamo o, si cuida la privacidad, lo olvidó a propósito en cuanto lo devolviste.
- **El programa de lealtad de una tienda** vinculó tus compras de hoy con todo lo que has comprado antes.

Nada de esto es exótico. Son bases de datos relacionales comunes y corrientes, construidas con las mismas tablas, claves y SQL que aprenderás en este curso.

## Las bases de datos toman decisiones, o las hacen posibles

Una base de datos no solo almacena hechos. Otros sistemas leen esos hechos y actúan en consecuencia:

| Un registro de la base de datos dice... | ...entonces un sistema o una persona... |
|---|---|
| Tu tarjeta tiene $15 en multas sin pagar | ...te impide tomar más libros en préstamo |
| Tu domicilio está en cierto código postal | ...fija la tarifa de tu seguro o te muestra anuncios de empleo distintos |
| Apareces como miembro de un grupo | ...te trata de otra manera en una parada de tránsito o en una frontera |
| Tus ingresos están por debajo de un límite | ...aprueba o niega beneficios públicos |
| El resultado de tu análisis está en el sistema | ...permite que tu médico te atienda sin repetirlo |

Cuando el registro es correcto, esto es enormemente útil. Cuando el registro está equivocado, desactualizado o se basa en una categoría defectuosa, el sistema actúa sobre el error con la misma seguridad. Muchas veces las personas no pueden ver el registro, no saben que existe y no tienen forma de corregirlo.

```{admonition} Un caso real
:class: note
En abril de 2019, la Oficina del Inspector General de la Ciudad de Chicago revisó la llamada "base de datos de pandillas" del Departamento de Policía de Chicago. Descubrió que en realidad no había una sola base de datos: las designaciones de pandilla estaban dispersas en al menos 18 formularios, almacenes de datos y plataformas informáticas distintos. El departamento no tenía un proceso para revisar o depurar periódicamente las designaciones desactualizadas, no tenía una forma interna de corregir las inexactas y tenía controles débiles sobre cómo se creaban, almacenaban y compartían los datos. Más de 134,000 personas habían sido designadas como miembros de pandillas, a menudo después de arrestos por delitos menores, y estar en la lista podía perseguir a una persona hasta las audiencias de fianza, la vivienda y los procesos migratorios.

Cada uno de esos hallazgos es un **problema de diseño de bases de datos**: integración, calidad de los datos, restricciones, control de acceso y auditoría. En este curso aprenderás las herramientas técnicas para cada uno de ellos, y volveremos a casos como este en el módulo 13.
```

## El diseño nunca es neutral

Toda base de datos empieza con alguien que decide:

- **Qué registrar.** Una biblioteca que guarda cada préstamo para siempre puede responder más preguntas, y también puede verse obligada a entregar el historial de lectura de una persona.
- **Qué categorías permitir.** Una columna `gender` que solo admite dos valores, o una columna `race` con cinco opciones fijas, les dice a algunas personas que no encajan.
- **Qué es obligatorio.** Si `last_name` es `NOT NULL`, una persona con un solo nombre no puede obtener una tarjeta de la biblioteca sin mentirle al sistema.
- **Quién puede ver y cambiar qué.** Eso decide si una persona puede encontrar y corregir un error sobre sí misma.

Son decisiones técnicas, tomadas con el SQL que estás por aprender. También son decisiones éticas. A lo largo de este libro, recuadros como el de abajo conectan un tema técnico con las personas a quienes afecta.

```{admonition} Datos y sociedad
:class: seealso
Mientras avanzas por cada módulo, ten presente una pregunta: **¿quién está en estos datos, quién falta y quién lo decidió?** El módulo 13 está dedicado a estas preguntas y, para entonces, tendrás las habilidades para investigarlas con SQL.
```

## Por qué esto importa a los profesionales de la información

Los bibliotecarios y los profesionales de la información tienen compromisos de larga data con el acceso, la privacidad, la libertad intelectual y la equidad. Esos valores solían vivir sobre todo en las políticas y en la práctica: las entrevistas de referencia, el desarrollo de colecciones, las reglas de confidencialidad. Hoy también viven en las bases de datos. Si sabes leer un diagrama entidad-relación, escribir una consulta y entender un esquema, puedes:

- comprobar si un sistema realmente hace lo que prometen sus políticas;
- hacer a los proveedores preguntas precisas sobre qué datos guardan y durante cuánto tiempo;
- encontrar la evidencia de que un servicio no está llegando a una parte de tu comunidad;
- diseñar sistemas que recojan solo lo que necesitan.

Ese es el objetivo de este curso: convertirte en alguien capaz de construir bases de datos **y** de evaluarlas con criterio.

```{admonition} Comprobación de IA
:class: tip
**Qué hacen aquí las herramientas de IA.** Los sistemas de IA se construyen sobre bases de datos. Una recomendación, una puntuación de riesgo o la respuesta de un chatbot casi siempre se apoya en registros que alguien decidió recopilar.

**Lo que necesitas saber para revisarlas.** Quién decidió qué registrar y quién falta en esos datos. Esas preguntas valen tanto para los datos detrás de un sistema de IA como para un catálogo de biblioteca.

**Pruébalo.** Elige una función de IA que uses (recomendaciones, autocompletado, una bandeja de entrada "inteligente"). ¿De qué registros depende probablemente, y quién decidió qué contienen? (No es para trabajos calificados; consulta la política de uso de IA del curso.)
```

## Comprueba lo que aprendiste

1. Menciona tres bases de datos en las que hayas aparecido esta semana y que no estén en la lista anterior. Para una de ellas, ¿qué decisión podría tomarse a partir de tu registro?
2. Una biblioteca quiere agregar un campo "motivo de la visita" a su tabla de usuarios. Menciona un beneficio y un riesgo.
3. ¿Por qué hacer que una columna sea `NOT NULL` es a la vez una decisión técnica y una decisión ética? Da un ejemplo.

## Lecturas opcionales

- City of Chicago Office of Inspector General. (2019, 11 de abril). *Review of the Chicago Police Department's "gang database."* [igchicago.org](https://igchicago.org/publications/review-of-cpds-gang-database/) (en inglés)
- D'Ignazio, C., & Klein, L. F. (2020). *Data feminism*, capítulo 1, "The Power Chapter". MIT Press. Gratis en línea en [data-feminism.mitpress.mit.edu](https://data-feminism.mitpress.mit.edu/) (en inglés)
