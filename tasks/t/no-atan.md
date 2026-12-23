# Los nudos que todavía no atan

## Objetivo

Que los ocho nudos de una cuerda que todavía no atan con el motor aten sin fallas con `prueba-atar <slug> --sin-video`, para que T19 pueda dibujar los 36 videos de una sola vez. Es lo que más atrasa los videos finales.

Gabriel (21 dic): «Es que quiero terminar esto lo más pronto posible, entonces me gustaría acelerar las cosas», y «Acelera con este plan, con las sesiones nuevas como te dije». En `docs/decisiones.md`, «Acelerar: varias sesiones con el motor a la vez, y sesiones nuevas».

## Estado

Abierta el 21 dic. Sale de `tasks/t/atado-33.md`, que sigue siendo de la sesión del atado (la liberación y el fugitivo): esta sesión no lo edita, lo lee. El atado de los 33 con `main` en a870ea1 (20 dic, `D:/nudos/atar-33/integrar-19dic/atado/resumen.txt` y los registros de cada nudo al lado) dio:

| Nudo | Resultado el 20 dic | Lo que se sabe |
|---|---|---|
| tensor | 19 fallas | El 2 y el 4 atan en la rama del atado con la gaza por el chicote y metiendo la punta del lazo; el 5 ata; mira «El paso 2 del tensor» y «El paso 4 del tensor» en `tasks/t/atado-33.md` |
| adujado | 21 fallas | Un paso agrega menos cuerda que la cola en la mano y la unión (paso 6; `tasks/t/t19.md`, «El atado de los 33») |
| ocho doble | 20 fallas | El 4 aprieta el nudo mientras pasa el seno |
| refuerzo de cabo | llega al tope (150 min) sin salida | Un paso agrega menos cuerda que la cola en la mano y la unión (paso 3) |
| mariposa alpina | sin salida | Un cruce al revés en los dos pasos: atarlo pide que la cuerda se atraviese |
| silla de bombero | sin salida | Lo mismo |
| arnés de hombre | sin salida | Lo mismo |
| as de guía español | `TrazadoError`: el cruce de 45,8 y 111,5 d está al revés en los dos pasos | Lo mismo |

El prusik no es de esta sesión (va en dos cuerdas). La cabeza de turco no se ata aquí. La eslinga de barril se sumó el 22 dic: mira «La eslinga de barril».

### Lo hecho (21 dic, rama `claude/no-atan-bb76b7`, de 6bd2cc5 a acfe01e)

**Ningún cruce de la especificación cambia.** En los cuatro «del cruce al revés», las etiquetas están en el mismo lugar y con el mismo encima en A y en B. El error era de la guía «firme»: cada nodo iba en línea recta, y un cruce que la cuerda tiene que recorrer se arrastraba hasta el lugar de otro.

