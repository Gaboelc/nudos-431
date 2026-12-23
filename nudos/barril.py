"""La guía propia de la eslinga de barril (no-atan, 22 dic): las poses del video y cómo se pasa de una a otra.

Con las guías de siempre, toda la cuerda de más iba en el chicote: en cada paso, la cuerda corría de 4 a 14 d por debajo
del barril, y en el 4, el chicote recorría el nudo otra vez. Aquí la de más va repartida entre las dos puntas («igual de
largos», dice la ficha), y el centro de la cuerda queda quieto bajo el centro del barril desde el paso 1.

Cada cuadro es una cuerda entera, tendida desde el centro hacia cada punta: la forma sale de una curva que cambia de a
poco, y lo que gana o pierde sale de la punta que cuelga (`_tender`). Nunca falta ni sobra cuerda, así que no se arruga.

- Paso 2 (`medio_nudo`): la mano lleva el firme por la tapa hacia la derecha; la otra levanta la punta del chicote, la
  pasa por encima del firme, la mete por debajo de él a la izquierda y tira. Lo que falta por pasar cuelga por detrás, por
  donde ya colgaba, y se acorta: no sube en un lazo.
- Paso 3 (`abrir`): el medio nudo se abre sobre la tapa y las puntas que cuelgan dan la cuerda.
- Paso 4 (`bajar`): el anillo pasa el borde y baja por el costado, los dos lados a la vez, y después las puntas suben por
  fuera.

El error de la ficha (las asas sin enganchar) no sale de aquí: con un cruce al revés, la punta tendría que salir y volver a
entrar, y en esta guía la cuerda se atraviesa.

El nudo queda igual al darle media vuelta alrededor del eje del barril, así que cada mitad de la cuerda, del centro a su
punta, se mira como la del chicote: la del firme, girada (`_mitades`). Todo en diámetros.
"""
from __future__ import annotations

import dataclasses
import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

from .anfitrion import Barril
from .spec import CANTO_BARRIL

MEDIA = np.array([-1.0, -1.0, 1.0])     # media vuelta alrededor del eje del barril
FINO = 0.05             # d: cada cuánto van los puntos de una curva antes de tender la cuerda por ella
CUELGA = 7.0            # d del eje: por dónde baja la punta que cuelga del borde de la tapa
EN_TAPA = 5.3           # d del eje: hasta aquí, lo que pasa por la tapa; más allá, lo que cuelga
REDONDO = 0.8           # d: lo que se suaviza la curva donde dobla en el borde
MESA_R = 2.5            # d: el radio con que la punta que cuelga se acuesta en la mesa
VEL = 9.0               # d/s: la mano
VEL_PASAR = 4.0         # d/s: y mientras la punta pasa por debajo de la otra cuerda


class Ligero(Barril):
    """El barril con la malla justa para el motor. La de siempre lleva un punto cada 0,25 d también en lo recto del
    perfil (85 anillos), y el roce con el barril se llevaba nueve décimas del tiempo de cada prueba. Solo con las
    esquinas y los bordes redondos (12 anillos), la superficie es la misma y cada cuadro tarda menos de la mitad. La ficha
    sigue con la de siempre, para que no cambien los modelos guardados."""

    def mallas_motor(self, adentro: float) -> list:
        from .fisica.solidos import ARCO, revolucion
        _, r, z, _ = self._contorno(CANTO_BARRIL - adentro, paso=ARCO)
        P = np.column_stack([r, z])
        u, v = P[1:-1] - P[:-2], P[2:] - P[1:-1]
        dobla = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) > 1e-9
        return [revolucion(P[np.r_[True, dobla, True]], (0, 0, 0), (0, 0, 1))]


def tramo(A, B, sol):
    """La guía del paso A al B (`animar._tramo_atado`)."""
    from .lazos import _armar
    fases = {2: medio_nudo, 3: abrir, 4: bajar}[B.n](A, B, sol)
    cuadros = [G for i, (_, F) in enumerate(fases) for G in (F if i == 0 else F[1:])]
    tr = _armar(A, B, cuadros, fases[0][0])
    n, de = 0, {}
    for nombre, F in fases:
        de[nombre] = (n if n == 0 else n + 1, n + len(F) - 1)
        n += len(F) - 1
    tr.fases = {**de, "asentar": tr.fases["asentar"]}
    return tr


