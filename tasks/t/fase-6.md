# Fase 6: libro y primera edición (T11, T12 y T13)

## Objetivo

Va después de la fase 5 (Gabriel, 23 nov): las fichas del libro salen con la cuerda del motor y con el render de Blender.

Gabriel (29 nov): «Sí, que espere toda la fase 5». Reabierto el 1 dic: T11 y T12 se adelantan, con una búsqueda de librerías antes de empezar («Sí, adelanta, pero antes de empezar, nuevamente investiga si existen librerias o bibliotecas para hacer esto mejor, con mayor calidad y más eficiente»). T13 sigue esperando a T19.

## Estado

T11 y T12 están en `main`, aprobadas. **T13 está programada (23 dic, `claude/libro-t13-2f427c`, sin integrar):** `python -m nudos libro` arma el libro entero en un solo PDF de 80 páginas. **Desde el 24 dic lleva las 340 imágenes dibujadas de nuevo con Blender:** `D:/nudos/libro/edicion-1.pdf`. Las cinco decisiones de la edición 1, contestadas (Gabriel, 24 dic: «Sí, las cinco»; abajo). Gabriel aprobó los nombres el 24 dic; falta la imprenta.

## Para la próxima sesión

1. Gabriel aprobó la lámina de los nombres el 24 dic («Apruebo»), `D:/nudos/libro/prueba-3/nombres-arreglados.pdf`. Ya están en el libro. Si pide un cambio, se dibujan otra vez solo esos nudos, con el turno de la gestora: `powershell -ExecutionPolicy Bypass -File D:\nudos\libro\dibujar-36.ps1 -Nudos rizo,tensor`. Arma también el libro.
2. Con la respuesta de la imprenta, cambiar `config/libro.yaml` y volver a armarlo. Si piden CMYK o PDF/X, hay que programarlo.
3. Al pedir el primer ejemplar, poner ese mes en `CHANGELOG.md` (hoy, diciembre de 2026) y volver a armarlo.
4. Con el ejemplar de prueba aprobado y los 36 QR escaneados en el papel, la etiqueta `edicion-1` en git.

## Qué falta

- [x] T11 Material inicial: portada, "cómo leer una ficha", glosario, seguridad e índice (S, depende de D1 y la tanda 1) (aprobado el 2 dic, en `main`)
- [x] T12 Anexos de la Wak y de la Tropa (S, depende de D3 y T11) (aprobado el 2 dic, en `main`)
- [ ] T13 Edición 1: PDF completo, colofón, registro de cambios, etiqueta en git e impresión (S, depende de la fase 4, la fase 5 (T19), T11 y T12) (23 dic: el PDF, el colofón y el registro de cambios, programados; 24 dic: las imágenes, dibujadas; faltan la imprenta y la etiqueta)
- [ ] Punto de control final: edición 1 impresa y todos sus QR responden

## Qué espera a Gabriel

- **D8:** mandarle el mensaje a la imprenta (`D:/nudos/imprenta/mensaje.txt`). Desde el 24 dic dice también: «Por fuera: una tapa transparente adelante y un cartón o plástico atrás».

## Archivos y órdenes

Los de cada tarea, abajo. `python -m nudos libro` arma `build/libro/libro.pdf` (y su `.html`) en unos 30 s, sin Blender ni motor. Necesita Edge con su diccionario de español, las imágenes de los 36 nudos en `build/<slug>/impresion/` (`python -m nudos imprimir <slug>`) y la cuerda de la portada (`python -m nudos portada`); si falta algo, dice qué orden correr. Las pruebas: `tests/test_libro.py`, `tests/test_anexos.py`, `tests/test_glosario.py` y `tests/test_ficha.py`.

## Diseño

#### T11: Material inicial del libro

**Descripción:** armar la portada, la sección "cómo leer una ficha", el glosario (firme, chicote, seno, gaza, cote, vuelta, mena…), la postura de seguridad que fije D1 y el índice por familia.

**Criterios de aceptación:**
- [ ] Todo término del vocabulario controlado que aparece en las fichas está en el glosario, según una prueba automática.

**Verificación:**
- [ ] `pytest tests/test_glosario.py`

**Dependencias:** D1 y al menos la tanda 1

**Archivos:** `libro/inicio.html`, `libro/glosario.yaml`, `tests/test_glosario.py`

**Tamaño:** S

#### T12: Anexos por sección

**Descripción:** generar los anexos de la Wak (U-suré y Sênuk) y de la Tropa (según D3) desde `config/secciones.yaml`. El campo `secciones` del formato no se usa: Gabriel, 2 dic, «Sí, archivo aparte», porque cambiar `nudos/spec.py` haría perder el caché de los 36 modelos y volver a atar los pilotos.

**Criterios de aceptación:**
- [ ] Cada nudo del PPP y de la lista de la Tropa aparece en su anexo, junto con quién lo valora.
- [ ] Los términos propios de cada sección solo aparecen en su anexo.

**Verificación:**
- [ ] `pytest tests/test_anexos.py`
- [ ] `python -m nudos libro`

**Dependencias:** D3, T11

**Archivos:** `libro/anexos.html`, `nudos/anexos.py`, `tests/test_anexos.py`

**Tamaño:** S

#### T13: Edición 1

**Descripción:** generar el PDF completo con un colofón que indique número de edición y fecha, el registro de cambios y el sitio publicado. Marcar la versión con la etiqueta `edicion-1` en git e imprimir.

**El número de página en las fichas (Gabriel, 2 dic: «Sí, en T13»):** al juntar las fichas en el libro, el pie de cada una lleva su número de página en la esquina de afuera, lejos del resorte (en la página izquierda, a la izquierda; en la derecha, a la derecha), el que calcula `libro.paginas`. La ficha suelta (`python -m nudos ficha`) queda como está, con «1 de 2» y «2 de 2». Una prueba compara el número impreso de cada ficha con el que da el índice.