| Nudo | `prueba-atar --sin-video` | Qué cambió en `nudos/animar.py` |
|---|---|---|
| arnés de hombre | **0 fallas** (44 s) | Pasos 4 y 5: la cuerda que corre por su camino (`_corrimiento`, `_tramo_largo_firme(deslizar=…)`), con los cruces de A y B como anclas (`_anclas_de_cruces`); el 5, en `FIRME_CORRE`. |
| mariposa alpina | **0 fallas** (12 min, 3102 cuadros) | El 2, con el barrido aunque gire más de `BARRIDO_MAX` (`BARRER`): nodo a nodo la guía se encogía un 36 % y el motor enrollaba la cola (se vio en la primera previa; ya pasaba en `main`). El 5, con la cuerda que corre; el 6, al revés como el 3 de la margarita (`FIRME_AL_FINAL`), y `_tramo_al_reves` prueba la cuerda que corre; el 7, en `FIRME_CORRE`. |
| adujado | **0 fallas** (15 min) | El 3, con la cuerda que corre desde la mano por debajo del extremo (`REHACE_CORRE`, `_corrimiento_rehace`), armada con los ángulos mezclados (`_corre_por_angulos`): antes, dos senos se atravesaban y la punta saltaba 0,67 d, y mezclando los lugares los senos se ondulaban. El 6, con la mano que recoge (`RECOGE`). |
| refuerzo de cabo | **0 fallas** (f73b18fb y b082764, rebasados) | **Ata entero** sobre `main` (`prueba-atar`, 3491 cuadros), con los dos cambios de Gabriel (21 dic), solo en el video: el extremo corto se dobla liso en el paso 3 (`_doblez`), y después de la pose de la ficha del 6 sigue apretando (`refuerzo_apretar.py`, `_pose_que_sigue`): la curva del seno entra bajo las vueltas, arrastra al chicote y las vueltas se juntan. El video lleva 12 d más de chicote, acostado. Previa: `D:/nudos/no-atan/refuerzo-previa-v4.mp4`. |
| as de guía español | **0 fallas** | Las guías de los lazos están en `nudos/lazos.py`, con su marca por paso (`animar.LAZOS`), y hacen lo que dice la ficha. El 2 se tuerce en un solo eje (`_torcer_un_eje`). El 3 mete la punta por debajo de los firmes, rodando por la mesa (`_por_debajo`). El 4 y el 5 doblan un lazo como la página de un libro (`_pagina_que_crece`, `_pagina`); con eso se fue el rizo del 5. El 6 y el 7 agrandan las dos gazas con la cuerda del firme (`SACAR_GAZAS`). |
| tensor | **0 fallas** (a119d22) | El 3 ata (a 0,016 d de la pose; largo de 0,9989 a 0,9996). «Haz un lazo del otro lado»: la cuerda del lazo entra por el chicote, como en el 2, pero el arco del lazo a la cola también cambia (el lazo mide 14 d y la cola corre 25), y la gaza por el chicote no lo tomaba; por la punta, el motor terminaba a 1,12 d. `_tramo_largo_gaza_con_arco` (marca `GAZA_CON_ARCO`, solo el tensor 3) lo parte en dos: primero el arco se acomoda y la cola corre sin el lazo, y después la gaza de siempre. El tensor entero con `prueba-atar`: 0 fallas en 31 min. Huellas: 139 de 140 iguales; cambia solo el tensor 3. |
| ocho doble | **0 fallas** (9dbec3e6) | **Ata entero** sobre `main` (`prueba-atar`, 2305 cuadros). El 4 va por una posición intermedia del video, `video.intermedias` (formato v2.1; Gabriel, 21 dic: «Apruebo»): el seno pasa por la vuelta todavía abierta y después la vuelta se cierra. La gaza va sin esquinas por el aire y al salir (`_seno_sin_esquinas`); entre los segundos 25 y 27, antes de entrar, sigue algo angulosa, porque alisada ahí no ata. Aprobado por Gabriel (21 dic), con la previa v2: `D:/nudos/no-atan/ocho-doble-previa-v2.mp4`. |
| silla de bombero | **0 fallas** | El 2 se tuerce con el eje de la U y el del lazo por separado (`_torcer_con_ejes`). El 3 hace el segundo lazo a la derecha y lo monta encima (`_montar`). El 4 saca las gazas (`SACAR_GAZAS`). El 6 y el 7 pasan el lazo de cada firme por la punta de la gaza y lo deslizan hasta el nudo (`_trabar`). La cuerda del 3 y del 7 entra por el firme de la derecha (`ENTRA_POR_EL_FINAL`), y los dos firmes llevan 16 d más (`FIRMES_DE_MAS`): cambian las poses del video de sus pasos, no la ficha ni los cruces. |

Las previas (960 × 540, dentro del candado): las cuatro, mandadas a la gestora. Comprobado: las huellas de las guías de los 36 (los libres y las 7 plantillas) son iguales a las de `main` en 125 pasos, y cambian solo los pasos de arriba. `referencia` y `comparar` del arnés y la mariposa contra `main`: 2 de 2 iguales. Las pruebas: `test_corre_por_su_camino.py` (nueva), `test_largo_fijo.py`, `test_plantilla_largo_fijo.py`, `test_dos_cuerdas.py` y `test_puno_de_mono.py` pasan. Las salidas, en `D:/nudos/no-atan/` (las tiras de antes y ahora, en `tiras/`).

## Para la próxima sesión

1. Lee `tasks/t/atado-33.md` hasta «Archivos y órdenes» (en `main`), la tabla de `tasks/t/t19.md` («El atado de los 33») y los registros del 20 dic de estos ocho nudos.
2. Empieza por los que fallan por pocos pasos (ocho doble, tensor, adujado) y después el refuerzo. Los cuatro del cruce al revés casi seguro piden cambiar la especificación: **cada cruce que haya que cambiar se le pregunta a Gabriel con su imagen, por la gestora, de a uno**, con tu recomendación.
3. Un nudo a la vez mientras iteras. Cuando un nudo ata entero, `referencia` y `comparar` de ese nudo contra `main`, y ningún nudo hecho se mueve.
4. Haz el cambio más chico. Si tocas `nudos/animar.py` o el motor, comprueba que los nudos que ya atan siguen atando (los tres pilotos, el amarre redondo y el trípode, y los de 0 fallas del 20 dic): eso lo da `referencia`/`comparar` y, antes de integrar, el atado de los 33 con la ventana de la gestora.

