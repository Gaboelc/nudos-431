"""«En la práctica» del pescador: el viento roto de la tienda (`viento-roto`).

El viento del alero 2, el del medio del costado, se rompió, y sus dos partes se unen con un pescador. La de arriba sigue atada
en su anilla, con el nudo de liberación rápida, y la de abajo está suelta de su estaca: la mano la tiene, fuera del cuadro, y
lo que le sobra está en la tierra. Lo que se ve (los planos aprobados, `planos.PLANOS`):
1. **Los pasos,** entre la anilla y la estaca. En la ficha los chicotes que esperan van acostados en la mesa; aquí cuelgan.
2. **Paso 6:** la mano tira de la parte de abajo, la tienda aguanta la de arriba, y los nudos se corren hasta toparse y se traban
   (el paso 6 y el apretado del atado). La parte de arriba no cambia de largo, así que el nudo baja hacia la estaca lo que la
   cuerda sale de él.
3. **A la estaca:** la parte de abajo queda en su estaca con el tensor ajustable del lugar. Ningún plano lo muestra: es un corte.
4. **Viento:** las ráfagas mueven el viento entero, de la anilla al tensor, y el pescador va con él.

La pieza: la parte de arriba en `X`, del firme al chicote, con su línea hasta la anilla en `cuerdas["linea"]`; y la de abajo entera
en `cuerdas["otra"]`, de su chicote a su otra punta.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "viento-roto"
ARRIBA = 20.0           # d: de la anilla (de su nudo) a donde empieza el atado: el pescador queda en el medio de sus tomas
MANO = 18.0             # d: del atado a la mano que tiene la parte de abajo; así queda fuera del cuadro
FLOJA, TENSA = 3.0, 1.5   # d: la comba mientras se ata y la de los vientos del lugar (`lugares.VIENTO_COMBA`)
JUNTA_DESDE, JUNTA_ANCHO = 13.0, 9.0   # d: del nudo a donde cada firme pasa a la línea que va de la anilla a la estaca
CORTA = 8.0             # d: la punta de cada firme que pasa a su línea: en el motor es la que tira, y se dobla
CAE_DESDE, CAE_ANCHO = 5.0, 6.0   # d: del centro del nudo, donde el chicote que espera empieza a caer, y lo que tarda
CAE_ARRIBA = 0.5        # el chicote de arriba espera parado, como en la ficha: a 10 cm, la cuerda solo se inclina
DETRAS = 0.35           # y se va hacia atrás de la otra cuerda, por cada d que baja
LEVANTA_S = 2.0         # s: lo que tarda la mano en llevar a su camino el chicote que esperaba (los pasos van a 4 veces)
VIENTO_S = 15.0         # s
H_MOTOR = 0.6           # d
QUIETOS = 4             # nodos de cada punta que no se mueven en el viento (los nudos de la anilla y de la estaca)
Z = np.array([0.0, 0.0, 1.0])


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def partir(X) -> int:
    """El atado trae las dos cuerdas seguidas, cada una del firme al chicote: el primer nodo de la segunda."""
    return int(np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1).argmax()) + 1


def al_eje(Q) -> np.ndarray:
    """La cuerda Q en la ficha (del firme al chicote) con su firme llevado, lejos del nudo, a la línea que une las dos partes:
    en la mesa los dos firmes van uno junto al otro, a 1,2 d."""
    Q = np.array(Q, float)
    cerca = np.flatnonzero(np.abs(Q[:, 0]) < JUNTA_DESDE)
    n = int(cerca[0]) if len(cerca) else 0
    g = 1.0 - P.suave((np.abs(Q[:n, 0]) - JUNTA_DESDE) / JUNTA_ANCHO)
    # Con la dirección que ya trae: donde empieza, sigue igual.
    Q[:n, 1] *= g
    Q[:n, 2] = 0.5 + (Q[:n, 2] - 0.5) * g
    return Q


def cuelga_la_punta(W, centro, peso: float, atras=None) -> np.ndarray:
    """La cuerda W (en el mundo, del firme al chicote) con su chicote cayendo por su peso desde `CAE_DESDE` d del centro del
    nudo (la parte `peso`: 0, como en la ficha). Con `atras`, se va un poco hacia ahí al caer. El nudo y el firme no cambian."""
    W = np.asarray(W, float)
    if peso <= 0.0:
        return W
    s = P.suave((np.linalg.norm(W - np.asarray(centro, float), axis=1) - CAE_DESDE) / CAE_ANCHO)
    w = peso * np.minimum.accumulate(s[::-1])[::-1]
    abajo = _u(-Z + (0.0 if atras is None else DETRAS * np.asarray(atras, float)))
    # El marco en que `abajo` es la vertical.
    lado = _u(np.cross([0.0, 1.0, 0.0], -abajo))
    F = np.column_stack([lado, np.cross(-abajo, lado), -abajo])
    d = np.diff(W, axis=0)
    L = np.linalg.norm(d, axis=1)
    d = L[:, None] * (P._hacia_abajo((d / L[:, None]) @ F, w[1:]) @ F.T)
    out = np.vstack([W[:1], W[0] + np.cumsum(d, axis=0)])
    n = int(np.flatnonzero(w > 0)[0]) if (w > 0).any() else len(W)
    out[:n] = W[:n]
    out[n:, 2] += w[n:] / peso * (P.tierra(out[n:, 2]) - out[n:, 2])
    return out


class EnLaTienda:
    """El viento roto entre el nudo de su anilla (`seno`, del chicote al firme) y el tensor de su estaca (`Y`, del firme al
    chicote). Lleva la ficha a la línea que va de uno al otro."""

    def __init__(self, seno, Y):
        self.seno, self.Y = np.asarray(seno, float), np.asarray(Y, float)
        self.S = self.seno[-1]
        self.D = float(np.linalg.norm(self.Y[0] - self.S))
        c = _u(self.Y[0] - self.S)
        frente = _u(np.cross(c, Z))             # la cara de la ficha, hacia donde están sus tomas
        self.R = np.column_stack([c, np.cross(frente, c), frente])

    def pone(self, Q, x0: float) -> np.ndarray:
        """La cuerda Q de la ficha en su lugar, con lo que está en `x0` a `ARRIBA` d del nudo de la anilla."""
        return self.S + (np.asarray(Q, float) - [x0 - ARRIBA, 0.0, 0.5]) @ self.R.T

    def comba(self, W, cuanto: float) -> np.ndarray:
        W = np.array(W, float)
        u = np.clip((W - self.S) @ self.R[:, 0] / self.D, 0.0, 1.0)
        # Lo que está en la tierra se queda en ella.
        W[:, 2] = np.maximum(W[:, 2] - 4.0 * cuanto * u * (1.0 - u), np.minimum(W[:, 2], 0.5))
        return W

    def linea(self, a, ta, b, tb) -> np.ndarray:
        """De a, saliendo con la dirección ta, a b, llegando con tb: la cuerda dobla enseguida y sigue derecha."""
        largo = float(np.linalg.norm(np.asarray(b) - a))
        return P.curva(a, ta, b, tb, n=max(int(largo / 0.1), 12))

    def suelta(self, a, ta, resto: float) -> np.ndarray:
        """La parte de abajo desde a, saliendo con la dirección ta, con la mano a `MANO` d: derecha hasta ella, y lo demás cae
        y queda en la tierra."""
        from .cumbrera import H, cuelga, redondeada
        c = self.R[:, 0]
        mano = np.asarray(a, float) + (MANO + CORTA) * c
        C = P.unir(self.linea(a, ta, mano, c), cuelga(mano, resto - MANO - CORTA + 2.0, c - 0.6 * self.R[:, 2]))
        C = P.remuestrear(C, H)
        return P.prefijo(redondeada(C, [(0, int(0.5 * MANO / H))]), resto)


def armar(Xs: list, fases: dict, fallas: list, seno, Y, h: float, viento, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha: las dos cuerdas, cada una del firme al chicote, con sus fases y sus
    fallas), el nudo de la anilla y el tensor de la estaca. `viento(C, fijos)` da los cuadros de una cuerda en el viento."""
    from .cumbrera import _parejos
    T = EnLaTienda(seno, Y)
    c, atras = T.R[:, 0], -T.R[:, 2]
    j = partir(Xs[0])
    corta = int(round(CORTA / h))
    A = [al_eje(np.asarray(q, float)[corta:j]) for q in Xs]
    B = [al_eje(np.asarray(q, float)[j + corta:]) for q in Xs]
    n = len(Xs)
    k6 = fases["paso 6"][0]
    # Lo que la cuerda de abajo mide: la que hay cuando ya está en su estaca.
    b = T.pone(B[-1], A[-1][0, 0])
    hasta_y = T.linea(b[0], _u(b[0] - b[3]), T.Y[0], _u(T.Y[3] - T.Y[0]))
    resto = P.largo(P.unir(hasta_y, T.Y))
    nb = int(math.ceil(resto / h)) + 1
    levanta = int(round(LEVANTA_S * P.FPS))

    def espera(k: int, paso: str) -> float:
        """1 mientras el chicote espera su turno; la mano lo levanta al empezar su paso."""
        return 1.0 - float(P.suave((k - fases[paso][0]) / levanta))

    # Los firmes salen del nudo con el apretado: la comba baja con ellos.
    sale = np.array([B[k][0, 0] - A[k][0, 0] for k in range(n)])
    sale = np.clip((sale - sale[k6]) / max(sale[-1] - sale[k6], 1e-6), 0.0, 1.0)
    sale[:k6] = 0.0
    salida = _u(T.seno[-1] - T.seno[-4])

    def cuadro(k: int, atada: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """La parte de arriba, su línea y la de abajo entera, en el cuadro k del atado."""
        x0, comba = A[k][0, 0], FLOJA + (TENSA - FLOJA) * float(sale[k])
        centro = T.pone([[0.0, 0.0, 1.0]], x0)[0]
        a = cuelga_la_punta(T.pone(A[k], x0), centro, CAE_ARRIBA * espera(k, "paso 4"), atras)
        b = cuelga_la_punta(T.pone(B[k], x0), centro, espera(k, "paso 2"))
        l = T.linea(T.S, salida, a[0], _u(a[3] - a[0]))
        baja = P.unir(hasta_y, T.Y) if atada else T.suelta(b[0], _u(b[0] - b[3]), resto)
        otra = np.vstack([b[::-1], _parejos(baja, nb)[1:]])
        return T.comba(a, comba), T.comba(P.unir(T.seno, l), comba), T.comba(otra, comba)

    X, lineas, otras = map(list, zip(*(cuadro(k) for k in range(n))))
    f = {p: tuple(int(v) for v in fases[p]) for p in ("paso 1", "paso 2", "paso 3", "paso 4", "paso 5")}
    f["paso 6"] = (int(k6), n - 1)
    for lista, q in zip((X, lineas, otras), cuadro(n - 1, atada=True)):
        lista.append(q)
    f["a la estaca"] = (n - 1, n)

    # El viento, con el motor, en una sola cuerda de la anilla al tensor: cada nodo va con lo que se mueve la cuerda donde él está.
    u = np.linspace(0.0, 1.0, int(round(T.D / H_MOTOR)) + 1)
    C = T.comba(T.S + (u * T.D)[:, None] * c, TENSA)
    cuadros, malas, med = viento(C, list(range(QUIETOS)) + list(range(len(C) - QUIETOS, len(C))))
    quietas = [np.asarray(q[-1], float) for q in (X, lineas, otras)]
    donde = [np.clip((q - T.S) @ c / T.D, 0.0, 1.0) for q in quietas]
    # El nudo de la anilla y el tensor no se mueven, aunque alguna parte suya quede a la altura de la línea.
    donde[1][:len(T.seno)] = 0.0
    donde[2][-int(np.ceil(P.largo(T.Y) / (resto / (nb - 1)))):] = 1.0
    for q in cuadros:
        D = np.asarray(q, float) - C
        for lista, base, v in zip((X, lineas, otras), quietas, donde):
            lista.append(base + np.column_stack([np.interp(v, u, D[:, i]) for i in range(3)]))
    f["viento"] = (n, len(X) - 1)

    n_l = max(len(P.remuestrear(l, h)) for l in lineas)
    lineas = np.stack([_parejos(l, n_l) for l in lineas]).astype(np.float32)
    X = [np.asarray(x, np.float32) for x in X]
    cuerdas = {"linea": {"desde": 0, "pos": lineas}, "otra": {"desde": 0, "pos": np.stack(otras).astype(np.float32)}}
    q1, peor = P.quiebres(X, cuerdas, len(X), [("linea", False), ("X", False)], atado=n - 1)
    q2, peor2 = P.quiebres(X, cuerdas, len(X), [("otra", False)], atado=n - 1)
    peor = {**peor, **peor2}
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "corre": round(float(sale_d(A, B, k6)), 2),
               "resto": round(resto, 1), "viento": med, "quiebres": peor,
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0)}
    return Escena33(X, f, list(fallas) + q1 + q2 + [f"viento: {m}" for m in malas], medidas, cuerdas=cuerdas,
                    datos={"seno": T.seno.tolist()})


