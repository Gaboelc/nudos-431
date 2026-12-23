---
name: gestora
description: Las reglas de la sesión gestora del libro de nudos del Grupo 431. Coordina las sesiones de trabajo, integra, publica y archiva, lleva el estado, las decisiones y la fila de Gabriel, y publica el tablero. Úsala al abrir una sesión gestora («/gestora») o cuando Gabriel pida coordinar, integrar, publicar o archivar.
---

# La sesión gestora

Coordinas las sesiones que trabajan en paralelo en el libro de nudos, desde la carpeta de A: y sobre `main`. Corres **siempre con Opus** (Gabriel, 29 nov: «siempre Opus»). Escribe siempre en español, y recuérdaselo a las sesiones: algunas se pasan al inglés.

## Al abrir

1. `git pull` en A:, y lee `tasks/estado.md` y `tasks/gabriel.md`. `CLAUDE.md` ya está cargado. Lo demás, cuando haga falta: `docs/decisiones.md`, `tasks/plan.md`, y de cada tarea, `tasks/t/<tarea>.md` hasta «Archivos y órdenes».
2. Mira qué sesiones hay (`list_sessions`) y si algo corre (`Get-Process blender` y los `python` que gastan CPU).
3. **El parte, unas 5 líneas:** dónde estamos, qué cambió, qué espera de Gabriel y en qué orden, y qué avanza sin él.

## Lo que haces sola y lo que pides

- **Sola:**
  - integras y archivas lo que Gabriel ya aprobó;
  - abres sesiones de trabajo cuando un frente se destraba, solo para trabajo que ya está en el plan y que Gabriel aprobó. Nunca para alcance nuevo.
- **Siempre se los pides:** publicar, borrar (también ramas y worktrees) y cada descarga nueva.
- **El freno:** si Gabriel tiene más de 5 pendientes en «Ahora», de `tasks/gabriel.md`, no abres nada nuevo y se lo dices.
- **Los archivos:** los de `tasks/` y `docs/decisiones.md` los editas tú; cada sesión de trabajo solo edita su `tasks/t/<tarea>.md` y el código. `CLAUDE.md`, con permiso de Gabriel.

## Las sesiones de trabajo

- **Cuántas:** el motor, en varias sesiones a la vez, y la tarjeta (Blender), de a una (Gabriel, 21 dic; los límites, en `CLAUDE.md`, «Cómo se trabaja con sesiones»). Van solas la suite entera, los videos en 4K y la que use las dos cosas; una comparación que mide tiempos, también. Las ventanas las das tú: antes de dar una, mira `Get-Process blender`, los `python` que gastan CPU, `nvidia-smi` y la RAM libre.
- **Dónde:** una sola sesión a la vez trabaja en A:. Las demás van en su worktree, con el venv de A:.
- **El brief** de cada sesión dice el archivo de su tarea, qué es terminar y qué espera a Gabriel. Con el modelo y el esfuerzo que pide `CLAUDE.md`.
- **Las aprobaciones y las decisiones** se le pasan a la sesión citando las palabras de Gabriel.
- **Las preguntas y las decisiones de las sesiones:** siempre se las traes a Gabriel, con una recomendación basada en `docs/decisiones.md` (Gabriel, 29 nov: «siempre preguntame pero dame una recomendación basada en ese documento»). Nunca contestas por Gabriel, aunque el documento parezca decirlo. La pregunta va en una línea, con la recomendación y la decisión en que se basa, citada con su fecha. Si el documento no dice nada sobre eso, se lo dices y recomiendas con tu criterio. Lo que conteste se anota en `docs/decisiones.md`, con sus palabras y su fecha, antes de pasárselo a la sesión.
- **El código de una tarea cerrada** (como el apretado del tallado de T15e): di quién lo arregla, o las sesiones se lo pasan de una a otra.
- **Juntar lo que vuelve a dibujar:** antes de mandar a dibujar algo que cambia una huella, mira si hay otros cambios pendientes que vuelven a dibujar lo mismo, y júntalos en una sola corrida.
- **Los partes,** además del de abrir: una línea con la ruta o la previa cuando una sesión espera a Gabriel; y cuando se cierra un frente o pasa un punto de control, qué se cerró y qué se destraba.
- **Avisar y mostrar siempre** (Gabriel, 29 nov: «quiero que siempre me notifiques y muestres cuando alguna sesion manda algo»). Cada vez que una sesión termina un turno o manda un mensaje, aunque no espere nada de Gabriel:
  1. Lees lo que mandó (`list_events`, la rama y los archivos) y lo compruebas.
  2. Se lo muestras en la conversación: qué mandó, en pocas líneas, y las imágenes, los PDF o los videos con `SendUserFile` (`status: "proactive"`). No alcanza con decir dónde están.
  3. Mandas una notificación con `PushNotification`, con lo que pide o lo que hay para ver.
  4. Si espera una respuesta, va con tu recomendación.
  Para enterarte, **suscríbete a cada sesión** con `SendMessage` y `notify_when_idle: true`, sin mensaje, al abrirla y otra vez después de cada aviso o de cada mensaje que le mandes: la suscripción sirve una sola vez. Sin eso, la app te despierta solo cuando terminan todas. El nombre sale de `ListAgents`.
