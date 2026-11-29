# Libro de nudos del Grupo 431

Es un libro de nudos impreso por ediciones para la Wak y la Tropa del Grupo Guías y Scouts Huetares 431. Cada paso de cada nudo tiene un render 3D propio, y cada nudo tiene un visor 3D enlazado con QR desde su ficha. Reemplaza al manual de nudos v1.2.

**Criterio de éxito:** alguien que nunca ha hecho un nudo lo ata bien solo con la ficha impresa, sin que un dirigente le explique.

El plan está en `tasks/plan.md` y la lista de tareas en `tasks/todo.md`; los dos tienen solo lo vigente y lo pendiente. Lo cerrado (diseños, «Cómo se hizo», ramas y commits de cada tarea) está en `tasks/historial.md`: no lo leas entero, busca con `grep` el bloque de la tarea que se parece a la tuya. Al cerrar una tarea, su diseño y su «Cómo se hizo» pasan del plan al historial, y en la lista queda solo lo que falta. Trabaja una tarea a la vez, marca lo que termines y detente en cada punto de control para que Gabriel revise. Las decisiones que siguen pendientes están en la sección «Decisiones previas» del plan.

## Comandos

Desde la raíz del repositorio, con Python 3.11 o más reciente. Va una línea por orden: lo que hace cada una en detalle (sus opciones, lo que deja y dónde, lo que necesita y las variables que lee en un worktree) está en `docs/comandos.md`. Antes de usar una orden que no conoces, lee ahí su entrada (búscala con `grep`).

- `python -m pip install -e .[dev]`: instala lo necesario.
- `python -m nudos construir <slug>`: construye y comprueba todos los pasos y escribe `build/<slug>/modelo.json`; si nada de lo que cambia el modelo cambió, sale del caché de los modelos (abajo).
- `python -m nudos --motor <orden> …`: cualquier orden con el motor de física (pone `NUDOS_MOTOR=1`): los pasos se asientan y el terminado se aprieta con `nudos/fisica/asentar.py`, en vez de `relajar()` y `apretar()`.
- `python -m nudos diagnostico <slug> [--pasos 2,4-5] [--todo]`: construye solo esos pasos, en segundos, y dice qué falla o está cerca del límite y cerca de qué punto del YAML. Los borradores lo usan en vez de scripts propios.
- `python -m nudos hoja <slug> [--vista arriba|55] [--pasos 2,4-5]`: la hoja de revisión, en `build/<slug>/`.
- `python -m nudos ampliar <imagen> --zona x0,y0,x1,y1`: copia ampliada de una zona de una imagen de la fuente, en `revision/_ampliadas/` (fuera de git).
- `python -m nudos revision <slug>`: la hoja de revisión privada de un borrador, con las imágenes de la fuente junto a cada paso, en `revision/<slug>/` (fuera de git).
- `/nudo-nuevo <slug>`: la skill que escribe el borrador de un nudo nuevo desde sus entradas y arma su hoja de revisión.
- `python -m nudos estado`: el estado de producción de los 36 nudos, con lo que le falta a cada uno. Cuando un nudo avanza, actualiza su `estado` en la especificación.
- `python -m nudos imprimir <slug>`: las imágenes de impresión a 300 ppp, dibujadas por Blender, y su página de prueba, en `build/<slug>/impresion/`.
- `python -m nudos ficha <slug>`: el pliego de dos páginas con QR al visor, `build/<slug>/ficha.pdf`.
- `python -m nudos sitio [--con <slug>]`: el sitio en `build/sitio/`, con los nudos de `publicados.txt` (publicar un nudo es agregarlo a esa lista).
- `scripts/publicar.sh -m "Co-Authored-By: …"`: publica el sitio en la rama `gh-pages`, solo desde un `main` limpio y ya subido. Esa rama no se toca de otra forma.
- `python -m nudos referencia <carpeta> [slug ...]`: construye los nudos hechos y deja su `modelo.json` y sus imágenes fuera de `build/` (mejor en una carpeta fuera de A:).
- `python -m nudos comparar <antes> <después> [--reimprimir]`: compara dos carpetas de `referencia`. Así se comprueba que un cambio de código no mueve los nudos hechos, con las dos carpetas armadas el mismo día. No escribas scripts propios para esto.
- `python -m pytest -n 4 --dist loadfile`: todas las pruebas (con la computadora libre, unos 8 min si los modelos salen del caché y 19 sin él).
- `python -m nudos video <slug> [...] [--todos] [--previa] [--solo horizontal|vertical] [--estimadas] [--prueba]`: el video completo de T22, con el motor: el horizontal en 4K, la copia del visor, el reel vertical, los subtítulos y la descripción para YouTube.
- `python -m nudos guion <slug> [--oir]`: la hoja de revisión del guion del video de un nudo, en `build/<slug>/guion/`.
- `python -m nudos calidad [slug ...]`: mide sin dibujar la calidad del movimiento y de la cámara en los cuadros del video.
- `python -m nudos prueba-motor`: la página de prueba del motor (T15d).
- `python -m nudos prueba-blender`: la página de prueba de las fichas en Blender (T16 y T15g).
- `python -m nudos prueba-tallado [slug ...] […]`: la página de prueba de los amarres tallados (T15e), o de otro cambio de un amarre.
- `python -m nudos prueba-atar [slug ...] [--sin-video]`: la animación entre pasos de los pilotos (T17).
- `python -m nudos prueba-aspecto […]`: el cuadro final en cada aspecto, con Cycles y con EEVEE (T20a).
- `python -m nudos prueba-falla [slug ...] [--sin-video] [--solo-video]`: el error, el nudo terminado con él, su uso con el error y bien hecho, y la aplicación, con el motor (T21e).
- `python -m nudos prueba-utileria [lugar ...] [--rapido] [--aplicacion <carpeta>]`: la utilería de «En la práctica» en el campamento (T22c).
- `python -m nudos prueba-tarjetas […]`: la maqueta animada de las tarjetas del video (T22a).
- `python -m nudos prueba-guion [slug ...]`: la narración entera de los pilotos, con la voz, la música y los efectos.
- `python -m nudos prueba-voz [--proveedor qwen|elevenlabs|falso]`: la prueba de voz a ciegas (T23).
- `python -m nudos prueba-voz-propia <carpeta> [--slug <slug>]`: la voz de Gabriel clonada, junto a la voz D (T23).
- `python -m nudos prueba-musica [--cancion <clave>]`: las demos de la música (T23).
- `python -m nudos prueba-mezcla [slug ...] [--sin-voz]`: la previa de los pilotos con la pista mezclada (T23c).
- `python -m nudos mejoras`: las páginas de prueba de las mejoras del render (T7b) y del nudo terminado apretado (T7c).

