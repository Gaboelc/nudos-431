# Las escenas del campamento, más reales

Gabriel, 1 dic: «Estaba revisando las escenas, y no me gusta como se ve el suelo, cesped, arboles y postes, se siguen viendo muy planos, parecen como si fueran del GTA San Andreas. Me gustaría conseguir texturas modelos mejores».

**Estado:** aprobada la prueba con las dos versiones. Gabriel, 1 dic: «Las dos». La hace «Pruebas de librerías», en `claude/escenas`; desde aquí, este archivo lo edita esa sesión. El diagnóstico y la propuesta son de la gestora, leídos en el código y en las previas, sin medir en Blender. Lo de Poly Haven y las ocho de Megascans están bajados, y los dos primeros cuadros, dibujados en sus ocho variantes («Los dos primeros cuadros»). Gabriel, 1 dic, en esta sesión: «En el arbol me gustó el A, en la pata me gustó la A con los palos de la B». Como en el árbol las dos son iguales, sigue una sola versión: **la A con los palos de Megascans** (`A-palos`). Los seis cuadros, los clips, el 4K y el de Cycles están hechos («La ventana del 1 dic»), y el as de guía, vuelto a dibujar con la cuerda como la lee el video («La cuerda corregida»). Gabriel aprobó que entre, con el óvalo y las previas a 64 muestras; el poste en gris lo ve antes.

## Por qué se ve plano

Leído en `render/blender/utileria.py`, `nudos/pasto.py` y `nudos/planos.py`, y visto en las tres previas (`D:\nudos\previas`). Las previas son de 960 × 540: parte de lo borroso es eso y en 4K mejora. Lo que sigue no mejora con el 4K.

1. **El fondo es una foto chica.** El HDRI J&E Gray 02 está en 4K: 11 píxeles por grado. La toma (FOV 34° de alto, 57° de ancho) abarca unos 650 píxeles de la foto, estirados a 3840 en 4K: casi seis veces.
2. **El suelo es la misma foto, acostada.** `tierra` proyecta el HDRI desde 1,7 m de alto. Cada píxel mide unos 6 mm a 2 m del centro y 25 mm a 5 m: más que la cuerda (8 mm). El detalle de `leafy_grass` (2K) se multiplica encima y el relieve es solo de luz: no hay bulto, y por eso se ven las rayas que salen del centro.
3. **Los árboles del fondo están pintados en la foto.** Cuando la cámara se mueve no cambian de lugar entre sí. No hay nada entre los troncos de cerca y la foto.
4. **El pasto son briznas sueltas y ralas:** 8 000 copias en el comedor y 4 500 en la cocina, con la luz aplanada hacia arriba (`hacia_arriba`) y del tono de la foto.
5. **Los troncos, los postes y los palos son cilindros casi lisos.** El tronco lleva una foto que se repite, sin relieve en la silueta ni raíces al pie; los palos y los postes llevan madera hecha con ruido, y la punta, anillos perfectos.
6. **Todo está enfocado:** f/11. Deja ver el fondo estirado con el mismo filo que el nudo.

## Lo que encontré después (1 dic), sin Blender y sin la tarjeta

Con la foto de 16K en numpy y las cámaras de la previa (`D:\nudos\escenas\guiones\fondo_numpy.py` y `velo.py`). Los puntos 7 y 8 pesan más que los seis de arriba, y ninguno necesita descargas:

7. **Los troncos del fondo se ven acostados.** La tierra es un plano que sigue hasta el horizonte, así que el pie de cada árbol de la foto, que está por debajo del horizonte, cae sobre el plano y se estira por el suelo. Se ve en el comedor de lejos, en el árbol y en la repisa (`D:\nudos\escenas\ver\fondo-*.jpg`: arriba, la previa y el plano de hoy; abajo, dos tazones). Con el mismo suelo plano hasta 9 m del centro y, de ahí, una curva que sube hasta una pared a 13 m (un tazón), los árboles quedan parados y el prado de atrás se ve como en la foto. Todos los objetos quedan a menos de 5,6 m. Las cámaras del amarre y de la eslinga, a menos de 4,8; las del as de guía llegan a 9,55, donde el tazón sube 4 cm.
8. **Un velo gris sobre el suelo, entre los 10 y los 50 m.** Donde la tierra recibe luz, la previa es de 2,4 a 5,7 veces más clara que la foto, contra 1,2 a 1,7 donde ya es la foto sin luz (más allá de 50 m), y pierde el verde: azul entre verde, de 0,55 a 0,88 contra 0,41 a 0,52 en la foto. Puede ser el brillo de refilón (la tierra lleva `Specular IOR Level` 0,2 y la calibración se hace con 0) o el relieve visto de lado: se confirma en Blender. Se quitaría con el especular en 0 y pasando a la foto sin luz entre los 7 y los 10 m.
9. **El detalle `leafy_grass` es rosado** y le quita verde al suelo cercano (de 2 a 6 m): verde entre rojo, 0,89 a 0,95 contra 0,97 a 1,01 en la foto. Va solo su brillo, sin su color.
10. **La corteza está 2,9 veces más chica de lo que es:** el cuadro de `bark_bluegum` mide 1,82 m y en el árbol A da la vuelta en 63 cm. Con su medida, los 8K dan 4,5 px por mm.
11. **El color del video (el LUT) oscurece el verde:** se compara siempre con el color puesto, como lo ve Gabriel.

Lo de arriba que corrijo: el 1 vale (45 px por grado con 16K, contra 11). En el 3, los árboles del fondo no hace falta modelarlos todos: con el tazón, los de la foto quedan parados, y bastan unos pocos arbustos y árboles entre 6 y 9 m.

## Lo que no se puede mover

- **Nada que toque la cuerda:** los radios y los ejes de los troncos, los postes, los palos y las tablas son los del motor. El relieve de la corteza y de la madera va **hacia adentro**, así la cuerda sigue apoyada en las crestas y no se ata nada otra vez.
- El suelo debajo de los nudos y de los palos acostados sigue en z = 0. Lo de `pasto.py` (nada tapa el nudo) se queda.
- EEVEE, 32 muestras y 60 fps (27 y 28 nov). Un cuadro en Cycles, solo como medida de hasta dónde se puede llegar.
- Nada parpadea: se mide como el suelo (`D:\nudos\librerias\suelo\limite.py`).
- Cambia el dibujo de «En la práctica» de los tres pilotos (`armado.CODIGO_PRACTICA`) y, si cambia el HDRI, también la apertura, la seguridad y el cierre. El 4K espera a que esto se decida.

## Las páginas que mandó Gabriel (1 dic)

| Página | Qué tiene | La licencia | ¿Sirve? |
|---|---|---|---|
| GScatter / Graswald | Escaneado y muy bueno: Field Meadow (34), Eilenriede Forest (35), Bee Meadow (20) y otros | Pide cuenta. El EULA (18 mar 2024) no se dejó leer | De reserva, si Gabriel lee la licencia. El complemento no hace falta: ya esparcimos con nodos. La 0.12.0 no se instala en Blender 5.1; para 5.2 hay un arreglo de la comunidad, en un Dropbox |
| CGTrader | De todo; el enlace incluye modelos hechos con IA | Cambia por modelo. Permite imágenes y video; no permite repartir los archivos. Los gratis no se usan para entrenar IA | No como base: calidad y escala desparejas |
| TurboSquid | La página no se dejó leer | Permite video; no permite repartir los archivos; sin garantía en lo gratis | No como base |
| ScansLibrary | 133 pastos escaneados, muy buenos | Lo gratis es para probar: «not to be used commercially on any trial account». El plan personal (29 USD al mes) es no comercial y hasta 1K; el comercial, 69 USD al mes | No |
| Poliigon | La página no se dejó leer | Su ayuda dice que lo gratis sirve para proyectos personales o comerciales; no se reparte | De reserva |

## De dónde conviene sacarlo

- **Poly Haven** (CC0, sin cuenta; ya lo usamos). Tiene el mismo HDRI en 8K, 16K y 24K, y plantas, troncos y árboles escaneados.
- **Megascans de Quixel, en Fab.** Desde el 5 nov 2026 la biblioteca entera es gratis otra vez (anunciado en quixel.com). FBX y glTF, con color, relieve, opacidad y translucidez. Licencia estándar de Fab: uso comercial o personal, sin crédito, sin repartir los archivos sueltos. Pide una cuenta de Epic. Visto en Fab: `Kikuyu Grass` (el kikuyo), `Lawn Grass`, `Grass Clumps` (varias), `Dry Fallen Leaves`, troncos escaneados (`Alder`, `Beech`, `Oak`, `Ficus Microcarpa Tree Trunk`), `Mossy Log`, `Old Wooden Beam`, `Industrial New Wood Pole Spruce` y cientos de `Forest Floor`. Los árboles enteros son para Unreal y no siempre traen FBX.
- Todo va en `recursos/`, fuera de git, con su fuente, su licencia y su huella en `config/recursos.yaml`, como hoy.

## La prueba

Seis cuadros, en 1920 × 1080 y 32 muestras, con los lotes ya hechos y sin motor: el árbol con la cuerda, el comedor de lejos, la pata en el suelo, la mesa armada, la repisa y el cierre. Cada uno en tres versiones: hoy, A y B. Más tres clips de 4 s (el árbol, la pata y la repisa) para ver el parpadeo y el fondo en movimiento.

**La A, solo con Poly Haven:**
1. El HDRI en 16K.
2. Un suelo de verdad hasta unos 8 m: malla con relieve, con la foto del lugar dando solo el tono, para que la unión con el fondo no se note.
3. Pasto corto y tupido en manchas, con varias plantas mezcladas y copias más livianas de lejos; hojas, ramitas y corteza caída.
4. Troncos con el relieve de la corteza en la malla (hacia adentro) y raíces al pie. Palos y postes con madera fotografiada, sus nudos y sus grietas, y la punta cortada.
5. Árboles y arbustos de verdad a media distancia, para que el fondo tenga profundidad al moverse la cámara.
6. El lente más abierto donde el nudo quede entero en foco, y sombra de hojas sobre el suelo.

**La B:** la A, con el pasto, las hojas, la corteza, los troncos y los postes de Megascans.

Se mide, en cada una: segundos por cuadro en 4K, memoria de la tarjeta, parpadeo y cuánto se lee el nudo (contraste y detalle en su caja, como en `campamento.md`). Cada segundo de más por cuadro suma cerca de una hora por nudo (unos 3 600 cuadros de campamento).

## El plan, cuadro por cuadro

En los seis: el tazón, la tierra sin velo y con su color, el HDRI de 16K, el césped corto en malla (briznas de verdad, opacas, sin recorte: así no deberían titilar), hojas, ramitas y corteza caída, y el lente abierto solo hasta donde el nudo quede entero en foco (se calcula con su caja). «Hoy» se dibuja igual y al mismo tamaño, con el color puesto.

| Cuadro | Qué cambia además |
|---|---|
| El árbol con la cuerda (as de guía, `atar`) | La corteza a su medida, con el relieve en la malla y hacia adentro, también en la franja del nudo; el poste de atrás, con corteza |
| El comedor de lejos | Los troncos con raíces al pie y el zócalo oscuro que tienen los de la foto; arbustos y dos árboles entre 6 y 9 m, con su sombra |
| La pata en el suelo (amarre, `pata`) | El suelo con relieve de verdad (z ≤ 0, y 0 debajo de los palos y la cuerda); los palos con la veta y los nudos de `Wood096`, grietas hacia adentro y la punta aserrada. `pasto.py` manda igual: cada mata pasa por `limite` y `tapado` |
| La mesa armada (amarre, `lejos`) | Lo mismo en los palos y en el tablero, cada palo distinto |
| La repisa (eslinga, `repisa`) | Los postes con corteza (`bark_willow_02`) y la punta cortada |
| El cierre | Solo el fondo: 16K y el lente. La mesa no se toca |

**La B** cambia el césped, las hojas, la corteza, los palos y los postes por los de Megascans, con todo lo demás de la A.

**Lo que me preocupa:**
- **El parpadeo** de las hojas de los árboles, que sí van recortadas. Se mide con `limite.py`; si pasan el límite, salen.
- **La memoria y la carga:** el HDRI de 16K ocupa unos 1,1 GB de la tarjeta y 2 GB de memoria por cada Blender (calculado). Si molesta, se recorta a la franja que se ve.
- **`jacaranda_tree` no cabe:** mide 24 m de ancho y tiene 3,9 millones de triángulos. Queda de fondo o no entra. `dead_tree_trunk_02` es un tronco caído de 4 m y `root_cluster_01`, raíces en tierra roja: las raíces al pie las modelo con la misma corteza.
- **En los 21 no hay madera para los palos.** Uso `Wood096`, que ya está en el proyecto.
- El 30 nov Gabriel dejó afuera la corteza del poste, la tierra removida y las piedras. Las dos primeras vuelven aquí con otro material, y hay que decírselo al mostrárselas.

**La tarjeta, calculado y sin medir:** los dos primeros cuadros, una hora en dos ventanas de 30 min (la mayor parte se va en ajustar). Los seis de hoy y de la A, con los tres clips de 4 s a 30 cuadros por segundo (720 cuadros de 1080p), las medidas en 4K y el de Cycles, otra hora y media. La B, una hora más, cuando estén las descargas. Todo con un Blender solo. En el procesador, un proceso: unos 10 min para preparar los seis lotes con las piezas de `D:\nudos\cuadros`, sin motor.

## Los guiones (1 dic), listos para correr

En `D:\nudos\escenas\guiones`, con una copia del código de `main` (7156832) en `D:\nudos\escenas\arbol`, sin tocarla. `todo.sh` los corre en orden, y cada paso puede ir solo:

| Paso | Qué usa | Qué hace | Cuánto (calculado) |
|---|---|---|---|
| `todo.sh lotes` | un proceso | Prepara el árbol (cuadro 4110 de la previa del 1 dic) y la pata (5180 de la del 30 nov) con las piezas de `D:\nudos\cuadros`, sin motor, y hace las mallas de la A | 10 min |
| `todo.sh mega` | un proceso, y Blender solo en el procesador (2 hilos) | Baja a 4K las fotos de los tres escaneados, les quita triángulos (el haya, de 2 a 0,4 millones; los palos, de 1 a 0,14 y 0,2) y los lleva al radio del motor | 10 min |
| `todo.sh ensayo` | la tarjeta | Las ocho variantes en 960 × 540, para encontrar lo que no arma | 10 min por vuelta |
| `todo.sh cuadros` | la tarjeta | Las ocho en 1920 × 1080 y 32 muestras | 10 min |
| `todo.sh hojas` | un proceso | El color del video, las hojas con cada variante al lado de «hoy» y cuánto se lee el nudo en su caja | 1 min |

**Las ocho variantes:** hoy; solo el tazón; solo la tierra sin velo; solo la corteza a su medida; las tres juntas, sin descargas; las tres con la foto de 16K; la A entera; y la B. La tierra sin velo son cuatro piezas (`esp0`, `gris`, `lejos10` y `relieve`) que se pueden dibujar sueltas, para saber cuál es la causa.

**Cómo está hecho:** `dibujar.py` llama a `utileria.py` y cambia lo que devuelve (la malla, el material o la foto), así «hoy» es lo de hoy. La tierra se calibra con su plano de siempre y después se le cambia la malla: la luz no debería moverse. La luz sigue saliendo del HDRI de 4K, y el de 16K es solo lo que se ve.

**Lo que no se puede mover, comprobado en numpy** (`comprobar.py` y `probar_b.py`, sin Blender; con los errores puestos a propósito del césped, falla):
- El radio de los troncos (de 45 d para arriba), los palos y los postes nunca pasa del motor, en la A y en la B. Donde va la cuerda, la corteza se hunde en promedio 0,08 d (0,6 mm) y del 98 al 100 % de los pedazos de 1 cm tienen una cresta a menos de 1 mm. Las raíces salen hacia afuera solo por debajo de 45 d, donde no llega ninguna cuerda.
- El suelo nunca pasa de z = 0, y es 0 debajo de los palos, las juntas, la lona y los pies; afuera baja hasta 3,5 d (2,8 cm).
- El césped de la A: 4,1 millones de vértices y 2,3 de triángulos en la pata (unos 180 MB). Ninguna brizna tapa una junta desde ninguna de sus cámaras; 1,5 de cada diez mil vértices quedan metidos en un palo.
- Las costuras de la corteza y de la madera no se ven en la malla: el salto en la vuelta es menor que entre vecinos.

**Lo que no está comprobado:** nada del lado de Blender (los materiales, los nodos, la importación de las plantas), la vista final ni el tiempo. Los valores del césped (color, cuánto pesa la foto, largo) y del zócalo son de partida y se ajustan mirando.

**El lente, corregido:** en las tomas cercanas no hay nada que abrir. A f/11 y 55 cm, lo que está 5 cm detrás del nudo ya se desenfoca 2 px de 4K, y el fondo, 24. Solo vale para las tomas de lejos (el comedor, la mesa y la repisa), y `abertura` la calcula para cada una.

**Las ocho de Megascans,** abiertas en `D:\nudos\escenas\trabajo\megascans`, cada una en su carpeta y sin mover los zip: 317 MB el haya (2,0 millones de triángulos, 8K), 261 la vara (1,0), 291 el pino (1,0), 44 las hojas, 38 el kikuyo, 22 y 19 las matas, y 11 la foto de césped. De los pastos salen las matas pieza por pieza (78 verdes, 8 secas y 75 de kikuyo, de unos 250 triángulos), así cada una pasa por `limite` y `tapado`; de las hojas, 30 sueltas. El haya, más gruesa que nuestros troncos, va en pedazos en espejo, uno encima del otro: si se nota, se dice al mostrarla.

## Los dos primeros cuadros (1 dic)

Las hojas están en `D:\nudos\escenas\ver`: `escenas-arbol.jpg` y `escenas-pata.jpg` (una fila por variante, con los recortes al 100 %), y las que terminan en `-grandes`, con las que cuentan a 1920 × 1080. A las ocho variantes se suma una novena en la pata: la A con los palos de la B. Todo con el color del video, en 1080 y 32 muestras.

**El control:** «hoy» es lo de hoy. La pata es idéntica al cuadro 5180 que guardó la previa del 1 dic, píxel por píxel, y el árbol solo cambia en un chicote y en 3 niveles de 255 sobre una sombra. La cámara y el momento de la pata salen ya de la previa del 1 dic (k 735, el mismo).

| Variante | Árbol, 4K: s por cuadro | Tarjeta | Pata, 4K: s por cuadro | Tarjeta |
|---|---|---|---|---|
| 1. Hoy | 1,9 | 4,7 GB | 1,8 | 4,1 GB |
| 2. Solo el tazón | 2,1 | 4,8 | 1,9 | 4,2 |
| 3. Solo la tierra sin velo | 1,9 | 4,7 | 1,7 | 4,1 |
| 4. Solo la corteza a su medida | 1,9 | 4,7 | 1,8 | 4,1 |
| 5. Las tres, sin bajar nada | 2,0 | 4,8 | 1,8 | 4,2 |
| 6. Las tres y la foto de 16K | 2,0 | 6,1 | 1,9 | 5,6 |
| 7. La A | 2,4 | 9,1 | 2,2 | 7,7 |
| 8. La B | 3,0 | 9,6 | 4,2 | 10,4 |
| 9. La A con los palos de la B | (la A) | | 3,7 | 9,3 |

La memoria es la de toda la tarjeta, de 12 GB, con los 0,9 que usa Windows. **La cuenta de lo que suma cada una estaba mal y se quita:** usaba 1546 cuadros, los de la previa a 30 por segundo, y el 4K va a 60 (3092 el amarre, 2592 el as de guía y 2528 la eslinga). Las cifras (11, 62 y 50 minutos) eran la mitad. Además, hoy el 4K dibuja con dos Blender a la vez (`armado.cuantos_blender`, `MEMORIA` = 4500 MB cada uno), y con 7,7 a 9,3 GB cabe uno. Lo medido, plano por plano, está en «La ventana del 1 dic».

**Cuánto se lee el nudo** (`leer.py`, con la cuerda dibujada aparte como máscara): la separación es la diferencia de color entre la cuerda y lo que tiene pegado, en su borde.

| | Separación | Borde que cuesta ver (menos de 8) | Cuerda que tapa algo |
|---|---|---|---|
| Árbol: hoy | 20,4 | 23,0 % | |
| Árbol: solo el tazón | 21,4 | 18,5 % | 0 |
| Árbol: las que no llevan velo (3, 5, 6, 7 y 8) | 27,4 | 16,4 a 17,0 % | 0,01 % |
| Pata: hoy | 18,2 | 18,5 % | |
| Pata: la A | 18,0 | 19,2 % | 0,02 % |
| Pata: la B y la novena | 20,3 | 18,0 % | 0,4 % |

La 4 da lo mismo que hoy. En la A, dos arbustos quedan detrás de la cuerda del árbol: se corren antes de seguir. El nudo se lee igual en la pata y mejor en el árbol: sin el velo gris, el fondo se oscurece y la cuerda se separa más. Lo que se tapa en la B es 1 píxel en el contorno de los palos, no césped. La cuerda en sí no cambia (la misma desviación y lo mismo de negro en todas). Al poner a propósito el fondo del color de la cuerda, la separación cae a 15,1 y 11,3 y el borde que cuesta ver sube a 32 y 26 %: la medida lo nota.

**Lo que se aprendió:**
- **El velo** lo hacen dos cosas: el reflejo rasante del suelo (`esp0`) y que el paso a la foto empieza muy lejos (`lejos10`). Detrás del nudo, L* baja de 15,5 a 8,2. `gris` y `relieve` casi no mueven nada: se pueden sacar.
- **La foto de 16K** casi no se nota en estos dos cuadros (el detalle en 4K sube de 1,08 a 1,11 en el árbol y de 2,88 a 3,02 en la pata) y pesa 1,4 GB de tarjeta. El fondo está desenfocado. Se puede dejar afuera.
- **La corteza a su medida** con la foto de hoy se ve más borrosa en 4K que la de hoy achicada (1,24 contra 1,06 de detalle); con la de 8K y el relieve (la A), 1,19 y se ve mejor. Los dos lugares de la foto se corrieron para que a la altura del nudo queden las placas y no lo liso.
- **El suelo de hoy** usa el detalle de `leafy_grass` en 2K (8 px por d): la A lo pasa a 4K.
- **El haya** es lisa y verdosa, y se ve más plana que el eucalipto. **Las matas de Megascans** casi no cambian el césped y casi doblan el tiempo. **Los palos de Megascans** son lo mejor de la B, con una grieta larga y negra que pasa por debajo de la cuerda.
- **La zona donde se ata** sigue siendo la foto: es donde las reglas no dejan crecer nada y el suelo está en z = 0 (`ACOSTADAS`). El césped llega hasta su borde y se apaga de a poco; una alfombra corta, que se cuenta desde el suelo hundido, llena lo demás. Comprobado otra vez en numpy: 0 vértices por delante de una junta.

**Errores corregidos al correr:** `tapado` recibe un solo margen (se le pasaba uno por mata); `tasklist` no responde en UTF-8 y `correr.py` no arrancaba; el corrimiento de la corteza no llegaba al material; y el suelo, al empezar a hundirse a 1 d, dejaba de ser 0 debajo de lo que se apoya (lo encontró `comprobar.py`; quedó en 1,5 a 9 d).

**Decisiones de Gabriel que la A reabre, y hay que decírselo:** la corteza del poste (el poste lleva `bark_willow_02`) y la tierra removida (el pie del poste lleva la foto del lugar), que dejó afuera el 30; y «ningún café» en los palos (28): los costados siguen en su gris, pero las puntas aserradas son claras y amarillentas. Las piedras no están en ninguna. Las tres se pueden quitar sin tocar lo demás.

### Lo que sigue

Gabriel, 1 dic (a la gestora): «Con respecto a lo abierto en el artefacto, está bien». Queda decidido: **la grieta** no se ve en ningún plano; **la punta,** en el gris de los costados, con un cuadro en el otro tono al lado; **la corteza del poste y su pie,** en los seis cuadros, y ahí decide; **el óvalo** de debajo del nudo, una propuesta en un cuadro antes y después.

Lo que se escribió para la ventana:

- **Sin grietas** (`lisos.py`): los dos palos se desenrollan, y cada grieta, agujero o astilla se llena con lo que hay al lado, en el mismo lugar a lo largo. Salen una foto desenrollada y un mapa de alturas, y con ellos cada palo, tabla y poste es una malla pareja (`megascans.palo_liso`). Además de la grieta, quita lo que hacía pesadas las tablas, y ya no hace falta la versión liviana que se iba a hacer con Blender. Las rajas de las puntas también se fueron. Sin ninguna red: es copiar y fundir. `comprobar.py grietas` mira los mapas y cada malla.
- **La punta:** `A-palos` la lleva gris; `A-palos-clara`, como la vio Gabriel.
- **El poste:** la corteza (`postes`) y el pie (`pie`) son piezas aparte. `A-palos-poste-hoy` quita las dos y `A-palos-pie-hoy`, solo el pie.
- **El óvalo** (`apoyo.py`, `A-palos-ovalo`): en la junta de cerca, lo que se apoya deja de ser el círculo entero y pasa a ser lo que la cuerda pisa de verdad en todos los cuadros del motor; ahí el suelo sigue en z = 0. Lo demás se hunde como el resto del suelo y se llena con terrones, ramitas y hojas chicas, todo por debajo de z = 0, y con césped corto. Lo que está debajo de z = 0 no puede tapar lo que está encima desde ninguna cámara. `comprobar.py ovalo` lo mira, con las briznas.
- **La lectura en la mesa y la repisa** (`leer.py`): la caja sale de la máscara de la cuerda.
- **El 4K** (`planos.py`): el cuadro de en medio de los planos de la práctica de los tres pilotos, en 4K y en 1080 × 1920 (con las cámaras del reel), «hoy» y la elegida; y en los dos planos más pesados, sin la foto de 16K, con las fotos a la mitad, con las dos cosas y sin plantas, y con las tablas finas, para ver si caben dos Blender.
- **Los clips** y el cuadro en Cycles.

