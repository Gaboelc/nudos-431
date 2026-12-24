# Escenas de los 33, grupo 1

Cuatro escenas de «En la práctica»: `cumbrera-tensa` (tensor), `viento-roto` (pescador), `cuerda-del-toldo` (vuelta de escota) y `esquina-en-la-cumbrera` (prusik). Rama `claude/escenas-g1`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`.

## Estado (24 dic)

Las cuatro están hechas, con sus pruebas y sus previas en líneas, sin fallas. Ninguna está en `EN_EL_VIDEO`: eso lo hace quien las encienda. Cada `escena()` se corrió también por el camino del video (`arma_una.py`).

| Escena | Módulo (`nudos/escenas33/`) | Pruebas | Previa (`D:/nudos/escenas-33/g1/`) | Qué falta decidir |
|---|---|---|---|---|
| `cumbrera-tensa` | `cumbrera.py` | `test_escenas33_comedor.py` | `cumbrera-tensa-cotes-h/-v.mp4` | Nada: aprobada con sus tres tomas y, ya vistos, los dos cotes del final (Gabriel, 24 dic: «Apruebo») |
| `viento-roto` | `roto.py` | `test_escenas33_roto.py` | `viento-roto-h/-v.mp4` | Nada: aprobada con sus dos tomas (Gabriel, 23 dic) |
| `cuerda-del-toldo` | `escota.py` | `test_escenas33_escota.py` | `cuerda-del-toldo-h/-v.mp4` | Nada: aprobada con su toma vertical (Gabriel, 24 dic) |
| `esquina-en-la-cumbrera` | `esquina.py` | `test_escenas33_esquina.py` | `esquina-en-la-cumbrera-h/-v.mp4` | Nada: aprobada con sus dos tomas verticales (Gabriel, 24 dic) |

## La unión de los cuatro grupos (24 dic)

En la rama `claude/escenas-juntas`, desde `claude/escenas-33-sigue`, ya hasta `78c9021a`: el grupo 1 (`e2e99554`), el 2 (`8666628a`), el 3 (`c22fa859`), el 4 (`b9f8e9bd`) y el dibujo con el grosor y la lona. No está en `main`.

- **Los choques cayeron en las listas de escenas,** y quedó lo de todos. Dos no eran listas: `cumbrera.py`, donde va la del grupo 1 (la del 4 era una copia vieja), y la prueba de los planos seguidos, que junta las dos reglas (`CORTADAS`, del 2, y `Plano.empieza`, del 4).
- **Las tomas aprobadas que seguían en un json ya están en `planos.TOMAS`:** `pescador`, `pescador-cerca`, `esquina-c`, `prusik`, `toldo-a`, `tensor-b`, `tensor-b-cerca`, `cumbrera-b`, `balde-aire` y `espanol-cerca`. Las del disparejo, el arnés, el farol, el tronco levantado, el adujado, el tendedero, el anillo del prusik y la colchoneta las pasaron los grupos 3 y 4. `toldo-a` la usan también el pescador doble y el refuerzo de cabo.
- **Los lugares,** comparados dato por dato con `ca92983c`: siete de nueve son iguales. En el arroyo cambian el palo del balde, sus dos ramitas, sus dos amarres y la cuerda que pasa por él; en la cocina, las dos eslingas de la repisa. La colchoneta solo sale en su escena.
- **Las escenas encendidas** son diez: la sesión de las escenas agregó `rama-alta` (`4e25f325`). De las otras nueve, solo cambian los planos del atado de leña, el balde en el poste y el ojal del toldo, que ahora empiezan en el corte, sin espera (`f45689df`), y el reel del tendedero de la margarita (`24eb8285`).
- **`anillo-del-prusik` está en `dibujo.CON_SUS_PRUSIKS`:** ata sus dos prusiks, y el toldo no le pone los del lugar.
- **Los saltos después de un corte** (los buscó el grupo 2): el prusik en la cumbrera se tensa desde el corte (`espera=0.0` en «tensar»). El grupo 4 corrigió los del tendedero y el anillo del prusik; en el tendedero, la mano trae la taza y el farol desde el costado (`argollas.DE_LADO`; Gabriel, 24 dic: «Sí, de lado»).
- **El detector de saltos** (`python -m nudos.saltos <slug> <escena.pkl>`), pasado por las 18 escenas armadas de los cuatro grupos y el ojal del toldo, con los planos de la unión: los dos del ojal los corrigió la sesión de las escenas, y queda uno en el tendedero de argollas, que casi no se nota (`escenas-g4.md`).
- **Espera a Gabriel** la pañoleta, y sus tomas no están en `planos.py`.
- **Los arreglos de los saltos,** cada uno en su commit, por si hay que sacar alguno con `git revert`: la olla del trípode (`6623dd57`), las del diagonal (`ff387c2f`) y el firme de la leña (`009f24c4`). Gabriel los aprobó (24 dic: «Sí, los tres»).
- **La ropa del tendedero de la margarita** entra por el costado, y en el reel se pasa de lejos con toda ya colgada (`24eb8285`). Lo decidió la gestora mientras Gabriel dormía; él ya había aprobado la escena y no la ha visto así. Se saca con `git revert 24eb8285`.
- **La repisa de la cocina** cuelga de sus dos eslingas (`91d21f8b`). La primera vez que se prepara la cocina de los 33 se ata la eslinga (unos 5 minutos y medio de motor) y queda en `build/utileria/apretados/eslinga-cargada.npz`; se puede copiar de otro árbol.
- **Las voces que se adelantaban a la imagen** (24 dic, en `claude/escenas-voz`, encima de la unión): esperan al motor en la roldana, el tendedero de argollas, el destorcedor, el trípode, el atado de leña y el viento al árbol, cada una en su commit. Lo decidió la gestora mientras Gabriel dormía. `Voz.con` admite ahora (fase, segundos). El texto y los reels no cambian. La del asta se queda como estaba, porque atrasarla dejaba «La bandera sube» para cuando ya había subido; también el perímetro, la mesa y el adujado. La lista: `D:/nudos/escenas-33/g1/voces-adelantadas.md`.
- **Una voz nueva que espere** necesita su fila en `SE_VE` (`tests/test_planos.py`): qué dice, y en qué fase y a qué segundos se ve. La prueba falla si se dice antes.
- **Pruebas de la unión** (24 dic, con todo junto): pasan las 1573 de las escenas, los planos, los lugares, las telas, el dibujo y los saltos. No se corrieron la suite entera ni las que abren Blender. La pañoleta torcida del grupo 4 (`8eb3a90c`) no está: Gabriel no la ha visto.
- **Al integrar** vencen las telas guardadas y los cuadros de «En la práctica»: cambian `telas33/pieza.py`, `lugares.py` y `render/blender/lugares.py`.

**La tela de la tienda:** esta rama agrega `viento-roto` a `telas33/pieza.TELAS`. La huella de cada tela incluye ese archivo, así que al integrarla vencen las tres guardadas (el asta, la anilla y la estaca), aunque su movimiento sea el mismo. Se mueven una sola vez, al final, cuando estén agregadas todas. `cuerda-del-toldo` no toca las telas.

## Los dos cotes de la cumbrera (24 dic)

- **De dónde salen** (`cumbrera.Cotes`): del atado de la media llave y dos cotes, desde que el chicote deja el poste, a 5 veces su velocidad. El firme de esa ficha va derecho en la cuerda que vuelve del árbol al seno. La escena pide también ese atado (`al_dia.exigir`); por eso esta rama trae `bf62337a`.
- **Alrededor de una sola cuerda,** la que vuelve al seno, a 42 d del árbol: ahí se ven en `tensor-b-cerca`, también en vertical. Los cruces son los de la ficha, vistos desde la cámara, pero en espejo: aquí el chicote llega por arriba de la cuerda.
- **Solo se mueve el chicote** mientras se atan: el nudo, las líneas, las vueltas y la cumbrera quedan quietos.
- **La toma «tensar»** pasa de 9,1 a unos 15 s. Al terminar, el plano siguiente ya es `tensor-b-cerca`, 4 s: no hay que tocar `planos.py` para verlos de cerca.
- **«Sopla el viento» espera al viento** (Gabriel, 24 dic: «Sí, que espere»): en «tensar», `Voz("uso", 2, con="viento")`. Se dice a los 35,6 s y el viento llega a los 35,4; antes se decía a los 25,8. La voz calla casi 10 s mientras se atan los cotes, y la escena dura 1 s más. Los reels no dicen esa frase.
- La copia del tensor de las demás escenas (`utileria.TensorEnArbol`) sigue sin cotes.
- **La pieza y las previas con los cotes:** `cumbrera-tensa-cotes.pkl` (3841 cuadros, 0 fallas), `-h.mp4` y `-v.mp4`. La pieza se armó por el camino del video (`escenas33.aplicacion`), con la corrida del motor de `tensar` ya guardada, que los cotes no cambian; es idéntica a la de las previas. Las `cumbrera-tensa.*` son las de antes, sin cotes.

## El dibujo con luz

Está en la rama `claude/dibujo-grosor-y-lona`, que sale de `claude/escenas-33-sigue` y se junta con esta sin choques. Solo cambia `escenas33/dibujo.py` y `practica33.py`, con sus pruebas en `test_dibujo33.py`. Cambia la huella de «En la práctica» de los 33: espera a que empiece el 4K del ballestrinque.

- **El grosor** de cada cuerda sale de `datos["grosores"]`; la que no está ahí es de 1 d.
- **El toldo que se mueve** (`dibujo.Toldo`), si la escena trae `deformables`: el lugar va sin la lona quieta y sin las cuerdas que se mueven con ella, y en cada cuadro van la lona, sus ojales, la cumbrera hasta el tensor del árbol B, los dos prusiks y la cuerda del poste con su vuelta. El farol, la vuelta de escota y el algodón siguen a sus ojales (Gabriel, 21 dic).
- **El cordel del farol va 18 cm más corto** (`dibujo.CORDEL_CORTO`; Gabriel, 24 dic: «Sí, acórtalo», solo en las escenas con viento): con el del lugar, en la ráfaga más fuerte el farol se metía 15 cm en la mesa, y así quedan 3,5 cm libres. Mide lo mismo en todas las escenas; el nudo y el lugar quieto no cambian (32d39abe).
- **Una escena que ate sus propios prusiks** va en `dibujo.CON_SUS_PRUSIKS`. Hoy están `esquina-en-la-cumbrera` y `anillo-del-prusik`.
- **Lo que se usa del as de guía** se reconoce por su nombre (`comedor.cuerda`): «cumbrera» (obligatoria con la lona), «nudo-a», «lado-poste» y «lado-arbol». La del poste lleva el estilo del lugar, claro, aunque la escena diga otro.
- Un cuadro del viento pesa unos 150 MB en mallas y se arma en 1,5 a 2 s por proceso.

**Vistas con luz** (24 dic, `D:/nudos/escenas-33/g1/`): el cordino de 5 mm, la cuerda de 12 y la lona en dos momentos (`luz-grosor-y-lona.png`), el farol con el viento más fuerte (`luz-farol.png`) y el viento roto en el segundo 9 (`luz-viento-roto-9s.png`). Salen bien. Son cuadros sueltos de 1920 × 1080: ninguna escena se ha dibujado entera. Los arma `cuadros_luz.py preparar`, sin tarjeta, y los dibuja `fila_luz.sh`, que entra solo al candado y pide 12 GB libres.

**Las dos partes del viento roto van crema** (Gabriel, 24 dic: «Sí, los cuatro»), y así se dibujan ya (`dibujo.ESTILO`). La escena del farol (grupo 3) no tiene viento y usa la cumbrera quieta del lugar, así que su cordel no cambia.

**El simple en el ojal** (`ojal-del-toldo`) lleva la lona desde la rama `claude/ojal-con-lona`, que sale de la del dibujo y ya trae `claude/escenas-33-sigue` hasta `3bd0b8e5`. Su cuerda, sus fases y sus medidas son las mismas de la pieza de hoy, número por número (`compara_ojal.py`), y el ojal dibujado es el que sigue la cuerda. Trae `comedor.py`, igual al de esta rama. No se ha visto con luz.

`"$P" $S/compara_dibujo.py` compara el dibujo nuevo con el de `a32b5e5b` en 13 escenas ya hechas: las mallas salen iguales, byte por byte.

## Los otros errores (24 dic)

**Aprobados por Gabriel** (24 dic, 15:29; `docs/decisiones.md`): los cinco quietos, los cuatro animados y el trípode quieto. El ballestrinque doble va quieto, y su texto se decide cuando él lo pruebe con cuerda.

En la rama `claude/otros-errores`, desde `claude/suite-24dic` (`e3e8c617`). Eran once los que salían con el aviso «Pendiente»: cinco van quietos, con la ✗ y el paso correcto con la ✓, y seis, animados. Los textos, la voz y las tomas no cambian. Los reels no dicen estos errores.

**Quietos:** arnés de hombre, as de guía español, mariposa alpina, puño de mono y cabeza de turco. Los aceptó la gestora mientras Gabriel dormía; él los ve en el informe. El video de la cabeza de turco todavía no existe (`animar.poses_video` no sabe pasar al anillo): su forma queda lista.

- **Las láminas** (hoy y la propuesta, con la cámara del video, en líneas): `D:/nudos/escenas-33/g1/otros-errores/`, de `1-` a `5-`, y `todas.png`. Las arma `laminas.py`. Nada se ha visto con luz.
- **De dónde sale la cuerda:** del motor, que tira del último paso como dice la voz (`nudos/otros_tirados.py`, de 10 segundos a 5 minutos cada uno). No se ata nada. Queda en `specs/otros/cuerdas/`, y el video la lee de ahí, sin el motor (`cuerda` en `docs/formato-spec.md`). Ningún cruce se invierte.
- **La huella del atado sigue en `a065faabdc5b65a0`,** y no se tocó ninguno de los archivos que la mueven, ni `fallas.py`, ni `montaje.py`.

**Animados:** amarre redondo, amarre trípode, ballestrinque doble, tensor, eslinga de barril y fugitivo (Gabriel, 23 dic: «Quietos, menos los 7»; el séptimo es el de la liberación, del prusik).

- El tensor también se entiende quieto: `f2a1ab05`, revertido en esta rama, con su lámina en `opcion-quieta/`.
- **Atados el 24 dic con `nudos/otros_en_uso.py`** (d = 8 mm). La página con los seis y sus previas en líneas: `D:/nudos/escenas-33/g1/animados/pagina.html`. Lo atado, en `animados/cuadros/`; nada en `D:/nudos/cuadros`.
  - **Tensor:** 30 N en el firme. Al soltar el chicote, el firme cede 8,3 d en 5 s; sostenido, 0,6 d.
  - **Fugitivo:** el nudo con sus extremos al revés. Con 30 N el chicote aguanta y el firme lo deshace en 5 s; el bien hecho aguanta el del firme. Va 5 d a la izquierda en el poste: desde el lugar de la ficha, la cuerda se apoyaba más allá de la punta dibujada.
  - **Eslinga de barril:** balde de 20 N y la cuerda a 1,2 cm del centro: se inclina 31°; por el centro, 0,5°. A 0,8 cm, 20°; a 1,6 cm, 39° y se sale a los 3,3 s. Las manos se detienen cuando el balde subió 3 d: ya se inclinó, y más arriba la cámara tenía que alejarse.
- **El ballestrinque doble va quieto por ahora** (la gestora, 24 dic; `318b7bac`). En el motor pasa al revés de su texto: con 120 N el del error se corre 0,2 d y aguanta; el bien hecho, 5,2 d. Partiendo flojos, 1,2 y 5,6. Solo flojos y con 30 N cede más el del error (1,0 contra 0,1), y también aguanta. El motor ya había soltado el balde con este nudo, y con cuerda real aguantó. Gabriel lo prueba con cuerda, de las dos formas y tirando a lo largo del palo, y según eso el texto se corrige o se queda. Los ensayos: `animados/tmp/bd-*` y `animados/previas/ballestrinque-doble.mp4`.
- **Salen en el video desde `7c622072`.** `video.errores` trae solo `otras` cuando el principal es `uso: ninguno` (`_solo_otros`), y el montaje deja el principal quieto. El balde que se mueve es el de la ficha (`cuerpos_video.balde`), y el tensor se ve desde 0,6 s antes de soltar. Cómo sale cada uno, con su cámara y su voz escrita, en líneas: `animados/en-video/` (`en_video.py <nudo> <salida> --mp4`).
  - **Comprobado:** con lo guardado en `D:/nudos/cuadros`, el cuadrado, el as de guía, el ballestrinque, la eslinga de andamio y la vuelta de braza se montan igual que con el código de antes, cuadro por cuadro, en el video y en el reel. La huella del atado sigue en `a065faabdc5b65a0`.
  - **Al armar el video de verdad se atan otra vez,** de 5 a 11 minutos cada uno: su huella lleva el nudo apretado y el código, y las piezas de `D:/nudos/cuadros` se atan de nuevo antes.
- **Los cuatro atados, para la ventana del sello:** `D:/nudos/escenas-33/g1/animados/cuadros/<nudo>/otros.npz` y `otros.json`, del tensor, el fugitivo, la eslinga de barril y el amarre redondo, atados con el código de `7e778ab5`. **Valen también con la junta `60d55d55` dentro:** la huella que pide ese código coincide con la guardada en los cuatro, y también con `048cecf6` (24 dic). Van en `D:/nudos/cuadros/<nudo>/`. Si faltan ahí, o si su huella no coincide, el 4K ata ese error con el motor en medio del video.
  - El del redondo sale del amarre bien hecho de su último paso: sirve mientras no cambien el código ni su especificación.
  - Los otros tres salen del nudo apretado que hay hoy en `D:/nudos/cuadros`. Si al sellar ese nudo sale distinto, hay que atarlos otra vez (5, 11 y 7 min).
  - **Para comprobarlos después de sellar**, desde la raíz del código con el que se sella y con `PYTHONPATH` ahí. No ata ni escribe nada:

    ```bash
    PYTHONPATH="$(pwd)" PYTHONUTF8=1 NUDOS_MOTOR=1 NUDOS_CUADROS=D:/nudos/cuadros bash D:/nudos/escenas-33/g1/py.sh D:/nudos/escenas-33/g1/animados/comprueba.py D:/nudos/escenas-33/g1/animados/cuadros
    ```

    Dice «SIRVE», «HAY QUE ATARLO OTRA VEZ» o «FALTA» de cada uno, y sale con 1 si alguno no sirve. Sin la carpeta del final, mira los que ya se copiaron en `NUDOS_CUADROS`. Probado con las tres respuestas (24 dic): con 0,0001 d de cambio en un punto del tensor, pide atarlo.
  - **Para atar uno otra vez** (el tensor, el fugitivo o la eslinga; sin tarjeta), y después copiarlo. Al redondo no le hace falta por el sello; si cambia el código, `ata_palos.py amarre-redondo`:

    ```bash
    PYTHONPATH="$(pwd)" PYTHONUTF8=1 OMP_NUM_THREADS=2 NUDOS_MOTOR=1 NUDOS_CUADROS=D:/nudos/escenas-33/g1/animados/cuadros bash D:/nudos/escenas-33/g1/py.sh D:/nudos/escenas-33/g1/animados/ata.py tensor
    ```
  - Vencen si cambia `otros_en_uso.py`, `otros.py`, `en_su_poste.py`, `dos_manos.py`, `tira_del_chicote.py`, `fallas.py` o el texto del error; el del redondo, también con `palos_en_uso.py`.
- **El prusik revisó `7c622072`** (24 dic): las huellas de sus nueve errores no cambian y no vio nada mal en `video.py` ni en `montaje.py`. No corrió las pruebas ni miró los videos.
- **Trípode, «Las vueltas demasiado apretadas»: quieto** (la gestora, 24 dic; `7e778ab5`). En la ✗, el amarre cerrado; en la ✓, el bien hecho con las patas abiertas, que es el último cuadro del uso de su error principal: no pide motor. Las tarjetas dicen «Otro error: no abre», con «Las vueltas demasiado apretadas» debajo, y «Abre», con «Termina el ballestrinque». La forma, `specs/otros/amarre-tripode.yaml`, con `bien: usado` y `letreros`, nuevos en `docs/formato-spec.md`. La lámina: `animados/previas/tripode-en-el-video.png`.
  - Por qué no va animado: con 20 N en la pata del medio, las vueltas al triple de tensión (294 N) la dejan abrirse 5,3°, y el bien hecho (98 N), 10,6°. Hay que mirar dos veces (`animados/previas/tripode-muy-apretado.png`). El atado apretado tampoco pasa el control del largo: se acorta 0,58 %, y el tope es 0,5 %. Con 60 N el bien hecho llega a 16,8° y resbala 0,24 d; el tope escrito antes era 20° o más y 0,2 d o menos, así que no se siguió.
  - La tarjeta de la ✓ de cualquier error, el principal o uno de los otros, lee ahora `guion.titulo_en_video` y no la especificación (`009b3dd2`; la gestora, 24 dic). Hoy solo cambia la del trípode.
  - Los demás errores quietos salen iguales (24 dic, `animados/quietos.py` y `compara_quietos.py`): 34 nudos con el código de `60d55d55` y con el de `954aa2c3`, en horizontal y en vertical, comparando cuerda, cámara, palos, tarjetas y tiempos. El ballestrinque doble cambia porque su error quieto (`318b7bac`) no estaba en la junta. El cabeza de turco no se compara: con ninguno de los dos códigos se puede montar su video. Tarda una hora y media, casi todo en la cornamusa.
  - El reel no lleva los otros errores: la lámina en vertical es la del video entero en ese formato.
  - La ✗ es una ilustración: en el motor, el apretado se abre un poco. Y la tarjeta de su ✓ no lleva el tinte verde del cuadro, porque `tarjetas.js` solo lo pone en las que no traen letrero; cambiarlo vence las tarjetas guardadas de todos los nudos.
- **Redondo, «Un solo amarre para alargar un palo»: animado** (la gestora, 24 dic; `136aff68`). Un solo amarre, bien hecho, en dos palos de 57 d que se juntan 30: una mano levanta la punta de uno con 20 N y giran 13,9°, sin fallas. Con los palos cortos de la ficha giran 6,8° y no llegan al tope escrito antes, 10°, que no se movió.
  - La toma empieza ya con los palos largos, así que no hay salto. Se ven enteros en horizontal y en vertical, apoyados en la mesa y sin atravesarla. Va más de costado (`POLAR_TABLA`): desde arriba, el giro casi no se notaba.
  - Sale solo la falla. La lámina con los dos amarres, por si Gabriel quiere ver la ✓: `animados/previas/redondo-un-amarre-o-dos.png`. Los dos amarres están dibujados, no ensayados. Como sale en el video: `animados/en-video/amarre-redondo.mp4` y `amarre-redondo-vertical.mp4`.
- **Al comprobar:** las piezas de `D:/nudos/cuadros` tienen el sello del 23 dic, no el de `a065faabdc5b65a0`. Por eso `animados/ata.py` les lee el último cuadro y no pasa por `video.atar`, que las ataría enteras.

## Cómo están hechas

- **El toldo es el del as de guía** (`comedor.piloto`), sin volver a atar nada. `estado` dice qué cuadro del as de guía va en cada cuadro de la escena, y de ahí salen la cumbrera, los lados y la lona. Solo la cumbrera del tensor corre el motor (`cumbrera.tensar`): parte del toldo tenso, alarga la cuerda 8 d hasta que cuelga y la vuelve a acortar.
- **Los cortes que ningún plano muestra** son fases o saltos entre dos planos: «a la estaca» en el pescador, «al árbol» en la escota, y de «correr» a «tensar» en el prusik, donde se pone el toldo.
- **La escota en el árbol C** (radio 25): los cotes van a 14 d (`escota.MARGEN`). Con los 5 d de `puntas.MARGEN_ARBOL`, la cuerda dobla a menos de 0,9 d.
- **El prusik va a escala exacta:** la ficha tiene la gruesa de 1,5 y aquí el cordino mide 2/3 d en la cumbrera de 1 d. La ficha queda parada (`EnLaCumbrera.pone`): su −x cuelga hacia abajo y su cara mira a +y, donde están las tomas.
- **El anillo se ata como en el video de la ficha,** con el pescador doble cerca (`del_atado`, con `dos_cuerdas_dibujo.pescador_en`). Al apretar ya no cambia de largo, y el pescador doble baja lo que sale de las vueltas. Los tramos se abren parejo hasta él (`abierto`): en la ficha se abren donde ella lo tiene, más arriba.
- **Con el toldo puesto,** los prusiks son los de `utileria.prusiks_cuadro`. En el ojal, el anillo doblaba hasta 54° entre dos nodos; `redondo` lo deja en 20° sin tocar las vueltas del nudo, que si se promedian se encogen dentro de la cumbrera.
- **Se corre 16 d y no más:** con 26 d, el atado y su lugar no caben juntos en la toma vertical propuesta.

## Para seguir

`source D:/nudos/escenas-33/g1/env.sh`, desde la raíz del worktree, y de ahí:

- `"$P" $S/arma_esquina.py` (o `arma_escota.py`, `arma_roto.py`): la escena, a `*-dev.pkl`. Los prusiks del as de guía quedan guardados en `prusiks-dev.pkl`: si cambia `utileria.py` o el as de guía, hay que quitarlo.
- `"$P" $S/hoja.py <pkl> <escena> <png> <toma> k…`: cuadros sueltos. `compara_tomas.py`: las tomas aprobadas y las propuestas, lado a lado. `revisa.py`: saltos, quiebres y si la cuerda se toca.
- La previa: `"$P" D:/nudos/escenas-33/guiones/previa33_lineas.py <pkl> <escena> <mp4> [--vertical] [--tomas json] [--hoja png]`.
