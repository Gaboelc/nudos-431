# Prueba: las telas que se mueven

## Objetivo

Que en las nueve escenas de los 33 con viento y con la tela quieta, la tela se mueva con el motor. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

## Qué hacer

1. **La bandera** (nudo aguja, vuelta de cornamusa y amarre redondo). El punto de partida es `D:/nudos/motor-mejoras/bandera.py`: ya ondea con `PiezaLona` y el viento de `redondo.campo()`, a 0,32 s por cuadro. Falta sujetar la orilla del asta, que en esa prueba va suelta entre los dos ojales.
2. **La tienda** (tensor ajustable, liberación rápida, pescador y media llave y dos cotes): `lugares.malla_tienda`. Los palos no se mueven; el techo y las paredes se inflan y se sacuden un poco, sujetos donde van los vientos. Las cuerdas quedan como están: la tela no tira de ellas en esta prueba. Si la tela y la cuerda se separan a la vista, dilo.
3. **Lo colgado en el tendedero** (mariposa alpina, `arboles`: `_tela_de_prenda`, `malla_ropa`) y **la lona de la leña** (fugitivo: `lona_sobre_la_pila`), que se apoya en la pila y en las piedras.

Cada tela se le muestra a la gestora apenas esté, sin esperar a las demás. El motor de telas: `nudos/fisica/tela.py`, `conjunto.py` y `viento.py`; el toldo, que ya se mueve, en `nudos/toldo.py`.

## Qué medir

- **La bandera nunca toca el suelo** (Gabriel, 21 dic): la distancia más chica al suelo en toda la escena.
- Si la tela se atraviesa a sí misma, a un palo, a la cuerda o a la pila, en qué cuadros y cuánto. La tela del motor no choca consigo misma: si se nota, di qué costaría.
- Los subpasos sin converger, los segundos por cuadro y lo que pesa cada tela guardada.
- Que el primer cuadro no salga de una tela caída: el viento empieza antes de la toma.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/telas/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Estado

**Gabriel decidió el 23 dic: «Las cuatro».** Se mueven la bandera, la tienda, la toalla y la lona de la leña (la corregida); la camisa, la pañoleta y las medias se quedan quietas. Ya está programado, en la rama `claude/prueba-telas-e739f6`, sin PR y sin integrar.

### Lo programado (23 dic)

- **`nudos/fisica/telas.py`**: lo que al motor le faltaba (los apoyos lisos, las dos capas, la tela de varios paños y el aire sobre un cuerpo cerrado). `conjunto.py`, `tela.py` y `viento.py` quedan como en `main`: cuentan en la huella del toldo del as de guía.
- **`nudos/telas33/`**, fuera de `nudos/escenas33/`:
  - `telas.py`: las cuatro telas. La tienda, la toalla y la lona salen de la forma aprobada, exacta. La bandera entra ya volando.
  - `pieza.py`: qué escena mueve cuál (`TELAS`) y su pieza, guardada con su propia huella. Se corre después de la escena, con su viento y con lo que ella mueve: `python -m nudos.telas33 <escena> <escena.pkl> <carpeta>`. Si la tela no converge, no sale de la aprobada, se cruza más de 0,5 d (la tienda, más de 0,1), un palo de la tienda asoma por la lona o la bandera baja a menos de 20 d del suelo, no se guarda.
  - `dibujo.py`: junta la pieza con el lote de `escenas33.dibujo.lote` (`en_el_lote`) y llama a Blender (`dibujar`).
- **`render/blender/telas33.py`**: pone los vértices de cada cuadro. Solo usa `lugares.py`, no lo cambia, y basta importarlo después de los otros ajustes (`mece.py`, por ejemplo) para que se sumen.
- **La raya del alero**, corregida en `lugares.malla_tienda`: una fila de la malla va justo en la costura. Antes la pared cruzaba el techo en 253 lugares, hasta 0,34 d; ahora, 0,0 d.
- **Lo de la prueba** (`telas_prueba.py`, `telas_dibujo.py`, la camisa, la pañoleta y las medias) ya no está en la punta de la rama: queda en el commit `73035c1c`.

