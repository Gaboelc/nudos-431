# El aspecto de los videos: la mesa, la luz y la tarjeta

Gabriel, 22 dic: «Para que los videos se vean mejor: Me parecen las 3». Salen de `tasks/t/revision-22dic.md` («Mejoras para los videos»). Cada prueba se hace con cuadros de Blender y la elige Gabriel, de a una. Nada queda como definitivo hasta que él elija.

## Qué falta

Todo está elegido y programado en los 33 (22 dic): la mesa «La D», la cinta blanca y azul marino, la luz C, la tarjeta «al lado libre», el brillo «B» y el pasto sin brillo.

1. **El video corto con todo junto** (`nudos/prueba_junto.py`, abajo): escrito, sin dibujar. Va en el turno de la gestora, después de la leña: primero la prueba de pocos cuadros y luego las dos tandas. Mirar si la cuerda se pierde en la sombra en las tomas de la estaca.
2. **La tarjeta en movimiento:** `tarjeta-ballestrinque-2.mp4` entregado (del paso 2 al 3); falta que Gabriel diga si el cambio de lado distrae.
3. **El brillo en 4K y en movimiento:** en ese mismo trozo, que es una previa chica, se ven bien el naranja, la cinta blanca y el brillo. En 4K, no visto.
4. **La tarjeta en los 11 nudos que no tienen atado:** adujado, arnés de hombre, as de guía español, cabeza de turco, eslinga de barril, mariposa alpina, ocho doble, prusik, refuerzo de cabo, silla de bombero y tensor.
5. **Integrar,** cuando la gestora dé la ventana. La prueba de unir la rama con `main` del 22 dic no chocó.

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

Gabriel, 22 dic: «C, blanca». Va en los 33, en todos los formatos (también las previas), en la mesa y en «En la práctica»: `armado.CINTA_33` y `armado._cuerda`. No toca ningún archivo de las huellas.

- **Los pilotos no se mueven:** `info_escena` y `_base_practica` dan lo mismo que antes en los tres, en todos los formatos, en el estudio, en el campamento y en «En la práctica» (12 de 12 cada uno). En los 33 cambian todas.
- **Las escenas de los 33:** `nudos/escenas33/dibujo.py` (en su rama) arma su propio lote y todavía no lee la cinta. Al conectarlas al video hay que sumarle `armado.aspecto_practica(slug)` a `datos["aspecto"]`. Varias de sus cuerdas van hoy sin cinta.
- **`video.video_pasos`**, el de T18, solo con los pasos, sigue con la roja: está en `nudos/video.py`, que no se toca. No es el video que se publica.
- **En la cuerda negra se ve bien:** 35 de diferencia en el as de guía; junto al naranja, 46.
- **En la crema casi se pierde:** 7 de diferencia, contra 58 de la roja, y la trenza de la crema sola varía más que eso (unos 19). Medido en el pescador doble, «Cómo saber que quedó bien», sobre un cuadro de la previa del 15 dic con la cinta retocada (`D:/nudos/aspecto-videos/punta-crema.png`), no con un dibujo de Blender. De cerca queda la diferencia de textura, lisa contra trenzada. Donde el tramo resaltado llega a la punta no hay problema.
  - Nudos: **pescador, pescador doble, rizo y vuelta de escota**, en el chicote de la crema. El prusik también tiene crema, pero sus dos puntas salen del encuadre en lo que se miró.
  - En «En la práctica», las escenas con la cuerda clara: el perímetro (ballestrinque) y el viento a la anilla (liberación rápida). El cordón de la linterna es un anillo, sin puntas.
- **Salida recomendada:** cinta negra solo en la cuerda crema. La cuerda negra, que sirve de muestra, se separa 34 de la crema y 45 del naranja. `asp.materiales` lee una sola cinta por lote: para que cada cuerda lleve la suya sin mover la huella de los pilotos hay que ponerla en un guion aparte, como `video_ajustes.py`.

### La cinta en la cuerda crema (22 dic, lámina `punta-crema.png`)

- La blanca casi se pierde en la crema (diferencia 7, con un cuadro retocado). Se le va a preguntar a Gabriel con `punta-crema.png`: la blanca, la de hoy y una oscura (azul marino o negra).
- **Medido en la mesa, con Blender** (diferencia CIE76 contra la crema / contra el naranja): blanca 4 / 50, la de hoy 53 / 12, azul marino 42 / 67, negra 42 / 61. **Recomendé la azul marino solo en la crema.** En el pasto y de lejos se confunde con el fondo oscuro; ahí la de hoy se ve más.
- **Gabriel eligió la azul marino** («C, azul marino», 22 dic): (20, 38, 92), solo en la crema; la negra sigue con la blanca. **Programada:** `armado.CINTA_CLARA_33`, que va en «cintas» por estilo (`crema` y `real-claro`), y `render/blender/cuerda_33.py`, que la pone sin tocar `aspecto.py`. En la mesa, solo si el nudo tiene cuerda crema, en todos los formatos; en «En la práctica», siempre. Las escenas la toman con las mismas dos líneas de la luz. Los pilotos, 12 de 12 huellas iguales.
- **Punta con cinta en cuerda crema, en la mesa:** pescador, pescador doble, rizo y vuelta de escota. En las escenas de los 33 las cuerdas van hoy sin cinta.
- **Orden:** `python -m nudos.prueba_cinta preparar`, `dibujar mesa` y `dibujar practica` (dentro del candado), `medir` y `lamina marino` (o `negra`).
- **Error corregido (cb78bbe7):** las láminas `brillo.png` y `tarjeta.png` tenían el pescador doble con las dos cuerdas negras; una es crema. La del brillo ya se repitió, con sus medidas; la de la tarjeta no. Lo que tapa la tarjeta no depende del color.

### El naranja y el brillo, programados (22 dic)

