"""«En la práctica» de la vuelta de cornamusa: la driza de la bandera en la cornamusa del asta (`driza-en-la-cornamusa`).

En el asta (`lugares.asta`), con la bandera del lugar. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Izar:** la bandera sube con su driza, que corre por la roldana (`redondo.Driza`), y la punta baja por delante de la
   cornamusa hasta quedar junto a ella. La bandera empieza donde la mano todavía alcanza la otra punta: nunca toca el
   suelo (Gabriel, 21 dic).
2. **Los pasos,** en la cornamusa, con el firme quieto: lo sostiene tenso el peso de la bandera. La mano levanta la punta
   que cuelga (`RECOGE`) y ata con ella; lo que sigue de la punta, con su ocho, va recogido en la mano, y cae al final.
3. **Tirar:** la vuelta se cierra desde la punta; el firme no se corre, así que la bandera tampoco.
4. **Viento:** la bandera tira, el firme vibra y la punta se mece, con el motor. La vuelta no se corre.
5. **Soltar** (`suelta`): la punta afloja el cote, su seno sale por el cuerno (`saca_el_cote`), y la mano desenvuelve las
   diagonales y la vuelta, de la última a la primera, por fuera de los cuernos y en una curva abierta (`desenvuelve`).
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
SE_CURVA = 6.0          # d: lo que se reparte cada doblez de la punta mientras la mano la levanta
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
DESENVUELVE = 3.0       # s: de la diagonal de arriba al firme
SUELTA = (67.0, 8.0)    # d del nudo: donde la cuerda deja la cornamusa, al empezar a desenvolverla y al terminar
# Por dónde va la mano que la lleva, según hasta dónde quede enrollada (d del nudo), en el marco de la ficha: hacia abajo,
# hacia la derecha (vista desde la bandera) y desde la cara del asta. Donde la cuerda sale por detrás de un cuerno, va más allá
# de su punta, para sacarla por ahí.
MANO = {67: (-1, 6, 10), 65: (0, 5, 10.5), 63: (3, 2, 11), 61.5: (7, -3, 10.5), 60: (12, -6, 8), 58.5: (16, -4, 6), 57: (17, 0, 5),
        55: (16, 4, 6), 52: (11, 6, 8), 49: (8, 6, 9), 46: (6, 3, 9), 44: (7, -2, 9), 42: (6, -9, 8), 40: (1, -12, 7.5),
        37.5: (-8, -8, 6.5), 36: (-14, -4, 5.5), 34: (-15, 0, 5.5), 32.5: (-14, 4, 6), 30.5: (-9, 8, 7.5), 28: (-5, 9, 8),
        26.5: (-1, 10, 8), 25: (5, 10, 7.5), 24: (12, 7, 6.5), 22.5: (17, 1, 5), 20.5: (16, -3, 5.5), 18: (12, -7, 7), 14: (6, -8, 8),
        8: (0, -7, 8)}
# Y por dónde pasa la cuerda, junto a la punta de ese cuerno, y cuánto (0 a 1) la lleva ahí.
PUNTA = {60.5: (10.5, -2.5, 2, 0), 59: (10.5, -1, 0.8, 1), 58: (10.5, 0, 0.6, 1), 56: (10.5, 2, 1, 1), 53: (10.5, 3, 3, 0),
         39: (-10.5, -3, 2, 0), 36: (-10.5, -2, 0.8, 1), 34.5: (-10.5, 0, 0.8, 1), 33: (-10.5, 2, 0.8, 1), 30: (-10.5, 3, 2, 0),
         25: (10.5, 2.5, 1.5, 0), 23.8: (10.5, 1, 0.8, 1), 23: (10.5, 0, 0.6, 1), 21.5: (10.5, -2, 0.8, 1), 18.5: (10.5, -3, 2, 0)}
ABIERTA = 4.5           # d: lo abierto que dobla la cuerda entre la cornamusa y la mano
LLEVA = 6.0             # cuánto la lleva la mano hacia la punta del cuerno
SIN_TOCAR = 0.6         # d: del hierro al eje de la cuerda, que tiene 0,5 de radio
SE_ABRE = 9.0           # d: lo que el seno del cote, ya fuera del cuerno, se aparta del asta al abrirse
SIGUE_S = 0.1           # s: lo suave que la mano da la vuelta
REDONDEA = 1.4          # d: con lo que se redondea la driza al pasar de una forma a otra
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
    tramo gira en el plano de la cara del asta, desde el firme, sin dar la vuelta por el otro lado, y conserva su largo. En el
    camino, los dobleces de la ficha se abren (`SE_CURVA`): la cuerda va en una curva, no en esquinas."""
    from scipy.ndimage import gaussian_filter1d
    X = np.asarray(X, float)
    if w <= 0.0:
        return X
    v = np.diff(X, axis=0)
    L = np.linalg.norm(v, axis=1)
    fuera = (1.0 - w) * v[:, 0]
    a = (1.0 - w) * np.unwrap(np.arctan2(v[:, 1], -v[:, 2]))
    a += float(P.suave(2.0 * w)) * (gaussian_filter1d(a, SE_CURVA / L.mean(), mode="nearest") - a)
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
    w = P.suave(14 * u) * P.suave(4 * (1 - u)) * P.suave(q / 4.0)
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