**Las huellas,** comparadas con las de `main`: iguales la del atado, las tres de «En la práctica» de los pilotos, la del dibujo, la del render y la de las fallas. Cambia una sola, la de «En la práctica» de los 33 (`video.codigo_33`), y es por la línea del alero en `nudos/lugares.py`: no hay ninguna guardada en `D:/nudos/cuadros`, pero conviene que entre antes de guardarlas. `tests/test_telas33.py` cuida que ningún archivo de las telas entre en ninguna de esas huellas y que nadie de lo ya hecho las use.

**La bandera nunca toca el suelo** (Gabriel, 21 dic). Hay tres pruebas en la izada: por geometría, con cualquier viento, ningún punto queda a menos de 20 d aunque empiece en lo más bajo que la escena la deja; con el motor, desde ahí, sin viento y con 4 m/s; y una bandera que bajara de más no se guarda.

### Las escenas que cambian

| Tela | Nudo | Escena | Estado |
| --- | --- | --- | --- |
| Bandera | Amarre redondo | `asta-de-dos-palos` | Armada, y su bandera ya movida |
| Bandera | Nudo aguja | `destorcedor-de-la-bandera` | Sin armar |
| Bandera | Vuelta de cornamusa | `driza-en-la-cornamusa` | Sin armar |
| Tienda | Tensor ajustable | `viento-a-la-estaca` | Armada, y su tienda ya movida |
| Tienda | Nudo de liberación rápida | `viento-a-la-anilla` | Armada, y su tienda ya movida |
| Tienda | Media llave y dos cotes | `viento-al-arbol` | Armada en `claude/escenas-33-fila`; se mueve cuando esa rama entre |
| Tienda | Pescador | `viento-roto` | Sin armar |
| Toalla | Mariposa alpina | `tendedero-de-argollas` | Sin armar |
| Lona de la leña | Fugitivo | `lona-de-la-lena` | Sin armar |

En las «sin armar» no hay viento ni duración todavía, así que su tela no se puede calcular. Cuando una se arme, se pone el módulo de su viento en `pieza.TELAS` (una prueba falla si falta) y se corre su pieza.

**Por el alero,** cambian de 1 a 6 píxeles en 4K las ocho escenas de la tienda: las cuatro de arriba, ballestrinque (`perimetro-de-estacas`), presilla de alondra (`linterna-en-la-entrada`), rizo (`colchoneta-enrollada`) y cabeza de turco (`anillo-de-panoleta`).

**Para dibujar todo junto hacen falta,** en este orden: la escena sellada, su tela (la pieza) y, al final, el dibujo. Si la escena se vuelve a armar y cambia su viento, su duración o lo que mueve a la bandera, la pieza se vuelve a calcular sola; si no, sirve la misma.

**Las tres que ya se pueden calcular,** movidas con el código cerrado, de a una (23 dic). Están en `D:/nudos/pruebas-motor/telas/piezas/<escena>/tela.npz`; en `D:/nudos/cuadros` no se tocó nada. Salieron de las escenas armadas el 22 y el 23 de diciembre: si el sello vuelve a armar alguna y cambia, se repite.

| Escena | Cuadros | Tarda | Pesa | Sin converger | Se atraviesa | Primer cuadro | Suelo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `asta-de-dos-palos` | 1.117 | 5,0 min | 10 MB | 0 | 0,41 d, en 6 de 224 mirados, junto al ojal de arriba | ya volando | nunca a menos de 292 d (2,3 m) |
| `viento-a-la-estaca` | 901 | 6,7 min | 39 MB | 0 | 0,01 d, en las costuras | el aprobado, exacto | |
| `viento-a-la-anilla` | 949 | 5,2 min | 38 MB | 0 | 0,02 d, en las costuras | el aprobado, exacto | |

**La ráfaga de la liberación rápida, de 16 m/s, sacó dos defectos de la tienda que se veían en Blender.** Ya corregidos y vistos en la toma (`liberacion-rapida-rafaga.mp4`):

