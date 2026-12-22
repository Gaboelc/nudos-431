# La previa de `prueba-atar`, con EEVEE y la escena armada una sola vez

## Objetivo

Que las previas de `prueba-atar` se dibujen unas 10 veces más rápido, sin tocar lo que entra en las huellas de los videos. Es la primera de las tres mejoras de velocidad de `tasks/t/revision-22dic.md` que aprobó Gabriel (22 dic: «Para ir mas rapido: aplica las 3»).

## Qué falta

- [ ] Que Gabriel vea la comparación y diga si se queda el dibujo nuevo. Hasta entonces, el de antes sigue con `NUDOS_PREVIA=cycles`.
- [ ] La gestora: `NUDOS_PREVIA` en `docs/comandos.md` (`prueba-atar`), la suite entera e integrar.

## Lo hecho

- `nudos/previa_rapida.py`: la escena del video final (`render/blender/video_ajustes.py`, sin tocarlo) armada una vez; en cada cuadro cambian solo la malla de cada cuerda y la cámara. Las mallas se preparan en 3 procesos mientras Blender dibuja, con `armado._Grupo` y `armado._Blender`.
- **Los colores:** los de la ficha (azul o crema, y el resaltado ámbar) sobre una mesa gris clara. Con los del video, la cuerda negra se confundía consigo misma donde se cruza, y el resaltado, con la madera.
- **Sin** desenfoque de movimiento, sin profundidad de campo y sin trazado de rayos: la previa es para ver los cruces.
- **El avance:** cada 5 s, el cuadro, el total, los segundos por cuadro y lo que falta. Un cuadro que lleva más de 5 veces la mediana (y más de 3 s) se avisa sin esperar a que termine.
- **Un corte no pierde nada:** los cuadros quedan en `<video>-cuadros/`, con la huella de lo que muestran, y la siguiente corrida sigue desde ahí. Cuando el mp4 está entero, esa carpeta se borra.
- **El enganche** son tres líneas al comienzo de `prueba_atar.renderizar_cuadros`: también sirve a los scripts que llaman a `prueba_atar._videos`.

## Archivos y órdenes

- `nudos/previa_rapida.py`, `tests/test_previa_rapida.py` y el enganche en `nudos/prueba_atar.py`.
- `python -m nudos prueba-atar <slug>`, como siempre; con `NUDOS_PREVIA=cycles`, el dibujo de antes.
- **No toques** `render/blender/escena.py`, `aspecto.py`, `video.py`, `seguidos.py`, `nudos/blender.py` ni `nudos/trenza.py`: van en las huellas de los videos (`video.CODIGO_RENDER`).
- La tarjeta, solo dentro del candado de videos-scout.
