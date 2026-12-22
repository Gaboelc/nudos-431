# El aspecto de los videos: la mesa, la luz y la tarjeta

Gabriel, 22 dic: «Para que los videos se vean mejor: Me parecen las 3». Salen de `tasks/t/revision-22dic.md` («Mejoras para los videos»). Cada prueba se hace con cuadros de Blender y la elige Gabriel, de a una. Nada queda como definitivo hasta que él elija.

## Qué falta

1. **La cinta de la punta en la cuerda crema:** la blanca ya está elegida y programada (abajo, «La cinta blanca, programada»), pero en la crema casi se pierde. Falta que Gabriel diga qué cinta lleva la crema; recomendada, la negra, con su cuadro de Blender cuando haya ventana.
2. **La luz de «En la práctica»:** elegida («C, relleno fuerte», Gabriel, 22 dic) y programada (abajo, «La luz C, programada»). Falta ver los otros siete lugares y un trozo en movimiento, con la tarjeta, y conectarla en las escenas de los 33.
3. **La tarjeta y la cuerda:** (a) que la tarjeta no tape la cuerda: lámina `tarjeta.png` entregada, en la fila de Gabriel; recomendé la B (abajo, «La prueba de la tarjeta»); (b) el brillo de la cuerda: lámina `brillo.png` entregada; recomendé la B (abajo, «La prueba del brillo de la cuerda»).
4. **Lo elegido entra todo junto al final, una sola vez,** porque `render/blender/aspecto.py` y `nudos/trenza.py` están en la huella de todos los cuadros. `nudos/lugares.py`, `render/blender/lugares.py` y `nudos/video.py` no se tocan hasta que la rama de las escenas (`claude/escenas-33-549ea1`) esté en `main`.

**La mesa ya está elegida** (Gabriel, 22 dic): «La D», la de hoy con el naranja más vivo. La madera no cambia; el naranja (`ESTILOS["real-vivo"]` de la prueba) va solo en los videos de los 33. Al entrar, las huellas de los pilotos, de la ficha y del visor no se pueden mover.

Los tres pilotos no se rehacen. Las fichas y el libro no cambian.

## Lo ya decidido, que no se vuelve a proponer

- Los palos y la tabla, gris oscuro (146, 140, 130): no le gustó ningún café (28 nov).
- El color «tarde» va en la composición, encima de todo (30 nov). Las láminas lo llevan.
- «En la práctica» va a +0,75 y la mesa del campamento a +0,5 (30 nov).
- La tarjeta del paso sale y vuelve a entrar en cada paso (28 nov).
- No se bajan las muestras.

## Lo medido

### 1. La mesa (22 dic)

Cuadros de Blender a 1920 × 1080, con los ajustes del 4K de los 33, el color, la viñeta y el grano del video. Diferencia de color (CIE76) entre la mediana de cada pieza y la de la mesa que tiene a menos de 90 px, con máscara, sin bordes y sin lo que está en sombra. La de hoy da 31 en la cuerda sola; la revisión había medido 29,8.

| Mesa (madera clara, oscura) | Naranja: cuerda, amarre, eslinga | Cuerda azul: cuerda, amarre, eslinga | Palos | Tabla |
|---|---|---|---|---|
| A, hoy (204, 160, 112), (116, 74, 42) | 31, 50, 42 | 50, 66, 44 | 32 | 22 |
| **B, gris cálido** (222, 206, 186), (150, 130, 110) | 47, 60, 57 | 50, 71, 42 | 33 | 21 |
| C, gris casi blanco (236, 232, 225), (176, 171, 163) | 56, 65, 63 | 55, 74, 47 | 37 | 25 |
| D, hoy con el naranja (255, 112, 0) | 34, 50, 46 | 50, 66, 44 | 32 | 22 |

- **Lo que se pierde con B y C:** la mesa se separa menos del fondo gris del estudio (de 25 a 28 hoy, a 6 u 8). El borde se sigue viendo por su sombra.
- **D casi no ayuda** (de 31 a 34) y acerca el resaltado al rojo de la cinta del chicote; además ya no sería el ámbar de la ficha.
- **Descartadas antes de la lámina:** un gris cálido más oscuro (190, 174, 156), que baja la tabla a 15; uno claro (208, 204, 197), con la tabla en 21; y una madera a medio camino (204, 176, 146), con la tabla en 17. Un gris de luminosidad media se confunde con los palos: por eso las dos que quedan son más claras.