`armado.NARANJA_33` y `armado.BRILLO_33`, dentro de `armado._cuerda`: van en el aspecto de la mesa y de «En la práctica», en todos los formatos. El brillo lo lee `aspecto.py` del lote; el naranja lo pone `cuerda_33.py`, como otro estilo (`real-ambar-vivo`), sin tocar `trenza.py`. Todos los cuadros de la mesa de los 33 van ahora con `video_ajustes.py`, también en las previas, donde no cambia las muestras ni el trazado. Los pilotos, 12 de 12 huellas iguales. La cabuya no cambia nada: trae sus cinco valores. El mecate conserva su rugosidad, su anisotropía y su pelusa, y toma el especular (0,5 → 0,35) y los filamentos (0,4 → 0,7); los dos salen en el almacén, y la cabuya, también en el arroyo. Vistos en Blender con el código definitivo en `tarjeta-ballestrinque-2.mp4`; la cinta de la crema, no.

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
- **Los siete lugares, vistos** (`luz-lugares.png`): lo casi negro baja de 15–53 % a 2–25 % y el contraste queda igual (2 puntos a cada lado). Nada se ve roto. El que más negro guarda es la leña de cerca (de 53 a 25 %): son los troncos y las hojas contra el cielo.
- **En movimiento, el comedor** (`luz-movimiento.mp4`): el temblor de la sombra entre cuadros es de 0,38 hoy y 0,43 con la C, y el del cuadro entero, 1,75 y 1,43. Las sombras no parpadean.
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


### La tarjeta «al lado libre», programada (22 dic)

`nudos/lado.py` (las cuentas y el lado), `render/tarjetas/lado.css` y `lado.js` (la ajustan y la mudan), y una línea en `armado.hacer`. Cada tarjeta del paso lleva su «lado»; los pilotos no lo llevan, y su página y su huella no cambian. El lado es uno por paso. Las cajas se miden en Edge una vez por nudo (`cajas-paso.json`, junto al atado). El clic de la tarjeta suena de su lado.

**En el vertical la tarjeta sigue arriba,** de 230 a unos 470 de 1920 px: abajo están los subtítulos, la descripción y los botones. También va ajustada y del lado libre, y termina antes del 25 % del alto (hay una prueba).

| 22 nudos, 114 pasos | Tapa lo resaltado | Otra cuerda | Palo o tabla | Pasos | Cambia de lado |
|---|---|---|---|---|---|
| Horizontal, antes | 63,8 s | 99,6 s | 62,8 s | 43 | |
| Horizontal, ahora | 13,2 s | 5,8 s | 18,8 s | 17 | 16 veces, en 10 nudos |
| Vertical, antes | 35,4 s | 41,4 s | 72,4 s | 49 | |
| Vertical, ahora | 27,0 s | 22,6 s | 70,0 s | 37 | 4 veces, en 4 nudos |

- **Nunca tapa lo resaltado más que antes,** en ninguno de los 114 pasos de cada formato.
- **Más de 2 s de lo resaltado, horizontal:** vuelta de cornamusa 2 (4,4 s) y 4 (3,6), las dos igual que antes.
- **Más de 2 s, vertical:** liberación rápida 2 (7,8; antes, 9,2), nudo aguja 2 (3,4, igual), presilla de alondra 2 (3,4; antes, 3,6), ballestrinque doble 2 (2,6, igual), vuelta de braza 4 (2,4, igual) y cornamusa 3 (2,2; antes, 4,0). Ahí la cuerda pasa por arriba a todo lo ancho, y cambiar de lado casi no ayuda.
- Los números de la lámina eran con el atado de ese día y 19 nudos; los atados nuevos cambiaron algunos pasos. El rizo, el pescador y la vuelta de escota, medidos con su atado de `D:/nudos/dos-cuerdas`.

### El suelo estirado de la toma lejana del perímetro (22 dic)

En `perimetro-lejos`, abajo a la izquierda, se veían puntos blancos y el suelo estirado en diagonal. **No es brillo ni una foto mal proyectada.** La foto del suelo se proyecta desde 1,7 m de alto en el centro del lugar; a 5 m de ahí sale estirada más de tres veces, y las hojas claras que trae quedan como rayas. El césped sí llega, pero esa cámara está a más de 4 m y le toca el nivel ralo (`escenas.NIVELES`), que no la tapa.

- **Arreglo:** otro pedazo de la foto, más cercano, como ya se hace en el comedor (`escenas.CORRIDA`). Hacia 200°, corrido 600 d y mezclado entre 200 y 360 d: las sombras de los árboles siguen derechas. No añade briznas.
- **Lo que cambia:** el 39 % de esa toma. En las otras cuatro del perímetro, nada.
- **Dónde está:** `prueba_junto.CORRIDA`, solo en el video corto. **Falta ponerlo para el video de verdad** en el lote de la escena (`nudos/escenas33/dibujo.py`, `lote`), que es de la sesión de las escenas: `datos["escenas"]["formas"]["CORRIDA"]`. En `lugares.escenas_de` cambiaría las ocho escenas de la tienda.
- **Las demás tomas lejanas** de los 33 no se han mirado con esto.

### El pasto casi blanco (22 dic)

- **No lo causa la luz C:** está igual con la luz de hoy, y ya estaba anotado el 4 dic. Es el brillo de las hojas a contraluz (`Specular IOR Level` 0,3 en el césped, las hojas y las plantas de `utileria.py`): sin él, sale verde. El suelo ya lo lleva en 0 por lo mismo.
- **Bajarlo a medias no sirve:** con 0,15 y 0,08 las hojas siguen casi blancas, porque de costado reflejan casi lo mismo. Hay que ponerlo en 0.
- **Lo que cuesta:** junto a la estaca, lo casi negro sube de 23 a 37 % (el pasto a la sombra se veía por ese brillo); la tienda, de 11 a 15 %. El fogón, el arroyo, la cocina y los árboles cambian 2 puntos o menos.
- **Elegido y encendido en los 33** (Gabriel, 22 dic: «Quítalo»): `armado.PASTO_BRILLO_33`, en `aspecto_practica`; lo pone `luz_practica.armar`. No toca las hojas grandes del arroyo. Sin correr todavía: las huellas de los pilotos y las pruebas, por la pausa.
- **Orden:** `python -m nudos.prueba_luz dibujar-pasto` (dentro del candado, 4 min) y `lamina-pasto`.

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
- `nudos/prueba_tarjeta.py`: `python -m nudos.prueba_tarjeta medir [<slug>…]` (procesador, unos 12 min), `resumen` y `mover <slug> <paso>` (dentro del candado). Deja `trabajo/tarjeta/lados.json`. La lámina de las tres salidas se hizo con el código de bff6dfc6.
- `nudos/prueba_junto.py`, el video corto con todo junto (escrito el 22 dic, sin dibujar): 20 s del ballestrinque en la mesa, del paso 2 al que sigue, y 10 s de su escena, el perímetro de estacas (la aprobada, `D:/nudos/escenas-33/sobre-main/ballestrinque.pkl`), a 1080 y 30 por segundo, con las muestras del video final. `python -m nudos.prueba_junto mesa ballestrinque 2` y `practica ballestrinque <pkl>` (dentro del candado) y `unir ballestrinque`, que mide el parpadeo de cada toma. Antes de la tanda larga, las dos primeras con `probar` al final: unos pocos cuadros, en archivos aparte. `practica` necesita `nudos/escenas33`: se corre con la rama unida a `main`.
- Leen el atado guardado sin mirar su huella y no escriben en `D:/nudos/cuadros`.
- Pruebas: `tests/test_prueba_aspecto_videos.py`, `tests/test_prueba_brillo.py`, `tests/test_prueba_cinta.py`, `tests/test_prueba_luz.py`, `tests/test_lado.py`, `tests/test_prueba_junto.py` y `tests/test_prueba_tarjeta.py`.
- En un worktree, `NUDOS_ENTRADAS` y `NUDOS_RECURSOS` van a las carpetas de A:, y `PYTHONPATH` al worktree y a Videos Scout.
- Todo queda en `D:/nudos/aspecto-videos/`; los cuadros sueltos, en `trabajo/mesa/`.

