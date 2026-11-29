# Tareas: Libro de nudos del Grupo 431

Lo pendiente. El detalle de cada tarea está en `tasks/plan.md`; lo cerrado, con sus fechas, ramas y commits, en `tasks/historial.md`. El estado de cada nudo lo da `python -m nudos estado`.

## Decisiones previas

- [x] D1 Postura de seguridad: ningún nudo sostiene, sube ni baja personas en actividades; la práctica con personas solo con instructor y equipo certificados
- [x] D2 Carta, resorte e imprenta (consecuencias en el plan)
- [ ] D3 Leyenda de los símbolos ✓, + y ★ de la Tropa (antes de T12)
- [x] D4 GitHub Pages en la cuenta personal (`Gaboelc`), repositorio público
- [x] D5 Se trabaja desde la app de Claude con la computadora vinculada
- [ ] D8 Especificaciones de la imprenta: sangrado, color y formato (antes de T13)
- [x] D10 Las fichas y los videos se renderizan en Blender; la compra del paquete no hace falta (24 nov)
- [x] D11 El motor usa `ipctk` con `numpy` y `scipy` (24 nov)

## Pendientes de Gabriel

- [ ] Revisar el texto de las fichas de T5 (ballestrinque), T6 (vuelta de escota) y T6b (los tres nudos de T6b)
- [ ] Decidir si el visor anima en 3D los pasos con los cuadros del motor, para girar el nudo mientras se ata (lo opcional de T24, después de T21; cambia la lista de tipos del sitio, decisión 7)
- [ ] Confirmar los números ABOK: el simple (46), el arnés de hombre (153), la silla de bombero (1100), el rizo (1402), el pescador (1414), el pescador doble (294), el constrictor (la sesión puso 1249 y la fuente dice 1188), el adujado (3089) y los amarres redondo y trípode, que quedaron sin número
- [ ] El paso de preparar del ocho (abierto desde el punto de control de la tanda 1)
- [ ] Filtro 2 de todos los nudos: alguien que nunca lo ha hecho lo ata solo con la ficha impresa (en pausa desde el 9 nov); se registra en cada especificación

## Fases 1 a 3

- [x] T1 a T7c y T9 a T10, con los puntos de control 1, A, 2, B y C
- [ ] T8 Cabeza de turco (provisional; Gabriel la deja para el final del plan)
  - [x] Al volver: Gabriel trajo un método plano; la propuesta está en el plan (T8 con el método plano)
  - [x] Gabriel aprueba el diseño plano y responde sus preguntas (23 nov)
  - [x] Borrador de los pasos 1 a 5 con la skill `nudo-nuevo` (esfuerzo medio); Gabriel lo aprueba (23 nov) y pasa a `modelado`
  - [ ] El paso del anillo, el terminado sin apretar y el borrado de la plantilla y el tubo, con `referencia` y `comparar`
  - [ ] Error construido y `specs/cabeza-de-turco.yaml` con el texto de la ficha; la ficha cabe (hecho con los pasos 1 a 5; falta comprobarlo con el anillo)
  - [x] Gabriel revisa el texto de la ficha (23 nov, con los pasos 1 a 5)
  - [x] Filtro 1 de los pasos 1 a 5, con la ficha de e1a2f47 (23 nov). Cuando entre el paso del anillo, Gabriel lo ata y se anota otra vez
  - [x] Registrar el filtro 1 y publicar el sitio con la cabeza de turco en `publicados.txt` (23 nov, con los pasos 1 a 5)

## Fase 4: producción de los 30 nudos restantes

Las tandas 1 a 5 están en el sitio, en `cuerda-ok` y con el filtro 1 (35 nudos con el as de guía, el ballestrinque, la vuelta de escota y el amarre cuadrado del piloto). A todos les falta el filtro 2.


## Fase 5: render en Blender, motor de física y videos (propuesta del 23 nov)

El orden lo eligió Gabriel el 23 nov: primero las dos pruebas de concepto, en ramas que no entran a `main`; con las dos aprobadas, la implementación, probada con los nudos piloto; y al final todos los nudos a la vez, sin tandas.