### La punta con el naranja nuevo (22 dic)

El as de guía a los 58 s, paso 5: el tramo resaltado llega hasta la cinta. Diferencia de color entre la cinta y el naranja: 22 con el ámbar de antes y **8 con el naranja elegido**. De lejos, la punta se pierde. Salidas, con el naranja elegido: cinta roja oscura (150, 8, 24), 18; **cinta blanca (236, 233, 226), 47**. Un naranja a medio camino (240, 126, 16) llega solo a 14 y se acerca más a la mesa: quedó fuera de la lámina. Ninguna especificación ni guion nombra el color de la cinta. La cinta de hoy es (226, 92, 22) en la mesa y en «En la práctica»; ahí no hay tramo resaltado.

### La cinta blanca, programada (22 dic)

Gabriel, 22 dic: «C, blanca». Va en los 33, en todos los formatos (también las previas), en la mesa y en «En la práctica»: `armado.CINTA_33` y `armado._cinta`. No toca ningún archivo de las huellas.

- **Los pilotos no se mueven:** `info_escena` y `_base_practica` dan lo mismo que antes en los tres, en todos los formatos, en el estudio, en el campamento y en «En la práctica» (12 de 12 cada uno). En los 33 cambian todas.
- **Las escenas de los 33:** `nudos/escenas33/dibujo.py` (en su rama) arma su propio lote y todavía no lee la cinta. Al conectarlas al video hay que sumarle `armado._cinta(slug)` a `datos["aspecto"]`. Varias de sus cuerdas van hoy sin cinta.
- **`video.video_pasos`**, el de T18, solo con los pasos, sigue con la roja: está en `nudos/video.py`, que no se toca. No es el video que se publica.
- **En la cuerda negra se ve bien:** 35 de diferencia en el as de guía; junto al naranja, 46.
- **En la crema casi se pierde:** 7 de diferencia, contra 58 de la roja, y la trenza de la crema sola varía más que eso (unos 19). Medido en el pescador doble, «Cómo saber que quedó bien», sobre un cuadro de la previa del 15 dic con la cinta retocada (`D:/nudos/aspecto-videos/punta-crema.png`), no con un dibujo de Blender. De cerca queda la diferencia de textura, lisa contra trenzada. Donde el tramo resaltado llega a la punta no hay problema.
  - Nudos: **pescador, pescador doble, rizo y vuelta de escota**, en el chicote de la crema. El prusik también tiene crema, pero sus dos puntas salen del encuadre en lo que se miró.
  - En «En la práctica», las escenas con la cuerda clara: el perímetro (ballestrinque) y el viento a la anilla (liberación rápida). El cordón de la linterna es un anillo, sin puntas.
- **Salida recomendada:** cinta negra solo en la cuerda crema. La cuerda negra, que sirve de muestra, se separa 34 de la crema y 45 del naranja. `asp.materiales` lee una sola cinta por lote: para que cada cuerda lleve la suya sin mover la huella de los pilotos hay que ponerla en un guion aparte, como `video_ajustes.py`.

### La cinta en la cuerda crema (22 dic, lámina `punta-crema.png`)

- La blanca casi se pierde en la crema (diferencia 7, con un cuadro retocado). Se le va a preguntar a Gabriel con `punta-crema.png`: la blanca, la de hoy y una oscura (azul marino o negra).
- **Medido en la mesa, con Blender** (diferencia CIE76 contra la crema / contra el naranja): blanca 4 / 50, la de hoy 53 / 12, azul marino 42 / 67, negra 42 / 61. **Recomendé la azul marino solo en la crema.** En el pasto y de lejos se confunde con el fondo oscuro; ahí la de hoy se ve más.
- **Gabriel eligió la azul marino** («C, azul marino», 22 dic): (20, 38, 92), solo en la crema; la negra sigue con la blanca. **Programada:** `armado.CINTA_CLARA_33`, que va en «cintas» por estilo (`crema` y `real-claro`), y `render/blender/cinta_clara.py`, que la pone sin tocar `aspecto.py`. En la mesa, solo si el nudo tiene cuerda crema, en todos los formatos; en «En la práctica», siempre. Las escenas la toman con las mismas dos líneas de la luz. Los pilotos, 12 de 12 huellas iguales.
- **Punta con cinta en cuerda crema, en la mesa:** pescador, pescador doble, rizo y vuelta de escota. En las escenas de los 33 las cuerdas van hoy sin cinta.
- **Orden:** `python -m nudos.prueba_cinta preparar`, `dibujar mesa` y `dibujar practica` (dentro del candado), `medir` y `lamina marino` (o `negra`).
- **Error corregido (cb78bbe7):** las láminas `brillo.png` y `tarjeta.png` tenían el pescador doble con las dos cuerdas negras; una es crema. La del brillo ya se repitió, con sus medidas; la de la tarjeta no. Lo que tapa la tarjeta no depende del color.

