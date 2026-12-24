"""«En la práctica» del simple: el tope en el ojal del toldo (`ojal-del-toldo`).

La cuerda de la esquina del poste sube del poste, pasa por el ojal de esa esquina de abajo arriba y sigue sobre la lona;
en su punta va el simple. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos y el apretado,** sobre la lona: el atado del video acostado en ella (la mesa de la ficha es la lona),
   con el firme recto hacia el ojal, a `LIBRE` d de él. La cuerda de abajo cuelga floja.
2. **Correr** (`VEL`): la mano jala desde el poste, donde la cuerda todavía no está atada (Gabriel, 23 dic: «Sí, cámbialo»); corre
   por el ojal hasta que el nudo topa con el aro (`Corre`), y la esquina del toldo queda tensa. Lo que sobra cuelga de la mano.
3. **Atar al poste** (`nudo_del_poste`): con la cuerda ya tensa y las dos vueltas puestas, los dos cotes, y se aprietan.
4. **Viento:** las ráfagas mueven la lona; el nudo sigue trabado contra el ojal.

El toldo (dónde está el ojal, su normal, la lona y la cuerda de abajo en cada cuadro) viene de afuera (`Toldo`): el del
as de guía (`toldo_del_piloto`), o uno quieto. La escena no lo mueve: solo lo sigue. Para que el dibujo lo mueva con ella
(Gabriel, 21 dic), la pieza lleva la lona y las demás cuerdas del as de guía en los mismos cuadros (`comedor.ConToldo`).

La pieza: la cuerda del nudo, desde un poco antes de donde el firme entra en él, en `X`; y el firme, de ahí al ojal, por
él, y hasta el poste, donde se ata con una media llave y dos cotes (Gabriel, 21 dic: las cuerdas de las escenas terminan
en un nudo), en `cuerdas["firme"]`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from . import comedor as Co
from . import puesto as P

ESCENA = "ojal-del-toldo"
LIBRE = 10.0            # d: el firme sobre la lona, del nudo al ojal, mientras se ata
VEL = 10.0              # d/s: lo que corre la cuerda por el ojal
DOBLA = 1.0             # d: el radio con que la cuerda se dobla para pasar por el ojal
ENCIMA = 0.5            # d: el eje de la cuerda sobre la lona (la mesa de la ficha)
SOBRE_EL_ARO = 0.35     # d: lo que sube la cuerda al pasar sobre el aro del ojal, y el nudo trabado, apoyado en él
TENSANDO = 20           # cuadros: en los que la cuerda de abajo, floja, pasa a la forma con que el toldo empieza a jalarla
SUBE_EN = 4.0           # d: el firme sube al aro en esto, antes de entrar al ojal
ANTES = 0.4             # d: X empieza esto antes de donde el firme entra en el nudo
TOCA = 1.15             # d: dos tramos de la cuerda a menos de esto, de eje a eje, se tocan
TOPA = (1.5, 4.0)       # d: del nudo a la entrada del ojal, desde donde el firme entra en una sola curva (a la primera
                        # distancia, del todo; más allá de la segunda, sale derecho por la lona y dobla en el ojal)
GIRA = 0.4              # la parte de lo que corre en que el nudo empieza a girar para quedar de frente al ojal
RECTA = 5.0             # °: el firme de la ficha va derecho mientras no se aparta más que esto de su dirección
BAJA = 8.0              # d: de la cuerda del motor, la escena cambia esto, junto al ojal, por la que sale de él (con
                        # 4 d, la vuelta de 70° bajo el ojal quedaba de radio 0,45: un quiebre de 26°)
POSTE_ATADO = "media-llave-y-dos-cotes"     # el atado de la ficha, en su poste de 2,5 d: se abre al grueso del del toldo
FIRME_POSTE = 18.5      # d: de la cara del poste a la mano que jala, donde empieza la cuerda del nudo (`puntas.FIRME`)
MANO_R, SUELO_R = 2.0, 4.0  # d: con lo que dobla la cuerda que cuelga de la mano, y al llegar a la tierra
ANTES_POSTE, DESPUES_POSTE = 4.0, 2.0   # d: lo que se redondea antes y después de donde la cuerda llega al poste


@dataclass
class Toldo:
    """El toldo en cada cuadro de su escena: el ojal (`c`, su centro, y `n`, su normal hacia arriba), la lona (sus
    vértices) y la cuerda del ojal al poste que da el motor (None si todavía no la mueve). `ancla`, donde la cuerda
    llega a la mano y después a su nudo del poste, y `fin`, ese nudo, desde el ancla. Con `ata`, los cuadros de ese nudo
    mientras se ata, desde el cuadro `desde` de la escena; se aprieta desde el `cierra` de ellos. `tela` y `otras`, lo que solo
    lleva el dibujo: la lona del motor (`comedor.lona`) y las demás cuerdas del toldo."""
    c: list
    n: list
    lona: list
    abajo: list
    ancla: np.ndarray
    fin: np.ndarray
    ata: list | None = None
    desde: int = 0
    cierra: int = 0
    tela: dict = field(default_factory=dict)
    otras: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.c)


def _unitario(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / max(float(np.linalg.norm(v)), 1e-12)


def hacia(c, n, ancla) -> np.ndarray:
    """La dirección en la lona del ojal hacia el poste: por ella llega el firme al ojal, desde el nudo."""
    d = np.asarray(ancla, float) - c
    return _unitario(d - (d @ n) * n)


def marco(c, n, u) -> np.ndarray:
    """La matriz de la lona junto al ojal: el origen donde el firme empieza a doblarse para entrar (`entrada`, con el
    eje de la cuerda en z = 0), +y hacia el ojal y +z hacia afuera de la lona. Los ejes son los de la ficha: la mesa
    en la lona y su firme (+y) hacia el ojal."""
    return P.matriz(np.column_stack([np.cross(u, n), u, n]), entrada(c, n, u))


def cuerpo(X, h: float) -> tuple[int, int]:
    """El primer y el último nodo donde la cuerda X se toca a sí misma: el nudo, sin su firme ni su chicote."""
    X = np.asarray(X, float)
    k = np.arange(len(X))
    lejos = np.abs(k[:, None] - k) > 2.4 / h
    toca = np.flatnonzero(((np.linalg.norm(X[:, None] - X[None], axis=-1) < TOCA) & lejos).any(axis=1))
    return int(toca[0]), int(toca[-1])


def hueco(N) -> float:
    """Lo que hay entre el nudo, con sus nodos N en el `marco` del ojal, y el aro (el toro de `utileria.ojal`): 0 es
    que lo toca."""
    from ..utileria import OJAL_R, OJAL_TUBO
    N = np.asarray(N, float)
    r = np.hypot(N[:, 0], N[:, 1] - DOBLA)
    return float(np.hypot(r - OJAL_R, N[:, 2] + ENCIMA).min()) - OJAL_TUBO - 0.5


class Corre:
    """El nudo apretado Xf (en la ficha) mientras la cuerda corre por el ojal: en el `marco` del ojal, sus nodos desde
    `jr`, donde el firme deja de ir derecho. En la ficha, el firme llega al nudo con una curva suave de varios
    diámetros: esa curva también pasa por el ojal, el nudo gira en la lona para quedar de frente a él, y corre hasta
    que su cuerpo toca el aro. `j1`, donde el firme entra en el nudo; `corre`, lo que corre la cuerda."""

    def __init__(self, Xf, h: float):
        self.X, self.h = np.asarray(Xf, float), h
        self.k0, self.k1 = cuerpo(self.X, h)
        self.j1 = self.k0 - int(round(ANTES / h))
        self.jr = min(recto_hasta(self.X), self.j1 - 1)
        d = self.X[self.j1 + 1] - self.X[self.j1 - 1]
        self.giro = math.atan2(-d[0], -d[1])                 # lo que gira para que el firme llegue derecho
        self.corrida = np.array([self.X[self.jr][0], self.X[self.jr][1] + LIBRE, ENCIMA])
        self.p0 = self.X[self.j1] - self.corrida
        # Hasta dónde: el nudo ya girado y apoyado en el aro, lo más cerca del ojal que lo deja el aro, sin que el firme
        # pase de donde se dobla para entrar.
        a, b = 0.0, 8.0
        for _ in range(40):
            m = 0.5 * (a + b)
            a, b = (m, b) if hueco(self._puesto(1.0, m)[self.k0 - self.jr:self.k1 - self.jr + 1]) < 0.0 else (a, m)
        self.queda = b
        self.corre = LIBRE + (self.j1 - self.jr) * h - b

    def _puesto(self, w: float, antes: float) -> np.ndarray:
        """Los nodos desde `jr`, con el nudo girado la parte w y `j1` a `antes` d de la entrada del ojal."""
        c, s = math.cos(w * self.giro), math.sin(w * self.giro)
        Q = self.X[self.jr:] - self.X[self.j1]
        Q = np.column_stack([c * Q[:, 0] + s * Q[:, 1], -s * Q[:, 0] + c * Q[:, 1], Q[:, 2]])
        return Q + [(1 - w) * self.p0[0], -antes, self.p0[2] + w * SOBRE_EL_ARO]

    def en(self, g: float) -> tuple[np.ndarray, np.ndarray]:
        """A la parte g de lo que corre: el nudo desde `j1`, y el firme, de `j1` a la entrada del ojal."""
        w = float(P.suave((g - GIRA) / (1.0 - GIRA)))
        Q = self._puesto(w, (1 - g) * -self.p0[1] + g * self.queda)
        i = self.j1 - self.jr
        Y, llega = Q[i:], np.vstack([Q[i::-1], [[0.0, 0.0, 0.0]]])
        t = Q[i - 1] - Q[i]
        # `P.curva` no deja bajar de la tierra (z = 0), y aquí z = 0 es la lona: se calcula lejos de ella.
        lejos = np.array([0.0, 0.0, 100.0])
        C = P.curva(Q[i] + lejos, t / np.linalg.norm(t), lejos, np.array([0.0, 1.0, 0.0]), n=60) - lejos
        n = 40
        v = float(P.suave(g / GIRA))
        A, B = (np.array([np.interp(np.linspace(0, 1, n), *_por_largo(L, k)) for k in range(3)]).T for L in (llega, C))
        return Y, (1 - v) * A + v * B


def _por_largo(L, k: int) -> tuple[np.ndarray, np.ndarray]:
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    return s / max(s[-1], 1e-9), L[:, k]


def entrada(c, n, u) -> np.ndarray:
    """Donde el firme, sobre la lona, empieza a doblarse para pasar por el ojal."""
    return c - DOBLA * u + ENCIMA * n


def por_el_ojal(c, n, u, alza: float = 0.0, puntos: int = 12) -> np.ndarray:
    """El cuarto de vuelta con que el firme pasa por el ojal: de la entrada, yendo hacia u, a abajo del ojal, yendo
    hacia −n."""
    O = c - DOBLA * u + (ENCIMA + alza - DOBLA) * n
    a = np.linspace(0.0, math.pi / 2, puntos)[:, None]
    return O + DOBLA * (np.cos(a) * n + np.sin(a) * u)


def en_la_mano(ancla, llega, largo: float, lado) -> np.ndarray:
    """La cuerda que cuelga de la mano que jala, en `ancla`, a la que llega con la dirección `llega`: cae derecho y lo que no
    cabe se acuesta en la tierra, hacia `lado`. Mide `largo`."""
    Z = np.array([0.0, 0.0, 1.0])
    a, p, _ = P.arco(ancla, llega, -Z, MANO_R, lado)
    baja = np.array([p, [p[0], p[1], ENCIMA + SUELO_R]])
    b, q, _ = P.arco(baja[1], -Z, lado, SUELO_R, lado)
    C = P.unir(a, baja, b, np.array([q, q + max(largo, 1.0) * np.asarray(lado, float)]))
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    i = int(np.searchsorted(s, largo))
    u = (largo - s[i - 1]) / (s[i] - s[i - 1])
    return np.vstack([C[:i], C[i - 1] + u * (C[i] - C[i - 1])])


def en_otro_poste(X, r0: float, r1: float) -> np.ndarray:
    """La cuerda X de un nudo en el poste de la ficha, de radio r0 y acostado a lo largo de x sobre la mesa, abierta a un poste de
    radio r1 con el mismo eje: cada punto se aleja de él lo que crece el poste."""
    X = np.asarray(X, float)
    d = X - [0.0, 0.0, r0 + 1.0]
    d[:, 0] = 0.0
    return X + (r1 - r0) * d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)


def nudo_del_poste(Xs: list, fases: dict, r0: float, eje, r: float, z: float, meta) -> tuple[list, int]:
    """La media llave y dos cotes con el poste ya rodeado (del paso 4 en adelante) en el poste del toldo, con el firme a la altura
    z hacia `meta`: los cuadros de su cuerda, de la mano al chicote, y en cuál de ellos se empieza a apretar. El firme ya está
    tenso y no se mueve (`arbol.firme_quieto`)."""
    from .arbol import firme_quieto
    from .puntas import INCLINA_R, SOBRE_LA_CARA, hacia as hacia_el
    from .redondo import _hasta, doblado
    Z = np.array([0.0, 0.0, 1.0])
    d = hacia_el(eje, r, meta)
    R = np.column_stack([Z, -d, np.cross(Z, -d)])
    o = np.array([float(eje[0]), float(eje[1]), z])
    M = P.matriz(R, o - R @ np.array([0.0, 0.0, r0 + 1.0]))
    a = fases["paso 4"][0]
    v = Z if float(np.asarray(meta, float)[2]) >= z else -Z
    desde = r + SOBRE_LA_CARA
    quietos = firme_quieto(Xs, fases)[a:]
    W = [P.en_el_mundo(M, en_otro_poste(X, r0, r)) for X in quietos]
    ang = _hasta(W[0], 0, meta, o, d, v, desde, INCLINA_R)
    ancla, out = None, []
    for Y in W:
        Y = doblado(Y, o, d, v, desde, INCLINA_R, ang)
        i = int(np.argmax((Y - o) @ d < r + FIRME_POSTE))          # el primer nodo del firme más acá de la mano
        Y = Y[i:]
        ancla = Y[0] if ancla is None else ancla
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]
        out.append(Y + P.suave(1.0 - s / (FIRME_POSTE / 2))[:, None] * (ancla - Y[0]))
    return out, fases["apretar"][0] - a


def recto_hasta(X, giro: float = RECTA) -> int:
    """El primer nodo de la cuerda X (en la ficha) donde el firme deja de ir derecho: donde la cuerda se aparta más de
    `giro` grados de la dirección con que llega desde su punta. Ahí entra en el nudo."""
    X = np.asarray(X, float)
    D = np.diff(X, axis=0)
    D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-12)
    ang = np.degrees(np.arccos(np.clip(D @ D[0], -1.0, 1.0)))
    return int(np.argmax(ang > giro))


def sobre_la_lona(W, lona, c, n, desde=None, radio: float = 40.0) -> np.ndarray:
    """Los puntos W (puestos sobre el plano del ojal) corridos a lo largo de n lo que la lona se aparta de ese plano
    debajo de ellos: una superficie suave (de segundo grado, por mínimos cuadrados) por los vértices de la lona a menos
    de `radio` del ojal. Con la malla de la lona, de 8,5 d, un promedio de los vértices cercanos le hacía quiebres. Con
    `desde`, lo que se aparta más que en ese punto: ahí la cuerda sigue en el firme, que entra al ojal."""
    L = np.asarray(lona, float)
    W = np.asarray(W, float)
    a = _unitario(np.cross(n, [1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.cross(n, [0.0, 1.0, 0.0]))
    b = np.cross(n, a)
    dL = L - c
    x, y, hL = dL @ a, dL @ b, dL @ n
    cerca = np.hypot(x, y) < radio
    if cerca.sum() < 8:
        return W
    x, y, hL = x[cerca], y[cerca], hL[cerca]

    def base(x, y):
        return np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])

    coef = np.linalg.lstsq(base(x, y), hL, rcond=None)[0]
    dW = W - c
    h = base(dW @ a, dW @ b) @ coef
    if desde is not None:
        d0 = np.asarray(desde, float) - c
        h = h - float((base(np.array([d0 @ a]), np.array([d0 @ b])) @ coef)[0])
    return W + h[:, None] * n


def _abajo_tenso(c, n, u, Q, alza: float, h: float) -> np.ndarray:
    """La cuerda de abajo con la del motor (`Q`, del ojal al ancla): sale del ojal hacia abajo y se une a ella a
    `BAJA` d del ojal."""
    D = P.remuestrear(np.asarray(Q, float), h)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    i = int(np.searchsorted(s, BAJA))
    t = _unitario(D[min(i + 2, len(D) - 1)] - D[max(i - 2, 0)])
    B = por_el_ojal(c, n, u, alza)[-1]
    return P.unir(P.curva(B, -n, D[i], t, n=80), D[i:])


def _abajo_flojo(c, n, u, ancla, llega, largo: float, alza: float) -> np.ndarray:
    """La cuerda de abajo floja, del ojal al ancla, con `largo` d: la comba que le da ese largo."""
    B = por_el_ojal(c, n, u, alza)[-1]

    def con(comba):
        return P.curva(B, -n, ancla, llega, comba=comba, n=400)

    if P.largo(con(0.0)) >= largo:
        return con(0.0)
    a, b = 0.0, 1.0
    while P.largo(con(b)) < largo and b < 400.0:
        a, b = b, 2.0 * b
    for _ in range(40):
        m = 0.5 * (a + b)
        a, b = (m, b) if P.largo(con(m)) < largo else (a, m)
    return con(0.5 * (a + b))


def _entre(A, B, g: float, n: int = 400) -> np.ndarray:
    """La cuerda que va de A a B, con g de 0 a 1, en n puntos."""
    def pareja(Q):
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        return np.column_stack([np.interp(np.linspace(0.0, s[-1], n), s, Q[:, j]) for j in range(3)])
    return (1 - g) * pareja(np.asarray(A, float)) + g * pareja(np.asarray(B, float))


def _sube_al_aro(encima, n) -> np.ndarray:
    """El firme sobre la lona, que sube a lo largo de n en sus últimos `SUBE_EN` d para pasar sobre el aro."""
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(encima, axis=0), axis=1))])
    falta = (d[-1] - d) / max(min(SUBE_EN, d[-1]), 1e-9)
    return encima + SOBRE_EL_ARO * (1 - P.suave(falta))[:, None] * n


def _al_topar(encima, arco) -> np.ndarray:
    """El firme del nudo al otro lado de la lona: por la lona (`encima`) y por el ojal (`arco`); y con el nudo ya cerca
    del ojal (`TOPA`), donde no hay por dónde ir derecho, en una sola curva."""
    recto = P.unir(encima, arco) if P.largo(encima) > 0.05 else np.asarray(arco, float)
    falta = float(np.linalg.norm(encima[-1] - encima[0]))
    w = 1.0 - float(P.suave((falta - TOPA[0]) / (TOPA[1] - TOPA[0])))
    if w <= 0.0:
        return recto
    una = P.curva(encima[0], _unitario(encima[1] - encima[0]), arco[-1], _unitario(arco[-1] - arco[-2]), n=60, mano=1.0)
    q = np.linspace(0, 1, 60)
    A, B = (np.array([np.interp(q, *_por_largo(L, k)) for k in range(3)]).T for L in (recto, una))
    return (1 - w) * A + w * B


def _relleno(T, n: int) -> np.ndarray:
    out = np.full((n, 3), np.nan)
    T = np.asarray(T, float)
    out[:len(T)] = T[:n]
    return out


def armar(Xs: list, fases: dict, fallas: list, toldo_de, h: float, aviso=print) -> Co.ConToldo:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas) y el toldo:
    `toldo_de(cuadros_atado, cuadros_correr)` da el `Toldo` de cada cuadro de la escena y desde qué cuadro de ella el
    toldo jala (la cuerda ya tensa). Los nodos, cada h."""
    Xf = np.asarray(Xs[-1], float)
    pasa = Corre(Xf, h)
    n_atado = len(Xs)
    correr = max(2, int(round(pasa.corre / VEL * P.FPS)))
    T, viento = toldo_de(n_atado, correr)
    F = len(T)
    fases = dict(fases)
    fases["correr"] = (n_atado - 1, T.desde - 1 if T.ata else viento)
    if T.ata:
        fases["atar al poste"] = (T.desde, T.desde + T.cierra)
        fases["apretar en el poste"] = (T.desde + T.cierra, viento)
    fases["viento"] = (viento, F - 1)

    # Lo que la cuerda de abajo mide tensa, cuando el nudo topa: con ese largo, más lo que todavía está sobre la lona,
    # cuelga floja mientras corre.
    k_tensa = next((k for k in range(F) if T.abajo[k] is not None), None)
    if k_tensa is None:
        tensa = None
    else:
        c, n = np.asarray(T.c[k_tensa], float), np.asarray(T.n[k_tensa], float)
        tensa = P.largo(_abajo_tenso(c, n, hacia(c, n, T.ancla), T.abajo[k_tensa], SOBRE_EL_ARO, h))
    llega = _unitario(T.fin[1] - T.fin[0]) if len(T.fin) > 1 else None

    X, partes = [], []
    for f in range(F):
        c, n = np.asarray(T.c[f], float), np.asarray(T.n[f], float)
        u = hacia(c, n, T.ancla)
        if f < n_atado:
            g = 0.0
            Q = np.asarray(Xs[f], float) - pasa.corrida
            Y, llega_al_ojal = Q[pasa.j1:], np.vstack([Q[pasa.j1:pasa.jr - 1:-1], [[0.0, 0.0, 0.0]]])
        else:
            g = min(1.0, (f - n_atado + 1) / correr)
            g = g * g * (3 - 2 * g)
            Y, llega_al_ojal = pasa.en(g)
        s, alza = g * pasa.corre, SOBRE_EL_ARO
        M, A = marco(c, n, u), entrada(c, n, u)
        W = sobre_la_lona(P.en_el_mundo(M, Y), T.lona[f], c, n, desde=A)
        X.append(W)
        encima = sobre_la_lona(P.en_el_mundo(M, llega_al_ojal), T.lona[f], c, n, desde=A)
        encima = _sube_al_aro(encima, n)
        arco = por_el_ojal(c, n, u, alza)
        llega_al_ojal = _al_topar(encima, arco)
        if T.abajo[f] is not None:
            abajo = _abajo_tenso(c, n, u, T.abajo[f], alza, h)
        else:
            largo = (tensa if tensa is not None else 1.02 * float(np.linalg.norm(T.ancla - arco[-1]))) + (pasa.corre - s)
            abajo = _abajo_flojo(c, n, u, T.ancla, llega if llega is not None else -n, largo, alza)
            if k_tensa is not None and f > k_tensa - TENSANDO:      # se acomoda hasta la forma con que empieza a jalar
                abajo = _entre(abajo, _abajo_tenso(c, n, u, T.abajo[k_tensa], alza, h),
                               float(P.suave((f - k_tensa + TENSANDO) / TENSANDO)))
        partes.append((llega_al_ojal, abajo, pasa.corre - s))
    # Mientras la mano jala, de ella cuelga lo que va a llevar el nudo del poste, menos lo que todavía no llegó.
    if T.ata:
        lleva = P.largo(T.ata[0]) + P.largo(partes[T.desde - 1][1])
        d = np.asarray(partes[T.desde - 1][1], float)
        lado = _unitario([d[-20][0] - d[-1][0], d[-20][1] - d[-1][1], 0.0])
    firme = []
    for f, (llega_al_ojal, abajo, falta) in enumerate(partes):
        fin = T.fin
        if T.ata and f < T.desde:
            fin = en_la_mano(T.ancla, _unitario(abajo[-1] - abajo[-3]), lleva - P.largo(abajo) - falta, lado)
        elif T.ata:
            fin = T.ata[min(f - T.desde, len(T.ata) - 1)]
        Fm = P.remuestrear(P.unir(llega_al_ojal, abajo, fin), h)
        # La cuerda del motor cuelga y la del nudo llega derecha: se redondea esa junta.
        i_a = int(np.argmin(np.linalg.norm(Fm - T.ancla, axis=1)))
        firme.append(P.redondear(Fm, max(i_a - int(ANTES_POSTE / h), 1), min(i_a + int(DESPUES_POSTE / h), len(Fm) - 2)))
    n_f = max(len(q) for q in firme) + 2
    cuerdas = {"firme": {"desde": 0, "pos": np.array([_relleno(q, n_f) for q in firme])}}
    fallas_q, peor = P.quiebres(X, cuerdas, F, [("firme", True), ("X", False)], atado=n_atado - 1)
    if T.ata:                                  # con el nudo del poste ya hecho, nadie la tensa
        fallas_q += P.sin_tensar("firme", cuerdas["firme"]["pos"], viento)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "libre": LIBRE, "corre": round(pasa.corre, 2),
               "hueco_al_topar": round(hueco(pasa.en(1.0)[0][pasa.k0 - pasa.j1:pasa.k1 - pasa.j1 + 1]), 2),
               "quiebre": max((a for nombre, (a, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor, "nodos_firme": n_f}
    cuerdas.update({n: {"desde": 0, "pos": Q} for n, Q in T.otras.items()})
    return Co.ConToldo(X, fases, list(fallas) + fallas_q, medidas, cuerdas=cuerdas, deformables=T.tela,
                       datos={"ancla": np.asarray(T.ancla, float).tolist(), "estilos": dict.fromkeys(T.otras, "real"),
                              "ojal": {"c": [np.asarray(c, float).tolist() for c in T.c],
                                       "n": [np.asarray(n, float).tolist() for n in T.n]}})


def hasta_el_nudo(Q, eje, ancla) -> np.ndarray:
    """La cuerda Q del motor, del ojal a la cara del poste parado en `eje`, terminada en `ancla`, donde empieza el nudo: sin
    lo que queda más cerca del poste, y corrida hacia el nudo, que agarra el poste de lado: nada en el ojal y todo en el
    ancla."""
    Q = np.asarray(Q, float)
    lejos = np.linalg.norm(Q[:, :2] - np.asarray(eje, float)[:2], axis=1)
    fin = float(np.linalg.norm(np.asarray(ancla, float)[:2] - np.asarray(eje, float)[:2]))
    j = max(int(np.argmax(lejos < fin)), 1)
    t = (lejos[j - 1] - fin) / (lejos[j - 1] - lejos[j])
    C = np.vstack([Q[:j], Q[j - 1] + t * (Q[j] - Q[j - 1])])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    return C + (s / s[-1])[:, None] * (np.asarray(ancla, float) - C[-1])


def toldo_del_piloto(ap: dict, l, poste):
    """El toldo del as de guía (`ap`, su «En la práctica»), en el comedor `l`: quieto como queda puesto mientras se
    ata y corre la cuerda, y después lo que hace en «tensar el toldo» (jala la esquina hacia el poste) y en «viento».
    `poste(eje, r, z, meta)` da el nudo del poste (`nudo_del_poste`), que se ata con la esquina ya tensa. Da `toldo_de` para
    `armar`."""
    from .. import utileria as U
    from ..practica import cuerda_en
    a, b = (int(v) for v in ap["fases"]["tensar el toldo"])
    v1 = int(ap["fases"]["viento"][1])
    p = l.objeto("poste").datos
    # El nudo mira hacia el ojal con el toldo ya tenso.
    ata, cierra = poste(p["en"], p["r"], float(U.anclas_comedor(l)[0][2]), U.ojales_en(ap, b)[1][0])
    ancla = ata[0][0]
    hechos: dict = {}

    def en(k):
        if k not in hechos:
            c, n = U.ojales_en(ap, k)[1]
            Q = cuerda_en(ap, "lado-poste", k)
            hechos[k] = (np.asarray(c, float), np.asarray(n, float), U.lona_en(ap, k),
                         None if Q is None else hasta_el_nudo(U.catmull_rom_puntos(Q), p["en"], ancla))
        return hechos[k]

    def toldo_de(n_atado: int, correr: int):
        ks = [a] * (n_atado + correr - 1) + list(range(a, b + 1)) + [b] * len(ata) + list(range(b + 1, v1 + 1))
        cs, ns, lonas, abajos = zip(*(en(k) for k in ks))
        desde = n_atado + correr + (b - a)
        pos = {k: np.asarray(ap["deformables"]["toldo"]["pos"][k]) for k in set(ks)}
        return Toldo(list(cs), list(ns), list(lonas), list(abajos), ancla, ata[-1], ata, desde, cierra, Co.lona(ap, [pos[k] for k in ks]),
                     {n: Co.cuerda(ap, n, ks) for n in ("nudo-a", "cumbrera", "lado-arbol")}), desde + len(ata) - 1

    return toldo_de


def escena(spec, modelo, tramos, aviso=print) -> Co.ConToldo:
    """La escena del simple con los tramos del atado del video (`video.atar`) y el toldo del as de guía, como quedó
    guardado (`video.practica`)."""
    from pathlib import Path
    from .. import lugares as L
    from ..construir import construir
    from ..prueba_falla import cargar
    from ..spec import cargar as cargar_spec
    from ..video import carpeta_cuadros
    from .al_dia import exigir, guardados
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    ap = cargar("practica", Path(carpeta_cuadros("as-de-guia")))["aplicacion"]
    llave = cargar_spec(POSTE_ATADO)
    ll = construir(llave)
    tl = guardados(carpeta_cuadros(POSTE_ATADO))
    exigir(ll, tl, aviso)
    Ls, fl, fallas_l = P.seguidos(tl, len(llave.pasos), h)

    def poste(eje, r, z, meta):
        return nudo_del_poste([np.asarray(x, float) for x in Ls], fl, float(llave.anfitrion.radio), eje, r, z, meta)
    return armar(Xs, fases, list(fallas) + [f"poste: {x}" for x in fallas_l], toldo_del_piloto(ap, L.lugar("comedor"), poste), h,
                 aviso=aviso)
