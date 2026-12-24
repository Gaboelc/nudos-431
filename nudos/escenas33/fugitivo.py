"""«En la práctica» del fugitivo: la cuerda de la lona que cubre la leña, a su poste (`lona-de-la-lena`).

La cuerda está amarrada en la esquina suelta de la lona, con media llave y dos cotes (`puntas.terminado`), y su otra punta
se ata al poste con el nudo de la lección. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** en el poste, con la cuerda a la lona floja: cuelga lo que le sobra, y se acorta mientras el nudo la toma.
2. **Apretar:** el firme tira y aprieta el seno del chicote. La mano suelta, y el chicote cae, con el motor.
3. **Viento:** una sola ráfaga, que solo crece. La lona se levanta y tira de su cuerda, que se endereza y queda quieta; el nudo
   aguanta. Tira con fuerza y no con un movimiento, así que lo que pasa lo decide el motor.
4. **Soltar:** con la lona tirando igual, una mano tira del chicote: el nudo se suelta entero y la lona se lleva su esquina.
5. **Caer:** la esquina cae contra la pila y la cuerda, a la tierra. Es otra fase porque se ve desde más lejos.

La pieza: la cuerda del atado en `X`, del chicote al firme, y en `cuerdas["linea"]` lo que sigue, hasta la esquina de la lona.
`datos["esquina"]` dice dónde está la esquina en cada cuadro desde el viento: la tela que se mueve va con ella.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "lona-de-la-lena"
CORTE = 12.0            # d: del poste, donde la cuerda del atado sigue en la que va a la lona
FLOJA = 4.0             # d: lo menos que cuelga la línea mientras se ata
COMBA = 1.5             # d: lo que cuelga al terminar de apretar
AMARRA_R = 0.5          # d: el radio del poste de la ficha en la esquina de la lona, que la cuerda atraviesa por un hueco
AMARRA_FIRME = 9.0      # d: del hueco a donde la cuerda ya salió del último cote
AMARRA_CHICOTE = 3.0    # d: lo que sobra después de los cotes
CAE_DESDE, CAE_ANCHO, CAE_PESO = 12.0, 14.0, 0.5        # lo lejano del nudo cuelga a medias, como en la anilla
REDONDEA, DESDE = 2.5, (6.0, 10.0)      # d: el codo del chicote en la mesa de la ficha se abre en esto, lejos del poste
RECTA = (0.6, 0.9)      # lo que mide la punta de extremo a extremo, sobre su largo: desde aquí cuelga, y desde aquí cuelga entera
CUELGA_S = 1.5          # s: después de apretar, lo que tarda el chicote en caer
VIENTO_S = 9.5          # s: el viento, hasta que la mano tira del chicote
TIRA = 15.0             # N: con lo que tira la lona en lo más fuerte del viento, kilo y medio
SOSTIENE = 400.0        # N: antes del viento la esquina no se mueve
SIGUE = 5.0             # d/s: lo más rápido que la lona se lleva la esquina en el viento
SE_LA_LLEVA = 45.0      # d/s: y cuando el nudo ya la soltó
FRENA = 12.0            # d: en esto se detiene, al caer contra la pila
APUNTA, EMPAREJA = 1.5, 4.0     # d y cuadros: la amarra apunta a donde va la cuerda en este largo, sin su temblor
BISAGRA = 0.05          # s: y en el motor, lo que tarda en seguirla
QUIETOS = 4             # nodos que toma cada mano
TIRON = 14.0            # d/s: la mano que tira del chicote
TIRON_FUERZA = 60.0     # N
TIRON_BAJA = 1.0        # lo que el tirón va hacia abajo por cada d hacia la lona
ANTES, ARRANCA = 0.3, 0.5       # s: lo que espera la mano, y lo que tarda en llegar a su velocidad
SUELTA_S = 0.15         # s: el nudo ya no abraza el poste, y la mano suelta el chicote
MAXIMO = 8.0            # s: lo más que dura el tirón
CAE_S = 2.5             # s: lo que se ve caer la cuerda
AIRE = 3e-6             # N·s/d por nodo: el aire de la cuerda que cae (`anilla.AIRE`)
NODOS = 600
Z = np.array([0.0, 0.0, 1.0])


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


@dataclass(frozen=True)
class Palo:
    """El poste parado para el motor, desde la tierra."""
    en: tuple
    r: float
    alto: float

    def mallas_motor(self, adentro: float) -> list:
        from ..fisica.contacto import cilindro
        return [cilindro((*self.en, self.alto / 2), (0, 0, 1), self.r - adentro, self.alto)]


def campo():
    """El viento con que se movió la lona que Gabriel aprobó (23 dic): una brisa de 0,6 m/s hacia el poste, que llega a 1,1 en
    las ráfagas. Con más, el pasto y los árboles tendrían que moverse."""
    from ..fisica.viento import Campo, Racha
    return Campo(np.array([0.45, 0.9, 0.0]), media=0.6, desde=0.0, subir=1.5,
                 rachas=(Racha(3.0, 3.0, 0.5, 0.0, 4.0), Racha(7.5, 3.0, 0.5, 0.0, 4.0)))


def en_el_poste(o: dict, alto: float, meta, zc: float) -> tuple[np.ndarray, np.ndarray]:
    """La matriz que lleva la ficha al poste `o` (sus datos), con el nudo a la altura `alto` y su firme hacia `meta`, y hacia
    dónde sale el firme."""
    from .puntas import hacia
    d = hacia(o["en"], o["r"], meta)
    R = np.column_stack([Z, -d, np.cross(Z, -d)])
    return P.matriz(R, np.array([*o["en"], alto]) - zc * R[:, 2]), d


def redondo(W, F) -> np.ndarray:
    """La cuerda W (del chicote al firme) con la parte lejos de F sin el codo que hace en la mesa de la ficha, que en el aire
    se veía tieso. Gira la dirección de cada tramo, así que la cuerda no cambia de largo."""
    from scipy.ndimage import gaussian_filter1d
    r = np.linalg.norm(W - F, axis=1)
    s = np.minimum.accumulate(P.suave((r - DESDE[0]) / (DESDE[1] - DESDE[0])))
    if len(W) < 3 or not s.any():
        return W
    d = np.diff(W, axis=0)
    L = np.linalg.norm(d, axis=1)[:, None]
    u = d / L
    v = gaussian_filter1d(u, REDONDEA / float(L.mean()), axis=0, mode="nearest")
    v = u + s[:-1, None] * (v - u)
    d = L * v / np.linalg.norm(v, axis=1)[:, None]
    return np.vstack([W[-1] - np.cumsum(d[::-1], axis=0)[::-1], W[-1]])


def colgado(W, F) -> np.ndarray:
    """La cuerda W (del chicote al firme) mientras se ata en F: su punta, lejos del nudo, cuelga a medias como en la anilla
    (`anilla.colgado`), pero solo lo que va estirada: cuando la mano la dobla, ya la lleva ella, y al caer se plegaba en seco."""
    W = np.asarray(W, float)
    cerca = np.linalg.norm(W - F, axis=1) < CAE_DESDE
    n = int(np.argmax(cerca)) if cerca.any() else len(W)
    if n < 2:
        return redondo(W, F)
    recta = float(np.linalg.norm(W[n - 1] - W[0])) / P.largo(W[:n])
    peso = float(P.suave((recta - RECTA[0]) / (RECTA[1] - RECTA[0])))
    return P.caer(np.vstack([redondo(W, F), F]), F, desde=CAE_DESDE, ancho=CAE_ANCHO, peso=CAE_PESO * peso)[:-1]


def amarra(T, d, normal) -> np.ndarray:
    """La media llave y dos cotes en la esquina T de la lona, con la tela de normal `normal` y el firme hacia d: del firme al
    chicote. La cuerda entra por un hueco a 1 d de la esquina y sale por la orilla."""
    from .puntas import LLAVE, _desde, _por_su_linea, terminado
    X, zc = terminado(LLAVE, AMARRA_R)
    X = _desde(_por_su_linea(X, -AMARRA_FIRME), -AMARRA_FIRME)
    X = np.vstack([X, X[-1] + np.linspace(0.0, AMARRA_CHICOTE, 16)[1:, None] * P.salida(X, len(X) - 1, +1)])
    d = _u(d)
    a = _u(np.cross(d, normal))
    copias = [(X - [0.0, 0.0, zc]) @ np.column_stack([q, -d, np.cross(q, -d)]).T + np.asarray(T, float) for q in (a, -a)]
    return min(copias, key=lambda Y: float(Y[-1, 2]))           # la del chicote hacia abajo


def linea(corte, sale, T, llega, sobra: float) -> np.ndarray:
    """La cuerda que va del nudo a la lona, de `corte` a T, en una sola curva que cuelga lo que dan `sobra` d de más."""
    D = float(np.linalg.norm(np.asarray(T, float) - corte))
    return P.curva(corte, sale, T, llega, comba=math.sqrt(3.0 / 8.0 * max(sobra, 0.0) * D), n=NODOS)


def con_su_linea(Xs: list, eje, d, T, llega, h: float, fases: dict) -> tuple[list, list]:
    """Las cuerdas del atado `Xs` (en el mundo, del chicote al firme, que sale hacia d) y la línea de cada una hasta T, a donde
    llega con la dirección `llega`. Lo que el atado tiene más allá de `CORTE` va en la curva de la línea, que cuelga lo que le sobra."""
    o = np.array([*np.asarray(eje, float), 0.0])
    cortes = []
    for X in Xs:
        lejos = (X - o) @ d > CORTE
        i = len(X) - int(np.argmin(lejos[::-1]))          # el primero de los nodos del firme que ya van más allá
        f = (CORTE - (X[i - 1] - o) @ d) / ((X[i] - X[i - 1]) @ d)
        cortes.append((i, X[i - 1] + f * (X[i] - X[i - 1])))
    largo = np.array([np.linalg.norm(X[i] - c) + (len(X) - 1 - i) * h for X, (i, c) in zip(Xs, cortes)])
    i0, i1 = fases["apretar"]
    D = np.array([np.linalg.norm(np.asarray(T, float) - c) for _, c in cortes])
    g = P.suave((np.arange(len(Xs)) - i0) / (i1 - i0))
    base = (1.0 - g) * FLOJA + g * COMBA
    # Suave donde deja de sobrar cuerda: la mano la va tomando.
    de_mas = largo - largo[-1]
    sobra = 8.0 / 3.0 * base ** 2 / D + (1.0 - g) * 0.5 * (de_mas + np.sqrt(de_mas ** 2 + 1.0))
    out, lineas = [], []
    for X, (i, c), s in zip(Xs, cortes, sobra):
        C = linea(c, _u(X[i] - X[i - 1]), T, llega, s)
        t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        en = np.linalg.norm(X[i] - c) + h * np.arange(len(X) - i)
        Y = X.copy()
        Y[i:] = np.column_stack([np.interp(en, t, C[:, k]) for k in range(3)])
        q = np.r_[en[-1], t[t > en[-1] + 0.02]]
        out.append(Y)
        lineas.append(np.column_stack([np.interp(q, t, C[:, k]) for k in range(3)]))
    return out, lineas


def tira_la_lona(T, D: float, segundos: float) -> np.ndarray:
    """Con cuánto tira la lona de su cuerda en cada cuadro del viento (N): de lo que la tiene colgando `COMBA` d a `TIRA`, con
    la fuerza del viento que ya llegó a la esquina T. Solo crece: con tirones que van y vienen, el nudo se afloja."""
    from ..fisica.materiales import CUERDA_8MM
    c = campo()
    v = np.array([np.linalg.norm(c.velocidad(np.asarray(T, float)[None], k / P.FPS)) for k in range(int(round(segundos * P.FPS)) + 1)])
    m = np.maximum.accumulate(v ** 2)
    n = 2 * int(0.25 * P.FPS) + 1                              # sin los picos de la turbulencia
    m = np.convolve(np.pad(m, n // 2, mode="edge"), np.ones(n) / n, mode="valid")
    m = (m - m[0]) / (m[-1] - m[0])
    T0 = CUERDA_8MM.peso_por_d * D * D / (8.0 * COMBA)
    return T0 + (TIRA - T0) * m


def giro(d, hasta) -> np.ndarray:
    """La matriz que gira la dirección d hasta `hasta`, por el camino más corto."""
    d, hasta = _u(d), _u(hasta)
    eje = np.cross(d, hasta)
    s = float(np.linalg.norm(eje))
    a = math.atan2(s, float(d @ hasta))
    k = eje / max(s, 1e-12)
    K = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    return np.eye(3) + math.sin(a) * K + (1.0 - math.cos(a)) * K @ K


def sale_de_la_lona(x, h: float) -> np.ndarray:
    """Hacia dónde va la cuerda x (del chicote a la lona) desde su punta de la lona."""
    x = np.asarray(x, float)
    return _u(x[-1 - max(1, round(APUNTA / h))] - x[-1])


def como_tira(xs, h: float) -> np.ndarray:
    """La matriz que gira la amarra de la lona en cada cuadro de `xs`: apunta siempre a donde va su cuerda. Girada por lo que
    avanza la esquina, la junta se quebraba 54° con la cuerda todavía tirante."""
    from scipy.ndimage import gaussian_filter1d
    t = gaussian_filter1d(np.array([sale_de_la_lona(x, h) for x in xs]), EMPAREJA, axis=0, mode="nearest")
    return np.array([giro(t[0], q) for q in t])


class Tirada:
    """La cuerda entera, del chicote a la amarra de la lona, en el motor, con la tierra y el poste. La toman la lona, que se
    lleva su punta hacia `cae` con una fuerza máxima, y a veces una mano en el chicote. Los cuadros quedan en `out`."""

    def __init__(self, W, palo: Palo, d, cae, estado: dict | None = None):
        from ..fisica.atar import Cuadros, _mesa_y_anfitrion
        from ..fisica.contacto import rigidez_barrera
        from ..fisica.varilla import Varilla
        self.x = np.array(W, float)
        self.v = np.zeros_like(self.x)
        self.palo, self.d = palo, _u(d)                        # d: del poste a la lona
        self.largos = np.linalg.norm(np.diff(self.x, axis=0), axis=1)
        self.malla = _mesa_y_anfitrion(self.x, palo)
        self.kappa = rigidez_barrera(max(1.0, TIRON_FUERZA * float(self.largos.mean())))
        self.memoria = Varilla.curvatura_de(self.x)
        self.nodos = np.arange(len(self.x) - QUIETOS, len(self.x))
        self.H = self.x[self.nodos].mean(axis=0)
        self.off = self.x[self.nodos] - self.H
        va = np.asarray(cae, float) - self.H
        self.recorre, self.va = float(np.linalg.norm(va)), _u(va)
        self.lleva = 0.0                                       # d: lo que ya avanzó la meta de la esquina
        self.salia = self.sale = sale_de_la_lona(self.x, float(self.largos.mean()))     # hacia dónde va, al empezar y ahora
        self.out = Cuadros(X=[self.x.copy()])
        if estado:
            self.__dict__.update(estado)

    def _giro(self) -> np.ndarray:
        """La amarra es una bisagra: gira a donde va la cuerda, y no la dobla."""
        return giro(self.salia, self.sale)

    def abraza(self) -> bool:
        """Si la cuerda todavía pasa por detrás del poste, cerca del nudo."""
        D = self.x[:, :2] - self.palo.en
        cerca = np.hypot(*D.T) < self.palo.r + 3.0
        return bool(np.any(cerca & (D @ self.d[:2] < 0.0) & (self.x[:, 2] > 3.0)))

    def sigue(self, segundos: float, fuerza, rapida: float, chicote=None, visc: float | None = None, hasta=None) -> int:
        """`segundos` más: la lona tira con `fuerza(t)` N y se lleva la esquina a `rapida` d/s como mucho; con `chicote`, una
        mano tira de la otra punta hacia ahí. Termina antes si `hasta()` se cumple. Da cuántos cuadros fueron."""
        from ..fisica.asentar import material_de
        from ..fisica.atar import ENDEREZAR, FPS, RAYLEIGH, RESORTE_MANO, SUBPASOS, _subpaso
        from ..fisica.usar import ADELANTE, TOL_USO, VISC_USO, _ConManos, _suave5
        from ..fisica.varilla import Varilla
        visc = VISC_USO if visc is None else visc
        dt, decae = 1.0 / (FPS * SUBPASOS), math.exp(-1.0 / (FPS * ENDEREZAR))
        mano = np.arange(QUIETOS)
        Hc = self.x[mano].mean(axis=0)
        offc = self.x[mano] - Hc
        dc = None if chicote is None else _u(chicote)
        for i in range(1, int(round(segundos * FPS)) + 1):
            k = len(self.out.X)
            self.memoria = self.memoria * decae
            var = Varilla(self.largos, material_de(1.0), curvatura=self.memoria)
            F = float(fuerza(i / FPS))

            def armar(metas, var=var, F=F):
                hs = [(self.nodos, metas[self.nodos], self.va, RESORTE_MANO, F / (RESORTE_MANO * QUIETOS))]
                if dc is not None:
                    hs.append((mano, metas[mano], dc, RESORTE_MANO, TIRON_FUERZA / (RESORTE_MANO * QUIETOS)))
                return _ConManos([var], self.malla, hs, fijos=(), kappa=self.kappa, roce=True, tol_fuerza=TOL_USO)

            for j in range(1, SUBPASOS + 1):
                t = (i - 1 + j / SUBPASOS) / FPS
                m0, m1 = self.x.copy(), self.x.copy()
                m0[self.nodos] = self.H + self.off @ self._giro().T
                C = self.x[self.nodos].mean(axis=0)
                # Frena al final como la mano de `usar`, y si la cuerda no la sigue, tira con su fuerza y nada más.
                paso = rapida * math.sqrt(min(1.0, max(self.recorre - self.lleva, 0.0) / FRENA)) * dt
                adelante = float((self.H + paso * self.va - C) @ self.va)
                paso = min(max(paso - max(adelante - ADELANTE, 0.0), 0.0), self.recorre - self.lleva)
                self.lleva += paso
                self.H = self.H + paso * self.va
                va = sale_de_la_lona(self.x, float(self.largos.mean()))
                self.sale = _u(self.sale + min(1.0, dt / BISAGRA) * (va - self.sale))
                m1[self.nodos] = self.H + self.off @ self._giro().T
                if dc is not None:
                    m0[mano] = Hc + offc
                    v = TIRON * _suave5((t - ANTES) / ARRANCA)
                    Hn = Hc + v * dt * dc
                    adelante = float((Hn - self.x[mano].mean(axis=0)) @ dc)
                    Hc = Hn - max(adelante - ADELANTE, 0.0) * dc
                    m1[mano] = Hc + offc
                self.x, self.v = _subpaso(armar, m0, m1, self.malla, self.x, self.x.copy(), self.v, dt, self.out, k,
                                          ultimo=j == SUBPASOS, visc=visc, rayleigh=RAYLEIGH)
            self.out.X.append(self.x.copy())
            if hasta is not None and hasta():
                return i
        return int(round(segundos * FPS))


def tirar(W, palo: Palo, d, cae, T, aviso=print) -> dict:
    """Lo que hace la cuerda desde que la mano suelta el nudo apretado hasta que la cuerda queda en la tierra: cae el chicote,
    sopla, la mano tira del chicote y todo se suelta. Da los cuadros, dónde termina cada parte, las fallas y las
    medidas."""
    from ..cruces import encontrar_cruces
    from ..fisica.atar import comprobar
    q = Tirada(W, palo, d, cae)
    h = float(q.largos.mean())
    n = {"cuelga": q.sigue(CUELGA_S, lambda t: SOSTIENE, 0.0)}
    aviso(f"  el chicote cayó: newton {q.out.newton}", flush=True)
    D = float(np.linalg.norm(W[-1] - np.array([*palo.en, W[-1][2]])))
    F = tira_la_lona(T, D, VIENTO_S)
    n["viento"] = q.sigue(VIENTO_S, lambda t: F[min(int(round(t * P.FPS)), len(F) - 1)], SIGUE)
    en_el_viento = q.lleva
    aviso(f"  el viento: la esquina va {q.lleva:.2f} d, newton {q.out.newton}", flush=True)
    antes = len(encontrar_cruces(q.x, h))
    libre = [0]

    def suelto():
        libre[0] = 0 if q.abraza() else libre[0] + 1
        return libre[0] >= round(SUELTA_S * P.FPS)
    n["tirón"] = q.sigue(MAXIMO, lambda t: TIRA, SE_LA_LLEVA, d * [1.0, 1.0, 0.0] - TIRON_BAJA * Z, hasta=suelto)
    se_solto = libre[0] >= round(SUELTA_S * P.FPS)
    aviso(f"  el tirón: {'suelto' if se_solto else 'no se suelta'} en {n['tirón'] / P.FPS:.1f} s, newton {q.out.newton}", flush=True)
    n["cae"] = q.sigue(CAE_S, lambda t: TIRA, SE_LA_LLEVA, visc=AIRE)
    fallas = comprobar(q.out.X, palo, medio=q.out.medio)
    if not se_solto:
        fallas.append(f"el nudo no se suelta: en {MAXIMO:.0f} s de tirón la cuerda sigue detrás del poste")
    largos = np.array([np.linalg.norm(np.diff(x, axis=0), axis=1).sum() for x in q.out.X]) / q.largos.sum()
    if largos.min() < 0.995 or largos.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} del de partida")
    med = {"cuadros": n, "tira_n": [round(float(F[0]), 1), round(float(F[-1]), 1)], "esquina_en_el_viento": round(en_el_viento, 2),
           "esquina": [round(q.lleva, 1), round(q.recorre, 1)], "cruces": [antes, len(encontrar_cruces(q.x, h))],
           "largo": [round(float(largos.min()), 4), round(float(largos.max()), 4)], "newton": q.out.newton}
    return {"X": q.out.X, "partes": n, "fallas": fallas, "medidas": med}


def armar(Xs: list, fases: dict, fallas: list, palo: Palo, d, T, normal, cae, h: float, motor=tirar, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el mundo, del chicote al firme), sus fases y fallas, el poste, hacia dónde
    sale el firme (d), la esquina T de la lona con su normal y a dónde cae cuando la sueltan. Los nodos, cada h."""
    T = np.asarray(T, float)
    hacia = _u(np.array([*palo.en, 0.0]) + CORTE * d + [0.0, 0.0, Xs[-1][-1][2]] - T)
    A = amarra(T, hacia, normal)
    Xs, lineas = con_su_linea(Xs, palo.en, d, A[0], -hacia, h, fases)
    nudo = len(Xs[-1])
    W = np.vstack([Xs[-1], P.remuestrear(lineas[-1], h)[1:]])
    m = motor(W, palo, -hacia, cae + (A[0] - T), T, aviso=aviso)
    X, k0 = list(Xs), len(Xs) - 1
    lineas = [P.unir(q, A) for q in lineas]
    esquina = []
    for x, R in zip(m["X"], como_tira(m["X"], h)):
        punta = np.asarray(x[-1], float)
        K = (A - A[0]) @ R.T + punta
        esquina.append((T - A[0]) @ R.T + punta)
        if len(esquina) > 1:
            X.append(np.asarray(x, float)[:nudo])
            lineas.append(P.unir(np.asarray(x, float)[nudo - 1:], K))
    p = np.cumsum([0, *m["partes"].values()]) + k0
    fases["apretar"] = (fases["apretar"][0], int(p[1]))
    fases["viento"] = (int(p[1]), int(p[2]))
    fases["soltar"] = (int(p[2]), int(p[3]))
    fases["caer la cuerda"] = (int(p[3]), int(p[4]))
    pos = np.full((len(X), max(len(q) for q in lineas), 3), np.nan)
    for k, q in enumerate(lineas):
        pos[k, :len(q)] = q
    cuerdas = {"linea": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, len(X), [("X", False), ("linea", False)], atado=fases["apretar"][0])
    E = np.asarray(esquina)[int(p[1]) - k0:]
    E = E + (T - E[0])                                         # la tela empieza en la forma aprobada
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), **m["medidas"],
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0), "quiebres": peor}
    return Escena33(X, fases, list(fallas) + con_quiebre + m["fallas"], medidas, cuerdas=cuerdas,
                    datos={"centro": [*palo.en, float(np.asarray(Xs[k0])[:, 2].max())],
                           "esquina": {"desde": int(p[1]), "pos": np.round(E, 4).tolist()}})


