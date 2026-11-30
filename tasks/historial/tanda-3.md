# Historial: tanda 3

**Punto de control de la tanda 3 (16 de noviembre de 2026; Gabriel lo cerró el mismo día):**
- **Los diez nudos están en el sitio** y en `cuerda-ok`, con su filtro 1. Ninguno llega a `publicado`, porque el filtro 2 sigue en pausa. El sitio tiene 26 nudos.
- **La suite pasa:** 457 pruebas, y 1 se salta. Los 16 nudos publicados antes siguen iguales a la referencia de 74e1b1b: se compararon al entrar la estaca, y desde entonces solo cambió la hoja de revisión, que no se usa para construir ni imprimir.
- **Lo que cambió en la forma de trabajar:** los borradores arrancan con esfuerzo medio y usan `diagnostico` y `ampliar`. Gastaron de cuatro a seis veces menos, y Gabriel no vio peores lecturas de cruces: los diez pasaron el filtro 1. La hoja de revisión dibuja el poste y la cruz.
- **Lo que conviene revisar:**
  - Números ABOK sin confirmar: el constrictor (la sesión puso 1249 y la fuente dice 1188), la presilla de alondra, que no lleva, y los de las tandas anteriores.
  - En el prusik, el otro tramo del cordino lleva «Chicote». Con dos cuerdas no se puede usar `dos_firmes`: es una tarea de código.
  - El tensor es el de liberación rápida, y su remate con dos cotes no se dibuja.
  - El ocho sigue sin el paso de preparar la cuerda, y el filtro 2 sigue en pausa.

**La estaca del tensor ajustable (tanda 3).** La entrada (`entradas/tensor-ajustable`) es una sola imagen con cuatro dibujos: una estaca clavada, la cuerda que le da la vuelta a ras del suelo y el nudo sobre el firme, a unos diez diámetros de ella.

**Diseño (15 de noviembre de 2026; Gabriel lo aprobó el mismo día):**
- **El tipo y sus medidas:** `anfitrion: {tipo: estaca, radio: 1.5, alto: 5}`. Es el mismo cilindro parado en x = y = 0 que el destorcedor, con las mismas reglas (radio de al menos medio diámetro y alto mayor que 1), de madera y más alto. Es redondo, aunque el dibujo la muestra cuadrada: una cuadrada sería otro sólido, con otro empuje. El alto se elige al dibujar; con 5 se ve como estaca y casi no tapa la cuerda que pasa detrás de ella.
- **Cómo se construye:** como con el destorcedor. `EN_LA_MESA` lleva los dos, y en `nudos/anfitrion.py` comparten la clase `Parado`; `Estaca` solo cambia el nombre de su medida (`penetracion_estaca`) y lo que manda a la escena.
- **El nudo por detrás** se voltea como una página, como si sacaras la estaca y la volvieras a clavar. En el uso real la cuerda está tensa en el aire, y su otra cara es la que ves desde el otro lado de la cuerda, que es lo mismo. La estaca sigue en la imagen, en el mismo lugar. La ficha: «Por detrás es como lo ves si sacas la estaca, volteas el nudo como la página de un libro y la vuelves a clavar».
- **El apretado** es el del destorcedor.
- **En la escena,** de madera, como los palos. Al encuadrar, su alto no levanta toda la caja, como el del destorcedor: se encuadran solo las cuatro esquinas de su tapa, para que se vea entera sin achicar el nudo, que es largo. El destorcedor no cambia.
- **En la hoja de revisión,** color madera. **En la ficha,** las frases de «por detrás» están en `POR_DETRAS` (`nudos/ficha.py`), con una prueba de que cada tipo de anfitrión tiene la suya.
- **Formato v1.4, un cambio compatible.** La skill lleva la estaca en «Elige el generador».

**Cómo se hizo (15 y 16 de noviembre de 2026).** Está como en el diseño (7680606).
- **Los nudos publicados no cambian:** los 16 `modelo.json` son iguales byte a byte a la referencia, construida e impresa desde 74e1b1b antes del cambio. De las imágenes, 6 de 5 nudos diferían en 1 nivel en 4 a 20 píxeles; impresos otra vez desde 74e1b1b en un worktree aparte, esos 5 nudos dan las mismas imágenes que la rama, así que la variación era de la corrida de referencia.
- Pasan 432 pruebas y 1 se salta (`tests/test_estaca.py` es nueva).
- **El tensor ajustable:** cuatro pasos y ocho cruces. El chicote da dos vueltas al firme dentro de la gaza, hacia la estaca (cruces 1 a 4), pasa por debajo del tramo que sube a las vueltas (5) y da una vuelta más por fuera, más lejos de la estaca (6 y 7), y sale entre su propio tramo y el firme (8). Con vueltas de radio 1,3 a 1,5, el reverso y el error común se comprimían hasta 8 %. Con las del nudo aguja (radio 1,75 y una onda de 0,5 en el firme) no queda ninguna falla. La duda principal es el cruce 8: el dibujo es una perspectiva de la cuerda en el aire, y leído desde arriba deja el chicote por fuera de su tramo, sin nada que lo apriete. Se puso como lo pide un cote, y se revisa en el filtro 1.

**Los tres borradores en `main` (16 de noviembre de 2026).** Gabriel revisó las hojas del ballestrinque doble, la vuelta de braza y el tensor ajustable y los aprobó el 16 nov. Entraron a `main` con la estaca (formato v1.4) y la hoja de revisión que encuadra el reverso volteado, y pasaron a `modelado`. Los 16 `modelo.json` publicados son iguales byte a byte a la referencia de 74e1b1b, y sus imágenes también; dos de la vuelta de escota variaron en 1 nivel en la corrida con todos y salen iguales impresas solas. Pasan 446 pruebas y 1 se salta. Las tres fichas caben y están listas para el filtro 1. Las dudas que se revisan con cuerda: en la vuelta de braza, los cruces 1, 3, 4 y 6; en el tensor ajustable, el cruce 8.

**El cordino del prusik sin «Chicote» (23 de noviembre de 2026; Gabriel pidió hacerlo en la sesión gestora).** El cordino es un anillo: sus dos tramos van al pescador doble que lo cierra, así que el extremo de su recorrido no es un chicote. `dos_firmes` solo valía para un nudo de una sola cuerda.
- **Cómo se hizo:** `dos_firmes: true` puede ir en una cuerda, dentro de `cuerdas` (formato v1.10, un cambio compatible). Esa cuerda lleva su nombre junto a su firme, como las demás, y el otro extremo no lleva nombre: los dos tramos van juntos y dos «Cordino» se pisarían. En los pasos donde se mueve esa cuerda, `chicote` es null (`cuerda_chicote` en `nudos/exportar.py`), y las imágenes no piden el nombre «Chicote» si ningún paso lo lleva (`nombres` en `nudos/imprimir.py`). El remate del final no cambia: queda en el borde de la imagen.
- **Comprobación:** con `referencia` y `comparar` contra la de 22 nov (Edge 158.0.4370.33), 31 de 32 nudos iguales, modelos e imágenes. Del prusik, el `modelo.json` es igual y solo cambian sus 11 imágenes, donde ya no va «Chicote». Los cruces no cambian, así que su filtro 1 sigue valiendo.
