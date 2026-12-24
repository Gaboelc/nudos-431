"""«En la práctica» de la silla de bombero: el tronco disparejo que se arrastra con una gaza en cada punta.

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 5,** encima del tronco acostado (`tronco.Lomo`): los dos firmes bajan por su costado y siguen por la tierra.
2. **Ajustar:** cada gaza crece a lo largo del tronco hasta pasar su punta, la grande en la gruesa. La cuerda sale del firme de
   su lado. Miden ya lo que van a medir abrazando el tronco.
3. **Los pasos 6 y 7,** con el porqué: el lazo de cada firme va hasta la punta de su gaza, la pasa y vuelve al nudo, y los dos
   cotes se cierran contra él (el apretado del atado, que va en el paso 7).
4. **Arrastrar** (después de un corte): cada gaza ya abraza su punta. Los firmes se tensan, el nudo queda delante del tronco,
   entre las dos gazas, y el tronco avanza parejo. Al final sigue tenso, con los firmes derechos por la tierra.

Con el nudo encima del tronco, como en la copia del lugar, los firmes tirarían de las gazas a lo largo y no de través: por eso,
al arrastrar, el nudo va `DELANTE` del tronco. El arrastre va calculado: el nudo, las gazas y el tronco se mueven juntos, que es
lo que hacen tensos; solo cambian de forma mientras se tensan, y las gazas conservan su largo.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from . import tronco as T
from .pieza import Escena33

ESCENA = "tronco-disparejo"
Z = T.Z
H = 0.25                # d: entre nodo y nodo
LADO = 470.0            # d: la cuerda a cada lado del medio del nudo: la gaza, el cote y el firme, que se pierde por la tierra
DE_LA_PUNTA = 17.0      # d: de cada punta del tronco a su gaza (14 cm); con los 12 de la copia del lugar, la gaza grande,
#   acostada, pasaba 10 d de la testa
NUDO = 6.3              # d: del medio del nudo a donde una gaza se puede estirar
LAZO = (7.5, 3.4)       # d: dónde queda el cote al terminar de pasarlo, y su ancho
LAZO_LLEGA = 10.1       # d: con el lazo aquí, ya está en la punta de la gaza
OJO = 13.5              # d: de aquí en adelante la gaza es su punta, que no cambia de forma
SOLO = (10.5, 40.0)     # d: hasta dónde, de través, se estira del todo, y desde dónde nada: el firme sigue en su lugar
AJUSTA_S = 2.4          # s: lo que tarda cada gaza en crecer
AJUSTA_ESPERA = 1.6     # s: la segunda empieza después
LLEVA, APRISA = 80.0, 3.0       # d/s: lo más que corre la cuerda en los pasos 6 y 7; y cuántas veces más aprisa que el atado
EXTIENDE = 60.0         # d: en lo que el firme se endereza después de donde lo deja el atado
FIRME = 26.0            # d: hasta aquí, de través, el firme es el del atado
SIN_PUNTA = 12          # nodos de cada punta del atado que no se usan nunca: la mano los lleva doblados
AFUERA = (6.0, 17.0)    # d: y qué tan lejos del medio sigue por la tierra
DELANTE, ALTO = 26.0, 6.8       # d: dónde queda el nudo tenso: delante del eje del tronco y sobre la tierra
FLOJO = 19.0            # d: y antes de tensar, acostado en la tierra
COMBA = ((1.0, 0.0), (0.4, -0.2))      # hacia dónde se comba la pata floja de arriba y la de abajo: hacia donde se tira, y abajo
TOCA = 110.0            # d: del nudo a donde el firme tenso llega a la tierra
ONDA, ONDA_CADA = 5.0, 58.0     # d: las curvas del firme flojo
DOBLA_MAX = 32.0        # grados: lo más que dobla la cuerda entre dos tramos al atar encima del tronco (en el atado, 29)
ESPERA_S, TENSA_S, AVANZA_S, QUEDA_S = 0.25, 1.1, 3.9, 0.35     # s: del arrastre
AVANZA = 75.0           # d: lo que avanza el tronco (60 cm)


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def partes_de_la_silla(X, c) -> tuple[list, int]:
    """Las partes de la silla apretada X (`lugares.partes_de`), y el nodo del medio del nudo, entre las dos gazas."""
    from .. import lugares as L
    partes = L.partes_de(X, c, L.NUDO_R)
    if [p[2] for p in partes] != ["punta", "nudo", "gaza", "nudo", "gaza", "nudo", "punta"]:
        raise ValueError(f"la silla apretada no tiene sus dos gazas: {[p[2] for p in partes]}")
    return partes, (partes[2][1] + partes[4][0]) // 2


class Atado:
    """Los cuadros del atado en la ficha, y lo que se necesita saber de ellos: el nodo que queda siempre en el medio del nudo
    (`medio`) y dónde está el lazo de cada firme."""

    def __init__(self, Xs, c):
        self.X, self.c = [np.asarray(x, float) for x in Xs], np.asarray(c, float)
        self.medio = partes_de_la_silla(self.X[-1], self.c)[1]

    def en(self, k: float) -> np.ndarray:
        i = min(int(k), len(self.X) - 1)
        j = min(i + 1, len(self.X) - 1)
        return self.X[i] + (k - i) * (self.X[j] - self.X[i])

    def lazo(self, X, lado: int) -> float:
        """Lo que el lazo del firme de `lado` se alejó del nudo, a lo largo del tronco (su borde de adentro). Cada mitad de
        la cuerda trae el firme de un lado y la gaza del otro: el lazo es lo que más sale de su lado, sin el firme que ya
        va lejos (`SOLO`)."""
        mitad = X[:self.medio] if lado < 0 else X[self.medio:]
        mitad = mitad[self.c[1] - mitad[:, 1] < SOLO[0]]
        return max(float((lado * (mitad[:, 0] - self.c[0])).max()) - LAZO[1], LAZO[0])


def crecida(atado: Atado, X, largos) -> T.Estira:
    """Cómo se estira la ficha con las gazas `largos` d más largas (izquierda, derecha): el lazo del firme va con la gaza."""
    lados = []
    for lado, D in ((-1, largos[0]), (1, largos[1])):
        l0 = atado.lazo(X, lado)
        lleva = D * float(P.suave((l0 - LAZO[0] - 0.3) / (LAZO_LLEGA - LAZO[0] - 0.3)))
        l1 = l0 + LAZO[1]
        partes = [(NUDO - 1e-6, NUDO, 0.0)]
        partes += [(l0, l1, lleva), (OJO, np.inf, D)] if l1 < OJO else [(min(l0, OJO), np.inf, D)]
        lados.append(partes)
    return T.Estira(*lados)


def plana(atado: Atado, k: float, largos) -> tuple[np.ndarray, int]:
    """La cuerda del cuadro k en la ficha (q, v, z), con las gazas crecidas y los firmes hasta el final; y cuántos nodos van
    antes de los del atado."""
    X = atado.en(k)
    q, v = X[:, 0] - atado.c[0], atado.c[1] - X[:, 1]
    q = q + (crecida(atado, X, largos)(q) - q) * (1.0 - P.suave((v - SOLO[0]) / (SOLO[1] - SOLO[0])))
    # Del firme, hasta `FIRME` de través: de ahí en adelante lo sigue la escena, sin el doblez con que lo lleva la mano.
    a = max(int(np.argmax(v < FIRME)), SIN_PUNTA)
    b = min(len(v) - int(np.argmax(v[::-1] < FIRME)), len(v) - SIN_PUNTA)
    C = np.column_stack([q, v, X[:, 2]])[a:b]
    puntas = []
    for lado, i, j in ((-1, 0, 2), (1, -1, -3)):
        p, t = C[i, :2], C[i, :2] - C[j, :2]
        t = t / np.linalg.norm(t)
        fin = np.array([lado * np.clip(lado * (p[0] + 20.0 * t[0]), *AFUERA), p[1] + EXTIENDE])
        u = np.linspace(0.0, 1.0, 80)[:, None]
        m = EXTIENDE / 3
        B = (1 - u) ** 3 * p + 3 * (1 - u) ** 2 * u * (p + m * t) + 3 * (1 - u) * u ** 2 * (fin - [0.0, m]) + u ** 3 * fin
        B = np.vstack([B, np.column_stack([np.full(60, fin[0]), fin[1] + np.linspace(8.0, 560.0, 60)])])
        puntas.append(np.column_stack([B[1:], np.full(len(B) - 1, T.SUELO)]))
    return np.vstack([puntas[0][::-1], C, puntas[1]]), len(puntas[0]) - a


def encima(atado: Atado, lomo: T.Lomo, k: float, largos) -> np.ndarray:
    """La cuerda del cuadro k del atado encima del tronco, con las gazas `largos` d más largas."""
    C, n = plana(atado, k, largos)
    # Lo de lejos va en pocos puntos: se afina antes de doblarlo sobre la corteza.
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    fino = np.unique(np.concatenate([s, np.arange(0.0, s[-1], H)]))
    C = np.column_stack([np.interp(fino, s, C[:, j]) for j in range(3)])
    W = lomo.poner(C[:, 0], C[:, 1], C[:, 2])
    i = int(np.searchsorted(fino, s[n + atado.medio]))
    m = int(round(LADO / H))
    return T.desde(W, P.largo(W[:i + 1]), H, m, m)


class Brida:
    """La silla que tira del tronco: el nudo apretado delante, cada gaza alrededor de su punta y los dos firmes por la tierra."""

    def __init__(self, fin, lomo: T.Lomo):
        from .. import lugares as L
        self.X, self.lomo = np.asarray(fin, float), lomo
        self.c = L.nucleo(self.X)
        self.partes, self.medio = partes_de_la_silla(self.X, self.c)
        # La cruzada o la derecha: la pata que sale más cerca del tronco va por arriba o por abajo, la que deja más lugar.
        self.arriba, self.mide = 1, None
        mejor = None
        for v in (1, -1):
            self.arriba = v
            C, _, mide = self._armar(1.0, None)
            entre = T.entre_cuerdas(T.desde(C, 0.0, H, 0, int(P.largo(C) / H - 1)), H)
            if mejor is None or entre > mejor[0]:
                mejor = (entre, v, mide)
        self.arriba, self.mide = mejor[1], mejor[2]

    def matriz(self, tensa: float) -> np.ndarray:
        """Dónde está el nudo: acostado en la tierra (0) o tenso (1)."""
        lo = self.lomo
        R = np.column_stack([lo.va * lo.w * [1.0, 1.0, 0.0], -lo.u, Z])
        R[:, 0] /= np.linalg.norm(R[:, 0])
        medio, _ = lo.eje(np.array([lo.L / 2]))
        p = medio[0] * [1.0, 1.0, 0.0] + (FLOJO + (DELANTE - FLOJO) * tensa) * lo.u
        p = p + (self.c[2] + (ALTO - self.c[2]) * tensa) * Z
        return P.matriz(R, p - R @ self.c)

    def _firme(self, p, t, tensa: float) -> np.ndarray:
        lo = self.lomo
        q = p * [1.0, 1.0, 0.0] + TOCA * lo.u + T.SUELO * Z
        C = np.vstack([T.pata(p, t, q, lo.u), q + np.linspace(1.0, 340.0, 680)[:, None] * lo.u])
        d = (C - p) @ lo.u
        onda = ONDA * (1.0 - tensa) * np.sin(2 * np.pi * d / ONDA_CADA) * P.suave(d / 30.0)
        w = lo.w * [1.0, 1.0, 0.0]
        return C + onda[:, None] * w / np.linalg.norm(w)

    def _armar(self, tensa: float, mide):
        """La cuerda entera, dónde está su medio (d desde su principio) y lo que mide cada gaza (`mide`, si ya se sabe)."""
        lo = self.lomo
        M = self.matriz(tensa)
        Y = P.en_el_mundo(M, self.X)
        nudo = P.en_el_mundo(M, self.c)
        tramos, medio, medidas = [], None, []
        gaza = 0
        for i0, i1, tipo in self.partes:
            if tipo == "nudo":
                if i0 <= self.medio <= i1:
                    medio = len(tramos), self.medio - i0
                tramos.append(Y[i0:i1 + 1])
            elif tipo == "punta" and i0 == 0:
                tramos.append(self._firme(Y[i1 + 1], P.salida(Y, i1 + 1, -1, 2), tensa)[::-1][:-1])
            elif tipo == "punta":
                tramos.append(self._firme(Y[i0 - 1], P.salida(Y, i0 - 1, 1, 2), tensa)[1:])
            else:
                a, b = Y[i0 - 1], Y[i1 + 1]
                ta, tb = P.salida(Y, i0 - 1, 1, 2), -P.salida(Y, i1 + 1, -1, 2)
                hacia = lo.va if (Y[i0:i1 + 1].mean(axis=0) - nudo) @ lo.w * lo.va > 0 else -lo.va
                s = lo.L - DE_LA_PUNTA if hacia > 0 else DE_LA_PUNTA
                A = T.aro(lo, s, nudo)
                # La pata que sale más cerca del tronco: la de la ficha con más y.
                primero = (self.X[i0 - 1, 1] > self.X[i1 + 1, 1]) == (self.arriba > 0)
                A = A if primero else A[::-1]
                e0, e1 = lo.u * COMBA[0][0] + Z * COMBA[0][1], lo.u * COMBA[1][0] + Z * COMBA[1][1]
                combas = (e0, e1) if primero else (e1, e0)
                puntas = ((a, ta, A[0], T.al_lado(A[1::-1], 1) * -1.0), (A[-1], T.al_lado(A, 1), b, tb))
                patas = [T.pata(*x) for x in puntas]
                largo = sum(P.largo(x) for x in patas) + P.largo(A)
                medidas.append(largo)
                if mide is not None:
                    sobra = (mide[gaza] - largo) / 2
                    patas = [T.pata(*x, largo=P.largo(y) + max(sobra, 0.0), comba=e) for x, y, e in zip(puntas, patas, combas)]
                gaza += 1
                tramos.append(np.vstack([patas[0][1:], A[1:], patas[1][1:-1]]))
        antes = np.vstack(tramos[:medio[0]] + [tramos[medio[0]][:medio[1] + 1]])
        return np.vstack(tramos), P.largo(antes), medidas

    def cuerda(self, tensa: float) -> np.ndarray:
        C, s0, _ = self._armar(tensa, self.mide)
        m = int(round(LADO / H))
        return T.desde(C, s0, H, m, m)


def arrastre(t: float) -> tuple[float, float]:
    """A los t segundos del arrastre: cuánto se tensó la cuerda (0 a 1) y lo que avanzó el tronco (d)."""
    from .levantar import suave
    tensa = float(P.suave((t - ESPERA_S) / TENSA_S))
    return tensa, AVANZA * float(suave((t - ESPERA_S - 0.9 * TENSA_S) / AVANZA_S))


def armar(Xs, fases: dict, fallas: list, d: dict, tira, camara=None, aviso=None) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el tronco `d` del lugar y hacia dónde se
    tira. `camara`: la de cerca del plano quieto (posición y mira), que después del arrastre sigue al nudo."""
    from .. import lugares as L
    c = L.nucleo(np.asarray(Xs[-1], float))
    lomo, atado = T.Lomo(d, c, tira), Atado(Xs, c)
    brida = Brida(Xs[-1], lomo)
    # Lo que crece cada gaza: hasta medir, encima del tronco, lo que va a medir alrededor de su punta.
    gazas = [p for p in brida.partes if p[2] == "gaza"]
    izquierda = [atado.X[-1][i0:i1 + 1, 0].mean() < c[0] for i0, i1, _ in gazas]
    crece = {iz: (m - P.largo(atado.X[-1][i0 - 1:i1 + 2])) / 2 for iz, m, (i0, i1, _) in zip(izquierda, brida.mide, gazas)}
    D = np.array([crece[True], crece[False]])
    a5 = fases["paso 5"][1]
    X = [encima(atado, lomo, k, (0.0, 0.0)) for k in range(a5 + 1)]
    out = {f: v for f, v in fases.items() if f in {f"paso {k}" for k in range(1, 6)}}
    # Ajustar: primero la de la punta delgada, que es la que se ve entera, y enseguida la grande.
    antes = [0.0, AJUSTA_ESPERA] if lomo.punta(-1)[0] < lomo.punta(1)[0] else [AJUSTA_ESPERA, 0.0]
    n = _q(AJUSTA_ESPERA + AJUSTA_S) + 6
    from .levantar import suave
    for i in range(1, n + 1):
        w = [float(suave((i / P.FPS - t) / AJUSTA_S)) for t in antes]
        X.append(encima(atado, lomo, a5, D * w))
    out["ajustar"] = (a5, len(X) - 1)
    # Los cotes: los pasos 6 y 7 y el apretado, sin que la cuerda corra más de lo que la lleva una mano.
    a6, fin = fases["paso 6"][0], len(atado.X) - 1
    W = [encima(atado, lomo, k, D) for k in range(a6, fin + 1)]
    cerca = [np.abs((w - lomo.eje(np.array([lomo.L / 2]))[0][0]) @ lomo.u) < 30.0 for w in W]
    mide = lambda k: float(np.linalg.norm((W[k + 1] - W[k])[cerca[k]], axis=1).max())                # noqa: E731
    ks = a6 + T.ritmo(mide, len(W), LLEVA, APRISA)
    del W
    X += [encima(atado, lomo, k, D) for k in ks[1:]]
    corte6 = len(X) - len(ks) + int(np.searchsorted(ks, fases["paso 6"][1]))
    out["paso 6"], out["paso 7"] = (out["ajustar"][1], corte6), (corte6, len(X) - 1)
    n_atado = len(X)
    # El arrastre.
    dura = _q(ESPERA_S + 0.9 * TENSA_S + AVANZA_S + QUEDA_S)
    hecha, pasos = {}, [arrastre(i / P.FPS) for i in range(dura + 1)]
    for tensa, avanza in pasos:
        if tensa not in hecha:
            hecha[tensa] = brida.cuerda(tensa)
        X.append(hecha[tensa] + avanza * lomo.u)
    out["arrastrar"] = (n_atado, len(X) - 1)
    F = len(X)
    Ms = np.repeat(np.eye(4)[None], F, axis=0)
    Ms[n_atado:, :3, 3] = np.array([a for _, a in pasos])[:, None] * lomo.u
    malas, juntas = T.juntas(X, H, d, Ms)
    dobla, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado)
    en_el_atado = peor["X" + P.EN_EL_ATADO]
    if en_el_atado[0] > DOBLA_MAX:
        dobla.append(f"quiebre de {en_el_atado[0]:.0f}° al atar encima del tronco, en el cuadro {en_el_atado[1]}")
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "gazas": [round(m, 1) for m in brida.mide],
               "crece": [round(float(x), 1) for x in D], "avanza": AVANZA, "quiebres": peor, "juntas": juntas,
               "dura": {f: round((b - a) / P.FPS, 1) for f, (a, b) in out.items()}}
    datos = {"tronco": d}
    if camara is not None:
        medio = lomo.eje(np.array([lomo.L / 2]))[0][0]
        nudo0 = medio + (lomo.eje(np.array([lomo.L / 2]))[1][0] + 1.5) * lomo.n
        sigue = np.tile(np.asarray(camara, float).ravel(), (F, 1))
        for i, (tensa, avanza) in enumerate(pasos):
            va = P.en_el_mundo(brida.matriz(tensa), brida.c) + avanza * lomo.u - nudo0
            sigue[n_atado + i] += np.tile(va, 2)
        datos["sigue"] = {"silla-cerca": sigue}
    X = [x.astype(np.float32) for x in X]
    return Escena33(X, out, list(fallas) + malas + dobla, medidas, {}, {"tronco-disparejo": Ms}, datos=datos, h=H)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del tronco disparejo con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("lena")
    p = next(q for nombre, slug, q in l.nudos if slug == spec.slug)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    toma = PL.tomas(l, None, 16 / 9)["silla-cerca"]
    return armar(Xs, fases, fallas, l.objeto(p["tronco"]).datos, p["tira"], (toma["pos"], toma["target"]), aviso=aviso)
