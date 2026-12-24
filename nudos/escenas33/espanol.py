"""«En la práctica» del as de guía español: el tronco de 10 cm que se levanta de la rama con una gaza en cada punta.

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 7,** encima del tronco acostado (`tronco.Lomo`), recostados del lado de la cámara. Los dos firmes ya vienen
   de la rama: pasan por encima del tronco y suben, flojos.
2. **Poner las gazas:** cada una crece a lo largo del tronco hasta pasar su punta. La cuerda sale de su firme.
3. **Apretar** (después de un corte), con el porqué: cada gaza ya abraza su punta y el nudo cuelga de los dos firmes, que tiran
   hacia arriba; los dos lazos se cierran contra las gazas, como en el apretado del atado.
4. **Levantar:** la cuerda ya está tensa y el tronco sube horizontal, colgado de sus dos puntas.

La subida va calculada, como los arrastres (`disparejo`, `arnes`): tensa, la brida no cambia de forma, y con las dos gazas
iguales el tronco sube derecho. Los firmes conservan su largo: lo que suben de este lado de la rama baja del otro.
No es una prueba de fuerza: no dice cuánto aguanta el nudo.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from . import tronco as T
from .pieza import Escena33

ESCENA = "tronco-levantado"
Z = T.Z
H, H_FIRME = 0.25, 0.5  # d: entre nodo y nodo de la cuerda del nudo, y de los firmes que siguen
ARRIBA = -1.2           # d: la y de la ficha que va en lo más alto del tronco: así el nudo queda del lado de la cámara
FIRME, SIGUE = -6.0, 3.0        # d: hasta aquí, en la ficha, el firme es el del atado; en lo que sigue se endereza, y sube a la rama
AL_LADO = 0.8           # d: de cada firme a la mitad de los dos, donde dejan el tronco
FIRME_COLGADO = -8.0    # d: y cuando el nudo ya cuelga
SUBE_EN = 8.0           # d: el radio con que el firme flojo deja el tronco y sube
SEPARA = 1.0            # d: de cada firme a la mitad de los dos, sobre la rama
GAZA = 8.6              # d: la y de la ficha donde la gaza ya salió de su lazo
AL_LAZO, DOBLA = 2.1, 4.0       # d: de ahí al lazo, donde dobla la gaza tensa, que en el aire va derecha; y con qué radio
VUELTA = 4.0            # d: el radio con que la gaza que crece dobla hacia la punta del tronco
OJO = 12.0              # d: y de donde en adelante es su punta, que no cambia de forma
LLEVA_Q, LLEVA_V = 58.0, -4.0   # d: hacia dónde va la punta de la gaza, a lo largo del tronco y de lo más alto hacia la cámara
PONER_S, PONER_ESPERA = 2.8, 1.8        # s: lo que tarda cada gaza, y lo que espera la segunda
GIRA_EN, CRECE_DE = 0.4, 0.15           # la parte de ese tiempo en que la gaza gira, y desde cuál crece: si no, iría a la tierra
CEDE = 1.0              # d: con menos que esto de sobra, la pata floja se va enderezando de a poco, y no de un tirón
DE_LA_PUNTA = 17.0      # d: de cada punta del tronco a su gaza, como en el disparejo
BAJO, ALTO = 30.0, 37.0 # d: la altura del nudo colgado, flojo y con las gazas tensas
CAMARA = 6.5            # d: lo que la toma de cerca va más arriba: en la copia del lugar, el nudo va acostado en el tronco
DESPACIO = 1.5          # veces lo que tarda el apretado del atado
TENSA_EN = 0.6          # la parte del apretado en la que las gazas se tensan
SUBE, SUBE_S, QUEDA_S = 38.0, 4.4, 0.35 # d y s: lo que sube el tronco
CERCA_S = 0.25          # s: antes de subir
MITAD = 290.0           # d: la cuerda del nudo a cada lado de su medio
COLA = 12.0             # d: lo que cada firme tiene en la tierra, del otro lado de la rama, al empezar a tirar


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def firme(p, t, rama: dict, s: float, lado, largo: float | None, radio: float | None = None) -> np.ndarray:
    """Un firme de `largo` d (sin él, lo que apenas llega a la tierra), de p (saliendo hacia t) a su punta en la tierra, por encima de la rama a `s` d del árbol. Con
    `radio`, flojo: dobla así hacia la rama al salir."""
    from .. import lugares as L
    A = np.asarray(p, float)[None]
    if radio is not None:
        C, r, _ = L.en_la_rama(rama, s)
        va = (C - (r + 0.5) * np.asarray(lado, float) - p) / np.linalg.norm(C - p)
        A, p, t = P.arco(p, t, va, radio)
    W = P.unir(A, L.sobre_la_rama(rama, s, p, t, cola=10.0, lado=lado))
    if largo is None:
        return W
    falta = largo - P.largo(W)
    if falta < 0.0:
        raise ValueError(f"el firme no llega a la tierra del otro lado de la rama: le quedan {falta:.0f} d")
    return np.vstack([W, W[-1] + falta * np.asarray(lado, float)])


class Costado(T.Lomo):
    """El lomo de un tronco de donde la cuerda cuelga derecha hasta la tierra, sin seguir por ella."""

    def poner(self, q, v, z) -> np.ndarray:
        q, v, zeta = (np.asarray(x, float) for x in (q, v, np.asarray(z, float) - T.SUELO))
        s = self.L / 2 + self.va * q
        C, r = self.eje(s)
        C = C + (s - np.clip(s, 0.0, self.L))[:, None] * self.w             # más allá de la testa sigue derecha
        R = r + 0.5
        t = np.minimum(np.abs(v) / R, np.pi / 2)
        X = C + (np.sign(v) * (R + zeta) * np.sin(t))[:, None] * self.u
        X[:, 2] = T.apoyada(C[:, 2] + (R + zeta) * np.cos(t) - np.maximum(np.abs(v) - R * np.pi / 2, 0.0), 1.0)
        return X


class Atado:
    """Los cuadros del atado en la ficha."""

    def __init__(self, Xs):
        from .. import lugares as L
        self.X = [np.asarray(x, float) for x in Xs]
        self.c = L.nucleo(self.X[-1])

    def en(self, k: float) -> np.ndarray:
        i = min(int(k), len(self.X) - 1)
        return self.X[i] + (k - i) * (self.X[min(i + 1, len(self.X) - 1)] - self.X[i])

    @staticmethod
    def firmes(X, y: float) -> tuple[int, int]:
        """El primer nodo y el último de lo que queda entre los dos firmes, cortados en la y `y` de la ficha."""
        abajo = X[:, 1] < y
        return int(np.argmin(abajo)), len(X) - 1 - int(np.argmin(abajo[::-1]))

    @staticmethod
    def gazas(X) -> list[tuple[int, int]]:
        """Los nodos de cada gaza que ya salió de su lazo, en el orden de la cuerda."""
        lejos = np.flatnonzero(X[:, 1] > GAZA)
        partes = np.split(lejos, np.flatnonzero(np.diff(lejos) > 1) + 1)
        if len(partes) != 2 or X[partes[0]][:, 0].mean() * X[partes[1]][:, 0].mean() > 0:
            raise ValueError(f"el as de guía español no tiene sus dos gazas: {len(partes)}")
        return [(int(p[0]), int(p[-1])) for p in partes]

    def medio(self, X) -> int:
        """El nodo del medio de la cuerda: entre las dos gazas."""
        (_, a), (b, _) = self.gazas(X)
        return (a + b) // 2


def _cruces(X, s, y: float) -> np.ndarray:
    """A cuántos d de su principio la cuerda X (con sus largos `s`) cruza la y `y` de la ficha: entre nodo y nodo, para que lo que
    se arma con ella no brinque de un cuadro a otro."""
    i = np.flatnonzero(np.diff(X[:, 1] > y))
    return s[i] + (y - X[i, 1]) / (X[i + 1, 1] - X[i, 1]) * (s[i + 1] - s[i])


def _trozo(X, s, de: float, a: float) -> np.ndarray:
    """La cuerda X entre dos largos."""
    q = np.linspace(de, a, int(np.ceil((a - de) / H)) + 1)
    return np.column_stack([np.interp(q, s, X[:, k]) for k in range(3)])


def _fina(G, veces: int = 24) -> np.ndarray:
    """La gaza G con más puntos: donde se estira, las rectas entre sus nodos se verían."""
    n = np.arange(len(G))
    k = np.linspace(0, len(G) - 1, (len(G) - 1) * veces + 1)
    return np.column_stack([np.interp(k, n, G[:, c]) for c in range(3)])


def crecida(G, lado: int, D: float, w: float) -> np.ndarray:
    """La gaza G (q, v, z), `D` d más larga y girada la parte `w` de lo que le falta para ir a lo largo del tronco, hacia `lado`.
    Va por una línea que sale del lazo, dobla y sigue derecha: cada punto conserva su distancia a ella, así las dos patas
    van a la par, y la punta conserva su forma."""
    if D <= 0 and w <= 0:
        return G
    G = _fina(np.asarray(G, float))
    A = G[:, :2]
    base = (A[0] + A[-1]) / 2
    punta = A[:, 1] < ARRIBA - OJO
    e = A[punta].mean(axis=0) - base
    e = e / np.linalg.norm(e)
    n = np.array([-e[1], e[0]])
    a, b = (A - base) @ e, (A - base) @ n
    # Desde donde las dos patas ya salieron: lo de antes no se mueve, y sigue junto a su lazo.
    base = base + max(a[0], a[-1]) * e
    a = a - max(a[0], a[-1])
    a = a + D * P.suave(a / a[punta].min())
    va = np.arctan2(LLEVA_V - base[1], lado * LLEVA_Q)
    gira = w * ((va - np.arctan2(e[1], e[0]) + np.pi) % (2 * np.pi) - np.pi)
    t = np.clip(a / VUELTA, 0.0, abs(gira))                 # lo que ya dobló en cada punto
    sg = 1.0 if gira >= 0 else -1.0
    recta = np.where(a < 0, a, np.maximum(a - VUELTA * abs(gira), 0.0))
    x, y = VUELTA * np.sin(t) + recta * np.cos(t), sg * (VUELTA * (1.0 - np.cos(t)) + recta * np.sin(t))
    q = base + x[:, None] * e + y[:, None] * n + b[:, None] * (np.cos(t)[:, None] * n - (sg * np.sin(t))[:, None] * e)
    return np.column_stack([q, G[:, 2]])


class Encima:
    """El nudo que se ata encima del tronco, con los dos firmes que suben flojos a la rama."""

    def __init__(self, atado: Atado, d: dict, rama: dict, s: float, tira, lado, largo: float):
        self.atado, self.rama, self.s, self.lado, self.largo = atado, rama, s, np.asarray(lado, float), largo
        self.lomo = Costado(d, (atado.c[0], ARRIBA), tira)
        self.firmes = {}

    def _firme(self, p, t, i: int) -> np.ndarray:
        clave = tuple(np.round(np.r_[p, t], 4))
        if clave not in self.firmes:
            self.firmes[clave] = firme(p, t, self.rama, self.s + (2 * i - 1) * SEPARA, self.lado, self.largo, SUBE_EN)
        return self.firmes[clave]

    def cuerda(self, X, medio: int, lleva=None) -> np.ndarray:
        a, b = self.atado.firmes(X, FIRME - SIGUE)
        C = np.column_stack([X[:, 0] - self.atado.c[0], ARRIBA - X[:, 1], X[:, 2]])
        w = P.suave((FIRME - X[:, 1]) / SIGUE)
        C[:, 0] += w * (np.where(np.arange(len(X)) < (a + b) / 2, -AL_LADO, AL_LADO) - C[:, 0])
        C[:, 2] += w * (T.SUELO - C[:, 2])
        if lleva is not None:
            partes, de, nodo = [], 0, np.arange(len(X))
            for (i, j), ll in zip(self.atado.gazas(X), lleva):
                G = crecida(C[i:j + 1], 1 if C[i:j + 1, 0].mean() > 0 else -1, *ll)
                partes += [C[de:i], G]
                nodo[j + 1:] += len(G) - (j + 1 - i)
                de = j + 1
            C = np.vstack([*partes, C[de:]])
            a, b, medio = (int(nodo[k]) for k in (a, b, medio))
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        fino = np.unique(np.concatenate([s, np.arange(0.0, s[-1], H)]))
        W = self.lomo.poner(*(np.interp(fino, s, C[:, j]) for j in range(3)))
        ia, ib, im = (int(np.searchsorted(fino, s[k])) for k in (a, b, medio))
        uno, otro = self._firme(W[ia], P.salida(W, ia, -1, 3), 0), self._firme(W[ib], P.salida(W, ib, 1, 3), 1)
        W = np.vstack([uno[:0:-1], W[ia:ib + 1], otro[1:]])
        m = int(round(MITAD / H))
        return T.desde(W, P.largo(W[:len(uno) + im - ia]), H, m, m)


class Colgado:
    """El nudo que cuelga de los dos firmes, con una gaza en cada punta del tronco. `flojo`: el cuadro del atado en que
    empiezan a tirar."""

    def __init__(self, atado: Atado, flojo: int, d: dict, rama: dict, s: float, tira, lado):
        self.atado, self.rama, self.s, self.lado = atado, rama, s, np.asarray(lado, float)
        self.lomo = T.Lomo(d, (0.0, 0.0), tira)
        self.vueltas, self.mide = (1, 1), None
        X = atado.X[-1]
        # Por qué lado del tronco baja cada pata: las que dejan más lugar entre las cuerdas.
        mejor = None
        for v in ((x, y) for x in (1, -1) for y in (1, -1)):
            self.vueltas = v
            W, _, mide = self._nudo(X, ALTO)
            entre = T.entre_cuerdas(T.desde(W, 0.0, H, 0, int(P.largo(W) / H - 1)), H)
            if mejor is None or entre > mejor[0] + 1e-6:
                mejor = entre, v, mide
        _, self.vueltas, self.mide = mejor
        # Lo que mide la cuerda, del medio del nudo a la punta de cada firme: al empezar a tirar, ya están en la tierra.
        W, s0, _ = self._nudo(atado.X[flojo], BAJO)
        hasta = lambda p, s: P.largo(firme(p, Z, rama, s, self.lado, None))                               # noqa: E731
        self.largo = COLA + max(s0 + hasta(W[0], s - SEPARA), P.largo(W) - s0 + hasta(W[-1], s + SEPARA))

    def matriz(self, alto: float) -> np.ndarray:
        """El nudo de pie sobre el medio del tronco: sus firmes hacia arriba y su cara hacia la cámara."""
        lo = self.lomo
        x = lo.va * lo.w * [1.0, 1.0, 0.0]
        R = np.column_stack([x / np.linalg.norm(x), -Z, np.cross(x, -Z) / np.linalg.norm(x)])
        medio = lo.eje(np.array([lo.L / 2]))[0][0] * [1.0, 1.0, 0.0] + alto * Z
        return P.matriz(R, medio - R @ self.atado.c)

    def _nudo(self, X, alto: float):
        """La cuerda entre los dos firmes, la de antes de su medio y lo que mide cada gaza."""
        lo = self.lomo
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        a, *_, b = _cruces(X, s, FIRME_COLGADO)
        c = _cruces(X, s, GAZA)
        if len(c) != 4:
            raise ValueError(f"el as de guía español no tiene sus dos gazas: {len(c) / 2}")
        gazas = [(c[0] - AL_LAZO, c[1] + AL_LAZO), (c[2] - AL_LAZO, c[3] + AL_LAZO)]
        Y = P.en_el_mundo(self.matriz(alto), X)
        partes = [_trozo(Y, s, *x) for x in ((a, gazas[0][0]), (gazas[0][1], gazas[1][0]), (gazas[1][1], b))]
        tramos, mide = [partes[0]], []
        for g, (antes, sigue) in enumerate(zip(partes, partes[1:])):
            p, q = antes[-1], sigue[0]
            hacia = lo.va if (p - Y.mean(axis=0)) @ lo.w * lo.va > 0 else -lo.va
            A = T.aro(lo, lo.L - DE_LA_PUNTA if hacia > 0 else DE_LA_PUNTA, (p + q) / 2)[::self.vueltas[g]]
            puntas = ((p, T.al_lado(antes, 2), A[0], P.salida(A, 0, 1, 1)),
                      (A[-1], P.salida(A, len(A) - 1, 1, 1), q, -T.al_lado(sigue[2::-1], 2)))
            patas = [T.pata(*x, radio=DOBLA) for x in puntas]
            largo = sum(P.largo(x) for x in patas) + P.largo(A)
            mide.append(largo)
            if self.mide is not None:
                sobra = max(self.mide[g] - largo, 0.0)
                sobra = sobra ** 2 / (sobra + CEDE) / 2
                fuera = [np.sign((x - lo.a) @ lo.u) * lo.u for x in (A[0], A[-1])]
                patas = [T.pata(*x, radio=DOBLA, largo=P.largo(y) + sobra, comba=f - 0.2 * Z) for x, y, f in zip(puntas, patas, fuera)]
            tramos += [patas[0][1:], A[1:], patas[1][1:-1], sigue]
        return np.vstack(tramos), P.largo(np.vstack(tramos[:4])) + P.largo(np.vstack([tramos[3][-1], partes[1]])) / 2, mide

    def cuerda(self, k: float, alto: float, sube: float = 0.0) -> tuple[np.ndarray, list[np.ndarray]]:
        """La cuerda del nudo en el cuadro k del atado, con el nudo a `alto` d y el tronco `sube` d más arriba; y los dos firmes
        que siguen, hasta sus puntas."""
        W, s0, _ = self._nudo(self.atado.en(k), alto)
        W = W + sube * Z
        antes, despues = self.largo - s0, self.largo - (P.largo(W) - s0)
        uno = firme(W[0], Z, self.rama, self.s - SEPARA, self.lado, antes)
        otro = firme(W[-1], Z, self.rama, self.s + SEPARA, self.lado, despues)
        W = np.vstack([uno[:0:-1], W, otro[1:]])
        m, n = int(round(MITAD / H)), int((self.largo - MITAD) / H_FIRME) - 1
        X = T.desde(W, self.largo, H, m, m)
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))])
        q = MITAD + np.arange(n + 1) * H_FIRME
        return X, [np.column_stack([np.interp(x, s, W[:, i]) for i in range(3)]) for x in (self.largo - q, self.largo + q)]


def armar(Xs, fases: dict, fallas: list, d: dict, rama: dict, cuelga: float, camara=None, tira=(1.0, 0.0, 0.0),
          lado=(0.0, 1.0, 0.0), aviso=None) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el tronco `d` y la rama del lugar, y a
    cuántos d del árbol cuelga. `camara`: la de cerca del apretado (posición y mira). `tira`: hacia dónde pasan los firmes el tronco, lejos de la cámara; `lado`: hacia dónde bajan
    del otro lado de la rama."""
    from .levantar import suave
    atado = Atado(Xs)
    a7, fin = fases["paso 7"][1], len(atado.X) - 1
    colgado = Colgado(atado, a7, d, rama, cuelga, tira, lado)
    encima = Encima(atado, d, rama, cuelga, tira, lado, colgado.largo)
    m7 = atado.medio(atado.X[a7])
    X = [encima.cuerda(x, m7) for x in atado.X[:a7 + 1]]
    out = {f: v for f, v in fases.items() if f.startswith("paso")}
    # Poner las gazas: cada una crece hasta medir lo que va a medir alrededor de su punta.
    x7 = atado.X[a7]
    lejos = []
    for (i, j), mide in zip(atado.gazas(x7), colgado.mide):
        G = np.column_stack([x7[i:j + 1, 0] - atado.c[0], ARRIBA - x7[i:j + 1, 1], x7[i:j + 1, 2]])
        s = 1 if G[:, 0].mean() > 0 else -1
        a, b = 0.0, mide
        for _ in range(30):
            m = (a + b) / 2
            a, b = (m, b) if P.largo(crecida(G, s, m, 1.0)) < mide else (a, m)
        lejos.append(a)
    n = _q(PONER_ESPERA + PONER_S) + 6
    for i in range(1, n + 1):
        w = [(i / P.FPS - t) / PONER_S for t in (0.0, PONER_ESPERA)]
        X.append(encima.cuerda(x7, m7, [(D * float(suave((u - CRECE_DE) / (1 - CRECE_DE))), float(P.suave(u / GIRA_EN)))
                                        for D, u in zip(lejos, w)]))
    out["poner las gazas"] = (a7, len(X) - 1)
    n_atado = len(X)
    # Los firmes tiran: los lazos se cierran, y después el tronco sube.
    n = int(round((fin - a7) * DESPACIO))
    pasos = [(a7 + (fin - a7) * i / n, BAJO + (ALTO - BAJO) * float(P.suave(i / n / TENSA_EN)), 0.0) for i in range(n + 1)]
    pasos += [(float(fin), ALTO, SUBE * float(suave((i / P.FPS - CERCA_S) / SUBE_S))) for i in range(1, _q(CERCA_S + SUBE_S + QUEDA_S))]
    hechos, siguen = {}, [[], []]
    for paso in pasos:
        if paso not in hechos:
            hechos = {paso: colgado.cuerda(*paso)}
        x, otros = hechos[paso]
        X.append(x)
        for o, y in zip(siguen, otros):
            o.append(y.astype(np.float32))
    out["apretar"], out["levantar"] = (n_atado, n_atado + n), (n_atado + n, len(X) - 1)
    F = len(X)
    Ms = np.repeat(np.eye(4)[None], F, axis=0)
    Ms[n_atado:, 2, 3] = [s for _, _, s in pasos]
    cuerdas = {f"firme-{i + 1}": {"desde": n_atado, "pos": np.asarray(o)} for i, o in enumerate(siguen)}
    malas, juntas = T.juntas(X, H, d, Ms)
    dobla, peor = P.quiebres(X, cuerdas, F, [("firme-1", True), ("X", False), ("firme-2", False)], atado=n_atado)
    en_el_atado = peor["X" + P.EN_EL_ATADO]
    if en_el_atado[0] > T.DOBLA_MAX:
        dobla.append(f"quiebre de {en_el_atado[0]:.0f}° al atar encima del tronco, en el cuadro {en_el_atado[1]}")
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "sube": SUBE,
               "gazas": [round(m, 1) for m in colgado.mide], "lleva": [round(x, 1) for x in lejos], "quiebres": peor,
               "juntas": juntas, "dura": {f: round((b - a) / P.FPS, 1) for f, (a, b) in out.items()}}
    datos = {"tronco": d, "rama": rama}
    if camara is not None:
        datos["sigue"] = {"espanol-cerca": np.tile(np.asarray(camara, float).ravel() + np.tile(CAMARA * Z, 2), (F, 1))}
    return Escena33([x.astype(np.float32) for x in X], out, list(fallas) + malas + dobla, medidas, cuerdas, {"tronco-10": Ms},
                    datos=datos, h=H)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del tronco levantado con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("lena")
    p = next(q for nombre, slug, q in l.nudos if slug == spec.slug)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    toma = PL.tomas(l, None, 16 / 9)["espanol-cerca"]
    return armar(Xs, fases, fallas, l.objeto(p["tronco"]).datos, l.objeto(p["rama"]).datos, p["cuelga"],
                 (toma["pos"], toma["target"]), aviso=aviso)