## Qué falta

- [x] Adujado y refuerzo de cabo atan sin fallas (21 dic).
- [x] Ocho doble (912c195) y tensor (a119d22) atan enteros, con 0 fallas en `prueba-atar`.
- [x] Mariposa alpina, silla de bombero, arnés de hombre y as de guía español: el diagnóstico de cada cruce (ninguno cambia; 21 dic). Atan la mariposa y el arnés.
- [x] Silla de bombero y as de guía español atan enteros, con 0 fallas (21 y 22 dic). Con ellos, los ocho nudos de la tarea.
- [x] El as de guía español, aprobado por Gabriel (22 dic): los pasos, con la previa v2, y el final con el apretado B, «más apretado» que la ficha (`APRETAR_POR_RONDAS`, 90 rondas).
- [x] Las huellas de los 36: 129 de 140 iguales a main; distintas, solo el español 3 a 7 y la silla 2 a 7. La cámara de la silla, como en main o más cerca, salvo el 6 en vertical, un 8 % más lejos.
- [x] El apretado del arnés de hombre, aprobado por Gabriel (22 dic): «B, como la ficha» (`APRETAR_POR_RONDAS`, 2,4 s). El del motor lo torcía.
- [x] La silla de bombero, aprobada con su apretado nuevo (Gabriel, 22 dic: «Apruebo»). El apretado sostiene las gazas (4,2 s). El tramo recto entre los nudos queda así: solo se trabaja si él lo pide.
- [x] `comparar` del español y de la silla con main (22 dic, main 0d7c50b8): iguales. La ficha y el visor no cambian; lo nuevo es solo del video.
- [x] El as de guía español 2, sin la arruga (Gabriel, 22 dic: «Sí, el nuevo»). Se ondulaba: la pieza de antes, la de las 13:38 del 21 dic, con la falla de ondas del atado (f14b44db) da 0,3 s, cuadros 51 a 69 del paso (140 a 158 del video; en la previa, de 2,33 a 2,63 s), hasta 11 dobleces. Está en la previa v2 que aprobó Gabriel; el apretado B sale limpio. La guía (`_tramo_largo_torcer`) mide ahí hasta un 8,5 % menos que la cuerda. La del giro de la silla 2 (`lazos._torcer_con_ejes`), que crece hasta la medida de la cuerda, mide sobre estas poses de 1 a 1,6 % menos. El resto del español (3 a 7) y toda la silla (2 a 7 y el apretado), sin falla. La tira: `D:/nudos/no-atan/tiras/espanol-2-ondas.png`.
  - **La pieza nueva** (`D:/nudos/no-atan/esp-2n2.pkl`, segundo intento de tres): 0 fallas, sin ondas (3 dobleces como mucho), las poses y el empalme con el 3 iguales, y el giro a 1° o menos del de hoy. Es el giro de la silla 2, con el lazo que crece hasta la medida de la cuerda, pero sobre el eje del lazo del español: `_eje_de_la_u` está hecha para la U ancha de la silla, y en este seno largo y angosto da un eje girado 69° (el primer intento, `esp-2n1.pkl`: 0 fallas y sin ondas, pero un gancho en la punta y los firmes 2 d a un lado).
  - **El cambio ya está en la rama** (`lazos._torcer_un_eje`, marca «torcer-un-eje» en `LAZOS`): la guía es la misma, nodo por nodo, que la de la pieza que vio. La guía de antes (`animar.TORCER_LAZO` y `_tramo_largo_torcer`) la usaba solo este paso, y se quitó. Lado a lado: `D:/nudos/no-atan/espanol-2/espanol-2-hoy-y-nuevo.mp4` y `.png`.
  - Con la medida de ondas ajustada del atado (78bb0675, 22 dic), el paso 2 de antes daba falla siempre, empiece donde empiece (0,25 s, hasta 11 dobleces). Sin falla: la pieza nueva, el español 3 a 7, la silla, el arnés y los tres apretados B.
