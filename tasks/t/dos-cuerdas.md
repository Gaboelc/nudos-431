# Los nudos de dos cuerdas en el video

## Objetivo

Que la vuelta de escota, el pescador, el pescador doble, el rizo y el prusik aten sin fallas en el video, con sus dos cuerdas como dos cuerdas: cada una con su grosor, su color, su largo y sus cruces.

Gabriel (10 dic), a «¿Abro ya la sesión de las dos cuerdas en paralelo, o después del jueves?»: «Sí, ábrela» (`docs/decisiones.md`, «Los nudos de dos cuerdas, en una sesión propia y en paralelo»).

## Estado

Abierta el 10 dic. Lo que vio el atado de los 33 (`claude/atado-33-b2f9cc`, `tasks/t/atado-33.md` en esa rama) al atar la vuelta de escota el 10 dic con el código de ese día:
- Los tres pasos fallan en el primer cuadro.
- La pose del video junta las dos cuerdas en una sola polilínea (594 nodos), con un salto de 18 d entre el final de una y el comienzo de la otra.
- El motor del video (`seguir`) arma una sola varilla: ese tramo falso tiene resorte y choca con lo demás.
- Las dos van con grosor 1, y la gruesa es de 1,5.

Lo que ya existe: la ficha y el asentado manejan dos cuerdas; el integrador y el contacto ya aceptan varias varillas (`cortes`, `nodos_por_cuerda`).

El prusik tenía además un cruce al revés en los dos pasos. Con cada cuerda por separado no aparece (`cruces_al_reves`, 10 dic): venía de juntar las cuerdas, porque al entrar cordino por su firme se corría también la gruesa. Se vuelve a revisar en la fase 2, con el cordino que entra por sus dos tramos; por ahora no hay nada que preguntarle a Gabriel.

**La fase 1 está hecha (10 dic), sin tocar `animar.py` ni `fisica/`:** `nudos/dos_cuerdas.py`, el dibujo en `armado.py`, `prueba_atar.py` y `video._preparar_malla`, y 34 pruebas en `tests/test_dos_cuerdas.py` (4,6 s, sin el motor ni Blender). Pasan también las de `test_armado.py` y `test_video.py` sin Blender (116). El caché de los modelos y la huella del atado no ven el módulo nuevo (`cache.cierre`), y la huella de los cuadros de una cuerda no cambia. Lo que hace:
- **Las poses** (`poses_cuerdas`): cada cuerda con `animar.poses_video`, como un nudo de una cuerda, con su depósito, su cola y su largo fijo. Juntas en `X`, repartidas por `cortes`, que no cambian en todo el video (vuelta de escota: 269 y 325 nodos; pescador, 334 y 334; pescador doble, 499 y 499; rizo, 239 y 239; prusik, 406 y 860). Cuatro arreglos que una cuerda sola no necesitaba:
  - la cola de cada cuerda se vuelve a acostar lejos también de la otra (`_acostar_colas`, probando los dos órdenes); si no cabe, pasa por encima de ella (`_cola_encima`, la versión corta de la del atado: el rizo 1, con las dos puntas frente a frente, y el pescador doble 3);
  - la cola de la cuerda que no se mueve en un paso queda como en el siguiente (`_colas_quietas`): la cuerda quieta cambia a lo más 1,06 d, lo que su ficha se asienta distinto donde la otra le pasa por debajo;
  - lo que la pose agrega a la gruesa (1,5) descansa a su altura y no a 0,5 d (`_apoyar`);
  - la cuerda quieta de un paso «firme» recibe el poco depósito que le falta por el h de cada paso (0,03 d en el pescador doble).
