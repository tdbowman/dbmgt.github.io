# Módulo 13: Bases de datos, equidad y justicia

## Descripción general

Todo el semestre has desarrollado las habilidades para diseñar, consultar y ajustar bases de datos. Este módulo pregunta qué les hacen esas bases de datos **a las personas y por ellas**. Veremos cómo las decisiones del esquema deciden quién cuenta, cómo la brecha digital determina quién aparece en los datos, cómo entra el sesgo en los datos y en los algoritmos, cómo las bases de datos pueden propagar o frenar la desinformación, y cómo las políticas escritas como consultas pueden clasificar a las personas de manera desigual. Después pondrás tu SQL a trabajar para auditar la equidad en la Biblioteca Pública Prairie Lakes.

## Video: El promedio oculta la brecha

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module13-averages.html
:width: 100%
:label: module13-averages-animation

**Animación del módulo 13 (0:57).** Un solo número para todo el sistema se ve bien; desglosado por sucursal, revela quién espera más. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**Un solo número**

- En todo el sistema, una reserva tarda unos 18 días en cumplirse. Suena aceptable.

**GROUP BY sucursal**

- Desglosa el mismo número por sucursal de recogida y la imagen cambia.

**Quién espera**

- Los usuarios de Eastgate y Southside esperan más de tres semanas: unas dos veces y media lo que esperan los usuarios de Central Library.

**Agrega contexto**

- Estas dos sucursales atienden a los barrios de menores ingresos y tienen las colecciones más pequeñas del sistema.

**Un patrón, no una prueba**

- Esto muestra un patrón, no su causa. El tamaño de la colección, la demanda y la distancia influyen. Pero una brecha que nunca mides es una brecha que nunca corriges.

**Idea clave:** desagrega. Los promedios ocultan a quién se deja fuera. GROUP BY es una herramienta de equidad: desglosa cada medida importante por los grupos a los que atiendes y mira quién queda al fondo.
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Explicar cómo el diseño del esquema (tipos, restricciones, categorías, campos obligatorios) puede incluir o excluir a las personas
- Describir la brecha digital y cómo afecta tanto el acceso a los sistemas como la representación en los datos
- Identificar las fuentes de sesgo en los datos (sesgo histórico, sesgo de representación, variables sustitutas, agregación)
- Relacionar la procedencia, la calidad y la auditoría de los datos con la alfabetización informacional y la desinformación
- Usar SQL (`GROUP BY`, `FILTER`, CTE, `corr()`) para medir si un servicio llega por igual a distintos grupos
- Distinguir un patrón en los datos de su causa, y señalar las limitaciones de un análisis
- Aplicar una lista de comprobación de diseño para la justicia a tus propios diseños de bases de datos

## Temas

1. **Quién cuenta y cómo**: nombres, categorías de identidad, encabezamientos de materia
2. **La brecha digital**
3. **El sesgo en los datos y en los algoritmos**
4. **La desinformación y la alfabetización informacional**
5. **Las políticas que clasifican a las personas**: el caso de las multas de las bibliotecas
6. **Laboratorio de justicia**: seis investigaciones con SQL sobre la PLPL

## Las tareas de esta semana

- **Lee** [Bases de datos, equidad y justicia](databases-justice.md)
- **Completa** el [Laboratorio de justicia](justice-lab.md) y escribe el memorando de una página para el consejo directivo de la PLPL
- **Foro de discusión**: trae un formulario, un sitio web o un sistema que hayas usado y que no se ajustara a ti o a alguien que conoces. ¿Qué decisión de diseño de la base de datos había detrás y cómo la cambiarías?

## Primero los fundamentos: la IA y este módulo

Los sistemas de IA aprenden de los datos y actúan sobre las personas. La desagregación, las variables sustitutas y la procedencia son las preguntas que hay que hacer antes de confiar en ellos. Cada capítulo de este módulo termina con una **comprobación de IA**.

## ¿Qué sigue?

El módulo 14 trata la seguridad y la privacidad: proteger los datos que hemos decidido conservar y decidir qué no conservar en absoluto.

## Lecturas opcionales

El capítulo termina con una lista completa. Si solo lees una cosa, lee el capítulo 1 de *Data Feminism* de D'Ignazio y Klein (gratis en línea; en inglés). Si solo ves una cosa, ve *Change the Subject* (2019, 54 minutos), sobre estudiantes y bibliotecarios de Dartmouth que cuestionaron un encabezamiento de materia de la Biblioteca del Congreso.

---

Comienza con [Bases de datos, equidad y justicia](databases-justice.md).