El cierre queda para después: es otro lugar (`campamento`) y ahí solo cambiaba el fondo, que está desenfocado.

**Si entra al proyecto,** los palos de Megascans no van a git ni se bajan solos: cada computadora los necesita en `recursos/`, bajados por Gabriel con su cuenta. La gestora leyó la licencia de Fab entera (1 dic, en `docs/decisiones.md`): los videos y las imágenes dibujadas se reparten libremente; los archivos no, ni una hoja con la textura entera; nada de redes sobre esas texturas sin avisar. El 1 dic, para encontrar las grietas, miré una imagen en gris de los dos palos desenrollados: no salió de la carpeta de trabajo y no se repite.

**Falta:** el parpadeo del césped y de las hojas en movimiento (los clips), los otros cuatro cuadros y el de Cycles.

## La ventana del 1 dic

La elegida es `A-palos`, con lo decidido: sin grietas, la punta gris y, en los seis cuadros, la corteza y el pie del poste. Los archivos están en `D:\nudos\escenas\ver`: `escenas-seis.jpg` (hoy y la elegida), `escenas-planos.jpg` (un cuadro de los 19 planos de la práctica), `escenas-poste.jpg`, `escenas-punta.jpg`, `escenas-ovalo.jpg`, `escenas-cycles.jpg`, los clips `clip-pata.mp4`, `clip-arbol.mp4` y `clip-repisa.mp4` (4 s de hoy y 4 s de la elegida, 1080p, sin sonido) y `pata-parpadeo-previa.mp4`. El cierre queda afuera (es `campamento`); en su lugar va la eslinga de cerca.

**El 4K, medido** en el cuadro de en medio de cada plano de la práctica, con un Blender solo y a 60 cuadros por segundo (`planos.py tabla`). La memoria es la de ese Blender, sin el escritorio (1,0 a 1,5 GB):

| Nudo | Cuadros | Hoy | La elegida | Suma | Memoria, hoy | Memoria, la elegida |
|---|---|---|---|---|---|---|
| As de guía, 4K | 2592 | 90 min | 130 min | +40 | 4,0 GB | 8,6 GB |
| Amarre, 4K | 3092 | 106 | 138 | +32 | 4,0 | 7,6 |
| Eslinga, 4K | 2528 | 83 | 104 | +21 | 3,6 | 7,1 |
| As de guía, reel (1080 × 1920) | 432 | 9 | 15 | +6 | 2,9 | 7,3 |
| Amarre, reel | 548 | 9 | 14 | +5 | 2,8 | 6,4 |
| Eslinga, reel | 622 | 8 | 15 | +7 | 2,5 | 5,9 |

Son de 1,2 a 2,4 s por cuadro hoy y de 2,0 a 3,2 la elegida. «Hoy» va con un Blender; el programa usa dos, y por eso lo de verdad tarda algo menos. Armar cada escena pasa de 5 a 7 s a 9 o 10.

**Las 31 tablas:** con la malla pareja, 2,81 s en la mesa; con la fina, 3,47 (y 0,5 GB más). Van las parejas.

**¿Caben dos Blender?** Cada cosa sola, en los dos planos más pesados (el comedor de lejos y la mesa):

| | Comedor de lejos | Mesa |
|---|---|---|
| Hoy | 2,12 s, 4,0 GB | 1,90 s, 3,8 GB |
| La elegida | 3,03 s, 8,3 GB | 2,81 s, 7,2 GB |
| Sin la foto de 16K | 2,96 s, 7,0 GB | 2,69 s, 5,8 GB |
| Las fotos a la mitad (la corteza de 8K a 4K, las plantas de 4K a 2K) | 2,95 s, 6,8 GB | 2,76 s, 6,6 GB |
| Las dos cosas y sin plantas | 2,91 s, 5,2 GB | 2,60 s, 5,0 GB |

Solo la última deja caber dos, y justo: 10,4 GB más el escritorio, de 12. Lo que se pierde a la vista está en el comedor de lejos: sin los 16K, el detalle del cuadro baja de 5,39 a 4,49 (hoy, 5,04) y el 1 % de los píxeles cambia más de 25 niveles. En el árbol casi no se nota (1,18 a 1,15 sin los 16K; 1,11 la última; hoy, 1,24). **Se recomienda un Blender solo y la foto de 16K:** en los planos de lejos es lo que da el fondo. Corrige lo que dije antes («se puede dejar afuera»), que salía de los dos primeros cuadros, donde el fondo está desenfocado. `MEMORIA` de `armado.py` tiene que pasar de 4500 a unos 8800 MB en lo grande.

**El parpadeo** (`parpadeo.py`, con la medida y los límites de `limite.py`: nivel ≤ 1,7 con la cámara quieta y salto ≤ 0,02), en el tamaño de la previa:

| | Nivel quieta | Salto |
|---|---|---|
| Pata, hoy | 1,16 | 0,007 |
| Pata, la elegida a 32 muestras | **2,04** | 0,010 |
| Pata, la elegida a 64 | 1,35 | |
| Árbol, hoy | 0,68 | 0,022 |
| Árbol, la elegida | 1,65 | 0,024 |
| Repisa, hoy y la elegida | la cámara no se queda quieta (mediana 2,1 y 3,5) | |

En 4K (clip de 13 cuadros, llevado a 960) pasa todo: pata 0,49 hoy y 0,77 la elegida; árbol 0,33 y 0,50; salto, de 0,002 a 0,006. **La causa,** sacando una cosa por vez: las briznas finas, que a 960 × 540 miden menos de un píxel (sin césped, 1,17), y algo el relieve del suelo (0,2). No influyen la foto de 16K, las plantas, lo caído ni el lente. Probado para bajarlo: 64 muestras (1,25 en el clip corto); briznas un 40 % más anchas y un tercio menos, con la normal más hacia arriba y menos contraste (1,53, pero el césped se ve más oscuro); sin sombra de las briznas (1,70, y se ve más plano). Espera a Gabriel.

**El salto del árbol no es del clip:** la previa aprobada del as de guía, con sus cuadros guardados, da 0,0227 en ese trozo y hasta 0,0239 en «atar» entero; el clip de «hoy», 0,0225; la elegida, hasta 0,0268 (0,024 donde la cámara va quieta). Ya pasaba del límite.

**La lectura:**

| | Separación, hoy | La elegida | Borde que cuesta ver, hoy | La elegida |
|---|---|---|---|---|
| Árbol | 20,4 | 27,4 | 23,0 % | 16,8 % |
| Pata | 18,2 | 20,2 | 18,5 | 17,3 |
| Mesa | 20,2 | 21,5 | 13,1 | 12,1 |
| Repisa | 18,7 | 17,4 | 22,0 | 21,9 |
| Comedor | 44,7 | 53,8 | 6,4 | 1,7 |

En la repisa baja un poco la separación (el fondo se oscurece detrás de una cuerda que está a contraluz) y el borde que cuesta ver queda igual. Nada tapa la cuerda: en la pata y la mesa es 1 píxel en el contorno de los palos, y en el comedor, el desenfoque del lente más abierto.

**Cycles,** la pata en 1080p con 256 muestras: 13,4 s contra 1,3 de EEVEE. Se ven casi iguales; Cycles da sombras más hondas debajo de los palos. No hace falta.

**Los palos:** ninguna grieta en los mapas (lo más hundido, 94 % del radio) ni en ninguna malla; el brillo donde había grieta es el de al lado. En el pino quedan rayas finas en el color (10 % contra 4,6 % en lo demás). En la primera corrida quedó una rendija oscura en el canto de las puntas, porque la tapa no calzaba con el costado: corregida (los 19 planos de `escenas-planos.jpg` son de antes de corregirla).

**El poste, para que Gabriel decida** (`escenas-poste.jpg`): la corteza de sauce se ve muy real, pero con surcos hondos y pedazos claros levantados. De cerca, en la eslinga, se puede leer como un poste rajado o podrido, y choca con el texto de seguridad («Que no estén podridos ni rajados»). Se dibujaron además el de hoy y uno con el palo escaneado sin grietas (`A-palos-poste-liso`; sale claro y cálido, y se puede llevar al gris de los palos). El pie no se distingue en ninguno.

**El óvalo** (`escenas-ovalo.jpg`): con unas hojas y ramitas a ras. Se llena la mitad que la cuerda no pisa, y el suelo sigue en 0 donde pisa. La cuerda se lee igual (20,1 contra 20,2). Los terrones van de 1 a 2 mm: más grandes parecían piedras, y las piedras las dejó afuera el 30.

**Los arbustos** de la cocina salieron: todos quedaban detrás de una junta o de una eslinga. En el comedor quedan los que no caen detrás de la cuerda del árbol.

### La cuerda corregida

**La pieza se lee siempre como la lee el video.** Los guiones la leían cruda (`utileria.cargar_aplicacion`), y ahí la cuerda del as de guía es la de antes de «La A» del firme. `video.practica` le pasa `firme.en_una_curva`: en los cuadros 4050, 4110 y 4169 se mueven 382 de 1303 nodos, hasta 24 d, y cambian los cuadros del motor 0 a 2427 de 4409. Ahora los guiones la leen todos con `formas.pieza`, que da lo mismo que `video.practica` (comparado nodo por nodo, con la cumbrera). **Ningún guion la lee cruda;** el que no pueda llamar a `video.practica` le pasa `firme.en_una_curva`. En el foley es al revés, a propósito: oye la cuerda del motor (`planos.cuerda_de`). La cámara y las juntas no cambian, y los demás nudos tampoco.

Vuelto a dibujar: el cuadro del árbol, los planos del as de guía y las dos mitades del clip (`escenas-arbol-cuerda.jpg`, `clip-arbol.mp4`, `escenas-seis.jpg` y `escenas-planos.jpg`).

**Lo que dependía de por dónde pasa la cuerda:**

- **El arbusto de −12° del comedor salió.** Con la cuerda corregida quedaba a 22 px de 1080 del firme en «atar», y detrás de la cumbrera en «tensar» (15 de 56 cuadros) y de las cuerdas del toldo en «lejos», «lona», «toldo» y el reel. Lo dice `detras.py`, que proyecta cada arbusto y cada cuerda en todas las cámaras del video y del reel. Los otros dos no quedan nunca a menos de 33 px de 1080 de una cuerda.
- **Nada la tapa:** con la máscara de la cuerda en 117 cuadros de los seis planos (`vigilar.py`), 0,00 % en «atar» y «tensar»; en los demás, 0,05 % a lo más (el césped al pie de una estaca).
- **La lectura no cambia:** árbol, 20,5 → 27,4 (antes 20,4 → 27,4), y el borde que cuesta ver, 22,8 → 16,9 % (antes 23,0 → 16,8). El comedor, 44,7 → 53,7 y 6,4 → 1,9 % (antes 53,8 y 1,7).
- **El parpadeo, a 32:** hoy 0,69 y la elegida 1,62 (antes 0,68 y 1,65). **El salto, a 32:** hoy 0,0226 y la elegida hasta 0,0264 (antes 0,0268).
- **A 64 muestras, lo que eligió Gabriel para las previas, pasa todo:** árbol, nivel 1,05 y salto 0,0177 (el peor de ocho trozos); pata, 1,35 y 0,0075; repisa, sin cámara quieta (mediana 3,1; a 32, 3,5). **El límite del salto (0,02) se queda como está:** la previa aprobada lo pasa (0,0239) porque va a 32.

**El reel del as de guía, de lejos, estaba mal y no lo había mirado:** lo usé solo para medir. Su cámara va a 14 m del centro, fuera del tazón (de 13), y se veía la pared por afuera en lugar del toldo. Ahora el tazón va 950 d más atrás de ese lado (`formas.ATRAS`: entero hasta ±12° y nada desde ±50°); ninguna otra cámara mira hacia ahí, comprobado con rayos en todos los planos. En ese suelo la foto de 16K se veía estirada en rayas, y ahí va la de 4K (`escenas-reel-lejos.jpg`). `comprobar.py suelos` comprueba ahora que toda cámara, del video y del reel, quede adentro del tazón.

**Los tiempos del as de guía** se volvieron a medir: +40 min en 4K y +6 en el reel (antes +35 y +4, con el «lejos» del reel mal). La diferencia es césped que crece detrás de la cámara; en el código se siembra solo lo que alguna ve.

**El poste escaneado en gris** (`A-palos-poste-gris`; `escenas-poste-grande.jpg` y `escenas-poste.jpg`, con el de hoy y el de sauce). Sale del mismo gris claro que los palos. Con él la lectura no cambia en ningún cuadro (árbol 27,4; repisa 17,4; comedor 53,7).

## El código (`claude/escenas-codigo`, 1 dic)

Gabriel, 1 dic: «Sí, entra»; el poste, «Sí, la de sauce»; el óvalo y las previas a 64, «Acepto tu recomendación».

**Dónde está cada cosa.**
- `nudos/escenas.py`: las formas, solo numpy (sin scipy, que Blender no tiene): el tazón con el suelo y su relieve, el fondo, el césped, los troncos, los palos escaneados, los postes de sauce, el óvalo, dónde van las plantas, lo caído y los arbustos, y la abertura del lente. Como `pasto.py`, lo llama Blender y lo comprueban las pruebas. Está en `armado.CODIGO_PRACTICA` y en ninguna huella del motor.
- `render/blender/utileria.py`: los materiales y el armado. La tierra, el césped, las plantas y los arbustos, la corteza de 8K, los palos escaneados con la punta en gris, la corteza de sauce y la foto del lugar en 16K.
- `nudos/utileria.py` **no se tocó:** está en la huella de «En la práctica» de la mesa y la repisa, y tocarlo las volvía a atar. Por eso las mallas se arman dentro de Blender y no en `utileria.preparar`. Armar un lugar tarda unos 20 s, casi todo en cargar las fotos: no hace falta caché.
- `armado.py`: `nudos/escenas.py` en `CODIGO_PRACTICA`; `MUESTRAS_PREVIA = 64` para la previa y su reel (el 4K y el reel, a las del motor; la clave lleva las muestras); `MEMORIA` y `cuantos_blender`: «En la práctica» va siempre con un Blender (dos no caben), y la previa del estudio conserva el segundo.
- `config/recursos.yaml`: 56 entradas nuevas, de Poly Haven (CC0) y de Megascans (`texturas/megascans/`, licencia de Fab: «no se reparte»). Si falta uno de Megascans, el error dice de quién es (`falta`). Los archivos no están en A: todavía: hay que copiar 830 MB de `D:\nudos\escenas\recursos` a `recursos/` al integrar.
- `tests/test_escenas.py`: lo de `comprobar.py`, cada cosa con su error a propósito. Los radios del motor; el suelo en 0 donde se apoya algo; las briznas y las juntas; las grietas; el óvalo; toda cámara adentro del tazón; la franja de la foto; las cámaras escritas (`MIRAN`) contra las del video; el arbusto detrás de la cumbrera; y que lo de Megascans no esté en git, en el sitio ni en `libro/`.

**Lo que cambió al pasarlo al código.**
- **El césped crece solo donde lo ve alguna de las cámaras escritas en `MIRAN`.** Hay 14 en el comedor y 32 en la cocina, a 45 d y 12° unas de otras; la prueba las compara con las del video y del reel. Un césped por lugar, de 2,7 a 3,8 millones de triángulos, contra los 3 a 5 de la prueba.
- **La memoria.** La foto de 16K va recortada a la franja que se ve (de −30° a 40°); abajo, cerca, la de 4K, y no se nota (`escenas-codigo-*`). Las opacidades de 16 bits pasan a 8, las fotos de las plantas a 2K y la de sombra de la corteza a 4K. Un Blender en 4K pasa de +21,5 a +17,5 GB comprometidos (hoy, +9,8 con uno). Lo de la tarjeta, de 8,3 a 6,6 GB (hoy, 3,8).
- **El reel de lejos:** la cámara va a 14 m del centro. El tazón va 950 d más atrás de ese lado (`ATRAS`), y ahí el suelo se pinta con otro pedazo de la foto, corrido hacia el centro (`CORRIDA`), sin rayas.
- **Cada palo** sale de su lugar en la lista de objetos, como en la prueba: lo que una escena no lleva va después de los palos y los postes.
- **El lente** se abre poco a poco con el foco: f/11 de cerca y f/2,8 desde 10 m, como los cuadros de la prueba.

**Medido con el código** (la tarjeta, sola; el procesador, con T8 y «más presencia» al lado, así que los tiempos son aproximados):
- **Los planos** (`escenas-codigo-<nudo>-h.jpg` y `escenas-codigo-reels.jpg`, hoy, lo aprobado y el código): iguales a lo aprobado, salvo el azar de qué brizna, hoja o rama cae dónde. En el reel de lejos, el suelo ya no se ve barrido (`escenas-reel-lejos.jpg`, con la zona de los subtítulos).
- **El tiempo por cuadro en 4K,** del cuadro de en medio de cada plano: de 1,8 a 2,9 s (la prueba, de 2,6 a 3,6; hoy, de 2,0 a 2,2). En el reel, de 0,8 a 1,4.
- **Nada tapa la cuerda:** máscaras de 131 cuadros de los tres pilotos, hoy contra el código. En el as de guía y la eslinga, 0,00 a 0,05 %; en la pata y «por qué», 0,6 %, que es 1 px en el contorno de los palos (la cuerda pasa por detrás).
- **La lectura,** hoy → el código (lo aprobado): árbol, separación 20,5 → 27,4 (27,4) y borde que cuesta ver 22,8 → 18,7 % (16,9); comedor, 44,7 → 47,0 (53,7) y 6,4 → 2,4 % (1,9); pata, 18,2 → 19,4 (20,2); mesa, 20,2 → 21,5 (21,5); repisa, 18,7 → 17,5 (17,4).
- **El parpadeo, en la previa a 64:** pata, nivel 1,32 y salto 0,0081; árbol, 1,06 y 0,0173. Pasa todo. El límite del salto (0,02) no hace falta moverlo.
- **El brillo en los cortes,** en la previa compuesta (color, viñeta y grano), estudio → «En la práctica»:

| Corte | Estudio | Hoy | El código, a 0,75 | Salto hoy | Salto con el código | Exposición para saltar lo de hoy |
|---|---|---|---|---|---|---|
| As de guía, 2:09, entra | 111 | 76 | 78 | −35 | −33 | 0,75 (salta menos) |
| As de guía, 2:53, sale a la seguridad | 89 | 52 | 49 | −38 | −41 | 0,95 |
| Amarre, 2:44, entra | 119 | 60 | 59 | −59 | −60 | 0,81 |
| Amarre, 3:36, sale | 58 | 52 | 49 | −6 | −10 | 0,94 |
| Eslinga, 2:04, entra | 119 | 61 | 54 | −58 | −65 | 1,12 |
| Eslinga, 2:46, sale | 85 | 59 | 51 | −26 | −34 | 1,16 |

Son con la luz de la previa del 1 dic, no con la C. Lo de la seguridad sale de la previa, corregido por lo que difiere de lo compuesto. Para que ningún corte salte más que hoy, `exposicion_practica` tendría que pasar de 0,75 a unos 1,15. Con 1,05, el amarre salta lo de hoy y la eslinga, 6 niveles más. No se cambió.

**La memoria del 4K entero** (`guiones/pedazo.py`). Es el programa de verdad (`armado.armar`) con un pedazo del as de guía: 24 cuadros de cada uno de sus seis planos de «En la práctica», en 4K. Van Edge y sus tarjetas, los procesos de las mallas, los de componer, el intermedio y x264. La máquina estaba sola, salvo T8 con un proceso, que comprometió de 0,2 a 0,3 GB (está en la base y no cambió). Lo comprometido por toda la computadora, con 22,0 GB de base y el límite en 42,8:

| | Lo más, todo junto | Blender | x264 (el video) | Mallas y composición | Edge |
|---|---|---|---|---|---|
| Hoy, con dos Blender | +20,9 (el límite se estiró a 44,4) | 21,7, los dos | 7,5 | 1,1 | 0,7 |
| Con las escenas, un Blender | +17,9 (quedan 2,9) | 18,3 | 7,5 | 1,1 | 0,8 |

- **Con 8 procesos para las mallas** (sin `NUDOS_PROCESOS`, como viene), hoy y con las escenas, la máquina se queda sin memoria a los 30 s. Cada proceso carga la pieza entera del motor, y los ocho juntos comprometen 10 GB en 2 s. Ahora «En la práctica» va con dos (`armado.PROCESOS_PRACTICA`): el Blender nunca los espera. Sin `NUDOS_PROCESOS` el pedazo ya no se cae (+17,9).
- **No quedaban 6 GB.** En el pedazo x264 codifica al final, pero en un video entero codifica mientras Blender dibuja: los dos juntos eran 18,3 + 7,5, y el límite tenía que estirarse (hoy, 21,7 + 7,5).
- **x264, con 8 hilos** (`video.HILOS_X264`, en el 4K y en el reel; la gestora: «Sí a x264 con -threads 8»). Se midió en 10 s del as de guía en 4K, sin pérdida (`guiones/vmaf.py`). El VMAF, con el modelo 4K y 1 de cada 5 cuadros: 98,864 con los hilos de siempre y 98,866 con 8. Compromete 3,4 GB en lugar de 7,6 y codifica a 18 cuadros por segundo en lugar de 39: sobra, porque Blender da uno cada 2 s. En el reel, 1,4 GB en lugar de 2,6. El archivo pesa un 2 % más. Con eso, en un video entero quedan unos 7 GB del límite de 42,8. **No se vuelve a codificar ningún video hecho:** las previas tienen otros ajustes, así que su sello no cambia, y ningún 4K ni reel guardado tiene sello (son de antes). `nudos/video.py` no está en ninguna huella.
- **El tiempo,** en el pedazo: 2,2 s por cuadro con las escenas, contra 1,3 hoy, que va con dos Blender. Los 2592 cuadros de «En la práctica» del as de guía en 4K serían 95 min, contra 56.

**Los recursos** ya están en `recursos/` de A: (56 archivos, 830 MB). Se copiaron de `D:\nudos\escenas\recursos` solo los que faltaban, y cada uno, comprobado con su sha256; no se reemplazó nada.

**Lo que falta:** la suite entera.

## Lo que se bajaría para la A

Poly Haven, CC0. Tamaños pedidos a su catálogo el 1 dic, en MB.

| Qué | Cuáles | MB |
|---|---|---|
| El fondo | `je_gray_02` en 16K | 425 |
| El suelo, en 4K con su altura | `leafy_grass` 86, `forest_leaves_03` 69, `grass_ground` 87 | 242 |
| La corteza y la madera | `bark_bluegum` en 8K con su altura 205, `bark_willow_02` en 4K 76 | 281 |
| Las plantas | `grass_medium_01` 25, `grass_medium_02` 5, `celandine_01` 13, `dandelion_01` 6, `shrub_02` 14, `shrub_04` 12, `fern_02` 11, `moss_01` 12 | 98 |
| Lo caído y las raíces | `bark_debris_01` 17, `dry_branches_medium_01` 11, `dead_tree_trunk_02` 46, `root_cluster_01` 18 | 92 |
| Los árboles de media distancia | `jacaranda_tree` 230, `tree_small_02` 115, `island_tree_01` 80 | 425 |
| **En total** | 21 recursos | **1 563** |

**Bajado el 1 dic** con `D:\nudos\escenas\guiones\bajar.py`: los 21, 124 archivos y 1 560,5 MB, con el tamaño y el md5 de su catálogo comprobados uno por uno. La dirección de cada archivo, en `D:\nudos\escenas\descargas\descargas.json`.

**Los 11 mapas de opacidad** (9,27 MB, CC0, de los mismos recursos), bajados el 1 dic con permiso de Gabriel («Sí, los 11») y comprobados igual (`bajar_alfas.py`): `grass_medium_01` y `_02`, `celandine_01`, `dandelion_01`, `shrub_02` y `_04`, `fern_02`, `moss_01`, `jacaranda_tree`, `tree_small_02` e `island_tree_01`. En total, 135 archivos y 1 569,8 MB.

## La lista corta de Megascans (la B)

Leída en fab.com el 1 dic, sin iniciar sesión: las 14 son de Quixel Megascans y dicen «Free» y «Standard License». La dirección es `https://www.fab.com/listings/` y el código. El tamaño es el del archivo de ese formato que muestra la ficha, que es el más grande; al bajar puede haber versiones menores, y con 4K (o «High») alcanza. **En orden de provecho:** con las ocho primeras (unos 900 MB) ya se ve la diferencia.

| | Pieza | Código | Qué reemplaza | Formato | MB |
|---|---|---|---|---|---|
| 1 | Kikuyu Grass | `4a7f5036-b879-4910-a5f2-271ccff93b32` | el césped: kikuyo | glTF | 31,3 |
| 2 | Grass Clumps (verde) | `70b6ac17-a842-48d9-81e4-41f80fe160d9` | el césped corto y tupido | glTF | 19,8 |
| 3 | Grass Clumps (más seco) | `d22b2fc3-9389-4d39-894c-5369a7e49ddf` | las manchas secas | glTF | 16,1 |
| 4 | Lawn Grass | `4c2c8094-3cbe-4283-879c-a726429909e8` | las matas al pie de palos y postes (foto recortada) | texturas 4K | 10,9 |
| 5 | Dead Leaves | `1b8a6ba2-0883-468c-8bdf-b46b93babe59` | las hojas secas, ya en malla | glTF | 42,2 |
| 6 | Beech Tree Trunk | `2b4cc2d5-f237-4e36-856f-509f6dfd8af1` | los troncos: corteza lisa y clara, 2,9 m y raíces al pie | glTF | 296,1 |
| 7 | Military Trenches Equipment Stick Wood S 01 | `949c42e3-5127-43dc-8fb9-fda0b7354234` | los palos: sin corteza, gris, de 1,3 m y unos 8 cm | glTF | 221,8 |
| 8 | Historic Medieval Farm Stick Pine Barked 04 | `22e0e87d-6fc9-4393-8c30-3a9a01fe3c10` | los palos: pino de 3,9 m y 5 cm, casi el grueso de los nuestros | glTF | 262,7 |
| 9 | Birch Bark | `0c11136e-9556-476d-8bc4-8f09d0ae4c78` | otra corteza clara para los árboles | texturas 8K | 117,7 |
| 10 | Industrial New Wood Pole Spruce L 01 | `54c9bbcc-bf79-4838-a57b-d4964a2ae866` | los postes descortezados y su punta cortada | glTF | 238,4 |
| 11 | Dry Fallen Leaves | `98a7376f-df3b-4d3b-8dfb-90fd7f94d522` | el suelo de hojas al pie de los árboles; etiquetada como eucalipto | texturas 8K | 373,2 |
| 12 | Grass and Leaves | `fe82e705-361e-4380-82f8-ae6fe4b903ec` | el suelo con pasto y hojas | texturas 4K | 38,7 |
| 13 | Mulberry Leaves | `c9d18da7-ab65-4374-b269-523f38db4b65` | hojas secas sueltas (foto recortada) | texturas 4K | 29,9 |
| 14 | Wooden Sticks And Twigs | `1a744960-5cd2-4b3a-88f9-bc401a555f13` | las ramitas caídas | glTF | 214,5 |
| | **En total** | | | | **1 913** |

