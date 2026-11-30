# El viento en el motor

## Objetivo

Que el viento de «En la práctica» se vea y se sienta de verdad: que mueva la tela, que la tela tire de la cuerda, y que se vea al nudo trabajar y aguantar. Gabriel (29 nov), al aprobar «más presencia»: «Sí a todo y me encantó la idea del viento, quiero meterle esfuerzo a eso en el motor, que quede muy bien».

Empieza con el toldo del as de guía, y se hace para que sirva en las demás escenas con viento de los 36: la regla de «más presencia» dice que, si hay viento, el motor mueve la cuerda, no solo la tela (`tasks/t/practica.md`).

## Estado

**La primera parte está hecha: el diseño, sus pruebas y las previas (30 nov). Espera a Gabriel.** No se tocó código del repositorio: los prototipos están en `D:\nudos\viento\`, y las previas, en `D:\nudos\previas\viento\`.

La escena entera corre en un solo Newton: la cuerda con su nudo, la cumbrera hasta el árbol B, la lona, los anillos de los prusiks y las cuerdas de los lados. El viento recorre la lona, la lona tira de la cuerda, la cumbrera cede y el nudo trabaja. En 15 s de viento: 0 picos y 0 temblores en todo (también en la lona), 0 brincos en la cuerda simulada, nada se atraviesa, los 7 cruces son los de la ficha y la gaza se corre 0,04 d.

## Para la próxima sesión

- Con lo que conteste Gabriel, corrige el diseño y programa. Parte de los prototipos (`conjunto.py`, `campo.py`, `bajar.py`, `peinar.py`): cada número de aquí sale de ellos.
- El reparto con T21e está en `tasks/t/t21e.md`, G: son de esta tarea `tela.py`, `usar.py`, `atar.py` y `calidad.py`, y en `practica.py`, todo lo del árbol y el toldo. La suma de bloques ya está programada (`nudos/fisica/acoplado.py`, en `claude/t21e-codigo`): úsala, con lo que le falta (en «La suma de bloques de T21e»).
- No cambies los siete de `fisica/` que están en la huella de los 36 (`asentar`, `contacto`, `integrador`, `manos`, `materiales`, `solidos` y `varilla`), ni `usar.py`: no hace falta (ver «Qué huellas cambia»).
- Falta la comparación con libuipc, Newton y OpenSimplex, que Gabriel aprobó el 30 nov (`tasks/t/librerias.md`): va después de este diseño, en otro turno, con cada librería en su entorno en `D:
udosiento\`. No cambia lo de aquí: es la vara para compararlas. El nudo se queda en nuestro motor, y D11 sigue vigente. La turbulencia sale de una suma de modos con su espectro, así que hoy no necesita una librería de ruido.

## Qué falta

1. Hecho: el diseño y sus pruebas. Falta que Gabriel vea las previas y conteste, y la comparación con las tres librerías.
2. El código, con sus pruebas, en `main` junto con T21e, el amarre flojo y «más presencia» (Gabriel, 29 nov: «No, todo junto»).
3. Lo que le toca a la utilería (T22c): la cumbrera y las cuerdas de los lados con su forma en cada cuadro, el tensor que gira con ella, y las anclas de los lados más abajo.
4. El as de guía con su viento nuevo, en la previa entera.

## Qué espera a Gabriel

Ver las previas (`D:\nudos\previas\viento\`, qué mirar en cada una está en «Las previas») y contestar:

1. ¿Va este viento? Recomiendo que sí: la lona y la cuerda se sienten una a otra, y de cerca el nudo trabaja y aguanta («En todas, el nudo trabaja», 27 nov; «que quede muy bien», 29 nov).
2. ¿Sopla lo justo? Es una brisa de 4 m/s con ráfagas de hasta 7,5 (27 km/h), y al nudo le llegan de 178 a 312 N. Recomiendo que sí: más fuerte, la lona se corre de lado sobre la cumbrera; más suave, no se nota. Cambiarlo es un número («lo más complejo para el mejor resultado», 23 nov).
3. ¿Una mano tira del chicote antes de tensar la cumbrera? Hoy nadie lo hace, y el collar queda abierto (míralo en `hoy-nudo.mp4`). Recomiendo que sí, 2 s más, en cámara rápida: el nudo queda como el de la ficha («Apretado», 11 nov).
4. ¿La cumbrera se hunde unos 12 cm bajo la lona tensa? Hoy va recta, como si fuera de hierro. Recomiendo que sí, y tensarla con 140 N en vez de 100 para que no baje más («lo más complejo para el mejor resultado», 23 nov).
5. ¿Las cuerdas de los lados llegan a unos 75 cm de la tierra en el poste y a 70 en el árbol C (hoy, a 1,05 y 1 m)? Recomiendo que sí: con la cumbrera que cede, es lo que deja las esquinas a 1,1 m, como están aprobadas. Donde están hoy, la lona las sube a 1,3 m; en las previas, con las cuerdas a 50 y 40 cm, quedan a 1 m (cambia dos medidas del diseño de T22c, aprobado el 28 nov).

## Archivos y órdenes

- **Los prototipos,** en `D:\nudos\viento\` (`. entorno.sh` pone `PYTHONPATH` al worktree; cada script imprime `nudos.__file__`):
  - `campo.py` (el viento), `conjunto.py` (el Newton, la lona y el aire), `escena.py` y `bajar.py` (el toldo), `peinar.py`, `final.py` (las fases acopladas y el viento);
  - `pruebas.py` (la física), `reposo_escena.py`, `repetir.py`, `pasadas.py` y `local.py` (los otros dos caminos), `otras.py` (la bandera y el tendedero);
  - `medir_corrida.py`, `cerca.py`, `cruces_nudo.py`, `donde.py`, `vida.py`, `cresta.py`, `asoma.py` y `atraviesa.py` (las medidas); `comprobar_t21e.py` (las de T21e) y `bloque_lona.py` (la lona en su suma de bloques, con `D:
