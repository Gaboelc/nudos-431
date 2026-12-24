"""«En la práctica» del ocho: el tope de la driza, que se traba en la roldana (`driza-en-la-roldana`).

En el asta (`lugares.asta`), la punta de la driza cuelga de la vuelta de cornamusa con el ocho (Gabriel, 9 dic). La
bandera ya está guardada: la driza va sola, porque una bandera nunca toca el suelo (Gabriel, 21 dic).
Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** del ocho, donde está su copia del lugar, junto a la cornamusa: su firme sube a la cornamusa y su
   chicote cuelga.
2. **Correr** (pieza 5, la cuerda corre por una guía): la driza se suelta de la cornamusa (`SOLTAR`) y la punta
   cuelga derecha, por delante de ella; una mano jala el otro tramo, a brazadas, y la driza corre por su camino: sube
   por el asta, pasa por la garganta de la roldana y baja por el otro lado. El ocho sube con ella hasta que topa en la
   caja de la roldana.
3. **El tirón:** la mano afloja `REBOTE` d y jala otra vez: el ocho topa de nuevo y se queda.

La driza es una sola cuerda y no se estira: cada punto suyo avanza lo mismo por el camino. El otro tramo baja de la
roldana casi derecho a la mano (`MANO`), y de ahí a la tierra, donde lo que ya bajó se queda como cayó (`monton`). La
pieza: la driza de un poco antes de la roldana a la punta, con el ocho, en `X`; y la de antes, hasta la otra punta,
en `cuerdas["tramo"]`. El ocho, ya apretado, va entero como un cuerpo por el camino.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "driza-en-la-roldana"
Z = np.array([0.0, 0.0, 1.0])
SOLTAR = 1.0            # s: la driza sale de la cornamusa (la punta cae unos 70 d)
ENTRA = 6               # cuadros en que la punta pasa de como cuelga atada a como cuelga suelta
DOBLA = 1.5             # d: el radio con que dobla la driza suelta donde sale (sobre un cuerno de la cornamusa)
LADEA = 0.35            # lo que baja de lado la driza suelta hasta quedar por delante de la cornamusa
JUNTA = 12              # nodos de la driza que se redondean donde llega al firme del ocho, mientras se ata
SEPARA = 1.0            # d: lo que el ocho flojo se aparta del palo mientras se ata; pegado a él, entraba 0,9 d
LIBRE_X = 10.0          # d: la punta suelta cuelga a esto del eje del asta, por delante de la cornamusa
BAJA_K2 = 15.0          # d: bajo la última vuelta de la driza a los amarres, la punta suelta ya cuelga derecha
MANO = (22.0, 130.0)    # d: la mano que jala el otro tramo, afuera de donde baja de la roldana, y su altura (1,04 m)
ARRIBA = 40.0           # d: lo que `X` lleva del otro tramo, bajo la roldana, antes de jalar
EN_TIERRA = 40.0        # d: lo que ya está en la tierra del otro tramo, antes de jalar
ACELERA = 0.8           # s: lo que tarda la mano en tomar su ritmo
VEL = 120.0             # d/s: lo más rápido de cada brazada
BRAZADA = 0.8           # s: de una brazada a la siguiente
MENGUA = 0.5            # la parte de la velocidad que baja al cambiar de mano
PASADAS = ((1, -0.25, 13), (-1, 0.45, 13))    # cómo cae la driza en la tierra: hacia dónde va, cuánto va girada y sus idas
MONTON = 4              # la semilla de lo desparejo: de cien, la que menos se encima y dobla más abierto
APARTA = 6.0            # d: lo que el montón queda más afuera del asta que la mano
GRUESA = 1.12           # d: de eje a eje donde una pasa por encima de otra; lo que suaviza `REDONDO` se come un poco
PASA = 5.0              # d: en lo que sube a pasar por encima
REDONDO = 1.0           # d: lo que se suaviza esa subida
CAE = 10.0              # d: el asa con que la driza llega a la tierra
NUCLEO_R = 2.5          # d: del centro del ocho a donde empieza su firme
REDONDEA = 12           # nodos del firme, antes del ocho, en que se reparte lo que dobla al entrar al nudo
TOPA = 0.5              # d: el ocho topa en la caja de la roldana con su orilla (el radio de la cuerda)
ESPERA = 0.3            # s: trabado, antes del segundo tirón
REBOTE = 3.0            # d: lo que la mano afloja antes del segundo tirón
AFLOJA = 0.35           # s: lo que tarda en aflojar
JALA = 0.15             # s: el segundo tirón
QUIETO = 0.8            # s: trabado, al final
SIGUE = 0.15            # s: lo que se suaviza la cámara que sube con el ocho, para que no dé tirones
ALEJA = 0.5             # s: lo que tarda la cámara en apartarse de donde se ata a lo lejos que está en la roldana


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def marco_del_ocho(core, en) -> np.ndarray:
    """La matriz que lleva el ocho de la ficha (su firme llega por −x) al asta: su firme sube, su cara mira hacia −x
    (fuera del asta) y su centro `core` queda en `en`."""
    R = np.column_stack([[0.0, 0.0, -1.0], [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0]])
    return P.matriz(R, np.asarray(en, float) - R @ np.asarray(core, float))


def colgada(F, tF, destino) -> np.ndarray:
    """La driza que cuelga suelta desde F (por donde sale, con la dirección tF): dobla con radio `DOBLA` hasta bajar
    un poco de lado, hacia la vertical de `destino`; al llegar a ella, dobla otra vez y baja derecha, hasta bajo la
    tierra. (`puesto.curva` deja una punta cuando la cuerda sale hacia arriba y tiene que bajar.)"""
    F, destino = np.asarray(F, float), np.asarray(destino, float)
    lado = destino - F
    lado[2] = 0.0
    lejos = float(np.linalg.norm(lado))
    lado = lado / lejos if lejos > 1e-6 else np.array([-1.0, 0.0, 0.0])
    t1 = -Z + (LADEA * lado if lejos > 2 * DOBLA else 0.0)
    t1 = t1 / np.linalg.norm(t1)
    a1, p1, _ = P.arco(F, tF, t1, DOBLA, lado)
    # Lo que falta de lado hasta la vertical de `destino`, sin lo que corre la segunda vuelta.
    falta = destino - p1
    falta[2] = 0.0
    sen = float(np.linalg.norm(np.cross(t1, -Z)))
    resto = float(np.linalg.norm(falta)) - DOBLA * (1 - float(t1 @ -Z))
    L1 = max(resto, 0.0) / sen if sen > 1e-6 else 0.0
    p2 = p1 + L1 * t1
    a2, p3, _ = P.arco(p2, t1, -Z, DOBLA, lado)
    return P.unir(a1, np.linspace(p1, p2, max(2, int(L1 / 0.1) + 1)), a2, np.linspace(p3, p3 - 900.0 * Z, 900))


def la_mano(d: dict) -> np.ndarray:
    """Dónde jala la mano el otro tramo: bajo donde sale de la roldana, un poco hacia afuera del asta."""
    a = np.asarray(d["afuera"], float)
    return np.array([a[0] - MANO[0], a[1], MANO[1]])


def jalado(d: dict) -> tuple[np.ndarray, float]:
    """El otro tramo, de la mano a la roldana y por su garganta hasta la pasada de adentro, y lo que mide de la mano a
    la roldana. Sale de la garganta donde va derecho hacia la mano."""
    v = np.asarray(d["vuelta"], float)
    m = la_mano(d)
    t = np.gradient(v, axis=0)
    va = v - m
    alinea = (t * va).sum(axis=1) / (np.linalg.norm(t, axis=1) * np.linalg.norm(va, axis=1))
    i = int(np.argmax(alinea[:len(v) // 2]))
    return P.unir(np.linspace(m, v[i], 500), v[i:]), float(np.linalg.norm(v[i] - m))


def monton(en) -> np.ndarray:
    """La driza que ya bajó a la tierra, como queda ahí, desde su punta: idas y vueltas flojas y desparejas alrededor de
    `en` (la vertical de la mano), en dos pasadas (`PASADAS`): la segunda cae girada sobre la primera y le pasa por encima
    (`_encima`). Las idas parejas y paralelas se veían como una parrilla (24 dic)."""
    from scipy.interpolate import CubicSpline
    from scipy.ndimage import gaussian_filter1d
    r = np.random.default_rng(MONTON)
    Q, lado = [], -1
    for sube, giro, idas in PASADAS:
        for j in range(idas):
            y, ancho = sube * (-30.0 + 60.0 * j / (idas - 1)) + r.uniform(-3, 3), r.uniform(11, 18)
            g = giro + r.uniform(-0.25, 0.25)
            a_lo_ancho, avanza = np.array([np.cos(g), np.sin(g)]), sube * np.array([-np.sin(g), np.cos(g)])
            medio, w = np.array([r.uniform(-3, 3), y]), r.uniform(2.2, 3.8)
            Q += [medio + lado * (ancho - (3 if k else 0)) * a_lo_ancho + k * w * avanza for k in (-1, 0, 1)]
            lado = -lado
    Q = np.array(Q)
    u = np.r_[0.0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(Q, axis=0), axis=1)))]
    X = P.remuestrear(np.column_stack([CubicSpline(u, Q)(np.linspace(0.0, u[-1], 20000)), np.zeros(20000)]), 0.25)
    X = P.remuestrear(gaussian_filter1d(X, 11, axis=0, mode="nearest"), 0.25)
    X[:, 2] = P.SUELO + _encima(X[:, :2], 0.25)
    return X + np.array([float(en[0]) - APARTA, float(en[1]), 0.0])


def _encima(X, h: float) -> np.ndarray:
    """Lo que sube cada nodo de la cuerda acostada X (en planta, cada h d) para pasar por encima de lo que cayó antes que
    él: sube y baja en `PASA` d, sin meterse."""
    from scipy.ndimage import gaussian_filter1d
    from scipy.spatial import cKDTree
    pares = np.array([(j, i) for i, j in cKDTree(X).query_pairs(GRUESA) if (j - i) * h > 4.0], int).reshape(-1, 2)
    alto = np.sqrt(np.maximum(GRUESA ** 2 - np.sum((X[pares[:, 0]] - X[pares[:, 1]]) ** 2, axis=1), 0.0))
    n = int(PASA / h)
    forma = (1 + np.cos(np.linspace(-np.pi, np.pi, 2 * n + 1))) / 2
    z = np.zeros(len(X))
    for _ in range(12):                         # cada vuelta sube una capa más
        pide, antes, z = np.zeros(len(X)), z, np.zeros(len(X))
        np.maximum.at(pide, pares[:, 0], antes[pares[:, 1]] + alto)
        for i in np.nonzero(pide)[0]:
            a, b = max(0, i - n), min(len(X), i + n + 1)
            z[a:b] = np.maximum(z[a:b], pide[i] * forma[a - i + n:b - i + n])
        z = gaussian_filter1d(z, REDONDO / h, mode="nearest")          # sin quiebre entre una subida y la siguiente
        if np.abs(z - antes).max() < 1e-3:
            break
    return z


class BajoLaMano:
    """El otro tramo de la mano a su punta. Lo que ya está en la tierra no se mueve: la driza que baja llega al montón
    donde va la última, y sigue por él hasta la punta."""

    def __init__(self, m):
        self.m = np.asarray(m, float)
        self.D = Camino(monton(self.m))
        self.u = np.arange(0.0, self.D.w[-1] - 1.0, 1.0)
        self.mide = np.maximum.accumulate([u + P.largo(self._cae(u)) for u in self.u])

    def _cae(self, u: float) -> np.ndarray:
        """De la mano a donde llega a la tierra, con u d ya acostados."""
        return P.curva(self.m, -Z, self.D(u)[0], -self.D.tangente(u, 0.2), mano=CAE, n=200)

    def __call__(self, w, total: float) -> np.ndarray:
        """Los puntos a w d de la mano (hacia la punta), con `total` d de la mano a la punta."""
        if not self.mide[0] <= total <= self.mide[-1]:
            raise ValueError(f"bajo la mano van {total:.0f} d y el montón es para {self.mide[0]:.0f} a "
                             f"{self.mide[-1]:.0f}")
        w = np.asarray(w, float)
        u = float(np.interp(total, self.mide, self.u))
        C = Camino(self._cae(u))
        return np.where((total - w <= u)[:, None], self.D(total - w), C(w * C.w[-1] / (total - u)))


def camino(d: dict) -> np.ndarray:
    """El camino por donde corre la driza suelta, desde la mano: sube a la roldana, la rodea, baja por fuera de los
    amarres redondos y, bajo el último, cuelga derecha por delante de la cornamusa, hasta bajo la tierra."""
    baja = np.asarray(d["baja"], float)
    K2 = np.asarray(d["K2"], float)
    i = int(np.argmin(np.linalg.norm(baja - K2, axis=1)))
    t = (baja[i] - baja[i - 1]) / np.linalg.norm(baja[i] - baja[i - 1])
    return P.unir(jalado(d)[0], baja[:i + 1], colgada(K2, t, [-LIBRE_X, K2[1], K2[2] - BAJA_K2]))


class Camino:
    """El camino G medido a lo largo (w, desde su principio)."""

    def __init__(self, G):
        self.G = np.asarray(G, float)
        self.w = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(self.G, axis=0), axis=1))]

    def __call__(self, w) -> np.ndarray:
        w = np.atleast_1d(np.asarray(w, float))
        return np.column_stack([np.interp(w, self.w, self.G[:, k]) for k in range(3)])

    def tangente(self, w: float, paso: float = 1.0) -> np.ndarray:
        a, b = self([w - paso, w + paso])
        return (b - a) / np.linalg.norm(b - a)


def _giro(a, b) -> np.ndarray:
    """El giro más chico que lleva la dirección a a la b."""
    a, b = (np.asarray(v, float) / np.linalg.norm(v) for v in (a, b))
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def corrida(s_max: float) -> tuple[np.ndarray, int]:
    """Lo que corre la driza en cada cuadro, desde que sale de la cornamusa: la mano la jala a brazadas hasta que el
    ocho topa (el cuadro en que topa, el segundo de la tupla); espera, afloja, jala otra vez y se queda."""
    t = np.arange(1, _q(60.0) + 1) / P.FPS
    v = VEL * P.suave(t / ACELERA) * (1 - MENGUA * (1 - np.cos(2 * np.pi * t / BRAZADA)) / 2)
    s = np.cumsum(v) / P.FPS
    n = int(np.argmax(s >= s_max)) + 1
    s = s[:n]
    s[-1] = s_max
    r = np.arange(1, _q(ESPERA + AFLOJA + JALA + QUIETO) + 1) / P.FPS - ESPERA
    afloja = REBOTE * P.suave(r / AFLOJA) * (1 - np.clip((r - AFLOJA) / JALA, 0.0, 1.0) ** 2)
    return np.r_[s, s_max - afloja], n


def alto_del_nudo(X) -> float:
    """La altura del medio del ocho X (en el asta, con su cara hacia −x): entre lo más alto y lo más bajo de la cuerda
    que va de su primer cruce al último."""
    from ..cruces import encontrar_cruces
    X = np.asarray(X, float)
    h = float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    c = encontrar_cruces(X[:, 1:], h)
    if not c:
        return float(X[:, 2].mean())
    z = X[int(min(k.sa for k in c) / h):int(max(k.sb for k in c) / h) + 2, 2]
    return float(z.min() + z.max()) / 2


def siguiendo(O, n0: int, n1: int, tomas: dict) -> np.ndarray:
    """La cámara (posición y mira) de cada cuadro mientras la driza corre, del cuadro n0 al n1: sale de la toma «ocho» y
    llega a «roldana» con el ocho, que va por `O`, en el cuadro. Con la curva sola de los planos, la cámara sube antes
    que él y lo deja fuera casi todo el camino. Antes de n0 y después de n1, las dos tomas."""
    from scipy.ndimage import gaussian_filter1d
    O = np.asarray(O, float)
    a, b = (np.array([tomas[t]["pos"], tomas[t]["target"]], float) for t in ("ocho", "roldana"))
    n = n1 - n0
    J = gaussian_filter1d(O[n0:n1 + 1], SIGUE * P.FPS, axis=0, mode="nearest")
    x = np.linspace(0.0, 1.0, n + 1)
    # En las puntas, la toma: lo que la mira de cada una se aparta del ocho (suavizado) se reparte por el camino.
    u = P.suave(x)[:, None]
    mira = J + (1 - u) * (a[1] - J[0]) + u * (b[1] - J[-1])
    v = P.suave(np.clip(x * n / (ALEJA * P.FPS), 0.0, 1.0))[:, None]
    pos = mira + (1 - v) * (a[0] - a[1]) + v * (b[0] - b[1])
    out = np.empty((len(O), 6))
    out[:n0], out[n1 + 1:] = a.reshape(-1), b.reshape(-1)
    out[n0:n1 + 1] = np.hstack([pos, mira])
    return out


def al_atar(Xs: list, fases: dict) -> list[np.ndarray]:
    """Lo que se corre el ocho en cada cuadro del atado: flojo es más grande que la copia del lugar, y se ata `SEPARA` d
    más afuera del palo y con su centro donde estará el de ella, que es a donde mira la toma. Al apretarlo, vuelve."""
    i0, i1 = fases.get("apretar", (len(Xs) - 1, len(Xs) - 1))
    if i1 <= i0:
        return [np.zeros(3)] * len(Xs)
    flojo = np.array([-SEPARA, 0.0, alto_del_nudo(Xs[-1]) - alto_del_nudo(Xs[i0])])
    return [(1.0 - float(P.suave((f - i0) / (i1 - i0)))) * flojo for f in range(len(Xs))]


def armar(Xs: list, fases: dict, fallas: list, d: dict, rol: dict, h: float, aviso=print,
          tomas: dict | None = None) -> Escena33:
    """La escena con los cuadros del atado del ocho `Xs` (ya en el asta, del firme al chicote, con sus fases y fallas),
    las partes de la driza del lugar `d` (`lugares.partes_de_la_driza`) y la roldana `rol`. Los nodos, cada h. Con las
    `tomas` del lugar, la cámara que sube con el ocho (`datos["sigue"]`)."""
    Xs = [np.asarray(x, float) for x in Xs]
    W = Xs[-1]
    n_atado = len(Xs)
    C_ = np.asarray(d["cornamusa"], float)
    t_c = (C_[-1] - C_[-4]) / np.linalg.norm(C_[-1] - C_[-4])
    sube, hasta_la_roldana = jalado(d)

    def cuelga(x) -> np.ndarray:
        """Lo que cuelga de la cornamusa hasta el firme del ocho x."""
        return P.curva(C_[-1], t_c, x[0], (x[3] - x[0]) / np.linalg.norm(x[3] - x[0]), mano=6.0, n=80)

    quieta = P.remuestrear(P.unir(sube, d["baja"], C_, cuelga(W)), h)          # desde la mano
    quieta[-1] = W[0]
    n_q = len(quieta) - 1
    i_c = int(np.ceil(P.largo(P.unir(sube, d["baja"], C_)) / h))        # el primer nodo de lo que cuelga
    X = []
    for x, corrido in zip(Xs, al_atar(Xs, fases)):
        Q = quieta
        if np.any(corrido):
            x = x + corrido
            G = P.unir(quieta[i_c - 1][None], cuelga(x)[1:])
            u = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=1))]
            t = np.linspace(0.0, u[-1], n_q + 2 - i_c)
            Q = np.vstack([quieta[:i_c - 1], np.column_stack([np.interp(t, u, G[:, k]) for k in range(3)])])
        # Mientras se ata, el firme del ocho cambia de dirección donde llega la driza: la junta se redondea.
        X.append(P.redondear(np.vstack([Q[:-1], x]), n_q - JUNTA, n_q + 2))

    # Lo que mide cada nodo desde la mano (la cuerda no se estira) y el camino de la driza suelta.
    Xf = X[-1]
    q = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Xf, axis=0), axis=1))]
    G = Camino(camino(d))
    # El ocho va entero, como un cuerpo, desde donde su firme entra al nudo (j, lo alto del nudo); el firme corre por
    # el camino. Lo que dobla el firme al entrar al nudo se reparte en los `REDONDEA` nodos de antes.
    from ..lugares import nucleo
    core = nucleo(W)
    j = int(np.argmax(np.linalg.norm(W - core, axis=1) < NUCLEO_R))
    n_c = n_q + j
    q_top = q[n_c]
    ocho = W[j:] - W[j]
    abajo = (W[j] - W[j - 3]) / np.linalg.norm(W[j] - W[j - 3])

    def junto(Q, H: Camino, f: float) -> np.ndarray:
        R = _giro(abajo, H.tangente(q_top - f))
        return P.redondear(np.vstack([Q, H(q_top - f)[0] + ocho @ R.T]), n_c - REDONDEA, n_c + 2)

    # Bajo la mano, hasta la otra punta: nodos cada h, y los que la driza pasa de la mano al correr.
    bajo = BajoLaMano(la_mano(d))
    n_b = int((bajo.mide[0] + EN_TIERRA) / h)
    q_b = np.arange(n_b, 0, -1) * h

    def pasados(w, s: float) -> np.ndarray:
        """Los nodos que ya pasaron la mano, a w d de ella."""
        return bajo(w, q_b[0] + s)

    def en(s: float) -> np.ndarray:
        w = q[:n_c] - s
        Q = G(w)
        if (w < 0).any():
            Q[w < 0] = pasados(-w[w < 0], s)
        return junto(Q, G, s)

    # Hasta dónde corre: el ocho topa en la caja de la roldana con su orilla.
    S = np.asarray(rol["centro"], float)
    caja = float(rol["radio"]) + float(rol["sale"]) + TOPA
    i_v = int(np.argmin(np.linalg.norm(G.G - np.asarray(d["adentro"], float), axis=1)))
    w = np.arange(G.w[i_v], G.w[i_v] + 30.0, 0.02)
    w_c = float(w[int(np.argmax(np.linalg.norm(G(w) - S, axis=1) >= caja))])
    s_max = q_top - w_c

    # Sale de la cornamusa como la saca una mano: de la última vuelta a la primera. Lo que ya salió cuelga derecho por
    # delante de ella, desde donde sale; ese punto sube por la cuerda atada, de la punta de la vuelta de cornamusa
    # hasta la última vuelta de la driza a los amarres (K2), y la punta se aparta de la cornamusa poco a poco.
    K2 = np.asarray(d["K2"], float)
    A = Camino(Xf[:n_c + 1])
    q_K2 = q[int(np.argmin(np.linalg.norm(Xf[:n_q] - K2, axis=1)))]
    q_C = q[int(np.argmin(np.linalg.norm(Xf[:n_q] - C_[-1], axis=1)))]

    def colgando(f: float, g: float) -> np.ndarray:
        F = A(f)[0]
        H = Camino(colgada(F, A.tangente(f), [(1 - g) * W[0, 0] - g * LIBRE_X, (1 - g) * W[0, 1] + g * F[1],
                                              F[2] - BAJA_K2]))
        Q = Xf[:n_c].copy()
        sale = q[:n_c] > f
        Q[sale] = H(q[:n_c][sale] - f)
        return junto(Q, H, f)

    n_s = _q(SOLTAR)
    for k in range(1, n_s + 1):
        g = float(P.suave(k / n_s))
        b = min(1.0, k / ENTRA)
        X.append((1 - b) * Xf + b * colgando(q_C + (q_K2 - q_C) * g, g))
    soltar = len(X) - 1
    s, n_topa = corrida(s_max)
    for sk in s:
        X.append(en(float(sk)))
    F = len(X)
    fases = dict(fases)
    fases["correr"] = (n_atado - 1, soltar + n_topa)
    fases["tiron"] = (soltar + n_topa, F - 1)
    corre = np.r_[np.zeros(soltar + 1), s]

    # `X` va desde un poco antes de la roldana; lo de antes, hasta la otra punta, es otra pieza de la misma cuerda.
    k0 = max(int((hasta_la_roldana - ARRIBA) / h), 1)
    pos = np.empty((F, n_b + k0 + 1, 3))
    for f, sf in enumerate(corre):
        pos[f] = np.vstack([pasados(q_b + sf, sf), X[f][:k0 + 1]]) if f == 0 or sf != corre[f - 1] else pos[f - 1]
    X = [x[k0:] for x in X]
    cuerdas = {"tramo": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("tramo", False), ("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado, "corre": round(s_max, 1),
               "topa_en": round(float(np.linalg.norm(X[soltar + n_topa][n_c - k0] - S)), 2),
               "segundos_corriendo": round(n_topa / P.FPS, 2),
               "bajo_la_mano": round(float(q_b[0] + s_max), 1),
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    datos = {}
    if tomas:
        O = np.array([x[n_c - k0] for x in X])
        datos["sigue"] = {"roldana": siguiendo(O, *fases["correr"], tomas)}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, cuerdas=cuerdas, datos=datos)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del ocho con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    l = L.lugar("asta")
    p = next(q for nombre, slug, q in l.nudos if nombre == "driza")
    d = L.partes_de_la_driza("vuelta-de-cornamusa", p, l, aviso)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    # El firme es la punta que no se mueve mientras se ata.
    if np.ptp(np.array([x[0] for x in Xs]), axis=0).max() > np.ptp(np.array([x[-1] for x in Xs]), axis=0).max():
        Xs = [np.asarray(x, float)[::-1] for x in Xs]
    M = marco_del_ocho(L.nucleo(Xs[-1]), L.ocho_de_la_punta(l.objeto("cornamusa").datos))
    Xs = [P.en_el_mundo(M, x) for x in Xs]
    from .. import planos as PL
    return armar(Xs, fases, fallas, d, l.objeto("roldana").datos, h, aviso=aviso, tomas=PL.tomas(l, None, 16 / 9))
