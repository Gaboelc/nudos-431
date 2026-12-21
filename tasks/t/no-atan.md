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

## Para la próxima sesión

1. Lee `tasks/t/atado-33.md` hasta «Archivos y órdenes» (en `main`), la tabla de `tasks/t/t19.md` («El atado de los 33») y los registros del 20 dic de estos ocho nudos.
2. Empieza por los que fallan por pocos pasos (ocho doble, tensor, adujado) y después el refuerzo. Los cuatro del cruce al revés casi seguro piden cambiar la especificación: **cada cruce que haya que cambiar se le pregunta a Gabriel con su imagen, por la gestora, de a uno**, con tu recomendación.
3. Un nudo a la vez mientras iteras. Cuando un nudo ata entero, `referencia` y `comparar` de ese nudo contra `main`, y ningún nudo hecho se mueve.
4. Haz el cambio más chico. Si tocas `nudos/animar.py` o el motor, comprueba que los nudos que ya atan siguen atando (los tres pilotos, el amarre redondo y el trípode, y los de 0 fallas del 20 dic): eso lo da `referencia`/`comparar` y, antes de integrar, el atado de los 33 con la ventana de la gestora.

## Qué falta

- [ ] Ocho doble, tensor, adujado y refuerzo de cabo atan sin fallas.
- [ ] Mariposa alpina, silla de bombero, arnés de hombre y as de guía español: el diagnóstico de cada cruce, con imagen, para Gabriel; después atan sin fallas.
- [ ] `referencia` y `comparar` de cada nudo arreglado: los modelos de los demás, iguales.
- [ ] Una previa por nudo cuando ate (960 × 540), mandada a la gestora con su tira; se le muestran a Gabriel una a la vez.

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`.
- `D:/nudos/atar-33/correr-rama.ps1 -Raiz <worktree> -Sal <carpeta> -Solo <nudo,nudo> -Juntos <n> -Minutos <tope>`: varios nudos con el motor.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/animar.py`, `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- **La máquina:** esta sesión ata hasta 3 nudos a la vez (CLAUDE.md, la regla del 21 dic); antes de lanzar, la memoria libre (con menos de 6 GB, espera). La tarjeta, solo dentro del candado de videos-scout. Desde un worktree, usa el venv de A: con `PYTHONPATH` al worktree e imprime `nudos.__file__` para comprobar que corre tu código (`docs/entorno.md`, los worktrees).
- Las salidas grandes, en `D:/nudos/no-atan/`.
- Los commits, en tu rama; la gestora integra. Nunca force push. Todo en español.