### 2. La luz (22 dic)

- **La mayor parte de lo negro es la foto del lugar** (la loma, los árboles de atrás y el color del suelo), que en la escena es una emisión: ninguna luz le llega. El relleno va por los dos lados: más luz del cielo para los troncos, el toldo y las cuerdas, y la foto multiplicada solo en la sombra. Multiplicar guarda el contraste; sumar es lo que la deja lechosa.
- «Casi negro» es menos de 24 de 255: en el 4K ya hecho da 38,6 %, como la revisión; en el cuadro sin comprimir, 33 %.

- **Cerca del sol no hay relleno** (`VELO`, de 15° a 50°): la foto ya trae ahí el velo de la lente, y con relleno los árboles se veían lavados en el asta. Salió al mirar la C a tamaño real; la medida no lo muestra.

| Casi negro y contraste | Toldo | Nudo de cerca | Asta |
|---|---|---|---|
| A, hoy | 33 %, 53 | 21 %, 53 | 25 %, 59 |
| B, relleno 0,7 | 21 %, 54 | 7 %, 52 | 14 %, 58 |
| **C, relleno 1,6** | 14 %, 54 | 2 %, 51 | 7 %, 57 |

- El brillo medio sube poco (el toldo, de 48 a 52 y 58 de 255) y las sombras largas se quedan: no parece de mediodía.
- **Sin comprobar:** los otros siete lugares, el fogón entre ellos, y cuadros seguidos en movimiento.

### La luz C, programada (22 dic)

`armado.RELLENO_33` (1,6), en todos los formatos de los 33. La cuenta de la foto está en `nudos/luz_practica.py`, y lo de Blender en `render/blender/luz_practica.py`, que se pone encima de `utileria.py` sin cambiarlo. `armado.aspecto_practica(slug)` da la cinta blanca y el relleno; en los pilotos, nada. Las previas de los 33 también van ahora con `utileria_ajustes.py`, por la luz, sin los otros ajustes.

- **Los pilotos no se mueven:** 12 de 12 huellas iguales en cada uno, con la cinta y la luz juntas.
- **La cinta naranja de «En la práctica»** es la misma de la mesa, (226, 92, 22), puesta en T20a para la cuerda real (`aspecto.AJUSTES_CUERDA`): en `punta.png` y en `luz.png` sale del mismo valor. Pasa a blanca en los dos sitios. La roja (214, 52, 32) es la de la cuerda azul de la ficha.
- **Para las escenas de los 33 hacen falta dos líneas,** en `nudos/escenas33/dibujo.py` (`lote`), `datos["aspecto"].update(armado.aspecto_practica(slug))`, y en `render/blender/lugares.py`, `import luz_practica`. Sin la segunda, el relleno no hace nada.
- **La prueba de los siete lugares:** `nudos/prueba_luz.py` (`preparar-siete`, `dibujar-siete`, `hoja`) y el trozo en movimiento (`preparar-movimiento`, `dibujar-movimiento`, `movimiento`).

### 3a. Dónde la tarjeta del paso tapa la cuerda (22 dic)

En los 22 nudos con el atado guardado, solo en el horizontal, con las voces guardadas o estimadas. La tarjeta tapa cuerda en 14, y en 11 tapa la parte resaltada. No mira si un palo o la tabla ya tapaba esa cuerda.