**No encontré corteza ni tronco de eucalipto blanco** en Megascans («eucalyptus bark» no da ninguno en la primera página): lo más parecido son el haya (6) y el abedul (9). Los términos de la licencia estándar de Fab no los leí enteros: la ficha da el nombre y un enlace.

## Los lugares de T19 (3 dic)

Gabriel pidió adelantar «T19 si es posible» (3 dic), y lo que no depende del 4K de los pilotos son los lugares de «En la práctica» de los 33 nudos que faltan. Esto es el plan, sin Blender ni descargas. El diseño de cada lugar ya está aprobado desde el 28 nov (`tasks/t/t22c.md`, «Los lugares», y la tabla de `tasks/historial/t22a.md`): aquí va lo que existe, lo que falta, lo que se bajaría y en qué orden.

### Lo que ya existe y sirve para todos

- **La tierra, el tazón y lo que crece** (`nudos/escenas.py`, `nudos/pasto.py`): la foto del HDRI J&E Gray 02 en 16K sobre el suelo, el relieve, el césped brizna por brizna, las matas, las plantas, los arbustos, las hojas y las ramitas. Cada lugar nuevo necesita sus datos en `escenas.py`: desde dónde lo miran las cámaras (`MIRAN`, que salen de sus planos), si alguna se aleja más que el tazón (`ATRAS`, `CORRIDA`), dónde va el pasto fino (`FINOS`) y dónde los arbustos (`ARBUSTOS`). Más el giro del sol del lugar (T22c).
- **Los objetos en código** (`nudos/utileria.py` y `render/blender/utileria.py`): el árbol (el eucalipto con `bark_bluegum`), el palo (el rollizo de los palos escaneados de Megascans), el poste (con la corteza de sauce), la tabla, la olla (`pot_enamel_01`) y la taza de peltre, la lona (`book_pattern`, del color que se le dé), el ojal de latón, las cuerdas de utilería (rectas o catenarias, con la trenza) y las copias quietas del nudo apretado de cada ficha.
- **Lo que mueve el motor hoy:** la tela del toldo con el viento (`nudos/toldo.py`), los palos rígidos de la mesa y la tabla de la repisa con su carga. Lo demás de los 33 está por hacer en T21e (abajo, «Lo que mueve el motor»).
- **Solo están programados el comedor y la cocina** (`utileria.LUGARES`). Los otros siete lugares no existen en código.

### Lugar por lugar

**Comedor** (7 nudos: ocho doble, pescador doble, prusik, refuerzo de cabo, simple, tensor y vuelta de escota).
- **Se reusa:** los árboles A, B y C, la cumbrera, el toldo con sus ojales, el poste, los dos prusiks quietos con su anillo y su presilla, y el tensor en el árbol B (`tensor_en_arbol`). Las cámaras y el tazón del comedor ya están en `escenas.py`.
- **Falta, en código:** la mesa de palos bajo el toldo (la de la cocina, más chica, con sus copias del amarre cuadrado), el cordel del farol con el ocho doble y el mosquetón (un barrido de aluminio), la cuerda gruesa de 12 mm de la esquina al árbol C con el cordel de 8 mm de la vuelta de escota, y la cuerda de algodón con su refuerzo en el ojal de en medio del borde.
- **Falta bajar:** el farol (`Lantern_01`) y, para vestir la mesa, un termo.
- **El motor:** el farol que se mece colgado del mosquetón (un cuerpo rígido), el prusik que se corre sin carga y se traba con ella, el anillo del pescador doble con la esquina que tira, el simple que corre por el ojal y se traba (el ojal es un toro), la unión de dos cuerdas de distinto grosor, y el tensor que tira de la cumbrera. El refuerzo de cabo no lleva carga: no necesita el motor.

**Tienda** (8 nudos: ballestrinque, cabeza de turco, media llave y dos cotes, nudo de liberación rápida, pescador, presilla de alondra, rizo y tensor ajustable).
- **Se reusa:** el árbol (uno de 20 cm, a 2 m de la tienda), las estacas y los palos (el palo, más delgado), la lona con otro color (caqui) y las copias de los nudos.
- **Falta, en código, casi todo:** la tienda canadiense (2,2 × 1,8 m y 1,5 m de alto, con paredes de 30 cm, la cumbrera de lona y la puerta recogida), sus dos palos, los ocho vientos con su anilla (un toro de alambre de 4 mm en una cinta cosida) y su estaca, cada uno con las copias del nudo de liberación rápida y del tensor ajustable; el perímetro de 8 estacas con su cuerda y un ballestrinque en cada una; el gancho del palo de la entrada; la pañoleta (una tela quieta, con los colores que escaneó Gabriel); la mochila y la colchoneta enrollada.
- **Falta bajar:** la linterna de 6 V (`pastic_torch_6v`, así se llama en Poly Haven).
- **El motor:** el anfitrión nuevo de la anilla (r 0,25 d, más delgado que cualquier poste de las fichas), los vientos que tiran con las ráfagas, el pescador que une las dos partes del viento roto, la colchoneta que empuja el rizo, la linterna que cuelga de la presilla y el nudo de liberación rápida que se suelta de un tirón. **La cabeza de turco espera a T8** (el paso del anillo): su escena va al final.

**Cocina** (3 nudos: amarre diagonal, ballestrinque doble y constrictor).
- **Se reusa:** la mesa, la repisa con sus postes, las ollas y las tazas.
- **Falta, en código:** las dos diagonales de 4,8 cm en un lado largo de la mesa, con la copia del amarre diagonal; el balde de plástico con su asa de alambre; el saco de manta (30 × 45 cm), con la textura del tejido.
- **Falta bajar:** la manta del saco (`hessian_230`); para vestir, un bidón de agua y una tabla de picar.
- **El motor:** las diagonales que tienden a separarse con la mesa cargada, el balde que se llena y tira a lo largo del poste, y el saco que sube tomado de la tela (Gabriel, 30 nov), con la boca cerrada por el constrictor.

**Leña** (5 nudos: arnés de hombre, as de guía español, fugitivo, silla de bombero y vuelta de braza). Lugar nuevo.
- **Se reusa:** el poste, la lona (café), un árbol con su rama a 3 m y las copias.
- **Falta, en código:** la pila de leña partida bajo la lona, con las tres piedras en las esquinas; los troncos con corteza (uno de 10 cm, uno de 15 y el disparejo, de 12 a 7 cm), con las testas con anillos (la madera `Wood096` ya está); el atado de leña menuda.
- **Falta bajar:** la corteza de los troncos (`bark_brown_02`, en 4K por las tomas de cerca), las piedras (`rock_moss_set_01`), el tocón (`tree_stump_01`) y el hacha (`hatchet`).
- **El motor:** el tronco que sube colgado de las dos gazas, los dos que se arrastran por la tierra (con el roce de la tierra, que T21e todavía no decidió), el atado que sube y se suelta al aflojar, y la lona que el viento levanta hasta que el fugitivo se suelta de un tirón (otra tela del motor, como el toldo).

**Asta** (4 nudos: amarre redondo, nudo aguja, ocho y vuelta de cornamusa). Lugar nuevo.
- **Se reusa:** los palos, las estacas y las copias (los dos amarres redondos y los tensores ajustables de sus tres vientos).
- **Falta, en código:** el asta de dos palos de 3 m traslapados (5,4 m), la roldana en su caja con el cáncamo, la cornamusa y el destorcedor de sus fichas, la driza, y la bandera de Costa Rica, la civil (Gabriel, 28 nov), con la onda del viento.
- **Falta bajar:** nada.
- **El motor:** la driza que corre por la roldana hasta que el ocho se traba, el destorcedor que gira con la bandera, los palos del asta que el viento mueve sin correrse, y la vuelta de cornamusa que aguanta y después se suelta.

**Árboles** (3 nudos: margarita, mariposa alpina y puño de mono). Lugar nuevo.
- **Se reusa:** los árboles, la taza y las copias.
- **Falta, en código:** la copa de hojas en tarjetas (solo aquí: en los otros lugares el tronco sale del cuadro), la rama de 10 cm a 3,5 m, el tendedero, la ropa con sus prensas (camisa, toalla, medias y pañoleta: telas quietas con la onda del viento) y la bolsa de tela con su gancho.
- **Falta bajar:** nada más que el farol del comedor (`Lantern_01`), que se cuelga también aquí.
- **El motor:** la cuerda del tendedero que baja con varias cargas a la vez y se mueve con el viento, la margarita que se aprieta al tensarlo, y **el puño de mono que vuela por encima de la rama, la escena más difícil para el motor** (T22a ya prevé la salida: si no sale, el puño va de tirador en una cuerda de campana).

**Fogón** (1 nudo: amarre trípode). Lugar nuevo.
- **Se reusa:** los palos, la olla y las copias.
- **Falta, en código:** el trípode de tres palos de 1,8 m, la cadena con el gancho, la leña cruzada, las brasas y las llamas (tarjetas con un ruido que cambia con el tiempo), y los tres troncos para sentarse.
- **Falta bajar:** el fogón de piedras (`stone_fire_pit`) y las piedras (`rock_moss_set_01`, la de la leña).
- **El motor:** la olla que se llena y abre las patas, que el amarre sostiene.

**Arroyo** (1 nudo: eslinga de barril). Lugar nuevo.
- **Se reusa:** los palos y el balde de la cocina.
- **Falta, en código:** el cauce (1,5 m de ancho y 40 cm de hondo), el agua que corre (una superficie con una onda que avanza, transparente y con reflejos), las orillas, y el puente de dos palos con su piso atado y su baranda. El cauce baja del suelo hacia adentro, como pide `escenas.py`, y el motor no entra en él: el balde está en la orilla.
- **Falta bajar:** el lecho del arroyo (`river_small_rocks`) y las piedras (`rock_moss_set_01`).
- **El motor:** el balde lleno que sube parado desde la orilla hasta el puente.

**Almacén** (1 nudo: adujado). Lugar nuevo.
- **Se reusa:** los postes, los palos, la lona (un toldo chico, quieto) y las copias del adujado, de colores.
- **Falta, en código:** el perchero (una viga de 6 cm entre dos postes, a 1,8 m) con sus cinco ganchos.
- **Bajada:** la caja (`wooden_crate_01`; Gabriel, 7 dic, en vez de la `wooden_crate_02` del plan).
- **El motor:** la cuerda adujada que cae del gancho y se desenrolla en la tierra sin enredarse.

### Lo que se bajaría

Todo es de Poly Haven, CC0: se puede usar en el video, en el sitio y en el visor sin pedir nada a nadie. Las medidas son las del 2K, con todos sus mapas, salvo la corteza, en 4K. Están en el catálogo y los tamaños son los de su API pública (`api.polyhaven.com/files/<nombre>`), mirados el 3 dic; no se bajó nada. Cada una se le pide a Gabriel de a una, y queda en `config/recursos.yaml` con su huella, como las de los pilotos.

| # | Qué | Nombre en Poly Haven | Para qué lugar | MB |
|---|---|---|---|---|
| 1 | El farol | `Lantern_01` | comedor y árboles | 3,0 |
| 2 | La linterna de 6 V | `pastic_torch_6v` | tienda | 5,4 |
| 3 | La manta del saco | `hessian_230` (textura) | cocina | 20,2 |
| 4 | La corteza de los troncos, en 4K | `bark_brown_02` (textura) | leña (y los troncos del fogón) | 36,5 |
| 5 | Las piedras | `rock_moss_set_01` | leña, fogón y arroyo | 3,3 |
| 6 | El tocón | `tree_stump_01` | leña | 11,4 |
| 7 | El hacha | `hatchet` | leña | 7,0 |
| 8 | El fogón de piedras | `stone_fire_pit` | fogón | 9,6 |
| 9 | El lecho del arroyo | `river_small_rocks` (textura) | arroyo | 18,2 |
| 10 | La caja | `wooden_crate_01` (Gabriel, 7 dic; en el plan, `wooden_crate_02`, de 8,2) | almacén | 8,3 |
| | **Lo necesario** | | | **122,9** |
| 11 | Un termo | `modified_thermos` (o `plastic_thermos`, 5,4) | comedor, para vestir | 7,1 |
| 12 | Un bidón de agua | `plastic_jerrycan` | cocina, para vestir | 9,2 |
| 13 | Una tabla de picar | `wooden_cutting_board` | cocina, para vestir | 8,1 |
| 14 | Un banquito plegable | `folding_wooden_stool` | fogón o comedor, para vestir | 8,1 |
| | **Con lo de vestir** | | | **155,4** |

- **Las texturas pesan menos de lo que dice la tabla:** la tabla cuenta seis mapas (el color, el relieve, la aspereza, el ARM, la altura y la oclusión), y se usan cuatro.
- **Megascans: nada.** Lo que no está en Poly Haven va en código: la tienda, la mochila, la colchoneta, la bandera, la ropa, el agua y la leña partida. Si la pila de leña en código no convence al verla, Megascans tiene leña escaneada. Iría con sus reglas: nada al repositorio, al sitio ni al visor. Se buscaría entonces.
- **Ya no hace falta** el `eucalyptus_bark` del diseño viejo: los árboles llevan `bark_bluegum`, ya bajada.

### Lo que mueve el motor, en resumen

Casi todas las escenas son el nudo apretado de la ficha puesto con un giro y sus puntas llevadas a sus anclas (T21e). Piden algo nuevo:
- **Un anfitrión nuevo:** la anilla de la tienda (r 0,25 d), para el nudo de liberación rápida.
- **Telas:** la lona de la leña (el fugitivo), además del toldo que ya existe. Lo demás que se mueve con el viento (la bandera, la ropa, la tienda de lejos, el fuego, el agua) va con una onda en el tiempo, sin física.
- **Cuerdas con carga que cambia:** los vientos de la tienda con las ráfagas, el tendedero con varias cargas, el balde y la olla que se llenan, la driza que corre.
- **Los que se sueltan** (el fugitivo, el de liberación rápida, la vuelta de braza y la cornamusa), **la aduja que cae** y **el puño de mono que vuela:** el último es el más difícil.
- **El roce de la tierra,** para los troncos que se arrastran: T21e todavía no lo decidió (hoy es el de la madera).

### El orden

| # | Lugar | Nudos | Por qué en este lugar de la fila | Utilería y escena (sesión) | Lo que baja |
|---|---|---|---|---|---|
| 1 | Comedor | 7 | Casi todo existe: es lo más barato por nudo, y prueba que las escenas de un lugar comparten su utilería | medio día | 1 |
| 2 | Cocina | 3 | Lo mismo: la mesa y la repisa ya están, faltan tres objetos | medio día | 3 |
| 3 | Tienda | 8 | La que más nudos tiene y la que más falta. Conviene que T21e empiece la anilla mientras se arman el comedor y la cocina | dos días y medio | 2 |
| 4 | Leña | 5 | Cinco nudos; la lona del fugitivo es la otra tela del motor | dos días | 4 a 7 |
| 5 | Asta | 4 | Todo en código, sin descargas | un día y medio | — |
| 6 | Árboles | 3 | La copa es nueva, y el puño de mono es lo más difícil: va cuando lo demás ya está | un día y medio | 1 (el del comedor) |
| 7 | Fogón | 1 | Un solo nudo, con el modelo del fogón; las llamas son nuevas | un día | 5 y 8 |
| 8 | Almacén | 1 | Un solo nudo, y casi todo se reusa | medio día | 10 |
| 9 | Arroyo | 1 | Un solo nudo con lo más nuevo para él: el cauce, el agua y el puente | dos días | 5 y 9 |

- **En total:** unos 12 días de sesión para la utilería y las escenas de los nueve lugares, sin el motor. Por lugar es lo que estimó T22c (de S a M), más el día de las escenas más reales de cada lugar nuevo. La tarjeta solo hace falta para la página de prueba de cada lugar: unos minutos por lugar, con un Blender (los cuadros clave del 30 nov: de 1,2 a 2 s por cuadro en 1080 con 32 muestras, más 10 a 25 s de armar el lugar).
- **El motor de cada escena** (T21e) va aparte y es lo que más cuesta: no lo estimo aquí.
- **En paralelo:** T22c dijo que los lugares pueden ir en paralelo, uno por worktree. Hoy chocarían: todos tocan `nudos/utileria.py`, `render/blender/utileria.py` y `nudos/escenas.py`. Si se quiere en paralelo, conviene antes pasar cada lugar a su propio archivo (`nudos/lugares/<lugar>.py`), con lo que comparten en los de hoy; es un cambio de unas horas, sin cambiar ninguna huella del motor, y las pruebas de la utilería lo comprueban.
- **Alternativa:** la tienda primero, porque es la que más nudos tiene. Recomiendo el comedor y la cocina antes: en un día dejan diez nudos con su lugar, y dan tiempo para que el motor empiece la anilla.

### El comedor y la cocina, en código (3 dic)

Gabriel, 3 dic: «Sí, comedor y cocina». Rama `claude/lugares-t19`, con `main` de hoy traído con un merge (sin force push). **Escrito sin correr nada:** ni las pruebas, ni Blender, ni el motor, porque la máquina era de T8. Solo comprobé que compila y que los dos lugares se arman, en menos de un segundo.

**Dónde está.**
- `nudos/lugares.py`: arma cada lugar sobre el de su piloto (`utileria.comedor()` y `utileria.cocina()`). Agrega lo nuevo después de lo que ya había, así cada palo conserva su escaneado. Pone las copias que dependen de algo que sale al prepararlo (`Lugar.nudos`: la gaza, los firmes, los ojales del toldo).
- `render/blender/lugares.py`: el farol, el mosquetón, el balde, su asa, el saco y los modelos que visten el lugar. Importa `render/blender/utileria.py`, le agrega estos tipos y dibuja con su `main`.
- `python -m nudos prueba-lugares [lugar ...]`: la página de prueba, en `build/lugares/prueba.pdf` (en `docs/comandos.md`).
- `tests/test_lugares.py`: 15 pruebas, una con Blender. Usan nudos de mentira con la forma de los de las fichas, para no correr el motor.

**Por qué en archivos aparte.** `nudos/utileria.py`, `render/blender/utileria.py` y `nudos/escenas.py` están en la huella de «En la práctica» de los tres pilotos (`armado.CODIGO_PRACTICA`; `nudos/utileria.py`, también en `video.CODIGO_PRACTICA`). Tocarlos, en los 12 días de lugares, volvía a atar la mesa y la repisa con el motor, y a dibujar «En la práctica» de los tres pilotos en cada corrida, también en el 4K. Así no se tocó ninguno: las escenas de los pilotos siguen igual, sin nada de esto, y una prueba lo comprueba. Es también el paso a archivos propios que hacía falta para trabajar en paralelo. Cuando una escena de T19 se dibuje en el video, su huella tendrá que llevar `nudos/lugares.py` y `render/blender/lugares.py`.

**El comedor.**
- **La mesa**, centrada bajo la cumbrera: la de la cocina, más chica y más baja. Las patas van en (±56, ±38), los travesaños a 60 y 40 cm, y queda de 0,9 × 0,6 m y 65 cm de alto. Lleva un amarre cuadrado en cada junta (las copias de siempre), tres tazas y el termo. Es más baja para que el farol quede a 11 cm del tablero.
- **El farol**, sobre el medio de la mesa. El cordel da vuelta y media a la cumbrera y baja derecho hasta la copia del ocho doble, que queda cerca de 1,2 m. La gaza va abajo, en el plano que atraviesa la barra del mosquetón (aluminio, 10 × 6 cm), y del mosquetón cuelga el asa del farol, de través. El farol es el modelo `Lantern_01`, de 29 cm con el asa. Su asa está en el plano de la x del modelo (lo medí en su malla: un alambre de 1,3 mm en un arco de 4,1 cm), y ese arco es el que choca.
- **La vuelta de escota.** La cuerda de 12 mm sale del ojal 3, la esquina del árbol C, y llega a la unión, a medio camino y 4 d bajo la recta. Ahí hace el seno de la copia. El cordel de 8 mm sale de la unión y le da una vuelta al árbol C. Reemplazan a la cuerda gruesa entera de hoy (`viento-arbol`). La cara del nudo queda de lado, para que se vea desde las cámaras que miran de través.
- **La cuerda de algodón** (12 mm) va en el ojal 7, en medio del borde de la esquina de C a la de A, del lado del sol. Le da una vuelta a una estaca de 2,4 cm, 80 d hacia afuera. Sube por debajo de la lona, pasa por el ojal y cuelga del otro lado del borde, con la copia del refuerzo en la punta. Esa copia va a escala 0,25: el cabo de la ficha (r 3, en cordeles de 2 mm) es la punta de esta cuerda. La estaca es un palo de la utilería; las de cabeza aplastada llegan con la tienda.

**La cocina.**
- **Las diagonales** van en el lado corto de las patas 1 y 3, no en un lado largo como decía T22c. Se cruzan en ángulo recto, como los palos de la ficha, porque la copia del amarre diagonal es la de la ficha, a 90°. En un lado largo (1,2 × 0,75 m) se cruzarían a unos 60° y la copia no calzaría. Van por dentro de las patas: la primera las toca, y la segunda se apoya en ella, a 2 r. Bajan hasta enterrarse junto a una pata, y arriba terminan antes de los amarres de los travesaños largos. La copia es la de hoy, con los ahorcados en banda; los apilados van en T19. **Esto es para que Gabriel lo vea en la página:** si prefiere el lado largo, la copia tendría que salir del motor y no de la ficha.
- **El balde** (plástico, 28 × 26 cm, con el asa caída hacia un lado) está parado junto al poste de la repisa, no colgado. La copia del ballestrinque doble no puede ser la de su ficha: su poste es de 2,4 cm y el de la repisa, de 8. Colgado lo pone el motor, en su escena.
- **El saco** de manta, lleno y parado, con la boca fruncida del grosor del poste de la ficha del constrictor (r 1,5 d), y la copia del constrictor alrededor. Su firme largo va recortado, y el lado de quien ata mira al sol. La tela es la foto de la manta `hessian_230`, dos cuadros por vuelta (unos 27 cm cada uno).
- **La tabla de picar**, en la mesa, en el hueco que dejan las ollas. **El bidón**, en la tierra, del otro lado del saco: así entra entero en la toma de lejos y en la del balde, sin tapar nada.
- El balde, el bidón y el saco van 2 d hundidos, porque el relieve no se aplana bajo ellos, y apartan el pasto de su pie. Para aplanarlo habría que tocar `nudos/escenas.py`, que está en la huella de los pilotos.

**Los modelos de Poly Haven (3 dic).** Gabriel aprobó cinco descargas, de a una: el farol («Sí, bájalo»), la manta del saco («Sí, bájala») y el termo, el bidón y la tabla de picar («Sí, los tres»). Son CC0, en 2K y solo con los mapas que usan. Van en `recursos/`, fuera de git, y cada archivo tiene su entrada y su huella en `config/recursos.yaml`. Comprobé el tamaño, el md5 de Poly Haven y el sha256 de cada uno.

| Recurso | Carpeta | Pesa |
|---|---|---|
| El farol (`Lantern_01`) | `modelos/Lantern_01/` | 3,04 MB |
| El termo (`modified_thermos`) | `modelos/modified_thermos/` | 7,15 MB |
| El bidón (`plastic_jerrycan`) | `modelos/plastic_jerrycan/` | 9,17 MB |
| La tabla de picar (`wooden_cutting_board`) | `modelos/wooden_cutting_board/` | 8,08 MB |
| La manta (`hessian_230`: color, normales y aspereza) | `texturas/hessian_230/` | 11,34 MB |

En código van con su tamaño real y su caja, medida en el glTF (`lugares.CAJAS`). El termo mide 31 cm y la tabla de picar 45 × 25 cm. El bidón mide 32 cm de alto. Ninguno de estos modelos choca: no los toca ninguna cuerda. Una prueba comprueba que cada uno se apoya donde va sin tocar lo que hay alrededor.

**La primera corrida (4 dic, con la ventana de la gestora).** Antes traje `main` con un merge: el grupo 2 del motor y los videos del visor. `tests/test_lugares.py` pasa entero, con la prueba de Blender (15, en 1 min 49 s). `prueba-lugares comedor cocina` arma la página en `build/lugares/prueba.pdf`: 9 tomas, con Blender en 88 s. La primera vez, el motor construyó las siete copias en `build/utileria/apretados/` de la rama. Los cuadros del motor iban a `build/cuadros/` de la rama; `D:/nudos/cuadros` no se tocó. Lo que arreglé después de mirar la página:
- **La toma de la cuerda de algodón** apuntaba al ojal del toldo armado con sus esquinas, unos 40 d más arriba que el ojal del toldo relajado, y solo mostraba lona. Ahora `_poner_refuerzo` pone el foco y la toma en la punta de verdad (y una prueba lo comprueba).
- **La toma de la mesa:** la lona tapaba el farol y el termo. Ahora va desde la punta del árbol B. Las cámaras las elegí con un cálculo de qué rayos corta la lona.
- **La toma del farol** cortaba el ocho doble arriba; ahora entran el nudo, la gaza, el mosquetón y el asa, y del lado sin el termo detrás.
- **El bidón** tapaba la mitad del saco en la toma del balde y salía cortado en la de lejos. Lo moví del otro lado del saco.