- **La pared de atrás asomaba por el techo**, como una mancha junto a su costura: 0,43 d. Las dos telas se cerraban como un libro. La costura ahora resiste cerrarse (`telas._escuadras`), y el cruce queda en 0,02 d. El choque de la tienda consigo misma no lo evitaba, y se quitó.
- **El palo de atrás asomaba por la pared**, como una raya clara: 0,5 d aquí, y 0,18 d casi todo el tiempo en `viento-a-la-estaca`. La tira del medio se resbalaba hacia un lado del palo, y la lona le cortaba la esquina. El tope es ahora plano y va también en la malla dibujada (`tienda_en_su_malla`): la lona pasa siempre a 0,14 d o más de los palos en una, y a 0,30 d en la otra. La revisión lo mide (`telas.libra_los_palos`).

**Los dobleces de la sesión de las arrugas van pegados a la tela.** Junté su rama (`a9e0eccc`) con esta, sin choques, y dibujé en Blender la tienda en la ráfaga del tensor (`tienda-con-dobleces.mp4`): cada línea sigue en su lugar del techo inflado. Van en el material y por la uv, y aquí solo se mueven los vértices. Ella toca `render/blender/lugares.py`; esta sesión, no.

**La bandera al viento, con sus dobleces, también está vista en Blender** (`bandera-con-dobleces.mp4`): va sujeta de sus dos ojales, no aparece antes de izarla y los dobleces no se resbalan.

**Falta** (23 dic, 08:30):
- El pasto que se mece y las telas juntos: el guion es `render/blender/viento33.py`, de la sesión del aspecto, en `claude/ensayo-segunda`. Lo prueba ella.
- `viento-a-la-estaca` está medida con los dos arreglos, pero no se volvió a dibujar en Blender: `tienda-con-dobleces.mp4` es de la pieza anterior. La dibuja la sesión del aspecto con el pasto.
- La suite entera no se corrió. Con el código final pasan las 29 de `test_telas33`; las de `test_lugares`, `test_conjunto`, `test_viento`, `test_tela`, `test_toldo` y `test_escenas33` pasaron antes de los dos arreglos de la tienda, que no tocan esos módulos.

### Lo que se midió en la prueba

**Los videos lado a lado** (hoy a la izquierda, con el motor a la derecha; 6 s, salvo la izada y la lona corregida, de 3 y 4), en `D:/nudos/pruebas-motor/telas/`: `bandera-bandera-medio-lado-a-lado.mp4`, `izada-bandera-medio-lado-a-lado.mp4` (3 s), `tienda-tienda-costado-lado-a-lado.mp4`, `lona-2-pila-lona-lado-a-lado.mp4` (la corregida; la primera es `lona-pila-lona-lado-a-lado.mp4`) y `ropa-ropa-lado-a-lado.mp4`. Los dibujos sencillos son los `*-dibujo.mp4`, y las medidas, los `*-medidas.json`.

**La bandera** (izar y 15 s de viento, el de `redondo.campo()`):

| Qué | Con el motor | Hoy |
| --- | --- | --- |
| Lo más bajo que llega, izando | 292 d (2,3 m) | 286 d |
| Lo más bajo en el viento | 449 d (3,6 m) | |
| A los palos | 4,5 d o más | |
| A la driza | 1,0 d o más | 1,75 d |
| Se atraviesa a sí misma | 20 de 559 cuadros mirados, 0,46 d como mucho, en la orilla del asta, a 2 d del ojal de arriba (cuadro 850, `bandera-peor-cruce.png`). En la toma del video no se ve; a 30 cm, un doblez en diagonal | no |
| Subpasos sin converger | 0 de 2.712 | |
| Cuesta | 0,16 s por cuadro (3,6 min la escena), 10 MB | nada |

La orilla del asta va tensa entre los dos ojales, como una cinta: se aparta 0,5 d de la recta. El viento sopla 4 s antes del primer cuadro. En las tomas de cerca de los nudos del asta la bandera no entra en ningún cuadro, ni hoy ni con el motor: no los tapa. En la izada en Blender, la driza y los herrajes están quietos en su lugar final en las dos versiones: la toma es para mirar la tela.

**La tienda** (15 s con el viento de la escena del tensor; palos, estacas, piso y cuerdas quietos):

