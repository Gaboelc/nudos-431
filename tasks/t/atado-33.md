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
| vuelta de cornamusa | 2, 3, 4, 6 | — | el 3 ata repitiendo el final de tirar más lento (`TIRAR_LENTO`) |
| fugitivo | 2, 3, 4 | 4 | el 2 ata asentándose en dos tandas; el 3, con el seno que sube por el poste (previa aprobada); el 4 deja los cruces 3 y 4 al revés |
| tensor | 2, 4, 5, 6 | 2, 4, 5 | el 2 enhebra el lazo por el aire y la cuerda suelta le cae encima (hace falta un movimiento nuevo); el 4 y el 5 terminan lejos de la pose (9,5 y 5,2 d), sin mirar a fondo |
| margarita | 4, 6 | — | atan con la vuelta sobre el seno (previa aprobada) |
| ocho doble | 2, 3, 4 | 4 | el 4 aprieta el nudo mientras pasa el seno |

**Los pasos con poste (resuelto, 7 dic):** el paso 2 de la presilla, la media llave y la liberación ataba mal porque la cola del paso 1 iba por el lado contrario al que empieza el paso 2 (ver arriba).

- **El lazo con el poste** (probado, no hizo falta): en el paso 2 de la presilla, `_inflar` tendría que estirar 1,3 d hasta 45 d, y la bolsa sale pegada al nudo y bajo el poste.
- **El paso 5 del constrictor** (8 dic, 4 min por corrida): la punta pasa bajo la diagonal, pero sobre la primera vuelta (el cruce con el nodo 136 no se forma) y la corre de lado 2,3 d. La guía levanta bien la vuelta (r 4,7) para que la punta pase por debajo, pero en el motor la vuelta, apretada alrededor del palo delgado, solo sube a r 2,5–2,75, y la punta llega a r 2,5–3,0: pasa encima. Probado darle resorte 4 veces más firme a lo que la guía levanta sobre el poste (`D:/nudos/atar-33/sesion/levanta_k.patch`, sin commit): sube a r 3,0 y nada más (además `_aflojar` deja esos resortes en 0,004–20); sigue igual. Es lo mismo que en el paso 4 del fugitivo: despegar del palo una cuerda apretada para que otra pase por debajo, y haría falta que la mano la levante dándole cuerda de los lados.
- **El paso 2 del tensor** (8 dic, 48 min por corrida: se estira 1,0094 y se repite lento): queda a 2,10 d con la secuencia 1O 2O 3U 1U 2U 3O en vez de 1O 1U. El paso es «punta» con poste (o = 0, la ficha empieza en el nodo 0), así que la mano lleva el chicote por el aire hasta el lazo y lo enhebra por todo el camino nuevo: la punta recorre unos 145 d, y toda la cuerda que todavía no pasa (el seno de A, suelta) da vueltas grandes hasta la entrada y cae sobre el lazo. Al final, la cuerda que sube a la derecha del lazo (σ 56–58) queda cruzada sobre su lado derecho (nodos 107–117), en vez de pasar a 1,7 d. El dibujo: `D:/nudos/atar-33/sesion/tensor2/tensor2-tiempo.png`. Una persona haría el lazo torciendo el firme en su lugar. Ni `_tramo_largo_seno`, ni `_gaza`, `_vuelta`, `_lazo` o `_barrido` sirven: la cuerda que forma el lazo viene del lado del chicote, y toda la cola gira para quedar en su línea de B. En «firme» (todo en línea recta, nodo a nodo), la guía se encoge un 11 % y el cruce nace de un nudo que se aprieta (un tramo a 9 d). Hace falta un movimiento nuevo, con su previa.
- **El paso 3 de la cornamusa (resuelto, 8 dic):** al final de «tirar», la pierna (del nudo a la entrada) vuelve a su lugar cuando faltan FLOJO d, pero la cuerda que da la vuelta al cuerno se atrasa por el roce: el motor iba unos 2,5 d detrás de la guía, a lo largo de la cuerda, y la pierna se estiraba parejo hasta un 7 % por tramo (el largo, hasta 1,0265). Con los últimos 8 d a 2,5 d/s, 1,0055; con los últimos 12 d, 1,0016 y sin fallas (unos 7 s más de video). Va como `ASENTAR_MAS`: `animar_largo` repite el paso con `TIRAR_LENTO` solo si al tirar la cuerda se estiró más del ±0,5 %, así que los pasos que ya ataban no cambian.