Lo que vi: el asa del farol queda de través al mosquetón y su barra pasa por adentro de la punta del asa. El bidón entra entero en la toma de lejos y en la del balde, sin tapar nada. La tela del saco es la foto de la manta. Arriba de la boca, el saco se ve con facetas (el perfil tiene pocos puntos).

**Lo que falta.**
- ~~Que Gabriel mire la página.~~ La aprobó (4 dic: «Sí, apruebo»), sin cambios: ni las facetas del saco ni los ahorcados en banda del diagonal.
- En las escenas de T19 del comedor faltan dos copias quietas. Una es el as de guía del árbol A: hoy la cumbrera quieta solo le da una vuelta, y sale del último cuadro del piloto, no de la ficha. La otra es el simple en el ojal del poste.

### La tienda, en código (4 dic)

Es el lugar 3 del orden, en la misma rama. La escribí sin la máquina, y la corrí después con la ventana de la gestora (abajo).

**Cómo va.** La cumbrera a lo largo de x y la puerta hacia +x, con el centro donde se tomó el HDRI.
- **La tienda canadiense** (`malla_tienda`): 2,2 × 1,8 m y 1,5 m de alto, con paredes de 30 cm, de lona caqui. El techo cuelga 3 d entre los palos y se hunde 2 d entre la cumbrera y la pared, salvo en los extremos, donde la pared lo sostiene. Sale 10 cm afuera de la pared, en el alero, que baja 1,5 d entre dos vientos. La pared de adelante tiene la boca de la puerta (1,2 m abajo y 1,4 m de alto), con las dos hojas enrolladas a los lados y dos amarras en cada una. El piso va cosido, de lona engomada más oscura. La tela es la foto de `book_pattern`, la del toldo, con la uv en d. No choca.
- **Los dos palos** de 2,4 cm, parados por dentro de cada extremo, salen 8 d por encima de la cumbrera. Son palos de la utilería (el escaneado de Megascans).
- **Los ocho vientos:** seis en los aleros (las esquinas y el medio de cada costado) y dos en lo alto de los palos, a lo largo de la cumbrera. Cada uno tiene su cinta cosida de 2 cm de ancho, con una anilla de acero de 3 cm por fuera (alambre de 4 mm) acostada como la cinta. Los de los aleros y el de adelante van a una estaca a 1,2 m, que sale 25 cm y entra 20, inclinada contra el viento hasta 20°, con la cabeza aplastada y la tierra levantada al pie. En su pie va la copia del tensor ajustable de la ficha: la estaca de la ficha es esta, y el firme sube hacia la anilla. El de atrás va al árbol de 20 cm, 2 m detrás de la tienda, a 1 m de alto. El del medio del costado −y está roto: sus dos partes se unen con la copia del pescador, a medio camino.
- **El perímetro:** 8 estacas derechas a 2,5 m de la tienda, en las esquinas y en el medio de cada lado, que salen 50 cm. En cada una va la copia del ballestrinque de la ficha: el poste de la ficha es la estaca, y la copia gira para que sus dos puntas vayan a las estacas de al lado. La cuerda va a 40 cm y cuelga 6 d entre dos.
- **La linterna de 6 V** (`pastic_torch_6v`; Gabriel aprobó la descarga el 4 dic: «Sí, bájala»). Bajé el glTF en 2K con sus tres mapas (el color, las normales y el ARM): 5,37 MB en `recursos/modelos/pastic_torch_6v/`, con su md5 comprobado y su huella en `config/recursos.yaml`. La medí en su malla: el foco es redondo, de 14 cm, y el asa va arriba, de adelante hacia atrás, con una barra de 3 × 1 cm. Su masa queda 4 cm hacia el foco. Cuelga de la copia de la presilla de alondra en el palo de la entrada, a 1,1 m: el cordón azul es un anillo, y sus dos patas bajan 18 cm y pasan por debajo de la barra, en la punta de adelante. La linterna se inclina 19° con el foco hacia abajo, hasta que su masa queda bajo el cordón, y se apoya en el palo.
- **Ocho tomas** para la página: la de lejos, la entrada, la linterna, una anilla, un tensor, el pescador, el árbol y una estaca del perímetro.
- **Su tierra.** `nudos/escenas.py` y `nudos/pasto.py` no tienen la tienda, y están en la huella de los pilotos. Lo que la tienda necesita ahí (desde dónde la miran las cámaras, el suelo fino, que no lleva arbustos y su planta, que aparta el pasto) va en el lote, y `render/blender/lugares.py` lo pone en esas tablas antes de armarla (`escenas_del_lote`). Una prueba comprueba que las tablas de los pilotos no cambian.

**La primera corrida de la tienda (4 dic, con la ventana de la gestora).** El motor construyó las cuatro copias nuevas (el tensor ajustable, el pescador, el ballestrinque y la presilla de alondra) en `build/utileria/apretados/` de la rama, y `prueba-lugares tienda` arma la página en `build/lugares/prueba.pdf`: 8 tomas, con Blender en 54 s. `D:/nudos/cuadros` no se tocó. Lo que arreglé después de mirar la página:
- **La cuerda del perímetro** hacía lazos de metros en el aire. El firme del ballestrinque de la ficha va a lo largo del poste, así que en la estaca quedaba parado, y la curva que lo seguía subía con él. Ahora la copia va sin lo que sobra de sus puntas (a 5 d de su centro), y la cuerda dobla enseguida hacia la estaca de al lado.
- **Las patas de la presilla** se curvaban hacia afuera. Ahora bajan casi derechas a la barra del asa, como un cordón con peso.
- **La prueba de Blender** falló con las copias de la cocina: el cambio que deja dar varias matrices a una copia confundía una matriz escrita como lista con una lista de matrices. Ya está arreglado, y una prueba lo comprueba.

**Provisional, hasta que el motor tenga lo suyo.**
- **El nudo de liberación rápida:** su ficha se ata en un poste de 3,2 cm, y la anilla es de alambre de 4 mm. Por ahora el viento pasa por la anilla, rodea el alambre y vuelve 10 d junto a sí mismo, sin nudo. El nudo va cuando el motor tenga la anilla de anfitrión (r 0,25 d).
- **La media llave y dos cotes:** su ficha es en un poste de 4 cm, y el árbol es de 20 cm. Por ahora el viento solo le da una vuelta al árbol, como la cumbrera en el árbol A.

**Aprobada.** Gabriel vio la página de la tienda y la aprobó (4 dic: «Sí, apruebo»), sin cambios.

**Lo que se vio en la página y queda para más adelante** (Gabriel no pidió cambios):
- **El pasto con hojas blancas brillantes** en las tomas de la entrada, del tensor y del pescador: parecen las plantas de `plantas()` (`render/blender/utileria.py`) que brillan de más al sol. Ese archivo está en la huella de los pilotos.
- **La tienda simple:** una malla lisa, sin arrugas ni costuras en la lona, y las hojas de la puerta enrolladas, que de cerca parecen palos gruesos.
- **La toma del tensor, oscura:** queda en la sombra de la tienda.
- **Los vientos provisionales:** en la anilla, el viento solo pasa y vuelve, sin el nudo de liberación rápida; en el árbol, solo le da una vuelta, sin la media llave y dos cotes. Van cuando el motor tenga sus anfitriones.

**Lo que falta en la tienda.**
- **La entrada:** el gancho del palo, la pañoleta, la mochila y la colchoneta enrollada con el rizo.
- **La cabeza de turco.** Su anillo ya está en `main` (`nudos/anillo.py`: el último paso de su ficha), pero la ficha dice `terminado: apretar: false`, así que no hay copia apretada: `utileria.apretado` no la da. La copia quieta puede salir de los puntos del último paso, que ya están en el `modelo.json` de su ficha construida. Su escena es el anillo en la pañoleta, colgada del gancho del palo de la entrada, así que se arma cuando estén la pañoleta y el gancho. Lo que hace el motor espera a T8.

### La leña, en código (4 dic)

Es el lugar 4 del orden, en la misma rama. La escribí sin la máquina, porque la ventana la tenía «Más presencia», y la corrí el 4 dic con la ventana de la tarjeta.

**Cómo va.**
- **La pila de leña partida** (1,5 × 0,6 × 0,8 m): hileras de mitades y cuartos de troncos acostados de través, cada uno con su corteza, sus caras partidas y sus testas (`malla_pila`). Choca su caja.
- **La lona café** de 2 × 1,5 m, con la tela de la tienda, cae con su peso sobre la pila (`lona_sobre_la_pila`). Es una tela de numpy con resortes, que se asienta al final con poco peso: se estira 1,1 lo más. Las tres piedras la aprietan arriba, a 14 cm de tres esquinas (`PIEDRA_ADENTRO`), y la hunden 5 mm. La cuarta esquina va tirada al poste de 7,2 cm (el de la ficha), con la copia del fugitivo a 56 cm.
- **El árbol** (un eucalipto de 35 cm) tiene una rama de 9 cm que sale a 3 m y llega a 3 cm en 2,6 m. Por encima pasan dos cuerdas: la del as de guía español, al tronco de 10 cm que está debajo, y la de la vuelta de braza, al atado de leña menuda. El otro lado de cada una baja en diagonal hasta la tierra, a 88 cm, para que no caiga encima de lo atado.
- **El as de guía español:** la copia va arriba del medio del tronco de 10 cm (1,1 m), con sus dos gazas agrandadas, cada una alrededor de una punta del tronco.
- **La silla de bombero** va en el tronco disparejo (de 12 cm a 7, y 1 m de largo). La copia sigue el lomo del tronco: la gaza grande va en la punta gruesa y la chica en la delgada, por su largo. Los dos chicotes bajan pegados al costado y siguen 1,2 m por la tierra, hacia donde se tira.
- **La vuelta de braza** va en el atado: 7,2 cm (el poste de la ficha) y 42 cm de largo, con 18 palitos con corteza de 1,5 a 2,1 cm, cada uno un poco más largo o más corto y apenas torcido.
- **Los tres arneses de hombre:** la cuerda le da dos vueltas al tronco de 15 cm (1 m) cerca de una punta. Sigue por su lomo hasta la testa, baja a la tierra y pasa por las tres copias acostadas, a 88 cm, 1,7 m y 2,5 m.
- **Los troncos y el atado** se alzan 8 mm en la punta por donde la cuerda pasa por debajo: descansan sobre ella.
- **La corteza de la leña** es `bark_brown_02` (Gabriel aprobó la descarga el 4 dic: «Sí, bájala»). Bajé sus tres mapas en 4K (el color, las normales y la aspereza): 23,98 MB en `recursos/texturas/bark_brown_02/`, con el tamaño y el md5 del catálogo comprobados, y su huella en `config/recursos.yaml`. El cuadro de la foto mide 1 m. La llevan los troncos, los palitos del atado y la corteza de la pila. Los troncos usan la malla de los postes, adelgazada si son disparejos y lisa, porque la foto no trae la altura: el relieve lo dan las normales. La rama lleva la corteza del eucalipto, lo partido el pino de la tabla (`Wood096`) y las testas el material de las puntas de los palos. El poste del fugitivo sigue con la corteza de sauce, como los demás postes.
- **Las piedras** son tres peñascos de `rock_moss_set_01` (Gabriel aprobó la descarga el 4 dic: «Sí, bájalas»): el glTF en 2K con su malla y sus tres mapas, 3,26 MB en `recursos/modelos/rock_moss_set_01/`, con el tamaño y el md5 del catálogo comprobados, y su huella en `config/recursos.yaml`. El juego trae seis peñascos de 2 a 3 m; van tres, achicados a la décima parte (de 21 a 30 cm de largo y de 11 a 13 de alto), cada uno girado a su manera (`PIEDRAS_LONA`).
- **La rama** se abre en un cuello donde sale de la corteza del árbol. Va recta 1,84 m, por donde pasan las cuerdas y el choque del motor, y después la punta sube 18 cm, con tres ramitas.
- **Las testas** de los troncos, de los palitos y de la pila son de madera recién cortada, con sus anillos (`material_testa`). La corteza de los palitos va cuatro veces más fina que la de los troncos.
- **El tocón de partir leña** es `tree_stump_01` (Gabriel aprobó la descarga el 4 dic: «Y si, bajalo»). Bajé el glTF en 2K con su malla y sus tres mapas (el color, las normales y uno con la oclusión, la aspereza y el metal): 11,38 MB en `recursos/modelos/tree_stump_01/`, con el tamaño y el md5 del catálogo comprobados, y su huella en `config/recursos.yaml`. Va a su tamaño, de 60 cm de ancho y 38 de alto, con las raíces que bajan bajo la tierra. Está delante de la pila, con su centro a 1,4 m del frente de la pila, y lejos de la cuerda de los arneses. No choca, porque ninguna cuerda lo toca, y el pasto no crece donde abren sus raíces (`TOCON_APARTA`, 69 cm). Se ve en la toma de lejos.
- **El hacha** es `hatchet` (Gabriel aprobó la descarga el 4 dic: «Sí, bájala»). Bajé el glTF en 2K con su malla y sus tres mapas: 6,99 MB en `recursos/modelos/hatchet/`, con el tamaño y el md5 del catálogo comprobados, y su huella en `config/recursos.yaml`. Mide 29 cm y va clavada en la cara de arriba del tocón, donde es casi plana: la hoja entra 3 cm y el mango sube 25° hacia afuera. Medí en las dos mallas dónde va (`HACHA_EN`): solo la hoja queda dentro de la madera. Queda de perfil para la toma de lejos.
- **Nueve tomas:** la de lejos, el as de guía español, la rama con las dos cuerdas, la vuelta de braza, los arneses, la silla, el fugitivo, la pila con su lona y el tocón con el hacha.
- **Su tierra** va en el lote, como la de la tienda, y lleva además los troncos y el atado (`PALOS`), donde no crece el pasto.

**Revisada con numpy.** Usé el apretado de cada nudo que ya está en el `build/<slug>/modelo.json` de A:, sin el motor. Ninguna cuerda entra en los troncos, el atado, la rama, el poste, la pila ni la tierra. Las pruebas sin Blender lo comprueban con nudos de mentira, que tienen la forma de los de las fichas. Otra comprueba que cada foto y cada modelo que usan los lugares está en el registro, CC0 y con su huella. Pasan las 33 de `tests/test_lugares.py`.

**Corrida el 4 dic.** La primera vez, el motor construyó las cinco copias en 21 s; después quedan en el caché. Blender dibuja las nueve tomas en 44 s, y la página entera sale en 69 s. Pasan las 34 de `tests/test_lugares.py`, con la de Blender.

**Lo que arreglé al ver la página.**
- **El tronco disparejo** estaba detrás del poste del fugitivo y en la toma se veían en cruz: lo corrí 2 m, adonde ya no queda detrás.
- **La pila:** en las dos puntas de cada hilera, la corteza mira hacia afuera, para que de lado no parezca de tablas. Cada pedazo es un poco más corto que el ancho de la pila y no sale de su caja: así no atraviesa la lona. Una prueba lo comprueba.
- **Las tomas del fugitivo y de la pila** van con su cámara puesta a mano: el nudo en el poste con la esquina de la lona, y la pila de frente con las piedras.
- **Las piedras** iban más cerca del borde; las entré 3 cm más.

**Provisional, hasta que el motor tenga lo suyo (T21e).**
- **Las gazas agrandadas:** la copia es rígida, así que cada gaza sale del nudo, le da una vuelta al tronco y vuelve. Así quedaría la gaza cuando el motor la agrande.
- **La vuelta de braza en el tronco de 15 cm:** la cuerda de los arneses solo le da dos vueltas, porque la ficha es en un poste de 7,2 cm.
- **La copia acostada sobre un tronco es plana:** en el tronco de 10 cm, sus bordes quedan hasta 2,5 d por encima de la corteza.
- **Las gazas de los arneses** quedan del tamaño de la ficha, chicas para el hombro: las agranda el motor.

**Las testas, arregladas (6 dic).** Gabriel vio la página y pidió: «Arreglar las testas». Salían casi blancas y lisas, como discos de plástico. Rehice `material_testa`:
- **Más oscuras:** un café de madera recién cortada, con el duramen más oscuro en el medio, de borde desparejo, y lo más oscuro junto a la corteza. En la toma de la silla, al sol, la testa queda en (154, 112, 74); antes, casi blanca.
- **Los anillos** no son un blanco de tiro: la médula va un poco corrida y cada anillo tiene su ancho. En cada uno, la madera se oscurece de a poco hasta la tardía y vuelve de golpe a la temprana.
- **Con textura:** las fibras y las manchas grises de lo que se oxidó, de un tamaño que se ve en las tomas (el filtro del ruido se come lo fino y suave); de una a tres grietas que salen de la médula; los arcos de la sierra, apenas marcados en el color y más en el relieve. Las primeras rayas de la sierra salían muy marcadas y en la pila hacían un dibujo de cebra; las bajé.
- **Mate:** la aspereza, de 0,86 a 0,98, y el brillo, a 0,12.
- Lo demás quedó como estaba: el tocón, el hacha y las gazas chicas de los arneses. La página sale en poco más de un minuto (Blender, de 42 a 51 s).
- **Lo que vi y no toqué:** las caras partidas de la pila (`material_partida`, el pino de la tabla) se ven grises y lisas de frente. Gabriel no las pidió.

**Aprobada (6 dic).** Gabriel vio la página con las testas nuevas: «Sí, apruebo». Quedan como están el tocón viejo con musgo, el hacha moderna y las gazas chicas de los arneses.

**Para la revisión de T19.**
- **Las caras partidas de la pila** (`material_partida`) se ven grises y lisas de frente. Gabriel no pidió cambiarlas; quedan para la revisión.

### El asta, en código (6 dic)

Gabriel aprobó la leña y la gestora pidió seguir con el asta: primero el código y las pruebas sin Blender. El asta no baja nada: todo va en código. Rama `claude/lugares-t19`.

**Lo que tiene** (`nudos/lugares.py`, `asta()`):
- **Los dos palos** de 3 m, los de la ficha del amarre redondo, uno junto al otro y traslapados 60 cm: el asta mide 5,4 m, entra 40 cm en la tierra y su punta queda a 5 m. Los unen las dos copias del amarre redondo apretado de la ficha.
- **Arriba:** el cáncamo de acero atornillado 11 cm bajo la punta del palo de arriba, y la roldana en su caja colgada de su ojo con un grillete. La roldana es de nailon, de 3,8 cm, con sus dos cachetes de acero y su eje.
- **La driza** es una sola cuerda crema de 6,6 m. Empieza en la copia del nudo aguja, atada al ojo del destorcedor; sube a la roldana, da la vuelta por su garganta y baja por fuera de los amarres redondos. Sigue hasta la copia de la vuelta de cornamusa, a 1,2 m en el palo de abajo, y lo que sobra cuelga con la copia del ocho en la punta, a 32 cm de la tierra.
- **La bandera de Costa Rica,** la civil, sin escudo (Gabriel, 28 nov), de 60 × 100 cm, cuelga del gancho del destorcedor con la onda del viento, quieta. Va hacia −x, entre dos vientos.
- **Los tres vientos** salen del palo de arriba a 3,2, 3,3 y 3,5 m, cada uno con la copia de la media llave y dos cotes. Bajan a su estaca, a 2,4 m del asta, con la copia del tensor ajustable de la ficha.
- **Nueve tomas:** la de lejos, los dos amarres, la roldana, la bandera, el nudo aguja, la vuelta de cornamusa, el ocho, un viento en lo alto y el tensor en su estaca.
- `render/blender/lugares.py` dibuja el cáncamo, la roldana, la cornamusa, el destorcedor y la bandera; la bandera, con la tela de la tienda en cada franja.

**Revisada con numpy.** Las pruebas sin Blender lo comprueban con nudos de mentira que tienen la forma de los de las fichas:
- la driza no entra en los palos ni en los amarres y pasa por la garganta de la roldana, en su plano;
- la bandera tiene sus franjas en orden y no toca el asta;
- cada viento va de su palo a su estaca.

Con los apretados de verdad, la driza queda a 0,03 d del plano de la roldana.

**Corrida el 6 dic.** El motor construyó las cinco copias que faltaban en menos de 1 s cada una, y el tensor ya estaba en el caché. Blender dibuja las nueve tomas en 37 s, y la página sale en 49 s. Pasan las 41 de `tests/test_lugares.py`, con la de Blender (3 min 38 s).

**Lo que arreglé al ver la página.**
- **El techo de pasto.** De lejos y en la roldana se veía arriba una franja de pasto, como un techo. La pared del tazón lleva la foto solo hasta 40° sobre el horizonte (`escenas.FRANJA`). Más arriba, la foto se da vuelta y muestra el pasto de abajo. El asta es el primer lugar con tomas que miran tan alto: la de lejos llegaba a 47° y la de la roldana a 44°. Ahora la de lejos va a 10 m y a 2,2 m de alto, con el asta entera llenando el cuadro. La de la roldana mira un poco desde arriba, con la roldana y el nudo aguja juntos. Ninguna pasa de 35°. Una prueba nueva lo comprueba en todas las tomas de todos los lugares, con 2° de margen.
- **La driza en la roldana.** El firme de la copia del nudo aguja sigue 25 d más allá del nudo (el nudo queda a 15 d del ojo). Su punta quedaba 11 d por encima del centro de la roldana, y la driza bajaba en punta a la garganta. Ahora el firme se recorta un poco más allá del chicote (`AGUJA_ENTRA`). El destorcedor cuelga 34 cm bajo la roldana, y el nudo, 22 cm. Lo de lado del firme tenía el signo al revés (`AGUJA_SALE`) y lo dejaba 6 d afuera de la garganta; lo medí otra vez en el apretado. El nudo de mentira de la prueba tiene ahora la forma del apretado, y una prueba comprueba que nada de la driza pasa por arriba del centro de la roldana, salvo la vuelta por su garganta.

**Lo que falta.**
- **Que Gabriel vea la página** (`build/lugares/prueba.pdf`).
- **El motor (T21e):** la driza que corre por la roldana hasta que el ocho se traba, el destorcedor que gira con la bandera, los palos que el viento mueve sin correrse, y la vuelta de cornamusa que aguanta y después se suelta.

### Los arreglos del asta (6 dic)

Gabriel vio la página: «Arregla la bandera, todo lo que dijiste y que se sostiene desde un solo punto, eso no es realista, normalmente se amarra de 2 puntos uno arriba y otro abajo y agregarle fisicas y el nudo de aguja debería pasar por el aro, no?». La gestora agregó el ocho, más grande en su toma, y la franja de pasto cortada a la izquierda en la de lejos. Cómo va abajo lo dejó a mi criterio, sin un nudo nuevo que se vea.

**Abajo, un segundo destorcedor; la driza, sin fin.** Así se iza una bandera de verdad: la driza da la vuelta entera. Sube del destorcedor de arriba (con el nudo aguja) a la roldana, baja a la cornamusa y vuelve al destorcedor de abajo. Ahí la frena el ocho, detrás de su ojo. Siguen los cuatro nudos de la ficha y no hay uno nuevo. Ya no sobra driza que cuelgue: el ocho es el tope, como en las astas de verdad.
- **La vuelta:** sale de la cornamusa por debajo y por fuera de ella. Sube 3,3 cm más afuera que la driza que baja (`VUELVE_AFUERA`), da la vuelta al alambre del ojo de abajo y entra al ocho. El ocho se recorta 5 d en cada punta (`OCHO_RECORTA`; no es `OCHO_ENTRA`, que es del ocho doble).
- **Cambiado el 9 dic** («Sí, cambia el asta», Gabriel; 4981cc7, `claude/planos-33-1282df`): la driza ya no es sin fin y `VUELVE_AFUERA` ya no existe. Sube del nudo aguja a la roldana, baja a la cornamusa y su punta cuelga unos 30 cm con el ocho. Abajo, la driza pasa por el ojo del destorcedor, el ocho la traba y cuelga una cola de 24 cm. Lo de arriba queda como historia.
- **La driza mide 8 m.** Con los apretados de verdad, queda a 3 d del eje del palo de abajo y a 5,4 d del de arriba. En los amarres va a 5,2 d o más. Donde más se acerca a sí misma es dentro de la copia del ocho (1 d).

**El ojo del destorcedor** es ahora un aro de alambre de verdad (`OJO_DESTORCEDOR`: alambre de 1,2 d, aro de 2,6 d), con su plano de lado. La copia del nudo aguja pasa por adentro, a 0,1 d del centro del aro, y la gaza lo rodea. Abajo, la driza pasa por el borde del hueco. El gancho de la bandera cuelga del otro lado del cuerpo, que gira.

**La bandera, de tela.** Va de los dos ganchos: arriba y abajo, 60 cm uno del otro, como en las astas de verdad. Sus esquinas quedan a 4,4 y 3,8 m.
- **La física:** es una tela de verlet como la lona de la leña, en una rejilla de 33 × 25 (cuatro filas por cada sexto del alto, para que las franjas queden exactas). Va con gravedad, con el viento que empuja contra cada cara (lo de frente y lo de lado, con ráfagas y una onda que corre por la tela) y con las dos esquinas fijas. Son 1500 pasos y tardan unos 7 s. El resultado queda guardado mientras corre el proceso. No toca el asta: la tela no pasa del plano del asta más de 0,5 d.
- **La tela:** poliéster de color vivo, un poco disparejo, con el tejido de la tienda a la medida del hilo de una bandera. Lleva un poco de brillo de tela del color de su franja y deja pasar algo de luz, del mismo color: a contraluz no se ve negra ni de plástico. El primer rojo salía rosado en los pliegues porque el brillo de tela era blanco; ahora sale (204, 61, 57) en el pliegue y (175, 21, 17) en la sombra.
- **La toma de la bandera:** de frente con el sol, con teleobjetivo, con los dos destorcedores y la bandera entera.

**El ocho, más grande:** su cámara va a 31 d, con un ángulo de 30°. Se ve el ocho junto al aro de abajo y la driza que pasa por él.

