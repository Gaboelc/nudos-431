"""La pieza 1 de las escenas de los 33: la cuerda que se tensa.

Un tramo de cuerda de un nudo a otro, o de un nudo a su ancla, pasa de flojo a tenso con el motor: los nodos de su
principio quedan donde están (el nudo que no se corre), y una mano toma los de su punta y tira de ellos a lo largo
del tramo, con una fuerza máxima, hasta que la cuerda la aguanta (`fisica/usar.py`: si la cuerda no la sigue, la mano
se detiene). La cuerda lleva su peso, el roce con la tierra y una memoria de su forma que se va olvidando. Lo que
cuelga al final lo decide el peso de la cuerda y la fuerza de la mano: con la cuerda de 8 mm, 18 N dejan 6,2 d de
comba en 3,6 m.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np

QUIETOS = 3             # nodos del principio que no se mueven (los sostiene el nudo)
TOMA = 3                # nodos de la punta que toma la mano
SOSTIENE = 400.0        # N: la fuerza máxima de lo que sostiene el principio: no cede
VEL = 4.0               # d/s: la mano que tira
FUERZA = 18.0           # N: la fuerza máxima de la mano (con 18, 3,6 m de cuerda quedan con 6,2 d de comba)
RECORRIDO = 12.0        # d: lo más que tira
REPARTE = 6             # nodos antes de la mano en que se reparte el doblez de la cuerda donde la mano la toma


@contextmanager
def _con_aire(visc: float | None):
    """El aire de `usar` en `visc` (N·s/d por nodo) mientras dura el bloque; con None, el suyo. `usar` lo lee de su módulo, que
    es también de los pilotos: aquí se cambia y se deja como estaba, también si falla."""
    from ..fisica import usar as U
    antes = U.VISC_USO
    try:
        U.VISC_USO = antes if visc is None else visc
        yield
    finally:
        U.VISC_USO = antes


@dataclass
class Tensada:
    """Lo que da `tensar`: la cuerda en cada cuadro (a 60 por segundo), las fallas y las medidas."""
    X: list
    fallas: list
    medidas: dict


def comba(P) -> float:
    """Lo que cuelga una cuerda en su medio, por debajo de la recta entre sus puntas."""
    P = np.asarray(P, float)
    P = P[np.all(np.isfinite(P), axis=1)]
    a, b = P[0], P[-1]
    d = b - a
    s = np.clip((P - a) @ d / (d @ d), 0.0, 1.0)
    recta = a + s[:, None] * d
    return float(np.max(recta[:, 2] - P[:, 2]))


def tensar(P0, hacia=None, fuerza: float = FUERZA, vel: float = VEL, recorrido: float = RECORRIDO,
           maximo: float = 6.0, aire: float | None = None) -> Tensada:
    """El tramo P0 (del principio, que no se mueve, a la punta) tirado de su punta hacia `hacia` (por omisión, la
    dirección con que llega a la punta) con `fuerza` N como mucho, hasta que la cuerda la aguanta. `aire`: el del
    motor (N·s/d por nodo), si no es el de `usar`."""
    from ..fisica.usar import Mano, usar
    from . import puesto as P
    P0 = np.asarray(P0, float)
    n = len(P0)
    if hacia is None:
        hacia = P0[-1] - P0[-1 - TOMA]
    quietos = Mano(np.arange(QUIETOS), hacia, velocidad=0.0, fuerza=SOSTIENE)
    mano = Mano(np.arange(n - TOMA, n), hacia, velocidad=vel, fuerza=fuerza, recorrido=recorrido)
    with _con_aire(aire):
        u = usar(P0, [quietos, mano], solido=None, maximo=maximo)
    # La mano mueve sus nodos juntos, sin doblarlos: la cuerda tensa dobla de golpe donde la mano la toma. Ese doblez
    # se reparte en los `REPARTE` nodos de antes, para que no se vea una esquina.
    X = [P.redondear(Q, n - TOMA - REPARTE, n - TOMA) for Q in u.X]
    medidas = {**u.medidas, "comba_antes": round(comba(P0), 2), "comba_despues": round(comba(X[-1]), 2)}
    return Tensada(X, list(u.fallas), medidas)