**Criterios de aceptación:**
- [ ] Un solo comando construye el libro completo desde un clon limpio.
- [ ] Los 36 nudos están en `publicado` y todos sus QR responden.
- [ ] Revisaste una prueba de la imprenta antes del tiraje.

**Verificación:**
- [ ] `pytest`
- [ ] `python -m nudos libro`
- [ ] Manual: escanear todos los QR del ejemplar impreso.

**Dependencias:** fase 4, la fase 5 (T19: todos los nudos con el motor y con el render de Blender), T11, T12 y D8. La edición 1 se imprime con las imágenes nuevas.

**Archivos:** `nudos/libro.py`, `libro/colofon.html`, `CHANGELOG.md`

**Tamaño:** S

#### Punto de control final

- [ ] Se cumplen todos los criterios y la edición 1 está impresa.

## Lo medido

Nada todavía.

## T13: las decisiones de la edición 1 (24 dic)

Gabriel: «Sí, las cinco», a «¿Dejo las cinco decisiones del libro como las recomiendo?», con `D:/nudos/libro/decisiones.md`.

1. **Las imágenes:** se vuelven a dibujar las de los 36 nudos de una vez, cuando no quede ningún cambio por aprobar en las fichas.
2. **El colofón** queda como está, sin nombres.
3. **La fecha** de la edición 1 es el mes en que se pida el primer ejemplar.
4. **La edición 2** empieza cuando cambie un texto o una imagen; con el mismo archivo sigue siendo la 1, aunque se pida varias veces.
5. **Por fuera:** quedan las 80 páginas, con tapa transparente adelante y cartón o plástico atrás.

## T13: los nombres que se estorban (24 dic)

- **El arreglo, general,** en `render/escena.js` (`colocarJuntos`, que llama `colocarNombres`). Los nombres se ponen como antes; solo si al final dos se estorban, buscan lugar juntos, el chicote primero. Estorbarse es taparse, que la línea de uno pase por el otro o por la punta del chicote, que se crucen las líneas, o tapar el extremo que nombra el otro. Ninguna especificación cambió.
- **La prueba,** `tests/test_nombres.py`: mide en pantalla las 340 imágenes de los 36 nudos (unos 4 min, sin la tarjeta). Con la escena de antes falla en diez imágenes; con el arreglo, en ninguna.
- **Eran diez y no siete.** La revisión a ojo no vio `vuelta-de-escota` paso 3 («Delgada» tapaba la mitad de «Chicote»), ni `as-de-guia` paso 4 y `amarre-diagonal` paso 1 («Chicote» tapaba el firme).
- **Las otras 330 salen iguales:** el mismo lugar de cada nombre, línea y número. La escena que recibe Blender es la misma en las 340.
- **En el tensor 6,** «Chicote» tapa un poco su propia cuerda: junto a la punta no hay ningún hueco donde quepa sin tapar algo, y antes tapaba el firme.
- **Quedan como estaban,** porque tapan su propia cuerda o las vueltas del nudo y no el extremo de otro: `puno-de-mono` pasos 4 y 5; `amarre-diagonal` pasos 5 y 7, y el terminado; y `eslinga-de-andamio` por detrás.
- **Las huellas no se mueven:** la del atado sigue en `a065faabdc5b65a0` sobre `claude/suite-24dic`, y `escena.js` no entra en ella, ni en la de los errores, «En la práctica» o las tarjetas.
- **El visor,** en 375 × 812 (sin publicar): los nombres solo se recolocan cuando la cámara se detiene, como antes. En seis nudos girados en diez paradas, 49 recolocaciones de más de 40 px contra 50 de antes, y ninguna parada con nombres tapados (antes, 3 de 60).
- **Pruebas:** `test_nombres.py`, `test_imprimir.py`, `test_visor.py` y `test_sitio.py` (72, sin las de Blender), y `test_libro.py` y `test_ficha.py` (32), en verde. La suite entera no se corrió.

## T13: las 36 dibujadas (24 dic)

Con 6205cd9e (e1af0024 y `main` hasta a5470c56), de 15:53 a 17:05: 72 minutos, porque la tarjeta se turnó con otras sesiones nudo por nudo. Ninguno falló ni hubo que parar por memoria.

- **Las 340 salieron a 685 × 756 px y 300 ppp;** en el PDF van a 303. La cuerda de la portada (la aprobada el 2 dic, sin dibujar de nuevo) va a 296.
- **El libro:** `D:/nudos/libro/edicion-1.pdf`, 80 páginas, 115 MB, sin problemas en `revisar_pdf` y con los 36 QR leídos desde el PDF.
- **Contra el borrador,** página por página: fuera de las imágenes no cambia nada. Cambian de forma visible solo las que se esperaban: los terminados con el apretado aprobado, la eslinga de barril y el prusik (antes en three.js) y los nombres.
- **Miradas las 340,** en hojas: ninguna cortada, vacía ni con nombres encimados. En el tensor, paso 6, «Chicote» tapa un poco su propia cuerda, como en la lámina.

## T13: la prueba con Blender (24 dic)

`dibujar-36.ps1` con `rizo`, un nudo inventado, `prusik` y `amarre-tripode`, dentro del candado (14:57 a 14:59).

