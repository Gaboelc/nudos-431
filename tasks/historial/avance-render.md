# El avance del render en una línea

Gabriel lo aprobó el 3 dic de 2026 («Sí, así»). Rama `claude/funny-feynman-babcd6`, encima de `claude/competent-yonath-4c7908` (de6d547, el sello del 4K): las dos entran juntas.

## Objetivo

Que `python -m nudos video` muestre su avance en un bloque que se reescribe en su lugar, con la hora a la que terminan el nudo y la cola, que abajo queden solo los hechos, y que lo mismo quede en un archivo para la gestora.

## Estado

Hecho, con sus pruebas; sin integrar a `main` y sin probar en una terminal de verdad con un video de verdad.

- **`nudos/avance.py` (nuevo).** El `Avance` es el `aviso` que `video.cola` le pasa a `armado.hacer`: lo que se le dice es un hecho y se escribe arriba; las marcas (`avance.marcar(aviso, …)`) dicen por dónde va. Con un aviso cualquiera (`print`, `video-pasos`, la prueba del aspecto, las pruebas), las marcas no hacen nada y todo sale como antes.
  - En una terminal (Windows Terminal o PowerShell; en la consola vieja enciende los códigos de VT): tres líneas que se redibujan a lo más una vez por segundo, cortadas al ancho de la ventana. Al terminar la cola, el bloque se borra.
  - Fuera de una terminal (redirigido a un archivo): una línea de avance por minuto, sin ningún código de control.
  - Los hechos: cada tramo listo, cada sección lista (cuántos cuadros, en cuánto y a cuántos s por cuadro), cada formato listo (la línea de siempre), cada nudo y lo que anota `cola.txt`, y los errores.
- **La hora de fin.** Los segundos por cuadro de la sección en curso (desde 5 cuadros), y lo medido antes: por formato y tipo de sección («estudio» o «practica»), lo que tardó cada formato y cada nudo. Lo medido se guarda en `avance.json` («medidas», las últimas 10 de cada cosa), así que la corrida siguiente estima desde el principio. Lo que no sale de la sección en curso se dice «(estimada)». Si del reel no hay ninguna medida, la línea dice cuándo termina el 4K y que el reel está sin medir; sin nada, no dice ninguna hora. Las horas se redondean a 5 min si faltan menos de 3 h, a 10 si faltan menos de 12, y si no, a media hora («mañana hacia la 1:00», «el sábado 5 hacia las 9:30»).
- **`NUDOS_VIDEOS/avance.json`,** junto a `cola.txt`: el nudo, su número y la cola, el formato, la sección, los cuadros y los tramos, los segundos por cuadro, las horas de fin del formato, el nudo y la cola con si son estimadas, la línea, el último hecho, `actualizado`, `terminado` y `cortada` (con Ctrl+C), y las medidas. Se escribe con otro nombre y se renombra; si alguien lo tiene abierto justo entonces, se queda el de antes.
- **Lo que se dibuja no cambia.** Solo se agregaron avisos: ningún archivo de `video.CODIGO_RENDER` ni de `armado.CODIGO_PRACTICA` cambia, y `nudos/armado.py`, `nudos/video.py` y `nudos/avance.py` no están en el cierre de `nudos.animar` ni de `nudos.construir` (mirado con `cache._recorrer`). El orden y los tiempos del render son los mismos: `hacer` calcula la lista de formatos antes de atar (la misma expresión, solo más arriba), y una prueba compara lo que recibe Blender con `print` y con el avance.

## Archivos y órdenes

- `nudos/avance.py`, y las marcas en `nudos/armado.py` (`_Grupo`, `armar`, `hacer`) y `nudos/video.py` (`cola`).
- Pruebas: `tests/test_armado.py`, la sección «E: el avance de la cola», sin Blender ni Edge (el Blender de mentira y un reloj de mentira). `python -m pytest tests/test_armado.py tests/test_video.py`.

## Para la próxima sesión

- Lo que un ffmpeg o Edge escriben solos en la consola (solo en un error) puede quedar debajo del bloque y borrarse al redibujar; el error que corta el video sí llega como hecho.
- Dos corridas a la vez en la misma carpeta de videos (una previa en un worktree y el 4K en A:) escriben el mismo `avance.json`: lo que dice es de la última que escribió, y cada una guarda las medidas que leyó al empezar más las suyas, así que las de la otra se pierden.
- `video.dibujar` (el de `video-pasos` y la prueba del aspecto) sigue con su línea cada 10 cuadros: no pasa por la cola.
