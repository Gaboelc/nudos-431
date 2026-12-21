"""El refuerzo de cabo apretándose en el video (no-atan, 21 dic).

En la ficha, el paso 6 («Tira del extremo corto») se dibuja con la curva del seno apoyada contra el borde
de las vueltas, donde se ve cómo engancha al chicote. El video terminaba ahí, con el seno afuera y las
vueltas separadas, y Gabriel pidió «que quede más apretado» (21 dic): se sigue tirando del extremo corto, la
curva entra bajo las vueltas de encima hasta la mitad, arrastra al chicote, y las vueltas se juntan. Es solo
del video: ni la especificación ni las poses de la ficha cambian.

`apretando(p, cabo, w)` da la cuerda a medio apretar: con w = 0, la del hito «tirar»; con w = 1, apretada.
Los cruces son los del hito: la última vuelta entra al seno por encima de él y el chicote sale por debajo de
la curva. Al entrar la curva, ese codo del chicote la sigue: va por encima de ella, da media vuelta dentro
del seno y vuelve a salir por debajo.

Este módulo va aparte de refuerzo.py a propósito, como puno_apretar.py: solo lo importa nudos/animar.py, así
que no entra en la huella del caché de los modelos (nudos/cache.py).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from . import refuerzo
from .refuerzo import COLA, GIRO, PASO_VUELTA, PUENTE, Cuerda, RefuerzoDeCabo, _arco, _Pieza, _recta, _unir

# Por tipo de plantilla, el último paso del video que sigue apretando después de la pose de la ficha.
SIGUE = {"refuerzo-de-cabo": "tirar"}

JUNTAS = 1.0          # d: entre dos vueltas vecinas, apretadas (en la ficha, PASO_VUELTA: 1,1)
CODO = 1.8            # d: el radio de la media vuelta del chicote dentro del seno
BAJA = 2.0            # d: entre dos pasadas por encima más lejanas que esto, la cuerda apretada baja (en la ficha,
                      # PUENTE: 4,5). Con lo de la ficha, la curva iba levantada entera, el codo del chicote sobre
                      # ella, y las vueltas de encima, a 3 d del cabo: un escalón, y no un nudo apretado
HOLGADA = 0.6         # d: de la curva del seno al centro de esa media vuelta


class _CuerdaApretando(Cuerda):
    """La cuerda del hito «tirar» con la curva del seno a medio entrar (w de 0 a 1)."""

    def __init__(self, p: RefuerzoDeCabo, cabo, w: float):
        super().__init__(p, cabo)
        n, w = p.vueltas, float(w)
        x_borde = self._x_apretada()                                   # la curva, en la ficha
        self.w = w
        self.paso = (1 - w) * PASO_VUELTA + w * JUNTAS
        # Las vueltas se juntan hacia el medio de todas.
        self.x0 = self.x0 + (PASO_VUELTA - self.paso) * (2 * n + 1) / 2
        # Al final, la curva queda entre las dos últimas vueltas enteras, con el codo del chicote bajo las de
        # más adentro: juntos, a la mitad de las vueltas de encima.
        entre = float(self._x_vuelta(self.uc + (2 * n - 1) * self.C)) + JUNTAS / 2
        self.x_ap = (1 - w) * x_borde + w * entre
        self.tirado = x_borde

    def _x_vuelta(self, u) -> np.ndarray:
        paso = getattr(self, "paso", PASO_VUELTA)
        return self.x0 + paso * (np.asarray(u, float) - (self.u1 + GIRO)) / self.C

    def _piezas(self, hito: str) -> tuple[list[_Pieza], dict]:
        if hito != "tirar" or not hasattr(self, "x_ap"):
            return super()._piezas(hito)
        n = self.p.vueltas
        # La rama que vuelve sale lo que se acorta el seno, por sus dos ramas, como en la ficha.
        x_cola = self.x0 - COLA - 2 * (self._x_curva() - self.x_ap)
        return self._seno(self.x_ap, x_cola) + self._chicote(n), {"antes": None, "despues": "punta"}

    def _alturas(self, *args) -> np.ndarray:
        """Las alturas de la plantilla, con los puentes que se acortan al apretar (BAJA)."""
        w = getattr(self, "w", 0.0)
        if w <= 0.0:
            return super()._alturas(*args)
        antes, refuerzo.PUENTE = refuerzo.PUENTE, (1 - w) * PUENTE + w * BAJA
        try:
            return super()._alturas(*args)
        finally:
            refuerzo.PUENTE = antes

    def _chicote(self, n: int) -> list[_Pieza]:
        """La última vuelta y el chicote: su codo entra en el seno detrás de la curva."""
        vuelta = (2 * n + 1) * self.C
        ua = self.uc + vuelta - CODO                                   # por donde entra, sobre la curva
        x9 = float(self._x_vuelta(ua - GIRO))
        xc = self.x_ap - HOLGADA                                       # el centro de la media vuelta
        # Cuánto entró: hasta que cabe el codo entero, se mezcla con el giro derecho a la punta de la ficha.
        dentro = float(np.clip((self.tirado - self.x_ap) / max(self.tirado - (x9 - GIRO + HOLGADA), 1e-6), 0.0, 1.0))
        ub = self.uc + vuelta + CODO * dentro                          # por donde sale, bajo la curva
        piezas = self._vueltas(ua - GIRO)
        derecho = _unir(_recta((x9, ua - GIRO), (x9, ub - GIRO)),
                        _arco((x9 + GIRO, ub - GIRO), GIRO, math.pi, math.pi / 2))
        x_c = min(xc, x9 - GIRO)
        medio, r = (ua + ub) / 2, (ub - ua) / 2
        codo = _unir(_arco((x9 - GIRO, ua - GIRO), GIRO, 0.0, math.pi / 2),
                     _recta((x9 - GIRO, ua), (x_c, ua)),
                     _arco((x_c, medio), r, -math.pi / 2, -3 * math.pi / 2),
                     _recta((x_c, ub), (x9 + GIRO, ub)))
        M = (1 - dentro) * _parejo(derecho, 400) + dentro * _parejo(codo, 400)
        k = int(np.argmin(M[:, 0])) if dentro > 0.0 else len(M) // 2   # lo más adentro: ahí deja de ir encima
        sale = _unir(M[k:], _recta(M[-1], (0.0, ub)))
        return piezas + [_Pieza("chicote-entra", "sale", M=M[:k + 1]), _Pieza("chicote", "chicote", M=sale)]


def _parejo(M, n: int) -> np.ndarray:
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))])
    u = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(u, s, M[:, i]) for i in range(M.shape[1])])


@lru_cache(maxsize=256)
def _apretando(p: RefuerzoDeCabo, cabo, w: float) -> tuple[np.ndarray, float]:
    c = _CuerdaApretando(p, cabo, w)
    d = c._paso("tirar")
    P = np.vstack([d["antes"], d["X"], d["despues"]])
    # Donde empieza la primera vuelta: la cuerda que no se corre al tirar del extremo corto.
    k = next(i for i, pz in enumerate(d["piezas"]) if pz.nombre == "vuelta-1")
    i0 = len(d["antes"]) + int(np.argmax(d["pieza"] == k))
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, float(s[i0])


def apretando(p: RefuerzoDeCabo, cabo, w: float) -> tuple[np.ndarray, float]:
    """La cuerda a medio apretar (w de 0 a 1), desde la punta del extremo corto hasta la del chicote, sin
    relajar, y a qué distancia de esa punta empieza la primera vuelta."""
    return _apretando(p, cabo, round(float(w), 6))
