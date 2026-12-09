"""El puño de mono apretándose en el video (el atado de los 33, 9 dic).

En la ficha, el paso 6 aprieta el puño: la cuerda del dibujo pasa de 479,8 a 398,7 d. Con la cuerda
de largo fijo, lo que sobra sale por el firme (Gabriel, 9 dic, «Por el firme»): se corre del chicote
hacia el firme, que se alarga, y el chicote queda escondido en el centro, como en la ficha.

Para la guía del video, `apretando(p, w)` da la cuerda del hito «apretar» con el puño a medio
apretar: con w = 0, suelto como lo dejan los dedos (con el chicote ya en el centro); con w = 1,
apretado como en la ficha. Cada punto de una vuelta va del mismo ángulo de su juego en una forma al
mismo en la otra, así que las vueltas no se atraviesan y los cruces son los mismos en todo el camino.

Este módulo va aparte de puno.py a propósito: solo lo importa nudos/animar.py, así que no entra en
la huella del caché de los modelos (nudos/cache.py) y cambiarlo no obliga a reconstruir los nudos.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from .puno import Cuerda, Forma, FormaDedos, PunoDeMono

# Por tipo de plantilla, el hito del último paso que aprieta quitando cuerda, y lo que sobra sale
# por el firme.
APRIETA = {"puno-de-mono": "apretar"}


class FormaMezcla(Forma):
    """La forma del puño entre la de los dedos (w = 0) y la apretada (w = 1), punto por punto."""

    def __init__(self, n: int, w: float):
        self.a, self.b, self.w = FormaDedos(n), Forma(n, True), float(w)
        self.n, self.variante = n, None
        self.S = (1 - self.w) * self.a.S + self.w * self.b.S
        self.prolonga = tuple((1 - self.w) * x + self.w * y for x, y in zip(self.a.prolonga, self.b.prolonga))

    def en(self, j: str, t) -> np.ndarray:
        return (1 - self.w) * self.a.en(j, t) + self.w * self.b.en(j, t)


class _CuerdaApretando(Cuerda):
    """La cuerda del hito «apretar» con la forma de `FormaMezcla`."""

    def __init__(self, p: PunoDeMono, w: float):
        self.p, self.variante, self.w, self._etiquetas = p, None, float(w), {}

    def _forma(self, hito: str) -> Forma:
        return FormaMezcla(self.p.vueltas, self.w)


@lru_cache(maxsize=8)
def _firme_en(p: PunoDeMono, w: float) -> np.ndarray:
    d = _CuerdaApretando(p, w)._paso("apretar")
    return d["P"][d["pieza"] == "firme"]


def _por_largo(P, n: int) -> np.ndarray:
    """n puntos de la poligonal P, repartidos parejo a lo largo de ella."""
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(u, s, P[:, i]) for i in range(3)])


def apretando(p: PunoDeMono, w: float) -> dict:
    """La cuerda del puño `p` a medio apretar (w de 0 a 1), sin relajar, con sus piezas, marcas y
    secuencia, como `Cuerda.paso`. El firme va del de w = 0 al de w = 1 a lo largo de él y llega a
    la primera vuelta: el de la plantilla cae a la mesa de una forma o de otra según cuánto le falta
    para pasar el costado del puño (`_alejar`), y en w = 0,7008 se acortaba 0,37 d de golpe."""
    d = _CuerdaApretando(p, w)._paso("apretar")
    es = d["pieza"] == "firme"
    n = int(es.sum())
    if 0.0 < w < 1.0 and n >= 2:
        F = (1 - w) * _por_largo(_firme_en(p, 0.0), n) + w * _por_largo(_firme_en(p, 1.0), n)
        # La punta de la mesa queda donde la deja la mezcla, y la otra llega a la primera vuelta,
        # donde terminaba el firme de la plantilla (el firme son los primeros n puntos).
        rampa = np.linspace(0.0, 1.0, n)[:, None]
        P = d["P"].copy()
        P[:n] = F + rampa * (d["P"][n - 1] - F[-1])
        d = {**d, "P": P}
    return d