**La franja de pasto de lejos.** La pared del tazón (`fondo`) no tenía el atributo `lejos`. Abajo de 1,3 m la pintaba como el suelo de cerca, y en la junta con la foto quedaba una franja cortada. Lo arreglé en `render/blender/lugares.py`: envuelve a `U.tierra` y le pone `lejos` a la pared. No va en `render/blender/utileria.py` porque cambiaría la huella de «En la práctica» de los pilotos. Revisé que en la de lejos ya no se ve.

**Las pruebas nuevas** (`tests/test_lugares.py`), con el nudo aguja y el ocho de mentira, ahora con la forma de los apretados:
- la driza pasa por adentro de los dos aros;
- el ocho queda del otro lado del ojo de abajo;
- la vuelta va por fuera de los amarres;
- la bandera no toca la driza;
- la bandera va de un gancho al otro, con las esquinas fijas y las franjas exactas (8, 8 y 8 filas). Estira menos de 5 %, ondea más de 5 d, y su punta cae y va hacia afuera sin tocar el asta.

**Corrida el 6 dic.** Las copias ya estaban en el caché: no corrió nada pesado en el procesador. La tela y las mallas, 17 s; Blender, 37 s, con la tarjeta sola. Pasan las 41 de `tests/test_lugares.py`, con la de Blender (3 min 38 s).

**Lo que vi y no toqué:** el aro del destorcedor se ve grueso en la toma del nudo aguja. Es del tamaño de uno de verdad para una driza de 8 mm.

**Lo que falta.**
- **Que Gabriel vea la página** (`build/lugares/prueba.pdf`).
- **El motor (T21e):** lo de antes, y la bandera que ondea en el video (hoy es un cuadro quieto de la simulación).

### Los ojales de la bandera (7 dic)

Gabriel vio el asta arreglada: «en los destorcedores parecen que no están anclados a la bandera, solo puestos, se le pueden hacer 2 aros como los del toldo y anclar el destorcedor ahí». La esquina de la tela estaba en el centro del anillo del gancho, sin tocarlo. Lo demás del asta quedó como estaba.

**Los dos ojales** son los del toldo (`utileria.ojal`: latón, 16 mm por dentro y 26 por fuera, el mismo modelo en Blender). Van en la orilla del asta, a 2 cm de esa orilla y de la de arriba o la de abajo (`BANDERA_OJAL`), a 4,4 y 3,8 m de alto.
- **La argolla de cada destorcedor pasa por su ojal.** Es más grande que el anillo de antes (radio de 12 mm, alambre de 2,2 mm; `ANILLO_GANCHO`) y va atravesada a la tela, porque el cuerpo del destorcedor gira. Cruza el ojal a 0,5 d de su centro, del lado del destorcedor (`OJAL_HOLGURA`): la tela cuelga de ahí. Del otro lado, la argolla pasa por fuera de la orilla, sin atravesar la tela.
- **La tela tiene un hueco en cada ojal:** el material la hace transparente dentro del ojal, y el latón tapa el corte. En la toma de cerca se ve el fondo por el ojal.
- **La orilla del asta es tela doblada,** de 4 cm, con su costura: un poco más oscura y deja pasar menos luz.
- **La simulación:** ahora fija los dos ojales y no las esquinas. La rejilla tiene una columna y una fila a 2 cm de las orillas, donde caen los ojales; las franjas siguen exactas. La orilla del asta queda derecha y plana entre los dos ojales, y la tela alrededor de cada ojal también: la argolla la atraviesa ahí. Si la orilla se movía libre, se arqueaba hacia el asta y quedaba a 1,2 d de la driza que baja de la roldana. Ahora queda a 2,2 d.
- **Dos tomas nuevas,** una de cada ojal de cerca, del lado que da el sol. La página del asta tiene ahora 11 tomas.

**Las pruebas** comprueban:
- los dos ojales del toldo, en los vértices fijos de la tela;
- la tela plana alrededor de cada ojal y en la orilla, con la normal del ojal;
- la argolla, que pasa por dentro del ojal sin tocar el latón y cruza la tela otra vez por fuera de su orilla;
- las franjas exactas, con la rejilla nueva.

**Corrida el 7 dic.** Las copias ya estaban en el caché: nada pesado en el procesador. Mallas, 17 s; Blender, 40 s. Pasan las 41 de `tests/test_lugares.py`, con las de Blender (3 min 50 s).

**Lo que vi en las tomas:** las dos uniones se leen bien de cerca: la argolla, el ojal de latón con el hueco abierto, la costura de la orilla. En la toma de la bandera entera, los ojales se ven como dos puntos dorados en las esquinas.

**Lo que falta.**
- **Que Gabriel vea la página** (`build/lugares/prueba.pdf`).
- **El motor (T21e):** lo de antes; la argolla que se mueve en el ojal cuando la bandera ondea.

### Los árboles, en código (7 dic)

Gabriel aprobó el asta («Sí, apruebo»). Siguen los árboles, en el orden del 3 dic: el tendedero de argollas (mariposa alpina), el tendedero largo (margarita) y la rama alta (puño de mono). `prueba-lugares arboles` arma el lugar: 9 tomas.

**Una diferencia con el plan, para que Gabriel la vea:** el plan (T22c) tenía dos árboles y un tendedero. Puse **tres eucaliptos y dos tendederos**, porque las tres cargas de la mariposa y la ropa de la margarita no caben bien en una sola cuerda, y cada nudo queda con su toma limpia:
- **A y B, a 4 m:** el tendedero de argollas a 1,7 m, con tres mariposas alpinas. De la gaza de cada una cuelga un gancho en S de alambre de acero (6 cm), y del gancho, la bolsa de tela (el saco de manta de la cocina, más chico, con su cordel), la taza de peltre (colgada de su asa, ladeada) y el farol del comedor.
- **B y C, a 4 m:** el tendedero largo a 1,56 m (en B su vuelta queda debajo de la del otro), tenso, con la margarita en medio y la ropa, tomada con prensas de madera: la toalla naranja y la camisa verde, dobladas encima de la cuerda (la camisa por los hombros, con el frente de un lado y la espalda del otro); la pañoleta roja con su ribete azul, con una prensa en cada punta y otra en medio; y dos medias grises. Los colores de la toalla, la camisa y las medias son míos: se cambian con una línea (`ROPA`).
- **En A, la rama de 10 cm a 3,5 m** (la de la leña, hacia el lado de atrás): por encima pasa la cuerda del puño de mono, que cuelga a 1,3 m del lado de las tomas.
- **Cada árbol, con su copa:** ramitas en las tres ramas que ya tenía el eucalipto (desde 5 m), con ramilletes de hojas en tarjetas: largas, angostas y colgantes, de un verde gris que cambia de un ramillete a otro. **No sale en ninguna de las 9 tomas:** las ramas empiezan a 5 m y ninguna toma mira tan arriba (la prueba de la pared lo impide). La revisé con dos tomas aparte, de lejos y desde abajo. Queda para alguna toma del motor que mire hacia arriba.

**Las copias de la margarita y el puño de mono son las del caché del motor** (las de `main`): todavía no atan con el motor, los arregla la sesión «El atado de los 33». **Se rehacen cuando se integre el atado.** El puño queda grande, de unos 12 cm y flojo: hay que verlo con la copia nueva.

**La pañoleta, sin el emblema:** el emblema sigue sin decidir (decisiones, 28 nov).

**El viento del tendedero de argollas** (que se mece con sus cargas) es del motor (T21e). Aquí los dos tendederos están quietos.

**Lo nuevo en código** (`nudos/lugares.py`, y su dibujo en `render/blender/lugares.py`): el gancho en S, la bolsa, la taza colgada, la ropa, la prensa (dos mitades de madera y su resorte de dos vueltas y media) y la copa.

**La ropa** es una tela de numpy, como la bandera, que cae con su peso y apenas se mece con el viento:
- **Cada prenda tiene su forma:** la camisa, con las mangas, y el ribete del cuello redondo pintado (recortado, el borde salía dentado entre los pliegues); la pañoleta en triángulo, cortada derecha por el material (en la rejilla, sus orillas inclinadas eran una escalera); la media en L.
- **Los pliegues:** la primera corrida salió plana, como papel. Ahora la tela se cuelga fruncida un 12 % en sus prensas (`ROPA_FRUNCE`), con una onda hacia los lados que decide hacia dónde se dobla cada pliegue, y resiste menos el doblez que la lona (algodón). Ninguna tela sube por encima de la cuerda.
- **El material:** el color con manchas y pelusa, el tejido de la lona a la medida de su hilo, arrugas finas, poco brillo de tela (con más, los colores salían lavados) y algo de la luz que pasa. La toalla tiene sus franjas tejidas y su grosor, y las medias, el puño más oscuro y el grosor de un tubo aplastado.

**Las pruebas sin Blender** comprueban:
- los tres árboles, los dos tendederos y la rama, con lo que cuelga de cada uno;
- cada mariposa en su lugar, con su gaza hacia abajo y el gancho que pasa por ella;
- la margarita en medio del tendedero largo, la ropa debajo de la cuerda (las dos mitades de la toalla nunca se cruzan) y cada prenda de su ancho;
- el puño de mono, que cuelga del otro lado de la rama;
- las escenas de los árboles, sin tocar las tablas de los pilotos.

**Corrida el 7 dic.** Las copias ya estaban en el caché: nada pesado en el procesador. Mallas, 16 s; tierra y utilería, 25 s; Blender, 50 s (las 9 tomas, de 2 a 5 s cada una). Pasan las 46 de `tests/test_lugares.py`, con las de Blender (4 min 36 s).

**Lo que vi en las tomas:**
- **Las tres mariposas** se leen bien, con el gancho en la gaza. La taza cuelga ladeada de su asa, y la bolsa, de su cordel.
- **El farol:** reencuadré la toma; antes cortaba el pie del farol.
- **La margarita** se ve entera en el tendedero tenso.
- **La ropa:** la camisa se lee como camiseta doblada sobre la cuerda, la pañoleta como triángulo y la toalla con sus franjas. De cerca, la tela todavía se ve lisa: es lo primero que miraría Gabriel.
- **La toma de las prensas:** la reencuadré para que se vean las dos prensas apretando la camisa contra la cuerda.
- **La rama:** la cuerda del puño pasa por encima y cuelga de los dos lados. La toma está a contraluz.
- **El puño de mono** se ve flojo y grande: es la copia del caché.

**Lo que falta.**
- **Que Gabriel vea la página** (`build/lugares/prueba.pdf`): sobre todo los tres árboles y dos tendederos, los colores de la ropa y la tela de cerca.
- **Rehacer la margarita y el puño de mono** cuando se integre «El atado de los 33».
- **El emblema de la pañoleta**, cuando se decida.
- **El motor (T21e):** los tendederos que se mecen con el viento y sus cargas, la margarita que se aprieta al tensar, y el puño que vuela por encima de la rama.

### Los arreglos de los árboles (7 dic)

Gabriel revisó los árboles: «Tienes razon con el margarita y el puño de mono, adicionalmente, por lo general en puño de mono lleva un nucleo, como una piedra dentro. Tambien el mariposa lo vi flojo. La ropa tienes razon, se ve muy plana y de juguete Y tienes razon la rama Cambiemos todo eso». La margarita, el puño de mono y la mariposa los arregla la sesión «El atado de los 33»; aquí se rehacen sus copias cuando se integre. **El núcleo del puño es de cuerda, no una piedra** (Gabriel, 7 dic: «Núcleo de cuerda»); también lo resuelve el atado. Lo de aquí es la ropa y la rama alta.

**La rama alta** (`rama_alta`, solo en los árboles; la rama de la leña, ya aprobada, queda igual):
- **Gruesa en la base** (13,6 cm en la corteza, con el cuello que se abre en el tronco) **y cada vez más delgada**: 7,6 cm donde pasa la cuerda y 1,6 cm en la punta (`RAMA_ALTA`).
- **Recta hasta 1,76 m de la corteza**, donde pasa la cuerda y choca: el choque es la revolución de su perfil, que se adelgaza igual. De ahí **la punta se curva**, sube 30° y se tuerce 18° de lado (`RAMA_ALTA_CURVA`), sin choque.
- **Cuatro nudos:** muñones de ramitas viejas, cortados, con el lomo que hincha la rama alrededor (`RAMA_NUDOS`). Ninguno queda a menos de 30 d de la cuerda.
- **La corteza del eucalipto,** la misma foto del tronco, y **tres ramitas con hojas en la punta** (las hojas de la copa).
- **La toma, con el sol de lado:** antes estaba a contraluz. Probé cuatro cámaras: desde el otro lado, la foto del fondo doblaba los árboles. Quedó la que tiene el fondo derecho.

**La ropa** (Gabriel: plana y de juguete):
- **La caída:** la rejilla de la tela es más fina, de 2 d (antes 3), con 12 vueltas de sus resortes en cada paso (`ROPA_PASOS`), y los pliegues tienen distintos anchos, un poco inclinados. La física es la de antes, la de la bandera.
- **Las costuras:**
  - la toalla, con sus orillas tejidas y sus franjas sin rizo;
  - la camisa, con el dobladillo de abajo y de las mangas, con su doble costura, y el ribete del cuello;
  - la pañoleta, con el ribete azul cosido;
  - la media, con el puño tejido en canales y el talón y la punta reforzados.
- **La textura:** el rizo de la toalla, arrugas a parches (parejas y fuertes parecían veta de madera), el grano de la tela y todas con su grueso.
- **El color:** desteñido a manchas, con el jaspeado del hilo y algo de pelusa. Las medias, ahora gris oscuro.

**Lo que cuesta:** la tela de la ropa tarda unos 45 s en un núcleo del procesador (antes 6 s). Las mallas del lugar, 60 s.

**Corrida el 7 dic.** Mallas, 60 s; tierra y utilería, 30 s; Blender, 62 s. El procesador seguía con el atado de los 33. Pasan las 46 de `tests/test_lugares.py`, con las de Blender (8 min 11 s, con el procesador compartido).

**Lo que vi en las tomas:**
- **La ropa** se lee como tela: la camisa, con sus pliegues desde los hombros, el cuello y los dobladillos; la toalla, con el rizo y sus franjas; la pañoleta, con dos ondas entre sus tres prensas.
- **La rama,** gruesa y con la corteza del tronco, con la punta curva y sus hojas.
- **Las medias** se ven claras al sol directo aunque son gris oscuro: el fondo está a la sombra.

**Lo que falta.**
- **Que Gabriel vea la página** otra vez.
- **Rehacer la margarita, el puño de mono (con su núcleo de cuerda) y la mariposa** cuando se integre «El atado de los 33».

### Otra vuelta a la ropa (7 dic)

Gabriel vio los arreglos: la rama quedó bien; «Otra vuelta a la ropa». Las medias eran dos bloques grises rectos. La pañoleta, la camiseta y la toalla tenían pliegues, pero el color era plano y casi no se veía la tela. Y de lejos la ropa tenía que leerse como ropa colgada, no como recortes de color.

**Las medias** (`_media_colgada`, `MEDIA`): un tubo aplastado con caña, talón y punta.
- La caña baja recta desde el puño, apretado en la prensa.
- En el talón el pie se dobla unos 35° con su peso (±6°, un poco torcido). La orilla de atrás se abomba en el talón y la punta es redonda.
- El puño va tejido en canales; el talón y la punta, reforzados y más oscuros.

**La toalla** se dobla desigual (`TOALLA_DOBLEZ`): la mitad de atrás asoma debajo de la de adelante, con su sombra.

**Las arrugas de la ropa lavada** (`_arrugas`, `ROPA_ARRUGAS`): lomos largos y angostos. Casi la mitad bajan derechos de la cuerda y los demás van en cualquier dirección. Entran en lo que miden los resortes, así que no se alisan al colgar. La toalla, gruesa, se arruga menos. En el material, además, la tela lleva arrugas finas en todas direcciones (`ARRUGADA`).

**La camiseta:**
- **El frente y la espalda van cosidos** (`ROPA_COSIDA`): se mueven juntos. Antes la espalda asomaba por delante junto al cuello, y eso eran las manchas claras del cuello.
- **El cuello** va cortado en el frente: por la abertura se ve la espalda por dentro, a la sombra (`CAMISA_REVES`). El ribete va tejido en canales (`CUELLO_CANALES`); el óvalo oscuro de antes parecía un fantasma.
- **La rejilla cae justo en el doblez:** la camisa cuelga 84 d (antes 85).
- **Las sisas** van con su costura.

**La luz:**
- **De cerca,** el sol queda casi detrás de la cámara, y así los pliegues que bajan derechos casi no hacen sombra. Por eso el fondo de cada pliegue sale más oscuro y sus lomos más claros (`_pliegues`, `PLIEGUES`), y las arrugas finas van en todas direcciones, que esa luz sí marca.
- **De lejos** vemos la ropa por detrás y a contraluz, y salía casi negra (la camisa, 4/12/2 en el PNG). Había tres causas:
  - el grueso de las telas delgadas le hacía sombra a la luz que pasa;
  - la capa de adelante de la camisa tapaba toda la de atrás;
  - la luz que pasa se mezclaba con la que refleja, en vez de sumarse.
- **Ahora:**
  - las telas delgadas van sin grueso (la toalla lo conserva);
  - el frente de la camisa no hace sombra; la espalda sí, así que la sombra en la tierra queda igual;
  - la luz que pasa se suma y sale más viva (`ROPA_TRASLUZ`).
- **En el PNG de lejos:** la toalla pasó de 42 a 106, la camisa de 12 a 41 (en verde) y la pañoleta de 48 a 127 (en rojo).
- **Lo que probé y no sirvió:**
  - que la sombra deje pasar la luz con «Is Shadow Ray»: las sombras de EEVEE no lo usan;
  - darle grueso al material: no cambió nada.

**La textura de tela CC0** (cotton_jersey, de Poly Haven) está pedida a Gabriel y sin respuesta todavía. Todo lo de esta vuelta es sin descargas.

**Para iterar la ropa** sin rehacer la página entera, usé dos scripts sueltos en el scratchpad:
- uno vuelve a hacer solo las mallas de la ropa y dibuja unas tomas del lote ya hecho (unos 45 s de tela y 40 s de Blender);
- otro vuelve a dibujar un lote con sus mallas (40 s).

**Corrida el 7 dic.** Mallas, 43 s (la tela: toalla 13 s, camisa 21 s, pañoleta 7 s); tierra y utilería, 27 s; Blender, 60 s. El procesador seguía con el atado de los 33. Pasan las 45 de `tests/test_lugares.py` sin Blender (90 s) y las 2 con Blender (6 min 18 s); dos son nuevas: la camisa cosida y las arrugas.

**Lo que vi en las tomas** (de cerca, de lejos y la camisa con sus prensas):
- **Las medias**, con caña, talón y punta, cuelgan del puño con el pie ladeado.
- **De cerca,** la camisa y la pañoleta se ven arrugadas, con el fondo de los pliegues más oscuro. El cuello es una abertura con el ribete en canales y el revés a la sombra. La toalla conserva su rizo, sus franjas y la mitad de atrás que asoma.
- **De lejos,** la ropa se lee colgada a contraluz: la toalla y la pañoleta dejan pasar la luz, con sus pliegues, y la camisa se ve verde con sus mangas. Las medias quedan oscuras: son gris oscuro y las vemos por detrás.

**Las fotos de tela** (Gabriel, 7 dic: «Apruebo bajar todas»). Son tres de Poly Haven, CC0 1.0, en 2K y solo con el color, las normales y la aspereza:
- `cotton_jersey` (10,35 MB): para la camisa y la pañoleta;
- `terry_cloth` (11,61 MB): para la toalla;
- `jersey_melange` (12,48 MB): para las medias.

Antes de bajarlas revisé la licencia en su página y el peso en el catálogo (ninguna pasa de 12,5 MB). Las nueve imágenes coinciden con el catálogo en tamaño y md5. Están en `recursos/texturas/<nombre>/`, y su huella (bytes y sha256), en `config/recursos.yaml`.

**Cómo entran al material** (`ROPA_TELA`, `FOTOS_ROPA`):
- **Van a su medida real:** 26,4 cm, 36,7 cm y 29 cm por cuadro. En la media va un cuadro justo alrededor, para que no se note la costura.
- **Del color de la foto se toma solo cómo varía:** el punto, el rizo, el jaspeado. El color lo sigue poniendo la prenda.
- **El relieve y la aspereza** salen de la foto. La aspereza queda con el promedio de cada prenda.
- **La toalla:** su rizo es el de la foto, más fuerte. Las franjas y las orillas tejidas van lisas. Salieron el rizo hecho con Voronoi, el jaspeado y la pelusa de ruido, y la foto de la lona en la ropa.

**Corrida con las fotos** (7 dic): mallas, 58 s; tierra y utilería, 26 s; Blender, 66 s. De cerca:
- las medias se ven de punto jaspeado;
- la toalla, de felpa con sus franjas lisas;
- la camisa y la pañoleta, de punto, arrugadas.

De lejos no cambia: la toalla 107, la camisa 41 (en verde) y la pañoleta 127 (en rojo). Pasan las 47 de `tests/test_lugares.py`, con Blender (7 min 18 s).

**Lo que falta.**
- **Que Gabriel vea la página.**
- **Rehacer la margarita, el puño de mono y la mariposa** cuando se integre «El atado de los 33».

### La camiseta y el color de la ropa (7 dic)

Gabriel pidió cambios a la página de 318ef56 («Pedir cambios»). Ya quedaron bien las medias, con forma y tejido, y la felpa de la toalla. Lo que cambia:
- la camiseta era casi un rectángulo: tiene que tener hombros, mangas y cuello, colgada como una de verdad;
- la ropa estaba muy saturada: de lejos todavía se leía como recortes de color.

**La camiseta** (`CAMISA_CUERPO`, `CAMISA_MANGA`, `CAMISA_CUELLO`, `en_la_manga`):
- **Un patrón de camiseta:** el cuerpo de 48 cm, y cada manga baja 40° desde el hombro, de 21 cm por arriba, con su sisa y su puño. Antes las mangas iban derechas a lo largo de la cuerda y todo el doblez quedaba quieto.
- **Cuelga solo de sus dos prensas,** en los hombros. Sobre la cuerda quedan los hombros; las mangas caen unos 45° y el cuello se abre entre las prensas.
- **Cosida** (`CAMISA_COSTURA`): el frente y la espalda van pegados en los costados, bajo las mangas y por arriba de ellas. Quedan abiertos el cuello, el ruedo y los puños.
- **El cuello, abierto en las dos capas:** la malla llega un poco adentro y el material lo corta redondo. Por él se ven el revés de la espalda y, arriba, lo de atrás. Las orillas inclinadas de las mangas también las corta derechas el material (la malla pasa 3 d de ellas), como en la pañoleta.
- **Las sisas** van hasta la axila (`axila`) y **el dobladillo**, en el puño. La forma viaja en el lote (`forma`), así el material usa las mismas medidas.

**El color** (`ROPA_VIVO`, `TRASLUZ_VIVO`, `ROPA_TRASLUZ`):
- La camiseta y la toalla quedan con el 62 % de su saturación, y la pañoleta, con el 60 % (también su ribete).
- La luz que pasa por la tela sale menos fuerte (1,3 en vez de 1,6) y con el 80 % de su color.
- En el PNG de lejos: la toalla 71/34/17 (antes 107/29/0), la camisa 24/36/21 y la pañoleta 75/19/14 (antes 127/8/0).

**Corrida con la ventana de la tarjeta** (7 dic): mallas, 29 s; tierra y utilería, 31 s; Blender, 60 s. Pasan las 47 de `tests/test_lugares.py`: las 45 sin Blender (con una nueva: los hombros en la cuerda, las mangas que cuelgan y el cuello abierto) y las 2 con Blender (4 min 58 s).

**Lo que vi en las tomas:**
- **De cerca:** la camiseta cuelga de los hombros, con las mangas caídas, el cuello con su ribete y los dobladillos. La pañoleta, la toalla y la camiseta salen en colores más suaves, y con su tela.
- **De lejos:** la camiseta se ve por detrás con sus mangas. La toalla y la pañoleta dejan pasar la luz sin parecer neón.

**Aprobada (7 dic).** Gabriel vio la página de 0b44849: «Sí, apruebo». No pidió cambios: de lejos, con el sol de frente, la toalla se ve naranja y la pañoleta resalta.

**Lo que falta.**
- **Rehacer la margarita, el puño de mono y la mariposa** cuando se integre «El atado de los 33».

### El fogón, el plan (7 dic)

Sigue el fogón, el lugar 7 del orden del 3 dic. Es solo el plan: todavía no hay código y no bajé nada.

**El nudo es uno solo, el amarre trípode.** Su escena es `tripode-del-fogon` («El trípode del fogón»):
- de cerca, el amarre une los tres palos, abiertos sobre el fogón, con una olla que cuelga de arriba;
- la olla se llena: el peso empuja las patas hacia afuera y el amarre las sostiene;
- la cámara se aleja hasta mostrar el fogón.

Dos de los errores tienen falla, con el mismo trípode y la misma olla:
- **El amarre flojo:** las patas resbalan y el trípode baja. Después, el bien hecho aguanta la misma olla.
- **Las vueltas demasiado apretadas:** las patas no se abren.

El de sin ahorcados no tiene escena (`uso: ninguno`).

**Lo que va en el lugar.**
- **El fogón de piedras:** el modelo `stone_fire_pit` de Poly Haven. Es un aro de piedras sueltas de 1,45 m de ancho y 39 cm de alto, con la tierra de adentro. Miré su vista: son piedras partidas, sin cemento, y parece un fogón de campamento, no uno de jardín. Es la única descarga.
- **El trípode:** tres palos de 4 cm (los de la ficha) y 2 m de largo.
  - Las patas quedan afuera de las piedras, a 90 cm del centro, y cada una se inclina 30°. El amarre queda a 1,8 m del pie, a 1,55 m de alto.
  - El plan del 3 dic decía palos de 1,8 m: con el aro de 1,45 m, la olla quedaba demasiado cerca del fuego.
  - Las patas se abren como dice la ficha: las dos de afuera se cruzan y la del medio va hacia el otro lado.
  - Cada pata entra 3 cm en la tierra. Una piedra de `rock_moss_set_01` (ya está bajada) traba una de ellas: es la precaución de la ficha («entierra o traba sus puntas»).
