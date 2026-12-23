"""La guía de los pasos 2 a 4 del prusik en el video (`tasks/t/dos-cuerdas.md`): la mano lleva los dos tramos del anillo con
el pescador doble (Gabriel, 22 dic: «Apruebo»), y la gaza se queda del lado de quien ata.

El movimiento, igual en las tres vueltas:

1. «voltear»: la mano levanta el pescador doble y lo voltea hacia la gruesa. En los pasos 3 y 4, mientras tanto, las vueltas
   viejas se abren hacia afuera, y la gruesa y la gaza se levantan.
2. «debajo» (pasos 3 y 4): por debajo de la gaza y de la gruesa, por el medio; del otro lado, lo voltea otra vez.
3. «dentro»: por encima de la gruesa y por dentro de la gaza, de arriba hacia abajo.
4. «tirar»: la vuelta nueva se cierra junto a los tramos y empuja las viejas hacia afuera.

El anillo va corto, para que el pescador doble salga siempre en el cuadro: en cada pausa, los tramos entran en él a JUNTO d de
la gruesa. Pero cada vuelta gasta 20,8 d de cada tramo, y el anillo de un paso no alcanza para el siguiente. Lo que falta sale
del pescador doble mientras la mano lo voltea, por el aire, y de ahí a la pausa el anillo mide siempre lo mismo. «voltear» va
sin motor (ahí nada aprieta nada); el resto lo ata el motor, solo con la cuerda que se ve.

Las poses (`dos_cuerdas.poses_cuerdas`) no se acortan: los tramos siguen hasta sus firmes, y lo que pasa del pescador doble no
se dibuja, ni se ata, ni se comprueba. En cada cuadro sigue derecho delante de él, y así cada cuerda conserva sus nodos y su
largo en todo el video.

Todo va en las coordenadas del modelo: la gruesa a lo largo de y, y quien ata, del lado de x < 0. Cada mitad del anillo, del
medio de la gaza al pescador doble, es una hebra; la de abajo (y < 0) es el espejo de la de arriba, y las dos se arman en
y > 0."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy.optimize import brentq

from .libre import TrazadoError

# ---- El pescador doble -------------------------------------------------------------------
JUNTO = {1: 13.5, -1: 14.5}   # d: en las pausas, de la gruesa a donde los tramos entran en él, según el lado (el signo de x)
ATRAS = 4.5        # d: de donde entran los tramos a su centro
ADELANTE = 6.5     # d: del centro a la punta del anillo
LADO = 1.2         # d: del eje a cada tramo donde entran
EJE = 1.55         # d: en la mesa, la altura de su eje
CAE = 0.82         # d: lo que baja de su eje la cuerda donde entra, acostado
GRUESO = 1.52      # d: el radio de los barriles, con su cuerda
ABRE = 6.0         # d: antes de él, en lo que los dos tramos se abren hasta LADO y suben a él

# ---- El camino ---------------------------------------------------------------------------
ENTRA = 2.0        # d: las vueltas viejas, desde esto antes de donde la primera pasa por debajo de la gruesa
SALE = 0.6         # d: hasta esto después de donde la última pasa por encima
ABIERTAS = 0.6     # cuánto se abren las vueltas viejas antes de que pase la mano: 0, como en A; 1, su lugar en B
ALZA = 3.4         # d: lo que se levanta la gruesa para que pase el pescador doble por debajo
ALZA_ANCHO = 16.0  # d: a cada lado del medio, en lo que vuelve a la mesa
MONTE = 4.55       # d: a cada lado de donde pasa sobre el cordino, en lo que la gruesa vuelve a la mesa
HOLGURA = 0.25     # d: lo que se aflojan las vueltas viejas mientras la cuerda corre por ellas
ENTRE = 0.15       # d: entre una pose y el camino, la gruesa sube un cuarto de esto sobre el cordino, para no rozarlo
SUAVE = 0.7        # d: a cada lado, el promedio que quita las esquinas de una hebra
FINO = 0.1         # d: de a cuánto va la hebra antes de repartir sus nodos
MUESTRAS = {"puente": 160, "viejas": 240, "lazo": 160, "nueva": 120, "tramo": 160}


def _suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def _unit(v):
    v = np.asarray(v, float)
    return v / max(float(np.linalg.norm(v)), 1e-12)


def rumbo(giro: float) -> np.ndarray:
    """Hacia dónde apunta el pescador doble: 0, a x > 0; π/2, hacia arriba; π, hacia quien ata."""
    return np.array([math.cos(giro), 0.0, math.sin(giro)])


def entrada(centro, giro: float) -> np.ndarray:
    """Donde entra el tramo de arriba en el pescador doble (el de abajo, en espejo): atrás de su centro, a LADO del eje y,
    si va acostado, CAE más abajo."""
    return np.asarray(centro, float) - ATRAS * rumbo(giro) + [0.0, LADO, -CAE * abs(math.cos(giro))]


def pescador(p_arriba, p_abajo, giro: float) -> tuple[np.ndarray, np.ndarray]:
    """El centro del pescador doble y hacia dónde apunta, de donde le entran los dos tramos: lo que pide su dibujo."""
    m = 0.5 * (np.asarray(p_arriba, float) + np.asarray(p_abajo, float))
    return m + ATRAS * rumbo(giro) + [0.0, 0.0, CAE * abs(math.cos(giro))], rumbo(giro)


# --------------------------------------------------------------------------
# Las poses
# --------------------------------------------------------------------------
def nodos_del_medio(n: int) -> tuple[np.ndarray, np.ndarray]:
    """Los nodos de cada hebra de un anillo de n nodos, del medio hacia su firme: la de arriba y la de abajo."""
    medio = n // 2 - 1
    return np.arange(medio, -1, -1), np.arange(medio + 1, n)


def _paso_de(C) -> float:
    return float(np.median(np.linalg.norm(np.diff(C, axis=0), axis=1)))


def hasta_el_pescador(C) -> int:
    """Cuántos nodos de cada hebra del anillo C se ven en una pausa, contados del medio: hasta donde el tramo, ya derecho
    hacia su firme, llega a JUNTO d de la gruesa."""
    k = []
    for idx in nodos_del_medio(len(C)):
        x = np.asarray(C, float)[idx, 0]
        lado = 1 if x[-1] > 0 else -1
        k.append(int(np.flatnonzero(lado * x < JUNTO[lado])[-1]) + 1)
    if abs(k[0] - k[1]) * _paso_de(C) > 0.5:
        raise TrazadoError(f"los dos tramos del anillo no llegan parejos al pescador doble: {k[0]} y {k[1]} nodos")
    return int(round(np.mean(k)))


def junto_al_pescador(C, k: int | None = None) -> np.ndarray:
    """El anillo C con los dos tramos abiertos hasta LADO y subidos a donde entran en el pescador doble, en ABRE d. De ahí
    al firme siguen así, derechos (no se ven). Cada pedazo mide lo mismo: lo que cuesta sale por el firme. `k`: a cuántos
    nodos del medio entran en él; si no, en su lugar de las pausas (`hasta_el_pescador`)."""
    C = np.array(C, float)
    k = hasta_el_pescador(C) if k is None else k
    j0 = max(1, k - int(round(ABRE / _paso_de(C))))
    for idx in nodos_del_medio(len(C)):
        T = C[idx]
        lado = 1.0 if T[-1, 0] > 0 else -1.0
        y_lado = 1.0 if T[-1, 1] > 0 else -1.0
        w = _suave((np.arange(j0, len(T)) - j0 + 1) / (k - j0))
        y = T[j0:, 1] + w * (y_lado * LADO - T[j0:, 1])
        z = T[j0:, 2] + w * (EJE - CAE - T[j0:, 2])
        largo = np.linalg.norm(np.diff(T[j0 - 1:], axis=0), axis=1)
        dy, dz = np.diff(np.r_[T[j0 - 1, 1], y]), np.diff(np.r_[T[j0 - 1, 2], z])
        x = T[j0 - 1, 0] + lado * np.cumsum(np.sqrt(np.maximum(largo ** 2 - dy ** 2 - dz ** 2, 0.0)))
        C[idx[j0:]] = np.column_stack([x, y, z])
    return C


# --------------------------------------------------------------------------
# Lo que se ve del anillo en un cuadro
# --------------------------------------------------------------------------
# `visible`, en un anillo, son tres números: hasta dónde se ve cada hebra, en nodos desde el medio de la gaza (de su medio
# nodo en adelante), y el primer nodo del anillo en X y el que sigue al último. De X y de ellos sale dónde va el pescador
# doble, porque lo que no se ve sigue derecho delante de él.
def visible_de(nodos: float, a: int, b: int) -> np.ndarray:
    return np.array([nodos, a, b], float)


def lugar_del_pescador(X, visible) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Dónde entran al pescador doble el tramo de arriba y el de abajo en el cuadro X, su centro y hacia dónde apunta."""
    X = np.asarray(X, float)
    nodos, a, b = float(visible[0]), int(visible[1]), int(visible[2])
    medio = a + (b - a) // 2 - 0.5
    q0, q1 = medio - nodos, medio + nodos
    if q0 - a < 1.0 or b - 1 - q1 < 1.0:
        raise ValueError(f"el anillo no sigue más allá del pescador doble: se ven {nodos} nodos de cada hebra, de {(b - a) // 2}")

    def en(q):
        i = int(math.floor(q))
        return X[i] + (q - i) * (X[min(i + 1, b - 1)] - X[i])
    u = _unit(X[a] - X[math.ceil(q0) - 1]) + _unit(X[b - 1] - X[math.floor(q1) + 1])
    centro, u = pescador(en(q0), en(q1), math.atan2(u[2], u[0]))
    return en(q0), en(q1), centro, u


