"""«En la práctica» del arnés de hombre: tres gazas a lo largo de la cuerda de un tronco, que lo arrastran.

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 5** de la primera gaza, en la tierra. La cuerda sigue por los dos lados: el firme de la derecha va hasta el
   tronco, y el otro, con el que se trabaja, pasa por encima de la vuelta con lo que le sigue, que va hacia las otras dos
   gazas. En el paso 5 la gaza sale hasta afuera del cuadro: es para tirar con el hombro.
2. **Apretar,** con el porqué: la gaza tira hacia su costado, sin cambiar de tamaño, y la vuelta se cierra sobre sus patas.
3. **Arrastrar** (después de un corte): las tres gazas tiran a la vez, la cuerda se tensa del tronco a la tercera y el tronco
   avanza. Al final siguen tirando.

La cuerda abraza el tronco con una vuelta de braza, que es la que sirve para arrastrarlo: la apretada de su ficha, abierta del
radio de su poste al del tronco. El arrastre va calculado: cada arnés va entero, con su gaza, y entre uno y otro la cuerda
conserva su largo.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from . import tronco as T
from .pieza import Escena33

ESCENA = "tronco-entre-varios"
TRONCO = "tronco-15"
Z = T.Z
H = 0.25                # d: entre nodo y nodo
SALE = 5.0              # d: del medio del nudo a donde sale cada firme (`lugares.NUDO_R`)
GAZA, SACADA = -4.5, 3.0        # d: la x de la ficha desde donde la gaza se alarga, y en cuánto se reparte
SACA = 58.0             # d: lo que sale de más la gaza que se ata: queda afuera de las tomas de cerca
TIRA = 176.0            # d: y las tres, al arrastrar: afuera también de la toma de medio plano
SUBE = math.radians(10) # lo que sube la gaza hacia quien tira
SACA_S = 2.8            # s: lo que tarda en salir
SACA_DESDE = 1.2        # s: antes del final del paso 5 del atado
DESPACIO = 1.6          # veces lo que tarda el apretado del atado
SIN_PUNTA = 13          # nodos de cada punta del atado que no se usan: la mano los lleva doblados
HOLGURA = 7.0           # d: lo que sobra de cuerda del tronco al primer nudo cuando el firme está más afuera
SIGUE = (133.0, -376.0) # donde la cuerda del otro lado llega a su línea, camino a las otras dos gazas
ALZA, ASA = 16.0, 6.0   # d: lo que la mano alza la cuerda para pasarla por encima de la vuelta, y qué tan derecha la lleva
ABRAZA = 20.0           # d: de la testa al principio de la vuelta de braza
CHICOTE = 10.0          # d: el chicote de la vuelta de braza, desde ella
VUELVE, BAJON = 1.2, 0.5    # s y seno: lo que la punta baja de golpe y vuelve en menos de eso no lo sigue la cuerda del otro lado
DOBLA = 5.0             # d: el radio con que dobla la cuerda entre un arnés y otro
PASA = 1.5              # d: lo que sigue derecha la cuerda al pasar el canto de la testa
TENSO_ALTO = 7.0        # d: el alto del nudo tenso sobre la tierra
CORRE = 5.0             # d: lo que sobra entre un arnés y otro antes de tensar
CEDE = (8.0, 26.0, 54.0)        # d: lo que cada arnés se va hacia el costado de donde tiran las gazas, ya tensos
AVANZA = 75.0           # d: lo que avanza el tronco (60 cm)
COLA = 40.0             # d: el otro firme de la última gaza


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def sacada(X, D: float, sube: float) -> np.ndarray:
    """El arnés X de la ficha con la gaza `D` d más larga y subiendo `sube` (radianes) hacia su punta, que no cambia de forma."""
    X = np.asarray(X, float)
    if D <= 0:
        return X
    # Donde la gaza se alarga, con muchos puntos: si no, la curva de la subida saldría en pocas rectas.
    n = np.arange(len(X))
    cerca = np.abs(X[:-1, 0] - GAZA + SACADA / 2) < SACADA
    fino = np.unique(np.concatenate([n, *(i + np.arange(32) / 32.0 for i in np.flatnonzero(cerca))]))
    Y = np.column_stack([np.interp(fino, n, X[:, j]) for j in range(3)])
    x = Y[:, 0].copy()
    Y[:, 0] -= D * math.cos(sube) * P.suave((GAZA - x) / SACADA)
    lejos = np.maximum(GAZA - Y[:, 0], 0.0)
    Y[:, 2] += math.tan(sube) * (lejos - 5.0 * (1.0 - np.exp(-lejos / 5.0)))
    return Y


def cabo(braza, d: dict) -> np.ndarray:
    """La vuelta de braza `braza` (apretada, en su ficha) alrededor del tronco `d`: de su chicote a donde el firme pasa la testa
    `a`, por arriba. Cada punto conserva su ángulo y lo que está afuera de la madera: nada se acerca."""
    from ..anfitrion import Poste
    from ..spec import cargar
    X, r = braza
    poste = Poste(cargar("vuelta-de-braza").anfitrion)
    y, z = X[:, 1], X[:, 2] - poste.zc
    lomo = T.Lomo(d, (0.0, 0.0), (1.0, 0.0, 0.0))
    s = ABRAZA - X[:, 0]
    C, R = lomo.eje(s)
    ro, a = np.maximum(np.hypot(y, z) - r, 0.48) + R, np.arctan2(y, z)      # el motor la hunde hasta 0,05 d en la madera
    W = C + (ro * np.sin(a))[:, None] * lomo.u + (ro * np.cos(a))[:, None] * lomo.n
    W = W[(s > 0.0) & (s < ABRAZA + CHICOTE)]
    W = np.vstack([W, W[-1] + np.linspace(0.5, PASA, 3)[:, None] * [0.0, -1.0, 0.0]])
    W = T.parejos(W, int(P.largo(W) / H) + 1)
    # Sobre un tronco más grueso, donde la cuerda se tuerce sobre sí misma dobla más: se reparte entre los nodos de al lado.
    for _ in range(2):
        W[1:-1] = 0.25 * W[:-2] + 0.5 * W[1:-1] + 0.25 * W[2:]
    return W


def suelta(p, tp, q, tq, largo: float, lado) -> np.ndarray:
    """La cuerda floja de p a q con su largo: baja a la tierra y sobra hacia `lado`."""
    return T.pata(p, tp, q, tq, largo=largo, comba=np.asarray(lado, float) - Z, radio=DOBLA, apoya=4.0, n=400)


def sin_bajones(t) -> np.ndarray:
    """Hacia dónde lleva la mano la cuerda en cada cuadro, `t`, sin los ratos en que la punta baja más de BAJON y vuelve en menos
    de VUELVE s: la cuerda que sigue los agrandaba, y a cuatro veces la velocidad daba un tirón (la previa, 26 dic)."""
    from scipy.ndimage import grey_closing
    t = np.array(t, float)
    n = 2 * (_q(VUELVE) // 2) + 1
    z = grey_closing(np.pad(t[:, 2], n, mode="edge"), n)[n:-n]
    baja = np.flatnonzero(z - t[:, 2] > 1e-9)
    for r in np.split(baja, np.flatnonzero(np.diff(baja) > 1) + 1):
        if len(r) and (z - t[:, 2])[r].max() > BAJON:
            t[r, :2] *= (np.sqrt(1.0 - z[r] ** 2) / np.maximum(np.hypot(*t[r, :2].T), 1e-9))[:, None]
            t[r, 2] = z[r]
    return t


def del_otro_lado(p, t, sigue=None) -> np.ndarray:
    """La cuerda que sigue de donde la lleva la mano (en p, hacia t) hasta su línea, camino a las otras dos gazas. Si la mano
    va en contra, la cuerda pasa alzada por encima: así la vuelta queda hecha en medio de la cuerda. `sigue`: hacia dónde sigue
    después de la mano, si no es hacia t (`sin_bajones`); entre las dos dobla repartido."""
    sigue = t if sigue is None else sigue
    q, va = np.array([*SIGUE, T.SUELO]), np.array([0.0, -1.0, 0.0])
    d = (q - p) / np.linalg.norm(q - p)
    alza = ALZA * float(P.suave(((1.0 - t @ d) / 2 - 0.3) / 0.4)) * Z
    m = min(ASA, np.linalg.norm(q - p) / 5)
    B = np.array([p, p + m * (t + sigue) / 2, p + 1.6 * m * sigue + alza, (p + q) / 2 * [1, 1, 0] + T.SUELO * Z + 0.8 * alza, q - 20.0 * va, q])
    u = np.linspace(0.0, 1.0, 300)[:, None]
    n = len(B) - 1
    C = sum(math.comb(n, i) * u ** i * (1 - u) ** (n - i) * b for i, b in enumerate(B))
    # Donde la suelta la mano no se alza por apoyarse.
    C[:, 2] += (T.apoyada(C[:, 2], 1.0) - C[:, 2]) * P.suave(np.linalg.norm(C - p, axis=1) / 6.0)
    return np.vstack([C, q + np.linspace(1.0, 900.0, 60)[:, None] * va])


class Arnes:
    """Un arnés apretado con su gaza larga, de una pieza: del nodo por donde le entra el firme que viene del tronco al del otro."""

    def __init__(self, X, c):
        fuera = np.flatnonzero(np.linalg.norm(X - c, axis=1) < SALE)
        self.X, self.c = sacada(X[fuera[0]:fuera[-1] + 1], TIRA, SUBE), c
        self.sale = P.salida(X, fuera[0], -1, 2), P.salida(X, fuera[-1], 1, 2)

    def en(self, centro, giro: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Con el medio del nudo en `centro` y girado `giro` grados: la cuerda y hacia dónde salen sus dos firmes."""
        from ..lugares import _plano
        M = _plano(giro, self.c, centro)
        return P.en_el_mundo(M, self.X), M[:3, :3] @ self.sale[0], M[:3, :3] @ self.sale[1]


