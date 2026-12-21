# Los nudos que todavía no atan

## Objetivo

Que los ocho nudos de una cuerda que todavía no atan con el motor aten sin fallas con `prueba-atar <slug> --sin-video`, para que T19 pueda dibujar los 36 videos de una sola vez. Es lo que más atrasa los videos finales.

Gabriel (21 dic): «Es que quiero terminar esto lo más pronto posible, entonces me gustaría acelerar las cosas», y «Acelera con este plan, con las sesiones nuevas como te dije». En `docs/decisiones.md`, «Acelerar: varias sesiones con el motor a la vez, y sesiones nuevas».

## Estado

Abierta el 21 dic. Sale de `tasks/t/atado-33.md`, que sigue siendo de la sesión del atado (la liberación y el fugitivo): esta sesión no lo edita, lo lee. El atado de los 33 con `main` en a870ea1 (20 dic, `D:/nudos/atar-33/integrar-19dic/atado/resumen.txt` y los registros de cada nudo al lado) dio:

| Nudo | Resultado el 20 dic | Lo que se sabe |
|---|---|---|
| tensor | 19 fallas | El 2 y el 4 atan en la rama del atado con la gaza por el chicote y metiendo la punta del lazo; el 5 ata; mira «El paso 2 del tensor» y «El paso 4 del tensor» en `tasks/t/atado-33.md` |
| adujado | 21 fallas | Un paso agrega menos cuerda que la cola en la mano y la unión (paso 6; `tasks/t/t19.md`, «El atado de los 33») |
| ocho doble | 20 fallas | El 4 aprieta el nudo mientras pasa el seno |
| refuerzo de cabo | llega al tope (150 min) sin salida | Un paso agrega menos cuerda que la cola en la mano y la unión (paso 3) |
| mariposa alpina | sin salida | Un cruce al revés en los dos pasos: atarlo pide que la cuerda se atraviese |
| silla de bombero | sin salida | Lo mismo |
| arnés de hombre | sin salida | Lo mismo |
| as de guía español | `TrazadoError`: el cruce de 45,8 y 111,5 d está al revés en los dos pasos | Lo mismo |

El prusik no es de esta sesión (va en dos cuerdas). La cabeza de turco y la eslinga de barril no se atan aquí.

### Lo hecho (21 dic, rama `claude/no-atan-bb76b7`, 6bd2cc5 y edc9008)

**Ningún cruce de la especificación cambia.** En los cuatro «del cruce al revés», las etiquetas están en el mismo lugar y con el mismo encima en A y en B. El error era de la guía «firme»: cada nodo iba en línea recta, y un cruce que la cuerda tiene que recorrer se arrastraba hasta el lugar de otro.

| Nudo | `prueba-atar --sin-video` | Qué cambió en `nudos/animar.py` |
|---|---|---|
| arnés de hombre | **0 fallas** (44 s) | Pasos 4 y 5: la cuerda que corre por su camino (`_corrimiento`, `_tramo_largo_firme(deslizar=…)`), con los cruces de A y B como anclas (`_anclas_de_cruces`); el 5, en `FIRME_CORRE`. |
| mariposa alpina | **0 fallas** (18 min) | El 5, con la cuerda que corre; el 6, al revés como el 3 de la margarita (`FIRME_AL_FINAL`), y `_tramo_al_reves` prueba la cuerda que corre; el 7, en `FIRME_CORRE`. |
| adujado | **0 fallas** (7 min) | El 3, con la cuerda que corre desde la mano por debajo del extremo (`REHACE_CORRE`, `_corrimiento_rehace`): antes, dos senos se atravesaban y la punta saltaba 0,67 d. El 6, con la mano que recoge (`RECOGE`). |
| refuerzo de cabo | **0 fallas** (4 min) | El 3: el extremo corto se dobla hacia atrás como una página, por encima del cabo (`REHACE_DOBLA`, `_doblez`). En línea recta pasaba por dentro del cabo y de las vueltas, y por eso llegaba al tope de 150 min. |
| as de guía español | 61 fallas | El 7 ya ata. Ahora se ven los pasos 2, 4, 5 y 6; la guía del 2 es la misma que en `main`. En el 2, el cruce nace corriendo más de 1 d por cuadro y `_seguir_cruces` (`salto` = 1) lo toma como dos, con encimas contrarios; con `salto` = 2 la guía queda bien, pero el motor queda peor (5,40 d), y para todos movería también la margarita 6 y la silla 2, 3 y 7. En el 4 y el 6 la cuerda corre 28 y 55 d por el nudo y las alturas se apilan hasta 34 d; con la cuerda que corre, siguen apiladas y la guía se estira. |
| tensor | 19 fallas (el 3) | Sin cambio. En la guía nace primero un cruce de paso con el otro tramo encima, y el motor lo convierte en el cruce 2. Probado y descartado: el paso al revés, con el chicote como firme (igual: 19 fallas) y el encima contrario en los cruces de paso (peor: 3,84 d). |
| ocho doble | 20 fallas (el 4) | Sin cambio. Probado y descartado: el seno más abierto (peor: 10,65 d). |
| silla de bombero | 20 fallas (el 4) | La cuerda que corre le da guía (antes, `TrazadoError`), pero el cruce 8 queda al revés (2,87 d). Cada gaza tendría que tirar la cuerda desde su lado. |

