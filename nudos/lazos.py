"""Las guías de un lazo que se tuerce o se dobla como la página de un libro (no-atan, 21 dic).

En estos pasos la mano da media vuelta a un lazo entero. Nodo a nodo, el lazo se achicaba hasta pasar por dentro de
la cuerda de al lado: los cruces nacían con el encima al revés y las alturas los apilaban. Aquí el lazo gira de verdad:

- «torcer»: el paso 2 de la silla de bombero. La U de A y el lazo de B dan media vuelta sobre el eje de cada uno, y
  la cuerda se cruza en el cuello. Es el giro de `animar._tramo_largo_torcer` (el as de guía español 2), donde la U
  y el lazo comparten el eje; en la silla, el del lazo está corrido 3,9 d e inclinado.
- «pagina»: el paso 5 del as de guía español, «dobla el lazo grande de la derecha hacia la izquierda, por encima de
  todo». El lazo mide lo mismo antes y después.
- «pagina-crece»: el paso 4, «como la página de un libro. Queda dentro del otro lazo». El otro crece primero, con la
  cuerda que entra por el firme, y después la página se dobla adentro.

- «trabar» y «trabar-al-final»: los pasos 6 y 7 de la silla de bombero, «pasa la gaza por el lazo». El lazo de un
  firme sale por debajo de la gaza hasta pasar su punta y se desliza sobre ella hasta el nudo.

Qué pasos van por aquí lo dice `animar.LAZOS`. Todo se mide en diámetros, con la mesa en z = 0.
"""
from __future__ import annotations

import math

import numpy as np

ARRIBA = np.array([0.0, 0.0, 1.0])
TORCER_SUELTA = 1.5     # d: a lo largo de la cuerda, lo que tarda en dejar de girar fuera del lazo
TORCER_LADOS = 9.0      # d: los lados de la U, a esto de su punta por la cuerda
TORCER_CERCA = (8.0, 12.0)   # d del cuello: hasta aquí manda el eje del lazo, y desde aquí, cada nodo va en su lugar
PAGINA_RAMPA = 4.0      # d: a lo largo de la cuerda, de no girar a girar entera
PAGINA_SEG = 2.5        # s: lo que tarda la página en dar la vuelta
PAGINA_MUEVE = 2.0      # d: la página, del primer al último nodo que se mueve más que esto
CRECE = 0.6             # del paso: lo que tarda en crecer el lazo de afuera, y lo mismo la página, que termina al final
CRECE_CHICO = (0.15, 0.4)   # de la página del 4: lo primero no gira (el lazo pequeño de abajo) y desde lo segundo, sí
CRECE_PUNTOS = 400


def tramo(A, B):
    """La guía del paso A al B con el lazo que dice B.lazo: (cómo, medida). None si no es ese caso."""
    como, medida = B.lazo
    return {"torcer": _torcer_con_ejes, "pagina": _pagina, "pagina-crece": _pagina_que_crece, "trabar": _trabar,
            "trabar-al-final": _trabar_al_final}[como](A, B, medida)


def _suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def _armar(A, B, cuadros, fase: str):
    """El Tramo de unos cuadros (nodos × 3), con el primero exactamente en A y el último en B."""
    from . import animar as an
    N, F = len(B.X), len(cuadros) - 1
    guia = []
    for f, G in enumerate(cuadros):
        G = A.X.copy() if f == 0 else B.X.copy() if f == F else G
        guia.append(an._cuadro_largo(G, B.h, np.full(N, an.RESORTE), [0, N - 1], suelto=False,
                                     largos=an._largos_de(A, B, float(an._suave5(f / F)))))
    guia += an._asentado(A, B)
    return an.Tramo(B.n, "firme", A.X.copy(), B.X.copy(), guia, {fase: (0, F), "asentar": (F + 1, len(guia) - 1)})


# ==========================================================================
# El lazo que se tuerce
# ==========================================================================
def _marco(origen, punta):
    ey = np.append((punta - origen)[:2] / np.linalg.norm((punta - origen)[:2]), 0.0)
    return np.array([origen[0], origen[1], 0.5]), np.array([-ey[1], ey[0], 0.0]), ey


