# Las escenas de «En la práctica» de los 33, en el motor

## Objetivo

Que cada uno de los 33 nudos que no son pilotos tenga su escena de «En la práctica» movida por el motor: las fases que sus planos le piden (apretar, viento, colgar, tensar, correr, izar…), para que en T19 ningún plano se quede quieto. Hoy el motor no tiene la escena de ninguno de los 33: el montaje deja el hueco con los tiempos de los planos (`planos.horario` con `ap` None), y un plano sin su fase dura lo mismo, quieto.

Gabriel (21 dic): «Es que quiero terminar esto lo más pronto posible, entonces me gustaría acelerar las cosas», y «Acelera con este plan, con las sesiones nuevas como te dije». En `docs/decisiones.md`, «Acelerar: varias sesiones con el motor a la vez, y sesiones nuevas». Lo que es «más presencia» (la voz explica por qué y se ve el resultado en uso) está en `tasks/t/practica.md` y en `docs/decisiones.md`.

## Estado

Abierta el 21 dic. Lo que hay:
- **Los planos de los 33, aprobados** (9 dic, `tasks/t/planos-33.md`): cada escena con sus `PLANOS`, su `REEL`, sus tomas y su lugar aprobado, en `nudos/planos.py`. **«Las fases que cada escena le pide al motor (T21e)»**, en ese archivo, dice escena por escena qué fases van, a qué velocidad y cuánto duran: es el pedido de esta sesión.
- **Las escenas de los tres pilotos, hechas y aprobadas** (T21e, `tasks/t/t21e.md`): el as de guía en el árbol del comedor (`nudos/practica.py`, `nudos/fisica/tela.py`), la mesa del amarre cuadrado (`practica.mesa_de_campamento`), la repisa (`nudos/repisa.py`) y el viento. Son el modelo a seguir y las piezas que se reusan.
- **Los guiones de los 33**, en sus especificaciones, aprobados por Gabriel (28 nov).

Avance (21 dic), en `nudos/escenas33/`: la pieza 0 (`puesto`: el atado en su lugar, con la cola que cae), la 1 (`tensar`) y la escena del ballestrinque en el perímetro (`perimetro`), con su previa (`previa`). El enchufe de `video.practica` está cerrado (`EN_EL_VIDEO` vacío) hasta que exista el dibujo en su lugar. Gabriel vio la previa 3: «En varias zonas la cuerda que ve cortada». Lo que la cortaba, y que ya no está:
- la comba se restaba como una parábola, cuya pendiente en las puntas le ganaba a la dirección con que la cuerda sale del nudo: ahora va con pendiente cero en las puntas (`puesto.curva`);
- con asas cortas y una curva larga, la cuerda doblaba de golpe al salir del nudo: ahora las asas se alargan hasta que no dobla más cerrado que `puesto.RADIO`;
- la cuerda se cortaba en seco contra la tierra: ahora se asienta doblando (`puesto.tierra`);
- las direcciones de las juntas se medían en la ficha y no en la cuerda del mundo; la mano empezaba a llevar la cuerda con la cola todavía colgando; la cola acomodada se remuestreaba a 1 d; y la mano del motor doblaba la cuerda de golpe donde la toma (`puesto.redondear`).
La medida es `puesto.quiebre` (el ángulo más grande entre tramos vecinos) y `puesto.quiebres`, que la toma en cada cuadro, en cada cuerda y en cada junta. Un ángulo de más de `QUIEBRE` (25°) es una falla. Lo que mide en los cuadros del atado mismo va aparte, sin falla: es de ese atado.

Gabriel aprobó la propuesta, partiendo del atado guardado (21 dic). La escena 2, la presilla de alondra con la linterna (`linterna`), estrena la pieza 2 (`colgar`):
- la mano sube la linterna desde la tierra;
- las patas bajan por debajo de la barra, con holgura;
- al soltarla, el motor la baja con 8 N como mucho, hasta que el cordón aguanta.

Queda 1,5 d más abajo que la copia del lugar, porque el cordón cargado se endereza.