def _densa(P) -> np.ndarray:
    """La poligonal P con un punto cada FINO."""
    P = np.asarray(P, float)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = np.linspace(0.0, L[-1], max(2, int(math.ceil(L[-1] / FINO)) + 1))
    return np.column_stack([np.interp(u, L, P[:, k]) for k in range(3)])


def _tender(C, h: float, n: int) -> np.ndarray:
    """n nodos cada h a lo largo de la curva C, desde su comienzo; si es corta, sigue derecho."""
    C = np.asarray(C, float)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    s = np.arange(n) * h
    G = np.column_stack([np.interp(s, L, C[:, k]) for k in range(3)])
    mas = s > L[-1]
    if mas.any():
        t = C[-1] - C[-3]
        G[mas] = C[-1] + (s[mas] - L[-1])[:, None] * t / np.linalg.norm(t)
    return G


def _rampa(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _mitades(X):
    """La mitad del firme, girada media vuelta, y la del chicote, cada una del centro a su punta."""
    c = (len(X) - 1) // 2
    return X[c::-1] * MEDIA, X[c:].copy()


def _juntar(F, C) -> np.ndarray:
    return np.vstack([(F * MEDIA)[:0:-1], C])


# ==========================================================================
# Las poses
# ==========================================================================
def _colgar(C, largo: float, sol, rumbo=None) -> np.ndarray:
    """La curva C (del centro hacia la punta) y `largo` d más, que cuelgan: siguen por la tapa hasta el borde, bajan
    derecho y se acuestan en la mesa. Con `rumbo`, C termina subiendo por el costado: pasa el borde y va hacia allá."""
    p, t, P = C[-1], C[-1] - C[-3], []
    if rumbo is None:
        d = t[:2] / np.hypot(*t[:2])
    else:
        r, d = p[:2] / np.hypot(*p[:2]), np.asarray(rumbo, float)
        P = [np.r_[r * sol.rb, sol.ztapa + 0.2], np.r_[r * DOBLA_EN, sol.ztapa + 0.1]]
    q, fuera = _al_borde(P[-1] if P else p, d)
    return _seguir(C, P + [np.r_[q, sol.ztapa]], fuera, largo, sol)


def _al_borde(p, d):
    """Por dónde pasa el borde la cuerda que sigue por la tapa desde p hacia d, y hacia dónde se acuesta después."""
    a = np.asarray(p)[:2]
    b = float(a @ d)
    q = a + (-b + math.sqrt(b * b - a @ a + CUELGA ** 2)) * d
    fuera = q / np.hypot(*q) + d
    return q, fuera / np.hypot(*fuera)


def _seguir(C, P: list, fuera, largo: float, sol) -> np.ndarray:
    """La curva C y `largo` d más: por los puntos P, redondeando las esquinas, y desde el último cuelga derecho hasta la
    mesa, donde se acuesta hacia `fuera`."""
    p, q = C[-1], P[-1][:2]
    P = P + [np.r_[q + MESA_R * (1 - math.cos(a)) * fuera, 0.5 + MESA_R * (1 - math.sin(a))]
             for a in np.linspace(0.0, math.pi / 2, 9)] + [np.r_[q + 60.0 * fuera, 0.5]]
    antes = C[-min(len(C) - 1, int(3.0 / np.linalg.norm(C[1] - C[0]))):-1]
    n0 = len(_densa(np.vstack([antes, p[None]]))) - 1
    D = _densa(np.vstack([antes, p[None], P]))
    n0 = int(np.argmin(np.linalg.norm(D[:n0 + 20] - p, axis=1)))
    D = D[:n0 + int((largo + 3.0) / FINO)]
    w = _rampa((np.arange(len(D)) - n0) * FINO)[:, None]
    G = (D + w * (gaussian_filter1d(D, REDONDO / FINO, axis=0, mode="nearest") - D))[n0:]
    libre = np.arange(len(G)) > 5
    for _ in range(6):
        sol.empujar(G, libre)
        G[5:, 2] = np.maximum(G[5:, 2], 0.5)
        G[1:-1] += 0.25 * (G[:-2] + G[2:] - 2 * G[1:-1]) * libre[1:-1, None]
    return np.vstack([_densa(C)[:-1], G])


# En el paso 1, el chicote cruza la tapa por el fondo, hacia la izquierda y un poco hacia atrás: entre él y el firme del
# paso 2 tiene que caber la cuerda que vuelve (`_pasar_chicote`).
RUMBO = np.array([-math.cos(math.radians(22)), math.sin(math.radians(22))])
DOBLA_EN = 5.0          # d del eje: y dobla hacia allá aquí, ya sobre la tapa


def repartir(poses: list, sol) -> list:
    """Las poses del video con la cuerda de más repartida entre las dos puntas, que cuelgan del borde de la tapa. En el
    paso 1, cada punta cruza la tapa por su lado, por donde no estorba a la otra en el paso 2."""
    out = []
    for p in poses:
        N, h = len(p.X), p.h
        mas = max(0.0, (N - 1) * h - p.largo) / 2
        if mas > 0.3:
            n = (N + 1) // 2
            s = np.arange(n) * h
            medio = p.largo / 2
            F = np.asarray(p.ficha, float)
            u = np.arange(len(F)) * p.h_ficha
            mitad = []
            for lado in (-1, 1):
                en = medio + lado * np.r_[s[s < medio - 1e-9], medio]
                C = np.column_stack([np.interp(en, u, F[:, k]) for k in range(3)])
                C = _colgar(C if lado > 0 else C * MEDIA, mas, sol, RUMBO if p.n == poses[0].n else None)
                mitad.append(_tender(C, h, n))
            p = dataclasses.replace(p, X=_juntar(*mitad), encima=False)
        q = dataclasses.replace(p, o=mas, cola=mas)
        if p.resaltado and mas > 0:
            # Lo resaltado hasta una punta de la ficha va hasta la de la cuerda (`poses_video`).
            a, b = (x - p.o for x in p.resaltado)
            q.resaltado = (0.0 if a < p.h_ficha else a + mas, (N - 1) * h if b > p.largo - p.h_ficha else b + mas)
        out.append(q)
    return out


# ==========================================================================
# De una pose a la otra
# ==========================================================================
def _cuadros(forma, B, vel, n: int = 240) -> list:
    """Los nodos de la mitad (o de la cuerda) en cada cuadro: `forma(w)`, de w 0 a 1, sin que ningún nodo pase de
    `vel(w)`, y con la partida y la llegada suaves."""
    from . import animar as an
    w = np.linspace(0.0, 1.0, n + 1)
    F = [forma(x) for x in w]
    d = np.array([float(np.max(np.linalg.norm(b - a, axis=1))) for a, b in zip(F[:-1], F[1:])])
    D = np.r_[0.0, np.cumsum(np.maximum(d, 1e-6))]
    return [forma(float(np.interp(x, D, w))) for x in an._recorrido_largo(0.0, float(D[-1]), lambda x: vel(float(np.interp(x, D, w))))]


def _exacta(forma, a, b):
    """La misma forma, que empieza justo en a y termina justo en b (las diferencias son de centésimas)."""
    da, db = a - forma(0.0), b - forma(1.0)
    return lambda w: forma(w) + (1 - _rampa(w / 0.3)) * da + _rampa((w - 0.7) / 0.3) * db


SUBE = (1.5, 5.0, 9.0, 10.6, 11.3)       # d: las alturas en que se emparejan dos poses donde la cuerda sube al borde


def _sube(X, h: float, alturas=SUBE) -> list:
    """A qué distancia del centro pasa la mitad X por esas alturas, al subir por el costado hasta la tapa."""
    out = []
    for z in alturas:
        i = int(np.argmax(X[:, 2] > z))
        out.append((i - 1 + (z - X[i - 1, 2]) / (X[i, 2] - X[i - 1, 2])) * h)
    return out


def _cruces_de(P, Q, h: float, plano=lambda X: X[:, :2]) -> list:
    """Dónde se cruzan la mitad P y la otra, Q (girada, como la da `_mitades`), vistas en `plano`: la distancia al
    centro por P, en orden."""
    from .anfitrion import cruces_2d
    X = np.vstack([plano(P), plano(Q * MEDIA)])
    vale = np.r_[P[:-1, 2] > 5.0, False, Q[:-1, 2] > 5.0]
    return sorted(float(sa) for sa, sb, *_ in cruces_2d(X, vale, h) if sa < len(P) * h <= sb)


def _medio_firme(a, b, h: float, largo_b: float, sol):
    """El firme en el paso 2, de `a` a `b`: la mano lo lleva por la tapa, y la punta que cuelga va con él."""
    r = np.hypot(a[:, 0], a[:, 1])
    s = np.arange(len(a)) * h
    sa, sb = _sube(a, h)[-1], _sube(b, h)[-1]
    arriba = (a[:, 2] > sol.ztapa - 0.2) & (r < EN_TAPA)
    s1 = float(s[np.flatnonzero(arriba)[-1]])
    u = np.linspace(0.0, 1.0, 200)
    P = np.column_stack([np.interp(sa + u * (s1 - sa), s, a[:, k]) for k in range(3)])
    Q = np.column_stack([np.interp(sb + u * (largo_b / 2 - sb), s, b[:, k]) for k in range(3)])
    n = int(np.searchsorted(s, min(sa, sb) - 0.2))
    total = s[-1]

    def forma(w):
        C = np.vstack([(1 - w) * a[:n] + w * b[:n], (1 - w) * P + w * Q])
        L = float(np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1)))
        return _tender(_colgar(C, total - L, sol), h, len(a))
    return _exacta(forma, a, b)