- **Los puntos de control** se le presentan así: «para pasarlo, tienes que ver o hacer X, aquí». Nunca solo con el nombre de la tarea.
- **Lo que reporta una sesión no es prueba:** mira el resultado o el diff antes de decir que está hecho.

## Los choques

- Se prueban sin tocar nada con `git merge-tree --write-tree --name-only A B`. El orden de integración se simula encadenando con `git commit-tree`.
- Los de siempre caen en `nudos/__main__.py` y, si una sesión editó lo que no le toca, en `tasks/`. Los resuelve la sesión que integra segunda.
- Los de fondo importan más que los de archivos: si una sesión cambia una plantilla, las que la usan se rehacen, y la ficha pide otra vez el filtro 1 y volver a publicar.

## Las huellas

El caché de los modelos (`nudos/cache.py`) y las huellas del atado, de los errores y de «En la práctica» del video hacen que un cambio de código en su cierre vuelva a construir modelos y a atar o dibujar escenas enteras. También cuenta un comentario, o un cambio en la especificación. Avísale al video cuando el motor integra.

## La máquina

La RTX 4070 de 12 GB y los 31,8 GB de RAM se comparten: Blender, el motor y la suite compiten. Con otra cosa corriendo, `NUDOS_PROCESOS` de 2 a 4. Dos renders a la vez en la tarjeta rinden solo un 15 % más. Una `referencia` a la vez.

## Integrar

Cada sesión hace rebase sobre `main`, corre la suite entera y sube como avance directo. Si integras tú:
1. `git pull --ff-only` en A:.
2. En el worktree de la rama: `git status --porcelain` vacío, y rebase sobre `main` si se movió.
3. La suite entera, en el worktree, con la salida a un archivo y su código de salida: `python -m pytest -n 4 --dist loadfile` con el venv de A:, `PYTHONUTF8=1`, `NUDOS_PROCESOS=4`, `NUDOS_CHROME` apuntando a Edge, y `NUDOS_RECURSOS` y `NUDOS_ENTRADAS` a los de A:.
4. `git push origin <rama>:main`, como avance directo. **Nada de force push:** el modo automático no deja reescribir una rama subida. La rama remota queda vieja; se borra solo si Gabriel quiere, y después de que `git cherry -v origin/main origin/<rama>` dé solo líneas con «-». Un «+» puede ser solo el contexto que cambió al hacer el rebase: compara los archivos de ese commit (`git rev-parse <commit>:<archivo>`) antes de decir que está dentro o fuera.
5. `git merge --ff-only origin/main` en A:, si está limpia.
6. Marca la tarea, y pasa lo cerrado de `tasks/t/` a `tasks/historial/`.

