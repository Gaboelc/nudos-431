"""La pieza de los troncos de la leña: el nudo que se ata encima de un tronco acostado y tira de él.

- `Lomo` pone la ficha encima del tronco: la mesa de la ficha se dobla sobre la corteza, baja por el costado y sigue por la
  tierra, y más allá de la testa la cuerda cuelga. No acerca dos cuerdas: a lo largo del tronco nada cambia, y de través la
  distancia se mide en el arco, por el eje de la cuerda.
- `Estira` alarga la ficha a lo largo del tronco, lejos del nudo: así crece una gaza hasta la punta del tronco. Solo separa,
  así que ningún cruce cambia y nada se acerca.
- `desde` reparte la cuerda otra vez cada `h`, fija en uno de sus puntos: lo que una gaza crece sale del firme, que corre.
- `ritmo` da el tiempo a unos cuadros: ninguno mueve la cuerda más de lo que la llevaría una mano.
- `aro` y `pata` son la gaza que ya abraza el tronco y tira de él.
- `juntas` revisa lo que hay entre la cuerda, el tronco y la tierra.

Unidades: diámetros (8 mm) y cuadros de 60 por segundo.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P

Z = np.array([0.0, 0.0, 1.0])
SUELO = P.SUELO
PIE = 5.0               # d: el radio con que la cuerda que baja por el costado del tronco dobla para seguir por la tierra
CANTO = 8.0             # d: el radio con que dobla la que pasa el canto de la testa
CAE = math.radians(40)  # y lo más que se inclina ahí
DOBLA = 2.5             # d: el radio con que dobla la pata tensa de una gaza al salir del nudo y al llegar a la corteza
CERCA = 0.93            # d: lo menos que puede haber entre dos cuerdas o entre una cuerda y el tronco (el motor deja 0,95)
DOBLA_MAX = 32.0        # grados: lo más que dobla la cuerda entre dos tramos al atar en su lugar (en los atados, 29)
ESPERA_S, TENSA_S, AVANZA_S, QUEDA_S = 0.25, 1.1, 3.9, 0.35     # s: del arrastre


def al_lado(C, k: int = 3) -> np.ndarray:
    """La dirección con que termina la curva C."""
    v = np.asarray(C[-1], float) - np.asarray(C[-1 - k], float)
    return v / np.linalg.norm(v)


def desde(C, s0: float, h: float, antes: int, despues: int) -> np.ndarray:
    """La curva C con sus nodos cada h, contados desde el punto que está a `s0` de su principio: `antes` nodos hacia el
    principio, ese punto y `despues` hacia el final. Tienen que caber."""
    C = np.asarray(C, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    q = s0 + np.arange(-antes, despues + 1) * h
    if q[0] < -1e-6 or q[-1] > s[-1] + 1e-6:
        raise ValueError(f"la cuerda no alcanza: va de 0 a {s[-1]:.0f} d y se piden de {q[0]:.0f} a {q[-1]:.0f}")
    return np.column_stack([np.interp(q, s, C[:, k]) for k in range(3)])


def parejos(C, n: int) -> np.ndarray:
    """La curva C con `n` nodos parejos, de punta a punta."""
    C = np.asarray(C, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    return np.column_stack([np.interp(np.linspace(0.0, s[-1], n), s, C[:, k]) for k in range(3)])


class Lomo:
    """La ficha encima del tronco `d` (sus datos en el lugar), con su punto `c` (x, y) arriba del medio y su −y hacia `tira`
    (de través al tronco, horizontal). Las coordenadas son las de la ficha: q, a lo largo (x − c); v, de través hacia
    `tira` (c − y), medido en la mesa; y z, la altura sobre la mesa."""

    def __init__(self, d: dict, c, tira):
        self.a, self.b = np.asarray(d["a"], float), np.asarray(d["b"], float)
        self.r = tuple(float(x) for x in d["r"])
        self.L = float(np.linalg.norm(self.b - self.a))
        self.w = (self.b - self.a) / self.L
        self.c = np.asarray(c, float)[:2]
        self.u = np.asarray(tira, float)
        x = np.cross(-self.u, Z)                          # hacia dónde va la x de la ficha
        self.va = 1.0 if x @ self.w > 0 else -1.0         # hacia la punta `b`, o hacia la `a`
        self.n = np.cross(self.w, self.u) * (1.0 if np.cross(self.w, self.u)[2] > 0 else -1.0)

    def punta(self, lado: int) -> tuple[float, np.ndarray]:
        """El radio y la testa del tronco del lado de la ficha `lado` (−1, la izquierda; 1, la derecha)."""
        return (self.r[1], self.b) if lado * self.va > 0 else (self.r[0], self.a)

    def eje(self, s):
        """El eje y el radio del tronco a `s` de su punta `a`, sin pasar de sus testas."""
        t = np.clip(np.asarray(s, float) / self.L, 0.0, 1.0)
        return self.a + t[..., None] * (self.b - self.a), self.r[0] + (self.r[1] - self.r[0]) * t

    def poner(self, q, v, z) -> np.ndarray:
        """Los puntos (q, v, z) de la ficha, en el mundo."""
        q, v, zeta = (np.asarray(x, float) for x in (q, v, np.asarray(z, float) - SUELO))
        s = self.L / 2 + self.va * q
        C, r = self.eje(s)
        R, zc = r + 0.5, C[:, 2]
        a, sg = np.abs(v), np.sign(v)
        alto = SUELO + PIE - zc                           # el centro del doblez del pie, desde el eje
        phi = np.arccos(np.clip(alto / (R + PIE), -1.0, 1.0))
        vf = (R + PIE) * np.sin(phi)
        t = a / np.maximum(R, 1e-9)
        psi = phi - np.clip((a - R * phi) / PIE, 0.0, phi)
        lat = np.where(a <= R * phi, (R + zeta) * np.sin(t),
                       np.where(a <= (R + PIE) * phi, vf - (PIE - zeta) * np.sin(psi), vf + a - (R + PIE) * phi))
        up = np.where(a <= R * phi, (R + zeta) * np.cos(t),
                      np.where(a <= (R + PIE) * phi, alto - (PIE - zeta) * np.cos(psi), SUELO + zeta - zc))
        X = C + (sg * lat)[:, None] * self.u + np.zeros_like(C)
        X[:, 2] = zc + up
        # Más allá de la testa: lo de arriba cuelga del canto; lo que ya va por la tierra sigue derecho.
        pasa = np.maximum(-s, 0.0) + np.maximum(s - self.L, 0.0)
        k = pasa > 0
        if k.any():
            e = pasa[k]
            H = R[k] + zc[k] - SUELO
            peso = np.clip((X[k, 2] - zeta[k] - SUELO) / H, 0.0, 1.0)
            sale, baja, alfa = _cuelga(e, H)
            hacia = np.where(s[k] > self.L, 1.0, -1.0)[:, None]
            X[k] += (peso * (sale + zeta[k] * np.sin(alfa)))[:, None] * hacia * self.w
            X[k] += ((1 - peso) * e)[:, None] * hacia * self.w * [1.0, 1.0, 0.0]
            X[k, 2] -= peso * (baja + zeta[k] * (1 - np.cos(alfa)))
        return X

    def llevar(self, X, estira=None) -> np.ndarray:
        """La cuerda X de la ficha en el mundo, con su x estirada (`Estira`)."""
        X = np.asarray(X, float)
        q = X[:, 0] - self.c[0]
        return self.poner(q if estira is None else estira(q), self.c[1] - X[:, 1], X[:, 2])


def _cuelga(e, H):
    """La cuerda que pasa la testa: a `e` d del canto, lo que sale, lo que baja (nunca más que hasta la tierra, `H` más abajo)
    y su inclinación. Dobla con radio `CANTO` hasta `CAE` y sigue derecha: la sostiene la mano que la pasa, y derecha hacia
    abajo se pegaría con la que baja por el costado."""
    t = np.minimum(e / CANTO, CAE)
    resto = np.maximum(e - CANTO * CAE, 0.0)
    baja = CANTO * (1 - np.cos(t)) + resto * math.sin(CAE)
    return CANTO * np.sin(t) + resto * math.cos(CAE), np.minimum(baja, H), t


class Estira:
    """Lo que se corre la x de la ficha a cada lado del nudo: lista de (desde, hasta, cuánto) por lado, de adentro hacia
    afuera: cada tramo se corre entero, sin cambiar de forma, y entre uno y otro la cuerda se estira. La última, hasta el
    final."""

    def __init__(self, izquierda, derecha):
        self.lados = {-1: list(izquierda), 1: list(derecha)}

    def __call__(self, q) -> np.ndarray:
        q = np.asarray(q, float)
        out = q.copy()
        for lado, partes in self.lados.items():
            x = lado * q
            corre = np.zeros_like(x)
            fin, de = partes[0][0], 0.0
            for a, b, cuanto in partes:
                corre += (cuanto - de) * P.suave((x - fin) / max(a - fin, 1e-9)) if cuanto != de else 0.0
                fin, de = b, cuanto
            out += np.where(x > 0, lado * corre, 0.0)
        return out


def ritmo(mide, n: int, lleva: float, aprisa: float, junta: float = 6.0) -> np.ndarray:
    """Los cuadros (con decimales) de una fuente de `n` cuadros que se ven a 60 por segundo: `mide(k)` es lo más que se
    mueve la cuerda del cuadro k al siguiente; la llevan a `lleva` d/s como mucho y a `aprisa` veces la velocidad de la
    fuente como mucho, con los cambios de velocidad repartidos en `junta` cuadros."""
    dura = np.array([max(1.0 / aprisa, mide(k) / (lleva / P.FPS)) for k in range(n - 1)])
    m = int(3 * junta)
    g = np.exp(-0.5 * (np.arange(-m, m + 1) / junta) ** 2)
    dura = np.convolve(np.pad(dura, m, mode="edge"), g / g.sum(), mode="valid")
    t = np.concatenate([[0.0], np.cumsum(dura)])
    F = max(int(math.ceil(t[-1])), 1)
    return np.interp(np.linspace(0.0, t[-1], F + 1), t, np.arange(n))


# --------------------------------------------------------------------------
# La gaza que ya abraza el tronco
# --------------------------------------------------------------------------
def aro(lomo: Lomo, s: float, nudo, n: int = 160) -> np.ndarray:
    """La parte de la gaza que toca el tronco a `s` de su punta `a`, con el nudo en `nudo`: del punto de arriba donde la pata
    deja la corteza, por detrás, hasta el de abajo. Va de través al tronco, tensa hacia el nudo."""
    C, r = lomo.eje(np.array([s]))
    C, R = C[0], float(r[0]) + 0.5
    p = np.asarray(nudo, float) - C
    x, y = float(p @ lomo.u), float(p @ lomo.n)
    if math.hypot(x, y) <= R:
        raise ValueError("el nudo queda dentro del tronco")
    t0, al = math.atan2(y, x), math.acos(R / math.hypot(x, y))
    t = np.linspace(t0 + al, t0 - al + 2 * math.pi, n)[:, None]
    return C + R * (np.cos(t) * lomo.u + np.sin(t) * lomo.n)


def apoyada(z, ancho: float) -> np.ndarray:
    """La altura de una cuerda que no baja de la tierra: la que llegaría a menos de `ancho` se acuesta doblando, sin esquina (con
    0, en seco)."""
    a = np.asarray(z, float) - SUELO
    if ancho <= 0:
        return SUELO + np.maximum(a, 0.0)
    return SUELO + np.where(a > ancho, a, np.maximum(a + ancho, 0.0) ** 2 / (4 * ancho))


def pata(p, tp, q, tq, largo: float | None = None, comba=(0.0, 0.0, -1.0), radio: float = DOBLA, n: int = 200,
         apoya: float = 0.0) -> np.ndarray:
    """La pata de una gaza, de p (saliendo hacia tp) a q (llegando hacia tq): derecha, con las puntas dobladas con `radio`.
    Con `largo`, floja: con ese largo, combada hacia `comba`. Nunca baja de la tierra (`apoyada`, con `apoya`)."""
    p, tp, q, tq = (np.asarray(x, float) for x in (p, tp, q, tq))
    d = (q - p) / np.linalg.norm(q - p)
    for _ in range(12):
        A, pa, _ = P.arco(p, tp, d, radio)
        B, qb, _ = P.arco(q, -tq, -d, radio)
        d = (qb - pa) / np.linalg.norm(qb - pa)
    recta = P.unir(A, np.linspace(pa, qb, n), B[::-1])
    recta[:, 2] = np.maximum(recta[:, 2], SUELO)
    if largo is None:
        return recta
    sobra = largo - P.largo(recta)
    if sobra < -0.05:
        raise ValueError(f"la pata mide {largo:.1f} d y no alcanza: de punta a punta hay {largo - sobra:.1f}")
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(recta, axis=0), axis=1))])
    t = (s / s[-1])[:, None]
    forma = 16 * (t * (1 - t)) ** 2 * np.asarray(comba, float)

    def con(k):
        C = recta + k * forma
        C[:, 2] = apoyada(C[:, 2], apoya)
        # Las puntas ya están donde van: no se alzan por apoyarse.
        C[:, 2] += (recta[:, 2] - C[:, 2]) * (1.0 - P.suave(s / 6.0) * P.suave((s[-1] - s) / 6.0)) if apoya else 0.0
        return C
    a, b = 0.0, 2.0
    while P.largo(con(b)) < largo and b < 200:
        b *= 1.5
    for _ in range(40):
        m_ = (a + b) / 2
        a, b = (m_, b) if P.largo(con(m_)) < largo else (a, m_)
    return con(a)


def arrastre(avanza: float) -> list[tuple[float, float]]:
    """El arrastre del tronco, cuadro por cuadro: cuánto se tensó la cuerda (0 a 1) y lo que avanzó el tronco, hasta `avanza` d."""
    from .levantar import suave
    n = int(round((ESPERA_S + 0.9 * TENSA_S + AVANZA_S + QUEDA_S) * P.FPS))
    return [(float(P.suave((t - ESPERA_S) / TENSA_S)), avanza * float(suave((t - ESPERA_S - 0.9 * TENSA_S) / AVANZA_S)))
            for t in np.arange(n + 1) / P.FPS]


# --------------------------------------------------------------------------
# Las revisiones
# --------------------------------------------------------------------------
def entre_cuerdas(X, h: float, vecinos: float = 2.0) -> float:
    """Lo menos que hay entre dos pedazos de la cuerda X que están a más de `vecinos` d a lo largo."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    pares = cKDTree(X).query_pairs(1.0, output_type="ndarray")
    pares = pares[np.abs(pares[:, 0] - pares[:, 1]) * h > vecinos]
    if not len(pares):
        return 1.0
    # De nodo a tramo: con los nodos cada h, dos cuerdas que se cruzan quedan más cerca que sus nodos.
    i, j = pares.T
    peor = np.inf
    for A, B in ((i, j), (j, i)):
        for d in (-1, 1):
            k = np.clip(B + d, 0, len(X) - 1)
            e = X[k] - X[B]
            t = np.clip(np.einsum("ij,ij->i", X[A] - X[B], e) / np.maximum(np.einsum("ij,ij->i", e, e), 1e-12), 0.0, 1.0)
            peor = min(peor, float(np.linalg.norm(X[A] - X[B] - t[:, None] * e, axis=1).min()))
    return peor