Comprobado: las huellas de las guías de los 36 (los libres y las 7 plantillas) son iguales a las de `main` en 125 pasos, y cambian solo los pasos de arriba. `referencia` y `comparar` del arnés y la mariposa contra `main`: 2 de 2 iguales. Las pruebas: `test_corre_por_su_camino.py` (nueva), `test_largo_fijo.py`, `test_plantilla_largo_fijo.py`, `test_dos_cuerdas.py` y `test_puno_de_mono.py` pasan. Las salidas, en `D:/nudos/no-atan/` (las tiras de antes y ahora, en `tiras/`).

## Para la próxima sesión

1. Lee `tasks/t/atado-33.md` hasta «Archivos y órdenes» (en `main`), la tabla de `tasks/t/t19.md` («El atado de los 33») y los registros del 20 dic de estos ocho nudos.
2. Empieza por los que fallan por pocos pasos (ocho doble, tensor, adujado) y después el refuerzo. Los cuatro del cruce al revés casi seguro piden cambiar la especificación: **cada cruce que haya que cambiar se le pregunta a Gabriel con su imagen, por la gestora, de a uno**, con tu recomendación.
3. Un nudo a la vez mientras iteras. Cuando un nudo ata entero, `referencia` y `comparar` de ese nudo contra `main`, y ningún nudo hecho se mueve.
4. Haz el cambio más chico. Si tocas `nudos/animar.py` o el motor, comprueba que los nudos que ya atan siguen atando (los tres pilotos, el amarre redondo y el trípode, y los de 0 fallas del 20 dic): eso lo da `referencia`/`comparar` y, antes de integrar, el atado de los 33 con la ventana de la gestora.

## Qué falta

- [x] Adujado y refuerzo de cabo atan sin fallas (21 dic).
- [ ] Ocho doble (el 4) y tensor (el 3) atan sin fallas.
- [x] Mariposa alpina, silla de bombero, arnés de hombre y as de guía español: el diagnóstico de cada cruce (ninguno cambia; 21 dic). Atan la mariposa y el arnés.
- [ ] Silla de bombero (el 4) y as de guía español (2, 4, 5 y 6) atan sin fallas.
- [ ] `referencia` y `comparar` de cada nudo arreglado: el arnés y la mariposa, iguales; el adujado y el refuerzo, en la fila del candado.
- [ ] Una previa por nudo cuando ate (960 × 540), mandada a la gestora con su tira: el arnés, mandada (21 dic); la mariposa, el adujado y el refuerzo, en la fila del candado.

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`.
- `D:/nudos/atar-33/correr-rama.ps1 -Raiz <worktree> -Sal <carpeta> -Solo <nudo,nudo> -Juntos <n> -Minutos <tope>`: varios nudos con el motor.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/animar.py`, `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- **La máquina:** esta sesión ata hasta 3 nudos a la vez (CLAUDE.md, la regla del 21 dic); antes de lanzar, la memoria libre (con menos de 6 GB, espera). La tarjeta, solo dentro del candado de videos-scout. Desde un worktree, usa el venv de A: con `PYTHONPATH` al worktree e imprime `nudos.__file__` para comprobar que corre tu código (`docs/entorno.md`, los worktrees).
- Las salidas grandes, en `D:/nudos/no-atan/`.
- `referencia` imprime con Blender: va dentro del candado, como las previas.
- Los commits, en tu rama; la gestora integra. Nunca force push. Todo en español.
