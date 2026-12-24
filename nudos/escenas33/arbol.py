"""«En la práctica» de la media llave y dos cotes: el viento de atrás de la tienda, al árbol (`viento-al-arbol`).

El viento de lo alto del palo de atrás baja al árbol de 20 cm y se ata a 1 m, con el nudo de la lección atado en un tronco de
ese grueso. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** en el tronco, con la línea a la tienda ya tensa (Gabriel, 23 dic: «Sí, ya tensa»). En la ficha la cola espera acostada en la mesa, detrás del
   poste; aquí, detrás del tronco, cuelga (`cola_colgada`). En el paso 2 (`mas_seguido`), la vuelta que la punta da por
   detrás, donde no se ve, va más rápido, y lo último, que casi no se mueve, en `ASIENTA_S`.
2. **Apretar:** el nudo se cierra con la línea quieta: lo que cede sale por el chicote (`firme_quieto`).
3. **Viento** (pieza 4): las ráfagas llegan de un lado y terminan llegando del otro (`campo`). La línea se mueve desde el
   primer cote, y las vueltas y los cotes no se corren.

La pieza: la cuerda del atado en `X`, del firme al chicote, y en `cuerdas["linea"]` la de antes, con su nudo en la anilla de la
tienda (`puntas.en_la_anilla`).
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "viento-al-arbol"
ANILLA = "anilla-palo-atras"
ARBOL = "arbol"
COMBA = 1.5             # d: la de la línea, como los vientos del lugar (`lugares.VIENTO_COMBA`)
PUNTA = 6.0             # d: del final del chicote, donde se mide hacia dónde sigue
ENDEREZA = 4.0          # d: lo que tarda en tomar esa dirección, si la punta termina curva
ESCONDIDA = (11.0, 18.0)    # s del paso 2: la punta va por detrás del tronco y no se ve
ESCONDIDA_RAPIDO = 3.0  # veces más rápido, para que la mano no se pierda
CAMBIA_PASO = 1.0       # s: lo que tarda en tomar esa rapidez y en dejarla
CORTA_EN = 30.3         # s del paso 2: de aquí a su final la cuerda se acomoda menos de 2 d, en 5 s
ASIENTA_S = 0.6         # s: y aquí tarda esto
DEJA = 4.0               # d: del eje del tronco a donde el firme empieza a subir hacia la tienda, recién salido de él
DETRAS = 4.0            # d: de la cara del tronco, por detrás, donde la cola empieza a colgar: más que las vueltas
COLA_R = 27.0           # d: el radio con que dobla: más de lo que la cola se separa hacia arriba (25 d), o se cruzaría consigo
COLA_CAE = math.radians(75.0)
VIENTO_S = 15.0         # s: las tomas de la ráfaga, del nudo en el viento y de lejos
CAMBIA = (4.5, 8.5)     # s: entre la primera ráfaga y la última, el viento cambia de lado
QUIETOS = 4             # nodos de cada punta de lo que mueve el viento que no se mueven
SALE_DEL_COTE = 3.0     # d: del cote de afuera, por el firme, a donde la cuerda ya se mueve con el viento
H_MOTOR = 0.6           # d: los nodos de la línea en el motor
NODOS = 600             # de la línea
ENTRA_MAX = 0.1         # d: lo que la cuerda, que es blanda, se puede hundir en el tronco
Z = np.array([0.0, 0.0, 1.0])


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def mas_seguido(Xs: list, fases: dict) -> tuple[list, dict]:
    """El atado con el paso 2 más seguido: `ESCONDIDA_RAPIDO` veces más rápido mientras la punta va por detrás del tronco, y lo
    último (desde `CORTA_EN`) en `ASIENTA_S`. La cuerda pasa por las mismas formas."""
    a, b = fases["paso 2"]
    d0, d1 = (a + _q(s) for s in ESCONDIDA)
    k, n, pasa = a + _q(CORTA_EN), _q(ASIENTA_S), _q(CAMBIA_PASO)
    if b - k <= n:
        return list(Xs), dict(fases)
    t, cuando = float(a), []
    while t < k:
        cuando.append(t)
        rapido = P.suave((t - d0) / pasa) * P.suave((d1 - t) / pasa)
        t += 1.0 + (ESCONDIDA_RAPIDO - 1.0) * float(rapido)
    cuando += [k + (b - k) * (1.0 - (1.0 - j / n) ** 2) for j in range(1, n + 1)]     # llega frenando
    medio = []
    for t in cuando:
        i = min(int(t), b - 1)
        medio.append((1 - (t - i)) * np.asarray(Xs[i], float) + (t - i) * np.asarray(Xs[i + 1], float))
    quita = b - a + 1 - len(medio)
    return list(Xs[:a]) + medio + list(Xs[b + 1:]), {f: (x - quita if x >= b else x, y - quita if y >= b else y)
                                                     for f, (x, y) in fases.items()}


def _sigue(Q, s, x) -> np.ndarray:
    """La cuerda Q (con sus largos `s`) a `x` d de su final: sale con la dirección que trae y, en `ENDEREZA` d, toma la de sus
    últimos `PUNTA` d. Derecho desde el primer nodo, la punta curva de la media llave en el poste del toldo hacía una esquina
    de 35° (24 dic)."""
    def hacia(d):
        t = Q[-1] - Q[int(np.searchsorted(s, s[-1] - d))]
        return t / np.linalg.norm(t)

    u = np.linspace(0.0, max(float(np.max(x)), ENDEREZA), 400)
    w = P.suave(np.clip(u / ENDEREZA, 0.0, 1.0))[:, None]
    D = (1.0 - w) * hacia(0.5) + w * hacia(PUNTA)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    C = np.vstack([np.zeros(3), np.cumsum((D[1:] + D[:-1]) / 2 * np.diff(u)[:, None], axis=0)])
    return Q[-1] + np.column_stack([np.interp(x, u, C[:, j]) for j in range(3)])


def firme_quieto(Xs: list, fases: dict) -> list:
    """El atado con su firme quieto al apretar. En el motor, el firme jala y la cuerda entera da la vuelta al tronco (18 d); con
    la línea ya tensa eso no pasa. Cada cuadro es la misma curva del motor, con sus nodos corridos a lo largo lo que el firme
    avanzó: el nudo se cierra igual, y esa cuerda queda en el chicote, que sigue derecho."""
    a, b = fases["apretar"]
    Q0 = np.asarray(Xs[a], float)
    s0 = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q0, axis=0), axis=1))]
    u = (Q0[0] - Q0[3]) / np.linalg.norm(Q0[0] - Q0[3])
    out = list(Xs)
    for k in range(a + 1, b + 1):
        Q = np.asarray(Xs[k], float)
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        S = s0 + max(0.0, float((Q[0] - Q0[0]) @ u))
        R = np.column_stack([np.interp(S, s, Q[:, j]) for j in range(3)])
        pasa = S > s[-1]
        if pasa.any():
            R[pasa] = _sigue(Q, s, S[pasa] - s[-1])
        out[k] = R
    return out


def cola_colgada(W, o, d, r: float) -> np.ndarray:
    """La cuerda W (en el mundo) con lo que está detrás del tronco colgando: se dobla hacia abajo desde `DETRAS` d de su cara.
    Depende de dónde está cada nodo y no de su número, así que la cola que la mano va sacando no brinca."""
    from .redondo import doblado
    return doblado(W, o, -np.asarray(d, float), -Z, r + DETRAS, COLA_R, COLA_CAE)


def sin_esquina(W, o, d, v, dobla: float, ang: float) -> np.ndarray:
    """La cuerda W (del firme al chicote) con su firme sin la esquina de `doblado`, que quedaba en el aire a `dobla` d del eje:
    con la línea tensa, sube poco a poco desde que deja el tronco (`DEJA`). El redondeo es una parábola que sale y llega con la
    dirección de los dos lados. Lo que está pegado al firme, los cotes, sube con él; lo demás no cambia."""
    from scipy.spatial import cKDTree
    W = np.array(W, float)
    x = (W - o) @ d
    fin = int(np.argmax(x < DEJA)) if (x < DEJA).any() else len(W)     # el firme: hasta que llega al tronco
    m = dobla - DEJA
    sube = np.where(x < dobla + m, np.maximum(x - DEJA, 0.0) ** 2 / (4.0 * m), x - dobla) - np.maximum(x - dobla, 0.0)
    lejos = np.zeros(len(W)) if fin == len(W) else np.r_[np.zeros(fin), cKDTree(W[:fin]).query(W[fin:])[0]]
    con_el = P.suave(np.clip((4.0 - lejos) / 2.5, 0.0, 1.0))           # entero hasta 1,5 d del firme, nada desde 4
    return W + (math.tan(ang) * sube * con_el)[:, None] * v


def en_el_tronco(Xs: list, o, r: float) -> list[str]:
    """La falla de los cuadros en que la cuerda entra en el tronco, un cilindro parado en `o` de radio r."""
    limite = r + 0.5 - ENTRA_MAX
    D = np.array([np.hypot(X[:, 0] - o[0], X[:, 1] - o[1]).min() for X in Xs])
    mal = np.nonzero(D < limite)[0]
    if not len(mal):
        return []
    return [f"la cuerda entra en el tronco en {len(mal)} cuadros, del {mal[0]} al {mal[-1]}: a {D.min():.2f} d del eje en el "
            f"{int(D.argmin())}, y se tocan a {r + 0.5:.2f}"]


def donde_empieza_el_nudo(X) -> int:
    """El nodo del firme (la cuerda X va del firme al chicote) a `SALE_DEL_COTE` d del cote de afuera: el primero que tiene otra
    parte de la cuerda pegada, menos eso."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    pares = cKDTree(X).query_pairs(1.2, output_type="ndarray")
    pares = pares[np.abs(s[pares[:, 0]] - s[pares[:, 1]]) > 4.0]
    if not len(pares):
        raise ValueError("la cuerda no se toca: no hay nudo")
    return int(np.searchsorted(s, s[pares.min()] - SALE_DEL_COTE))


