"""«En la práctica» del refuerzo de cabo: la punta que no se deshilacha (`punta-por-el-ojal`).

La cuerda de algodón va de la estaca, donde está amarrada, al ojal del borde de la lona, y pasa por él de abajo arriba. En su
punta va el refuerzo, con el cordel de 2 mm. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** en la punta, que la mano sostiene derecha y a lo ancho del cuadro, como en la ficha.
2. **Tirar del extremo corto** (el paso 6), de cerca. El corte de las puntas no se ve: después de este paso cambia la toma, y
   el cordel ya está cortado (`cortado.cuerda_cortada`; Gabriel, 23 dic: «Puntas cortadas»).
3. **Pasar** (`PASADAS`): la mano jala desde abajo de la lona y la punta se sale del ojal; la vuelve a pasar, unas cuantas veces, y
   al final cuelga del borde, como en el lugar aprobado. La cuerda no cambia de largo: lo que no sale por arriba cuelga abajo.

La cuerda de algodón se mueve sin el motor: es una curva que sale del ojal y se dobla sobre el borde, con la punta derecha donde
la aprieta el cordel (`TIESA`). El cordel va pegado a ella.

La pieza: el cordel en `X`, a la escala de su cabo (`h` y `visible` también), y la de algodón en `cuerdas["algodon"]`, de la
punta a su nudo. `datos["grosores"]`: lo gruesa que es cada una, en d.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "punta-por-el-ojal"
GROSOR = 1.5            # d: la cuerda de algodón, de 12 mm (`lugares.ALGODON`)
EN_LA_MIRA = -8.0       # d de la ficha: lo del cabo que queda en la mira de las tomas de cerca (las vueltas van de −13 a −3)
DERECHA = 10.0          # d: lo que la mano sostiene derecho mientras se ata: el cordel llega a 7,8 de la punta
BAJO_EL_OJAL = 9.0      # d: y debajo del ojal, por donde la mano la jala y la empuja
DOBLA = 1.6             # d: con lo que dobla al salir del ojal, sin tocar el aro
BORDE_DOBLA = 1.9       # d: y al bajar por el borde de la lona
CUELGA = 25.2           # d: lo que cuelga del ojal al final, como en el lugar aprobado
SALE, ENTRA = 13.0, -4.5        # d: lo que sale la punta en cada pasada, y a donde baja
DURA_SOLTAR, DURA_JALAR, DURA_PASAR, DURA_FINAL = 1.5, 0.85, 0.95, 1.25     # s: cada movimiento
ESPERA, QUIETA = 0.15, 0.6      # s: entre uno y otro, y al final
PASADAS = 2             # las veces que entra y sale antes de la última
TIESA = 4.0             # d: la punta con el refuerzo no se dobla: va derecha, hacia donde llega la cuerda que la sigue
ABIERTA = 3.2           # d: con lo que se dobla mientras apenas asoma: más cerrada, la punta daba un latigazo
SE_CIERRA = (9.0, 20.0) # d: con esto afuera, el doblez se empieza a cerrar sobre el borde, y con esto, ya está
H = 0.3                 # d: entre los nodos de la cuerda de algodón
NODOS_CORDEL = 120      # puntos con que se busca por dónde va el cabo dentro del cordel
Z = np.array([0.0, 0.0, 1.0])


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _entre(A, B, w) -> np.ndarray:
    """Las direcciones A giradas la parte w de su camino a las B (una por fila), por el arco que las une."""
    A, B = np.broadcast_arrays(np.asarray(A, float), np.asarray(B, float))
    w = np.broadcast_to(np.asarray(w, float), A.shape[:1])[:, None]
    a = np.arccos(np.clip((A * B).sum(1), -1.0, 1.0))[:, None]
    s = np.maximum(np.sin(a), 1e-9)
    V = np.where(a < 1e-4, A + w * (B - A), (np.sin((1 - w) * a) * A + np.sin(w * a) * B) / s)
    return V / np.linalg.norm(V, axis=1)[:, None]


class Fuera:
    """La cuerda de algodón fuera del ojal (`G`, con la normal `N`), por su dirección a cada `H` d de él: la que cuelga del borde
    (`cuelga`, una curva desde G) y la que sostiene la mano (`mano`, igual)."""

    def __init__(self, G, N, cuelga, mano):
        self.G, self.N = np.asarray(G, float), _u(N)
        self.colgada, self.sostenida = (self._direcciones(C) for C in (cuelga, mano))
        A, q, _ = P.arco(self.G, self.N, -Z, ABIERTA)
        self.abierta = self._direcciones(P.unir(A, np.linspace(q, q - 5.0 * Z, 20)))
        self.largo_mano = P.largo(mano)

    @staticmethod
    def _direcciones(C) -> np.ndarray:
        """La dirección de la curva C en cada tramo de H, y la última, hasta 60 d."""
        T = np.diff(P.remuestrear(C, H), axis=0)
        T = T / np.linalg.norm(T, axis=1)[:, None]
        n = int(60.0 / H)
        return np.vstack([T, np.repeat(T[-1:], max(n - len(T), 0), axis=0)])[:n]

    def curva(self, ell: float, m: float) -> np.ndarray:
        """Lo que está fuera con la punta a `ell` d del ojal; `m`, cuánto la sostiene la mano (1, del todo)."""
        if ell <= 0.0:
            return self.G[None]
        cierra = float(P.suave((ell - SE_CIERRA[0]) / (SE_CIERRA[1] - SE_CIERRA[0])))
        T = _entre(_entre(self.abierta, self.colgada, cierra), self.sostenida, m)
        n = int(math.ceil(ell / H - 1e-9))
        paso = np.full(n, H)
        paso[-1] = ell - H * (n - 1)
        # La dirección donde empieza lo tieso: si todavía está debajo del ojal, la de la normal.
        s = np.r_[0.0, (np.arange(len(T)) + 0.5) * H]
        en = np.minimum(s[1:n + 1], max(ell - TIESA, 0.0))
        D = np.column_stack([np.interp(en, s, np.r_[self.N[i], T[:, i]]) for i in range(3)])
        D = D / np.linalg.norm(D, axis=1)[:, None]
        return self.G + np.vstack([np.zeros(3), np.cumsum(paso[:, None] * D, axis=0)])


def _sale(G, N, hacia) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """La cuerda que sale del ojal y se dobla hacia `hacia`: sus puntos, su punta y su dirección."""
    return P.arco(G, N, hacia, DOBLA)


def colgando(G, N, fuera, borde: float, largo: float) -> np.ndarray:
    """La cuerda de algodón que sale del ojal, pasa sobre el borde de la lona, a `borde` d hacia `fuera`, y cuelga, con `largo` d."""
    N = _u(N)
    f = _u(np.asarray(fuera, float) - (np.asarray(fuera, float) @ N) * N)      # por la lona
    sale, q, t = _sale(G, N, f)
    llega = q + max(borde - (q - G) @ f, 0.0) * t
    baja, p, _ = P.arco(llega, t, -Z, BORDE_DOBLA)
    C = P.unir(sale, np.linspace(q, llega, 8), baja)
    return P.unir(C, p - np.linspace(0.0, largo - P.largo(C), 60)[:, None] * Z)


def en_la_mano(G, N, mira, a, desde) -> np.ndarray:
    """La cuerda de algodón del ojal a la mano: sale por él, pasa sobre el borde y da la vuelta para quedar derecha hacia `a`, con
    el refuerzo en `mira`. `desde`: hacia dónde sale."""
    s = GROSOR / 6.0
    punta = np.asarray(mira, float) - EN_LA_MIRA * s * a
    B = punta - DERECHA * a
    sale, q, t = _sale(G, N, desde)
    L = float(np.linalg.norm(B - q))
    C = P.curva(q, t, B, a, mano=0.45 * L, n=300)
    return P.unir(sale, C, np.linspace(B, punta, 40))


def pasadas(largo_mano: float) -> tuple[np.ndarray, np.ndarray]:
    """La punta en cada cuadro de «pasar»: a cuántos d del ojal está, y cuánto la sostiene todavía la mano de atar."""
    ell = [largo_mano]

    def va(a, segundos, espera=ESPERA):
        n = round(segundos * P.FPS)
        t = P.suave(np.arange(1, n + 1) / n)
        ell.extend(ell[-1] + (a - ell[-1]) * t)
        ell.extend([a] * round(espera * P.FPS))
    va(ENTRA, DURA_SOLTAR)
    for _ in range(PASADAS):
        va(SALE, DURA_PASAR)
        va(ENTRA, DURA_JALAR)
    va(CUELGA, DURA_FINAL, QUIETA)
    m = 1.0 - P.suave(np.arange(len(ell)) / (0.6 * DURA_SOLTAR * P.FPS))
    return np.array(ell), m


def abajo(A, ta, G, N, largo: float) -> np.ndarray:
    """La cuerda de algodón del nudo de la estaca (A, de donde sale hacia `ta`) al ojal, por debajo de la lona, con `largo` d: lo
    que le sobra cuelga."""
    B = np.asarray(G, float) - BAJO_EL_OJAL * _u(N)
    pide = largo - BAJO_EL_OJAL

    def con(comba):
        return P.curva(A, ta, B, _u(N), comba=comba, n=500)
    a, b = 0.0, 120.0
    if P.largo(con(a)) > pide:
        raise ValueError(f"la cuerda de algodón no alcanza: hacen falta {P.largo(con(a)):.1f} d y hay {pide:.1f}")
    for _ in range(40):
        c = (a + b) / 2
        a, b = (c, b) if P.largo(con(c)) < pide else (a, c)
    return P.unir(con(b), np.linspace(B, G, 40))


def nudo_de_la_estaca(estaca: dict, meta) -> np.ndarray:
    """La media llave y dos cotes de la cuerda de algodón en la estaca, a la escala de su grosor: del chicote al firme."""
    from .puntas import media_llave
    a, b = np.asarray(estaca["a"], float), np.asarray(estaca["b"], float)
    z = float(b[2]) - 5.0
    c = np.array([*(a + (b - a) * (z - a[2]) / (b[2] - a[2]))[:2], z])
    v = (np.asarray(meta, float) - c) / GROSOR
    X = media_llave((0.0, 0.0), float(estaca["r"]) / GROSOR, 0.0, v)
    # La estaca va inclinada: el nudo, con ella.
    e = _u(b - a)
    eje = np.cross(Z, e)
    s = float(np.linalg.norm(eje))
    K = np.array([[0.0, -eje[2], eje[1]], [eje[2], 0.0, -eje[0]], [-eje[1], eje[0], 0.0]])
    R = np.eye(3) + K + K @ K * (1.0 - float(e @ Z)) / max(s * s, 1e-12)
    return c + GROSOR * X @ R.T


def sigue_al_cabo(X, zc: float, C, marco) -> tuple[np.ndarray, np.ndarray]:
    """El cordel X de la ficha (el cabo a lo largo de x, con la punta en 0 y el eje a la altura zc) en la cuerda de algodón C, que
    va de su punta hacia atrás. `marco`: la dirección de y de la ficha en la punta en el cuadro de antes. Da el cordel y el marco."""
    s = GROSOR / 6.0
    X = np.asarray(X, float)
    atras = float(max(-X[:, 0].min() * s, 1.0)) + 1.0
    a = np.linspace(0.0, atras, NODOS_CORDEL)
    t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    Q = np.column_stack([np.interp(a, t, C[:, i]) for i in range(3)])
    T = -np.gradient(Q, a, axis=0)
    T = T / np.linalg.norm(T, axis=1)[:, None]
    Y = np.zeros_like(T)
    y = np.asarray(marco, float)
    for i, q in enumerate(T):                       # sin torcerse, de la punta hacia atrás
        y = y - (y @ q) * q
        y = Y[i] = y / np.linalg.norm(y)
    W = np.cross(T, Y)
    va = -X[:, 0] * s
    en = lambda F: np.column_stack([np.interp(va, a, F[:, i]) for i in range(3)])     # noqa: E731
    fuera = np.minimum(va, 0.0)[:, None] * -T[0]                                       # más allá de la punta, derecho
    return en(Q) + fuera + s * (X[:, 1:2] * en(Y) + (X[:, 2:3] - zc) * en(W)), Y[0]


def armar(Xs: list, visible: list, fases: dict, fallas: list, cortada, zc: float, G, N, estaca: dict, borde: float, mira,
          mira_desde, h: float, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha) y hasta dónde se ve cada uno, el cordel ya cortado, la
    altura del eje del cabo, el ojal, la estaca, a cuántos d del ojal está el borde de la lona, y a dónde miran las tomas de cerca y
    desde dónde. Los nodos del cordel, cada h."""
    G, N, mira = (np.asarray(v, float) for v in (G, N, mira))
    s = GROSOR / 6.0
    ve = _u(mira - np.asarray(mira_desde, float))
    a = _u(np.cross(ve, Z))                                    # a lo ancho del cuadro, con la punta a la derecha, como en la ficha
    arriba = np.cross(a, ve)
    fuera = _u(G * [1.0, 1.0, 0.0])                            # el toldo está centrado en el origen
    fuera = _u(fuera - (fuera @ N) * N)
    # Hacia el lado de donde vuelve, y un poco hacia arriba: que pase sobre la lona sin tocarla.
    M = en_la_mano(G, N, mira, a, _u(fuera - 0.9 * a * [1.0, 1.0, 0.0] + 0.3 * N))
    F = Fuera(G, N, colgando(G, N, fuera, borde, CUELGA), M)
    K = nudo_de_la_estaca(estaca, G - 40.0 * Z)
    ta = P.salida(K, len(K) - 1, +1)
    # Lo que hay del nudo al ojal: con la punta en la mano, un poco floja.
    corto = P.largo(P.curva(K[-1], ta, G - BAJO_EL_OJAL * N, N, n=500)) + BAJO_EL_OJAL
    total = corto + 3.0 + F.largo_mano
    ell, m = pasadas(F.largo_mano)
    n_alg = int(round((P.largo(K) + total) / H)) + 1

    def cuerda(q, w):
        D = abajo(K[-1], ta, G, N, total - q)
        # Con la punta debajo del ojal, la cuerda no llega a él.
        C = (P.unir(K, D, F.curva(q, w)) if q > 0.0 else P.unir(K, P.prefijo(D, P.largo(D) + q)))[::-1]
        return P.repartir(C, P.largo(C) / (n_alg - 1) + 1e-6, n_alg)
    atada = cuerda(F.largo_mano, 1.0)
    n_atado = len(Xs)
    # Mientras se ata, el cabo está derecho y quieto en la mano: el cordel va con una matriz.
    R = np.column_stack([a, arriba, -ve])
    X = [atada[0] + s * (np.asarray(x, float) - [0.0, 0.0, zc]) @ R.T for x in Xs]
    vis, algodon, marco = [float(v) * s for v in visible], [atada] * n_atado, arriba
    n = len(X[0])
    corta = np.asarray(cortada, float)
    # El primer cuadro de «pasar» es otra vez la mano, quieta, con el cordel ya cortado: ahí cambia la toma.
    for q, w in zip(ell, m):
        C = cuerda(q, w)
        x, marco = sigue_al_cabo(corta, zc, C, marco)
        algodon.append(C)
        X.append(np.vstack([x, np.repeat(x[-1:], n - len(x), axis=0)]))
        vis.append((len(x) - 1) * h * s)
    fases["pasar"] = (n_atado, len(X) - 1)
    cuerdas = {"algodon": {"desde": 0, "pos": np.asarray(algodon)}}
    con_quiebre, peor = P.quiebres(X, cuerdas, len(X), [("algodon", False)])
    # El cordel ya cortado trae los dobleces de su atado: cuenta lo que se dobla de más al ir con la cuerda.
    trae, dobla = P.quiebre(corta)[0], max(P.quiebre(x)[0] for x in X[n_atado:])
    peor["X"] = (round(dobla, 1), n_atado)
    if dobla > max(trae, P.QUIEBRE) + 5.0:
        con_quiebre.append(f"quiebre de {dobla:.0f}° en X al pasar por el ojal (el atado trae {trae:.0f}°)")
    largos = [P.largo(c) for c in algodon]
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "pasar_s": round((len(ell) - 1) / P.FPS, 2),
               "algodon": [round(min(largos), 1), round(max(largos), 1)], "mas_bajo": round(float(np.min([c[:, 2].min() for c in algodon])), 1),
               "quiebre": peor["algodon"][0], "quiebres": peor, "cordel_trae": round(trae, 1)}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, cuerdas=cuerdas, visible=vis, h=h * s,
                    datos={"centro": mira.tolist(), "ojal": {"pos": G.tolist(), "nor": N.tolist()},
                           "estilos": {"algodon": "real-claro"}, "grosores": {"X": s, "algodon": GROSOR},
                           "cortada": n_atado})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del refuerzo de cabo con los tramos de su atado, en el ojal de en medio del borde del toldo quieto."""
    from .. import lugares as L, planos as PL, utileria as U
    from ..anfitrion import Cabo
    from ..cortado import cuerda_cortada
    l = L.lugar("comedor")
    z = l.lona
    tela, _, _ = U.toldo(z["esquinas"], z["lado"], z["n"], z["cumbrera"], z["ancho"])        # como `utileria.preparar`
    ojal = next(p["ojal"] for _, slug, p in l.nudos if slug == "refuerzo-de-cabo")
    G, N = U.punto_uv(tela, z["n"], *U.uv_ojales(z["lado"])[ojal])
    N = N if N[2] >= 0 else -N
    estaca = l.objeto("estaca").datos
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    cortada = cuerda_cortada(modelo, SimpleNamespace(puntos=np.asarray(Xs[-1], float), h=h, visible=visible[-1]))
    t = PL.TOMAS["comedor"]["algodon-cerca"]
    return armar(Xs, visible, fases, fallas, cortada.puntos, float(Cabo(spec.anfitrion).zc), G, N, estaca, U.OJAL_BORDE,
                 t["mira"], t["pos"], h, aviso=aviso)
