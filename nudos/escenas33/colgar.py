"""La pieza 2 de las escenas de los 33: el peso que cuelga.

Un cuerpo rígido (la linterna, el balde, la olla…) cuelga de una cuerda que pasa por debajo de él: la mano que lo
sostenía lo suelta y su peso entra. Con el motor (`fisica/usar.py`), como `tensar`: los nodos de las puntas de la
cuerda quedan donde están (el nudo que no se corre), y los que pasan por debajo del cuerpo bajan juntos, con el peso del
cuerpo como fuerza máxima, hasta que la cuerda lo aguanta. El cuerpo baja lo que bajan esos nodos.

Es lo mismo que el ancla con carga de la repisa (`repisa.cargar`), visto desde el otro lado, y sin el sólido: aquí la
cuerda no da vueltas alrededor del cuerpo, solo pasa por debajo, y los nodos que lo tocan son los que baja la mano.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .tensar import QUIETOS, SOSTIENE

VEL = 12.0              # d/s: lo más rápido que baja el cuerpo que se suelta
MAXIMO = 4.0            # s: lo más que dura
CLAVA = 12              # nodos desde cada punta en que se reparte lo que cedió lo que la sostiene
REPARTE = 12            # nodos junto a cada punta en que se reparte el doblez de la cuerda cargada (con h = 0,2, 2,4 d)


@dataclass
class Colgada:
    """Lo que da `colgar`: la cuerda en cada cuadro (a 60 por segundo), lo que bajó el cuerpo en cada uno (d), las
    fallas y las medidas."""
    X: list
    baja: list
    fallas: list
    medidas: dict


def debajo(P, camino, cerca: float = 0.35) -> np.ndarray:
    """Los nodos de la cuerda P que van por `camino` (la línea por donde la cuerda toca el cuerpo): los que están a
    menos de `cerca` de ella."""
    P, C = np.asarray(P, float), np.asarray(camino, float)
    d = np.linalg.norm(P[:, None, :] - C[None, :, :], axis=-1).min(axis=1)
    return np.flatnonzero(d < cerca)


def colgar(P0, nodos, peso: float, recorrido: float, vel: float = VEL, maximo: float = MAXIMO) -> Colgada:
    """La cuerda P0 (con sus puntas en el nudo, que no se mueven) con el cuerpo que cuelga de sus `nodos`: el cuerpo
    baja con `peso` newtons como mucho, hasta `recorrido`, hasta que la cuerda lo aguanta."""
    from ..fisica.usar import Mano, usar
    P0 = np.asarray(P0, float)
    n = len(P0)
    nodos = np.asarray(nodos, int)
    abajo = np.array([0.0, 0.0, -1.0])
    puntas = Mano(np.r_[0:QUIETOS, n - QUIETOS:n], abajo, velocidad=0.0, fuerza=SOSTIENE)
    cuerpo = Mano(nodos, abajo, velocidad=vel, fuerza=peso, recorrido=recorrido)
    u = usar(P0, [puntas, cuerpo], solido=None, maximo=maximo)
    z0 = float(P0[nodos, 2].mean())
    baja = [z0 - float(np.asarray(x)[nodos, 2].mean()) for x in u.X]
    # Las puntas las sostiene el nudo con su dirección: la cuerda cargada dobla de golpe al salir de ellas. Ese doblez se
    # reparte en los `REPARTE` nodos que siguen, como en `tensar`, pero en más nodos: aquí son de 0,2 d.
    a, b = QUIETOS - 1, n - QUIETOS
    X = [P.redondear(P.redondear(clavar(x, P0), a, a + REPARTE), b - REPARTE, b) for x in u.X]
    deriva = max(float(np.linalg.norm(np.asarray(x)[[0, -1]] - P0[[0, -1]], axis=1).max()) for x in u.X)
    medidas = {**u.medidas, "baja": round(baja[-1], 2), "deriva": round(deriva, 3)}
    return Colgada(X, baja, list(u.fallas), medidas)


def clavar(x, P0, nodos: int = CLAVA) -> np.ndarray:
    """La cuerda x con los nodos que sostiene el nudo (`QUIETOS` en cada punta) donde están en P0: lo que los sostiene
    en el motor es un resorte, y cede un poco. Lo que cedió el último de ellos se reparte en los `nodos` que siguen,
    para que la cuerda siga junto al nudo sin brincos."""
    x, P0 = np.array(x, float), np.asarray(P0, float)
    n, q = len(x), QUIETOS
    w = 1.0 - np.clip((np.arange(n) - (q - 1)) / nodos, 0.0, 1.0)
    w = w * w * (3 - 2 * w)
    x += w[:, None] * (P0[q - 1] - x[q - 1]) + w[::-1][:, None] * (P0[n - q] - x[n - q])
    x[:q], x[n - q:] = P0[:q], P0[n - q:]
    return x