def recogido(X, visible) -> np.ndarray:
    """El cuadro X con lo que no se ve del anillo recogido dentro del pescador doble: sigue derecho hasta la punta del anillo,
    y ahí se queda. Así lo que mira la cuerda de un cuadro (la toma, la mesa, el sonido, las medidas) mira lo que se dibuja.
    Recogerlo otra vez no lo cambia."""
    X = np.array(X, float)
    nodos, a, b = float(visible[0]), int(visible[1]), int(visible[2])
    medio = a + (b - a) // 2 - 0.5
    arriba, abajo, _, u = lugar_del_pescador(X, visible)
    for E, idx in ((arriba, np.arange(a, math.ceil(medio - nodos))), (abajo, np.arange(math.floor(medio + nodos) + 1, b))):
        X[idx] = E + np.clip((X[idx] - E) @ u, 0.0, ATRAS + ADELANTE)[:, None] * u
    return X


# --------------------------------------------------------------------------
# Una hebra: sus piezas en las poses y en los momentos del camino
# --------------------------------------------------------------------------
# Del medio de la gaza al pescador doble: el puente (la gaza), las vueltas viejas (pasos 3 y 4), el lazo que va de ellas a
# la vuelta nueva, la vuelta nueva (de donde pasa por debajo de la gruesa a donde pasa por encima) y el tramo. Cada pieza lleva
# siempre los mismos puntos (MUESTRAS), y entre dos momentos cada punto va al suyo.
PIEZAS = ("puente", "viejas", "lazo", "nueva", "tramo")


def _parejo(P, n: int) -> np.ndarray:
    """n puntos a pasos iguales por el largo de la polilínea P."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.linspace(0.0, l[-1], n)
    return np.column_stack([np.interp(s, l, P[:, i]) for i in range(3)])


def _arco(p, d, q, e, n: int = 60) -> np.ndarray:
    """La cúbica de Hermite de p, saliendo hacia d, a q, llegando hacia e. Entre dos puntos de un círculo da el arco."""
    p, q, d, e = np.asarray(p, float), np.asarray(q, float), _unit(d), _unit(e)
    L = float(np.linalg.norm(q - p)) / math.cos(0.25 * math.acos(float(np.clip(d @ e, -1.0, 1.0)))) ** 2
    t = np.linspace(0.0, 1.0, n)[:, None]
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * p + (t ** 3 - 2 * t ** 2 + t) * L * d + (3 * t ** 2 - 2 * t ** 3) * q
            + (t ** 3 - t ** 2) * L * e)


def _curva(paradas, n: int) -> np.ndarray:
    """n puntos parejos de una curva suave por las `paradas`, (punto, rumbo) cada una (`_arco`)."""
    arcos = [_arco(p, d, q, e) for (p, d), (q, e) in zip(paradas[:-1], paradas[1:])]
    return _parejo(np.vstack([arcos[0], *(a[1:] for a in arcos[1:])]), n)


def _ida_y_vuelta(p, d, q, e, x: float) -> list:
    """Las paradas de p (saliendo hacia d) a q (llegando hacia e) por un lazo que llega hasta x: dos piernas derechas a lo
    largo de x y media vuelta redonda entre las dos."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    s = 1.0 if x > max(p[0], q[0]) else -1.0
    r = 0.5 * float(np.linalg.norm((q - p)[1:]))
    pierna = lambda o: np.array([x - s * r, o[1], o[2]])
    out = [(p, d)]
    if s * (x - s * r - p[0]) > 1.0:
        out.append((pierna(p), (s, 0, 0)))
    out.append((np.array([x, *(0.5 * (p + q)[1:])]), (0.0, *(q - p)[1:])))
    if s * (x - s * r - q[0]) > 1.0:
        out.append((pierna(q), (-s, 0, 0)))
    return out + [(q, e)]


