# Prueba: la tela que guarda arrugas

## Objetivo

Que la tela del motor conserve una parte de sus dobleces y se vea menos lisa. Gabriel (22 dic): «Aplica Telas que se mueven, Pasto que se mece un poco, Cuerda que se aplasta donde aprieta y Tela que guarda arrugas como pruebas, sin integrar nada, todas en pararelo a la vez». La propuesta entera y sus fuentes, en `tasks/t/motor-mejoras.md`.

En la propuesta iba después de las telas que se mueven; Gabriel las quiere a la vez. No esperes a esa sesión: parte de la bandera que ya se mueve.

## Qué hacer

1. **La base:** `D:/nudos/motor-mejoras/bandera.py`, la bandera del asta con el motor. Cópiala a tu carpeta; no la cambies en su lugar.
2. **La fricción interna,** en la flexión de `nudos/fisica/tela.py` (`Lona`), como opción apagada: cada doblez opone algo de resistencia a cambiar, y por eso conserva parte de su forma al soltarse. La idea, en https://cdfg.mit.edu/assets/files/cloth_friction.pdf. Empieza por lo más simple que se vea, como un ángulo de reposo que se corre cuando el doblez pasa de un límite.
3. **Dos telas:** la bandera, y un paño que se dobla, se suelta y se cuelga, donde las arrugas deberían quedar.
4. **El tamaño de las celdas:** son de unos 7 cm en el toldo y más chicas en la bandera, y una arruga más fina que una celda no puede salir del motor. Prueba también una malla más fina en el paño y di desde qué tamaño se nota. Si con la malla de hoy no se ve nada, compárala con arrugas que solo se dibujan, y di cuál conviene.

La sesión de las telas que se mueven también puede tocar `tela.py`, en su rama. No hace falta ponerse de acuerdo: no se junta nada hasta que Gabriel decida.

## Qué medir

- Cuánto del doblez queda al soltar la tela, con la opción y sin ella.
- Los subpasos sin converger y los segundos por cuadro, con la opción y sin ella.
- Que con la opción apagada la bandera salga idéntica a la de hoy, y que con ella dos corridas iguales den lo mismo.

## Reglas de las cuatro pruebas

- **No se integra nada.** Todo va en la rama de esta sesión, que se sube a GitHub como respaldo; nunca a `main`, y sin abrir un PR. Lo nuevo queda apagado por defecto: sin encenderlo, todo sale igual que hoy.
- **No cambia ninguna ficha, ningún nudo atado ni ninguna escena aprobada.** No se toca `nudos/animar.py` ni las especificaciones, y no se corre `python -m nudos video` de ninguno de los 33: el atado está sellando sus piezas.
- **Lo que sale** va a `D:/nudos/pruebas-motor/arrugas/`, con nombres nuevos. No se cambia ni se borra nada de `D:/nudos/cuadros` ni de otra carpeta.
- **El worktree:** con el venv de A:, desde la raíz del worktree y con `PYTHONPATH` en el worktree. Un guion suelto importa el código de A: si no se le dice: imprime `nudos.__file__` al empezar.
- **La máquina, compartida con otras ocho sesiones:** programa mientras no haya memoria. Lo del motor, de a una corrida, con más de 4 GB libres. Blender, con más de 8 GB libres, de a una toma de menos de 10 minutos y siempre dentro del candado de la tarjeta; si está ocupado, espera. Con menos de 3 GB libres, para solo lo tuyo, por su id. No se toca WSL ni ningún programa ajeno.
- **El candado,** con el worktree en `PYTHONPATH`: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, con `A:/Scouts/06 Identidad/Diseños Propios/Videos Scout` también en `PYTHONPATH`.
- **Las pruebas:** las del módulo que tocas. La suite entera no hace falta.
- **Las descargas** se le piden a Gabriel. Las fuentes de la web se leen y se citan; no se copia su código.
- **Los mensajes, el archivo y el cierre,** en español y en tuteo. Esta sesión solo edita este archivo y el código.

## Qué es terminar

