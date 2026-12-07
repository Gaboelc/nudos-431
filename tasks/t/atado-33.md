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

Atan sin fallas con la rama: tensor ajustable, ocho, simple y ballestrinque (más el amarre redondo y el trípode, que ya ataban). Los registros, en `D:/nudos/atar-33/sesion/` (`r1` a `r3`, con `resumen.txt`).

Con la rama (corrida `r3`, 6 dic), paso por paso:

| Nudo | Pasos que fallan | Qué pasa |
|---|---|---|
| constrictor | 5 | el 2 ya ata; el 5 deja un cruce al revés |
| presilla de alondra | 2, 4, 5 | el 2 empeoró con la cola nueva (ver abajo) |
| media llave y dos cotes | 2 | el 3 y el 5 ya atan |
| liberación rápida | 2 (y el 4 a 0,35 d) | como la presilla |
| vuelta de cornamusa | 3, 6 | el 2 y el 4 ya atan; el 3 se estira un 3 % al tirar, alrededor del cuerno |
| fugitivo | 2, 3, 4 | el 3 («firme») tiene el mismo par imposible que la margarita |
| tensor | varios | sin mirar todavía |

**Lo que sigue sin resolver en los pasos con poste:** en el paso 2, la mano trae de vuelta una cola de 40 d sin guía (con un anfitrión no se usa el lazo, que la guarda en una bolsa). La cuerda suelta se abre en un arco y barre sobre el firme, sobre la mesa, y termina en una coca que se estira al tirar. Con la cola bajo el poste (antes) la presilla ataba el paso 2; con la cola que vuelve hacia quien ata, no. Cambiar cómo sale o cómo llega el aire no lo arregla (probado). Lo que haría falta: que el lazo sepa del anfitrión, o guiar la cuerda suelta mientras vuelve.

- **El lazo no sirve tal cual con el poste** (probado): en el paso 2 de la presilla, la entrada queda a 1,3 d de donde se separa el paso, y `_inflar` tendría que estirar ese 1,3 d hasta 45 d. Sale con un radio de 0,32 d, pegada al nudo y bajo el poste. Haría falta otra bolsa para A': la cola doblada en horquilla sobre la mesa, frente al poste, con la punta en la entrada, y después la cinta de A' a B, como en el lazo.
- **El paso 5 del constrictor:** el cruce nuevo queda 1,8 d después de la entrada y la punta tiene que pasar bajo dos tramos que van sobre el poste; al terminar se corre todo lo que ya estaba alrededor del poste (σ 25 a 59, 2,3 d). Sin mirar a fondo.
- **El paso 3 de la cornamusa:** al final de «tirar», el tramo que acaba de pasar el cuerno (σ 39 a 49) se estira hasta un 9 % en unos 60 cuadros, y al asentar vuelve a su largo y a la pose (0,03 d). Parece el roce alrededor del cuerno contra los resortes que llevan la cuerda por el camino, o la pierna que vuelve a su lugar cuando faltan FLOJO d.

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

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`. Un nudo por corrida mientras se itera.
- `D:/nudos/atar-33/correr.ps1`: los 33 uno por uno (unas 5 h); solo con la ventana de la gestora.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- La máquina: una corrida pesada en el procesador a la vez. Librerías usa la tarjeta (Blender) para los lugares; puede correr a la vez que el motor. La suite entera y `referencia` van solas.