**Enhebrar un seno** (`_tramo_largo_seno`, en `animar.py` desde el 7 dic; antes de `_tramo_largo_gaza` en los pasos «firme» sin anfitrión). En el ocho doble se ata con la cuerda doble: la guía es la línea central del seno, la mano lleva su punta y las dos patas van a cada lado, a lo que se separan en la ficha. Gabriel vio tres previas del paso 2 (`D:/nudos/atar-33/sesion/previa-seno*`):

- Primera: «Se comienza a torcer raro, arreglalo». La punta de la guía era un bulto arrugado que la cuerda no podía seguir; ahora la gota de la punta tiene la forma de la pose (`_gota_de`), va sobre un eje derecho (`_punta_derecha`), la cola del seno gira alrededor de su salida (`_girar`), la mano lleva el seno a 5 d/s (SENO_VEL_AIRE) con resortes más firmes (SENO_RESORTE) y la cuerda de más vuelve por el firme en vez de enrollarse en la bolsa (SENO_BOLSA 0).
- Segunda: a «¿Cómo arreglamos el caracol del seno?», «Levantar la punta». La gota (7,5 d de largo y 3,7 d de ancho) se apretaba sobre la vuelta del lazo y se volvía un anillo dentro del anillo. Ahora va derecha y de su largo: donde el camino se curva, la mano la levanta lo que falta; lo común llega a B mientras la mano lleva la punta (el lazo ya abierto al llegar), y la punta va arriba hasta la entrada (SENO_ALTO, SENO_SUBE, SENO_BAJA). Al llegar al cruce, la punta baja y lo que sobra pasa en un arco sobre el hueco del lazo.
- Tercera: «El ocho doble está bien así, se sigue doblando raro al pasar por debajo de la cuerda pero no se si se pueda hacer algo más?». La gota pasaba abierta por debajo, apretada en la esquina del lazo; ahora se cierra (patas juntas, punta redonda de SENO_GOTA_R) mientras pasa y se vuelve a abrir en los últimos SENO_ABRE. Se le mostraron solo los cuadros de ese momento (`previa-seno-3b`, `antes-y-ahora.png`).

El paso 3 del ocho doble giraba por el lado más corto, barría la vuelta del paso 2 y quedaba del otro lado del firme; ahora el giro va por donde el seno pasa sobre menos cuerda (`_giro_que_menos_cruza`), y sube por la derecha, como dice la ficha. Atan sin fallas los pasos 2 y 3. El paso 4 no: la pose es el nudo ya apretado («Acomoda las cuerdas juntas y aprieta») y la guía aprieta el nudo mientras pasa el seno, así que la vuelta se cierra antes de que el seno la cruce (20 fallas). Falta pasar el seno con la vuelta abierta y apretar al final. Probado el 7 dic (`D:/nudos/atar-33/sesion/paso4_aprieta.patch`, sin commit): llevar el camino de B a lo flojo de A (cada lugar se mueve como los de cerca entre B y A), pasar el seno por ahí y apretar 1,5 s en una fase «tirar». Sigue con 20 fallas (2,5 d; los cruces 5 a 7, con el rodeo, al revés). Lo que se vio: la entrada queda a 1,8 d de donde el seno se separa, y los 22 d del seno de A vuelven por el firme en el aire y salen otra vez al enhebrar; una mano llevaría el seno entero, con lo de atrás siguiéndola. Lo siguiente sería la bolsa (`_inflar`) solo cuando sobra mucho (22 d aquí, 2,4 d en el paso 2, donde hacía el caracol). Cada corrida del paso 4 tarda unos 17 min. Probada la bolsa (8 dic, `SENO_BOLSA` = 30, sin commit): la guía lleva los 22 d de más en un lazo que se achica al enhebrar, pero el lazo queda sobre el nudo (la guía misma llega a 30 cruces en planta, contra 16 en B) y el motor termina con 21 fallas, a 1,99 d, con 14 cruces en vez de 16. Ni la bolsa ni lo flojo bastan: lo siguiente sería pasar el seno por la vuelta abierta de A y apretar después, con una pose intermedia construida (el seno de B por la vuelta de A), como el seno corto del fugitivo.