| Qué | Con el motor | Hoy |
| --- | --- | --- |
| Lo que más se aparta de la forma de hoy | 19 d (15 cm), el medio del techo en la ráfaga más fuerte | |
| La lona en las ocho anillas de los vientos | 0,0 d: tela y cuerda no se separan | |
| A los palos | al de adelante, 0,6 d; en el de atrás se apoya, a 0,05 d, sin entrar | 0,6 d |
| Se atraviesa a sí misma | 0,03 d, en las costuras; no se ve | 0,34 d: la pared asoma por el techo en la costura del alero |
| Subpasos sin converger | 0 de 2.280 | |
| Cuesta | 0,46 s por cuadro (9 min la escena), 41 MB (18 MB si se guardan los nodos del motor) | nada |

**La lona de la leña, corregida** (10 s; el viento lo puse yo: una brisa de 0,6 m/s que llega a 1,1 en las dos ráfagas, a los 3 y a los 7,5 s, hacia el poste):

| Qué | La primera versión (4 m/s, ráfagas de hasta 6,5) | La corregida |
| --- | --- | --- |
| El primer cuadro | otra forma: la esquina de la derecha cuelga por delante | la lona aprobada, exacta |
| Lo que recorre el punto que más se mueve | 78 d (62 cm) | 11 d (9 cm), y vuelve |
| Se atraviesa a sí misma | en 93 de 121 cuadros mirados, hasta 1,7 d; en Blender se ve una mancha en el pliegue | en ninguno de 121 |
| A la pila | 0,6 d | 0,5 d (hoy, 0,6) |
| Subpasos sin converger | 0 de 1.680 | 0 de 1.200 |
| Cuesta | 0,39 s por cuadro | 0,25 s por cuadro (2,5 min la escena), 8 MB |

Para que salga de la aprobada, el motor la toma como su forma en calma: cada nodo vuelve a su lugar como un péndulo que cuelga del borde de la pila (`telas.Vuelve`), en vez de caer por su peso a otra. Choca consigo misma con lo que el motor ya trae (`telas.MallaPropia`): sin el choque tarda 0,19 s por cuadro, así que cuesta un 36 % más. No pidió iteraciones de más, pero porque con esta brisa nunca llega a tocarse: sin el choque tampoco se cruza. Los archivos son los `lona-2-*`.

**La ropa del tendedero** (7,5 s; el viento lo puse yo: 2 m/s con ráfagas de 2,5 más, de la cuerda hacia la cámara):

| Prenda | Lo que recorre | Se atraviesa | Hoy | Cuesta |
| --- | --- | --- | --- | --- |
| Toalla | 55 d | 0,5 d, entre sus dos mitades | 0,2 d | 0,74 s por cuadro, 12 MB |
| Camisa, en una sola capa | 80 d | 0,5 d, el frente con la espalda | 0,3 d | 0,24 s por cuadro, 15 MB |
| Pañoleta | 54 d | no | no | 0,09 s por cuadro, 4 MB |
| Medias (péndulos rígidos) | 30 y 22 d | 0,1 d | 0,1 d | casi nada, 10 MB cada una |

Ningún subpaso sin converger; nada baja de 107 d del suelo ni entra en la cuerda. En Blender los cruces de la toalla y la camisa no se ven, ni de cerca.

El primer cuadro no es el de hoy: la camisa sale con las mangas más caídas (hasta 17 d) y la toalla se aparta hasta 7 d. Si se usan, tienen que empezar en la forma aprobada, como la lona.

La camisa salió mal la primera vez: con el frente y la espalda cosidos por los costados se arrugó como un trapo (`ropa-camisa-dos-capas-tira.png`) y costó 5 s por cuadro. Lo que sirvió: el motor mueve una sola capa con el peso de las dos, y la espalda sigue al frente.

En la escena con viento (la mariposa, toma `tendedero-b`) solo entra la toalla, en una orilla. Las demás prendas salen en la de la margarita (tomas `ropa` y `largo-lejos`), que según sus planos va sin viento. La toma de esta prueba es `ropa`, donde se ven casi todas.

**Las tomas en Blender** (960 × 540, 16 muestras, 30 cuadros por segundo): 180 cuadros de la bandera tardaron 81 s con el motor y 73 s con la de hoy, un 11 % más. `bandera-medio` va sin el pasto en las dos versiones, porque ahí no se ve el suelo: la imagen es la misma y Blender pide 4,9 GB en vez de 6,6.

