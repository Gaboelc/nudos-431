# Historial: T7c

#### T7c: Nudo terminado apretado

**Descripción:** la mejora 5 de T7b, separada el 10 de noviembre de 2026 porque es la más cara. Una geometría aparte, solo para las dos vistas del nudo terminado, con la cuerda ajustada como queda de verdad. Los pasos no cambian. Hoy la relajación conserva el largo de cada tramo, así que hace falta una que tire de los extremos (o acorte la cuerda dentro del nudo) sin que ningún cruce cambie.

**Criterios de aceptación:**
- [x] El nudo apretado tiene la misma secuencia de cruces que el último paso y cumple los mismos límites, y las pruebas lo comprueban, también sobre el poste y en el amarre (que no se aprieta).
- [x] Las dos vistas del nudo terminado salen del nudo apretado; los pasos y sus imágenes no cambian (`TERMINADO_APRETADO = True` desde el 11 de noviembre).
- [x] Construir dos veces da el mismo nudo apretado.
- [x] Si necesita un campo en la especificación, queda documentado en `docs/formato-spec.md` antes del Punto de control B (no lo necesita; «El nudo apretado» explica cómo sale).
- [x] Gabriel compara en papel el terminado de hoy con el apretado y decide si entra (11 de noviembre: entra el apretado).

**Verificación:**
- [x] `python -m pytest`
- [x] `python -m nudos imprimir` de cada nudo ya aprobado
- [x] Manual: imprimir el terminado de hoy junto al apretado (`build/mejoras/apretado.pdf`).

**Dependencias:** T7b, porque toca las mismas imágenes del nudo terminado. Va antes del Punto de control B, porque puede cambiar el formato.

**Archivos:** `nudos/apretar.py` (nuevo), `nudos/construir.py`, `nudos/anfitrion.py`, `nudos/imprimir.py`, `nudos/mejoras.py`, `docs/formato-spec.md`, `tests/test_apretar.py`.

**Tamaño:** M.

**Diseño (10 de noviembre de 2026, antes de implementar; Gabriel lo aprobó el 11 de noviembre).** Se probó en un experimento fuera del repositorio con los tres nudos publicados que no son de plantilla. Los números de abajo salen de ahí.

- **Método: acortar la cuerda dentro del nudo, como si se tirara de sus cabos.** Es el método con que se calculan los nudos apretados (SONO, *shrink on no overlaps*): la cuerda se acorta poco a poco donde está el nudo y, después de cada poco, se deshacen los choques. Así ningún tramo atraviesa a otro y ningún cruce cambia. Se parte del último paso ya relajado.
  - Cada punto de la cuerda pertenece a una de tres partes, según dónde estaba en el último paso:
    - **El nudo:** lo que está a menos de 6 diámetros, sobre la mesa, de algún cruce. Es lo único que se acorta.
    - **La cola:** cada cuerda después de su último cruce, que es su chicote. No se acorta ni se sujeta: conserva el largo que le dio el trazado y el nudo la arrastra.
    - **Lo sujeto:** el resto, como el firme lejos del nudo o la gaza grande del as de guía. Se queda donde está, como si lo sostuvieras con las manos. La cuerda que se quita del nudo es la que sale por ahí, fuera de la imagen.
  - La primera prueba medía la distancia a los cruces a lo largo de la cuerda, no sobre la mesa. Así, en la vuelta de escota, quedaba sujeto el medio de la vuelta que da la delgada por debajo del seno, lejos de los cruces a lo largo de la cuerda pero cerca de ellos en la mesa, y la cuerda se doblaba contra ella con radio 0,53.
  - Se aprieta por rondas. En cada ronda:
    1. **Se acorta.** Cada punto del nudo se acerca al medio entre sus dos vecinos, que es lo que hace una cuerda al tensarla, mientras actúan los choques, la mesa, el poste y el límite de curva. En el nudo la cuerda no puede estirarse; fuera de él conserva su largo.
    2. **Se suelta.** Sin acortar y sin gravedad, se resuelven los choques y la curva. En el nudo la cuerda puede recuperar largo donde lo necesita para no chocar. Sin este paso, la tensión dejaba tramos encimados, a 0,94.
    3. **Se vuelve a muestrear** cada cuerda a paso parejo, como al construir un paso. Cada punto recuerda dónde estaba en el último paso, así que su parte y si va sobre el poste no cambian aunque la cuerda se acorte.
  - Después de cada ronda, la cuerda se comprueba como un paso: la secuencia de cruces del último paso y los mismos límites (sobre el poste, también la penetración). El apretado es la ronda más apretada que los cumple, de 30 como máximo. Si ninguna los cumple, es el último paso tal cual, así que el apretado nunca agrega fallas. No se para en la primera ronda que falla: la curvatura sube y baja unas centésimas de una ronda a otra.
  - Como la cuerda se vuelve a muestrear en cada ronda, la prueba de estiramiento comprueba aquí que los tramos quedaron parejos. El apretado acorta la cuerda a propósito.
  - **Mientras se aprieta, los choques son a 1,12 diámetros.** Una cuerda que abraza a otra del mismo grosor se dobla con radio 1,0, así que un nudo apretado del todo queda al borde del límite de 0,9: en el experimento bajaba a entre 0,78 y 0,86. Con esa holgura, las vueltas quedan con radio de 0,91 o más y el nudo se ve igual de apretado: en una cuerda de 8 mm es 1 mm de luz. La plantilla del amarre hace lo mismo, con 1,08 y 1,1.
  - Un nudo de plantilla no se aprieta: su plantilla ya traza la cuerda tensa.