- **Tiempos:** rizo, 47 s; prusik, 42 s; trípode, 64 s: 4,9 s por imagen, unos 31 minutos los 36. Blender llegó a 1,8 GB, y la tarjeta usó 1,5 GB más.
- **Las 28 imágenes** salen a 685 × 756 px y 300 ppp (58 × 64 mm); en el libro van a 57,4 mm, 303 ppp. El libro se arma con ellas (80 páginas). El trípode sale igual que el 22 dic, y del rizo solo cambian los pasos 1, 2 y 5, como decía la lista.
- **El nudo inventado** falló, los demás siguieron y salió en la lista final. El guion mira además si Gabriel tiene abierto un 4K.
- **Contra `claude/suite-24dic` (d5459b87):** en los 36 nudos, lo que recibe el dibujo de las 340 imágenes, el código que las dibuja y el texto de las fichas son iguales a los de `main` (bf76fd9f) y a los de esta rama. Las especificaciones solo cambian en lo que va al video.
- **Siete imágenes con los nombres encimados,** con el código de hoy: `pescador` paso 4, `pescador-doble` paso 4, `rizo` paso 5, `tensor` paso 6, y el terminado por detrás de `tensor`, `fugitivo` y `ocho-doble` (`D:/nudos/libro/prueba-3/nombres-que-se-estorban.png`). `colocarNombres` mira que un nombre no tape la cuerda ni otro nombre, pero no por dónde pasa su línea, y si no hay lugar pone el menos malo aunque se encimen. En el rizo empeoró con 3635b531 (21 dic). La revisión de las 340, sin la tarjeta: `libro-t13/nombres.py`, en las notas de la gestora.

## T13: lo hecho (23 dic)

Sin Blender, sin tarjeta y sin motor.

- **Un solo PDF, 80 páginas:** el material inicial (1 a 5), las 36 fichas (6 a 77), los anexos (78 y 79) y el colofón (80). Es par, para imprimirlo por los dos lados. Reemplaza a `inicio.pdf` y `anexos.pdf`.
- **El número de página de las fichas** va en la esquina de afuera; la ficha suelta sigue con «1 de 2» y «2 de 2».
- **`CHANGELOG.md`** es el registro de cambios: de ahí salen la edición y la fecha de la portada y del colofón (`libro/colofon.html`).
- **`config/libro.yaml`** es el único lugar de D8: sangrado de 3 mm, resorte de 19 mm, sRGB y PDF común. Son valores de partida. El PDF se ve y se imprime en casa en carta, y lleva el sangrado por fuera (TrimBox y BleedBox). Con otro color o formato, no se arma y dice qué falta.
- **«Cómo leer una ficha»:** los números de las llamadas tapaban letras, porque una limpieza del 22 dic (23bb6139) borró dos reglas de `libro/inicio.css` que parecían sin uso. Vuelven, con una prueba que las vigila.
- **Antes de dar el PDF por bueno, comprueba** además que cada nudo está en `publicados.txt`, que están todas sus imágenes, que ninguna ficha usa términos de sección y que cada página lleva impreso su número.
- **Revisado a mano:** las 80 páginas, rasterizadas: nada se corta ni se sale. Los 36 QR, leídos desde el PDF, dan la dirección exacta de su ficha, y las 36 direcciones responden (200).
- **Las imágenes del borrador** son las que había: las del 18 dic, menos el as de guía (23 dic), el trípode, el prusik y la eslinga de barril (22 dic); las del prusik y la eslinga son de three.js. La cuerda de la portada sale del PDF aprobado el 2 dic.
- **Cuáles quedaron viejas** se midió sin Blender: el `modelo.json` de cada imagen contra el modelo de hoy, los nombres con el código del 18 dic y con el de hoy, y el arreglo del canto de los palos (6357291f). Los guiones están en las notas de la gestora (`libro-t13/`).
- **Pruebas:** `tests/test_libro.py` (13), `test_anexos.py`, `test_ficha.py` y `test_glosario.py` (44 entre las tres), en verde. La suite entera no se corrió: va antes de integrar.
- **Para la gestora:** la línea de `python -m nudos libro` en `docs/comandos.md` todavía describe `inicio.pdf` y `anexos.pdf`.

## T11: lo hecho (1 dic)

Con las respuestas de Gabriel del 1 dic. Nada pesado: Edge por ratos, sin Blender.

- **`python -m nudos libro`** (`nudos/libro.py`) arma `build/libro/inicio.pdf`, 5 páginas: portada, seguridad, índice, «Cómo leer una ficha» y glosario. Son impares a propósito: así cada ficha empieza en una página izquierda y su pliego se ve entero con el libro abierto. Una sola corrida de Edge, con un perfil propio que tiene el diccionario de español de Edge (hoy el `120.0.6050.0`; la orden dice cuál usó), y `page.pdf(tagged=True, outline=True)`.
- **Antes de dar el PDF por bueno, comprueba** que nada se desborda, que cargaron todas las imágenes, que no hay términos de sección, y con pikepdf: las 5 páginas, etiquetas, idioma `es`, marcadores, y solo las fuentes del libro, incrustadas. La revisión encontró de entrada una letra inventada por Edge (el número de las llamadas pedía IBM Plex Mono en 600, que no está cargada): ahora va en 500, y la prueba la detecta.
- **`libro/base.css`:** las fuentes, los colores y el papel, que antes estaban al principio de `ficha.css`. La ficha los toma de ahí. Comprobado con la vuelta de escota, las dos páginas antes y después: **iguales píxel por píxel**.
- **`libro/inicio.html` y `libro/inicio.css`:** el texto corrido parte palabras (solo ahí) y usa la cursiva verdadera de Literata. La seguridad es D1 entera, con el 9-1-1 en un recuadro. «Cómo leer una ficha» muestra el pliego del as de guía a la mitad, capturado a 300 ppp con el código de hoy, con 10 llamadas numeradas que se ubican solas sobre cada parte, la explicación de cada una y cómo se leen las imágenes (encima y debajo, Firme y Chicote).
- **El índice:** por familia y de la A a la Z, con los otros nombres («Vuelta del tirón, mira Fugitivo»), con la ñ después de la n. Las páginas se calculan: el material inicial y después 2 por ficha, en el orden del libro, que es **por familia** (de tope, de unión, de ligadura, gazas, de acortamiento, de sujeción, amarres, decorativos y cuidado de la cuerda) y, dentro de cada una, el de `config/edicion-1.yaml`.
- **El glosario:** `config/vocabulario.txt` es el vocabulario controlado (las palabras de cuerda y sus formas) y `libro/glosario.yaml`, las 23 definiciones, propias. La prueba encontró al empezar tres palabras que las fichas usan y faltaban: coca (adujado), cuerno (vuelta de cornamusa) y mosquetón (ocho doble y mariposa alpina). Ya están. «Mena» va aunque ninguna ficha la usa, porque T11 la nombra.
- **Pruebas:** `tests/test_glosario.py` (14, sin Edge) y `tests/test_libro.py` (3, con Edge: el material inicial pasa sus comprobaciones; la revisión encuentra una letra inventada y las páginas que faltan; el texto parte palabras en español). Con las de la ficha, el sitio y el estado: 135 pasan. La suite entera, la da la gestora.
- **pikepdf** entró a `pyproject.toml`, y la cursiva, a `sitio/vendor/fuentes/` y `sitio/vendor/LEEME.txt`. Las fichas no la usan todavía. `docs/comandos.md` no menciona `libro` todavía: lo edita la gestora.

