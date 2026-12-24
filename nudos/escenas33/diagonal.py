"""«En la práctica» del amarre diagonal: las diagonales de las patas de la mesa, y las ollas que la cargan
(`diagonales-de-la-mesa`).

En la cocina (`lugares.cocina`), dos diagonales se cruzan en un lado corto de la mesa, con la copia del amarre en el
cruce. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** («paso 1» a «paso 7»), en el cruce: el atado del video puesto con la matriz de la copia del lugar, sin
   nada más, porque los palos de la ficha son las dos diagonales. «paso 7» es el ballestrinque de cierre con su
   apretado, así que la escena pasa a las ollas ya en la copia del lugar.
2. **Las ollas** («ollas»): las ollas y la taza bajan derecho a la mesa, una tras otra y la grande al final, como en la
   mesa del amarre cuadrado (`practica.armar_mesa`). El cruce no se mueve. La tabla de picar ya está en la mesa.

La cuerda va en `X`, y las ollas y la taza, en `movimientos`.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "diagonales-de-la-mesa"
OLLA = 1.2              # s: cada cosa que se apoya en la mesa (con las cuatro, los 6 s que piden los planos)
ENTRE = 0.4             # s: entre una y la siguiente
QUIETAS = 0.1           # s: lo que se ven quietas al final; con la última apoyada en el último cuadro, el reel cortaba su golpe
OLLAS_ARRIBA = 165.0    # d: de dónde baja cada cosa. Con los 150 del amarre cuadrado, la olla grande aparecía en el reel


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def armar(Xs: list, fases: dict, fallas: list, M, cosas: list[str], aviso=print, visible=None,
          h: float = 0.2) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha), la matriz de la copia del lugar y los nombres de lo que
    se apoya en la mesa, en su orden. `visible`, hasta dónde se ve la cuerda en cada cuadro del atado, con sus nodos
    cada h."""
    from ..practica import OLLAS_ESPERAN
    X = [P.en_el_mundo(M, x) for x in Xs]
    n_atado = len(X)
    una, entre = _q(OLLA), _q(ENTRE)
    t0 = n_atado - 1
    X += [X[-1]] * (len(cosas) * una + (len(cosas) - 1) * entre + _q(QUIETAS))
    F = len(X)
    fases = {**{k: v for k, v in fases.items() if k != "apretar"},
             "paso 7": (fases["paso 7"][0], fases["apretar"][1]), "ollas": (t0, F - 1)}

    movimientos = {}
    for k, nombre in enumerate(cosas):
        sale = t0 + k * (una + entre)
        u = np.clip((np.arange(F) - sale) / una, 0.0, 1.0)
        m = np.repeat(np.eye(4)[None], F, axis=0)
        m[:, 2, 3] = OLLAS_ARRIBA * (1.0 - P.suave(u))
        m[:sale, 2, 3] = OLLAS_ESPERAN
        movimientos[nombre] = m

    if visible is not None:
        visible = list(visible) + [visible[-1]] * (F - n_atado)
    e = Escena33(X, fases, [], {}, movimientos=movimientos, visible=visible, h=h)
    con_quiebre, peor = P.quiebres([e.cuerda(f) for f in range(F)], {}, F, [("X", False)], atado=n_atado - 1)
    e.fallas = list(fallas) + con_quiebre
    e.medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    return e


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del amarre diagonal con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from ..practica import cosas_de_la_mesa
    l = L.lugar("cocina")
    M = np.asarray(next(p["matriz"] for nombre, slug, p in l.nudos if slug == spec.slug), float)
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    return armar(Xs, fases, fallas, M, cosas_de_la_mesa(l), aviso=aviso, visible=visible, h=h)
