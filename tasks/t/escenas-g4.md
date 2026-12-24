# Escenas de los 33, grupo 4

Cinco escenas de «En la práctica»: `colchoneta-enrollada` (rizo), `tendedero-de-argollas` (mariposa alpina), `cuerda-en-el-gancho` (adujado), `anillo-del-prusik` (pescador doble) y `anillo-de-panoleta` (cabeza de turco). Rama `claude/escenas-g4`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`. Los guiones y las salidas, en `D:/nudos/escenas-g4/`.

## Estado (24 dic)

Las cinco están armadas y sin fallas. Ninguna está en `EN_EL_VIDEO`: eso lo hace quien las encienda. Cada `escena()` se corrió por el camino del video (`arma_una.py`); la de la pañoleta, por `escenas33.aplicacion`, sin atado. Con luz, en «Vistas con luz».

| Escena | Módulo (`nudos/escenas33/`) | Pruebas | Previa (`D:/nudos/escenas-g4/`) | Qué falta decidir |
|---|---|---|---|---|
| `colchoneta-enrollada` | `colchoneta.py` | `test_colchoneta33.py` | `colchoneta-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `tendedero-de-argollas` | `argollas.py` | `test_argollas33.py` | `tendedero-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `cuerda-en-el-gancho` | `aduja.py` | `test_aduja33.py` | `cuerda-en-el-gancho-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `anillo-del-prusik` | `anillo_prusik.py` | `test_anillo_prusik33.py` | `anillo-del-prusik-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `anillo-de-panoleta` | `panoleta.py` | `test_panoleta33.py` | `panoleta-torcida-h/-v.mp4` | La forma y las tomas. Va con la forma A, que eligió **la gestora** mientras Gabriel dormía (24 dic): él todavía no la aprueba |

Todas llevan las tomas propuestas o aprobadas; en la del tendedero, el final vertical es el de antes, y el aprobado está en `tendedero-b-hoy-propuesta-v.png`. Las piezas armadas, en la misma carpeta: `rizo-3.pkl`, `argollas-5.pkl`, `aduja-final-2.pkl` y `anillo-final.pkl`; la pañoleta se arma en segundos.

## Vistas con luz (24 dic)

Los 16 cuadros de prueba, con el color final: una `hoja.png` por escena en `D:/nudos/escenas-g4/luz/<escena>/`. Gabriel todavía no los vio. Las comparaciones para él: `luz/colchoneta-hoy-y-girado.png` y `luz/panoleta-hoy-y-prueba.png` («hoy» es la de antes de bajarla). Cómo queda la pañoleta en la escena, en tres tomas: `luz/panoleta-como-queda.png`.

- **El anillo del prusik y el tendedero de argollas, bien.** Los nudos quedan al sol y se leen. El milímetro que la tela y el cordino se meten en el ojal no se nota.
- **La cuerda en el gancho, bien,** también la negra. En el suelo, una hoja seca queda encima de la cuerda recién caída, a la derecha.
- **La colchoneta, muy oscura de cerca:** con el sol del lugar queda entera a la sombra de la tienda. **La gestora eligió girarle el sol 83°, solo en su escena** (24 dic; falta que lo vea Gabriel): le llega a 37° de la cámara, como en los amarres. Está en la rama `claude/colchoneta-sol`, encima de `claude/suite-24dic` (`dibujo.SOL`). El contraste entre la cuerda y la espuma pasa de 1,15 a 2,96, y se ve bien en sus tres tomas. Las otras siete escenas de la tienda reciben lo mismo que antes, pieza por pieza (`guiones/tienda_igual.sh`). Pasaron 1366 pruebas y ninguna falló; no se corrieron la suite entera ni las que abren Blender.
- **La pañoleta atravesaba la puerta de la tienda; ya no.** A 1,3 m, la percha y los brazos se metían hasta 3,5 d en las dos hojas enrolladas: `armar` no las medía y las previas en líneas no las dibujaban. Ahora `armar` las mide (`a_las_hojas`; si se mete, es una falla) y `previa.py` las dibuja.
  - **Va 30 d (24 cm) más abajo: lo eligió la gestora mientras Gabriel dormía (24 dic); él todavía no la aprueba.** La percha queda a 1,06 m y no a los 1,3 aprobados (`t22c.md`), con 1,03 d (0,8 cm) de aire a las hojas. Nada más cambia: la pieza es la misma, punto por punto. Bajan lo mismo sus siete tomas y el foco del nudo en `lugares.py`, que solo leen las pruebas. Las otras siete escenas de la tienda reciben lo mismo que antes (`guiones/tienda_igual.sh`). Con todo junto pasaron 1670 pruebas y ninguna falló (`pruebas-panoleta-baja.log`); no se corrieron la suite entera ni las que abren Blender.
  - Separarla del palo a la misma altura no sirve: pide 7 d y el gancho choca con el viento de la entrada.
- **El anillo de la pañoleta tampoco recibía sol.** Su escena lleva el mismo giro que la colchoneta (`dibujo.SOL`, 83), también elegido por la gestora: de cerca, de lejos y en vertical se lee entero.
- **El borde dentado encima del anillo, limpio.** Los dos brazos no se atravesaban: los puntos de la malla giran con la tela, el filo donde se tocan va derecho, y las caras lo cruzaban en zigzag. Ahora las caras siguen el filo (`panoleta._al_hilo`), y ningún punto se movió. Se mide con `guiones/panoleta_dentado.py`, y `panoleta_lupa.py` lo dibuja sin la tarjeta.

## Tomas propuestas

**Todas están en `D:/nudos/escenas-g4/tomas-g4.json`,** por lugar, con sus notas. En `planos.py` ya están las de las cuatro escenas aprobadas; faltan las de la pañoleta. Las láminas «hoy | propuesta»: `colchoneta-tomas-`, `argollas-tomas-`, `aduja-tomas-` y `anillo-tomas-h/-v.png`. `propone.py` hace una lámina, y `cabe.py` mide si la cuerda cabe en el cuadro.

- **Tendedero, ya en `planos.py`:** `farol-viento`, `carga`, `argollas` y la última toma vertical, `tendedero-b`, que se mira más a lo largo, desde el lado del árbol A. Caben los dos árboles y las tres cargas en todo el viento, y la cámara queda a 690 d en vez de 1131; el horizontal no cambia. Ninguna otra escena usa esa toma. Los cuadros, con lo de `planos.py`: `tendedero-final-h/-v.png` (`guiones/tendedero_final.py`).
- **Tendedero, el paso 7:** el plano «atar» llegaba al paso 6 y se saltaba «Saca la gaza». Ahora llega al 7, como en la previa aprobada. `main` y las otras ramas dicen todavía `a="paso 6"`: al juntar, va el 7.
- **Adujado, ya en `planos.py`:** `aduja-cerca` va en «sacar el seno» y hasta 1,8 s de «deshacer», cuando ya bajó la primera vuelta. En el horizontal, `cuerda-suelo` entra a los 1,1 s de «caer», para que el gancho no quede vacío; en el vertical, al terminar. Los cortes van con la cuerda andando: `Plano.empieza` dice en qué segundo de qué fase del motor empieza el plano, y el motor no se detiene.
- **Colchoneta, ya en `planos.py`:** `colchoneta`, más de cerca y más baja, y `colchoneta-lejos` para el final. La propuesta cambiaba `entrada`, pero esa toma también es de la linterna y de la pañoleta: la aprobada va con nombre propio y `entrada` queda como estaba. En el horizontal, la espiga del palo (6 cm sobre la cumbrera) toca el borde de arriba, como en la previa.
- **Colchoneta, el plano de lejos:** dura 6,6 s y no 6,5. Con la toma nueva, la cámara sale de más cerca y se alejaba con un tirón apenas por encima del tope de `test_en_los_33_la_camara_no_se_para_ni_da_tirones` (71,4 de 71).
- **Pañoleta torcida, sin aprobar, pero ya en `planos.py`** (rama `claude/panoleta-torcida`; lo pidió la gestora): `panoleta` se aleja un poco y sube 22 d, para que quepa entera, con su percha y sus puntas (las siete, 30 d más abajo desde el 24 dic). En «por-que», `anillo-abajo-a`, `-b` y `-c`, porque el anillo todavía está en las puntas. `anillo-a`, `-b` y `-c` se corren 3,6 d hacia afuera del palo, con el anillo.

**El anillo del prusik, ya en `planos.py`.** Con las de antes, el viento baja la cumbrera y el nudo sale del cuadro por abajo en «anillo-en-el-viento» (22 a 26 s de la previa). Las que lo arreglan, en `D:/nudos/escenas-g4/guiones/anillo_propuesta.py`:

- `anillo-viento`, nueva, para «anillo-en-el-viento» y para el «por-que» del reel largo, que también va con viento: `{"mira": (-270.5, 1.5, 229.0), "pos": (-280.5, 23.5, 236.0), "alto": 1.65}`.
- En vertical: `anillo` con `"angosto": (-275.5, 0.0, 236.0)`, para que quepan los dos nudos al atar, y `toldo-a` con `"angosto": (-190.0, 20.0, 180.0)`, que Gabriel ya aprobó para el prusik; es la misma línea de `claude/escenas-juntas`.
- Los cuadros, con lo de `planos.py`: `prusik-final-h/-v.png` y `colchoneta-final-h/-v.png` (`guiones/aprobadas_2.py prusik|rizo`).

## Tiempos con la voz

Con la voz estimada (`planos.horario`; `D:/nudos/escenas-g4/guiones/tiempos.py <slug> <pkl>`):

- **Tendedero, 45,3 s:** los pide la voz. Dura lo mismo sin contar el motor.
- **Rizo, 37 s.**
- **Adujado, 37,8 s,** con las velocidades aprobadas: «sacar el seno» a 1,5, «deshacer» a 2 y «caer» a velocidad real (`D:/nudos/escenas-g4/guiones/aduja_planos.py`). Todo a velocidad real duraba 41 s, y la mano terminaba 4,4 s después de la última palabra.
- **Adujado, el sonido de la cuerda:** `Horario.real` solo hace sonar lo que va a velocidad real. «Sacar el seno» y «deshacer» quedan sin el suyo; suena «caer».
- **Pañoleta, 34,8 s.**

## Los saltos que encontró el grupo 2 (24 dic)

Los midió la sesión de las telas con el horario y la cámara del video. Quitados en `planos.py` y en `argollas.py`:

- **Mariposa, plano «argollas», y pescador doble, plano «por-que»:** la espera del motor mostraba el final de la fase anterior, y la cuerda cambiaba de golpe. Ahora van con `espera=0.0`, y el cambio cae en el corte.
- **Los dos reels de la mariposa:** la taza y el farol aparecían de la nada, porque la toma `carga` aprobada ve más abajo en el vertical. La mano los trae desde el costado (`argollas.DE_LADO`): la taza, 30 d hacia A, y el farol, 50 hacia B. En el horizontal entran desde abajo, algo más inclinados. Los cuadros, antes y ahora: `cargas-entran-v.png` y `-h.png`.
- `argollas-5.pkl` es `argollas-4.pkl` con esa entrada (`guiones/argollas_5.py`), sin volver a correr el motor. Las previas enteras del tendedero son de antes de esto; el rato de las cargas, con el horario y las cámaras del video, está en `tendedero-cargas-h.mp4` y `-v.mp4` (el vertical es el reel corto entero).
- **Queda, y casi no se nota:** en «las otras argollas», la gaza de la argolla 3 da un tirón de 13 d en un cuadro del motor (3297 a 3299), a 4 veces la velocidad.

## El rizo nuevo (24 dic)

Los pasos 2 y 4, arreglados por el atado y aprobados por Gabriel («Sí, cámbialos», 24 dic). La pieza está en `D:/nudos/atar-33/sesion/sello-23dic/cuadros-aparte/rizo-24dic`, mientras no pase a `D:/nudos/cuadros/rizo`. La escena se armó con ella (`rizo-3.pkl`), sin fallas. La onda de la punta derecha ya no está, y en el paso 5 no se ven ondas entre los cuadros 183 y 244. En el paso 4, unos 3 cuadros de la previa, la punta izquierda se dobla en gancho para dejar pasar a la otra: viene del atado (`rizo-3-paso4.png`).

## La pañoleta torcida (24 dic): espera a Gabriel

- **La primera** (enrollada entera, una tira doblada sobre el gancho), no: «La pañoleta se ve rara, no tiene forma de pañoleta scout».
- **La segunda** (`panoleta-forma.png`, enrollada y lisa, con 20 cm de triángulo atrás): «Está mejor pero no está torcida como suele estar, por lo general las pañoletas se sostiene cada punta y se gira la punta sobre si misma hasta que quede solo un pedazo». No objetó la percha, el gancho, los 110 cm ni el anillo: quedan.
- **La tercera, torcida** (`panoleta-torcida.png`), tiene dos tamaños del pedazo de atrás: A, 15 cm, y B, 10 cm. **La gestora eligió la A mientras Gabriel dormía; no es una aprobación suya.** Con ella se rehízo la escena. No se junta con nada hasta que él la apruebe.
- **Lo que ve él:** `panoleta-torcida-h/-v.mp4` (34,8 s, con la voz estimada, ya más baja y con las hojas de la puerta; los de antes, `-h-antes` y `-v-antes`), `luz/panoleta-como-queda.png` y `panoleta-momentos.png`.

**Lo que dicen las guías y se ve en los videos** (solo se leyeron y miraron; nada se descargó ni se copió):

- Una punta en cada mano, la tela tensa, y las dos giran hacia el mismo lado: la tela se enrolla desde la orilla larga y las manos se corren hacia adentro. Se ve en «Rolling a Scout neckerchief» (youtube x07oVIcQxJQ), en una pañoleta azul con un ribete ancho como el nuestro. La página de la Troop 281 (Estados Unidos) lo escribe igual, y dice que el ribete queda como poste de barbero. Un foro alemán lo llama hacerla girar tomada de las puntas (se leyó en el buscador; la página no abrió).
- El ribete sube en espiral por los dos brazos, en espejo, y el medio del cuello queda liso. Se ve en cuatro videos (también slnj1eLTufA, 0qQjwUr_E5w e I7qLFpgtS68). El primero de esos tres cuenta siete vueltas.
- Las puntas terminan enrolladas y en pico, casi todas del color del ribete. No quedan abiertas ni planas, como las puse en la segunda.
- El pedazo de atrás: 10 cm en un grupo francés (leído en el resumen del buscador), una palma en el video, 12 cm en dos textos en español y 15 cm en las guías de Estados Unidos. El anillo, sin medida en ninguna: a la altura del pecho, en la guía de un grupo italiano.
- De Costa Rica no salió cómo se tuerce: el manual del uniforme no se deja leer entero en línea.

**La geometría** (`panoleta.py`; la escena se arma en unos 15 s):

- **La B es un número:** `ATRAS = 12.5` en vez de `18.75`. Se armó entera, sin fallas.
- El rollo mide 2,4 cm de grueso en el cuello. La orilla inclinada se acaba antes cuanto más cerca de la punta, y por eso su canto da la vuelta al brazo. La malla sigue ese canto, con su escalón, y la uv dice qué parte de la tela queda afuera.
- Cada punta gira 1,1 vueltas más que el medio, y esa torcedura deja tres surcos que corren con el ribete. Las 1,1 vueltas, los surcos y lo que adelgaza cada brazo son a ojo: ninguna fuente los mide.
- **Dos cambios sobre la lámina de la A.** Los brazos son más gruesos junto al anillo (2 cm, y eran 1,7): con los de la lámina, el anillo quedaba flojo. Y el rollo toma un poco más de tela en las esquinas del triángulo, que colgaban como dos tiras.
- **El anillo aprieta:** los dos brazos juntos miden 1,18 veces su hueco abajo y 1,42 arriba. Arriba lo llenan entero; abajo, unos dos tercios, y se ve un poco de aire adelante y atrás. Por eso sube y se queda donde el brazo es más grueso.
- Las puntas salen 8 cm al empezar y 16 al terminar. Nada se mete en el cordón (0,03 d de aire), en la percha (0,14) ni en el palo.
- **El triángulo** es una tela que cae con su peso, con el anillo abajo y con el anillo arriba; mientras sube, va de una a la otra. Se estira hasta 8 %. No se mide contra los brazos: siempre queda detrás del rollo.
- El escaneo trae solo la punta de atrás: de ahí salen el ángulo (107°), el ribete (2,4 cm) y el cuadro blanco. Los 110 cm de largo son los de una pañoleta juvenil corriente (`ANCHO`).

## La pañoleta y su anillo

- **El anillo es el último paso de la ficha,** a la mitad: cordón de 4 mm y 2,8 cm de hueco (Gabriel, 30 nov). La tela lo llena y no lo atraviesa. Va con la cuerda clara, para que se vea sobre el rojo y el azul.
- **No pide atado** (`escenas33.SIN_ATADO`): los planos aprobados lo muestran ya hecho. El video del paso 6, del nudo plano al anillo, es otra pieza y sigue sin código (`tasks/t/t8.md`).
- **Para quien la encienda:** `video.practica` llama a `atar(modelo)` antes que a la escena, y `D:/nudos/cuadros/cabeza-de-turco` no existe. Hay que saltarse ese paso en las de `SIN_ATADO`; no lo toqué.
- **El anillo cuelga a 5,6 d del palo** (4,5 cm), para que el triángulo quepa entre los dos. La altura y el recorrido son los de antes: sube 11 d.
- **La linterna no sale en esta escena** (`dibujo.SIN`): cuelga en el mismo sitio. La tienda de las demás no cambia.

## Falta para dibujarlas con luz

- El anillo del prusik se dibuja con lo de `claude/dibujo-grosor-y-lona` (los grosores y el toldo que se mueve). Al juntar las ramas, agregar `anillo-del-prusik` a `dibujo.CON_SUS_PRUSIKS`: ata sus dos prusiks.
- `comedor.py`, `esquina.py`, `roto.py` y `cumbrera.py` son copia exacta de `claude/escenas-g1`: al juntar no chocan. De `esquina.py` solo se usan `redondo`, `H` y `ANILLO_B`.
- La toalla de la mariposa ya tiene su viento en `telas33/pieza.TELAS`; falta correr su pieza. Ese archivo entra en la huella de las telas (`CODIGO`), y el grupo 1 también lo cambió: las telas ya hechas la cambian una vez, al juntar.
- Al juntar con el grupo 1, en `previa.objetos_previa` la línea del comedor está en las dos ramas: va una sola vez.
- **La colchoneta del rizo** está en `nudos/lugares.py` (`colchoneta` y `malla_colchoneta`), con su material en `render/blender/lugares.py`. Es de espuma con relieve, de 60 × 15 cm, como el lugar aprobado; ahí no se dijo el color, y lleva el azul de la previa. Cambia de radio en cada cuadro por el camino del cuello del saco (`dibujo.telas_de`).
- **Solo sale en su escena** (`dibujo.lugar_sin_su_nudo`): las demás de la tienda siguen como se aprobaron. Para que salga en todas, va una línea en `lugares.tienda`.
- `nudos/lugares.py` y `render/blender/lugares.py` entran en la huella de «En la práctica» de los 33 (`practica33.CODIGO`): al integrar, vencen los cuadros de las que ya están en el video. `claude/escenas-g3` y `claude/dibujo-grosor-y-lona` también los vencen, así que conviene integrar las tres antes de dibujar.
- **La pañoleta torcida** ya tiene sus piezas para la luz (24 dic, rama `claude/panoleta-torcida`, sobre `claude/escenas-juntas`), para la A y para la B: la percha de madera (`percha`, un tipo nuevo de `lugares.TIPOS`), sus alambres, el cuadro blanco y el ribete de 3 d solo en los dos lados cortos (`material_ropa(..., torcida=)`). El color de cada punto es el de `panoleta.que_color`: lo cuida `test_la_panoleta_torcida_lleva_su_ribete_y_su_cuadro…`.
- **Lo demás sale igual:** `guiones/materiales_igual.py` compara `render/blender/lugares.py` pieza por pieza y los nodos de las cuatro prendas del tendedero, uno por uno; `guiones/lugares_igual.py`, cada objeto de los lugares de las 33 escenas (de 1608 piezas cambian cuatro, las de la pañoleta). Ninguno abre Blender.
- **Pruebas de esta rama** (24 dic): 1580 pasaron y ninguna falló, en las escenas, los planos, los lugares y los saltos; 33 se saltaron: 32 buscan saltos en una «En la práctica» que no está guardada con este código, y una ata con el motor. No se corrieron la suite entera ni las que abren Blender.
- **Los cuadros con luz de prueba:** `guiones/cuadros_luz.py preparar [escena…]` arma los lotes en `luz/<escena>/`, sin Blender, y `dibujar` los hace dentro del candado (`CON_CANDADO=1`). Son 4 de la pañoleta y 3 de cada una de las otras cuatro.
- **El anillo del prusik, junto al ojal:** la tela y el cordino se meten hasta 0,17 d (1 mm) uno en el otro, a 1,6 d del ojal (`lona_nudo.py`). Con luz no se nota.
- El almacén se dibuja sin la aduja del medio (`dibujo.SIN[...]["adujas"]`): las otras seis siguen en sus ganchos.

## Decisiones técnicas

- **Rizo.** No usa el apretado de la ficha: ahí los firmes quedan sujetos lejos y el nudo se corre 7 d, y alrededor de la colchoneta la cuerda da una vuelta cerrada. Lo aprieta la colchoneta al abrirse, como dice la voz.
- **Adujado, la mano la descuelga antes de sacar el seno.** Con la aduja en el gancho, el alambre sale por la punta, y el seno quedaría enganchado en él.
- **La aduja colgada es la del lugar,** con su cara hacia la cámara y con 20 d de chicote (en el lugar, 13): el seno lo toma casi todo para pasar por encima de la punta. Mide 456 d, y la de la ficha, 576: la aduja en manojo aprobada es más corta. Queda en el corte.
- **El seno pasa por un camino medido** (`pasar_el_seno`), y no con el motor: con el motor se trababa en los costados de la punta. Lo demás es del motor.
- **El seno, al caer detrás, se abre un poco más** (`DEVUELVE`): antes devolvía cuerda y la volvía a tomar, y la punta del chicote subía 5 d en tres cuadros.
- **El freno de la cuerda suelta:** `visc` es por nodo, y un nodo pesa 6,5e-7 N·s²/d. Con 2e-4 la cuerda se movía como en miel; el bueno es 1e-6.
- **Pescador doble, el nudo va del lado de las tomas.** En el as de guía va detrás de la cumbrera, medio tapado. El cordino es una sola cuerda, de un chicote al otro.
- **Entre atar y apretar hay un corte** que ningún plano muestra, y ahí el cordino pasa de 203 a 154 d: lo que sale de los nudos al acomodarlos (39 cm) no cabe en el anillo. En la mano se recoge por los chicotes y se recorta. El apretado empieza con los nudos ya acomodados, y desde ahí el prusik se corre 4,5 d hacia el árbol y el cordino no cambia de largo (0,6 %).
- **Con el viento, el nudo va en la línea del prusik al ojal,** que se mueve 4 d hacia las tomas. Pegado a la cumbrera, el otro tramo del anillo lo atravesaba.
- **El chicote que espera cuelga;** en la ficha está doblado en la mesa.

## Para seguir

Desde la raíz del worktree, con `PYTHONPATH="$(pwd -W)"`, `PYTHONUTF8=1` y `OMP_NUM_THREADS=2`:

- Armar una escena: `bash D:/nudos/escenas-g4/guiones/cola_motor.sh "" <nombre> "D:/nudos/escenas-33/guiones/arma_una.py <slug> <salida.pkl> D:/nudos/cuadros/<slug>"` (espera a que haya 9 GB libres).
- La previa con las tomas propuestas: `propuesta.py <escena> <pkl> <salida sin .mp4> h|v` (con `tira`, 12 cuadros). Las otras tres tienen el suyo: `aduja_mano.py`, `anillo_propuesta.py` y `panoleta_previa_3.py` (lee `panoleta-3.pkl`, que hace `panoleta_3.py`). Todos, en `D:/nudos/escenas-g4/guiones/`.
- Con el horario y las cámaras del video o del reel: `previa_video.py <slug> <pkl> <salida.mp4> h|v [desde s] [hasta s]` (con `solo-tiempos`, no dibuja). Un minuto por cada 10 s.
- Con las tomas de `planos.py`: `previa_g4.py <escena> <pkl> <salida sin .mp4> h v`. De cerca: `cerca.py`, y con las tomas cambiadas, `cerca_toma.py`.
- `D:/nudos/escenas-33/guiones/previa33_lineas.py` dibuja un vértice de cada dos de la lona y se salta el del ojal: la esquina se ve suelta del anillo, y en la escena no lo está. `anillo_propuesta.py` lo corrige solo para esta.