def cae_la_esquina(pila: dict, T, z: float = 38.0) -> np.ndarray:
    """A dónde va la esquina T de la lona cuando nadie la sostiene: cuelga del canto de la pila, junto a su esquina."""
    L_, A_, _ = pila["medidas"]
    cx, cy = pila["centro"]
    T = np.asarray(T, float)
    e = np.array([cx + math.copysign(L_ / 2, T[0] - cx), cy + math.copysign(A_ / 2, T[1] - cy), 0.0])
    fuera = _u((T - e) * [1.0, 1.0, 0.0])
    return e + 9.0 * fuera + z * Z


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del fugitivo con los tramos de su atado, en el poste de la leña."""
    from .. import lugares as L
    from ..anfitrion import Poste
    l = L.lugar("lena")
    p = next(q for _, slug, q in l.nudos if slug == "fugitivo")
    o, lona = l.objeto(p["poste"]).datos, l.objeto("lona-pila").datos
    T = np.asarray(p["esquina"], float)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    M, d = en_el_poste(o, float(p["alto"]), T, float(Poste(spec.anfitrion).zc))
    F = np.array([*o["en"], float(p["alto"])])
    mundo = []
    for X in Xs:
        mundo.append(colgado(P.en_el_mundo(M, np.asarray(X, float))[::-1], F))        # en la ficha, el firme va primero
    V = np.asarray(L.lona_sobre_la_pila(lona["pila"], lona["esquina"])["V"], float)
    ny = 31
    normal = _u(np.cross(V[-1] - V[-1 - ny], V[-1] - V[-2]))
    palo = Palo(tuple(o["en"]), float(o["r"]), float(o["alto"]))
    return armar(mundo, fases, fallas, palo, d, T, normal, cae_la_esquina(lona["pila"], T), h, aviso=aviso)