## T12: lo hecho (1 dic)

Con D3 («Quitarlos»), las Brújulas confirmadas, las listas de la Wak y quién valora (1 dic). Mientras Gabriel revisaba T11. Nada pesado: Edge por ratos.

- **Los datos van en `config/secciones.yaml`, no en las especificaciones** (pregunta 1, abajo): la Wak con U-suré (13 nudos y 4 amarres, en el orden de Gabriel) y Sênuk (la cabeza de turco, «para la pañoleta»); la Tropa con las cuatro Brújulas y el tipo de cada nudo (básico, optativo o para dominar; Bronce no los separa). Cada nudo va con su slug, y si la sección lo nombra distinto, con ese nombre: «leñador», «vuelta de escota simple», «as de guía simple». Quién valora y la leyenda, con palabras propias. Sin ✓, + ni ★.
- **`nudos/anexos.py`, `libro/anexos.html` y `libro/anexos.css`:** una página por sección, con la tabla de cada etapa y la página de cada ficha. `python -m nudos libro` arma también `build/libro/anexos.pdf`, en la misma corrida de Edge, con las mismas comprobaciones que el material inicial. Van después de las 36 fichas: la Wak en la página 78 (izquierda) y la Tropa en la 79.
- **Los términos de sección, por anexo:** el de la Wak no puede usar los de la Tropa ni los de otras secciones, y al revés (los grupos salen de los comentarios de `config/terminos_seccion.txt`). «Brújula» y «Brújulas» entran a los términos de la Tropa, para que ninguna ficha las nombre; ninguna lo hace.
- **Pruebas:** `tests/test_anexos.py` (10). Copia a mano las listas de Gabriel y las Brújulas confirmadas y las compara con el archivo; comprueba que cada nudo está en su anexo con su página y quién valora, que no van los símbolos, que cada anexo usa solo sus términos (y que sí usa los suyos), que un slug ajeno a la edición no entra y que un texto con coma sin comillas no pasa (pasó al escribirlo: «si quieres.» se perdía). `tests/test_libro.py` revisa también el PDF de los anexos. Con las de ficha, glosario, sitio y estado: 146 pasan.

### El punto de control de T12

Gabriel mira `revision/t12/anexos.pdf` (las dos páginas, también en PNG). Las preguntas, de a una:

**Pregunta 1, contestada (2 dic):** los datos, en `config/secciones.yaml` y no en cada especificación: «Sí, archivo aparte». El campo `secciones` del formato no se usa.

**Pregunta 2, contestada (2 dic):** los dos anexos, «Sí, como están». Sin cambios.

**Pregunta 3, contestada (2 dic):** «Sí, prepárala». La página 79, el anexo de la Tropa, sola en un PDF (`anexo-tropa-para-revision.pdf`, en las notas de la gestora), sacada con pikepdf de `build/libro/anexos.pdf`, con sus cinco fuentes incrustadas. Gabriel se la manda a la dirigencia; lo que respondan entra como correcciones antes de T13.

1. **Dónde van los datos de los anexos:** el plan decía un campo `secciones` en cada especificación. Pero eso cambia `nudos/spec.py`, que entra en la huella del caché, y los datos de unos 25 nudos: los 36 modelos pierden el caché y se recalculan con el motor. *Recomendación: `config/secciones.yaml`,* como está. Se lee como las listas que dio Gabriel y no toca ningún modelo ni el formato.
2. **Los dos anexos como están:** los textos de quién valora y de cada tipo, y los nombres de la sección entre paréntesis. *Recomendación: sí,* o las correcciones que vea en el papel.
3. **D7:** la dirigencia de la Tropa revisa su anexo («Solo el anexo»). *Recomendación:* mandarle la página 79 en PDF cuando Gabriel la apruebe.

### La cursiva en las fichas (1 dic)

Gabriel eligió la cursiva verdadera de Literata: «La B». Su `@font-face` va en `libro/base.css`, así que la cargan la ficha y el material inicial; el sitio y los videos no usan cursiva. La prueba nueva de `tests/test_ficha.py` arma una ficha con «También se llama» y falla si el PDF no lleva `Literata-Italic` o si lleva una letra Type3; sin la cursiva, falla.

- **Cambian 4 fichas,** las que tienen otros nombres: fugitivo, pescador, vuelta de braza y vuelta de escota. En la vuelta de escota la cursiva ocupa un poco menos de ancho y no mueve ningún renglón.
- **La comparación** no es la de `referencia` y `comparar`, que comparan `modelo.json` y las imágenes, y la cursiva solo cambia el CSS de la ficha. Es un guion liviano, solo Edge, que arma las 36 fichas antes y después y dice qué caja cambió en cada página y si cae dentro de «También se llama…». Está fuera del repositorio, en las notas de la sesión gestora (`fase6-comparar-cursiva.py`). **Corrida el 1 dic:** 32 fichas iguales píxel por píxel y 4 que cambian solo dentro de «También se llama…» (fugitivo, pescador, vuelta de braza y vuelta de escota); nada cambia fuera de esa línea. Ningún modelo se recalculó (`construir`, 0,3 s como mucho). La hoja con las cuatro, antes y después: `fase6-cursiva-cuatro-fichas.png`, en las mismas notas.