def camino(claves: dict, s) -> np.ndarray:
    """Lo que dicen `MANO` o `PUNTA` cuando la cornamusa suelta la driza a s d del nudo."""
    from scipy.interpolate import PchipInterpolator
    k = sorted(claves)
    return PchipInterpolator(k, np.array([claves[q] for q in k], float))(np.clip(s, k[0], k[-1]))


def a_su_paso(n: int) -> np.ndarray:
    """Hasta dónde queda enrollada la driza (d del nudo, de `SUELTA`) en cada uno de los n cuadros: la mano va pareja por su
    camino, saliendo y llegando suave, y la cuerda se suelta con ella."""
    s = np.linspace(*SUELTA, 600)
    va = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(camino(MANO, s), axis=0), axis=1) + 0.5 * np.abs(np.diff(s)))]
    u = np.linspace(0.0, 1.0, n + 1)[1:]
    u = 0.5 * u + 0.5 * P.suave(u)
    return np.interp(u * va[-1], va, s)


def libre(p, t, m, pasa, solido, n: int = 60) -> np.ndarray:
    """La driza de donde la cornamusa la suelta (p, yendo hacia t) a la mano m, de la que cuelga (en el marco de la ficha):
    tensa y con su rigidez (`ABIERTA`), llevada hacia el punto `pasa` (con su parte, de 0 a 1), y sin entrar en la cornamusa."""
    D1, D2 = np.diff(np.eye(n), axis=0), np.diff(np.eye(n), 2, axis=0)
    h = 1.1 * float(np.linalg.norm(m - p)) / (n - 1)
    K = np.kron(D1.T @ D1 + (ABIERTA / h) ** 2 * D2.T @ D2, np.eye(3))
    va = np.zeros(3 * n)
    for j, q in ((0, p), (1, p + h * t), (n - 2, m - [h, 0.0, 0.0]), (n - 1, m)):
        K[range(3 * j, 3 * j + 3), range(3 * j, 3 * j + 3)] += 1e6
        va[3 * j:3 * j + 3] = 1e6 * np.asarray(q)
    peso = LLEVA * pasa[3] * np.exp(-0.5 * ((np.arange(n) - 0.45 * n) / 4.0) ** 2) / 10.0
    K[range(3 * n), range(3 * n)] += np.repeat(peso, 3)
    va += (peso[:, None] * pasa[:3]).ravel()
    x = np.linalg.solve(K, va).reshape(n, 3)
    toca = solido.radio + SIN_TOCAR
    for _ in range(12):
        N, w = K.copy(), va.copy()
        eje = np.column_stack([np.clip(x[:, 0], solido.radio - solido.largo / 2, solido.largo / 2 - solido.radio), np.zeros(n),
                               np.full(n, solido.zc)])
        d = np.linalg.norm(x - eje, axis=1)
        for j in np.flatnonzero(d < toca + 0.02)[1:]:
            u = (x[j] - eje[j]) / max(d[j], 1e-6)
            N[3 * j:3 * j + 3, 3 * j:3 * j + 3] += 1e3 * np.outer(u, u)
            w[3 * j:3 * j + 3] += 1e3 * (u @ eje[j] + toca) * u
        x = x + 0.5 * (np.linalg.solve(N, w).reshape(n, 3) - x)
    return x