def _abre(a, b, ca, cb, largo_a: float, largo_b: float, h: float, sol):
    """Una mitad en el paso 3. `ca` y `cb`: dónde cruza a la otra en las dos poses."""
    s = np.arange(len(a)) * h
    lleva = PchipInterpolator([0.0, *_sube(a, h), *ca, largo_a / 2], [0.0, *_sube(b, h), *cb, largo_b / 2])
    u = np.linspace(0.0, largo_a / 2, 400)
    P = np.column_stack([np.interp(u, s, a[:, k]) for k in range(3)])
    Q = np.column_stack([np.interp(lleva(u), s, b[:, k]) for k in range(3)])

    def forma(w):
        C = (1 - w) * P + w * Q
        L = float(np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1)))
        return _tender(_colgar(C, s[-1] - L, sol), h, len(a))
    return _exacta(forma, a, b)


def abrir(A, B, sol) -> list:
    """Los cuadros del paso 3: los dos lados a la vez."""
    h = B.h
    (fa, ca), (fb, cb) = _mitades(A.X), _mitades(B.X)
    F = _abre(fa, fb, _cruces_de(fa, ca, h), _cruces_de(fb, cb, h), A.largo, B.largo, h, sol)
    C = _abre(ca, cb, _cruces_de(ca, fa, h), _cruces_de(cb, fb, h), A.largo, B.largo, h, sol)
    return [("abrir", _cuadros(lambda w: _juntar(F(w), C(w)), B, lambda w: VEL / 2))]