### El punto de control de T11

**Pregunta 1, contestada (2 dic):** el material inicial, «Sí, con ese cambio»: «Coca» dice «Un lazo que se forma…» y no «Un rizo…», porque rizo es el nombre de un nudo. Una prueba nueva de `tests/test_glosario.py` falla si una definición usa el nombre de un nudo de la edición; las dos que lo nombran a propósito (el prusik en «cordino» y el nudo simple en «remate») van en una lista aparte.

**Pregunta 2, contestada (2 dic):** las fichas, ordenadas por familia en el libro, como el índice: «Sí, por familia». No cambia nada.

**Pregunta 3, contestada (2 dic):** el número de página en el pie de las fichas del libro, en la esquina de afuera, sin tocar la ficha suelta: «Sí, en T13». Anotado en T13.

**Pregunta 4, contestada (2 dic):** la portada, «Imagen más grande». Va el as de guía terminado al doble de una celda: 116 × 128 mm, con la proporción y el encuadre de la ficha y sin el nombre «Firme», dibujado aparte en Blender a 300 ppp con `python -m nudos portada` (`libro.portada`, y `imprimir.dibujar_blender` acepta el tamaño; por omisión sigue siendo la celda). En la portada caben el logo, el título, la bajada y la imagen. Con una imagen provisional (la de la ficha, ampliada) se ve que cabe. **Dibujada el 2 dic** con la ventana de la gestora: 16 s con Blender, con el as de guía de hoy (el apretado, el mismo de la ficha). Espera que Gabriel la vea antes de que entre (`fase6-portada/`, en las notas de la gestora). Gabriel (2 dic): «No me gusta la portada, se ve muy generica». Cuatro bocetos armados en Edge con imágenes que ya existen (`fase6-portadas/cuatro-portadas.png`, en las notas de la gestora): 1, el campamento a sangre; 2, la cuerda enorme; 3, los colores del grupo; 4, los 36 nudos en mosaico (recomendada). Gabriel: «Me gustó la 2 pero la cuerda podría ser realista y me gusto demasiado la 3 pero las imagenes del centro se ven muy genericas» (2 dic). Segunda ronda (`fase6-portadas-2/tres-portadas.png`): A, la 2 con la cuerda de los videos; B, la 3 con ese nudo grande sobre la flor de lis (recomendada); C, la 3 con la mesa del campamento dentro de la flor de lis. En los bocetos, la cuerda es el render de la ficha teñido; la final, en Blender con el material de los videos. Gabriel sumó la D (2 dic): una cuerda que cruza de lado a lado y dibuja en línea continua los distintivos de Manada, Tropa, Wak y Comunidad. Están en el kit de marca de la AGSCR (`A:\Scouts\06 Identidad\Kit de Marca\Stickers`, `*-ICONO-1.png`: ya son de una sola línea); son entrada y no entran al repositorio. La Guía de Uso de Marca no prohíbe redibujar los distintivos de sección; dice que son «para uso interno de todos nuestros grupos» (p. 34) y que, si se usan en insignias, «deben ir en los colores respectivos» (p. 20). Las prohibiciones (no rotar, no teñir, no desarmar, no cambiar la letra) son del emblema nacional (p. 14). La hoja de las cuatro: `fase6-portadas-2/cuatro-portadas.png`. Gabriel se inclina por la D (2 dic), con una cuerda más delgada y de otro color si hace falta, y una referencia de letras de cuerda (`entradas/_portada/`, solo de estilo). Tercera ronda (`fase6-portadas-3/tres-portadas-d.png`): D1, cuerda torcida natural; D2, cuatro tramos del color de cada sección atados con nudos chicos (recomendada); D3, también el título de cuerda. Los bocetos dibujan la cuerda en Python por la línea central de los íconos del kit; la final, en Blender, con una cuerda torcida barrida por ese camino. Gabriel eligió la D2: «Me gustó demasiado la D2, solo que creo que se puede hacer que se vea mucho mejor, no?» (2 dic).

