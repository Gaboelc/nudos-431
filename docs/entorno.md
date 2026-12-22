# El entorno

La computadora de Gabriel, el venv y lo que corre aparte. Estaba en `CLAUDE.md` hasta el 29 nov; se lee cuando hace falta. Lo edita quien cambia el entorno. Las órdenes, en `docs/comandos.md`.

## Dónde vive el proyecto

El trabajo se hace desde la pestaña Code de la app de Claude, en la computadora de Gabriel. El repositorio de GitHub, [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431), es la fuente de verdad. Su copia de trabajo es la carpeta `A:\Scouts\06 Identidad\Diseños Propios\Libro Nudos`, que es un clon de git en `main` y tiene todo: también `entradas/`, `build/`, `recursos/` y el venv `.venv/`, que están fuera de git. `recursos/` tiene lo que el render baja de terceros con permiso de Gabriel (los HDRI de Poly Haven), anotado en `config/recursos.yaml` con su fuente, su licencia y su huella; desde un worktree, `NUDOS_RECURSOS` dice dónde está.

- **Al empezar:** `git pull` en esa carpeta. **Al terminar:** commit y `git push`. No hay copia aparte que actualizar.
- **Los commits** van con el autor `Gabriel León <29740351+Gaboelc@users.noreply.github.com>`, ya configurado en el clon.
- **El venv** es `.venv/`, en la raíz del repositorio. Los comandos se corren desde ahí con `.venv/Scripts/python -m …`. Si cambian las dependencias de `pyproject.toml`, se reinstala con `.venv/Scripts/python -m pip install -e .[dev]`. Si falta (por ejemplo, en un clon nuevo), se crea con `python -m venv .venv` y esa misma instalación. Esa instalación trae también `ipctk` 1.6.1, el contacto del motor de física (`nudos/fisica/`, T15), con la versión fija.

## Edge, Blender y la codificación

- **Blender 5.2** está en `C:/Program Files/Blender Foundation/Blender 5.2/blender.exe`, y `nudos/blender.py` lo encuentra solo; `NUDOS_BLENDER` da otra ruta. Dibuja en la RTX 4070 con OptiX. La suite dibuja con three.js (`tests/conftest.py` pone `NUDOS_RENDER=threejs`) salvo `tests/test_blender.py`.
- **Esta computadora no tiene Chrome:** `imprimir`, `ficha` y las pruebas que dibujan usan Edge con `NUDOS_CHROME="C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"`. Con `PYTHONUTF8=1`, la salida de `construir` no falla en Windows.

- **Las imágenes de un mismo navegador salen idénticas;** entre Chrome y Edge pueden cambiar un poco. Una comparación píxel por píxel se hace con el mismo navegador antes y después. Sin `NUDOS_CHROME`, las pruebas que dibujan se saltan.
- **`PYTHONUTF8=1`:** sin ella, en Windows, `construir` falla al final (el «≥» del resumen) si la salida va a un archivo o a una tubería. El modelo ya quedó guardado.
- **La configuración global de git** tiene el correo personal, y el repositorio es público: por eso el autor noreply va configurado en cada clon.

## Los procesos

- **Construir usa todos los núcleos:** los pasos de un nudo, su error, su reverso y su apretado se relajan a la vez en procesos (`nudos/procesos.py`), con resultados idénticos byte a byte. `NUDOS_PROCESOS=1` vuelve a un solo proceso; `NUDOS_PROCESOS=n`, a n. El video prepara las mallas y arma con hasta 8 procesos, o menos si `NUDOS_PROCESOS` lo pide: con otras sesiones corriendo, el 4K se quedó sin memoria al armarse con 8 y se armó con `NUDOS_PROCESOS=2`. Un script que construya nudos protege su punto de entrada con `if __name__ == "__main__":`, porque en Windows los procesos arrancan con spawn; un script leído desde stdin construye en un solo proceso. La suite construye una sola vez, al empezar, todos los nudos de `modelado` o más (`modelos` en `tests/conftest.py`), casi siempre desde el caché de los modelos.

## El caché de los modelos