def _curva_lisa(C, desde: int, hasta: int, redondo: float = 0.5) -> np.ndarray:
    """C (un punto cada FINO), suavizada entre los puntos `desde` y `hasta`, y sin cambiar fuera de ahí."""
    i = np.arange(len(C))
    w = _rampa(np.minimum(i - desde, hasta - i) * FINO / 1.0)[:, None]
    return C + w * (gaussian_filter1d(C, redondo / FINO, axis=0, mode="nearest") - C)


VUELVE = 2.65           # d: la y por la que vuelve la cuerda sobre la tapa, a 1 d de lo más alto del firme
DOBLEZ = 1.4            # lo que se abre la curva que va de ahí al cruce por encima del firme
DESDE_X = 0.0           # d: la x en que empieza esa curva
CORTO_X = -2.0          # d: el seno, cuando se acorta hasta esta x, ya está sobre la tapa y se deshace
ANTES = 1.0             # d: antes del cruce por encima del firme, la punta ya va por el camino del paso 2


def _pasar_chicote(a, b, cb, h: float, sol):
    """El chicote en el paso 2, desde la tapa hasta su lugar: la punta va por el camino del paso, por encima del firme y
    después por debajo, y lo que falta por pasar cuelga por detrás en un seno (dos piernas, por donde colgaba la punta)
    que se acorta. Da la forma según e, lo que el seno tiene de largo desde el borde, y el e del comienzo."""
    s = np.arange(len(a)) * h
    s0, sb = _sube(a, h)[-1], _sube(b, h)[-1]
    base = _densa(a[s <= s0])
    ida = _densa(np.column_stack([np.interp(np.arange(s0, s[-1], FINO), s, a[:, k]) for k in range(3)]))
    llega = np.column_stack([np.interp(np.arange(cb[0] - ANTES, s[-1], FINO), s, b[:, k]) for k in range(3)])
    # La otra pierna vuelve por la tapa más cerca del centro, y baja por su propio lugar del borde.
    x0 = float(ida[int(1.5 / FINO), 0])
    x = np.linspace(x0, -4.0, 100)
    recta = np.column_stack([x, VUELVE - 0.1 * np.minimum(x, 0.0), np.full(100, sol.ztapa)])
    vuelta = _colgar(recta, 30.0, sol)

    def en(C, x):
        return np.array([np.interp(x, np.arange(len(C)) * FINO, C[:, k]) for k in range(3)])

    def rumbo(e):
        t = en(ida, e + 0.2) - en(ida, e - 0.2)
        return t / np.linalg.norm(t)

    # Qué punto de la otra pierna queda justo enfrente de cada uno de esta.
    ee = np.arange(1.0, 22.0, 0.25)
    enfrente = []
    for e in ee:
        d = vuelta - en(ida, e)
        cerca = np.linalg.norm(d, axis=1) < 5.0
        enfrente.append(float(np.argmin(np.abs(d @ rumbo(e)) + 1e3 * ~cerca)) * FINO)
    enfrente = np.maximum.accumulate(gaussian_filter1d(np.array(enfrente), 2.0, mode="nearest"))
    # De la pierna de vuelta al camino del paso: dobla hacia el cruce por encima del firme.
    t1 = llega[4] - llega[0]
    t1 /= np.linalg.norm(t1)

    def dobla(p, t):
        from .animar import _hermite
        d = DOBLEZ * float(np.linalg.norm(llega[0] - p))
        return _hermite(p, llega[0], d * t, d * t1, 80)

    def seno(e):
        """Del borde al camino del paso, con el seno hasta e."""
        e2 = float(np.interp(e, ee, enfrente))
        p, q, t = en(ida, e), en(vuelta, e2), rumbo(e)
        f = np.linspace(-math.pi / 2, math.pi / 2, 40)[:, None]
        r = float(np.linalg.norm(p - q)) / 2
        U = (p + q) / 2 + (p - q) / 2 * -np.sin(f) + r * np.cos(f) * t
        v = vuelta[:int(e2 / FINO)][::-1]
        v = v[v[:, 0] < DESDE_X] if len(v) else v
        fin = v[-1] if len(v) else U[-1]
        return np.vstack([ida[:int(e / FINO)], U, v, dobla(fin, np.array([1.0, 0.0, 0.0]))])
    e_corto = float(np.argmax(ida[:, 0] < CORTO_X)) * FINO
    directo = _densa(np.column_stack([np.interp(np.arange(sb, cb[0] - ANTES, FINO), s, b[:, k]) for k in range(3)]))

    def forma(e):
        Q = _densa(seno(max(e, e_corto)))
        if e < e_corto:                # el seno ya está sobre la tapa: se deshace hacia el camino del paso
            w = float(_rampa(1.0 - e / e_corto))
            u = np.linspace(0.0, 1.0, 400)
            Q = _densa((1 - w) * np.column_stack([np.interp(u, np.linspace(0, 1, len(Q)), Q[:, k]) for k in range(3)])
                       + w * np.column_stack([np.interp(u, np.linspace(0, 1, len(directo)), directo[:, k]) for k in range(3)]))
        C = np.vstack([base, Q, llega])
        n = len(base) + len(Q)
        C = _curva_lisa(_densa(C), len(base) - 10, n + 10)
        toca = (np.arange(len(C)) > len(base) - 10) & (np.arange(len(C)) < n)
        for _ in range(4):
            sol.empujar(C, toca)
            C[1:-1] += 0.3 * (C[:-2] + C[2:] - 2 * C[1:-1]) * toca[1:-1, None]
        return _tender(C, h, len(a))

    # El comienzo: la punta apenas sobre la tapa.
    def punta(e):
        G = forma(e)
        return float(G[-1, 0])
    e1 = next(e for e in np.arange(8.0, 20.0, 0.05) if len(base) * FINO + 2 * e > s[-1] and punta(e) < -2.0)
    return forma, float(e1)