udosiento	21e`, una copia de su rama);
  - `previa_real.py` (las previas con la utilería y el material del video, con `render/blender/utileria.py` sin cambiarlo).
- Lo de hoy: `nudos/fisica/tela.py`, `nudos/practica.py` (`toldo`, `quitar_apoyo`), `render/blender/previa_practica.py`, y los cuadros de `D:\nudos\cuadros\as-de-guia\practica\`.
- Las pruebas de hoy: `tests/test_tela.py` y `tests/test_practica.py`. `python -m nudos prueba-falla as-de-guia`, y `calidad`.

## Las previas

En `D:\nudos\previas\viento\`, en 960 × 540, con la utilería y el material del video, a velocidad real. Las de hoy duran los 6 s de viento que hay; las nuevas, 15. La cámara hace lo mismo en las dos.

| Previa | Qué mirar |
|---|---|
| `hoy-nudo.mp4` y `nuevo-nudo.mp4` | Hoy, el collar abierto y la cuerda quieta. En la nueva, la esquina de la lona tira del anillo, la cumbrera sube y baja con cada ráfaga, y el nudo, apretado, va con ella sin abrirse ni correrse |
| `hoy-lona.mp4` y `nuevo-lona.mp4` | Hoy la lona se infla una vez y queda quieta. En la nueva, la ráfaga entra por un lado y recorre la lona, el borde bate, y la sombra del árbol se dobla con ella |
| `hoy-lejos.mp4` y `nuevo-lejos.mp4` | La cumbrera que cede, las dos mitades que se mueven distinto y las cuerdas de los lados que tiran |
| `antes-y-ahora-nudo.mp4`, `-lona` y `-lejos` | Las dos a la vez, los primeros 6 s: hoy a la izquierda |
| `secuencia.mp4` | Los tres planos del viento seguidos, con los tiempos de «más presencia» (3,3, 5,6 y 5,7 s) |
| `otra-bandera.mp4` y `otra-tendedero.mp4` | Que sirve en las demás escenas: el mismo código, con un dibujo simple |

## Diseño

### Lo que se ve falso hoy, y por qué

Medido en los cuadros guardados (`medir_hoy.py`, `medir_hoy2.py`, `donde_hoy.py`):

1. **La cuerda no se mueve:** 0,0 d en los 361 cuadros. Al quitar el apoyo, el firme pasa de 100 a 14,8 N y la gaza de 53 a 8, porque `usar` toma el largo de reposo de la cuerda ya estirada.
2. **El nudo cuelga flojo.** El collar (la vuelta del chicote por detrás del firme) queda abierto: nadie tira del chicote. Con la cumbrera tensa ya no se puede arreglar: con 100 N en el firme, 40 N en el chicote no lo mueven. Es lo que dice la voz («entre más tira el firme, más lo aprieta»).
3. **La lona hace un solo movimiento:** un modo explica el 99,3 % de lo que se mueve. Desde los 2,5 s se mueve 0,74 d en promedio, todo por debajo de 1 Hz. El viento es el mismo en todo el toldo y no ve la velocidad de la tela.
4. **El paso del tiempo se come el movimiento:** con Euler, una cuerda tensa de 6,4 Hz pierde el 64 % de su amplitud en cada vaivén.
5. **La cumbrera no cede:** baja 0,2 d. Una cuerda de verdad con 100 N, bajo una lona tensa con 22 a 30 N por lado, baja de 17 a 19 d (unos 15 cm) y sube sola a 135 N.
6. **Las cuerdas de los lados** son rectas quietas, y llegan al poste y al árbol C a 132 y 125 d de alto. Con ellas ahí, la lona no deja la esquina a 140 d: la sube a 161 (`anclas_altas.py`).
7. **El riel del doblez** tira de la lona hacia la cuerda aunque la lona se levante.
8. **La lona da brincos que nadie mide** (`calidad` solo mira la cuerda): al empezar a colocarse, 83 700 d/s²; en el viento, una punta salta a 184 d/s; en «colocar el toldo», 31 temblores.
9. **Lo que está bien quieto:** el árbol A cedería 0,07 d con 150 N, y el poste, unos 0,8 con 100 N. No hace falta moverlos: lo que cede el poste entra en la rigidez de su cuerda.

### Lo que elegí

**1. Todo en el mismo Newton** (`Conjunto`). La cuerda fina con su contacto (1303 nodos), la cumbrera del nodo 0 al árbol B (164 nodos, de 0,2 a 4 d), la lona (2025 vértices), los anillos de los prusiks (resortes que solo tiran) y las dos cuerdas de los lados. La lona y la cumbrera se tocan con IPC (arista con arista y vértice con triángulo, con CCD y roce), no con el riel: no se atraviesan nunca, y si la lona se levanta, no tira. Se compararon tres caminos:

| Camino | ¿Estable? | Costo | Error |
|---|---|---|---|
| **El mismo Newton** | Sí: de 3,5 a 4,5 iteraciones por subpaso, sin fallas | 1,0 s por cuadro, la escena entera | — |
| En pasadas, con las piezas de hoy: la tela con la cuerda quieta, y la cuerda con la fuerza de la tela | Con 1 pasada tiembla (14 600 d/s²); con 2 se va en 7 subpasos; con 20 y relajación 0,1 converge | 7,3 s por subpaso: unas 100 veces más | 0,4 N al converger |
| Primero el toldo sin el nudo, y después el nudo solo, movido por él | Sí | 0,9 y 0,25 s por cuadro | La tensión, 54 N de error medio (de 210); el nudo, hasta 0,7 d. El nudo cede, y el toldo sin él no lo sabe |

La cuerda pesa 0,1 kg y la lona 1,35: por eso las pasadas se van (la masa agregada). El tercero sirve para las demás escenas si al nudo lo mueve una corrida que ya lleva un nudo: con la corrida entera moviéndolo, el error es 0,02 d y 5 N.

**2. El viento** (`Campo`): la velocidad del aire en cada lugar y en cada instante, función del tiempo y con semilla fija.
- La media con su perfil logarítmico (4,2 m/s a 1,9 m: brisa moderada).
- Las ráfagas, cada una con su hora, su fuerza y su ancho, con la forma de la norma IEC 61400-1 (afloja un poco, sube, afloja): llegan por un lado y cruzan la lona en poco más de 1 s.
- La turbulencia: 64 modos con el espectro de von Kármán, de 0,45 a 14 m, sin divergencia, que viajan con el viento. Intensidades de 0,20, 0,15 y 0,11 (a lo largo, de través y vertical). El viento va a 60° de la cumbrera, del árbol A hacia el B: de frente a la cámara no se vería.
- 15 s con cinco ráfagas, puestas para los tres planos: en 2,5, 5,1, 7,8, 10,9 y 13,5 s.

**3. El aire** sobre cada vértice de la lona, con la velocidad relativa: presión ½ρ·1,2·|v|·vₙ por su normal y un poco de arrastre. La lona mueve con ella una capa de aire de 0,3 m (su masa agregada, 0,33 kg/m², más que los 0,15 de la lona): sin ella se mueve como papel. Sobre la cuerda, el arrastre de un cilindro (a 8 m/s es 1,5 veces su peso). Va implícito en la velocidad, así que no inestabiliza.

**4. La lona** (`Lona`): la malla de hoy con celdas de 7 cm (42 en vez de 28), los resortes con el ancho que les toca y el dobladillo en el borde, más blandos al comprimirse (una lona no empuja, se arruga), y la flexión isométrica de Bergou, que es lineal. La amortiguación interna, de 10 ms: con 1 ms, la lona tiembla (27 temblores en 8 s). El roce con la cumbrera, 0,6.

**5. El tiempo, con BDF2** (a 1/120 s) en vez de Euler: a la cuerda de 6,4 Hz le queda el 95 % en cada vaivén, en vez del 36.

**6. El nudo.**
- **Se peina antes de tensar** (fase nueva, «peinar»): con el firme apenas tenso (13 N), una mano lo sostiene y la otra tira del chicote hasta 30 N. El chicote sale 7 d y el collar abraza el firme. 2,3 s, sin brincos, sin fallas.
- **La cumbrera se tensa con 140 N** (hoy 100): con el nudo peinado, el largo queda a +0,49 % del reposo.
- **El largo de reposo pasa de «tensar» a todo lo que sigue:** la cumbrera no olvida su tensión.
- **El apoyo se quita apenas tensa,** mientras la cámara no mira, y bajándolo despacio: de golpe, la punta del chicote da un brinco.
- **De cerca** se ve: la cumbrera que sube y baja 3,1 d en el prusik con cada ráfaga, el nudo que va con ella 2,0 d, la punta del chicote que se mece. La gaza no se cierra (del nudo al eje del tronco, de 34,00 a 34,14 d) ni se corre (0,04 d en 15 s), y en los 151 cuadros contados están los 7 cruces de la ficha en su orden (en el plano del nudo: colgando, desde arriba, se ven otros).

**7. Lo demás.** El toldo se coloca como hoy, con las manos, hasta que baja a la cumbrera; desde ahí va todo acoplado: «bajar» (3 s), «tensar el toldo» (2,5 s: las cuerdas de los lados se acortan hasta 26 N y los prusiks se corren hasta 30), y el viento. Así el viento empieza de un estado al que se llegó sin cortes.

### Los módulos

**Lo general (sirve para las demás escenas):**
- `nudos/fisica/viento.py`, nuevo: `Racha`, `Campo` (`velocidad(P, t)`), y el aire sobre la lona y sobre la cuerda.
- `nudos/fisica/conjunto.py`, nuevo, sobre `acoplado.py` de T21e (abajo): `PiezaCuerda`, `PiezaLona`, `Union` (solo tira, o con fuerza máxima: una mano), `ContactoCuerda` y `ContactoTela` (usan `MallaContacto` y `ipctk` sin cambiarlos), `Conjunto.paso` (BDF2), y `correr`, que da los cuadros a 60 por segundo con sus subpasos y los comprueba: `comprobar`, la CCD de la lona, `calidad` de cada pieza y el largo.
- `nudos/fisica/tela.py`: gana `Lona` y `malla_rect` (la bandera, la ropa). `Tela` queda para colocar el toldo; se van `Riel`, `Viento` y `rafagas`.
- Un detalle que costó encontrar: la energía se calcula sobre lo que se mueve en el subpaso. Con las posiciones enteras pasa de un millón, y su redondeo traba la búsqueda en línea (de 1 iteración a 79).

**Lo del toldo** (`nudos/practica.py`):
- `peinar`; `tensar` con 140 N; `escena_toldo` (arma las piezas), `bajar`, `tensar_el_toldo` y `viento`. Se van `quitar_apoyo`, `_cumbrera` y `toldo` desde «bajar».
- `Practica` gana `cuerdas` (la cumbrera y las de los lados en cada cuadro) y los nodos de los dos prusiks. `prueba_falla.guardar` y `cargar` las llevan.
- `video.CODIGO_PRACTICA` gana los dos módulos nuevos.

**Lo de la utilería** (T22c): `preparar_cuadros` dibuja la cumbrera y los lados desde `cuerdas`; el tensor gira alrededor del árbol B para seguirla (hoy está quieto, y en las previas se ve un quiebre de 3 a 4 d donde empieza); las anclas de los lados, a unos 94 d en el poste y 87 en el árbol C.

### La suma de bloques de T21e

La leí en `claude/t21e-codigo` (cfeb30f) y la probé: con `Lona` escrita como un bloque suyo (40 líneas: `empezar`, `vertices`, `jacobiano`, `propia` y `terminar`), una lona de 1 m² sobre una cuerda tensa da lo mismo que `Conjunto` con Euler, a 0,009 d en 60 subpasos (`bloque_lona.py`). **La uso:** el contacto en los dos sentidos, el roce relativo, la CCD y el tope de cada bloque ya están, y sus candidatos guardados le sirven también al contacto de la lona (son la mitad del tiempo).

Le faltan tres cosas, que le agregaría a `acoplado.py` sin cambiar lo de hoy (con los valores por omisión, los cuerpos dan lo mismo bit a bit, y hay una prueba de eso):
1. **Uniones entre bloques.** Hoy un bloque solo ve sus propias incógnitas y toca a la cuerda por contacto. El anillo va de la lona a un nodo de la cuerda; las cuerdas de los lados, del ojal a su ancla; y la cumbrera gruesa sigue en el nodo 0. `SistemaAcoplado(..., uniones=…)`: energías que ven todas las incógnitas.
2. **Varias mallas, cada una con lo suyo.** Hoy hay una sola distancia mínima (0,95), una rigidez y un roce. La lona va a 0,5 del eje de la cuerda, con su rigidez (8 en vez de 59) y su `eps` (2·10⁻⁴). Y con nodos de distinto largo en una misma cuerda, el filtro de vecinos, que usa el largo medio, deja chocar los de al lado: la cumbrera gruesa va en otra malla, o sin contacto.
3. **El paso del tiempo y el aire de la cuerda.** Hoy la cuerda va con Euler. Hace falta BDF2 y el aire implícito por nodo (una matriz de 3 × 3), con la inercia y la meta que le pase quien lo llama.

Y un detalle de costo: con la lona de 42 celdas, cada iteración cuesta 129 ms con `integrador.newton` (`spsolve`) y 94 con SuperLU en modo simétrico: el Newton de `acoplado.py` pasaría a ser propio, porque `integrador.py` no se toca.

Con eso, `Conjunto` queda como una capa fina sobre `acoplado.py` (arma las piezas y da los cuadros), y el farol que se mece es un `Cuerpo` de T21e con una unión. **Quién lo hace:** esta tarea, cuando la rama de T21e esté en su base, porque las dos entran en la misma corrida. `acoplado.py` no está en ninguna huella de las grandes: solo en la de los errores que usan cuerpos.

### Las pruebas

Cada fenómeno, contra su fórmula. Las que pasan al repositorio son estas mismas, con telas chicas:

| Fenómeno | El prototipo | La fórmula |
|---|---|---|
| Una cuerda tensa de 5,5 m, con 100 N | 6,34 Hz (1/240 s) y 6,18 (1/120) | 6,37 |
| Lo que le queda en cada vaivén | 0,993 y 0,953 (Euler, como hoy: 0,356) | 1 |
| La presión dinámica: 1 m² a 8 m/s, de frente y a 22° | 42,24 y 15,82 N | 42,24 y 15,82 |
| Una placa que va con el viento | 0 | 0 |
| La caída terminal de una lona suelta | 1,493 m/s | 1,493 |
| Una membrana tensa, con 0, 0,15 y 0,30 m de aire | 6,51, 4,50 y 3,65 Hz | 6,43, 4,44 y 3,59 |
| El campo: intensidad, pendiente del espectro, y cuánto tarda en viajar 2 m | 0,183, 0,146 y 0,105; −1,81; 0,50 s | 0,18, 0,14 y 0,10; −1,67; 0,50 |
| Sin viento, la escena vuelve al reposo | La energía cinética baja de 4,5 a 0,01 N·d en 9 s; la lona queda a 2 d de donde empezó y la cumbrera a 0,5 (el roce) | — |
| La misma corrida dos veces (la escena entera con la lona de 28 celdas, 1,5 s) | Igual bit a bit, con uno o con varios hilos de BLAS | — |
| La lona y la cumbrera no se atraviesan, ni en un cuadro ni de uno al siguiente (`atraviesa.py`) | 0 veces; lo menos, 0,527 d entre la lona y el eje | 0,5 |
| La cuerda no se asoma por encima de la lona ya suavizada por el render (`asoma.py`) | 0 cuadros; lo menos, 0,62 d | 0,5 |

### Lo que cuesta

- **El motor:** peinar y tensar, unos 2 min; bajar y tensar la lona, 5; el viento, 20 (con la máquina cargada, 27). Con el atado (16 min) y colocar el toldo como hoy (9), «En la práctica» queda en unos 52 min; hoy son 51.
- **El render:** casi lo mismo por cuadro. Cada segundo de más ya estaba contado en «más presencia».
- **El disco:** la lona pasa de 961 a 2025 vértices: unos 90 MB más sin comprimir.

### Riesgos y plan B

- **La lona se corre de lado sobre la cumbrera con las ráfagas** (hasta 4,5 d con este viento). Es física (el roce no alcanza), pero si pasa de unos 6 d, el suavizado del render deja ver la cuerda: se vio con un viento más fuerte (10 d, en el 20 % de los cuadros). Se comprueba con `asoma`. Plan B: aflojar las ráfagas, o un `Shrinkwrap` por fuera de la cuerda en el render.
- **El largo a ±0,5 %:** con viento, la cuerda se estira de verdad (312 N son un 1,6 % en el firme). Respecto de cada fase que empieza, lo simulado queda a ±0,37 %. Respecto del principio de la escena, no: la comprobación de la escena entera pasa a ser que el largo de reposo no cambia y que cada tramo mide lo que le toca por su tensión.
- **`calidad` con viento:** una lona que bate acelera más que un brinco (360 d/s² son 0,3 g). Para la lona valen los picos y los temblores; los brincos, para lo que se ve de cerca.
- **Newton se traba en un subpaso:** se parte en dos, como `_subpaso`.
- **Si el acople entero no sale en el código final:** el tercer camino, con el toldo y un nudo aproximado, y el nudo aparte. Mover la punta de lo simulado de lado, como propuso T21e, no alcanza: la gaza sujeta el nudo de lado como una V (abajo, en «Lo medido»). Si hubiera que moverla a mano, es hacia abajo.

### Qué huellas cambia

Comprobado con una copia del repositorio (`huellas2.py`); T21e encontró lo mismo. **Corrige lo que decía este archivo:** `nudos/fisica/` no entra entera en la huella de los modelos.
- **Los 36 modelos y el atado del video: no cambian.** En la huella de los modelos entran 28 módulos (`cache.cierre("nudos.construir")`), y de `fisica/`, solo siete: `asentar`, `contacto`, `integrador`, `manos`, `materiales`, `solidos` y `varilla`. En la del atado entran además `atar`, `calidad` y `usar`. El diseño no toca ninguno de los diez: lo nuevo va en `viento.py`, `conjunto.py`, `tela.py` y `acoplado.py` (de T21e), y el largo de reposo que no se pierde se toma en `practica.py`, del primer cuadro de «tensar».
- **«En la práctica» del as de guía y del amarre** (`video.codigo_practica`): se vuelven a atar, 52 y 8 min.
- **Las copias apretadas de la utilería** (`utileria._huella_apretado`, que lee todo `nudos/fisica/*.py`): las cuatro se vuelven a construir.
- **Los cuadros dibujados de «En la práctica»** (`armado.CODIGO_PRACTICA`), por `utileria.py`.

### Las escenas con viento de los 36

De la tabla de T22a y la de `tasks/t/practica.md`. «Con lo mismo»: sale con `Campo`, `Lona` y `Conjunto` como están. Con * van los que ya nombran el viento en su escena; en los demás, el motor puede tirar sin que la voz lo diga.

| Corrida | Nudos | Qué mueve el viento | ¿Sale con lo mismo? |
|---|---|---|---|
| **El toldo** (comedor) | As de guía* | La lona, la cumbrera y el nudo | Sí: es esta |
| | Tensor, prusik, pescador doble, vuelta de escota, simple | Lo mismo: el tirón del toldo llega a su nudo (B, el anillo, la cuerda del árbol C, la del poste) | Sí: la misma corrida mueve cada nudo aparte (0,25 s por cuadro). La escota y el prusik piden dos grosores (`ContactoCompuesto`) |
| | Ocho doble | El farol que se mece bajo la cumbrera | Falta un cuerpo rígido colgado (los cuerpos de T21e) |
| | Refuerzo de cabo | Solo la lona de fondo | Sí |
| **La tienda** | Pescador*, media llave y dos cotes*, tensor ajustable*, liberación rápida | La pared de la tienda tira del viento | Sí la lona y los vientos; faltan los palos (rígidos) y una corrida de la tienda entera |
| | Presilla de alondra | La linterna que se mece | Falta el cuerpo colgado |
| | Cabeza de turco, ballestrinque | La pañoleta; la cuerda del perímetro | Sí, de fondo: no tira del nudo |
| **La bandera** (asta) | Nudo aguja*, vuelta de cornamusa* | La bandera tira de la driza y gira con el destorcedor | Sí: probado (`otra-bandera.mp4`, 0,15 s por cuadro). El destorcedor pide una unión que gira |
| | Amarre redondo* | La bandera mueve el asta | Sí, con el palo como una varilla de madera |
| | Ocho | La driza suelta, de fondo | Sí |
| **El tendedero** (árboles) | Margarita, mariposa alpina* | La ropa y lo colgado tiran de la cuerda | Sí: probado (`otra-tendedero.mp4`, 0,06 s por cuadro). La taza y el farol piden el cuerpo colgado |
| | Puño de mono | La cuerda que cuelga de la rama | Sí, de fondo: el arrastre en la cuerda |
| **La lona de la leña** | Fugitivo* | La lona se levanta y tira de la cuerda | Sí, con el contacto de la lona con los troncos (`ContactoTela` con sólidos) |

Son **cinco corridas** para 18 nudos en los que el viento tira del nudo, más 5 en que solo mueve el fondo. Los otros 13 no llevan viento (la cocina, el fogón, el arroyo, el almacén y los troncos de la leña).

## Lo medido

**La corrida de las previas** (`e42y`: 15 s de viento desde el estado a que llegan las fases acopladas; `medir_corrida.py`, `cerca.py`, `asoma.py`, `cruces_nudo.py`, `cuanto.py`, `vida.py`):

| | Hoy | Nuevo |
|---|---|---|
| La cuerda simulada: brincos, picos y temblores | 0, 0 y 0 (no se mueve) | 0, 0 y 0 (324 d/s² como mucho; de cerca, 163) |
| La lona: picos y temblores | 2 y 1 en el viento (31 temblores al colocarla) | 0 y 0 |
| Lo que se mueve la lona, en promedio | 0,74 d desde los 2,5 s | 6,6 d |
| Modos que hacen falta para el 99 % | 1 | 10 |
| La tensión del firme junto al nudo | 14,8 N, siempre | De 178 a 312 N, 206 de media |
| El nudo y el prusik se mueven | 0 | 2,0 y 3,1 d |
| La cumbrera baja | 0,2 d | 15,3 d en calma y hasta 36 en la ráfaga más fuerte |
| La fuerza del aire sobre la lona | Hasta 12 Pa parejos | 18 N de media, 73 como mucho |
| Las cuerdas de los lados | Quietas | De 19 a 43 N la del poste y de 24 a 84 la del árbol |
| `comprobar` (nada se atraviesa) | 0 fallas | 0 fallas |
| El largo de lo simulado | Igual | ±0,37 % |

La cumbrera (fuera del cuadro de cerca) y las cuerdas de los lados sí pasan del umbral de brinco (hasta 795 y 2400 d/s²), sin picos ni temblores: la del poste afloja y tensa con cada ráfaga.

**Las fases acopladas** (`e42-fases.npz`, 8 s): la lona baja sobre la cumbrera con la cuerda sintiéndola (comba de 1 a 15 d, el firme de 135 a 150 N), 0 temblores en la lona y la cuerda fina por debajo de 345 d/s² desde que se asienta.

**Las medidas de T21e, comprobadas** (`comprobar_t21e.py`, con los cuadros guardados y con el motor: la cuerda con su nudo peinado, sin la lona):

| Lo que midió T21e | Lo que da |
|---|---|
| A 100 N la cumbrera está estirada un 0,50 % | Sí: 0,499 % (99,7 N) |
| De 60 a 100 N a lo largo, la punta se mueve 0,24 d y el nudo menos de 0,1 | Un poco más, porque el nudo y la gaza también ceden: la punta 0,44 d, el prusik 0,25 y el nudo 0,11. Igual no se ve |
| 15 N de lado en el prusik lo corren unos 11 d | Menos: 6,7 d en x = −260 (donde va hoy la esquina) y 3,1 en el prusik a 25 cm, con la cumbrera entera a 100 N |
| La cuerda cuesta 1,1 s por cuadro y la tela 1,3 | Con el motor de hoy. Aquí, la cuerda sola 0,25 s y toda la escena de 1,0 a 1,8 |
| Colgando, desde arriba, da 6 cruces en vez de 7 | Sí. En el plano de la ficha son 7, en su orden, en 151 cuadros de 151 |

**Lo que se ve en el nudo es la fuerza hacia abajo, no la de lado.** Los mismos 15 N hacia abajo corren el prusik 6,4 d y el nudo 4,1; de lado, el prusik 3,1 y el nudo 0,5: las dos patas de la gaza, separadas por el tronco, lo sujetan como una V. Es lo que pasa en las previas: el nudo se mueve 2,0 d hacia abajo, 0,4 de lado y 0,1 a lo largo.

**Lo que no salió bien,** para no repetirlo:
- Tirar del chicote con la cumbrera ya tensa no peina el nudo: hay que hacerlo antes (13 N en el firme).
- Con la media en 4 m/s, la turbulencia 1,25 veces y el viento a 50°, la lona se corrió 10 d y la cuerda se asomó en el 20 % de los cuadros.
- La bandera bate bien a la vista, pero su borde libre cuenta 122 temblores en 600 cuadros: pide su propio ajuste (más celdas, más amortiguación o un subpaso más corto).
- El chicote casi no se mece con el viento: 11 cm de cuerda de 8 mm son rígidos (0,6 d a 5 m/s). Se mueve con el nudo.
- En las previas, el tensor del árbol B está quieto y se ve un quiebre de 3 a 4 d donde llega la cumbrera.
