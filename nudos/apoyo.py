"""Lo que se apoya: el sonido de una olla o de una taza cuando llega a la madera, en «En la práctica»
(más presencia, 29 nov).

Es la madera que recibe el golpe, y nada más: Gabriel la eligió a ciegas, entre cuatro, en una página de
escucha (30 nov: «Me gustó el sonido 2»). Se sintetiza en el procesador, con una semilla fija y sin
grabaciones, por síntesis modal: un golpe corto de ruido excita unos resonadores (`audio._resonador`),
cada uno con su nota y lo que tarda en apagarse, sobre un grave que dice cuánto pesa. Más grande es más
grave, más largo y más fuerte. El nivel es el de la página que oyó.

- `apoyar`: el sonido de una cosa, en su momento y en su lugar del cuadro.
- `llegadas`: en qué cuadro de la escena toca cada cosa la madera, de sus movimientos.
- `sonidos`: los de un plano del video, cada uno en el cuadro en que se ve que toca.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import audio as A
from . import foley as FO

SR = A.SR
SEMILLA = 431


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Tamano:
    """Una cosa que se apoya: su nivel (el pico, en dBFS, en la mezcla antes del máster), cuánto más aguda
    suena que la olla mediana y cuánto más dura."""
    nivel: float
    tono: float
    dura: float


TAMANOS = {"grande": Tamano(-14.0, 0.72, 1.35), "mediana": Tamano(-16.0, 1.0, 1.0), "taza": Tamano(-18.5, 1.75, 0.6)}
GRANDE = 20.0            # d: una olla de este radio o más suena a la grande (la de 40 cm mide 25)

# Los modos de un palo libre que recibe el golpe: (nota en Hz, lo que tarda en bajar 60 dB en s, amplitud).
MODOS = ((176.0, 0.110, 1.0), (412.0, 0.070, 0.65), (705.0, 0.050, 0.42), (1150.0, 0.034, 0.22), (1820.0, 0.022, 0.10))
CONTACTO = 0.003         # s que dura el golpe que los excita
DURA = 0.5               # s de cada sonido
SALA = 0.08              # lo que va a la sala: al aire libre, casi nada


def madera(rng, s: Tamano) -> np.ndarray:
    """El golpe en la madera, con el pico en 1: los modos del palo, el grave del peso que llega y un
    chasquido corto."""
    n = int(DURA * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f, t60, amp in MODOS:
        f *= s.tono * (1 + 0.015 * rng.standard_normal())
        exc = rng.standard_normal(n) * np.exp(-t / CONTACTO) * np.minimum(1.0, t / 0.0004)
        m = A._resonador(exc, f, max(math.pi * f * t60 * s.dura / 6.91, 0.6))
        x += amp * m / max(np.abs(m).max(), 1e-12)
    # El peso: un seno grave que baja de nota y se apaga. Es lo que más dice cuánto pesa.
    f = (62.0 + 40.0 * np.exp(-t / 0.03)) * s.tono ** 0.5
    x += 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.045 * s.dura)) * np.minimum(1.0, t / 0.002)
    x += 0.12 * A._filtro(rng.standard_normal(n), "high", 2500) * np.exp(-t / 0.0012)
    cola = int(0.03 * SR)
    x[-cola:] *= np.linspace(1, 0, cola)
    return x / max(np.abs(x).max(), 1e-12)


def apoyar(tamano: str, t: float = 0.0, x: float = 0.0, semilla: int = SEMILLA) -> FO.Sonido:
    """El sonido de una cosa que se apoya en el instante `t`, en el lugar `x` del cuadro, ya a su nivel."""
    s = TAMANOS[tamano]
    rng = np.random.default_rng([semilla, list(TAMANOS).index(tamano)])
    return FO.Sonido(t, madera(rng, s) * A.db(s.nivel), x, SALA, "foley", f"apoyo-{tamano}")


# --------------------------------------------------------------------------
# Cuándo toca cada cosa
# --------------------------------------------------------------------------
TOCA = 0.3               # d: toca cuando le falta esto por bajar (llega frenando: lo último no se ve)


@dataclass(frozen=True)
class Llegada:
    """Una cosa que se apoya en la escena: su nombre, su tamaño, el cuadro de la escena en que toca y
    dónde está en él."""
    nombre: str
    tamano: str
    cuadro: int
    en: tuple


def _tamano(o) -> str | None:
    if o.tipo == "taza":
        return "taza"
    if o.tipo == "olla":
        return "grande" if o.datos["r"] >= GRANDE else "mediana"
    return None


def _soporte(o, lugar, movimientos: dict):
    """Lo que sube o baja, en cada cuadro, aquello en que se apoya: la tabla de la repisa, que baja con
    cada carga. 0 si no se mueve."""
    x, y, z = o.datos["en"]
    for t in lugar.objetos:
        if t.tipo != "tabla" or t.nombre not in movimientos:
            continue
        cx, cy, cz = t.datos["centro"]
        if abs(x - cx) <= t.datos["largo"] / 2 and abs(y - cy) <= t.datos["ancho"] / 2 and z >= cz:
            return np.asarray(movimientos[t.nombre], float)[:, 2, 3]
    return 0.0


def llegadas(ap: dict, lugar) -> list[Llegada]:
    """En qué cuadro toca cada olla y cada taza la madera en que se apoya, en orden: el primero desde el
    que ya no está a más de TOCA de ella. Se mide contra su soporte, que también se mueve, y desde el
    final, porque antes de bajar una cosa puede haber esperado más abajo."""
    mov = ap.get("movimientos") or {}
    out = []
    for o in lugar.objetos:
        tam = _tamano(o)
        if tam is None or o.nombre not in mov:
            continue
        M = np.asarray(mov[o.nombre], float)
        p = M[:, :3, :3] @ np.asarray(o.datos["en"], float) + M[:, :3, 3]
        z = p[:, 2] - _soporte(o, lugar, mov)
        arriba = np.flatnonzero(z > z[-1] + TOCA)
        if len(arriba) and arriba[-1] + 1 < len(z):
            k = int(arriba[-1]) + 1
            out.append(Llegada(o.nombre, tam, k, tuple(p[k].tolist())))
    return sorted(out, key=lambda a: (a.cuadro, a.nombre))


def sonidos(cuadros, fps: float, plano, ap: dict, lugar) -> list[FO.Sonido]:
    """Lo que se apoya en un plano de «En la práctica», con el tiempo desde su comienzo: cada cosa suena
    en el primer cuadro del video en que se ve que ya toca, y donde se ve. Solo en lo que va a velocidad
    real, y no en un plano pendiente, que muestra otra cosa."""
    from .montaje import _proyectar
    if plano.pendiente:
        return []
    ks = [getattr(c, "practica", None) for c in cuadros]
    out = []
    for i, a in enumerate(llegadas(ap, lugar)):
        for desde, hasta in plano.real or []:
            j = next((j for j in range(max(desde, 1), hasta) if ks[j] is not None and ks[j - 1] is not None
                      and ks[j - 1] < a.cuadro <= ks[j]), None)
            if j is not None:
                x, _ = _proyectar(cuadros[j].camara, a.en, (2, 2))
                out.append(apoyar(a.tamano, (j - plano.desde) / fps, float(np.clip(x - 1.0, -1.0, 1.0)), SEMILLA + i))
    return out
