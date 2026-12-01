# Las escenas del campamento, más reales

Gabriel, 1 dic: «Estaba revisando las escenas, y no me gusta como se ve el suelo, cesped, arboles y postes, se siguen viendo muy planos, parecen como si fueran del GTA San Andreas. Me gustaría conseguir texturas modelos mejores».

**Estado:** aprobada la prueba con las dos versiones. Gabriel, 1 dic: «Las dos». La hace «Pruebas de librerías», en `claude/escenas`; desde aquí, este archivo lo edita esa sesión. El diagnóstico y la propuesta son de la gestora, leídos en el código y en las previas, sin medir en Blender. Lo de Poly Haven está bajado y la lista de Megascans, abajo. Falta la tarjeta para los dos primeros cuadros.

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
- **Faltan 11 archivos:** los glTF de las plantas y los árboles no traen la opacidad, y en siete no se puede sacar del color (tienen el fondo pintado). Son los mapas de opacidad de esos mismos recursos, 9,27 MB (abajo).
- **En los 21 no hay madera para los palos.** Uso `Wood096`, que ya está en el proyecto.
- El 30 nov Gabriel dejó afuera la corteza del poste, la tierra removida y las piedras. Las dos primeras vuelven aquí con otro material, y hay que decírselo al mostrárselas.

**La tarjeta, calculado y sin medir:** los dos primeros cuadros, una hora en dos ventanas de 30 min (la mayor parte se va en ajustar). Los seis de hoy y de la A, con los tres clips de 4 s a 30 cuadros por segundo (720 cuadros de 1080p), las medidas en 4K y el de Cycles, otra hora y media. La B, una hora más, cuando estén las descargas. Todo con un Blender solo. En el procesador, un proceso: unos 10 min para preparar los seis lotes con las piezas de `D:\nudos\cuadros`, sin motor.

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

**Lo que falta pedir (9,27 MB, CC0, de los mismos recursos):** los mapas de opacidad, en PNG: `grass_medium_01_alpha_4k` 3,29 MB, `grass_medium_02_alpha_4k` 0,90, `celandine_01_alpha_4k` 1,39, `dandelion_01_alpha_2k` 0,30, `shrub_02_alpha_4k` 0,39, `shrub_04_alpha_4k` 0,21, `fern_02_alpha_4k` 0,47, `moss_01_alpha_4k` 0,31, `jacaranda_tree_leaves_alpha_2k` 1,25, `tree_small_02_leaves_alpha_2k` 0,64 e `island_tree_01_leaves_alpha_2k` 0,14. Sin ellos salen de la prueba `celandine_01`, `dandelion_01`, los dos `shrub`, `fern_02`, `tree_small_02` y parte de `grass_medium_01`.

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
