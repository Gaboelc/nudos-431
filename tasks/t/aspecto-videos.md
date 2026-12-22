# El aspecto de los videos: la mesa, la luz y la tarjeta

Gabriel, 22 dic: «Para que los videos se vean mejor: Me parecen las 3». Salen de `tasks/t/revision-22dic.md` («Mejoras para los videos»). Cada prueba se hace con cuadros de Blender y la elige Gabriel, de a una. Nada queda como definitivo hasta que él elija.

## Qué falta

1. **La mesa:** que Gabriel elija en la lámina, `D:/nudos/aspecto-videos/mesa.png`. Recomendada, la B.
2. **La luz de «En la práctica»:** luz de relleno en la escena, con dos intensidades contra la de hoy, en un lugar de árboles y en uno abierto.
3. **La tarjeta y la cuerda:** (a) que la tarjeta no tape la cuerda; (b) menos brillo y más fibra, en un par a ciegas de cerca y uno normal, y que no titile entre cuadros seguidos.
4. **Lo elegido entra todo junto al final, una sola vez,** porque `render/blender/aspecto.py` y `nudos/trenza.py` están en la huella de todos los cuadros. `nudos/lugares.py`, `render/blender/lugares.py` y `nudos/video.py` no se tocan hasta que la rama de las escenas (`claude/escenas-33-549ea1`) esté en `main`.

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

### 3a. Dónde la tarjeta del paso tapa la cuerda (22 dic)

En los 22 nudos con el atado guardado, solo en el horizontal, con las voces guardadas o estimadas. La tarjeta tapa cuerda en 14, y en 11 tapa la parte resaltada. No mira si un palo o la tabla ya tapaba esa cuerda.

- **Lo resaltado, 5 s o más en un paso:** liberación rápida 3 (10,6 s), pescador doble 5 (9,0), cornamusa 4 (8,0), ocho 1 (7,2) y vuelta de braza 3 (5,4).
- **Lo resaltado, menos:** nudo aguja 2 y 3 (4,0 y 3,2), constrictor 2 y 3 (3,6 y 1,6), pescador doble 2, 3 y 4 (2,0, 2,2 y 2,8), ballestrinque 2, 4 y 5 (2,2, 2,4 y 0,4), ocho 2 (2,2), presilla de alondra 3 y 4 (0,4 y 1,0), ballestrinque doble 2 y 3 (0,8 y 0,4), media llave 2 y 3 (0,6 y 0,4) y cornamusa 2 (0,2).
- **Solo cuerda sin resaltar:** as de guía 5 y 6, eslinga 2, 3 y 4, y amarre cuadrado 6.
- Los otros 14 nudos no tienen el atado guardado: faltan por medir.

## Archivos y órdenes

- `nudos/prueba_aspecto_videos.py` (las tomas, la medida y la lámina) y `render/blender/prueba_aspecto_videos.py` (dibuja cada opción sin tocar `aspecto.py`). `python -m nudos.prueba_aspecto_videos tomas`, `dibujar` (dentro del candado: 30 s) y `lamina`.
- `nudos/prueba_tarjeta_tapa.py`: `python -m nudos.prueba_tarjeta_tapa [<slug>…]`, unos 20 s por cada tres nudos. Deja `trabajo/tarjeta.json`.
- Leen el atado guardado sin mirar su huella y no escriben en `D:/nudos/cuadros`.
- Pruebas: `tests/test_prueba_aspecto_videos.py` y `tests/test_prueba_tarjeta_tapa.py`.
- En un worktree, `NUDOS_ENTRADAS` y `NUDOS_RECURSOS` van a las carpetas de A:, y `PYTHONPATH` al worktree y a Videos Scout.
- Todo queda en `D:/nudos/aspecto-videos/`; los cuadros sueltos, en `trabajo/mesa/`.