Un video corto, lado a lado, de hoy y de la prueba, con la misma toma y el mismo viento o la misma luz; las medidas de abajo; cuánto costaría llevarla a los videos; y una recomendación: sí, no o con qué cambios. Si no se nota o sale mal, se dice así: también es un resultado. Primero, un dibujo sencillo, apenas exista; después, la toma en Blender. Cada video se le manda a la gestora (`SendMessage` a local_e994bdae-c658-4d33-80d7-069406598189) con su ruta y lo que falta por comprobar. Gabriel decide después de ver las cuatro.

## Cómo quedó hecha

- **La opción:** `Lona(..., guarda=0.0, roce_veces=4.0)` en `nudos/fisica/tela.py`. Con `guarda` = 0 (así viene) no se crea nada y todo sigue el camino de antes. Con `guarda`, cada doblez de la malla (`Dobleces`) lleva un resorte hasta su ángulo de reposo, `roce_veces` más duro que la flexión; cuando ese resorte pasa de su tope, el reposo se corre, y eso es lo que la tela recuerda. `guarda` es la curvatura (1/d) con que la tela se queda suelta y sin peso, como mucho: 0,3 es un radio de 2,7 cm.
- **En `conjunto.py`:** fijar las normales al empezar cada subpaso, correr los reposos al terminarlo, y devolverlos si el subpaso se deshace para partirse en dos.
- **De dónde sale:** Miguel y otros (2013), «Modeling and Estimation of Internal Friction in Cloth». Ellos usan una curva suave (la de Dahl); aquí va un tope fijo, que es lo más simple que se ve. Sus telas medidas darían un `guarda` de entre 0,1 y 1,6 más o menos (cuenta nuestra, con sus tablas de fieltro y de tela doble). El enlace del encargo hoy lleva a la lista de publicaciones del grupo; el artículo sigue en https://dspace.mit.edu/handle/1721.1/90394 y en la página de Disney Research.
- **Pruebas:** siete casos nuevos en `tests/test_tela.py`: sin la opción da lo mismo bit a bit, el gradiente y el Hessiano son los de la energía, girar la tela entera no cambia nada, un doblez sigue bien al pasar de 180°, suelta se queda con la curvatura `guarda` en dos mallas distintas, y un subpaso que se deshace no se recuerda.
- **Las escenas,** fuera de git, en `D:/nudos/pruebas-motor/arrugas/`: `bandera.py`, `pano.py`, `mide.py`, `dibuja.py` (dibujo sencillo), `relieve.py` (las arrugas que solo se dibujan), `toma.sh` y `toma_blender.py` (Blender, con el candado).

## Resultado

**En una tela que se dobla y queda quieta, se nota mucho; en una que el viento mueve, casi nada.**

**El paño** (48 × 51 cm, algodón: se dobla en cuatro, la mano aplasta cada canto, se suelta, se levanta y cuelga de dos esquinas). Lo que queda de cada doblez ya colgado, a 3 s de abrirlo; recién aplastados, los dos van a unos 180°:

| Celda | Opción | Doblez de lo ancho | Doblez de lo alto | Se sale el canto |
|---|---|---|---|---|
| 8 d (6,4 cm) | hoy | 6° | 0,1° | 1,4 y 0,1 mm |
| 8 d | 0,3 | 30° | 10° | 4,9 y 1,3 mm |
| 4 d (3,2 cm) | hoy | 7° | 0,5° | 1,4 y 0,1 mm |
| 4 d | 0,1 | 12° | 1° | 2,4 y 0,4 mm |
| 4 d | 0,3 | 20° | 6° | 6,6 y 2,2 mm |
| 4 d | 1 | 23° | 6° | 9,0 y 3,9 mm |
| 2 d (1,6 cm) | hoy | 9° | 2° | 1,6 y 0,1 mm |
| 2 d | 0,1 | 17° | 4° | 2,7 y 0,7 mm |
| 2 d | 0,3 | 19° | 8° | 5,0 y 1,7 mm |
| 2 d | 1 | 24° | 6° | 10,0 y 4,2 mm |