### La franja de la foto de 16K, ya sacada (23 dic)

- **El video de la mesa** (20 s, `D:/nudos/aspecto-videos/junto-mesa-ballestrinque.mp4`): 6,2 GB de pico, 6 minutos de tarjeta. No titila: lo único que salta es la tarjeta al entrar. La cinta blanca llega a 205–218 de 255 con luz y baja a unos 95 en la sombra del palo, unos 3 segundos al pasar del paso 2 al 3.
- **La prueba del perímetro se paró por memoria** con 9,4 GB suyos, con la escena ya armada y antes del primer cuadro.
- **La franja ya sacada:** `prueba_junto` la pasa a Blender si está `trabajo/junto/franja.npy` (`filas_hdr`, de la rama de la prueba del pasto, de −30° a 40°), y `prueba_luz.py` anota la memoria con la escena armada y en el primer cuadro. Solo en la prueba: los videos siguen abriendo la foto entera.
- **La franja sacada es idéntica** a la de siempre (0 números distintos de 208 millones). Con ella, la escena armada ocupa 3,9 GB (pico 4,25), pero **el primer cuadro volvió a pararse por memoria** (02:34): lo mío iba en 8,9 GB y subiendo. No se repite sin ventana.

### La tarjeta pegada a la cuerda (23 dic, calculado, sin programar)

En 19 nudos, 99 pasos por formato; roce: la cuerda a menos de 16 px. En el horizontal, 75 sin roce; 5 se arreglan saliendo antes, 5 al otro lado, 7 entrando después, 3 arriba y 4 sin salida. En el vertical, 80, 2, 1, 4, 0 y 12. En el paso 4 del ballestrinque la cuerda va a 2-20 px de la tarjeta casi todo el paso: hace falta bajarla 24 px y que salga a los 6,4 s. Falta el sí de Gabriel por la mesa.

### Qué llena la memoria en el perímetro (23 dic, medido, sin aplicar)

En el primer cuadro, Blender (EEVEE, Vulkan) sube a la tarjeta todas las mallas y fotos juntas, y mientras tanto la copia ocupa memoria: un salto de unos 4 GB que dura segundos. Un cuadro de la estaca a 640 × 360, sin pasto ni plantas, si no dice otra cosa; pico de Blender:

- Como hoy: 7,5 GB. Con pasto: 8,45. Sin los vientos de la tienda: 6,2 (son 4,8 de los 7,3 millones de triángulos, con el detalle del nudo). Fotos a 2048: 6,5.
- **No sirven:** 4 hilos (7,3), un solo compilador (7,5), pasar las fotos una a una con `gl_load` (8,3), soltar su copia después (las vuelve a abrir). OpenGL (6,3) cambia la imagen.
- **Sirve: por partes.** Antes del primer cuadro, cuadritos de 64 × 36 que van sumando objetos, unos 350 MB nuevos en cada uno: 6,15 GB y la imagen idéntica, píxel por píxel. **La escena completa a 1080: 7,9 GB** (sin eso, más de 8,9 y parada), y 12 s más al empezar, una vez. Contra el cuadro de anoche, 5 niveles de 255 como mucho y 46 píxeles con más de 2.
- Los vientos con 32 lados y 2 anillos, como las cuerdas del perímetro: 0,6 GB menos, y un solo píxel con más de 8 niveles. Van en `nudos/lugares.py` (la sesión de las escenas).
- Sin medir: si la memoria crece a lo largo de muchos cuadros, y el 4K.

### La carga por partes en los videos: dónde iría (23 dic, sin hacer)

Hoy está solo en la prueba (`prueba_luz.por_partes`, si el lugar trae «por_partes»). Para el 4K del campamento:

- **Dónde:** `por_partes`, tal cual, a `render/blender/luz_practica.py`, llamada al final de su `armar`. Ya la importa el guion de «En la práctica» de los 33 (`armado.GUION_UTILERIA_AJUSTES`) y cualquier guion nuevo de las escenas tiene que importarla (`armado.CODIGO_PRACTICA_33`). La cámara de los cuadritos la toma del primer cuadro; en el video los cuadros llegan por tandas (`_dibujar_practica`), así que ahí hay que leer la primera tanda o poner una cámara cualquiera del lugar.
- **Qué huellas mueve:** solo la de «En la práctica» de los 33 (`luz_practica.py` está en `CODIGO_PRACTICA_33`): todos sus cuadros de práctica ya dibujados se volverían a dibujar. No mueve la mesa (`video.CODIGO_RENDER`) ni a los tres pilotos (`CODIGO_PRACTICA` queda igual).
- **Dónde no:** en `utileria.py`, `seguidos.py` o `aspecto.py` movería también a los pilotos.
- **Por saber:** cuánto pide el 4K, y si la memoria crece con los cuadros.

### La tarjeta que toca la cuerda, programada (23 dic; Gabriel, «Apruebo con arreglo»)