- **Lo resaltado, 5 s o más en un paso:** liberación rápida 3 (10,6 s), pescador doble 5 (9,0), cornamusa 4 (8,0), ocho 1 (7,2) y vuelta de braza 3 (5,4).
- **Lo resaltado, menos:** nudo aguja 2 y 3 (4,0 y 3,2), constrictor 2 y 3 (3,6 y 1,6), pescador doble 2, 3 y 4 (2,0, 2,2 y 2,8), ballestrinque 2, 4 y 5 (2,2, 2,4 y 0,4), ocho 2 (2,2), presilla de alondra 3 y 4 (0,4 y 1,0), ballestrinque doble 2 y 3 (0,8 y 0,4), media llave 2 y 3 (0,6 y 0,4) y cornamusa 2 (0,2).
- **Solo cuerda sin resaltar:** as de guía 5 y 6, eslinga 2, 3 y 4, y amarre cuadrado 6.
- Los otros 14 nudos no tienen el atado guardado: faltan por medir.

### La prueba de la tarjeta (22 dic, lámina `tarjeta.png`)

Tres casos, los peores entre los 33: liberación rápida 3, pescador doble 5 y cornamusa 4. La eslinga y el as de guía salieron de la lámina porque los pilotos no se rehacen. La tarjeta también se cuenta cuando tapa más del 3 % de lo que se ve del palo o de la tabla.

- **A, la de hoy.** Con el título en dos renglones, a la tarjeta le sobra casi la mitad del ancho, y ese vidrio vacío es lo que tapa el lazo de la liberación rápida.
- **B, ajustada a su texto, abajo y al lado libre.** Se queda en el lado donde estaba, salvo que tape y al otro lado tape menos de la mitad (`al_lado`), y nunca va a un lado en que tape lo resaltado más que la de hoy (lo pidió la gestora). Los cuadros de Blender no cambian.
- **C, ajustada, y la cámara le deja su franja** en los pasos en que hoy tapa cuerda. La punta y el firme salen del área del encuadre, así que casi no arregla lo resaltado.

| 19 nudos medidos de los 33, 99 pasos | Tapa lo resaltado | Otra cuerda | Palo o tabla | Pasos |
|---|---|---|---|---|
| A | 70,6 s | 101,8 s | 62,8 s | 46 |
| B | 12,2 s | 10,2 s | 18,8 s | 21 |
| C | 44,2 s | 51,0 s | 37,0 s | 33 |

- **Descartado:** arriba. La tarjeta tapa el palo, y en la eslinga choca con los números de las vueltas (hasta 9,8 s en un paso). Abajo no choca con ninguno: 0 s en la A, la B y la C. Solo la eslinga lleva números.
- **Descartado:** la misma esquina en todo el nudo (`una_sola`, ya sin código): deja 24,2 s de lo resaltado y 69,2 s de otra cuerda.
- **Lo que cuesta la B:** la tarjeta cambia de lado 27 veces, en 11 de los 19 nudos, siempre entre un paso y otro.
- **Lo que cuesta la C:** el nudo sale hasta 12 % más chico (6 % en promedio en los pasos que cambian) y se dibujan otra vez 35 269 de 244 518 cuadros, en 11 nudos.
- **Lo que la B no arregla** (1 s o más de lo resaltado, o 2 s o más de otra cuerda): pescador doble 3 (2,2 s, igual que hoy) y 2 (1,6; hoy, 2,0), cornamusa 4 (3,8; hoy, 8,0) y 3 (3,8 de otra cuerda, igual que hoy), nudo aguja 3 (1,8; hoy, 3,2) y ballestrinque 4 (3,2 de otra cuerda; hoy, 2,4 de lo resaltado). La regla nueva movió dos pasos, pescador doble 3 y cornamusa 3, y ya ninguno tapa lo resaltado más que hoy.
- **Sin comprobar:** los 14 nudos sin atado guardado, el vertical y la tarjeta en movimiento.
- **La medida de `trabajo/tarjeta-salidas.json`** se hizo con las cuatro esquinas; el lado de la B se calculó después sobre ella con `al_lado`, sin repetir la corrida, también con la regla nueva.

- **Orden:** `python -m nudos.prueba_tarjeta medir` (procesador, de a dos nudos, unos 16 min), `preparar`, `dibujar` (dentro del candado, 6 cuadros) y `lamina`.

### 3b. La prueba del brillo de la cuerda (22 dic, lámina `brillo.png`)

La lámina dice cuál es la de hoy y qué cambia en cada opción, como la pidió la gestora: ya no va a ciegas. Todo en 4K, con el naranja elegido. Solo cambian valores del material (`aspecto.material_cuerda`); ni los colores, ni la trenza, ni la luz.

