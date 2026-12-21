"""La pieza 0 de las escenas de los 33: el atado en su lugar.

La escena no vuelve a atar el nudo en el mundo: toma los cuadros del atado del video (los pasos y el apretado, como
los da `video.atar`), que ya pasaron por el motor, y los pone en el lugar con una matriz, un giro y un traslado, nunca
un espejo, como pone `nudos/lugares.py` la copia quieta del nudo apretado. Así la escena termina en la copia que ya
se aprobó en su lugar, y un arreglo del atado llega solo a la escena, por su huella.

El nudo se ata en la ficha sobre la mesa; en el lugar, la mesa no está. Lo que en la ficha va acostado (el firme, la
cola que lleva la mano) queda en el plano de la mesa girado con el nudo, como si lo sostuviera una mano. Del firme
solo se ve lo que está a menos de `ENTRA` del centro del nudo terminado: lo de más allá lo pone la escena, que lo lleva
hasta su ancla (`cortes`).

Unidades: diámetros (8 mm) y cuadros de 60 por segundo.
"""
from __future__ import annotations

import math

import numpy as np

FPS = 60
PASO_1 = 0.3            # s: el paso 1, quieto, antes de que empiece a atarse
ENTRA = 5.0             # d: del centro del nudo terminado a donde empieza su firme (`lugares.PERIMETRO_ENTRA`)
SUELO = 0.5             # d: el eje de una cuerda acostada en la tierra


def seguidos(tramos, n_pasos: int, h: float, quieto: float = PASO_1) -> tuple[list, dict, list]:
    """Los tramos del atado uno detrás de otro (`practica.seguidos`), con el paso 1 quieto `quieto` s al principio:
    sus cuadros (en el marco de la ficha), las fases («paso 1» a «paso N» y «apretar») y las fallas."""
    from ..practica import seguidos as en_fila
    X, visible, fases, fallas = en_fila(tramos, n_pasos, h)
    if visible is not None:
        raise ValueError("las escenas de los 33 todavía no saben de una plantilla con la cuerda en la mano")
    n0 = int(round(quieto * FPS))
    X = [X[0]] * n0 + X
    fases = {"paso 1": (0, n0), **{k: (a + n0, b + n0) for k, (a, b) in fases.items()}}
    return X, fases, fallas


def en_el_mundo(M, X) -> np.ndarray:
    """Los puntos X (del marco de la ficha) en el mundo, con la matriz M (4 × 4)."""
    M = np.asarray(M, float)
    return np.asarray(X, float) @ M[:3, :3].T + M[:3, 3]


CAE_DESDE = 6.0         # d: la cuerda a más de esto del centro del nudo empieza a caer
CAE_ANCHO = 14.0        # d: y cae entera a esto más allá
CAE_PESO = 0.85         # lo más que cae: la parte del giro de cada tramo hacia abajo


def _hacia_abajo(u, w: float) -> np.ndarray:
    """La dirección u girada la parte w de su ángulo con la vertical hacia abajo (de una esfera, por el camino corto)."""
    a = np.array([0.0, 0.0, -1.0])
    c = float(np.clip(u @ a, -1.0, 1.0))
    th = math.acos(c)
    if th < 1e-9 or w <= 0.0:
        return u
    if math.pi - th < 1e-3:              # derecho hacia arriba: cae hacia un lado cualquiera
        lado = np.cross(u, [1.0, 0.0, 0.0])
        lado = lado if np.linalg.norm(lado) > 1e-6 else np.cross(u, [0.0, 1.0, 0.0])
        u = math.cos(1e-3) * u + math.sin(1e-3) * lado / np.linalg.norm(lado)
        th = math.acos(float(np.clip(u @ a, -1.0, 1.0)))
    return (math.sin((1 - w) * th) * u + math.sin(w * th) * a) / math.sin(th)


