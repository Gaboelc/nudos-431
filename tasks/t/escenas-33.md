# Las escenas de «En la práctica» de los 33, en el motor

## Objetivo

Que cada uno de los 33 nudos que no son pilotos tenga su escena de «En la práctica» movida por el motor: las fases que sus planos le piden (apretar, viento, colgar, tensar, correr, izar…), para que en T19 ningún plano se quede quieto. Hoy el motor no tiene la escena de ninguno de los 33: el montaje deja el hueco con los tiempos de los planos (`planos.horario` con `ap` None), y un plano sin su fase dura lo mismo, quieto.

Gabriel (21 dic): «Es que quiero terminar esto lo más pronto posible, entonces me gustaría acelerar las cosas», y «Acelera con este plan, con las sesiones nuevas como te dije». En `docs/decisiones.md`, «Acelerar: varias sesiones con el motor a la vez, y sesiones nuevas». Lo que es «más presencia» (la voz explica por qué y se ve el resultado en uso) está en `tasks/t/practica.md` y en `docs/decisiones.md`.

## Estado

Abierta el 21 dic. Lo que hay:
- **Los planos de los 33, aprobados** (9 dic, `tasks/t/planos-33.md`): cada escena con sus `PLANOS`, su `REEL`, sus tomas y su lugar aprobado, en `nudos/planos.py`. **«Las fases que cada escena le pide al motor (T21e)»**, en ese archivo, dice escena por escena qué fases van, a qué velocidad y cuánto duran: es el pedido de esta sesión.
- **Las escenas de los tres pilotos, hechas y aprobadas** (T21e, `tasks/t/t21e.md`): el as de guía en el árbol del comedor (`nudos/practica.py`, `nudos/fisica/tela.py`), la mesa del amarre cuadrado (`practica.mesa_de_campamento`), la repisa (`nudos/repisa.py`) y el viento. Son el modelo a seguir y las piezas que se reusan.
- **Los guiones de los 33**, en sus especificaciones, aprobados por Gabriel (28 nov).

Avance (21 dic), en `nudos/escenas33/`: la pieza 0 (`puesto`: el atado en su lugar, con la cola que cae), la 1 (`tensar`) y la escena del ballestrinque en el perímetro (`perimetro`), con su previa (`previa`). El enchufe de `video.practica` está cerrado (`EN_EL_VIDEO` vacío) hasta que exista el dibujo en su lugar. Gabriel vio la previa 3: «En varias zonas la cuerda que ve cortada». Lo que la cortaba, y que ya no está:
- la comba se restaba como una parábola, cuya pendiente en las puntas le ganaba a la dirección con que la cuerda sale del nudo: ahora va con pendiente cero en las puntas (`puesto.curva`);
- con asas cortas y una curva larga, la cuerda doblaba de golpe al salir del nudo: ahora las asas se alargan hasta que no dobla más cerrado que `puesto.RADIO`;
- la cuerda se cortaba en seco contra la tierra: ahora se asienta doblando (`puesto.tierra`);
- las direcciones de las juntas se medían en la ficha y no en la cuerda del mundo; la mano empezaba a llevar la cuerda con la cola todavía colgando; la cola acomodada se remuestreaba a 1 d; y la mano del motor doblaba la cuerda de golpe donde la toma (`puesto.redondear`).
La medida es `puesto.quiebre` (el ángulo más grande entre tramos vecinos) y `puesto.quiebres`, que la toma en cada cuadro, en cada cuerda y en cada junta. Un ángulo de más de `QUIEBRE` (25°) es una falla. Lo que mide en los cuadros del atado mismo va aparte, sin falla: es de ese atado.

Gabriel aprobó la propuesta, partiendo del atado guardado (21 dic). La escena 2, la presilla de alondra con la linterna (`linterna`), estrena la pieza 2 (`colgar`):
- la mano sube la linterna desde la tierra;
- las patas bajan por debajo de la barra, con holgura;
- al soltarla, el motor la baja con 8 N como mucho, hasta que el cordón aguanta.

Queda 1,5 d más abajo que la copia del lugar, porque el cordón cargado se endereza.

