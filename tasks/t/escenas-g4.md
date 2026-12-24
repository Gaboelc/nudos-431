# Escenas de los 33, grupo 4

Cinco escenas de «En la práctica»: `colchoneta-enrollada` (rizo), `tendedero-de-argollas` (mariposa alpina), `cuerda-en-el-gancho` (adujado), `anillo-del-prusik` (pescador doble) y `anillo-de-panoleta` (cabeza de turco). Rama `claude/escenas-g4`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`. Los guiones y las salidas, en `D:/nudos/escenas-g4/`.

## Estado (24 dic)

Las cinco están armadas y sin fallas. Ninguna está en `EN_EL_VIDEO`: eso lo hace quien las encienda. Cada `escena()` se corrió por el camino del video (`arma_una.py`); la de la pañoleta, por `escenas33.aplicacion`, sin atado. **Ninguna se ha visto con luz.**

| Escena | Módulo (`nudos/escenas33/`) | Pruebas | Previa (`D:/nudos/escenas-g4/`) | Qué falta decidir |
|---|---|---|---|---|
| `colchoneta-enrollada` | `colchoneta.py` | `test_colchoneta33.py` | `colchoneta-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `tendedero-de-argollas` | `argollas.py` | `test_argollas33.py` | `tendedero-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `cuerda-en-el-gancho` | `aduja.py` | `test_aduja33.py` | `cuerda-en-el-gancho-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `anillo-del-prusik` | `anillo_prusik.py` | `test_anillo_prusik33.py` | `anillo-del-prusik-propuesta-h/-v.mp4` | Nada: **aprobada por Gabriel** («Apruebo», 24 dic), y ya en `planos.py` |
| `anillo-de-panoleta` | `panoleta.py` | `test_panoleta33.py` | `anillo-de-panoleta-h/-v.mp4` | La forma de la pañoleta: Gabriel **no aprobó** la de la previa. Espera la lámina de la forma nueva |

Todas llevan las tomas propuestas o aprobadas; en la del tendedero, el final vertical es el de antes, y el aprobado está en `tendedero-b-hoy-propuesta-v.png`. Las piezas armadas, en la misma carpeta: `rizo-3.pkl`, `argollas-5.pkl`, `aduja-final-2.pkl` y `anillo-final.pkl`; la pañoleta se arma en segundos.

## Tomas propuestas

**Todas están en `D:/nudos/escenas-g4/tomas-g4.json`,** por lugar, con sus notas. En `planos.py` ya están las de las cuatro escenas aprobadas; faltan las de la pañoleta. Las láminas «hoy | propuesta»: `colchoneta-tomas-`, `argollas-tomas-`, `aduja-tomas-` y `anillo-tomas-h/-v.png`. `propone.py` hace una lámina, y `cabe.py` mide si la cuerda cabe en el cuadro.

- **Tendedero, ya en `planos.py`:** `farol-viento`, `carga`, `argollas` y la última toma vertical, `tendedero-b`, que se mira más a lo largo, desde el lado del árbol A. Caben los dos árboles y las tres cargas en todo el viento, y la cámara queda a 690 d en vez de 1131; el horizontal no cambia. Ninguna otra escena usa esa toma. Los cuadros, con lo de `planos.py`: `tendedero-final-h/-v.png` (`guiones/tendedero_final.py`).
- **Tendedero, el paso 7:** el plano «atar» llegaba al paso 6 y se saltaba «Saca la gaza». Ahora llega al 7, como en la previa aprobada. `main` y las otras ramas dicen todavía `a="paso 6"`: al juntar, va el 7.
- **Adujado, ya en `planos.py`:** `aduja-cerca` va en «sacar el seno» y hasta 1,8 s de «deshacer», cuando ya bajó la primera vuelta. En el horizontal, `cuerda-suelo` entra a los 1,1 s de «caer», para que el gancho no quede vacío; en el vertical, al terminar. Los cortes van con la cuerda andando: `Plano.empieza` dice en qué segundo de qué fase del motor empieza el plano, y el motor no se detiene.
- **Colchoneta, ya en `planos.py`:** `colchoneta`, más de cerca y más baja, y `colchoneta-lejos` para el final. La propuesta cambiaba `entrada`, pero esa toma también es de la linterna y de la pañoleta: la aprobada va con nombre propio y `entrada` queda como estaba. En el horizontal, la espiga del palo (6 cm sobre la cumbrera) toca el borde de arriba, como en la previa.
- **Colchoneta, el plano de lejos:** dura 6,6 s y no 6,5. Con la toma nueva, la cámara sale de más cerca y se alejaba con un tirón apenas por encima del tope de `test_en_los_33_la_camara_no_se_para_ni_da_tirones` (71,4 de 71).
- **Pañoleta (de la forma que no se aprobó):** la toma `panoleta` va 19 d más arriba, para que quepa entera, con su gancho. En «por-que», `anillo-abajo-a`, `-b` y `-c`: las tres `anillo` de hoy, 11 d más abajo. Con las aprobadas, en ese plano el anillo no sale en el cuadro: miran a donde queda después de subir. `panoleta-hoy-h-tira.png` es con las de hoy, y `anillo-de-panoleta-h-tira.png`, con las propuestas.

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

