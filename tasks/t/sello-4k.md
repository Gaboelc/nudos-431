# Sello del 4K: un video al día no se vuelve a dibujar

## Objetivo

Que `python -m nudos video <slug>` no vuelva a dibujar un video en 4K, ni su reel, si ya está hecho y al día. El 3 dic, al relanzar la cola de los tres pilotos, Edge y Blender dibujaron otra vez el as de guía entero en 4K (unas 5 h de tarjeta) solo para llegar a «ya está armado» (88a189d). En 4K y en el reel, `armado.armar` borra al terminar la carpeta con las tarjetas y los tramos, y el sello (`<video>.imagen.json`) se miraba recién al codificar.

## Estado

Hecho en la rama `claude/competent-yonath-4c7908`, en dos commits, sin integrar: el sello con lo que entra (7b7d2fe) y la comprobación con Edge de los sellos de antes, que Gabriel aprobó el 3 dic («Sí, que lo haga»). Entra a `main` cuando termine el 4K del amarre y la eslinga, que Gabriel corre desde A: (cada Blender nuevo lee el código de A:), y antes de la cola de los 33.

## Lo que cambió

- `armar` calcula, antes de las tarjetas, lo que entra al video: los nombres de los cuadros, sus zooms, el largo de los tramos, `ARMADO`, el color, el vidrio (`radio` y `SATURA_VIDRIO`), el tamaño, los fps, la huella de las tarjetas, los ajustes de x264 y `COLOR`. Es lo mismo que decide el sello de la imagen, con la huella de las tarjetas en lugar de dónde va cada una, que se sabe solo al dibujarlas. La misma huella da el mismo lugar: así lo da por bueno `tarjetas.guardadas` en la previa.
- Si el video existe y su sello trae esa misma «entrada», sale sin abrir Edge ni Blender, con el aviso «ya está armado con lo mismo que entra; no se dibuja nada». En 4K y en el reel borra la carpeta de trabajo, como al terminar (lo que haya dejado una corrida cortada). Vale para los cuatro formatos.
- **Un sello de antes, sin «entrada»** (los seis de los pilotos: el 4K y el reel de cada uno), no se da por bueno a ciegas. Edge dibuja primero las tarjetas, no a la vez que Blender, y con ellas se calcula el sello de la imagen. Si es el guardado, se le agrega la «entrada», con su fecha, y sale sin abrir Blender: «ya está armado, con la imagen de su sello; se le agrega lo que entra, sin abrir Blender». Si no, sigue como hoy y lo dibuja, con las tarjetas ya hechas. Es la misma comprobación que hacía `codificar` después de dibujar todo, hecha antes de Blender.
- Al codificar, el sello guarda la «entrada». Si la «entrada» de un sello no es la de ahora pero su imagen sí (si algún día cambia cómo se calcula lo que entra), se dibuja como hoy, no se codifica otra vez y se sella con la de ahora, con su fecha.
- `hacer` no cambió: en cada corrida hace y pega la pista, y escribe los subtítulos, la descripción, el montaje y la copia del visor, como hoy.

## Las claves no cambian

- `armado.py` no está en `video.CODIGO_RENDER`, ni en `armado.CODIGO_PRACTICA`, ni en el cierre del atado (`test_el_motor_no_cambia_de_huella`). `rutas`, `_clave`, `huella_tramo` y `sello` no se tocaron: las rutas solo se calculan antes que las tarjetas.
- Medido con el video de mentira de las pruebas, con el código de antes y con el nuevo: los mismos cuatro tramos (`t0000-5a19e702ff64c35c` a `t0003-a61e6a6a3a1a3504`) y el mismo sello de la imagen (`fd05232bb23fae8b` en 4K y `4953358db2a23b93` en la previa). Este cambio no hace codificar otra vez ningún video hecho.

## Las pruebas (`tests/test_armado.py`, sin Blender)