**Cómo va cada escena (21 dic):**
- **Perímetro (ballestrinque):** su dibujo en Blender, aprobado por Gabriel («Apruebo»). Las demás se dibujan igual cuando él apruebe cada una. Sus mallas ya están borradas.
- **El dibujo en Blender espera** (gestora, 21 dic), también el del saco: varias piezas de `D:/nudos/cuadros` son viejas. El atado las vuelve a atar en carpetas nuevas; al llegar cada una se rehace la previa sencilla y se dice en qué cambia frente a la aprobada.
- **Tensor ajustable:** aprobado con cambios. Hechos (68296f4): el chicote por debajo en el cruce 8, con la pieza `tensor-ajustable-21dic`, y el nudo que se cierra al tensar (corre 14,6 d, contra 5 de antes, para que la línea no quede floja). Falta: las ondas del paso 2, que las quita el atado, y su previa (`tensor-previa-3`), que se paró para dejar sola la suite; se lanza cuando el atado avise que terminó.
- **Aprobadas, con el nudo viejo:** la linterna (la presilla es más floja), el saco (el chicote quedaba en el aire; en el dibujo final, las vueltas pegadas a la tela de la boca) y el perímetro (cambia el movimiento del ballestrinque).
- **Con su previa en la fila de Gabriel:** la margarita (ba51f41), también con el nudo viejo.
- **Trípode:** aprobado por Gabriel («Apruebo», 21 dic) con `tripode-previa-2.mp4` (c927794). Queda como está, también el chicote largo del final. Falta el dibujo en Blender, en la ventana que dé la gestora.
- **Diagonal:** aprobado por Gabriel («Apruebo», 21 dic) con `diagonal-previa-2.mp4` (c927794), visto por detrás. Queda como está. Falta el dibujo en Blender, en la ventana que dé la gestora.
- **Simple en el ojal:** Gabriel pidió dos cambios de cámara (21 dic, con `ojal-previa-3.mp4`); el movimiento y «ojal-cerca» (95 d) no cambian. Escritos: «ojal» mira desde arriba mientras se ata, y el final va de «esquina-alta» (nueva) a «poste-lejos», más altas y del lado del poste. «esquina-poste» queda para correr. Esas tomas solo las usa el simple, en el video y en el reel. **Sin correr:** las pruebas, medir que la lona se vea en todo el viento, `ojal-previa-4`, su tira y la comparación con la ficha; vuelve a Gabriel.
- **Ocho en la roldana:** Gabriel eligió la A1 (21 dic): la driza va sola, sin la bandera, que ya está guardada. Escrito (`roldana.py`): una mano jala el otro tramo a brazadas, el ocho sube y se traba, y con el segundo tirón afloja 3 d y vuelve a trabarse. En el dibujo se quitan del asta la bandera, sus dos destorcedores y sus ojales (`dibujo.SIN`). **Sin correr todavía:** ni sus pruebas ni la escena; cuando el atado avise que terminó la suite, `pytest tests/test_escenas33.py`, armarla y la previa. Las tomas no cambian; «asta-medio» y «asta-entera» encuadraban la bandera y ahora se ven sin ella.
- **Ninguna bandera toca el suelo,** ni al subir ni al bajar: vale también para el nudo aguja, la vuelta de cornamusa y el amarre redondo.
- **Amarre redondo:** Gabriel eligió los vientos atados arriba («A, atados arriba», 21 dic). Escrito en `redondo.py`: se ata acostado hacia −60°, entre dos estacas; el otro amarre; el asta se levanta girando 60° sobre sí misma y entra en su hoyo; los vientos cuelgan y se arrastran, y cada uno se ata a su estaca con el tensor en cámara rápida y se tensa; la bandera sube desde donde la mano alcanza la driza. **Sin correr:** ni las pruebas ni la escena. Se arma con `redondo.escena(…, tensor="D:/nudos/cuadros/tensor-ajustable-21dic")`: con el del 14 dic se detiene.
  - Por decidir: ninguna toma aprobada ve las estacas mientras el asta se para. La previa usa una nueva, «asta-se-para»; `PLANOS` no cambia hasta que Gabriel conteste.
  - «amarres» también sigue a los amarres mientras están acostados. La driza y la bandera aparecen en el corte de «izar». La tela de la bandera gira y no ondea.
- **Media llave, ballestrinque doble y liberación:** esperan el atado nuevo.
- **Pescador:** espera su atado guardado.
- **Pescador doble:** su atado también es viejo; espera el nuevo. La vuelta de escota espera el suyo.

**Cuando el atado avise que terminó la suite** (orden de la gestora, 21 dic): de a un proceso, con más de 8 GB libres, y cada previa se manda sola, con su tira y la comparación con la ficha.
1. Las pruebas de las escenas (`tests/test_escenas33.py`).
2. La previa del tensor ajustable; en la tira se dice que las ondas del paso 2 siguen ahí.
3. El simple en el ojal (`ojal-previa-4`), con la medida de que la lona se vea en todo el viento.
4. El ocho en la roldana, con las dos tomas del final y una recomendación.
5. El amarre redondo, con «asta-se-para», y un cuadro del mismo momento con «amarres» para que Gabriel compare.

En la tarjeta va antes el video del ocho doble, de la sesión de los que no atan. El dibujo en Blender de los amarres acostados se prueba en la ventana que dé la gestora.

**Dos cosas que las previas enseñaron (21 dic):**
- En los amarres (una plantilla), los cuadros del atado traen la cuerda entera desde el paso 1, y `visible` dice hasta dónde se ve. Sin él, el amarre sale terminado desde el primer cuadro y ninguna medida lo nota. Las escenas de amarres usan `puesto.seguidos_creciendo` y dibujan `Escena33.cuerda(k)`, nunca `X[k]`. El script que arme una escena con lo guardado tiene que leer `t{k}v` de `atado.npz`.
- En el simple, el firme llega al nudo con una curva de casi 6 d: correr hasta donde el firme deja de ir derecho dejaba el nudo lejos del ojal. Ahora corre hasta el aro (`ojal.Corre`), y la cuerda pasa por encima del aro, no por dentro.