- **La revisión** (`comprobar_cuerdas`): por cuerda, los mismos nodos en todos los pasos, el tramo de la ficha a menos de TOL_FICHA, los cruces del tramo de la ficha con su encima y su debajo en el orden de la ficha (también los de una cuerda con la otra), lo agregado solo por encima, y el contacto con los dos grosores. Los cinco, sin fallas. `cruces_al_reves`: los cruces que cambian de encima a debajo de un paso al siguiente; ninguno en los cinco.
- **El dibujo** (`reparto_video`, `piezas`, `escena_cuerdas`): una malla por cuerda, con su radio (la gruesa, 0,75), su estilo (la azul, «real»; la crema, «real-claro»), su parte del resaltado y la otra cuerda que la aplasta donde aprietan. Va en `armado.blender` (el video y la previa) y en `prueba_atar.renderizar_cuadros`; `video.dibujar`, que nadie llama, quedó con una cuerda. Si el cuadro no trae los nodos de las cuerdas, es un ValueError: hasta la fase 2, los cuadros del video salen todavía de la polilínea junta.

**La fase 2, el código (11 dic), rebasada sobre `main` con el atado de los 33 (511a325); sin el motor en un nudo de verdad, que espera la ventana de la gestora:**
- **El motor** (`fisica/atar.py`): `seguir` y `comprobar` llevan `cortes` y `grosores` (como argumentos, no en cada `CuadroGuia`). Una `Varilla` por cuerda con `material_de(grosor)`, el contacto de `asentar.contacto` entre las dos, la memoria de lo suelto por cuerda y el primer nodo de cada cuerda como la mano que sostiene. Con varias cuerdas, la guía va con largo fijo y sin cambiar de nodos (si no, ValueError). Sin `cortes`, nada cambia: las 13 pruebas de `test_atar.py` pasan, y 3 nuevas atan dos cuerdas cortas de 1,5 y 1 d (77 s todas).
- **La guía** (`dos_cuerdas.animar_cuerdas`): la cuerda que se mueve va con la guía de siempre (`animar._tramo_atado`, sacada de `animar_largo` sin cambiarla), con su mano en su propia punta; la quieta, de su pose A a la B en línea recta, con su firme en la mano (`_quieta`); y las dos se juntan (`_juntar`). Los cruces entre las cuerdas se siguen cuadro a cuadro con su encima (el de B, el de A o, si nace en el paso, la que se mueve encima; uno de A que llega a B al revés es una TrazadoError) y el tramo de encima sube sobre el otro la suma de los radios y HOLGURA_ENTRE (`_seguir_entre`, `_alturas_entre`). Armada sin el motor en los 20 pasos de los cinco, todos los cruces entre cuerdas quedan separados (lo peor, 0,10 d menos que la suma de los radios, en la vuelta de escota 3). Tres arreglos: la subida no llega a donde la misma cuerda pasa por debajo de otro cruce (en la vuelta de escota 2, dos cruces a 3 d se subían uno sobre otro hasta 15 d), salvo que sea el mismo punto (JUNTO_ENTRE: en el pescador doble 3, la crema pasa bajo la azul y sobre su cola ahí mismo); un cruce que renace toma el encima de B o de A a TOL_PISTA; y el primer cuadro sube si la guía de la que se mueve no parte de A (al enhebrar).
- **El cordino del prusik** (`_dos_firmes`): gana mitad por cada firme, con un segundo depósito que sigue derecho al último tramo y sin cola. El medio de la gaza es siempre el mismo pedazo (85,9 d en el paso 1, 86,1 en el 4). Sin fallas y sin cruces al revés: no hay nada que preguntarle a Gabriel.
- **El foco**: `PoseCuerdas.tramo_ficha()` y `.punta` son los de la cuerda que se mueve, y `video.simulacion` sigue esa punta al atar.
- **La entrada**: `animar.poses_atado` y `animar.animar` llevan los cinco por `poses_cuerdas` y `animar_cuerdas_paso`.
- `_cola_encima` de aquí se queda: la del atado pasa a 1,05 d de un eje de 1 d, y la gruesa mide 1,5.
- Pruebas: 40 en `test_dos_cuerdas.py` (7 s, sin el motor ni Blender).
- Lo que no hace todavía: el apretado del video con dos cuerdas (abajo, «El apretado en el video»).