- `test_un_video_al_dia_no_se_vuelve_a_dibujar`, en 4K y en la previa: la segunda corrida no abre Edge ni Blender, no codifica, no toca el sello y, en 4K, borra lo que dejó una corrida cortada.
- `test_si_cambia_lo_que_entra_se_vuelve_a_dibujar`: cada cosa de la «entrada», cambiada sola, hace dibujar otra vez (12 casos, también sin el video).
- `test_un_sello_de_antes_se_comprueba_solo_con_las_tarjetas`: con la misma imagen, solo Edge, el video no se toca y el sello recibe la «entrada» con su fecha; con otra imagen, las tarjetas y después Blender, como hoy. La vez siguiente, ni Edge.
- `test_con_otra_entrada_y_la_misma_imagen_se_sella_sin_codificar`: se dibuja, no se codifica, y el sello queda con la «entrada» de ahora y su fecha.
- Dos pruebas viejas daban por hecho que la segunda corrida pasaba por los tramos: `test_el_video_es_el_mismo_que_uniendo_los_tramos` ahora pide que no se abra Edge, y `test_sin_el_indice_de_las_tarjetas_no_se_rehace_un_tramo_hecho` borra antes el video, para seguir probando los tramos.
- **Los errores a propósito.** Con el `armado.py` de antes fallan las que miran el arreglo («se abrió Edge o Blender»); las de los cambios pasan, porque el código de antes siempre dibuja. En el nuevo, cada error lo atrapa su prueba, con su aviso:
  - sin la huella de las tarjetas en la «entrada»: `[las tarjetas]`, «no se volvió a dibujar»;
  - sin mirar si el video existe: `[sin el video]`;
  - un sello de antes sellado sin comparar la imagen, a ciegas: `[otra imagen]`, «se dio por bueno sin la misma imagen»;
  - con un sello de antes, las tarjetas a la vez que Blender: `[la misma imagen]`, «no se comprobó con las tarjetas, o se abrió Blender»;
  - sin sellar el que se comprueba después de dibujar: la de otra entrada, «el sello se quedó con la entrada de antes».
- `python -m pytest tests/test_armado.py -k "not blender"`: 77 pasan y quedan fuera las mismas 14 de antes, en 84 s (con prioridad baja, mientras corría el 4K). No corrí la suite entera.
- **Ojo con el nombre:** `-k "not blender"` deja fuera toda prueba con «blender» en el nombre, aunque no abra Blender. En 7b7d2fe, la del video al día se llamaba `…_no_abre_ni_edge_ni_blender` y el filtro la saltaba (había pasado en las corridas que la nombraban); ahora ninguna de estas lo lleva.

## Los seis videos de los pilotos

- Sus sellos no traen «entrada»: el 4K y el reel del as de guía (2 dic: `146d85fa5bdb8bdf`, con 12 848 cuadros, y `fa581ff6a5c06313`, con 2 905), y los del amarre y la eslinga, que se dibujan ahora con el código de A:.
- Con este código, la primera vez que se corra cada uno, Edge dibuja sus tarjetas y, si su imagen es la del sello, queda sellado sin abrir Blender. Las del as de guía en 4K tardaron unos 24 min el 3 dic (de 3:27 a 3:51, con los dos Blender andando), y el reel tiene menos de la cuarta parte de cuadros. Los seis, cerca de hora y media de Edge, contra unas 4 h de Blender por nudo.
- Si la imagen de alguno no es la del sello, es que no estaba al día: se dibuja como hoy, con las tarjetas antes.
- No sé si la imagen del as de guía sigue igual: no lo medí, porque hace falta armar su montaje, que gasta procesador mientras corre el 4K. Lo dirá esa primera corrida: «ya está armado, con la imagen de su sello» o, si no, el avance de Blender.

## Archivos y órdenes

- `nudos/armado.py` (`armar`) y `tests/test_armado.py` (el fixture `video` y las pruebas del sello). En `docs/comandos.md`, dos frases en `video`.
- `python -m pytest tests/test_armado.py -k "not blender"`.