def _torcer(X, marco, theta: float, lazo, z0: float = 0.5) -> np.ndarray:
    """X con el lazo girado theta sobre su eje, por rebanadas, como `animar._torcer`, pero solo la cuerda del lazo
    (`lazo`, de 0 a 1 por nodo): con el eje inclinado, el firme de al lado también queda más allá del cuello."""
    from scipy.ndimage import maximum_filter1d
    from .animar import TORCER_RAMPA
    N, ex, ey = marco
    P = X - N
    y, x, z = P @ ey, P @ ex, X[:, 2] - z0
    th = theta * _suave((y + TORCER_RAMPA / 2) / TORCER_RAMPA) * lazo
    k = np.floor((y - y.min()) / 0.1).astype(int)
    caja = np.zeros(k.max() + 1)
    np.maximum.at(caja, k, np.abs(x) * (lazo > 0))
    W = maximum_filter1d(caja, size=21, mode="nearest")[k]
    xn = x * np.cos(th) - z * np.sin(th)
    zn = x * np.sin(th) + z * np.cos(th) + W * np.abs(np.sin(th))
    return N * np.array([1.0, 1.0, 0.0]) + np.outer(y, ey) + np.outer(xn, ex) + np.outer(z0 + zn, ARRIBA)


def _eje_de_la_u(X, h: float, c: float, pie: float):
    """El marco de la U de X cerca de σ = c: su punta es lo más lejos de la recta que une sus dos lados (a
    TORCER_LADOS de ella por la cuerda), su eje va de través a esa recta, y su origen, `pie` más arriba de ella."""
    from .animar import _en
    for _ in range(4):
        P1, P2 = _en(X, h, c - TORCER_LADOS)[:2], _en(X, h, c + TORCER_LADOS)[:2]
        u = (P2 - P1) / np.linalg.norm(P2 - P1)
        n = np.array([-u[1], u[0]])
        s = np.arange(c - TORCER_LADOS, c + TORCER_LADOS, h)
        alto = np.array([(_en(X, h, q)[:2] - P1) @ n for q in s])
        c = float(np.mean(s[np.abs(alto) > np.abs(alto).max() - 0.1]))
    ey = n * np.sign(alto[int(np.argmax(np.abs(alto)))])
    o = P1 + u * ((_en(X, h, c)[:2] - P1) @ u)
    return _marco(np.append(o + pie * ey, 0.5), np.append(o + (pie + 1.0) * ey, 0.5))


def _torcer_con_ejes(A, B, pie: float):
    """La U de A y el lazo de B dan media vuelta, cada uno en su eje, y el eje va del uno al otro. `pie`: lo que el
    cuello de la U va por encima de su pie. None si B no suma un solo cruce o si la cuerda no corre por su camino."""
    from . import animar as an
    h, N = B.h, len(B.X)
    cr, d = an._referencia(B.X, h), an._corrimiento(A, B)
    if len(cr) != 1 or an._referencia(A.X, h) or d is None:
        return None
    (sa, sb, enc), = cr
    s0, s1, sig = min(sa, sb), max(sa, sb), np.arange(N) * h
    lazo = np.array([an._en(B.X, h, s) for s in np.arange(s0, s1, h)])
    cuello = (an._en(B.X, h, sa) + an._en(B.X, h, sb)) / 2
    mB = _marco(cuello, lazo[int(np.argmax(np.linalg.norm(lazo[:, :2] - cuello[:2], axis=1)))])
    mA = _eje_de_la_u(A.X, h, float(np.mean([s + np.interp(s, sig, d) for s in (sa, sb)])), pie)
    # Sube el lado en que está en A el firme que va encima en B.
    so = sa if enc else sb
    signo = 1.0 if float((an._en(A.X, h, so + float(np.interp(so, sig, d))) - mA[0]) @ mA[1]) > 0 else -1.0
    es = _suave(np.minimum(sig - (s0 - TORCER_SUELTA), (s1 + TORCER_SUELTA) - sig) / TORCER_SUELTA)
    aA, aB = (math.atan2(m[2][1], m[2][0]) for m in (mA, mB))

    def local(Y, m):
        P = Y - m[0]
        return np.column_stack([P @ m[1], P @ m[2], Y[:, 2]])
    nf = max(int(round(max(an.ACOMODAR_MIN, an.TORCER_SEG) * an.FPS)), 2)
    cuadros, LA, LB = [], _largo(A.X), _largo(B.X)
    for f in range(nf + 1):
        w = float(an._suave5(f / nf))
        a = _torcer(an._en_v_largo(A.X, h, sig + w * d), mA, signo * math.pi * w, es)
        b = _torcer(an._en_v_largo(B.X, h, sig - (1 - w) * d), mB, -signo * math.pi * (1 - w), es)
        L = (1 - w) * local(a, mA) + w * local(b, mB)
        ang, o = aA + w * (aB - aA), (1 - w) * mA[0] + w * mB[0]
        ey = np.array([math.cos(ang), math.sin(ang), 0.0])
        ex = np.array([-ey[1], ey[0], 0.0])
        cerca = _suave((TORCER_CERCA[1] - np.hypot(L[:, 0], L[:, 1])) / (TORCER_CERCA[1] - TORCER_CERCA[0]))[:, None]
        lejos_ = (1 - cerca) * ((1 - w) * a + w * b)

        def forma(mu):
            # El lazo, mu veces más grande desde el cuello; lo de antes del cuello no se corre.
            m = 1.0 + (mu - 1.0) * es * _suave(L[:, 1] / 2.0)
            return (cerca * (o * [1, 1, 0] + np.outer(m * L[:, 0], ex) + np.outer(m * L[:, 1], ey)
                             + np.outer(L[:, 2], ARRIBA)) + lejos_)
        # Mezclados, la U y el lazo miden menos que la cuerda, y el motor arrugaba lo que sobraba: el lazo crece hasta
        # medir lo que ella, que va cada h desde el final.
        cuadros.append(_a_la_medida(forma, (1 - w) * LA + w * LB, N, h))
    return _armar(A, B, cuadros, "torcer")