## Diseño: el motor y la guía con dos cuerdas (fase 2)

Lo que vale en los cinco: **en cada paso se mueve una sola cuerda** (`PoseCuerdas.mueve`, la del resaltado), y la otra queda quieta (a lo más 1,06 d). La única excepción es «Junta los nudos» del pescador (paso 6, sin resaltado), donde se tira de los dos firmes y las dos se mueven 4 d. Así, la guía de cada paso es la de una cuerda, la que ya existe, con la otra como algo que está ahí.

1. **Las poses.** `animar.poses_atado(modelo)` da `dos_cuerdas.poses_cuerdas(modelo)` si `es_de_varias(modelo)`. Una `PoseCuerdas` tiene `X`, `puntos`, `n` y `resaltado` como una `PoseVideo`, así que la línea de tiempo no cambia. Dos cosas más:
   - Cambiar la `_cola_encima` corta de `dos_cuerdas.py` por la del atado (`animar._cola_encima(Xf, hf, largo, otros, solido)`), con las otras cuerdas en `otros`; y la de `_cola_aire` si tampoco cabe.
   - **El prusik:** el cordino es un anillo (`dos_firmes`), y hoy todo lo que gana entra por un solo tramo (123,6 d de depósito en el paso 1, que corren por la gruesa). De verdad entra por los dos: la mitad por cada tramo. Con un `dos_firmes`, la pose lleva dos depósitos (el del firme y otro que sigue derecho al último tramo, sin cola), y la mano lleva la gaza (lo resaltado, en el medio), no una cola. Después, `cruces_al_reves` otra vez.
2. **El motor (`fisica/atar.seguir`).** El `CuadroGuia` lleva `cortes` y `grosores` (None: una cuerda, como hoy, idéntico bit a bit).
   - Una `Varilla` por cuerda, cada una con su material (`asentar.material_de(grosor)`), sus largos (sin el segmento entre cuerdas) y su curvatura; `Sistema(varillas, …)`, que ya acepta varias.
   - El contacto, `asentar.contacto(x, cortes, grosores, solido)` en vez de `_mesa_y_anfitrion`, que es de una cuerda.
   - La memoria de lo suelto (`suelto`, `Varilla.curvatura_de`), por cuerda.
   - Todo lo que mira la mano en `x[-1]` (MANO_ATRAS, el tramo de la mano, `recoge`) mira la punta de la cuerda que se mueve: `x[cortes[m+1] - 1]`. Con largo fijo, `cambio` es siempre 0: con `cortes`, un `cambio` es un ValueError.
   - `comprobar`: los cruces con `seguido` (sin el segmento entre cuerdas), el contacto con los dos grosores y el largo a ±0,5 % por cuerda.
3. **La guía, y la mano en la cola.** Un `animar_cuerdas(A, B, solido)` (en `dos_cuerdas.py`) arma cada paso:
   - **La cuerda que se mueve** (m = `B.mueve`) va con la guía de siempre (`animar_largo` y sus `_tramo_largo_*`) sobre `A.cuerdas[m]` y `B.cuerdas[m]`. La mano en la cola es la de esa cuerda: su último nodo, `cortes[m+1] - 1`, no `X[-1]`. La guía tiene que ver la otra cuerda donde hoy mira la propia: las colas (`_cola`, `_cola_encima`, `_cola_aire`), lo alto del aire (COLA_AIRE_SOBRE, «sobre lo más alto de la cuerda») y `_al_alcance`. Va como un argumento nuevo, `otras`, y no como un `solido`: un `solido` cambia el camino de `animar_largo` (`B.enhebra or solido is not None`, `libre = … and solido is None`).
   - **La cuerda quieta:** su guía es su pose, de A a B en línea recta a lo largo del paso (su ficha se mueve hasta 1,06 d), con el resorte suave de lo que ya está asentado, y una mano en su firme (el nodo `cortes[j]`). Su cola descansa en la mesa, sin mano.
   - Los dos cuadros de guía se juntan en uno (G, k, largos y curvatura por cuerda; las manos, corridas por `cortes`). En `animar_largo`, `rebota`, `estira` (el largo nominal, por cuerda) y la secuencia del final (`secuencia_obtenida`, por cuerda) cambian igual.
   - **Pescador 6 («Junta los nudos»):** las dos manos en los firmes tiran a la vez (`_tramo_largo_firme`, con dos manos), y los dos medios nudos se deslizan hasta juntarse.