- **Dónde vive:**
  - `nudos/apretar.py`, nuevo. `apretar(...)` recibe el último paso y devuelve un `Resultado` como el de un paso, sin resaltado y con su propio número de puntos y su propio h. Reusa `_colisiones` y `_limitar_curva` de `nudos/libre.py` sin cambiarlas, y tiene su propia corrección de largo, que en el nudo solo impide que la cuerda se estire o se encoja. `relajar` no cambia.
  - Sobre el poste, `nudos/anfitrion.py` le pasa a `apretar` lo mismo que a `relajar` y a `_resultado`: cómo sacar la cuerda del poste, dónde no cae (cerca del poste no hay gravedad) y cómo buscar los cruces en sus dos mapas.
  - `Modelo` (`nudos/construir.py`) suma `apretado`, el último paso apretado, y `reverso_apretado`, el apretado volteado con `voltear`, como el reverso de hoy. Sus fallas, si las hay, entran en las del nudo. `modelo.json` los lleva aparte, y `pasos` y `error` no cambian, byte a byte.
  - `imprimir.imagenes` saca las dos vistas del terminado del apretado cuando `TERMINADO_APRETADO` es verdadero. Mientras Gabriel decide queda en falso, como `MEJORAS_ACTIVAS` en T7b, así que las fichas no cambian. Si no entra, el código se quita y queda en el historial.
  - El visor no muestra el nudo terminado, así que no cambia y no hay que publicar el sitio.
- **El formato no cambia.** No hace falta ningún campo: qué se aprieta lo deciden los cruces del último paso y el tipo de nudo, y las medidas (6 diámetros, 1,12 y 30 rondas) están en el código. `docs/formato-spec.md` explica en «Nudo terminado» cómo sale el apretado. Si un nudo futuro no debiera apretarse, el campo se agrega con ese nudo: antes del Punto de control B, o después con su migración.
- **Pruebas** (`tests/test_apretar.py`):
  - En el as de guía, el ballestrinque sobre el poste y la vuelta de escota, el apretado tiene la secuencia del último paso y cumple los límites, y su reverso tiene la secuencia invertida.
  - En el as de guía, el nudo se aprieta de verdad: la cuerda mide al menos 5 diámetros menos que en el último paso.
  - Construir dos veces da el mismo apretado, punto por punto.
  - En el amarre, el terminado sigue siendo el último paso y su volteo rígido, como hoy.
  - No se usa una ronda que cambia un cruce: con un nudo pequeño de prueba y una ronda que se hace fallar a propósito, el apretado es la ronda anterior.
  - Los pasos y el error de los cuatro nudos publicados no cambian: sus modelos, byte a byte contra b3ff5ee, como en T7b.
- **Página de prueba:** `python -m nudos mejoras` arma además `build/mejoras/apretado.pdf`. Por cada nudo hay una hoja en color y otra en gris con el terminado, por delante y por detrás, en tres columnas: el de hoy, uno a medias (la mitad de las rondas) y el apretado. Van a su tamaño impreso (58 × 64 mm) y con las mejoras de T7b. La columna a medias está por si el apretado del todo esconde algún cruce. Gabriel elige una de las tres.
- **Qué pasa con cada nudo publicado** (según el experimento):
  - **As de guía:** se aprieta de verdad. Con 30 rondas, la cuerda pasa de 110 a 97 diámetros, la gaza pequeña se cierra sobre el chicote y el collar sobre el firme. Cumple los límites (separación 1,05, curvatura de 0,91 o más y estiramiento de 1,2 % o menos) con los mismos 7 cruces.
  - **Ballestrinque:** casi no cambia, porque cerca del poste la relajación ya deja la cuerda tensa. El firme queda un poco más recto.
  - **Vuelta de escota: es el riesgo.** Apretada del todo conserva los cruces, pero la gruesa queda doblada sobre la delgada con radio de 0,85 a 0,88. Es el caso que ya documenta `docs/formato-spec.md`: una gruesa de 1,5 apoyada sobre una delgada no pasa de 0,83. En el experimento, la curvatura bajaba de 0,9 desde la tercera ronda, así que con la regla de la ronda más apretada que cumple se acortaría solo unos 2 de sus 118 diámetros. Al implementar se prueba una corrección de curva más firme y que la gruesa, que es más rígida, conserve su forma mientras se ajusta la delgada. Si aun así no cumple, queda casi como hoy: los límites no se aflojan.
  - **Amarre cuadrado:** queda como está. La plantilla ya traza la cuerda tensa, con las vueltas y los ahorcados a 1,1 y 1,08 diámetros, más juntos que la holgura del apretado. Por delante sigue siendo el paso 7 y por detrás su volteo rígido.
  - Los filtros 1 siguen valiendo: los pasos no cambian, y el terminado es una vista, no un paso. Si el apretado entra, sus imágenes del terminado pasan a ser la nueva referencia.
