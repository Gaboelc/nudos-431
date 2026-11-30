# El campamento aclarado

## Objetivo

Suavizar los cortes entre el estudio y el campamento. El campamento está a la sombra de los árboles, y en los cortes el brillo cambia de golpe. Gabriel (29 nov): «Prefiero aclarar el campamento y ver cómo se ve».

## Estado

Sin empezar.

## Para la próxima sesión

- Es poco render: unos cuadros clave, antes y después, como `D:\nudos\previas\29-nov\mesa-luz-antes-y-ahora.png`. No se vuelve a dibujar un video entero para esto.
- Va entre corridas del motor o cuando la sesión pesada esté libre, porque usa la tarjeta.
- Aclarar el campamento cambia también «En la práctica» del as de guía, que ya estaba aprobada: los cuadros clave tienen que mostrar los dos, el as de guía y la mesa, y el corte con el estudio. Gabriel decide viendo el antes y el después.

## Qué falta

1. Los cuadros clave, antes y después, de los cortes de los pilotos (la apertura, «En la práctica» y el cierre).
2. Con el visto bueno de Gabriel: el cambio en el código. Va en la misma corrida que todo lo demás que vuelve a dibujar «En la práctica» (`tasks/t/t22b.md`).

## Qué espera a Gabriel

Ver los cuadros y decidir, cuando estén.

## Archivos y órdenes

- `render/blender/utileria.py` (`tierra()`, el sol del lugar), `render/blender/aspecto.py` (`mundo_campamento`) y `nudos/aspecto.py`.
- `python -m nudos prueba-utileria [lugar ...] [--aplicacion <carpeta>]`: los cuadros clave de cada lugar, con `NUDOS_RECURSOS` en un worktree.

## Diseño

Lo propone la sesión. Aclarar el campamento es subir la luz de esa escena (el HDRI J&E Gray 02, su sol o la exposición) sin que parezca otro lugar. La otra salida que se le ofreció a Gabriel era un fundido corto en los cortes.

## Lo medido

Al entrar a «En la práctica», el brillo medio baja de unos 112 a 70 u 80, y al volver al estudio sube a más de 90 (T22b, 29 nov).

**Aclarar sin volver a dibujar (pruebas de librerías, 30 nov).** Deshaciendo el AgX del cuadro y subiendo la exposición, el corte del as de guía y el del amarre bajan, en brillo medio: hoy, −39 y −56; con +0,5 pasos, −29 y −48; con +0,75, −23 y −44; con +1, −18 y −39. El as de guía pasa de 112 a 73 y el amarre de 114 a 58, con sus tarjetas. La inversa está en `D:\nudos\librerias\lut\guiones`, sin Blender, y los cuadros, en `lut-con-nombre.html`. Sirve para elegir cuánto aclarar antes de gastar tarjeta; el cambio bueno es en la luz de la escena. Ninguna película lo arregla. **Gabriel eligió la A (Portra) el 30 nov:** con ella el corte baja −40 y −61, así que los cuadros de aquí se miran con la A puesta.