- **`nudos/lado.arreglo`**, solo en el horizontal de los 33. Mide cada 0,1 s si la cuerda, con su grueso, queda a menos de 16 px de la tarjeta. Si no la toca, nada cambia. Si la toca, prueba en este orden: salir antes; todo el paso al otro lado; esperar hasta 2 s; todo el paso arriba; y donde más dure. En cada lugar baja 24 px solo si así dura más, y no toca números de vuelta ni tapa el palo. Con menos de 4 s entera, la deja como estaba y avisa. El sonido entra con ella.
- **19 nudos, 99 pasos: 74 sin roce y 25 arreglados; ninguno queda con menos de 4 s.** Calculado con el atado guardado; en movimiento no se ha visto:
  - ballestrinque-doble 2 (14.7 s): baja 24 px, sale a los 7.4 s; 6.5 s entera.
  - ballestrinque-doble 3 (12.3 s): baja 24 px, entra a los 3.8 s; 7.6 s entera.
  - ballestrinque-doble 4 (11.0 s): baja 24 px; 10.1 s entera.
  - ballestrinque-doble 6 (13.7 s): va a la derecha; 12.8 s entera.
  - ballestrinque 4 (9.5 s): baja 24 px, sale a los 6.4 s; 5.5 s entera.
  - ballestrinque 5 (12.8 s): baja 24 px, entra a los 0.5 s; 11.3 s entera.
  - constrictor 3 (7.7 s): baja 24 px, sale a los 5.6 s; 4.7 s entera.
  - constrictor 4 (8.8 s): baja 24 px; 7.9 s entera.
  - media-llave-y-dos-cotes 2 (18.2 s): sale a los 17.8 s; 16.9 s entera.
  - media-llave-y-dos-cotes 4 (8.8 s): baja 24 px, entra a los 0.4 s, sale a los 7.3 s; 6.0 s entera.
  - nudo-aguja 1 (9.9 s): baja 24 px; 9.0 s entera.
  - nudo-aguja 3 (10.9 s): va a la derecha, baja 24 px, entra a los 2.9 s; 7.1 s entera.
  - nudo-de-liberacion-rapida 1 (11.1 s): baja 24 px, entra a los 1.8 s; 8.4 s entera.
  - nudo-de-liberacion-rapida 2 (15.7 s): entra a los 0.6 s; 14.2 s entera.
  - nudo-de-liberacion-rapida 3 (15.2 s): sale a los 13.5 s; 12.6 s entera.
  - nudo-de-liberacion-rapida 4 (17.4 s): baja 24 px, sale a los 11.8 s; 10.9 s entera.
  - pescador-doble 1 (9.5 s): baja 24 px, entra a los 4.0 s; 4.6 s entera.
  - pescador-doble 2 (11.6 s): entra a los 1.8 s; 8.9 s entera.
  - pescador-doble 3 (11.2 s): baja 24 px, sale a los 6.0 s; 5.1 s entera.
  - presilla-de-alondra 5 (13.4 s): va a la izquierda; 12.5 s entera.
  - tensor-ajustable 4 (14.4 s): va a la derecha; 13.4 s entera.
  - vuelta-de-braza 2 (20.1 s): baja 24 px; 19.2 s entera.
  - vuelta-de-cornamusa 1 (11.7 s): va arriba a la izquierda; 10.7 s entera.
  - vuelta-de-cornamusa 2 (10.7 s): va a la izquierda, entra a los 5.2 s; 4.6 s entera.
  - vuelta-de-cornamusa 4 (12.8 s): va arriba a la izquierda; 11.9 s entera.
- Los pilotos, sin cambio en sus huellas. En los 33 cambia la de las tarjetas (`lado.css` y `lado.js`), que todavía no tienen video.

### El vertical (propuesta, sin aplicar)

`D:/nudos/aspecto-videos/tarjeta-vertical.png`: la tarjeta más chica en los reels de los 33 (el número y el título en un renglón, 110 px de alto en vez de 171, sin «Paso 3 de 6» ni los puntos; la letra, de 50 a 46 px) y el nudo 50 px más abajo, que es lo que cabe sin llegar a los subtítulos. De 99 pasos:

- Hoy, sin roce: 80. Con la propuesta y el lado libre: 89.
- Otros 6 quedan bien si además sale antes o entra después, con 2 s enteros por lo menos: ballestrinque-doble 2, liberación rápida 2, pescador-doble 2 y 5, presilla de alondra 2 y vuelta de braza 4.
- Quedan 4: nudo-aguja 2 y cornamusa 3 (1,9 s entera, casi), y los pasos 1 de ballestrinque-doble y pescador-doble, que duran 1,7 s: ahí iría sin tarjeta, porque el subtítulo ya lo dice.
- Solo la tarjeta chica, sin mover el nudo: 85 sin roce. Solo mover el nudo: 83.
- Bajar el nudo cambia el área del reel (`video.FORMATOS`), que comparten los pilotos: tiene que ir solo en los 33.

### Para juntar esta rama con las telas, el pasto y las arrugas (23 dic)

- **No toca `render/blender/lugares.py` ni `nudos/lugares.py`.** Probado con `git merge-tree`: no choca con `main` (8dc23ec5) ni, una por una, con `prueba-arrugas` (dd852817), `prueba-pasto` (72326b56) y `prueba-telas` (bbbc8a0f).
- **Pero cambia lo que `lugares.py` usa.** `render/blender/luz_practica.py`, al importarse, reemplaza cuatro funciones de la utilería: `U.asp.mundo_campamento` (la luz de relleno), `U.cielo` y `U.franja` (la foto aclarada) y `U.armar` (quita el reflejo del pasto al final). Quien también reemplace una tiene que guardar la que encuentra y llamarla; `mece.py`, del pasto, ya lo hace.
- **Los nombres de los materiales cuentan.** El pasto pierde el reflejo por cómo empieza el nombre: `cesped`, `atlas-`, `grass_`, `m-grass`, `m-celandine`, `m-dandelion` (`luz_practica.PASTO`). Un pasto nuevo con otro nombre saldría casi blanco a contraluz.
- **Un guion nuevo de las escenas importa `luz_practica`**; si no, sale con la luz, la cinta y el pasto de antes.
- **La rama del pasto trae copias idénticas** de `nudos/luz_practica.py`, `render/blender/luz_practica.py` y `render/blender/cuerda_33.py`. Y su `render/blender/por_partes.py` es `prueba_luz.por_partes`: al juntarlas queda una sola, la de ese archivo.

### El video corto, entero (23 dic)

`D:/nudos/aspecto-videos/junto-ballestrinque.mp4` (66 MB; `-ligero`, 8 MB) y `junto-tira-perimetro-10s.jpg`: 20 s de mesa y 10 s de perímetro, a 1920 × 1080 y 30 cuadros por segundo, con todo lo elegido. Sin sonido. La mesa es la que aprobó Gabriel, todavía sin el arreglo de la tarjeta.

