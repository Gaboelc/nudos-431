"""Las manos de una falla en el poste cuando no basta con una que tira del firme (nudos/en_su_poste.py).

Una mano puede tomar la cuerda más tarde, cuando la otra ya no avanza, y puede abrirse (`ManoATurnos`). La corrida
sigue siendo la de `en_su_poste.tirar`, con su poste, su aire y sus medidas: `con_manos` solo le cambia las manos.
Lo usan aprieta_y_mueve.py (el constrictor) y tira_del_chicote.py (los que se sueltan de un tirón).

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass, field

import numpy as np

from . import en_su_poste as E
from .fisica import usar as U
from .fisica.usar import TOMA_FIRME

AGUANTA = 1.0           # s: con la mano detenida tanto tiempo, el nudo aguantó (como usar.DETENIDA)
AGARRA = 0.3            # s: lo que tarda en cerrarse la mano que toma la cuerda más tarde
ABIERTA = 1e-6          # lo que queda de su resorte y de su fuerza con la mano abierta: con cero, `usar` divide entre él
NUNCA = 1e3             # s: más que lo que dura cualquier uso
LLEGA = 1e-6            # d: a menos de esto del final de su recorrido, la mano ya llegó (como en `usar`)


@dataclass
class ManoATurnos(E.ManoEnfrente):
    """Una mano que no tiene la cuerda todo el rato. La toma en `toma` s, o cuando `espera`, la otra mano, lleva
    AGUANTA s detenida; y la suelta en `suelta` s o al llegar al final de su recorrido. Abierta, ni tira ni sostiene.
    `usar` pide la rapidez de cada mano antes de armar los resortes, así que aquí se abre y se cierra."""
    toma: float | None = 0.0
    suelta: float = math.inf
    espera: "ManoATurnos | None" = None
    avances: list = field(default_factory=list)

    def __post_init__(self):
        super().__post_init__()
        self._cerrada = self.rigidez, self.fuerza
        if self.espera is not None:
            self.toma = None

    def _cierra(self, cuanto: float) -> None:
        self.rigidez, self.fuerza = (x * max(cuanto, ABIERTA) for x in self._cerrada)

    def detenida(self, t: float) -> bool:
        """Si en los últimos AGUANTA s casi no avanzó."""
        if t < U.ANTES + U.ARRANQUE + AGUANTA:
            return False
        antes = next((a for s, a in reversed(self.avances) if s <= t - AGUANTA), -math.inf)
        return self.avances[-1][1] - antes < U.LENTA * AGUANTA

    def rapidez(self, t: float, avance: float, antes: float = U.ANTES) -> float:
        self.avances.append((t, avance))
        if self.toma is None and self.espera.detenida(t):
            self.toma = t
        if self.toma is not None and t < self.suelta and self.recorrido - avance < LLEGA:
            self.suelta = t
        if self.toma is None or t < self.toma or t >= self.suelta:
            self._cierra(0.0)
            return 0.0
        self._cierra(1.0 if self.espera is None else min(1.0, (t - self.toma) / AGARRA))
        return super().rapidez(t - self.toma, avance, antes)


def del_firme(mano: E.ManoEnfrente, clase=ManoATurnos, **mas) -> ManoATurnos:
    """La mano del firme de `en_su_poste.tirar`, con el mismo camino, la misma fuerza y el mismo recorrido, como `clase`."""
    return clase(mano.nodos, mano.direccion, mano.velocidad, mano.fuerza, mano.recorrido, puntos=mano.puntos, **mas)


def del_chicote(X, puntos, recorrido: float = math.inf, **mas) -> ManoATurnos:
    """Una mano que toma la punta del chicote de X y la lleva por `puntos`, con la misma fuerza que la del firme."""
    n = len(X)
    puntos = np.asarray(puntos, float)
    return ManoATurnos(np.arange(n - TOMA_FIRME, n), puntos[1] - puntos[0], U.VEL_MANO, E.FUERZA, recorrido, puntos=puntos, **mas)


@contextmanager
def con_manos(arma, maximo: float):
    """Mientras dure, `en_su_poste.tirar` corre con las manos `arma(X, firme)`, donde `firme` es la suya, y dura `maximo` s:
    que una se detenga no termina el uso, porque falta la otra. No son argumentos suyos porque cambiar ese archivo vence
    el error guardado del ballestrinque, y cambiar usar.py, el atado de los 36."""
    antes = E.usar, E.MAXIMO, U.DETENIDA
    E.usar = lambda X, manos, poste, maximo: U.usar(X, arma(X, manos[0]), poste, maximo=maximo)
    E.MAXIMO, U.DETENIDA = maximo, NUNCA
    try:
        yield
    finally:
        E.usar, E.MAXIMO, U.DETENIDA = antes
