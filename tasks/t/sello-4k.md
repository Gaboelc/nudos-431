# Sello del 4K: un video al día no se vuelve a dibujar

## Objetivo

Que `python -m nudos video <slug>` no vuelva a dibujar un video en 4K, ni su reel, si ya está hecho y al día. El 3 dic, al relanzar la cola de los tres pilotos, Edge y Blender dibujaron otra vez el as de guía entero en 4K (unas 5 h de tarjeta) solo para llegar a «ya está armado» (88a189d). En 4K y en el reel, `armado.armar` borra al terminar la carpeta con las tarjetas y los tramos, y el sello (`<video>.imagen.json`) se miraba recién al codificar.

## Estado

Hecho en la rama `claude/competent-yonath-4c7908`, sin integrar. Entra a `main` cuando termine el 4K del amarre y la eslinga, que Gabriel corre desde A: (cada Blender nuevo lee el código de A:), y antes de la cola de los 33.

## Lo que cambió

- `armar` calcula, antes de las tarjetas, lo que entra al video: los nombres de los cuadros, sus zooms, el largo de los tramos, `ARMADO`, el color, el vidrio (`radio` y `SATURA_VIDRIO`), el tamaño, los fps, la huella de las tarjetas, los ajustes de x264 y `COLOR`. Es lo mismo que decide el sello de la imagen, con la huella de las tarjetas en lugar de dónde va cada una, que se sabe solo al dibujarlas. La misma huella da el mismo lugar: así lo da por bueno `tarjetas.guardadas` en la previa.
- Si el video existe y su sello trae esa misma «entrada», sale sin abrir Edge ni Blender, con el aviso «ya está armado con lo mismo que entra; no se dibuja nada». En 4K y en el reel borra la carpeta de trabajo, como al terminar (lo que haya dejado una corrida cortada). Vale para los cuatro formatos.
- El sello guarda la «entrada» al codificar, y también cuando un video que ya estaba se comprueba por su imagen después de dibujar («ya está armado»). Ese conserva su fecha.
- `hacer` no cambió: en cada corrida hace y pega la pista, y escribe los subtítulos, la descripción, el montaje y la copia del visor, como hoy.

## Las claves no cambian

- `armado.py` no está en `video.CODIGO_RENDER`, ni en `armado.CODIGO_PRACTICA`, ni en el cierre del atado (`test_el_motor_no_cambia_de_huella`). `rutas`, `_clave`, `huella_tramo` y `sello` no se tocaron: las rutas solo se calculan antes que las tarjetas.
- Medido con el video de mentira de las pruebas, con el código de antes y con el nuevo: los mismos cuatro tramos (`t0000-5a19e702ff64c35c` a `t0003-a61e6a6a3a1a3504`) y el mismo sello de la imagen (`fd05232bb23fae8b` en 4K y `4953358db2a23b93` en la previa). Este cambio no hace codificar otra vez ningún video hecho.

## Las pruebas (`tests/test_armado.py`, sin Blender)

- `test_un_video_al_dia_no_abre_ni_edge_ni_blender`, en 4K y en la previa: la segunda corrida no abre Edge ni Blender, no codifica, no toca el sello y, en 4K, borra lo que dejó una corrida cortada.
- `test_si_cambia_lo_que_entra_se_vuelve_a_dibujar`: cada cosa de la «entrada», cambiada sola, hace dibujar otra vez (12 casos, también sin el video).
- `test_un_sello_de_antes_sin_lo_que_entra_no_se_da_por_bueno`: como el del as de guía, se dibuja como antes, no se codifica otra vez, se sella con su fecha, y la vez siguiente ya no se dibuja.
- Dos pruebas viejas daban por hecho que la segunda corrida pasaba por los tramos: `test_el_video_es_el_mismo_que_uniendo_los_tramos` ahora pide que no se abra Edge, y `test_sin_el_indice_de_las_tarjetas_no_se_rehace_un_tramo_hecho` borra antes el video, para seguir probando los tramos.
- **Los errores a propósito.** Con el `armado.py` de antes fallan las tres que miran el arreglo («se abrió Edge o Blender», y el sello sin «entrada»); las de los cambios pasan, porque el código de antes siempre dibuja. Con el nuevo: sin la huella de las tarjetas en la «entrada» falla `[las tarjetas]`; sin mirar si el video existe, `[sin el video]`; sin sellar el que ya estaba, la del sello de antes (`KeyError: 'entrada'`).
- `python -m pytest tests/test_armado.py -k "not blender"`: 73 pasan y 16 quedan fuera, en 78 s (con prioridad baja, mientras corría el 4K). No corrí la suite entera.

## El as de guía ya hecho

- Sus sellos son del 2 dic: el del 4K, `{"imagen": "146d85fa5bdb8bdf", "cuadros": 12848}`, y el del reel, `{"imagen": "fa581ff6a5c06313", "cuadros": 2905}`. No traen «entrada», y no se dan por buenos a ciegas.
- Con este código, `video as-de-guia` hace lo de hoy una última vez: Edge dibuja las tarjetas, Blender todos los cuadros (los 21 GB que dejó la corrida de las 3:25 se borraron a las 4:03) y, si la imagen sigue igual, dice «ya está armado», no codifica y le pone la «entrada» al sello. El 2 dic, el 4K y el reel tardaron 255 min. Desde ahí, nunca más.
- Les pasa lo mismo al amarre y a la eslinga: se dibujan ahora con el código de A:, y sus sellos saldrán sin «entrada». Son seis videos.
- No sé si la imagen del as de guía sigue igual: no lo medí, porque hace falta armar su montaje, que gasta procesador mientras corre el 4K.

## Propuesta: sellarlos sin redibujar (no está hecha)

- Si el video existe y su sello trae «imagen» pero no «entrada», primero las tarjetas (las guardadas o Edge), después las huellas de los tramos y el sello de la imagen. Si es el guardado, se le agrega la «entrada» y se sale sin abrir Blender; si no, sigue como hoy y lo dibuja.
- No es a ciegas: es la misma comprobación que hace hoy `codificar`, que solo necesita los nombres de los cuadros y dónde va cada tarjeta, hecha antes de Blender y no después. Contar los cuadros, como hace `video.ya_armado` con los videos de T18, sí sería a ciegas.
- Cuesta solo Edge: las tarjetas del as de guía en 4K tardaron unos 24 min el 3 dic (de 3:27 a 3:51, con los dos Blender andando), y las del reel son la cuarta parte de cuadros. Los seis videos, cerca de hora y media de Edge, contra unas 4 h de Blender por nudo.
- En `armar`: con un sello de antes, las tarjetas no se dibujan a la vez que los cuadros, y después de `nombrar_tramos()` se compara el sello y se sale. Unas 8 líneas y una prueba.

## Archivos y órdenes

- `nudos/armado.py` (`armar`) y `tests/test_armado.py` (el fixture `video` y las pruebas del sello). En `docs/comandos.md`, una frase en `video`.
- `python -m pytest tests/test_armado.py -k "not blender"`.
