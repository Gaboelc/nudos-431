# El atado de los 33

## Objetivo

Que los 33 nudos que no son pilotos se aten con el motor de `main`, sin fallas, antes de que T19 los dibuje. Gabriel (6 dic), a «¿Abro ya una sesión para arreglar el atado de los 33, sin esperar los lugares?»: «Sí, ábrela». Solo el atado: el resto de T19 sigue esperando a los lugares («Esperar», 3 dic).

## Estado

Abierta el 6 dic. El atado de diagnóstico lo corrió Gabriel del 5 dic 20:15 al 6 dic 01:11 con `main` en 6418fe5 (huella del atado 7e5c9c06cc8bb734): solo 2 de 33 atan sin fallas. La tabla por grupos está en `tasks/t/t19.md` («El atado de los 33»), y cada registro en `D:/nudos/atar-33/<nudo>.log`, con `resumen.txt`.

## Lo que va (sesión del 6 dic, rama `claude/atado-33-b2f9cc`)

Las causas que se encontraron, en `nudos/animar.py`, todas en caminos que los pilotos no usan (sus poses son las mismas bit a bit y sus pasos no van por el aire):

- **El aire pedía más cuerda de la que hay** (`_al_alcance`): al salir, la mano corría la punta por la cola acostada y la llevaba hacia fuera; con la cola recta pedía hasta un 15 % más de cuerda y la cuerda se estiraba un 2 %. Le pasaba a casi todos los pasos «punta» sin cinta. Arregla el tensor ajustable.
- **El barrido hacía nacer un par imposible** (`_par_imposible`): en el ocho, el simple y la margarita, la cola que gira hacía nacer juntos dos cruces, uno encima y otro debajo; el motor no la deja atravesarse y el cruce quedaba al revés. Esos pasos van ahora por el aire.
- **La punta entraba encima del cruce** (`_entrada`, `ENTRADA_JUSTA`): si el primer cruce nuevo está cerca de donde el paso se separa del anterior, la punta entraba 0,26 d antes de él, bajando del aire. Arregla el simple.
- **La cola de más pasaba bajo el poste** (`_cola` con el anfitrión): en el paso 1 del ballestrinque, el constrictor, la presilla de alondra, la media llave y la liberación rápida, la cola iba derecho bajo el poste y la primera vuelta quedaba enredada en él. Ahora vuelve hacia quien ata. Arregla el ballestrinque.
- Las fallas de dmin y de «dos tramos pasan» eran todas del acercamiento final (`acercar`): la consecuencia de terminar lejos de la pose, no otra causa.

Atan sin fallas con la rama (corridas `r7` y `r8`, 7 dic): tensor ajustable, ocho, simple, ballestrinque, media llave y dos cotes, presilla de alondra y liberación rápida (más el amarre redondo y el trípode, que ya ataban). Ningún paso que ataba en `main` falla con la rama: `D:/nudos/atar-33/sesion/comparar_pasos.py` lo compara con el diagnóstico (los registros, en `D:/nudos/atar-33/sesion/r1` a `r6`).

Dos ajustes más, después de la primera tanda:

- **La cola va bajo el poste si el paso siguiente empieza por debajo** (`_primero_debajo`): la presilla, la media llave y la liberación rápida pasan el chicote primero por debajo del poste, y la cola del paso anterior va por debajo, como en `main`. El ballestrinque y el constrictor empiezan por encima, y la cola vuelve hacia quien ata. No hizo falta una bolsa nueva para el lazo.
- **El aire solo frena con la cola tirante**: con holgura, la cuerda guiada la da (el ballestrinque pide hasta un 20 % de más y ata). Frenando siempre, el paso 3 del tensor, que ataba en `main`, se enredaba; con un límite más ancho para todos (1,02), los pasos con la cola tirante volvían a estirarse.

Y tres más, el 7 dic (corridas `r7` y `r8`):