**Cómo va cada escena (21 dic):**
- **Perímetro (ballestrinque):** su dibujo en Blender, aprobado por Gabriel («Apruebo»). Las demás se dibujan igual cuando él apruebe cada una. Sus mallas ya están borradas.
- **El dibujo en Blender espera** (gestora, 21 dic), también el del saco: varias piezas de `D:/nudos/cuadros` son viejas. El atado las vuelve a atar en carpetas nuevas; al llegar cada una se rehace la previa sencilla y se dice en qué cambia frente a la aprobada.
- **Tensor ajustable:** aprobado con cambios. Hechos: el chicote por debajo en el cruce 8 (pieza `tensor-ajustable-21dic`), el nudo que se cierra al tensar (corre 14,6 d) y, con la línea tensa, el firme derecho hasta el nudo (`tensor._onda`, `tensor._enderezado`). La pieza definitiva es `tensor-ajustable-21dic-c`, sin las ondas del paso 2: entra sin fallas (quiebre 14,6°). Por decidir: en «tensor-cerca» el nudo corre 14,8 d y queda en el borde, y en el vertical se sale; `tensor.siguiendo` es la toma que va con él (sin conectar en `escena` hasta el sí). Las dos se le mandaron a la gestora el 22 dic (`tensor-cerca-A-B.png`, `tensor-previa-6-B.mp4`). Si es la B, la junta del nudo con la línea entra en el cuadro: `X` tiene que llevar un pedazo más de la línea. **A Gabriel se le muestra una sola vez, sin esas ondas** (gestora, 21 dic), con las dos ampliaciones del remate (`tensor-remate.png`). Cuando llegue la pieza se rehacen el tensor y el amarre redondo.
- **Aprobadas, con el nudo viejo:** el saco (el chicote quedaba en el aire; en el dibujo final, las vueltas pegadas a la tela de la boca) y el perímetro (cambia el movimiento del ballestrinque).
  - El saco va con `constrictor-21dic-b` (la carpeta `constrictor-21dic` tiene una esquina de 63° en el chicote; no se usa). `saco-previa-4.mp4`, aprobada por Gabriel («Apruebo», 21 dic). Falta el dibujo final, con las vueltas pegadas a la tela.
  - En el dibujo, la tela del cuello es blanda (`saco.tela_del_cuello`, `saco.tela_suave`, `dibujo.telas_de`, y `con_telas` en `render/blender/lugares.py`): en cada cuadro se abomba y las vueltas la hunden, sin entrar en la cuerda ni más adentro que el saco de siempre. Aprobada por Gabriel («Apruebo», 21 dic, `saco-tela-antes-ahora.png`). En movimiento no tiembla (`saco-tramo.mp4`); 0,63 s por cuadro a 960 × 540, así que los 546 cuadros son unos 7 min. Falta dibujarla entera, cuando la gestora dé la tarjeta.
  - Desde el 22 dic va con `constrictor-21dic-c` (Gabriel: «Apruebo», el apretado sin el salto): los mismos pasos, y el apretado dura 2,1 s en vez de 1,5. La escena queda en 30,8 s y su previa en 18,8, con las mismas tomas y sin fallas (`saco-c-dev.pkl`). El chicote dobla 25,5° en el cuadro 1508, en el apretado del atado (el límite es 25; antes de `levantar` no cuenta como falla). Sigue: 2 s del paso 2 dibujados y, si la tela no tiembla, la escena entera a 960 × 540, 30 por segundo y 16 muestras.
