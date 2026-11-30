# Historial: lo cerrado que tenía el plan

Lo que tenía `tasks/plan.md` el 29 nov y ya no hace falta para seguir, tal como estaba.

### Lo hecho

El detalle de cada tarea cerrada (diseño, «Cómo se hizo», ramas y commits) está en `tasks/historial.md`. No hace falta leerlo entero: busca con `grep` el bloque de la tarea que se parece a la tuya.

- **Fase 1, el as de guía de principio a fin (T1 a T4; puntos de control 1 y A):** la especificación v0, la escena 3D compartida y el visor publicado, las imágenes de impresión con el error común y las vistas finales, y la ficha con QR. El prototipo del as de guía se portó entero a `nudos/`, `render/` y `sitio/`; lo que pasó adónde, en el historial.
- **Fase 2, piloto por tipo de nudo (T5 a T7c; puntos de control 2 y B, 11 nov):** el anfitrión con el ballestrinque sobre el poste (T5), dos cuerdas con la vuelta de escota (T6), alternativas y precauciones (T6b), la plantilla del amarre cuadrado sobre la cruz (T7), las mejoras del render (T7b) y el nudo terminado apretado (T7c). T8, la cabeza de turco sobre el tubo, quedó provisional: Gabriel la deja para el final, y nada nuevo usa su tubo ni su plantilla.
- **Fase 3 (T9 y T10; punto de control C):** la skill `nudo-nuevo`, con su corrida dorada a ciegas, y `python -m nudos estado`, con el registro de filtros.
- **Fase 4, tandas 1 a 4 (12 a 18 nov):** 32 nudos en el sitio, en `cuerda-ok` y con el filtro 1. Entraron los anfitriones destorcedor, estaca, palos y cabo, las plantillas del amarre diagonal, el redondo, el trípode, el refuerzo de cabo, el adujado y el puño de mono, y el formato llegó a la v1.9 (la v1.10, el 23 nov, es `dos_firmes` en una cuerda, para el cordino del prusik). Gabriel cerró el punto de control de la tanda 4 el 23 nov. Desde el 17 nov, construir usa todos los núcleos (`nudos/procesos.py`), y desde el 22 nov `referencia` y `comparar` comprueban en una línea que un cambio no mueve los nudos hechos.
- **Gastar menos tokens (15 y 22 nov):** los borradores van con esfuerzo medio y usan `diagnostico` y `ampliar` en vez de scripts propios; el plan se separó del historial. Las reglas que siguen vigentes están en `CLAUDE.md`.
- **El plan y `CLAUDE.md` más cortos (29 nov):** lo cerrado que quedaba en el plan y en la lista pasó al historial, salvo T18, T21 y T22, que esperan a que cierren T21e y T22b; el detalle de las órdenes pasó de `CLAUDE.md` a `docs/comandos.md`.

### Fase 4: producción de los 30 nudos restantes

Las cinco tandas están cerradas. Sus tablas (los nudos de cada tanda y la carpeta de `entradas/` de cada uno) y lo que pedía el punto de control de cada tanda están en el historial.

**Lo pendiente de la fase 4.** Las tandas 1 a 5 están en el sitio (35 nudos); la propuesta y el «Cómo se hizo» de la tanda 5 están en el historial.
- **T8, la cabeza de turco,** al final del plan, con el método plano de abajo. La versión sobre el tubo, que Gabriel no entendió, está en el historial (T8).

### Fase 5: render en Blender, motor de física y videos (propuesta, 23 nov)

De dónde salió esta fase (los reels de elasthic y su paquete *Studio in a Folder*), qué es ese paquete y lo que mostraron las primeras pruebas de concepto (23 nov) están en el historial.

