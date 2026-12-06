# Módulo 7: SQL avanzado I

## Descripción general

Las preguntas reales cruzan varias tablas y resumen los datos. Este módulo trata las combinaciones (JOIN), las subconsultas y las expresiones de tabla comunes (CTE), la agregación con GROUP BY y FILTER, y las funciones de ventana para clasificaciones, totales acumulados y proporciones de un total.

## Video: ¿Quién desaparece en un JOIN?

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module07-joins.html
:width: 100%
:label: module07-joins-animation

**Animación del módulo 7 (0:53).** Un INNER JOIN descarta sin avisar las filas que no tienen coincidencia; un LEFT JOIN las conserva y muestra quién falta. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**Dos tablas**

- Ocho barrios, seis sucursales. ¿A qué barrio atiende cada sucursal?

**INNER JOIN**

- Un INNER JOIN conserva solo las filas que tienen coincidencia en ambos lados. Se devuelven seis filas.

**¿Quién falta?**

- Cedar Park y Harbor Heights no tienen sucursal, así que simplemente desaparecieron. Un informe basado en esta consulta nunca los mencionaría.

**LEFT JOIN**

- Un LEFT JOIN conserva todas las filas de la tabla de la izquierda. Donde no hay coincidencia, las columnas de la sucursal vuelven como NULL.

**Encuentra los huecos**

- Agrega WHERE b.branch_id IS NULL y la consulta devuelve exactamente los barrios sin biblioteca.

**Idea clave:** INNER JOIN muestra quién coincidió. LEFT JOIN muestra quién no. Cuando las filas sin coincidencia son parte de la historia, usa un LEFT JOIN y mira con atención los NULL.
:::

## Video: GROUP BY resume, OVER conserva

:::{iframe} https://tdbowman.github.io/dbmgt.github.io/videos/es-module07-window-functions.html
:width: 100%
:label: module07-window-functions-animation

**Animación del módulo 7 (1:02).** Las funciones de ventana agregan totales, proporciones y clasificaciones a cada fila sin colapsarlas. Puedes pausarla cuando quieras.
:::

:::{dropdown} Versión en texto de la animación
**GROUP BY**

- GROUP BY convierte 64,000 préstamos en una fila por sucursal.

**¿Comparado con qué?**

- Southside atendió 15,188 préstamos. ¿Es mucho? Quien lee no puede saberlo sin conocer el total.

**OVER ()**

- Una función de ventana calcula a través de las filas sin colapsarlas. OVER () significa que todo el resultado es una sola ventana, así que cada fila recibe el total.

**Proporciones**

- Divide entre el total de la ventana y cada sucursal obtiene su proporción: Southside atendió el 23.7% de todos los préstamos, más que cualquier otra sucursal.

**Clasificaciones**

- Pon ORDER BY dentro de OVER para clasificar las filas. Agrega PARTITION BY para reiniciar la clasificación dentro de cada grupo, por ejemplo, los títulos más prestados de cada sucursal.

**Idea clave:** GROUP BY resume. Las funciones de ventana agregan contexto a cada fila. Usa OVER () para totales y proporciones, ORDER BY para clasificaciones y totales acumulados, y PARTITION BY para empezar de nuevo en cada grupo.
:::

## Objetivos de aprendizaje

Al terminar este módulo, podrás:

- Escribir combinaciones INNER, LEFT, FULL, CROSS y autocombinaciones (*self-joins*), y saber cuándo se necesita cada una
- Usar subconsultas y CTE, y evitar la trampa de NOT IN con NULL
- Resumir datos con funciones de agregación, GROUP BY, HAVING y FILTER
- Calcular clasificaciones, totales acumulados y porcentajes con funciones de ventana
- Desagregar los resultados para revelar diferencias entre grupos

## Temas

1. Combinaciones (JOIN)
2. Subconsultas y CTE
3. Agregación
4. Funciones de ventana
5. Cuaderno de práctica

## Lectura obligatoria

Todo lo que necesitas está en este libro:

- [Combinaciones en SQL (JOIN)](joins.md)
- [Subconsultas y CTE](subqueries.md)
- [Agregación](aggregation.md)
- [Funciones de ventana](window-functions.md)
- [Práctica: JOIN, subconsultas y agregación (cuaderno)](../../notebooks/07-joins-subqueries.ipynb)

## El trabajo de este módulo

```{note}
Las fechas de entrega están en Canvas. Todo lo que necesitas para estas tareas está en este libro; consulta la [Guía de tareas](../../appendices/assignment-guide.md) para ver qué capítulos usa cada una.
```

- Entrega del **Ejercicio 4**
- Continúa la **Tarea 1**
- Comienza el **Ejercicio 5**: Operaciones avanzadas con tablas en PostgreSQL
- **Foro de discusión semanal**

## Primero los fundamentos: la IA y este módulo

Los informes escritos por IA usan `INNER JOIN` y un solo promedio global por defecto. Los tipos de JOIN y la desagregación son la forma de detectar lo que descartan y esconden. Cada capítulo de este módulo termina con una **comprobación de IA**.

## Lecturas opcionales

Ofrecen otra explicación o más profundidad. No son obligatorias.

- Rob & Coronel, capítulo 8, "Advanced SQL". (En Canvas).
- Silberschatz et al., capítulo 5, "Advanced SQL". (En Canvas).
- [PostgreSQL Tutorial](https://www.postgresqltutorial.com/) (en inglés)
- [PostgreSQL: tutorial de Window Functions](https://www.postgresql.org/docs/current/tutorial-window.html) (en inglés)

---

Comienza con [Combinaciones en SQL (JOIN)](joins.md).