- **Linterna:** rehecha con `presilla-de-alondra-21dic` (`linterna-previa-2.mp4`, con `linterna-antes-y-ahora.png`): los mismos cruces, el nudo más pegado al palo, los pasos 3 y 4 más cortos. Aprobada (Gabriel, 21 dic); el cordón se queda cerrado, sin nudo («Dejarlo así»). Los cruces de un apretado sobre un palo se leen por la distancia real a él (`al_dia._leidos_apretado`): por el dibujo salían mal leídos.
- **La margarita, con el nudo nuevo** (`margarita-21dic`): sus dos puntas van en la línea del tendedero (`tendedero.en_linea`); con el giro de la copia del lugar, la cuerda tensa hacía un quiebre de unos 2 d a cada lado. En el lugar no hace falta: `lugares._poner_largo` recorta la cuerda junto al nudo y, medida, se aparta 0,2 d de la línea como mucho. `tendedero-previa-2.mp4`, mandada a la gestora el 21 dic. La pieza hace ondas al empezar los pasos 3 y 5 (`margarita-ondas.png`): la gestora decide si el atado las quita antes de mostrarla. Desde el 22 dic va con `margarita-21dic-b`, sin ondas (al armarla, con `NUDOS_MOTOR=1`; si no, avisa que las poses son otras). En vertical, `margarita` y `margarita-punta` se alejan para que quepa entera, y la cámara entra con el doblez del paso 2 (`entra`): lo ve Gabriel con la previa nueva (`tendedero-previa-3.mp4` y `tendedero-vertical-3.mp4`). En horizontal, `margarita-punta` mira ahora al medio del nudo, para que el seno no se salga (lo pidió la gestora). En `largo-lejos` vertical no caben los dos árboles: más lejos, la cámara llega al fondo.
  - **Cerrada** (Gabriel, 22 dic: «Apruebo con el arreglo», con `tendedero-previa-3.mp4` y `tendedero-vertical-3.mp4`). El arreglo: también en horizontal la cámara entra con el doblez del paso 2 (`entra_ancho` en `planos.TOMAS`; `tendedero-entrada-tira.png`). En vertical, la toma de lejos queda sin los árboles.
- **Trípode:** aprobado por Gabriel («Apruebo», 21 dic) con `tripode-previa-2.mp4` (c927794). Queda como está, también el chicote largo del final. Falta el dibujo en Blender, en la ventana que dé la gestora.
- **Diagonal:** aprobado por Gabriel («Apruebo», 21 dic) con `diagonal-previa-2.mp4` (c927794), visto por detrás. Queda como está. Falta el dibujo en Blender, en la ventana que dé la gestora.
- **Simple en el ojal:** aprobado por Gabriel («Apruebo», 21 dic) con `ojal-previa-5.mp4`, ya con la cuerda atada al poste: al atarlo se ve desde arriba y en el final la lona se ve todo el viento (32–49° de la cámara). Queda como está. Falta el dibujo en Blender.
- **Ocho en la roldana:** la A1 (Gabriel, 21 dic), la driza sola. Con su previa (`roldana-previa-5.mp4`), mandada a la gestora. El ocho flojo se ata 1 d apartado del palo y con su centro donde mira «ocho» (`roldana.al_atar`): antes entraba 0,9 d en el palo y se salía del cuadro.
  - La cámara mientras corre sigue al ocho (Gabriel, 21 dic: «A»): la toma «roldana» del plan `correr`, que da `roldana.siguiendo` en `datos["sigue"]`. `previa.camaras` la pasa al vertical, como a las demás tomas que siguen algo. Al conectar el video, usar `previa.camaras`, no la toma quieta.
  - El final (Gabriel, 21 dic: «A»): «roldana», con el ocho topado, y un corte a «asta-entera» (planos «topado» y «lejos»). La previa final espera el ocho con la cola abierta.
  - La esquina del chicote al final del paso 2 (42° en 1 d) viene de la pieza atada (`ocho-esquina.png`).
