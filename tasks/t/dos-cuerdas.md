# Los nudos de dos cuerdas en el video

## Objetivo

Que la vuelta de escota, el pescador, el pescador doble, el rizo y el prusik aten sin fallas en el video, con sus dos cuerdas como dos cuerdas: cada una con su grosor, su color, su largo y sus cruces.

Gabriel (10 dic), a «¿Abro ya la sesión de las dos cuerdas en paralelo, o después del jueves?»: «Sí, ábrela» (`docs/decisiones.md`, «Los nudos de dos cuerdas, en una sesión propia y en paralelo»).

## Estado

Abierta el 10 dic. Lo que vio el atado de los 33 (`claude/atado-33-b2f9cc`, `tasks/t/atado-33.md` en esa rama) al atar la vuelta de escota el 10 dic con el código de ese día:
- Los tres pasos fallan en el primer cuadro.
- La pose del video junta las dos cuerdas en una sola polilínea (594 nodos), con un salto de 18 d entre el final de una y el comienzo de la otra.
- El motor del video (`seguir`) arma una sola varilla: ese tramo falso tiene resorte y choca con lo demás.
- Las dos van con grosor 1, y la gruesa es de 1,5.

Lo que ya existe: la ficha y el asentado manejan dos cuerdas; el integrador y el contacto ya aceptan varias varillas (`cortes`, `nodos_por_cuerda`).

El prusik tenía además un cruce al revés en los dos pasos. Con cada cuerda por separado no aparece (`cruces_al_reves`, 10 dic): venía de juntar las cuerdas, porque al entrar cordino por su firme se corría también la gruesa. Se vuelve a revisar en la fase 2, con el cordino que entra por sus dos tramos; por ahora no hay nada que preguntarle a Gabriel.

**La fase 1 está hecha (10 dic), sin tocar `animar.py` ni `fisica/`:** `nudos/dos_cuerdas.py`, el dibujo en `armado.py`, `prueba_atar.py` y `video._preparar_malla`, y 34 pruebas en `tests/test_dos_cuerdas.py` (4,6 s, sin el motor ni Blender). Pasan también las de `test_armado.py` y `test_video.py` sin Blender (116). El caché de los modelos y la huella del atado no ven el módulo nuevo (`cache.cierre`), y la huella de los cuadros de una cuerda no cambia. Lo que hace:
- **Las poses** (`poses_cuerdas`): cada cuerda con `animar.poses_video`, como un nudo de una cuerda, con su depósito, su cola y su largo fijo. Juntas en `X`, repartidas por `cortes`, que no cambian en todo el video (vuelta de escota: 269 y 325 nodos; pescador, 334 y 334; pescador doble, 499 y 499; rizo, 239 y 239; prusik, 406 y 860). Cuatro arreglos que una cuerda sola no necesitaba:
  - la cola de cada cuerda se vuelve a acostar lejos también de la otra (`_acostar_colas`, probando los dos órdenes); si no cabe, pasa por encima de ella (`_cola_encima`, la versión corta de la del atado: el rizo 1, con las dos puntas frente a frente, y el pescador doble 3);
  - la cola de la cuerda que no se mueve en un paso queda como en el siguiente (`_colas_quietas`): la cuerda quieta cambia a lo más 1,06 d, lo que su ficha se asienta distinto donde la otra le pasa por debajo;
  - lo que la pose agrega a la gruesa (1,5) descansa a su altura y no a 0,5 d (`_apoyar`);
  - la cuerda quieta de un paso «firme» recibe el poco depósito que le falta por el h de cada paso (0,03 d en el pescador doble).
- **La revisión** (`comprobar_cuerdas`): por cuerda, los mismos nodos en todos los pasos, el tramo de la ficha a menos de TOL_FICHA, los cruces del tramo de la ficha con su encima y su debajo en el orden de la ficha (también los de una cuerda con la otra), lo agregado solo por encima, y el contacto con los dos grosores. Los cinco, sin fallas. `cruces_al_reves`: los cruces que cambian de encima a debajo de un paso al siguiente; ninguno en los cinco.
- **El dibujo** (`reparto_video`, `piezas`, `escena_cuerdas`): una malla por cuerda, con su radio (la gruesa, 0,75), su estilo (la azul, «real»; la crema, «real-claro»), su parte del resaltado y la otra cuerda que la aplasta donde aprietan. Va en `armado.blender` (el video y la previa) y en `prueba_atar.renderizar_cuadros`; `video.dibujar`, que nadie llama, quedó con una cuerda. Si el cuadro no trae los nodos de las cuerdas, es un ValueError: hasta la fase 2, los cuadros del video salen todavía de la polilínea junta.