def _de_la_pose(H, h: float, cortes: dict) -> dict:
    """Las piezas de una hebra en una pose: H, sus nodos del medio al pescador doble; `cortes`, de dónde a dónde va cada
    pieza, desde el medio. Entre los dos nodos del medio, la hebra empieza en el plano del medio."""
    s = np.r_[0.0, (np.arange(len(H)) + 0.5) * h]
    P = np.vstack([[H[0, 0], 0.0, H[0, 2]], H])
    return {k: np.column_stack([np.interp(np.linspace(a, b, MUESTRAS[k]), s, P[:, i]) for i in range(3)])
            for k, (a, b) in cortes.items()}


def _lomo(y, centro: float, ancho: float):
    """De 1 en `centro` a 0 a `ancho` de él, suave."""
    return np.cos(0.5 * np.pi * np.clip((np.abs(y) - centro) / ancho, -1.0, 1.0)) ** 2


@dataclass
class Momento:
    """Un momento del camino: cuándo (s), el centro del pescador doble (x, z) y su giro, y lo demás de una hebra (la de
    y > 0). `sobra`: dónde va la cuerda que sobra, en el lazo, en la vuelta nueva y en la gaza."""
    t: float
    centro: tuple
    giro: float
    alza: float = 0.0               # lo que se levanta la gruesa, de 0 a 1
    abre: float = 0.0               # lo que se abrieron las vueltas viejas, de A (0) a B (1)
    sobra: tuple = (1.0, 0.0, 0.0)
    medio: tuple | None = None      # (x, z) del medio de la gaza
    lazo: float | None = None       # hasta qué x llega el lazo entre las vueltas viejas y la nueva
    debajo: tuple | None = None     # donde la vuelta nueva pasa por debajo de la gruesa (o por donde va a pasar)
    vuelta: float | None = None     # hasta qué x llega del otro lado
    encima: tuple | None = None     # (x, y, z o None, rumbo) donde pasa por encima; sin z, justo encima de la gruesa
    dobla: float = 7.0              # d: antes del pescador doble, en lo que el tramo toma su rumbo


