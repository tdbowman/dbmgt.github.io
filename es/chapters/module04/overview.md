# Módulo 4: Normalización

## Descripción general

La normalización elimina la redundancia para que cada dato se guarde una sola vez. Este módulo trata las dependencias funcionales y las formas normales hasta la 3FN, y luego muestra cómo cargar datos reales desordenados en un diseño normalizado y cómo exportar tu esquema.

## Video: Desarmar una tabla desordenada

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module04-normalization.html
:width: 100%
:label: module04-normalization-animation

**Animación del módulo 4 (1:18).** Una tabla de inscripciones muy ancha se normaliza, paso a paso, en tablas que guardan un solo tipo de dato cada una. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**La tabla desordenada**

- Inscripciones para obtener la tarjeta de la biblioteca, una fila por usuario. Parece ordenada. Veámosla más de cerca.

**Problema 1**

- Rosa tiene dos números de teléfono en una celda. No puedes buscarlos, ordenarlos ni revisarlos uno por uno. Eso viola la primera forma normal: un valor por celda.

**Solución 1: 1FN**

- Pasa los teléfonos a su propia tabla: un teléfono por fila, vinculado al usuario por el número de tarjeta. Ahora un usuario puede tener cualquier cantidad de teléfonos.

**Problema 2**

- La dirección de la sucursal se repite para cada usuario, y una copia ya no coincide. La dirección depende de la sucursal, no del usuario.

**Solución 2: 3FN**

- Dale a las sucursales su propia tabla. Cada dirección se guarda una vez, y los usuarios simplemente apuntan a su sucursal con una clave foránea.

**El resultado**

- Tres tablas pequeñas, cada una sobre una sola cosa. No se pierde nada: un JOIN vuelve a armar la vista original cuando la necesites.

**Idea clave:** normaliza para que cada dato viva exactamente en un lugar. Un valor por celda (1FN). Cada columna depende de toda la clave (2FN) y de nada más que la clave (3FN).
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Identificar las anomalías de actualización, inserción y eliminación
- Encontrar las dependencias funcionales
- Normalizar tablas a 1FN, 2FN y 3FN
- Cargar un CSV en una tabla de preparación (*staging*) y limpiarlo con SQL
- Poblar tablas normalizadas sin perder las relaciones
- Exportar un esquema sin datos y probar la exportación

## Temas

1. Por qué normalizar
2. Formas normales (de la 1FN a la 3FN, y un vistazo más allá)
3. Cargar, limpiar y exportar datos

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [Fundamentos de la normalización](normalization-basics.md)
- [Formas normales](normal-forms.md)
- [Cargar, limpiar y exportar datos](loading-data.md)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- **Ejercicio 3**: Normalización en PostgreSQL
- **Foro de discusión semanal**

## Primero los fundamentos: la IA y este módulo

La IA normaliza tablas y escribe scripts de carga, pero solo ve las filas que le muestras. Las dependencias funcionales salen del mundo, no de la muestra. Cada capítulo de este módulo termina con una **comprobación de IA**.

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- Watt, capítulo 12, "Normalization". [Gratis en línea](https://opentextbc.ca/dbdesign01/chapter/chapter-12-normalization/) (en inglés)
- Rob & Coronel, capítulo 6, "Normalization of Database Tables". (En Canvas).
- Gomede, E. (2023). Understanding database normalization: From first to sixth normal forms. *Medium*. (En Canvas).

---

Comienza con [Fundamentos de la normalización](normalization-basics.md).
