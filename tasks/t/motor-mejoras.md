# Mejoras del motor: telas, viento y cuerda

Propuesta de la gestora (22 dic de 2026), pedida por Gabriel: «quiero que revises el motor y que mejores las telas, el viento, las cuerdas, lo que sea, investiga y propon las mejoras en base a lo que veas». Gabriel las pidió el 22 dic como pruebas, las cuatro a la vez y sin integrar nada: `prueba-telas.md`, `prueba-pasto.md`, `prueba-cuerda.md` y `prueba-arrugas.md`.

## Lo que se vio

- **La única tela que se mueve es el toldo** (`nudos/toldo.py`; sale en el as de guía y en cinco escenas del comedor). De las 14 escenas de los 33 con viento, en las otras nueve la tela no cambia de forma: la bandera (nudo aguja, vuelta de cornamusa, amarre redondo), la tienda (tensor ajustable, liberación rápida, pescador, media llave y dos cotes), la ropa y lo colgado (mariposa alpina) y la lona de la leña (fugitivo). Son mallas fijas de `nudos/lugares.py`; en el amarre redondo la bandera gira entera (`redondo.vaiven`). En la margarita, que no tiene viento, la ropa también está quieta.
- **La tela del motor ya sirve para eso.** Prueba con la bandera del asta y el viento del amarre redondo, con el código de `main` (`D:/nudos/motor-mejoras/bandera.py`; video, `bandera-hoy-y-motor.mp4`): de 2,5 a 10 s, la de hoy cambia de forma 0,1 cm (rms) y la del motor, 4,6; la punta se mueve 25 y 87 cm. 0,32 s por cuadro en un hilo, 0 subpasos sin converger: una escena de 15 s, unos 5 min de procesador. En la prueba, la orilla del asta va suelta entre los dos ojales: falta su costura.
- **El pasto y las ramas no se mueven con el viento.** Ojo: en la previa del amarre cuadrado, a Gabriel le molestó que el pasto se moviera y parpadeara (30 nov).
- **La cuerda casi no se aplasta.** El dibujo ya sabe aplastar la sección (`blender.APLASTAR`), pero los ejes quedan a 0,95 d o más. En los terminados de hoy, lo más cerca es 0,97 d en el constrictor, 1,01 en el as de guía y 1,02 en el ballestrinque: la sección se ve redonda en los cruces apretados.

## La propuesta, en orden

1. **Telas de verdad en las nueve escenas con viento,** con `PiezaLona`: primero la bandera, después la tienda, y al final la ropa y la lona de la leña. No cambia ningún nudo, ficha ni atado; solo las escenas, antes de dibujarlas finales. La bandera nunca toca el suelo.
2. **El pasto cercano se mece apenas con las mismas ráfagas:** una prueba de pocos segundos, para ver que no parpadee y cuánto tarda.
3. **La cuerda se aplasta un poco donde aprieta:** una prueba en un solo nudo, solo en el terminado. Se decide con la imagen: si gusta, cambia el terminado de los 36, así que va después de los nueve que se están apretando.
4. **La tela guarda sus arrugas** (la fricción interna): solo si después de la 1 la tela se ve demasiado lisa.

## Lo descartado

- **Cambiar de motor** (libuipc o Newton). Se compararon el 1 dic y ninguno pasó (`tasks/historial/viento.md`). Los dos siguieron avanzando (libuipc 1.0; Newton trabaja en que la tela se repita igual), pero no se encontró prueba de que ya cumplan lo que fallaron.
- **Ráfagas con más detalle** (256 ondas de hasta 12 cm en vez de 64 de hasta 45): medido, lo que cambia más rápido que 1 Hz pasa del 24 al 22 %, y cada paso tarda el triple. No paga.
- **La malla de la bandera más fina** (57 × 37 en vez de 33 × 25): tarda unas 3 veces más. Solo si de cerca se notan las caras.

## Fuentes

- La fricción interna de la tela: https://cdfg.mit.edu/assets/files/cloth_friction.pdf
- Dos hilos que se aprietan y se deforman: https://www.epfl.ch/labs/flexlab/wp-content/uploads/2021/04/92_2021_Grandgeorge_PNAS_OrthogonalClasp.pdf
- libuipc: https://github.com/spiriMirror/libuipc. Newton: https://github.com/newton-physics/newton/pull/5654
- El pasto con viento en Blender: https://www.blendernation.com/2024/11/19/how-to-make-windy-grass-using-blender-geometry-nodes/