4. **La cámara y el foco.** `aspecto.focos` sigue `X[-1]` si el cuadro no trae `foco`: en un nudo de dos cuerdas, el cuadro lleva `foco` = la punta de la cuerda que se mueve. Revisar también que `prueba_atar.tomas` no tome `X[-1]` por la punta.
5. **El orden:** la vuelta de escota (la gruesa no se mueve después del paso 1), el rizo, el pescador, el pescador doble y el prusik al final (el anillo). Una corrida del motor a la vez, con la ventana de la gestora. `referencia` y `comparar`: con `cortes=None`, ningún nudo de una cuerda se mueve.

## El apretado en el video (11 dic, corregido el 14 dic; sin el motor)

**Corrección.** El 11 dic escribí aquí que el video no aprieta ningún nudo libre. Era falso: había construido los modelos sin el motor, y ese apretado viene remuestreado, con otra cantidad de nodos. El video construye con NUDOS_MOTOR=1, y con el motor el apretado tiene los mismos nodos que el último paso. Leídos del caché del motor (sin correrlo):
- `animar_apretado` corre en 27 de los 29 nudos libres (22 de una cuerda y los 5 de dos), y aprieta todo el nudo (de 1,0 d en la cornamusa a 29,8 d en la vuelta de braza).
- No corre en la eslinga de andamio (`apretado_quieto`: su apretado es el último paso) ni en la cabeza de turco (sin apretado).

Coincide con las previas del 10 dic: el nudo aguja, la media llave y la vuelta de braza fallaron en «Apretado» por un nodo que salta.

**Con las dos cuerdas,** el apretado del motor también tiene los nodos de la ficha, y se aprieta. Pero la orden `video` no lo sabe llevar:
1. `video.atar` se cae: pregunta `P[-1].o` y `.cola`, y una `PoseCuerdas` no los tiene. Hay que preguntarlo por cuerda.
2. `animar_apretado` revisa los cuadros como una sola cuerda (`comprobar(X, solido)`). El segmento entre las dos cuerdas contaría como cuerda: le faltan `cortes` y `grosores`, que salen del `reparto` de la ficha.
3. La vuelta de escota, el rizo y el prusik terminan sin depósito ni cola: su última pose tiene los nodos de la ficha (594, 478 y 1266), y el apretado sigue igual que en una cuerda. El pescador y el pescador doble terminan con cola (2,0 y 0,2 d por cuerda; 668 y 998 nodos contra 648 y 996): ahí, como en un nudo de una cuerda con cola, el video da el VideoError de «cuerda de más», salvo que la cola siga al chicote en los estados del apretado.

`prueba-atar` no aprieta: nada de esto la toca.

**Hecho (14 dic, f07b293):** los puntos 1 y 2.
- `video.atar` pregunta por la cuerda de más de cada cuerda. Con varias cuerdas no cuenta lo que no pasa de TOL_FICHA: la gruesa de la vuelta de escota termina con 0,013 d de depósito.
- `animar_apretado` revisa con `_cuerdas_de_la_ficha`, que da los cortes y grosores de `asentar._cortes_y_grosores`.
- Con una cuerda, nada cambia. Hay 2 pruebas livianas.
- Probado con b6def91 (el apretado que dura lo que haga falta, `claude/atado-33-aire`), que se aplica limpio encima.

**Propuesta para el punto 3, sin programar.** El pescador termina con 2,0 d de cola por cuerda, y el pescador doble con 0,03–0,04 de depósito y 0,16–0,17 de cola. Los estados del apretado irían a la pose del video, cuerda por cuerda:
- el tramo de la ficha se remuestrea en los σ de la pose;
- el depósito no se mueve;
- la cola sale derecha de la punta del chicote, y en los primeros cuadros pasa de acostada a derecha.