## Reglas

- La especificación de cada nudo (`specs/<slug>.yaml`) es la fuente de verdad. Su formato está en `docs/formato-spec.md`. Todo lo demás se genera, así que nunca edites `build/` a mano.
- Las fuentes (Animated Knots, el manual de la Tropa y cualquier otra) son entrada, nunca contenido. Viven en `entradas/`, que está fuera de git. No copies su texto ni sus imágenes al repositorio, al sitio ni al libro.
- El texto va en español, en tuteo y es propio. Las fichas no usan términos propios de una sección, como Tsurí, Trillo, Consejo de Wak o patrulla. Esos términos van solo en los anexos de cada sección.
- Cruces: cada etiqueta nombra un solo cruce en todo el nudo y conserva su encima/debajo entre pasos. Si un cruce cambia, es otro cruce y lleva otra etiqueta.
- Las pruebas automáticas no detectan un cruce mal leído si el error se repite igual en todos los pasos. Por eso el filtro 1 es obligatorio antes de publicar: Gabriel ata cada paso con cuerda real.
- De los probadores se registran solo el rol y un código anónimo, nunca nombres. La tabla que une códigos con personas vive fuera del repositorio.
- Una URL que ya tiene un QR impreso no cambia nunca. Desde T2, esas URL se registran en `publicados.txt`. Las URL tienen la forma `https://gaboelc.github.io/nudos-431/<slug>/`, así que ni el usuario de GitHub ni el repositorio se renombran.
- Seguridad: ningún nudo del libro se usa para sostener, subir o bajar a una persona en actividades del grupo. La excepción son los amarres: con ellos se arman construcciones a las que la gente se sube, así que sus fichas no dicen lo contrario. Los usos de rescate se explican como conocimiento, y la práctica con personas solo se hace con instructor y equipo certificados.
- `sitio/vendor/` tiene three.js 0.160.0 (con los complementos del visor físico de T24), lygia y las fuentes, con versión fija, para que el visor no dependa de servicios externos. Si alguno cambia, se actualiza `sitio/vendor/LEEME.txt`. El sitio no acepta imágenes.

