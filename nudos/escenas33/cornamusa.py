"""«En la práctica» de la vuelta de cornamusa: la driza de la bandera en la cornamusa del asta (`driza-en-la-cornamusa`).

En el asta (`lugares.asta`), con la bandera del lugar. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Izar:** la bandera sube con su driza, que corre por la roldana (`redondo.Driza`), y la punta baja por delante de la
   cornamusa hasta quedar junto a ella. La bandera empieza donde la mano todavía alcanza la otra punta: nunca toca el
   suelo (Gabriel, 21 dic).
2. **Los pasos,** en la cornamusa, con el firme quieto: lo sostiene tenso el peso de la bandera. La mano levanta la punta
   que cuelga (`RECOGE`) y ata con ella; lo que sigue de la punta, con su ocho, va recogido en la mano, y cae al final.
3. **Tirar:** la vuelta se cierra desde la punta; el firme no se corre, así que la bandera tampoco.
4. **Viento:** la bandera tira, el firme vibra y la punta se mece, con el motor. La vuelta no se corre.
5. **Soltar:** la punta afloja el cote, su seno sale por el cuerno (`saca_el_cote`), y la mano desenvuelve las
   diagonales y la vuelta, de la última a la primera (`desenvuelta`).
6. **Bajar:** la bandera baja hasta donde empezó, y la punta sube a la mano.

La driza es una sola cuerda y no se estira: cada nodo es siempre el mismo punto suyo, medido desde la bandera. La pieza: el
pedazo del nudo en `X`; el de antes, desde la bandera, en `cuerdas["driza"]`; y la punta, con su ocho, en
`cuerdas["punta"]`. El asta no se mueve: sus vientos la sostienen.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33
from .redondo import GIRAN, IZA, SE_IZAN, VIENTO_S, Driza, _u, campo, vaiven  # noqa: F401  (`campo` es el viento de la escena)
from .roldana import Camino, _giro, colgada

ESCENA = "driza-en-la-cornamusa"
Z = np.array([0.0, 0.0, 1.0])
H_LADO = 0.2            # d: los nodos de la driza junto a la bandera, que lleva las copias de dos nudos
H_DRIZA = 0.5           # d: y los demás, hasta la cornamusa
IZAR_S = 4.8            # s (a 4 veces): la bandera sube
SE_VE = 138.0           # d: la altura de la punta, con su ocho, al empezar: ya se ve junto a la cornamusa
SE_ARRIMA = 0.6         # la parte de «izar» en que la punta, que baja por delante, empieza a arrimarse a la cornamusa
RECOGE = 2.2            # s (a 4 veces): la mano levanta la punta que cuelga, antes del paso 2
RECOGIDA = (0.05, 0.45) # la parte de eso en que lo que sigue de la punta queda en la mano, todavía fuera del cuadro
CAE = 75                # cuadros antes del final del paso 6 en que la mano suelta lo que sigue de la punta
TENSION = 12.0          # N: con lo que la bandera tira de la driza en el viento
H_VIENTO = 1.0          # d: los nodos del firme y de la punta en el motor del viento
AFLOJA = 0.55           # s: el cote se afloja, por donde se apretó
AFLOJA_HASTA = 144      # cuadros antes del final del paso 6: el cote, con un seno grande y todavía bajo la diagonal
SENO = (66.0, 98.0)     # d del nudo: el seno del cote, de la diagonal a la punta
CORRE = 3.7             # d: lo que el seno se corre hacia la punta del cuerno, para pasarla
SUBE = 4.0              # d: y lo que se aparta del asta después
CORRE_S, SUBE_S = 0.3, 0.25     # s
LISTA = 0.3             # s: la mano pasa de ahí a tener la punta tensa
DESENVUELVE = 1.9       # s: de la diagonal de arriba al firme
SUELTA = (67.0, 8.0)    # d del nudo: donde la cuerda deja la cornamusa, al empezar a desenvolverla y al terminar
MANO_R = 8.0            # d: de ahí a la mano que la lleva
MANO_X = 5.5            # d: lo que la mano queda delante de la cara del asta
DOBLA = 1.2             # d: el radio con que la cuerda cuelga de la mano
SE_ABRE = 9.0           # d: lo que el seno del cote, ya fuera del cuerno, se aparta del asta al abrirse
REDONDEA = 1.0          # d: con lo que se redondea la driza al pasar de una forma a otra
ENTRA_MAX = 0.3         # d: lo que la cuerda, que es blanda, se puede hundir en la cornamusa o en el asta
SE_APARTA = 0.5         # s: al empezar a bajar la bandera, la driza suelta se aparta de la cornamusa


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def sin_quiebre(C, a: float, b: float) -> np.ndarray:
    """La curva C con lo que dobla entre a y b d de su principio repartido en ese tramo."""
    h = 0.1
    Q = P.remuestrear(C, P.largo(C) / math.ceil(P.largo(C) / h))
    return P.redondear(Q, max(int(a / h), 1), min(int(b / h), len(Q) - 3))


def junto_a_la_bandera(driza: Driza, d: dict) -> np.ndarray:
    """La driza de la cola de la bandera al nudo aguja (`Driza.lado`), sin las esquinas de donde sigue una copia."""
    lado = sin_quiebre(driza.lado, driza.junta - 2.5, driza.junta + 2.5)
    for junta in (P.largo(d["cola"]), P.largo(P.unir(d["cola"], d["ocho-abajo"]))):
        lado = sin_quiebre(lado, junta - 1.2, junta + 1.2)
    return lado


def colgando(X, w: float) -> np.ndarray:
    """La cuerda X (en el asta) con su cola más o menos colgando: con w = 1, derecha hacia abajo; con 0, como en la ficha. Cada
    tramo gira en el plano de la cara del asta, desde el firme, sin dar la vuelta por el otro lado, y conserva su largo."""
    X = np.asarray(X, float)
    if w <= 0.0:
        return X
    v = np.diff(X, axis=0)
    L = np.linalg.norm(v, axis=1)
    fuera = (1.0 - w) * v[:, 0]
    a = (1.0 - w) * np.unwrap(np.arctan2(v[:, 1], -v[:, 2]))
    r = np.sqrt(np.maximum(L * L - fuera * fuera, 0.0))
    return X[0] + np.vstack([np.zeros(3), np.cumsum(np.column_stack([fuera, r * np.sin(a), -r * np.cos(a)]), axis=0)])


class Punta:
    """La punta de la driza desde donde sale de la cornamusa: cuelga y termina en el ocho, que va entero, como un cuerpo."""

    def __init__(self, cuelga, ocho):
        self.pie = np.asarray(cuelga, float)[-1]
        self.ocho = np.asarray(ocho, float) - self.pie
        self.L_ocho = P.largo(ocho)

    def con_ocho(self, C, largo: float) -> np.ndarray:
        """La curva C hasta `largo` d, con el ocho en su final."""
        C = Camino(P.prefijo(C, largo))
        w = largo - self.L_ocho
        R = _giro(-Z, C.tangente(w - 1.0))
        return P.unir(P.prefijo(C.G, w), C(w)[0] + self.ocho @ R.T)

    def derecha(self, p, largo: float) -> np.ndarray:
        """Colgando derecha desde p."""
        return self.con_ocho(np.linspace(p, p - (largo + 5.0) * Z, 200), largo)

    def de_la_vuelta(self, p, t, largo: float) -> np.ndarray:
        """Desde p, por donde sale de la vuelta con la dirección t, hasta la vertical donde cuelga en el lugar."""
        from ..lugares import _tramo
        z = float(self.pie[2])
        for _ in range(4):
            C = _tramo(p, t, [self.pie[0], self.pie[1], z], -Z, 0.0, 80, mano=6.0)
            z += P.largo(C) + self.L_ocho - largo
        return P.unir(C, C[-1] + self.ocho)


def entre(A, B, u: float, s: float) -> np.ndarray:
    """La driza entre la forma A y la B (los mismos puntos suyos, parejos), en la parte u: igual en las dos hasta s d. En el
    medio se redondea y su seno se aparta del asta: si no, al abrirse pasaría por una esquina."""
    from scipy.ndimage import gaussian_filter1d
    C = (1 - u) * A + u * B
    paso = float(np.linalg.norm(A[1] - A[0]))
    q = np.arange(len(C)) * paso - s
    C = C - (4 * u * (1 - u) * SE_ABRE * P.suave(q / 22.0) * P.suave((60.0 - q) / 30.0))[:, None] * np.array([1.0, 0.0, 0.0])
    L = gaussian_filter1d(C, REDONDEA / paso, axis=0, mode="nearest")
    w = P.suave(8 * u) * P.suave(4 * (1 - u)) * P.suave(q / 4.0)
    return C + w[:, None] * (L - C)


def saca_el_cote(C, s0: float, corre: float, sube: float) -> np.ndarray:
    """La driza C con el seno del cote (`SENO`, desde s0, donde empieza el nudo) corrido `corre` (0 a 1) hacia la punta del
    cuerno de arriba y apartado `sube` (0 a 1) del asta: así sale del cuerno sin atravesarlo."""
    from scipy.ndimage import gaussian_filter1d
    C = np.asarray(C, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] - s0
    a, b = SENO
    peso = P.suave((s - a) / 9.0) * P.suave((b - s) / 12.0)
    Q = C + (CORRE * corre * peso)[:, None] * Z - (SUBE * sube * peso)[:, None] * np.array([1.0, 0.0, 0.0])
    L = gaussian_filter1d(Q, REDONDEA * len(C) / s[-1], axis=0, mode="nearest")
    return Q + (P.suave(1.5 * sube) * P.suave((s - a + 2.0) / 6.0) * P.suave((b - s) / 6.0))[:, None] * (L - Q)


def desenvuelta(A: Camino, s: float, cara: float, largo: float, punta: Punta) -> np.ndarray:
    """La driza A enrollada hasta s d; de ahí sigue tensa, derecha por donde iba, hasta la mano, y de ella cuelga."""
    F, t = A(s)[0], A.tangente(s, 0.4)
    m = F + MANO_R * t
    m[0] = min(m[0], cara - MANO_X)
    v = _u(m - F)
    recto = P.curva(F, t, m, v, mano=2.5, n=60)
    dobla, fin, _ = P.arco(m, v, -Z, DOBLA, [-1.0, 0.0, 0.0])
    return punta.con_ocho(P.unir(P.prefijo(A.G, s), recto, dobla, np.linspace(fin, fin - 400.0 * Z, 400)), largo)


def con_su_cola(X, fin) -> np.ndarray:
    """La cuerda X de un cuadro del paso 6 con lo que ya salió por debajo de la diagonal cuando el paso termina (`fin`): la
    punta, que ya cuelga, pasa por donde pasó el chicote."""
    X, fin = np.asarray(X, float), np.asarray(fin, float)
    m = 3 * len(fin) // 4
    j = m + int(np.argmin(np.linalg.norm(fin[m:] - X[-1], axis=1))) + 12
    if j > len(fin) - 6:
        return X
    return P.unir(X[:-3], P.curva(X[-4], _u(X[-4] - X[-9]), fin[j], _u(fin[j + 4] - fin[j]), mano=2.0, n=40), fin[j:])


def entra_en(X, solido) -> float:
    """Lo que la cuerda X (en el marco de la ficha) entra en la barra de la cornamusa o en la cara del asta."""
    X = np.asarray(X, float)
    x = np.clip(X[:, 0], -solido.largo / 2 + solido.radio, solido.largo / 2 - solido.radio)
    barra = np.linalg.norm(X - np.column_stack([x, np.zeros(len(X)), np.full(len(X), solido.zc)]), axis=1)
    cara = np.where(np.abs(X[:, 1]) < 2.0, X[:, 2], np.inf)
    return max(0.0, float(solido.radio + 0.5 - barra.min()), float(0.5 - cara.min()))


def ralo(C, h: float) -> np.ndarray:
    """La curva C con nodos parejos, a h d o un poco menos."""
    return P.remuestrear(C, P.largo(C) / math.ceil(P.largo(C) / h))


def movidos(C, v) -> list:
    """Lo que se movió cada nodo de C en cada cuadro de `v` (`viento.al_viento`), por la parte de su largo."""
    w = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.linspace(0.0, 1.0, len(v.X[0]))
    return [np.column_stack([np.interp(w / w[-1], u, (x - v.X[0])[:, k]) for k in range(3)]) for x in v.X]


def al_viento(D, s0: float, n_fijo: int, punta: Punta, segundos: float) -> tuple:
    """La driza D (de los amarres a su punta) en el viento, con la vuelta quieta desde s0: los cuadros del firme y los de la
    punta, desde su nodo `n_fijo`, y las fallas y medidas del motor."""
    from .viento import al_viento as sopla
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]
    i = int(np.searchsorted(s, s0))
    firme, cola = D[:i + 1], D[n_fijo:]
    recta = P.unir(cola[:int(np.searchsorted(s[n_fijo:] - s[n_fijo], P.largo(cola) - punta.L_ocho)) + 1],
                   punta.pie - np.linspace(0.0, punta.L_ocho, 30)[:, None] * Z + (cola[-1] - punta.ocho[-1] - punta.pie))

    a = sopla(ralo(firme, H_VIENTO), campo(), segundos, tension=TENSION)
    b = sopla(ralo(recta, H_VIENTO), campo(), segundos, fijos=[0, 1])

    L = P.largo(cola)
    firmes = [firme + m for m in movidos(firme, a)]
    puntas = [punta.con_ocho(recta + m, L) for m in movidos(recta, b)]
    fallas = [f"viento, {n}: {x}" for n, v in (("firme", a), ("punta", b)) for x in v.fallas]
    return firmes, puntas, fallas, {"firme": a.medidas, "punta": b.medidas}


def armar(Xs: list, fases: dict, fallas: list, d: dict, bandera: dict, cornamusa: dict, solido, h: float,
          soplar=al_viento, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, del firme al chicote, con sus fases y fallas), las partes de la
    driza del lugar `d` (`lugares.partes_de_la_driza`), los datos de la bandera y de la cornamusa del lugar y la cornamusa
    de la ficha. Los nodos del nudo, cada h."""
    from ..lugares import _tramo
    M = P.matriz(np.asarray(cornamusa["R"], float), np.asarray(cornamusa["base"], float))
    cara = float(np.asarray(cornamusa["base"], float)[0])
    W = [P.en_el_mundo(M, x) for x in Xs]
    driza, punta = Driza(d), Punta(d["cuelga"], d["ocho"])
    K2, baja = driza.K2, np.asarray(d["baja"], float)
    i = int(np.argmin(np.linalg.norm(baja - K2, axis=1)))
    t2 = _u(baja[i] - baja[i - 1])
    # Lo de arriba, de la cola de la bandera a los amarres, y la medida de cada nodo desde la bandera.
    lado = junto_a_la_bandera(driza, d)
    sigue = P.unir(driza.sube, d["vuelta"], baja[:i + 1])

    def arriba(s: float) -> np.ndarray:
        L = lado - s * Z
        n = max(int(s / 2.0), 1) + 1
        return P.unir(L, np.linspace(L[-1], sigue[0], n), sigue)
    quieta = Camino(arriba(0.0))
    L_arriba, L_libre = float(quieta.w[-1]), driza.suelta
    L_nudo = P.largo(W[0])

    def firme(X) -> np.ndarray:
        return _tramo(K2, t2, X[0], _u(X[3] - X[0]), 0.0, 80)
    s0 = P.largo(firme(W[0]))                   # de los amarres a donde empieza el nudo
    sigue_de = L_libre - s0 - L_nudo            # lo que sigue del nudo, con el ocho

    n_x = len(W[0])
    q_x = L_arriba + s0 + np.linspace(0.0, L_nudo, n_x)
    n_l = int(math.ceil(P.largo(lado) / H_LADO)) + 1
    q_d = np.r_[np.linspace(0.0, P.largo(lado), n_l)[:-1],
                np.linspace(P.largo(lado), q_x[0], int(math.ceil((q_x[0] - P.largo(lado)) / H_DRIZA)) + 1)]
    q_p = np.linspace(q_x[-1], L_arriba + L_libre, int(math.ceil(sigue_de / h)) + 1)
    fijos = q_d < L_arriba
    quietos = quieta(q_d[fijos])

    X, D_, P_ = [], [], []

    def cuadro(D, s: float = 0.0, se_ve: float | None = None) -> None:
        """Un cuadro, con la driza D desde los amarres y la bandera s d más abajo; de la punta se ven `se_ve` d."""
        C = Camino(D)
        if s > 0.0:
            U = Camino(arriba(s))
            en = lambda q: np.where((q < U.w[-1])[:, None], U(q), C(q - U.w[-1]))       # noqa: E731
            X.append(en(q_x))
            D_.append(en(q_d))
            P_.append(en(q_p))
            return
        X.append(C(q_x - L_arriba))
        D_.append(np.vstack([quietos, C(q_d[~fijos] - L_arriba)]))
        Q = C(q_p - L_arriba)
        if se_ve is not None:
            Q[1:][q_p[1:] - q_p[0] > se_ve] = np.nan
        P_.append(Q)

    # Izar: la punta baja derecha por delante de la cornamusa y, al final, se arrima a ella.
    LIBRE = driza.por[P.largo(P.unir(driza.sube, d["vuelta"], baja[:i + 1])) <= np.r_[
        0.0, np.cumsum(np.linalg.norm(np.diff(driza.por, axis=0), axis=1))] + 1e-6]
    LIBRE = P.unir(K2[None], LIBRE)
    w_ = np.linspace(0.0, L_libre + 5.0, 1200)
    libre = Camino(LIBRE)(w_)
    cuelga = colgando(W[0], 1.0)
    junto = Camino(P.unir(firme(cuelga), cuelga, np.linspace(cuelga[-1], cuelga[-1] - 90.0 * Z, 100)))(w_)
    BAJA = driza.baja(bandera)
    n_i = _q(IZAR_S)
    # Al empezar, la punta ya se ve junto a la cornamusa; al bajar la bandera del todo, sube más, hasta la mano.
    desde = min(BAJA, L_libre - (float(K2[2]) - SE_VE))
    izado = [desde * (1.0 - float(P.suave(f / n_i))) for f in range(n_i + 1)]
    bajado = [BAJA * float(P.suave(f / _q(IZA))) for f in range(1, _q(IZA) + 1)]
    for f, s in enumerate(izado):
        u = float(P.suave((f / n_i - SE_ARRIMA) / (1.0 - SE_ARRIMA)))
        cuadro(punta.con_ocho((1 - u) * libre + u * junto, L_libre - s), s)
    out = {"izar": (0, n_i)}

    # Los pasos: la mano levanta la punta y ata; lo que sigue de ella va en la mano y cae al terminar.
    n_r = _q(RECOGE)
    for f in range(1, n_r + 1):
        x = colgando(W[0], 1.0 - float(P.suave(f / n_r)))
        a, b = RECOGIDA
        cuadro(P.unir(firme(x), x, punta.derecha(x[-1], sigue_de)),
               se_ve=sigue_de * (1.0 - float(P.suave((f / n_r - a) / (b - a)))))
    f0 = len(X) - 1
    n_atado, k6 = fases["apretar"][1], fases["paso 6"][1]
    vueltas = {}

    def atada(k: int) -> np.ndarray:
        """La driza desde los amarres en el cuadro k del atado, con toda su punta."""
        if k not in vueltas:
            x = con_su_cola(W[k], W[k6]) if k < k6 else W[k]
            G = P.unir(firme(x), x)
            vueltas[k] = P.unir(G, punta.de_la_vuelta(G[-1], _u(G[-1] - G[-5]), L_libre - P.largo(G)))
        return vueltas[k]
    for k in range(1, n_atado + 1):
        if k < k6 - CAE:
            cuadro(P.unir(firme(W[k]), W[k]), se_ve=0.0)
        elif k < k6:
            G = P.unir(firme(W[k]), W[k])
            cae = ((k - k6 + CAE) / CAE) ** 2
            cuadro(P.unir(G, punta.de_la_vuelta(G[-1], _u(G[-1] - G[-5]), L_libre - P.largo(G))), se_ve=sigue_de * cae)
        else:
            cuadro(atada(k))
    out["paso 1"] = (n_i, f0 + fases["paso 1"][1])
    out |= {f"paso {j}": (f0 + fases[f"paso {j}"][0], f0 + fases[f"paso {j}"][1]) for j in range(2, 7)}
    out["tirar"] = (f0 + k6, f0 + n_atado)

    # El viento: el firme vibra y la punta se mece; la vuelta, quieta.
    D = atada(n_atado)
    n_v = _q(VIENTO_S)
    G = P.unir(firme(W[n_atado]), W[n_atado])
    n_g = len(G) - 1
    s_firme = P.largo(firme(W[n_atado])) + 8.0        # hasta cerca del cuerno, donde el firme toca la cornamusa
    firmes, puntas, malas, med = soplar(D, s_firme, n_g, punta, VIENTO_S)
    n_f = len(firmes[0])

    def soplada(f: int) -> np.ndarray:
        f = min(f, len(firmes) - 1)
        return P.unir(firmes[f], D[n_f:n_g], puntas[f])
    for f in range(1, n_v + 1):
        cuadro(soplada(f))
    out["viento"] = (out["tirar"][1], len(X) - 1)

    # Soltar: el cote se afloja, su seno sale por el cuerno, y la mano desenvuelve la driza hasta el firme.
    def pareja(C) -> np.ndarray:
        return Camino(C)(w_[w_ <= L_libre])
    antes, D0 = pareja(soplada(n_v)), pareja(D)
    n_a = _q(AFLOJA)
    for f in range(1, n_a + 1):
        k = int(round(n_atado + (k6 - AFLOJA_HASTA - n_atado) * float(P.suave(f / n_a))))
        cuadro(pareja(atada(k)) + (1.0 - float(P.suave(f / 12))) * (antes - D0))
    flojo = P.remuestrear(atada(k6 - AFLOJA_HASTA), 0.1)
    n_c, n_s = _q(CORRE_S), _q(SUBE_S)
    for f in range(1, n_c + n_s + 1):
        sacado = saca_el_cote(flojo, s0, float(P.suave(f / n_c)), float(P.suave((f - n_c * 0.8) / (n_s + n_c * 0.2))))
        cuadro(punta.con_ocho(np.vstack([sacado, sacado[-1] - np.linspace(0.1, 12, 40)[:, None] * Z]), L_libre))
    A = Camino(flojo)
    fuera = pareja(P.prefijo(sacado, L_libre))
    n_m, n_d = _q(LISTA), _q(DESENVUELVE)
    a, b = (s0 + s for s in SUELTA)
    for f in range(1, n_d + 1):
        C = pareja(desenvuelta(A, a + (b - a) * float(P.suave(f / n_d)), cara, L_libre, punta))
        u = float(P.suave(f / n_m))
        cuadro(punta.con_ocho(entre(fuera, C, u, s0 + 62.0), L_libre) if u < 1.0 else C)
    out["soltar"] = (out["viento"][1], len(X) - 1)
    n_soltar = len(X) - 1

    # Bajar: la bandera baja y la punta sube, por delante de la cornamusa.
    en_mano = np.vstack([C, C[-1] - np.linspace(0.2, 40.0, len(w_) - len(C))[:, None] * Z])
    for f, s in enumerate(bajado, 1):
        u = float(P.suave(f / _q(SE_APARTA)))
        cuadro(punta.con_ocho((1 - u) * en_mano + u * libre, L_libre - s), s)
    out["bajar"] = (n_soltar, len(X) - 1)
    F = len(X)

    # La bandera y lo que la lleva; con el viento, gira con sus ojales.
    baja_de = np.r_[izado, np.zeros(n_soltar - n_i), bajado]
    gira = np.zeros(F)
    a, b = out["viento"]
    gira[a:b + 1] = vaiven(campo(), n_v + 1)[1]
    gira[b + 1:] = gira[b]
    eje = np.asarray(bandera["arriba"], float)
    movimientos = {}
    for nombre in SE_IZAN:
        N = np.repeat(np.eye(4)[None], F, axis=0)
        if nombre in GIRAN:
            c, s = np.cos(gira), np.sin(gira)
            N[:, 0, 0], N[:, 0, 1], N[:, 1, 0], N[:, 1, 1] = c, -s, s, c
            N[:, :3, 3] = eje - np.einsum("kij,j->ki", N[:, :3, :3], eje)
        N[:, 2, 3] -= baja_de
        movimientos[nombre] = N

    cuerdas = {"driza": {"desde": 0, "pos": np.asarray(D_, np.float32).astype(float) if F < 50 else D_},
               "punta": {"desde": 0, "pos": P_}}
    quiebres, peor = revisar(X, D_, P_, out)
    R = M[:3, :3]
    entra = [entra_en((np.vstack([X[k], P_[k][np.isfinite(P_[k]).all(1)]]) - M[:3, 3]) @ R, solido) for k in range(F)]
    mas_baja = float(bandera["abajo"][2]) - BAJA - float(bandera["largo"])
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado + 1,
               "bandera_baja": round(BAJA, 1), "bandera_lo_mas_bajo": round(mas_baja, 1),
               "punta_lo_mas_bajo": round(min(float(np.nanmin(q[:, 2])) for q in P_), 1), "viento": med,
               "entra": {n: (round(max(entra[a:b + 1]), 2), sum(x > ENTRA_MAX for x in entra[a:b + 1])) for n, (a, b) in out.items()},
               "quiebre": max((v for n, (v, _) in peor.items() if not n.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    return Escena33(X, out, list(fallas) + malas + quiebres + P.sin_tensar("driza", D_[n_i:n_soltar + 1], 0), medidas,
                    cuerdas=cuerdas, movimientos=movimientos)


def revisar(X: list, D: list, Q: list, fases: dict) -> tuple[list[str], dict]:
    """Los quiebres de la driza entera: en los pasos, los del atado del video van aparte."""
    a, b = fases["paso 2"][0], fases["paso 6"][1]
    fallas, peor = [], {}
    for desde, hasta, atado in ((0, a, 0), (a, b, b - a + 1), (b, len(X), 0)):
        cuerdas = {"driza": {"desde": 0, "pos": D[desde:hasta]}, "punta": {"desde": 0, "pos": Q[desde:hasta]}}
        f, p = P.quiebres(X[desde:hasta], cuerdas, hasta - desde, [("driza", False), ("X", False), ("punta", False)],
                          atado=atado)
        fallas += [f"{x} (contado desde el {desde})" for x in f]
        for n, (ang, k) in p.items():
            if ang > peor.get(n, (-1.0, 0))[0]:
                peor[n] = (ang, k + desde)
    return fallas, peor


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la vuelta de cornamusa con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from ..anfitrion import Cornamusa
    l = L.lugar("asta")
    p = next(q for nombre, slug, q in l.nudos if nombre == "driza")
    d = L.partes_de_la_driza("vuelta-de-cornamusa", p, l, aviso)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    return armar([np.asarray(x, float) for x in Xs], fases, fallas, d, l.objeto("bandera").datos,
                 l.objeto("cornamusa").datos, Cornamusa(spec.anfitrion), h, aviso=aviso)
