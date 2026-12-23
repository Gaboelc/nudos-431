# Prueba: la cuerda que se aplasta donde aprieta

## Objetivo

Que en un nudo terminado la cuerda se vea aplastada donde otra la aprieta, como una cuerda real. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

## Qué hacer

1. **Un solo nudo, el as de guía, y solo su terminado.** Es uno de los tres pilotos y nadie lo está apretando ahora. Hoy, sus ejes quedan a 1,01 d o más, y por eso la sección sale redonda.
2. **El dibujo ya sabe aplastar** (`blender.APLASTAR`, `nudos/blender.py`): aplana la sección donde los ejes quedan a menos de 1 d. Lo que falta es que el apretado los deje acercarse: el contacto guarda 0,95 d (`DMIN`, en `nudos/fisica/contacto.py`), y lo usan `asentar.py`, `conjunto.py` y el apretado de la ficha (`nudos/apretar.py`). El límite nuevo va como opción de esta prueba, nunca como cambio de `DMIN` para todos.
3. **Tres imágenes iguales, por delante y por detrás:** hoy, un poco aplastada y más aplastada. Busca los dos valores mirando la imagen; 0,90 y 0,82 d sirven para empezar. En una cuerda real, al aplastarse, la sección se ensancha hacia los lados: comprueba si el dibujo lo hace y, si no, pruébalo.
4. Una lámina con las tres, en Blender y con la cámara de la ficha. Aquí no hace falta un video.

## Qué medir

- **Los mismos cruces** y 0 fallas en las comprobaciones de la ficha; que ninguna cuerda atraviese a otra en el dibujo.
- La distancia más chica entre ejes y cuánto se aplasta la sección en cada valor.
- **Qué arrastraría llevarlo a los 36:** qué terminados y finales de video cambian, y si las piezas ya atadas sirven. Se calcula leyendo el código y las huellas, sin correrlos.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/cuerda/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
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