## Dónde vive y cómo se trabaja

El trabajo se hace desde la pestaña Code de la app de Claude, en la computadora de Gabriel. El repositorio de GitHub, [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431), es la fuente de verdad. Su copia de trabajo es la carpeta `A:\Scouts\06 Identidad\Diseños Propios\Libro Nudos`, que es un clon de git en `main` y tiene todo: también `entradas/`, `build/`, `recursos/` y el venv `.venv/`, que están fuera de git. `recursos/` tiene lo que el render baja de terceros con permiso de Gabriel (los HDRI de Poly Haven), anotado en `config/recursos.yaml` con su fuente, su licencia y su huella; desde un worktree, `NUDOS_RECURSOS` dice dónde está.

- **Al empezar:** `git pull` en esa carpeta. **Al terminar:** commit y `git push`. No hay copia aparte que actualizar.
- **Los commits** van con el autor `Gabriel León <29740351+Gaboelc@users.noreply.github.com>`, ya configurado en el clon.
- **El venv** es `.venv/`, en la raíz del repositorio. Los comandos se corren desde ahí con `.venv/Scripts/python -m …`. Si cambian las dependencias de `pyproject.toml`, se reinstala con `.venv/Scripts/python -m pip install -e .[dev]`. Si falta (por ejemplo, en un clon nuevo), se crea con `python -m venv .venv` y esa misma instalación. Esa instalación trae también `ipctk` 1.6.1, el contacto del motor de física (`nudos/fisica/`, T15), con la versión fija.
- **Blender 5.2** está en `C:/Program Files/Blender Foundation/Blender 5.2/blender.exe`, y `nudos/blender.py` lo encuentra solo; `NUDOS_BLENDER` da otra ruta. Dibuja en la RTX 4070 con OptiX. La suite dibuja con three.js (`tests/conftest.py` pone `NUDOS_RENDER=threejs`) salvo `tests/test_blender.py`.
- **La voz y la música generadas (T23)** corren aparte, como Blender, en `D:\nudos\ia` (`NUDOS_IA`): uv, Python 3.12 y PyTorch con CUDA, Qwen3-TTS, el alineador forzado Qwen3-ForcedAligner (los tiempos de cada palabra, para los subtítulos), el reconocimiento de voz Qwen3-ASR (lo que dicen las grabaciones de Gabriel), la restauración Sidon (una grabación casera como de estudio), FluidSynth y los bancos de sonido. `nudos/ia.py` dice cómo se instaló cada uno; al correr no se baja nada (`HF_HUB_OFFLINE=1`), y cada descarga nueva se le pide a Gabriel. La voz de los videos es la de Gabriel, clonada como de estudio (`voz.VOZ`): su muestra va fuera de git, en `entradas/_voz/`, porque el repositorio es público; en un worktree, `NUDOS_ENTRADAS` dice dónde está.
- **Esta computadora no tiene Chrome:** `imprimir`, `ficha` y las pruebas que dibujan usan Edge con `NUDOS_CHROME="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"`. Con `PYTHONUTF8=1`, la salida de `construir` no falla en Windows.
- **Construir usa todos los núcleos:** los pasos de un nudo, su error, su reverso y su apretado se relajan a la vez en procesos (`nudos/procesos.py`), con resultados idénticos byte a byte. `NUDOS_PROCESOS=1` vuelve a un solo proceso; `NUDOS_PROCESOS=n`, a n. El video prepara las mallas y arma con hasta 8 procesos, o menos si `NUDOS_PROCESOS` lo pide: con otras sesiones corriendo, el 4K se quedó sin memoria al armarse con 8 y se armó con `NUDOS_PROCESOS=2`. Un script que construya nudos protege su punto de entrada con `if __name__ == "__main__":`, porque en Windows los procesos arrancan con spawn; un script leído desde stdin construye en un solo proceso. La suite construye una sola vez, al empezar, todos los nudos de `modelado` o más (`modelos` en `tests/conftest.py`), casi siempre desde el caché de los modelos.
- **El caché de los modelos** (`nudos/cache.py`): `construir()` guarda cada modelo fuera de A:, en `NUDOS_MODELOS` (por omisión `%LOCALAPPDATA%\nudos\modelos`, que desde la app queda en `…\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Local\nudos\modelos`), y la suite y todas las órdenes que construyen lo vuelven a usar mientras no cambie nada de lo que cambia el modelo: los datos de la especificación (también el texto y la voz), el código de los módulos que importa `nudos/construir.py` (sacados de sus importaciones; entra `nudos/fisica/` entero), `config/cuerdas.yaml`, las versiones de Python, numpy, scipy, ipctk y PyYAML, `NUDOS_MOTOR` y `NUDOS_TALLAR`. Un acierto da el mismo modelo byte a byte, así que `referencia` y `comparar` siguen sirviendo para comprobar un cambio de código. Los worktrees con el mismo código comparten lo guardado. Con `NUDOS_SIN_CACHE=1` no se usa; en la suite, tampoco en las pruebas que parchan (`monkeypatch`). Una orden que ve cambiar el código mientras corre deja de usarlo. Ocupa como mucho 2 GB: lo que lleva más tiempo sin usarse se borra primero. El atado guardado del video y su error atado (`video.errores`) llevan la huella del mismo modo, con lo que importa `nudos/animar.py`.
- **Modelo y esfuerzo de cada sesión** (Gabriel, 15 y 22 nov), para gastar menos tokens:
  - Los borradores de nudos sin código nuevo arrancan con esfuerzo medio.
  - El diseño y el código de plantillas y anfitriones van con el modelo grande y el esfuerzo de siempre.
  - Las sesiones que solo leen, construyen, comparan, integran o publican van con un modelo más barato, como Sonnet.