- **Ninguna bandera toca el suelo,** ni al subir ni al bajar: vale también para el nudo aguja, la vuelta de cornamusa y el amarre redondo.
- **Las cuerdas terminan en un nudo** (Gabriel, 21 dic: «A, pero también el perímetro»), en `nudos/escenas33/puntas.py`; lámina `puntas-con-nudo.png`:
  - Tendedero (los dos árboles) y poste del simple: media llave y dos cotes. Anilla del tensor: el nudo de liberación rápida. Es la especificación de la ficha con el radio del poste del lugar (`ficha_en`), apretada sin el motor: `construir` comprueba los cruces de cada paso, y las pruebas los leen otra vez en la copia ya puesta. No usa el atado del motor, así que no trae el zigzag de la cola.
  - En la anilla, el poste de la ficha es de radio 0,5 d, el menor que admite; el alambre es de 0,25 y la cuerda lo toca por adentro.
  - El firme de la media llave toca el árbol de lado. El tendedero va por la línea que cruza por el medio entre los dos ejes (`puntas.tendido`): la margarita no se corre (0,2 d) y la ropa sigue a la cuerda.
  - Perímetro, estaca 1: dos ballestrinques, el del principio arriba y el del final abajo, cada uno con su chicote. Al revés, el chicote que colgaba mientras se ataba pasaba por el otro nudo.
  - El lugar lleva los mismos: `lugares._poner_largo`, `_poner_perimetro` y los ocho vientos de la tienda (`_poner_vientos`). El poste del simple está en el comedor de los pilotos, que no se toca: ahí el nudo lo pone solo la escena.
  - Medido: nada entra en el árbol, el poste ni el alambre, la cuerda no se mete en sí misma (1,0 d o más) y no hay quiebres. Previas hechas: la del simple (aprobada, `ojal-previa-5.mp4`) y la del perímetro (`perimetro-previa-5.mp4`). Faltan la del tendedero, la del tensor y las fotos del lugar.
  - Perímetro aprobado con la toma B (Gabriel, 21 dic: «B, más abajo»): la mira de «perimetro-lejos» baja a −20 d. En el horizontal y en el vertical, la estaca 1 y sus dos chicotes quedan enteros (`perimetro-final-B-formatos.png`).
  - Los vientos de la tienda van derechos, con el tensor de la ficha (Gabriel, 21 dic: «Sí, cámbialos»): `_poner_vientos`.
- **Amarre redondo:** Gabriel eligió los vientos atados arriba («A, atados arriba», 21 dic). Escrito en `redondo.py`: se ata acostado hacia −60°, entre dos estacas; el otro amarre; el asta se levanta girando 60° sobre sí misma y entra en su hoyo; los vientos cuelgan y se arrastran, y cada uno se ata a su estaca con el tensor en cámara rápida y se tensa; la bandera sube desde donde la mano alcanza la driza. Con su previa (`redondo-previa-1.mp4`, 41 s, sin fallas), mandada a la gestora. Se arma con `redondo.escena(…, tensor="D:/nudos/cuadros/tensor-ajustable-21dic")`: con el del 14 dic se detiene.
  - La toma mientras el asta se para: «A, de lejos» (Gabriel, 21 dic). «asta-se-para» en `TOMAS`, más atrás, con el asta entera y las tres estacas; en `PLANOS`, «parar el asta» es un plano propio («parar»), después de «por-que». Previa 2: `redondo-previa-2.mp4`. Escena aprobada («Apruebo la escena del amarre redondo así», 21 dic): no se cambia la cámara. Con el tensor definitivo se ve igual (`redondo-tensor-antes-ahora.png`): queda aprobada.
  - Los vientos, sin codos: los cotes de la media llave (`redondo.inclinado`) y el tensor (`redondo.tensores`) se inclinan con la línea tensa, y los chicotes de arriba cuelgan (`redondo.chicote_colgado`). Antes la línea doblaba 58° junto al palo y 37° junto a la estaca.
  - Los vientos del lugar «asta» son los de `asta-vientos-propuesta.png` (Gabriel, 21 dic): derechos, sin codos, con los chicotes caídos y el tensor terminado de la ficha (`lugares.tensor_de_la_ficha`). Las fotos del lugar se rehacen una sola vez, con las puntas que Gabriel apruebe.
  - Por decidir: lo mismo en los siete vientos con estaca de la tienda (`tienda-vientos-antes-ahora.png`). Cabe sin tocar las estacas, y el arco baja de 8 d (19 d el de adelante) a 1 d. `lugares._poner_vientos` no cambia hasta que Gabriel conteste.
  - «amarres» también sigue a los amarres mientras están acostados. La driza y la bandera aparecen en el corte de «izar». La tela de la bandera gira y no ondea.
