# Historial: índice

Lo que ya se hizo, con sus diseños, decisiones, fechas, ramas y commits, está en `tasks/historial/`: un archivo por tarea o por tanda, con los títulos de sección tal como estaban en el archivo único que había hasta el 29 de noviembre de 2026. No hace falta leerlo. Cuando una tarea nueva se parece a una cerrada, busca su bloque con `grep -rn "<título o palabra>" tasks/historial/` y lee solo ese.

Los comentarios del código y de las especificaciones que dicen `tasks/historial.md` se encuentran igual: se busca en esa carpeta el título que citan. Los que dicen `tasks/plan.md` se resuelven en «Dónde quedó cada sección», al final del plan.

**Al cerrar una tarea,** su diseño, su «Cómo se hizo» y lo medido pasan de `tasks/t/<tarea>.md` a `tasks/historial/<tarea>.md`, con una línea aquí si el archivo es nuevo.

## Fases 1 a 3: los pilotos y la operación (8 a 12 nov)

- `t1.md`: el repositorio y la especificación v0, con el as de guía
- `t2.md`: la escena 3D compartida y el visor publicado; el punto de control 1
- `t3.md`: las imágenes de impresión, el error común y las vistas finales
- `t4.md`: la ficha con QR; el punto de control A y lo que se reutilizó del prototipo
- `t5.md`: el objeto anfitrión, con el ballestrinque sobre el poste
- `t6.md`: dos cuerdas, con la vuelta de escota
- `t6b.md`: alternativas y precauciones; el punto de control 2
- `t7.md`: la plantilla del amarre cuadrado («Cómo se hizo» de T7, «La cuerda abraza los palos»)
- `t7b.md`: las mejoras del render
- `t7c.md`: el nudo terminado apretado
- `t8.md`: la cabeza de turco sobre el tubo, provisional (el método plano, abierto, está en `tasks/t/t8.md`)
- `punto-b.md`: el punto de control B y el formato v1
- `t9.md`: la skill `nudo-nuevo` («La corrida dorada»)
- `t10.md`: el estado de producción y el registro de pruebas
- `punto-c.md`: el punto de control C

## Fase 4: las tandas (12 a 23 nov)

- `tandas.md`: las tablas de las tandas, la carpeta de `entradas/` de cada nudo y sus puntos de control
- `tanda-1.md`: los libres de una cuerda
- `tanda-2.md`: los de dos cuerdas, con el destorcedor del nudo aguja
- `tanda-3.md`: los que van sobre un anfitrión, con la estaca del tensor ajustable y el cordino del prusik
- `tanda-4.md`: la propuesta de las plantillas, cómo entraron a `main` y su punto de control
- `adujado.md`: «El adujado»
- `puno-de-mono.md`: «El puño de mono»
- `amarre-diagonal.md`: «El amarre diagonal»
- `palos-paralelos.md`: «Los palos paralelos», el amarre redondo y el trípode
- `refuerzo-de-cabo.md`: «El cabo y el refuerzo de cabo»
- `tanda-5.md`: los anfitriones especiales (el tablón, la cornamusa y el barril)
- `procesos.md`: construir con todos los núcleos

## Fase 5: Blender, el motor y los videos (23 nov en adelante)

- `fase-5.md`: de dónde salió la fase y lo que mostraron las pruebas de concepto
- `t14.md`: T14a y T14b, las pruebas de concepto
- `t15.md`: el motor de física, con los ahorcados apilados y los amarres tallados (T15a a T15f)
- `t16.md`: las fichas en Blender, con T15g
- `t17.md`: la animación entre pasos
- `t18.md`: los videos (el diseño y «Cómo se hizo T18»)
- `pulido.md`: el pulido a fondo, T20 a T24 (la propuesta, los repositorios sugeridos, los costos y la verificación)
- `t20.md`: el aspecto
- `t21.md`: el motor al atar, T21a a T21d (el diseño y los «Cómo se hizo»)
- `t21e.md`: el error, la falla y la aplicación, lo cerrado
- `t22a.md`: el diseño del video, con «En la práctica» de los 36 nudos y «Cómo se hizo T22a»
- `t22b.md`: el video completo, lo cerrado
- `t22c.md`: la utilería, lo hecho hasta el 29 nov
- `t23.md`: el sonido
- `t24.md`: el visor
- `antes-de-t19.md`: «Antes de T19»: los nudos que fallaban con el motor y los guiones de los 33
- `cache.md`: el caché de los modelos
- `escenas.md`: las escenas del campamento más reales, con las texturas y los modelos (pasó de `tasks/t/` el 22 dic; `nudos/lugares.py` la cita)
- `campamento.md`: el campamento aclarado
- `viento.md`: el viento en el motor, con la comparación de las tres librerías
- `abok.md`: las referencias ABOK
- `sello-4k.md` y `avance-render.md`: que un 4K hecho no se vuelva a dibujar, y el avance en una línea

## Del plan y de la lista

- `plan.md`: lo cerrado que tenía el plan hasta el 29 nov («Lo hecho», los resúmenes de T14 a T17, las decisiones de la fase 5 y los riesgos que ya pasaron)
- `lista-hasta-22-nov.md`: la lista de tareas tal como estaba el 22 nov
- `lista-hasta-29-nov.md`: la lista de tareas tal como estaba el 29 nov, antes de separar los archivos
- `tokens.md`: gastar menos tokens, en tres partes (15, 22 y 29 nov)
- `sesiones.md`: las sesiones de cada etapa, con su rama y su resultado