- **Menos sesiones encadenadas** (Gabriel, 22 nov): cada sesión nueva arranca en frío y vuelve a leer `CLAUDE.md`, el plan y el código. Una tarea corta, o una que sigue a lo que una sesión ya tiene en contexto, se hace en esa misma sesión. Se abre otra solo para trabajo largo que pueda ir en paralelo, en su worktree, como el diseño de una plantilla. Las sesiones terminadas y ya integradas en `main` se archivan, para que la lista de sesiones enlazadas siga corta. `.claude/settings.json` apaga en este proyecto los plugins que no usa (datos, diseño, gestión de plugins y agent-skills).
- **Una sola sesión a la vez trabaja en la carpeta de A:.** Una sesión en paralelo trabaja en su propio worktree de git, con el venv de A: (`A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/.venv/Scripts/python`) y desde la raíz de su worktree, para que importe su copia de `nudos`. Sus cambios llegan a `main` con un merge o un rebase.
- **Mientras se itera, solo las pruebas de lo que cambia** (propuesta del 29 nov; falta que Gabriel la apruebe): corre los archivos de prueba del código que tocas (`python -m pytest tests/test_<módulo>.py`, o con `-k`), y la suite entera una sola vez, antes de integrar a `main`, como pide la definición de terminado del plan.
- **Una sola sesión pesada a la vez** (propuesta del 29 nov; falta que Gabriel la apruebe): el motor, Blender y la suite comparten la CPU, la tarjeta y la memoria. Con otra sesión dibujando, la suite tarda varias veces más; dos renders en la misma tarjeta rinden solo un 15 % más que uno, y el 4K se quedó sin memoria al armarse con otras sesiones corriendo. Antes de lanzar una corrida larga, mira si ya corre otra (`Get-Process blender` y los `python` que gastan CPU). Si corre, espera a que termine o pregúntale a Gabriel cuál va primero.
- **Google Drive respalda la unidad A: entera**, también `.git/` y `.venv/`. Si git no puede escribir un archivo porque Drive lo tiene abierto, se reintenta. Si el clon se daña, se vuelve a clonar desde GitHub: todo lo que importa está subido.