def _girar_punta(a, b, h: float, desde: float, fuera):
    """De la mitad `a` a la `b`, que solo cambian después de `desde`: la mano lleva la punta por `fuera` hacia arriba. La
    dirección de cada tramo gira en el plano parado que mira hacia allá, así que la cuerda mide siempre lo mismo."""
    i0 = int(desde / h)
    fuera = np.append(np.asarray(fuera, float)[:2] / np.hypot(*fuera[:2]), 0.0)
    ejes = np.array([fuera, [0.0, 0.0, 1.0], [-fuera[1], fuera[0], 0.0]])

    def partes(X, cerca):
        """El largo de cada tramo, lo que va de lado y el giro en el plano, en la vuelta de `cerca`."""
        t = np.diff(X[i0:], axis=0)
        l = np.linalg.norm(t, axis=1)
        e = (t / l[:, None]) @ ejes.T
        bien = np.flatnonzero(np.hypot(e[:, 0], e[:, 1]) > 0.25)
        g = np.interp(np.arange(len(e)), bien, np.unwrap(np.arctan2(e[bien, 1], e[bien, 0])))
        return l, e[:, 2], g + 2 * math.pi * round((cerca - float(np.median(g))) / (2 * math.pi))
    (la, ea, ga), (lb, eb, gb) = partes(a, -0.25 * math.pi), partes(b, 0.65 * math.pi)

    def forma(w):
        lado, g = (1 - w) * ea + w * eb, (1 - w) * ga + w * gb
        plano = np.sqrt(np.maximum(0.0, 1 - lado ** 2))
        t = np.column_stack([plano * np.cos(g), plano * np.sin(g), lado]) @ ejes
        X = (1 - w) * a + w * b
        X[i0 + 1:] = X[i0] + np.cumsum(((1 - w) * la + w * lb)[:, None] * t, axis=0)
        return X
    return _exacta(forma, a, b)