- **Costo:** apretar tarda de 5 a 20 segundos por nudo, así que `construir` y las pruebas tardan un poco más.

**Cómo se hizo (11 de noviembre de 2026).** Está como en el diseño (`nudos/apretar.py`, `Modelo.apretado` y `Modelo.reverso_apretado`, el poste en `nudos/anfitrion.py` con `sobre` por coordenada material, `TERMINADO_APRETADO = False` y `tests/test_apretar.py`), con tres cambios que salieron al implementarlo. Los tres están en el docstring de `nudos/apretar.py` y en «El nudo apretado» de `docs/formato-spec.md`.

- **Al soltar, el nudo no tiene corrección de largo.** En el diseño, al soltar se impedía que la cuerda del nudo se encogiera. Así, la cuerda comprimida se pandeaba en dientes de sierra de dos tramos: después de volver a muestrear quedaban tramos de 0,7 h. La curvatura, que se mide cada dos tramos, no lo veía, y la prueba de estiramiento sí. Era el estiramiento de 15,9 % del experimento, no un error al restaurar el estado con dos cuerdas: aquí, en la vuelta de escota, llegó a 50 % entre las rondas 3 y 18. Sin esa corrección, el nudo recupera al soltar el largo que necesita para no chocar, y ninguna ronda de los tres nudos se estira más de 1 %. El as de guía, además, se aprieta más: 94,7 en vez de 96,9.
- **Con cuerdas de distinto grosor, la más gruesa conserva su forma:** lo que tiene en el nudo queda sujeto y solo se acorta la delgada. En la vuelta de escota, la curvatura que fallaba era siempre la de la gruesa al pasar sobre la delgada, de 0,76 a 0,89. Se probó una corrección de curva más firme solo para la gruesa (el radio mínimo por 1,1 y por 1,2, y la corrección tres veces por vuelta), y siguió entre 0,75 y 0,89 en la mayoría de las rondas: solo cumplían de 3 a 5 rondas sueltas. Con la gruesa quieta del todo, la delgada se doblaba demasiado (14 de 30 rondas cumplían). Sin sujetar la gruesa, la ronda 13 cumplía por poco (110,3), pero por detrás la gaza de la gruesa se deformaba. Con la gruesa sujeta, cumplen 23 de 30 rondas y la gaza queda como la de una vuelta de escota de verdad.
- **El nudo por detrás apretado es el reverso de hoy apretado**, con la secuencia invertida, y no el apretado volteado. Voltear el apretado lo relaja con la relajación de los pasos, que choca a 1,0: en el as de guía la cuerda se estiraba 6,9 %, y en la vuelta de escota la gruesa quedaba apoyada sobre la delgada con radio 0,83 (el caso que ya documentaba el formato). Apretar el reverso pasa por la misma guarda, así que tampoco agrega fallas: si ninguna ronda cumple, queda el reverso de hoy.
- **Las partes se deciden una sola vez,** en el último paso, como en el diseño. El experimento medía la distancia a los cruces desde donde estaba la cuerda en cada ronda; con las partes fijas, el as de guía se apretaba igual (110,0 → 96,9 con el soltar del diseño).
- **La guarda** se queda con la ronda más corta entre las que cumplen, de 30 como máximo, y no para en la primera que falla. Si ninguna cumple, `apretar` devuelve el último paso, el mismo objeto, y sus fallas no se cuentan dos veces.

Lo que da cada nudo publicado (largo de la cuerda en diámetros, de hoy al apretado; curvatura mínima del apretado):

