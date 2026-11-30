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
