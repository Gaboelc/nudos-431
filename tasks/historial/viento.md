# El viento en el motor

## Objetivo

Que el viento de «En la práctica» se vea y se sienta de verdad: que mueva la tela, que la tela tire de la cuerda, y que se vea al nudo trabajar y aguantar. Gabriel (29 nov), al aprobar «más presencia»: «Sí a todo y me encantó la idea del viento, quiero meterle esfuerzo a eso en el motor, que quede muy bien».

Empieza con el toldo del as de guía, y se hace para que sirva en las demás escenas con viento de los 36: la regla de «más presencia» dice que, si hay viento, el motor mueve la cuerda, no solo la tela (`tasks/t/practica.md`).

## Estado

**El diseño está aprobado y programado (30 nov), en `claude/viento-codigo`, sobre `claude/t22b-errores` (09b1b8e).** Gabriel: «Apruebo el viento con sus 5 recomendaciones y apruebo la descarga de las 3 librerias». Con el motor de verdad, la escena entera, desde el nudo atado, da **0 fallas**: nada se atraviesa; la cuerda, 0 picos y 0 temblores, y 0 brincos en lo que se mira de cerca; la lona, 0 picos y 0 temblores al colocarla, al tensarla y en los 15 s de viento; las esquinas de los lados, a 1,1 m, con las cuerdas a 75 y 70 cm de la tierra, como las aprobó.

**Atada desde cero** (30 nov, 5:53; los pasos, el nudo y el viento, en una sola corrida de 55,7 min con Blender al lado): 4409 cuadros, 0 fallas, y los mismos que la pieza armada por partes: los pasos, iguales, y lo demás, a 0,0002 d como mucho. Está en `D:\nudos\viento\desde-cero\as-de-guia\practica`, con su huella (0d140a34c8d20115): `video.practica` la toma como guardada mientras no cambie el código del toldo ni el del atado.

La utilería la dibuja la sesión de «más presencia» (`claude/t22c-viento`). Falta la previa entera y la comparación con las tres librerías. El sonido del viento en la lona ya lo eligió Gabriel (el 4 bajo) y está programado en `claude/viento-sonido` (abajo, en «El sonido»).

## Para la próxima sesión

- **El código:** `nudos/fisica/viento.py`, `nudos/fisica/conjunto.py`, `nudos/fisica/tela.py` y `nudos/toldo.py`. Qué entrega, en «Lo que entrega `Practica`».
- **No se tocó** `acoplado.py`, `cuerpos.py` ni `fallas.py` (la huella de los errores con cuerpos), ni nada del cierre de `nudos.animar`: `video.codigo_atar()` con `NUDOS_MOTOR=1` sigue empezando con `c5136b35a48689c9`. No cambies ninguno.
- **Para probar una fase sin atar el nudo** (16 min): `D:\nudos\viento\codigo\corre_toldo.py` parte del nudo atado guardado, corre las fases que le pidas (`--fases peinar,tensar,…`) y guarda el estado de cada una; `mirar_fases.py` dice dónde están los brincos, y `dibujo.py` dibuja una hoja o un video por CPU.
- **Las piezas, en el formato nuevo:** la atada desde cero (arriba; `desde_cero.py`) y la armada por partes, en `D:\nudos\viento\cuadros\as-de-guia\practica` (los pasos guardados, más la escena nueva; `juntar.py`). `comparar_piezas.py` y `cuanto_difieren.py` las ponen una al lado de la otra.
- **Las librerías:** instaladas sin red en `D:\nudos\viento\comparacion\entorno` y comparadas el 1 dic: ninguna entra (abajo, en «La comparación con las tres librerías»). El nudo se queda en nuestro motor, D11 sigue vigente y nada de ahí entra a `main`.

## Qué falta

1. Hecho: el diseño, sus pruebas y las previas (30 nov).
2. Hecho: el código, con sus pruebas (30 nov). Va a `main` junto con T21e, el amarre flojo y «más presencia» (Gabriel, 29 nov: «No, todo junto»).
3. **Lo que le toca a la utilería,** en «Lo que entrega `Practica`»: lo hace la sesión de «más presencia» (`claude/t22c-viento`).
4. Hecho: el as de guía con su viento nuevo, atado desde cero (30 nov). Falta en la previa entera.
5. Hecho: la comparación con libuipc, Newton y OpenSimplex (1 dic, de 20:07 a 20:52, sola en la máquina). **Ninguna vale la pena** con los criterios escritos antes; lo nuestro queda como está. Una cosa para Gabriel: en la escena simplificada, nuestra lona da 4 picos y 6 temblores con el viento (abajo, en «Lo que dio»).
6. Hecho: el sonido del viento en la lona, elegido y programado (30 nov), en `main` con la integración. Gabriel oyó el clip: «El 2».
7. Hecho: el firme en una sola curva («La A», 30 nov), en `claude/viento-firme-codigo`. Falta integrarlo y dibujar otra vez «atar» y «tensar» en la previa (658 cuadros). El vaivén (A+) no va por ahora.

## Qué espera a Gabriel

Nada. Oyó el clip del sonido: «El 2» (30 nov), sin el crujido y sin el roce en los planos del viento. Del viento, nada: contestó las cinco el 30 nov: el viento va, sopla lo justo, la mano tira del chicote, la cumbrera cede y las cuerdas de los lados van más abajo.

## Lo que entrega `Practica`

La pieza `aplicacion`, como la da `prueba_falla.cargar` (y `utileria.cargar_aplicacion`). Lo de antes sigue igual; lo nuevo:

- **`fases`, en este orden:** colgar, rodear el tronco, paso 2 a paso 7, **peinar** (2,3 s), tensar la cumbrera (unos 4), **quitar el apoyo** (ahora va aquí), colocar el toldo (10,5), tensar el toldo (4) y **viento (15)**.
- **`cuerdas`:** `{nombre: {"desde": f0, "pos": (cuadros − f0, n, 3)}}`, por el eje de cada cuerda. Antes de `desde` el motor no las mueve y se dibujan como hoy. `practica.cuerda_en(ap, nombre, k)` da los puntos en el cuadro k, o None.
  - «cumbrera» (165 puntos), desde «quitar el apoyo»: del nodo 0 de `X` al árbol B, quieto en (414,875; 0; 237).
  - «lado-poste» (22) y «lado-arbol» (25, la de 12 mm), desde «tensar el toldo»: del ojal de su esquina a su ancla, en (0; −425; 94) y en la corteza del árbol C a 87 d de alto.
- **`prusiks`:** `{"a": nodo de X, "b": punto de la «cumbrera»}`, los nudos de los dos prusiks, los mismos en todos los cuadros. `prusik` sigue siendo el del ojal.
- **`deformables["toldo"]`,** de 45 × 45 vértices.

**A la utilería** le toca: la cumbrera desde `cuerdas`, cortada en el firme del tensor (x ≈ 310); el tensor del árbol B, que gira alrededor de (414,9; 0; 237) para seguirla (si no, se ve un quiebre de 3 a 4 d); los prusiks en sus puntos; y las cuerdas de los lados desde `cuerdas`, con sus vueltas a 94 y 87 d (hoy 132 y 125), también en el comedor quieto. Todo menos el tensor está dibujado en `D:\nudos\viento\previa_real.py` (`_trabajo`, unas 40 líneas). **Lo hace la sesión de «más presencia»** (`claude/t22c-viento`): no toca nada de aquí.

**A `planos.py`:** «peinar», en cámara rápida, entre el paso 7 y «tensar la cumbrera»; y sacar «quitar el apoyo» del plano «toldo», porque ahora va antes y no se mira. Las ráfagas, en 2,5, 5,1, 7,8, 10,9 y 13,5 s: una o dos para cada plano.

## Archivos y órdenes