Sirve también para un nudo de una cuerda que termine con cola. La alternativa es no apretar esos dos.

## Las dos fases

**Fase 1, hasta que el atado de los 33 entre a `main` (viernes 11 dic, de madrugada):** sin tocar el motor ni lo que cambia el atado (`nudos/animar.py`, `nudos/fisica/`). Las poses del video con cada cuerda por separado; el dibujo con dos grosores y dos colores; la revisión de largo y de cruces por cuerda; y el diseño escrito de cómo el motor y la guía (sobre todo la mano en la cola) llevan dos cuerdas. Pruebas livianas, de los archivos que toques; nada pesado en el procesador. El jueves 10 de 18:00 a 2:00 corren solas la referencia, la suite y el atado completo: en esa ventana, nada que gaste procesador ni tarjeta.

**Fase 2, después de integrar el atado:** traer `main`, el motor y la guía con dos cuerdas, y atar los cinco con `prueba-atar <slug> --sin-video`, una corrida del motor a la vez y con la ventana de la gestora. Las previas, a Gabriel, una a la vez.

## Qué falta

- [x] Fase 1: poses, dibujo, revisión y diseño, con sus pruebas (10 dic).
- [x] Fase 2, el código: el motor, la guía, el cordino y el foco, con pruebas livianas (11 dic).
- [ ] Atar los cinco con `prueba-atar <slug> --sin-video`, uno a la vez, con la ventana de la gestora, y arreglar lo que falle.
- [x] El apretado en el video con dos cuerdas: `video.atar` por cuerda y `comprobar` con cortes (14 dic).
- [x] El depósito y la cola de la última pose al apretar (`_apretado_en_la_pose`, 14 dic): cambian el pescador, el pescador doble, la vuelta de escota y el as de guía español; los demás nudos, igual.
- [ ] El pescador doble con la cola en U (`_cola_u_entre`, 18 dic; Gabriel, 17 dic: «aplicale lo mismo a todos los que consideres»), solo antes del primer paso de cada cuerda (la azul en la pausa 1, la crema en las 1 a 4): con la azul en U también en la pausa 2, el motor dejaba el paso 3 con 15 o 16 fallas (514ca37 y d75c106). Sin el motor, la punta viaja 66, 88, 37, 69 y 38 d en los pasos 2 a 6 (antes 264, 88, 36, 225 y 38). Falta atarlo con la ventana de la gestora y su previa corta.
- [ ] El paso 3 del prusik por debajo (Gabriel, 19 dic: «Sí, la 2»; `GAZA_POR_DEBAJO` en `guia_gaza`): la gaza pasa entre la vuelta vieja y la mesa y sale por debajo del pie; la ficha y sus 10 cruces no cambian. Sin el motor: nada guiado se mete en otra cosa guiada (antes, 17 cuadros), nada atraviesa nada entre cuadros (`test_en_el_paso_3_del_prusik_la_gaza_no_atraviesa_nada`), y lo peor contra lo suelto queda a 0,67 d (antes 0,89, en 24 cuadros; ahora 45, casi todos la gaza junto a la mano y el pliegue de PB). El enlace del cordino entero con la gruesa da 0 en A, en B y en cada cuadro: no sirve para esto. Atado: 12 fallas con 02ecbb9, 10 con cdc7354 (la vuelta vieja con su resorte) y 13 con la mano que espera detrás, en la mesa, hasta que a la cuerda le falta 1 d (`GAZA_ESPERA`, el último intento, «Un intento más», Gabriel, 19 dic; apagado). Siempre los mismos cruces de más y 2,8 d de la pose. **Se para por ahora (19 dic).** Dónde quedó: la pierna del gorro pasa por debajo de la vuelta vieja levantada a 1,85 d de centro a centro, y el motor deja la vuelta más abajo y la pierna más arriba. Si la mano espera, la cuerda corre y tira del gorro por debajo de la gruesa, contra la vuelta vieja (79 cuadros con tramos guiados metidos, hasta 0,91 d; antes 4). Si la cuerda espera a la mano, el hueco queda como antes. Lo que falta es más lugar entre la vuelta vieja y la mesa, no otro momento para pasar. Lo atado: D:/nudos/dos-cuerdas/prusik-debajo, prusik-resorte y prusik-espera. El paso 4 también pasa por debajo y ya estaba mal antes (123 cuadros guiado contra guiado; ahora 115, con 2 roces de lado a lado en el cuadro 108); va después.
- [x] El apretado nunca más flojo que la ficha, cuerda por cuerda (`APRETAR_COMO_FICHA_CUERDAS`, `cuerpo_cuerdas`): el pescador doble (394f843; 77,3 d por cuerda con el motor, 59,1 la ficha, 58,8 y 59,0 el video) y el pescador (por la misma regla, con dos cuerdas, pedido por la gestora el 19 dic; falta que Gabriel lo vea en la previa; 55,3 con el motor, 26,3 la ficha, 25,8 y 26,0 el video, sin fallas, salto 0,238). En la vuelta de escota, el rizo y el prusik el del motor ya aprieta más y se queda.
- [ ] El gancho del paso 6 del pescador doble (Gabriel, 19 dic: «Sí, los tres»): por el aire, la mano lleva la punta derecho a la entrada y gira de lado, parejo, lo que lleva (acostado) solo lo que pide la entrada (43°), llegando por su dirección desde GIRA_LLEGA antes (`animar._aire_derecho`, `_rumbo_girando`, `dos_cuerdas.GIRA`): no la da vuelta, y la cuerda que sigue se afloja en una U abierta en la mesa. Dar la vuelta de lado (851ca3f) o en un arco ancho (a53e328) se ató sin fallas pero el gancho subió (119° y 116° contra 99°): la cuerda suelta (22 d) va casi tirante hasta la mano (19 d), y la U queda en la mano. Sin el motor: aire de 145 cuadros (antes 132), salto máx 0,593, a 4,3 d de la azul. Solo ese paso. Falta atarlo con el motor.
- [ ] `referencia` y `comparar`: ningún nudo hecho se mueve.
- [ ] La suite entera, sola, con la ventana de la gestora.

