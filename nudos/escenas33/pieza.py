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

    def extra(self, escena: str) -> dict:
        """Lo que lleva su pieza de prueba-falla, además de los cuadros, las fases, las fallas y las medidas."""
        return {"escena": escena, "nodos": len(self.X[0]), "cuerdas": self.cuerdas,
                "movimientos": self.movimientos, "datos": self.datos, "visible": self.visible}
