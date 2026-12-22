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

## Lo medido (22 dic)

A 960 × 540, 16 muestras, siempre dentro del candado, con otras sesiones usando el procesador (al 80 % en una de las miradas). Los segundos por cuadro cuentan abrir Blender.

| Qué | Cuadros dibujados | s por cuadro | Mediana |
|---|---|---|---|
| Ocho doble entero, con Cycles (21 dic, `D:/nudos/no-atan/f6-previa-ocho-doble.log`) | 577 | 2,28 (22 min en total) | |
| Ocho doble, 10 cuadros con Cycles (22 dic) | 10 | 3,72 | |
| **Ocho doble entero, nuevo** | 515 distintos de 576 | **0,23 (2 min 3 s en total)** | 0,17 |
| Ocho doble, los últimos 10 s, nuevo, dos corridas a las 3:29 y 3:37 | 129 de 150 | 0,18 y 0,19 | 0,13 y 0,14 |
| El mismo tramo a las 3:45, con la mesa más clara | 129 de 150 | 1,41 | 1,33 |
| Rizo, dos cuerdas, dos corridas | 74 de 95 | la segunda, 0,68 | 0,14 (media a mitad de la corrida) y 0,29 |
| Amarre redondo, con sus dos palos, dos corridas | 93 de 100 | 0,44 y 0,85 | 0,27 y 0,47 |

- **La corrida lenta de las 3:45 no está explicada.** La previa entera, 5 min después y con el mismo código, fue a 0,23, así que no es la mesa. Las mallas tampoco: 0,1 s cada una, en 3 procesos. Lo probable es otro programa usando la máquina; no se vio cuál.
- **Saltos:** la diferencia entre cada cuadro y el siguiente, en el ocho doble entero, el rizo y el amarre, no tiene ninguno suelto; el cambio más grande del ocho doble cae en el mismo cuadro (204) que en la previa de Cycles.
- **La sombra** de los palos sale oscura y con el borde granulado (16 muestras, sin trazado de rayos). El grano queda quieto. No se probó con más muestras.
- **Las ramas** `claude/prusik-sobre-main-2` y `claude/no-atan-silla-espanol` no chocan con esta (`git merge-tree`).
- **Sin comprobar:** el prusik mismo (se probó el rizo, con el mismo `reparto`), un anfitrión que no sean los palos del amarre, los 10 s de `-prueba.mp4` a 1280 × 720 y la suite entera. El corte y el aviso del cuadro lento se probaron con un Blender de mentira.

## Las muestras

En `D:/nudos/previa-rapida/`: `ocho-doble-hoy-y-nuevo.mp4` (los últimos 10 s, lado a lado; la mitad de hoy es la previa del 21 dic), `ocho-doble-3-cuadros.png`, `ocho-doble-entero-nuevo.mp4`, `rizo-dos-cuerdas-nuevo.mp4` y `amarre-redondo-nuevo.mp4`.

## Archivos y órdenes

- `nudos/previa_rapida.py`, `tests/test_previa_rapida.py` y el enganche en `nudos/prueba_atar.py`.
- `python -m nudos prueba-atar <slug>`, como siempre; con `NUDOS_PREVIA=cycles`, el dibujo de antes.
- **No toques** `render/blender/escena.py`, `aspecto.py`, `video.py`, `seguidos.py`, `nudos/blender.py` ni `nudos/trenza.py`: van en las huellas de los videos (`video.CODIGO_RENDER`).
- La tarjeta, solo dentro del candado de videos-scout.