**Decisiones de esta fase.**
1. **La geometría se sigue calculando en `nudos`.** Blender solo lee `build/<slug>/modelo.json` y dibuja. La especificación sigue siendo la fuente de verdad y las comprobaciones de cruces no cambian.
2. **Blender corre sin interfaz desde Python**, como hoy Edge: `blender --background --python render/blender/escena.py -- <argumentos>`. La ruta sale de `NUDOS_BLENDER`, como la de Edge sale de `NUDOS_CHROME`, y la versión queda fija (5.2 LTS), como three.js en `sitio/vendor/`.
3. **Edge se queda para armar los PDF** (`ficha.html` y el libro); Blender reemplaza solo a las imágenes.
4. **El orden (Gabriel, 23 nov):**
   1. **Prueba de concepto del motor** (T14a), en la rama `poc/motor`. Punto de control D.
   2. **Prueba de concepto del render en Blender y del video, con la cuerda del motor** (T14b), en la rama `poc/render-motor`. Punto de control E: Gabriel decide D10 y D11, y si compra el paquete.
   3. **Recién con las dos aprobadas se implementa:** el motor (T15), las fichas en Blender (T16), la animación (T17) y los videos (T18), probados con los nudos piloto.
   4. **Al final, todos los nudos a la vez** (T19): se calculan, se dibujan sus fichas y se arman sus videos en una sola corrida. No hay tandas ni etapas.

   Las pruebas de concepto viven en sus ramas y no entran a `main`. Lo que se implementa se escribe de nuevo en `nudos/` y `render/`, con sus pruebas. Esta fase va antes del libro y la edición 1 (la fase 6).
5. **Todas las fichas se rehacen** con el render nuevo (Gabriel, 23 nov), también las de los nudos aprobados y publicados.
6. **La forma de la cuerda la da un motor de física propio, en Python** (T15), no la física de Blender. Blender no tiene un simulador de cuerda: se arma con *cloth* o con cadenas de cuerpos rígidos, y una cuerda delgada que choca consigo misma se atraviesa, y en un nudo eso cambia los cruces sin avisar. Además, el visor, las fichas y la comprobación de cruces viven en Python. El motor reemplaza a la relajación y al apretado, y también sirve para animar (T17).

#### T14a y T14b: las pruebas de concepto (cerradas)

Las dos pruebas de concepto y los puntos de control D y E están cerrados (24 nov). Su detalle está en el historial, y el código, en las ramas `poc/motor` y `poc/render-motor`, con su `LEEME.md`. Lo que aprendieron va abajo, en cada tarea.

#### T15: Motor de física de la cuerda (cerrada)

Cerrada el 28 nov, con los amarres tallados de T15e: Gabriel aprobó el filtro 1 de los cuatro amarres con sus fichas impresas con el motor. El diseño y el «Cómo se hizo» de T15a a T15f, con los ahorcados apilados y los amarres tallados, están en el historial (el de T15g va con T16, abajo). Lo que dejó abierto:
- **Para T21e:** volver a medir el giro del palo con el amarre tallado. Con el de antes, el error («ahorcados por fuera») aguantaba 2 veces más que el bien hecho.
- **El redondo y el trípode:** los ahorcados se ven como grapas sobre una banda plana. Para que aprieten la banda entre los palos, los puentes de las vueltas tendrían que hundirse bajo ellos (caben unos 0,6 d), en la traza, y eso cambia también los pasos 2 y 3 y el error.
- **Las fichas del sitio se arman sin el motor:** el sitio ya muestra el trazado tallado, y el apretado tallado (`tallar`) llega con T19.
- **Los ahorcados del amarre cuadrado, por encima del firme y apilados** (28 nov, por T22b; el 29, el apretado del video y el firme sin zigzag): en `main`, con el filtro 1 de Gabriel; el detalle, en el historial. **Para T21e y T22b,** lo que quedó justo:
  - La pausa del paso 1 del video (`animar.poses_plantilla`) mezcla las fichas de los pasos 1 y 2, y el ballestrinque de inicio se acerca a sí mismo: queda a 0,982 d sin el motor (`test_las_poses_del_amarre_miden_lo_mismo`) y a 1,006 con él (el mínimo es 0,95), y eso salta sin orden con cualquier cambio del firme o del motor: con `SEPARA_TREPA` 0,9, quedaba a 0,916. Si cambia el motor, el firme o la pausa, hay que volver a medirla (`prueba-atar` y esa prueba). La mezcla podría empezar después del ballestrinque.
  - El error con el motor también salta sin orden: con `SEPARA_TREPA` 1,1 tenía un cruce de más en el paso 5. Si cambia el firme, hay que construirlo con el motor (`--motor construir amarre-cuadrado`).
  - La curvatura de la comprobación (`curvatura_min` con `ventana=1`) compara cada tramo con el que está dos más allá, así que no ve un zigzag de dos nodos, que deja esos dos tramos paralelos. Por eso el asentado de respaldo (`libre.asentar_o_relajar`) no saltó con el firme en zigzag (28 nov): un nodo quedaba 0,26 d fuera de la recta de sus vecinos, cuando lo normal con el motor es menos de 0,08. Una medida nodo a nodo lo vería.

