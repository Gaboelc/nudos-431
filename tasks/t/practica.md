# «En la práctica» con más presencia

## Objetivo

Que la sección «En la práctica» tenga más presencia en el video, en los 36 nudos. Al ver la previa del amarre cuadrado, Gabriel dijo (29 nov): «sin tomar en cuenta los parpadeos, me parece que a la hora de "En la práctica", pasa muy rápido, me gustaría que dure un poco más o que sea más explicativo y tenga más presencia en el vídeo». Y: «esta regla de que la sección de "En práctica" tenga más presencia en el vídeo me gustaría que se aplique a todos los nudos».

Más presencia, como lo precisó en la entrevista, es:
- **la voz explica por qué:** qué hace el nudo en esa construcción y por qué funciona;
- **se ve el resultado en uso:** cargar la mesa, colgar las ollas, tensar el toldo, y que se note que aguanta.

No eligió «más tiempo a velocidad real» ni una duración mínima: la escena dura lo que pidan la explicación y el uso.

## Estado

Sin empezar.

## Para la próxima sesión

- Es diseño: sesión liviana, sin motor ni Blender.
- Escribe en «Diseño» el guion nuevo y los planos de «En la práctica» de los tres pilotos, y la regla para los 36. Detente para que Gabriel lo apruebe. Solo después se genera la voz y se dibuja.
- Parte de lo que hay: «En la práctica» de los 36 (`tasks/historial/t22a.md`), el `video.aplicacion` de cada especificación, los planos de hoy (`montaje._horario_practica` y `_horario_mesa`) y lo que el motor ya entrega: el toldo que se tensa con el viento (T21e) y la mesa con sus ollas.
- El estilo de la voz no cambia («Voz y sonido», en `docs/decisiones.md`), y D1 tampoco: con objetos, sin personas.
- Di, escena por escena, qué sale con los cuadros que el motor ya tiene y qué pide cuadros nuevos, porque eso es trabajo de la sesión pesada.

## Qué falta

1. El diseño de los tres pilotos: lo que dice la voz, los planos, cuánto dura cada uno y qué se ve en uso.
2. La regla para los 36, en el guion y en los planos.
3. Con el diseño aprobado: cambiar `video.aplicacion` en las especificaciones, regenerar la voz (T23), los planos de «En la práctica» y los del reel.
4. La previa del amarre otra vez, con la corrida que junta todo lo que vuelve a dibujar «En la práctica» (`tasks/t/t22b.md`).

## Qué espera a Gabriel

Aprobar el diseño, cuando esté.

## Archivos y órdenes

- `specs/<slug>.yaml` (`video.aplicacion`), `nudos/guion.py` (`ESCENAS`), `nudos/montaje.py` y `nudos/practica.py`.
- `python -m nudos guion <slug> [--oir]` y `python -m nudos calidad <slug>`.
- Las previas del 29 nov, en `D:\nudos\previas\29-nov\`.

## Diseño

Lo propone la sesión.

## Lo medido

Hoy, en la previa del amarre (3:33), «En la práctica» dura 22,8 s: el amarre de la pata a 3 veces su velocidad, con la primera frase, y lo demás en cámara rápida, con la segunda. En el diseño de T22a duraba unos 11 o 12 s en cada piloto.
