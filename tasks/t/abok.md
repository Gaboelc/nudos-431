# Los números ABOK de las fichas

Tarea: revisar el campo `abok:` de las 36 especificaciones de la edición 1 contra The Ashley Book of Knots (2 dic de 2026) y proponer cambios. **No se cambió ninguna especificación.** El libro es entrada: aquí va solo el número, el nombre inglés de la entrada y la página; ni su texto ni sus dibujos.

Cómo se cotejó: el texto sacado del PDF (`D:\nudos\abok.txt`) para el número y el nombre, y la página del PDF en Edge para el dibujo, contra la ficha (`build/<slug>/impresion/` de A:) y los pasos de la especificación. Las páginas son las impresas (coinciden con las del PDF en todas las que se miraron). Donde el dibujo y el texto de una entrada caen en páginas distintas, lo digo.

## Resumen

- **22 de 36 coinciden** y quedan como están (tabla 1); de ellos, `silla-de-bombero`, `adujado` y `eslinga-de-barril` los confirmé también con el dibujo y los pasos de la ficha.
- **5 con número equivocado, con el correcto a la vista:** `ocho` (570 → 520), `pescador-doble` (294 → 1415), `cabeza-de-turco` (1303 → 1305), `refuerzo-de-cabo` (3443 → 3442) y `fugitivo` (409 → 1810, el menos seguro de los cinco).
- **1 que el libro no trae:** `prusik` (1763 es otro nudo): quitar el número.
- **Dudas que decide Gabriel:** `eslinga-de-andamio` (1120, se queda) y `tensor` (2126, se queda).
- **Sin número:** de los 7, el libro trae `amarre-redondo` (2102), `amarre-tripode` (2105), `tensor-ajustable` (1800), `presilla-de-alondra` (1802) y `vuelta-de-cornamusa` (1613); `nudo-de-liberacion-rapida` (1807) con duda; `nudo-aguja` no tiene entrada que coincida (302/303 son otro nudo).
- **Los pilotos no pierden nada:** `as-de-guia` (1010), `amarre-cuadrado` (2114) y `eslinga-de-andamio` (1120) se quedan como están. Si algún día se cambiara el número de uno, costaría reconstruir su modelo, no su atado ni su video (sección «La huella»).

## 1. Coinciden (22)