#### T16: Las fichas se renderizan en Blender (cerrada)

Cerrada el 25 nov, con T15g: `imprimir` dibuja con Blender (Cycles) la escena, la cámara y los nombres que arma three.js en Edge, con la sección aplastada activa (`APLASTAR = True`), y `comparar` tolera el ruido de Cycles. Gabriel aprobó la página de prueba (`prueba-blender`). Tarda unos 4 s por imagen (los 36 nudos, unos 25 min), y las fichas de todos los nudos se rehacen en T19. El diseño y su «Cómo se hizo», con el de T15g, están en el historial.

#### T17: Animación entre pasos (cerrada)

Cerrada el 25 nov: Gabriel aprobó los 10 s de prueba del as de guía y del amarre. La orden es `python -m nudos prueba-atar`. El diseño, su «Cómo se hizo» y lo que dejó abierto para T18 (que T18 resolvió) están en el historial.

## Riesgos que ya pasaron

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Pulir los renders sin evidencia de un problema de lectura | Bajo | T7b decide con una página de prueba impresa; solo entra lo que se nota en el papel |
| Los nudos sobre poste y los amarres no caben en el modelo plano del prototipo | Alto | Se atacan primero en la fase 2 (T5 y T7); si el anfitrión falla, los enganches pasan a plantillas |
| Los renders de three.js no se leen bien impresos | Medio | Página de prueba en el Punto de control A; alternativa con Blender usando la misma geometría |
| El render de Blender no repite la misma imagen y `comparar` deja de servir | Medio | Semilla fija y un solo denoiser; si aun así cambia, una tolerancia documentada en `comparar` (T16) |
| Animar los nudos libres resulta más difícil de lo previsto (la cuerda se atraviesa entre cuadros) | Alto | El motor de T15 no deja que la cuerda se atraviese (IPC con CCD); pilotos con el as de guía y el amarre cuadrado en T17 antes de comprometer los 36 videos; las fichas y el visor no dependen de los videos |
| El motor de física es lento, no converge o no repite el resultado | Alto | La prueba de concepto (T14a) mide las bibliotecas antes de comprometerse; Newton con búsqueda en línea y CCD, en `float64` y en CPU; si es lento para los videos, Warp en la GPU solo para animar |
| Las bibliotecas del motor no tienen versión para Python 3.14 en Windows | Medio | La prueba de concepto (T14a) lo comprueba primero; las alternativas son compilar `ipctk`, usar Warp o escribir la barrera y la CCD de tramo con tramo en `numba` |
| Los videos largos no caben en las 2 semanas de render | Medio | T20a mide Cycles y EEVEE en 4K antes de elegir el aspecto; los cuadros repetidos se dibujan una vez |
| Un video de 2 min en 4K llena el disco (unos 240 GB de cuadros) | Medio | Se arma por tramos en un intermedio sin pérdida, y los cuadros van a D: |
| La gravedad en lo que cuelga desestabiliza al motor (Newton sin la viscosidad) | Alto | T21c con el as de guía antes que nada; plan B: los resortes se quedan y lo flojo cuelga como una catenaria dentro de la guía |
| Ninguna voz local suena natural en español | Medio | Prueba de escucha a ciegas; si ninguna convence, ElevenLabs (Gabriel, 26 nov) |