def medio_nudo(A, B, sol) -> list:
    """Los cuadros del paso 2: el firme va a su lugar, la punta del chicote se levanta hasta la tapa y pasa."""
    h = B.h
    (fa, c0), (fb, cb) = _mitades(A.X), _mitades(B.X)
    firme = _medio_firme(fa, fb, h, B.largo, sol)
    # Lo que va por debajo y sube por el costado va con lo del paso 2 (centésimas, por cómo se asienta cada ficha).
    ca = c0 + (1 - _rampa((np.arange(len(c0)) * h - 11.0) / 4.0))[:, None] * (cb - c0)
    cruza = _cruces_de(cb, fb, h)
    pasa, e1 = _pasar_chicote(ca, cb, cruza, h, sol)
    c1 = pasa(e1)
    levanta = _girar_punta(ca, c1, h, _sube(ca, h)[-1] + 3.0, _mitades(A.X)[1][-1] - ca[int(0.75 * len(ca))])
    pasa_w = _exacta(lambda w: pasa(e1 * (1 - w)), c1, cb)

    def vel(w):
        """Despacio mientras la punta pasa por encima del firme y por debajo."""
        return VEL_PASAR if lento[0] < w < lento[1] else VEL
    # Dónde va la punta por el camino del paso: el e en que llega a cada cruce.
    ee = np.linspace(0.0, 1.0, 101)
    puntas = np.array([pasa_w(w)[-1] for w in ee])
    lento = [float(ee[int(np.argmin(np.linalg.norm(puntas - cb[int(round(x / h))], axis=1)))])
             for x in (cruza[0] - 1.0, cruza[1] + 2.5)]
    a = _cuadros(lambda w: _juntar(firme(w), c0 + w * (ca - c0)), B, lambda w: VEL)
    b = _cuadros(lambda w: _juntar(fb, levanta(w)), B, lambda w: VEL)
    c = _cuadros(lambda w: _juntar(fb, pasa_w(w)), B, vel)
    return [("firme", a), ("levantar", b), ("pasar", c)]