| Nudo | Hoy | Propongo | Entrada en el libro | Pág. | Por qué |
|---|---|---|---|---|---|
| as-de-guia | 1010 | 1010 | Bowline | 186 | Es el as de guía. |
| ballestrinque | 1245 | 1245 | Clove Hitch | 224 | Es el nudo de la entrada. |
| vuelta-de-escota | 1431 | 1431 | Sheet Bend | 262 | Es la vuelta de escota. |
| amarre-cuadrado | 2114 | 2114 | Square (transom) lashing | 342 (dibujo) y 343 (texto) | Amarre cuadrado, el de dos palos en cruz. |
| amarre-diagonal | 2115 | 2115 | Crossed lashing | 343 | Es el amarre en que los palos se cruzan; con vueltas de «frapping». |
| simple | 46 | 46 | Overhand Knot | 14 | Alternativa: 515 (el mismo nudo en el capítulo de topes, pág. 83 a 84; el 519, pág. 85, lo repite como base de otra serie). Se queda el 46, el de los fundamentales. |
| ocho-doble | 1047 | 1047 | Flemish Loop / Figure-Eight Loop | 190 | El ocho en un seno, con la gaza fija. |
| as-de-guia-espanol | 1087 | 1087 | Spanish Bowline | 197 | Es el as de guía español. |
| mariposa-alpina | 1053 | 1053 | Lineman's Loop | 191 | Es la mariposa alpina. |
| margarita | 1152 | 1152 | Sheepshank Knot | 210 | Es el acortamiento en tres tramos con una vuelta en cada seno. |
| arnes-de-hombre | 153 | 153 | Artillery Loop (Man-Harness Knot) | 32 | La gaza en medio de la cuerda para jalar. |
| silla-de-bombero | 1100 | 1100 | Rigid Double Splayed Loop in the bight | 200 | Dos gazas en el seno con un nudo al centro; el dibujo del 1100 es dos gazas con un nudo en medio, y Ashley lo marca con estrella. Coincide, con una reserva: el nombre inglés del libro no es «fireman's chair». |
| rizo | 1402 | 1402 | Reef (Square) Knot | 258 | Es el rizo. |
| pescador | 1414 | 1414 | Water Knot (también Fisherman's) | 259 | El dibujo son dos overhand entrelazados, como la ficha. |
| ballestrinque-doble | 1734 | 1734 | Rolling Hitch (Magnus) | 298 | Es el nudo que aguanta la carga a lo largo del palo. |
| vuelta-de-braza | 1665 | 1665 | Timber Hitch | 290 | Es el leñador. |
| media-llave-y-dos-cotes | 1720 | 1720 | Round Turn and Two Half Hitches | 296 | La ficha da dos vueltas al poste y dos cotes. |
| constrictor | 1249 | 1249 | Constrictor Knot | 224 | Es el constrictor. |
| puno-de-mono | 2200 | 2200 | Monkey's Fist | 354 | Es el puño de mono. |
| adujado | 3089 | 3089 | Coil of sea gaskets / furling lines | 513 | Es el correcto: la entrada es el adujado con vueltas de «frapping» cerca de la cabeza y un seno del firme pasado por la cabeza de la aduja y vuelto sobre ella, que es lo que hacen los pasos de la ficha. El 3090 a 3092 son otras formas de cerrar la aduja. |
| eslinga-de-barril | 2176 | 2176 | Hoisting an open barrel or cask (the simplest way) | 350 | Es el correcto: medio nudo sobre la tapa, se abre y cada medio se baja por el borde del barril. El 2177 es la otra forma (un overhand abierto). |

## 2. Cambios propuestos (5)

| Nudo | Hoy | Propongo | Entrada en el libro | Pág. | Por qué |
|---|---|---|---|---|---|
| ocho | 570 | **520** | Figure-Eight Knot (Figure-of-Eight, Flemish Knot) | 85 | El 570 es el ocho de las trenzas («twist braid»), no el tope. El 520 es el ocho de tope de la ficha. El 524 es otro ocho (uno de nudo corredizo). |
| pescador-doble | 294 | **1415** | Grapevine Knot (Double English Knot) | 259 | El 294 no es un nudo: es el número de una página. El pescador doble es el 1415, a continuación del 1414 (el pescador). |
| cabeza-de-turco | 1303 | **1305** | Turk's-Head 3 leads × 4 bights | 232 | La ficha tiene cuatro senos por fuera, y el 1305 es el de 3 hilos y 4 senos; el 1303 es el de 3 hilos y 2 senos. La entrada es la misma página de dibujo y texto (232); el libro lo vuelve a citar en la pág. 247. |
| refuerzo-de-cabo | 3443 | **3442** | Common (plain, ordinary) Whipping | 546 | Los pasos de la ficha (un seno del extremo corto, vueltas encima, el chicote por el seno, jalar el extremo corto) son el refuerzo «común». El 3443 es el «de marinero», con dos extremos y otras vueltas. |
| fugitivo | 409 | **1810** (probable) | High Post Hitch tied in the bight | 305 | El 409 es el nudo del cazador furtivo (Poacher's Knot), un lazo corredizo para trampas: no es este. Lo más cercano en el libro es el 1810: se pasa un seno por el poste, se pone alrededor de los dos firmes y se mete un seno del extremo; al jalar el extremo se suelta. El libro no trae la «vuelta del forajido» con nombre, así que es la menos segura de las cinco (alternativa: 1809, el mismo nudo con un lazo corredizo en vez de un seno). |

## 3. Se quita el número (1)

| Nudo | Hoy | Propongo | Entrada en el libro | Pág. | Por qué |
|---|---|---|---|---|---|
| prusik | 1763 | **ninguno** | (el libro no trae el prusik) | 300 | El texto del libro no nombra el prusik, ni con otra ortografía, ni en el índice. El 1763 es «una eslinga doble para izar un palo por la mitad», un seno pasado por otro, sin la función del prusik (agarrar la cuerda con la carga). Un número que no es el nudo es peor que la cabecera sin número. |

## 4. Dudas que decide Gabriel (2)

| Nudo | Hoy | Propongo | Entrada en el libro | Pág. | Por qué |
|---|---|---|---|---|---|
| eslinga-de-andamio | 1120 | 1120 (se queda) | Scaffold Knot (de la Enciclopedia de Diderot, 1762) | 204 | La entrada es un **nudo corredizo** con vueltas, de la familia de la soga del patíbulo (1119 y 1121), con el nombre «scaffold». La ficha es un seno sobre una tabla con dos pasadas arriba: el nombre coincide y el dibujo no se parece. El número viene de la fuente (Animated Knots) y no hay otra entrada con la forma de la ficha. Se queda; la alternativa es quitarlo, y entonces el libro tampoco dice «ABOK» en esa ficha. |
| tensor | 2126 | 2126 (se queda) | Truck/wagon lashing «quicker but less dependable», on a Bell Ringer's Knot (1147) | 344 | La entrada es el tensor de carga de camión: un lazo en la cuerda, la cuerda por el gancho y de vuelta por el lazo. El libro trae dos: el **2124**, con el lazo de un «Harness Loop» o «Farmer's Loop» (el firme), y el **2126**, con el lazo del Bell Ringer's (1147, pág. 209), «más rápido pero menos confiable». El lazo de la ficha se hace torciendo un seno y jalando otro por la torcedura, que es el del 2126, y la fuente ya decía que es una variante del 2126. Se queda. La precaución de la ficha («menos confiable») cuadra con la del libro. |

## 5. Sin número hoy (7)

| Nudo | Hoy | Propongo | Entrada en el libro | Pág. | Por qué |
|---|---|---|---|---|---|
| amarre-redondo | — | **2102** | Shear-leg lashing (dos palos paralelos) | 342 | Los pasos de la ficha son los de la entrada: ballestrinque en un palo, vueltas sueltas, «ahorcados» (frapping) entre los dos y ballestrinque de cierre en el otro. El 2103 (palos empalmados para un andamio) usa el mismo amarre con otra función; el uso de la ficha («alargar un palo con otro») va en esa línea, así que el 2103 también se puede citar. |
| amarre-tripode | — | **2105** | Tripod lashing | 342 | Siete u ocho vueltas sueltas, ahorcados en los dos huecos entre los tres palos y el palo del centro en sentido contrario, lo que hace la ficha («cruza las dos patas de afuera y abre la del medio»). El 2107 es la variante con el tercer palo en paralelo. |
| tensor-ajustable | — | **1800** | Adjustable Hitch | 304 | Es el tensor ajustable de la estaca («se corre por la cuerda y se traba»). El 1799 (Midshipman's Hitch) es el mismo con un cote de más y no se corre; el 1801 dice que el ajuste comercial de estacas no sirve mejor. |
| presilla-de-alondra | — | **1802** (con duda) | Cow Hitch (Lanyard, Deadeye, Stake Hitch) | 305 | La ficha hace dos vueltas en sentidos contrarios con el chicote sobre un poste: es el cow hitch atado en el extremo, que el libro trae sobre estaca en el 1802 (y en el 1673, pág. 290, sobre jarcia). «Lark's head» solo aparece en el glosario (pág. 601), como nombre francés del anillo o «Ring Hitch» (1859, pág. 311), que va atado en un seno, no en el extremo. |
| vuelta-de-cornamusa | — | **1613** (con duda) | Cleat belay (turns on a cleat) | 285 | El dibujo del 1613 es la cornamusa con las vueltas en ocho; el texto de esa entrada solo habla de cómo colocar la cornamusa. El texto del 1614 habla del cote sobre el cuerno de arriba. Si Gabriel prefiere una entrada con texto que coincida, el 1614. |
| nudo-de-liberacion-rapida | — | **1807** (con duda) | Slipped Buntline Hitch | 305 | «Para atar un caballo o un bote»: un cote doble en el firme, corredizo, que se suelta jalando el chicote. Es lo más cercano. El libro no trae el «mooring hitch» de la ficha: el 1791 («Mooring Hitch») es el Magnus. Alternativa: el 1809 (High Post Hitch, que se suelta jalando una cuerda desde el bote). |
| nudo-aguja | — | **ninguno** (302/303 no coinciden) | Swivel Hitch | 51 | El libro trae dos nudos para destorcedor (302 y 303), con el material pasado una vez y dos; ninguno es el de la ficha (el chicote enrollado en el firme y en el tramo que vuelve). Es el del manual de la Tropa (D9). Sin número hasta que Gabriel diga otra cosa. |

## 6. La huella: qué pasa si cambia el número de un piloto

Lo comprobé en memoria, sin tocar ningún archivo, con el código de este árbol (e861a7e) y `NUDOS_MOTOR=1`:

- **La huella del atado no se mueve.** `video.codigo_atar()` da 5b988b600b8b2c9c, la de siempre. Solo mira el código (`nudos.animar` y lo que importa) y los datos de `config/cuerdas.yaml`; no lee las especificaciones. El atado guardado (`atado.npz`) se guarda con la huella de las poses y de `codigo_atar`, y las poses no dependen del número.
- **La del modelo sí cambia.** `spec.huella` (`nudos/spec.py`, `huella_datos`) cubre **todo el YAML**, también `abok` y el texto de la ficha y la voz; no cubre los comentarios ni los espacios. `cache.clave(spec)` es esa huella más el código de `nudos.construir`. Probé las tres especificaciones del piloto cambiando `abok` a otro número en una copia en memoria: en `as-de-guia`, `amarre-cuadrado` y `eslinga-de-andamio` cambian la huella de datos y la clave del caché.
- **Lo que cuesta cambiar el número de un piloto:** el modelo guardado en `%LOCALAPPDATA%\nudos\modelos\<slug>-<clave>.pickle` ya no se encuentra, así que la siguiente orden que necesite el modelo lo construye otra vez (con el motor, unos minutos) y guarda otro. No se rehace el atado (el modelo nuevo da las mismas poses, y la huella del atado sale igual) ni se dibuja ningún cuadro: el número no sale en ninguna tarjeta del video (las tarjetas de `montaje.py` y `tarjetas.py` solo llevan el nombre; el número solo está en la hoja del guion). Sí hay que regenerar la ficha, el sitio y `modelo.json`, que lo muestran; es barato.
- **Para los tres pilotos no hace falta cambiar nada:** 1010 y 2114 coinciden, y el 1120 se queda (sección 4). El único piloto que cambia de número es `cabeza-de-turco` (1303 → 1305), que no va entre los tres del 4K. Con el cambio, su modelo se vuelve a construir una vez.
- Un detalle que conviene recordar: `nudos/spec.py` está en el cierre de `nudos.animar` (34 módulos) y de `nudos.construir` (29), así que **cualquier cambio de código ahí mueve la huella del atado** y la de todos los modelos. Por eso estos cambios deben ser solo de datos (la línea `abok:`), nunca de código, por ejemplo para sacar `abok` de la huella.

## Cómo seguir

1. La gestora le lleva a Gabriel, de a una: **ocho** (570 → 520, el más claro), **pescador-doble** (294 → 1415), **cabeza-de-turco**, **refuerzo-de-cabo**, **prusik** (quitar), **fugitivo** y las dos dudas; después los siete sin número.
2. Cuando Gabriel decida, un solo commit de datos cambia las especificaciones: solo la línea `abok:`, y se quitan los comentarios «De info.txt, sin confirmar» de los que se confirmaron (`amarre-diagonal`, `fugitivo`, `media-llave-y-dos-cotes`, `pescador`, `pescador-doble`, `tensor`, `vuelta-de-braza`). Los comentarios no entran en la huella. Ninguno de los tres pilotos del 4K cambia de número, así que el cambio no los toca.
3. Después: regenerar fichas, sitio y `modelo.json` de los que cambien, y `python -m nudos referencia` y `comparar` para confirmar que no se movió nada más.

## Aplicado (2 dic, con el sí de Gabriel a los ocho cambios claros)

Solo la línea `abok:` de ocho (520), pescador-doble (1415), cabeza-de-turco (1305), refuerzo-de-cabo (3442), amarre-redondo (2102, línea nueva), amarre-tripode (2105, línea nueva) y tensor-ajustable (1800, línea nueva); prusik sin la línea. Quedan sin tocar las seis dudas (fugitivo, presilla de alondra, vuelta de cornamusa, nudo de liberación rápida, nudo aguja, eslinga de andamio) y los comentarios «sin confirmar». `tests/test_spec.py`, `test_ficha.py` y `test_sitio.py`: 93 pasan. `codigo_atar` con `NUDOS_MOTOR=1`: 5b988b600b8b2c9c. Sin el número, la ficha (`ficha.py`) y la página del visor (`exportar.py`) omiten la fila «ABOK» (`if s.abok is not None`); no se construyó la ficha de prusik, por orden de la gestora, así que eso se comprobó en el código y en las pruebas, no a ojo.

## Las seis dudas, resueltas por Gabriel (2 dic)

| Nudo | Decisión | Estado |
|---|---|---|
| fugitivo | 1810 (409 → 1810, sin su comentario «De info.txt, sin confirmar») | aplicado |
| presilla-de-alondra | 1802 | aplicado |
| nudo-aguja | 302 (Gabriel lo eligió aunque el dibujo del libro no es igual; ver la sección 5) | aplicado |
| vuelta-de-cornamusa | sin número | sin línea `abok:`, no hay nada que hacer |
| nudo-de-liberacion-rapida | sin número | sin línea `abok:`, no hay nada que hacer |
| eslinga-de-andamio | sin número | aplicado (3 dic, rama `claude/abok-eslinga`) |

### La eslinga, después del 4K (3 dic)

Se quitó la línea `abok: 1120` de `specs/eslinga-de-andamio.yaml`; es lo único que cambia en la especificación.

**El video no cambia (tarjetas, voz, subtítulos ni música): no hay que redibujar nada.** Comprobado con el `main` del 4K (8595118):

- De los campos de la especificación solo cambia `abok`. El único código que lo lee es `ficha.py`, `exportar.py` (el visor), `construir.py` (`modelo.json`) y `guion.py` (la hoja del guion); ni `montaje.py` ni `tarjetas.py` ni `armado.py` lo tocan.
- `guion.partes` y `guion.reel` dan la misma voz; la única diferencia es el dato `abok` de la tarjeta de la apertura en la hoja del guion, que no va a los cuadros.
- Ningún `.srt`, `.txt` ni `.json` del video hecho menciona el número.
- No se rearmó el montaje ni se construyó el modelo: esto sale del código y del guion, no de una corrida del video.

**Lo que sí cuesta:** `cache.clave` del modelo cambia, así que la siguiente orden que lo necesite (también una de video) lo construye otra vez, una vez. La huella del atado en ese `main` es dd2f087ef728eee3 (la de `tasks/estado.md`), y el cambio no la toca. Falta regenerar su ficha, su sitio y su `modelo.json`.
