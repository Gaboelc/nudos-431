"""El último paso de la cabeza de turco en el video: del nudo plano del paso 5 al anillo parado del 6, sin el motor.

Empieza en la cuerda de la ficha del paso 5 y termina en el anillo de la ficha del 6 (`anillo.py`), los dos como los aprobó
Gabriel, y la cuenta es la misma del anillo, con el centro que sube poco a poco:

1. **La superficie.** Cada punto de la cuerda tiene una distancia al centro, un ángulo y una altura sobre la superficie. En el
   paso 5 la superficie es la mesa; en el 6, un cilindro parado. En medio es un cono que se cierra: los senos de adentro suben y
   se abren, y los de afuera se quedan abajo y se juntan (`_forma`). Todo el nudo se inclina a la vez: si el centro se dobla
   antes que la orilla, dos pasadas quedan a 0,7 d y la cuerda se atraviesa.
2. **El ajuste.** El nudo recién parado tiene las pasadas del paso 5; las del anillo de la ficha van más juntas y sin ondas. El
   ajuste va «de a poco», como dice la voz: empieza enfrente del firme y le da la vuelta al anillo por los dos lados hasta él
   (`FRENTE`). Si corre a lo largo de la cuerda, dos pasadas vecinas se ajustan en momentos distintos y chocan.
3. **El largo.** El anillo pide unos 24 d más de cuerda que el nudo plano, porque los senos de adentro se abren. La cuerda no se
   estira: se mide desde el chicote, y la que falta entra por el firme. Al ajustar, lo que sobra sale por él.
4. **El firme** va por la mesa y sube a su primer cruce por debajo del seno de afuera. Para dejarle lugar, el anillo queda
   apoyado en él, un poco inclinado (`INCLINA`).

Los extremos se cortan en un cambio de toma, como las puntas del refuerzo de cabo (Gabriel, 23 dic): después queda el anillo de
la ficha, derecho y ya cortado (`cortado`).

Va aparte de `animar.py` y de `anillo.py`, que están en la huella de los atados, y ninguno de ellos lo importa.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.linalg import solveh_banded
from scipy.spatial import cKDTree

from .anfitrion import _cruces
from .anillo import ALTURA, _rigidez
from .animar import _suave
from .cruces import encontrar_cruces, ocurrencias
from .libre import R

FPS = 60
LEVANTA, AJUSTA = 4.5, 3.0   # s
LLEVA = 36.0         # d: el firme de más, fuera del cuadro: los 24 que entran y lo que sigue saliendo del cuadro
SALE = 1.4           # d: de su primer cruce para afuera, donde el firme deja la superficie; el anillo de la ficha llega a 1,5
FRENTE = 0.8         # el ajuste le da la vuelta al anillo en un frente, que mide esta parte de media vuelta
INCLINA = 1.15       # d: lo que sube el anillo del lado del firme, para que pase por debajo
AIRE = 1.0           # d: entre el eje del firme y el de lo que tiene encima
LEJOS = 15           # nodos: los del nudo que siguen al firme no chocan con él
# Las vueltas del firme en cada cuadro, cuánto pesa lo que se dobla y cuánto lo atan sus dos puntas. Con más de 10 de peso, se
# abolla donde roza el seno de afuera.
VUELTAS, DURO, ATADO = 120, 3.0, 1e6


@dataclass
class Parado:
    """Los cuadros del paso (60 por segundo), con los mismos nodos cada `h`, y sus fases (primer y último cuadro)."""
    X: list
    h: float
    fases: dict
    entra: np.ndarray          # d: la cuerda que ya entró por el firme en cada cuadro
    superficies: list = field(repr=False, default_factory=list)


@dataclass(frozen=True)
class Superficie:
    """El cono en un momento: `u`, de 0 (la mesa) a 1 (el cilindro parado). `orilla` es la distancia al centro de lo que queda
    abajo, y `radio`, el del anillo. `hacia`, el ángulo por donde sale el firme, de cuyo lado sube `INCLINA`·u."""
    u: float
    orilla: float
    radio: float
    hacia: float
    ancho: float               # d: del centro al borde de afuera del anillo parado

    @property
    def _perfil(self) -> tuple[float, float, float, float]:
        fi = math.pi / 2 * self.u
        # Todos van a la vez de su distancia al centro a la del anillo: r·cos + radio·(1 − cos).
        return math.sin(fi), math.cos(fi), self.orilla + (self.radio - self.orilla) * (1 - math.cos(fi)), 1 + (ALTURA - 1) * self.u

    def _giro(self) -> tuple[np.ndarray, np.ndarray]:
        """La inclinación: la matriz y el punto que no se mueve, en la mesa, del lado contrario al firme."""
        e = np.array([math.cos(self.hacia), math.sin(self.hacia), 0.0])
        borde = self.orilla + (self.ancho - self.orilla) * self.u
        a = math.asin(INCLINA * self.u / (2 * borde))
        k = np.cross(e, [0.0, 0.0, 1.0])
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K, -borde * e + [0.0, 0.0, R]

    def poner(self, r, th, w) -> np.ndarray:
        """Dónde queda lo que en la mesa está a `r` del centro, en el ángulo `th` y a `w` sobre la superficie."""
        s, c, rho0, alto = self._perfil
        rho = rho0 + (r - self.orilla) * c + w * s
        X = np.column_stack([rho * np.cos(th), rho * np.sin(th), R + (self.orilla - r) * s * alto + w * c])
        M, p = self._giro()
        return (X - p) @ M.T + p

    def extender(self, X) -> np.ndarray:
        """Lo contrario de `poner`: los puntos X con la superficie otra vez plana, (x, y, w)."""
        M, p = self._giro()
        X = (np.asarray(X, float) - p) @ M + p
        s, c, rho0, alto = self._perfil
        rho, z = np.hypot(X[:, 0], X[:, 1]) - rho0, X[:, 2] - R
        # rho = q·c + w·s;  z = −q·s·alto + w·c
        det = c * c + s * s * alto
        q, w = (rho * c - z * s) / det, (rho * s * alto + z * c) / det
        r, th = self.orilla + q, np.arctan2(X[:, 1], X[:, 0])
        return np.column_stack([r * np.cos(th), r * np.sin(th), w])


def _cilindricas(X) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return np.hypot(X[:, 0], X[:, 1]), np.unwrap(np.arctan2(X[:, 1], X[:, 0])), X[:, 2] - R


@dataclass(frozen=True)
class _Nudo:
    """Las dos formas del nudo en la superficie, punto por punto a lo largo de la cuerda del paso 5 (`v`, en d desde el comienzo
    de la ficha): (r, th, w) en la mesa y en el anillo. Lo de antes de `v[0]` es el firme, que va por fuera."""
    v: np.ndarray
    mesa: np.ndarray
    anillo: np.ndarray
    orilla: float
    radio: float
    ancho: float
    sobra: float               # d: lo que el chicote de la ficha 5 sale de más, que entra mientras se ajusta


def _nudo(plano, anillo) -> _Nudo:
    P, h = np.asarray(plano.puntos, float), float(plano.h)
    Y, hy, sup = np.asarray(anillo.puntos, float), float(anillo.h), anillo.anillo
    en_p = np.array([s for s, _, _ in ocurrencias(encontrar_cruces(P, h))])
    en_y = np.array([s for s, _, _ in ocurrencias(_cruces(Y, hy, np.ones(len(Y), bool), sup)[0])])
    if len(en_p) != len(en_y):
        raise ValueError(f"el nudo plano pasa {len(en_p)} veces por sus cruces, y el anillo, {len(en_y)}")
    orilla = sup.r0 + (sup.z0 - R) / ALTURA
    a = int(math.ceil((en_p[0] - SALE) / h))
    v = np.arange(a, len(P)) * h
    r, th, w = _cilindricas(P)
    mesa = np.stack([r, th, w])[:, a:]
    # El mismo lugar de la cuerda en las dos formas: por los cruces, de a dos, porque la cuerda pasa cada vez por un par. Fuera de
    # ellos, d por d.
    va, sa = en_p.reshape(-1, 2).mean(axis=1), en_y.reshape(-1, 2).mean(axis=1)
    s = PchipInterpolator(va, sa)(np.clip(v, va[0], va[-1])) + np.minimum(v - va[0], 0.0) + np.maximum(v - va[-1], 0.0)
    z, t, d = sup.cilindricas(Y)
    su = np.arange(len(Y)) * hy
    forma = CubicSpline(su, np.stack([orilla - (z - R) / ALTURA, np.unwrap(t), d - sup.radio]), axis=1)
    fin = min(float(s[-1]), su[-1])
    en = np.clip(s, su[0], fin)
    parado = forma(en)
    parado[1] += 2 * math.pi * round(float((mesa[1] - parado[1]).mean()) / (2 * math.pi))
    # El chicote de la ficha 5 es más largo que el del anillo, que ya va cortado: lo que sigue va como en la mesa.
    k = int(np.searchsorted(s, fin, side="right"))
    if k < len(v):
        punta = np.array([np.interp(v[-1] - (s[-1] - fin), v, x) for x in mesa])
        parado[:, k:] = parado[:, k:] + mesa[:, k:] - punta[:, None]
        parado[2] = np.maximum(parado[2], 0.0)
    return _Nudo(v, mesa, parado, orilla, sup.radio, float(d.max()), float(s[-1] - fin))


def _del_firme(F0, X, D, firmeza: np.ndarray) -> np.ndarray:
    """Lo que el firme se aparta de su lugar en la ficha, con el nudo X ya en el suyo: se dobla lo menos posible, sin entrar en
    el nudo. `F0` va del comienzo de la ficha, que no se mueve, a los tres primeros puntos del nudo; `D` es lo que se
    apartaba en el cuadro de antes."""
    n = len(F0) - 3
    quietos = np.r_[0, 1, n:n + 3]
    en = np.vstack([np.zeros((2, 3)), X[:3] - F0[n:]])
    nudo = cKDTree(X[LEJOS:])
    for _ in range(VUELTAS):
        b = D.copy()
        b[quietos] = en * (1 + ATADO)
        D = solveh_banded(firmeza, b)
        Y = F0[:n] + D[:n]
        d, j = nudo.query(Y)
        m = d < AIRE
        Y[m] += ((AIRE - d[m]) / np.maximum(d[m], 1e-9))[:, None] * (Y[m] - nudo.data[j[m]])
        D[:n] = Y - F0[:n]
    return D


def _firmeza(n: int) -> np.ndarray:
    """La rigidez del firme (`anillo._rigidez`), más dura, y con sus dos puntas atadas: el comienzo y los tres puntos del nudo."""
    B = _rigidez(n)
    B[2] = 1.0 + DURO * (B[2] - 1.0)
    B[:2] *= DURO
    B[2][np.r_[0, 1, n - 3:n]] += ATADO
    return B


def _tramos(C) -> np.ndarray:
    return np.linalg.norm(np.diff(C, axis=0), axis=1)


def _a_paso(C, tramos, h: float, n: int, sin: float) -> tuple[np.ndarray, float]:
    """La curva C con `n` nodos cada `h`, medidos desde su final sin sus últimos `sin` puntos: lo que sobra se queda en el
    comienzo, sin verse. `tramos`, lo que mide cada uno en el primer cuadro, que vale h: ahí los nodos son los de la ficha. Da
    también lo que mide sin esa punta."""
    s = np.r_[0.0, np.cumsum((h * _tramos(C) / tramos)[::-1])]
    punta = float(np.interp(sin, np.arange(len(s)), s))
    return CubicSpline(s, C[::-1])(punta + np.arange(n)[::-1] * h), float(s[-1]) - punta


def parar(modelo, lleva: float = LLEVA) -> Parado:
    """Los cuadros del último paso: del nudo plano, con `lleva` d de firme de más, al anillo parado y ajustado."""
    plano, anillo = modelo.pasos[-2], modelo.pasos[-1]
    N, h = _nudo(plano, anillo), float(plano.h)
    P = np.asarray(plano.puntos, float)
    a = len(P) - len(N.v)
    F0 = P[:a + 3]
    atras = (P[0] - P[1]) / np.linalg.norm(P[0] - P[1]) * [1.0, 1.0, 0.0]
    m = int(math.ceil((lleva + 3.0) / h))
    deposito = P[0] + np.arange(m, 0, -1)[:, None] * h * atras
    nodos = len(P) + int(round(lleva / h))
    n1, n2 = round(LEVANTA * FPS), round(AJUSTA * FPS)
    hacia = float(N.anillo[1, 0])
    x = 1.0 - np.abs((N.mesa[1] - hacia + math.pi) % (2 * math.pi) - math.pi) / math.pi   # de 0, enfrente, a 1, donde el firme
    tramos = _tramos(np.vstack([deposito, P]))
    firmeza, D = _firmeza(a + 3), np.zeros((a + 3, 3))
    out, superficies, entra = [], [], []
    for f in range(n1 + n2 + 1):
        u = float(_suave(min(f / n1, 1.0)))
        g = float(_suave(max(f - n1, 0) / n2))
        e = _suave(np.clip((g * (1 + FRENTE) - x) / FRENTE, 0.0, 1.0))
        sup = Superficie(u, N.orilla, N.radio, hacia, N.ancho)
        X = sup.poner(*(N.mesa + (N.anillo - N.mesa) * e))
        D = _del_firme(F0, X, D, firmeza)
        C = np.vstack([deposito, F0[:a] + D[:a], X])
        cuadro, largo = _a_paso(C, tramos, h, nodos, g * N.sobra / h)
        out.append(cuadro)
        entra.append(largo)
        superficies.append(sup)
    return Parado(out, h, {"levantar": (0, n1), "ajustar": (n1, n1 + n2)}, np.array(entra) - entra[0], superficies)


def cortado(modelo) -> np.ndarray:
    """Lo que se ve después del cambio de toma: el anillo de la ficha, derecho y con los dos extremos cortados."""
    return np.asarray(modelo.pasos[-1].puntos, float)