## La forma nueva de la pañoleta (24 dic): espera a Gabriel

- **La primera,** la de `panoleta.py` (enrollada entera, una tira doblada sobre el gancho), no: «La pañoleta se ve rara, no tiene forma de pañoleta scout».
- **La segunda** (`panoleta-forma.png`, enrollada y lisa, con 20 cm de triángulo atrás): «Está mejor pero no está torcida como suele estar, por lo general las pañoletas se sostiene cada punta y se gira la punta sobre si misma hasta que quede solo un pedazo». No objetó la percha, el gancho, los 110 cm ni el anillo: quedan.
- **La tercera, torcida,** es la que espera: `D:/nudos/escenas-g4/panoleta-torcida.png`, con dos tamaños del pedazo de atrás, A (15 cm) y B (10 cm). La escena no se rehace hasta que apruebe una.

**Lo que dicen las guías y se ve en los videos** (solo se leyeron y miraron; nada se descargó ni se copió):

- Una punta en cada mano, la tela tensa, y las dos giran hacia el mismo lado: la tela se enrolla desde la orilla larga y las manos se corren hacia adentro. Se ve en «Rolling a Scout neckerchief» (youtube x07oVIcQxJQ), en una pañoleta azul con un ribete ancho como el nuestro. La página de la Troop 281 (Estados Unidos) lo escribe igual, y dice que el ribete queda como poste de barbero. Un foro alemán lo llama hacerla girar tomada de las puntas (se leyó en el buscador; la página no abrió).
- El ribete sube en espiral por los dos brazos, en espejo, y el medio del cuello queda liso. Se ve en cuatro videos (también slnj1eLTufA, 0qQjwUr_E5w e I7qLFpgtS68). El primero de esos tres cuenta siete vueltas.
- Las puntas terminan enrolladas y en pico, casi todas del color del ribete. No quedan abiertas ni planas, como las puse en la segunda.
- El pedazo de atrás: 10 cm en un grupo francés, una palma en el video, 12 cm en dos textos en español y 15 cm en las guías de Estados Unidos. El anillo, sin medida en ninguna: a la altura del pecho, en la guía de un grupo italiano.
- De Costa Rica no salió cómo se tuerce: el manual del uniforme no se deja leer entero en línea.

**La geometría** (`guiones/panoleta_torcida.py <salida.png> <cm>`, 40 s; usa `panoleta_forma.py`):

- El rollo lleva 7 vueltas en el cuello y mide 2,3 cm de grueso. La orilla inclinada se acaba antes cuanto más cerca de la punta, y por eso su canto da la vuelta al brazo. La malla sigue ese canto, con su escalón; el color sale de qué parte de la tela queda afuera.
- Cada punta gira 1,1 vueltas más que el medio, y esa torcedura deja tres surcos que corren con el ribete. Las 1,1 vueltas, los surcos y lo que adelgaza cada brazo son a ojo: ninguna fuente los mide.
- Con el anillo arriba, las puntas salen 15,6 cm, y nada se mete en el cordón, en el palo ni, por más de 0,03 d, en la percha. El triángulo contra los brazos solo está mirado.
- **Para la escena:** torcida, la tela es más delgada y llena el 70 % del hueco del anillo (el 61 % en la B). Dentro de él, los dos brazos se dibujan apretados contra el cordón. Con el anillo abajo van a quedar más flojos, y ahí hay que revisar que no parezca que se cae.
- El escaneo trae solo la punta de atrás: de ahí salen el ángulo (107°), el ribete (2,4 cm) y el cuadro blanco. Los 110 cm de largo son los de una pañoleta juvenil corriente; es un solo número (`B`).
- El anillo queda 2 cm más lejos del palo que en la escena de hoy, y sube lo mismo (11 d). Los brazos y las esquinas del triángulo lo siguen en cada cuadro.