**La D2 de verdad (`nudos/portada.py` y `render/blender/portada.py`, `python -m nudos portada [--prueba]`):**
- Cada distintivo, del ícono del kit (leído de `NUDOS_KIT_MARCA`, fuera del repositorio), adelgazado a su línea central y partido en trazos que siguen derecho en cada cruce. La cuerda principal recorre el trazo más largo; los demás son pedazos de la misma cuerda con la punta metida bajo la línea contra la que terminan (las T del dibujo).
- Los cuatro tramos, cada uno del color de su sección, atados con el rizo apretado del libro (`specs/rizo.yaml`): compacto (unos 4 diámetros) y en dos colores, como se enseña.
- En cada cruce, una cuerda pasa por encima de la otra, con el aire justo para no tocarla; las uniones van por debajo del dibujo.
- La cuerda: tres cabos torcidos alrededor del eje, cada uno con siete hebras torcidas al revés, en geometría (nada pintado). Las puntas sueltas se destuercen y se abren en hebras.
- Blender: Cycles, la mesa solo recibe sombras (el PNG sale transparente, para ponerlo sobre el azul), cámara ortográfica desde arriba, la luz de las fichas un poco más rasante.
- La prueba chica: un recorte de 46 × 54 mm (543 × 638 px a 300 ppp) con la parte baja de la Manada, sus cruces y el primer rizo. Preparar la malla tarda 4 s (480 mil vértices); falta la ventana de la tarjeta.
- Falta, para la portada entera: en la Tropa y el Wak la cuerda entra y sale por puntas que quedan adentro del dibujo, y la unión lo cruza por debajo; se puede hacer que vuelva doblada junto a la línea.
- Pruebas: `tests/test_portada.py` (10, sin Blender).
- **La prueba chica (2 dic):** 10 s en total. Gabriel: «Sí, la entera».
- **La portada entera (2 dic):** con dos arreglos. Las puntas metidas llegan hasta el eje de la línea contra la que terminan. La cuerda principal de cada distintivo es el trazo que llega más cerca de las esquinas de abajo, y si sus puntas quedan adentro, la cuerda vuelve doblada junto a la línea; si el doblez fuera largo (más de un 20 % del trazo), la unión llega a la punta por debajo del dibujo, como el tallo del Wak. La franja: 205 × 82 mm, 2420 × 968 px a 300 ppp, 1,65 millones de vértices; 28 s en total con Blender. La portada de `libro/inicio.html` pasa a la D2 (el azul, la flor de lis detrás recortada, el título amarillo, la cuerda en su región y la banda verde); la imagen del as de guía al doble de una celda ya no se usa y su código salió.
- **Las puntas, escondidas (2 dic):** Gabriel vio en la Tropa una punta abierta en medio del dibujo: «En este parece que la cuerda se reventó o algo, es al propio?». Dentro de los distintivos ya no se deshilacha ninguna punta: un pedazo con sus dos puntas juntas se cierra en un lazo (el dedo de la Tropa), y si no, cada punta se mete hasta justo antes del eje de la línea más cercana (también la «S» de la Manada). Solo se abren las colas de los rizos y el final de la cuerda; una prueba lo vigila. Blender, 19 s.
- **Integrar la cuerda (2 dic):** Gabriel: «también resalta mucho la cuerda, se puede integrar un poco más con la portada?». Tres variantes armadas en Python sobre el PNG de la cuerda, sin Blender (`fase6-portada-integrar/integrar-cuerda.png`, en las notas de la gestora): A, colores más apagados hacia el azul y sombra más ancha; B, la luz del lugar, un tinte del azul del fondo y menos contraste en los cabos (recomendada); C, más chica y más abajo, detrás de la flor de lis. Gabriel: «La B, la luz» (2 dic). Hecha en Blender (`AMBIENTE` en `nudos/portada.py`): la mesa, que solo recibe sombras, tiene el azul de la portada y lo devuelve a la cuerda; el cielo se tiñe de ese azul y la clave baja frente al relleno, para que los cabos tengan menos contraste. Dos pruebas chicas de 7 s para afinarla contra el boceto y la franja entera en 16 s. Vista junto a la del boceto, Gabriel: «Me gusta más como se ve en el boceto» (2 dic). La final es la del boceto: Blender vuelve a la luz de siempre (la luz azul salió) y `python -m nudos portada` le pone después la luz del lugar en Python, como un paso del código (`portada.luz_del_lugar`, a 300 ppp, con sus medidas en mm): `portada-render.png` es el render y `portada-cuerda.png`, la final. Comparada con el boceto a 150 ppp: diferencia media de 1,4 sobre 255 (`fase6-portada-d2/boceto-y-final.png`). Blender, 28 s. Ni `imprimir.py` ni `blender.py` entran en los cierres del atado ni de los modelos.

Para pasarlo, Gabriel mira `revision/t11/inicio.pdf` (las 5 páginas, también en PNG). En el «Cómo leer» y la portada van las imágenes del as de guía del 25 nov que había en `build/`; en el libro de verdad van las de ese momento. Las preguntas, de a una:

1. **El material inicial como está:** las 5 páginas, el texto de la seguridad, las llamadas y el glosario. *Recomendación: sí,* o las correcciones que vea en el papel.
2. **El orden de las fichas, por familia** (arriba). *Recomendación: sí.* Es el índice por familia que pide T11, y empieza por los nudos más sencillos.
3. **El número de página en las fichas:** el índice dice en qué página está cada nudo, pero las fichas no llevan número de página: su pie dice «1 de 2» y «2 de 2». *Recomendación:* en el libro, el pie de cada ficha lleva el número de página en la esquina de afuera, lejos del resorte; la ficha suelta queda como está. Se programa en T13, al juntar las fichas.
4. **La portada:** el logo, el título, «36 nudos, paso a paso…» y el as de guía terminado en el tamaño de una celda, porque la imagen está a 300 ppp en ese tamaño. *Recomendación: así para la edición 1;* una imagen más grande pediría dibujarla aparte en Blender.

## La búsqueda de librerías y la propuesta (1 dic)

Antes de empezar T11, como pidió Gabriel el 1 dic. No se bajó ni se instaló nada. Versiones y licencias, vistas en PyPI, npm o la página de cada una el 1 dic. Las pruebas, solo con lo instalado (Edge 158, Playwright 1.65, Pillow 13 con littlecms 2.19, segno 1.6.6); los guiones quedaron fuera del repositorio, en el scratchpad de la sesión.

### Cómo se arma hoy

- Cada ficha es un pliego fijo de 2 páginas carta: `nudos/ficha.py` llena `libro/ficha.html` y `libro/ficha.css`, Edge la abre con Playwright, comprueba que nada se desborde y la imprime con `page.pdf`. El QR sale vectorial con segno.
- El PDF de Edge (Skia, m158) lleva las fuentes incrustadas y las 11 imágenes en sRGB con su perfil (`/ICCBased`, ninguna `/DeviceRGB`). No lleva etiquetas de accesibilidad, marcadores ni cajas de corte. La ficha del as de guía pesa 3,4 MB: el libro, unos 125 MB.
- `python -m nudos libro` todavía no existe.

### Lo medido con lo instalado

