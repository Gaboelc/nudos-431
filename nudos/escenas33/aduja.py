"""«En la práctica» del adujado: la cuerda del almacén (`cuerda-en-el-gancho`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 y 2,** en la tierra, delante del perchero, debajo del gancho: el atado del video. Los pasos 3 a 7 quedan en el
   corte.
2. **Colgar:** la aduja ya cuelga de su gancho, quieta: la misma del lugar (`lugares.aduja_en_manojo` y `aduja_colgada`).
3. **Sacar el seno:** la mano descuelga la aduja y la tiene delante del gancho; abre el seno, lo pasa por encima de la punta y lo
   saca por el ojo. Con la aduja en el gancho no se puede: el alambre sale por la punta, y el seno quedaría enganchado en él.
4. **Deshacer:** la mano da las vueltas al revés, y la cuerda que sobra cuelga cada vez más larga.
5. **Caer:** la mano suelta los senos, la cuerda cae a la tierra, y la mano baja con ella hasta el chicote y lo deja ahí: sale sin
   enredarse. Después queda quieta (`quedar`; los planos cortan antes).

El seno pasa por encima de la punta por un camino medido (`pasar_el_seno`): la cuerda no se toca y mide siempre lo mismo. Lo demás es
del motor (`Suelta`): la cuerda entera, con su contacto consigo misma y con la tierra. Lo que la mano sostiene no se mueve; lo que
toma lo lleva un resorte con una fuerza máxima.

La pieza: una sola cuerda, `X`, con los pasos que se ven (`PASOS`) y lo que sigue. En la tierra mide lo de la ficha; colgada, lo de
la aduja en manojo, que es más corta.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "cuerda-en-el-gancho"
Z = np.array([0.0, 0.0, 1.0])
EN_LA_TIERRA = (2.5, -40.0, 0.0)    # d: dónde va el centro de la ficha, en la mira de la toma `aduja-suelo`
PASOS = 2               # los que muestran los planos
QUIETA = 0.5            # s: la aduja colgada, quieta (los planos toman el último cuadro)
CHICOTE = 20.0          # d: lo que cuelga el chicote, por delante; el seno lo toma casi todo para pasar por encima de la punta

# La mano que la descuelga: sube hasta librar la punta del gancho, y la trae hacia la cámara.
SUBE, TRAE = 3.6, 13.0  # d
DESCUELGA = 0.8         # s
PASA = 1.4              # s: el seno, por encima de la punta
SACA = 0.9              # s: y sale por el ojo, al jalar del chicote
DESHACE = 3.4           # s: las cuatro vueltas
ULTIMA = (0.7, 280.0)   # s y grados: la mano saca por abajo la vuelta que la cuerda trae detrás de ella
CAE, CORRE = 2.0, 0.6   # s: suelta los senos, y la mano baja con la cuerda hasta el chicote; y la parte de ese rato en que ella corre
SE_ASIENTA = 1.0        # s: y queda quieta en la tierra (los planos cortan antes)
ORBITA = 13.5           # d: a cuánto del medio de la aduja va la mano que da las vueltas
ADELANTE = 55.0         # grados: lo que la cuerda que se despega le lleva a la mano

# El motor
H_MOTOR = 0.5           # d: entre dos nodos
SUBPASOS = 2
APRIETA = 0.85          # d: lo más cerca que quedan dos cuerdas (en la aduja en manojo, 0,93)
MANO_K, MANO_F = 40.0, 12.0     # N/d y N: la mano
FRENO = 1e-6            # N·s/d por nodo (1,5 por segundo): lo que frena la fibra; el aire va aparte


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def por_puntos(puntos, t: float) -> np.ndarray:
    """El lugar de una mano en t (0 a 1) que pasa por `puntos`, cada uno con su hora: sale y llega despacio, sin esquinas."""
    from scipy.interpolate import PchipInterpolator
    h = np.array([p[0] for p in puntos], float)
    V = np.array([p[1] for p in puntos], float)
    return PchipInterpolator(h, V, axis=0)(float(np.clip(t, h[0], h[-1])))


# El seno que abraza la aduja, de donde entra al ojo a donde sale: detrás de la derecha, el lado, el frente, y lo mismo a la
# izquierda. En d: x hacia afuera, y desde el medio de la aduja (− hacia la cámara), z desde la punta; cada uno con su hora.
DETRAS = [(0.0, (3.6, 2.7, -10.6)), (0.3, (4.0, 2.7, -10.0)), (0.5, (4.4, 2.8, -7.5)), (0.68, (4.6, 3.6, -5.5)),
          (0.84, (3.0, 3.6, -8.0)), (1.0, (2.0, 3.4, -11.0))]
LADO = [(0.0, (6.3, 0.2, -11.0)), (0.3, (7.0, -1.0, -9.8)), (0.5, (7.8, -1.2, -3.5)), (0.68, (6.8, 1.2, 0.5)),
        (0.84, (4.6, 5.0, -2.0)), (1.0, (3.2, 5.6, -13.0))]
FRENTE = [(0.0, (3.4, -2.2, -12.0)), (0.3, (4.0, -9.0, -10.5)), (0.5, (4.2, -8.0, -0.5)), (0.68, (3.0, -0.4, 4.6)),
          (0.84, (2.6, 5.8, 2.4)), (1.0, (2.0, 6.6, -16.0))]
# Y el chicote, cuando el seno ya pasó por delante de él: desde qué hora y en cuánto queda saliendo solo del ojo, y por dónde.
SOLO = (0.42, 0.12)
SALE_SOLO = [(0.0, 0.9, -7.5), (-0.3, -1.6, -6.6), (-0.5, -3.6, -8.0), (-0.6, -4.4, -11.0), (-0.6, -4.6, -16.0)]
# Al caer detrás de la aduja, el seno devuelve cuerda y al final la vuelve a tomar: la punta del chicote bajaba y subía 5 d en tres
# cuadros. Desde esta hora cae más abierto, lo que haga falta para que la cuerda corra en un solo sentido y llegue despacio.
DEVUELVE = 0.84


def pasar_el_seno(X, a: int, b: int, cuadros: int) -> list:
    """La mano pasa el seno (los nodos de `a` a `b`, de donde entra al ojo a donde sale) por encima de la punta, hacia atrás: X es la
    cuerda antes, con los nodos parejos. Lo que el seno crece lo toma del chicote, que se corre por su propio camino: la cuerda
    mide siempre lo mismo."""
    from scipy.interpolate import CubicHermiteSpline, CubicSpline
    from scipy.optimize import brentq
    X = np.asarray(X, float)
    h, n = P.largo(X) / (len(X) - 1), len(X)
    punta = X[:a + 1, 2].max()
    c = np.array([0.0, float(X[:a + 1, 1][X[:a + 1, 2] > punta - 6].mean()), punta])
    seno, ojo = X[a:b + 1], X[b]
    # El chicote de antes, con 12 d de más derecho hacia abajo: por ahí sigue si el seno le devuelve cuerda.
    sobra = np.arange(1, int(12.0 / h) + 1)[:, None] * h
    chicote = np.vstack([X[b:], X[-1] - sobra * Z])
    base = parejos(seno, 160)
    baja_a = -(P.largo(chicote) + 10.0) * Z
    solo = c + np.array(SALE_SOLO)
    solo[0] = ojo
    solo = np.vstack([solo, solo[-1] + baja_a])
    puntas = ((1, _u(seno[1] - seno[0]) * 2), (1, _u(seno[-1] - seno[-2]) * 2))

    def en(t: float, abre: float = 0.0) -> np.ndarray:
        """El seno en t, con el lado y el frente `abre` d más afuera."""
        def pt(w, lado, x=0.0, y=0.0):
            q = por_puntos(w, t)
            return c + (lado * (q[0] + x * abre), q[1] + y * abre, q[2])
        Q = np.array([seno[0], pt(DETRAS, 1), pt(LADO, 1, 0.5, 0.8), pt(FRENTE, 1, 0.3, 1.0), pt(FRENTE, -1, 0.3, 1.0),
                      pt(LADO, -1, 0.5, 0.8), pt(DETRAS, -1), ojo])
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1) ** 0.5)]
        return parejos(CubicSpline(u, Q, bc_type=puntas)(np.linspace(0, u[-1], 400)), 160)
    antes, despues = (P.largo(en(DEVUELVE + d)) for d in (-0.01, 0.01))
    toma = CubicHermiteSpline([DEVUELVE, 1.0], [P.largo(en(DEVUELVE)), P.largo(en(1.0))], [(despues - antes) / 0.02, 0.0])
    sale, m = [], None
    for f in range(1, cuadros + 1):
        t = f / cuadros
        e = float(P.suave(t / 0.25))
        q = en(t)
        if DEVUELVE < t < 1.0 and P.largo(q) < toma(t):
            q = en(t, brentq(lambda y: P.largo(en(t, y)) - float(toma(t)), 0.0, 8.0))
        q = (1 - e) * base + e * q
        # El chicote, por encima del frente del seno mientras se abre; después sale solo del ojo hacia adelante.
        if t < SOLO[0]:
            m = q[80]
        sobre = np.array([ojo, (-0.3, 0.5 * (ojo[1] + m[1]) - 0.2, max(m[2] + 1.6, ojo[2] + 0.6)), m + (-0.6, -0.3, 1.9),
                          m + (-0.7, -2.0, 0.4), m + (-0.7, -2.4, -4.0), m + (-0.7, -2.4, -4.0) + baja_a])
        g = float(P.suave((t - SOLO[0]) / SOLO[1]))
        k = (1 - g) * sobre + g * solo
        w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1) ** 0.5)]
        baja = P.remuestrear(CubicSpline(w, k)(np.linspace(0, w[-1], 600)), h)[:len(chicote)]
        cae = (1 - e) * chicote + e * baja
        cae = parejos(cae, 2 * int(round(P.largo(cae) / h)) + 1)
        queda = (n - 1 - a) * h - P.largo(q)            # lo que no está en el seno: se corre hacia el ojo mientras el seno crece
        cae = cae[:max(int(round(queda / P.largo(cae) * (len(cae) - 1))), 1) + 1]
        sale.append(np.vstack([X[:a], parejos(np.vstack([q[:-1], cae]), n - a)]))
    return sale


class Mano:
    """Una mano por la que corre la cuerda: sostiene el punto que está a `s` d del principio, entre dos nodos, con una fuerza máxima."""

    def __init__(self, m: "Suelta"):
        from ..fisica.conjunto import Union
        self.m = m
        self.u = [Union(i, ancla=np.zeros(3), k=1e-6, maximo=1e-6, L=0.0, tira=False) for i in (0, 1)]
        m.c.uniones += self.u

    def en(self, s: float, p) -> None:
        q = float(np.clip(s / self.m.h, 0, self.m.n - 1.001))
        i, w = int(q), q - int(q)
        for u, j, f in zip(self.u, (i, i + 1), (1 - w, w)):
            u.i, u.k, u.maximo, u.ancla = j, max(MANO_K * f, 1e-6), max(MANO_F * f, 1e-6), np.asarray(p, float)
        self.s, self.p = float(s), np.asarray(p, float)

    def suelta(self) -> None:
        self.m.c.uniones = [u for u in self.m.c.uniones if not any(u is v for v in self.u)]


class Suelta:
    """La cuerda en el motor: H son sus puntos. La mano sostiene los primeros `hasta` d; lo demás está suelto."""

    def __init__(self, H, hasta: float):
        from ..fisica.acoplado import MallaAcoplada
        from ..fisica.atar import ENDEREZAR
        from ..fisica.conjunto import Conjunto, Contacto, PiezaCuerda
        from ..fisica.contacto import rigidez_barrera
        from ..fisica.varilla import Varilla
        self.n = n = int(round(P.largo(H) / H_MOTOR)) + 1
        X0 = np.asarray(H, float) if len(H) == n else parejos(H, n)
        self.h = P.largo(X0) / (n - 1)
        self.varilla = Varilla.desde_forma(X0, curvatura=Varilla.curvatura_de(X0))
        self.decae = math.exp(-1.0 / (P.FPS * ENDEREZAR))
        malla = MallaAcoplada(X0, [], (), altura_mesa=0.0, dmin=APRIETA, dhat=0.1, vecinos=1.6)
        self.contacto = Contacto(malla, np.arange(n), kappa=rigidez_barrera(5.0), eps=1e-3)
        self.c = Conjunto([(PiezaCuerda(self.varilla), X0)], contactos=[self.contacto], visc=FRENO)
        self.sostiene(hasta)
        self.X = [X0]

    def nodo(self, s: float) -> int:
        """El nodo que está a s d del principio de la cuerda."""
        return int(np.clip(round(s / self.h), 0, self.n - 1))

    def sostiene(self, hasta: float) -> None:
        self.hasta = hasta
        self.c.fijos = list(range(self.nodo(hasta) + 1)) if hasta > 0 else []

    def correr(self, segundos: float, mueve=None) -> None:
        """Los cuadros que siguen; `mueve(t)`, con t de 0 a 1, mueve las manos antes de cada subpaso y puede dar fuerzas (n, 3)."""
        F = _q(segundos)
        for f in range(F):
            self.varilla.curvatura *= self.decae
            for k in range(SUBPASOS):
                fuerzas = None if mueve is None else mueve((f + (k + 1) / SUBPASOS) / F)
                self.c.paso(1.0 / (P.FPS * SUBPASOS), fuerzas)
            self.X.append(self.c.x.copy())


def parejos(X, n: int) -> np.ndarray:
    """La curva X en n puntos parejos."""
    X = np.asarray(X, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    q = np.linspace(0.0, s[-1], n)
    return np.stack([np.interp(q, s, X[:, k]) for k in range(3)], axis=1)


def colgada(X, chicote: float = CHICOTE) -> np.ndarray:
    """La aduja de la ficha (X, su último cuadro) en su gancho, como la del lugar pero con su cara hacia la cámara, y con el chicote
    colgando por delante, ya quieto (con el motor)."""
    from .. import lugares as L
    W = L.lugar("almacen").focos["adujado"]
    Y, M = L.aduja_colgada(L.aduja_en_manojo(X), W, [0, -1, 0], chicote=0.21)
    H = P.remuestrear(P.en_el_mundo(M, Y), 0.2)
    # El chicote sale del ojo hacia adelante y cae: donde la cuerda ya sube por el ojo hacia la cámara.
    ojo = int(np.argmax(np.where(np.arange(len(H)) > len(H) * 0.96, H[:, 2], 0)[: int(round(432.6 / 0.2)) + 1]))
    t = _u(H[ojo] - H[ojo - 5])
    a, p, t = P.arco(H[ojo], t, _u([-0.25, -1.0, 0.35]), 1.6)
    b, p2, _ = P.arco(p + 0.6 * t, t, -Z, 1.6)
    H = P.unir(H[:ojo + 1], a, b, np.array([p2, p2 - chicote * Z]))
    m = Suelta(H, (ojo * 0.2) - 1.6)
    m.c.visc = 3e-3                     # se asienta, no se mece
    m.correr(1.0)
    return m.X[-1]


def soltar(H, aviso=print, guarda=None) -> tuple[list, dict]:
    """La cuerda desde que cuelga (H) hasta que está en la tierra: sus cuadros y sus fases."""
    X, fases, fallas = [H] * (_q(QUIETA) + 1), {"colgar": (0, _q(QUIETA))}, []

    def sigue(nombre, m, desde):
        fases[nombre] = (desde, len(X) - 1)
        if m.c.sin_converger:
            fallas.append(f"{nombre}: {m.c.sin_converger} subpasos del motor no convergen")
        aviso(f"  {nombre}: cuadro {len(X) - 1}, {m.c.partidos} subpasos partidos")
        if guarda is not None:
            guarda(X, fases, fallas)
        return len(X) - 1

    # Descuelga: la aduja va con la mano; el chicote se mece (el motor, en el marco de la mano).
    a0 = len(X) - 1
    h = P.largo(H) / (len(H) - 1)
    ojo = int(round(431.0 / h))
    m = Suelta(H, ojo * h)
    via = lambda t: por_puntos([(0, (0, 0, 0)), (0.4, (0, -2.0, SUBE + 0.3)), (1, (0, -TRAE, SUBE))], t)
    d = 0.5 / _q(DESCUELGA)

    def lleva(t):
        a = (via(min(t + d, 1)) - 2 * via(t) + via(max(t - d, 0))) / (d * DESCUELGA) ** 2
        return -m.c.masa[:, None] * a
    m.correr(DESCUELGA, lleva)
    F = len(m.X) - 1
    X += [x + via(f / F) for f, x in enumerate(m.X) if f]
    H = X[-1]
    medio = -5.0 - TRAE

    # El seno, por encima de la punta: de donde entra al ojo a donde sale, detrás de la aduja.
    i, j = int(round(404.5 / h)), int(round(430.5 / h))
    X += pasar_el_seno(H, i, j, _q(PASA))

    # Y sale por el ojo: la mano jala del chicote.
    m = Suelta(X[-1], 402.0)
    mano, fin = Mano(m), (m.n - 1) * m.h
    s0, p0 = fin - 6.0, m.c.x[m.nodo(fin - 6.0)].copy()
    p1 = np.array([-10.0, medio - 12.0, 203.0])

    def saca(t):
        mano.en(s0 + (417.0 - s0) * float(P.suave((t - 0.3) / 0.7)), por_puntos([(0, p0), (0.5, (-5, medio - 24, 196)), (1, p1)], t))
    m.correr(SACA, saca)
    X += m.X[1:]
    a1 = sigue("sacar el seno", m, a0)

    # Las vueltas al revés: la mano da la vuelta a la aduja, y las vueltas se despegan delante de ella.
    s = np.arange(306.0, 402.0, m.h)
    W = np.array([m.X[0][m.nodo(v)] for v in s])
    gira = np.unwrap(np.arctan2(W[:, 1] - medio, W[:, 0]))      # baja: las vueltas van con el reloj, vistas de arriba
    delante = math.radians(ADELANTE)
    g0 = math.atan2(p1[1] - medio, p1[0])
    g0 += 2 * math.pi * round((gira[-1] - delante - g0) / (2 * math.pi))
    g1 = gira[0] - delante
    g2 = g1 + math.radians(ULTIMA[1])
    total = DESHACE + ULTIMA[0]

    def en(g, baja=0.0):
        return np.array([ORBITA * math.cos(g), medio + ORBITA * math.sin(g),
                         float(np.interp(-(g + delante), -gira, W[:, 2])) + 3.0 - baja])

    def deshace(t):
        f = 0.25
        e = float((t * t / (2 * f) if t < f else t - f / 2) / (1 - f / 2))
        g = g0 + (g2 - g0) * e
        k = min(int(np.searchsorted(-gira, -(g + delante))), len(s) - 1)
        pasada = max(g - g1, 0.0) / (g2 - g1)
        p = en(g, 30.0 * float(P.suave(pasada))) + (p1 - en(g0)) * (1 - float(P.suave(t / 0.12)))
        if s[k] < m.hasta:
            m.sostiene(s[k])
        lejos = float(np.linalg.norm(p - m.c.x[m.nodo(s[k])]))
        mano.en(min(mano.s, s[k] + 1.03 * lejos + 0.3) if pasada == 0 else s[k] + 1.03 * lejos + 0.3 + 8.0 * pasada, p)
    n0 = len(m.X)
    m.correr(total, deshace)
    X += m.X[n0:]
    a2 = sigue("deshacer", m, a1)

    # Suelta los senos: la cuerda cae, y la mano corre hasta el chicote y lo deja en la tierra.
    m.sostiene(0)
    s1, q0 = mano.s, mano.p.copy()
    va = [(0, q0), (0.3, (-8, medio - 10, 100)), (0.55, (-10, medio - 20, 25)), (0.75, (0, medio - 32, 8)), (1, (20, -62, 1.2))]

    def jala(t):
        mano.en(s1 + (fin - 4.0 - s1) * float(P.suave(t / CORRE)), por_puntos(va, t))
    n0 = len(m.X)
    m.correr(CAE, jala)
    X += m.X[n0:]
    a3 = sigue("caer", m, a2)
    mano.suelta()
    n0 = len(m.X)
    m.correr(SE_ASIENTA)
    X += m.X[n0:]
    sigue("quedar", m, a3)
    return X, fases, fallas


ATRAVIESA = 0.8         # d: menos que esto entre dos cuerdas, y una entra en la otra (en la aduja en manojo, la aprobada, 0,93)
QUEDA = 2.0             # d/s: lo más que se mueve la cuerda cuando ya descansa en la tierra


def mas_juntas(X, h: float) -> tuple[float, int]:
    """Lo más cerca que quedan dos cuerdas de la forma X (nodos cada h), sin contar lo que sigue por la misma cuerda, y en qué nodo."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    salto = max(int(math.ceil(0.5 * math.pi / h)), 1)
    par = cKDTree(X).query_pairs(1.0 + h, output_type="ndarray")
    par = par[np.abs(par[:, 0] - par[:, 1]) > salto * 1.6]
    if not len(par):
        return math.inf, 0
    # Entre los tramos, no entre los nodos: de cada nodo al tramo que sigue y al que viene del otro.
    a, b = X[par[:, 0]], par[:, 1]
    out = np.full(len(par), math.inf)
    for d in (-1, 1):
        k = np.clip(b + d, 0, len(X) - 1)
        u = X[k] - X[b]
        t = np.clip(np.einsum("ij,ij->i", a - X[b], u) / np.maximum(np.einsum("ij,ij->i", u, u), 1e-12), 0, 1)
        out = np.minimum(out, np.linalg.norm(X[b] + t[:, None] * u - a, axis=1))
    i = int(np.argmin(out))
    return float(out[i]), int(par[i, 0])