El paso 3 del fugitivo («Dobla el firme en un segundo seno y mételo de abajo hacia arriba por debajo de la punta del primero») se ata sobre un palo (`Poste`, a unos 10 d de alto): con anfitrión no pasa por el seno ni por la vuelta, sino por `_tramo_largo_firme`, que mueve cada nodo en línea recta y hace nacer el par imposible. Lo que pide la pose (7 dic, sin motor): entran 20 d por el firme (D = 103 nodos); en A el firme va por el suelo (z 0,5) y en B los nodos de 55 a 214 forman el segundo seno, que sube hasta el palo (z 10, punta hacia el nodo 150) entre la punta del primero y el palo. Las patas no van juntas: en B se separan unos 4 d, así que `_seno_de` no lo ve como cuerda doblada. Lo que haría la mano: tomar el firme donde va la punta (en A, el nodo 150 está en el suelo, a 14,6 d), llevarla bajo la punta del primer seno y subirla entre ella y el palo. La pata de regreso (del 150 al 214, 12,8 d) no se alarga, porque lo de después del 214 casi no se mueve (menos de 0,5 d, salvo el chicote, que se corre hasta 3,3 d): la mano no puede alejarse más que eso del nodo 214. La de ida toma lo que haga falta del firme. Es un modo nuevo, un seno que se forma sobre un anfitrión, y no se puede probar sin el motor.

**El paso 3 del fugitivo ata sin fallas** (8 dic, 58 s, a 0,20 d de la pose; 5 brincos, 0 picos y 8 temblores, como la margarita) con `_tramo_largo_seno_poste`, en `animar.py`, y sus pruebas en `tests/test_largo_fijo.py`. Antes, por `_tramo_largo_firme`, ya no tenía el par imposible, pero el seno llegaba por fuera, levantaba el primero hasta 10 d del eje, se trababa en su punta y terminaba a 1,92 d de la pose. Ahora la mano lleva el seno, ya formado pero corto (la punta 15° antes de donde la rama de ida deja el poste, bajo la punta del primero), hasta la cara del poste, alrededor de él y no en línea recta; después lo sube pegado al poste hasta su lugar, y lo que gana el seno entra por el firme. Dos cosas hicieron falta para que el firme corra parejo: cerca de su base, cada rama del seno corto va por donde va la de B, sin brincar donde se corta (si no, de 2 a 15 d/s de un cuadro al siguiente), y lo que la cuerda pierde en las esquinas al repartirla se devuelve en el aire. De los nudos con poste que se construyen, solo este paso entra en el modo nuevo (la ballestrinque doble y la vuelta de braza tienen el error «no cabe» y no se pudieron mirar). Gabriel aprobó la previa el 8 dic (`D:/nudos/atar-33/sesion/previa-fugitivo/`).

El paso 4 del fugitivo (modo «punta», 13 min por corrida): 20 fallas, a 2,32 d, con los cruces 3 y 4 al revés (8 dic). El chicote pasa bajo el palo hacia quien ata, sube por la cara del palo entre las ramas del segundo seno y entra como tercer seno bajo su punta: es el seno sobre el poste otra vez, pero desde el lado del chicote y después de pasar la punta bajo el palo. Lo que haría falta: primero pasar la punta bajo el palo (lo que ya hace el modo «punta»), con el tercer seno todavía corto, y después subirlo pegado al palo como en el paso 3, con lo que gana entrando por el chicote.