def al_tronco(X, d: dict, M=None) -> float:
    """Lo menos que hay de la cuerda X a la corteza y a las testas del tronco `d`, movido con la matriz M: de su eje a la
    madera; menos de 0, adentro."""
    X = np.asarray(X, float)
    if M is not None:
        X = (X - M[:3, 3]) @ M[:3, :3]
    a, b = np.asarray(d["a"], float), np.asarray(d["b"], float)
    L = float(np.linalg.norm(b - a))
    w = (b - a) / L
    s = (X - a) @ w
    lejos = np.linalg.norm(X - a - s[:, None] * w, axis=1)
    r = d["r"][0] + (d["r"][1] - d["r"][0]) * np.clip(s / L, 0.0, 1.0)
    dr, ds = lejos - r, np.maximum(-s, s - L)
    fuera = np.hypot(np.maximum(dr, 0.0), np.maximum(ds, 0.0))
    return float(np.where((dr < 0) & (ds < 0), np.maximum(dr, ds), fuera).min())


def juntas(X, h: float, d: dict | None = None, Ms=None, de: int = 0, cada: int = 1) -> tuple[list[str], dict]:
    """Las fallas de la cuerda en los cuadros de `de` en adelante: dos pedazos a menos de `CERCA`, la cuerda metida en el
    tronco `d` (con sus matrices `Ms`) o en la tierra. Y lo peor de cada cosa, con su cuadro."""
    peor = {"cuerdas": (1.0, 0), "tronco": (9.0, 0), "tierra": (9.0, 0)}
    for k in range(de, len(X), cada):
        mide = {"cuerdas": entre_cuerdas(X[k], h), "tierra": float(np.min(np.asarray(X[k])[:, 2]))}
        if d is not None:
            mide["tronco"] = al_tronco(X[k], d, None if Ms is None else Ms[k])
        for n, v in mide.items():
            if v < peor[n][0]:
                peor[n] = (round(v, 3), k)
    fallas = []
    for n, menos in (("cuerdas", CERCA), ("tronco", CERCA / 2), ("tierra", CERCA / 2)):
        if peor[n][0] < menos:
            que = {"cuerdas": "dos pedazos de cuerda quedan", "tronco": "la cuerda queda", "tierra": "la cuerda queda"}[n]
            de_que = {"cuerdas": "uno de otro", "tronco": "de la madera", "tierra": "de la tierra"}[n]
            fallas.append(f"{que} a {peor[n][0]:.2f} d {de_que}, en el cuadro {peor[n][1]}")
    return fallas, peor