| Prueba | Resultado |
|---|---|
| **Partición de palabras en español** con `hyphens: auto` y `lang="es"` | Edge sin interfaz, con el perfil vacío de Playwright, **no parte** (13 líneas igual). Con el diccionario que Edge ya bajó solo al perfil de Gabriel (`%LOCALAPPDATA%\Microsoft\Edge\User Data\hyphen-data\120.0.6050.0\hyph-es.hyb`, la carpeta entera 1,8 MB) copiado a un perfil propio, **sí parte**, y bien: «perpen-dicularmente», «ex-traordinariamente», «particio-narse». Una columna de 32 mm justificada baja de 13 a 12 líneas y los ríos blancos desaparecen. |
| **PDF etiquetado y con marcadores** (`page.pdf(tagged=True, outline=True)`, desde Playwright 1.42) | Con Edge 158 salen `/StructTreeRoot`, `/MarkInfo`, `/Lang`, las etiquetas `H1`, `H2` y `P`, y los marcadores (`/Outlines`) desde los títulos. Gratis, sin nada nuevo. |
| **Cajas de página CSS** (`@page { @top-center {…} }`) | Edge 158 las acepta. `target-counter()` lo acepta `CSS.supports`, pero no comprobé que imprima el número: no hace falta (abajo). |
| **La cursiva** de «También se llama…» | El libro carga Literata solo en 400 y 600 normales: la cursiva es **inventada por el navegador** (inclinada a la fuerza), no la de Literata. |
| **Prueba de color en CMYK** (mejora 14) con littlecms de Pillow y el perfil SWOP que trae Windows (`RSWOP.icm`, no es el de la imprenta) | Funciona sin red. En las imágenes del as de guía, la diferencia mediana es ΔE 1 a 2; el 1 % peor (las sombras más oscuras y el ámbar más saturado) llega a ΔE 24 a 29. El ámbar `#d1801a` cambia ΔE 10 y la tinta `#16202f` ΔE 14. Con el perfil de la imprenta los números serán otros: es D8. |

### Qué recomiendo usar

- **Seguir con Edge y Playwright** (decisión de arquitectura 6). Las fichas son pliegos fijos y ya se comprueban con Edge; el material inicial y los anexos son pocas páginas. Como cada ficha mide exactamente 2 páginas, los números de página del índice se **calculan en Python** (portada + material inicial + 2 por ficha, en el orden de la edición) y una prueba compara la cuenta con las páginas del PDF. No hace falta un paginador.
- **Imprimir con `tagged=True` y `outline=True`:** el PDF sale accesible y con marcadores por nudo, sin bajar nada. Va también en las fichas sueltas (no cambia un píxel).
- **pikepdf 10.18.3** (MPL-2.0, 3,9 MB la rueda de Windows para Python 3.12/3.13, PyPI; ya aprobada como la mejora 14, falta pedir la descarga): unir el libro si se imprime por partes, poner título, idioma y metadatos, las etiquetas de página (la portada sin número), y después, con D8, las cajas de corte (`TrimBox`, `BleedBox`) y el `OutputIntent` con el perfil de la imprenta. Las pruebas la usan para revisar el PDF: que todas las fuentes estén incrustadas y sean las del libro (ninguna de Windows), que las imágenes estén a 300 ppp, que tenga etiquetas, idioma y un marcador por nudo.
- **La partición de palabras de Edge**, con su propio diccionario: `python -m nudos libro` copia `hyph-es.hyb` del perfil de Edge a un perfil temporal y abre Edge con él (`launch_persistent_context`, sin `--disable-component-update`). No se baja nada ni entra a git. Solo en el texto corrido (material inicial y anexos); las fichas, como están (pregunta 3). Si Edge cambia el diccionario, `python -m nudos libro` avisa.
- **littlecms de Pillow** para la prueba de color en CMYK (mejora 14), ya instalada. Con el perfil que dé la imprenta (D8).
- **segno 1.6.6** (BSD, marzo de 2025) para los QR: sigue siendo la última. Nada que cambiar.
- **Literata cursiva 400** de Fontsource (`@fontsource/literata`, OFL, la misma fuente de las otras cuatro caras; un archivo `literata-latin-400-italic.woff2` de decenas de KB) para que la cursiva sea la verdadera. Cambia un renglón de cada ficha que tenga «También se llama»: se aprueba viendo el antes y el después.
- **Sin librerías para el glosario y el índice:** son unas decenas de términos y 36 nudos. El glosario va en `libro/glosario.yaml` con las formas de cada término (gaza, gazas; cote, cotes); el índice se ordena en Python con la ñ después de la n. PyICU o un lematizador como Snowball pesan más de lo que ahorran y lematizan de más.
- **Los símbolos ✓, + y ★ del anexo de la Tropa, dibujados en SVG** en la plantilla, no como letras: Literata no los tiene y Edge metería una fuente de Windows.

### Qué no recomiendo y por qué

| Herramienta | Versión y licencia | Por qué no |
|---|---|---|
| **Paged.js** | 0.4.3, MIT (npm; la última es de 2023 y su mantenimiento figura inactivo) | Resuelve paginar texto que corre (encabezados, notas, `target-counter`). Aquí las páginas son fijas y Edge ya tiene las cajas de página. Agrega un paso que puede romper el desborde que hoy se comprueba. |
| **WeasyPrint** | 70.0, BSD (PyPI, 8 sep 2026) | Es la única que hace PDF/X-1a, X-3, X-4 y CMYK de verdad (desde la v67) y PDF/UA. Pero en Windows pide Pango por MSYS2 (o su ejecutable, que los antivirus marcan como virus, según su propia página), su motor de rejilla CSS no es el de Edge, y las 36 fichas habría que volver a cuadrarlas. **Queda como plan B de T13** si la imprenta exige PDF/X-1a en CMYK (D8). |
| **Typst** | 0.15.1 (17 jul 2026), Apache-2.0 | Muy bueno (PDF/A, PDF/UA-1, partición en español), pero no usa HTML ni CSS: habría que reescribir la ficha y su comprobación, y no hace PDF/X. |
| **Vivliostyle** | CLI 10.5.0, AGPL-3.0 | La licencia AGPL no entra. |
| **Prince** | 495 USD por computadora, licencia privativa | Cuesta y es privativo; no resuelve nada que Edge no haga aquí. |
| **Pyphen** | 0.19.0 (30 nov 2026), GPL-2+ o LGPL-2.1+ o MPL-1.1 | Partiría las palabras metiendo guiones invisibles en el HTML. El diccionario de Edge ya está en la máquina y parte bien; Pyphen queda solo si el de Edge dejara de estar. |
| **pypdf** | 7.2.0, BSD-3 | Hace lo mismo que pikepdf para esto, y pikepdf ya está aprobada. |
| **veraPDF** | sin versión en su página; pide Java, que no está | Valida PDF/A y PDF/UA, pero no PDF/X. Java pesa cientos de MB para una revisión por edición. Las pruebas propias con pikepdf cubren lo que importa aquí; si Gabriel quiere una revisión externa, PAC (gratis para Windows, privativo) se usa una vez a mano. |
| **Ghostscript** para pasar el PDF a CMYK | AGPL-3.0 | La licencia no entra en lo que se reparte. Si la imprenta pide CMYK, WeasyPrint o la imprenta misma. |

