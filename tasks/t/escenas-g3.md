# Escenas de los 33, grupo 3

Cinco escenas de «En la práctica», en este orden: `tronco-disparejo` (silla de bombero), `tronco-entre-varios` (arnés de hombre), `tronco-levantado` (as de guía español), `balde-del-arroyo` (eslinga de barril) y `farol-del-comedor` (ocho doble). Rama `claude/escenas-g3`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`.

## Dónde va (23 dic, antes de reiniciar la computadora)

**Hecho:** leídos el plan, los planos, las tomas, el motor y las piezas de `nudos/escenas33/`. Los cinco atados guardados en `D:/nudos/cuadros` se leen bien, sin fallas. **Falta todo el código:** no hay ningún módulo de estas escenas todavía, ni previa, ni prueba.

**Para mirar, fuera del repo, en `D:/nudos/escenas-33/g3/`:** `cpu.py` (dibujante sin la tarjeta), `hoja.py` (una hoja de cuadros de un atado; probado), `mira_atado.py` (saca los atados a `atado-<slug>.pkl`). Para las previas de las escenas, `D:/nudos/escenas-33/guiones/previa_lineas.py`, del grupo 1: `previa(...)` y `tira(...)`; no se cambia en su lugar.

## El diseño de `tronco-disparejo` (sin probar)

- **El nudo se ata encima del tronco,** donde miran las tomas, con la matriz de `lugares._poner_silla` (la ficha, girada media vuelta: su −y va a +y, y su +x, a la punta gruesa). La mesa de la ficha se dobla sobre la corteza: y es el arco alrededor del tronco y z sale hacia afuera. Con el radio medido en el eje de la cuerda, no acerca dos cuerdas.
- **Los firmes** bajan por el costado del tronco en ese mismo arco, llegan a la tierra y siguen por ella hacia +y hasta salir del cuadro.
- **«Ajustar»:** cada gaza crece a lo largo del tronco hasta su punta, estirando solo la x de más allá del nudo. Estirar no acerca dos cuerdas ni cambia un cruce. La cuerda sale del firme de su lado: los nodos se reparten de nuevo a lo largo, fijos desde el medio de la cuerda.
- **Los pasos 6 y 7** usan el mismo estiramiento: el lazo va hasta la punta de la gaza, la pasa y vuelve al nudo. En `silla` y `silla-cerca` se ve la punta delgada; la gruesa queda debajo de la cámara. Duran unos 18 s a velocidad real y la voz, 10: hay que acelerar lo lento.
- **«Arrastrar»:** tras el corte, las gazas ya están alrededor de las puntas, como en la copia aprobada. El tronco avanza de y = 320 a unos 395: las tomas `silla-tira` y `lena-norte` miran hacia allá, y `silla-cerca` lo sigue con `datos["sigue"]`.
- **La duda:** con el nudo en el medio y las gazas de la copia aprobada, los firmes tiran de cada gaza casi a lo largo del tronco, y una gaza sobre la corteza se correría hacia el medio. Por eso el arrastre va calculado y no con el motor. Si al verlo no convence, se le dice a la gestora.

## Lo que sigue

1. El módulo de `tronco-disparejo`, su línea en `ESCENAS`, la de `LINEAS`, sus objetos en `objetos_previa` y sus pruebas. Previa horizontal y vertical, mirada entera, y a la gestora.
2. Las otras cuatro, en su orden. En el arnés, el tronco avanza hacia −y y `arnes-cerca` lo sigue igual. El español sube como el atado de leña (`braza.py`). El balde y el farol tienen piezas en `balde.py`, `colgar.py` y `linterna.py`.
