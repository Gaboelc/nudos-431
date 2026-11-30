# Historial: el pulido a fondo, T20 a T24

Estaba en el plan hasta el 29 nov. La propuesta y sus decisiones están cerradas; las tareas que siguen abiertas son T21e, T22b y T22c (`tasks/t/`).

#### El pulido a fondo: T20 a T24 (propuesta del 26 nov; Gabriel la aprobó el mismo día)

**De dónde sale.** Gabriel (26 nov) sintió que el render de Blender, el motor de física y el sonido no tuvieron la profundidad necesaria. Era el pendiente de T18 «Pulir a fondo el render en Blender y el motor de física». Pidió:
- **Render:** más elaborado, un material de cuerda con textura y relieve de verdad, una escena menos plana, videos más fluidos y videos más largos y útiles (paso a paso, errores comunes y una aplicación). Se pueden instalar complementos y programas.
- **Motor:** una cuerda que se mueva con fluidez y que no se encoja en cada paso.
- **Sonido:** más dinámico, con música (la elige o la crea Claude) y con voz.
- **Varios:** la marca naranja del chicote a veces deja de verse cuando la cuerda se encoge, y la tarjeta de los pasos puede ser más llamativa.
- **Repositorios para revisar:** lygia, react-three-rapier, react-postprocessing, librosa y video-shotcraft (abajo, qué se usa).

Va antes de T19: si T19 corriera hoy, gastaría 10 u 11 días de render en un aspecto que se va a cambiar. **El resultado esperado:** un video por nudo que enseña (el paso a paso con voz), corrige (los errores), muestra para qué sirve (la aplicación) y se ve y suena como un producto profesional, con una cuerda que se mueve como cuerda. Las fichas impresas solo cambian si se leen mejor en papel.

**Lo que decidió Gabriel (26 nov):**
1. **Video completo y reel.** Cada nudo tiene un horizontal de unos 2 min con apertura, paso a paso con voz, cómo revisar que quedó bien, errores comunes, aplicación y cierre, y capítulos para YouTube. El visor lleva el capítulo del paso a paso, por el límite de 1 GB del sitio. Además, un reel vertical de 45 a 60 s.
2. **La voz:** primero el mejor modelo local gratis, sin importar cuánto tarde en generarse. Si ninguno convence, ElevenLabs.
3. **Las aplicaciones son con objetos,** y D1 no cambia: solo los amarres sostienen personas. La propia ficha de la eslinga de andamio dice «no la uses como andamio ni como columpio», así que su aplicación es una repisa colgante. Si la ficha tiene sección de seguridad, entra también al video.
4. **Render: unas 2 semanas para los 36 nudos.** La prueba del cuadro final mide Cycles contra EEVEE, y el video usa el que se vea mejor dentro de ese tiempo. Las fichas siguen en Cycles.
5. **La música la elige y la crea Claude** (T23).

**Lo que había (medido el 26 nov):**
- **La cuerda en Blender** es un tubo de 32 lados, con la trenza como textura y relieve (bump), sin geometría, con rugosidad 0,8 y sin brillo de tela (dejaba un halo en el borde de los cruces). En el video hay un anillo cada 0,2 d sin suavizar (las fichas usan 0,08 d con Catmull-Rom), y todas las cuerdas son azules, así que los nudos de dos cuerdas saldrían mal.
- **La escena:** el render va sobre blanco. La mesa solo recibe sombras y nunca se ve, el fondo es de un color plano y hay dos luces de área. La vista es «Standard» con exposición −0,55, porque AgX lavaba el azul. No hay profundidad de campo, ni desenfoque de movimiento, ni compositor.
- **«Encogerse».** Cada paso de la ficha es un dibujo aparte, con su propio largo (el as de guía: 71,0, 87,6, 84,6, 86,8, 94,9, 102,6 y 109,7 d). El video conserva cada pose exacta, así que la mano *recoge* la punta (quita nodos: 2,2 s en los pasos 3 y 4 del as de guía) y después *enhebra* (`_partir` agrega nodos, y la cuerda le sale de la mano).
- **La «marca naranja»** es el resaltado ámbar del tramo que se mueve. Va por índice de nodo (`_tramos` en `prueba_atar.py`), así que desaparece cuando la cuerda se acorta por debajo de su comienzo, o cuando la pausa de una plantilla corta la cuerda en el hito. El remate del chicote (granate oscuro, 0,8 d) casi no se ve con la exposición −0,55.
- **El movimiento:**
  - Cada nodo tiene un resorte de 5 N/d hacia la guía, y la viscosidad (0,2 N·s/d) pesa unas 6000 veces más que la inercia. La cuerda no se mueve como cuerda: se deforma hacia la guía como una masa espesa.
  - «Acomodar» lleva cada nodo en línea recta, que es un morph.
  - Las velocidades de la mano cambian en seco (de 5 a 2,5 d/s cerca de un cruce).
  - Las plantillas van en cámara rápida (×3 y ×5), y `retiempo` toma el cuadro más cercano cuando cambia la cantidad de nodos, que al enhebrar es casi siempre.
- **El video:** dura unos 45 s y solo trae los pasos. El paso 1 no se anima. La cámara mezcla dos tomas en línea recta, se queda quieta 0,5 s y se mueve 0,8 s. La tarjeta es HTML de Edge, con un fundido lineal de 0,25 s.
- **El sonido:** mono, con los tres efectos de T18 (el clic, el golpe y el roce granular, que Gabriel aprobó). No tiene música ni voz, y la sonoridad no está normalizada.
- **El costo:** 8 s por cuadro en 4K, unas 7 h por nudo con el vertical. El motor tarda unos 15 min por piloto.
- **El visor:** three.js 0.160.0 con ACES, sombras VSM y la trenza en un canvas de 512 px. No tiene postprocesado ni mapa de entorno, y el cambio de paso es instantáneo. La versión 0.160 ya trae AgX y la anisotropía del material físico.