class Tiro:
    """La cuerda de los tres arneses, del tronco a la última cola, de floja en la tierra (0) a tensa (1)."""

    def __init__(self, X, c, hecho, base, distancias, giro: float):
        self.arnes, self.hecho, self.giro = Arnes(X, c), hecho, giro
        self.base = np.asarray(base, float) * [1.0, 1.0, 0.0]
        self.distancias = distancias
        self.largos = [P.largo(self._tramo(*x)) for x in self._entre(1.0)]
        self.n = None

    @staticmethod
    def _tramo(p, tp, q, tq, largo=None, lado=0.0):
        return T.pata(p, tp, q, tq, radio=DOBLA, n=400) if largo is None else suelta(p, tp, q, tq, largo, (lado, 0.0, 0.0))

    def centro(self, i: int, tensa: float) -> np.ndarray:
        c = self.base + np.array([-CEDE[i] * tensa, -self.distancias[i] - CORRE * (i + 1) * tensa, 0.0])
        return c + (self.arnes.c[2] + (TENSO_ALTO - self.arnes.c[2]) * tensa) * Z

    def _puestos(self, tensa: float) -> list:
        return [self.arnes.en(self.centro(i, tensa), self.giro) for i in range(3)]

    def _entre(self, tensa: float) -> list:
        """De dónde a dónde va cada tramo: del tronco al primero, y de uno a otro."""
        A = self._puestos(tensa)
        va = np.array([0.0, -1.0, 0.0])
        sale = [(self.hecho[-1], va)] + [(a[0][-1], a[2]) for a in A[:2]]
        return [(p, tp, a[0][0], -a[1]) for (p, tp), a in zip(sale, A)]

    def _cola(self, p, t) -> np.ndarray:
        """El otro firme del último, por la tierra: el nudo lo lleva, y se queda atrás."""
        va = np.array([0.6, 0.8, 0.0])
        q = p * [1.0, 1.0, 0.0] + [13.0, 3.0, T.SUELO]
        C = T.pata(p, t, q, va, radio=4.0)
        return np.vstack([C, C[-1] + np.linspace(0.5, COLA, 80)[:, None] * va])

    def cuerdas(self, tensa: float) -> list[np.ndarray]:
        """Las tres cuerdas, cada una de un arnés al siguiente, con sus nodos."""
        A = self._puestos(tensa)
        tramos = [self._tramo(*x, largo=L, lado=lado) for x, L, lado in zip(self._entre(tensa), self.largos, (0.5, -0.5, 0.5))]
        out = [np.vstack([self.hecho[:-1], tramos[0][:-1], A[0][0], tramos[1][1:]]), np.vstack([A[1][0], tramos[2][1:]]),
               np.vstack([A[2][0], self._cola(A[2][0][-1], A[2][2])[1:]])]
        if self.n is None:
            self.n = [int(round(P.largo(x) / H)) + 1 for x in out]
        return [T.parejos(x, n) for x, n in zip(out, self.n)]