## Lo que se reescribió al separar los archivos (29 nov)

Las líneas del plan y de `CLAUDE.md` que no quedaron iguales en otro archivo, tal como estaban: los apuntes para la próxima sesión que reemplazaron los de `tasks/t/`, y las reglas que `CLAUDE.md` dice ahora más corto.

**Del plan:** la ubicación, D1 y D5.

**Ubicación:** el repositorio es [`Gaboelc/nudos-431`](https://github.com/Gaboelc/nudos-431). La carpeta `A:\Scouts\06 Identidad\Diseños Propios\Libro Nudos` es una copia que se actualiza al final de cada sesión, y es el único lugar donde viven las imágenes de `entradas/`.
- **D1 Postura de seguridad (resuelta, la decidió Gabriel):**
- **D5 Entorno (resuelta):** se trabaja desde la app de Claude con la computadora vinculada (ver la decisión de arquitectura 8).

**De T8:** la cabecera de lo que decidió Gabriel.

1. El método es el plano, con estos 6 pasos y estos cruces.

**De T21e:** el apunte para la próxima sesión.

**T21e, para la próxima sesión (29 nov; Gabriel pidió cerrar las sesiones).** La sesión de T21e trabajó en la rama `claude/t21e-error-aplicacion-e7b22b` (el worktree `epic-stonebraker-96724f`). Todo lo que Gabriel aprobó está en `main`, y la rama queda subida a GitHub. Lo cerrado, con su detalle, está en «T21e» del historial.
- **Lo que falta, en este orden:**
  1. **La repisa de la eslinga:** el diseño está abajo («La repisa de la eslinga») y espera a que Gabriel lo apruebe, con sus tres decisiones. Después: los extremos más largos y las manos que los suben hasta el palo (`fisica.usar`), las anclas que tiran con el peso, las juntas y los movimientos como en la mesa (`practica.armar_mesa`), y su previa (`render/blender/previa_mesa.py` sirve de base).
  2. **El error de la eslinga:** su terminado con el error necesita su trazado (`error.terminado`, formato v1.15), y para trazarlo, la foto de Gabriel (punto 7).
  3. **Los cuerpos** (`nudos/fisica/cuerpos.py`, el punto 3): las tres fallas de la eslinga (`subir-la-tabla`, `lejos` y `sola`) y las dos del amarre (`empujar-el-palo` y `correr-el-palo`).
  4. **El error del amarre tallado y sus fallas:** esperan la prueba de Gabriel con cuerda real (punto 7), que decide entre la física y el plan B (lo medido, abajo, en «El giro del palo con el amarre tallado»). Hoy `prueba-falla` arma solo la aplicación de una plantilla.
- **Para T22b:** `video.atar` todavía rechaza la eslinga, porque su última pose lleva 16,6 d de cola de más y el modelo tiene apretado. Con `animar.apretado_quieto(modelo)` (el motor no la aprieta), la cola se queda como está y la puede dejar pasar. Se le avisó el 29 nov.
- **Lo que espera a Gabriel:**
  - Aprobar el diseño de la repisa, con sus tres decisiones.
  - Las pruebas con cuerda real del punto 7: el amarre con los ahorcados por encima y con la cuerda floja, la eslinga con el seno por debajo (con su foto), y la eslinga sola o con las vueltas lejos de la punta.
- **Lo que decide Gabriel:**
  1. Si la escena empieza con la tabla colgada (como dice el guion) o si se ve cómo se cuelga, como la mesa que se arma: las manos suben los extremos hasta el palo en cámara rápida y después se suelta la tabla. Recomiendo como dice el guion: los pasos ya enseñan el nudo, y así la escena dura 11 s.
  2. Cómo quedan los extremos en el palo: cada uno con unas vueltas, quietas, dibujadas por T22c (lo que recomiendo, porque la cámara los ve de lejos), o unidos con un as de guía con su gaza alrededor del palo, como dice la ficha («únelos con un as de guía»), que es otro nudo que atar.

**De T22b:** el apunte para la próxima sesión.

**T22b, para la próxima sesión (29 nov; Gabriel pidió cerrar las sesiones).** La sesión de T22b trabajó en la rama `claude/amazing-sammet-1fc865` (el worktree `amazing-sammet-1fc865`). Lo que Gabriel aprobó está en `main`; la rama queda subida a GitHub, sobre este `main`, con lo que espera su visto bueno. Lo cerrado, con su detalle, está en «T22b» del historial: la primera parte, la cámara más quieta, los palos de rollizo, el capítulo de errores y «En la práctica» del as de guía.
- **En la rama, sin integrar** (tres commits sobre este `main`):
  - «En la práctica» del amarre cuadrado, la mesa que se arma: la pata explicada de cerca, a 3 veces, con la primera frase, y lo demás en cámara rápida con la segunda (`montaje._horario_mesa`; `video.practica` guarda también la `Mesa` de T21e). Su «Cómo se hizo» va en la rama, en «T22b» del historial. Gabriel tiene la previa del amarre desde el 29 nov (3:33, con la mesa y los ahorcados nuevos) y todavía no la aprueba.
  - Cuando Gabriel apruebe las dos previas: rebasar la rama si `main` se movió, correr la suite entera, llevarla a `main` como avance directo y marcar la lista.
     - Los otros cambios de luz son los cortes entre el estudio y el campamento (abajo, en lo que espera a Gabriel).
  3. **La repisa de la eslinga,** cuando T21e la entregue (su diseño espera a Gabriel) y T22c la dibuje: entra por `practica.PRACTICAS` y `utileria.LUGAR_DE`, como la mesa. Hoy, su hueco.
- **Lo que espera a Gabriel:**
  - Aprobar la previa del amarre con la mesa y la de la eslinga.
  - Decidir si se suavizan los cortes entre el estudio y el campamento. El campamento está a la sombra de los árboles: al entrar a «En la práctica», el brillo medio baja de unos 112 a 70 u 80, y al volver al estudio sube a más de 90. Se puede aclarar el campamento o poner un fundido corto en esos cortes.
  - Comprobar con cuerda real la falla de cada error de los tres pilotos (en la lista).

**De T22c:** «En qué quedó».

**En qué quedó (29 nov, al cerrar la sesión de T22c).** Gabriel pidió cerrar las sesiones: aquí va lo que la próxima necesita para seguir. Lo hecho (el diseño, las cinco descargas de los pilotos, la base, el comedor del as de guía y la mesa del amarre cuadrado con los cuadros del motor, y el tensor y los prusiks del comedor) está en `main`; su «Cómo se hizo» está en el historial («T22c: lo hecho hasta el 29 nov»).
  - con `--aplicacion` y la carpeta de `prueba-falla` de un nudo, sus cuadros clave en su lugar, en `build/utileria/<slug>/prueba.pdf`. Hoy hay dos: `build/falla/as-de-guia` y `build/falla/amarre-cuadrado`, en el worktree de T21e;
  - **La repisa de la eslinga de andamio,** en la cocina: T21e dejó su diseño en su bloque del plan («La eslinga de andamio, en la repisa de T22c», 29 nov), que espera a que Gabriel lo apruebe y decida tres cosas.
    - Si Gabriel elige que los extremos queden en el palo con unas vueltas quietas (su decisión 2, la que recomienda T21e), esas vueltas las dibuja la utilería.
  - el diseño de la repisa de T21e, con sus tres decisiones (en el bloque de T21e);
- **Las decisiones de Gabriel que valen para lo que falta** (28 y 29 nov):
  - la medida de la escena en los nueve nudos que la piden («Los anfitriones», abajo);
  - la bandera de Costa Rica, la civil, sin el escudo;
  - la pañoleta escaneada (`entradas/_utileria/panoleta-431.jpg`, fuera de git): roja (175, 29, 32), con un ribete azul (33, 65, 129);
  - el toldo arena (172, 152, 112), la tienda caqui y la lona de la leña café;
  - los árboles del comedor a 6,25 m, y cada prusik a 25 cm de su esquina.
- **La rama:** todo está en `main`; en la rama `claude/suspicious-jemison-a1a102` no queda nada más.

**De `CLAUDE.md`:** la cabecera, las reglas y los modelos.

El plan está en `tasks/plan.md` y la lista de tareas en `tasks/todo.md`; los dos tienen solo lo vigente y lo pendiente. Lo cerrado (diseños, «Cómo se hizo», ramas y commits de cada tarea) está en `tasks/historial.md`: no lo leas entero, busca con `grep` el bloque de la tarea que se parece a la tuya. Al cerrar una tarea, su diseño y su «Cómo se hizo» pasan del plan al historial, y en la lista queda solo lo que falta. Trabaja una tarea a la vez, marca lo que termines y detente en cada punto de control para que Gabriel revise. Las decisiones que siguen pendientes están en la sección «Decisiones previas» del plan.
Desde la raíz del repositorio, con Python 3.11 o más reciente. Va una línea por orden: lo que hace cada una en detalle (sus opciones, lo que deja y dónde, lo que necesita y las variables que lee en un worktree) está en `docs/comandos.md`. Antes de usar una orden que no conoces, lee ahí su entrada (búscala con `grep`).
- La especificación de cada nudo (`specs/<slug>.yaml`) es la fuente de verdad. Su formato está en `docs/formato-spec.md`. Todo lo demás se genera, así que nunca edites `build/` a mano.
- Las fuentes (Animated Knots, el manual de la Tropa y cualquier otra) son entrada, nunca contenido. Viven en `entradas/`, que está fuera de git. No copies su texto ni sus imágenes al repositorio, al sitio ni al libro.
- El texto va en español, en tuteo y es propio. Las fichas no usan términos propios de una sección, como Tsurí, Trillo, Consejo de Wak o patrulla. Esos términos van solo en los anexos de cada sección.
- Las pruebas automáticas no detectan un cruce mal leído si el error se repite igual en todos los pasos. Por eso el filtro 1 es obligatorio antes de publicar: Gabriel ata cada paso con cuerda real.
- De los probadores se registran solo el rol y un código anónimo, nunca nombres. La tabla que une códigos con personas vive fuera del repositorio.
- Seguridad: ningún nudo del libro se usa para sostener, subir o bajar a una persona en actividades del grupo. La excepción son los amarres: con ellos se arman construcciones a las que la gente se sube, así que sus fichas no dicen lo contrario. Los usos de rescate se explican como conocimiento, y la práctica con personas solo se hace con instructor y equipo certificados.
- **Modelo y esfuerzo de cada sesión** (Gabriel, 15 y 22 nov), para gastar menos tokens:
  - Los borradores de nudos sin código nuevo arrancan con esfuerzo medio.
  - El diseño y el código de plantillas y anfitriones van con el modelo grande y el esfuerzo de siempre.
  - Las sesiones que solo leen, construyen, comparan, integran o publican van con un modelo más barato, como Sonnet.
- **Menos sesiones encadenadas** (Gabriel, 22 nov): cada sesión nueva arranca en frío y vuelve a leer `CLAUDE.md`, el plan y el código. Una tarea corta, o una que sigue a lo que una sesión ya tiene en contexto, se hace en esa misma sesión. Se abre otra solo para trabajo largo que pueda ir en paralelo, en su worktree, como el diseño de una plantilla. Las sesiones terminadas y ya integradas en `main` se archivan, para que la lista de sesiones enlazadas siga corta. `.claude/settings.json` apaga en este proyecto los plugins que no usa (datos, diseño, gestión de plugins y agent-skills).