def campo():
    """El viento de la escena: de través a la línea, con tres ráfagas, que cambia de lado entre la primera y la última."""
    from ..fisica.viento import Campo, Racha
    from .viento import Gira
    a, b = CAMBIA
    base = Campo(np.array([0.0, 1.0, 0.0]), media=4.0, desde=0.0, subir=1.0,
                 rachas=(Racha(1.8, 2.2, 5.0), Racha(6.5, 2.5, 5.0), Racha(11.0, 2.0, 5.0)))
    return Gira(base, lambda t: math.pi * float(P.suave((t - a) / (b - a))))


def al_viento(L, X, i: int, segundos: float = VIENTO_S):
    """La línea L (de la tienda al firme) y el firme de X hasta su nodo i, en una sola cuerda, en el viento: los cuadros de cada
    una, con sus mismos nodos, y las fallas y medidas."""
    from ..fisica.materiales import CUERDA_8MM
    from .viento import al_viento as sopla
    L, X = np.asarray(L, float), np.asarray(X, float)
    C = np.vstack([L, X[1:i + 1]])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    n = int(round(s[-1] / H_MOTOR)) + 1
    u = np.linspace(0.0, s[-1], n)

    def pasar(Q, de, a):
        return np.column_stack([np.interp(a, de, Q[:, j]) for j in range(3)])

    S = pasar(C, s, u)
    # La tensión con que la cuerda cuelga COMBA: su peso por el largo al cuadrado, sobre 8 veces la comba.
    T = CUERDA_8MM.peso_por_d * s[-1] ** 2 / (8.0 * COMBA)
    v = sopla(S, campo(), segundos, tension=T, fijos=list(range(QUIETOS)) + list(range(n - QUIETOS, n)))
    # Se suma lo que se movió cada nodo, y así el primer cuadro es el mismo de antes.
    lineas, Xs = [], []
    for q in v.X[1:]:
        D = C + pasar(np.asarray(q, float) - S, u, s)
        Y = X.copy()
        Y[:i + 1] = D[len(L) - 1:]
        lineas.append(D[:len(L)])
        Xs.append(Y)
    return lineas, Xs, list(v.fallas), {**v.medidas, "tension": round(T, 2)}