def redondeada(C, a: float, b: float) -> np.ndarray:
    """La curva C (un nodo cada 0,1 d) con lo que dobla entre a y b d de su principio redondeado en `REDONDEA` d."""
    from scipy.ndimage import gaussian_filter1d
    s = 0.1 * np.arange(len(C))
    w = P.suave((s - a + 3.0) / 3.0) * P.suave((b + 3.0 - s) / 3.0)
    return C + w[:, None] * (gaussian_filter1d(C, REDONDEA / 0.1, axis=0, mode="nearest") - C)


def desenvuelve(A: Camino, va, s0: float, M, solido, largo: float, punta: Punta) -> list:
    """La driza en cada cuadro de desenvolverla: enrollada, como en A, hasta cada uno de `va` (d desde los amarres); de ahí a
    la mano, libre (`libre`), y de la mano cuelga."""
    from scipy.ndimage import gaussian_filter1d
    R, o = M[:3, :3], M[:3, 3]
    sale = [((A(s)[0] - o) @ R, A.tangente(s, 0.4) @ R) for s in va]
    manos, pasan = (gaussian_filter1d(camino(c, va - s0), SIGUE_S * P.FPS, axis=0, mode="nearest") for c in (MANO, PUNTA))
    out = []
    for s, (p, t), m, pasa in zip(va, sale, manos, pasan):
        x = libre(p, t, m, pasa, solido)
        va_a = P.en_el_mundo(M, x)
        C = P.remuestrear(P.unir(P.prefijo(A.G, s), va_a, np.linspace(va_a[-1], va_a[-1] - 400.0 * Z, 400)), 0.1)
        out.append(punta.con_ocho(redondeada(C, s, s + P.largo(va_a)), largo))
    return out


def suelta(atada, k6: int, n_atado: int, soplada, s0: float, M, solido, largo: float, punta: Punta) -> list:
    """Los cuadros de soltar la vuelta, cada uno con la driza de los amarres a su punta (`largo` d) en puntos parejos: el cote
    se afloja desde la última de `soplada`, su seno sale por el cuerno, y la mano desenvuelve la driza hasta el firme.
    `atada(k)` es la driza en el cuadro k del atado; s0, donde empieza el nudo; M, la matriz de la cornamusa, y `solido`, la de la
    ficha."""
    w = np.linspace(0.0, largo + 5.0, 1200)
    w = w[w <= largo]

    def pareja(C) -> np.ndarray:
        return Camino(C)(w)
    antes, D0, out = pareja(soplada), pareja(atada(n_atado)), []
    n_a = _q(AFLOJA)
    for f in range(1, n_a + 1):
        k = int(round(n_atado + (k6 - AFLOJA_HASTA - n_atado) * float(P.suave(f / n_a))))
        out.append(pareja(atada(k)) + (1.0 - float(P.suave(f / 12))) * (antes - D0))
    flojo = P.remuestrear(atada(k6 - AFLOJA_HASTA), 0.1)
    n_c, n_s = _q(CORRE_S), _q(SUBE_S)
    for f in range(1, n_c + n_s + 1):
        sacado = saca_el_cote(flojo, s0, float(P.suave(f / n_c)), float(P.suave((f - n_c * 0.8) / (n_s + n_c * 0.2))))
        out.append(punta.con_ocho(np.vstack([sacado, sacado[-1] - np.linspace(0.1, 12, 40)[:, None] * Z]), largo))
    A = Camino(flojo)
    fuera = pareja(P.prefijo(sacado, largo))
    n_m, n_d = _q(LISTA), _q(DESENVUELVE)
    va = s0 + a_su_paso(n_d)
    for f, C in enumerate(desenvuelve(A, va, s0, M, solido, largo, punta), 1):
        u = float(P.suave(f / n_m))
        out.append(punta.con_ocho(entre(fuera, pareja(C), u, s0 + 62.0), largo) if u < 1.0 else C)
    return [pareja(C) for C in out]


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

    # Soltar.
    for C in suelta(atada, k6, n_atado, soplada(n_v), s0, M, solido, L_libre, punta):
        cuadro(C)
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
