"""La guía con largo fijo de un nudo libre sobre el tablón, como la eslinga de andamio (T21e), en el
mapa del tablón.

Las guías de animar.py llevan cada nodo en línea recta de su lugar en un paso al del siguiente, y
sobre el tablón esa recta atraviesa la madera: el 28 nov, la cuerda de la eslinga se trababa y
terminaba a 1,8, 11,8 y 4,4 d de las poses de los pasos 2, 3 y 4. Aquí la cuerda tiene tres partes:

- **Lo que se queda,** desde el extremo que no se mueve: la punta en un paso «firme» (la cuerda que
  gana entra por el firme) y el firme en uno «punta» (la que sobra sale por la punta). Va nodo a
  nodo de A a B, que ahí casi coinciden.
- **Lo que cambia de forma.** Su forma pasa por unas formas clave (`claves`): la de A, la de B y
  las de en medio, según lo que haga el paso: levantada para pasar por encima de lo que hay debajo
  (la 1 sobre la 2, en el paso 2), el seno estirado por encima de la punta del tablón antes de
  bajarlo a la mesa (paso 3) o el anillo flojo más allá de la punta, que entra por ella, se desliza
  por debajo y se aprieta (paso 4). Cada punto va de una forma clave a la siguiente en el mapa del
  tablón (a lo largo, alrededor y hacia afuera: `Tablon.cilindricas`), así que nunca entra en él;
  más allá de la punta, donde no hay tablón, en línea recta, abriéndose para no rozar su canto. El
  camino de cada punto se suaviza en las formas clave, para que cambie de rumbo sin pararse, y la
  forma de cada cuadro también.
- **Lo que corre,** del otro lado: el firme que entra en un paso «firme», la cola que sale en uno
  «punta», por su camino, que va del de A al de B.

En cada cuadro, la cuerda se reparte por la forma desde lo que se queda, así que mide siempre lo
mismo: lo que la forma gana o pierde entra o sale por lo que corre. Ninguna parte de la forma pasa
de VEL, ni la cuerda corre más rápido que VEL_DESLIZAR, con un solo arranque y un solo frenado por
paso. Bajo el tablón solo cabe una cuerda (su cara de abajo va a 1 d de la mesa), y ahí nada se
levanta. Para la eslinga de andamio, T21e (29 nov): los tres pasos sin fallas, brincos, picos ni
temblores.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .fisica.atar import FPS, RESORTE
from .libre import R, _suave

TOL_PARTE = 0.6     # d: dos nodos a menos de esto están en el mismo lugar (lo que se queda y lo que corre),
TOL_CAMBIA = 1.0    # y a más de esto, cambian. Cada paso de la ficha se asienta por su lado, y lo que no
                    # cambia puede quedar hasta 0,5 d corrido (en el paso 4 de la eslinga, la 2 que baja
                    # por detrás): con 0,35 entraba en lo que cambia, y en vez de correr se rehacía
MARGEN_PARTE = 2.0  # d: lo que cambia empieza esto antes del primer nodo que cambia y termina esto después
LEVANTA = 1.3       # d: lo que sube la cuerda que se mueve sobre el tablón: una cuerda y un poco
LEVANTA_HASTA = 2.6 # d: lo levantado baja a cero en esto más afuera (con la pendiente del paso cúbico,
                    # 1,5·LEVANTA/LEVANTA_HASTA < 1: lo levantado no pasa a lo que estaba más afuera)
FLOJO = 0.6         # d: el anillo que entra por la punta, flojo, hasta que se aprieta
AFUERA = 1.2        # d: más allá de la punta, el eje del anillo flojo (la cara de la punta toca en 0,5)
PUNTA_MAPA = 0.3    # d: más allá de esto en x ya no hay tablón: de ahí en adelante, en línea recta
DENTRO = 0.15       # d: un punto más allá de la punta que se mete esto en el corte del tablón no va
                    # en el mapa (la cuerda que cuelga de la punta)
CERCA = 2.0         # d: hasta esto de la superficie, un punto va en el mapa; desde LEJOS, en línea
LEJOS = 4.0         # recta (en la mesa), y entre los dos, de una manera a la otra
PUNTAS = 2.5        # d: lo levantado baja a cero en esto, en cada extremo de lo que cambia
POR_NODO = 4        # puntos de la forma por nodo de lo que cambia
VEL = 5.0           # d/s: lo que más rápido va de la forma (la mano)
VEL_DESLIZAR = 5.0  # d/s: la cuerda que corre a lo largo de sí misma, y la punta con ella. Con 8 d/s
                    # de promedio por movimiento, la cola del paso 4 salía a 22 d/s y frenaba en seco
PISTA = 0.1         # de un movimiento: el camino de cada punto se suaviza con una gaussiana de esto,
                    # para que en cada forma clave cambie de rumbo sin pararse ni dar un tirón. Con
                    # cada punto parejo y la forma frenando en cada forma clave, al pasar de levantar
                    # a tirar en el paso 3 la guía aceleraba 670 d/s², y el paso duraba el doble
SIGMA = 0.4         # d: la forma de cada cuadro se suaviza con una gaussiana de esto: donde lo que va
                    # en el mapa se junta con lo que va por el aire, la guía doblaba 36° en un nodo, y
                    # ahí aflojaba sus resortes (y la cuerda brincaba)
MUESTRAS = 48       # muestras de cada movimiento para el camino de cada punto y su rapidez
SUAVIZAR = 0.12     # de un movimiento: la rapidez toma el mínimo y se promedia (dos veces) en esto
PENETRA = 0.05      # d: lo que la guía puede entrar en el tablón (lo que entran las poses de la ficha),
BLANDO = 0.03       # y un poco más, con un tope blando
ALZA = 1.55         # d: lo que está por encima de donde pasa la cuerda nueva se alza a esto del tablón: una
                    # cuerda y medio más (el seno por debajo de la 1 y la 3, el error de la eslinga)
ALZA_EN = 5.0       # d: y baja a su lugar en esto, a cada lado
IGUAL = 1.9         # d: lo que no cambia de forma, desde cada extremo, queda a menos de esto (la 1 y la 3
                    # suben una cuerda al pasar por encima de la nueva)


# --------------------------------------------------------------------------
# Las partes de la cuerda
# --------------------------------------------------------------------------
@dataclass
class Partes:
    """Qué extremo se queda («punta» o «firme»), y lo que cambia de forma: del nodo a[0] al a[1]
    en A y del b[0] al b[1] en B. Del lado que se queda, los dos van juntos (a[1] = b[1] si se
    queda la punta, a[0] = b[0] si se queda el firme); del otro, la cuerda corre a[0] − b[0] o
    a[1] − b[1] nodos."""
    queda: str
    a: tuple[int, int]
    b: tuple[int, int]


def _hasta(d, desde: int, paso: int) -> int:
    """Desde el nodo `desde`, en la dirección `paso`, el último nodo de lo que no cambia: el primero
    que se aleja más de TOL_CAMBIA marca dónde cambia, y desde ahí se vuelve hasta el último que está
    a menos de TOL_PARTE."""
    n = len(d)
    k = desde
    while 0 <= k + paso < n and d[k + paso] <= TOL_CAMBIA:
        k += paso
    while k != desde and d[k] >= TOL_PARTE:
        k -= paso
    return k


def partes(A, B) -> Partes:
    """Las partes del paso de la pose A a la B (`PoseVideo`). En un paso «firme» la punta se queda y
    corre el firme (A.o − B.o); en uno «punta», el firme se queda y corre la cola (A.fin − B.fin)."""
    N, h = len(B.X), B.h
    d = np.linalg.norm(A.X - B.X, axis=1)
    m = int(round(MARGEN_PARTE / h))
    if B.modo == "firme":
        n = int(round((A.o - B.o) / h))
        k = _hasta(d, N - 1, -1)                      # lo que se queda, desde la punta
        dc = np.full(N, np.inf)
        dc[:N - n] = np.linalg.norm(B.X[:N - n] - A.X[n:], axis=1)
        j = _hasta(dc, 0, 1) if dc[0] < TOL_CAMBIA else -1     # lo que corre, desde el firme
        b0, b1 = max(0, j + 1 - m), min(N - 1, k - 1 + m)
        return Partes("punta", (b0 + n, b1), (b0, b1))
    n = int(round((A.fin - B.fin) / h))
    k = _hasta(d, 0, 1)                               # lo que se queda, desde el firme
    dc = np.full(N, np.inf)
    dc[:N - n] = np.linalg.norm(B.X[:N - n] - A.X[n:], axis=1)
    top = N - 1 - n
    j = _hasta(dc, top, -1) if dc[top] < TOL_CAMBIA else top + 1   # lo que corre, hasta la punta
    b0, b1 = max(0, k + 1 - m), min(top, j - 1 + m)
    return Partes("firme", (b0, b1 + n), (b0, b1))


# --------------------------------------------------------------------------
# El mapa del tablón
# --------------------------------------------------------------------------
def _cara(tab, th) -> np.ndarray:
    """1 sobre las caras de arriba, de delante y de atrás del tablón; 0 debajo, donde entre él y la
    mesa solo cabe una cuerda; y de uno a otro a lo largo de los dos cantos de abajo."""
    s = np.mod(np.asarray(th, float) * tab.rb, tab.perimetro)
    i, L = tab._inicios, tab._largos
    w = np.ones_like(s)
    w = np.where((s >= i[3]) & (s < i[4]), 1.0 - _suave((s - i[3]) / L[3]), w)
    w = np.where((s >= i[4]) & (s < i[5]), 0.0, w)
    w = np.where((s >= i[5]) & (s < i[6]), _suave((s - i[5]) / L[5]), w)
    return w


def _cerca(tab, r) -> np.ndarray:
    """1 en la cuerda que toca el tablón o va sobre otra que lo toca, y a cero en LEVANTA_HASTA más:
    tan de a poco que lo levantado nunca pasa a lo que estaba más afuera. El firme llega casi derecho
    desde la mesa, y con 1 d se doblaba sobre sí mismo al levantarlo."""
    return 1.0 - _suave((np.asarray(r, float) - tab.rb - 1.0) / LEVANTA_HASTA)


@dataclass
class Clave:
    """Una forma clave de lo que cambia: sus puntos (M, 3) y su lugar en el mapa del tablón."""
    P: np.ndarray
    x: np.ndarray
    th: np.ndarray
    r: np.ndarray
    ok: np.ndarray      # si el punto va en el mapa (fuera del corte del tablón, o sobre él)


def clave(tab, P) -> Clave:
    P = np.asarray(P, float)
    x, th, r = tab.cilindricas(P)
    return Clave(P, x, th, r, r >= tab.rb - DENTRO)


def entre(tab, Ka: Clave, Kb: Clave, lam: float) -> np.ndarray:
    """Los puntos a `lam` de la forma Ka a la Kb, punto a punto: en el mapa si los dos van en él y
    alguno está sobre el tablón (de este lado de la punta), y si no, en línea recta. Cerca del
    tablón, en el mapa; lejos (en la mesa), en línea recta; y entre los dos, de una manera a la
    otra. Nada baja de la mesa."""
    recta = Ka.P + lam * (Kb.P - Ka.P)
    mapa = Ka.ok & Kb.ok & ((Ka.x <= PUNTA_MAPA) | (Kb.x <= PUNTA_MAPA))
    # Junto a la punta, lo que va en línea recta se abre hacia afuera, hasta AFUERA: derecho, la
    # cuerda que cuelga de la punta rozaba su canto al bajar o al abrirse en el anillo.
    junto = ~mapa & (np.minimum(Ka.x, Kb.x) < AFUERA) & (np.maximum(Ka.x, Kb.x) > -1.0)
    if junto.any():
        recta[junto, 0] += (AFUERA - np.minimum(Ka.x, Kb.x)[junto]) * math.sin(math.pi * lam)
    out = recta.copy()
    if mapa.any():
        dth = np.mod(Kb.th - Ka.th + math.pi, 2 * math.pi) - math.pi
        x = Ka.x + lam * (Kb.x - Ka.x)
        th = Ka.th + lam * dth
        r = Ka.r + lam * (Kb.r - Ka.r)
        Q = tab.punto(x[mapa], np.degrees(th[mapa]), r[mapa])
        lejos = _suave((np.minimum(Ka.r, Kb.r)[mapa] - tab.rb - CERCA) / (LEJOS - CERCA))
        out[mapa] = (1.0 - lejos)[:, None] * Q + lejos[:, None] * recta[mapa]
    # Lo que todavía entraría en el tablón (junto a su punta, donde el mapa no sabe que se acaba)
    # sale por la cara o el canto más cercano. Las poses entran hasta 0,04 d: esas no se tocan.
    return _fuera_del_tablon(tab, out)


# --------------------------------------------------------------------------
# Las formas clave
# --------------------------------------------------------------------------
def _largos(P) -> np.ndarray:
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def _por_fraccion(P, f) -> np.ndarray:
    """Los puntos de la polilínea P a las fracciones f de su largo."""
    l = _largos(P)
    u = np.asarray(f, float) * l[-1]
    return np.column_stack([np.interp(u, l, P[:, i]) for i in range(3)])


def _puntas(M: int, largo: float) -> np.ndarray:
    """De 0 a 1 en los primeros y los últimos PUNTAS d de lo que cambia."""
    s = np.linspace(0.0, largo, M)
    return _suave(np.minimum(s, largo - s) / PUNTAS)


def levantada(tab, K: Clave, cuanto: float, puntas, resto=None) -> Clave:
    """La forma K con la cuerda que va sobre el tablón levantada `cuanto` hacia afuera: nada bajo el
    tablón ni en la mesa, ni en los extremos de lo que cambia, ni donde pasa por debajo del resto de
    la cuerda (`resto`, lo que no cambia): ahí subiría contra lo de encima (en el paso 4 de la
    eslinga, la 2 que baja por detrás, bajo la 1)."""
    # Lo que va junto a la mesa tampoco: ahí no pasa por encima de nada, y hacia afuera de los cantos
    # de abajo levantar es bajar.
    w = cuanto * _cara(tab, K.th) * _cerca(tab, K.r) * puntas * _suave((K.P[:, 2] - R) / 1.0)
    w = np.where(K.ok & (K.x <= PUNTA_MAPA), w, 0.0)
    if resto is not None and len(resto):
        w = np.minimum(w, _cabe(tab, K, w, resto))
    P = K.P.copy()
    m = w > 1e-9
    P[m] = tab.punto(K.x[m], np.degrees(K.th[m]), K.r[m] + w[m])
    return clave(tab, P)


def _cabe(tab, K: Clave, w, resto, paso: int = 8) -> np.ndarray:
    """Lo más que puede subir cada punto de K (hasta w) sin quedar a menos de una cuerda del resto,
    suavizado a lo largo de la forma para que no suba ni baje de golpe."""
    from scipy.spatial import cKDTree
    arbol = cKDTree(np.asarray(resto, float))
    d0, _ = arbol.query(K.P)
    cabe = np.zeros(len(K.P))
    for f in np.linspace(0.0, 1.0, paso + 1)[1:]:
        P = tab.punto(K.x, np.degrees(K.th), K.r + f * w)
        d, _ = arbol.query(P)
        # Sube mientras no quede a menos de una cuerda del resto (o más cerca de lo que estaba).
        sirve = d >= np.minimum(d0, 0.95) - 1e-6
        cabe = np.where(sirve & (cabe >= (f - 1.0 / paso) * w - 1e-9), f * w, cabe)
    # Lo que no cabe se lleva a sus vecinos (1 d a cada lado) y se suaviza; lo que no sube porque no
    # va sobre el tablón no cuenta.
    parte = np.where(w > 1e-9, cabe / np.maximum(w, 1e-9), 1.0)
    l = _largos(K.P)
    n = max(1, int(round(1.0 / max(l[-1] / max(len(l) - 1, 1), 1e-9))))
    pad = np.pad(parte, n, mode="edge")
    minimo = np.min(np.lib.stride_tricks.sliding_window_view(pad, 2 * n + 1), axis=1)
    pad = np.pad(minimo, n, mode="edge")
    return w * np.convolve(pad, np.ones(2 * n + 1) / (2 * n + 1), mode="valid")


def estirada(tab, K: Clave, puntas, resto=None) -> Clave:
    """El seno del paso 3 por encima de la punta: lo que va sobre el tablón, levantado; lo que va
    más allá de la punta, a la misma altura, como si la mano lo llevara estirado antes de bajarlo
    a la mesa."""
    L = levantada(tab, K, LEVANTA, puntas, resto)
    P = L.P.copy()
    # Lo que dobla por el canto de la punta (fuera del mapa) también: si no, la forma bajaba en V
    # hasta el canto, entre lo levantado y lo estirado.
    alto = tab.zc + tab.az + tab.e0 + LEVANTA
    fuera = (K.x > PUNTA_MAPA) | ~K.ok
    P[fuera, 2] = alto
    # Junto al canto, lo levantado tampoco baja de esa altura (bajaba hasta 0,07 d en V).
    arriba = (K.x > -1.5) & (np.abs(K.P[:, 1]) <= tab.ay + tab.e0)
    P[arriba, 2] = np.maximum(P[arriba, 2], alto)
    return clave(tab, P)


def floja(tab, K: Clave, puntas, resto=None) -> Clave:
    """La forma K con la cuerda que va sobre las caras del tablón floja: FLOJO más afuera."""
    return levantada(tab, K, FLOJO, puntas, resto)


def afuera(tab, K: Clave, resto) -> Clave:
    """El anillo flojo del paso 4 más allá de la punta: lo que va más cerca de la punta que el resto
    del nudo (`resto`, la cuerda que no cambia y va sobre el tablón) corre hasta que el eje del
    anillo queda AFUERA más allá; lo de más atrás, no. Las dos pasadas que van a lo largo de las
    caras se estiran."""
    xm = float(K.x.max())
    xr, _, rr = tab.cilindricas(np.asarray(resto, float))
    sobre = xr[(xr <= 0.0) & (rr - tab.rb < CERCA)]
    x0 = (float(sobre.max()) if len(sobre) else xm - 1.0) + R + 0.3
    x0 = min(x0, xm - 0.2)
    ramp = np.clip((K.x - x0) / (xm - x0), 0.0, 1.0)
    P = tab.punto(K.x + (AFUERA - xm) * ramp, np.degrees(K.th), K.r)
    return clave(tab, np.where(K.ok[:, None], P, K.P))


def receta(Aseg, Bseg) -> str:
    """Lo que hace el paso: «salir» si el seno sale más allá de la punta, «entrar» si entra por ella
    y «levantar» si no (lo que cambia pasa por encima de lo que hay debajo). Si el seno sale por
    debajo de lo que ya estaba, `claves` dice «debajo» (el error de la eslinga, T21e)."""
    fa, fb = bool((Aseg[:, 0] > PUNTA_MAPA).any()), bool((Bseg[:, 0] > PUNTA_MAPA).any())
    if fb and not fa:
        return "salir"
    if fa and not fb:
        return "entrar"
    return "levantar"


def claves(tab, Aseg, Bseg, resto_A, resto_B) -> tuple[str, list[Clave], list[str]]:
    """Las formas clave de lo que cambia, de la de A a la de B, y el nombre de cada movimiento.
    Todas con los mismos M puntos: la de A, por su largo; las que salen de B, por el de B.
    `resto_A` y `resto_B` son la cuerda que no cambia en cada pose."""
    M = POR_NODO * max(len(Aseg), len(Bseg))
    f = np.linspace(0.0, 1.0, M)
    que = receta(Aseg, Bseg)
    KB = clave(tab, _por_fraccion(Bseg, f))
    pb = _puntas(M, float(_largos(Bseg)[-1]))
    if que == "salir":
        por_debajo = _claves_por_debajo(tab, Aseg, KB, f)
        if por_debajo is not None:
            return "debajo", por_debajo, ["alzar", "tirar", "bajar"]
    if que == "entrar":
        # Lo de A que cuelga más allá de la punta va a lo del anillo que queda más allá: los tramos
        # de antes y de después, cada uno a su parte.
        KF = floja(tab, KB, pb, resto_B)
        K1 = afuera(tab, KF, resto_B)
        CA = clave(tab, Aseg)
        fa = _tramo_fuera(_largos(Aseg) / _largos(Aseg)[-1], CA.x, CA.ok)
        fk = _tramo_fuera(f, K1.x, K1.ok)
        g = np.interp(f, [0.0, fk[0], fk[1], 1.0], [0.0, fa[0], fa[1], 1.0])
        KA = clave(tab, _por_fraccion(Aseg, g))
        return que, [KA, K1, KF, KB], ["pasar", "deslizar", "apretar"]
    KA = clave(tab, _por_fraccion(Aseg, f))
    pa = _puntas(M, float(_largos(Aseg)[-1]))
    if que == "salir":
        return que, [KA, levantada(tab, KA, LEVANTA, pa, resto_A), estirada(tab, KB, pb, resto_B), KB], \
            ["levantar", "tirar", "bajar"]
    return que, [KA, levantada(tab, KA, LEVANTA, pa, resto_A), levantada(tab, KB, LEVANTA, pb, resto_B),
                 KB], ["levantar", "acomodar", "bajar"]


def _por_encima(tab, K: Clave) -> np.ndarray:
    """Qué puntos de la forma, sobre el tablón, pasan por encima de otro tramo de ella."""
    u = K.th * tab.rb
    l = _largos(K.P)
    sobre = K.ok & (K.x <= PUNTA_MAPA) & (K.r <= tab.rb + CERCA)
    out = np.zeros(len(K.P), bool)
    for i in np.flatnonzero(sobre):
        du = np.abs(np.mod(u - u[i] + tab.perimetro / 2, tab.perimetro) - tab.perimetro / 2)
        out[i] = bool(np.any(sobre & (np.abs(l - l[i]) > 3.0) & (np.hypot(K.x - K.x[i], du) < 0.5)
                             & (K.r < K.r[i] - 0.5)))
    return out


def _iguales(A, B) -> tuple[float, float]:
    """Cuánto de las dos formas, desde cada extremo, queda en el mismo lugar (a menos de IGUAL)."""
    la, lb = _largos(A), _largos(B)
    s = np.arange(0.0, min(la[-1], lb[-1]), 0.1)

    def en(P, l, x):
        return np.column_stack([np.interp(x, l, P[:, i]) for i in range(3)])

    def hasta(d):
        k = np.flatnonzero(d > IGUAL)
        return float(s[k[0] - 1]) if len(k) and k[0] > 0 else (0.0 if len(k) else float(s[-1]))

    return (hasta(np.linalg.norm(en(A, la, s) - en(B, lb, s), axis=1)),
            hasta(np.linalg.norm(en(A, la, la[-1] - s) - en(B, lb, lb[-1] - s), axis=1)))


def _alzada(tab, K: Clave, w) -> Clave:
    """La forma K con lo de encima (`w`, de 0 a 1 por punto) alzado a ALZA del tablón."""
    sube = w * np.maximum(0.0, tab.rb + ALZA - K.r) * _cara(tab, K.th)
    sube = np.where(K.ok & (K.x <= PUNTA_MAPA), sube, 0.0)
    P = K.P.copy()
    m = sube > 1e-9
    P[m] = tab.punto(K.x[m], np.degrees(K.th[m]), K.r[m] + sube[m])
    return clave(tab, P)


def _claves_por_debajo(tab, Aseg, KB: Clave, f) -> list[Clave] | None:
    """Las formas clave cuando el seno sale por debajo de lo que ya estaba, como en el error de la
    eslinga (el seno por debajo de la 1 y la 3), o None si sale por encima. Lo que ya estaba se alza,
    como si lo subiera una mano; el seno se desliza por debajo, pegado al tablón, hasta más allá de la
    punta, a la altura de la cara de arriba; y todo baja a su lugar. Lo que no cambia de forma, desde
    cada extremo, va a lo mismo en la otra; lo de en medio, por su largo."""
    antes, despues = _iguales(Aseg, KB.P)
    lb, la = float(_largos(KB.P)[-1]), float(_largos(Aseg)[-1])
    if antes + despues >= min(la, lb) - 2.0:
        return None
    fb = (antes / lb, 1.0 - despues / lb)
    quedan = (f < fb[0]) | (f > fb[1])
    encima = _por_encima(tab, KB)
    if not np.any(encima & quedan) or np.sum(encima & ~quedan) > np.sum(encima & quedan):
        return None
    KA = clave(tab, _por_fraccion(Aseg, np.interp(f, [0.0, *fb, 1.0],
                                                  [0.0, antes / la, 1.0 - despues / la, 1.0])))
    s = f * lb
    d = np.min(np.abs(s[:, None] - s[encima & quedan][None]), axis=1)
    w = np.where(quedan, 1.0 - _suave((d - 1.0) / ALZA_EN), 0.0)
    P = KB.P.copy()
    alto = tab.zc + tab.az + tab.e0
    fuera = (KB.x > PUNTA_MAPA) | ~KB.ok
    P[fuera, 2] = alto
    arriba = (KB.x > -1.5) & (np.abs(KB.P[:, 1]) <= tab.ay + tab.e0)
    P[arriba, 2] = np.maximum(P[arriba, 2], alto)
    return [KA, _alzada(tab, KA, w), _alzada(tab, clave(tab, P), w), KB]


def _tramo_fuera(f, x, ok) -> tuple[float, float]:
    """La primera y la última fracción de la forma más allá de la punta o doblando por su canto."""
    i = np.flatnonzero((np.asarray(x) > PUNTA_MAPA) | ~np.asarray(ok))
    return float(f[i[0]]), float(f[i[-1]])


# --------------------------------------------------------------------------
# La cuerda de cada cuadro
# --------------------------------------------------------------------------
def _en(X, h, s) -> np.ndarray:
    """El punto de X a s a lo largo de ella (el nodo i en i·h), siguiendo derecho más allá de sus
    extremos."""
    u = float(s) / h
    n = len(X)
    if u < 0:
        d = X[0] - X[1]
        return X[0] + d / max(float(np.linalg.norm(d)), 1e-12) * (-u * h)
    if u > n - 1:
        d = X[-1] - X[-2]
        return X[-1] + d / max(float(np.linalg.norm(d)), 1e-12) * ((u - (n - 1)) * h)
    i = int(min(math.floor(u), n - 2))
    t = u - i
    return X[i] + t * (X[i + 1] - X[i])


JUNTA = 3.0         # d: a lo largo de la forma, en esto sus extremos se juntan con lo que se queda y
                    # con lo que corre


def _anclar(S, P0, P1) -> np.ndarray:
    """La forma S con sus extremos en P0 y P1: lo que falta se reparte en los primeros y los últimos
    JUNTA d. Los extremos de las formas clave van de A a B en el primer movimiento (o en el último),
    y lo que se queda y lo que corre, con el avance de todo el paso: sin anclarlos, la cuerda se
    cortaba hasta 0,5 d donde se juntan."""
    l = _largos(S)
    w0 = 1.0 - _suave(l / JUNTA)
    w1 = 1.0 - _suave((l[-1] - l) / JUNTA)
    return S + w0[:, None] * (np.asarray(P0) - S[0]) + w1[:, None] * (np.asarray(P1) - S[-1])


def repartir(S, L: float, A, B, p: Partes, w: float) -> np.ndarray:
    """La cuerda (N, 3) con la forma S de lo que cambia, que lleva L d de cuerda: lo que se queda va
    de A a B (por w); lo que cambia, repartido parejo por S desde lo que se queda; y lo que corre,
    por su camino, que va del de A al de B (por w): detrás de lo que cambia si se queda la punta,
    delante si se queda el firme. Los extremos de S van con w, como lo que tocan. L viene suavizado
    (`Plan.largo`): con el largo de S en cada cuadro, que cambia a saltitos donde algo se saca del
    tablón, la cola del paso 4 aceleraba 420 d/s² en cada forma clave."""
    N, h = len(A.X), A.h
    G = A.X + w * (B.X - A.X)
    S = _anclar(S, (1 - w) * A.X[p.a[0]] + w * B.X[p.b[0]], (1 - w) * A.X[p.a[1]] + w * B.X[p.b[1]])
    l = _largos(S)
    kappa = L / max(l[-1], 1e-9)
    sig = np.arange(N) * h
    if p.queda == "punta":
        fin = p.a[1] * h
        ini = fin - L
        en_s = (sig >= ini - 1e-9) & (np.arange(N) <= p.a[1])
        u = (sig[en_s] - ini) / kappa
        G[en_s] = np.column_stack([np.interp(u, l, S[:, i]) for i in range(3)])
        for i in np.flatnonzero(sig < ini - 1e-9):
            d = ini - sig[i]
            G[i] = (1 - w) * _en(A.X, h, p.a[0] * h - d) + w * _en(B.X, h, p.b[0] * h - d)
        return G
    ini = p.a[0] * h
    fin = ini + L
    en_s = (sig <= fin + 1e-9) & (np.arange(N) >= p.a[0])
    u = (sig[en_s] - ini) / kappa
    G[en_s] = np.column_stack([np.interp(u, l, S[:, i]) for i in range(3)])
    for i in np.flatnonzero(sig > fin + 1e-9):
        d = sig[i] - fin
        G[i] = (1 - w) * _en(A.X, h, p.a[1] * h + d) + w * _en(B.X, h, p.b[1] * h + d)
    return G


# --------------------------------------------------------------------------
# La guía
# --------------------------------------------------------------------------
@dataclass
class Plan:
    """Lo que se planeó para el paso: las partes, lo que hace, las formas clave, el camino de cada
    punto de la forma (`pistas`, (muestras, M, 3), en las muestras `us`) y en cada cuadro por dónde
    va (`u`: de 0 a la cantidad de movimientos; el movimiento k va de k a k + 1)."""
    partes: Partes
    receta: str
    claves: list[Clave]
    nombres: list[str]
    us: np.ndarray
    pistas: np.ndarray
    u: np.ndarray
    kappa: tuple[float, float]

    def largo(self, u: float) -> float:
        """La cuerda que lleva la forma en u (en d de cuerda): el largo de su camino en las muestras,
        de κ de A a κ de B, entre muestra y muestra."""
        if not hasattr(self, "_L"):
            L = np.array([_largos(s)[-1] for s in self.pistas])
            w = self.us / self.us[-1]
            self._L = L * (self.kappa[0] + w * (self.kappa[1] - self.kappa[0]))
        return float(np.interp(u, self.us, self._L))

    def cuadros(self) -> list[int]:
        """Cuántos cuadros dura cada movimiento."""
        k = np.minimum(np.floor(self.u).astype(int), len(self.nombres) - 1)
        return [int((k == i).sum()) for i in range(len(self.nombres))]

    def forma(self, u: float) -> np.ndarray:
        """La forma en u, entre las dos muestras de su camino."""
        i = int(np.clip(np.searchsorted(self.us, u, side="right") - 1, 0, len(self.us) - 2))
        t = float(np.clip((u - self.us[i]) / (self.us[i + 1] - self.us[i]), 0.0, 1.0))
        return self.pistas[i] + t * (self.pistas[i + 1] - self.pistas[i])


def _pistas(K: list[Clave], tab) -> tuple[np.ndarray, np.ndarray]:
    """El camino de cada punto de la forma por las formas clave (dentro de cada movimiento, parejo de
    una a la siguiente, `entre`), en MUESTRAS muestras por movimiento, suavizado con una gaussiana
    de PISTA: en cada forma clave cambia de rumbo sin pararse. Las puntas del camino (las poses A y
    B) no se mueven."""
    n = len(K) - 1
    us, S = [], []
    for k in range(n):
        for i in range(MUESTRAS + (1 if k == n - 1 else 0)):
            lam = i / MUESTRAS
            us.append(k + lam)
            S.append(entre(tab, K[k], K[k + 1], lam))
    us, T = np.array(us), np.array(S)
    s = PISTA * MUESTRAS
    m = min(len(us) - 2, int(math.ceil(3 * s)))
    if m >= 1:
        g = np.exp(-0.5 * (np.arange(-m, m + 1) / s) ** 2)
        g /= g.sum()
        P = np.concatenate([2 * T[:1] - T[m:0:-1], T, 2 * T[-1:] - T[-2:-m - 2:-1]])
        T = np.tensordot(np.lib.stride_tricks.sliding_window_view(P, 2 * m + 1, axis=0), g, axes=([3], [0]))
    return us, T


def _tiempos(us, T, kappa: float) -> np.ndarray:
    """Por dónde va la forma en cada cuadro (u), con un solo arranque y un solo frenado de quinto
    grado para todo el paso: ninguna parte de la forma pasa de VEL y la cuerda no corre a lo largo de
    sí misma más rápido que VEL_DESLIZAR."""
    from .animar import _al_tiempo
    du = np.diff(us)
    puntos = np.linalg.norm(np.diff(T, axis=0), axis=2).max(axis=1) / du
    L = np.array([_largos(s)[-1] for s in T])
    corre = np.abs(np.diff(L)) * kappa / du
    v = np.minimum(VEL / np.maximum(puntos, 1e-9), VEL_DESLIZAR / np.maximum(corre, 1e-9))
    v = np.concatenate([v[:1], np.minimum(v[1:], v[:-1]), v[-1:]])
    # Antes de lo lento, la forma ya va frenando: el mínimo cerca y después el promedio. Solo con el
    # promedio, la rapidez de levantar (19 veces la de tirar) se metía en tirar, y al empezar a
    # tirar la guía aceleraba 570 d/s².
    k = max(1, int(round(SUAVIZAR * MUESTRAS)))
    pad = np.pad(v, k, mode="edge")
    v = np.min(np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1), axis=1)
    for _ in range(2):
        v = np.convolve(np.pad(v, (k // 2, k - 1 - k // 2), mode="edge"), np.ones(k) / k, mode="valid")
    return _al_tiempo(us, v)


def _encima_de(tab, K: Clave, j, otros) -> np.ndarray:
    """Qué puntos `j` de la cuerda K, sobre el tablón, pasan por encima de alguno de los `otros`."""
    u = K.th * tab.rb
    sobre = K.ok & (K.x <= PUNTA_MAPA) & (K.r <= tab.rb + CERCA)
    o = np.asarray(otros)[sobre[otros]]
    out = np.zeros(len(j), bool)
    for n, i in enumerate(j):
        if not sobre[i] or not len(o):
            continue
        du = np.abs(np.mod(u[o] - u[i] + tab.perimetro / 2, tab.perimetro) - tab.perimetro / 2)
        out[n] = bool(np.any((np.hypot(K.x[o] - K.x[i], du) < 0.5) & (K.r[o] < K.r[i] - 0.5)))
    return out


def _con_lo_de_encima(A, B, p: Partes, tab) -> Partes:
    """Las partes, con lo que ya estaba y en B queda por encima de lo que cambia (la 1 y la 3 sobre el
    seno, en el error de la eslinga): eso también se mueve, porque se alza para que lo nuevo pase. Lo
    que ya pasaba por encima en A (la 1 sobre la 2, en el cruce 1) no cuenta."""
    N = len(B.X)
    cambia = np.arange(p.b[0], p.b[1] + 1)
    izq, der = np.arange(0, p.b[0]), np.arange(p.b[1] + 1, N)
    na, nd = p.a[0] - p.b[0], p.a[1] - p.b[1]        # lo que corre de cada lado
    KA, KB = clave(tab, A.X), clave(tab, B.X)
    m = int(round(MARGEN_PARTE / B.h))
    b0, b1 = p.b
    for lado, corre in ((izq, na), (der, nd)):
        lado = lado[(lado + corre >= 0) & (lado + corre < N)]
        if not len(lado):
            continue
        nuevos = _encima_de(tab, KB, lado, cambia)
        if nuevos.any():
            nuevos &= ~_encima_de(tab, KA, lado + corre, np.arange(N))
        if nuevos.any():
            b0, b1 = min(b0, int(lado[nuevos].min()) - m), max(b1, int(lado[nuevos].max()) + m)
    if (b0, b1) == p.b:
        return p
    b0, b1 = max(0, -na, b0), min(N - 1, N - 1 - nd, b1)
    return Partes(p.queda, (b0 + na, b1 + nd), (b0, b1))


def planear(A, B, tab) -> Plan:
    p = partes(A, B)
    if receta(A.X[p.a[0]:p.a[1] + 1], B.X[p.b[0]:p.b[1] + 1]) == "salir":
        p = _con_lo_de_encima(A, B, p, tab)
    Aseg = A.X[p.a[0]:p.a[1] + 1]
    Bseg = B.X[p.b[0]:p.b[1] + 1]
    resto_A = np.vstack([A.X[:p.a[0]], A.X[p.a[1] + 1:]])
    resto_B = np.vstack([B.X[:p.b[0]], B.X[p.b[1] + 1:]])
    que, K, nombres = claves(tab, Aseg, Bseg, resto_A, resto_B)
    h = B.h
    kappa = ((p.a[1] - p.a[0]) * h / _largos(K[0].P)[-1], (p.b[1] - p.b[0]) * h / _largos(K[-1].P)[-1])
    us, T = _pistas(K, tab)
    return Plan(p, que, K, nombres, us, T, _tiempos(us, T, max(kappa)), kappa)


def _tope(x, tope: float) -> np.ndarray:
    """x, o casi `tope` si baja de él: igual hasta el tope y de ahí en adelante con una curva suave que
    no baja de tope − BLANDO. Con un tope seco, lo que estaba justo en el límite entraba y salía de un
    cuadro al siguiente, y la guía aceleraba 450 d/s² en el anillo del paso 4."""
    x = np.asarray(x, float)
    debajo = x < tope
    return np.where(debajo, tope - BLANDO * (1.0 - np.exp(-(tope - x) / BLANDO)), x)


def _fuera_del_tablon(tab, S) -> np.ndarray:
    """S sin entrar en el tablón (más que PENETRA, con un tope blando) ni bajar de la mesa."""
    S = S.copy()
    S[:, 2] = _tope(S[:, 2], R)
    Q, Nn, d = tab._caja(S)
    m = d < tab.e0 - PENETRA
    if m.any():
        S[m] = Q[m] + Nn[m] * _tope(d[m], tab.e0 - PENETRA)[:, None]
    return S


def suavizar(tab, S, peso: float) -> np.ndarray:
    """La forma S suavizada con una gaussiana de SIGMA a lo largo de ella (por `peso`, de 0 a 1),
    sin tocar sus extremos y sin entrar en el tablón."""
    if peso <= 1e-9:
        return S
    l = _largos(S)
    M = len(S)
    U = _por_fraccion(S, np.linspace(0.0, 1.0, M))
    paso = max(l[-1] / max(M - 1, 1), 1e-9)
    k = min(M - 2, int(math.ceil(3 * SIGMA / paso)))
    if k < 1:
        return S
    x = np.arange(-k, k + 1) * paso
    g = np.exp(-0.5 * (x / SIGMA) ** 2)
    g /= g.sum()
    # Por los extremos, la forma sigue reflejada en ellos: la gaussiana no los acorta.
    P = np.vstack([2 * U[0] - U[k:0:-1], U, 2 * U[-1] - U[-2:-k - 2:-1]])
    V = np.column_stack([np.convolve(P[:, i], g, mode="valid") for i in range(3)])
    lu = np.linspace(0.0, l[-1], M)
    t = _suave(np.minimum(lu, l[-1] - lu) / (3 * SIGMA))
    return _fuera_del_tablon(tab, U + (peso * t)[:, None] * (V - U))


def formas(plan: Plan, tab):
    """La forma de lo que cambia en cada cuadro, con el avance de todo el paso (de 0 a 1) y el
    movimiento al que pertenece. Las poses de la ficha ya son suaves: la forma se suaviza más a
    mitad del paso que al empezar y al terminar."""
    n = len(plan.claves) - 1
    out = []
    for u in plan.u:
        k = min(int(math.floor(u)), n - 1)
        w = float(u) / n
        out.append((suavizar(tab, plan.forma(float(u)), math.sin(math.pi * w)), w, k))
    return out


RADIO_GUIA = 0.6    # d: la cuerda no sigue a la guía en curvas más cerradas que esto, en 3D. La de
                    # animar.py (1,5 d, vista desde arriba) aflojaba toda la cuerda que baja por las
                    # caras del tablón, que desde arriba dobla en un punto; y la que rodea sus cantos
                    # dobla con 0,95 d.


def _cuadro(G, h, manos, largos, resorte: float = RESORTE):
    """El cuadro de la guía (`CuadroGuia`) con largo fijo, como `animar._cuadro_largo`, pero con las
    curvas medidas en 3D: donde la guía dobla más cerrado que RADIO_GUIA, el resorte se afloja (y
    1,5 d a cada lado) y la memoria no pide más curva que esa."""
    from .animar import _curvatura_segura
    from .fisica.atar import CuadroGuia
    G = np.asarray(G, float)
    N = len(G)
    e, f = G[1:-1] - G[:-2], G[2:] - G[1:-1]
    le, lf = np.linalg.norm(e, axis=1), np.linalg.norm(f, axis=1)
    cos = np.einsum("ij,ij->i", e, f) / np.maximum(le * lf, 1e-12)
    giro = np.arccos(np.clip(cos, -1.0, 1.0))
    radio = np.where(giro > 1e-9, (le + lf) / 2 / np.maximum(giro, 1e-12), np.inf)
    fr = np.clip(radio / RADIO_GUIA, 0.0, 1.0) ** 2
    w = max(1, int(round(1.5 / h)))
    fr = np.minimum.reduce([np.roll(np.pad(fr, w, mode="edge"), j)[w:-w] for j in range(-w, w + 1)])
    k = np.full(N, float(resorte))
    k[1:-1] *= fr
    curv = _curvatura_segura(G)
    tope = 2 * math.tan(h / (2 * RADIO_GUIA))
    norma = np.linalg.norm(curv, axis=1)
    curv = curv * np.where(norma > tope, tope / np.maximum(norma, 1e-12), 1.0)[:, None]
    return CuadroGuia(G=G, k=k, manos=np.asarray(manos, int), largos=np.asarray(largos, float),
                      curvatura=curv, largo_fijo=True)


def _asentado(A, B) -> list:
    """El final del paso, como `animar._asentado`: la guía en B y los resortes subiendo hasta
    RESORTE_FIN en ASENTAR s, con las curvas en 3D."""
    from .animar import ASENTAR, RESORTE_FIN, _largos_de
    n = max(1, int(round(ASENTAR * FPS)))
    largos = _largos_de(A, B, 1.0)
    return [_cuadro(B.X.copy(), B.h, [0], largos, RESORTE + (RESORTE_FIN - RESORTE) * (i / n) ** 2)
            for i in range(1, n + 1)]


def tramo(A, B, tab):
    """La guía del paso de A a B sobre el tablón `tab` (un `Tramo` de animar.py), con el asentado
    del final."""
    from .animar import Tramo, _largos_de
    plan = planear(A, B, tab)
    N, h = len(B.X), B.h
    guia = []
    fases = {}
    n = len(plan.claves) - 1
    for i, (S, ws, k) in enumerate(formas(plan, tab)):
        if i == 0:
            G = A.X.copy()
        elif ws >= 1.0 - 1e-12:
            G = B.X.copy()
        else:
            G = repartir(S, plan.largo(ws * n), A, B, plan.partes, ws)
        guia.append(_cuadro(G, h, [0, N - 1], _largos_de(A, B, ws)))
        nombre = plan.nombres[k]
        a, _ = fases.get(nombre, (i, i))
        fases[nombre] = (a, i)
    n = len(guia)
    guia += _asentado(A, B)
    fases["asentar"] = (n, len(guia) - 1)
    return Tramo(B.n, plan.receta, A.X.copy(), B.X.copy(), guia, fases)


def revisar(guia, tab, h: float, dmin: float = 0.85, vecinos: float = 3.0) -> dict:
    """Lo peor de la guía, cuadro por cuadro: cuánto entra en el tablón, cuánto baja de la mesa, lo
    más cerca que pasan dos tramos que no son vecinos a lo largo de la cuerda (a más de `vecinos` d)
    y cuánto se estira o se encoge un tramo. Para las pruebas y para planear, sin el motor."""
    from scipy.spatial import cKDTree
    peor = {"entra": 0.0, "baja": 0.0, "cerca": math.inf, "cuadro_cerca": -1, "tramo": (math.inf, 0.0)}
    nv = int(math.ceil(vecinos / h))
    for f, g in enumerate(guia):
        G = np.asarray(g.G if hasattr(g, "G") else g, float)
        peor["entra"] = max(peor["entra"], tab.penetracion(G))
        peor["baja"] = max(peor["baja"], float(R - G[:, 2].min()))
        arbol = cKDTree(G)
        for i, j in arbol.query_pairs(dmin):
            if abs(i - j) > nv:
                d = float(np.linalg.norm(G[i] - G[j]))
                if d < peor["cerca"]:
                    peor["cerca"], peor["cuadro_cerca"] = d, f
        l = np.linalg.norm(np.diff(G, axis=0), axis=1) / h
        peor["tramo"] = (min(peor["tramo"][0], float(l.min())), max(peor["tramo"][1], float(l.max())))
    return peor