Probado en dos partes (8 dic, guiones en `D:/nudos/atar-33/sesion/fugitivo4/`, sin código en `animar.py`):
- **La pose intermedia:** B con el tercer seno corto, la punta a 58° (justo debajo de la del primero), y el chicote de más acostado delante del palo. Funciona si cada nodo del seno corto sigue el camino de B (a lo largo, alrededor y distancia al eje), y no solo cerca de las bases como en el paso 3: así la punta queda angosta entre las ramas del segundo y va encima de la rama de ida y del primer seno, como en B (1,05 d de lo demás). Con la manera del paso 3, la punta quedaba ancha y entraba en las ramas del segundo (0,11 d).
- **Primera parte, de A a esa pose** por el modo «punta» de siempre (la punta pasa bajo el palo): casi ata, 0,42 d al final (nodo 113, la rama de ida del segundo seno). 11,5 min.
- **Segunda parte, el tercer seno sube:** no ata. En B, el tercer seno pasa encima del primero y, 2 d más arriba, debajo de la punta del segundo. En el motor sube montado sobre el primero (r 6,5) y llega a la punta del segundo (r 6,0) a la misma altura: la empuja (cruces 3 y 4 al revés, 2,55 d). Levantando la punta del segundo 2,5 d con un resorte más firme, los cruces 3 y 4 salen bien, pero el roce la arrastra (de 30° a 5°) y la cuerda del tercero no da la vuelta a su punta: se amontona detrás (4,6 d). Levantándola 4 d, arrastra al primer seno (4,1 d).
- Lo que queda por probar: que la cuerda del tercer seno no tenga que deslizarse alrededor de su punta bajo la del segundo (la mano lleva la punta con su cuerda, y lo que falta entra por el chicote), o levantar la punta del segundo sin tocar las ramas que van bajo el primero.

El paso 2 del fugitivo quedaba a 0,39 d de la pose (la cuerda que baja por detrás del palo, nodos 427 a 440) aunque se asentara 0,6 s de más; se seguía acercando, solo le faltaba tiempo. Ahora `ASENTAR_MAS` va en dos tandas (0,6 s y, si todavía queda lejos, 1,4 s más): los pasos que ya quedan cerca con la primera no cambian. Atado por `animar.py` (8 dic): 0 fallas, a 0,03 d.

La vuelta sobre el seno de la margarita (pasos 4 y 6): un lado de la vuelta va sobre las dos patas y el otro, debajo; mezclando en línea recta, la vuelta cruza el seno de costado. Ahora la mano levanta la vuelta, la lleva más allá de la punta del seno y la desliza sobre ella (Gabriel, 7 dic). **Atan sin fallas los pasos 4 y 6** (7 dic, unos 45 s cada uno). Gabriel aprobó la previa (`D:/nudos/atar-33/sesion/previa-margarita/`) y el código ya está en `animar.py` (`_tramo_largo_vuelta`), con sus pruebas en `tests/test_largo_fijo.py`. Va solo en los nudos de `VUELTA_NUDOS` (la margarita): la detección también agarra la silla de bombero 6, el tensor 4 y otros pasos parecidos (as de guía español 5, fugitivo 4, ocho doble 4, pescador 5 y 6, pescador doble 4), y cada uno espera su previa. Atados otra vez por `animar.py`, sin el parche (7 dic): 0 fallas en los dos, igual que con el parche (los mismos Newton). Tres cosas que hicieron falta:
- Llevar la vuelta primero a lo largo del seno, de su lado, hasta pasar la punta, y solo ahí cruzarla. Derecho, pasaba sobre las patas (aunque eso solo no la arregló: seguían 19 fallas).
- No quitar la anticipación de los cruces que nacen al deslizar (peso < 1): sin ella, la punta subía en el mismo cuadro en que tocaba el lado de abajo de la vuelta, y el motor la pasaba por debajo (los cruces 2 y 3 al revés).
- No contar los roces: en el paso 6, donde la punta entra en la vuelta, un cruce de un cuadro, con la vuelta encima, peleaba con el par de verdad. `_seguir_cruces` tiene ahora `breves` (0 por omisión: los demás tramos no cambian), y la vuelta usa 3 cuadros.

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