- **Media llave, ballestrinque doble y liberación:** esperan el atado nuevo. El ballestrinque doble necesita al menos 90 d de poste debajo y 50 encima (el atado, 22 dic): a 125 d del suelo cabe. La liberación ya tiene la suya, `nudo-de-liberacion-rapida-lugar-b`, sin el zigzag del paso 4 (la anterior no se usa); la escena es `nudos/escenas33/anilla.py` (`viento-a-la-anilla`): el seno y el chicote caen, la ráfaga y el tirón van con el motor. Falta el paso 2: el atado va alrededor de un poste, y en la anilla la cuerda atraviesa el alambre (cuadros 352 a 895; `en_el_alambre` lo marca como falla; `liberacion-paso2-aro.png`). Se le pidió a la gestora el 22 dic. Los pasos 3, 4 y el apretado sirven. Para entrar al video, hay que atarla con el poste de radio 1 (`puntas.ficha_en`), no con el de la ficha.
  - **El apretado de la liberación** (medido el 22 dic): el de `lugar-b` corre la cuerda 10 d (3,2 en la ficha) y el nudo se traba: con 30 N no se suelta en 6 s. Parado en el cuadro 30 de 136 (2,1 d) aguanta 10 N de ráfaga y se suelta entero con 20 N; en el 45, con 30 N; en el 60, con 60 N. Gabriel aprobó el del cuadro 30 (22 dic: «Apruebo», con `liberacion-apretados.png`), solo en ese lugar. El atado lo entrega con 2 a 3 d de recorrido, no se corta en la escena, y con esa pieza se repiten la ráfaga de 10 N y el tirón de 20 N. Si el tirón no lo deshace, la escena lo dice (`anilla.no_se_suelta`).
  - **Llegó, `nudo-de-liberacion-rapida-lugar-c`** (22 dic): paso 2 por debajo del alambre, sin tocarlo (0,72 d entre ejes; se tocan con 0,67), y el apretado corto, de 79 cuadros. Aguanta la ráfaga de 10 N y se suelta entera con 20 N en unos 5 s; `anilla.TIRON_FUERZA` baja a 20. La malla de la anilla se separa 0,31 d (`POR_FUERA`): con 0,27 la cuerda empezaba 0,02 d adentro y el motor no arrancaba. La escena sale sin fallas (`anilla-c-dev.pkl`). De cerca, esa separación deja 0,04 d entre la cuerda tensa y el alambre: unos 2 píxeles en 1080p, no se nota (`liberacion-anilla-cerca.png`).
  - **Sus tomas** (22 dic, Gabriel no las ha visto): en `anilla` y `anilla-cerca` se corre también el horizontal, porque el seno se salía por abajo; en los verticales, incluida `anilla-tensa`, el nudo cabe entero. Al soltarlo, en el vertical el chicote sale por el lado.
- **Pescador:** espera su atado guardado.
- **Pescador doble:** su atado también es viejo; espera el nuevo. La vuelta de escota espera el suyo.

**Tensor en su estaca, aprobado con la cámara B** (Gabriel, 22 dic: «B, sigue al nudo»): `tensor.escena` lleva `datos["sigue"]["tensor-cerca"]` (`siguiendo`, desde «tensar»); es la misma cámara de `tensor-previa-6-B.mp4`.

**La previa sencilla no usa la lente del video** (22 dic): `render/blender/previa_escena.py` dibuja con 35 mm fijos. En horizontal es un 6 % más cerrada que la real y en vertical, 1,7 veces más abierta. Un vertical, o algo pegado al borde, se revisa con `dibujo.lote` y `dibujo.dibujar`. Por eso la toma final del perímetro cambió: la mira del horizontal baja a −32 («ancho» en `TOMAS`), con 3,8 % de suelo bajo la estaca 1, y el vertical se aleja a 1,75, porque con la lente real se cortaba el borde de la tienda.

**La cuerda del nudo, unida a la que sigue** (22 dic): dibujadas aparte, la unión se veía como un corte. `Escena33.piezas(k)` da las cuerdas como se dibujan: la del nudo lleva unidos hasta 170 d de la vecina en cada punta (`JUNTA_LARGO`), y la usan la previa (`previa.cuerdas_previa`) y el dibujo (`dibujo.cuadros_de`, con la trenza contada desde el nudo). Vale para el tensor, el perímetro, el ojal, la roldana y la linterna; las medidas siguen con las cuerdas como están. Quedan uniones solo donde la cuerda se ve muy fina, de lejos, y donde se juntan las dos patas de la linterna.