- **El caché de los modelos** (`nudos/cache.py`): `construir()` guarda cada modelo fuera de A:, en `NUDOS_MODELOS` (por omisión `%LOCALAPPDATA%\nudos\modelos`, que desde la app queda en `…\AppData\Local\Packages\Claude_pzs8sxrjxfjjc\LocalCache\Local\nudos\modelos`), y la suite y todas las órdenes que construyen lo vuelven a usar mientras no cambie nada de lo que cambia el modelo: los datos de la especificación (también el texto y la voz), el código de los módulos que importa `nudos/construir.py` (sacados de sus importaciones, `cache.cierre`: 28 módulos. De `nudos/fisica/` entran `asentar`, `contacto`, `integrador`, `manos`, `materiales`, `solidos` y `varilla`; no entran `atar`, `calidad`, `usar` ni `tela`, ni un archivo nuevo que ninguno de ellos importe. Comprobado el 29 nov), `config/cuerdas.yaml`, las versiones de Python, numpy, scipy, ipctk y PyYAML, `NUDOS_MOTOR` y `NUDOS_TALLAR`. Un acierto da el mismo modelo byte a byte, así que `referencia` y `comparar` siguen sirviendo para comprobar un cambio de código. Los worktrees con el mismo código comparten lo guardado. Con `NUDOS_SIN_CACHE=1` no se usa; en la suite, tampoco en las pruebas que parchan (`monkeypatch`). Una orden que ve cambiar el código mientras corre deja de usarlo. Ocupa como mucho 2 GB: lo que lleva más tiempo sin usarse se borra primero. El atado guardado del video y su error atado (`video.errores`) llevan la huella del mismo modo, con lo que importa `nudos/animar.py`.

## La voz y la música

- **La voz y la música generadas (T23)** corren aparte, como Blender, en `D:\nudos\ia` (`NUDOS_IA`): uv, Python 3.12 y PyTorch con CUDA, Qwen3-TTS, el alineador forzado Qwen3-ForcedAligner (los tiempos de cada palabra, para los subtítulos), el reconocimiento de voz Qwen3-ASR (lo que dicen las grabaciones de Gabriel), la restauración Sidon (una grabación casera como de estudio), FluidSynth y los bancos de sonido. `nudos/ia.py` dice cómo se instaló cada uno; al correr no se baja nada (`HF_HUB_OFFLINE=1`), y cada descarga nueva se le pide a Gabriel. La voz de los videos es la de Gabriel, clonada como de estudio (`voz.VOZ`): su muestra va fuera de git, en `entradas/_voz/`, porque el repositorio es público; en un worktree, `NUDOS_ENTRADAS` dice dónde está.

## La máquina se comparte

- **Una sola sesión a la vez trabaja en la carpeta de A:.** Una sesión en paralelo trabaja en su propio worktree de git, con el venv de A: (`A:/Scouts/06 Identidad/Diseños Propios/Libro Nudos/.venv/Scripts/python`) y desde la raíz de su worktree, para que importe su copia de `nudos`. Sus cambios llegan a `main` con un merge o un rebase.
- **Mientras se itera, solo las pruebas de lo que cambia** (Gabriel, 29 nov): corre los archivos de prueba del código que tocas (`python -m pytest tests/test_<módulo>.py`, o con `-k`), y la suite entera una sola vez, antes de integrar a `main`, como pide la definición de terminado del plan.
- **El motor, en varias sesiones a la vez, y la tarjeta, de a una** (Gabriel, 21 dic; la regla entera, con los límites, en `CLAUDE.md`, «Cómo se trabaja con sesiones»). Van solas la suite entera, los videos en 4K y la que use las dos cosas, como un atado con las cinco fallas a la vez mientras dibuja fichas (87 a 99 % del procesador, medido). El motor, Blender y la suite comparten la CPU, la tarjeta y la memoria. Con otra sesión dibujando, la suite tarda varias veces más; dos renders en la misma tarjeta rinden solo un 15 % más que uno, y el 4K se quedó sin memoria al armarse con otras sesiones corriendo. Con Blender dibujando solo, el procesador va al 25 % y quedan 15 GB de RAM libres (medido el 30 nov). Antes de lanzar una corrida larga, mira si ya corre otra que use lo mismo (`Get-Process blender` y los `python` que gastan CPU). Si corre, espera a que termine o pregúntale a la gestora cuál va primero.