- [x] T14a y T14b, las pruebas de concepto del motor y del render y el video, con los puntos de control D y E (24 nov)
- [x] T15 Motor de física de la cuerda (XL) (28 nov; el diseño y su «Cómo se hizo», en el historial)
  - [x] T15a La pila elegida en `nudos/fisica/` y `pyproject.toml` (S) (24 nov)
  - [x] T15b La varilla: estiramiento, flexión y peso (la torsión, medida y fuera), con la catenaria y la elástica (M) (24 nov)
  - [x] T15c El contacto y el roce sin atravesarse (IPC y CCD), con el cabrestante y la tabla inclinada (L) (24 nov)
  - [x] T15d Asentar y apretar dentro de `construir` (`--motor`), con los pilotos de la fase 2 y su página de prueba (L) (24 nov)
    - [x] Gabriel revisa en papel `build/motor/prueba.pdf` (24 nov): le gustan los terminados del as de guía y del ballestrinque, los pasos casi iguales a los de hoy se ven bien y en gris se distingue. El amarre lo quiere más apretado
    - [x] Amarre cuadrado más apretado: los ahorcados apilados uno sobre otro, en una sola banda, en vez de uno al lado del otro. Gabriel aprobó la página de prueba (`build/ahorcados/prueba.pdf`) el 24 nov
    - [x] Filtro 1 del amarre cuadrado otra vez, de los pasos 4 a 7 y del terminado, con la ficha nueva: aprobado por Gabriel el 24 nov (dd48d6e), y el sitio publicado con el amarre nuevo
    - [x] Las fallas de curvatura de la vuelta de escota con el motor (radio 0,87 en el último paso, 0,85 en el error y 0,77 en el reverso), en T15f (24 nov)
  - [x] T15e Calibrar con cuerda real: Gabriel mide la cuerda y fotografía cuatro nudos apretados (S) (28 nov)
    - [x] Gabriel midió la cuerda y fotografió tres nudos (25 nov); `config/cuerdas.yaml` con la cuerda medida y los pilotos con ella, sin fallas
    - [x] Punto de control: Gabriel aprobó la cuerda medida con `revision/t15e/t15e-color.pdf` (25 nov)
    - [x] La foto del amarre cuadrado apretado: Gabriel lo ató con paracord y mandó cuatro fotos (28 nov, `entradas/t15e/amarre-cuadrado-1.jpg` a `-4.jpg`)
    - [x] Los amarres tallados, como la foto (Gabriel, 28 nov): las vueltas en bandas pegadas a los palos, los ahorcados apretándolas contra el cruce y los ballestrinques separados del cruce. Con subagentes en paralelo (a pedido de Gabriel), en la rama `claude/amarre-tallado`
      - [x] La página de prueba del cuadrado (`prueba-tallado`), con la foto, el de hoy y el tallado: Gabriel la aprobó el 28 nov
      - [x] Los cuatro amarres tallados (el trazado y `tallar` con el motor, sin perder cuerda), el texto de los pasos 1 y 2 del cuadrado y su voz, y el video del cuadrado con el apretado tallado (28 nov)
      - [x] Punto de control: Gabriel aprobó la página de los cuatro amarres y su filtro 1, con las fichas impresas con el motor (28 nov, 1bab87f). Integrados a `main` y con el sitio publicado
  - [x] T15f `construir` usa el motor en cualquier nudo y anfitrión, comprobado con los pilotos (M) (24 nov)
    - [x] Las mallas de todos los anfitriones, las plantillas por el motor, `referencia` y `comparar` con él, y los cuatro pilotos sin fallas (24 nov)
    - [x] Punto de control: Gabriel revisó «Cómo se hizo T15f» en el plan (24 nov)
  - [x] T15g La sección aplastada y la torsión en el render, con T16 (M) (25 nov)
    - [x] El aplastado contra la madera y entre cuerdas, y la trenza con el marco sin torsión, medidos en los pilotos (25 nov)
    - [x] Punto de control: Gabriel aprobó la página de prueba y dejó el aplastado activo (25 nov)
- [x] T16 Las fichas se renderizan en Blender, probado con los pilotos (M) (25 nov)
  - [x] `imprimir` dibuja con Blender, con la escena, la cámara y los nombres de three.js; `comparar` tolera el ruido de Cycles (25 nov)
  - [x] Punto de control: Gabriel aprobó `build/blender/prueba.pdf`: Blender se ve mejor en todos los casos (25 nov)
- [x] T17 Animación entre pasos con el modo «atar» del motor, con el as de guía y el amarre cuadrado de piloto (L) (25 nov)
  - [x] Diseño de los caminos de la mano, aprobado por Gabriel (25 nov)
  - [x] `prueba-atar`: los dos pilotos atados sin fallas y los 10 s en Blender (25 nov)
  - [x] Punto de control: Gabriel aprobó los videos de prueba (25 nov)
- [ ] T18 Videos: horizontal en 4K a 60 fps y 68 Mbps (YouTube, y una copia en 1080p en el visor) y vertical en 1080 × 1920 a 60 fps (Instagram), con los pilotos (M)
  - [x] Diseño en el plan, con el costo de render medido (25 nov)
  - [x] Punto de control: Gabriel aprobó el diseño y respondió sus cuatro preguntas (25 nov)
  - [x] `python -m nudos video` con los dos pilotos: las previas, con el audio (26 nov)
  - [x] Punto de control: Gabriel aprobó las previas corregidas (punta cerrada, remate sin codo, sin brincos al recoger) y el audio (26 nov)
  - [x] Pulir a fondo el render en Blender y el motor de física: Gabriel lo discutió el 26 nov y salió el pulido a fondo (T20 a T24, abajo)
  - [ ] Los pilotos en 4K y su video en el visor pasan a T22, con el aspecto y la estructura nuevos. Quedan sin efecto el render de los pilotos con el código de hoy y la medida del umbral 0,01 contra el 0,03
  - [x] Quitar el modo video viejo de `render/blender/escena.py` (en T20b, 26 nov)
