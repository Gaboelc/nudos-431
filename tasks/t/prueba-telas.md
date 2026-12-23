# Prueba: las telas que se mueven

## Objetivo

Que en las nueve escenas de los 33 con viento y con la tela quieta, la tela se mueva con el motor. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

## Qué hacer

1. **La bandera** (nudo aguja, vuelta de cornamusa y amarre redondo). El punto de partida es `D:/nudos/motor-mejoras/bandera.py`: ya ondea con `PiezaLona` y el viento de `redondo.campo()`, a 0,32 s por cuadro. Falta sujetar la orilla del asta, que en esa prueba va suelta entre los dos ojales.
2. **La tienda** (tensor ajustable, liberación rápida, pescador y media llave y dos cotes): `lugares.malla_tienda`. Los palos no se mueven; el techo y las paredes se inflan y se sacuden un poco, sujetos donde van los vientos. Las cuerdas quedan como están: la tela no tira de ellas en esta prueba. Si la tela y la cuerda se separan a la vista, dilo.
3. **Lo colgado en el tendedero** (mariposa alpina, `arboles`: `_tela_de_prenda`, `malla_ropa`) y **la lona de la leña** (fugitivo: `lona_sobre_la_pila`), que se apoya en la pila y en las piedras.

Cada tela se le muestra a la gestora apenas esté, sin esperar a las demás. El motor de telas: `nudos/fisica/tela.py`, `conjunto.py` y `viento.py`; el toldo, que ya se mueve, en `nudos/toldo.py`.

## Qué medir

- **La bandera nunca toca el suelo** (Gabriel, 21 dic): la distancia más chica al suelo en toda la escena.
- Si la tela se atraviesa a sí misma, a un palo, a la cuerda o a la pila, en qué cuadros y cuánto. La tela del motor no choca consigo misma: si se nota, di qué costaría.
- Los subpasos sin converger, los segundos por cuadro y lo que pesa cada tela guardada.
- Que el primer cuadro no salga de una tela caída: el viento empieza antes de la toma.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/telas/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Estado

En curso (22 dic). Rama `claude/prueba-telas-e739f6`, sin PR. Todo va apagado: ninguna escena ni ningún video lo usa.

**El código.** `nudos/escenas33/telas.py` (una función por tela), `telas_dibujo.py` (el dibujo sencillo) y `telas_prueba.py` (las corridas, las medidas y las tomas: `python -m nudos.escenas33.telas_prueba <bandera|tienda|ropa|lona> [motor|mide|dibuja]`). Al motor le hicieron falta tres cosas, que sin pedirlas no cambian nada: los apoyos lisos y las capas de tela (`conjunto.Apoyo`, `Capas`), la tela cosida de varios paños (`tela.LonaCosida`) y el aire sobre un cuerpo cerrado (`viento.aire_en_cuerpo`). En Blender, `con_telas` también mueve estas telas (`MOVIDAS`). Pruebas: `tests/test_telas33.py`.

**La bandera** (izar y 15 s de viento, el de `redondo.campo()`):

| Qué | Con el motor | Hoy |
| --- | --- | --- |
| Lo más bajo que llega, izando | 292 d (2,3 m) | 286 d |
| Lo más bajo en el viento | 449 d (3,6 m) | |
| A los palos | 4,5 d o más | |
| A la driza | 1,0 d o más | 1,75 d |
| Se atraviesa a sí misma | 20 de 559 cuadros mirados, 0,46 d como mucho; no se ve | no |
| Subpasos sin converger | 0 de 2.712 | |
| Cuesta | 0,16 s por cuadro (3,6 min la escena), 10 MB | nada |

La orilla del asta va tensa entre los dos ojales, como una cinta: se aparta 0,5 d de la recta. El viento sopla 4 s antes del primer cuadro.

**La tienda** (15 s con el viento de la escena del tensor; palos, estacas, piso y cuerdas quietos):

| Qué | Con el motor | Hoy |
| --- | --- | --- |
| Lo que más se aparta de la forma de hoy | 19 d (15 cm), el medio del techo en la ráfaga más fuerte | |
| La lona en las ocho anillas de los vientos | 0,0 d: tela y cuerda no se separan | |
| A los palos | al de adelante, 0,6 d; en el de atrás se apoya, a 0,05 d, sin entrar | 0,6 d |
| Se atraviesa a sí misma | 0,03 d, en las costuras; no se ve | 0,34 d: la pared asoma por el techo en la costura del alero |
| Subpasos sin converger | 0 de 2.280 | |
| Cuesta | 0,46 s por cuadro (9 min la escena), 41 MB (18 MB si se guardan los nodos del motor) | nada |

**La lona de la leña** (10 s; el viento lo puse yo: 4 m/s, con ráfagas que suben y se quedan, como pide el plan del fugitivo):

| Qué | Con el motor | Hoy |
| --- | --- | --- |
| Lo que recorre la orilla que más se mueve | 78 d (62 cm), a 1,4 m/s como mucho | |
| A la pila | 0,6 d | 0,6 d |
| Al suelo | 34 d | |
| Se atraviesa a sí misma | en 93 de 121 cuadros mirados, hasta 1,7 d, en el pliegue de una esquina que cuelga | no |
| Subpasos sin converger | 0 de 1.680 | |
| Cuesta | 0,39 s por cuadro (6 min la escena), 8 MB | nada |

**Que la tela choque consigo misma.** El motor ya usa `ipctk`, que lo sabe hacer. Medido en la lona, buscar los pares, empujarlos y acortar el paso suma unos 9 ms por iteración de Newton a los 46 que tarda hoy: cerca de un 20 % más. No está medido cuántas iteraciones de más pediría. La malla de partida tiene que venir sin cruces, y hoy la de la camisa, las medias y la toalla ya los traen.