class _Paso:
    """Lo que no cambia en el paso de A a B: las hebras, sus piezas en las dos poses y la gruesa."""

    def __init__(self, A, B, m: int):
        from .dos_cuerdas import _cruces_de_hebra
        self.A, self.B, self.m, self.g = A, B, m, 1 - m
        self.h = h = B.h
        c = B.cortes
        self.CA, self.CB = A.X[c[m]:c[m + 1]], B.X[c[m]:c[m + 1]]
        self.HA, self.HB = A.X[c[1 - m]:c[2 - m]], B.X[c[1 - m]:c[2 - m]]
        self.idx = nodos_del_medio(len(self.CB))
        self.kA, self.kB = hasta_el_pescador(self.CA), hasta_el_pescador(self.CB)
        self.L = (self.kB - 0.5) * h            # lo que mide cada hebra desde que termina de voltear
        self.LA = (self.kA - 0.5) * h
        self.radios = 0.5 * (B.grosores[0] + B.grosores[1])
        self.mesa, self.mesa_g = 0.5 * B.grosores[m], 0.5 * B.grosores[1 - m]
        medio = len(self.CB) // 2 - 1
        self.espejo, self.PA, self.PB = [], [], []
        self.yA, self.yB = [], []               # el y de donde cada vuelta vieja pasa por debajo de la gruesa
        for j, idx in enumerate(self.idx):
            crA, crB = (_cruces_de_hebra(p, m, medio, j == 0) for p in (A, B))
            crA, crB = ([(u + 0.5 * h, e) for u, e in cr] for cr in (crA, crB))
            self.viejas = len(crB) // 2 - 1
            if (len(crB) % 2 or [e for _, e in crB] != [False, True] * (self.viejas + 1)
                    or [e for _, e in crA] != ([False, True] * self.viejas or [False])):
                raise TrazadoError(f"Paso {B.n}: cada vuelta del cordino tiene que pasar por debajo y luego por encima de la "
                                   f"gruesa, desde el medio de la gaza, y B tiene que tener una más que A: {crA} y {crB}")
            HA, HB = self.CA[idx[:self.kA]], self.CB[idx[:self.kB]]
            e = np.sign(HB[-1, 1])
            self.espejo.append(e)
            HA, HB = HA * [1, np.sign(HA[-1, 1]), 1], HB * [1, e, 1]
            un, ov = crB[-2][0], crB[-1][0]
            cB, cA = {}, {}
            if self.viejas:
                a, b = crB[0][0] - ENTRA, crB[-3][0] + SALE
                cB.update(puente=(0.0, a), viejas=(a, b), lazo=(b, un))
                a, b = crA[0][0] - ENTRA, crA[-1][0] + SALE
                cA.update(puente=(0.0, a), viejas=(a, b), lazo=(b, self.LA - 3.0), nueva=(self.LA - 3.0, self.LA - 1.5))
            else:
                cB.update(puente=(0.0, un))
                cA.update(puente=(0.0, crA[0][0]), nueva=(crA[0][0], self.LA - 1.5))
            cB.update(nueva=(un, ov), tramo=(ov, self.L))
            cA.update(tramo=(self.LA - 1.5, self.LA))
            self.PA.append(_de_la_pose(HA, h, cA))
            self.PB.append(_de_la_pose(HB, h, cB))
            en = lambda H, u: float(np.interp(u, (np.arange(len(H)) + 0.5) * h, H[:, 1]))
            self.yA.append([en(HA, u) for u, e_ in (crA if self.viejas else []) if not e_])
            self.yB.append([en(HB, u) for u, e_ in crB[:-2] if not e_])
            self.y_nueva = en(HB, un)
        self.piezas = [k for k in PIEZAS if self.viejas or k not in ("viejas", "lazo")]

    # ---- La gruesa ---------------------------------------------------------------------
    def gruesa_z(self, y, alza: float, abre: float, y_nueva) -> tuple[np.ndarray, np.ndarray]:
        """La altura del eje de la gruesa en y, y cuánto de ella es de levantarla (`alza`): pasa sobre cada vuelta vieja,
        donde vaya, y sobre la nueva, en `y_nueva` (None si todavía no pasa por debajo)."""
        y = np.asarray(y, float)
        lomos = np.zeros_like(y)
        for j, e in enumerate(self.espejo):
            de_aqui = np.sign(y) == e
            ys = [(1 - abre) * a + abre * b for a, b in zip(self.yA[j], self.yB[j])]
            ys += [] if y_nueva is None else [y_nueva]
            for q in ys:
                # Entre las dos hebras, cuando la nueva va junto al medio, la gruesa no baja.
                lomos = np.maximum(lomos, np.where(de_aqui | (np.abs(y) < q), _lomo(y, q, MONTE), 0.0))
        lomos = lomos * (self.radios + self.mesa - self.mesa_g)
        sube = np.maximum(ALZA * alza * _lomo(y, 0.0, ALZA_ANCHO) - lomos, 0.0)
        return self.mesa_g + lomos + sube, sube

    def gruesa(self, alza: float, abre: float, y_nueva, wA: float, wB: float) -> np.ndarray:
        """Los nodos de la gruesa: de como va en A (wA 1) a como va en B (wB 1), repartidos por su largo desde el medio, para
        que levantarla no la estire: lo que falta entra por sus dos puntas."""
        H = wA * self.HA + (1 - wA) * self.HB
        y = np.linspace(H[:, 1].min(), H[:, 1].max(), 3000)
        z, _ = self.gruesa_z(y, alza, abre, y_nueva)
        en = lambda P, i: np.interp(y, P[np.argsort(P[:, 1]), 1], P[np.argsort(P[:, 1]), i])
        w = max(0.0, 1.0 - wA - wB)
        Q = np.column_stack([wA * en(self.HA, 0) + wB * en(self.HB, 0), y,
                             wA * en(self.HA, 2) + wB * en(self.HB, 2) + w * z])
        Q[:, 2] += ENTRE * w * (1.0 - w) * np.clip((z - self.mesa_g) / (self.radios + self.mesa - self.mesa_g), 0.0, 1.0) ** 4
        l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        lH = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))])
        i0 = int(np.argmin(np.abs(H[:, 1])))
        s = lH - lH[i0] + np.interp(H[i0, 1], y, l)
        X = np.column_stack([np.interp(s, l, Q[:, i]) for i in range(3)])
        for fuera, i in ((s < 0, 0), (s > l[-1], -1)):                  # más allá, derecho
            X[fuera] = Q[i] + (s[fuera] - (0.0 if i == 0 else l[-1]))[:, None] * [0.0, 1.0, 0.0]
        return X

    # ---- Una hebra en un momento -------------------------------------------------------
    def arma(self, j: int, M: Momento) -> dict:
        """Las piezas de la hebra j en el momento M (sin levantarlas con la gruesa: eso va en cada cuadro)."""
        P = {}
        E = entrada((M.centro[0], 0.0, M.centro[1]), M.giro)
        medio = np.array([M.medio[0], 0.0, M.medio[1]])
        U = np.array([M.debajo[0], M.debajo[1], self.mesa if len(M.debajo) < 3 else M.debajo[2]])
        if self.viejas:
            V = self.PA[j]["viejas"] + M.abre * (self.PB[j]["viejas"] - self.PA[j]["viejas"])
            r = V - np.column_stack([np.zeros(len(V)), V[:, 1], self.gruesa_z(self.espejo[j] * V[:, 1], 0.0, M.abre, None)[0]])
            lejos = np.linalg.norm(r, axis=1, keepdims=True)
            V = P["viejas"] = V + HOLGURA * _suave((2.5 * self.radios - lejos) / self.radios) * r / lejos
            V[:, 2] = np.maximum(V[:, 2], self.mesa)
            P["puente"] = _curva([(medio, (0, 1, 0)), (V[0], V[1] - V[0])], MUESTRAS["puente"])
            # Sale de la última vuelta en diagonal, baja a la mesa y va y vuelve.
            X = np.array([V[-1, 0] - 1.8, V[-1, 1] - 1.0, self.mesa])
            P["lazo"] = _curva([(V[-1], V[-1] - V[-2]), *_ida_y_vuelta(X, (-1, 0, 0), U, (1, 0, 0), -abs(M.lazo))],
                               MUESTRAS["lazo"])
        else:
            # La gaza sola: sus piernas suben a los lados de por donde pasa el pescador doble.
            esquina = np.array([0.62 * medio[0], max(U[1], 0.85 * M.debajo[1] + 0.8), 0.55 * medio[2] + 0.45 * U[2]])
            P["puente"] = _curva([(medio, (0, 1, 0)), (esquina, (1, 0.15, -0.6 * medio[2] / 5)), (U, (1, 0, 0))],
                                 MUESTRAS["puente"])
        ox, oy, oz, rumbo_o = M.encima
        if oz is None:
            oz = float(self.gruesa_z(np.array([oy]), M.alza, M.abre, U[1])[0][0]) + self.radios + HOLGURA
        O = np.array([ox, oy, oz])
        P["nueva"] = _curva([(U, (1, 0, 0)), (O, rumbo_o)] if M.vuelta is None else
                            _ida_y_vuelta(U, (1, 0, 0), O, rumbo_o, M.vuelta), MUESTRAS["nueva"])
        P["tramo"] = _curva([(O, rumbo_o), (E, rumbo(M.giro))], MUESTRAS["tramo"])
        return P

    def hebra(self, P: dict, a: float, sobra, E, giro: float, dobla: float, sube) -> np.ndarray:
        """La hebra entera, de a FINO más o menos, con `a` d de cuerda de sobra en el lazo, la vuelta nueva y la gaza
        (`sobra`, cuánto en cada uno), levantada con la gruesa donde la abraza (`sube`, por y), entrando derecha en el
        pescador doble (en E, con su giro) en sus últimos `dobla` d, y sin esquinas."""
        out = []
        for k in self.piezas:
            Q = P[k].copy()
            u = np.linspace(0.0, 1.0, len(Q))
            if k == "lazo":
                Q[:, 0] -= a * sobra[0] * _suave(u / 0.25) * _suave((1 - u) / 0.15)
            elif k == "nueva":
                Q[:, 0] += a * sobra[1] * _suave(u / 0.35) * _suave((1 - u) / 0.35)
            elif k == "puente":
                Q[:, 0] -= a * sobra[2] * _suave((1 - u) / 0.6)
            abraza = {"viejas": 1.0, "lazo": _suave((0.6 - u) / 0.3),
                      "puente": _suave((u - 0.5) / 0.3) if self.viejas else 0.0}.get(k, 0.0)
            Q[:, 2] += abraza * _suave((4.0 - np.abs(Q[:, 0])) / 2.5) * sube(Q[:, 1])
            out.append(Q if not out else Q[1:])
        Q = np.vstack(out)
        # Lo último, de un solo arco, derecho hacia el pescador doble, que gira.
        l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        en = lambda s: np.array([np.interp(s, l, Q[:, i]) for i in range(3)])
        s = l[-1] - dobla
        Q = np.vstack([Q[l < s - 1e-6], _arco(en(s), en(s) - en(s - 1.0), E, rumbo(giro))])
        Q[:, 2] = np.maximum(Q[:, 2], self.mesa)
        Q = _parejo(Q, max(8, int(round(l[-1] / FINO)) + 1))
        # Sin esquinas: el promedio en SUAVE a cada lado; el medio sigue en su espejo, y el final, derecho.
        r = int(round(SUAVE / FINO))
        antes = Q[1:r + 1][::-1] * [1, -1, 1]
        despues = 2 * Q[-1] - Q[-r - 1:-1][::-1]
        S = np.vstack([antes, Q, despues])
        K = np.ones(2 * r + 1) / (2 * r + 1)
        return np.column_stack([np.convolve(S[:, i], K, mode="valid") for i in range(3)])

    def en_su_largo(self, j: int, M: Momento, y_nueva) -> dict:
        """Las piezas de la hebra j en el momento M, con el lazo y la vuelta nueva hasta donde alcanza la cuerda del paso."""
        E = entrada((M.centro[0], 0.0, M.centro[1]), M.giro)
        sube = lambda y: self.gruesa_z(self.espejo[j] * y, M.alza, M.abre, y_nueva)[1]

        def piezas(a):
            return self.arma(j, replace(M, lazo=None if M.lazo is None else M.lazo + a * M.sobra[0],
                                        vuelta=None if M.vuelta is None else M.vuelta + a * M.sobra[1]))
        _, a = _con_largo(lambda a: self.hebra(piezas(a), 0.0, M.sobra, E, M.giro, M.dobla, sube), self.L)
        return piezas(a)