- **La copia del amarre trípode:** la de la ficha está cerrada, con los tres palos juntos, y abrir las patas es del motor (T21e).
  - Mientras tanto, la copia se dobla con las patas: cada punto de la cuerda sigue al palo que tiene más cerca, y entre dos palos se mezclan suave. Una prueba con numpy comprueba que no entra en los palos.
  - Si de cerca no se lee bien, lo digo al ver la página.
  - El trípode ya ata sin fallas en «El atado de los 33». Si su apretado cambia al integrarse, se rehace la copia, como las de los árboles.
  - Sigue abierto lo de T15 (`tasks/todo.md`): los ahorcados se ven como grapas sobre una banda plana. Se va a notar en la toma de cerca.
- **La olla:** la del comedor (`pot_enamel_01`, de 18 cm).
  - Lleva un asa de alambre nueva, enganchada en sus dos asas, como la del balde.
  - Cuelga de una cadena de acero (en código, eslabón por eslabón). La cadena baja de la horqueta de los palos, arriba del amarre, y lleva el gancho en S de los árboles.
  - Su fondo queda a unos 55 cm de la tierra, sobre las llamas.
  - Va sin la tapa, para que se vea subir el agua cuando se llena. La superficie del agua va en código, y la tapa queda apoyada en una piedra del aro.
- **La leña y el fuego** son lo nuevo:
  - **La leña cruzada** en el medio del aro: cinco o seis pedazos partidos y ramas, con la corteza `bark_brown_02` y lo partido de `Wood096` (las dos ya están). Las puntas van quemadas: negras, con grietas que brillan.
  - **Las brasas:** pedacitos con un brillo naranja que cambia con un ruido, sobre un disco de ceniza gris (en código).
  - **Las llamas:** tarjetas que miran a la cámara, con un ruido que sube y cambia con el tiempo. En la página es un instante quieto.
  - **La luz del fuego:** una luz naranja junto a las llamas, que parpadea con el mismo ruido.
  - **El humo:** tarjetas tenues que suben. Si de día no convence, va sin humo.
- **Alrededor:**
  - Tres troncos para sentarse, a 2 m del centro: la función `tronco` de la leña, de 30 cm y 1,2 m, con la corteza `bark_brown_02`.
  - El balde de la cocina, con agua, junto a un tronco: en un campamento, el agua va junto al fuego.
  - Una pila chica de leña, sin lona: la `pila` de la leña, más chica.

**De día o de noche.** Recomiendo de día, con el mismo cielo y el mismo sol de los demás lugares. De día el fuego se ve menos, pero el amarre y la olla se leen mejor, y la escena del motor necesita ver las patas. El sonido que eligió Gabriel es «Otra fogata, de noche». Si quiere también la imagen de noche, es otra luz (el cielo, el sol y la exposición) y más trabajo. Lo pregunto con la página.

**Las tomas (7).**
| Toma | Qué se ve |
|---|---|
| `lugares-fogon` | De lejos, desde detrás de un tronco: el aro, el trípode con la olla, los troncos y el balde. Es donde termina la escena |
| `lugares-fogon-amarre` | El amarre de cerca, con la horqueta y la cadena arriba y las patas que se abren abajo. Así empieza la escena |
| `lugares-fogon-olla` | La olla colgada sobre el fuego: la cadena, el gancho y el asa de alambre |
| `lugares-fogon-fuego` | De cerca y desde abajo: las llamas, las brasas y la leña quemada |
| `lugares-fogon-pata` | Una pata en la tierra, afuera de las piedras, con la piedra que la traba |
| `lugares-fogon-troncos` | Los troncos para sentarse y el balde de agua |
| `lugares-fogon-sentado` | Desde un tronco, a la altura de alguien sentado, hacia el fuego y la olla |

**Lo que mueve el motor (T21e), no es mío:**
- abrir las patas desde la copia cerrada (las vueltas se tuercen con los palos);
- la olla que se llena y tira hacia abajo;
- las patas que empujan hacia afuera en la tierra (el roce de la tierra, que T21e todavía no decidió);
- el amarre flojo que resbala y el apretado que no deja abrir.

Lo demás que se mueve (las llamas, el humo y la luz) es una onda en el tiempo, sin física, y va aquí.

**Lo que hay que bajar: una sola cosa.**

| Nombre | Fuente | Licencia | Tamaño |
|---|---|---|---|
| `stone_fire_pit` («Stone Fire Pit», de Sebastian Platen) | Poly Haven, https://polyhaven.com/a/stone_fire_pit | CC0 1.0 | 9,62 MB (9 617 101 bytes) en 2K |

- El tamaño cuenta el glTF con su malla y sus tres mapas (el color, las normales y el ARM). Son 3887 polígonos, y mide 1,45 × 1,43 × 0,39 m.
- Lo demás ya está bajado: `rock_moss_set_01`, `bark_brown_02`, `Wood096` y `pot_enamel_01`.
- **La otra opción, sin descarga:** un aro con los seis peñascos de `rock_moss_set_01`. Tienen musgo, que no va junto al fuego, y como son solo seis formas, se repiten. No la recomiendo.
- Nada de Megascans.

**El orden del trabajo.**
1. Primero va lo que no necesita la descarga, con sus pruebas sin Blender: el trípode y su copia, la olla con su asa y la cadena, los troncos, el balde, la leña y el fuego.
2. El fogón de piedras entra cuando Gabriel diga que sí. Si dice que no, el aro va con los peñascos.

**Cuánto lleva:** un día de sesión, como el 3 dic; quizá día y medio, porque el fuego es nuevo y en EEVEE hay que probarlo varias veces. La tarjeta solo hace falta unos minutos, con la ventana de la gestora, para la página de prueba.

### El fogón, en código (7 dic)

La gestora pidió seguir con lo que no necesita la descarga, con sus pruebas sin Blender; el aro de piedras (`stone_fire_pit`) espera la respuesta de Gabriel. `prueba-lugares fogon` arma el lugar: 7 tomas. Todavía no lo dibujé: el código de Blender está escrito, pero sin la ventana de la tarjeta no está probado.

**El trípode** (`patas_del_tripode`): tres palos de 4 cm y 2 m; el amarre, a 1,55 m; cada pie, a 90 cm del centro (afuera del aro), entra 3 cm en la tierra, y cada pata se inclina 30°. Se abren como dice la ficha: las dos de afuera se cruzan 12 cm bajo el amarre y la del medio va hacia el otro lado. La cara de la ficha mira hacia el sol del lugar.
- **Para que las patas no entren una en otra,** cada una se corre en el amarre (`TRIPODE_CORRE`): la de delante, 4 d hacia la cara; la del medio, 2,25 d hacia atrás, y la de atrás, 1,75. Lo busqué con numpy: es lo menos que las deja a 5,2 d o más entre ejes (se tocan sin entrar). Con las de afuera corridas hacia lados contrarios, la del medio pasaba por donde baja la de atrás.

**La copia del amarre trípode, provisional hasta T21e** (`tripode_abierto`). La de la ficha está cerrada, con los tres palos en fila.
- **Doblarla no alcanzó:** cada punto seguía a los palos según lo cerca que estaba de cada uno, y las vueltas entre la pata de delante y la del medio se estiraban hasta cinco veces, porque ahí las patas se separan 6 d; la cuerda se metía en sí misma. Vista con numpy, parecía una red rota.
- **Ahora, doblada y relajada en las patas** con las piezas de la relajación de las fichas (`nudos/libre.py`): el largo de cada tramo, los choques de la cuerda consigo misma y la curva mínima, y la cuerda fuera de las patas; sus puntas son chicotes y van sueltas. 4000 vueltas, unos 15 s. Con el apretado de verdad: la cuerda no se mete en sí misma (0,90 d entre tramos, de 1,0), ningún tramo se estira más de 23 % (toda la cuerda, 5 %), no entra en las patas y apenas toca la cadena (el chicote de abajo se apoya).
- **Lo que no sé todavía es cómo se lee de cerca:** las vueltas quedan torcidas alrededor del cruce, como en uno de verdad abierto, pero es una aproximación. Lo veo con Blender.

**La olla colgada** (`cadena_del_tripode`):
- **Un lazo de cadena alrededor de las tres patas,** 1 d bajo el cruce de las dos de afuera, donde las patas se abren hacia abajo y no lo dejan bajar. De su eslabón de más adelante baja la cadena, derecha, 27 eslabones; pasa a 2 mm de la pata de delante.
- **Los eslabones** (`CADENA`: 22 × 12 mm por dentro, alambre de 3,5 mm) se enganchan tocándose, cada uno de canto al anterior. En el lazo van de junta a junta, girando sobre el alambre del anterior, e inclinados 45°: en las vueltas cerradas alrededor de las patas se meten 1,1 mm uno en otro (acostados y parados, 1,7).
- **El gancho en S de los árboles** pasa por el último eslabón; por su curva de abajo, el asa de alambre nueva de la olla, que da una vuelta a la barra de cada asa de la olla (las medí en su malla: tienen un hueco) y sube en arco.
- **La olla del comedor, sin la tapa** (es otra pieza del modelo): su fondo, a unos 55 cm, 25 d sobre lo más alto de las llamas. La tapa queda en la tierra, junto al balde.

**El fuego, en estrella:** siete pedazos de leña de 5 a 7 cm con la corteza de la leña, la punta de afuera en la tierra y la de adentro sobre las brasas, quemada (negra, con el carbón en cuadros, y en la punta, las grietas que brillan); 60 brasas sobre un disco de ceniza; siete llamas en tarjetas que se cruzan en el centro, con la forma de una gota torcida por un ruido (naranja en la orilla, amarilla en el centro), y una luz naranja. Sin humo por ahora.

**Alrededor:** tres troncos para sentarse de 30 y 32 cm, a 2 m (`tronco`, el de la leña); el balde de la cocina, con agua; una pila chica de leña sin lona (`pila`), y una piedra de `rock_moss_set_01` que traba la pata de delante por fuera (la precaución de la ficha).

**Las tomas:** de lejos; el amarre de cerca, con el lazo; la olla sobre el fuego; el fuego; la pata con su piedra; un tronco con el balde y la tapa; y lo que ve alguien sentado en un tronco. Ninguna mira más arriba de 17° en la pared del tazón.

**Las pruebas sin Blender** (`tests/test_lugares.py`, cinco nuevas): el trípode abierto como dice la ficha (las patas sin entrar una en otra, la matriz de cada palo de la ficha a su pata); la cadena (el lazo rodea las tres patas, los eslabones se enganchan, el gancho y el asa) y la olla; la copia en las patas abiertas, con un amarre de mentira; el fuego y lo de alrededor; y lo de las escenas, sin tocar las tablas. Pasan las 50 sin Blender.

**Lo que falta.**
- **Dibujarlo con la ventana de la tarjeta:** ver la copia de cerca, las llamas, las brasas y la luz de día, y ajustar sus fuerzas (las puse a ojo).
- **El aro de piedras,** cuando Gabriel diga que sí a `stone_fire_pit`; con él, la tapa iría en una piedra del aro. Si dice que no, el aro va con los peñascos. *(Hecho; abajo.)*
- **El motor (T21e):** abrir las patas desde la copia cerrada, la olla que se llena, las patas que empujan en la tierra y los dos amarres que fallan.

### El fogón, con el aro y dibujado (7 dic)

Gabriel aprobó `stone_fire_pit` («Sí, bájalo»): bajé el glTF en 2K con sus tres mapas, 9,62 MB, cada archivo con su tamaño y su md5 iguales a los de Poly Haven; va fuera de git, en `recursos/modelos/stone_fire_pit/`, y anotado en `config/recursos.yaml` (Sebastian Platen, CC0). La gestora me dio la ventana de la tarjeta y la solté a las 05:15.

**El aro** (`ARO_FOGON`), medido en su malla: es un hoyo de 19 cm con un borde de piedras que suben hasta 24 d sobre la tierra, de 1,45 m. La tierra del lugar es plana, así que el hoyo queda bajo ella y el fuego va en la tierra, dentro del aro. Lo de adentro de las piedras, a la altura de la tierra, está a 60–72 d del centro: la leña llega hasta 56 (prueba nueva: la leña cabe en `ARO_ADENTRO`, y el aro, centrado en el fuego). Las patas, a 90 cm, quedan afuera. La tapa sigue en la tierra junto al balde: en una piedra habría que medir dónde se apoya.

**Dibujado** (`prueba-lugares fogon`, 7 tomas, unos 40 s de Blender). El trípode, la cadena, la olla y el aro se ven bien de lejos. Lo que arreglé al verlo:
- **Blender no arrancaba:** el brillo de las brasas enchufaba un color como si fuera un nodo.
- **La leña no se quemaba a la vista:** la quemadura empezaba muy cerca de la punta, y esa punta queda tapada por las llamas. Ahora va con un atributo en cada vértice (`quema`, de 0 afuera a 1 adentro) y empieza a un tercio del pedazo. Lo comprobé con un pedazo solo en Cycles, en el procesador.
- **Las llamas salían blancas** (fuerza 14). Ahora tienen fuerza 2,5 y salen naranjas, más anchas abajo. La luz del fuego, de 6000 W a 3000.
- **Las brasas parecían redes:** las grietas eran anchas y todas brillaban. Ahora son más finas y brillan donde dice un ruido, con fuerza 3.
- **La ceniza era un disco gris claro de 28 d.** Ahora es de 46 d, más oscura y con la orilla despareja, para que adentro del aro no se vea el pasto de la foto.

**Lo que todavía se ve mal o no está probado.**
- Las llamas de cerca parecen velas: tarjetas finas y quietas.
- La ceniza es un disco plano.
- El lazo de cadena, en el amarre de cerca, se lee como un resorte donde rodea la pata de atrás.
- La olla es el modelo de peltre con su dibujo de llamas, el del comedor.
- En la toma de los troncos no se ve la tapa.
- La copia del amarre se lee como un amarre trípode de cerca: las vueltas, el lazo y los chicotes. Sigue siendo provisional hasta T21e.

**Las pruebas:** las 50 sin Blender y las 2 con Blender pasan.

### El fogón, los cambios de Gabriel (7 dic)

Gabriel vio la página (b63fe28 y d51be7c) y pidió cambios («Pedir cambios», docs/decisiones.md, 59d0fe4): el fuego, la olla, la pila de leña y el lazo de cadena. Se quedan la toma de lejos, el aro, el amarre (provisional hasta T21e) y la piedra de la pata. Sin descargas nuevas: todo es código y lo que ya estaba aprobado. Dibujé con la tarjeta (EEVEE, 32 muestras, como la página), unos 35 s por vuelta.

**El fuego** (`render/blender/lugares.py`):
- **Las llamas:** cinco tarjetas que miran a la cámara de cada toma (un `LOCKED_TRACK` a la cámara `camara`, girando solo alrededor de z; se hace en `_camara` si todavía no está). Cada una lleva un campo de ruido: abajo, una masa de fuego ancha; hacia arriba, lo del medio pesa menos y solo quedan las lenguas más fuertes, que se sueltan. El color, de rojo oscuro en la orilla y en las puntas a amarillo abajo en el medio (`LLAMA`, sin blanco), y la fuerza, de 0,8 a 2,8. La página es EEVEE: un volumen saldría borroso en su rejilla, y por eso van tarjetas.
- **La leña carbonizada:** de un quinto a dos quintos del pedazo, la corteza se tuesta, café muy oscura. Desde ahí, es carbón negro en cuadros desparejos (piel de lagarto), con manchas de ceniza blanca hacia la punta y poco brillo. Sus grietas brillan rojas solo en la punta. Y la punta se adelgaza hasta 42 % y queda despareja, comida por el fuego. En la primera vuelta el carbón brillaba como piel de culebra, y las grietas, como una red dorada.
- **Las brasas:** terrones abollados (`_terron`, la abolladura sigue la dirección de cada vértice), que brillan por manchas, de rojo apagado a naranja, sin red de grietas, con su costra y ceniza gris. En la primera vuelta salían rosadas: la ceniza gris debajo del naranja.
- **La ceniza:** un montón de 28 d de radio y 4 cm de alto, con grumos, motas de carbón y 90 carboncitos apagados, unos alargados. Alrededor, la tierra quemada hasta 1,8 veces ese radio, de grano grueso y con piedritas. Su orilla se hunde en parches, para que no se vea un borde. En el medio brilla apenas por los huecos. Las brasas se apoyan en el montón. La de 46 d, clara y plana, se leía como un disco; con la tierra quemada pareja, como una lona.

**La olla:** el mismo modelo (`pot_enamel_01`, solo aquí), con un material propio: aluminio gris mate y hollín negro, sin brillo, que sube desde el fondo en chorreones, con humo en manchas más arriba y un tono bronce entre el hollín y el metal. Por dentro va limpia. Lo de afuera lo da la normal: si mira lejos del eje o hacia abajo, es afuera. Con solo el eje, el fondo redondo salía mitad gris. La tapa lleva hollín solo en su orilla. El comedor no cambia.

**La pila de leña** (`nudos/lugares.py`, `malla_lena_suelta`; la pila con `suelta=True`): mitades, tercios, cuartos y sextos de troncos de 12 a 24 cm. Cada sección tiene la corteza apenas despareja, lo partido en zigzag y combado y la punta de la cuña quebrada. A lo largo, cada pedazo se tuerce un poco y lo partido se ondula en fibras (0,6 d). Las testas van un poco sesgadas, y cada pedazo tiene su largo. Se acuestan de a uno, en hileras, sobre uno de los lados de su casco (los largos, más seguido), en lo más alto de lo que tienen debajo. Cada pedazo lleva su `azar`: el tono de la corteza, de las testas (unas grises de sol) y de lo partido, que ya está seco, más oscuro y fibroso (`material_partida_vieja`). La uv empieza en otro lugar en cada uno. La pila de la leña, bajo su lona, no cambia.

**El lazo de cadena** (`eslabones`, con `curva`): en lo derecho, los eslabones van acostados y parados, como los que cuelgan. Solo en las vueltas cerradas alrededor de las patas se inclinan hasta 35°, según lo que dobla la cadena en cada junta (de 10 a 22°). Así se meten 1,3 mm, como mucho, en lo que no se ve. Antes iban todos a 45°, uno para cada lado, y de lado se veían en zigzag, como un resorte. Lo de la ficha que pidió Gabriel lo leí así: que se lea como una cadena de eslabones, como la que cuelga.

**Lo que todavía se ve mal o no está probado.**
- Las llamas son tarjetas: desde muy arriba se vería su orilla de abajo (la tapan la leña y las brasas en las siete tomas).
- El lado del lazo que se va hacia atrás, visto de frente, todavía se amontona un poco.
- La pila, en la toma de la olla, queda fuera de foco.
- La tapa no sale en la toma de los troncos (ya estaba así).

**Las pruebas:** dos nuevas: la pila suelta (en su caja, pedazos distintos y cerrados hacia afuera, sin meterse unos en otros, lo partido ondulado) y, en la de la cadena, los eslabones acostados y parados en lo derecho. Pasan las 51 sin Blender y las 2 con Blender.

### El fogón, el suelo y el fuego con volumen (7 dic)

Gabriel vio d4a701c: «El fogon con el suelo arreglado y el fuego se ve como un .png puesto, me gustaría que se viera más realista y un poco más grande» (docs/decisiones.md, 6d63efa). La olla, la pila y la cadena quedaron aprobadas. Sin descargas nuevas.

**El suelo:** la tierra quemada llega bajo las piedras del aro (`TIERRA_QUEMADA`, 80 d, con la orilla en parches de 74 a 86). Así, adentro no queda pasto ni musgo de la foto de la tierra. Es oscura y de grano grueso, con piedritas, ceniza suelta en manchas y los carboncitos; el montón de ceniza sigue en el medio.

**El fuego** (`_lengua` y `material_llama`): las tarjetas se reemplazan por lenguas de fuego en 3D, todas en una malla. Hay cinco grandes en el medio, juntas y apenas corridas, hasta 47 d (antes, 46 en una tarjeta; se ven más altas y anchas). Hay siete medianas que salen de las puntas de la leña (`puntas`, en el fuego) y se inclinan hacia el medio, y dieciséis chicas sobre las brasas. Cada lengua es un tubo que sube, se mece, se hincha cerca de la base y se afina hasta la punta, con la orilla abollada. El material la deja llena en el medio de lo que se ve y transparente donde la superficie se ve de canto, así que desde cualquier toma se lee redonda. Hacia la punta se apaga, un ruido que sube (distinto en cada lengua) la rompe, y el color es de lo caliente: amarillo abajo, rojo naranja en las puntas. Brilla poco: con más, el naranja se destiñe a durazno con el tono de la imagen. Encima, un humo leve: un volumen que se abre hacia arriba, se corre con el aire y se deshace en jirones. EEVEE dibuja volúmenes solo hasta `volumetric_end`, que aquí se sube a 3000 d. Hay una segunda luz, la de las brasas, baja (2500 W), y la del fuego sube a 5000 W. La toma del fuego mira 4 d más arriba, para que quepan las llamas.

**Lo que vi al dibujarlo:**
- Las lenguas casi opacas y con mucho brillo salían como una escultura de durazno.
- Con poca opacidad, el pasto de atrás las ensuciaba.
- Quedaron con 0,8 de opacidad en el medio, que baja hacia la punta.

**Lo que todavía se ve mal o no está probado.**
- El fuego es una masa con lenguas arriba. Desde arriba (la toma desde el tronco) se ve bien, pero no tiene chispas ni el temblor del aire caliente.
- El humo apenas se ve: una columna clara sobre el trípode, de lejos.
- La toma del fuego corta la punta de afuera del pedazo de leña de delante (miraba 4 d más abajo).

**Las pruebas:** pasan las 51 sin Blender y las 2 con Blender; la de la olla ahora pide que quede a 8 d o más sobre la llama más alta (antes, 20).

### El fogón, el fuego simulado (7 dic)

Gabriel vio el fogón de 4123174 y eligió «Simulación de fuego» (docs/decisiones.md, 0191a2a). La tierra quemada quedó bien. Las lenguas en 3D, de cerca, se veían como un cono naranja pálido y macizo. Sin descargas: Mantaflow viene con Blender.

**El cálculo** (`render/blender/fuego.py`, `lugares.hornear_fuego`, `python -m nudos fuego`): un Blender aparte arma la simulación de fuego y humo en metros, en un dominio de 64 × 64 × 90 cm centrado en el fuego (`FUEGO_SIM`). Arden las puntas de adentro de la leña (9 d de cada una, `FUEGO_QUEMA`) y un lecho de brasas chico (8 d de radio, `FUEGO_LECHO`), con un ruido que rompe la llama. La olla es un obstáculo, y el humo la rodea. Calcula 72 cuadros y guarda solo el último, un OpenVDB, en `NUDOS_FUEGO`, en una carpeta con la huella de `fuego.py` y de los datos. Si ya está, no lo vuelve a calcular. También deja `fuego.json`, con hasta dónde llegan la llama y el humo.

**Lo que se probó:**
- Con la quema de 0,75 la llama llegaba a 81 d y tocaba la olla.
- Con 2 o 3 se quedaba en 15 a 29 d, muy chata.
- Con 1,2 y la flotación (`beta`) en 0,8: a 48 llegaba a 43 d y a 96 a 44 d, afinándose parejo, pero a 160 subía a 52 d.
- Quedó en 1,5: a 160 llega a 36 d (29 cm), lejos de la olla (su fondo está a 68 d).

**El dibujo** (`render/blender/lugares.py`, `fuego` y `material_fuego`): un volumen con el OpenVDB, en metros (escala 125), con el centro de su primera celda en su lugar (`vdb_en` y la mitad de la celda). Lleva el humo gris (densidad 20 por la del cálculo) y el fuego que brilla con el color de lo que arde (`FUEGO`). Ese color va de rojo oscuro y transparente en las puntas a naranja y a claro en el centro. El brillo crece con lo que arde a la 1,5: así las orillas se apagan pronto y el lecho de brasas no se vuelve un halo. Se quitaron las lenguas, sus materiales y la caja del humo, y la ceniza, las brasas, la leña y las dos luces siguen como estaban. `preparar` pasa el fuego de mayor resolución que haya. `prueba-lugares`, si no hay ninguno, calcula el de prueba (48, unos 20 s) y avisa.

**Lo que vi al dibujarlo:**
- A 48, con brillo 40, la base era una mancha clara que tapaba la leña.
- Con brillo 14, el fuego quedaba como una neblina.
- A 96, con la quema en 1,2 y el brillo en 40 a la 1,5, se leen las lenguas naranjas, el centro claro, las puntas que se rompen y el humo que sube y rodea la olla.

**El cálculo final** (en la ventana de la gestora): a 160 tarda unos 3 min 20 s con el procesador entero. Deja un OpenVDB de 18 MB y ocupa cerca de 0,8 GB temporales mientras calcula, que se borran al terminar. Se hizo dos veces: con la quema en 1,2 llegó a 52 d, y con 1,5 a 36 d. La app virtualiza `%LOCALAPPDATA%`: queda en `…\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Local\nudos\fuego`, y Blender, que lanza la misma app, lo lee de ahí. A 160 se leen las lenguas con su forma; la toma de la olla muestra el humo que sube y la rodea, sin la llama, que queda tras las piedras.

**Lo que todavía se ve mal o no está probado:**
- Es un solo cuadro quieto: en el video el fuego no se mueve (habría que guardar más cuadros y leerlos en secuencia).
- La llama, de 36 d, es más baja que las lenguas de antes (47 d); entre 1,2 y 1,5 hay margen para subirla sin pasar de 47.
- En un clon nuevo, `prueba-lugares` calcula el de prueba (48): el de 160 hay que calcularlo con `python -m nudos fuego`.
- Los cálculos de prueba (48 y 96, unos 15 MB) y el primero de 160 (18 MB) quedaron en el caché; borrarlos se le pide a Gabriel.