**Lo que costaría llevarlo a los videos.**

- El motor: una corrida por nudo, porque cada escena tiene su viento. Tres banderas, cuatro tiendas, la toalla y la lona, de unos 15 s cada una, son cerca de una hora y cuarto de un solo hilo, sin tarjeta. Pesan entre 140 y 230 MB, según se guarden los nodos del motor o las mallas enteras de la tienda.
- El dibujo: cerca de un 11 % más por cuadro, medido en la bandera. Ningún 4K de los 33 está hecho, así que no se repite ninguno; sí las previas de esos nueve nudos.
- Lo que falta: que la tela siga entre fases, la bandera al bajar (cornamusa) y la lona y la tienda después de «soltar», donde la cuerda deja de tirar. Eso no está probado.
- Lo que no se mueve con la tela: las cuerdas. Aquí cada tela va sujeta a donde está hoy su cuerda.

**La lista final** (decide Gabriel). El dibujo costó un 11 % más en la bandera, la única que medí en las dos versiones; en las demás no debería ser distinto, pero no está medido.

| Tela | ¿Moverla? | Cuánto se nota | El motor, por escena | Escenas donde cambia lo que Gabriel ya vio |
| --- | --- | --- | --- | --- |
| Bandera | Sí | Mucho: hoy es una tabla que gira | 3,6 min | Nudo aguja, vuelta de cornamusa y amarre redondo |
| Lona de la leña | Puede quedarse como hoy; si se mueve, la corregida | Muy poco: las orillas se mecen unos centímetros, y hay que buscarlo para verlo | 2,5 min | Fugitivo; el primer cuadro queda igual |
| Tienda | Sí, después de la bandera | Algo: el techo se infla hasta 15 cm | 9 min | Tensor ajustable, liberación rápida, pescador, y media llave y dos cotes |
| Toalla | Sí, en la mariposa | Algo: sale en una orilla de la toma | 11 min | Mariposa alpina |
| Camisa, pañoleta y medias | No: quietas, o apenas con brisa | Mucho, y le quitarían la atención al nudo | 6 min las tres | Margarita, que va sin viento |

## El grupo 2 de «En la práctica» (23 y 24 dic)

Encargo de la gestora, con `D:/nudos/plan-25dic.md`: las cuatro escenas que faltaban, en la rama `claude/escenas-g2`, que sale de `claude/escenas-33-sigue`. No está en `main` ni encendida en `EN_EL_VIDEO`: eso espera a que Gabriel vea las previas.

| Escena | Nudo | Módulo (`nudos/escenas33/`) | Previa | Fallas |
| --- | --- | --- | --- | --- |
| `driza-en-la-cornamusa` | vuelta de cornamusa | `cornamusa.py` | 41,1 s | 0 |
| `destorcedor-de-la-bandera` | nudo aguja | `aguja.py` | 32,5 s | 0 |
| `lona-de-la-lena` | fugitivo | `fugitivo.py` | 39,7 s | 0 |
| `punta-por-el-ojal` | refuerzo de cabo | `refuerzo.py` | 37,4 s | 0 |

Las previas (`<escena>-h.mp4` y `-v.mp4`) y los guiones están en `D:/nudos/escenas-g2/`. Las pruebas, en `tests/test_escenas33_g2.py`.

### Aprobado: la punta por el ojal

Gabriel, 24 dic: «Apruebo», a «¿Apruebas la punta por el ojal, con las tomas nuevas?». El cordel, casi negro (`real`), como en el lugar aprobado. Las tomas del comedor que valen, ya en `planos.py`:

| Toma | Cambia | A |
| --- | --- | --- |
| `ojal-algodon` | `mira` | (−129.5, 99.0, 137.5) |
| | `pos` | (−113.0, 158.0, 150.5) |
| | `alto` y `angosto` | 1.5 y (−134.0, 103.5, 138.0) |
| `algodon-cerca` (solo el vertical) | `alto` y `angosto` | 1.9 y (−130.2, 120.0, 143.5) |