**La fase 2, el código (11 dic), rebasada sobre `main` con el atado de los 33 (511a325); sin el motor en un nudo de verdad, que espera la ventana de la gestora:**
- **El motor** (`fisica/atar.py`): `seguir` y `comprobar` llevan `cortes` y `grosores` (como argumentos, no en cada `CuadroGuia`). Una `Varilla` por cuerda con `material_de(grosor)`, el contacto de `asentar.contacto` entre las dos, la memoria de lo suelto por cuerda y el primer nodo de cada cuerda como la mano que sostiene. Con varias cuerdas, la guía va con largo fijo y sin cambiar de nodos (si no, ValueError). Sin `cortes`, nada cambia: las 13 pruebas de `test_atar.py` pasan, y 3 nuevas atan dos cuerdas cortas de 1,5 y 1 d (77 s todas).
- **La guía** (`dos_cuerdas.animar_cuerdas`): la cuerda que se mueve va con la guía de siempre (`animar._tramo_atado`, sacada de `animar_largo` sin cambiarla), con su mano en su propia punta; la quieta, de su pose A a la B en línea recta, con su firme en la mano (`_quieta`); y las dos se juntan (`_juntar`). Los cruces entre las cuerdas se siguen cuadro a cuadro con su encima (el de B, el de A o, si nace en el paso, la que se mueve encima; uno de A que llega a B al revés es una TrazadoError) y el tramo de encima sube sobre el otro la suma de los radios y HOLGURA_ENTRE (`_seguir_entre`, `_alturas_entre`). Armada sin el motor en los 20 pasos de los cinco, todos los cruces entre cuerdas quedan separados (lo peor, 0,10 d menos que la suma de los radios, en la vuelta de escota 3). Tres arreglos: la subida no llega a donde la misma cuerda pasa por debajo de otro cruce (en la vuelta de escota 2, dos cruces a 3 d se subían uno sobre otro hasta 15 d), salvo que sea el mismo punto (JUNTO_ENTRE: en el pescador doble 3, la crema pasa bajo la azul y sobre su cola ahí mismo); un cruce que renace toma el encima de B o de A a TOL_PISTA; y el primer cuadro sube si la guía de la que se mueve no parte de A (al enhebrar).
- **El cordino del prusik** (`_dos_firmes`): gana mitad por cada firme, con un segundo depósito que sigue derecho al último tramo y sin cola. El medio de la gaza es siempre el mismo pedazo (85,9 d en el paso 1, 86,1 en el 4). Sin fallas y sin cruces al revés: no hay nada que preguntarle a Gabriel.
- **El foco**: `PoseCuerdas.tramo_ficha()` y `.punta` son los de la cuerda que se mueve, y `video.simulacion` sigue esa punta al atar.
- **La entrada**: `animar.poses_atado` y `animar.animar` llevan los cinco por `poses_cuerdas` y `animar_cuerdas_paso`.
- `_cola_encima` de aquí se queda: la del atado pasa a 1,05 d de un eje de 1 d, y la gruesa mide 1,5.
- Pruebas: 40 en `test_dos_cuerdas.py` (7 s, sin el motor ni Blender).
- Lo que no hace todavía: el video no aprieta el nudo terminado. No es de las dos cuerdas: ningún nudo libre lo aprieta con largo fijo (abajo, «El apretado en el video»).

## Diseño: el motor y la guía con dos cuerdas (fase 2)

Lo que vale en los cinco: **en cada paso se mueve una sola cuerda** (`PoseCuerdas.mueve`, la del resaltado), y la otra queda quieta (a lo más 1,06 d). La única excepción es «Junta los nudos» del pescador (paso 6, sin resaltado), donde se tira de los dos firmes y las dos se mueven 4 d. Así, la guía de cada paso es la de una cuerda, la que ya existe, con la otra como algo que está ahí.