- [ ] **El pulido a fondo** (propuesta del 26 nov, aprobada el mismo día; el diseño está en el plan)
  - [x] T20 El aspecto (26 al 28 nov): la cuerda real en el estudio (el paso a paso y los errores) y en el campamento J&E Gray 02 (la apertura, la aplicación y el cierre), con la trenza en la geometría, el foco que sigue la acción y el desenfoque de movimiento (`nudos/aspecto.py`, `render/blender/video.py`). Los videos van a 60 fps con EEVEE a 32 muestras: unos 3,4 s por cuadro de 4K y unos 11 días para los 36. Las fichas siguen en Cycles y no cambian (T20c no hizo falta). Gabriel aprobó la prueba de 10 s en 4K con EEVEE (28 nov). El detalle, en el historial
  - [ ] T21 El motor al atar: largo fijo, manos que agarran y gravedad en lo que cuelga (XL; la sesión del plan)
    - [x] T21a Medir el movimiento de hoy: `python -m nudos calidad` (`nudos/fisica/calidad.py`), con la medida de los dos pilotos en el plan (26 nov)
    - [x] Punto de control: Gabriel aprobó el diseño de T21, con la medida y la meta (27 nov)
    - [x] T21b Las poses de video y el largo fijo (`animar.poses_video`, 27 nov)
    - [x] T21c La guía nueva con el as de guía (27 nov): la mano que agarra, lo suelto con su peso, el tiempo de quinto grado y una manera de atar por paso: la gaza pequeña volteando una bolsa (2), la mano que acerca el chicote (3), la cinta (4 y 7), el barrido (5) y el lazo (6); la cuerda de más espera en una bolsa dentro del nudo. La previa dura 40,5 s, sin brincos, picos ni temblores, con 12 paradas en seco de la punta, y la prueba de 10 s en 4K es del paso 4. El detalle está en «Cómo se hizo T21b y T21c» del plan
      - [x] Punto de control: Gabriel aprobó la previa y la prueba en 4K (27 nov). Antes pidió que la cuerda de más no subiera en diagonal en el paso 3 y que la cola no se enrollara en el paso 5, y le encantó el paso 4, con la cámara que se aleja y la gaza que se recoge
    - [x] T21d El amarre cuadrado con largo fijo (27 y 28 nov): la madeja no pasa por debajo del palo de abajo, que descansa sobre la cuerda en la mesa, así que la cuerda sale de la mano (Gabriel, 27 nov). La mano la tiende quieta donde la dibuja el paso, lo que falta espera sin verse donde va a quedar, y la cuerda tiene siempre 2314 nodos. La previa dura 50 s, sin brincos, picos ni temblores y con el largo a 0,36 %, y la prueba de 10 s en 4K es del paso 4, las dos con EEVEE. Las fichas no cambian. El detalle está en «Cómo se hizo T21d» del plan
      - [x] Punto de control: Gabriel aprobó T21d (28 nov) y pidió los amarres tallados, como su foto (en T15e)
    - [ ] T21e El error, la falla y la aplicación, con los tres pilotos (L; el diseño, en el plan)
      - [x] El diseño en el plan, con las pruebas del motor que lo deciden: el as de guía al revés se deshace alrededor de un poste y el bien hecho aguanta; el amarre con los ahorcados por encima resiste el doble que el bien hecho con cualquier tensión u holgura, así que su falla va con el plan B; la eslinga terminada con el error necesita su trazado (28 nov)
      - [x] Punto de control: Gabriel aprobó el diseño (28 nov), con la primera tanda en el as de guía
      - [x] La primera tanda, el as de guía entero (Gabriel, 28 nov: primero con él): su error y su vuelta atrás, su terminado con el error, su falla con el poste y su aplicación (el toldo), con `prueba-falla`. En `main` desde el 28 nov, con la suite entera (1069 pruebas)
        - [x] El motor los arma sin fallas, brincos, picos ni temblores: el bien hecho aguanta y el del error se deshace (28 nov; el detalle, en el plan)
        - [x] Las previas del error, del terminado con el error y del uso con el error y bien hecho, y la suite entera (986 pruebas) (28 nov)
        - [x] La previa del toldo (28 nov)
        - [x] `referencia` antes y después con `comparar` (28 nov): los 36 `modelo.json` iguales byte a byte, y las imágenes también (las del amarre cuadrado, impresas otra vez con los dos códigos)
      - [x] Punto de control: Gabriel aprobó las previas del as de guía (28 nov)
      - [ ] La segunda tanda, los cuerpos: la eslinga (con sus fotos: su terminado con el error, sus tres fallas y la repisa) y el amarre tallado (T15e, en `main` desde el 28 nov: su error, sus dos fallas y la mesa)
        - [x] Volver a medir el giro del palo con el amarre tallado (28 nov): el error queda flojo (no se puede apretar sin que se le corran los ahorcados) y resiste 3 veces menos hasta los 3°, pero a los 8° casi alcanza al bien hecho. La prueba de Gabriel con cuerda real decide entre la física y el plan B (en el plan)
        - [ ] El paso 7 del terminado con el error del as de guía dio un brinco en una corrida (388 d/s² en la punta) y ninguno en otra: el motor no da lo mismo dos veces en los tramos largos
        - [ ] «En la práctica» como la pidió Gabriel (28 nov, por T22b): el as de guía atado alrededor de un árbol y el toldo colocado en su cabo (con su diseño, que Gabriel aprueba antes), y la mesa del campamento armada, con el amarre de una pata a velocidad normal y los demás en cámara rápida (con el amarre tallado)
          - [x] El diseño en el plan (28 nov), con las medidas de la utilería (T22c): el as de guía en el comedor, atado en el aire junto al tronco sobre un apoyo que no se ve, en la cumbrera, con el toldo como tela del motor; la mesa, con los costados amarrados acostados en el suelo, la pata explicada como en el video y lo demás con movimientos rígidos
          - [x] Punto de control: Gabriel aprobó el diseño de «En la práctica» (28 nov), con el as de guía en la cumbrera
          - [x] El as de guía en el árbol: el paso de rodear el tronco, las poses con la gaza alrededor del tronco, el apoyo que no se ve, el tramo de la cumbrera con su prusik y el toldo como tela del motor (`nudos/fisica/tela.py`); en `main` el 29 nov
            - [x] Las fichas y las poses con la gaza alrededor del tronco, el apoyo, el ancla del firme y rodear el tronco (`nudos/practica.py`, `tests/test_practica.py`)
            - [x] El toldo: doblado en la tierra, levantado, extendido sobre la cumbrera y tenso (probado sobre una cumbrera quieta)
            - [x] La escena entera con el motor y su previa (`prueba-falla`): sin fallas, brincos, picos ni temblores (29 nov)
            - [x] Punto de control: Gabriel aprobó la previa del as de guía en el árbol (29 nov: «I like it»)
          - [ ] La mesa: la pata explicada como en el video y lo demás en cámara rápida, con movimientos rígidos
        - [ ] Antes, el paso a paso de la eslinga con el largo fijo: la cuerda del video mide lo que pide el paso 3 (131,8 d) y el 4 dibuja 115,4, así que al terminar sobran 16,4 d de cola que el apretado del video no sabe llevar. Se arregla en el motor, solo en el modo «atar» (Gabriel, 28 nov: «En el motor»; la ficha, publicada, no cambia). Cuando se ate sin fallas en `comprobar` ni en `calidad`, avisarle a T22b
          - [x] La cuerda alcanza para la punta de la ficha, los cruces van en el mapa del tablón y la cola no necesita apretado (28 nov)
          - [ ] Guiar la cuerda por el tablón: hoy el motor se traba en los pasos 2 a 4, porque la guía va en línea recta y atraviesa la madera
      - [ ] Punto de control: Gabriel revisa las previas de la eslinga y del amarre
  - [ ] T22 El video completo: capítulos, guion, cámara, tarjetas, errores, aplicación y reel (L)
    - [x] Borrador del guion hablado de los dos pilotos (`config/guion/`) y su prueba (`prueba-guion`), a pedido de Gabriel, para que la voz suene natural (27 nov)
    - [x] Gabriel oyó el primer borrador: le gustó, pero la apertura sonaba a youtuber, no dice diminutivos ni «así», y los puntos suspensivos estiraban palabras. Segunda versión, con el estilo en el plan y las tomas sin titubeos (27 nov)
    - [x] Gabriel no quiere comparaciones («como un ojo», el conejo): tercera versión, sin ellas (27 nov)
    - [x] Gabriel aprobó el estilo del guion hablado con la tercera versión de los dos pilotos (27 nov): las reglas están en el plan, en el guion de T22a, y valen para los guiones de los 36 nudos
    - [x] T22a El diseño en el plan, el guion de los tres pilotos en su especificación (formato v1.14), la hoja `guion <slug>` y la maqueta de las tarjetas (`prueba-tarjetas`) (27 nov)
    - [x] Punto de control de T22a: Gabriel aprobó el diseño completo (28 nov)
      - [x] Gabriel eligió las tres aplicaciones (el cabo de un toldo en un poste, la mesa del campamento y la repisa en la cocina) y que en ellas el nudo se tense y aguante (27 nov)
      - [x] Gabriel decidió que la duración no limita: el video dura lo que haga falta para explicar bien, sin recortar escenas (27 nov)
      - [x] Gabriel aprobó «En la práctica» de los 36 nudos, con siete cambios suyos y «tienda de campaña» en vez de «carpa», también en las fichas de la margarita, la media llave y dos cotes y el tensor ajustable (27 nov)
      - [x] La tarjeta del paso sale y vuelve a entrar en cada paso, y el nombre «Grupo Guías y Scouts Huetares 431» con el logo del grupo van en la apertura, en el cierre y en la ficha (Gabriel, 28 nov)
      - [x] Gabriel eligió la paleta «Huetares», la del logo del grupo, y no quiso el logo en la esquina (28 nov)
      - [x] Gabriel aprobó el guion del as de guía (28 nov)
      - [x] El cuadro quieto va en lo que necesitas, la seguridad y la pantalla final; los errores llevan una animación de lo que pasa cuando el nudo se hace mal (`falla`, Gabriel, 28 nov)
    - [ ] T22b La implementación y la previa entera de los tres pilotos; punto de control
      - [x] La primera parte (28 nov): los capítulos con el tiempo que marca la voz, la cámara continua (cero paradas), las tarjetas dibujadas por Edge con el vidrio desenfocado, el reel con los subtítulos quemados, el `.srt`, los capítulos para YouTube, la pista de `mezcla.pista()` y el armado por tramos, con los cuadros en D:. Los errores y la aplicación son huecos con su tarjeta y su voz, hasta T21e. El detalle está en «Cómo se hizo la primera parte de T22b» del plan
      - [x] Las previas enteras del as de guía y del amarre cuadrado, con la voz, la música y las tarjetas, en `build/videos/<slug>/` del worktree (28 nov). Al verlas se arreglaron la memoria de los procesos, el volteo de la revisión y el cierre
      - [ ] Punto de control: Gabriel ve la previa entera del as de guía y del amarre cuadrado
        - [x] Una cámara más quieta (Gabriel, 28 nov: «la cámara se mueve demasiado»), con las dos previas otra vez
        - [x] Los palos del video, de rollizo pelado y gris oscuro, elegidos por Gabriel (28 nov): uno paralelo a las tablas parecía transparente
        - [x] Los ahorcados del amarre cuadrado, apilados y por encima del firme (Gabriel, 28 nov): en la plantilla, y en `main` con la página y el filtro 1 de los pasos 4 a 7 y del terminado, aprobados por Gabriel el mismo día. El detalle está en «Cómo se hicieron los ahorcados del amarre cuadrado, por encima del firme y apilados» del historial; lo que quedó justo para T21e, en el resumen de T15 del plan
        - [x] El firme pegado al palo de abajo, sin zigzag con el motor, y el apretado del video sin brincos (29 nov): Gabriel aprobó la página de los pasos 2 a 4 con el motor el mismo día, sin volver a atarlo (no cambia ningún cruce), y está en `main`. El detalle está en «El 29 de noviembre, al atar el video otra vez» del historial
        - [ ] La previa del amarre otra vez, con los ahorcados nuevos
        - [ ] El sitio con la ficha nueva del amarre cuadrado, si Gabriel lo pide (el amarre está en `publicados.txt`)
      - [ ] La eslinga de andamio no se ata con el largo fijo: su cuerda mide lo que pide el paso 3 (131,8 d), el paso 4 dibuja 115,4, y los 16,4 d de cola de más del último paso no los sabe llevar el apretado del video. Gabriel decidió que se arregla en el motor (28 nov), sin tocar la especificación: lo hace T21e en su tanda de la eslinga, y su previa espera ese aviso
      - [ ] La segunda parte, con lo que deja T21e: los errores (el error, su falla y el paso correcto que aguanta) y la aplicación con su utilería, en sus huecos
        - [x] El capítulo de errores del as de guía con el error atado (28 nov): el error con la ✗, el nudo terminado con él en cámara rápida, la falla con el poste, la vuelta atrás, el paso correcto con la ✓ y el bien hecho que aguanta, con la voz partida por frases; en el reel, el error y el paso correcto. El detalle, en el plan
        - [x] Punto de control: Gabriel vio la previa del as de guía con el capítulo de errores y la aprobó (29 nov)
        - [ ] Los errores del amarre y los demás errores (`otros`), cuando T21e los entregue; hoy van con su hueco
        - [ ] La aplicación como la imagina Gabriel (28 nov, al ver las previas): en el as de guía, el nudo se monta en un árbol y se coloca el toldo; en el amarre cuadrado, se arma una mesa, con una pata explicada y el resto en cámara rápida. La animación es de T21e (avisada el 28 nov); la cámara rápida, el horario con la voz y la cámara, del montaje de T22b
        - [x] El as de guía ata la cumbrera del toldo a un árbol (diseño aprobado el 28 nov, en T21e): su voz dice ahora «La gaza rodea el árbol», y no «el poste» (Gabriel, 28 nov)
      - [ ] Gabriel comprueba con cuerda real la falla de cada error de los tres pilotos, antes de dibujarla
    - [ ] T22c La utilería de «En la práctica» de los 36 nudos: cómo se ve cada objeto de los 9 lugares, cómo se hace (en código en Blender, o con una textura o un modelo CC0 de Poly Haven), su escala, su forma para el motor de T21e y el orden (L, con el modelo grande; el diseño, en el plan)
      - [x] El diseño en el plan (28 nov): la tierra con el suelo del HDRI proyectado, el catálogo de los 9 lugares con el foco de cada escena, las formas de choque, los nueve nudos cuya escena pide otra medida que su ficha, las descargas y el orden, con la página de prueba de los pilotos
      - [x] El comedor otra vez (28 nov): Gabriel vio la toma de lejos y dijo que los árboles y la lona se veían de muy baja calidad. Se rehicieron (la lona tensa y arena, el tronco con la corteza fotografiada `bark_bluegum`, el tejido `book_pattern`, el dobladillo, las costuras y los ojales), con su página «antes y ahora»
      - [x] Las cinco descargas de los pilotos (28 nov): la corteza, el tejido, la tierra de cerca, las matas de pasto y las ollas, con la página de los pilotos «antes y ahora». Gabriel decidió también la medida de la escena en los nueve nudos, la bandera (la de Costa Rica), la pañoleta (la escaneó) y dejó a mi criterio el color de las lonas (el toldo, arena)
      - [x] Punto de control: Gabriel aprobó el diseño con la página de los pilotos (28 nov)
      - [x] La base (28 nov): `nudos/utileria.py` (el catálogo, los lugares de los pilotos, las formas de choque para el motor y las mallas de numpy), `render/blender/utileria.py` (`armar`: la tierra, los objetos, las cuerdas de utilería y las matas), `prueba-utileria` y sus 10 pruebas
      - [ ] Los pilotos: el comedor del as de guía, la mesa del amarre cuadrado y la repisa de la eslinga de andamio; punto de control con su página de prueba
        - [x] El comedor del as de guía con los cuadros de T21e (29 nov): `prueba-utileria --aplicacion`, la cuerda, la cumbrera quieta hasta B, la lona que se mueve con sus ojales y las cuerdas de las esquinas
        - [x] Que T21e haga descansar la lona sobre la cumbrera entre su nodo 0 y B (29 nov: la apoyó en un riel, y la cuerda ya no se ve por encima)
        - [ ] La copia del prusik en su nodo (cómo llega su anillo al ojal 0) y la del tensor en B
        - [ ] La mesa en la cámara rápida (`movimientos`) y la repisa con sus eslingas, cuando T21e las entregue
        - [ ] Que el video (T22b) llame `utileria.armar` en las escenas del campamento, con el sol del lugar
      - [ ] Los demás lugares, cada uno con su página de prueba: la tienda, el resto del comedor, la leña, el asta, los árboles, el resto de la cocina, el fogón, el arroyo y el almacén
    - [ ] Los tres pilotos en 4K y en vertical; punto de control
  - [x] T23 El sonido (26 y 27 nov): la voz de Gabriel clonada como de estudio (Qwen3-TTS desde su muestra del DJI, con Sidon; la muestra, fuera de git en `entradas/_voz/`), cinco canciones compuestas en código con el motivo en celesta, el foley del motor y la mezcla a −14 LUFS (`nudos/voz.py`, `musica.py`, `foley.py`, `mezcla.py`; `prueba-voz`, `prueba-musica`, `prueba-mezcla` y `prueba-voz-propia`). El detalle, en el historial
  - [x] T24 El visor (26 y 27 nov): material físico, RoomEnvironment, AgX con contraste, oclusión ambiental con la cámara quieta y lygia (`sitio/fisico.js`), publicado en el sitio. Gabriel lo abrió en la computadora y en un celular de gama baja, y todo anduvo bien (27 nov). El detalle, en el historial
  - [x] Borrar los cuadros del as de guía en `%LOCALAPPDATA%\nudos\cuadros` (con permiso de Gabriel, 27 nov): los 1080 viejos del 25 nov (35,9 GB) y los 585 de la prueba de 10 s (14,6 GB). Quedan los `atado` de los dos pilotos
