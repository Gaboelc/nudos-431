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

### Lo hecho (21 dic, rama `claude/no-atan-bb76b7`, de 6bd2cc5 a acfe01e)

**Ningún cruce de la especificación cambia.** En los cuatro «del cruce al revés», las etiquetas están en el mismo lugar y con el mismo encima en A y en B. El error era de la guía «firme»: cada nodo iba en línea recta, y un cruce que la cuerda tiene que recorrer se arrastraba hasta el lugar de otro.

| Nudo | `prueba-atar --sin-video` | Qué cambió en `nudos/animar.py` |
|---|---|---|
| arnés de hombre | **0 fallas** (44 s) | Pasos 4 y 5: la cuerda que corre por su camino (`_corrimiento`, `_tramo_largo_firme(deslizar=…)`), con los cruces de A y B como anclas (`_anclas_de_cruces`); el 5, en `FIRME_CORRE`. |
| mariposa alpina | **0 fallas** (12 min, 3102 cuadros) | El 2, con el barrido aunque gire más de `BARRIDO_MAX` (`BARRER`): nodo a nodo la guía se encogía un 36 % y el motor enrollaba la cola (se vio en la primera previa; ya pasaba en `main`). El 5, con la cuerda que corre; el 6, al revés como el 3 de la margarita (`FIRME_AL_FINAL`), y `_tramo_al_reves` prueba la cuerda que corre; el 7, en `FIRME_CORRE`. |
| adujado | **0 fallas** (15 min) | El 3, con la cuerda que corre desde la mano por debajo del extremo (`REHACE_CORRE`, `_corrimiento_rehace`), armada con los ángulos mezclados (`_corre_por_angulos`): antes, dos senos se atravesaban y la punta saltaba 0,67 d, y mezclando los lugares los senos se ondulaban. El 6, con la mano que recoge (`RECOGE`). |
| refuerzo de cabo | **0 fallas** (7 min) | El 3: el extremo corto se dobla hacia atrás como una página, por encima del cabo (`REHACE_DOBLA`, `_doblez`), con A girada hacia adelante y B hacia atrás en el mismo giro (cada tramo, de 0,89 a 1,16 h). En línea recta pasaba por dentro del cabo y de las vueltas, y por eso llegaba al tope de 150 min. |
| as de guía español | faltan el 4, el 5 y el 6 | El 7 ya ata. **El 2 ata (f2e441d)**: antes, el cruce nacía corriendo más de 1 d por cuadro y `_seguir_cruces` lo tomaba como dos, con encimas contrarios (con `salto` = 2 el motor quedaba a 5,40 d). Ahora `_tramo_largo_torcer` (marca `TORCER_LAZO`, solo el español 2) hace dar media vuelta a lo de más allá del cuello sobre el eje del seno, levantado lo justo, y los firmes se cruzan en el cuello: 0 fallas, a 0,025 d. Huellas: 139 de 140 iguales. En el 4 y el 6 la cuerda corre 28 y 55 d por el nudo y las alturas se apilan hasta 34 d; con la cuerda que corre, siguen apiladas y la guía se estira. |
| tensor | **0 fallas** (a119d22) | El 3 ata (a 0,016 d de la pose; largo de 0,9989 a 0,9996). «Haz un lazo del otro lado»: la cuerda del lazo entra por el chicote, como en el 2, pero el arco del lazo a la cola también cambia (el lazo mide 14 d y la cola corre 25), y la gaza por el chicote no lo tomaba; por la punta, el motor terminaba a 1,12 d. `_tramo_largo_gaza_con_arco` (marca `GAZA_CON_ARCO`, solo el tensor 3) lo parte en dos: primero el arco se acomoda y la cola corre sin el lazo, y después la gaza de siempre. El tensor entero con `prueba-atar`: 0 fallas en 31 min. Huellas: 139 de 140 iguales; cambia solo el tensor 3. |
| ocho doble | 20 fallas (el 4); con la pose intermedia, **0** (solo el paso 4, en un script) | El paso 4 pasa el seno y aprieta a la vez: la guía cerraba la vuelta antes de que pasara el seno (76 cambios de encima). Con una pose intermedia del video (el trazado del paso 4 con `vuelta-abierta-ida/regreso`, la de los pasos 2 y 3), el seno pasa por la vuelta abierta (guía del seno, 6 cambios) y después la vuelta se cierra mientras el firme sale 4,4 d por su camino (`_tramo_largo_firme` con `deslizar` de `_corrimiento_rehace`, ningún cambio). La guía del seno llegaba al final estirada un 29 % (también sin la intermedia: el largo pasaba de 1,005); con `B.corre`, llega corriendo la cuerda (`_corre_al_final`, 6837246). Resultado: 0 fallas, largo hasta 1,0025, a 0,03 d de la pose. Falta llevar la intermedia al código: necesita el campo `video.intermedias` en la especificación, que espera la respuesta de Gabriel (cambio del formato). El script: `ocho4_motor_c.py` en el scratchpad. |
| silla de bombero | 20 fallas (el 4) | La cuerda que corre le da guía (antes, `TrazadoError`), pero el cruce 8 queda al revés (2,87 d). Con el detector del prusik (`nudos.atraviesa.en_la_guia`, f16d77e): la pata de arriba de la gaza derecha (`pata-ar-d`) pasa por el cruce de `pata-ar-i` y `baja-r`, por el aire, en 10 cuadros. La causa son las alturas: junto al cruce 2, donde se juntan tres o cuatro tramos, `alturas` los apila hasta 24 d y de un cuadro al siguiente cambia quién va encima (del 339 al 340, `pata-ar-d` baja de 20,6 a 12,5 d y `baja-r`, de 22,6 a 10,7). No es de qué firme sale la cuerda: `gaza-d` está junto al firme de la izquierda en el orden de la cuerda. Probado: una pose intermedia con solo la gaza izquierda sacada, como dice la ficha (en un script; los cruces 1, 3, 4, 5, 6 y 2 del paso 4): 18 fallas, a 2,95 d. Más a fondo: junto al cruce 2 la guía cierra un triángulo alternado (tres cruces de tres tramos con los encimas en ciclo: en el cuadro 340, 166 sobre 101, 101 sobre 133 y 133 sobre 166, en el mismo punto). Cerrarlo pide que una cuerda atraviese a otra, y no hay alturas que lo cumplan: con más pasadas, `alturas` se dispara. Lo mismo en el as de guía español 4 (9 cuadros) y 6 (43); no en el español 2 ni en el tensor 3 (ahora `nudos.atraviesa.triangulos_en_la_guia`, e01023a). El orden, en un script: con la gaza izquierda primero, ninguna de las dos guías cierra un triángulo; con subidas más angostas en `alturas` (8 pasadas, la mitad de ancho) la segunda tampoco se atraviesa, y en la primera solo quedan dos dobleces chicos de la cuerda sobre sí misma. Aun así, el motor termina a 2,01 d (20 fallas), porque se aparta de la guía hasta 5,8 d donde crece la gaza. Cada gaza gana 32 d de cuerda que vienen del firme, y la cuerda que corre por su camino no puede agrandar un lazo: con `_corrimiento` o con anclas, un pedazo de la guía queda entre 0,06 y 10 veces su largo. Repartir los nodos cada h desde el firme quieto tampoco sirve: la curva queda arrugada y un nodo salta hasta 4,4 d en un cuadro. Con la gaza derecha primero es igual o peor. La guía del seno y la de la gaza no la toman: lo que crece no es un seno doblado y nace más de un cruce. Falta: una guía que saque una gaza a través de un lazo mientras crece con la cuerda del firme. Es una guía nueva; queda para después. |