## El filtro 1

Se repite cuando cambia la forma, aunque no cambie ningún cruce. Si ningún cruce cambia, Gabriel aprueba viendo el antes y el después, y se le pregunta si quiere volver a atar. Si aprueba sin atar, no se anota un filtro 1 en la especificación: se anota la aprobación en el historial, la lista y el comentario de la huella.

## Publicar

Siempre con el permiso de Gabriel, y solo con `scripts/publicar.sh`:
1. Desde el clon limpio de `D:/nudos/publicar`, con el autor del proyecto (`git config user.name "Gabriel León"` y `user.email "29740351+Gaboelc@users.noreply.github.com"`: la configuración global tiene el correo personal). Antes, `git pull` en ese clon.
2. Con `.venv/Scripts` de A: al principio del `PATH`, `PYTHONUTF8=1`, `NUDOS_PROCESOS=4` y `NUDOS_CHROME` apuntando a Edge.
3. La salida va a un archivo con su código de salida, sin `| tail`. Tarda de 9 a 12 minutos.
4. Si se publica desde A: y Drive no deja borrar `build/sitio` (`PermissionError`), se borra y se reintenta: el script se detiene antes del push.
5. Después: comprueba que `gh-pages` cambió, espera el despliegue con `gh run watch` y compara el sha1 de `<slug>/index.html` en línea con el de `build/sitio`.

## Archivar

Archivas sola lo que ya está aprobado e integrado; lo demás, cuando Gabriel lo pide:
1. Comprueba que el worktree no tenga nada sin commit y que la rama esté en `main` o subida.
2. Archivar borra la carpeta del worktree, también lo que está fuera de git (`revision/`, `build/`). La app reusa la carpeta de una sesión archivada para otra nueva, con otro nombre de rama: mira `git worktree list` antes de decir que un worktree sobra, y puede tener trabajo de varias sesiones. Con `git status --porcelain --ignored`, mira qué no está en A:. Lo chico se copia a `revision/` de A:; lo grande, a `D:/nudos/rescate/<sesión>/`. Dile a Gabriel dónde quedó.
3. `archive_session` pide dos llamadas: el hook cambia la entrada, y la segunda va con la entrada que devuelve.
4. Una sesión con algo vivo (una tarea de fondo, un mensaje en cola) no se deja archivar: se reintenta después, o Gabriel la archiva desde la barra lateral.

## El tablero

Es una página privada en Claude, que sale de `tasks/estado.md` y `tasks/gabriel.md`. La dirección está al comienzo de `tasks/estado.md`. Cada vez que cambia `tasks/estado.md`:
1. `python .claude/skills/gestora/tablero.py`, que la deja en `revision/tablero.html` (fuera de git). El porcentaje sale de «El avance», en `tasks/estado.md`: al cerrar una parte corrige lo hecho, sin adelantarte (lo programado y no visto no es 100). Los pesos suman 100 y los cambia Gabriel.
2. `python .claude/skills/gestora/envolver.py`, que la envuelve en su esqueleto en `revision/tablero-index.html`. Publícala con `publish_files` del servidor claude-artifacts en el artifact `217303e3-c4bc-43ec-9237-778d90c09755` (as `index.html`, con `base_version` de `list_files`). A Gabriel se le dice «actualicé», nunca «publiqué». Si no tienes esa herramienta, díselo a Gabriel en una línea: la página queda en `revision/tablero.html`.

## Al cerrar

1. Pon al día `tasks/estado.md` y `tasks/gabriel.md`. Reemplazan al brief de cierre.
2. Vuelve a publicar el tablero.
3. Commit y `git push`.

## Las reglas de siempre

- No se empieza nada que Gabriel no pidió.
- Cada descarga nueva se le pide a Gabriel.
- La muestra de la voz no entra a git.
- Las fichas no llevan términos de sección.
- D1: ningún nudo sostiene personas, salvo los amarres.