Falta la celda de 1 d (0,8 cm): mi vigilante la paró dos veces por la memoria (menos de 3 GB libres). La gestora pidió no lanzar más corridas del motor (22 dic), y no cambia la recomendación.

Los grados que hoy quedan en el doblez de lo ancho no son memoria: es la onda con que cuelga la tela entre las dos manos. En la mesa, al soltarlo, los dos quedan cerrados con la opción y sin ella: el peso de las capas los sostiene. Suelta y sin peso, una tela enrollada a un radio de 8 d vuelve a quedar plana sin la opción y se queda con la curvatura `guarda` con ella, en las dos mallas que se probaron (`test_lo_que_guarda_un_doblez`).

- **El tamaño de la celda:** con 8 d (6,4 cm, casi la del toldo) el doblez sale como una onda ancha y no se lee como arruga; con 4 d (3,2 cm) ya se lee como un canto, y con 2 d (1,6 cm) queda fino, con arrugas chicas alrededor.
- **El tope:** 0,3. Con 0,1 casi se borra, y con 1 el canto sale con dientes, por las diagonales de la malla.

**La bandera** (la misma tela y el mismo viento de hoy, 10 s). La opción no le pone arrugas: la deja un poco más lisa, porque para los dobleces chicos la tela sale más dura. La curvatura baja de 0,0281 a 0,0254 1/d, con el tope en 0,08 y en 0,3. Lo que sí cambia es que los pliegues se quedan más en su sitio: el parecido de la tela con la de 1 s después sube de 0,05 a 0,36 (con 0,3). A simple vista casi no se nota.

**Lo demás que pedía el encargo:**
- **Apagada, idéntica:** los 601 cuadros de la bandera salen iguales bit a bit a los de `D:/nudos/motor-mejoras/bandera-motor.npz`, la de `main`.
- **Dos corridas iguales, encendida:** sí, bit a bit: la bandera (181 cuadros, 3 s) y el paño de 2 d (los 619).
- **Subpasos sin converger:** 0 en todas las corridas, con la opción y sin ella, y ninguno se partió.
- **El costo:** el mismo de hoy. En la bandera, 0,19 s de procesador por cuadro sin la opción, 0,20 con 0,08 y 0,18 con 0,3 (las tres alternadas en el mismo proceso, `costo.py`): cada vuelta de Newton cuesta un 14 % más, pero hacen falta menos (de 9,1 a 7,8 por cuadro). En el paño, de reloj y con la máquina ocupada, 0,033 y 0,037 s con 4 d, y 0,121 y 0,127 con 2 d. Lo que sí cuesta es la malla: pasar de 4 d a 2 d lo hace casi 4 veces más lento.

**Las arrugas que solo se dibujan** (`relieve.py`: un relieve fijo en la uv, puesto al dibujar). Salen más finas que las del motor con cualquier malla, no le cuestan nada al motor y sirven en la bandera, donde el motor no da ninguna. La gestora también las vio mejor que las del motor (22 dic). A cambio, hay que decir a mano dónde va cada una, y no cambian con el movimiento.

- **El defecto del borde** (lo vio la gestora, cerca del segundo 5,7): mientras el paño seguía doblado, el borde del canto salía quebrado. No era del dibujo sencillo: ahí la tela da la vuelta con un radio de 0,15 d y el relieve la empujaba 0,45, así que se cruzaba consigo misma, y en Blender habría pasado igual. Arreglado: el relieve se apaga solo donde la tela dobla más de 90° y vuelve de a poco al abrirse (`abierta.py`). Si el relieve va solo en el material, como en el toldo, no mueve la tela y esto no pasa.

**En Blender** (23 dic, miradas en cuadros repartidos por toda la toma): confirman lo del dibujo sencillo.

