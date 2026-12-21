# Libro de nudos del Grupo 431

Es un libro de nudos impreso por ediciones para la Wak y la Tropa del Grupo Guías y Scouts Huetares 431. Cada paso de cada nudo tiene un render 3D propio, y cada nudo tiene un visor 3D enlazado con QR desde su ficha. Reemplaza al manual de nudos v1.2.

**Criterio de éxito:** alguien que nunca ha hecho un nudo lo ata bien solo con la ficha impresa, sin que un dirigente le explique.

## Dónde está cada cosa

- **La gestora empieza con `/gestora`.** Una sesión de trabajo empieza con su archivo, `tasks/t/<tarea>.md`: lee hasta «Archivos y órdenes» y busca lo demás con `grep`.
- **Las sesiones de trabajo solo editan su archivo de tarea y el código;** los demás archivos de `tasks/` y `docs/decisiones.md` los edita la gestora.
- `tasks/estado.md`: dónde estamos. `tasks/todo.md`: una línea por tarea. `tasks/gabriel.md`: lo que espera de Gabriel. `tasks/plan.md`: el mapa, la arquitectura, la definición de terminado y dónde quedó cada sección vieja.
- `docs/decisiones.md`: lo que decidió Gabriel. `docs/formato-spec.md`: el formato. `docs/comandos.md`: cada orden en detalle; búscala con `grep` antes de usar una que no conoces. `docs/entorno.md`: la computadora y el entorno (Edge, Blender, la voz, los procesos, Drive, el venv y **«El caché de los modelos»**); se lee cuando hace falta.
- Lo cerrado: `grep -rn "<título>" tasks/historial/`. No se lee entero.
- Trabaja una tarea a la vez, y detente en cada punto de control para que Gabriel revise.

## Órdenes de todos los días

Desde la raíz, con `.venv/Scripts/python` (en un worktree, el de A:, desde la raíz del worktree). Variables: `PYTHONUTF8=1` y `NUDOS_CHROME="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"`. La lista entera está en `docs/comandos.md`.

- `python -m nudos construir <slug>`, `diagnostico`, `hoja`, `revision` y `ficha`: un nudo. `/nudo-nuevo <slug>`: el borrador de uno nuevo.
- `python -m nudos estado`: el estado de los 36 nudos. Cuando un nudo avanza, actualiza su `estado` en la especificación.
- `python -m nudos video <slug> --previa`, `guion <slug>` y `calidad <slug>`: el video.
- `python -m nudos prueba-falla` y `prueba-utileria`: las piezas del motor y la utilería.
- `python -m pytest tests/test_<módulo>.py` mientras iteras; `python -m pytest -n 4 --dist loadfile`, la suite entera, una vez antes de integrar.
- `python -m nudos referencia` y `comparar`: un cambio de código no mueve los nudos hechos. No escribas scripts propios para esto.

## Reglas

- La especificación de cada nudo (`specs/<slug>.yaml`) es la fuente de verdad. Todo lo demás se genera: nunca edites `build/` a mano.
- Las fuentes (Animated Knots, el manual de la Tropa y cualquier otra) son entrada, nunca contenido. Viven en `entradas/`, fuera de git. No copies su texto ni sus imágenes al repositorio, al sitio ni al libro. La muestra de la voz de Gabriel tampoco entra a git.
- El texto va en español, en tuteo y es propio. Las fichas no usan términos propios de una sección (Tsurí, Trillo, Consejo de Wak, patrulla): van solo en los anexos.
- Cruces: cada etiqueta nombra un solo cruce en todo el nudo y conserva su encima/debajo entre pasos. Si un cruce cambia, es otro cruce y lleva otra etiqueta.
- Las pruebas no detectan un cruce mal leído si el error se repite en todos los pasos. Por eso el filtro 1 es obligatorio antes de publicar: Gabriel ata cada paso con cuerda real.
- Seguridad (D1): ningún nudo sostiene, sube ni baja a una persona en actividades del grupo, salvo los amarres, con los que se arman construcciones. Lo entero, en `docs/decisiones.md`.
- De los probadores se registran solo el rol y un código anónimo, nunca nombres.
- Una URL con un QR impreso no cambia nunca (`publicados.txt`): `https://gaboelc.github.io/nudos-431/<slug>/`. Ni el usuario de GitHub ni el repositorio se renombran.
- Antes de escribir código nuevo, busca con `grep` si ya existe algo que lo haga. Haz el cambio más chico que cumple la tarea entera, con sus pruebas.
- Ponytail no se usa en este proyecto: ni el plugin, ni sus skills, ni su modo. Está apagado en `.claude/settings.json`.
- Publicar, borrar y cada descarga nueva se le piden a Gabriel. Se publica solo con `scripts/publicar.sh`.

## Cómo se trabaja con sesiones

- **Al empezar:** `git pull` en A:. **Al terminar:** commit y `git push`. Los commits van con el autor `Gabriel León <29740351+Gaboelc@users.noreply.github.com>`, ya configurado en el clon. Nada de force push.
- **Una sola sesión a la vez trabaja en la carpeta de A:.** Las demás, en su worktree; sus cambios llegan a `main` con un rebase y un avance directo.
- **El motor, en varias sesiones a la vez; la tarjeta (Blender), de a una** (Gabriel, 21 dic). Cada nudo en el motor usa unos 2 de los 28 hilos: entre todas las sesiones van hasta 9 nudos juntos, y cada sesión ata a la vez los que le dé la gestora (3 si no dice). Antes de lanzar, mira la memoria libre: con menos de 6 GB, espera. Todo lo que use la tarjeta va dentro del candado de videos-scout. Van solas la suite entera, los videos en 4K y la referencia de los 36. La ventana la da la gestora. Antes de una corrida larga, mira `Get-Process blender` y los `python` que gastan CPU; si lo que necesitas está ocupado, espera o pregunta.
- **Modelos:** la gestora va siempre con Opus (Gabriel, 29 nov). El diseño y el código de plantillas, anfitriones y motor, con el modelo grande. Los borradores sin código nuevo, con esfuerzo medio. Lo que solo lee, construye o compara, con uno más barato.
- **Menos sesiones encadenadas:** una tarea corta, o una que sigue a lo que ya tienes en contexto, se hace en esa misma sesión.
