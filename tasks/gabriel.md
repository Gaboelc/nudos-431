# La fila de Gabriel

Lo que espera de Gabriel, en orden: qué tiene que ver o hacer, dónde está y qué destraba. Lo edita solo la gestora. Con más de 5 pendientes en «Ahora», la gestora no abre sesiones nuevas y se lo dice.

## Ahora

1. **El chicote que cae de golpe en el plano del toldo** (154,1 s): el video espera con el chicote sostenido y en el cuadro siguiente ya cuelga, 86 píxeles de 4K, porque «quitar el apoyo» no se muestra. ¿Se arregla?
   - Recomendación: sí, con una línea en `planos.py` (que el plano espere con el chicote ya colgando). No se vuelve a atar nada, la duración no cambia y hay que tocar una prueba. El 2046, que pasa el límite por un 1 %, se queda como está.
   - Destraba: la previa del as de guía.
2. **Los ahorros del render, antes de la previa** (`tasks/t/librerias.md`, «Un cuadro de 4K por fases»): ¿se programan A, B y C?
   - Recomendación: sí. Solo tocan `nudos/armado.py`, no cambian ninguna huella ni la imagen, y la previa del as de guía bajaría de 1 h 30 a unos 40 min (calculado). D, E y F cambian la huella de los cuadros: después de la previa y antes del 4K, junto con la 20 (guardar en EXR). No hay una decisión tuya sobre esto.
   - Destraba: la previa de los tres, unas 3 h menos de tarjeta si se cumple.

## Cuando estén

- La comparación del viento con libuipc, Newton y OpenSimplex (`tasks/t/viento.md`).
- Probar con cuerda las once frases por confirmar de las tres tandas: la vuelta de cornamusa, el adujado, el puño de mono, la cabeza de turco, el simple, el ocho, el ocho doble, el as de guía español, el arnés de hombre, el rizo y la presilla de alondra (`tasks/t/practica.md`). No detienen nada todavía.
- Tu permiso para publicar las cinco fichas que cambian, cuando estén integradas (`tasks/t/amarre-flojo.md` y `tasks/t/t21e.md`).
- La previa entera de los tres pilotos (ahí se confirman el color A, el ambiente, el viento en la lona y el crujido de la cuerda fuera del viento), y después, los tres en 4K y en vertical.

## Puede esperar

Gabriel (29 nov): «está bien».

- **Antes de los pilotos en 4K:** comprobar con cuerda real la falla del as de guía con la gaza al revés (`tasks/t/t21e.md`, el punto 7).
- **La previa del as de guía otra vez,** cuando se vuelva a dibujar (`tasks/t/t22b.md`).
- **La utilería** (`tasks/t/t22c.md`): las descargas de los demás lugares, y el emblema de la pañoleta (el bordado, la flor de lis con el 431, o el logo del libro).
- **El texto de las fichas** de T5 (el ballestrinque), T6 (la vuelta de escota) y T6b (los tres nudos de T6b): revisarlo.
- **Los números ABOK** por confirmar: el simple (46), el arnés de hombre (153), la silla de bombero (1100), el rizo (1402), el pescador (1414), el pescador doble (294), el constrictor (la sesión puso 1249 y la fuente dice 1188), el adujado (3089) y los amarres redondo y trípode, que quedaron sin número.
- **El paso de preparar del ocho** (abierto desde la tanda 1).
- **Si el visor anima los pasos en 3D** (`tasks/t/t24.md`).
- **Antes de T19** (`tasks/t/t19.md`): qué pasa con `relajar()`, el reel del tensor ajustable, los dos errores que no fallan al usarlos y la falla con cuerda real de cada error de los 33.
- **D3 y D8, y D7** (`tasks/t/fase-6.md`).
- **El filtro 2,** en pausa desde el 9 nov: «todavía no voy a reactivar el filtro 2» (29 nov).
- **T8, la cabeza de turco:** la dejó para el final.
- **Una limpieza opcional:** los worktrees de las sesiones archivadas (`main-ref` y `render-t22b`, en la carpeta temporal; los de `.claude/worktrees` no: la app los reusó el 29 nov para «más presencia», T21e y el viento), la carpeta vacía `.claude/worktrees/agent-a921c4dcccf93da88`, y en GitHub las ramas que ya están enteras en `main`: `claude/t21e-error-aplicacion-e7b22b`, `claude/competent-mestorf-950e81` y `claude/charming-engelbart-a77e97`. La rama remota `claude/amazing-sammet-1fc865` quedó con los commits de antes del rebase, con el mismo contenido que `main` (comprobado archivo por archivo). Las `poc/*` no están en `main`.
