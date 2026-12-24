"""El puño de mono en los dedos con las vueltas mal contadas: cada juego con las suyas.

Es el método de nudos/plantillas/puno.py, del que toma todo lo demás. Va aparte para no tocar la plantilla, que entra
al sello del atado de los 36: solo se usa en las formas de specs/otros/ (nudos/otros.py)."""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .plantillas import puno as P

LETRAS = "ABC"


class FormaDesigual(P.FormaDedos):
    """El puño suelto, en los dedos, con `juegos[j]` vueltas en el juego j. Cada juego rodea lo que hay: la banda de cada
    uno mide lo que ocupan sus vueltas, y el que lo abraza se abre con ella."""

    def __init__(self, juegos: tuple[int, int, int]):
        self.variante = None
        self.vueltas = dict(zip(LETRAS, juegos))
        self.medias = {j: n / 2 * P.PASO_VUELTA for j, n in self.vueltas.items()}
        a, b, c = (self.medias[j] for j in LETRAS)
        ra, E = c + P.HOLGURA_A, P.ESQUINA
        self.dedo_x = b + E + P.DEDO_LUZ + P.DEDO_RADIO
        ax = self.dedo_x + ra
        self.formas = {"A": (ax, ra, ra), "B": (ra + E, a + E, E), "C": (a + 2 * E, b + E, E)}
        self.S = np.array([ax, ra + E, a + 2 * E])
        self.prolonga = P.CAMBIO_DEDOS

    def _del(self, j: str) -> "FormaDesigual":
        self.n, self.m = self.vueltas[j], self.medias[j]
        return self

    def en(self, j: str, t) -> np.ndarray:
        return super(FormaDesigual, self._del(j)).en(j, t)

    def helice(self, j: str, hasta: float | None = None):
        return super(FormaDesigual, self._del(j)).helice(j, hasta)

    def cambio(self, j0: str, j1: str) -> np.ndarray:
        """Como en la plantilla, que mide lo recorrido de j0 con las vueltas de los dos."""
        total = 2 * math.pi * self.vueltas[j0]
        largo = float(np.linalg.norm(self.en(j1, 0.0)[0] - self.en(j0, total)[0])) * 2
        s = np.linspace(0.0, 1.0, max(8, int(math.ceil(largo / P.PASO)) + 1))[1:-1]
        w = P._suave(s)[:, None]
        a, b = self.prolonga
        return (1 - w) * self.en(j0, total + a * s) + w * self.en(j1, -b * (1 - s))


@dataclass(frozen=True)
class PunoDesigual(P.PunoDeMono):
    juegos: tuple[int, int, int] = (3, 3, 3)

    def hitos(self) -> dict[str, int]:
        out, k = {}, 0
        for j, n in enumerate(self.juegos, 1):
            for i in range(1, n + 1):
                k += 1
                out[f"vuelta-{j}-{i}"] = k
            out[f"juego-{j}"] = k
        return out


class CuerdaDesigual(P.Cuerda):
    """La cuerda de cada hito de los tres juegos, sin apretar."""

    def __init__(self, p: PunoDesigual, solo: tuple[str, ...] | None = None):
        super().__init__(p, solo=solo)
        self.alias = {f"juego-{j}": f"vuelta-{j}-{n}" for j, n in enumerate(p.juegos, 1)}
        self.secuencias |= {a: self.secuencias[h] for a, h in self.alias.items() if h in self.secuencias}

    def _forma(self, hito: str) -> FormaDesigual:
        return FormaDesigual(self.p.juegos)

    def _puno(self, hito: str, f: FormaDesigual) -> P._Rope:
        j_fin, k_fin = (int(x) for x in hito.split("-")[1:])
        c = P._Rope()
        for j in range(1, j_fin + 1):
            letra = P.LETRA[j]
            k = self.p.juegos[j - 1] if j < j_fin else k_fin
            H, vuelta = f.helice(letra, 2 * math.pi * k)
            if j > 1:
                c.agregar(f.cambio(P.LETRA[j - 1], letra), P.ESFERA, f"cambio-{j}")
            c.marcar(f"inicio-{letra}")
            for i in range(1, k + 1):
                c.agregar(H[vuelta == i], P.ESFERA, f"{letra}{i}")
                c.marcar(f"{letra}{i}")
        return c

    def _paso(self, hito: str) -> dict:
        """Sin los dedos: el error y su paso bien hecho van sin ellos."""
        return super()._paso(hito) | {"dedos": None}