def _largo(Q) -> float:
    return float(np.sum(np.linalg.norm(np.diff(Q, axis=0), axis=1)))


def _con_largo(arma, L: float, a: float = 0.0) -> tuple[np.ndarray, float]:
    """La hebra `arma(a)` con la sobra `a` que la deja en L d de largo, y esa sobra: más sobra, más larga."""
    falta = lambda a: L - _largo(arma(a))
    paso, lo, hi = 0.25, a, a
    while falta(lo) < 0:
        lo, paso = lo - paso, 1.6 * paso
        if paso > 30:
            raise TrazadoError(f"a la hebra del anillo le sobran {-falta(a):.2f} d para medir {L:.1f}")
    while falta(hi) > 0:
        hi, paso = hi + paso, 1.6 * paso
        if paso > 30:
            raise TrazadoError(f"a la hebra del anillo le faltan {falta(a):.2f} d para medir {L:.1f}")
    a = float(brentq(falta, lo, hi, xtol=1e-4)) if hi > lo else a
    return arma(a), a


# --------------------------------------------------------------------------
# El camino
# --------------------------------------------------------------------------
DERECHA, ARRIBA, IZQUIERDA = 0.0, 0.5 * math.pi, math.pi       # hacia dónde apunta el pescador doble
CLAVADO = 0.2      # rad: lo que baja la punta al meterlo por dentro de la gaza, sin que toque la mesa


def _momentos(p: _Paso) -> tuple[list[Momento], int]:
    """Los momentos entre A y B, y cuál es el último de «voltear»."""
    dentro = [
        # Por encima de la gruesa, con la punta hacia abajo, y por dentro de la gaza levantada.
        dict(centro=(-6.0, 3.4), giro=IZQUIERDA + CLAVADO, medio=(-7.0, 6.0), lazo=4.5, debajo=(0.0, 3.6), dobla=3.0,
             vuelta=4.0, encima=(0.0, 1.3, None, (-1, 0, 0.3)), sobra=(0.5, 0.5, 0.0)),
        dict(centro=(-13.5, EJE), giro=IZQUIERDA, medio=(-7.0, 4.6), lazo=4.0, debajo=(0.0, 4.4), dobla=ABRE,
             vuelta=3.4, encima=(0.0, 1.4, None, (-1, 0, -0.1)), sobra=(0.5, 0.5, 0.0))]
    ab = ABIERTAS
    if not p.viejas:
        return [
            Momento(1.2, (17.0, 7.8), ARRIBA, medio=(-8.2, 2.5), debajo=(0.0, 2.4), sobra=(0, 1, 0),
                    vuelta=None, encima=(16.0, 1.4, 1.2, (0.7, 0, 0.7))),
            Momento(2.4, (8.0, 5.4), IZQUIERDA, medio=(-7.4, 5.2), debajo=(0.0, 4.0), sobra=(0, 1, 0),
                    vuelta=16.0, encima=(13.6, 1.2, 4.6, (-1, 0, 0))),
            Momento(3.2, (2.5, 4.9), IZQUIERDA + 0.5 * CLAVADO, medio=(-7.2, 5.8), debajo=(0.0, 3.9), sobra=(0, 1, 0),
                    vuelta=11.0, encima=(8.4, 1.25, 4.4, (-1, 0, 0.1)), dobla=5.0),
            Momento(4.0, sobra=(0, 1, 0), **{k: v for k, v in dentro[0].items() if k != "sobra"}),
            Momento(5.0, sobra=(0, 1, 0), **{k: v for k, v in dentro[1].items() if k != "sobra"})], 1
    return [
        Momento(1.3, (-17.5, 7.8), ARRIBA, 0.5, 0.5 * ab, medio=(-6.2, 3.4), lazo=19.5,
                debajo=(-18.6, 1.6, 0.9), encima=(-17.8, 1.25, 1.8, (0.4, 0, 0.9))),
        Momento(2.6, (-12.8, EJE), DERECHA, 1.0, ab, medio=(-7.0, 5.7), lazo=21.0,
                debajo=(-18.6, 1.25), encima=(-17.8, 1.2, 0.6, (1, 0, 0))),
        Momento(5.0, (5.0, EJE), DERECHA, 1.0, ab, medio=(-7.0, 5.4), lazo=12.0,
                debajo=(-2.0, 1.25), encima=(-0.8, 1.2, 0.6, (1, 0, 0))),
        Momento(5.6, (9.5, EJE), DERECHA, 0.75, ab, medio=(-7.0, 5.4), lazo=10.0,
                debajo=(0.0, 1.5), encima=(4.0, 1.2, 0.6, (1, 0, 0))),
        Momento(6.8, (9.0, 7.8), ARRIBA, 0.0, ab, medio=(-7.0, 5.5), lazo=8.0, sobra=(1.0, 0.0, 0.0),
                debajo=(0.0, 2.8), encima=(8.4, 1.25, 1.4, (0.5, 0, 0.8))),
        Momento(8.0, (4.0, 5.6), IZQUIERDA, 0.0, ab, medio=(-7.0, 5.6), lazo=5.0, sobra=(0.5, 0.5, 0.0),
                debajo=(0.0, 3.4), vuelta=11.0, encima=(9.6, 1.2, 4.8, (-1, 0, 0))),
        Momento(9.6, alza=0.0, abre=ab, **dentro[0]),
        Momento(10.6, alza=0.0, abre=0.5 * (1 + ab), **dentro[1])], 1


