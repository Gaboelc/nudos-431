# Prueba: la tela que guarda arrugas

## Objetivo

Que la tela del motor conserve una parte de sus dobleces y se vea menos lisa. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

En la propuesta iba después de las telas que se mueven; Gabriel las quiere a la vez. No esperes a esa sesión: parte de la bandera que ya se mueve.

## Qué hacer

1. **La base:** `D:/nudos/motor-mejoras/bandera.py`, la bandera del asta con el motor. Cópiala a tu carpeta; no la cambies en su lugar.
2. **La fricción interna,** en la flexión de `nudos/fisica/tela.py` (`Lona`), como opción apagada: cada doblez opone algo de resistencia a cambiar, y por eso conserva parte de su forma al soltarse. La idea, en https://cdfg.mit.edu/assets/files/cloth_friction.pdf. Empieza por lo más simple que se vea, como un ángulo de reposo que se corre cuando el doblez pasa de un límite.
3. **Dos telas:** la bandera, y un paño que se dobla, se suelta y se cuelga, donde las arrugas deberían quedar.
4. **El tamaño de las celdas:** son de unos 7 cm en el toldo y más chicas en la bandera, y una arruga más fina que una celda no puede salir del motor. Prueba también una malla más fina en el paño y di desde qué tamaño se nota. Si con la malla de hoy no se ve nada, compárala con arrugas que solo se dibujan, y di cuál conviene.

La sesión de las telas que se mueven también puede tocar `tela.py`, en su rama. No hace falta ponerse de acuerdo: no se junta nada hasta que Gabriel decida.

## Qué medir

- Cuánto del doblez queda al soltar la tela, con la opción y sin ella.
- Los subpasos sin converger y los segundos por cuadro, con la opción y sin ella.
- Que con la opción apagada la bandera salga idéntica a la de hoy, y que con ella dos corridas iguales den lo mismo.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/arrugas/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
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