- [x] Las previas enteras con su apretado, con la previa rápida: `D:/nudos/no-atan/previas/`. Revisadas, y las tres aprobadas.
- [x] La rama nueva sobre `main` (22 dic): `claude/no-atan-sobre-main`, sobre f5dbeecd, con el atado y la previa rápida adentro. Reemplaza a `claude/no-atan-silla-espanol`, que queda como estaba. Chocaron `animar.py`, `prueba_atar.py` y `docs/comandos.md`, y se juntaron las dos partes; con las escenas (a539f5ed), sin choques.
- [x] Los tres nudos atados con la rama nueva (22 dic, ee4b01d8): el español (4,5 min), la silla (5,6 min) y el arnés (1,4 min), con su apretado, 0 fallas y sin ondas. Contra lo que aprobó Gabriel (`D:/nudos/no-atan/aprobados/`), todos los cuadros iguales, a 0,00001 d o menos: los pasos, los apretados y los finales. El español 2 es la pieza nueva que eligió. La imagen: `D:/nudos/no-atan/finales-rama/tres-finales.png`.
- [x] Las guías de los 36 contra `main` (334437ed): 142 de 154 iguales; distintas, solo las 6 del español y las 6 de la silla. Con los de varias cuerdas, que antes no se comparaban. La cabeza de turco no tiene guías: el video todavía no la ata. No mira el apretado de los demás nudos: eso lo cubre la suite.
- [x] Las pruebas de los lazos, las gazas, la previa, el apretado, las ondas y el video: 74 de 74 (22 dic).
- [x] La suite entera sobre `main` con las escenas (22 dic, 93fbfe61): 3449 de 3449, con 1 que se salta sola (ata 10 minutos con el motor); 20 min, 4 archivos a la vez. Después `main` solo cambió documentos y tareas.
- [x] `prueba-atar` corre también el apretado, avisa si el final elegido no es el que más aprieta y deja los dos lado a lado (22 dic). La tabla de los 36: `D:/nudos/no-atan/tabla-apretados.md`; por mirar, la eslinga de barril.
- [x] Refuerzo de cabo: los dos cambios de Gabriel (21 dic), solo en el video, atados enteros con 0 fallas. Aprobado, con la previa v4 («Apruebo el refuerzo de cabo así», 21 dic).
- [x] Las previas aprobadas por Gabriel el 21 dic: arnés de hombre, mariposa alpina, adujado, tensor, ocho doble (v2) y refuerzo de cabo (v4).
- [x] La suite entera sobre a40fd6ae: 3173 de 3173 (21 dic, 38 min). Huellas contra main: 125 de 140 iguales; las 15 distintas, solo pasos de los ocho nudos de esta tarea. `comparar`: ocho doble y refuerzo iguales a main.
- [x] El as de guía español 5: el lazo suelto se cerraba en un rizo (aviso del prusik, 21 dic). Ya no: se dobla por encima.
- [x] El naranja de las previas salía corrido lo que el video lleva de firme de más (`prueba_atar.cargar_cuadros`, corregido el 22 dic; el video final lo toma de las poses). De las aprobadas: mariposa alpina 2 a 6, arnés 2 a 4, ocho doble 2 y 3, refuerzo 1 y 2, y el final del tensor 5. El adujado, bien.
- [x] `referencia` y `comparar` de cada nudo arreglado contra `main`: «4 de 4 nudos iguales» (el arnés, la mariposa, el adujado y el refuerzo; 21 dic).
- [x] Una previa por nudo cuando ate (960 × 540), mandada a la gestora con su tira: el arnés, la mariposa (la segunda, sin el rollo del paso 2), el adujado (la segunda, sin ondas) y el refuerzo (21 dic). En el refuerzo 3, el extremo se ve algo ondulado en el aire: la guía lo estira hasta un 16 % donde se junta con lo que queda sobre el cabo. Armarla tramo a tramo hace que el codo entre en el cabo (0,1 d) o se encoja (0,73 h).

## La eslinga de barril (22 dic, rama `claude/eslinga-de-barril-guia`)

**El paso 4, corregido** (Gabriel: «Sí, corregirlo»): la secuencia es «3O 4U 5U 6O 4O 3U 6U 5O», con las puntas por fuera del anillo. El texto y el QR, iguales. Gabriel repitió el filtro 1 con la ficha 20eace90 y pasó (22 dic); no contó detalles de las puntas ni del balde. Está en `cuerda-ok` hasta que el sitio lleve el paso corregido, como el prusik.