- **La memoria no crece con los cuadros.** En los tres tramos de 100, el pico (7,9, 9,1 y 9,2 GB) llega cerca del comienzo de los cuadros o en un cambio de toma, y luego baja a unos 8. Lo menos libre: 6,3, 4,4 y 4,0 GB, justo en el corte de la vigía, aun empezando con 13 o 14. Unos 3,5 minutos por tramo, con la carga. Lo menos libre en la tarjeta: 1,4 GB. **El 4K no cabe así seguro:** hay que medirlo antes.
- **No titila** (0,09 de 100 de media en la peor toma) y las uniones entre tramos no se notan.
- **La cuerda blanca y la estaca clara se distinguen** en las dos tomas de cerca, por la sombra, el trenzado y la cinta. No se pierde en la sombra.
- **El suelo de la toma lejana quedó corregido.** Abajo a la derecha todavía sale un poco estirado; con la cámara quieta no molesta.
- Desde 2,5 s las tomas están quietas: el corte lleva lo último de cada una.

### El reel, aplicado (23 dic, de noche; lo decidió la gestora y Gabriel todavía no lo ve)

- **`nudos/lado.REEL_CHICA`**: la tarjeta en un renglón, el nudo 50 px más abajo en el paso a paso y los arreglos del reel. En `False`, los tres se van. Los pilotos no cambian. No vence el atado (`montaje.py`, `lado.py` y las tarjetas no están entre los 37 módulos que firma). Ningún reel final de los 33 está dibujado; las nueve previas verticales que hay se dibujarían otra vez, lo mismo que por la mesa y la cinta.
- **Medido con el código de verdad en 19 nudos, 99 pasos: 89 sin roce.** De los otros 10, cuatro entran después y quedan con más de 4 s entera: ballestrinque-doble 2 (dura 10,5 s; entra a los 2,8), pescador-doble 2 (7,0; a los 1,0) y 5 (9,1; a los 1,9) y vuelta de braza 4 (7,3; a los 1,9).
- **Seis quedan como están, con roce,** porque ni aquí ni al otro lado llegan a 4 s entera: ballestrinque-doble 1 (1,6 s) y pescador-doble 1 (1,6 s), todo el paso; nudo-aguja 2 (6,7 s; lo más libre, 2,8 s seguidos), liberación rápida 2 (11,3 s; 4,4 s), presilla de alondra 2 (7,1 s; 3,9 s) y cornamusa 3 (5,9 s; 2,9 s).
- Nueve títulos no caben en un renglón y van en dos: amarre diagonal 1 y 4, trípode 7, margarita 3 y 5, y puño de mono 1, 3, 4 y 5. Ninguno roza.

### La carga por partes, en los 33 (23 dic)

`render/blender/luz_practica.dibujar`: sube la escena justo antes del primer cuadro, con la cámara y la cuerda de la primera tanda, usando `render/blender/por_partes.py` (el mismo archivo de la rama del pasto, byte a byte). Mueve solo la huella de «En la práctica» de los 33. Si el lugar trae «por_partes», el guion ya la subió al armar (`mece.py`) y no se repite. **Al juntar con el pasto, `luz_practica.py` choca:** queda el de esta rama.

**Probada en Blender (23 dic, 07:16), con la escena del perímetro a 1080.** Subió en 16 partes y salieron tres de los cinco cuadros, uno de cada toma: contra los de `por_partes` al armar, 2 niveles de 255 como mucho. La vigía paró antes del cuarto, con 3,7 GB libres: Blender llevaba 8,9 GB, menos que el pico de la otra vez (9,3), pero los demás programas ocupaban 1 GB más y crecieron otro. **Empezar con 12 GB libres no alcanza si algo más crece mientras tanto: para esta escena a 1080, 14.** No se repitió.

## La segunda tanda, junta (23 dic)

**La rama es `claude/junta-segunda`:** lo mío y las arrugas (`dd852817` y `8aeb00dd`), sin choques. No cambia nada de lo que firma el atado.

**Las telas y el pasto parten del `main` del 22 (`b13a4422`)** y usan `nudos/escenas33`, que esta rama todavía no tiene: sumarlas antes que `main` traería 313 de sus commits. El orden es la primera tanda en `main`, luego `main` aquí, y después las telas, el pasto y el guion.

**Ya ensayado en `claude/ensayo-segunda`** (rama local, para descartar), con todo eso junto:
- Un solo choque, `luz_practica.py`: queda el de aquí.
- **`render/blender/viento33.py`** importa `mece.py` y, después, `telas33.py`. Lo elige `mece33.guion` cuando el lote mece el pasto o mueve una tela; si no, sigue `lugares.py`. `telas33.dibujo` ya no llama a Blender por su cuenta: el lote se dibuja con `escenas33.dibujo.dibujar`.
- El atado y los tres pilotos salen iguales, 12 de 12. Solo cambia `video.codigo_33`, por `nudos/lugares.py` y `nudos/escenas33/dibujo.py`.
- **El pasto contra la tienda, visto en Blender a 1080: no asoma ninguna mata** (23 dic, 10:40). El pasto esquiva la tienda quieta, y la que mueve el motor se corre a su altura hasta 2,5 d en el tensor y 3,4 d en la anilla. Se miraron el 2535 del tensor (`viento-tela`) y el 3338 y el 3190 de la anilla (`anilla-tensa`), cada uno también con la tienda quieta: las matas junto a la pared son las mismas y están delante. Queda como está. Pico, 10,6 GB; con 14,5 libres al empezar, lo menos libre fue 4,0: 12 no alcanzan.
- **Al final, después del pasto:** `claude/prusik-cumbrera` (la sube su sesión). Cambia `nudos/utileria.py` y dos tomas de `nudos/planos.py`.

**Junta el 23 dic (10:30) en `claude/junta-segunda`,** en este orden: `main` (f2fb5a43), las telas (95e4c8fc), el pasto (d0fd1c37), `viento33.py` y el prusik (f65db9b3). Contra `main`, no cambia nada de lo que firma el atado. Cambian `video.codigo_33` y, por `nudos/utileria.py`, los cuadros de «En la práctica» de los tres pilotos, cuyos videos no se vuelven a correr.

## Revisión de las escenas de «En la práctica» (23 dic, rama `claude/revision-ocho`)