### El fogón, con la llama más alta (7 dic)

Gabriel vio las tomas de 37947bf y eligió «Con la llama más alta» (docs/decisiones.md, 271fb7e). La quema baja de 1,5 a 1,35 (`FUEGO_SIM`); lo demás del fogón no cambia.

**El cálculo** (en la ventana de la gestora): a 160 tardó 3 min 8 s y dejó un OpenVDB de 18 MB. La llama llega a 47 d (38 cm), más de los 44 que se esperaban, pero no pasa del alto que tenía. Llega a 47 d incluso con el umbral más bajo (0,05), así que corta parejo. El fondo de la olla está a 68 d, así que quedan 20 d (16 cm) de aire entre la llama y la olla. El humo sube hasta 111 d.

**Lo que se ve:** en la toma del fuego, las lenguas suben más y la punta se afina y se rompe sobre el centro claro. En la toma de lejos y en la de los troncos, el fuego queda bajo la olla, y en la de la olla solo llega el humo.

**Lo que todavía se ve mal o no está probado:**
- Sigue siendo un solo cuadro quieto.
- Hay tres cálculos de 160 en el caché (el de 1,2, el de 1,5 y este), más los de prueba: unos 62 MB en total, de los que 44 son de cálculos viejos. Borrarlos se le pide a Gabriel.

### El almacén (7 dic)

Gabriel aprobó el fogón con la llama más alta (docs/decisiones.md, 98a3a78). La gestora pidió seguir con el almacén y después con el arroyo.

**Lo que hay** (`nudos/lugares.py`, `almacen`):
- **El perchero:** dos palos clavados, con la viga a 1,8 m delante de ellos, atada a cada uno con la copia del amarre cuadrado de la ficha, como los travesaños de la mesa.
- **Las adujas:** cinco ganchos en S en la viga (`gancho_en_s`, con curvas más grandes, para que la de arriba pase por encima del palo). De cada gancho cuelga una aduja de su color: blanca, azul, negra, ámbar y crema (`ADUJAS`). La del medio, la negra, es la de la escena (`ADUJA_FOCO`), y debajo de ella no hay nada, porque por ahí cae.
- **El toldo:** un toldo chico de lona verde olivo de 3 × 2 m, quieto (`malla_toldo`). Va en cuatro palos de 4 cm que lo atraviesan en sus esquinas, como los de la tienda, a 2,32 m adelante y 2,16 atrás, para que el agua caiga atrás. Cada orilla cuelga 5 cm en medio, y el centro, el doble. Se ve desde abajo, a la sombra, así que su tela deja pasar más luz que la de la tienda (`TOLDO_TRASLUZ`).
- **A los lados:** a la izquierda, el balde y el saco; a la derecha, la caja de madera con el farol y el hacha en la tapa, y el bidón (más abajo, «La caja del almacén»).
- **La luz:** la toma de referencia mira desde adelante a la derecha. Así el sol (atrás a la izquierda de esa toma) da en el frente del perchero, donde cuelgan las adujas.

**Un cambio respecto del diseño (T22c, 28 nov):** el diseño pedía palos de 8 cm y la viga de 6. Van de 4 cm, el palo de la ficha del amarre cuadrado: así la viga se ata con la copia de ese amarre. Con 8 y 6 cm no hay amarre del libro que calce, y uno inventado sería un nudo mal hecho a la vista. Lo tiene que ver Gabriel.

**La aduja colgada** (`aduja_colgada`). El adujado no tiene forma apretada con el motor: su plantilla lo deja suelto (`APRETAR = False`). Por eso se cuelga el último paso de su ficha (`aduja_de_la_ficha`), que es una aduja acostada en la mesa, con un ojo en cada punta.
- Se cuelga por el ojo de +x. La parte de arriba de ese ojo se junta sobre el seno de adentro, alrededor de su centro (`ojo_de_arriba`), hasta 55° desde lo más alto, y vuelve a como estaba en la ficha a 120°. Los senos quedan uno junto al otro a lo largo del alambre, 1,2 d cada uno (`ADUJA_CAPA`), según de qué seno es cada punto a lo largo de la cuerda.
- El chicote, que en la ficha sale de lado, cae por delante de la aduja (`chicote_que_cae`) sin cambiar su largo.
- La aduja cuelga con su centro debajo del gancho. Su matriz es solo un giro.
- Las pruebas comprueban tres cosas: nada queda por encima del alambre, la cuerda no se atraviesa a sí misma (a menos de 0,9 d) y ninguna aduja toca a la de al lado.

**Lo que se probó:**
- Primero junté solo un tramo de cada seno alrededor de lo más alto. Los senos de afuera salían como orejas por encima del gancho.
- Después los junté hacia el de adentro según su distancia al centro. Como los senos no son círculos, la cuerda se atravesaba (0,38 d).
- Con la capa según el seno de cada punto, no se atraviesa. Desde 55° hasta 120°, cada seno baja en forma de gota desde el gancho.

**Lo que vi al dibujarlo** (en la ventana de la gestora, unos 40 s por corrida):
- El toldo, oscuro y a la vista desde abajo, tapaba media toma del perchero. Lo subí 15 d, la toma del perchero se cerró a 24°, y la lona quedó más clara y con más luz que pasa.
- El chicote salía de lado, tieso. Ahora cae.

**Lo que todavía se ve mal o no está probado:**
- **Las cajas:** resuelto más abajo, en «La caja del almacén».
- **El seno que abraza la aduja** se ve como un marco plano a los lados de las vueltas. Es la forma de la ficha, acostada. Resuelto más abajo, en «Las adujas en manojo y las cuerdas nuevas».
- **El toldo** es una superficie lisa, sin arrugas, y sus palos se sostienen solos, sin vientos.

### La caja del almacén (7 dic)

Gabriel eligió la caja «Wooden Crate 01» (docs/decisiones.md, e956780: «La 01, sin letras»). La gestora pidió bajarla y ponerla en el almacén con las herramientas que ya había: el hacha, el bidón y el farol.

**La descarga:** el glTF en 2K con su malla y sus tres mapas, cinco archivos que suman 8 285 970 bytes. Se bajaron a una carpeta vacía, y el tamaño y el md5 de cada uno coinciden con los que da Poly Haven. Están en `recursos/modelos/wooden_crate_01/`, fuera de git, y en `config/recursos.yaml` con su md5 y su sha256. `nudos/recursos.py` comprueba los cinco.

**La caja, medida en su malla** (`CAJAS[CAJA]`): 82 × 41 × 34 cm con las asas de cuerda. Su origen está en el centro del fondo, 1 d sobre los pies (`CAJA_PIE`). La tapa es plana a 41,1 d (`CAJA_TAPA`), salvo la grapa del pestillo, en su orilla de adelante (`CAJA_GRAPA`).

**Dónde va** (`caja_con_herramientas`):
- Atrás a la derecha, bajo el toldo, de costado y con el pestillo hacia la toma de lejos.
- Queda fuera de la franja de los ganchos, porque por ahí cae y se desenrolla la aduja de la escena (`CAJA_EN`).
- En la tapa, el farol parado y el hacha acostada de plano, con el filo hacia el pestillo.
- Para acostar el hacha, `modelo` lleva un giro más alrededor de su y (`vuelca`), que también usa `render/blender/lugares.py`. Ese giro solo entra en los datos si no es cero: los demás lugares no cambian.

**El bidón:** estaba donde ahora va la caja. Pasó adelante, hacia la esquina del toldo (`BIDON_ALMACEN`).

**La toma nueva** (`lugares-almacen-caja`): la caja de cerca, desde su frente.

**Lo que vi al dibujarlo** (en la ventana de la gestora, unos 45 s por corrida):
- En la primera toma de cerca, el bidón ocupaba la esquina con sus letras a la vista, y Gabriel eligió la caja «sin letras». Moví el bidón y la cámara: ahora en esa toma solo están la caja, el farol y el hacha.

**Las pruebas:** una nueva comprueba tres cosas:
- La caja está en la tierra, bajo el toldo y lejos de los palos, del bidón y de los ganchos.
- El farol y el hacha quedan dentro de la tapa, sin tocarse y lejos de la grapa.
- El hacha se apoya de plano por la cara de su hoja.

La del registro suma la caja.

### Las adujas en manojo y las cuerdas nuevas (8 dic)

Gabriel pidió, sobre el seno que abraza cada aduja, que se vean como en una imagen suya de referencia, y más tipos de cuerdas en el almacén: de cabuya y otras (docs/decisiones.md, 0fe30d8). La imagen está fuera de git, en `entradas/referencias/`. En ella, las vueltas aprietan la aduja por la mitad, y a cada lado los senos van juntos, cuerda contra cuerda, no abiertos como una pera. Arriba, el seno se cierra sobre las vueltas. La gestora pidió no tocar `specs/adujado.yaml` sin avisar, y no hizo falta: el cambio va solo en la copia del almacén.

**El manojo** (`aduja_en_manojo`):
- Los senos de cada ojo se angostan. El seno de adentro tiene un medio alto de 4,5 y 5,5 d en la ficha, y en el manojo pasa a 2,4 y 3,2 (`ADUJA_ALTO`), sin que se cierre el hueco por donde pasa el seno.
- Cada punto de la vuelta de un seno toma su posición en la forma de la plantilla (`_forma_de_la_plantilla`) y pasa a la misma posición en una forma más angosta, con las cuerdas a 1,05 d una de otra. En los costados, cada cuerda solo se acerca a las otras, sin moverse a lo largo. La forma nueva entera va solo cerca de las puntas (`ADUJA_PUNTAS`).
- El resto de la cuerda sigue a los costados, y el hueco del ojo conserva su centro.
- En las puntas de abajo, el extremo y los senos que pasan encima de él suben lo que hace falta para seguir encima.
- El seno que abraza la aduja se aprieta contra las vueltas (`_apretado_contra_las_vueltas`, `ADUJA_APRIETA`), y lo que sobra en sus esquinas se mete (`ADUJA_LAZO`).
- **Lo que se comprobó:** los 93 cruces de la ficha siguen, cada uno con lo mismo encima y debajo. Ninguna cuerda queda a menos de 0,907 d de otra, ni acostada ni colgada. La cuerda queda 20 % más corta (459 d en vez de 575), algo que no se ve.

**La aduja colgada:**
- Los senos se apoyan en la curva de abajo del gancho: el de adentro en el medio, y los de más afuera a un lado y al otro, cada vez más arriba en la curva. Al medirlo vi que antes los senos de afuera entraban 0,6 d en el alambre.
- Van a 1,05 d uno de otro (`ADUJA_CAPA`; antes, 1,2).
- Al juntarse pasan por un arco, así que a medio camino no se acercan más que en las puntas.
- `cimas` pide ahora que lo más alto de cada seno sea una vuelta de verdad. Con el manojo, el chicote recto quedaba más afuera que los senos y contaba como uno.

**Las cuerdas nuevas, con lo que ya había (sin descargas):**
- **Torcidas, de tres cabos** (`Estilo.cabos`, en `nudos/trenza.py`): los cabos van en hélice a lo largo de los hilos A.
- **Su relieve** es más hondo que el de la trenza (`TORCIDA_RELIEVE`, 0,16 d).
- **Su textura:** cada cabo con su tono, oscuro en el surco. Sus fibras lo cruzan casi a lo largo (`FIBRAS`). Con `pelusa`, lleva motas claras de fibra suelta.
- **El brillo** de cada estilo puede ser propio: la rugosidad, el brillo a lo largo del hilo y el sheen (`material_cuerda`, en `render/blender/aspecto.py`).
- **La cabuya** es mate, del color del henequén seco y con pelusa. **El mecate** es de polipropileno amarillo, liso y con un poco de brillo.

**Los siete ganchos** (`GANCHOS_X`, `ADUJAS`): de −x a +x van una blanca, una de cabuya gruesa (12 mm), una de mecate (10 mm), la negra de la escena en el medio, una azul, una de cabuya de 8 mm y una ámbar delgada (6 mm). La de la escena sigue debajo de su gancho, y debajo no hay nada. Cada aduja es la misma copia, agrandada o achicada por su matriz (`aduja_colgada`, `escala`). El gancho de una cuerda más gruesa que la de la ficha es más grande, en proporción, para que sus senos quepan en la curva.

**Lo que se probó:**
- Para saber qué punto es de la vuelta de un seno, el criterio de lo que sobra no sirvió: también es casi cero en las vueltas. Va por la altura.
- Cuando todos los puntos de la vuelta tomaban la forma nueva, la cuerda se corría a lo largo en los costados y chocaba con las patas del seno que abraza. Por eso, en los costados, cada cuerda solo se acerca.
- Con el hueco del ojo angostado parejo, lo que pasa cerca de su centro chocaba. Ahora el centro no se mueve.
- Al colgar, juntar los senos en línea recta los acercaba a 0,8 d a medio camino. Con el arco no pasa.
- Cerrar todo el hueco del seno que abraza, a 1,1 d, chocaba con la rampa de la cuerda de afuera (0,72 d). Solo se mete lo que sobra en las esquinas.

**Las pruebas:**
- Una nueva para el manojo: la misma cuerda, más angosta, sin choques y con los mismos cruces.
- La de las adujas colgadas ahora toma en cuenta el grueso de cada una. Comprueba que cada aduja se apoya en el alambre sin entrar, que su gancho tiene la medida que le toca y que la del medio es la de la escena.
- Una para las torcidas, en `tests/test_aspecto.py`: el relieve se repite como el mosaico, tiene tres cabos y la malla lleva el surco hondo. Las trenzadas no cambian.
- Pasan las 58 de `tests/test_lugares.py` sin Blender, y las 34 de `test_aspecto.py` y `test_blender.py` sin Blender.

**La toma nueva** (`lugares-almacen-cabuya`): la cabuya gruesa de cerca, con el mecate a la derecha.

**El dibujo** (en la ventana de la gestora): las mallas tardaron 13 s, la tierra y la utilería 31 s y las siete tomas unos 3 s cada una. Blender, en 59 s; la página entera, en 1 min 16 s.
- Las torcidas se leen como tales: los tres cabos en hélice, el surco oscuro entre uno y otro. La cabuya se ve mate y el mecate amarillo, con algo de brillo.
- Los senos van juntos, cuerda contra cuerda, a los costados y arriba sobre el gancho.
- Las adujas de distinto grueso se distinguen bien en la toma del perchero.

**Las pruebas con Blender** (en la misma ventana): pasan las 12 de `test_aspecto.py` y `test_blender.py` (44 s) y las 2 de `test_lugares.py` (8 min 25 s).

**Lo que todavía se ve mal:**
- **Las orejas.** Justo encima de las vueltas, el seno que abraza la aduja sale a cada lado unas dos cuerdas más allá del manojo, como una oreja abierta. En la imagen de Gabriel, ese seno se aprieta alrededor del manojo. En la ficha, acostada en la mesa, ese seno pasa por encima de todos los senos pegado a las vueltas (x = 1,6), y por debajo de los de cada lado del ojo 6 d más allá (x = 7,5). Las dos pasadas se unen por fuera de cada lado, y esa vuelta es la oreja. Para cerrarlo habría que llevar, en la copia, cada pasada de debajo justo detrás de la de encima, y apretar contra el manojo la vuelta de cada lado.
- **La pelusa** de la cabuya casi no se ve de lejos.

### Las orejas cerradas y la cabuya áspera (8 dic)

Gabriel pidió cambios a las adujas y a la cabuya (docs/decisiones.md, 3c35eab, «Las adujas y la cabuya, a cambiar»). Primero, cerrar las orejas como se propuso: cada pasada de debajo va justo detrás de la de encima, y la vuelta queda apretada contra el manojo, solo en la copia del almacén, con los mismos cruces y sin choques. Segundo, que la cabuya se vea de fibra natural: áspera, con los cabos marcados, sin brillo y con más pelusa, también desde la toma del perchero. El mecate queda como estaba.

**Cómo es ese seno en la plantilla** (`_lazo`, en `nudos/plantillas/adujado.py`):
1. Desde el hueco del ojo, gira y pasa bajo los senos de un lado, en x = xd + GIRO.
2. Rodea ese lado por fuera, a LAZO_CURVA del seno de afuera: esa es la oreja.
3. Pasa por encima de todos los senos, junto a las vueltas.
4. Rodea el otro lado por fuera y pasa bajo sus senos de vuelta al hueco.
5. Gira hacia el chicote.

Acostada en la mesa, la aduja tiene las dos pasadas a 6 d una de otra a lo largo, y cada vuelta del costado queda abierta. En la copia colgada, lo de debajo de la ficha queda hacia la cámara.

**El seno cerrado** (`_seno_cerrado`, al final de `aduja_en_manojo`):
- Los tramos salen de la ficha: dónde llega al hueco, las dos pasadas de debajo, la de encima y dónde sigue hacia el chicote.
- La pasada de encima no cambia.
- Desde las vueltas, la cuerda sube por el medio del hueco, sin acercarse a los senos de adentro a menos de 0,95 d (`ADUJA_LIBRE`). Donde el hueco ya es ancho, baja a una cuerda por debajo de los senos y gira (radio 0,9 d) hacia el borde (`ADUJA_CIERRA`).
- Va por debajo de los senos de ese lado hasta el borde, una cuerda más allá de la pasada de encima. Ahí rodea el seno de afuera, pegada a él, hasta la pasada de encima.
- Al otro lado, lo mismo al revés: rodea el seno de afuera, va por debajo hasta el medio y gira hacia el chicote. Su giro queda a una cuerda del primero.
- Vista de frente, la pasada de debajo es una V: sube de cada borde al hueco, por donde pasa al otro lado. No puede ir más abajo, porque el hueco se abre recién ahí.
- En la ficha, los senos subían una cuerda para pasar por encima de lo de debajo. Ahora bajan donde no se acercan a otra cuerda, y con lo que se aprieta la aduja a lo largo (`ADUJA_APRIETA`, ahora 0,6 en vez de 0,45) bajan todos.
- `ADUJA_LAZO` ya no hace falta, y se quitó: las esquinas que acercaba son las orejas que ahora se cierran.

**Lo que se comprobó:**
- Los 93 cruces siguen, cada uno con lo mismo encima y debajo.
- Ninguna cuerda queda a menos de 0,938 d de otra (antes, 0,907), ni acostada ni colgada.
- El seno que abraza ya no sale de los senos junto a las vueltas: en la ficha salía 2,3 d.

**Lo que se probó:**
- Con la cuerda que baja más pegada a las vueltas, rozaba los senos de adentro, donde el hueco todavía es angosto (0,85 d). Por eso baja por el medio y espera a que el hueco se abra.
- Con lo que se aprieta la aduja a lo largo en 0,45, los senos de adentro no podían bajar sin quedar a 0,89 d del de al lado. Con 0,6 bajan todos.
- Los dos giros del medio a menos de una cuerda uno del otro chocaban (0,33 d).

**La cabuya:**
- **Los cabos, más marcados:** su surco entra 0,28 d (`Estilo.surco`; el mecate sigue con TORCIDA_RELIEVE, 0,16). Lo alto de cada cabo sale lo mismo en las dos (TORCIDA_CIMA), para que no crezca contra las vueltas de al lado.
- **Las fibras, disparejas:** se tuercen con un ruido suave y unas se marcan más que otras. El surco oscuro es más ancho.
- **La pelusa:** mechones largos y claros a lo largo de la cuerda (`PELUSA`, un ruido que empalma en el mosaico), motas claras y alguna oscura. También se nota en el relieve fino.
- **Sin brillo:** rugosidad 0,97, nada de brillo a lo largo del hilo, reflejo 0,12 y sheen entero (la pelusa a contraluz). El relieve fino pesa 0,9. El estilo trae sus propios `filamentos` y `especular`, que usa `material_cuerda`.
- **El mecate** no cambia: lo nuevo de las fibras va según la pelusa, y la suya es 0,05.
- Todo con lo que ya había, sin descargas.

**Las pruebas:**
- La del manojo comprueba además que el seno que abraza no sale de los senos junto a las vueltas, cuando en la ficha sale más de dos cuerdas.
- La de las torcidas comprueba que la cabuya es áspera y mate, y que su surco es más hondo que el del mecate, con lo alto de los cabos igual en las dos.
- Pasan las 58 de `tests/test_lugares.py` y las 34 de `test_aspecto.py` y `test_blender.py`, todas sin Blender.

**El dibujo** (en la ventana de la gestora): las mallas tardaron 22 s, la tierra y la utilería 34 s y las siete tomas unos 3 s cada una. Blender, en 64 s; la página entera, en 1 min 30 s.
- Ya no hay orejas: de frente, lo de debajo sube en V de cada borde al hueco, y en cada borde la cuerda rodea el manojo pegada a él.
- La cabuya muestra los tres cabos con el surco hondo y en sombra, y se ve mate. De lejos, en la toma del perchero, se leen los cabos. La pelusa aclara y ensucia el tono de cerca, pero no hay fibras que salgan de la cuerda: eso sería otra geometría.

**Las pruebas con Blender** (en la misma ventana): pasan las 12 de `test_aspecto.py` y `test_blender.py` (41 s) y las 2 de `test_lugares.py` (8 min 34 s).

### El arroyo, en código (8 dic)

Gabriel aprobó el almacén (8 dic, «Sí, apruebo»). La gestora pidió seguir con el arroyo. La descarga de `river_small_rocks` se le pide a ella antes, y el código que no depende de esa descarga avanza mientras tanto. Todavía no se dibujó: faltan la descarga y la ventana de Blender.

**Lo que hay** (`nudos/lugares.py`, `arroyo`):
- **El cauce:** tiene 1,5 m de orilla a orilla en el puente y 40 cm de hondo (`CAUCE`). El lecho es plano hasta casi la mitad del ancho, y de ahí sube la barranca. Su medio serpentea con dos ondas (`CAUCE_VUELTAS`; de −600 a 600 d se aparta más de 60 d) y el ancho cambia a lo largo (`CAUCE_ANCHO`). El lecho y la orilla son un poco disparejos (`CAUCE_DISPAREJO`). Entre 650 y 850 d del centro se hace bajo y angosto, y se acaba (`CAUCE_FIN`).
- **La tierra:** `nudos/escenas.py` y `nudos/pasto.py` no cambian. En el lote va qué lugar tiene cauce, y `render/blender/lugares.py` (`con_cauce`) le suma a la tierra lo hondo del cauce (`hondo_del_cauce`). Lo que tapa el cauce va en tramos de 20 d (`tapado_del_cauce`), porque `nudos/pasto.py` quiere polígonos convexos. Ahí no hay relieve del campamento, ni pasto, ni hojas, ni matas. Tampoco hay nada de eso bajo el puente ni alrededor del balde.
- **El lecho** (`render/blender/lugares.py`, `lecho`): las fotos de `river_small_rocks` con su relieve, solo en el cauce. Es más oscuro y liso donde está mojado, y verdoso donde es hondo. Hay diez piedras de `rock_moss_set_01` (ya bajado, el de la leña): siete en el lecho y tres en las orillas.
- **El agua** (`malla_agua`, `material_agua_arroyo`): una cinta a 20 cm del lecho, de unos 1,1 m de ancho, a lo largo del cauce. Su borde queda debajo de la barranca. Las ondas avanzan a 20 cm/s con el cuadro del video. Es transparente y un poco turbia, y el reflejo cambia según el ángulo (Fresnel de 1,33). No tiene refracción: el video no traza rayos, y así se ve igual en la página de prueba y en el video. No da sombra.
- **El puente** (`puente`): un durmiente de 12 cm en cada orilla, en la tierra plana, y encima los dos palos de 10 cm y 3 m. El piso son 47 palitos de 3,5 a 4,6 cm, de través sobre los palos, con un hueco de 1 a 1,6 d entre uno y otro, hasta un poco más allá de cada durmiente. La baranda son cuatro palos clavados en las orillas, afuera del piso, con un pasamanos de cada lado a 1,08 m, atado a cada palo con la copia del amarre cuadrado.
- **El cordel del piso** (`amarre_de_piso`): uno de cabuya de 6 mm en cada palo, por fuera. Da dos vueltas al palo antes del primer palito. Después pasa por encima de cada palito, y entre uno y el siguiente baja por fuera, rodea el palo por debajo, sube por dentro y cruza por encima, por el hueco. Donde el palo se apoya en un durmiente no lo puede rodear, y pasa de un palito al otro. Al final da otras dos vueltas. Sube a cada palito cerca de lo alto del palo y baja de él más afuera, para que lo que baja y lo que sube no se toquen en el hueco. Luego se estira y se saca de los palos (`_fuera_de_palos`). Cada cordel mide unos 20 m.
- **El balde:** es el de la cocina, lleno, en la orilla de adelante, a la izquierda del puente. Está 1 d sobre la cuerda que le pasa por debajo, como el barril de la ficha. El asa cae solo 15°, casi parada, para que no se cruce con la eslinga (`balde`, `caida`).
- **La eslinga** (`eslinga_en_el_balde`): la copia apretada de la ficha va del barril al balde punto por punto. Cada punto conserva su lugar a lo largo del contorno (desde el centro del fondo), su ángulo y lo que sale hacia afuera. Desde 6 d de alto en el barril sube 18,85 d sin estirarse, y así el anillo queda cerca de la boca, debajo de las orejas del asa. Lo de más abajo se estira hasta el fondo del balde. El balde no tiene el escalón del barril, y las vueltas quedaban a 0,875 d: `despegar` las aparta.
- **Las piernas y el as de guía** (`pierna`, `_poner_eslinga`): las dos puntas suben desde el anillo, por donde suben en la ficha, hasta la copia apretada del as de guía, a 28 d del medio de la boca, hacia el pasamanos. Lo de afuera de su esfera (7,5 d) es su gaza, y esa gaza son las dos piernas. El firme sube flojo al pasamanos (`a_la_baranda`): cuelga 4 d, pasa por encima, baja por dentro y queda 70 d en el piso, sobre los palitos (`sobre_el_piso`). El chicote es corto.
- **Las tomas:** el arroyo de lejos, el balde, la eslinga de cerca, el piso del puente, la baranda y el agua. El sol va atrás a la izquierda de la de lejos, y las de cerca miran desde el lado del sol, desde la orilla.