- **Asentar de más** (`ASENTAR_MAS`): si al terminar de asentarse la cuerda queda a más de 0,3 d de la pose, sigue asentándose 0,6 s con RESORTE_FIN. En el paso 4 de la liberación rápida, la cuerda suelta que se corrió mientras pasaba la punta terminaba a 0,35 d. Solo se repite cuando el paso ya iba a fallar.
- **La punta entra antes de pasar bajo el poste** (`_entrada`, `_debajo`): si el camino de B pasa bajo el anfitrión antes de la entrada, la punta entra ENTRADA_JUSTA antes de ahí. Por el aire pasaba sobre el poste y la cuerda le daba la vuelta por arriba (pasos 4 y 5 de la presilla de alondra). Si la cuerda de A ya pasa primero por debajo, no se adelanta: adelantándola siempre, el paso 2 de la media llave y de la liberación, que ya ataban, volvían a fallar (`r7`).
- Las poses de los tres pilotos siguen idénticas bit a bit con el límite del aire en 1,02 (40 arreglos comparados con `main`). La huella del atado cambia con cualquier cambio de `animar.py`: antes de integrar hay que comprobar las piezas de `D:/nudos/cuadros` y volver a sellar.

| Nudo | En `main` fallan | Con la rama fallan | Qué pasa |
|---|---|---|---|
| constrictor | 2, 5 | 5 | el 5 deja un cruce al revés |
| vuelta de cornamusa | 2, 3, 4, 6 | 3 | el 3 se estira un 3 % al tirar, alrededor del cuerno |
| fugitivo | 2, 3, 4 | 2, 3, 4 | el 3 («firme») tiene el par imposible de la margarita |
| tensor | 2, 4, 5, 6 | 2, 4, 5 | terminan lejos de la pose (2,2 a 9,5 d); sin mirar a fondo |
| margarita | 4, 6 | 4, 6 | enhebrar un seno |
| ocho doble | 2, 3, 4 | 2, 3, 4 | enhebrar un seno |

**Los pasos con poste (resuelto, 7 dic):** el paso 2 de la presilla, la media llave y la liberación ataba mal porque la cola del paso 1 iba por el lado contrario al que empieza el paso 2 (ver arriba).

- **El lazo con el poste** (probado, no hizo falta): en el paso 2 de la presilla, `_inflar` tendría que estirar 1,3 d hasta 45 d, y la bolsa sale pegada al nudo y bajo el poste.
- **El paso 5 del constrictor:** el cruce nuevo queda 1,8 d después de la entrada y la punta tiene que pasar bajo dos tramos que van sobre el poste; al terminar se corre todo lo que ya estaba alrededor del poste (σ 25 a 59, 2,3 d). Sin mirar a fondo.
- **El paso 3 de la cornamusa:** al final de «tirar», el tramo que acaba de pasar el cuerno (σ 39 a 49) se estira hasta un 9 % en unos 60 cuadros, y al asentar vuelve a su largo y a la pose (0,03 d). Parece el roce alrededor del cuerno contra los resortes que llevan la cuerda por el camino, o la pierna que vuelve a su lugar cuando faltan FLOJO d.

**Enhebrar un seno (esbozo, sin código).** Son dos casos:
- En el ocho doble se ata con la cuerda doble: lo que se mueve y se enhebra es el seno, no la punta. Hoy `alinear` lo ve como un paso «firme» y mueve cada nodo en línea recta; la cuerda doble se cruza consigo misma por todos lados (decenas de pistas de cruces que nacen y mueren). Haría falta un modo «seno»: la mano en la punta del seno, que hace lo que hoy hace la punta en `_tramo_largo_punta` (el aire, la entrada, el camino de B), y las dos patas siguiéndola juntas, como una cuerda doble.
- En la margarita (pasos 4 y 6) y el fugitivo (paso 3), una vuelta pasa por encima de la punta de un seno: un lado de la vuelta va sobre las dos patas y el otro, debajo. Mezclando en línea recta, la vuelta cruza el seno de costado. Lo correcto: la vuelta se lleva primero más allá de la punta del seno y después se desliza sobre ella, para que los cruces nazcan en la punta del seno, primero de un lado y después del otro.
Gabriel aprobó el esbozo (7 dic, «Sí, muéstrame la previa»). Se está escribiendo, todavía fuera de `animar.py`: la guía del ocho doble ya sale limpia en los pasos 2 y 3 (sin probar con el motor); en el 4 la gaza abierta y el cambio del aire a enhebrar todavía se enciman. La vuelta sobre el seno de la margarita, sin código. Cuando aten, una previa corta de esos dos pasos para Gabriel (Blender, con la ventana de la gestora), y no se sigue puliendo hasta que la vea.