| Nudo | Por delante | Por detrás | Rondas que cumplen | Curvatura |
|---|---|---|---|---|
| As de guía | 110,0 → 94,7 | 109,8 → 94,2 | 28 y 30 de 30 | 0,97 y 0,91 |
| Ballestrinque | 62,2 → 62,1 | el mismo nudo, desde el otro lado | 30 de 30 | 1,12 |
| Vuelta de escota | 118,5 → 112,4 | 118,0 → 114,1 | 23 y 27 de 30 | 0,91 y 0,90 |
| Amarre cuadrado | no se aprieta | | | |

En todos, la separación es de 1,05 o más, el estiramiento de 0,9 % o menos y la penetración en el poste de 0,0003. Las rondas que no cumplen fallan solo por curvatura, entre 0,84 y 0,899. Con 30 rondas, la elegida es siempre la última. A medias, con 15, el as de guía queda en 100,2 y 98,6, la vuelta de escota en 114,0 y 114,8, y el ballestrinque igual.

- **Nudos publicados idénticos.** Los cuatro `modelo.json`, sin `apretado` ni `reverso_apretado`, salen byte a byte iguales a los de 52cb117 (el código no cambió desde b3ff5ee). Las imágenes, ver «Elección». Una prueba guarda la huella de los pasos y el error de cada nudo publicado (`test_los_pasos_y_el_error_de_los_nudos_publicados_no_cambian`): si una cambia a propósito, hay que repetir el filtro 1 de ese nudo.
- **Pruebas** (`tests/test_apretar.py`, 19): las del diseño, la de que la gruesa conserva su forma y la de que la guarda no para en la primera ronda que falla. El nudo pequeño es un nudo simple: un trébol abierto con sus tres cruces alternados, que en tres rondas pasa de 69,0 a 68,1 diámetros. La ronda que se hace fallar invierte un cruce al buscarlo. La página de prueba tiene la suya en `tests/test_mejoras.py`.
- **Costo:** apretar tarda de 2 a 7 segundos por vista, así que `construir` tarda de 5 a 13 segundos más por nudo, y la suite, alrededor de un minuto más.
- **Página de prueba:** `python -m nudos mejoras` arma además `build/mejoras/apretado.pdf`: seis hojas, una en color y otra en gris por nudo (as de guía, ballestrinque y vuelta de escota), con el terminado por delante (arriba) y por detrás (abajo), hoy, a medias y apretado, a 58 × 64 mm y con las mejoras de T7b. Cada imagen es como saldría en la ficha, con el encuadre ajustado a su cuerda, y su pie dice cuánta cuerda se quitó del nudo.
**Elección (11 de noviembre de 2026):** Gabriel imprimió la página de prueba y eligió el apretado, con las 30 rondas («Apretado»).

**Cómo entró:**
- `TERMINADO_APRETADO = True` (`nudos/imprimir.py`): las dos vistas del terminado de las fichas salen del apretado. La página de prueba se queda, con la primera columna como «Sin apretar», para volver a mirarla. La prueba de que dos cuerdas se dibujan con su color (`tests/test_cuerdas.py`) dibuja ahora el último paso sin resaltado, como antes: en su nudo sintético, apretado, la vuelta de la delgada se cierra sobre la gruesa y quedaba menos crema que su mínimo.
- **Nueva referencia.** Desde el commit «T7c: las fichas llevan el nudo apretado», las imágenes del terminado del as de guía, el ballestrinque y la vuelta de escota son las nuevas. De las 67 imágenes de impresión de los cuatro nudos publicados (con las de su página de prueba), cambian solo las 6 del terminado y sus 6 copias en gris; las otras 55 salen iguales a las de 52cb117, píxel por píxel, con Edge. Construir dos veces da los mismos `modelo.json`, byte a byte, y las mismas imágenes del terminado. Las cuatro fichas se arman y caben. Los pasos, el error y el visor no cambian, así que no hubo que publicar el sitio ni repetir los filtros 1.
- **El script de comparación de imágenes no veía diferencias.** `comparar.py`, el de T7b (fuera del repositorio), comparaba las imágenes en RGBA, y con Pillow 13 `getbbox()` solo mira el canal alfa, que es opaco en todas. Así, decía «iguales» aunque no lo fueran. Las comparaciones «píxel por píxel» hechas con él, en T7b y en la primera de T7c, no comprobaban nada. Ahora se compara en RGB. Los modelos byte a byte sí valían, y también `test_dibujar_dos_veces_da_las_mismas_imagenes`, que compara los bytes de los archivos.
- **Una variación rara al dibujar.** En la primera de tres construcciones, `error.png` del ballestrinque salió con 25 píxeles distintos, en 1 nivel de 255. En las otras dos y en cuatro dibujos sueltos salió igual a la de 52cb117. No viene de la geometría, porque su modelo es idéntico: es del navegador.