TIRAR = 2.6        # s: lo que tarda en cerrarse la vuelta nueva
QUIETO = 0.25      # s: lo que tarda en arrancar y en parar


@dataclass
class Guia:
    """La guía de un paso: `voltear`, los cuadros sin motor (los nodos de las dos cuerdas), y `cuadros`, la del motor
    (`fisica.atar.CuadroGuia`), que sigue desde el último, solo con los nodos `activos` (la gruesa y lo que se ve del
    cordino) y sus `cortes`. En cada cuadro de los dos, uno tras otro: `ve`, lo que se ve de cada hebra desde el medio (d), y
    el `centro` y el `giro` del pescador doble."""
    voltear: list
    cuadros: list
    activos: np.ndarray
    cortes: np.ndarray
    fases: dict
    ve: list
    centro: list
    giro: list
    medidas: dict

    @property
    def X(self) -> list:
        """Todos los cuadros, con los nodos de las dos cuerdas: los de la guía del motor, sin lo que atará de verdad."""
        return self.voltear + self.medidas["X"][1:]


def guia_tramos(A, B, m: int) -> Guia:
    """La guía del paso de A a B (dos `dos_cuerdas.PoseCuerdas`), en que la mano lleva los tramos del anillo m."""
    from scipy.interpolate import PchipInterpolator

    from .animar import ASENTAR, RESORTE_FIN, _cuadro_largo
    from .dos_cuerdas import _juntar
    from .fisica.atar import FPS, RESORTE
    p = _Paso(A, B, m)
    h, g = p.h, p.g
    momentos, ultimo = _momentos(p)
    lados = (0, 1)
    # Las llaves: A, los momentos y B, con los puntos de cada pieza, el pescador doble, la gruesa y la gaza.
    xA, xB = (float(np.mean([P[j]["tramo"][-1, 0] for j in lados])) for P in (p.PA, p.PB))
    giroA = DERECHA if xA > 0 else IZQUIERDA
    centro = lambda x, giro: (x + ATRAS * math.cos(giro), EJE)
    llaves = [dict(t=0.0, P=p.PA, centro=centro(xA, giroA), giro=giroA, alza=0.0, abre=0.0, sobra=momentos[0].sobra,
                   dobla=ABRE, nueva=0.0 if p.viejas else float(np.mean([p.PA[j]["nueva"][0, 1] for j in lados])))]
    for i, M in enumerate(momentos):
        # Desde que termina de voltear, cada momento mide lo que mide el paso.
        y_n = M.debajo[1] if not p.viejas or i > ultimo else None
        llaves.append(dict(t=M.t, P=[p.arma(j, M) if i < ultimo else p.en_su_largo(j, M, y_n) for j in lados],
                           centro=M.centro, giro=M.giro, alza=M.alza, abre=M.abre, sobra=M.sobra, dobla=M.dobla,
                           nueva=M.debajo[1]))
    tB = momentos[-1].t + TIRAR
    llaves.append(dict(t=tB, P=p.PB, centro=centro(xB, IZQUIERDA), giro=IZQUIERDA, alza=0.0, abre=1.0,
                       sobra=llaves[-1]["sobra"], dobla=ABRE, nueva=p.y_nueva))
    giros = np.unwrap([k["giro"] for k in llaves])

    def vector(k, giro):
        return np.concatenate([[*k["centro"], giro, k["alza"], k["abre"], k["nueva"], k["dobla"], *k["sobra"]],
                               *(k["P"][j][n].ravel() for j in lados for n in p.piezas)])

    def pista(ks):
        """De un momento al siguiente, sin parar en los de en medio y quieto en los dos de las puntas."""
        T = [k["t"] for k in ks]
        V = [vector(k, giros[llaves.index(k)]) for k in ks]
        T = [T[0] - QUIETO, *T, T[-1] + QUIETO]
        f = PchipInterpolator(T, np.vstack([V[0], *V, V[-1]]), axis=0)
        return f, T[1], T[-2]

    def abre(v):
        q = dict(centro=v[0:2], giro=float(v[2]), alza=float(v[3]), abre=float(v[4]), nueva=float(v[5]),
                 dobla=float(v[6]), sobra=v[7:10])
        i, P = 10, [{}, {}]
        for j in lados:
            for n in p.piezas:
                P[j][n] = v[i:i + 3 * MUESTRAS[n]].reshape(-1, 3)
                i += 3 * MUESTRAS[n]
        return q, P

    N = len(p.CB)
    cortes = B.cortes
    s_nodo = [(np.arange(len(i)) + 0.5) * h for i in p.idx]
    a_prev = [0.0, 0.0]

    def cuadro(v, L, wA, wB, pasa_debajo):
        """Los nodos de las dos cuerdas en un momento, lo que mide cada hebra hasta el pescador doble y su giro. Con L None
        (al voltear), lo que mida: sale del pescador doble."""
        q, P = abre(v)
        y_n = q["nueva"] if pasa_debajo else None
        E = entrada((q["centro"][0], 0.0, q["centro"][1]), q["giro"])
        t = rumbo(q["giro"])
        X = np.empty((int(cortes[-1]), 3))
        X[cortes[g]:cortes[g + 1]] = p.gruesa(q["alza"], q["abre"], y_n, wA, wB)
        ve = []
        for j in lados:
            sube = lambda y, e=p.espejo[j]: (1 - wA - wB) * p.gruesa_z(e * y, q["alza"], q["abre"], y_n)[1]
            arma = lambda a, j=j: p.hebra(P[j], a, q["sobra"], E, q["giro"], q["dobla"], sube)
            if L is None:
                Q = arma(0.0)
            else:
                Q, a_prev[j] = _con_largo(arma, L, a_prev[j])
            l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
            s = s_nodo[j]
            H = np.column_stack([np.interp(s, l, Q[:, i]) for i in range(3)])
            H[s > l[-1]] = E + (s[s > l[-1]] - l[-1])[:, None] * t
            X[cortes[m] + p.idx[j]] = H * [1, p.espejo[j], 1]
            ve.append(float(l[-1]))
        return X, float(np.mean(ve)), q

    # ---- Al voltear, sin motor -------------------------------------------------------------
    f, t0, t1 = pista(llaves[:ultimo + 2])
    n = int(round((t1 - t0 + QUIETO) * FPS))
    voltear, ve, centros, giro = [], [], [], []

    def anota(X, q, largo):
        ve.append(largo)
        giro.append(q["giro"])
        centros.append([float(q["centro"][0]), 0.0, float(q["centro"][1])])

    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        wA = 1.0 - float(_suave(i / (0.4 * n)))
        X, largo, q = cuadro(f(t), None if i < n else p.L, wA, 0.0, not p.viejas)
        # Los primeros cuadros, desde la pose A exacta.
        if not i:
            de_A, falta = A.X - X, p.LA - largo
        w = 1.0 - float(_suave(i / 15))
        voltear.append(X + de_A * w)
        anota(X, q, largo + falta * w)
    # ---- Con el motor ----------------------------------------------------------------------
    # Solo la gruesa y lo que se ve del cordino: lo que pasa del pescador doble no toca nada.
    act = [None, None]
    act[g] = np.arange(cortes[g], cortes[g + 1])
    act[m] = cortes[m] + np.arange(N // 2 - p.kB, N // 2 + p.kB)
    activos = np.concatenate(act)
    cortes_ = np.cumsum([0, len(act[0]), len(act[1])])
    f, t0, t1 = pista(llaves[ultimo + 1:])
    n, nA = int(round((t1 - t0) * FPS)), int(round(ASENTAR * FPS))
    a_prev[:] = [0.0, 0.0]
    Xs, cuadros, a_B = [voltear[-1]], [], None
    LA, LB = (np.linalg.norm(np.diff(P.X[activos], axis=0), axis=1) for P in (A, B))
    LA[p.kB * 2 - 1 if m == 0 else len(act[0]) - 1] = h
    t_pasa = next((k["t"] for k in llaves[ultimo + 2:]), t0) if p.viejas else t0 - 1.0
    for i in range(n + nA + 1):
        t = min(t0 + i / FPS, t1)
        w = float(_suave(i / n))
        if i >= n:
            X, largo, q = B.X.copy(), p.L, dict(giro=IZQUIERDA, centro=llaves[-1]["centro"], alza=0.0)
        elif i:
            wB = float(_suave((t - (t1 - 0.6 * TIRAR)) / (0.6 * TIRAR)))
            X, largo, q = cuadro(f(t), p.L, 0.0, wB, t >= t_pasa - 0.5)
            if a_B is None and i >= n - 15:
                a_B = B.X - cuadro(f(t1), p.L, 0.0, 1.0, True)[0]
            if a_B is not None:
                X = X + a_B * float(_suave((i - n + 15) / 15))          # los últimos, hasta la pose B exacta
        if i:
            Xs.append(X)
            anota(X, q, largo)
        rig = RESORTE if i <= n else RESORTE + (RESORTE_FIN - RESORTE) * ((i - n) / nA) ** 2
        Ga, L_ = Xs[-1][activos], LB if i >= n else np.where(np.abs(LA - h) < 0.02 * h, LA, h) * (1 - w) + LB * w
        cc = [None, None]
        for c in (g, m):
            a_, b_ = cortes_[c], cortes_[c + 1]
            cc[c] = _cuadro_largo(Ga[a_:b_], h, np.full(b_ - a_, rig), [0] if c == g else [0, b_ - a_ - 1], suelto=False,
                                  largos=L_[a_:b_ - 1])
        cuadros.append(_juntar(cc, cortes_, h))
    nv = len(voltear) - 1
    en = lambda t: nv + int(round((t - t0) * FPS))
    fin = en(t1)
    paso = {k: en(llaves[i]["t"]) for k, i in (("debajo", ultimo + 3), ("dentro", len(llaves) - 2))} if p.viejas else {
        "dentro": en(llaves[-2]["t"])}
    fases, a = {"voltear": (0, nv)}, nv + 1
    for k, b in [*paso.items(), ("tirar", fin), ("asentar", fin + nA)]:
        fases[k] = (a, b)
        a = b + 1
    return Guia(voltear, cuadros, activos, cortes_, fases, ve, centros, giro, {"X": Xs})


# --------------------------------------------------------------------------
# El paso atado
# --------------------------------------------------------------------------
JUNTO_A_EL = 4.0   # d: lo que entra al pescador doble, desde esto antes, no cuenta como que lo toca
HUNDE = 0.05       # d: la punta del anillo descansa en la mesa; más abajo que esto, se mete


def se_ve(X, visible) -> np.ndarray:
    """Los nodos del anillo que se ven en el cuadro X (`visible_de`)."""
    a, b = int(visible[1]), int(visible[2])
    medio, k = a + (b - a) // 2, int(visible[0] + 0.5 + 1e-3)
    return np.asarray(X, float)[medio - k:medio + k]


def holgura_del_pescador(X, visible, h: float) -> tuple[float, float]:
    """Lo que queda en un cuadro X entre el pescador doble y las dos cuerdas, y entre la punta del anillo y la mesa, en d; menos
    de 0, se mete. Sus dos barriles, de GRUESO, van a LADO de su eje; sin contar los tramos que le entran, a JUNTO_A_EL."""
    from scipy.spatial import cKDTree
    X, C = np.asarray(X, float), se_ve(X, visible)
    *_, centro, u = lugar_del_pescador(X, visible)
    eje = centro + np.linspace(-(ATRAS - 0.5), ATRAS - 0.5, 41)[:, None] * u
    eje = np.vstack([eje + [0.0, LADO, 0.0], eje - [0.0, LADO, 0.0]])
    j = int(round(JUNTO_A_EL / h))
    otra = np.vstack([X[:int(visible[1])], X[int(visible[2]):]])
    cuerdas = min(float(cKDTree(P).query(eje)[0].min()) - GRUESO - r for P, r in ((C[j:len(C) - j], 0.5), (otra, 0.75)))
    return cuerdas, float(centro[2] + ADELANTE * u[2] - (EJE - 0.5) * math.hypot(u[0], u[1]) - 0.5)


def animar_anillo(A, B, m: int):
    """El paso de A a B del anillo m, atado (`animar.Animado`): «voltear» como va en la guía, y de ahí, con el motor, lo que
    se ve (`guia_tramos`). Lo que pasa del pescador doble sigue delante de él. Comprueba, como `dos_cuerdas.animar_cuerdas`,
    que nada quede a menos de dmin ni se atraviese, el largo de cada cuerda (±0,5 %), que termine en la pose con sus cruces, y
    que el pescador doble no se meta en ninguna cuerda. Da, en `visible`, hasta dónde se ve el anillo en cada cuadro
    (`visible_de`), y en las medidas, `se_aparta`, lo más que el motor se apartó de la guía, y `holgura_pescador`, lo menos que
    queda junto al pescador doble, y `pescador_en_la_mesa`, entre la punta del anillo y la mesa, con su cuadro."""
    import time

    from .animar import ACERCAR_FIN, ASENTAR_MAS, LIMITE_FIN, Animado
    from .dos_cuerdas import fallas_al_terminar
    from .fisica.atar import FPS, comprobar, recta, seguir
    t0 = time.time()
    G = guia_tramos(A, B, m)
    act, grosores = G.activos, list(B.grosores)
    guia, fases = list(G.cuadros), dict(G.fases)
    nv = len(G.voltear) - 1
    c = seguir(G.voltear[-1][act], guia, None, cortes=G.cortes, grosores=grosores)
    for mas_s in ASENTAR_MAS:
        if np.max(np.linalg.norm(c.X[-1] - B.X[act], axis=1)) <= LIMITE_FIN:
            break
        guia = guia + [guia[-1]] * max(1, int(round(mas_s * FPS)))
        c = seguir(G.voltear[-1][act], guia, None, cortes=G.cortes, grosores=grosores, desde=c)
    fases["asentar"] = (fases["asentar"][0], nv + len(guia) - 1)
    medidas = {"cuadros_guia": nv + len(guia), "esperas": c.esperas, "newton": c.newton,
               "segundos_seguir": round(time.time() - t0, 1), "mueve": B.nombres[m]}
    # Todos los nodos: lo que no se ve va con el pescador doble, por donde iba en la guía.
    a, b = int(B.cortes[m]), int(B.cortes[m + 1])
    ve0, ve1 = (int(q) for q in act[(act >= a) & (act < b)][[0, -1]])

    def entero(x, X):
        Y = X.copy()
        Y[act] = x
        Y[a:ve0] += Y[ve0] - X[ve0]
        Y[ve1 + 1:b] += Y[ve1] - X[ve1]
        return Y
    de_guia = [G.X[min(nv + i, len(G.X) - 1)] for i in range(len(c.X))]
    aparta = [float(np.max(np.linalg.norm(x - X[act], axis=1))) for x, X in zip(c.X, de_guia)]
    medidas["se_aparta"] = (round(max(aparta), 2), nv + int(np.argmax(aparta)))
    X = G.voltear[:-1] + [entero(x, Y) for x, Y in zip(c.X, de_guia)]
    fallas, d = fallas_al_terminar(B, X[-1])
    medidas["distancia_final"] = round(d, 4)
    n_motor = len(X)
    X += recta(X[-1], B.X, max(1, int(round(ACERCAR_FIN * FPS))))
    fases["acercar"] = (n_motor, len(X) - 1)
    visible = [visible_de(G.ve[min(i, len(G.ve) - 1)] / B.h, a, b) for i in range(len(X))]
    fallas += [f"Paso {B.n}: {f}" for f in comprobar([x[act] for x in X], None, medio={nv + i: q for i, q in c.medio.items()},
                                                     cortes=G.cortes, grosores=grosores)]
    L = np.array([[float(np.sum(np.linalg.norm(np.diff(x[act][i:j], axis=0), axis=1))) / ((j - i - 1) * B.h)
                   for i, j in zip(G.cortes[:-1], G.cortes[1:])] for x in X])
    medidas["largo"] = [(round(float(L[:, k].min()), 4), round(float(L[:, k].max()), 4)) for k in range(2)]
    for k, nombre in enumerate(B.nombres):
        if L[:, k].min() < 0.995 or L[:, k].max() > 1.005:
            fallas.append(f"Paso {B.n}: el largo de la {nombre} va de {L[:, k].min():.4f} a {L[:, k].max():.4f} del nominal; "
                          "el máximo es ±0,5 %.")
    queda, mesa = zip(*(holgura_del_pescador(x, q, B.h) for x, q in zip(X, visible)))
    medidas["holgura_pescador"] = (round(min(queda), 2), int(np.argmin(queda)))
    medidas["pescador_en_la_mesa"] = (round(min(mesa), 2), int(np.argmin(mesa)))
    if min(queda) < 0:
        fallas.append(f"Paso {B.n}: en el cuadro {int(np.argmin(queda))}, el pescador doble se mete {-min(queda):.2f} d en una "
                      "cuerda.")
    if min(mesa) < -HUNDE:
        fallas.append(f"Paso {B.n}: en el cuadro {int(np.argmin(mesa))}, la punta del anillo se mete {-min(mesa):.2f} d en la "
                      "mesa.")
    medidas["segundos_motor"] = round(time.time() - t0, 1)
    return Animado(B.n, "anillo", X, {}, {}, fases, fallas, medidas, visible)