def caer(W, centro, desde: float = CAE_DESDE, ancho: float = CAE_ANCHO, peso: float = CAE_PESO) -> np.ndarray:
    """La cuerda W de un nudo (en el mundo) con sus dos puntas cayendo: cada tramo de cuerda que está a más de
    `desde` del centro del nudo gira hacia abajo, más mientras más lejos, como cuelga una cuerda que nadie sostiene
    tensa. El nudo no cambia, y cada tramo conserva su largo. Como el giro depende de dónde está cada nodo y no de su
    número, una cuerda que se mueve sin brincos sigue sin brincos. Lo que llegaría bajo la tierra queda en ella.

    En la ficha, lo que está lejos del nudo va acostado en la mesa; en el lugar, la mesa no está y su plano puede quedar
    parado junto a la estaca: así, la cola ya no se queda en el aire."""
    W = np.asarray(W, float)
    r = np.linalg.norm(W - np.asarray(centro, float), axis=1)
    s = suave((r - desde) / ancho)
    # Un tramo cae solo si toda la cuerda de ahí a la punta está lejos del nudo: lo que entra al nudo después (la
    # punta que se enhebra) no se mueve. Con el mínimo de lo que sigue, el peso cambia sin saltos.
    hacia_chicote = peso * np.minimum.accumulate(s[::-1])[::-1]
    hacia_firme = peso * np.minimum.accumulate(s)
    out = W.copy()
    for w, orden in ((hacia_chicote, range(1, len(W))), (hacia_firme, range(len(W) - 2, -1, -1))):
        Y = out.copy()
        paso = 1 if orden.step > 0 else -1
        for j in orden:
            d = Y[j] - Y[j - paso]
            L = float(np.linalg.norm(d))
            if L > 0 and w[j] > 0:
                out[j] = out[j - paso] + L * _hacia_abajo(d / L, float(w[j]))
            else:
                out[j] = out[j - paso] + d
    out[:, 2] = np.maximum(out[:, 2], SUELO)
    return out


def matriz(R, t) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = t
    return M


def cortes(X, radio: float = ENTRA) -> tuple[int, int]:
    """Dónde empieza y dónde termina la copia del nudo terminado X: el primer y el último nodo a menos de `radio`
    del centro del nudo (`lugares.nucleo`), como recorta `lugares.recortar`."""
    from ..lugares import nucleo
    X = np.asarray(X, float)
    i = np.flatnonzero(np.linalg.norm(X - nucleo(X), axis=1) < radio)
    if not len(i):
        raise ValueError("el nudo terminado no tiene cuerda cerca de su centro")
    return int(i[0]), int(i[-1])


def salida(X, i: int, hacia: int, nodos: int = 6) -> np.ndarray:
    """La dirección con que la cuerda X sale del nudo en el nodo i, hacia afuera (`hacia` = −1 por el firme, +1 por
    el chicote), medida en `nodos` nodos."""
    X = np.asarray(X, float)
    j = min(max(i + hacia * nodos, 0), len(X) - 1)
    v = X[j] - X[i] if j != i else X[i] - X[min(max(i - hacia * nodos, 0), len(X) - 1)]
    return v / np.linalg.norm(v)


# --------------------------------------------------------------------------
# Las cuerdas que pone la escena: de un nudo a su ancla o a otro nudo
# --------------------------------------------------------------------------
def largo(P) -> float:
    return float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())


def remuestrear(P, h: float, n: int | None = None) -> np.ndarray:
    """La curva P con sus puntos cada h a lo largo de ella, desde su principio. Con `n`, exactamente n puntos: los que
    no caben en la curva van como NaN al final (la cuerda que todavía está en la mano)."""
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = int(math.floor(s[-1] / h + 1e-6)) + 1
    q = np.arange(m) * h
    Q = np.column_stack([np.interp(q, s, P[:, k]) for k in range(3)])
    if n is None:
        return Q
    out = np.full((n, 3), np.nan)
    out[:min(n, m)] = Q[:n]
    return out


def repartir(P, h: float, n: int) -> np.ndarray:
    """La curva P en puntos repartidos a lo largo de ella, de punta a punta, a h o un poco menos uno de otro, en n
    puntos: los que sobran van como NaN al final (la cuerda que todavía está en la mano o dentro del nudo)."""
    P = np.asarray(P, float)
    m = int(math.ceil(largo(P) / h - 1e-9)) + 1
    if m > n:
        raise ValueError(f"la curva pide {m} puntos y la cuerda tiene {n}")
    return remuestrear(P, largo(P) / (m - 1), n) if m > 1 else np.vstack([P[:1], np.full((n - 1, 3), np.nan)])


def curva(p0, t0, p3, t3, comba: float = 0.0, mano: float | None = None, n: int = 400) -> np.ndarray:
    """De p0, saliendo con la dirección t0, a p3, llegando con la dirección t3, con `comba` d hacia abajo en el medio,
    sin bajar de la tierra: lo que llegaría más abajo queda acostado en ella. Como `lugares._tramo`, pero la comba
    va repartida por el largo de la curva y no por su parámetro: con asas cortas (`mano`), el parámetro corre despacio
    en las puntas, y la cuerda caía casi a plomo al salir del nudo."""
    from ..lugares import _tramo
    P = _tramo(p0, t0, p3, t3, 0.0, n, mano=mano)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = s / s[-1]
    P[:, 2] = np.maximum(P[:, 2] - 4 * comba * u * (1 - u), SUELO)
    return P


def suave(x):
    x = np.clip(np.asarray(x, float), 0.0, 1.0)
    return x * x * (3 - 2 * x)