## Qué espera a Gabriel

- El cruce del prusik, solo si vuelve a aparecer en la fase 2 (con el cordino que entra por sus dos tramos), con su imagen.
- Las previas de los cinco, una a la vez. El pescador doble: Gabriel aprobó la cámara cerca en los pasos 2, 3 y 5 (12909b4) y el apretado de dos cuerdas (394f843): «Sí, apruebo» (19 dic, docs/decisiones.md, 8963aa7).
- Del pescador doble, en su fila (19 dic): el paso 6 sin gancho (e812937, previa en D:/nudos/dos-cuerdas/pescador-doble-derecho); si la U queda parada, como en la previa, o acostada (la punta más baja: otro atado y otra previa); aprobado con la U en arco: «Sí, apruebo» (19 dic, 6e5295c). El giro va donde hay gancho: «Sí, donde hay gancho» (19 dic, 174d182): el pescador doble 3 y 4 (medidos: 111° y 99°), la vuelta de escota 2 y 3 y el rizo 3 y 5 (estimados en la guía: dan vuelta la punta 179° con la cuerda tirante); el pescador simple no (la punta no da vuelta, 33° a 71°; si al atarlo sale gancho, se avisa). `dos_cuerdas.GIRA` ya los tiene. El pescador doble 3 y 4, atados con el giro: 0 fallas, 188 s, ángulo máximo en el aire 17° y 21° (antes 111° y 99°; D:/nudos/dos-cuerdas/pescador-doble-giro34). En la guía, el paso 3 todavía gira la punta 138° de lado (lo pide la entrada), sin gancho. Previa: D:/nudos/dos-cuerdas/pescador-doble-giro34 (383 cuadros, sin gancho); Gabriel la aprobó: «Sí, apruebo» (19 dic, docs/decisiones.md). El encuadre del paso 3 (la punta sale del cuadro por la derecha, cuadros 15 a 35 de la previa) no se toca. La escota y el rizo, cuando les toque atarse.
- De la vuelta de escota y el rizo con el giro (20 dic): Gabriel eligió «Escota y rizo» (535ce0f). Atados sobre main (adff2cf), sin cambiar código: la escota 2 y 3 y el rizo 3 a 5, 0 fallas con el giro y sin él (D:/nudos/dos-cuerdas/escota-giro, rizo-giro, escota-antes, rizo-antes). El giro empeora los cuatro pasos donde va (escota 2 y 3, rizo 3 y 5): ya no hay gancho al principio, pero la cuerda arma detrás de la mano un rollo parado, que antes no había (giro-escota-rizo-rollo.png). El ángulo de la punta no lo ve, porque mide solo los últimos 30 nodos: escota 2, 111° antes y 118° con el giro; escota 3, 110° y 44°; rizo 3, 115° y 85°; rizo 5, 105° y 135°. Se para y se avisa a la gestora, sin previas ni referencia (sin cambio de código no hay qué comparar).
- Del prusik (19 dic): «Un intento más» (8a9b0bd); el intento dio 13 fallas y se para por ahora. Pasos 3 y 4 por debajo (02ecbb9, cdc7354): el paso 3 sigue con 10 fallas y los mismos cruces de más; la pierna topa el conector en el cuadro 192 de la guía. Siguiente idea, si sigue: que la pierna baje a la mesa por fuera y pase cuando el conector está en lo alto.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor (fase 2).
- Las especificaciones: `specs/vuelta-de-escota.yaml`, `specs/pescador.yaml`, `specs/pescador-doble.yaml`, `specs/rizo.yaml`, `specs/prusik.yaml`.
- El motor del video: `nudos/fisica/` (`seguir`); la guía: `nudos/animar.py`; las poses: `poses_video`.
- La máquina: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite y `referencia` van solas. Todo lo de Blender, dentro del candado: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`. Desde el worktree, con la carpeta de Videos Scout en el PYTHONPATH (después del worktree, separadas por `;`): si no, sale enseguida con «No module named videoscout», sin dibujar nada (19 dic).
- Las poses, la revisión y el dibujo de dos cuerdas: `nudos/dos_cuerdas.py`; sus pruebas, `python -m pytest tests/test_dos_cuerdas.py` (4,6 s, sin el motor ni Blender).
- **Las pruebas, sin `NUDOS_MOTOR`; los scripts que miran el video, con `NUDOS_MOTOR=1`.** Las pruebas esperan los modelos sin el motor, como la suite: el 15 dic, con `NUDOS_MOTOR=1`, fallaban 6 de `test_dos_cuerdas.py` (la revisión de la escota, el pescador, el rizo y el prusik, la cuerda quieta del pescador y la guía que parte de A). La revisión del pescador 3 decía «el tramo de la ficha de la crema queda a 0.188 d de ella». Sin la variable pasan todas. Un script que mide lo que ata el video sí lleva `NUDOS_MOTOR=1`, porque el video usa los modelos del motor.
- **Scripts siempre desde un archivo.** Nunca `python -` ni un heredoc a `python`: desde la herramienta Bash, leer de stdin se cuelga, y pasó ocho veces. El script se escribe primero en un archivo (en la carpeta de notas o en el scratchpad) y se corre por su ruta, con `</dev/null` al final: `"<venv>/Scripts/python" "<ruta>.py" <argumentos> </dev/null`. Antes de lanzar una orden con `python`, revisa que lleve una ruta de archivo o `-m <módulo>`, y no un `-` suelto. Si se cuelga, detenlo con TaskStop y revisa con `Get-CimInstance Win32_Process` que no quedó ningún proceso.