Siete escenas a 1080 con la luz C, la cinta y las 24 muestras. Lámina: `D:/nudos/aspecto-videos/trabajo/ocho/lamina.png`.

- **Bien:** diagonal, saco, roldana y puño (la copia quieta no sale; la segunda cuerda es la suya, del otro lado de la rama).
- **Corregido, el asa de la taza** (`b71be8c5`): se quedaba en el pasto cuando la taza bajaba a la mesa.
- **Corregido, las matas delante de los amarres acostados** (`54077fb1`): 25 en el asta y 39 en el fogón, según la cuenta de la prueba; ahora, 0. De cerca crece además el césped fino. La tabla (`luz_practica.ACOSTADAS_33`) es por lugar y no por lote, para que el pasto sea el mismo en todos los pedazos de un video. Si cambia una cámara de esas tomas, se actualiza ahí.
- **Los amarres acostados, vistos con el pasto corregido (24 dic, 15:16), con el código de la junta:** el redondo a los 185,4 y 190,2 s y el trípode a los 198,6, donde las matas tapaban más. Ninguna queda delante. La cuenta con la cuerda y la cámara del video, cada 1,5 s de «atar» y «por qué»: antes, hasta 17 en el redondo y 28 en el trípode; ahora, 0. En el vertical esas tomas no salen. La cuerda se distingue bien de los palos y del suelo.
- **Sin corregir:** al quitar las matas, el suelo de delante del trípode queda pelado: el tercio de abajo es la foto del suelo, borrosa. En el redondo casi no se nota. Antes y ahora: `D:/nudos/aspecto-videos/trabajo/ocho/acostados/antes-ahora.png`.
- **Sin ver:** la cinta azul marino de las cuerdas claras; en estos cuadros sus puntas quedan fuera.

| Escena | Por cuadro | Blender entero | Pico de memoria | Lo menos libre en la tarjeta |
|---|---|---|---|---|
| Diagonal | 0,75 a 0,97 s | 48 s | 8,1 GB | 5,6 GB |
| Saco | 0,75 a 0,93 s | 48 s | 8,1 GB | 5,5 GB |
| Roldana | 0,39 a 1,28 s | 41 s | 8,2 GB | 7,0 GB |
| Trípode | 0,65 a 1,12 s | 35 s | 6,2 GB | 6,3 GB |
| Puño | 0,80 a 1,84 s | 53 s | 8,9 GB | 5,1 GB |
| Redondo | 0,53 a 5,42 s | 42 s | 8,9 GB | 6,1 GB |

El primer cuadro de cada corrida tarda más (1,3 a 2 s) y no está en la tabla.

**La leña en 4K (24 dic, 15:03), con el código de la junta (`d5459b87`) y por el camino del video:** 120 cuadros, 24 seguidos de cada una de cinco tomas, sin cortes. Todo en `D:/nudos/aspecto-videos/trabajo/ocho/lena-junta/` (`lanza.sh`, `dibuja.py`, `sal/`, la curva).
- **Memoria:** pico de 10,5 GB; empezó con 17,0 libres y lo menos fue 5,5. Los demás programas crecieron hasta 1,2 GB. Con los 14 GB que pide `render-4k-nudo.ps1` quedarían unos 2,5, por debajo de su corte de 3: conviene pedir 15 o más.
- **Tarjeta:** empezó con 10,3 GB libres y bajó a 0,8 un momento, en «por qué»; el resto, de 1,8 a 3,0. Usó hasta 9,5.
- **Tiempo:** 1,3 a 1,7 s por cuadro (mediana de cada toma) y 77 s hasta el primero. Los 3830 cuadros de la escena, cerca de 1 h 40, calculado.
- **En esta escena no hay viento ni cuerda crema:** el pasto que se mece y las telas no están medidos en 4K. A 1080, la tienda con su tela llegó a 10,6 GB de memoria, más que la leña.
- **Cómo se ve:** bien la cuerda, la corteza, el enfoque y la cinta blanca. Dos detalles: una hoja de pasto borrosa toca el borde de abajo del nudo en «atar», «por qué» y «deshacer»; y en «lejos», una tira clara bajo la esquina de la lona y dos tiras grises lisas en el tronco del árbol.

**El mínimo de `render-4k-nudo.ps1`, por cambiar después de la fila de Gabriel:** `$MemoriaMB`, de 14000 a 15000 (24 dic, la gestora). No se toca antes: Gabriel lo tiene listo para correr, y los tres de la fila no llevan estas escenas.

**En pausa (24 dic, 15:46):** la medida en 4K de la lona al viento (fugitivo) y de la tienda (liberación rápida). No llegó a dibujar: nunca hubo 15 GB libres. Sigue cuando la gestora devuelva la tarjeta: `D:/nudos/aspecto-videos/trabajo/ocho/viento-4k/lanza.sh`.

## La previa más corta: «En la práctica» (24 dic, rama `claude/previa-corta`, desde e684ed09)

Gabriel: «Apruebo todo lo propuesto de Cómo ir más rápido». Va solo en la previa entera, y él la ve antes de que se cambie. **Medida el 24 dic; espera a Gabriel.**

- **El tiempo de hoy** (ballestrinque, 23 dic, 68 min): 1332 cuadros a 1,8 s en el horizontal (40 min) y 288 a 2,0 s en el reel (9 min).
- **En qué se va: en las muestras.** La previa mide 960 × 540, pero va a 64 muestras; la leña en 4K, con 16 veces más píxeles y 24 muestras, tarda de 1,3 a 1,7 s por cuadro. En cada muestra Blender vuelve a pasar por todo el pasto, y eso no depende del tamaño.
- **Por qué no basta con bajarlas:** están a 64 por el parpadeo del pasto, más fino que un píxel de la previa (Gabriel, 1 dic).
- **A, la que recomiendo, ya en el código:** dibujar a 1920 × 1080 con 16 muestras y achicar al armar el video, con el enfoque sin temblor del 4K. Cada píxel junta las mismas 64 miradas. Calculado: de 0,6 a 0,8 s por cuadro.
- **B:** lo mismo con 8 muestras, 32 miradas por píxel. Calculado: de 0,4 a 0,5 s; puede parpadear más.
- **Para el ballestrinque entero, calculado:** de 68 min a unos 36 a 41 con la A, y a unos 30 a 32 con la B.
- **El otro límite, medido sin tarjeta:** las mallas de la cuerda, con los dos procesos de hoy, salen a 0,01 s por cuadro en el balde, 0,1 en la lona, 0,24 en el puño y 0,48 en la leña. En la leña la B casi no gana sobre la A.
- **Descartado:** menos cuadros por segundo (cambia el movimiento que aprueba) y menos pasto (cambia lo que se revisa: las matas delante del nudo).
- **Qué no cambia:** el 4K, el reel final, los tres pilotos y la huella del atado. Cambia la clave de los cuadros de «En la práctica» de las previas de los 33: una previa ya hecha los dibuja otra vez si se vuelve a correr.
- **Pruebas:** `test_armado.py` y `test_suelo.py` sin Blender, 159 bien.
- **Medido en la tarjeta** (24 dic, 16:33 a 17:14): el fugitivo, 135 cuadros, 45 de cada toma. El lado a lado: `D:/nudos/aspecto-videos/trabajo/previa-corta/previa-corta-lado-a-lado.mp4`; recortes, en `cerca.png`.