def armar(Xs, fases: dict, fallas: list, d: dict, braza, distancias, camara=None, aviso=None) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el tronco `d` del lugar, la vuelta de
    braza apretada (sus puntos y el radio de su poste) y lo que hay de la testa a cada arnés. `camara`: la de cerca del plano
    quieto (posición y mira), que después del arrastre sigue al primer nudo."""
    from .. import lugares as L
    Xs = [np.asarray(x, float) for x in Xs]
    c = L.nucleo(Xs[-1])
    base = np.asarray(d["a"], float)
    sale = [L.U._unitario(Xs[-1][0] - Xs[-1][6]), L.U._unitario(Xs[-1][-1] - Xs[-1][-7])]
    giro, cambia = L._girar_en_la_tierra(*sale, np.array([0.0, 1.0, 0.0]), np.array([0.0, -1.0, 0.0]))
    if cambia:
        raise ValueError("el firme quieto de la ficha no va hacia el tronco")
    hecho = cabo(braza, d)
    tiro = Tiro(Xs[-1], c, hecho, base, distancias, giro)
    despues = {0.0: tiro.cuerdas(0.0)}
    N = tiro.n[0]
    M = L._plano(giro, c, tiro.centro(0, 0.0))
    # Lo que mide la cuerda de la testa al firme de la ficha: con el que queda más afuera, todavía sobra.
    va = np.array([0.0, -1.0, 0.0])
    lejos = min(range(len(Xs)), key=lambda k: Xs[k][SIN_PUNTA, 0])
    llega = lambda Y: (Y[SIN_PUNTA], P.salida(Y, SIN_PUNTA, 1, 2))                                      # noqa: E731
    K = P.largo(T.pata(hecho[-1], va, *llega(P.en_el_mundo(M, Xs[lejos])), radio=DOBLA)) + HOLGURA
    hechas = {}

    def en_la_tierra(k: float, D: float, sube: float) -> tuple[np.ndarray, int, np.ndarray]:
        """El atado en su lugar, el nodo donde lo suelta la mano del otro lado y hacia dónde lo lleva."""
        i = min(int(k), len(Xs) - 1)
        x = Xs[i] + (k - i) * (Xs[min(i + 1, len(Xs) - 1)] - Xs[i])
        Y = P.en_el_mundo(M, sacada(x, D, sube))
        j = len(Y) - 1 - SIN_PUNTA
        return Y, j, P.salida(Y, j, -1, 2) * -1.0

    def cuadro(Y: np.ndarray, j: int, t: np.ndarray, sigue: np.ndarray) -> np.ndarray:
        q, tq = llega(Y)
        clave = tuple(np.round(np.r_[q, tq], 4))
        if clave not in hechas:
            hechas[clave] = suelta(hecho[-1], va, q, tq, K, (0.5, 0.0, 0.0))
        cola = del_otro_lado(Y[j], t, sigue)
        return T.desde(np.vstack([hecho[:-1], hechas[clave][:-1], Y[SIN_PUNTA:j], cola]), 0.0, H, 0, N - 1)

    a5, fin = fases["paso 5"][1], len(Xs) - 1
    casos = [(k, 0.0, 0.0) for k in range(a5 - _q(SACA_DESDE) + 1)]
    out = {f: v for f, v in fases.items() if f.startswith("paso")}
    from .levantar import suave
    for i in range(1, _q(SACA_S) + 1):
        w = float(suave(i / _q(SACA_S)))
        casos.append((min(a5 - _q(SACA_DESDE) + i, a5), SACA * w, SUBE * float(P.suave(1.5 * w))))
    out["paso 5"] = (fases["paso 5"][0], len(casos) - 1)
    n = int(round((fin - a5) * DESPACIO))
    casos += [(a5 + (fin - a5) * i / n, SACA, SUBE) for i in range(1, n + 1)]
    puestos = [en_la_tierra(*x) for x in casos]
    X = [cuadro(*x, s) for x, s in zip(puestos, sin_bajones([t for _, _, t in puestos]))]
    out["apretar"] = (out["paso 5"][1], len(X) - 1)
    n_atado = len(X)
    # El arrastre.
    pasos = T.arrastre(AVANZA)
    otras = [[], []]
    for tensa, avanza in pasos:
        if tensa not in despues:
            despues[tensa] = tiro.cuerdas(tensa)
        x, *xs = (y + avanza * va for y in despues[tensa])
        X.append(x)
        for o, y in zip(otras, xs):
            o.append(y)
    out["arrastrar"] = (n_atado, len(X) - 1)
    F = len(X)
    Ms = np.repeat(np.eye(4)[None], F, axis=0)
    Ms[n_atado:, :3, 3] = np.array([a for _, a in pasos])[:, None] * va
    cuerdas = {f"arnes-{i + 2}": {"desde": n_atado, "pos": np.asarray(o, np.float32)} for i, o in enumerate(otras)}
    malas, juntas = T.juntas(X, H, d, Ms)
    for nombre, cu in cuerdas.items():
        f, juntas[nombre] = T.juntas(cu["pos"], H, d, Ms[n_atado:], cada=10)
        malas += [f"{nombre}: {x} del arrastre" for x in f]
    piezas = [("X", False), *((nombre, False) for nombre in cuerdas)]
    dobla, peor = P.quiebres(X, cuerdas, F, piezas, atado=n_atado)
    en_el_atado = peor["X" + P.EN_EL_ATADO]
    if en_el_atado[0] > T.DOBLA_MAX:
        dobla.append(f"quiebre de {en_el_atado[0]:.0f}° al atar en la tierra, en el cuadro {en_el_atado[1]}")
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "avanza": AVANZA, "largos": tiro.largos,
               "quiebres": peor, "juntas": juntas, "dura": {f: round((b - a) / P.FPS, 1) for f, (a, b) in out.items()}}
    datos = {"tronco": d}
    if camara is not None:
        sigue = np.tile(np.asarray(camara, float).ravel(), (F, 1))
        for i, (tensa, avanza) in enumerate(pasos):
            sigue[n_atado + i] += np.tile(tiro.centro(0, tensa) + avanza * va - tiro.centro(0, 0.0), 2)
        datos["sigue"] = {"arnes-cerca": sigue}
    X = [x.astype(np.float32) for x in X]
    return Escena33(X, out, list(fallas) + malas + dobla, medidas, cuerdas, {TRONCO: Ms}, datos=datos, h=H)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del tronco entre varios con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    from .. import utileria as U
    from ..spec import cargar
    l = L.lugar("lena")
    p = next(q for nombre, slug, q in l.nudos if slug == spec.slug)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    braza = U.apretado("vuelta-de-braza", aviso=aviso)[0], float(cargar("vuelta-de-braza").anfitrion.radio)
    toma = PL.tomas(l, None, 16 / 9)["arnes-cerca"]
    return armar(Xs, fases, fallas, l.objeto(p["tronco"]).datos, braza, p["arneses"], (toma["pos"], toma["target"]), aviso=aviso)