**Las tareas:**

| Tarea | Qué | Tamaño | Sesión |
|---|---|---|---|
| T20 | El aspecto: material, escena, luz, cámara; Cycles o EEVEE | L | «El aspecto», en su worktree |
| T21 | El motor al atar: largo fijo, manos que agarran, gravedad en lo que cuelga | XL | La del plan (modelo grande) |
| T22 | El video completo: capítulos, guion, cámara, tarjetas, errores, aplicación, reel | L | La del plan, después de T21 |
| T23 | El sonido: voz, música, diseño sonoro y mezcla | L | «El sonido», en su worktree |
| T24 | El visor: material, luz y postprocesado (lygia y three.js 0.160) | M | «El aspecto» |

Los pilotos son tres: el as de guía (libre), el amarre cuadrado (plantilla) y la eslinga de andamio (anfitrión, y la aplicación que pidió Gabriel).

#### Los repositorios sugeridos: qué se usa y por qué

- **lygia (sí, en la web):** va en el visor (el relieve de la trenza en GLSL, el ruido y el tramado) y en las tarjetas animadas del video, que dibuja Edge.
  - En Blender no sirve: Cycles no corre GLSL y lygia no trae OSL.
  - Su licencia, Prosperity 3.0.0, permite el uso no comercial, y el grupo lo es.
  - Se copian solo los archivos que se usan, con el texto de la licencia, como three.js en `sitio/vendor/`.
- **react-three-rapier (no):** Rapier simula cuerpos rígidos unidos con articulaciones. Una cuerda hecha de eslabones se atraviesa en un nudo apretado y cambia los cruces sin avisar, que es justo lo que impide la IPC con CCD del motor.
- **react-postprocessing (no, pero sí la idea):** el visor no usa React, y `postprocessing` de pmndrs pide three ≥ 0.168. Los pases que hacen falta ya vienen con three.js 0.160 (GTAOPass, SMAAPass y OutputPass), así que se usan esos sin cambiar de versión, y `exportar()` no se mueve.
- **librosa (sí, en el audio):** corta a compás la música generada (la candidata B) y comprueba la sincronía del audio armado. Pide Python ≥ 3.13 y numba: primero se prueba que instale en el 3.14 del venv, y si no, va en el entorno de la música.
- **video-shotcraft (como referencia):** una skill de Remotion con 124 fichas de tomas y notas sobre ritmo, sincronía con el pulso y sonido (Apache-2.0). Sirve de catálogo de ideas para la cámara, las transiciones y las tarjetas; su código no se usa.

#### Costos, orden y verificación del pulido

**Costos:**
- **Render:** 2 semanas para los 36. Cada nudo tiene unos 7200 cuadros del video largo y unos 3000 del reel (que cuestan la cuarta parte), así que hacen falta unos 4 s por cuadro de 4K en promedio. T20a mide si Cycles cabe; si no, va EEVEE.
- **Disco:** los cuadros van por tramos a D:. Con permiso de Gabriel, se borran los 36 GB de cuadros viejos del as de guía en `%LOCALAPPDATA%\nudos\cuadros`.
- **Dinero:** cero con la voz y la música locales. ElevenLabs entra solo si la voz local no convence: un plan mensual, durante uno o dos meses.
- **Instalaciones,** con permiso de Gabriel al momento de bajar cada una:
  - Los modelos de voz y ACE-Step, en entornos fuera de A:.
  - sfizz o FluidSynth, con un banco de instrumentos libre.
  - pyloudnorm y librosa.
  - La extensión Sapling Tree Gen de Blender.
  - Texturas y HDRI CC0 de Poly Haven.
  - Los complementos de three@0.160.0.
  - Los archivos de lygia.

**Orden.** Van en paralelo T20a y T24 (sesión «el aspecto»), T21 (la sesión del plan) y T23a y T23b (sesión «el sonido»). T22 integra todo, y después viene T19. Los puntos de control de Gabriel, cada uno con algo que ver u oír, son estos:
1. El cuadro final con sus costos (T20a).
2. El diseño del motor (T21a) y sus pruebas de 10 s (T21c y T21d).
3. La escucha de voces y músicas (T23).
4. El diseño del video, el guion y la maqueta de las tarjetas (T22a).
5. La previa entera de los tres pilotos (T22b).
6. Los pilotos en 4K.
7. El visor (T24).

**Verificación:**
- **Pruebas rápidas de cada módulo nuevo:**
  - El guion: términos de sección, tuteo y campos.
  - La voz, con un proveedor falso: el caché y los tiempos.
  - La música: los compases caen en los capítulos, y repite con la misma semilla.
  - La mezcla: LUFS, pico y *ducking*.
  - Las tarjetas caben.
  - La velocidad de la cámara es continua.
  - El motor, según T21.
  - La aplicación: la cuerda queda fuera de la utilería y las puntas llegan a sus anclas.
- **Las fichas no cambian** (salvo con T20c): con `referencia` antes y después, `comparar` da los 36 `modelo.json` iguales byte a byte.
- **La suite entera:** `.venv/Scripts/python -m pytest -n 4 --dist loadfile`.
- **De punta a punta:** `python -m nudos video <piloto> --previa` de los tres pilotos, con todo, y después en 4K.
