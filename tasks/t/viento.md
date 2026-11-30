# El viento en el motor

## Objetivo

Que el viento de «En la práctica» se vea y se sienta de verdad: que mueva la tela, que la tela tire de la cuerda, y que se vea al nudo trabajar y aguantar. Gabriel (29 nov), al aprobar «más presencia»: «Sí a todo y me encantó la idea del viento, quiero meterle esfuerzo a eso en el motor, que quede muy bien».

Empieza con el toldo del as de guía, y se hace para que sirva en las demás escenas con viento de los 36: la regla de «más presencia» dice que, si hay viento, el motor mueve la cuerda, no solo la tela (`tasks/t/practica.md`).

## Estado

Sin empezar. Lo que hay hoy (`nudos/fisica/tela.py` y `nudos/practica.py`, de T21e):
- **La cuerda no siente la tela:** se simula antes, y cada cuadro suyo entra a la tela como cilindros quietos. En los 361 cuadros de viento guardados, la cuerda se mueve 0,0 d, y la lona, hasta 30,7 d, casi todo en los primeros 2,5 s (comprobado el 29 nov).
- **El viento es igual en todo el toldo:** una presión de hasta 12 Pa en una sola dirección, una suma de cuatro ondas lentas con una rampa de 3 s. No recorre la tela, no depende de la velocidad de la tela y se calcula al comienzo del subpaso.
- **Al quitar el apoyo,** la cumbrera olvida los 100 N y aguanta con 15: el nudo baja 5 d y queda colgando flojo.
- **Lo que no se mueve:** las cuerdas de los lados, el poste, los árboles y la cuerda quieta hasta el árbol B.

## Para la próxima sesión

- Primero el diseño, con pruebas fuera del repositorio y algo que ver: Gabriel lo aprueba viéndolo, no leyéndolo.
- `nudos/fisica/` entra entera en la huella de los modelos: un archivo nuevo ahí vuelve a construir los 36 y a atar el video. Por eso las pruebas van fuera del repositorio, y el código entra en la misma corrida que T21e, «más presencia» y el amarre flojo.

## Qué falta

1. El diseño y sus pruebas, con un punto de control: Gabriel ve el antes y el después.
2. El código, con sus pruebas, en `main` junto con lo demás que cambia las mismas huellas.
3. El as de guía con su viento nuevo, en la previa entera.
4. La lista de las escenas de los 36 que llevan viento, y qué pide cada una.

## Qué espera a Gabriel

Ver las pruebas y aprobar el diseño, cuando estén.

## Archivos y órdenes

- `nudos/fisica/tela.py` (el toldo y el viento), `nudos/fisica/usar.py` (las manos con tope de fuerza), `nudos/fisica/atar.py`, `nudos/practica.py` (`toldo`, `quitar_apoyo` y las fases), `render/blender/previa_practica.py` (la previa).
- Las pruebas de hoy: `tests/test_tela.py` y `tests/test_practica.py`.
- Los cuadros guardados: `D:\nudos\cuadros\as-de-guia\practica\` (3549 cuadros: la cuerda, 1303 nodos; el toldo, 961 vértices) y `build\falla\as-de-guia`.
- `python -m nudos prueba-falla as-de-guia`, y `calidad`.

## Diseño

Lo propone la sesión.

## Lo medido

Lo de «Estado».