Las previas (960 × 540, dentro del candado): las cuatro, mandadas a la gestora. Comprobado: las huellas de las guías de los 36 (los libres y las 7 plantillas) son iguales a las de `main` en 125 pasos, y cambian solo los pasos de arriba. `referencia` y `comparar` del arnés y la mariposa contra `main`: 2 de 2 iguales. Las pruebas: `test_corre_por_su_camino.py` (nueva), `test_largo_fijo.py`, `test_plantilla_largo_fijo.py`, `test_dos_cuerdas.py` y `test_puno_de_mono.py` pasan. Las salidas, en `D:/nudos/no-atan/` (las tiras de antes y ahora, en `tiras/`).

## Para la próxima sesión

1. Lee `tasks/t/atado-33.md` hasta «Archivos y órdenes» (en `main`), la tabla de `tasks/t/t19.md` («El atado de los 33») y los registros del 20 dic de estos ocho nudos.
2. Empieza por los que fallan por pocos pasos (ocho doble, tensor, adujado) y después el refuerzo. Los cuatro del cruce al revés casi seguro piden cambiar la especificación: **cada cruce que haya que cambiar se le pregunta a Gabriel con su imagen, por la gestora, de a uno**, con tu recomendación.
3. Un nudo a la vez mientras iteras. Cuando un nudo ata entero, `referencia` y `comparar` de ese nudo contra `main`, y ningún nudo hecho se mueve.
4. Haz el cambio más chico. Si tocas `nudos/animar.py` o el motor, comprueba que los nudos que ya atan siguen atando (los tres pilotos, el amarre redondo y el trípode, y los de 0 fallas del 20 dic): eso lo da `referencia`/`comparar` y, antes de integrar, el atado de los 33 con la ventana de la gestora.

## Qué falta

- [x] Adujado y refuerzo de cabo atan sin fallas (21 dic).
- [ ] Ocho doble (el 4) y tensor (el 3) atan sin fallas. El tensor ya ata entero (a119d22). El ocho doble 4 ata con la pose intermedia en un script (0 fallas); falta el campo `video.intermedias`, que espera a Gabriel.
- [x] Mariposa alpina, silla de bombero, arnés de hombre y as de guía español: el diagnóstico de cada cruce (ninguno cambia; 21 dic). Atan la mariposa y el arnés.
- [ ] Silla de bombero (el 4) y as de guía español (2, 4, 5 y 6) atan sin fallas.
- [x] `referencia` y `comparar` de cada nudo arreglado contra `main`: «4 de 4 nudos iguales» (el arnés, la mariposa, el adujado y el refuerzo; 21 dic).
- [x] Una previa por nudo cuando ate (960 × 540), mandada a la gestora con su tira: el arnés, la mariposa (la segunda, sin el rollo del paso 2), el adujado (la segunda, sin ondas) y el refuerzo (21 dic). En el refuerzo 3, el extremo se ve algo ondulado en el aire: la guía lo estira hasta un 16 % donde se junta con lo que queda sobre el cabo. Armarla tramo a tramo hace que el codo entre en el cabo (0,1 d) o se encoja (0,73 h).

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