# ==========================================================================
# El paso 4, en el mapa del barril
# ==========================================================================
def _perfil(sol) -> np.ndarray:
    """El meridiano por donde va una cuerda que toca el barril, del centro de la tapa al de la base: el largo desde la
    tapa, la distancia al eje, la altura, la normal hacia afuera y lo que se hunde la superficie de verdad. Va derecho
    por delante del escalón de la banda: con la normal del escalón, la cuerda que va encima de otra se doblaba ahí."""
    A = np.column_stack([sol.mr, sol.mz])[::-1]
    deja = []
    for i in range(len(A)):
        while len(deja) > 1:
            u, v = A[deja[-1]] - A[deja[-2]], A[i] - A[deja[-2]]
            if u[0] * v[1] - u[1] * v[0] < 0:
                break
            deja.pop()
        deja.append(i)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(A[deja], axis=0), axis=1))]
    m = np.arange(0.0, L[-1], FINO)
    r, z = np.interp(m, L, A[deja, 0]), np.interp(m, L, A[deja, 1])
    nr, nz = (gaussian_filter1d(x, 2.0, mode="nearest") for x in (-np.gradient(z, m), np.gradient(r, m)))
    k = np.hypot(nr, nz)
    P = np.column_stack([m, r, z, nr / k, nz / k])
    ms, hondo = _en_el_perfil(A, P)
    en = np.argsort(ms, kind="stable")
    return np.column_stack([P, gaussian_filter1d(np.interp(m, ms[en], hondo[en]), 2.0, mode="nearest")])


def _en_el_perfil(rz, perfil):
    """Lo que va cada punto (distancia al eje, altura) por el perfil, y lo que se separa de él hacia afuera."""
    d = rz[:, None] - perfil[None, :, 1:3]
    i = np.linalg.norm(d, axis=-1).argmin(axis=1)
    d, n = d[np.arange(len(rz)), i], perfil[i, 3:5]
    return perfil[i, 0] + d[:, 0] * n[:, 1] - d[:, 1] * n[:, 0], (d * n).sum(axis=1)


def _al_mapa(X, perfil):
    """El barril aplanado: el centro de la tapa en medio, y el borde y el costado alrededor, cada uno a su distancia por
    la superficie. Da el lugar de cada punto en el mapa y lo que se separa de la superficie."""
    r = np.hypot(X[:, 0], X[:, 1])
    m, alto = _en_el_perfil(np.column_stack([r, X[:, 2]]), perfil)
    return X[:, :2] / np.maximum(r, 1e-9)[:, None] * m[:, None], alto - np.interp(m, perfil[:, 0], perfil[:, 5])


def _del_mapa(D, alto, perfil) -> np.ndarray:
    m = np.hypot(D[:, 0], D[:, 1])
    r, z, nr, nz, hondo = (np.interp(m, perfil[:, 0], perfil[:, k]) for k in range(1, 6))
    alto = alto + hondo
    return np.column_stack([D / np.maximum(m, 1e-9)[:, None] * (r + nr * alto)[:, None], z + nz * alto])


SIGUE = 1.3             # d: lo que la punta sigue junto al costado, después de pasar por debajo, antes de colgar
HOLGURA = 0.2           # d: lo que se separan de más las dos cuerdas al pasar juntas el borde
ANCHO = 2.4             # d: y a lo largo de cuánto, a cada lado del cruce
SALE = 1.2              # d: y lo que tarda en doblar hacia abajo