| | Rugosidad | Reflejo (`especular`) | Estirado en el hilo (`anisotropia`) | Pelusa (`sheen`) | Relieve de las fibras (`filamentos`) |
|---|---|---|---|---|---|
| A, la de hoy | 0,34 | 0,5 | 0,75 | 0,3 | 0,4 |
| B, menos brillo y más fibra | 0,5 | 0,35 | 0,6 | 0,3 | 0,7 |
| C, casi mate y con mucha fibra | 0,7 | 0,2 | 0,4 | 0,35 | 1,0 |

| | Bordes de cruce poco claros (as de guía / pescador doble / pescador ya apretado, sin naranja) | Reflejo casi blanco (los mismos) | Titileo en 4K / en 1080p |
|---|---|---|---|
| A | 34 / 43 / 34 % | 9 / 6 / 4 % | 2,2 / 1,7 |
| B | 27 / 44 / 33 % | 1 / 1 / 1 % | 2,0 / 1,4 |
| C | 23 / 45 / 34 % | 0 / 1 / 3 % | 2,2 / 1,4 |

- **Borde de cruce poco claro:** donde un tramo pasa sobre otro del mismo color y la diferencia entre los dos no llega a lo que varía la trenza a cada lado. Es una medida para comparar opciones; no dice cuántos cruces entiende una persona.
- **Titileo:** lo que cambia la luz (L*) de la cuerda entre 6 cuadros seguidos, sin el movimiento parejo de la cámara: pescador doble 5, a los 89 s, con la cuerda quieta.
- **«En la práctica»** se miró, no se midió. De cerca, la A tiene manchas blancas sobre el nudo; la B y la C, no.
- **Recomendé la B:** casi quita el reflejo blanco y titila un poco menos. Los cruces se leen mejor solo en el as de guía; en el pescador doble, igual en las tres. La C deja la cuerda más oscura en el as de guía (21 de luz contra 24 y 26). Medidas repetidas el 22 dic con la cuerda crema (las de antes eran con dos cuerdas negras).
- **Sin comprobar:** el titileo de «En la práctica» y con la cuerda en movimiento, los otros estilos de cuerda (la cabuya trae su propio brillo) y la compresión de YouTube.
- **Orden:** `python -m nudos.prueba_brillo preparar` (procesador, unos 8 min), `dibujar mesa`, `dibujar titileo` y `dibujar practica` (dentro del candado; menos de 3 min cada una), `medir` y `lamina`. La toma de «En la práctica» usa lo que deja `nudos.prueba_luz preparar`.

## Archivos y órdenes

- `nudos/prueba_aspecto_videos.py` (las tomas, la medida y la lámina) y `render/blender/prueba_aspecto_videos.py` (dibuja cada opción sin tocar `aspecto.py`). `python -m nudos.prueba_aspecto_videos tomas`, `dibujar` (dentro del candado: 30 s) y `lamina`.
- La punta: `tomas-punta`, `dibujar-punta` y `lamina-punta` del mismo módulo.
- `nudos/prueba_luz.py` y `render/blender/prueba_luz.py`: `python -m nudos.prueba_luz preparar` (1 min 40 s), `dibujar comedor` y `dibujar asta` (dentro del candado: 4 min 30 s y 2 min 30 s) y `lamina`.
- `nudos/prueba_tarjeta_tapa.py`: `python -m nudos.prueba_tarjeta_tapa [<slug>…]`, unos 20 s por cada tres nudos. Deja `trabajo/tarjeta.json`.
- Leen el atado guardado sin mirar su huella y no escriben en `D:/nudos/cuadros`.
- Pruebas: `tests/test_prueba_aspecto_videos.py`, `tests/test_prueba_brillo.py`, `tests/test_prueba_cinta.py`, `tests/test_prueba_luz.py`, `tests/test_prueba_tarjeta.py` y `tests/test_prueba_tarjeta_tapa.py`.
- En un worktree, `NUDOS_ENTRADAS` y `NUDOS_RECURSOS` van a las carpetas de A:, y `PYTHONPATH` al worktree y a Videos Scout.
- Todo queda en `D:/nudos/aspecto-videos/`; los cuadros sueltos, en `trabajo/mesa/`.