def armar(Xs: list, fases: dict, fallas: list, arbol: dict, z: float, nudo, h: float, viento=al_viento,
          aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, del firme al chicote, con sus fases y fallas), los
    datos del árbol, la altura del nudo y el de la tienda en su anilla (del chicote al firme). Los nodos, cada h."""
    from .puntas import INCLINA_R, SOBRE_LA_CARA, hacia
    from .redondo import _hasta, _u, doblado, linea
    from .tensor import _repartida
    r, eje = float(arbol["r"]), np.asarray(arbol["en"], float)
    nudo = np.asarray(nudo, float)
    q, t = nudo[-1], _u(nudo[-1] - nudo[-4])
    d = hacia(eje, r, q)
    # Como la copia (`puntas.media_llave`): el eje del poste de la ficha va hacia arriba, y las vueltas bajan.
    R = np.column_stack([Z, -d, np.cross(Z, -d)])
    o = np.array([eje[0], eje[1], z])
    M = P.matriz(R, o - R @ np.array([0.0, 0.0, r + 1.0]))
    Xs, fases = mas_seguido(firme_quieto(Xs, fases), fases)
    v = Z if q[2] >= z else -Z
    desde = r + SOBRE_LA_CARA
    ang = _hasta(P.en_el_mundo(M, Xs[-1]), 0, q, o, d, v, desde, INCLINA_R)
    dobla = desde + INCLINA_R * math.tan(ang / 2)
    X = [cola_colgada(sin_esquina(doblado(P.en_el_mundo(M, Q), o, d, v, desde, INCLINA_R, ang), o, d, v, dobla, ang), o, d, r)
         for Q in Xs]
    lineas = []

    def entera(C):
        """La curva con sus puntos cada h o un poco menos, de punta a punta: su final es donde empieza el nudo."""
        return P.remuestrear(C, P.largo(C) / math.ceil(P.largo(C) / h))
    for W in X:
        # `linea` va del firme a la tienda; la escena, de la tienda al firme.
        lineas.append(_repartida(P.unir(*linea(W[0], _u(W[0] - W[3]), q, -t, COMBA)), NODOS)[::-1])
    lineas[-1] = entera(lineas[-1])
    n_atado = len(X)
    i = donde_empieza_el_nudo(X[-1])
    ls, xs, malas, med = viento(lineas[-1], X[-1], i)
    lineas += ls
    X += xs
    fases["viento"] = (n_atado - 1, len(X) - 1)
    lineas = [entera(P.unir(nudo, L)) for L in lineas]
    pos = np.full((len(X), max(len(L) for L in lineas), 3), np.nan)
    for k, L in enumerate(lineas):
        pos[k, :len(L)] = L
    cuerdas = {"linea": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, len(X), [("linea", False), ("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "sube": round(math.degrees(ang), 1), "viento": med,
               "quiebre": max((a for k, (a, _) in peor.items() if not k.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    fallas = list(fallas) + en_el_tronco(X, o, r) + con_quiebre + P.sin_tensar("linea", pos, fases["apretar"][0])
    return Escena33(X, fases, fallas + [f"viento: {x}" for x in malas], medidas,
                    cuerdas=cuerdas, datos={"centro": o.tolist()})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la media llave con los tramos de su atado en un tronco del grueso del árbol."""
    from .. import lugares as L
    from .puntas import en_la_anilla
    l = L.lugar("tienda")
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    return armar([np.asarray(x, float) for x in Xs], fases, fallas, l.objeto(ARBOL).datos, L.ARBOL_NUDO,
                 en_la_anilla(l.objeto(ANILLA)), h, aviso=aviso)