### Qué habría que bajar (cada descarga la pide la gestora)

| Qué | Tamaño | Licencia | De dónde |
|---|---|---|---|
| pikepdf 10.18.3 | 3,9 MB | MPL-2.0 | PyPI, al venv (`pip install pikepdf`) |
| Literata cursiva 400, subconjunto latino | decenas de KB | OFL-1.1 | npm `@fontsource/literata`, como las otras cuatro caras, a `sitio/vendor/fuentes/` |

El diccionario de partición ya está en la máquina (lo bajó Edge). Los perfiles de la imprenta llegan con D8.

### El plan de T11 con esto

1. **`nudos/libro.py` y `python -m nudos libro`:** arma `build/libro/libro.html` con el material inicial y, en T13, las fichas en el orden de `config/edicion-1.yaml`; una sola corrida de Edge con `tagged` y `outline`, la comprobación de desbordes de `ficha.py` en cada página, y la cuenta de páginas contra el índice. Reutiliza `rellenar`, `chrome()` y la comprobación de términos de sección (que ahora mira todo menos los anexos).
2. **`libro/inicio.html` y un `libro/base.css`** con las variables y las fuentes que hoy están en `ficha.css`, para que el material inicial y las fichas compartan la misma tipografía. Las páginas: portada (logo, nombre del libro y del grupo, edición), «Cómo leer una ficha» (la primera página de una ficha real en pequeño, con llamadas numeradas a cada parte), seguridad (D1 entera, con el 9-1-1, que solo va aquí), glosario e índice por familia y alfabético, con los otros nombres de cada nudo.
3. **`libro/glosario.yaml`:** cada término con su definición propia, sus formas y, si lo tiene, el nombre que lleva en las imágenes (Firme, Chicote, Gaza). Es el vocabulario controlado.
4. **`tests/test_glosario.py`:** lee el texto de las 36 especificaciones (usos, materiales, pasos, error, verificación, precauciones, alternativas, seguridad) y los nombres de las cuerdas, y comprueba que cada término del vocabulario que aparece tiene su entrada, que ninguna entrada sobra, y que los nombres de las imágenes están todos. También, con pikepdf, lo del PDF de arriba.
5. **El tiempo de máquina:** Edge sin interfaz y sin Blender; las fichas, con las imágenes que haya en `build/`. Nada pesado.

### El plan de T12 con esto

1. ~~**`secciones` en la especificación**~~ No se usa: los datos van en `config/secciones.yaml` («Sí, archivo aparte», 2 dic).
2. **`nudos/anexos.py` y `libro/anexos.html`:** un anexo de la Wak (U-suré y Sênuk) y uno de la Tropa (con la leyenda de D3), cada uno con su lista, la página de la ficha y quién lo valora. Los símbolos, en SVG.
3. **`tests/test_anexos.py`:** cada nudo de cada lista está en su anexo; los términos de sección aparecen solo en las páginas de los anexos (la prueba de `config/terminos_seccion.txt`, por página).

### Las preguntas para Gabriel, de a una

1. **Las herramientas:** seguir con Edge y Playwright, más pikepdf, el PDF etiquetado con marcadores y la partición de Edge, sin Paged.js, WeasyPrint ni Typst. *Recomendación: sí.* Es lo que dice la decisión de arquitectura 6, no cambia ninguna ficha aprobada, y WeasyPrint queda de plan B para la imprenta (D8).
2. **Las dos descargas:** pikepdf (3,9 MB, MPL-2.0, ya aprobada como la mejora 14) y la cursiva de Literata (decenas de KB, OFL). *Recomendación: sí a las dos;* la cursiva se aprueba después viendo el antes y el después de una ficha, como el filtro 1 sin cambio de cruces (29 nov).
3. **La partición de palabras:** solo en el material inicial y los anexos, no en las fichas. *Recomendación: solo ahí.* Las fichas están aprobadas y justas («las fichas están justas», `ficha.css`); partir palabras movería renglones en las 36.
4. **D3, antes de T12:** qué significan ✓, + y ★ en las páginas de la Tropa, si son material oficial de la AGSCR, y de dónde salen las listas de la Wak (U-suré y Sênuk) y de la Tropa con quién valora cada nudo. *Recomendación:* si son oficiales, el anexo usa los mismos símbolos con una leyenda escrita por nosotros; si no lo son o no se sabe, el anexo dice lo mismo con palabras propias y sin los símbolos, porque las fuentes son entrada, nunca contenido.
5. **D7:** si la dirigencia de la Tropa revisa su anexo y ayuda a conseguir probadores. *Recomendación: sí a revisar el anexo,* que es suyo; de los probadores, solo rol y código.

D8 (la imprenta) sigue para T13: con el perfil y el formato que pidan, se decide entre el PDF en sRGB con `OutputIntent` (lo que sale hoy, cerca de PDF/X-4) y el plan B de WeasyPrint.
