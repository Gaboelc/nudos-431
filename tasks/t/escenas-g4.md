# Escenas de los 33, grupo 4

Cinco escenas de «En la práctica»: `colchoneta-enrollada` (rizo), `tendedero-de-argollas` (mariposa alpina), `cuerda-en-el-gancho` (adujado), `anillo-del-prusik` (pescador doble) y `anillo-de-panoleta` (cabeza de turco). Rama `claude/escenas-g4`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`. Los guiones y las salidas, en `D:/nudos/escenas-g4/`.

## Estado (24 dic)

Ninguna está en `EN_EL_VIDEO`: eso lo hace quien las encienda. Cada `escena()` se corrió por el camino del video (`arma_una.py`).

| Escena | Módulo (`nudos/escenas33/`) | Pruebas | Previa (`D:/nudos/escenas-g4/`) | Qué falta decidir |
|---|---|---|---|---|
| `colchoneta-enrollada` | `colchoneta.py` | `test_colchoneta33.py` | `colchoneta-enrollada-h/-v.mp4` | Que Gabriel la mire |
| `tendedero-de-argollas` | `argollas.py` | `test_argollas33.py` | `tendedero-de-argollas-h/-v.mp4` | Que Gabriel la mire; `alto` vertical de `carga` (2,1) y de `argollas` (2,4) |
| `cuerda-en-el-gancho` | `aduja.py` | `test_aduja33.py` | `cuerda-en-el-gancho-h/-v.mp4` | Que Gabriel la mire; una toma de cerca para el seno y la vertical de `cuerda-suelo` |
| `anillo-del-prusik` | sin empezar | | | |
| `anillo-de-panoleta` | sin empezar: espera el atado sellado | | | |

## Falta para dibujarlas con luz

- La colchoneta del rizo no está en `nudos/lugares.py`: va en los datos de la escena.
- El viento de la mariposa: su línea en `mece33.VIENTOS`.
- El almacén se dibuja sin la aduja del medio (`dibujo.SIN[...]["adujas"]`): las otras seis siguen en sus ganchos.

## Decisiones técnicas

- **Rizo.** No usa el apretado de la ficha: ahí los firmes quedan sujetos lejos y el nudo se corre 7 d, y alrededor de la colchoneta la cuerda da una vuelta cerrada. Lo aprieta la colchoneta al abrirse, como dice la voz.
- **Adujado, la mano la descuelga antes de sacar el seno.** Con la aduja en el gancho, el alambre sale por la punta, y el seno quedaría enganchado en él.
- **La aduja colgada es la del lugar,** con su cara hacia la cámara y con 20 d de chicote (en el lugar, 13): el seno lo toma casi todo para pasar por encima de la punta. Mide 456 d, y la de la ficha, 576: la aduja en manojo aprobada es más corta. Queda en el corte.
- **El seno pasa por un camino medido** (`pasar_el_seno`), y no con el motor: con el motor se trababa en los costados de la punta. Lo demás es del motor.
- **El freno de la cuerda suelta:** `visc` es por nodo, y un nodo pesa 6,5e-7 N·s²/d. Con 2e-4 la cuerda se movía como en miel; el bueno es 1e-6.

## Para seguir

Desde la raíz del worktree, con `PYTHONPATH="$(pwd -W)"`, `PYTHONUTF8=1` y `OMP_NUM_THREADS=2`:

- Armar una escena: `bash D:/nudos/escenas-g4/guiones/cola_motor.sh "" <nombre> "D:/nudos/escenas-33/guiones/arma_una.py <slug> <salida.pkl> D:/nudos/cuadros/<slug>"` (espera a que haya 9 GB libres).
- La previa: `D:/nudos/escenas-g4/guiones/previa_g4.py <escena> <pkl> <salida sin .mp4> h v` (con `tira`, 12 cuadros). De cerca: `cerca.py`, y con las tomas cambiadas, `cerca_toma.py`.