def fina(X, n: int) -> np.ndarray:
    """La cuerda del motor (X) en n nodos parejos, por una curva suave que pasa por los suyos."""
    from scipy.interpolate import CubicSpline
    X = np.asarray(X, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    return parejos(CubicSpline(s, X)(np.linspace(0.0, s[-1], 3 * n)), n)


def armar(Xs: list, visible: list, fases: dict, fallas: list, h: float, sueltas: tuple) -> Escena33:
    """La escena con los cuadros de los pasos `Xs` (en la ficha; hasta `visible` d se ve cada uno), y `sueltas`, lo que da `soltar`."""
    n = len(Xs[0])
    F0 = fases[f"paso {PASOS}"][1] + 1
    en = np.asarray(EN_LA_TIERRA, float)
    X = [np.asarray(x, float) + en for x in Xs[:F0]]
    visible = [float(v) for v in visible[:F0]]
    fases = {k: v for k, v in fases.items() if v[1] < F0}
    Y, sigue, mal = sueltas
    fallas = list(fallas) + list(mal)
    nuevo, antes, fino = [], None, None
    for y in Y:                             # la quieta es la misma en todos sus cuadros
        if y is not antes:
            antes, fino = y, fina(y, n)
        nuevo.append(fino)
    X += nuevo
    visible += [(n - 1) * h] * len(nuevo)
    fases |= {k: (a + F0, b + F0) for k, (a, b) in sigue.items()}
    F = len(X)
    hs = P.largo(nuevo[0]) / (n - 1)

    # La cuerda no entra en la tierra ni en sí misma, mide siempre lo mismo y al final queda quieta.
    bajo = min(float(x[:, 2].min()) for x in nuevo)
    if bajo < P.SUELO - 0.1:
        fallas.append(f"la cuerda entra {P.SUELO - bajo:.2f} d en la tierra")
    cada = list(range(0, len(nuevo), 3)) + [len(nuevo) - 1]
    junta, donde = min((mas_juntas(nuevo[k], hs)[0], k + F0) for k in cada)
    if junta < ATRAVIESA:
        fallas.append(f"la cuerda se atraviesa: queda a {junta:.2f} d de sí misma en el cuadro {donde}")
    largos = np.array([P.largo(nuevo[k]) for k in cada])
    cambia = float(largos.max() / largos.min() - 1)
    if cambia > 0.02:
        fallas.append(f"la cuerda cambia de largo: {100 * cambia:.1f} %")
    k = min(12, len(nuevo) - 1)
    queda = float(np.linalg.norm(nuevo[-1] - nuevo[-1 - k], axis=1).max()) * P.FPS / k
    if queda > QUEDA:
        fallas.append(f"la cuerda no queda quieta en la tierra: se mueve a {queda:.1f} d/s")
    con_quiebre, peor = P.quiebres(X, {}, F, [("X", False)], atado=F0)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": F0, "bajo": round(bajo, 2),
               "mas_juntas": [round(junta, 2), donde], "largo": [round(float(largos.min()), 1), round(float(largos.max()), 1)],
               "alto_al_final": round(float(nuevo[-1][:, 2].max()), 1), "queda": round(queda, 2),
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, fallas + con_quiebre, medidas, visible=visible, h=h)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del adujado con los tramos del atado del video (`video.atar`)."""
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    if visible is None:
        raise ValueError("el atado del adujado no trae hasta dónde se ve la cuerda")
    return armar(Xs, visible, fases, fallas, h, soltar(colgada(Xs[-1]), aviso))