Lo demás de cada toma queda como está. Al final, en vertical, usa la `toldo-a` que Gabriel aprobó aparte: `angosto` (−190.0, 20.0, 180.0).

### Aprobado: la lona de la leña

Gabriel, 24 dic: «Apruebo», a «¿Apruebas la lona de la leña, con las cámaras nuevas?». Ya en `planos.py`:

| Toma | Cambia | A |
| --- | --- | --- |
| `lona-viento` (solo el vertical) | `alto` y `angosto` | 2.8 y (−118.0, 34.0, 62.0) |
| `pila-lona` | `mira` | (−170.0, 5.0, 45.0) |
| | `pos` | (−500.0, 270.0, 190.0) |
| | `alto` y `angosto` | 2.65 y (−155.0, 25.0, 50.0) |

El corte para que no quede el poste solo: «soltar» se partió en dos fases, «soltar» (el tirón, 5,3 s) y «caer la cuerda» (2,5 s), y hay un plano nuevo, «cae», con `lona-viento`. La cuerda ya va cayendo cuando se corta y no se detiene. «En la práctica» dura lo mismo. Estas tomas solo las usan sus escenas, así que sus reels también las llevan.

### Aprobado: la driza en la cornamusa

Gabriel, 24 dic: «Apruebo», a «¿Apruebas la driza en la cornamusa?». Sabe que la bandera se ve pequeña al bajar y que en vertical la punta sale un momento por la izquierda. Ya en `planos.py`:

| Toma | `mira` | `pos` | `alto` | `angosto` |
| --- | --- | --- | --- | --- |
| `bandera-driza`, nueva, en lugar de `bandera-medio` | (−45, 0, 515) | (−150, 330, 470) | 1.6 | (−69, 0, 515) |
| `asta-baja` | (−20, 0, 365) | (−731, −453, 256) | 1.08 | |

El plano «soltar» se partió en dos: «soltar», en `cornamusa`, y «baja», en `asta-baja`, con un corte apenas la bandera empieza a bajar, como en la previa aprobada. Con la cámara alejándose desde la cornamusa, como estaba, la bandera bajaba la mitad del camino fuera del cuadro y la cámara daba un tirón (`D:/nudos/escenas-g2/cornamusa-la-bandera-baja.png`). Dura lo mismo. Sus reels también llevan `bandera-driza` (abajo).

### Aprobado: el destorcedor de la bandera

Gabriel, 24 dic: «Apruebo», a «¿Apruebas la escena del destorcedor de la bandera?». Ya en `planos.py`:

| Toma | `mira` | `pos` | `alto` | `angosto` |
| --- | --- | --- | --- | --- |
| `aguja` | (−9.7, 0.8, 570.0) | (−54.3, 18.6, 568.5) | 1.3 | |
| `aguja-cerca` | (−9.7, 0.8, 567.6) | (−45.7, 14.6, 569.0) | 1.3 | |
| `bandera-aguja`, nueva, en lugar de `bandera` | (−59.7, 0.8, 516.6) | (−122, 236, 520) | 2.05 | (−69.5, 0.8, 516.6) |

`bandera-driza` es la misma de la cornamusa. Los cortes: «sube» (2 s en `asta-medio`), «bandera», «aguja-en-el-viento», «nudo-entero» (2 s) y «lejos» (3 s). Dura lo mismo: 36 s con la voz estimada. La izada empieza en el corte: antes esperaba 0,4 s y se veía el nudo sin bandera, lejos del asta.

**Los dos reels,** el del destorcedor y el de la cornamusa: «Sí, pásalos», a «¿Paso esos dos reels a las tomas con la bandera entera?» (Gabriel, 24 dic). Usan `bandera-driza`, y el final del destorcedor, `bandera-aguja`.

### La revisión de los saltos (24 dic)

Encargo de la gestora: buscar en las demás escenas lo que cambia de golpe dentro de un plano, con los tiempos y la cámara del video. Queda un detector, `python -m nudos.saltos <slug> [escena.pkl]`, sin el motor ni la tarjeta, y su prueba, `tests/test_saltos.py`. La prueba también mira lo guardado en `cuadros/<slug>/practica`; lo ya visto está anotado en `YA_VISTOS`.

