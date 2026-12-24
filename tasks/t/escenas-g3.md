# Escenas de los 33, grupo 3

Cinco escenas de «En la práctica»: `tronco-disparejo` (silla de bombero), `tronco-entre-varios` (arnés de hombre), `tronco-levantado` (as de guía español), `balde-del-arroyo` (eslinga de barril) y `farol-del-comedor` (ocho doble). Rama `claude/escenas-g3`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`.

## Dónde va (24 dic)

**Las cinco están hechas,** cada una en su módulo, sin fallas, con sus pruebas y sus dos previas de líneas. Las previas, en `D:/nudos/escenas-33/g3/salidas/<escena>-h.mp4` y `-v.mp4`.

| Escena | Módulo | Pruebas | Cómo va |
|---|---|---|---|
| `tronco-disparejo` | `disparejo.py`, con `tronco.py` | `test_escenas33_troncos.py` | Faltan dos tomas del vertical, propuestas |
| `tronco-entre-varios` | `arnes.py`, con `tronco.py` | `test_escenas33_troncos.py` | Faltan dos tomas, propuestas |
| `tronco-levantado` | `espanol.py`, con `tronco.py` | `test_escenas33_troncos.py` | Aprobada por Gabriel (23 dic) |
| `farol-del-comedor` | `farol.py` | `test_escenas33_farol.py` | Falta una toma del vertical, propuesta |
| `balde-del-arroyo` | `eslinga.py` | `test_escenas33_eslinga.py` | Aprobada por Gabriel (24 dic), con la toma del segundo 18 un poco más arriba |

## Las tomas propuestas

No están en `planos.py`: las pasa la sesión de las escenas. Los números, en `D:/nudos/escenas-33/g3/tomas-<escena>.json`, cada uno con una nota de qué cambia; hoy y la propuesta, lado a lado, en `salidas/tomas-*`.
- **`tronco-disparejo`, solo el vertical:** `silla-cerca`, más atrás, hasta que se ve la punta fina; `silla-tira`, desde el lado del que se tira.
- **`tronco-entre-varios`:** `arneses-tiran` en vertical, con el tronco siempre en el cuadro; `lena-sur`, sin la punta de la primera gaza. Y el paso 5 a 2 veces: en la previa ya va así (21,6 s), y en `planos.py` falta (`Motor("paso 1", 4.0, a="paso 4", rampa=True), Motor("paso 5", 2.0, espera=0.0)`).
- **`tronco-levantado`:** `espanol-cerca`, 5 cm más arriba, aprobada. Al pasarla, `espanol.CAMARA` queda en 0. `tronco-sube` en horizontal, un poco más abajo.
- **`balde-del-arroyo`:** `balde-aire` (el segundo 18), 6 cm más arriba en horizontal y 5 en vertical, para que el as de guía no quede pegado al borde. Aprobada.
- **`farol-del-comedor`:** `farol` y `farol-cerca`, como ya las corre la escena (al pasarlas, se quita su `datos["sigue"]`); `comedor-mesa` en vertical, sin el árbol delante.

Las escenas enteras con las tomas propuestas, en `salidas/<escena>-propuesta-<h|v>.mp4`: `tronco-entre-varios` (las dos), `tronco-disparejo` (vertical) y `farol-del-comedor` (vertical). Se graban con `propuesta.sh`.

En las tomas que siguen algo (`datos["sigue"]`), `lado` no cuenta: el vertical mira desde donde mira el horizontal (`previa.como_la_toma`).

## El palo del balde

«Sí, ponlo» (Gabriel, 23 dic): el palo atravesado sobre los dos pasamanos del puente, para que el balde suba derecho. Está en el lugar (`lugares.palo_del_balde`), con un amarre cuadrado en cada pasamanos, y la escena lo lee de ahí (`eslinga.Palo`).
- **La cuerda no se corre** porque pasa entre dos ramitas cortadas del mismo palo, una a cada lado, abiertas en V.
- **El palo va girado 1,2° en planta:** derecho, su amarre se metía en el de la baranda, que queda a 13 cm.
- **La cuerda quieta del lugar** también pasa por el palo (`por_el_palo`); antes subía en diagonal al pasamanos.
- **Quién usa el arroyo:** en los videos, solo esta escena. El palo se ve en `balde-sube` y `puente-lejos`; en `balde`, `balde-cerca` y `balde-aire` no entra. De las tomas propias del lugar, sale en la de lejos y en la de la baranda.
- **Lo que vence:** `nudos/lugares.py` entra en la huella de todas las escenas de los 33 y en la de sus cuadros dibujados (`video.codigo_33`, `practica33.CODIGO`). Esta rama ya lo cambiaba (`sobre_la_rama`, para el tronco levantado), y cada módulo nuevo de `nudos/escenas33` también vence las piezas.

## Lo que decidí, y lo que hay que saber

- **El balde:** el asa va caída hacia atrás y no casi parada, como en el lugar aprobado: parada, el anillo no podría bajar por el borde. El as de guía de arriba es el atado de su propio video, con sus cuadros guardados.
- **El balde, lo flojo:** en el paso 4 la cuerda que cuelga da la vuelta hacia arriba con un pasaje de 30 cuadros hecho a mano (`Atada.da_la_vuelta`), a 4×. Al bajar el anillo sobre el asa, por detrás del balde, la cuerda brinca 2 d en un cuadro: no se ve desde ninguna toma. Las ramitas y los amarres no se han visto con luz.
- **El farol, para después:** en el lugar aprobado, el alambre del asa del farol pasa 12 mm por debajo de la barra del mosquetón, y no apoyado encima. No se cambia ahora, porque ya hay cuadros dibujados (la gestora, 24 dic); la escena termina apoyada. El cordel sigue como en el lugar: el corto del grupo 1 (22,23 d menos) es para el toldo con viento, y con esta cumbrera quieta dejaría el farol a unos 29 cm de la mesa y obligaría a subir las tomas `farol` y `farol-cerca`. La cumbrera va quieta: si algún día se pasa al toldo que se mueve, el cordel tendría que ser más corto y cambiarían las tomas.
- **Los troncos** se arrastran y suben con el movimiento calculado y no con el motor: no son una prueba de fuerza. Cargan troncos, nunca personas (D1).

## Para volver a armarlas

Fuera del repo, en `D:/nudos/escenas-33/g3/`: `arma.sh <slug> <nombre>` arma la escena desde los cuadros guardados (el balde, unos 3 minutos y medio), `videos.sh <escena> <nombre>` dibuja las dos previas sin la tarjeta, `propone.py` pone hoy y la propuesta lado a lado, `cabe.py` busca la toma más cercana en que cabe todo y `brincos.py <pkl>` busca los brincos de cada fase. Todo corre en prioridad baja y de a dos procesos.
