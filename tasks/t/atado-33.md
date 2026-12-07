# El atado de los 33

## Objetivo

Que los 33 nudos que no son pilotos se aten con el motor de `main`, sin fallas, antes de que T19 los dibuje. Gabriel (6 dic), a «¿Abro ya una sesión para arreglar el atado de los 33, sin esperar los lugares?»: «Sí, ábrela». Solo el atado: el resto de T19 sigue esperando a los lugares («Esperar», 3 dic).

## Estado

Abierta el 6 dic. El atado de diagnóstico lo corrió Gabriel del 5 dic 20:15 al 6 dic 01:11 con `main` en 6418fe5 (huella del atado 7e5c9c06cc8bb734): solo 2 de 33 atan sin fallas. La tabla por grupos está en `tasks/t/t19.md` («El atado de los 33»), y cada registro en `D:/nudos/atar-33/<nudo>.log`, con `resumen.txt`.

## Para la próxima sesión

Orden que recomendó la gestora, de lo más barato a lo más caro:

1. El tensor ajustable: una sola falla, el largo de la cuerda en el paso 2 (de 0,9990 a 1,0127 del nominal; el máximo es ±0,5 %).
2. Los otros 12 que atan con fallas (ballestrinque, constrictor, fugitivo, margarita, media llave y dos cotes, liberación rápida, ocho doble, ocho, presilla de alondra, simple, tensor, vuelta de cornamusa). Las fallas se parecen en todos: dos tramos pasan a menos de dmin entre un cuadro y el siguiente, un par queda a menos de dmin y el largo se sale del ±0,5 %; el liberación rápida y el tensor, además, terminan lejos de la pose. Buscar primero si es una sola causa en el motor antes de tocar nudo por nudo.
3. Los errores de la especificación:
   - la cuerda de más no cabe acostada después de la punta ni en una bolsa: ballestrinque doble, eslinga de barril, nudo aguja, rizo y vuelta de braza;
   - un paso agrega menos cuerda que la cola en la mano y la unión: adujado (paso 6), puño de mono (paso 6) y refuerzo de cabo (paso 3).
4. El motor no pudo seguir la guía en el cuadro 1 (PSD): amarre diagonal, pescador, pescador doble y vuelta de escota.
5. Un cruce al revés en los dos pasos (atarlo pide que la cuerda se atraviese): as de guía español, mariposa alpina, prusik, arnés de hombre y silla de bombero. Un cruce al revés en todos los pasos no lo detecta ninguna prueba (CLAUDE.md, «Cruces»): antes de cambiar una etiqueta, se le pide a la gestora que se lo pregunte a Gabriel, con una imagen del cruce, para que lo ate con cuerda real.

La cabeza de turco queda fuera: su último paso es un anillo y espera a T8.

## Qué falta

- [ ] Los 32 nudos (sin la cabeza de turco) atan con `prueba-atar <nudo> --sin-video` sin fallas.
- [ ] `referencia` y `comparar`: un cambio del motor no mueve los nudos hechos (los tres pilotos y el amarre redondo y el trípode, que hoy atan bien). Si cambia la huella del atado de los pilotos, se le avisa a la gestora antes de integrar: las piezas de `D:/nudos/cuadros` dejarían de servir.
- [ ] La suite entera, sola, con la ventana que dé la gestora.

## Qué espera a Gabriel

- Cada cruce que haya que cambiar, con su imagen, de a uno.

## Archivos y órdenes

- `python -m nudos prueba-atar <slug> --sin-video` (`nudos/prueba_atar.py`): ata un nudo con el motor y escribe en `build/atar/`. Un nudo por corrida mientras se itera.
- `D:/nudos/atar-33/correr.ps1`: los 33 uno por uno (unas 5 h); solo con la ventana de la gestora.
- El motor: `nudos/libre.py` (`TrazadoError`), `nudos/plantillas/pasos.py`; las especificaciones, `specs/<slug>.yaml`.
- La máquina: una corrida pesada en el procesador a la vez. Librerías usa la tarjeta (Blender) para los lugares; puede correr a la vez que el motor. La suite entera y `referencia` van solas.