**Los verticales con la lente del video** (Gabriel, 22 dic: «Apruebo», con `verticales-hoy-y-propuesto.png`): en `planos.TOMAS`, `angosto` es la mira del vertical (la cámara entera se corre, sin girar) y `alto`, cuánto se aleja. Corridas: `tensor`, `viento-tela`, `tienda-costado`, `perimetro`, `perimetro-tenso`, `esquina-poste`; más lejos: `amarre-cerca` del asta y `saco`; las dos cosas: `amarre-cerca` del fogón. El horizontal de las 170 tomas sale idéntico.

**La cuerda del árbol en la tienda termina sin nudo** (22 dic): en `lugares._poner_vientos`, la del viento de atrás da una vuelta provisional (`utileria.vuelta`). Cuando el atado mande la media llave y dos cotes nueva, se cambia una sola vez por su copia, con `puntas.en_el_arbol`. **Las fotos de la tienda esperan eso;** las de los árboles y el asta pueden ir. La tira de corteza del árbol se queda.

**Tres cámaras nuevas del vertical** (Gabriel, 22 dic: «Apruebo», con `verticales-sin-correr-el-fondo.png`): `perimetro-lejos` (más cerca y corrida), `asta-se-para` (desde otro lado: `lado` en `planos.TOMAS`) y `asta-entera` (más cerca). Quedaban detrás del fondo, o casi; el fondo (`escenas.ATRAS`) no se toca, porque lo ven tomas aprobadas. Una prueba pide 30 d hasta el fondo en los dos formatos; la que menos tiene es `arboles/rama-lejos` en vertical, con 39. Gabriel vio después `asta-entera` y la aprobó como está (22 dic: «Apruebo», con `asta-entera-vertical.png`): la estaca de la izquierda queda fuera.

**El trípode al pararse, en vertical** (Gabriel, 22 dic: «Prueba 2»): la toma `tripode` lleva `entra` (1 ancho, 2 s) en `planos.TOMAS`; la mueve `planos.entrando` y la usa `previa.camaras`, que sirve a la previa y al dibujo en Blender. **El video todavía no la usa:** cuando los 33 entren en `EN_EL_VIDEO`, su cámara (`planos.metas`) también tiene que pasar por `entrando`, solo en el plano «llenar» y no en «lejos».

**Lo que sigue** (21 dic): rehacer cada previa cuando el atado mande su pieza (tensor sin ondas, constrictor, margarita, ballestrinques, pescador doble, liberación, cornamusa, nudo aguja), de a un proceso y con más de 8 GB libres. El dibujo en Blender de los amarres acostados y de lo aprobado, en la ventana que dé la gestora. Antes de integrar, la suite entera, también en su ventana: no se ha corrido con lo de hoy.

**Dos cosas que las previas enseñaron (21 dic):**
- En los amarres (una plantilla), los cuadros del atado traen la cuerda entera desde el paso 1, y `visible` dice hasta dónde se ve. Sin él, el amarre sale terminado desde el primer cuadro y ninguna medida lo nota. Las escenas de amarres usan `puesto.seguidos_creciendo` y dibujan `Escena33.cuerda(k)`, nunca `X[k]`. El script que arme una escena con lo guardado tiene que leer `t{k}v` de `atado.npz`.
- En el simple, el firme llega al nudo con una curva de casi 6 d: correr hasta donde el firme deja de ir derecho dejaba el nudo lejos del ojal. Ahora corre hasta el aro (`ojal.Corre`), y la cuerda pasa por encima del aro, no por dentro.

Antes de mandar una previa se compara cada paso con la imagen de su ficha (`*-contra-ficha.png`), y `test_la_escena_de_un_amarre_muestra_cada_paso_de_su_ficha` lo comprueba con los amarres de verdad.