# ==========================================================================
# El lazo que se dobla como una página
# ==========================================================================
def _girar_pagina(X, eje: float, th) -> np.ndarray:
    """X girada th (por nodo) alrededor de la recta x = eje sobre la mesa, siempre por encima: cada punto sube lo que
    se aparta del eje, por el seno del giro."""
    x = X[:, 0] - eje
    return np.column_stack([eje + x * np.cos(th), X[:, 1], X[:, 2] + np.abs(x) * np.abs(np.sin(th))])


def _largo(P) -> float:
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def _a_la_medida(forma, meta: float, N: int, h: float) -> np.ndarray:
    """forma(mu) con el mu (de 0,6 a 3) en que mide `meta`, y los N nodos cada h desde el final."""
    from .animar import _desde_punta
    lo, hi = 0.6, 3.0
    for _ in range(26):
        mu = (lo + hi) / 2
        lo, hi = (mu, hi) if _largo(forma(mu)) < meta else (lo, mu)
    C = forma(mu)
    lejos = (C[0] - C[3]) / np.linalg.norm(C[0] - C[3])
    return _desde_punta(np.vstack([C[0] + lejos * 5.0, C]), N, h)


def _pagina(A, B, eje: float):
    """El lazo que cambia de A a B se dobla sobre x = `eje`: A girada hacia adelante y B hacia atrás, mezcladas en el
    mismo giro. Mezcladas miden menos que la cuerda, y el motor arrugaba lo que sobraba: en cada cuadro la página se
    ensancha desde el eje hasta medir lo que mide la cuerda, que va cada h desde el final."""
    from . import animar as an
    h, N = B.h, len(B.X)
    mueve = np.flatnonzero(np.linalg.norm(A.X - B.X, axis=1) > PAGINA_MUEVE)
    if not len(mueve):
        return None
    a, b, q, r = int(mueve[0]), int(mueve[-1]), np.arange(N), PAGINA_RAMPA / h
    g = _suave(np.minimum(q - (a - r), (b + r) - q) / r)

    def ancha(X, mu):
        Y = X.copy()
        Y[:, 0] += (mu - 1.0) * g * (X[:, 0] - eje)
        return Y

    def forma(w, mu):
        return ((1 - w) * _girar_pagina(ancha(A.X, mu), eje, g * math.pi * w)
                + w * _girar_pagina(ancha(B.X, mu), eje, -g * math.pi * (1 - w)))
    LA, LB = _largo(A.X), _largo(B.X)
    nf = int(round(PAGINA_SEG * an.FPS))
    cuadros = []
    for f in range(nf + 1):
        w = float(an._suave5(f / nf))
        cuadros.append(_a_la_medida(lambda mu: forma(w, mu), (1 - w) * LA + w * LB, N, h))
    return _armar(A, B, cuadros, "doblar")


