"""Lo que entrega una escena de los 33: la pieza de «En la práctica», en el formato de `prueba_falla` (T21e).

- `X`: la cuerda del nudo de las tomas de cerca, en el mundo, en cada cuadro (60 por segundo), con los mismos nodos
  en todos.
- `visible`: en los amarres (una plantilla), hasta dónde se ve `X` en cada cuadro, con los nodos cada `h`: la cuerda
  crece mientras se ata. `cuerda(k)` da lo que se ve; sin `visible`, es toda.
- `cuerdas`: las demás cuerdas, por nombre, cada una desde el cuadro en que aparece (`desde`) y con sus puntos en cada
  cuadro (`pos`, (cuadros − desde, n, 3)); NaN en los nodos que todavía están en la mano o dentro de un nudo.
- `movimientos`: la matriz de cada objeto del lugar en cada cuadro, sobre su lugar quieto (la identidad al final).
- `fases`, `fallas` y `medidas`, como las de los pilotos; y `datos`, lo que necesita la previa para dibujar lo demás
  (las estacas, los postes…).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

# Dónde se junta la cuerda del nudo con la que sigue (la línea, el tramo): dibujadas aparte, la unión se ve como un corte.
JUNTA = 0.35            # d: lo más separadas que quedan las dos puntas (el motor cede un poco en la línea)
JUNTA_ANGULO = 30.0     # grados: más, y no es la misma cuerda que sigue
JUNTA_LARGO = 170.0     # d: lo que se lleva de la vecina; más allá la unión queda fuera de las tomas de cerca
JUNTA_RESTO = 30.0      # d: si queda menos que esto, se lleva entera
JUNTA_SUAVE = 6.0       # d: donde se reparte lo que separaba las puntas


def _largos(P) -> np.ndarray:
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def _sigue(A, B) -> bool:
    """Si la cuerda B sigue donde termina A: con las puntas juntas y en la misma dirección."""
    a, b = A[-1] - A[-2], B[1] - B[0]
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return bool(np.linalg.norm(A[-1] - B[0]) < JUNTA and na > 1e-9 and nb > 1e-9
                and a @ b > np.cos(np.radians(JUNTA_ANGULO)) * na * nb)


def _simple(v):
    """v con números y listas de Python: lo que no son cuadros se guarda en un .json."""
    if isinstance(v, dict):
        return {k: _simple(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_simple(x) for x in v]
    return v.tolist() if isinstance(v, (np.ndarray, np.generic)) else v


@dataclass
class Escena33:
    X: list
    fases: dict
    fallas: list
    medidas: dict
    cuerdas: dict = field(default_factory=dict)
    movimientos: dict = field(default_factory=dict)
    datos: dict = field(default_factory=dict)
    visible: list | None = None
    h: float | None = None

    def cuerda(self, k: int):
        """Lo que se ve de `X` en el cuadro k."""
        from ..animar import cuerda_visible
        if self.visible is None:
            return np.asarray(self.X[k], float)
        return cuerda_visible(self.X[k], self.h, self.visible[k])[0]

    def piezas(self, k: int) -> list[tuple[str, np.ndarray, float]]:
        """Las cuerdas del cuadro k como se dibujan: el nombre, los puntos y el largo que hay antes de la cuerda del nudo.
        La primera es la del nudo («cuerda»), de una sola pieza con el pedazo de las vecinas que siguen en sus puntas; de
        las vecinas queda lo demás. Las medidas de la escena son con las cuerdas como están."""
        X = self.cuerda(k)
        otras = {}
        for nombre, c in self.cuerdas.items():
            i = k - int(c["desde"])
            if 0 <= i < len(c["pos"]):
                Q = np.asarray(c["pos"][i], float)
                Q = Q[np.all(np.isfinite(Q), axis=1)]
                if len(Q) > 1:
                    otras[nombre] = Q
        antes = 0.0
        for punta in (0, 1) if len(X) > 1 else ():
            W = X if punta else X[::-1]                 # la vecina sigue donde termina W
            for nombre, Q in otras.items():
                if nombre in self.datos.get("estilos", {}):
                    continue                            # es otra cuerda
                alreves = not _sigue(W, Q)
                R = Q[::-1] if alreves else Q
                if alreves and not _sigue(W, R):
                    continue
                s = _largos(R)
                n = len(R) if s[-1] < JUNTA_LARGO + JUNTA_RESTO else int(np.searchsorted(s, JUNTA_LARGO)) + 1
                u = np.clip(s[:n] / JUNTA_SUAVE, 0.0, 1.0)
                lleva = R[:n] + (1 - u * u * (3 - 2 * u))[:, None] * (W[-1] - R[0])
                W = np.vstack([W, lleva[1:]])
                resto = R[n - 1:]
                if len(resto) > 1:
                    otras[nombre] = resto[::-1] if alreves else resto
                else:
                    del otras[nombre]
                if not punta:
                    antes = float(_largos(lleva)[-1])
                break
            X = W if punta else W[::-1]
        return [("cuerda", X, antes)] + [(nombre, Q, 0.0) for nombre, Q in otras.items()]

    def pieza(self, escena: str) -> dict:
        """La pieza que guarda `prueba_falla.guardar` y lee el video (`practica33.escena_de` la vuelve a armar)."""
        from ..prueba_falla import _pieza
        return _pieza(self.X, _simple(self.fases), self.fallas, _simple(self.medidas), extra=self.extra(escena))

    def extra(self, escena: str) -> dict:
        """Lo que lleva su pieza de prueba-falla, además de los cuadros, las fases, las fallas y las medidas."""
        return {"escena": escena, "nodos": len(self.X[0]), "cuerdas": self.cuerdas, "movimientos": self.movimientos,
                "datos": _simple(self.datos), "visible": _simple(self.visible), "h": self.h}