- **El código:** `nudos/fisica/viento.py` (el campo y el aire), `conjunto.py` (el Newton), `tela.py` (la lona) y `nudos/toldo.py` (la escena). Lo llaman `practica.en_el_arbol` y, por él, `video.practica` y `prueba-falla`.
- **El sonido:** `nudos/rafagas.py`, con `tests/test_rafagas.py` (50 s).
- **El firme en una sola curva:** `nudos/firme.py`, con `tests/test_firme.py` (8 s). Lo llama `video.practica` al leer la pieza.
- **Las pruebas:** `tests/test_viento.py`, `test_conjunto.py`, `test_tela.py` y `test_toldo.py` (1 min entre las cuatro).
- **La escena entera:** `python -m nudos prueba-falla as-de-guia`. `calidad` mide también la lona y las demás cuerdas de «En la práctica» (picos y temblores).
- **Los prototipos del diseño,** en `D:\nudos\viento\` (`. entorno.sh` pone `PYTHONPATH` al worktree; cada script imprime `nudos.__file__`):
  - `campo.py`, `conjunto.py`, `escena.py`, `bajar.py`, `peinar.py` y `final.py`: lo que pasó a `nudos/`. Los módulos nuevos dan lo mismo que ellos (1e-11 d en 30 subpasos con viento, contacto y roce; `codigo\contra_pasos.py`). Usan el `tela.py` de antes: para correrlos hace falta `codigo\tela_vieja.py`;
  - `pruebas.py` (la física), `reposo_escena.py`, `repetir.py`, `pasadas.py` y `local.py` (los otros dos caminos), `otras.py` (la bandera y el tendedero);
  - `medir_corrida.py`, `cerca.py`, `cruces_nudo.py`, `donde.py`, `vida.py`, `cresta.py`, `asoma.py` y `atraviesa.py` (las medidas; `codigo\a_proto.py` les pasa una corrida nueva); `comprobar_t21e.py` (las de T21e) y `bloque_lona.py` (la lona en su suma de bloques, con `D:\nudos\viento\t21e`, una copia de su rama);
  - `previa_real.py` (las previas con la utilería y el material del video, con `render/blender/utileria.py` sin cambiarlo).
- Lo de antes: los cuadros de `D:\nudos\cuadros\as-de-guia\practica\`.

## El sonido

**Gabriel eligió (30 nov, a ciegas entre cinco):** «Me gustó el 4 bajo, que sea sutil, pero el sonido del crujir de las cuerdas no, muy alto y continuo». El 4 es el viento en los árboles con las ráfagas del motor en su lugar, y debajo el roce de una camiseta según lo que se mueve la lona, a −30 LUFS.

**El código,** en `claude/viento-sonido`, sobre `claude/integracion` (a1f80f5):

- **`nudos/rafagas.py`:** `tramos(mo)` da los ratos con viento del video (con el cuadro del motor y la cámara de cada cuadro); `pista(n, tramos, voz)`, la capa: las ráfagas del campo del viento sobre la lona, por lado, y la rapidez de la lona por su normal. Solo en los planos con viento, a −30 LUFS donde no habla la voz, con las rampas del ambiente y bajando en el plano del nudo (−3 dB el aire, −6 la lona) y de lejos (−1 y −4). El reel la lleva también. `NUDOS_RAFAGAS=no` la apaga.
- **`mezcla.pista(viento=…)`** la pone en su bus, y `Pista.viento` dice «puesto», «apagado» o por qué falta; `armado.hacer` lo escribe en el informe. Sin las grabaciones, el video se arma sin ella y lo dice.
- **La cuerda no suena en esos planos** (`rafagas.CALLA`: el crujido y el roce): `armado.pista` los saca solo donde el motor muestra el viento. Lo demás suena igual que antes, muestra por muestra (con el montaje de verdad: en el video, 160,4 a 175,5 s, se quitan 5 sonidos; en el reel, 38,4 a 45 s, 4).
- **`montaje.Plano.clave`** (nuevo, al final y con valor por omisión) lleva la clave de su plano de `planos.py`: de ahí salen los niveles.
- **Las grabaciones** son 3 (los árboles y las dos camisetas), en `recursos/sonidos/` de A: (fuera de git), con su huella y su licencia en `config/recursos.yaml`: `viento_en_los_arboles.wav` (Epic Stock Media, 86,5 MB) y `camiseta_24.wav` y `camiseta_29.wav` (InMotionAudio). Nada de Sonniss entró a git ni pasó por un modelo.

**Lo que oyó, y por qué el código es así** (medido):

- **El crujir «muy alto y continuo» eran dos cosas.** El crujido (`foley.CRUJIDO`) suena el 4 % del rato, pero fuerte: −26,6 LUFS en el plano del nudo, con picos a −10 dBFS. Lo que sonaba sin parar, el 85 % del rato y en los tres planos, es el roce (−32,7 a −34,5 LUFS). Por eso callan los dos.
- **La tercera capa del 4** (golpes de tela, a −12 dB) no va: cambia la mezcla entera 0,03 dB (0,18 en el peor momento de 50 ms) y pedía cuatro grabaciones más.
- **El nivel:** con el código, el viento da −29,9 LUFS donde no habla la voz y la página, −30,0; con el ambiente, −27,0 y −27,1. Por plano, a 0,1 dB; cada 100 ms, correlación 0,9996; de 250 Hz a 4 kHz, el mismo color (±0,1 dB). El máster hace una segunda vuelta que sube todo 1 dB, y sin cuidarlo el viento quedaba arriba de lo que oyó: `_master` lo mide y el viento se pone después.
- **Con el ambiente en toda la escena** (no solo en el rato), este da −30,0 a −30,3 LUFS en el viento, y −29,9 en la página: sumados no quedan por encima.
- **La voz** queda 18 dB por encima o más, en el peor momento de cada frase.

**Qué huellas cambian:** ninguna. `codigo_atar` sigue en c5136b35a48689c9 y `codigo_practica` del toldo, de la mesa y de la repisa, igual; también `CODIGO_RENDER`, `CODIGO_FALLAS`, `CODIGO_PRACTICA` de armado y los cierres de `nudos.animar`, `construir`, `fallas` y `girado`. Solo cambia la mezcla: no se vuelve a dibujar ni a atar nada.

**Las pruebas:** `tests/test_rafagas.py` (32), y 20 formas de dañar el código, que las detectan todas. Con `test_ambiente`, `test_mezcla`, `test_apoyo`, `test_color`, `test_planos`, `test_audio`, `test_cache` y `test_montaje`, 239 pasan. Unida con `claude/integracion` en 913ad66 (el campamento), sin conflictos y con las pruebas pasando: las entradas del registro van en el grupo de los sonidos, y las del pasto, al final.

**Al integrar,** `NUDOS_RAFAGAS=no` quedó en `docs/comandos.md`. Los demás planos de «En la práctica» siguen con el crujido y el roce de antes hasta la previa («Sí, hasta la previa», 30 nov).

**El clip:** `D:\nudos\viento\paginas\viento-el-4.html`, con `armado.pista` y la pieza atada desde cero; y los dos videos sueltos, `viento-4-como-lo-oiste.mp4` y `viento-4-nuevo.mp4`. Se quedan en D:.

**La página de escucha** (30 nov): `D:\nudos\viento\paginas\viento-en-la-lona.html`, con sus guiones en `D:\nudos\viento\sonido` (`senales.py`, `sintesis.py`, `grabado.py`, `mezclar.py`, `base.py`, `dibujar.py`, `revisar.py`, `sincronia.py`, `distintas.py`). Cinco versiones a ciegas y una sin nada, en la escena de verdad (14,6 s). De ahí: `que_lleva_el_4.py` (cuánto pesa cada capa y qué suena de la cuerda), `sin_los_golpes.py` (la tercera capa), `comparar_codigo.py` (el código contra la página), `montaje_real.py` (el montaje del video y del reel), `clip.py` y `mutaciones.py`.

## Los brincos de la pieza, en el video

T21e (30 nov) midió en la pieza de `main` (a5b960e, huella 0d140a34c8d20115) 5 brincos de más de 360 d/s². Los repetí con su misma medida (salen iguales) y miré cada uno en el video: el montaje de verdad, con voces estimadas, en el horizontal (4K, 60 por segundo) y en el reel (los tiempos son con esas voces). **Ninguno de los cinco se ve como un brinco. Había otro, que no estaba en la lista, que sí se veía, y se quitó sin volver a atar.**

| Cuadro | d/s² y nodo | Plano y momento | ¿Está en el cuadro? ¿Lo tapa algo? | Cuánto se mueve (px de 4K por cuadro) | ¿Se ve? |
|---|---|---|---|---|---|
| 2046 | 364, nodo 1235 (solo él) | «tensar», 143,10 s, al arrancar «peinar» (en «atar» queda quieto desde 140,2 s) | En el centro, a 45 d de la cámara. El nodo 1235 lo tapa otro tramo del nudo; los de al lado se ven | De 0 a 8 px (0,1 d) en un cuadro; después 10, 8,5, 8, 7, 7… | Apenas: arranca de golpe y sigue parejo. No salta ni vuelve |
| 2433 | 390, nodo 1302 | ninguno | — | — | No: el video no muestra del 2429 al 2637 |
| 2548 | 770, nodos 1280 a 1302 | ninguno | — | — | No, lo mismo |
| 3152 y 3153 | 660 y 674, nodos 0 a 385 | «toldo», 157,53 y 157,55 s | El nodo 0, a 894 d, en (2426, 838). Nada lo tapa | 0,9 y 3,4 px | No: la lona que baja sobre ella se mueve de 7 a 20 px por cuadro |
| 3155 | 512, nodos 0 a 265 | «toldo», 157,57 s | lo mismo | 0,5 px | No |

En el reel no cae ninguno (muestra del 3508 al 3903). Con la variante que lleva «por-que» tampoco: muestra «tensar la cumbrera», que termina en el 2428.

**El que sí se veía** (154,10 s, plano «toldo»): el plano espera 0,2 s en el último cuadro de «tensar» (2428) y después pasa de golpe al 2638. Como «quitar el apoyo» no se muestra, en un cuadro la punta del chicote cuelga de repente: **86 px** (los nodos 1280 a 1302, de 60 a 86 px; el resto de la cuerda, 5 px o menos). El nudo está en el cuadro y nada lo tapa. Con los tres pilotos revisados, en el video solo pasaba ahí (en el reel con «por-que», también: abajo).

- **Arreglado** (Gabriel, 30 nov: «sí se arregla el chicote que cae»), en `claude/viento-chicote`, sin volver a atar y sin cambiar ninguna huella:
  - en el plano «toldo», `Motor("quitar el apoyo", 1.0, fin=True, espera=0.0)` antes de «colocar el toldo»: espera en el cuadro 2638;
  - lo mismo en los dos planos «por-que» del reel: ahí el motor pasaba, en el medio del plano, del 3762 al 2184 (as de guía) y del 5100 al 834 (amarre). Hoy no salen: con voces estimadas, los dos reels llegan a 45 s sin ellos;
  - el primer cuadro de cada plano es del plano: el corte cae entre dos cuadros del video, y con la línea sola, si caía un poco después, el primer cuadro de «toldo» mostraba todavía el 2428 (un cuadro con el chicote puesto y otro colgando).
- **Medido con la pieza de verdad** (`fisica.atar.saltos`, la medida que ya había): en «toldo», lo que más se mueve la cuerda en un cuadro del video baja de 20,02 a 0,86 d, y el motor avanza 3 cuadros en vez de 210. Los demás planos, igual. En el corte de «tensar» a «toldo», la cámara cambia de toma (es un corte) y la punta cae 20 d en ese momento, mientras no se mira: ahí no se ve en medio de un plano. En el reel del as de guía, nada cambia.
- **Lo que no cambia** (comparado con `main`, cuadro por cuadro, en los tres pilotos y en los cuatro formatos, con voces estimadas): la duración, la voz, los planos, los capítulos, las tarjetas, los eventos y la cámara. Ninguna huella de atado (`codigo_atar`, c5136b35a48689c9, y `codigo_practica` de las tres escenas).
- **Los cuadros que se dibujan otra vez:** en el 4K del as de guía, 12 (del 9234 al 9245 del video, del motor 2428 al 2638); en su previa, 6 (del 4617 al 4622). En los reels del as de guía y en el amarre, ninguno. En la previa vertical de la eslinga, uno (el 1030, del motor 383 al 384).
- **La prueba** (`tests/test_planos.py`): `test_dentro_de_un_plano_el_motor_no_salta_cuadros`, en los tres pilotos, en el video y en las dos variantes del reel, a 30 y 60 cuadros por segundo y con cuatro desfases del corte. Mira la frontera entre dos fases de un plano, que es lo que no miraban mis medidas: el motor no salta cuadros ni vuelve atrás. Antes del arreglo fallaba en tres sitios y, con la línea sola, en el primer cuadro. `test_todas_las_escenas_con_planos_tienen_su_prueba` obliga a poner las fases de cada escena nueva (los otros 33) en la lista. Nueve formas de dañarlo, y las detecta todas.

**El 2046** se queda como está (gestora, 30 nov). Si se quiere quitar:

- sin costo: en «tensar», `Motor("peinar", 2.0, espera=0.0)`: el plano empieza ya en movimiento y el corte tapa el arranque (el salto baja de 8 a 4 px). Se pierde el rato quieto de 0,3 s del comienzo, y hay que cambiar otra línea de `test_planos.py`;
- en el motor: 56 min de atado (16 si se parte del nudo guardado, para probar) y todo lo de después del 2046 se mueve un poco. Por lo que se lee en el código (no lo probé), la cuerda de la gaza se suelta de una vez de las manos del paso 7 y por eso el primer cuadro va al doble que el siguiente; se quitaría soltando esas manos en 0,3 s, como ya hace «tensar». **No lo recomiendo:** pasa el límite por un 1 % y ningún cuadro se ve roto.

**Por qué no lo vi yo:** mis medidas del 30 nov (`mirar_fases.py`) iban fase por fase y no miraban la diferencia entre el último cuadro de una y el primero de la siguiente. El 2046 cae justo en esa frontera. Los de «quitar el apoyo» y «colocar el toldo» ya estaban: la cámara no los mira de cerca (`Diseño`, «El apoyo se quita apenas tensa, mientras la cámara no mira»).

**Para comprobar:** `D:\nudos\viento\codigo\brincos1.py` (la medida), `brincos2.py` (en qué plano cae), `brincos3.py` a `brincos9.py` (píxeles, qué tapa, los saltos en toda la escena y los cuadros) y `b_peinar.png`, `b_salto.png`, `b_lona.png` y `b_suelta.png`. Todo por CPU, en un proceso, sin Blender ni motor.

## El firme en una sola curva (30 nov)

**Programado en `claude/viento-firme-codigo`** (Gabriel eligió «La A»). Primero, lo programado; después, el diseño con las otras opciones.

### Programado

**Qué hace.** `nudos/firme.py` (163 líneas): `video.practica` lee la pieza y `firme.en_una_curva` pone los nodos que cuelgan de la mano y la cumbrera, hasta el árbol B, en una sola curva, en los 2429 cuadros en que el motor todavía no mueve la cumbrera (0 a 2428; tarda 0,4 s). No toca `utileria.py`, `armado.py`, la pieza ni ninguna huella: `codigo_atar` c5136b35a48689c9, toldo 09a2cbea37e93424, mesa y repisa 7a957d68bd73fa3d, pieza 0d140a34c8d20115, iguales que en `main`. Va desde el cuadro 0 y no desde el 90: si no, `calidad` contaría un brinco en el paso.

**Qué es distinto de la hoja que vio Gabriel** (`firme.html`, del prototipo):

1. **Sale de la mano con la dirección que la cuerda del motor trae ahí** (alisada), y no a nivel. El prototipo salía a nivel y pegaba con la del motor en 8 d, y junto a la mano hacía una S: en «tensar», de cerca (2:23), bajaba 20°, se ponía a 5° y volvía a 14°. Mis medidas de la hoja («8° y 19°») eran de la curva sin pegar. Ahora baja de 11 a 14°, sin S.
2. **Dobla con 30 d de radio,** no con 9.
3. **Los nodos van a la distancia de la mano que tienen en el motor.** La cuerda mide lo mismo (−0,003 a +0,006 d; en los últimos 48 cuadros, −0,023) y la trenza no se corre por el nudo (0,003 d; gira 0,08° alrededor del eje). Con el prototipo se corría hasta 1,2 d.

**Medido con la pieza de verdad,** cuadro a cuadro:

- **El nudo:** 0,0 d desde la mano hacia el nudo, en los 2429 cuadros. En los siete pasos, la secuencia de la ficha sale igual a la declarada, con el primer cruce entre 23 y 30 d adentro de la mano (en «rodear» todavía no hay ninguno).
- **El largo total,** de −0,48 a +0,12 d de unos 790.
- **No atraviesa nada:** lo que cuelga queda a 6,0 d o más del resto de la cuerda (hoy 4,9), a 50 d del árbol A y a 34 d (27 cm) de la tierra; el pasto no pasa de 20 d.
- **Sin esquina:** en el nodo 0, 0,4° como mucho (hoy, de 58 a 96° al atar y hasta 62° al tensar). De la mano hacia afuera, dobla con 30 d de radio; en la mano, la cuerda dobla igual o menos que hoy en 2331 de los 2429 cuadros, y en los demás, hasta 1,5° más en un nodo (2,4° en el 1329: no se nota).
- **`calidad`:** la pieza entera, 5 brincos, 0 picos y 0 temblores, igual que hoy; la cumbrera, 0 y 0. Fase por fase, la aceleración máxima es igual o menor que hoy (en «rodear», 90 d/s²; hoy 119). Lo dibujado, 83 d/s² como mucho.
- **El último cuadro** (2428) es el del motor, y la cumbrera queda a 0,08 d de la del 2429 (hoy 0,15).

**Lo demás, idéntico** (contra `main`): las mallas que se le dan a Blender, bit a bit, en 11 cuadros del 2429 al 4408, 7 de la mesa y 5 de la repisa; y en el montaje de los tres pilotos (4K, previa y los dos reels, con «por-que» y sin ella), nada cambia salvo la clave de los cuadros de «atar» y «tensar» del as de guía: ni la voz, ni los planos, ni la cámara, ni los demás cuadros.

**Qué se dibuja otra vez, y con qué huella.** La base de la clave no cambia (previa c6f2de2fe691beda, 4K a4378733ff96571f, reel 98ed3a8a70970842 y 531918ad2e8d98cb): los cuadros que cambian llevan `firme.VERSION` (1) en su cámara, porque el punto que mira se corre 0,001 d a lo largo de su línea. La imagen es la misma, la clave es otra, y los demás se toman de lo guardado.

- **La previa:** 658 cuadros: 332 de «atar» (p-fa812aed677e42c6 … p-b6e37b66457b6501) y 326 de «tensar» (p-b2ef4289f258fb91 … p-264fde4132cee398). Los otros 638 están en `D:\nudos\cuadros` (comprobado archivo por archivo).
- **El 4K:** 1316 (662 y 654): con las voces del caché «tensar» dura 654 cuadros; los 1329 que di eran con las estimadas. Del 4K todavía no hay nada guardado.
- **El reel:** ninguno (los 198 de la previa están guardados).
- **La lista, cuadro por cuadro:** `D:\nudos\viento\firme\cuadros-que-cambian.json`.
- **Si cambia la curva, sube VERSION:** `test_si_cambia_la_curva_cambia_su_version` falla si el código cambia y VERSION no. Si no se sube, el video toma del caché los cuadros de la curva de antes.

**Las tres preguntas de la gestora:**

1. **El pico de la mano:** redondeado. En 2:20 dobla a lo largo de 9 d (7 cm) en lugar de 3, con 30 d de radio en lugar de 9, y sin la S. Se aparta 1,1 d (9 mm) de lo que doblaría la cuerda de verdad ahí (radio 7), y más al comienzo, donde la tapa la tarjeta (7 d en el primer cuadro). Lo que queda: de 2:09 a 2:12, la cuerda del motor dobla unos 18° en los 2 d de antes de la mano, y se ve un pico de menos de un segundo, después de la tarjeta. Redondearlo pide mover esos 2 d, que no son el nudo pero se ven de cerca: no se tocó.
2. **El tensor:** la cámara lo ve solo al final de «atar» (2:19,1 a 2:20,4: 38 cuadros de la previa), a 17,1° y quieto, y al final de «tensar» (2:29,9 a 2:31,2), a 0,2°, como hoy. Nunca a más de 17°. Está a más de 750 d: mide hasta 324 px en 4K, con la cuerda de 4 a 5 px. Queda como un nudo que cuelga de una cuerda floja: baja de las vueltas, que no se mueven, con las tres ramas que van de él al tronco (`D:\nudos\viento\firme\tensor_140.20.png`).
3. **El foley:** igual. El roce y el crujido de «tensar», muestra por muestra, en la previa y en el 4K (su lugar en el estéreo, a 1e-15: en 24 bits, lo mismo); en «atar» no suena nada, ni antes ni ahora, y los soplidos de la cámara tampoco cambian. `planos.cuerda_de` da la cuerda del motor (`firme.del_motor`), que se guarda en la pieza leída (`cuelga`); se dibuja `X`.

**Memoria:** lo que se le manda a cada proceso que arma las mallas pasa de 250 a 269 MB (con la cuerda del motor entera eran 331, y el 4K ya dejó la computadora sin memoria).

**Pruebas:** `tests/test_firme.py` (19, con una pieza de mentira): diez fallaron con el módulo vacío, y los 37 daños a propósito (`firme_danos.py`) los nota al menos una. También pasan `test_planos`, `test_montaje`, `test_armado`, `test_utileria`, `test_utileria_viento`, `test_rafagas` y `test_apoyo` (301), y `test_ambiente`, `test_color`, `test_pasto`, `test_calidad` y `test_cache`. No se corrió la suite ni el motor, y con Blender no se dibujó nada de esto: cómo se ve con la luz de verdad se sabrá al dibujar los 658 cuadros.

**Los guiones:** `firme23.py` y `firme24.py` (las medidas), `firme25.py` y `firme26.py` (el tensor), `firme27.py` y `firme30.py` (el foley), `firme28.py`, `firme29.py` y `firme32.py` (el montaje y lo guardado), `firme31.py` (la trenza), `firme33.py` y `firme34.py` (las mallas), `firme37.py` (la secuencia y `calidad`), `firme39.py` (el radio) y `firme36.py` (los montajes: `final_a.png` y `final_b.png`).

### El diseño

**Lo que dijo Gabriel** (al ver la previa del as de guía): «En esa escena ya cuerda se ve rara, no se ve natural, tidi ki denpas está super bien». Es el plano «atar», con la cámara «cumbrera» (2:20), y «tensar» de cerca: el firme sale del árbol B en una curva, sube a una esquina en el aire (el nodo 0, donde termina lo simulado, quieto en x = −217 y a la altura de la cumbrera), baja a una bolsa, vuelve a subir a otra esquina (el borde del apoyo, x = −282) y llega al nudo.

**La hoja para mostrarle** (la gestora se la enseña antes de programar): `D:\nudos\viento\firme\firme.html` (un archivo; no se publica): hoy y A en 2:10, 2:15, 2:20, 2:23 y 2:26 sobre los cuadros de la previa, los dos planos en movimiento y las tres opciones de lado. Todo hecho por procesador, en un proceso, con las cámaras exactas de la previa (el montaje de hoy con las voces del caché da los mismos cuadros del motor que `previa.planos.json`, en los seis planos).

**De dónde sale el zigzag.** El motor mueve 260 d de cuerda: 78 d (al final) a 201 d (al empezar) cuelgan entre dos puntos a 65 d, el ancla y el borde del apoyo, y por eso hay una bolsa. Lo demás, hasta el árbol B, se dibuja con otra curva (`utileria.Cumbrera`). Una persona no hace eso: el firme cuelga en una sola curva, del árbol B a la mano.

**Gabriel ya aprobó la previa del as de guía menos este fragmento** (el viento, la lona, el ambiente, el color y el pasto): por eso A es la que pesa menos, porque no toca nada de lo aprobado.

### A. Una sola curva, sin volver a atar (recomendada)

Se dibuja el firme, desde donde entra al apoyo (la mano, a 33 d del nudo) hasta el árbol B, como una catenaria: con la cuerda que hay (lo que cuelga más lo que se dibuja hoy), un arco en la mano (30 d de radio; 9 en el prototipo) y el tensor de B girado para seguirla.

- **Se parece a lo que haría la cuerda de verdad:** la curva está a menos de 0,2 d (0,9 d en el primer cuadro) de la que da la varilla del motor en reposo, con la rigidez y el peso de la cuerda de 8 mm. Es la misma forma que darían B y C quietos.
- **Se ve bien en «atar» y en «tensar»:** en 2:20, una curva floja que cuelga 63 d (0,5 m) y llega al nudo; en 2:10, cuelga 203 d (1,6 m, a 27 cm del pasto) y sube a 92 d mientras la punta rodea el tronco; en 2:23 se levanta al tensar, sin esquinas, y en 2:26 es una recta.
- **Qué queda raro:** (1) la mano no se ve, pero la cuerda baja de ella de a poco, sin esquina (los números, en «Programado»); hoy baja 20 a 29° (70 a 78° al comienzo) y en el nodo 0 hace una esquina de 58° (88° al comienzo, 38° al tensar); (2) de 2:10 a 2:13 el tensor de B se inclina de 48 a 25° hacia abajo (la cámara de ese momento no mira a B), y en 2:20 queda a 17°; (3) la curva no se mece: se mueve despacio, sin el vaivén de una cuerda de verdad. Si hace falta, A+ (abajo).
- **Comprobado** con el prototipo (`D:\nudos\viento\codigo\firme_lib3.py`): 0 brincos, 0 picos y 0 temblores. Sin las señales alisadas ni el empalme en la mano, daba 112 brincos: son parte del diseño, no un adorno. Lo del código, en «Programado».

### B. Volver a atar, con la mano junto al nudo

El ancla deja de estar quieta: va sobre la curva larga, a la distancia que le toca, y la mano (el borde del apoyo) sostiene el firme. El motor mueve lo que cuelga cerca (los 78 a 201 d) y lo demás se sigue dibujando, sobre la misma curva, sin esquina en el nodo 0. Al tensar, la mano del nodo 0 sigue la curva que sube.

- **Desde qué fase:** desde el principio («colgar»), porque el ancla manda en todo el atado. **Cuánto:** 56 min (39 el nudo y 16 el toldo). **Qué cambia:** todo, los 4409 cuadros. El nudo quedaría con los mismos cruces, pero no idéntico nodo a nodo; el viento y la lona empiezan de otro estado y salen parecidos, no iguales: habría que volver a comprobar cruces, fallas y calidad, y mirar el viento otra vez.
- **Riesgo:** el atado se guía con las manos del ancla quieta; una que se mueve puede darle fallas. No se sabe hasta atarlo.
- **Qué da de más que A:** el vaivén de los 80 a 200 d de cuerda junto a la mano. La curva de B hasta el árbol sigue siendo dibujada.

### C. Todo en el motor hasta el árbol B

El motor mueve toda la cuerda (unos 530 d más) mientras se ata. `fisica/atar.py` está en el cierre de `nudos.animar`: tocarlo cambia la huella de atado de los 36 nudos (muchas horas de motor). Sin tocarlo habría que rehacer el atado con el `Conjunto` de la lona: otro código, otra comprobación. Da lo mismo que A en la forma y que B en el vaivén, pero con toda la cuerda. **No vale la pena.**

### A+. A con vaivén, si hace falta

La curva de A, simulada aparte: solo el firme, de la mano al árbol B (unos 150 nodos gruesos, sin contacto), movida por la cuerda que el nudo consume en la pieza guardada. El nudo no la siente (tira con 1 a 2 N). Serían de 5 a 10 min de motor, una vez, sin tocar la pieza ni su huella: se guarda con su propia huella y `firme.py` la lee en lugar de la catenaria. Se decide mirando A.

### Lo demás

- **El reel:** no muestra ningún cuadro del 90 al 2428 (empieza en el viento, 3508), así que no hay nada raro ahí. La variante con «por-que» muestra «tensar la cumbrera» de cerca: A la arregla también.
- **El amarre y la eslinga:** no hay nada parecido. En el amarre, la cuerda termina en el aire cerca de la junta, en la mano que la enrolla (es como se ve en todos los pasos); en la eslinga, cuelga de la tabla y del palo, con el firme y el chicote a menos de 10 d de la tabla. Ninguna va a un punto lejano que no se ve.
- **Los guiones:** `D:\nudos\viento\codigo\firme1.py` (las medidas de hoy), `firme2.py` (las cámaras de la previa), `firme_lib.py` y `firme_lib3.py` (la curva), `firme3.py` y `firme4.py` (la varilla en reposo), `firme5.py` a `firme9.py` (el nudo, el largo, la calidad), `firme_foto*.py` y `firme_clip.py` (los montajes) y `firme_hoja.py` (la hoja). El montaje de la curva se guarda en `firme7.npz`.

## La comparación con las tres librerías (1 dic)

Gabriel (1 dic): «Agenda la comparacion de El viento y medir los nucleos rapídos de T21e». Va sola en la máquina, después de la suite de `claude/amarre-cuatro` y de los núcleos rápidos. Es una prueba aparte: todo está en `D:\nudos\viento\comparacion` y nada entra a `main`.

### Lo instalado

- **Alcanza, sin red:** `pip install --no-index --find-links D:\nudos\viento\paquetes newton opensimplex` y, aparte y con `--no-deps`, `pyuipc` (pide `huggingface_hub`, que no se bajó ni se baja: solo lo usa en `uipc/assets`). 25 s. El entorno, `D:\nudos\viento\comparacion\entorno`, pesa 555 MB.
- **El Python es el 3.14.3 de la máquina** (`C:\Users\gabri\AppData\Local\Python\pythoncore-3.14-64`, el mismo del venv de A:), con `--system-site-packages`: de ahí salen numpy 2.4.4, packaging, pillow y typing_extensions, que no están entre los 13 archivos. No falta ningún paquete ni ningún Python. matplotlib, polyscope y sus siete acompañantes no hacen falta y no se instalaron. El venv de A: no se tocó.
- **Las tres se importan** (3 s, en un proceso, sin la tarjeta). libuipc trae su código para la RTX 4070 y pide el controlador 528.33 o más; hay 617.42. Warp compila sus núcleos en `D:\nudos\viento\comparacion\warp-cache`, no en %LOCALAPPDATA%, que la app virtualiza.

### La escena, la misma para los tres (`armar.py` → `escena.npz`)

- **La cuerda:** 6 m de la de 8 mm entre dos puntos quietos a 1,9 m, con 140 N, en 120 tramos de 5 cm (EA 20 000 N, EI 5·10⁻⁴ N·m², 20,4 g/m).
- **La lona:** 3 × 3 m, 42 × 42 celdas de 7 cm (1849 vértices), con la diagonal sobre la cuerda y doblada en V. E = 6250 N/m y G = 625 N/m, 1,35 kg y, como masa pareja sin peso, la capa de aire de 0,3 m (0,48 kg/m² en total). Las dos esquinas de la cuerda van a ella con un anillo (250 N/d, 30 N) y las otras dos, a un ancla quieta (100 N/d, 26 N).
- **El contacto:** la lona con la cuerda, a 0,5 d de su eje y con roce 0,6; la lona no choca consigo misma (en nuestro motor tampoco).
- **Los tiempos:** 4 s para asentarse con freno, 1 s de calma, 15 s del viento del toldo (el mismo campo, la misma semilla y las cinco ráfagas) y 4 s de calma: 24 s.
- **Lo que se simplifica para que los tres puedan:** los resortes empujan como tiran (en el toldo, 0,3 veces), no hay dobladillo, la capa de aire va pareja en las tres direcciones (en el toldo, en la normal) y el nudo no está. Los números de «nuestro» en esta escena no son los del toldo.
- **Cómo va en cada uno:** nuestro, con `Conjunto` tal cual (BDF2 a 1/120, el aire implícito). libuipc, con la tela de Baraff y Witkin, la cuerda de Hooke con flexión, sus costuras como resortes con largo y BDF2 a 1/120, que lo tiene; el aire, explícito (dt·a/m = 0,06). Newton, con `SolverVBD`: los mismos resortes que nuestra lona, la cuerda como partículas y el contacto de la tela consigo misma con su recorte, que no deja atravesarse; el aire, explícito a 1/120. La amortiguación interna (10 ms la lona y 3 ms la cuerda) va en el nuestro y en Newton; libuipc no tiene, y se calma con su paso del tiempo y con el aire.

### Las seis medidas (`medir.py`)

1. **Lo que mueve:** lo que se mueve la lona en promedio, los modos para el 99 %, cuánto hay sobre 1 Hz, cuánto baja y va de lado la cuerda, su tensión, la de los anillos y la de los lados; y contra el nuestro, la correlación en el medio de cada mitad y la forma media.
2. **La energía:** la cuerda sola, pulsada (su frecuencia y lo que le queda en cada vaivén, contra la fórmula, 6,93 Hz); lo quieta que queda en calma; y al parar el viento, que no suba y cuánto queda. También los picos y los temblores de `calidad`.
3. **Si se atraviesa:** cada dos cuadros, la distancia menor del eje de la cuerda a la lona y si en algún lado la cuerda quedó por encima; y si la lona se cruza consigo misma (`ipctk`). Con el viento del toldo y con uno 1,5 veces más fuerte.
4. **Si se repite:** los primeros 8 s, otra vez, bit a bit y cuánto difieren. Newton, también en su modo que se repite.
5. **El tiempo:** lo que tarda en arrancar, por cuadro y en total, y cuánto de eso es el aire.
6. **La memoria:** la del proceso y lo que suma en la tarjeta.

**OpenSimplex** (`turbulencia.py`, solo procesador): la turbulencia sola contra la nuestra, en las mismas cajas: la intensidad de cada componente, la pendiente del espectro, la divergencia, lo que tarda en viajar 2 m, los milisegundos por paso en los puntos de la escena y si se repite. En dos versiones, con las tres componentes sueltas y como rotacional de un potencial.

### Qué haría valer la pena cambiar algo (escrito antes de medir; `criterios.json`)

Lo que está en juego es si la lona y la cumbrera de las demás escenas con viento (5 corridas, 18 nudos) las mueve una librería en la tarjeta, con el nudo en nuestro motor (D11); si la turbulencia cambia; y si hay algo que corregir en lo nuestro. El toldo del as de guía, aprobado, no se toca salga lo que salga.

**1. Una librería vale la pena solo si cumple todo esto:**

| Criterio | Cuánto | Por qué |
|---|---|---|
| No atraviesa | 0 cuadros con la cuerda por encima y 0 a menos de 0,45 d, con el viento del toldo y con el fuerte | Es lo que hoy se garantiza |
| La cuerda vibra como debe | Frecuencia a ±4 % y 0,90 o más por vaivén, al paso con que corre la lona | La nuestra: 6,67 Hz (−3,8 %, lo que se atrasa BDF2 a 1/120) y 0,94. Con 0,36 (Euler) la cumbrera no se mueve |
| La energía no sube sin viento | No sube más del 2 % de la cinética que había, y a los 4 s queda el 10 % o menos | Una lona que se mueve sola no sirve |
| Queda quieta en calma | Nada a más de 2 d/s (1,6 cm/s) | Se ve temblar |
| Sin picos ni temblores | 0 y 0 | Lo que pide `calidad` |
| Se mueve como la nuestra | La lona, ±25 %; la tensión, ±5 %; la correlación, 0,80 o más | Si se mueve menos, es que amortigua de más |
| Se repite | Bit a bit | Las piezas y sus pruebas dependen de eso |
| Es cinco veces más rápida | El total, con el arranque | Cada corrida se hace una vez: las cinco son unos 80 min de procesador. Menos de una hora de ahorro no paga una dependencia en la tarjeta, que es de Blender |
| Cabe al lado de lo demás | 4 GB o menos en la tarjeta y 8 de memoria | Una previa llega a usar 6,7 GB de los 12, y deja 3,7 GB libres de memoria |

Si las cumple todas, lo que se propone es **una segunda prueba,** en una escena nueva (la bandera o el tendedero) con un nudo guardado; no meterla. **Si falla una de calidad, no, por rápida que sea; si solo falla la velocidad o la memoria, tampoco.**

**2. OpenSimplex reemplaza la turbulencia solo si** es mejor en algo y peor en nada: pendiente entre −1,4 y −2,0, intensidades a ±10 % de lo pedido, divergencia no mayor que la nuestra, 2 m en 0,50 s ±10 %, no más milisegundos por paso, y que se repita y dé cualquier cuadro por separado.

**3. Lo nuestro se revisa si** las dos librerías coinciden entre sí (a 10 %) y la nuestra se aparta más del 25 % en lo que mueve o en las fuerzas, o si la nuestra falla alguno de los criterios de calidad. Entonces se le dice a Gabriel antes de tocar nada.

**4. No se buscan parámetros.** Cada librería corre con los de la lista y cuenta la que cumpla. Un error del guion se corrige (hasta 30 min en total, y se anota); si una no corre, el resultado es «no se pudo medir».

**Lo que ya se sabía al escribirlo** (probado en chico, en el procesador, un proceso): la cuerda sola en Newton necesita 1200 pasos por segundo y 20 iteraciones para dar 6,89 Hz (y deja 0,89 por vaivén, así que con ese paso ya no pasa el 0,90; con 2400 da 6,93 Hz y 0,945); con 600 y 10 da 4,7 Hz, y hecha de cápsulas (`add_rod`), 1,2 Hz. Y el comienzo de la lona, asentándose y sin viento, en los dos que corren sin tarjeta (2 s el nuestro y 0,75 Newton): las mitades bajan igual (a 0,75 s, 165,4 d y 164,4). De libuipc no se vio ningún número: arma la escena y pasa su comprobación con el motor «none», pero no dio un paso.

### Las corridas: cuánto, qué usa la tarjeta, qué se corta y si sigue

`python correr.py` las hace en orden, una a la vez, y salta las hechas. Los tiempos son estimados (nuestro: 0,27 a 0,30 s por cuadro medidos al asentar; de libuipc no hay dato, y el de Newton en la tarjeta se calcula de sus lanzamientos).

| Corrida | Tarjeta | Estimado | Límite | ¿Se corta? | ¿Sigue donde iba? |
|---|---|---|---|---|---|
| OpenSimplex contra nuestro campo | no | 6 min | 10 | no | no (es corta) |
| Nuestro: la cuerda, la lona (24 s) y otra vez (8 s) | no | 1 s, 7 a 14 y 3 a 5 min | 3, 30 y 12 | no | sí, al segundo |
| Nuestro, con el viento fuerte (14 s) | no | 4 a 8 min | 20 | sí | sí |
| libuipc: la cuerda, a 120 y a 480 | sí | 1 min cada una | 5 y 8 | no | no |
| libuipc: la cuerda con Euler, como viene | sí | 1 min | 5 | sí | no |
| Newton: la cuerda, a 1200 y a 2400 | sí | 3 min (compila) y 1 | 12 y 8 | no | no |
| libuipc: la lona, 24 s | sí | 3 a 15 min | 40 | no | sí, al segundo |
| libuipc: la lona, con el ajuste con que viene | sí | 2 a 8 min | 30 | sí | sí |
| Newton: la lona, 24 s (1200 × 20) | sí | 4 a 12 min | 40 | no | sí, al segundo |
| Newton: la lona, a 2400 | sí | 8 a 24 min | 60 | sí | sí |
| Otra vez, 8 s: libuipc, Newton, y dos en su modo que se repite | sí | 1 a 5, 1 a 4 y 2 de 2 a 6 min | 15, 12, 15 y 15 | no | sí, pero cortada no vale para «si se repite» |
| Con el viento fuerte: libuipc y Newton | sí | 2 a 9 y 2 a 7 min | 30 y 20 | sí | sí |
| `medir.py` | no | 8 min | — | no | no |

- **En total:** de 1 h 10 a 3 h; lo más probable, 1 h 50. Sin lo que se corta (`--menos fuerte,omision,2400,bdf1`), 1 h 10. La suma de los límites es 6 h 30, y 3 h 37 sin lo que se corta: si algo se va, su límite lo para. Con `--tope 120` no empieza ninguna más después de 2 h.
- **Cada corrida lleva su límite** de tiempo, 8 GB de memoria y 10,5 de los 12 GB de la tarjeta entera: si los pasa, la mata y sigue con la otra, y queda anotado en `resultados\tabla.json`. Probado con corridas de mentira.
- **Antes de cada una y cada 20 s** mira si Gabriel usa la máquina: un python que no sea del libro, VideoFrames o un juego (por su carpeta); `hermes_cli` y el fondo de pantalla animado (wallpaper_engine, que está en la carpeta de Steam) no cuentan. Es lo de `libre.ps1` y `suyos.ps1` de las previas, con los juegos. Antes de empezar mira también que no haya otra corrida del libro ni Blender, que la tarjeta tenga 3,5 GB o menos y esté quieta. Si aparece Gabriel, para y sale con 4; la lona sigue en el último segundo guardado.
- **Lo nuestro corre con una copia del código** (`D:\nudos\viento\comparacion\arbol`, `git archive` de e0fe958): no depende de en qué rama esté un worktree.
- **Si algo falla en la ventana,** lo primero de la tarjeta es corto (la cuerda en libuipc): ahí se ve si libuipc anda.

### Las licencias

Las tres son las dichas: libuipc, Newton y Warp, Apache-2.0; OpenSimplex, MIT. **Lo que no es Apache ni MIT:**
- **Warp** lleva adentro, con licencia propia de NVIDIA, el runtime de CUDA, NVRTC y libmathdx; LLVM, Apache-2.0 con su excepción; y unas pocas funciones en CC0. El gato de ejemplo es CC BY 4.0.
- **libuipc** lleva adentro el runtime de CUDA (NVIDIA), un archivo bajo MPL-2.0 (sacado de Eigen) y, en DLL, hwloc, urdfdom y console_bridge, que son BSD.
- **Newton** trae modelos y texturas CC BY 4.0 y la letra Inter (OFL), que no se usan.
- **numpy** es BSD-3, y pillow, matplotlib, contourpy, cycler, kiwisolver y typing_extensions son BSD, PSF o parecidas.

Nada de esto estorba para una prueba aparte. Si algo entrara al proyecto, lo de NVIDIA se mira antes.

### Lo que dio (1 dic, 20:07 a 20:52)

Las 20 corridas, sola en la máquina, sin cortes y sin pasar ningún límite: 45 min en total, la tarjeta incluida. Cada número sale de `resultados\medidas.json` (`medir.py`); dónde están los picos y los temblores, de `donde.py`.

| | Nuestro | libuipc | libuipc, como viene | Newton (1200 × 20) | Newton (2400 × 20) |
|---|---|---|---|---|---|
| La lona, 24 s | 530 s | 54 s (9,9 veces más rápido) | 29 s (18) | 119 s (4,5) | 194 s (2,7) |
| Memoria y tarjeta | 0,27 GB | 1,1 GB y +0,6 | 1,2 y +0,6 | 0,9 y +0,2 | 0,7 y +0,2 |
| Lo que se mueve la lona | 7,9 d | 7,1 (−10 %) | 7,3 | 8,3 (+6 %) | 7,9 (0 %) |
| La tensión de la cuerda, media | 179 N | 178 | 176 | 202 (+13 %) | 182 |
| Correlación con el nuestro | — | 0,985 | 0,971 | 0,938 | 0,972 |
| Lo menos que se acerca la lona al eje (0,5 d es el radio) | 0,56 d | 0,63 | 0,63 | **0,17** (160 cuadros bajo 0,45) | **0,35** (23) |
| Con el viento fuerte | 0,56 | 0,63 | — | **0,19** (63) | — |
| En calma, lo más rápido | 0,08 d/s | 0,07 | 0,08 | **77** | **4,0** |
| La cinética que queda al calmarse | **10,03 %** | **19 %** | **32 %** | **149 %** (sube) | 4 %, pero la total sube |
| Picos y temblores (lona y cuerda) | **4 y 6** | **114 y 104** | **94 y 130** | **283 y 130** | **204 y 112** |
| Se repite bit a bit | sí | **no** (1,7 d a los 8 s) | — | **no** (10 d); en su modo que se repite, sí, pero 2 veces más lento que el nuestro | — |

**La cuerda pulsada** (6,93 Hz por la fórmula): nuestro, 6,67 Hz y 0,943 por vaivén; libuipc con BDF2 a 1/120, igual que nosotros (6,67 y 0,943), a 1/480, 6,91 y 0,998, y con Euler, 0,33; Newton a 1200, 6,89 y 0,893, y a 2400, 6,93 y 0,945.

**El veredicto, con los criterios fijos:**
- **libuipc: no.** Corre la escena 10 veces más rápido, no atraviesa, la cuerda vibra como la nuestra y la lona se mueve como la nuestra. Pero falla tres: la lona tiembla en 586 de los 900 cuadros del viento, casi siempre adentro (114 picos y 104 temblores, contados como en `calidad`), no se repite bit a bit y tarda más en calmarse. Lo probable es que los temblores vengan del aire, que en libuipc va explícito (su API no deja poner una fuerza implícita en la velocidad), y de que no tiene amortiguación interna. No se probó: no se buscan parámetros. Tampoco se ve en la escena del toldo. Avisó que la rigidez del contacto que le di (10⁸) estaba bajo su rango, y usó 3,3·10⁹ sola.
- **Newton: no.** Falla casi todo: la lona se mete en la cuerda hasta 0,17 d del eje (la atraviesa a medias; nunca queda del otro lado), no queda quieta en calma, la energía sube cuando para el viento y tiembla por todos lados, también la cuerda. Con la mitad del paso mejora, pero sigue fallando, y ya es solo 2,7 veces más rápido. Hecha de cápsulas no llega a su tensión.
- **OpenSimplex: no.** Por paso es de 300 a 1200 veces más lento (684 y 2728 ms contra 2,3: en este Python va sin numba). La versión suelta tiene la divergencia de un campo cualquiera (1,03; la nuestra 0,28), y la rotacional, apenas más que la nuestra (0,29). Gana en la pendiente del espectro: −1,7 y −1,8, contra −6,2 de la nuestra medida igual, porque la nuestra son 64 ondas sueltas. Las intensidades dan igual en las tres. Lo que tarda en viajar 2 m también: 0,60 s, que es lo que toca a 0,8 de la media; el 0,50 que escribí en el criterio estaba mal.
- **Lo nuestro (criterio 3):** en esta escena simplificada, la lona da 4 picos y 6 temblores en el viento, adentro de la lona, y la cinética queda en 10,03 % (el criterio era 10 %). Con los parámetros del toldo, la pieza aprobada da 0 y 0, así que es de la escena simplificada (los resortes que empujan como tiran, sin dobladillo y con la capa de aire pareja). Por el criterio, se le dice a Gabriel y no se toca nada.

### Los guiones (`D:\nudos\viento\comparacion`)

`armar.py` (la escena), `comun.py` (los tiempos, el aire y cómo se guarda), `con_nuestro.py`, `con_uipc.py` y `con_newton.py` (la escena en cada motor), `turbulencia.py`, `correr.py` (el corredor), `medir.py` y `criterios.json`. Para probarlos: `importa.py`, `falsos.py` (corridas de mentira para `medir.py`), `prueba_correr.py` y `prueba_uipc.py`. Lo que sale, en `resultados\`: las corridas, `tabla.json`, `medidas.json` y los registros. `donde.py` dice dónde están los picos y los temblores, `ojeada.py` y `ojeada2.py` dan un vistazo y si se repite, y `resumen.py` resume `medidas.json`.

## Las previas

En `D:\nudos\previas\viento\`, en 960 × 540, con la utilería y el material del video, a velocidad real. Las de hoy duran los 6 s de viento que hay; las nuevas, 15. La cámara hace lo mismo en las dos.

| Previa | Qué mirar |
|---|---|
| `hoy-nudo.mp4` y `nuevo-nudo.mp4` | Hoy, el collar abierto y la cuerda quieta. En la nueva, la esquina de la lona tira del anillo, la cumbrera sube y baja con cada ráfaga, y el nudo, apretado, va con ella sin abrirse ni correrse |
| `hoy-lona.mp4` y `nuevo-lona.mp4` | Hoy la lona se infla una vez y queda quieta. En la nueva, la ráfaga entra por un lado y recorre la lona, el borde bate, y la sombra del árbol se dobla con ella |
| `hoy-lejos.mp4` y `nuevo-lejos.mp4` | La cumbrera que cede, las dos mitades que se mueven distinto y las cuerdas de los lados que tiran |
| `antes-y-ahora-nudo.mp4`, `-lona` y `-lejos` | Las dos a la vez, los primeros 6 s: hoy a la izquierda |
| `secuencia.mp4` | Los tres planos del viento seguidos, con los tiempos de «más presencia» (3,3, 5,6 y 5,7 s) |
| `otra-bandera.mp4` y `otra-tendedero.mp4` | Que sirve en las demás escenas: el mismo código, con un dibujo simple |

## Diseño

### Lo que se ve falso hoy, y por qué

Medido en los cuadros guardados (`medir_hoy.py`, `medir_hoy2.py`, `donde_hoy.py`):

1. **La cuerda no se mueve:** 0,0 d en los 361 cuadros. Al quitar el apoyo, el firme pasa de 100 a 14,8 N y la gaza de 53 a 8, porque `usar` toma el largo de reposo de la cuerda ya estirada.
2. **El nudo cuelga flojo.** El collar (la vuelta del chicote por detrás del firme) queda abierto: nadie tira del chicote. Con la cumbrera tensa ya no se puede arreglar: con 100 N en el firme, 40 N en el chicote no lo mueven. Es lo que dice la voz («entre más tira el firme, más lo aprieta»).
3. **La lona hace un solo movimiento:** un modo explica el 99,3 % de lo que se mueve. Desde los 2,5 s se mueve 0,74 d en promedio, todo por debajo de 1 Hz. El viento es el mismo en todo el toldo y no ve la velocidad de la tela.
4. **El paso del tiempo se come el movimiento:** con Euler, una cuerda tensa de 6,4 Hz pierde el 64 % de su amplitud en cada vaivén.
5. **La cumbrera no cede:** baja 0,2 d. Una cuerda de verdad con 100 N, bajo una lona tensa con 22 a 30 N por lado, baja de 17 a 19 d (unos 15 cm) y sube sola a 135 N.
6. **Las cuerdas de los lados** son rectas quietas, y llegan al poste y al árbol C a 132 y 125 d de alto. Con ellas ahí, la lona no deja la esquina a 140 d: la sube a 161 (`anclas_altas.py`).
7. **El riel del doblez** tira de la lona hacia la cuerda aunque la lona se levante.
8. **La lona da brincos que nadie mide** (`calidad` solo mira la cuerda): al empezar a colocarse, 83 700 d/s²; en el viento, una punta salta a 184 d/s; en «colocar el toldo», 31 temblores.
9. **Lo que está bien quieto:** el árbol A cedería 0,07 d con 150 N, y el poste, unos 0,8 con 100 N. No hace falta moverlos: lo que cede el poste entra en la rigidez de su cuerda.

### Lo que elegí

**1. Todo en el mismo Newton** (`Conjunto`). La cuerda fina con su contacto (1303 nodos), la cumbrera del nodo 0 al árbol B (164 nodos, de 0,2 a 4 d), la lona (2025 vértices), los anillos de los prusiks (resortes que solo tiran) y las dos cuerdas de los lados. La lona y la cumbrera se tocan con IPC (arista con arista y vértice con triángulo, con CCD y roce), no con el riel: no se atraviesan nunca, y si la lona se levanta, no tira. Se compararon tres caminos:

| Camino | ¿Estable? | Costo | Error |
|---|---|---|---|
| **El mismo Newton** | Sí: de 3,5 a 4,5 iteraciones por subpaso, sin fallas | 1,0 s por cuadro, la escena entera | — |
| En pasadas, con las piezas de hoy: la tela con la cuerda quieta, y la cuerda con la fuerza de la tela | Con 1 pasada tiembla (14 600 d/s²); con 2 se va en 7 subpasos; con 20 y relajación 0,1 converge | 7,3 s por subpaso: unas 100 veces más | 0,4 N al converger |
| Primero el toldo sin el nudo, y después el nudo solo, movido por él | Sí | 0,9 y 0,25 s por cuadro | La tensión, 54 N de error medio (de 210); el nudo, hasta 0,7 d. El nudo cede, y el toldo sin él no lo sabe |

La cuerda pesa 0,1 kg y la lona 1,35: por eso las pasadas se van (la masa agregada). El tercero sirve para las demás escenas si al nudo lo mueve una corrida que ya lleva un nudo: con la corrida entera moviéndolo, el error es 0,02 d y 5 N.

**2. El viento** (`Campo`): la velocidad del aire en cada lugar y en cada instante, función del tiempo y con semilla fija.
- La media con su perfil logarítmico (4,2 m/s a 1,9 m: brisa moderada).
- Las ráfagas, cada una con su hora, su fuerza y su ancho, con la forma de la norma IEC 61400-1 (afloja un poco, sube, afloja): llegan por un lado y cruzan la lona en poco más de 1 s.
- La turbulencia: 64 modos con el espectro de von Kármán, de 0,45 a 14 m, sin divergencia, que viajan con el viento. Intensidades de 0,20, 0,15 y 0,11 (a lo largo, de través y vertical). El viento va a 60° de la cumbrera, del árbol A hacia el B: de frente a la cámara no se vería.
- 15 s con cinco ráfagas, puestas para los tres planos: en 2,5, 5,1, 7,8, 10,9 y 13,5 s.

**3. El aire** sobre cada vértice de la lona, con la velocidad relativa: presión ½ρ·1,2·|v|·vₙ por su normal y un poco de arrastre. La lona mueve con ella una capa de aire de 0,3 m (su masa agregada, 0,33 kg/m², más que los 0,15 de la lona): sin ella se mueve como papel. Sobre la cuerda, el arrastre de un cilindro (a 8 m/s es 1,5 veces su peso). Va implícito en la velocidad, así que no inestabiliza.

**4. La lona** (`Lona`): la malla de hoy con celdas de 7 cm (42 en vez de 28), los resortes con el ancho que les toca y el dobladillo en el borde, más blandos al comprimirse (una lona no empuja, se arruga), y la flexión isométrica de Bergou, que es lineal. La amortiguación interna, de 10 ms: con 1 ms, la lona tiembla (27 temblores en 8 s). El roce con la cumbrera, 0,6.

**5. El tiempo, con BDF2** (a 1/120 s) en vez de Euler: a la cuerda de 6,4 Hz le queda el 95 % en cada vaivén, en vez del 36.

**6. El nudo.**
- **Se peina antes de tensar** (fase nueva, «peinar»): una mano sostiene el firme a 10 d del nudo y la otra tira del chicote hasta 30 N. El chicote sale 12 d y el collar abraza el firme. 2,3 s, sin brincos, sin fallas. (En las previas, el firme iba con 13 N y el chicote salía 7; suelto queda más apretado.)
- **La cumbrera se tensa con 140 N** (hoy 100): con el nudo peinado, el largo queda a +0,49 % del reposo.
- **El largo de reposo pasa de «tensar» a todo lo que sigue:** la cumbrera no olvida su tensión.
- **El apoyo se quita apenas tensa,** mientras la cámara no mira, y bajándolo despacio: de golpe, la punta del chicote da un brinco.
- **De cerca** se ve (en las previas): la cumbrera que sube y baja 3,1 d en el prusik con cada ráfaga, el nudo que va con ella 2,0 d, la punta del chicote que se mece. La gaza no se cierra (del nudo al eje del tronco, de 34,00 a 34,14 d) ni se corre (0,04 d en 15 s), y en los 151 cuadros contados están los 7 cruces de la ficha en su orden (en el plano del nudo: colgando, desde arriba, se ven otros).

**7. Lo demás.** El toldo se coloca con las mismas manos de antes, y también en el conjunto: la lona sola al levantarla y extenderla (la cuerda está quieta), y acoplada desde que baja («bajar», 3 s). Antes de bajar se queda quieta 0,5 s, y mientras está en las manos lleva más amortiguación (20 ms, y la cuerda 10), para que al apoyarse no tiemble. «Tensar el toldo» (4 s): las cuerdas de los lados salen colgando con su comba, se acortan hasta 26 N, los prusiks se corren hasta 30 y las manos sueltan. Así el viento empieza de un estado al que se llegó sin cortes.

### Los módulos

**Lo general (sirve para las demás escenas):**
- `nudos/fisica/viento.py`: `Racha`, `Campo` (`velocidad(P, t)`), y el aire sobre la lona y sobre la cuerda.
- `nudos/fisica/conjunto.py`, sobre `acoplado.py` de T21e: `PiezaCuerda`, `PiezaLona`, `Union` (solo tira, o con fuerza máxima: una mano), `Suelo`, `ContactoCuerda` y `ContactoTela`, `Conjunto.paso` (BDF2; un subpaso que no converge se parte en dos), y `correr` y `comprobar`, que dan los cuadros a 60 por segundo con sus subpasos y los revisan.
- `nudos/fisica/tela.py`: `Lona` y `malla_rect` (la bandera, la ropa). Se fueron `Tela`, `Riel`, `Cilindros`, `Pegada`, `Viento` y `rafagas`.
- Un detalle que costó encontrar: la energía se calcula sobre lo que se mueve en el subpaso. Con las posiciones enteras pasa de un millón, y su redondeo traba la búsqueda en línea (de 1 iteración a 79).

**Lo del toldo** va en su propio archivo, `nudos/toldo.py` (el diseño lo ponía en `practica.py`, que ya lleva la mesa): `peinar`, `tensar`, `quitar_apoyo` (el apoyo baja despacio), `doblar`, `extender`, `bajar`, `tensar_el_toldo`, `soplar` y `comprobar`. De `practica.py` se fueron `tensar`, `quitar_apoyo`, `_cumbrera`, `toldo` y `colocar_el_toldo`; queda `atar_en_el_arbol`, que ata el nudo.

**La suma de bloques de T21e.** No se cambió `acoplado.py`: lo que le faltaba va en `conjunto.py`, que usa su `MallaAcoplada` tal cual, con sus candidatos guardados (son la mitad del tiempo). Son las uniones entre piezas, varias mallas, cada una con su distancia, su rigidez y su roce, BDF2, el aire de la cuerda y un Newton propio, con SuperLU en modo simétrico. Un `Cuerpo` de T21e entra en un `Conjunto` (`bloques=[…]`) y da lo mismo que `SistemaAcoplado` (a 1e-3 d en 6 subpasos, con una prueba): sirve para el farol que se mece.

### Las pruebas

Cada fenómeno, contra su fórmula. Están en el repositorio, con telas chicas (`test_viento.py`, `test_conjunto.py`, `test_tela.py`), y además: que la lona no atraviesa la cuerda y que `comprobar` ve cuando lo hace; el roce, con una fuerza de lado de 0,4 veces el peso (con 0,6 se queda, con 0,2 resbala con su aceleración); que el paso partido en dos y el paso que cambia de largo dan lo mismo que deben; que da lo mismo dos veces; y las fases del toldo de prisa, con lo que entrega y cómo se guarda (`test_toldo.py`). Los números del prototipo:

| Fenómeno | El prototipo | La fórmula |
|---|---|---|
| Una cuerda tensa de 5,5 m, con 100 N | 6,34 Hz (1/240 s) y 6,18 (1/120) | 6,37 |
| Lo que le queda en cada vaivén | 0,993 y 0,953 (Euler, como hoy: 0,356) | 1 |
| La presión dinámica: 1 m² a 8 m/s, de frente y a 22° | 42,24 y 15,82 N | 42,24 y 15,82 |
| Una placa que va con el viento | 0 | 0 |
| La caída terminal de una lona suelta | 1,493 m/s | 1,493 |
| Una membrana tensa, con 0, 0,15 y 0,30 m de aire | 6,51, 4,50 y 3,65 Hz | 6,43, 4,44 y 3,59 |
| El campo: intensidad, pendiente del espectro, y cuánto tarda en viajar 2 m | 0,183, 0,146 y 0,105; −1,81; 0,50 s | 0,18, 0,14 y 0,10; −1,67; 0,50 |
| Sin viento, la escena vuelve al reposo | La energía cinética baja de 4,5 a 0,01 N·d en 9 s; la lona queda a 2 d de donde empezó y la cumbrera a 0,5 (el roce) | — |
| La misma corrida dos veces (la escena entera con la lona de 28 celdas, 1,5 s) | Igual bit a bit, con uno o con varios hilos de BLAS | — |
| La lona y la cumbrera no se atraviesan, ni en un cuadro ni de uno al siguiente (`atraviesa.py`) | 0 veces; lo menos, 0,527 d entre la lona y el eje | 0,5 |
| La cuerda no se asoma por encima de la lona ya suavizada por el render (`asoma.py`) | 0 cuadros; lo menos, 0,62 d | 0,5 |

### Lo que cuesta

- **El motor,** con Blender dibujando al lado (con la máquina libre, el viento fueron 16 min): peinar, 44 s; tensar, 66 s; quitar el apoyo, 73 s; levantar y extender la lona, 1,7 min; bajarla, 2,9 min; tensarla, 3,4 min; y el viento, 23,5 min. Con el atado, «En la práctica» entera son 55,7 min con Blender al lado (el atado, 25,6; solo en la máquina, 16); antes eran 51.
- **El render:** casi lo mismo por cuadro. Cada segundo de más ya estaba contado en «más presencia».
- **El disco:** la lona pasa de 961 a 2025 vértices; la pieza guardada, comprimida, pesa 102 MB.

### Riesgos y plan B

- **La lona se corre de lado sobre la cumbrera con las ráfagas** (hasta 4,8 d con este viento). Es física (el roce no alcanza), pero si pasa de unos 6 d, el suavizado del render deja ver la cuerda: se vio con un viento más fuerte (10 d, en el 20 % de los cuadros). La escena comprueba que no pasa de 6 (`toldo.CORRE_LONA`), y `asoma.py` lo mira en la lona suavizada. Plan B: aflojar las ráfagas, o un `Shrinkwrap` por fuera de la cuerda en el render.
- **El largo a ±0,5 %:** con viento, la cuerda se estira de verdad (284 N son un 1,4 % en el firme). La escena comprueba que el largo de reposo de cada tramo es el mismo de principio a fin, y que en cada fase el largo no cambia más de un 0,5 % (al tensar la cumbrera, +0,48; con el viento, +0,31).
- **`calidad` con viento:** una lona que bate acelera más que un brinco (360 d/s² son 0,3 g). Para la lona y las demás cuerdas valen los picos y los temblores; los brincos, para lo que se ve de cerca (peinar, tensar y el viento, del prusik al chicote). Si algo de eso no da cero, es una falla de la escena.
- **Newton se traba en un subpaso:** se parte en dos, como `_subpaso`.
- **Si el acople entero dejara de salir:** el tercer camino, con el toldo y un nudo aproximado, y el nudo aparte. Mover la punta de lo simulado de lado, como propuso T21e, no alcanza: la gaza sujeta el nudo de lado como una V (abajo, en «Lo medido»). Si hubiera que moverla a mano, es hacia abajo.

### Qué huellas cambia

- **Los 36 modelos y el atado del video: no cambian.** En la huella de los modelos entran 28 módulos (`cache.cierre("nudos.construir")`), y de `fisica/`, solo siete: `asentar`, `contacto`, `integrador`, `manos`, `materiales`, `solidos` y `varilla`. En la del atado entran además `atar`, `calidad` y `usar`. No se tocó ninguno de los diez. Los errores con cuerpos (`video.CODIGO_FALLAS`), tampoco.
- **«En la práctica»:** la huella del toldo es `video.CODIGO_TOLDO` (practica, diagnostico, toldo, tela, viento, conjunto y acoplado), y la de la mesa y la repisa, `CODIGO_PRACTICA` (practica, utileria y diagnostico): **cambiar el viento no vuelve a atar la mesa ni la repisa, y cambiar la utilería no vuelve a atar el toldo** (56 min; su motor no la usa, y hay una prueba de eso). Esta vez la mesa y la repisa sí, porque `practica.py` cambió.
- **Las copias apretadas de la utilería** (`utileria._huella_apretado`, que lee todo `nudos/fisica/*.py`): las cuatro se vuelven a construir.
- **Los cuadros dibujados de «En la práctica»** (`armado.CODIGO_PRACTICA`), cuando cambie `utileria.py`.

### Las escenas con viento de los 36

De la tabla de T22a y la de `tasks/t/practica.md`. «Con lo mismo»: sale con `Campo`, `Lona` y `Conjunto` como están. Con * van los que ya nombran el viento en su escena; en los demás, el motor puede tirar sin que la voz lo diga.

| Corrida | Nudos | Qué mueve el viento | ¿Sale con lo mismo? |
|---|---|---|---|
| **El toldo** (comedor) | As de guía* | La lona, la cumbrera y el nudo | Sí: es esta |
| | Tensor, prusik, pescador doble, vuelta de escota, simple | Lo mismo: el tirón del toldo llega a su nudo (B, el anillo, la cuerda del árbol C, la del poste) | Sí: la misma corrida mueve cada nudo aparte (0,25 s por cuadro). La escota y el prusik piden dos grosores (`ContactoCompuesto`) |
| | Ocho doble | El farol que se mece bajo la cumbrera | Falta un cuerpo rígido colgado (los cuerpos de T21e) |
| | Refuerzo de cabo | Solo la lona de fondo | Sí |
| **La tienda** | Pescador*, media llave y dos cotes*, tensor ajustable*, liberación rápida | La pared de la tienda tira del viento | Sí la lona y los vientos; faltan los palos (rígidos) y una corrida de la tienda entera |
| | Presilla de alondra | La linterna que se mece | Falta el cuerpo colgado |
| | Cabeza de turco, ballestrinque | La pañoleta; la cuerda del perímetro | Sí, de fondo: no tira del nudo |
| **La bandera** (asta) | Nudo aguja*, vuelta de cornamusa* | La bandera tira de la driza y gira con el destorcedor | Sí: probado (`otra-bandera.mp4`, 0,15 s por cuadro). El destorcedor pide una unión que gira |
| | Amarre redondo* | La bandera mueve el asta | Sí, con el palo como una varilla de madera |
| | Ocho | La driza suelta, de fondo | Sí |
| **El tendedero** (árboles) | Margarita, mariposa alpina* | La ropa y lo colgado tiran de la cuerda | Sí: probado (`otra-tendedero.mp4`, 0,06 s por cuadro). La taza y el farol piden el cuerpo colgado |
| | Puño de mono | La cuerda que cuelga de la rama | Sí, de fondo: el arrastre en la cuerda |
| **La lona de la leña** | Fugitivo* | La lona se levanta y tira de la cuerda | Sí, con el contacto de la lona con los troncos (`ContactoTela` con sólidos) |

Son **cinco corridas** para 18 nudos en los que el viento tira del nudo, más 5 en que solo mueve el fondo. Los otros 13 no llevan viento (la cocina, el fogón, el arroyo, el almacén y los troncos de la leña).

## Lo medido

**Con el código** (`y42`: la escena entera desde el nudo atado guardado, con las anclas a 94 y 87 d y la lona de 42 celdas, en dos corridas seguidas: hasta quitar el apoyo, y de ahí al final; `otra_vez.py`, `cerca.py`, `asoma.py`):

| | Las previas (e42y) | El código |
|---|---|---|
| Fallas de la escena | — | 0 |
| La cuerda simulada, en todas las fases: picos y temblores | 0 y 0 | 0 y 0 (340 d/s² en el viento) |
| Lo que se ve de cerca: brincos | 0 (163 d/s² del prusik al chicote) | 0 (207 d/s² en el mismo tramo, 314 desde el ojal) |
| La lona: picos y temblores al colocarla, al tensarla y en el viento | 31 temblores al colocarla (la de antes); 0 y 0 en el viento | 0 y 0 |
| Las esquinas de los lados | A 124 y 123 d (1 m): iban las cuerdas a 50 y 40 cm | A 139 y 138 d (1,1 m) |
| La tensión del firme junto al nudo | De 178 a 312 N | De 165 a 284 N |
| El nudo y el prusik se mueven | 2,0 y 3,1 d | 1,7 y 2,6 d |
| El nudo cambia de forma (rms) | — | 0,25 d |
| Lo que se mueve la lona, en promedio | 6,6 d | 6,4 d |
| La lona se corre sobre la cumbrera | 4,5 d | 4,8 d |
| Las cuerdas de los lados | De 19 a 43 N y de 24 a 84 | De 18 a 37 N y de 25 a 77 |
| La cuerda por encima de la lona ya suavizada | 0 cuadros; lo menos, 0,62 d | 0 cuadros; lo menos, 0,61 d |

Al nudo le llega un 8 % menos que en las previas, y se mueve un 18 % menos. Cambiaron dos cosas a la vez, las anclas más altas (la lona va un poco más plana) y el nudo más apretado, y no las separé. Los 7 cruces de la ficha están, en su orden, en los 151 cuadros contados: en 141 desde una misma dirección, y en los otros 10 a 4° de ella.

**La corrida de las previas, con el prototipo** (`e42y`: 15 s de viento desde el estado a que llegan las fases acopladas; `medir_corrida.py`, `cerca.py`, `asoma.py`, `cruces_nudo.py`, `cuanto.py`, `vida.py`):

| | Antes | Las previas |
|---|---|---|
| La cuerda simulada: brincos, picos y temblores | 0, 0 y 0 (no se mueve) | 0, 0 y 0 (324 d/s² como mucho; de cerca, 163) |
| La lona: picos y temblores | 2 y 1 en el viento (31 temblores al colocarla) | 0 y 0 |
| Lo que se mueve la lona, en promedio | 0,74 d desde los 2,5 s | 6,6 d |
| Modos que hacen falta para el 99 % | 1 | 10 |
| La tensión del firme junto al nudo | 14,8 N, siempre | De 178 a 312 N, 206 de media |
| El nudo y el prusik se mueven | 0 | 2,0 y 3,1 d |
| La cumbrera baja | 0,2 d | 15,3 d en calma y hasta 36 en la ráfaga más fuerte |
| La fuerza del aire sobre la lona | Hasta 12 Pa parejos | 18 N de media, 73 como mucho |
| Las cuerdas de los lados | Quietas | De 19 a 43 N la del poste y de 24 a 84 la del árbol |
| `comprobar` (nada se atraviesa) | 0 fallas | 0 fallas |
| El largo de lo simulado | Igual | ±0,37 % |

La cumbrera (fuera del cuadro de cerca) y las cuerdas de los lados sí pasan del umbral de brinco (hasta 795 y 2400 d/s²), sin picos ni temblores: la del poste afloja y tensa con cada ráfaga.

**Las fases acopladas** (`e42-fases.npz`, 8 s): la lona baja sobre la cumbrera con la cuerda sintiéndola (comba de 1 a 15 d, el firme de 135 a 150 N), 0 temblores en la lona y la cuerda fina por debajo de 345 d/s² desde que se asienta.

**Las medidas de T21e, comprobadas** (`comprobar_t21e.py`, con los cuadros guardados y con el motor: la cuerda con su nudo peinado, sin la lona):

| Lo que midió T21e | Lo que da |
|---|---|
| A 100 N la cumbrera está estirada un 0,50 % | Sí: 0,499 % (99,7 N) |
| De 60 a 100 N a lo largo, la punta se mueve 0,24 d y el nudo menos de 0,1 | Un poco más, porque el nudo y la gaza también ceden: la punta 0,44 d, el prusik 0,25 y el nudo 0,11. Igual no se ve |
| 15 N de lado en el prusik lo corren unos 11 d | Menos: 6,7 d en x = −260 (donde va hoy la esquina) y 3,1 en el prusik a 25 cm, con la cumbrera entera a 100 N |
| La cuerda cuesta 1,1 s por cuadro y la tela 1,3 | Con el motor de hoy. Aquí, la cuerda sola 0,25 s y toda la escena de 1,0 a 1,8 |
| Colgando, desde arriba, da 6 cruces en vez de 7 | Sí. En el plano de la ficha son 7, en su orden, en 151 cuadros de 151 |

**Lo que se ve en el nudo es la fuerza hacia abajo, no la de lado.** Los mismos 15 N hacia abajo corren el prusik 6,4 d y el nudo 4,1; de lado, el prusik 3,1 y el nudo 0,5: las dos patas de la gaza, separadas por el tronco, lo sujetan como una V. Es lo que pasa en las previas: el nudo se mueve 2,0 d hacia abajo, 0,4 de lado y 0,1 a lo largo.

**Lo que no salió bien,** para no repetirlo:
- Tirar del chicote con la cumbrera ya tensa no peina el nudo: hay que hacerlo antes (13 N en el firme).
- Con la media en 4 m/s, la turbulencia 1,25 veces y el viento a 50°, la lona se corrió 10 d y la cuerda se asomó en el 20 % de los cuadros.
- La bandera bate bien a la vista, pero su borde libre cuenta 122 temblores en 600 cuadros: pide su propio ajuste (más celdas, más amortiguación o un subpaso más corto).
- El chicote casi no se mece con el viento: 11 cm de cuerda de 8 mm son rígidos (0,6 d a 5 m/s). Se mueve con el nudo.
- En las previas, el tensor del árbol B está quieto y se ve un quiebre de 3 a 4 d donde llega la cumbrera.