- La ficha se construye sin el motor, como la publicada: 0 fallas en los pasos, el error, el terminado y los apretados. Los pasos 1 a 3 tienen el modelo igual; en la imagen se corre un pixel la cámara, que es una sola para todos.
- **El error** sigue siendo el cruce 6 al revés, y sigue siendo de verdad: es lo que queda al bajar el anillo sin haber hecho el medio nudo sobre la tapa, que es lo que manda a rehacer su texto. Ahora el que pasa las dos veces por debajo es el extremo que sube; antes, la punta del chicote.
- **Las frases** de la ficha, la verificación, la voz y la escena del arroyo siguen ciertas: ninguna dice por dentro o por fuera.
- **El visor,** revisado paso por paso en computadora y en celular, sin errores.
- Las imágenes: `D:/nudos/no-atan/barril/ficha/hoy-y-corregida.png` y `ficha/visor/`.

**La guía propia de los pasos 2 a 4** (`nudos/barril.py`), sin atar todavía:

- La cuerda de más va repartida entre las dos puntas, y el centro queda quieto bajo el barril (se corre 0,07 d como mucho; antes, de 4 a 14 d en cada paso). Con eso se van también los 2,7 d que faltaban al comienzo del firme.
- Cada cuadro es una cuerda entera, tendida desde el centro hacia cada punta: no falta ni sobra, así que no se arruga.
- Paso 2 (10,4 s): el firme va a su lugar, sube la punta del chicote, pasa por encima del firme, vuelve por debajo y la mano tira. Paso 3 (2,1 s): se abre. Paso 4 (7,1 s): el anillo baja por el borde, los dos lados a la vez, y después las puntas suben por fuera.
- Medido sin el motor en todos los cuadros: nada se atraviesa, sin ondas, tramos de 0,96 a 1,04 h, 0,025 d adentro del barril como mucho y 236 d/s² (el límite es 300). El radio más cerrado, 0,82 d (el límite de la ficha es 0,9), un momento del paso 2, cuando el seno se acorta sobre la tapa.
- La previa y la tira: `D:/nudos/no-atan/barril/guia-previa.mp4` y `guia-tira.png`. Muestra la guía; el motor la puede mover un poco.

**Por qué tardaba tanto cada prueba** (medido sobre los cuadros del 9 dic): nueve décimas del tiempo eran el roce con el barril. Su malla llevaba un punto cada 0,25 d también en lo recto (5763 vértices); con 1091 la superficie es la misma, y cada vuelta del cálculo baja de 72-91 ms a 31-35 (`barril.Ligero`; solo para atar el video, así los modelos de los 36 no cambian). Además, la guía de antes metía la cuerda en el barril y la hacía correr por debajo.

**Por tramos cortos, sí se puede:** cada cuadro es una cuerda entera, así que el motor puede empezar en cualquiera. `D:/nudos/no-atan/barril/atar_tramo.py <paso> <i> <j>`. Los momentos difíciles: el 2, cuadros 430 a 602 (la punta pasa por debajo del firme), y el 4, 120 a 205 (los dos lados pasan el borde).

Falta:

- [x] El movimiento de la previa, aprobado (Gabriel, 22 dic: «Apruebo»).
- [x] Con el motor (23 dic, `fila-3-tramos.sh` y `fila-4-entera.sh`): los dos tramos cortos, el modelo (490 s) y los tres pasos enteros con el apretado, 2115 cuadros en 515 s, 0 fallas. `build/atar/eslinga-de-barril.npz`; el movimiento, dibujado sin tarjeta, en `D:/nudos/no-atan/barril/motor-previa.mp4` (`motor_ver.py`).
- [x] El final del video, aprobado (Gabriel, 23 dic: «A, el de la ficha»), con `D:/nudos/no-atan/barril/finales-del-video.png` (`finales_lamina.py`). A, el de la ficha, 78 d de cuerda dentro; B, el del motor, 80 d, con el firme arrastrado por fuera del balde. Es la línea en `APRETAR_POR_RONDAS`. La rama entra después de la junta de los diez, con un atado entero del nudo y la suite en la ventana de la gestora.
- [x] Al final del paso 4 la cuerda quedaba casi quieta 5,4 s: el roce la sujeta por debajo del balde, a 0,5 d de su pose. `ACOMODA` no sirvió (atado otra vez el paso 4, 304 s, 0 fallas: 5,9 s). Ahora, asentada 0,4 s, va a la pose sin motor en 0,6 s, saliendo y llegando despacio (`ACERCA`, 23 dic): de 5,6 a 1,0 s, 0 fallas, en el mismo sitio, y ya no para en seco (el último cuadro avanzaba 0,033 d; ahora, 0,0001). Comprobado por el camino del código con los cuadros del motor de antes (`paso4_sin_motor.py`), sin atar otra vez el nudo entero. El video de antes y ahora: `D:/nudos/no-atan/barril/paso4-antes-y-ahora.mp4`.
- [x] Sobre la junta de los diez (`claude/junta-eslinga`, d55bd112 más lo de aquí; 23 dic). El nudo entero, atado con el código junto (`prueba-atar`, 420 s): 0 fallas, 31,1 s de video contra 35,2, y termina con el final «ficha» en la misma forma, sin diferencia. Los pasos 1 a 3 y el 4 hasta las puntas, idénticos. Ahí se vio que `ACERCA` también tocaba el apretado, que lleva el número del último paso: 27 cuadros de más, casi quietos. Corregido; el apretado vuelve a sus 123 cuadros (`junta_sin_motor.py`, con los cuadros del motor de esa corrida) y el video queda en 30,7 s.
- [x] Si el nudo publicado sostiene igual (22 dic, `D:/nudos/no-atan/barril/levanta.py`, con el motor): sí. Dos manos levantan el balde de la ficha, con 20 N, y arriba recibe un empujón de lado de 5 N. La publicada sube 11,3 d y se inclina 0,6°; la corregida, 11,1 d y 1,3°. Con el error, la cuerda se suelta y el balde no sube. No se probaron tirones, más peso ni la cuerda floja. Recomendado a la gestora: sin aviso en el sitio. La imagen: `D:/nudos/no-atan/barril/levantar-el-balde.png`.
- [x] El sí de Gabriel a la ficha corregida (22 dic: «Apruebo la ficha»).
- [x] La hoja del filtro 1, con three.js (22 dic): `D:/nudos/filtro-1/eslinga-de-barril/eslinga-de-barril-hoja.pdf`, tres páginas, miradas en el PDF y mandada a la gestora. Se repite con `bash D:/nudos/no-atan/barril/hoja.sh`. Gabriel la ató: «Pasó».
- [ ] Las piezas del arroyo, con el paso 4 corregido (con el motor).
- [ ] El video del error (las asas sin enganchar): con esta guía la cuerda se atraviesa una vez. Nunca se ha atado.
- [ ] El apretado, cuando Gabriel conteste. No se pone la línea en `APRETAR_POR_RONDAS` hasta entonces.

## Apretar más tres nudos (22 dic, rama `claude/apretar-tres`, sobre `atado-33-tensor-pegado`)

Gabriel, al ver los 36 terminados: «le falta apretarlos más». A esta sesión le tocan la mariposa alpina, la silla de bombero y el nudo aguja. Van antes que atar la eslinga entera, y se integran con los demás de los nueve, con una sola suite. El código está en `D:/nudos/no-atan/wt-main`.

