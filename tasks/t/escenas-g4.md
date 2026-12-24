# Escenas de los 33, grupo 4

Cinco escenas de «En la práctica»: `colchoneta-enrollada` (rizo), `tendedero-de-argollas` (mariposa alpina), `cuerda-en-el-gancho` (adujado), `anillo-del-prusik` (pescador doble) y `anillo-de-panoleta` (cabeza de turco). Rama `claude/escenas-g4`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`. Los guiones y las salidas, en `D:/nudos/escenas-g4/`.

## Estado (24 dic)

Ninguna está en `EN_EL_VIDEO`: eso lo hace quien las encienda. Cada `escena()` se corrió por el camino del video (`arma_una.py`).

| Escena | Módulo (`nudos/escenas33/`) | Pruebas | Previa (`D:/nudos/escenas-g4/`) | Qué falta decidir |
|---|---|---|---|---|
| `colchoneta-enrollada` | `colchoneta.py` | `test_colchoneta33.py` | `colchoneta-enrollada-h/-v.mp4` | Que Gabriel la mire |
| `tendedero-de-argollas` | `argollas.py` | `test_argollas33.py` | `tendedero-de-argollas-h/-v.mp4` | Que Gabriel la mire; `alto` vertical de `carga` (2,1) y de `argollas` (2,4) |
| `cuerda-en-el-gancho` | `aduja.py` | `test_aduja33.py` | `cuerda-en-el-gancho-h/-v.mp4` | Que Gabriel la mire; una toma de cerca para el seno y la vertical de `cuerda-suelo` |
| `anillo-del-prusik` | `anillo_prusik.py` | `test_anillo_prusik33.py` | `anillo-del-prusik-h/-v.mp4`; con las tomas propuestas, `anillo-del-prusik-propuesta-h/-v.mp4` | Que Gabriel la mire; una toma para el viento y dos en vertical («Tomas propuestas») |
| `anillo-de-panoleta` | sin empezar: ver «Lo que le falta a la cabeza de turco» | | | |

## Tomas propuestas del anillo del prusik

Las aprobadas no se cambiaron. Con ellas, el viento baja la cumbrera y el nudo sale del cuadro por abajo en «anillo-en-el-viento» (22 a 26 s de la previa). Las que lo arreglan, en `D:/nudos/escenas-g4/guiones/anillo_propuesta.py`:

- `anillo-viento`, nueva, para «anillo-en-el-viento»: `{"mira": (-270.5, 1.5, 229.0), "pos": (-280.5, 23.5, 236.0), "alto": 1.65}`.
- En vertical: `anillo` con `"angosto": (-275.5, 0.0, 236.0)`, para que quepan los dos nudos al atar, y `toldo-a` con `"angosto": (-190.0, 20.0, 180.0)`, que Gabriel ya aprobó para el prusik.

## Lo que le falta a la cabeza de turco

- **Su atado no hace falta para esta escena.** Los planos aprobados muestran el anillo ya hecho: solo se mueve «subir». El anillo terminado está en `main` (`nudos/anillo.py`, el último paso de la especificación). Lo que sigue sin código es el video del paso 6, del nudo plano al anillo (`tasks/t/t8.md`), que es otra pieza.
- **La pañoleta:** enrollada, colgada por el medio de su cuello, con las dos puntas hacia abajo por dentro del anillo. La del tendedero (`lugares`, «ropa») va extendida y no sirve.
- **El gancho** en el palo de la entrada, a la altura de la toma `panoleta`: no está en la tienda (`lugares.tienda` dice que viene después).
- **«Subir»:** el anillo corre por las puntas y se queda, y la tela se junta al pasar por él.
- **El camino del video:** `video` pide el atado de `D:/nudos/cuadros/cabeza-de-turco`, que no existe. La escena tendría que armarse sin tramos, y eso toca `escenas33/__init__.py`.

## Falta para dibujarlas con luz

- El anillo del prusik se dibuja con lo de `claude/dibujo-grosor-y-lona` (los grosores y el toldo que se mueve). Al juntar las ramas, agregar `anillo-del-prusik` a `dibujo.CON_SUS_PRUSIKS`: ata sus dos prusiks.
- `comedor.py`, `esquina.py`, `roto.py` y `cumbrera.py` son copia exacta de `claude/escenas-g1`: al juntar no chocan. De `esquina.py` solo se usan `redondo`, `H` y `ANILLO_B`.
- La toalla de la mariposa ya tiene su viento en `telas33/pieza.TELAS`; falta correr su pieza. Ese archivo entra en la huella de las telas (`CODIGO`), y el grupo 1 también lo cambió: las telas ya hechas la cambian una vez, al juntar.
- Al juntar con el grupo 1, en `previa.objetos_previa` la línea del comedor está en las dos ramas: va una sola vez.
- La colchoneta del rizo no está en `nudos/lugares.py`: va en los datos de la escena.
- El almacén se dibuja sin la aduja del medio (`dibujo.SIN[...]["adujas"]`): las otras seis siguen en sus ganchos.

## Decisiones técnicas

- **Rizo.** No usa el apretado de la ficha: ahí los firmes quedan sujetos lejos y el nudo se corre 7 d, y alrededor de la colchoneta la cuerda da una vuelta cerrada. Lo aprieta la colchoneta al abrirse, como dice la voz.
- **Adujado, la mano la descuelga antes de sacar el seno.** Con la aduja en el gancho, el alambre sale por la punta, y el seno quedaría enganchado en él.
- **La aduja colgada es la del lugar,** con su cara hacia la cámara y con 20 d de chicote (en el lugar, 13): el seno lo toma casi todo para pasar por encima de la punta. Mide 456 d, y la de la ficha, 576: la aduja en manojo aprobada es más corta. Queda en el corte.
- **El seno pasa por un camino medido** (`pasar_el_seno`), y no con el motor: con el motor se trababa en los costados de la punta. Lo demás es del motor.
- **El freno de la cuerda suelta:** `visc` es por nodo, y un nodo pesa 6,5e-7 N·s²/d. Con 2e-4 la cuerda se movía como en miel; el bueno es 1e-6.
- **Pescador doble, el nudo va del lado de las tomas.** En el as de guía va detrás de la cumbrera, medio tapado. El cordino es una sola cuerda, de un chicote al otro.
- **Entre atar y apretar hay un corte** que ningún plano muestra, y ahí el cordino pasa de 203 a 154 d: lo que sale de los nudos al acomodarlos (39 cm) no cabe en el anillo. En la mano se recoge por los chicotes y se recorta. El apretado empieza con los nudos ya acomodados, y desde ahí el prusik se corre 4,5 d hacia el árbol y el cordino no cambia de largo (0,6 %).
- **Con el viento, el nudo va en la línea del prusik al ojal,** que se mueve 4 d hacia las tomas. Pegado a la cumbrera, el otro tramo del anillo lo atravesaba.
- **El chicote que espera cuelga;** en la ficha está doblado en la mesa.

## Para seguir

Desde la raíz del worktree, con `PYTHONPATH="$(pwd -W)"`, `PYTHONUTF8=1` y `OMP_NUM_THREADS=2`:

- Armar una escena: `bash D:/nudos/escenas-g4/guiones/cola_motor.sh "" <nombre> "D:/nudos/escenas-33/guiones/arma_una.py <slug> <salida.pkl> D:/nudos/cuadros/<slug>"` (espera a que haya 9 GB libres).
- La previa: `D:/nudos/escenas-g4/guiones/previa_g4.py <escena> <pkl> <salida sin .mp4> h v` (con `tira`, 12 cuadros). De cerca: `cerca.py`, y con las tomas cambiadas, `cerca_toma.py`.