def _medio_de_abajo(X, h: float, eje: float, desde: float, hasta: float) -> float:
    """El σ, entre `desde` y `hasta`, en que la cuerda pasa por x = eje a la altura del cruce de los firmes con lo de
    abajo: donde termina el lazo de un lado y empieza el del otro."""
    from .animar import _en
    y = _en(X, h, desde)[1]
    s = np.arange(desde + 10.0, hasta, 0.05)
    P = np.array([_en(X, h, q)[:2] for q in s])
    lado = np.sign(P[:, 0] - eje)
    k = np.flatnonzero((np.abs(P[:, 1] - y) < 1.0) & (lado != np.roll(lado, -1)))
    return float(s[k[0]])


def _pagina_que_crece(A, B, eje: float):
    """El lazo de la derecha crece con la cuerda del firme y el de la izquierda se dobla adentro, sobre x = `eje`. La
    cuerda se parte en el firme, un lazo, el otro y el final, en los mismos lugares en A y en B; cada pedazo va de la
    forma de A a la de B, y los nodos, cada h desde el final, que no se mueve. None si no entra cuerda."""
    from . import animar as an
    h, N = B.h, len(B.X)
    if A.o <= B.o:
        return None
    L, M = (N - 1) * h, CRECE_PUNTOS

    def pedazo(X, u, v, n=M):
        return np.array([an._en(X, h, s) for s in np.linspace(u, v, n)])

    def partir(P):
        cr = an._referencia(P.X, h)
        a, c = min(r[0] for r in cr), max(max(r[:2]) for r in cr)
        b = _medio_de_abajo(P.X, h, eje, a, c)
        return pedazo(P.X, a - 30.0, a, 200), pedazo(P.X, a, b), pedazo(P.X, b, c), pedazo(P.X, c, L, 200)
    (FA, RA, IA, EA), (FB, RB, IB, EB) = partir(A), partir(B)
    s = np.linspace(0.0, 1.0, M)
    g = _suave((s - CRECE_CHICO[0]) / (CRECE_CHICO[1] - CRECE_CHICO[0])) * _suave((1.0 - s) / 0.08)
    lejos = (A.X[0] - A.X[3]) / np.linalg.norm(A.X[0] - A.X[3])

    def curva(u):
        wr = float(an._suave5(min(1.0, u / CRECE)))
        wi = float(an._suave5(np.clip((u - (1 - CRECE)) / CRECE, 0.0, 1.0)))
        pagina = ((1 - wi) * _girar_pagina(IA, eje, -g * math.pi * wi)
                  + wi * _girar_pagina(IB, eje, g * math.pi * (1 - wi)))
        C = np.vstack([(1 - wr) * FA + wr * FB, ((1 - wr) * RA + wr * RB)[1:], pagina[1:],
                       ((1 - wi) * EA + wi * EB)[1:]])
        return np.vstack([C[0] + lejos * (N * h), C])
    nf = int(round(max(an.ACOMODAR_MIN, an.GAZA_TIEMPO * (A.o - B.o) / an.VEL_DESLIZAR) * an.FPS))
    D0, D1 = A.X - an._desde_punta(curva(0.0), N, h), B.X - an._desde_punta(curva(1.0), N, h)
    cuadros = []
    for f in range(nf + 1):
        w = float(an._suave5(f / nf))
        G = an._desde_punta(curva(f / nf), N, h) + (1 - w) * D0 + w * D1
        G[:, 2] = np.maximum(G[:, 2], 0.5)
        cuadros.append(G)
    return _armar(A, B, cuadros, "doblar")


# ==========================================================================
# El lazo de un firme que traba una gaza ya hecha
# ==========================================================================
# Los pasos 6 y 7 de la silla de bombero: «pasa la gaza por el lazo… ciérralo junto al nudo». La gaza no se puede mover
# (es la que pasa por los dos lados), así que se mueve el lazo: se agranda, sale por debajo de la gaza hasta pasar su
# punta, sube, y se desliza sobre ella hasta el nudo, con un lado por encima de las patas y el otro por debajo. Nodo a
# nodo, el lazo cruzaba la gaza de lado y los encimas salían contrarios (19 y 20 fallas).
# En el 7 el lazo todavía no está: primero baja el tramo que va al nudo, después se forma un lazo chico como el del
# paso 5 (`animar._tramo_largo_gaza`) y desde ahí hace el mismo recorrido. Su firme es el del final de la cuerda: todo
# va con la cuerda al revés.
TRABA_SEG = 7.0          # s: el recorrido entero
TRABA_LIBRA = 1.2        # d: lo que el lazo pasa más allá de la punta de la gaza
TRABA_FIRME = 4.3        # d: el lazo, con esto del firme antes de su cruce
TRABA_HOLGURA = 0.3      # d: mientras se mueve, los cruces se separan esto de más
TRABA_LLEGA = 0.15       # del recorrido: en esto sale de la pose de A y llega a la de B. Antes de tiempo, la corrección
                         # armaba un pliegue de 0,5 d en el doblez del lazo, y su cruce se contaba tres veces
