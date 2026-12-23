# Prueba: el pasto que se mece un poco

## Objetivo

Que el pasto cercano se meza apenas con las ráfagas de la escena, sin parpadear. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

Ojo: en la previa del amarre cuadrado, a Gabriel le molestó que «el suelo, la tierra removida y el pasto se mueven y parpadean» (30 nov). El pasto tampoco lleva brillo («Quítalo», 22 dic).

## Qué hacer

1. **Una toma de unos 5 segundos,** cerca del nudo, en la tienda o en el asta, que tienen viento. La misma toma, con el pasto quieto y con el pasto que se mece.
2. **El césped** se hace en `nudos/escenas.py` (`cesped`, por celdas) y en `nudos/pasto.py`, y se dibuja en `render/blender/utileria.py`. Cada brizna se dobla desde su raíz, que no se mueve; la punta se mueve poco; las vecinas se mueven parecido, y la ráfaga avanza por el suelo con el mismo viento de la escena (`nudos/fisica/viento.py`, `Campo`). Mira si conviene moverlo en Blender con nodos, sin guardar una malla por cuadro.
3. **El suelo, la tierra y las hojas caídas no se mueven.** El pasto lejano, tampoco.
4. Si se ve bien, dos fuerzas para elegir: apenas y un poco más.

## Qué medir

- **El parpadeo,** con el método que ya existe («El parpadeo del pasto», en `tasks/t/velocidad.md`; el límite es 1,7 a un cuarto). Mide también el pasto quieto con la misma toma, y separa lo que se mueve de lo que parpadea.
- Los segundos por cuadro y la memoria de la tarjeta, con el pasto quieto y con el que se mece.
- Que ninguna brizna tape el nudo ni atraviese la cuerda (`limite` y `tapado`, en `nudos/pasto.py`).

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/pasto/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Estado

Abierta el 22 dic. Sin empezar.
