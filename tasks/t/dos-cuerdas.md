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

El prusik tiene además un cruce al revés en los dos pasos, que espera a Gabriel (con imagen, de a uno).

## Las dos fases

**Fase 1, hasta que el atado de los 33 entre a `main` (viernes 11 dic, de madrugada):** sin tocar el motor ni lo que cambia el atado (`nudos/animar.py`, `nudos/fisica/`). Las poses del video con cada cuerda por separado; el dibujo con dos grosores y dos colores; la revisión de largo y de cruces por cuerda; y el diseño escrito de cómo el motor y la guía (sobre todo la mano en la cola) llevan dos cuerdas. Pruebas livianas, de los archivos que toques; nada pesado en el procesador. El jueves 10 de 18:00 a 2:00 corren solas la referencia, la suite y el atado completo: en esa ventana, nada que gaste procesador ni tarjeta.

**Fase 2, después de integrar el atado:** traer `main`, el motor y la guía con dos cuerdas, y atar los cinco con `prueba-atar <slug> --sin-video`, una corrida del motor a la vez y con la ventana de la gestora. Las previas, a Gabriel, una a la vez.

## Qué falta

- [ ] Fase 1: poses, dibujo, revisión y diseño, con sus pruebas.
- [ ] Fase 2: el motor y la guía; los cinco atan sin fallas.
- [ ] `referencia` y `comparar`: ningún nudo hecho se mueve.
- [ ] La suite entera, sola, con la ventana de la gestora.

## Qué espera a Gabriel

- El cruce del prusik, con su imagen.
- Las previas de los cinco, una a la vez.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor (fase 2).
- Las especificaciones: `specs/vuelta-de-escota.yaml`, `specs/pescador.yaml`, `specs/pescador-doble.yaml`, `specs/rizo.yaml`, `specs/prusik.yaml`.
- El motor del video: `nudos/fisica/` (`seguir`); la guía: `nudos/animar.py`; las poses: `poses_video`.
- La máquina: una corrida pesada en el procesador y otra en la tarjeta a la vez; la suite y `referencia` van solas. Todo lo de Blender, dentro del candado: `"A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python" -m videoscout con gpu -- <orden>`.