1. **Las poses.** `animar.poses_atado(modelo)` da `dos_cuerdas.poses_cuerdas(modelo)` si `es_de_varias(modelo)`. Una `PoseCuerdas` tiene `X`, `puntos`, `n` y `resaltado` como una `PoseVideo`, así que la línea de tiempo no cambia. Dos cosas más:
   - Cambiar la `_cola_encima` corta de `dos_cuerdas.py` por la del atado (`animar._cola_encima(Xf, hf, largo, otros, solido)`), con las otras cuerdas en `otros`; y la de `_cola_aire` si tampoco cabe.
   - **El prusik:** el cordino es un anillo (`dos_firmes`), y hoy todo lo que gana entra por un solo tramo (123,6 d de depósito en el paso 1, que corren por la gruesa). De verdad entra por los dos: la mitad por cada tramo. Con un `dos_firmes`, la pose lleva dos depósitos (el del firme y otro que sigue derecho al último tramo, sin cola), y la mano lleva la gaza (lo resaltado, en el medio), no una cola. Después, `cruces_al_reves` otra vez.
2. **El motor (`fisica/atar.seguir`).** El `CuadroGuia` lleva `cortes` y `grosores` (None: una cuerda, como hoy, idéntico bit a bit).
   - Una `Varilla` por cuerda, cada una con su material (`asentar.material_de(grosor)`), sus largos (sin el segmento entre cuerdas) y su curvatura; `Sistema(varillas, …)`, que ya acepta varias.
   - El contacto, `asentar.contacto(x, cortes, grosores, solido)` en vez de `_mesa_y_anfitrion`, que es de una cuerda.
   - La memoria de lo suelto (`suelto`, `Varilla.curvatura_de`), por cuerda.
   - Todo lo que mira la mano en `x[-1]` (MANO_ATRAS, el tramo de la mano, `recoge`) mira la punta de la cuerda que se mueve: `x[cortes[m+1] - 1]`. Con largo fijo, `cambio` es siempre 0: con `cortes`, un `cambio` es un ValueError.
   - `comprobar`: los cruces con `seguido` (sin el segmento entre cuerdas), el contacto con los dos grosores y el largo a ±0,5 % por cuerda.
3. **La guía, y la mano en la cola.** Un `animar_cuerdas(A, B, solido)` (en `dos_cuerdas.py`) arma cada paso:
   - **La cuerda que se mueve** (m = `B.mueve`) va con la guía de siempre (`animar_largo` y sus `_tramo_largo_*`) sobre `A.cuerdas[m]` y `B.cuerdas[m]`. La mano en la cola es la de esa cuerda: su último nodo, `cortes[m+1] - 1`, no `X[-1]`. La guía tiene que ver la otra cuerda donde hoy mira la propia: las colas (`_cola`, `_cola_encima`, `_cola_aire`), lo alto del aire (COLA_AIRE_SOBRE, «sobre lo más alto de la cuerda») y `_al_alcance`. Va como un argumento nuevo, `otras`, y no como un `solido`: un `solido` cambia el camino de `animar_largo` (`B.enhebra or solido is not None`, `libre = … and solido is None`).
   - **La cuerda quieta:** su guía es su pose, de A a B en línea recta a lo largo del paso (su ficha se mueve hasta 1,06 d), con el resorte suave de lo que ya está asentado, y una mano en su firme (el nodo `cortes[j]`). Su cola descansa en la mesa, sin mano.
   - Los dos cuadros de guía se juntan en uno (G, k, largos y curvatura por cuerda; las manos, corridas por `cortes`). En `animar_largo`, `rebota`, `estira` (el largo nominal, por cuerda) y la secuencia del final (`secuencia_obtenida`, por cuerda) cambian igual.
   - **Pescador 6 («Junta los nudos»):** las dos manos en los firmes tiran a la vez (`_tramo_largo_firme`, con dos manos), y los dos medios nudos se deslizan hasta juntarse.
4. **La cámara y el foco.** `aspecto.focos` sigue `X[-1]` si el cuadro no trae `foco`: en un nudo de dos cuerdas, el cuadro lleva `foco` = la punta de la cuerda que se mueve. Revisar también que `prueba_atar.tomas` no tome `X[-1]` por la punta.
5. **El orden:** la vuelta de escota (la gruesa no se mueve después del paso 1), el rizo, el pescador, el pescador doble y el prusik al final (el anillo). Una corrida del motor a la vez, con la ventana de la gestora. `referencia` y `comparar`: con `cortes=None`, ningún nudo de una cuerda se mueve.

## El apretado en el video (diseño, 11 dic; sin el motor)