TRABA_CHICO = (0.6, 1.5)    # el lazo que se forma en el 7: el de B a este tamaño, y esto más abajo (d)
TRABA_TRAMOS = (0.5, 6.0)   # al formarlo, lo que puede encogerse o estirarse un tramo por unos cuadros: al voltearse, su
                            # cruce nace con un pico de altura...
TRABA_CUADROS = 5.0         # ...que se reparte en el tiempo (cuadros)


def _puntos(X, h: float, u: float, v: float, n: int) -> np.ndarray:
    from .animar import _en
    return np.array([_en(X, h, s) for s in np.linspace(u, v, n)])


def _a_ras(T) -> np.ndarray:
    """El tramo del lazo al nudo a ras de la mesa, y al final a la altura con que entra al nudo: la altura de los
    cruces la ponen `animar.alturas`. Con la de la pose, al unirlo con el lazo quedaba un escalón de 1 d."""
    T = T.copy()
    T[:, 2] = 0.5 + _suave((np.linspace(0.0, 1.0, len(T)) - 0.5) / 0.5) * (T[:, 2] - 0.5)
    return T


class _Traba:
    """Los pedazos de la cuerda de un lazo que traba una gaza, con el lazo del lado del comienzo: el firme, el lazo, el
    tramo que va al nudo y lo demás. `abajo`: cuánto baja el lazo para salir por debajo de la gaza."""

    def __init__(self, A, B, abajo: float):
        from . import animar as an
        self.A, self.B, self.h, self.N = A, B, B.h, len(B.X)
        h = self.h
        self.rA, self.rB = an._referencia(A.X, h), an._referencia(B.X, h)
        self.propio = min(self.rB, key=lambda r: min(r[:2]))        # el cruce del lazo consigo mismo
        b1, b2 = sorted(self.propio[:2])
        self.kB = self._entra_al_nudo(self.rB, b2)
        en_lazo = sorted(q for r in self.rB for q in r[:2] if b1 < q < b2)
        self.sirve = len(en_lazo) == 4 and len(self.rB) - len(self.rA) in (4, 5)
        if not self.sirve:
            return
        # Las dos patas de la gaza cruzan el lazo cuatro veces: primero el lado del nudo y después el de afuera.
        P = [an._en(B.X, h, q)[:2] for q in en_lazo]
        nudo, afuera = (P[0] + P[1]) / 2, (P[2] + P[3]) / 2
        self.eje = (afuera - nudo) / np.linalg.norm(afuera - nudo)
        baja = an._en(B.X, h, b1 - TRABA_FIRME - 6.0)[:2] - (nudo + afuera) / 2
        baja = baja - self.eje * (baja @ self.eje)
        self.baja = abajo * baja / np.linalg.norm(baja)
        self.sale = (float((B.X[:, :2] @ self.eje).max() - nudo @ self.eje) + TRABA_LIBRA) * self.eje
        self.lejos = (A.X[0] - A.X[3]) / np.linalg.norm(A.X[0] - A.X[3])
        self.en_B = self._pedazos(B.X, b1 - TRABA_FIRME, b2 + 0.6, self.kB)
        self.fin = _puntos(B.X, h, self.kB, (self.N - 1) * h, 3000)
        # En A, si el lazo ya está (chico, junto al nudo)
        self.en_A = None
        if len(self.rB) - len(self.rA) == 4:
            a1, a2 = sorted(min(self.rA, key=lambda r: min(r[:2]))[:2])
            self.en_A = self._pedazos(A.X, a1 - 4.0, a2 + 1.0, self._entra_al_nudo(self.rA, a2))

    @staticmethod
    def _entra_al_nudo(refs, s: float) -> float:
        """El σ en que la cuerda ya pasó el primer cruce del nudo después de s."""
        return min(q for r in refs for q in r[:2] if q > s + 1.0) + 1.6

    def _pedazos(self, X, f: float, l: float, k: float):
        F, R, T = (_puntos(X, self.h, *x) for x in ((f - 26.0, f, 200), (f, l, 400), (l, k, 120)))
        F[:, 2] = R[:, 2] = 0.5
        return F, R, _a_ras(T)

    def unir(self, F, R, T, fin) -> np.ndarray:
        """Los nodos cada h desde el final, por esos pedazos y el firme derecho."""
        from .animar import _desde_punta
        P = np.vstack([F, R[1:], T[1:], fin[1:]])
        return _desde_punta(np.vstack([P[0] + self.lejos * (self.N * self.h), P]), self.N, self.h)

    def lugar(self, u: float) -> np.ndarray:
        """La cuerda a u (0 a 1) del recorrido: el lazo crece y baja, sale, sube y vuelve deslizándose."""
        from .animar import _suave5

        def z(x):
            return float(_suave5(np.clip(x, 0.0, 1.0)))
        crece = z(u / 0.30)
        F, R, T = ((1 - crece) * a + crece * b for a, b in zip(self.en_A, self.en_B))
        va = np.append((z(u / 0.45) - z((u - 0.52) / 0.48)) * self.sale + (crece - z((u - 0.40) / 0.20)) * self.baja, 0.0)
        f, t = np.linspace(0.0, 1.0, len(F))[:, None], np.linspace(0.0, 1.0, len(T))[:, None]
        return self.unir(F + _suave(f) * va, R + va, T + (1 - _suave(t)) * va, self.fin)

    def recorrido(self) -> list:
        """Los cuadros de la guía, con los cruces seguidos de A a B."""
        from . import animar as an
        A, B, N, h = self.A, self.B, self.N, self.h
        nf = int(round(TRABA_SEG * an.FPS))
        D0, D1 = A.X - self.lugar(0.0), B.X - self.lugar(1.0)
        mov, borr = np.linalg.norm(B.X - A.X, axis=1), []
        for f in range(nf + 1):
            u = f / nf
            G = (self.lugar(u) + float(an._suave5(max(0.0, 1 - u / TRABA_LLEGA))) * D0
                 + float(an._suave5(max(0.0, (u - 1 + TRABA_LLEGA) / TRABA_LLEGA))) * D1)
            borr.append(an._Borrador(G=G, n=N, manos=[0, N - 1], hasta=(N - 1) * h, mov=mov,
                                     holgura=lambda a, b, env=math.sin(math.pi * u) ** 0.5 if 0 < f < nf else 0.0:
                                     (TRABA_HOLGURA * env, 1.0),
                                     exacto=B.X if f == nf else (A.X if f == 0 else None)))
        cruces = an._seguir_cruces(borr, h, self.rA, self.rB, True, salto=an.DESLIZA_SALTO, breves=an.VUELTA_ROCE)
        guia = []
        for f, (b, cr) in enumerate(zip(borr, cruces)):
            G = b.G.copy()
            G[:, 2] = an.alturas(G, h, cr, b.holgura)
            guia.append(an._cuadro_largo(G if b.exacto is None else b.exacto.copy(), h, np.full(N, an.RESORTE), [0, N - 1],
                                         suelto=False, largos=an._largos_de(A, B, float(an._suave5(f / nf)))))
        return guia


