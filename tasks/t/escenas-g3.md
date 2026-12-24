# Escenas de los 33, grupo 3

Cinco escenas de «En la práctica»: `tronco-disparejo` (silla de bombero), `tronco-entre-varios` (arnés de hombre), `tronco-levantado` (as de guía español), `balde-del-arroyo` (eslinga de barril) y `farol-del-comedor` (ocho doble). Rama `claude/escenas-g3`, desde `claude/escenas-33-sigue`. Las reglas, en `D:/nudos/plan-25dic.md`.

## Dónde va (24 dic)

**Las cinco están hechas,** cada una en su módulo, sin fallas, con sus pruebas y sus dos previas de líneas miradas enteras. Las previas, en `D:/nudos/escenas-33/g3/salidas/<escena>-h.mp4` y `-v.mp4`.

| Escena | Módulo | Pruebas |
|---|---|---|
| `tronco-disparejo` | `disparejo.py`, con `tronco.py` | `test_escenas33_troncos.py` |
| `tronco-entre-varios` | `arnes.py`, con `tronco.py` | `test_escenas33_troncos.py` |
| `tronco-levantado` | `espanol.py`, con `tronco.py` | `test_escenas33_troncos.py` |
| `farol-del-comedor` | `farol.py` | `test_escenas33_farol.py` |
| `balde-del-arroyo` | `eslinga.py` | `test_escenas33_eslinga.py` |

**Falta una decisión de Gabriel, la del balde:** de dónde cuelga la cuerda. En el lugar aprobado sube en diagonal al pasamanos del puente, y así el balde no puede subir derecho, como dicen los planos: se iría contra el puente. La previa va con lo que recomiendo: un palo atravesado sobre los dos pasamanos, que sale hasta encima del balde. La imagen de hoy y la propuesta: `D:/nudos/escenas-33/g3/salidas/balde-hoy-y-propuesta.png`.
- **Si dice que sí,** el palo entra al lugar del arroyo (`lugares.py`), atado a cada pasamanos con un amarre cuadrado; en la escena ya está (`eslinga.Palo`, y en `datos["palo"]`).
- **Si dice que no,** se cambia solo `eslinga.Palo`, que es de donde cuelga la cuerda y por donde pasa. Los pasos 1 a 4 y el tensado quedan igual.

## Lo que decidí, y lo que hay que saber

- **El balde:** el asa va caída hacia atrás y no casi parada, como en el lugar aprobado: parada, el anillo no podría bajar por el borde. El as de guía de arriba es el atado de su propio video, con sus cuadros guardados.
- **El balde, lo flojo:** en `balde-aire`, que va en silencio, el as de guía queda pegado al borde de arriba del cuadro. En el paso 4 la cuerda que cuelga da la vuelta hacia arriba con un pasaje de 30 cuadros hecho a mano (`Atada.da_la_vuelta`), a 4×. Al bajar el anillo sobre el asa, por detrás del balde, la cuerda brinca 2 d en un cuadro: no se ve desde ninguna toma.
- **El farol:** las tomas `farol` y `farol-cerca` van corridas hacia arriba con `datos["sigue"]`, porque cortaban el nudo que nombra la voz. En el lugar aprobado, el alambre del asa del farol pasa 12 mm por debajo de la barra del mosquetón, y no apoyado encima. No lo cambié; la escena termina apoyada.
- **Los troncos** se arrastran con el movimiento calculado y no con el motor. Cargan troncos, nunca personas (D1).

## Para volver a armarlas

Fuera del repo, en `D:/nudos/escenas-33/g3/`: `arma.sh <slug> <nombre>` arma la escena desde los cuadros guardados (el balde, unos 2 minutos), `videos.sh <escena> <nombre>` dibuja las dos previas sin la tarjeta, y `brincos.py <pkl>` busca los brincos de cada fase.