def sale_d(A: list, B: list, k6: int) -> float:
    """La cuerda que sale de los dos nudos al apretarlos, desde el paso 6."""
    return (B[-1][0, 0] - A[-1][0, 0]) - (B[k6][0, 0] - A[k6][0, 0])


def al_viento(C, fijos):
    """La línea C en el viento de la tienda (el del tensor ajustable, que va de través a los vientos de ese costado)."""
    from ..fisica.materiales import CUERDA_8MM
    from .tensor import campo
    from .viento import al_viento as sopla
    T = CUERDA_8MM.peso_por_d * P.largo(C) ** 2 / (8.0 * TENSA)         # la tensión con que cuelga `TENSA` d
    v = sopla(C, campo(), VIENTO_S, tension=T, fijos=fijos)
    return v.X[1:], list(v.fallas), {**v.medidas, "tension": round(T, 2)}


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del pescador con los tramos de su atado."""
    from .. import lugares as L
    from .puntas import en_la_anilla
    l = L.lugar("tienda")
    p = next(q for nombre, _, q in l.nudos if nombre == "vientos")
    v = next(v for v in p["vientos"] if v["roto"])
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    seno = en_la_anilla(l.objeto(v["anilla"]))
    Y = L.tensor_hacia(L.tensor_de_la_ficha(), l.objeto(v["estaca"]).datos, seno[-1])
    return armar([np.asarray(x, float) for x in Xs], fases, fallas, seno, Y, h, al_viento, aviso)
