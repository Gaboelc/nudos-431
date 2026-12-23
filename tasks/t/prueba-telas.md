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

Terminada (23 dic); espera lo que decida Gabriel. Rama `claude/prueba-telas-e739f6`, sin PR. Todo va apagado: ninguna escena ni ningún video lo usa.

**Los videos lado a lado** (hoy a la izquierda, con el motor a la derecha; 6 s, salvo la izada y la lona corregida, de 3 y 4), en `D:/nudos/pruebas-motor/telas/`: `bandera-bandera-medio-lado-a-lado.mp4`, `izada-bandera-medio-lado-a-lado.mp4` (3 s), `tienda-tienda-costado-lado-a-lado.mp4`, `lona-2-pila-lona-lado-a-lado.mp4` (la corregida; la primera es `lona-pila-lona-lado-a-lado.mp4`) y `ropa-ropa-lado-a-lado.mp4`. Los dibujos sencillos son los `*-dibujo.mp4`, y las medidas, los `*-medidas.json`.

**El código.** `nudos/escenas33/telas.py` (una función por tela), `telas_dibujo.py` (el dibujo sencillo) y `telas_prueba.py` (las corridas, las medidas y las tomas: `python -m nudos.escenas33.telas_prueba <bandera|tienda|ropa|lona> [motor|mide|dibuja]`; en Blender, `prepara`, `pinta` y `junta`, con `bandera`, `izada`, `tienda`, `ropa` o `lona-2`). Al motor le hicieron falta tres cosas, que sin pedirlas no cambian nada: los apoyos lisos y las capas de tela que no se cruzan, para la toalla doblada (`conjunto.Apoyo`, `Capas`), la tela cosida de varios paños (`tela.LonaCosida`) y el aire sobre un cuerpo cerrado (`viento.aire_en_cuerpo`). En Blender, `con_telas` también mueve estas telas (`MOVIDAS`). Pruebas: `tests/test_telas33.py` (16); con las de `conjunto`, `viento` y `tela` pasan las 56. La suite entera no se corrió.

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
- El código que falta: que cada una de las nueve escenas pida su tela con su propio viento y la entregue por cuadro. El dibujo de las escenas ya recibe telas por cuadro (`dibujo.telas_de`, que hoy usa el saco). Falta también que la tela siga entre fases: la bandera al bajar (cornamusa) y la lona y la tienda después de «soltar», donde la cuerda deja de tirar. Eso no está probado.
- Lo ya guardado: el atado de los nudos, los modelos y los cuerpos girados no se repiten, porque ninguno de los archivos de esta prueba está entre los que los sellan. «En la práctica» sí, en dos casos:
  - La del as de guía (cerca de una hora). La huella de su toldo (`video.CODIGO_TOLDO`) incluye `fisica/tela.py`, `viento.py` y `conjunto.py`, y esta prueba les agregó código. Se evita pasando lo nuevo a un archivo propio.
  - Las de los 33. Su huella (`video.codigo_33`) cuenta todo lo que hay en `nudos/escenas33/`, y ahí están los tres archivos de la prueba. En `D:/nudos/cuadros` todavía no hay ninguna guardada, solo las tres de los pilotos. Conviene integrar antes de guardarlas, o poner las telas en otra carpeta.
- Lo que no se mueve con la tela: las cuerdas. Aquí cada tela va sujeta a donde está hoy su cuerda.

**La lista final** (decide Gabriel). El dibujo costó un 11 % más en la bandera, la única que medí en las dos versiones; en las demás no debería ser distinto, pero no está medido.

| Tela | ¿Moverla? | Cuánto se nota | El motor, por escena | Escenas donde cambia lo que Gabriel ya vio |
| --- | --- | --- | --- | --- |
| Bandera | Sí | Mucho: hoy es una tabla que gira | 3,6 min | Nudo aguja, vuelta de cornamusa y amarre redondo |
| Lona de la leña | Puede quedarse como hoy; si se mueve, la corregida | Muy poco: las orillas se mecen unos centímetros, y hay que buscarlo para verlo | 2,5 min | Fugitivo; el primer cuadro queda igual |
| Tienda | Sí, después de la bandera | Algo: el techo se infla hasta 15 cm | 9 min | Tensor ajustable, liberación rápida, pescador, y media llave y dos cotes |
| Toalla | Sí, en la mariposa | Algo: sale en una orilla de la toma | 11 min | Mariposa alpina |
| Camisa, pañoleta y medias | No: quietas, o apenas con brisa | Mucho, y le quitarían la atención al nudo | 6 min las tres | Margarita, que va sin viento |

**Cómo entraría sin vencer lo ya hecho** (recomendación; no se cambia nada hasta que Gabriel decida, y no está probado):

1. **Lo nuevo del motor, en un archivo propio** (por ejemplo, `nudos/fisica/telas.py`), y `tela.py`, `viento.py` y `conjunto.py` como están en `main`. Así no se repite «En la práctica» del as de guía.
   - Pasan tal cual: `Apoyo`, `Capas`, `Pano`, `LonaCosida` y `aire_en_cuerpo`.
   - Lo que hoy está metido en código de antes: los `apoyos` dentro de `Conjunto` (en `_propia` y en `_newton`) y un argumento de más en `Lona._isometrica`. Irían en una clase hija de `Conjunto` y en un método propio de `LonaCosida`.
2. **Las telas, fuera de `nudos/escenas33/`** (por ejemplo, `nudos/telas33/`): los tres archivos de la prueba.
3. **Cada tela, en una pieza aparte con su propia huella.** Se corre después de la escena, con el viento de esa escena, y se junta al dibujar. Si la escena la llamara desde su archivo de `escenas33/`, cambiaría la huella de las 33, no solo la de esas nueve.
4. **La prueba de que entró bien:** `codigo_practica` da lo mismo antes y después, para el toldo y para una escena de los 33, y `tests/test_telas33.py` sigue pasando.

**Aparte, para arreglar aunque no se use el motor: la raya del alero.** En la tienda de hoy se ve una raya fina donde el techo se junta con la pared. La malla del techo no tiene una fila justo en la costura (cae a mitad de camino entre la 23 y la 24), la salta y la pared asoma.
- Qué cambiar: en `lugares.malla_tienda`, poner la fila más cercana justo en la costura (`hasta`). Es una línea, con su prueba.
- Dónde sale: la costura entra en alguna toma de las ocho escenas de la tienda. En 4K la raya mide de 1 a 6 píxeles, según la toma: donde más, en `anilla-tensa`, `viento-tela`, `viento-roto` y `entrada`. En la imagen la vi en `tienda-costado`; en las demás está calculada.
- Qué repite: `nudos/lugares.py` entra en la huella de «En la práctica» de todas las escenas de los 33 (`video.codigo_33`).