Antes de mandar una previa se compara cada paso con la imagen de su ficha (`*-contra-ficha.png`), y `test_la_escena_de_un_amarre_muestra_cada_paso_de_su_ficha` lo comprueba con los amarres de verdad.

**Los cruces del atado contra la especificación de hoy** (`nudos/escenas33/al_dia.py`): `aplicacion` no arma la escena si no coinciden. Para verlo sin armar nada: `python -m nudos.escenas33.al_dia` (las escenas hechas) o `… al_dia tensor-ajustable=tensor-ajustable-21dic` (otra carpeta). El 21 dic solo falla el tensor del 14 dic, en el cruce 8. Con los mismos cruces, avisa si los pasos no terminan en las poses de hoy: el ballestrinque, el constrictor y la presilla. No ve si el nudo apretado es más flojo que el aprobado (la margarita): eso sale de la lista del atado.

**El diagonal se ve por el reverso:** su matriz en `lugares.py` pone la cara de la ficha hacia adentro de la mesa, y la toma aprobada mira desde afuera: la vuelta de braza sale al otro lado que en la ficha. Gabriel eligió dejarlo así («B, dejarlo así», 21 dic): `lugares.py` no cambia.

**`ojal-cerca` se abrió bastante:** de 36 a 95 d del nudo, y mira a otro punto. Es lo mínimo para que el nudo quepa con todo el viento, también en el reel. El nudo se ve más chico, también en el plano que explica por qué funciona. Si a Gabriel no le gusta, la otra salida es una cámara que siga al ojal, y eso se le pregunta.

Los croquis y las previas están en `D:/nudos/escenas-33/`.

## Para la próxima sesión

1. Lee `tasks/t/planos-33.md` entero (es corto en lo que importa: «Cómo van los 33» y «Las fases…»), `tasks/t/t21e.md` hasta «Archivos y órdenes» y `tasks/t/practica.md`.
2. Antes de programar, agrupa las fases que se repiten entre escenas (apretar con los dos firmes, tensar hacia un punto, correr por una cuerda o un ojal, colgar un objeto, izar, viento que mueve la cuerda) y propón a la gestora qué pieza común sale de cada grupo y en qué orden van las escenas, de la más sencilla y repetida a la más rara. La gestora se lo muestra a Gabriel.
3. Una escena a la vez: su código, su prueba y una previa de la escena sola (960 × 540), mandada a la gestora. Gabriel ve la primera de cada grupo; las demás del mismo grupo, en tanda.
4. Las escenas de los nudos que todavía no atan (tensor, adujado, ocho doble, refuerzo de cabo, mariposa alpina, silla de bombero, arnés de hombre, as de guía español, prusik) van al final: parten del nudo atado.

## Qué falta

- [x] La propuesta de piezas comunes y el orden, aprobada por Gabriel.
- [ ] Cada escena de los 33 con sus fases en el motor, su prueba y su previa vista.
- [ ] `referencia` y `comparar`: ningún nudo hecho se mueve, y las escenas de los tres pilotos no cambian.

## Qué espera a Gabriel

- Las previas y las preguntas de «Cómo va cada escena».

## Archivos y órdenes

- `nudos/planos.py` (`PLANOS`, `REEL`, `TOMAS`, `horario`), `nudos/practica.py`, `nudos/repisa.py`, `nudos/fisica/` (la tela, el viento), `nudos/lugares.py`, `render/blender/lugares.py`.
- **Cuidado con la huella:** `nudos/utileria.py` entra en la huella de «En la práctica» de los pilotos: cambiarlo vuelve a atar los pilotos y deja sin servir las piezas de `D:/nudos/cuadros`. Las escenas nuevas van en archivos propios o en funciones nuevas, sin tocar lo que usan los pilotos; si hace falta tocarlo, pregúntale a la gestora antes. `nudos/animar.py` es del atado de los 33 y de los nudos que no atan: no lo toques.
- **La máquina:** esta sesión usa hasta 2 nudos o escenas a la vez en el motor (CLAUDE.md, la regla del 21 dic); antes de lanzar, la memoria libre (con menos de 6 GB, espera). La tarjeta, solo dentro del candado de videos-scout. Desde un worktree, usa el venv de A: con `PYTHONPATH` al worktree e imprime `nudos.__file__` para comprobar que corre tu código (`docs/entorno.md`, los worktrees).
- Las salidas grandes, en `D:/nudos/escenas-33/`.
- D1: nada que sostenga, suba o baje a una persona; en YouTube, ni «rescate» ni «escalada».
- Los commits, en tu rama; la gestora integra. Nunca force push. Todo en español.