- **El paño** (`arrugas-pano-blender.mp4`, del segundo 5,2 al 9, las tres columnas): ya colgado, «hoy» queda liso, con una onda blanda; «solo dibujadas» se lee como un paño guardado en cuatro, con los dos cantos finos; «guarda sus dobleces» deja un canto ancho a lo alto y otro muy tenue a lo ancho. En las dibujadas, el borde del canto ya no sale quebrado.
- **La bandera** (`arrugas-bandera-blender.mp4`, del segundo 4 al 9, «hoy» y «solo dibujadas»): los dobleces de guardada se leen al sol y en las franjas blancas; en la sombra casi no se ven. No parecen azulejo.
- **La tela se atraviesa a sí misma** en el paño, mientras se abre: el motor no la hace chocar con ella misma, con la opción y sin ella. Medido, un cuadro de cada dos (`mide_cruza.py`): sin la opción, del segundo 5,2 al 6,8; con 0,3, del 5,2 al 6,23. Se nota sobre todo entre el 6,1 y el 6,4 en las dos primeras columnas, como una mancha oscura de borde recto. No viene de las arrugas, y en la bandera no pasa en ningún cuadro.
- **Lo que parece un defecto y no lo es:** hacia el segundo 6,8, en la tercera columna, la franja roja se ve quebrada. Es el canto, que ahí dobla 82° en una sola celda y se ve casi de lado.
- **El costo en Blender:** 0,2 s por cuadro sin el relieve y 0,5 a 0,6 con él, a 720 × 810 por columna. Lo caro es la malla fina que el relieve necesita en esta prueba; puesto en el material no haría falta, pero eso no se midió. Pico de memoria: 1,25 GB.

## Recomendación

**No llevar la opción del motor a los videos; sí dibujar los dobleces, en las telas que todavía no los tienen.** Las dibujadas se ven mejor en las dos telas, el motor no las calcula y no hay que volver a correr nada. La opción del motor solo gana si una tela se dobla y se abre delante de la cámara, y hoy eso pasa en una sola escena, la del toldo, donde el doblez queda justo sobre la cumbrera y no se vería la diferencia (esto último no se midió).

| Tela | Escenas | Hoy | Qué haría falta |
|---|---|---|---|
| Toldo del comedor | hasta 8 (el as de guía y las del comedor) | Ya lleva dibujados los dobleces de guardado y las arrugas de cada ojal (`utileria.material_lona`) | Nada. Si se quieren más marcados, es subir un número: los dobleces miden 0,08 d de alto |
| Ropa del tendedero | 2 (margarita y mariposa alpina) | Ya lleva las arrugas de lavada (`lugares._arrugas`) | Nada |
| Tienda | hasta 8 | Solo ondas suaves, sin dobleces (`lugares.material_tienda`) | **Sí:** los dobleces de guardada, copiados de los del toldo |
| Lona de la leña | hasta 5 | El mismo material de la tienda | **Sí:** sale con el mismo cambio |
| Toldo chico del almacén | 1 | El mismo material de la tienda | Sale con el mismo cambio |
| Bandera | hasta 4 | Lisa (`lugares.material_bandera`) | **Sí, suaves:** el viento la tensa, y muy marcados parecen azulejo (pasó en el primer intento) |

- **Lo que cuesta:** dos cambios chicos en `render/blender/lugares.py`, uno en el material de la tienda y otro en el de la bandera, de unas 15 líneas cada uno. Van en el material, como en el toldo: no mueven la malla, no se vuelve a correr el motor ni se vuelve a atar ningún nudo. Después, una imagen fija de cada lugar (tienda, leña, almacén y asta) para que Gabriel las vea. Son 18 escenas como mucho (las del lugar, aunque en alguna la tela no entre en el cuadro), y conviene hacerlo antes de dibujarlas finales, porque lo que ya esté dibujado habría que repetirlo.
- **Lo que no se probó:** el relieve de esta prueba mueve la malla; en el material de la tienda y de la bandera no se ha puesto.
- **La opción del motor** puede quedarse en esta rama, sin integrar. Si algún día una escena dobla y cuelga una tela delante de la cámara, va con `guarda` = 0,3 y celdas de 4 d o menos. El toldo tiene celdas de 9 d: bajarlas a 4,5 d haría la tela unas 4 veces más lenta.