**Lo que se comprobó** (con el último paso de cada ficha en vez de las copias apretadas, porque el motor no corrió):
- La eslinga no se atraviesa (0,974 d entre una cuerda y otra) ni entra en el balde.
- La cuerda que sube al puente queda a más de 0,45 d de todos los palos y los durmientes, y a 3,4 d del asa.
- Los cordeles del piso quedan afuera de los palitos, los palos y los durmientes, y no se tocan a sí mismos.
- El cauce baja solo donde lo tapa `tapado_del_cauce`, el agua queda dentro de sus orillas y el arroyo no cambia las tablas de `nudos/escenas.py` ni de `nudos/pasto.py`.
- Son nueve pruebas nuevas en `tests/test_lugares.py`, y tardan 18 s. `_fuera_de_palos` ahora mira solo los puntos cerca de cada palo, con el mismo resultado: cada cordel pasó de unos 7 s a 1 s.

**Lo que se probó:**
- Con el cordel bajando y subiendo a la misma x, se tocaba en el hueco. Por eso sube cerca de lo alto y baja más afuera.
- Antes de `despegar`, las vueltas de la eslinga en el balde quedaban a 0,875 d.
- La cuerda sobre el piso se doblaba en cada hueco. Ahora se apoya en los palitos y pasa recta sobre los huecos. Quedan dos dobleces de unos 25°: en el borde de la boca y en el del fondo.
- Con el balde a la derecha del puente, las tomas de cerca, del lado del sol, quedaban dentro del puente. Por eso pasó a la izquierda, a x = −100 d.
- Ahí, donde la cuerda se acuesta entraba en un palito. Ahora se acuesta por encima de ellos.

**Lo que faltaba:** la descarga y las copias del motor, más abajo, en «La descarga del lecho y las copias del motor». Faltan todavía el dibujo y las pruebas con Blender, en la ventana de la gestora.

### La descarga del lecho y las copias del motor (8 dic)

Gabriel aprobó la descarga (docs/decisiones.md, 24c95a1, «El lecho del arroyo»: «Sí, bájala»). La gestora dio el procesador para las dos copias apretadas.

**La descarga:**
- Son cuatro mapas de `river_small_rocks` en 2K y JPG (color, relieve, aspereza y altura), de Poly Haven, CC0. Suman 12 186 546 bytes.
- Se bajaron a una carpeta vacía. El tamaño y el md5 de cada uno coinciden con los de la API, y los cuatro empiezan como un JPG.
- Están en `recursos/texturas/river_small_rocks/` de A:, fuera de git, y anotados en `config/recursos.yaml` con su md5 y su sha256.
- Pasa la prueba del registro.

**Las copias del motor:**
- La eslinga de barril y el as de guía salieron en un segundo, del caché compartido de los modelos (`docs/entorno.md`, «El caché de los modelos»): otra sesión ya los había construido con el mismo código y la misma especificación. Quedan en `build/utileria/apretados/`.
- La eslinga mide 88,7 d, lo mismo que en la ficha, y no se atraviesa. No se vio nada raro por el error de su especificación del atado de diagnóstico del 6 dic (`tasks/t/atado-33.md`, punto 3), porque lo que va encima del barril se quita en el balde. Cuando se integre el atado de los 33, esa copia se rehace.

**Lo que mostraron:**
- La eslinga del motor tiene más cuerda que cruza de través la banda del barril que la de la ficha.
- Ahí la cuerda se quebraba hasta 45°: lo más cerca en el meridiano salta en el escalón de la banda, y el balde no lo tiene.
- Ahora, en el costado, cuentan la altura del punto y lo que está afuera del barril a esa altura, con las esquinas de la banda suavizadas media cuerda.
- También se quebraba donde termina lo que se estira (a 6 d en el barril). Ahora pasa de una cosa a la otra poco a poco, en 1 d a cada lado (`ESLINGA_ALTO`).
- Una hélice que sube de través por esa parte del barril llegaba con quiebres de 45° a 62°, y ahora llega con menos de 1°. Fuera de ese paso, la altura es la misma de antes.
- `despegar` saca la cuerda del balde aunque no haya nada que apartar.

**Lo que se midió con las copias del motor:**
- La eslinga en el balde queda a 0,981 d de sí misma y no entra en el balde. Lo que más se dobla son unos 25° cada 0,25 d, en el anillo; en el barril del motor ya dobla unos 21° ahí. En el borde del fondo dobla unos 22°.
- La cuerda entera queda a 0,966 d de sí misma: se acercan un tercio de milímetro en el anillo, al remuestrear.
- Se apoya en los palitos del piso sin entrar en ellos.
- Con el asa caída 15° hacia adelante, una pierna le pasaba por la punta y entraba 0,3 d en ella. Con la ficha quedaba a 3,4 d. Alejar el as de guía de la boca no lo arreglaba. Ahora el asa cae 15° hacia atrás, lejos de la cámara (`BALDE_ASA`), y la cuerda queda a 0,8 d de ella, junto a las orejas.

**Las pruebas:** hay una nueva, la de la hélice, que falla con lo de antes. Pasan las 67 de `tests/test_lugares.py` que no abren Blender, con la del registro, y después del cambio del asa, otra vez las 11 del arroyo y del registro.

### El arroyo dibujado (8 dic)

La gestora dio la tarjeta. La primera corrida mostró dos problemas, que se arreglaron antes de la segunda:
- **El balde, en el aire:** su eje estaba a 6,7 d de la orilla, y la barranca le pasaba por debajo del fondo, que tiene 13,4 d de radio. Ahora está en y = −145 d, con la boca a unos 8 d de la barranca (`BALDE_ARROYO`). La prueba del cauce comprueba que la tierra bajo su boca es plana.
- **Lo plateado de lejos:** no era el agua, sino la pared de enfrente, al sol. La foto del lecho, proyectada desde arriba, se estiraba en rayas en lo empinado. Ahora se proyecta en caja (`LECHO_CAJA`), y cada pared la toma de frente.

En la segunda corrida, las mallas tardaron 20 s, la tierra y la utilería 23 s y cada toma unos 3 s (la de lejos, 6,5 s). Blender tardó 46 s y la página entera 1 min 8 s.

**Lo que se ve:**
- **El puente:** los palitos con el cordel de cabuya que rodea el palo entre uno y otro. En la toma de la baranda se ve entero el amarre cuadrado, con el ballestrinque de abajo.
- **El balde:** la eslinga por debajo del fondo, el anillo cerca de la boca y las dos piernas que suben al as de guía. De ahí, la cuerda sube al pasamanos y baja al piso.
- **El agua:** es turbia, deja ver el lecho y las piedras, y tiene ondas.

**Lo que todavía se ve mal, para Gabriel:**
- **La pared de enfrente, al sol:** de lejos sigue muy clara, casi plateada, porque las piedritas de la foto son de un gris claro. Una barranca de verdad sería más de tierra. Se podría poner la foto solo abajo, en lo mojado, y tierra arriba.
- **La forma del cauce:** de lejos parece una zanja, angosta y pareja, con las paredes empinadas y rectas.
- **La pared junto al balde:** en la toma del agua todavía se ve corrida.

**Las pruebas con Blender** (en la misma ventana): pasan las 2 de `tests/test_lugares.py`, en 10 min 31 s.

### El arroyo, muy realista (8 dic)

Gabriel pidió el arroyo «muy realista» (decisión 6d5c4b0): un cauce disparejo y con curvas, orillas suaves de tierra con el pasto hasta el borde, las piedritas solo en lo mojado, piedras sueltas en el agua y en la orilla, y un agua que se lea como agua. El puente y el balde con la eslinga quedan como estaban. Después sumó plantas de orilla y peces (decisión dbc7cea).

**El cauce** (`nudos/lugares.py`):
- **Su forma:** el medio serpentea con tres ondas (`CAUCE_VUELTAS`) y, de −400 a 400 d, se aparta 116 d. Cada orilla tiene su propio ancho, de 85 a 134 d del medio (`ancho_del_cauce`, `CAUCE_ANCHO`), y junto al puente el cauce se angosta un 12 % (`CAUCE_PUENTE`). Las fases de las ondas se eligieron entre 1515 que servían: así los durmientes, los palos de la baranda y el balde quedan en la tierra plana, y el puente cruza el cauce con unos 14° de inclinación.
- **Las orillas:** bajan suaves (`perfil_de_la_orilla`). Sobre el agua tienen unos 23° en promedio y como mucho unos 48°, en el escalón junto al agua. El pasto llega hasta el 86 % del ancho (`CAUCE_PASTO`), y de ahí para adentro la orilla es de tierra. El agua tiene de 60 cm a 1 m de ancho y unos 20 cm de hondo, y el cauce de 1,3 a 2 m de borde a borde y 40 cm de hondo.
- **Las piedras** (`piedras_del_arroyo`): son 35 de `rock_moss_set_01`, en cuatro grupos (`PIEDRAS_ARROYO`): 16 en el agua, 10 en el borde del agua, medio hundidas, 5 en la orilla de tierra y 4 en el pasto. No se tocan entre ellas, quedan lejos del balde y de los durmientes, y las del pasto no tapan las tomas de cerca.

**Lo que se dibuja** (`render/blender/lugares.py`):
- **El lecho** (`lecho`): abajo, en lo mojado, las piedritas de `river_small_rocks`; arriba, la tierra con musgo de `brown_mud_leaves_01` (Gabriel la eligió el 8 dic). La línea entre las dos sube y baja con un ruido, de 1 a 5 d sobre el agua (`LECHO_HASTA`). Las dos fotos se proyectan en caja. Bajo el agua las piedritas no brillan con el sol (`LECHO_SECO`): el brillo es del agua.
- **Las hojas y las plantas** del pasto bajan con la orilla (`al_suelo_del_cauce`), sin tocar `render/blender/utileria.py`.
- **El agua** (`material_agua_arroyo`): lo turbio depende de lo que la vista anda por ella hasta el lecho. Cada vértice de la cinta lleva lo hondo del agua (`malla_agua`), y el shader lo divide por el coseno del rayo ya quebrado por el agua: 45 d de camino tapan el lecho en 1 − 1/e (`AGUA_ARROYO`). Así el agua es clara en la orilla, verdosa en el medio y más turbia mirada de lado. Antes lo turbio era un 4 % parejo, y en la primera corrida el agua no se veía: el cauce parecía una zanja seca con grava.

**Las dos corridas** (la tarjeta de la gestora, hasta dos de `prueba-lugares arroyo`):
- **La primera** (Blender en 449 s): el cauce y las orillas se leían bien, pero el agua no se veía, y las piedritas mojadas brillaban como grava plateada.
- **La segunda** (Blender en 425 s; cada toma, de 56 a 81 s), con lo turbio según el camino de la vista y el lecho sin brillo bajo el agua: el agua se lee como agua. De lejos refleja el cielo, es verdosa en el medio y deja ver las piedritas en el borde. En la toma del agua refleja el puente y el cielo, y las piedras se hunden en ella con su reflejo.

**Lo que todavía se ve mal, para Gabriel:**
- **El borde del pasto en la orilla de adelante** es casi recto: los tramos de lo que tapa el cauce son de 20 d. Las plantas de la orilla lo van a romper.

**El pez de prueba** (`malla_pez`, `peces_del_arroyo`, `malla_peces`; `material_pez` en `render/blender/lugares.py`): una sardina de los arroyos (Astyanax aeneus) de 5 a 7 cm, de numpy. Tiene el cuerpo alto y aplastado de lado (`PEZ_CUERPO`), la cola en horquilla (`PEZ_COLA`), la dorsal y la anal delgadas (`PEZ_ALETAS`), el ojo negro, la mancha negra de la cola y la del hombro. Va doblada de lado, como al nadar. El material tiene el lomo verde oliva, los costados de plata, la panza blanca y las aletas amarillentas, que dejan ver a través. El cardumen son nueve, contra la corriente, cerca del fondo (entre 3 y 10 d sobre el lecho: lo turbio del agua se calcula hasta el lecho), en la parte del agua que se ve en la toma del agua y lejos de las piedras. Entra al lugar con las plantas, más abajo.

**Las plantas de orilla:** Gabriel eligió las tres (`fern_02`, `calathea_orbifolia_01`, `anthurium_botany_01`). Se bajaron en glTF 2K con sus texturas, con el tamaño y el md5 comprobados, y se anotaron en `config/recursos.yaml`. Para dibujarlas con `material_planta` falta el mapa alfa de cada una (`<planta>_alpha_2k.png`), que no viene con el glTF. Se le pidió a la gestora.

**Las pruebas:** `test_el_cauce_del_arroyo` se rehízo para el cauce nuevo, y hay cuatro nuevas: las piedras del arroyo, lo hondo del agua, la sardina y el cardumen. Las pruebas con Blender quedan para el dibujo final, con las plantas y los peces.

### Las plantas y los peces en el arroyo (8 dic)

Gabriel aprobó bajar las siluetas de las tres plantas («Sí, bájalas», 8 dic; decisión 9538e8e). La gestora dio la tarjeta para el dibujo con las plantas y los peces, y pidió las pruebas con Blender al final.

**Las siluetas:** `fern_02_alpha_2k.png`, `calathea_orbifolia_01_alpha_2k.png` y `anthurium_botany_01_alpha_2k.png`, 452 300 bytes. Se bajaron cada una a una carpeta vacía, y el tamaño y el md5 coinciden con los de Poly Haven. Son PNG de 2048 × 2048 y 16 bits. Van en `recursos/modelos/<planta>/textures/` y están anotadas en `config/recursos.yaml`. `utileria.preparar` las comprueba antes de abrir Blender, y la prueba del registro ahora incluye las tres plantas.

**Las plantas** (`plantas_del_arroyo`; `plantas_orilla` en `render/blender/lugares.py`):
- Son 52 (`PLANTAS_ORILLA`): 26 helechos en la tierra y sobre el borde del pasto, 14 calateas junto al agua y 12 anturios en la orilla. Los modelos son de tamaño real (de 13 a 49 cm de alto), con escalas de 0,5 a 1,2.
- Crecen en 14 matas (`PLANTAS_MATAS`), en las dos orillas, de −440 a 440 d. No hay ninguna a menos de 130 d en x del puente ni a menos de 90 d del balde (`PLANTAS_LEJOS`). En la orilla de adelante, entre x = −260 y 130 d, tampoco (`PLANTAS_VISTA`): ahí miran las tomas del agua, del puente y del balde. A la derecha del puente, 15 plantas rompen el borde recto del pasto de adelante.
- No nacen en una piedra ni encima de otra planta. Se dibujan con `U.plantillas`, `U.material_planta` (con su silueta y un 30 % de luz a través) y `U.esparcir`, sin tocar `render/blender/utileria.py`.

**Los peces:** el cardumen va en el lugar (`peces`). En el primer dibujo no se veía ninguno: la cámara de la toma del agua, baja, quedaba detrás de la orilla de adelante, que tapaba siete de los nueve, y los dos que quedaban medían unos 50 px. La toma del agua ahora mira desde la orilla, más alta y más cerca (de 1,2 a 1,6 m del cardumen, con 32° de alto): los nueve se ven enteros, de unos 80 px. Hay una prueba nueva que lo comprueba con rayos sobre la tierra del cauce y falla con la cámara de antes (`test_el_cardumen_se_ve_en_la_toma_del_agua`).

**Las tomas:** hay una nueva, «Las plantas de la orilla» (`lugares-arroyo-plantas`). El sol del lugar está bajo y hacia −x, así que la toma mira la mata de la orilla de adelante, a la derecha del puente, con el sol detrás. La primera vez miraba la orilla de enfrente, que estaba a la sombra de un árbol.

**Las dos corridas:** Blender tardó 187 s en la primera y 212 s en la segunda, de 17 a 33 s por toma.

**Lo que se ve:**
- **De lejos:** las matas en las dos orillas, y las de la derecha rompen el borde recto del pasto.
- **El agua:** las sardinas plateadas sobre el lecho de piedritas, con el ojo y las aletas, contra la corriente. Vista desde arriba, el agua casi no refleja y se ve el lecho.
- **Las plantas:** las calateas de hojas anchas y rayadas, los helechos y los anturios entre las piedras, con el agua detrás.
- **El puente y el balde:** las plantas quedan atrás, sin taparlos.

**Las pruebas:** `test_las_plantas_del_arroyo` y `test_el_cardumen_se_ve_en_la_toma_del_agua` son nuevas, y la del registro incluye las plantas. Pasan las 2 pruebas con Blender de `tests/test_lugares.py`, en 12 min 4 s.

### Los peces del arroyo, que se vean (8 dic)

Gabriel dejó los peces, pero «casi no se ven» («Sí dejalos pero casi no se ven», 8 dic; en `docs/decisiones.md`, «Los peces del arroyo, que se vean»). La gestora pidió que las nueve sardinas se vean sin dejar de ser realistas, y sin hacerlas más grandes que una sardina de río.

**Por qué casi no se veían:**
- Las sardinas medían de 4,8 a 7,2 cm y nadaban cerca del fondo, repartidas en 70 d de cauce.
- El lomo oliva (0,17) tenía el mismo valor que las piedritas del lecho.
- El costado metálico, visto desde arriba, reflejaba el lecho.
- El agua les ponía encima lo turbio de todo su hondo hasta el lecho, unos 25 d: en el medio del cauce las oscurecía a la mitad.

**Los cambios:**
- **Lo turbio** (`material_pez`): el agua (`material_agua_arroyo`) le pone a lo que se ve a través lo turbio de todo el hondo hasta el lecho. Cada sardina lleva lo hondo del agua donde nada (el atributo `hondo`, de `malla_peces`) y su color va aclarado por exp((hondo − el suyo) / (cos · 45)): se ve con lo turbio del agua que de veras tiene encima. A 5 d bajo la superficie, eso la aclara 1,6 veces. El coseno del rayo quebrado va en `_cos_en_el_agua`, el mismo para el agua y los peces.
- **El color:** el lomo es oliva oscuro (0,08) y pasa poco a poco al costado de plata (0,56), metálico (0,7) y con aspereza 0,28. Desde arriba se ve la raya oscura del lomo junto a la plata. La mancha negra de la cola va en el pedúnculo, hasta la base de la aleta, y una banda oscura tenue recorre el costado hasta ella, como en la sardina (en `PEZ_MANCHAS`, cada mancha lleva qué tan oscura es).
- **El cardumen** (`PECES`, `PECES_ALTO`, `PECES_LADEO`): las nueve van juntas, en 47 × 46 d, casi parejas contra la corriente (± 10°), de 3,5 a 8 d bajo la superficie. Miden de 8 a 10,5 d (6,4 a 8,4 cm): la sardina (Astyanax aeneus) llega a 7,5 cm sin la cola, y las hembras a 12. Tres van de lado, de 25 a 45°, con el costado de la orilla de adelante hacia arriba, como cuando comen.
- **Las tomas:** la del agua mira un poco más arriba, al cardumen (de 83 a 114 px cada sardina). Hay una nueva, «Las sardinas» (`lugares-arroyo-peces`), desde la orilla de adelante, como quien se agacha a mirarlas: el cardumen llena el cuadro, de 152 a 228 px cada una. Desde la toma de lejos, el puente tapa esa agua.

**Las pruebas:** `test_el_cardumen` comprueba el cardumen junto, la altura, el tamaño, las tres de lado (el eje del vientre al lomo, inclinado lo que dice su ladeo y hacia el lado correcto) y lo hondo de cada una. `test_el_cardumen_se_ve_en_las_tomas_del_agua` mira las dos tomas, con 80 y 150 px. Pasan las 72 pruebas de `tests/test_lugares.py` que no abren Blender y las 2 con Blender, en 10 min 53 s, dentro del candado.

**La tarjeta:** estaba ocupada por un entrenamiento de otro proyecto (videos-scout, 10,8 de 12 GB y 100 %). Cuando terminó, la gestora dio la tarjeta, y las órdenes de Blender corrieron dentro del candado de videos-scout: `"A:/…/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`, que espera solo si está ocupado. Desde el worktree, `-m videoscout` no se encuentra: va la carpeta de Videos Scout en `PYTHONPATH`, después del worktree.

**Las dos corridas:** Blender tardó 57 s y 51 s, de 2 a 5 s por toma.
- **La primera:** las sardinas se veían de lejos, pero de cerca el costado salía blanco y plano, como pegado: con lo que el agua las aclara, la plata (0,8) llegaba al tope.
- **La segunda:** con la plata en 0,56 y más metálica, el costado tiene brillo y sombra, y el lomo pasa poco a poco.

**Lo que se ve:**
- **El agua:** las nueve sardinas plateadas, con el lomo oscuro, juntas contra la corriente sobre el lecho de piedritas.
- **Las sardinas:** el cardumen llena el cuadro, cada una con el ojo, la mancha del hombro y las aletas amarillentas, que dejan ver a través. Tienen el grano de lo que se ve a través del agua.
- **De lejos:** no se ven, porque el puente tapa esa agua.

### Las sardinas aprobadas, y el agua y la orilla del fondo (8 dic)

Gabriel aprobó los peces tal como están («Sí, así quedan», 8 dic; en `docs/decisiones.md`, «Los peces del arroyo, aprobados»). Después pidió arreglar el agua y la orilla del fondo («Sí, arréglalas»; «El agua y la orilla del fondo del arroyo, a arreglar»):
- **El agua:** de lejos se veía como una franja lechosa y pálida bajo el puente, y de cerca casi no tenía superficie. Que refleje un poco el cielo y los árboles, con ondas suaves de la corriente, y que se vea más oscura y transparente, sin que las sardinas dejen de verse.
- **La orilla del fondo:** en la toma del agua se leía como un muro de piedra alto. Que sea más baja, de tierra con musgo como la de adelante, con algunas piedras sueltas.

Sin descargas nuevas. Las sardinas, las plantas, el puente y el balde no cambian. Las órdenes de Blender corrieron dentro del candado de videos-scout.

**Lo que se encontró:**
- **El muro:** en la toma del agua, lo que se leía como muro es la orilla de enfrente, bajo el agua. Va del lecho a la superficie, unos 23 d en 300 px de la foto, vista casi de frente a través del agua clara, con la foto de las piedritas del lecho, que llegaba hasta 5 d sobre el agua.
  - No se puede hacer más suave sin mover el agua hacia afuera, y las sardinas y las plantas aprobadas dependen de dónde está.
  - Por eso cambia lo que la cubre: arriba del agua, tierra con musgo y piedras sueltas; bajo el agua, lodo oscuro y el reflejo encima.
- **Lo gris de lejos:** con el agua pintada de rojo (una corrida de diagnóstico, ya deshecha) se vio que la franja granulada sí es el agua: es el lecho de piedritas a través de ella. Lo pálido era la orilla mojada junto al agua, que, lisa, reflejaba el cielo: una raya clara en los dos bordes.
  - Pasar el agua a transparencia mezclada (BLENDED) no cambió nada, y se deshizo.
  - Las ondas que se aplanan de lejos tampoco cambiaron la toma de lejos. Se quedan, porque de lejos no se distinguen.

**Los cambios:**
- **El reflejo** (`cielo_del_agua`, `AGUA_CIELO`; atributos `cielo_bajo` y `cielo_alto` del agua):
  - Para cada punto del agua se busca, con rayos hacia la orilla del fondo, qué tapan la tierra y el puente del cielo, en las alturas bajas (de lejos) y en las altas (de cerca).
  - Donde algo lo tapa, el agua refleja lo de ellos, más oscuro (`AGUA_TAPADO`); y del cielo bajo, los árboles del lugar dejan ver una cuarta parte. Bajo el puente, desde arriba, ve el 9 % del cielo; sobre el cardumen, todo.
  - El agua refleja al menos el 5 % (`AGUA_REFLEJO`): con el 2 % de veras, desde arriba no se veía su superficie.
- **Más oscura** (`AGUA_ARROYO`): deja pasar menos, es un poco más turbia (32 d), y lo turbio es más oscuro y sin las ondas. El lecho se oscurece más con lo hondo, porque el agua se come la luz del sol que baja hasta él (`LECHO_HONDO`).
- **Las ondas** (`ONDAS`, `ONDAS_LEJOS`): las dos grandes, el doble y el triple de alto. Entre 150 y 450 d de la cámara se aplanan y el reflejo se hace más áspero.
- **La orilla del fondo:**
  - Las piedritas llegan solo hasta 8 d bajo el agua (`LECHO_HASTA`). Más arriba, también bajo el agua, va la tierra con musgo, más oscura con lo hondo (lodo mojado).
  - Lo mojado sobre el agua es menos liso (`LECHO_MOJADO`), y se fue la raya pálida de los bordes.
  - Hay 5 piedras sueltas más en la orilla del fondo, frente a la toma del agua (`piedras_del_fondo`, `PIEDRAS_FONDO`). Van aparte de `piedras_del_arroyo`, así que las sardinas y las plantas no cambian.

**Las corridas:** fueron diez, de 45 a 57 s de Blender cada una, más la espera del candado (hasta 12 min). La gestora pidió mandar la mejor entre la novena y la décima, que casi no se distinguen; va la décima.

**Lo que se ve:**
- **De lejos:** bajo el puente, el agua ya no es una franja pálida: es más oscura (de 62 a 46 en la foto, a la par del pasto a la sombra). Se fue la raya clara de los bordes, y a la izquierda del puente se ve agua oscura.
- **El agua:** la orilla del fondo es tierra con musgo y piedras sueltas, y baja al agua como lodo oscuro. Encima va el velo del reflejo. Las sardinas se siguen viendo.
- **Las sardinas:** igual que antes, sobre un lecho más oscuro.

**Lo que todavía no convence:**
- De lejos, a la derecha del puente, el agua se sigue viendo gris y granulada: es el lecho de piedritas a través del agua clara.
- De cerca, las ondas casi no se notan: el cielo que refleja, a esa altura, es parejo.

**Las pruebas:** son nuevas las de lo que el agua ve del cielo (en `test_el_agua_del_arroyo`) y `test_las_piedras_de_la_orilla_del_fondo`.
