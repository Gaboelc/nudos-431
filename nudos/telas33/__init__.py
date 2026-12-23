"""Las telas que mueve el viento en «En la práctica» de los 33 (Gabriel, 23 dic: «Las cuatro»): la bandera, la tienda, la
toalla y la lona de la leña. La camisa, la pañoleta y las medias se quedan quietas.

- `telas`: cada tela, movida con el motor;
- `pieza`: qué escena mueve cuál, y su pieza guardada con su propia huella;
- `dibujo`: cómo se junta con el dibujo de la escena (render/blender/telas33.py).

**Va aparte de todo lo ya hecho.** Las telas no están en `nudos/escenas33/`, porque un archivo más ahí cambia la huella de las
33 escenas (`video.codigo_33`), y lo que el motor no traía está en `nudos/fisica/telas.py`, porque `conjunto.py`, `tela.py`
y `viento.py` cuentan en la del as de guía (`video.CODIGO_TOLDO`). Nadie las llama todavía: se corren después de su escena
y se juntan al dibujarla.

    python -m nudos.telas33 <escena> <escena.pkl> <carpeta>       (la escena ya armada, una `Escena33`)
"""