| | Por cuadro | Parpadeo del pasto: de cerca / viento / aguanta | Ballestrinque entero, calculado con esto |
|---|---|---|---|
| Hoy | 1,63 s | 1,79 / 1,47 / 1,84 | 68 min (medido) |
| A | 0,59 s | 1,25 / 1,62 / 0,95 | unos 37 min |
| B | 0,38 s | 1,57 / 2,42 / 1,19 | unos 31 min |

- **El parpadeo:** cuánto se aparta cada cuadro del promedio del anterior y el siguiente, de 255, en un recuadro de pasto (`pasto.py`). No es la medida del límite de 1,7. En «viento» el pasto además se mece, igual en las tres.
- **Cómo se ve:** la cuerda y los cruces, iguales. Con la A y la B el fondo desenfocado sale más liso, sin el grano de hoy.
- **Memoria:** las tres, 9,0 a 9,1 GB de pico; en la tarjeta, lo menos libre, 1,1 GB hoy, 0,7 la A y 0,8 la B. La vigía cortó dos intentos (2,8 y 3,0 GB libres) porque otros programas crecieron a la vez: `previa_main.sh` empieza con 10 GB libres y corta con 3, y así puede cortarse.

## La memoria de «En la práctica» en 4K (25 dic, rama `claude/memoria-practica`, desde fc1d7b32)

El 4K del ballestrinque se cortó a las 00:53 con 2,9 GB libres, después de unos 2 400 cuadros de esa escena con el mismo Blender.

- **Causa: sin encontrar.** Leídos `seguidos.py`, `utileria.py`, `mece.py`, `telas33.py`, `luz_practica.py` y `por_partes.py`: la malla
  vieja de cada cuerda se borra, de los números queda solo el último cuadro, y las tandas se sueltan. No hay nada que se guarde por cuadro. Lo
  que crece quedaría dentro de Blender (EEVEE con Vulkan) o vendría de lo que se ve en cada toma; sin la tarjeta no se puede separar.
- **No crece parejo** (`D:/nudos/suite-gestora/vigia-memoria.log`, memoria comprometida): 16,8 GB a las 00:10; 18,0 a las 00:21; quieta en
  19,5 de 00:33 a 00:46, y 21,5 a las 00:52, con saltos de 1 GB. El vigía solo anota con menos de 6 GB libres.
- **El Blender nuevo tampoco va holgado:** en los cuadros que seguían usó de 19,1 a 20,5 GB después de cargar (unos 19,8), y al empezar 21,3.
  Con él quedaron 3,25 GB libres a las 00:59, casi otro corte. Reiniciar le quitaría ahí cerca de 1,5 GB, no los 5 que creció.
- **El reinicio** (`armado.CADA_BLENDER`, 900): en el 4K y el reel, cada Blender hace 900 cuadros como mucho y el siguiente sigue por los que
  faltan, en trozos parejos. Volver a armar el lugar son unos 2 min (medido en la previa del fugitivo, 124 a 128 s hasta el primer cuadro;
  en 4K, por medir). Los 2 666 del ballestrinque van en 3 partes: unos 4 min de más sobre 52. Las previas y el estudio, como antes.
- **No vence nada:** solo cambia `nudos/armado.py`, que no entra en ninguna huella. La base de los cuadros da igual que en fc1d7b32 en los 36
  nudos y los 4 formatos, y la del atado sigue en a065faabdc5b65a0.

### Medido con la tarjeta (25 dic, 3:50 a 4:03, con el código junto 8e9b3a54)

100 cuadros repartidos por toda la escena del ballestrinque, en 4K: tres vueltas en un Blender y una cuarta en otro nuevo. Todo en
`D:/nudos/aspecto-videos/trabajo/ocho/memoria-4k/`. Lo comprometido de Blender cuenta también unos 9 GB que están en la tarjeta: lo que llena
la memoria es lo que tiene en uso.

| Vuelta | Blender en uso, según la toma (medianas), sin «lejos» | En «lejos», lo más | Comprometida, mitad de la vuelta | Lo menos libre |
|---|---|---|---|---|
| 1 | 7,2 a 7,9 GB | 10,3 GB | 17,8 GB | 6,3 GB |
| 2 | 8,7 a 10,3 GB | 11,0 GB | 18,6 GB | 5,7 GB |
| 3 | 9,2 a 9,7 GB | 11,3 GB | 19,3 GB | 5,9 GB |
| 4, Blender nuevo | 7,1 a 7,4 GB | 9,4 GB | 17,3 GB | 6,3 GB |

- **Crece Blender, y solo él.** Los procesos de las mallas y el de Python, quietos en 0,7 GB entre todos. En el 4K de la noche, por proceso en
  `vigia-memoria.log`: el `ffmpeg` del video, quieto en 2,6 GB, y el Python principal, en 1,8. La causa dentro de Blender sigue sin saberse.
- **Son dos cosas:** la toma «lejos» (la carpa entera) pide unos 2 GB más que las otras, también con un Blender nuevo; y después de ella
  Blender no los suelta todos y sigue subiendo. Con cuadros salteados crece más rápido que seguidos: el ritmo no se pasa a cuadros del video.
- **Un Blender nuevo empieza de cero:** en los mismos cuadros gasta lo mismo que el primero.
- **Rearmar en 4K:** 65 s del comienzo al primer cuadro; 49 s de pausa en el cambio. Con 3 partes, menos de 2 min de más, no 4.
- **Los cuadros salen iguales:** en los 100, entre los dos Blender hay la misma diferencia que entre dos vueltas del mismo (media de 0,0095 de
  255 en los dos casos; lo más, 7 contra 14). No son idénticos bit a bit, y ya no lo eran dentro del mismo Blender.