## Google Drive

- **Google Drive está apagado a propósito** (Gabriel, 29 nov). Lo de abajo vale cuando está encendido.
- **Google Drive respalda la unidad A: entera**, también `.git/` y `.venv/`. Si git no puede escribir un archivo porque Drive lo tiene abierto, se reintenta. Si el clon se daña, se vuelve a clonar desde GitHub: todo lo que importa está subido.
- **Lo que va en D:, fuera de Drive** (Gabriel, 29 nov: «Mueve todo lo que tengas que mover al disco D:»):
  - `build/` está en `D:\nudos\build`. En A: hay un enlace de carpeta (una junction), así que las rutas son las de siempre y git la sigue ignorando. Si falta: `New-Item -ItemType Junction -Path build -Target D:\nudos\build`.
  - Los worktrees nuevos, en `D:\nudos\Worktrees` (Gabriel lo cambió en la app el 29 nov). Los tres que ya corrían se quedan en `.claude/worktrees` de A: hasta que se archiven.
  - El venv, pendiente: se mueve igual, con las sesiones detenidas.
- **El respaldo de `entradas/`** está en `D:\nudos\respaldo\entradas` (29 nov: 496 archivos, comparados uno por uno). Se vuelve a hacer con `robocopy entradas D:\nudos\respaldo\entradas /E` cuando entran fotos o grabaciones nuevas; sin `/MIR`, para que un borrado en A: no borre la copia.
  - Los sonidos de Sonniss, en `D:\nudos\sonidos\Sonniss` (Gabriel, 30 nov). Su licencia está ahí: no entran a git, al sitio ni a ningún modelo de IA. `sonido/Sonniss/` quedó excluida en `.git/info/exclude`, por si vuelven a caer ahí.
- **Lo que se queda en A: y por qué:** `entradas/` y `revision/`, porque Drive es su único respaldo; `recursos/`, porque casi no cambia; y `.git`, porque con un enlace `git worktree list` da como carpeta principal la de D: (probado en una copia) y la app se confundiría. D: no tiene respaldo: ahí va solo lo que se vuelve a generar.

## El sitio

- `sitio/vendor/` tiene three.js 0.160.0 (con los complementos del visor físico de T24), lygia y las fuentes, con versión fija, para que el visor no dependa de servicios externos. Si alguno cambia, se actualiza `sitio/vendor/LEEME.txt`. El sitio no acepta imágenes.
- Una URL que ya tiene un QR impreso no cambia nunca. Desde T2, esas URL se registran en `publicados.txt`. Las URL tienen la forma `https://gaboelc.github.io/nudos-431/<slug>/`, así que ni el usuario de GitHub ni el repositorio se renombran.

## Lo que vive fuera de git

- `D:\nudos\cuadros\<slug>\`: el atado, los errores, «En la práctica» y los cuadros dibujados del video. La previa siguiente sale de ahí y dibuja solo lo que cambió. Los cuadros de las previas (`completo-previa*`) se guardan sin comprimir y el programa no borra los que ya no sirven: el 22 dic pesaban más de 400 GB. Los del 4K sí se borran al armar.
- `D:\nudos\previas\29-nov\`: las tres previas de T22b y `mesa-luz-antes-y-ahora.png`.
- `D:\nudos\respaldo\git-antes-de-limpiar-22dic.bundle`: todo el git antes de la limpieza del 22 dic; al lado, `ramas-locales-borradas-22dic.txt`. Una rama se recupera con `git branch <nombre> <commit>`, o con `git fetch <bundle> <rama>`.
- `D:\nudos\publicar`: el clon limpio para publicar.
- En A::
  - `build\falla\` y `build\atar\`: los cuadros de `prueba-falla` (el as de guía y la mesa) y la previa de la eslinga;
  - `build\utileria\apretados\`: las copias apretadas con el motor (el amarre, el tensor, el prusik y el pescador doble);
  - `revision\`: las hojas privadas de revisión (voz, música, sonido, guion, firme, tallado, t21e, antes-de-t19, utileria).
- `D:\nudos\ia`: la voz y la música (`NUDOS_IA`).
- `recursos/`, `entradas/` y `revision/`, en A:.