## La pañoleta y su anillo

- **El anillo es el último paso de la ficha,** a la mitad: cordón de 4 mm y 2,8 cm de hueco (Gabriel, 30 nov). La tela lo llena y no lo atraviesa. Va con la cuerda clara, para que se vea sobre el rojo y el azul.
- **No pide atado** (`escenas33.SIN_ATADO`): los planos aprobados lo muestran ya hecho. El video del paso 6, del nudo plano al anillo, es otra pieza y sigue sin código (`tasks/t/t8.md`).
- **Para quien la encienda:** `video.practica` llama a `atar(modelo)` antes que a la escena, y `D:/nudos/cuadros/cabeza-de-turco` no existe. Hay que saltarse ese paso en las de `SIN_ATADO`; no lo toqué.
- **Cuelga a 1,2 d más del palo que el foco de la tienda** (`cabeza-de-turco`): con el anillo puesto, no cabía.
- **La linterna no sale en esta escena** (`dibujo.SIN`): cuelga en el mismo sitio. La tienda de las demás no cambia.

## Falta para dibujarlas con luz

- El anillo del prusik se dibuja con lo de `claude/dibujo-grosor-y-lona` (los grosores y el toldo que se mueve). Al juntar las ramas, agregar `anillo-del-prusik` a `dibujo.CON_SUS_PRUSIKS`: ata sus dos prusiks.
- `comedor.py`, `esquina.py`, `roto.py` y `cumbrera.py` son copia exacta de `claude/escenas-g1`: al juntar no chocan. De `esquina.py` solo se usan `redondo`, `H` y `ANILLO_B`.
- La toalla de la mariposa ya tiene su viento en `telas33/pieza.TELAS`; falta correr su pieza. Ese archivo entra en la huella de las telas (`CODIGO`), y el grupo 1 también lo cambió: las telas ya hechas la cambian una vez, al juntar.
- Al juntar con el grupo 1, en `previa.objetos_previa` la línea del comedor está en las dos ramas: va una sola vez.
- **La colchoneta del rizo** está en `nudos/lugares.py` (`colchoneta` y `malla_colchoneta`), con su material en `render/blender/lugares.py`. Es de espuma con relieve, de 60 × 15 cm, como el lugar aprobado; ahí no se dijo el color, y lleva el azul de la previa. Cambia de radio en cada cuadro por el camino del cuello del saco (`dibujo.telas_de`). **No se ha visto con luz:** falta el turno de la tarjeta.
- **Solo sale en su escena** (`dibujo.lugar_sin_su_nudo`): las demás de la tienda siguen como se aprobaron. Para que salga en todas, va una línea en `lugares.tienda`.
- `nudos/lugares.py` y `render/blender/lugares.py` entran en la huella de «En la práctica» de los 33 (`practica33.CODIGO`): al integrar, vencen los cuadros de las que ya están en el video. `claude/escenas-g3` y `claude/dibujo-grosor-y-lona` también los vencen, así que conviene integrar las tres antes de dibujar.
- **La pañoleta,** con la tela y el ribete de la del tendedero (`material_ropa`), y su malla por cuadro, como la colchoneta. El gancho es del tipo que ya usa el almacén.
- **El anillo del prusik, junto al ojal:** la tela y el cordino se meten hasta 0,17 d (1 mm) uno en el otro, a 1,6 d del ojal (`lona_nudo.py`). Mirarlo con luz.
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
- La previa con las tomas propuestas: `propuesta.py <escena> <pkl> <salida sin .mp4> h|v` (con `tira`, 12 cuadros). Las otras tres tienen el suyo: `aduja_mano.py`, `anillo_propuesta.py` y `panoleta_previa.py`. Todos, en `D:/nudos/escenas-g4/guiones/`.
- Con el horario y las cámaras del video o del reel: `previa_video.py <slug> <pkl> <salida.mp4> h|v [desde s] [hasta s]` (con `solo-tiempos`, no dibuja). Un minuto por cada 10 s.
- Con las tomas de `planos.py`: `previa_g4.py <escena> <pkl> <salida sin .mp4> h v`. De cerca: `cerca.py`, y con las tomas cambiadas, `cerca_toma.py`.
- `D:/nudos/escenas-33/guiones/previa33_lineas.py` dibuja un vértice de cada dos de la lona y se salta el del ojal: la esquina se ve suelta del anillo, y en la escena no lo está. `anillo_propuesta.py` lo corrige solo para esta.