- **La tarjeta se llena:** lo menos libre, 0,4 GB. Nada más puede usarla en ese rato.
- **Cuántos cuadros por Blender: 900, como está.** En el ballestrinque, el tercero empieza unos 300 cuadros antes de «lejos», casi nuevo.
- **Cuánta memoria para empezar un 4K: 18,5 GB, no 15.** El de la noche empezó con 18,3 y bajó a 3,1: usó unos 15, y lo más ajustado con el
  Blender nuevo fue 3,2. Con 15 no llega al límite de 3.
- **Para pedir menos:** el `ffmpeg` del video, cerrado durante la escena (abajo).
- **Sin medir:** el reel, las otras escenas de los 33 y 900 cuadros seguidos.
- **De paso:** con 8e9b3a54, «En la práctica» del ballestrinque ya no está sellada (con 2c147a24 sí). En mi copia se volvió a armar en 1 min.

### El `ffmpeg` del video, cerrado durante «En la práctica» (25 dic, rama `claude/ffmpeg-espera`; lo pidió la gestora)

- **Lo que pesa, en seco:** el x264 del 4K, 2,1 GB en uso (2,6 comprometidos); el del reel, 0,6 (0,7). Codifica unos 7 cuadros por segundo en el
  4K y 28 en el reel, con la computadora ocupada. Quieto no suelta nada, y sacarlo de la memoria (`EmptyWorkingSet`) no la deja
  libre ni en un minuto: por eso no puede estar abierto.
- **El orden nuevo, en el 4K y el reel:** los quietos, los lotes cortos (apertura y cierre), «En la práctica» y de último el más largo, el estudio.
  El x264 se abre al terminar ella y codifica mientras se dibuja el estudio. Ella espera también a las tarjetas: así tampoco hay Edge.
- **Los tramos** se arman en cuanto tienen sus cuadros, aunque no sea en orden: los de la escena no se quedan en el disco.
- **Nada cambia en la imagen:** en el ballestrinque, las 11 995 rutas de cuadros son las de main y los lotes llevan los mismos cuadros, en otro orden. El
  sello sale igual en el video de prueba, y la huella del atado sigue en a065faabdc5b65a0. Las previas, en el orden de siempre.
- **El mp4 de x264 no se repite byte a byte,** y ya era así: dos corridas iguales sin este cambio dan archivos distintos, en el 4K y en el reel.
- **Para empezar un 4K: 16,5 GB** (calculado: de 15,1 usados bajan 2,1, y quedan los 3 del límite y medio de margen). Falta verlo en un 4K entero.
- **El final:** cuando se dibuja el último cuadro quedan por codificar unos 4 800, cerca de 11 min a esa velocidad; antes, unos 2 400. Son unos 5 min
  más, menos lo que se ahorra por tener ya armados los tramos del cierre. Las tarjetas del ballestrinque tardaron unos 13 min y la
  apertura con el cierre, 14: casi no hay espera. En el reel, sin medir.

## El asa de la taza en el video del amarre cuadrado (23 dic; Gabriel: «Rehacer el tramo»)

- **El comando, que corre Gabriel:** `D:\nudos\aspecto-videos\4k-amarre-cuadrado.ps1` (`-Revisar`: solo comprueba). No dibuja hasta que exista `asa-amarre/sal/prueba-bien`, que se pone después de mirar los cuadros de prueba.
- **Los tramos:** en el 4K, los cuadros 12039 a 12933 (3:20,65 a 3:35,57), 895; en el vertical, 2635 a 2973 (0:43,92 a 0:49,57), 339. La taza entra en 12063 y en 2660. Los bordes son cuadros clave.
- **Con qué se dibuja:** el código de `88a189d9`, el de esa corrida, y otra copia igual salvo el asa (el arreglo de `b71be8c5`). Todo está en `D:/nudos/aspecto-videos/asa-amarre/`; lo del amarre en `D:/nudos/cuadros` solo se leyó.
- **Los tiempos:** la voz del paso 2 que hoy está en el caché dura 1,12 s menos que la de ese video. Con las duraciones guardadas en el montaje, los 20 planos y los 14 821 cuadros caen iguales. Las tarjetas y los subtítulos caen en su cuadro exacto.
- **El ensayo, con un Blender de mentira:** solo cambian los cuadros del tramo; los demás, el audio y los tiempos quedan iguales.
- **La comprobación de los tiempos** se hace en el orden de verlos: en el de decodificar, el trozo nuevo puede repartir distinto los cuadros B y dar una falla que no es. El `verifica.py` del prusik todavía la hace en el de decodificar.
- **La prueba salió bien** (23 dic, 22:51; `asa-amarre/sal/lamina-bordes.png` y `cerca.png`): con el código de ese día, los 8 cuadros son los del video (lo más que cambia un cuadrito de 16 px, 2,45 de 255; el límite, 2,5). Con el asa puesta, el primer cuadro de cada tramo es idéntico y en los demás solo cambian el asa y su sombra. Memoria: lo menos libre, 7,4 GB; la tarjeta, 9,1 GB de pico. **El comando queda listo:** cerca de una hora, calculado con 2,2 a 2,4 s por cuadro en el 4K y 1 a 1,3 en el vertical.

## La fila de los 4K (23 dic)

- `D:\nudos\4k\fila.ps1` (`-Revisar`: sin la tarjeta) corre uno tras otro los nudos de `D:/nudos/4k/fila.txt`, que llena la gestora. Anota el que falla y sigue; al relanzarla, salta los terminados. El resumen, en `fila-resumen.txt`. Probada con órdenes falsas (`D:/nudos/4k/prueba`).
- **Antes de lanzarla:** la copia `render-4k` al día con `main`, 14 GB libres, y nada de código a `main` mientras corre: `render-4k-nudo.ps1` se niega si la copia y `main` son distintas.
- **Lo que tarda un nudo con su reel:** la eslinga, 5 h 15 (medido el 3 dic, con dos Blender). Uno de los 33, de 3 h 40 a 4 h 20, calculado con sus ajustes. En 9 horas caben dos.

## Después del reinicio

- Los guiones de la sesión, con copia en `D:/nudos/aspecto-videos/guiones-sesion/`.
- La revisión de las siete escenas está hecha.