## Los dobleces dibujados en las cuatro telas

Encargo de la gestora del 23 dic, después de la decisión de Gabriel («Solo dibujadas»): la tienda, la lona de la leña, el toldo chico del almacén y la bandera. En la rama, sin integrar.

**Qué hace** (`render/blender/lugares.py`: `cada_doblez` y `dobleces`; las alturas, en `DOBLEZ_LONA` y `DOBLEZ_BANDERA`):
- Un canto fino cada 36 cm más o menos, a lo ancho y a lo alto, en pedazos iguales de cada tela. Uno sale hacia un lado y el siguiente hacia el otro, y se borran a pedazos: parejos, parecían azulejos.
- Va en el relieve del material y sale solo de la uv. No mueve la malla, no usa nada que dependa de la posición y no toca el motor.
- En la bandera se borran del todo a pedazos, y por eso no se cierran rectángulos.
- El piso de la tienda y las cintas de las anillas quedan sin dobleces.

**Lo que se midió:**
- **Huellas: no se mueve ninguna.** `render/blender/lugares.py` no está en la de ningún atado, ni en `CODIGO_PRACTICA`, `CODIGO_TOLDO` ni `CODIGO_RENDER`; se compararon las de 34 módulos antes y después. Pendiente para quien conecte los 33 al video: ese archivo tiene que entrar en la huella de «En la práctica», porque si no, un cambio en una tela no vuelve a dibujar los cuadros ya hechos.
- **La altura:** 0,5 d en las cuatro, elegida en Blender entre tres. Con 0,3 las lonas casi no la mostraban; con 0,8 la tienda parecía de baldosas. Con la luz de cada escena, el 1 % de píxeles que más cambia lo hace 20 niveles de 255 en la tienda, 13 en la lona y 9 en la bandera.
- **En el toldo chico casi no se notan:** en su escena solo asoma una franja, y la cámara siempre lo ve por debajo, a la sombra. Tampoco se notan mucho viéndolo casi entero (la última fila de la lámina).
- **El tiempo por cuadro es el mismo** con dobleces y sin ellos.
- **Memoria de Blender a 1080, por partes:** asta 6,7 a 7,0 GB; leña 7,8; tienda 8,4; almacén 10,6. El almacén es el más pesado, no la tienda.

**Dos telas con el mismo material** (lo preguntó la gestora): hoy no pasa. `U.mat` guarda el material por el color, pero empieza de cero en cada lugar (`utileria.armar`), y en cada lugar hay una sola tela con dobleces, en `main` y en las otras cinco ramas. Si alguien pone dos del mismo color y distinto tamaño en un lugar, tiene que agregar la medida al nombre del material: si no, la segunda se queda con los dobleces de la primera.

**Las otras ramas** (23 dic): se junta sin choque con la del aspecto (no toca el archivo), la de las telas y las de las escenas. La sesión de las telas que se mueven sacó lo suyo a `telas33.py` y va a probar que los dobleces no se resbalen con la tela en movimiento; de ese lado falta su respuesta.

**La lámina:** `D:/nudos/pruebas-motor/arrugas/telas/lamina-telas.png` y, de cerca, `lamina-telas-cerca.png`. Con las cámaras de las escenas y la luz elegida para los 33 (la rama del aspecto). El guion y las tomas, en esa misma carpeta; `toma_telas.sh` las dibuja con el candado.

## Estado

La prueba, terminada (23 dic): la opción (apagada, con sus pruebas), las medidas, los dos videos sencillos y la recomendación. Hechas también las dos tomas en Blender. Gabriel decidió el 23 dic: «Solo dibujadas». La opción del motor se queda en esta rama.

Los dobleces de las cuatro telas, hechos (23 dic). La gestora los dejó así por la noche del 23 dic; falta que Gabriel vea la lámina. Nada de esto está en `main`: entra en la segunda tanda, con el aspecto, el pasto y las telas, y para eso bastan los dos commits de los dobleces, sin el de la opción del motor.