- **Lo hecho (hasta 777635e5, subida, sin integrar):** cada nudo tiene su fila en `apretar.AJUSTES`, con campos nuevos (`sostiene`, `tira`, `dedos`) explicados en el comentario de la tabla. `apretar(..., junta=)` pasó a `ajuste=`, que recibe la fila entera. La silla salió de `APRETAR_POR_RONDAS` y el nudo aguja, de `APRETAR_CON_EL_MOTOR`: el video usa las rondas de la ficha.
- **Medido, sin pytest:** 0 fallas por los dos lados y los mismos cruces. La cuerda dentro del nudo: mariposa, de 100,5 a 72,8 d; silla, de 141,4 a 122,2; aguja, de 61,7 a 55,4. Desde el último paso del motor, de donde sale el video: de 116,8 a 70,5; de 134,2 a 121,5; de 63,7 a 55,4.
- **La recta** desde lo que se sostiene llega a 0,6 d del cruce. Con 1,5, la cuerda hacía una S al salir del nudo; con 0,4, los cotes de la silla quedaban separados del centro.
- **Guiones e imágenes:** `D:/nudos/no-atan/apretar/` (`real.py`, `video.py`, `medidas.py`, `lamina_simple.py`; `camara.py`, el terminado con la cámara de la ficha, sin navegador; `lamina-<slug>.png`).
- [x] La mariposa alpina, aprobada (Gabriel, 22 dic: «Apruebo», con `lamina-mariposa-alpina.png`, 9258c74b).
- [x] La silla de bombero, aprobada (Gabriel, 22 dic: «Apruebo», con `lamina-silla-de-bombero.png`, 9258c74b). Después solo se enderezaron las puntas de sus firmes.
- [x] El nudo aguja, aprobado (Gabriel, 22 dic: «Apruebo», con `lamina-nudo-aguja.png`, 9258c74b), y su final del video, que reemplaza al de la previa del 16 dic. El quiebre del firme en el video ya está corregido.
- [ ] **El final del video, sin comprobar por su camino.** Con el motor, `animar.apretado_quieto` da por quieto un apretado con otra cantidad de nodos que el último paso (mariposa, 833 y 597; silla, 935 y 785; aguja, 472 y 383), `animar_apretado` da `None` y el video termina flojo. Lo arregla la sesión del prusik, sobre `claude/apretar-tres`. Las medidas y las vistas `video-*.png` de aquí salieron de `_rondas_como_ficha`, no de `animar_apretado`. Arreglado en 914acb55 (`claude/apretar-dos-cuerdas`), según esa sesión; aquí no se ha corrido. El final de los tres con `NUDOS_MOTOR=1` lo mira el atado cuando junte las ramas.
- La rama se junta con las otras dos de los nueve, con una sola suite: esta sesión no integra. Si una prueba obliga a cambiar la forma, la lámina va otra vez a la gestora antes de seguir.
- [x] El terminado de la mariposa, más de cerca (Gabriel, 22 dic: «B, más de cerca»): `x: [-7.8, 7.8]`, `y: [-4.8, 17.8]`, solo en `terminado`. Con la cámara de la ficha, la cuerda pasa de 2,1 a 2,7 mm impresos y los dos firmes salen por el borde. La silla y el nudo aguja se quedan con su encuadre: en la silla, las gazas ya ocupan todo el ancho.
- [x] Las puntas de los firmes hacían un doblez, porque sus tres últimos puntos se quedan quietos: se enderezan solo en el resultado (`_puntas_derechas`) y el nudo queda idéntico. En el video, el firme del nudo aguja ya no se quiebra.
- [x] Las pruebas (22 dic, de a un archivo y en un solo proceso, sin la suite entera): 13 archivos. `test_ajustes_apretado`, 13 bien y 3 mal, las del final del video (arriba). `test_largo_fijo`, 101 bien y 1 mal: `test_el_tensor_ajustable_se_aprieta_como_el_terminado_de_la_ficha_impresa`, con 1,01 milésimas de cuerda de menos contra un límite de 1. No es de esta rama: con el código de 570f4636 las 30 rondas salen idénticas, y sin el ajuste del tensor daría 0,88. Se le dijo a la gestora. Los otros once, sin fallas. Guion: `turno-3.sh`.
- [x] La imagen de la ficha de los tres, con three.js (`ficha-<slug>.png`, 23 dic): iguales a las láminas aprobadas, con las etiquetas libres. En el nudo aguja, al firme se le veía una esquina en el borde: su `terminado` lleva `x: [-21.5, 4.5]`, medio diámetro menos por la izquierda (de2548b5).

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`.
- `D:/nudos/atar-33/correr-rama.ps1 -Raiz <worktree> -Sal <carpeta> -Solo <nudo,nudo> -Juntos <n> -Minutos <tope>`: varios nudos con el motor.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/animar.py`, `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- **La máquina:** esta sesión ata hasta 3 nudos a la vez (CLAUDE.md, la regla del 21 dic); antes de lanzar, la memoria libre (con menos de 6 GB, espera). La tarjeta, solo dentro del candado de videos-scout. Desde un worktree, usa el venv de A: con `PYTHONPATH` al worktree e imprime `nudos.__file__` para comprobar que corre tu código (`docs/entorno.md`, los worktrees).
- Las salidas grandes, en `D:/nudos/no-atan/`.
- `referencia` imprime con Blender: va dentro del candado, como las previas.
- Los commits, en tu rama; la gestora integra. Nunca force push. Todo en español.
