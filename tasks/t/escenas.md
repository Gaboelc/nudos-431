# Las escenas del campamento, más reales

Gabriel, 1 dic: «Estaba revisando las escenas, y no me gusta como se ve el suelo, cesped, arboles y postes, se siguen viendo muy planos, parecen como si fueran del GTA San Andreas. Me gustaría conseguir texturas modelos mejores».

**Estado:** aprobada la prueba con las dos versiones. Gabriel, 1 dic: «Las dos». La hace «Pruebas de librerías», en `claude/escenas`; desde aquí, este archivo lo edita esa sesión. El diagnóstico y la propuesta son de la gestora, leídos en el código y en las previas, sin medir en Blender.

## Por qué se ve plano

Leído en `render/blender/utileria.py`, `nudos/pasto.py` y `nudos/planos.py`, y visto en las tres previas (`D:\nudos\previas`). Las previas son de 960 × 540: parte de lo borroso es eso y en 4K mejora. Lo que sigue no mejora con el 4K.

1. **El fondo es una foto chica.** El HDRI J&E Gray 02 está en 4K: 11 píxeles por grado. La toma (FOV 34° de alto, 57° de ancho) abarca unos 650 píxeles de la foto, estirados a 3840 en 4K: casi seis veces.
2. **El suelo es la misma foto, acostada.** `tierra` proyecta el HDRI desde 1,7 m de alto. Cada píxel mide unos 6 mm a 2 m del centro y 25 mm a 5 m: más que la cuerda (8 mm). El detalle de `leafy_grass` (2K) se multiplica encima y el relieve es solo de luz: no hay bulto, y por eso se ven las rayas que salen del centro.
3. **Los árboles del fondo están pintados en la foto.** Cuando la cámara se mueve no cambian de lugar entre sí. No hay nada entre los troncos de cerca y la foto.
4. **El pasto son briznas sueltas y ralas:** 8 000 copias en el comedor y 4 500 en la cocina, con la luz aplanada hacia arriba (`hacia_arriba`) y del tono de la foto.
5. **Los troncos, los postes y los palos son cilindros casi lisos.** El tronco lleva una foto que se repite, sin relieve en la silueta ni raíces al pie; los palos y los postes llevan madera hecha con ruido, y la punta, anillos perfectos.
6. **Todo está enfocado:** f/11. Deja ver el fondo estirado con el mismo filo que el nudo.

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