**Lo que hay:** el video no aprieta ningún nudo libre. En los 23 de una cuerda con apretado, y en los cinco de dos, el apretado de la ficha tiene otros nodos que el último paso, porque se remuestrea al terminar: el as de guía pasa de 550 a 474, y la vuelta de escota de 594 a 564 (la delgada, de 325 a 294). `animar.apretado_quieto` da True y `animar_apretado`, None, así que el video termina en el último paso, sin apretarlo. Solo aprietan las plantillas talladas y el puño de mono 6, que lo hace como un paso más. Si el video tiene que apretar los nudos libres, lo decide Gabriel; si dice que sí, sirve para los 28 a la vez.

**Cómo sería con largo fijo** (en `animar_apretado`, para una cuerda o varias):
1. Los estados son los de `apretar._con_motor(..., trayectoria=tray)`: el motor en modo 2, con el firme sostenido y los chicotes tirados, y con los mismos nodos de la ficha del último paso. Con varias cuerdas va por su `reparto`, que el motor ya acepta. No se usa `modelo.apretado`, que viene remuestreado.
2. Cada estado pasa a la cuerda del video, cuerda por cuerda:
   - el tramo de la ficha (`reparto.tramos[k]`) va al tramo de la ficha de su pose (de `o` a `fin`), por σ;
   - el depósito no se mueve, porque el firme está sostenido;
   - la cola sigue al chicote: se corre lo que se corre la punta de la ficha, como si la mano la jalara.

   El largo de cada cuerda no cambia, porque el motor conserva los nodos.
3. El cordino del prusik tiene dos firmes y ningún chicote: hay que ver qué manos le pone `para_apretar`. Si las dos son firmes, no se aprieta tirando de él, y su apretado sería otro.
4. Los cuadros salen con `_repartir_apretado` y se revisan con `comprobar(X, cortes=, grosores=)`, el largo por cuerda y `saltos`. La pausa final es el último estado, en su pose de video.
5. `video.atar` deja de dar el VideoError de «depósito o cuerda de más» del último paso.
6. Costo: una corrida del motor en modo 2 por nudo, unos minutos. Cambia la huella del atado y el final de todos los videos de nudos libres.

## Las dos fases

**Fase 1, hasta que el atado de los 33 entre a `main` (viernes 11 dic, de madrugada):** sin tocar el motor ni lo que cambia el atado (`nudos/animar.py`, `nudos/fisica/`). Las poses del video con cada cuerda por separado; el dibujo con dos grosores y dos colores; la revisión de largo y de cruces por cuerda; y el diseño escrito de cómo el motor y la guía (sobre todo la mano en la cola) llevan dos cuerdas. Pruebas livianas, de los archivos que toques; nada pesado en el procesador. El jueves 10 de 18:00 a 2:00 corren solas la referencia, la suite y el atado completo: en esa ventana, nada que gaste procesador ni tarjeta.

**Fase 2, después de integrar el atado:** traer `main`, el motor y la guía con dos cuerdas, y atar los cinco con `prueba-atar <slug> --sin-video`, una corrida del motor a la vez y con la ventana de la gestora. Las previas, a Gabriel, una a la vez.

## Qué falta

- [x] Fase 1: poses, dibujo, revisión y diseño, con sus pruebas (10 dic).
- [x] Fase 2, el código: el motor, la guía, el cordino y el foco, con pruebas livianas (11 dic).
- [ ] Atar los cinco con `prueba-atar <slug> --sin-video`, uno a la vez, con la ventana de la gestora, y arreglar lo que falle.
- [ ] El apretado en el video, si Gabriel lo quiere para los nudos libres (diseño arriba).
- [ ] `referencia` y `comparar`: ningún nudo hecho se mueve.
- [ ] La suite entera, sola, con la ventana de la gestora.

## Qué espera a Gabriel

- El cruce del prusik, solo si vuelve a aparecer en la fase 2 (con el cordino que entra por sus dos tramos), con su imagen.
- Las previas de los cinco, una a la vez.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor (fase 2).
- Las especificaciones: `specs/vuelta-de-escota.yaml`, `specs/pescador.yaml`, `specs/pescador-doble.yaml`, `specs/rizo.yaml`, `specs/prusik.yaml`.
- El motor del video: `nudos/fisica/` (`seguir`); la guía: `nudos/animar.py`; las poses: `poses_video`.
- La máquina: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite y `referencia` van solas. Todo lo de Blender, dentro del candado: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`.
- Las poses, la revisión y el dibujo de dos cuerdas: `nudos/dos_cuerdas.py`; sus pruebas, `python -m pytest tests/test_dos_cuerdas.py` (4,6 s, sin el motor ni Blender).
