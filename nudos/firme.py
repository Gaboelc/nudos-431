"""El firme de «En la práctica» del as de guía, en una sola curva (Gabriel, 30 nov: «La A»).

Mientras se ata el nudo, el motor mueve 260 d de cuerda: lo que cuelga va de la mano que sostiene el firme (el borde
del apoyo, a 33 d del nudo) al nodo 0, quieto en el aire, y hace una bolsa; de ahí al árbol B, la cumbrera se dibuja
aparte (`utileria.Cumbrera`). Con la cámara abierta se veía un zigzag con dos esquinas. Aquí, al leer la pieza guardada
(`video.practica`), todo ese firme se pone como cuelga una cuerda: en una sola curva floja, de la mano al árbol B, con
la cuerda que hay. Al tensar, esa misma curva sube hasta quedar recta.

- Sale de la mano con la dirección que la cuerda trae ahí (si saliera a nivel, haría una S), dobla con RADIO y sigue en
  una catenaria hasta el centro del tensor, que la utilería gira para seguirla.
- De la mano hacia el nudo no cambia nada. Los nodos que cuelgan van a la distancia de la mano que tienen en el motor:
  la cuerda mide lo mismo y la trenza no se corre por el nudo.
- Dónde está la mano, cuánto baja ahí la cuerda y cuánta hay, van alisados en el tiempo: de esos números cuelga la
  curva entera, y un salto de 1° en la mano es un brinco en todo el firme.
- En los últimos FIN cuadros pasa a ser la del motor, que ya es casi una recta.

La pieza guardada no cambia, y este archivo no está en ninguna huella: los cuadros que cambia llevan VERSION en su
clave de render (`marcar`), y los demás se toman de lo guardado. El foley sigue oyendo la cuerda del motor
(`planos.cuerda_de`).
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter1d

from .practica import APOYO, ARBOL_A, TRONCO_Y
from .utileria import comba_cumbrera

VERSION = 1              # la de la curva: si cambia, sube (lo vigila tests/test_firme.py)
MARCA = 0.001            # d por versión: lo que se corre el punto que mira la cámara, a lo largo de su línea

BORDE = ARBOL_A[0] + TRONCO_Y + APOYO[3]   # x de la mano
RADIO = 30.0             # d: con lo que dobla al salir de la mano (la cuerda de verdad dobla con unos 7)
EMPALME = 3.0            # d: en ellos se va lo que la mano alisada difiere de la de su cuadro
AL_LADO = 2              # nodos a cada lado de la mano: entre ellos se mide cuánto baja la cuerda
ALISA = 5.0              # cuadros del motor (la desviación del filtro)
FIN = 48                 # cuadros
COMBA = 512 / 210        # la comba de la cumbrera (`utileria.tramo_quieto`) le suma a su largo COMBA·comba²/claro


def _suave(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def _alisar(v):
    return gaussian_filter1d(v, ALISA, axis=0, mode="nearest")


def _flojo(r):
    """Lo floja que está una cuerda que mide r veces la recta entre sus puntas: la x de senh(x)/x = r."""
    r = np.maximum(r, 1.0 + 1e-12)
    x = np.sqrt(6.0 * (r - 1.0))             # la de la parábola, que siempre se pasa: de ahí, Newton baja
    for _ in range(8):
        x = x - (np.sinh(x) - r * x) / (np.cosh(x) - r)
    return x


class _Curvas:
    """La curva de cada cuadro, de la mano a B: sale bajando `baja` (radianes), dobla en un arco de RADIO hasta la
    dirección de la catenaria que le sigue, y en total mide `largo`. Va en el plano vertical de los dos puntos."""

    def __init__(self, mano, baja, B, largo):
        self.mano, self.baja, self.largo = mano, baja, largo
        d = B - mano
        self.lejos, self.sube = np.linalg.norm(d[:, :2], axis=1), d[:, 2]
        self.rumbo = d[:, :2] / self.lejos[:, None]
        # Hasta dónde dobla el arco: se busca por mitades dónde la catenaria sale como termina él.
        lo, hi = np.full(len(mano), -0.7), np.full(len(mano), 1.5)
        for _ in range(50):
            self._catenaria((lo + hi) / 2)
            mas = -np.sinh(self.u0) > np.tan(self.dobla)
            lo, hi = np.where(mas, self.dobla, lo), np.where(mas, hi, self.dobla)
        self._catenaria((lo + hi) / 2)

    def _catenaria(self, dobla):
        """La catenaria que sigue a un arco que dobla hasta bajar `dobla`: su parámetro (`c`) y dónde empieza (`u0`)."""
        self.dobla, self.R = dobla, np.where(dobla >= self.baja, RADIO, -RADIO)
        self.arco = self.R * (dobla - self.baja)
        h = self.lejos - self.R * (np.sin(dobla) - np.sin(self.baja))
        v = self.sube + self.R * (np.cos(self.baja) - np.cos(dobla))
        x = _flojo(np.sqrt(np.maximum((self.largo - self.arco) ** 2 - v ** 2, h ** 2)) / h)
        self.c = h / (2 * x)
        self.u0 = np.arcsinh(v / (2 * self.c * np.sinh(x))) - x

    def en(self, k: int, s) -> np.ndarray:
        """Los puntos a s d de la mano, a lo largo de la curva del cuadro k."""
        R, c, u0, baja = self.R[k], self.c[k], self.u0[k], self.baja[k]
        a = baja + np.minimum(s, self.arco[k]) / R
        u = np.arcsinh(np.sinh(u0) + np.maximum(s - self.arco[k], 0.0) / c)
        x = R * (np.sin(a) - np.sin(baja)) + c * (u - u0)
        z = R * (np.cos(a) - np.cos(baja)) + c * (np.cosh(u) - np.cosh(u0))
        return self.mano[k] + np.column_stack([x[:, None] * self.rumbo[k], z])


def en_una_curva(ap: dict) -> dict:
    """La pieza, con el firme en una sola curva en todos los cuadros en que el motor todavía no mueve la cumbrera: los
    nodos que cuelgan de la mano (`X`) y la cumbrera que les sigue hasta el árbol B (`cuerdas`). En `cuelga` quedan,
    por cuadro, esos nodos como los movió el motor (`del_motor`). Una pieza sin cumbrera sale como entró."""
    c = (ap.get("cuerdas") or {}).get("cumbrera")
    if c is None:
        return ap
    n, N = int(c["desde"]), np.asarray(c["pos"][0], float)
    X, B, i = np.asarray(ap["X"][:n], float), N[-1], np.arange(n)
    S = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2), axis=1)], axis=1)
    e = np.argmax(X[:, :, 0] <= BORDE, axis=1)           # el primer nodo que ya pasó por la mano
    a, b = X[i, e - 1, 0], X[i, e, 0]
    q = e - 1 + (a - BORDE) / (a - b)                    # por dónde va la mano, en nodos con decimales

    def en_nodo(V, q):
        j = np.floor(q).astype(int)
        return (V[i, j].T * (1 - (q - j)) + V[i, j + 1].T * (q - j)).T

    mano, cuelga = en_nodo(X, q), en_nodo(S, q)
    d = en_nodo(X, q - AL_LADO) - en_nodo(X, q + AL_LADO)
    baja = _alisar(np.arctan2(-d[:, 2], np.linalg.norm(d[:, :2], axis=1)))
    claro = np.linalg.norm(B - X[:, 0], axis=1)
    largo = _alisar(cuelga + claro + COMBA * np.array([comba_cumbrera(ap, k) for k in range(n)]) ** 2 / claro)
    quieta = _alisar(mano)
    recta = np.linalg.norm(B - quieta, axis=1)
    flojo = _alisar(_flojo(largo / recta))               # cerca de la recta, un poco de cuerda es mucha comba
    curvas = _Curvas(quieta, baja, B, recta * np.sinh(flojo) / flojo)
    r = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(N, axis=0), axis=1))])
    r = r / r[-1]                                        # dónde va cada punto de la cumbrera, de 0 a 1
    cuerda, cumbrera, antes = [], [], []
    for k in range(n):
        s = cuelga[k] - S[k, :e[k]]
        x = X[k].copy()
        x[:e[k]] = curvas.en(k, s) + (1 - _suave(s / EMPALME))[:, None] * (mano[k] - quieta[k])
        p = curvas.en(k, s[0] + r * (curvas.largo[k] - s[0]))
        t = _suave((k - (n - 1 - FIN)) / FIN)
        x[:e[k]] += t * (X[k, :e[k]] - x[:e[k]])
        p += t * (N - p)
        p += (x[0] - p[0]) * ((1 - r) ** 6)[:, None]     # empieza justo donde termina la cuerda
        p[-1] = B
        cuerda.append(x)
        cumbrera.append(p)
        antes.append(X[k, :e[k]].astype(np.float32))     # como se guarda: la pieza va entera a cada proceso
    pos = np.concatenate([np.asarray(cumbrera, c["pos"].dtype), c["pos"]])
    return {**ap, "X": cuerda + list(ap["X"][n:]), "cuelga": antes,
            "cuerdas": {**ap["cuerdas"], "cumbrera": {**c, "desde": 0, "pos": pos}}}


def _cambia(ap: dict, k: int) -> bool:
    return k < len(ap.get("cuelga", ()))


def del_motor(ap: dict, k: int) -> np.ndarray:
    """La cuerda de un cuadro de la escena como la movió el motor, sin la curva."""
    x = np.asarray(ap["X"][k], float)
    return np.vstack([ap["cuelga"][k], x[len(ap["cuelga"][k]):]]) if _cambia(ap, k) else x


def marcar(ap: dict, k: int, camara: dict) -> dict:
    """La cámara de un cuadro de la escena, con la marca de la curva si la curva lo cambia. La clave de render de los
    cuadros de «En la práctica» (`armado._clave_practica`) sale de la huella de la pieza, del cuadro y de su cámara:
    correr el punto que mira a lo largo de su línea deja la misma imagen y da otra clave, y así se dibujan otra vez esos
    cuadros y ninguno más."""
    if not _cambia(ap, k):
        return camara
    mira = np.asarray(camara["target"], float)
    d = mira - np.asarray(camara["pos"], float)
    return {**camara, "target": mira + MARCA * VERSION * d / np.linalg.norm(d)}