Lo que se vio de los que faltan:

- Margarita, ocho doble y fugitivo (paso 3): en los pasos «firme», la guía mueve cada nodo en línea recta, y un seno que debería enhebrarse por una vuelta la cruza de costado (el mismo par imposible del barrido). Haría falta un modo nuevo: enhebrar un seno.
- Margarita: el paso 4 pasa la vuelta por el seno (no es la punta la que se enhebra), y por el aire se enreda; el 6 (modo «firme») deja dos cruces al revés.
- Errores de especificación, «no cabe»: la punta de la ficha queda pegada (vista desde arriba) a otro tramo. En la vuelta de braza, la eslinga de barril y el ballestrinque doble la punta está alta, sobre un anfitrión; en el rizo y el nudo aguja, dentro de un seno o de la aduja.
- Errores de especificación, «agrega menos cuerda» (adujado, puño de mono, refuerzo de cabo): son plantillas con un paso que mueve cuerda que ya está (pasar el seno por encima de la punta, apretar, tirar), y `poses_plantilla` solo sabe de pasos que agregan cuerda.

## Para la próxima sesión

Orden que recomendó la gestora, de lo más barato a lo más caro:

1. El tensor ajustable: una sola falla, el largo de la cuerda en el paso 2 (de 0,9990 a 1,0127 del nominal; el máximo es ±0,5 %).
2. Los otros 12 que atan con fallas (ballestrinque, constrictor, fugitivo, margarita, media llave y dos cotes, liberación rápida, ocho doble, ocho, presilla de alondra, simple, tensor, vuelta de cornamusa). Las fallas se parecen en todos: dos tramos pasan a menos de dmin entre un cuadro y el siguiente, un par queda a menos de dmin y el largo se sale del ±0,5 %; el liberación rápida y el tensor, además, terminan lejos de la pose. Buscar primero si es una sola causa en el motor antes de tocar nudo por nudo.
3. Los errores de la especificación:
   - la cuerda de más no cabe acostada después de la punta ni en una bolsa: ballestrinque doble, eslinga de barril, nudo aguja, rizo y vuelta de braza;
   - un paso agrega menos cuerda que la cola en la mano y la unión: adujado (paso 6), puño de mono (paso 6) y refuerzo de cabo (paso 3).
4. El motor no pudo seguir la guía en el cuadro 1 (PSD): amarre diagonal, pescador, pescador doble y vuelta de escota.
5. Un cruce al revés en los dos pasos (atarlo pide que la cuerda se atraviese): as de guía español, mariposa alpina, prusik, arnés de hombre y silla de bombero. Un cruce al revés en todos los pasos no lo detecta ninguna prueba (CLAUDE.md, «Cruces»): antes de cambiar una etiqueta, se le pide a la gestora que se lo pregunte a Gabriel, con una imagen del cruce, para que lo ate con cuerda real.

La cabeza de turco queda fuera: su último paso es un anillo y espera a T8.

## Qué falta

- [ ] Los 32 nudos (sin la cabeza de turco) atan con `prueba-atar <nudo> --sin-video` sin fallas.
- [ ] `referencia` y `comparar`: un cambio del motor no mueve los nudos hechos (los tres pilotos y el amarre redondo y el trípode, que hoy atan bien). Si cambia la huella del atado de los pilotos, se le avisa a la gestora antes de integrar: las piezas de `D:/nudos/cuadros` dejarían de servir.
- [ ] La suite entera, sola, con la ventana que dé la gestora.
- [ ] La mariposa alpina, la margarita y el puño de mono quedan firmes al atarlos, no flojos (Gabriel, 7 dic, al ver las copias de main en la página de los árboles). El puño lleva el núcleo de cuerda del 16 nov (un nudo en el centro que no se muestra al atar, sin piedra; Gabriel, 7 dic: «Núcleo de cuerda») y tiene que verse lleno y firme por dentro, no hueco.

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`. Un nudo por corrida mientras se itera.
- `D:/nudos/atar-33/correr.ps1`: los 33 uno por uno (unas 5 h); solo con la ventana de la gestora.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- La máquina: una corrida pesada en el procesador a la vez. Librerías usa la tarjeta (Blender) para los lugares; puede correr a la vez que el motor. La suite entera y `referencia` van solas.
