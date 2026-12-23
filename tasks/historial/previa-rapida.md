# La previa de `prueba-atar`, con EEVEE y la escena armada una sola vez

## Objetivo

Que las previas de `prueba-atar` se dibujen unas 10 veces más rápido, sin tocar lo que entra en las huellas de los videos. Es la primera de las tres mejoras de velocidad de `tasks/t/revision-22dic.md` que aprobó Gabriel (22 dic: «Para ir mas rapido: aplica las 3»).

## Qué falta

- [x] Que Gabriel vea la comparación y diga si se queda el dibujo nuevo: «Sí, la rápida» (22 dic). El de antes sigue con `NUDOS_PREVIA=cycles`.
- [x] La suite entera e integrar en `main` (22 dic).
- [ ] La gestora: `NUDOS_PREVIA` en `docs/comandos.md` (`prueba-atar`).

## Lo hecho

- `nudos/previa_rapida.py`: la escena del video final (`render/blender/video_ajustes.py`, sin tocarlo) armada una vez; en cada cuadro cambian solo la malla de cada cuerda y la cámara. Las mallas se preparan en 3 procesos mientras Blender dibuja, con `armado._Grupo` y `armado._Blender`.
- **Los colores:** los de la ficha (azul o crema, y el resaltado ámbar) sobre una mesa gris clara. Con los del video, la cuerda negra se confundía consigo misma donde se cruza, y el resaltado, con la madera.
- **Sin** desenfoque de movimiento, sin profundidad de campo y sin trazado de rayos: la previa es para ver los cruces.
- **El avance:** cada 5 s, el cuadro, el total, los segundos por cuadro y lo que falta. Un cuadro que lleva más de 5 veces la mediana (y más de 3 s) se avisa sin esperar a que termine.
- **Un corte no pierde nada:** los cuadros quedan en `<video>-cuadros/`, con la huella de lo que muestran, y la siguiente corrida sigue desde ahí. Cuando el mp4 está entero, esa carpeta se borra.
- **Si matan la orden,** Blender y los procesos de las mallas se cierran con ella (`cerrar_con_este` y `_iniciar`). Antes, Blender esperaba hasta 15 min la malla que sigue, con la tarjeta tomada y ya fuera del candado. Queda la carpeta `nudos-previa-*` en los temporales (468 MB en la prueba): nadie la borra. Los videos (`nudos/video.py` y `nudos/armado.py`) abren Blender del mismo modo y no se tocaron.
- **La sombra** va con 4 rayos (`rayos_sombra`), sin el grano.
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
| Rizo, dos cuerdas, dos corridas | 74 de 95 | 0,25 y 0,68 | 0,13 y 0,29 |
| Amarre redondo, con sus dos palos, dos corridas | 93 de 100 | 0,44 y 0,85 | 0,27 y 0,47 |
| Prusik, un tramo del paso 3 | 100 | 0,46 | 0,34 |
| Eslinga, con su tabla, un tramo | 102 de 110 | 0,90 | 0,45 |
| Cornamusa, un tramo del paso 4 | 100 | 0,30 | 0,22 |
| Ocho doble a 1280 × 720, 64 muestras y 30 cuadros por segundo (como `-prueba.mp4`), 2 s | 60 | 0,90 | 0,73 |

- **La corrida lenta de las 3:45 no volvió** en ninguna de las corridas de después, y no se sabe qué usaba la máquina en ese momento.
- **Saltos:** la diferencia entre cada cuadro y el siguiente, en el ocho doble entero, el rizo y el amarre, no tiene ninguno suelto; el cambio más grande del ocho doble cae en el mismo cuadro (204) que en la previa de Cycles.
- **La sombra de los palos** salía granulada. Con 4 rayos casi no tiene grano y cuesta un 1 % más: seis corridas intercaladas de cada una, 50 cuadros del amarre redondo, 170,8 s contra 172,1 s en total (medianas de 0,36 y 0,35 s). Con 24 muestras el grano sigue.
- **El corte y el aviso, con el Blender de verdad:** Blender suspendido 5 s en el cuadro 25 dio el aviso a los 3 s; muerto en el 60, se redibujaron solo los 40 que faltaban; muerta la orden entera en el 40, Blender se cerró en 0,2 s y la corrida siguiente dibujó solo los otros 60. El cuadro que sigue a una caída también se avisa como lento: es lo que tarda Blender en abrir.
- **El prusik** se dibujó con el atado guardado (`D:/nudos/dos-cuerdas/prusik-final`), que es de una especificación anterior: tiene 706 y 1382 nodos, y el modelo de ahora 707 y 1277. El reparto se le puso a mano, y el resaltado puede quedar un poco corrido. Con el reparto de ahora el dibujo se niega y lo dice.
- **En la eslinga** la cuerda se ve delgada en el canto de la tabla: en el atado, su centro va a unos 0,2 d de la madera. No es del dibujo.
- **La suite entera** (22 dic, 5:26 a 5:44): 3126 pasan y 61 se saltan, casi todas porque en este worktree no está `recursos/`.

## Las muestras

En `D:/nudos/previa-rapida/`: `ocho-doble-hoy-y-nuevo.mp4` (los últimos 10 s, lado a lado; la mitad de hoy es la previa del 21 dic), `ocho-doble-3-cuadros.png`, `ocho-doble-entero-nuevo.mp4`, `rizo-dos-cuerdas-nuevo.mp4` y `amarre-redondo-nuevo.mp4` (todavía con la sombra granulada). Con lo último: `prusik-tramo-nuevo.mp4`, `eslinga-tramo-nuevo.mp4`, `cornamusa-tramo-nuevo.mp4` y `sombra-antes-y-ahora.png`.

## Archivos y órdenes

- `nudos/previa_rapida.py`, `tests/test_previa_rapida.py` y el enganche en `nudos/prueba_atar.py`.
- `python -m nudos prueba-atar <slug>`, como siempre; con `NUDOS_PREVIA=cycles`, el dibujo de antes.
- **No toques** `render/blender/escena.py`, `aspecto.py`, `video.py`, `seguidos.py`, `nudos/blender.py` ni `nudos/trenza.py`: van en las huellas de los videos (`video.CODIGO_RENDER`).
- La tarjeta, solo dentro del candado de videos-scout.