**Los cruces del atado contra la especificación de hoy** (`nudos/escenas33/al_dia.py`): `aplicacion` no arma la escena si no coinciden. Para verlo sin armar nada: `python -m nudos.escenas33.al_dia` (las escenas hechas) o `… al_dia tensor-ajustable=tensor-ajustable-21dic` (otra carpeta). El 21 dic solo falla el tensor del 14 dic, en el cruce 8. Con los mismos cruces, avisa si los pasos no terminan en las poses de hoy: el ballestrinque, el constrictor y la presilla. No ve si el nudo apretado es más flojo que el aprobado (la margarita): eso sale de la lista del atado.

**El diagonal se ve por el reverso:** su matriz en `lugares.py` pone la cara de la ficha hacia adentro de la mesa, y la toma aprobada mira desde afuera: la vuelta de braza sale al otro lado que en la ficha. Gabriel eligió dejarlo así («B, dejarlo así», 21 dic): `lugares.py` no cambia.

**`ojal-cerca` se abrió bastante:** de 36 a 95 d del nudo, y mira a otro punto. Es lo mínimo para que el nudo quepa con todo el viento, también en el reel. El nudo se ve más chico, también en el plano que explica por qué funciona. Si a Gabriel no le gusta, la otra salida es una cámara que siga al ojal, y eso se le pregunta.

Los croquis y las previas están en `D:/nudos/escenas-33/`.

## Para la próxima sesión

1. Lee `tasks/t/planos-33.md` entero (es corto en lo que importa: «Cómo van los 33» y «Las fases…»), `tasks/t/t21e.md` hasta «Archivos y órdenes» y `tasks/t/practica.md`.
2. Antes de programar, agrupa las fases que se repiten entre escenas (apretar con los dos firmes, tensar hacia un punto, correr por una cuerda o un ojal, colgar un objeto, izar, viento que mueve la cuerda) y propón a la gestora qué pieza común sale de cada grupo y en qué orden van las escenas, de la más sencilla y repetida a la más rara. La gestora se lo muestra a Gabriel.
3. Una escena a la vez: su código, su prueba y una previa de la escena sola (960 × 540), mandada a la gestora. Gabriel ve la primera de cada grupo; las demás del mismo grupo, en tanda.
4. Las escenas de los nudos que todavía no atan (tensor, adujado, ocho doble, refuerzo de cabo, mariposa alpina, silla de bombero, arnés de hombre, as de guía español, prusik) van al final: parten del nudo atado.

## Qué falta

- [x] La propuesta de piezas comunes y el orden, aprobada por Gabriel.
- [ ] Cada escena de los 33 con sus fases en el motor, su prueba y su previa vista.
- [ ] `referencia` y `comparar`: ningún nudo hecho se mueve, y las escenas de los tres pilotos no cambian.

## Qué espera a Gabriel

- Las previas y las preguntas de «Cómo va cada escena».

## Archivos y órdenes

- `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`), `nudos/practica.py`, `nudos/repisa.py`, `nudos/fisica/` (la tela, el viento), `nudos/lugares.py`, `render/blender/lugares.py`.
- **Cuidado con la huella:** `nudos/utileria.py` entra en la huella de «En la práctica» de los pilotos: cambiarlo vuelve a atar los pilotos y deja sin servir las piezas de `D:/nudos/cuadros`. Las escenas nuevas van en archivos propios o en funciones nuevas, sin tocar lo que usan los pilotos; si hace falta tocarlo, pregúntale a la gestora antes. `nudos/animar.py` es del atado de los 33 y de los nudos que no atan: no lo toques.
- **La máquina:** esta sesión usa hasta 2 nudos o escenas a la vez en el motor (CLAUDE.md, la regla del 21 dic); antes de lanzar, la memoria libre (con menos de 6 GB, espera). La tarjeta, solo dentro del candado de videos-scout. Desde un worktree, usa el venv de A: con `PYTHONPATH` al worktree e imprime `nudos.__file__` para comprobar que corre tu código (`docs/entorno.md`, los worktrees).
- Las salidas grandes, en `D:/nudos/escenas-33/`.
- D1: nada que sostenga, suba o baje a una persona; en YouTube, ni «rescate» ni «escalada».
- Los commits, en tu rama; la gestora integra. Nunca force push. Todo en español.
