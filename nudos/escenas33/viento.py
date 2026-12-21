"""La pieza 4 de las escenas de los 33: el viento en la cuerda.

Un tramo de cuerda con sus puntas quietas (en los nudos o en sus anclas) se mueve con el viento del motor: el campo de
`fisica/viento.py` (la media, las ráfagas y la turbulencia, el mismo del toldo) sobre la cuerda, con su peso, en un
`fisica.conjunto.Conjunto`. Para el viento que cambia de dirección (la media llave y dos cotes), `Gira` hace girar el
campo con el tiempo.

Unidades: diámetros (8 mm), newtons y segundos; el aire, en m/s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

FPS = 60
SUBPASOS = 2            # dt = 1/120 s, como el conjunto del toldo


@dataclass
class Ventada:
    """Lo que da `al_viento`: la cuerda en cada cuadro (a 60 por segundo), las fallas y las medidas."""
    X: list
    fallas: list
    medidas: dict


class Gira:
    """El campo `campo` con su dirección girada `angulo(t)` radianes alrededor de la vertical: el viento que cambia de
    dirección. Las ráfagas y los remolinos giran con él."""

    def __init__(self, campo, angulo):
        self.campo, self.angulo = campo, angulo

    def velocidad(self, P, t: float) -> np.ndarray:
        a = float(self.angulo(t))
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
        # En el marco del campo sin girar, el punto es Rᵀ·P; su viento vuelve girado: R·v.
        return self.campo.velocidad(np.asarray(P, float) @ R, t) @ R.T


def al_viento(P0, campo, segundos: float, tension: float = 0.0, fijos=None, grosor: float = 1.0) -> Ventada:
    """El tramo P0 (sus puntas quietas, o los nodos `fijos`) en el viento `campo` durante `segundos`: sus largos de
    reposo son los de P0 sin lo que lo estira `tension` (N), para que siga tenso como estaba."""
    from ..fisica.conjunto import Conjunto, PiezaCuerda
    from ..fisica.materiales import CUERDA_8MM
    from ..fisica.varilla import Varilla
    P0 = np.asarray(P0, float)
    n = len(P0)
    fijos = [0, n - 1] if fijos is None else list(fijos)
    l = np.linalg.norm(np.diff(P0, axis=0), axis=1) / (1.0 + tension / CUERDA_8MM.EA)
    pieza = PiezaCuerda(Varilla(l, CUERDA_8MM), grosor=grosor)
    c = Conjunto([(pieza, P0)], fijos=fijos, aire=campo)
    X = [P0.copy()]
    fallas = []
    tension_max = 0.0
    dt = 1.0 / (FPS * SUBPASOS)
    for f in range(int(round(segundos * FPS))):
        for _ in range(SUBPASOS):
            c.paso(dt)
        x = c.x.copy()
        if not np.all(np.isfinite(x)):
            fallas.append(f"la cuerda se rompió en el cuadro {f + 1}")
            break
        tension_max = max(tension_max, float(pieza.tension(x).max()))
        X.append(x)
    mueve = max(float(np.linalg.norm(x - P0, axis=1).max()) for x in X)
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / FPS, 2), "mueve": round(mueve, 2),
               "tension_max": round(tension_max, 2), "newton": c.newton, "sin_converger": c.sin_converger}
    if c.sin_converger:
        fallas.append(f"{c.sin_converger} subpasos sin converger")
    return Ventada(X, fallas, medidas)