- **La causa más común:** la fase siguiente no empieza donde terminó la anterior y su plano espera. Arreglo: `espera=0.0`. Ensayado sin tocar las otras ramas: balde, ojal («al-poste»), leña («subir»), puño, prusik, argollas y pescador doble. El grupo 3 ya había arreglado los tres suyos.
- **En la escena misma,** sin ensayar: el firme de la leña que cambia de lado de la rama, la bandera y la driza del asta, la olla del trípode y la cuerda del ojal.
- **Solo en los reels:** la ropa del tendedero, el farol y la taza de las argollas y la olla grande de la mesa nacen dentro del cuadro.
- **Los tres de la fila de los 4K:** en el ballestrinque aparece hecha la cola de la estaca 3, y en el as de guía, las dos cuerdas de los lados del toldo. En el amarre cuadrado, solo juntas de lejos, que casi no se notan. El del ballestrinque se queda (Gabriel: «Déjalo así»).
- **El corte del as de guía,** en `claude/as-de-guia-corte` (sale de `main`; solo `planos.py` y su prueba), espera a Gabriel: al tensar el toldo, corte a la toma de «lona». Cambian 126 cuadros del 4K, del 9341 al 9466; las voces y lo que dura, no. La previa y la comparación con el 4K: `D:/nudos/escenas-g2/corte-asg/`. El 4K de ese nudo no usa `main`: lo arma el comando de la fila, con código fijo. La versión con los dos trozos está lista y ensayada sin la tarjeta en `D:/nudos/escenas-g2/corte-asg/4k-as-de-guia.ps1`; la pone en `fila.py` la gestora, si Gabriel aprueba. Dibuja 487 cuadros: el corte empieza en el 9317 porque el video ya codificado solo se corta en un cuadro clave. El trozo del corte va con el código viejo del prusik, para que siga igual en «lona».

Cada lista está mandada a su sesión. Las láminas, con el antes y el después: `D:/nudos/escenas-g2/saltos/laminas/`.

### Lo que falta

- **Las telas ya movidas hay que moverlas otra vez,** una sola vez y al final: `telas33/pieza.py` y `telas.py` cambiaron (la bandera sube y gira; la lona se suelta) y están en su propia huella. De 3 a 10 min cada una. La de la lona ya se probó con una escena casi igual a la final: 4 min, sin cruces y sin subpasos sin converger; empieza en la forma aprobada.
- **El refuerzo pasa justo por el ojal:** el hueco mide 16 mm, y la cuerda con su refuerzo, 12 más 4. Las puntas del cordel van cortadas con `nudos/cortado.py`, igual al de `claude/pescador-curva`.

### Para no repetir

- La previa sencilla no muestra lo que el video hace entre fases: ni las esperas de `planos.py` ni la cámara que se mueve de una toma a otra. `D:/nudos/escenas-g2/guiones/real.py` arma la tira con el horario y la cámara de verdad; con ella salieron la bandera que bajaba fuera del cuadro, el nudo sin bandera antes de izar y las puntas largas del cordel que desaparecían a la vista. Lo que cambia de golpe entre dos fases empieza en el corte: `espera=0.0`.

- La mano que desenvuelve la cornamusa (`cornamusa.desenvuelve`): la curva se resuelve de cero en cada cuadro. Con una curva que recordaba el cuadro anterior, la cuerda se quedaba enganchada en el cuerno.
- La previa pintaba el cordel del refuerzo del color de la cuerda. En el lugar aprobado, la cuerda es clara (`real-claro`) y el cordel, oscuro (`real`): la escena ya lo llevaba así.
- La amarra de la lona es una bisagra: gira a donde va la cuerda. Girada por lo que avanza la esquina, la junta se quebraba 54° y la cuerda hacía un gancho.
- El chicote de una ficha con poste va acostado en la mesa y ahí dobla de golpe unos 25°. En el aire se ve tieso: `fugitivo.redondo` lo abre sin cambiar su largo.
- La punta que pasa por un ojal va tiesa 4 d y se dobla abierta (3,2 d) mientras asoma. Con el doblez cerrado del borde daba un latigazo: 90° en cinco cuadros.