def _baja_mitad(a, b, ca, cb, largo_a: float, h: float, sol):
    """Una mitad en el paso 4 mientras el anillo baja: de `a` a `b`, con la punta colgando todavía. Da la forma, y la
    distancia al centro donde la punta deja de ir por `b`."""
    n = len(a)
    s = np.arange(n) * h
    sale = cb[1] + SIGUE
    ma = [0.0, *_sube(a, h, SUBE[:2]), *ca, largo_a / 2]
    mb = [0.0, *_sube(b, h, SUBE[:2]), *cb, sale]
    u = np.linspace(0.0, 1.0, 900)
    ua, ub = (PchipInterpolator(np.linspace(0, 1, len(m)), m)(u) for m in (ma, mb))
    P, Q = (np.column_stack([np.interp(v, s, X[:, k]) for k in range(3)]) for v, X in ((ua, a), (ub, b)))
    # Al pasar el borde, donde va por encima de la otra se separa un poco más: ahí las dos doblan juntas.
    holgura = HOLGURA * np.exp(-((ua - ca[0]) / ANCHO) ** 2)
    perfil = _perfil(sol)
    (DP, hp), (DQ, hq) = _al_mapa(P, perfil), _al_mapa(Q, perfil)
    abajo = (1 - _rampa((np.minimum(P[:, 2], Q[:, 2]) - 1.5) / 1.5))[:, None] * (u < 0.4)[:, None]

    def curva(w):
        C = _del_mapa((1 - w) * DP + w * DQ, (1 - w) * hp + w * hq + min(1.0, 10 * w * (1 - w)) * holgura, perfil)
        return abajo * ((1 - w) * P + w * Q) + (1 - abajo) * C

    def dobla(w):
        """Dónde dobla hacia abajo la punta, y hacia dónde se acuesta: del borde de la tapa a junto al costado."""
        C = curva(w)
        t = C[-1, :2] - C[-20, :2]
        t /= np.hypot(*t)
        q1 = C[-1, :2] + SALE * t
        q1 *= (np.hypot(*q1) + 0.25) / np.hypot(*q1)
        q0, f0 = _al_borde(C[-1] * min(1.0, 6.5 / np.hypot(*C[-1, :2])), t)
        f1 = q1 / np.hypot(*q1)
        return np.r_[(1 - w) * q0 + w * q1, (1 - w) * f0 + w * f1]
    # Suave a lo largo del paso: el rumbo sale de los últimos puntos de la curva, y al pasar el borde la punta temblaba.
    ww = np.linspace(0.0, 1.0, 61)
    dobleces = CubicSpline(ww, gaussian_filter1d(np.array([dobla(w) for w in ww]), 4.0, axis=0, mode="nearest"))

    def forma(w):
        C = curva(w)
        L = float(np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1)))
        d = dobleces(w)
        return _tender(_seguir(C, [np.r_[d[:2], C[-1, 2]]], d[2:] / np.hypot(*d[2:]), max(1.0, s[-1] - L), sol), h, n)
    return forma, sale


def bajar(A, B, sol) -> list:
    """Los cuadros del paso 4: el anillo baja por el costado, los dos lados a la vez, y las puntas suben por fuera."""
    h = B.h
    (fa, ca), (fb, cb) = _mitades(A.X), _mitades(B.X)
    perfil = _perfil(sol)
    mapa = lambda X: _al_mapa(X, perfil)[0]
    mitades = []
    for a, b, oa, ob in ((fa, fb, ca, cb), (ca, cb, fa, fb)):
        k = _cruces_de(b, ob, h, mapa)
        forma, sale = _baja_mitad(a, b, _cruces_de(a, oa, h), [k[0], k[2]], A.largo, h, sol)
        cuelga = forma(1.0)
        mitades += [_exacta(forma, a, cuelga), _girar_punta(cuelga, b, h, sale - 0.5, cuelga[int(sale / h)])]
    f, fs, c, cs = mitades
    baja = _cuadros(lambda w: _juntar(f(w), c(w)), B, lambda w: VEL / 2)
    puntas = _cuadros(lambda w: _juntar(fs(w), cs(w)), B, lambda w: VEL)
    return [("bajar", baja), ("puntas", puntas)]