- [ ] T19 Todos los nudos a la vez: el motor, las fichas y los videos en una sola corrida, `comparar` contra la referencia de antes, y se borran `relajar()` y `apretar()` (L). Antes, los guiones, las voces, la música y la falla de cada error de los 36, comprobada con cuerda real (la tabla de aplicaciones ya está aprobada, en T22a)
  - [x] Antes de T19: los 36 nudos construyen sin fallas con el motor (27 nov; fallaban 15, no 5). `separar` no mueve los puntos quietos de la plantilla, el motor parte de la cuerda relajada cuando `separar` no puede y la malla de la cornamusa va sin holgura. El detalle, en el historial
    - [x] Punto de control: Gabriel aprobó el arreglo y se integró a `main` (28 nov, 18f72c0)
  - [ ] Gabriel decide qué pasa con `relajar()` en el paso 5 de T19: ahora es la partida de respaldo del motor y no se puede borrar tal cual (se queda en `nudos/libre.py` o pasa a `nudos/fisica/`)
  - [x] Los guiones hablados de los 33 nudos que faltan, en su especificación (formato v1.14) y con su escena en `guion.ESCENAS`: los 36 tienen guion, revisado por Gabriel tanda por tanda (28 nov; el detalle, en el historial). Queda:
    - [ ] Gabriel decide el reel del tensor ajustable: la línea de la aplicación es la primera frase de la que aprobó, y esa frase habla del nudo de liberación rápida. Se puede cambiar el orden de sus dos frases, o que `video.reel` cambie también esa frase (código de T22b)
    - [x] En los amarres redondo, diagonal y trípode, la `voz` de los pasos se queda como está: el tallado no cambió ningún paso, y Gabriel aprobó su filtro 1 sin cambiar el texto (28 nov)
    - [ ] La cabeza de turco: cuando entre el paso del anillo (T8), su `voz`, y la apertura dice «seis pasos»
  - [ ] Gabriel comprueba con cuerda real la falla de cada error y de cada uno de `otros` de los 33, antes de dibujarla (el video no puede mostrar una falla que no pasa):
    - [ ] Ballestrinque: con el chicote por encima de la diagonal, al tirar del firme las vueltas se desenrollan del poste y la cuerda se suelta
    - [ ] Vuelta de escota: con el chicote por encima de la delgada, al tirar de los dos firmes la delgada se sale del seno y las cuerdas se separan
    - [ ] Cabeza de turco: con el firme rodeado al revés, al apretar el tejido no se traba y el anillo se afloja y pierde la forma; con el tejido empezado por encima, se deshace; con la cuerda cruzada al seguirla, se tuerce; y apretada de una vez desde un extremo, se deforma
    - [ ] Simple: con el chicote entrando por encima, al tirar no queda nudo y la cuerda se desarma; con muy poco chicote, al apretarlo se corre hasta la punta y se suelta
    - [ ] Ocho: con el chicote entrando por debajo sale un nudo simple, que se pasa por un ojal en el que el ocho bien hecho se traba (hace falta un ojal de ese tamaño; si no hay uno que lo muestre, la falla cambia)
    - [ ] Ocho doble: con el seno entrando por encima sale un simple con la cuerda doble, que después de cargarlo queda trabado y no se afloja, mientras el ocho bien hecho se afloja doblándolo; con las cuerdas cruzadas, al cargarlo se aprieta disparejo
    - [ ] As de guía español: con los lados subidos por debajo del borde de abajo, al tirar de los firmes las gazas se salen y el nudo se deshace; tirando de una sola gaza, una crece y la otra se achica
    - [ ] Mariposa alpina: con la punta del ojo por encima del cruce de abajo, al tirar de los firmes no queda nudo y la cuerda queda recta; apretada desde un solo firme, se deforma y la gaza se corre
    - [ ] Margarita: con la vuelta al revés, al tirar de los firmes el seno se escapa y ese lado se deshace; con la punta de un seno muy corta, se escapa
    - [ ] Arnés de hombre: con el seno por encima del otro firme, al tirar de la gaza no queda nudo y la cuerda queda recta; apretado con la gaza suelta, se tuerce y la gaza se achica hasta soltarse
    - [ ] Silla de bombero: con el segundo lazo debajo del primero, al sacar las gazas el nudo se deshace; con un cote flojo, la gaza se corre al cargarla
    - [ ] Rizo: con el segundo cruce al revés sale un nudo de vaca, que al tirar de los firmes se tuerce y se suelta; con las puntas en lados opuestos, al tirar se desarma; con las puntas muy cortas, se afloja y se salen
    - [ ] Pescador: con el chicote de la crema por encima de las dos cuerdas, al tirar de los firmes la crema se desliza por el nudo de la azul hasta salirse; con la vuelta alrededor de una sola cuerda, la unión se corre; con un chicote muy corto, su nudo se sale por la punta al apretarlo
    - [ ] Pescador doble: con el chicote de la azul por debajo de las dos cuerdas, al tirar de los firmes la azul se desliza por el nudo de la crema hasta salirse; con el chicote por una sola vuelta, el nudo queda flojo y se corre; con un chicote muy corto, se sale por la punta
    - [ ] Nudo aguja: con el chicote por debajo del tramo que vuelve, al tirar del firme las vueltas se corren y el sedal se suelta del destorcedor; con las vueltas montadas, queda flojo y las vueltas se corren
    - [ ] Ballestrinque doble: con la segunda vuelta por debajo del firme, al tirar a lo largo del poste el nudo resbala; con las dos primeras vueltas del lado contrario, resbala apenas se carga
    - [ ] Constrictor: con el chicote por encima del firme sale un ballestrinque, que después de tirar y soltar se afloja y deja de apretar; atado sobre una tabla, la diagonal no muerde y se suelta
    - [ ] Fugitivo: con el seno del firme por encima de la punta del primero, al tirar del firme se desarma; con los senos cambiados, el firme lo deshace y el chicote no lo suelta; con el tercer seno por encima, se suelta solo
    - [ ] Media llave y dos cotes: con el segundo cote al revés, con tirones hacia un lado y hacia el otro los cotes se aflojan y se corren; con los cotes alrededor de las vueltas, se aprieta contra el poste hasta quedar trabado
    - [ ] Nudo de liberación rápida: con el seno por encima del firme, al tirar del firme se sale y el nudo se deshace; apretado tirando del chicote, se suelta
    - [ ] Presilla de alondra: con el chicote por debajo del tramo que sube, al tirar se deshace; con las dos vueltas en el mismo sentido sale un ballestrinque, que no falla al usarlo (la falla solo muestra que es otro nudo; si eso no sirve en el video, ese error va sin falla animada)
    - [ ] Prusik: con la gaza por encima de los tramos, al tirar las vueltas se abren y el cordino se suelta de la gruesa; con una vuelta montada, se corre de golpe
    - [ ] Tensor: con el segundo lazo sin meter, al tirar del chicote el nudo de arriba se desarma; con el nudo muy cerca del palo, el seno llega al palo y el firme queda flojo; al soltar el chicote, el firme se afloja
    - [ ] Tensor ajustable: con una vuelta que no rodea el firme, cuando la tienda tira el nudo se corre hacia la estaca y el viento se afloja; con el remate dentro de la gaza, también se corre
    - [ ] Vuelta de braza: con el chicote por encima del firme las dos veces, al tirar la vuelta se abre y la cuerda se suelta del palo; con una sola vuelta, el chicote se sale
    - [ ] Amarre redondo: cerrado sin ahorcados, al tirar de un palo a lo largo se corre respecto al otro; con un solo amarre, al empujar la punta de un palo los dos giran uno sobre el otro
    - [ ] Amarre diagonal: con los ahorcados por encima del palo de arriba, al empujarlo gira sobre el de abajo; empezado con un ballestrinque en un solo palo, el hueco queda abierto y el palo se mueve; con la cuerda floja, se corre
    - [ ] Amarre trípode: cerrado sin ahorcados, con una olla colgada los palos resbalan y las patas se abren hasta que el trípode baja; con las vueltas muy apretadas, las patas no se abren o la cuerda se estira
    - [ ] Adujado: con los senos sin alternar, al soltarla salen cocas y se enreda; sin pasar el seno por la punta, el seno se sale del ojo y las vueltas se sueltan; con el extremo dentro, sale enredada
    - [ ] Puño de mono: con las últimas vueltas por fuera, al sacar los dedos se corren y el puño se deshace; con un juego de cuatro vueltas, queda chueco y con un lado flojo; apretado solo desde el firme, se deforma
    - [ ] Refuerzo de cabo: con el chicote por encima de la curva, al tirar del extremo corto el seno sale y el refuerzo se deshace; tirando de más, el chicote queda suelto; con las vueltas flojas, se corre y se sale por la punta
    - [ ] Eslinga de barril: con las asas sin enganchar, al levantar el balde el anillo se abre y el balde se cae; con el anillo por debajo de la mitad, se voltea, y en el borde, se sale por arriba; con la cuerda fuera del centro de la base, se inclina
    - [ ] Vuelta de cornamusa: con el cote al revés, cuando el viento tira el cote se suelta y la driza se corre; empezada por el cuerno cercano, la carga queda sobre un solo cuerno (no falla al usarla: si eso no sirve en el video, ese error va sin falla animada); con muchas vueltas, se atasca y no se suelta
- [ ] Punto de control de la fase 5

## Fase 6: libro y primera edición

Va después de la fase 5: las fichas del libro salen con la cuerda del motor y el render nuevo.

- [ ] T11 Material inicial: portada, "cómo leer una ficha", glosario, seguridad e índice (S, depende de D1 y la tanda 1)
- [ ] T12 Anexos de la Wak y de la Tropa (S, depende de D3 y T11)
- [ ] T13 Edición 1: PDF completo, colofón, registro de cambios, etiqueta en git e impresión (S, depende de la fase 4, la fase 5 (T19), T11 y T12)
- [ ] Punto de control final: edición 1 impresa y todos sus QR responden