def _formar(t: _Traba):
    """El lazo chico junto al nudo, desde A sin él: (sus cuadros y fases, la pose en que queda), o None."""
    import dataclasses

    from scipy.ndimage import gaussian_filter1d

    from . import animar as an
    from .cruces import cruces_2d
    A, B, h, N = t.A, t.B, t.h, t.N
    fin = _puntos(A.X, h, min(q for r in t.rA for q in r[:2]) + 1.6, (N - 1) * h, 3000)
    F, R, T = t.en_B
    c = an._en(B.X, h, t.propio[0]) * [1, 1, 0]
    R1 = (R - c) * [TRABA_CHICO[0], TRABA_CHICO[0], 1.0] + c
    R1[:, :2] += TRABA_CHICO[1] * t.baja / np.linalg.norm(t.baja)
    f, q = np.linspace(0.0, 1.0, len(F))[:, None], np.linspace(0.0, 1.0, len(T))[:, None]
    X = t.unir(F + _suave(f) * (R1[0] - F[-1]), R1, T + (1 - _suave(q)) * (R1[-1] - T[0]), fin)
    # Sus alturas: el cruce del lazo, con el encima que tiene en B; los del nudo, como en A.
    cruces = []
    for sa, sb, seno, _ in cruces_2d(X[:, :2], np.ones(N - 1, bool), h):
        de_A = [r for r in t.rA if max(abs(min(r[:2]) - min(sa, sb)), abs(max(r[:2]) - max(sa, sb))) < 1.5]
        cruces.append((sa, sb, seno, de_A[0][2] if de_A else t.propio[2], 1.0))
    if len(cruces) != len(t.rA) + 1:
        return None
    X[:, 2] = an.alturas(X, h, cruces, lambda a, b: (0.0, 1.0))
    # La misma cuerda antes del lazo, con el tramo que va al nudo ya en su lugar.
    c1, c2 = sorted(min(an._referencia(X, h), key=lambda r: min(r[:2]))[:2])
    u, v = c1 - an.GAZA_BOCA, c2 + an.GAZA_BOCA
    M1, M2 = an._en(X, h, u), an._en(X, h, v)

    def hacia(s):
        d = an._en(X, h, s + 0.3)[:2] - an._en(X, h, s - 0.3)[:2]
        return np.append(d / np.linalg.norm(d), 0.0) * float(np.linalg.norm(M2[:2] - M1[:2]))
    une = an._hermite(M1, M2, hacia(u), hacia(v), 60)
    firme, resto = _puntos(X, h, 0.0, u, 1200), _puntos(X, h, v, (N - 1) * h, 6000)
    firme[:, 2] = une[:, 2] = 0.5
    resto[np.linspace(v, (N - 1) * h, len(resto)) < c2 + an.GAZA_ABAJO, 2] = 0.5
    P = np.vstack([firme, une[1:], resto[1:]])
    S = dataclasses.replace(A, X=an._desde_punta(np.vstack([P[0] + t.lejos * (N * h), P]), N, h), mapa=None)
    lazo = dataclasses.replace(A, X=X, o=A.o - float(np.linalg.norm(X[0] - S.X[0])), mapa=None)
    baja = an._tramo_largo_firme_o_corre(A, S)
    gaza = an._tramo_largo_gaza(S, lazo, limites=TRABA_TRAMOS)
    if gaza is None:
        return None
    n = baja.fases["asentar"][0]
    m = gaza.fases["asentar"][0]
    z = np.array([c.G[:, 2] for c in gaza.guia[:m]])
    f = np.arange(m)
    w = _suave(np.minimum(f, f[::-1]) / 15.0)[:, None]
    z = z + w * (gaussian_filter1d(z, TRABA_CUADROS, axis=0, mode="nearest") - z)
    guia = [an._cuadro_largo(np.column_stack([c.G[:, :2], zf]), h, c.k, c.manos, suelto=False, largos=c.largos)
            for c, zf in zip(gaza.guia[:m], z)]
    fases = {"bajar": (0, n - 1), **{k: (a + n, b + n) for k, (a, b) in gaza.fases.items() if k != "asentar"}}
    return baja.guia[:n] + guia, fases, lazo


def _trabar(A, B, abajo: float):
    """El lazo del firme del comienzo se pasa por la gaza. None si B no es un lazo que traba una gaza."""
    from . import animar as an
    t = _Traba(A, B, abajo)
    if not t.sirve:
        return None
    guia, fases = [], {}
    if t.en_A is None:
        hecho = _formar(t)
        if hecho is None:
            return None
        guia, fases, lazo = hecho
        t = _Traba(lazo, B, abajo)
        if not t.sirve or t.en_A is None:
            return None
    n = len(guia)
    guia = guia + (t.recorrido()[1:] if n else t.recorrido())
    fases = {**fases, "trabar": (n, len(guia) - 1)}
    guia += an._asentado(A, B)
    fases["asentar"] = (fases["trabar"][1] + 1, len(guia) - 1)
    return an.Tramo(B.n, "firme", A.X.copy(), B.X.copy(), guia, fases)


def _trabar_al_final(A, B, abajo: float):
    """`_trabar` con el lazo del firme del final: la cuerda al revés."""
    from . import animar as an
    tr = _trabar(an._volteada(A), an._volteada(B), abajo)
    return None if tr is None else an._guia_al_reves(tr)
