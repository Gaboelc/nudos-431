"""«En la práctica» del ocho doble: el farol del comedor, que cuelga de un mosquetón (`farol-del-comedor`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 4,** en la punta del cordel que baja de la cumbrera, en el lugar de la copia (`lugares._poner_ocho_doble`): el
   firme hacia arriba, la gaza hacia abajo y la cara hacia +x. Lo que gasta el nudo baja de la cumbrera, fuera del cuadro.
2. **Enganchar:** una mano sube el mosquetón de la mesa y lo engancha en la gaza. El mosquetón del lugar es una barra cerrada,
   sin gatillo: su costado pasa por la cuerda en unos 0,06 s (`PASA_S`).
3. **Apretar** (después de un corte), con el porqué: la mano tira del mosquetón, el cordel se tensa y el nudo se cierra, como en
   el apretado del atado. El ocho doble no se vuelve a atar.
4. **Colgar:** una mano sube el farol de la mesa, su asa entra en el mosquetón y baja hasta apoyarse. Al soltarlo, la cuerda se
   tensa y el farol se mece (`mecer`) hasta quedar quieto. La gaza va rígida con el nudo: no cambia de tamaño.

La pieza: el cordel entero en `X`, de la cumbrera al chicote, y el mosquetón y el farol en `movimientos`, sobre su lugar.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from . import tronco as T
from .pieza import Escena33

ESCENA = "farol-del-comedor"
Z = np.array([0.0, 0.0, 1.0])
H = 0.2                 # d: entre nodo y nodo del cordel
SALE = 9.5              # d: de la punta del asa del nudo (su centro) hacia arriba, donde el firme deja de ser el del atado
ENDEREZA = 10.0         # d: y en lo que sigue se endereza hacia la cumbrera; el chicote, a su lado, igual
VUELTAS = 1.25          # las del cordel en la cumbrera: la copia del lugar da vuelta y media, y baja derecho por un lado
COMBA = 1.5             # d: lo que se aparta el cordel flojo de la recta
TRAER_S, PASA_S, BAJA_S = 1.8, 0.35, 0.45       # s: subir algo de la mesa, entrar de lado y bajar hasta apoyarse
ENTRA = 6.5             # d: desde dónde entra de lado
SOBRA = 3.5             # d: lo que queda por encima mientras entra
MOSQ_MESA = (2.0, 14.0)         # d: dónde espera el mosquetón, acostado en la mesa
FAROL_MESA = (10.0, -2.0)       # d: y el farol, parado
DESPACIO = 1.5          # veces lo que tarda el apretado del atado
TENSA_EN = 0.4          # la parte del apretado en que el cordel se tensa
CENTRO, GIRO2 = 20.0, 122.0     # d y d²: del asa al centro de masa del farol, y su radio de giro al cuadrado (29 cm de alto)
G = 1226.0              # d/s²
SUELTA = (3.6, 2.6)     # d: lo que la mano tiene corrido el farol al soltarlo, hacia +x y hacia +y
FRENA = 0.11            # la parte del amortiguamiento crítico: el vaivén se acaba en unos 8 s
CARGA_S = 0.25          # s: lo que tarda la mano en soltar
MECE_S = 9.0            # s
# Las tomas de cerca cortaban el nudo: el atado del video tiene la gaza más larga que la copia del lugar, y su nudo queda más
# arriba. Cuántos d más arriba van, y a cuántas veces su distancia; el ángulo es el mismo.
TOMAS = {"farol": (10.0, 1.0), "farol-cerca": (6.0, 1.25)}
JUNTA = 0.12            # d: lo más que se separan la cuerda, el mosquetón y el asa donde se apoyan


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def _traslado(v) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = v
    return M


def en_la_cumbrera(C, x: float, tope: float, vueltas: float = VUELTAS) -> np.ndarray:
    """El cordel alrededor de la cumbrera, de arriba hasta donde baja derecho, con `vueltas`: con más, las que siguen antes."""
    from .. import lugares as L
    de = -1.1 * vueltas / 2 + 1.1 * VUELTAS / 2                             # la última baja siempre en el mismo lugar
    return L.vuelta_a_la_cumbrera(C, x + de, tope, vueltas, n=int(60 * vueltas) + 1)


class Cordel:
    """El cordel que baja de la cumbrera a la gaza: con el nudo como va en un cuadro del atado, y lo que sigue hacia arriba."""

    def __init__(self, Xs, gaza, giro: float, C, x: float, tope: float):
        from .. import lugares as L
        from .. import utileria as U
        self.X = [np.asarray(y, float) for y in Xs]
        Xf = self.X[-1]
        c = L.nucleo(Xf)
        i = L.entra(Xf, c, L.OCHO_ENTRA)
        e = U._unitario(Xf[i] - c)
        g = Xf[i + int(np.argmin((Xf[i:] - c) @ e))]
        self.R = L.giro_que_lleva([e, U._unitario(g - c), Z], [Z, -Z, L._horizontal(giro)])
        self.t = np.asarray(gaza, float) - self.R @ g
        self.z0 = float((self.R @ c + self.t)[2]) + SALE
        # Las vueltas de sobra: el cordel que el nudo todavía no gastó.
        self.arriba = en_la_cumbrera(C, x, tope, VUELTAS + 14)
        self.pivote = self.arriba[-1]
        self.largo = 0.0
        ultima = self._camino(Xf, 0.0)
        self.largo = P.largo(ultima[0]) + P.largo(en_la_cumbrera(C, x, tope))
        self.n = int(self.largo / H)

    def nudo(self, k: float) -> np.ndarray:
        """El atado en el cuadro k, en el comedor."""
        i = min(int(k), len(self.X) - 1)
        X = self.X[i] + (k - i) * (self.X[min(i + 1, len(self.X) - 1)] - self.X[i])
        return X @ self.R.T + self.t

    def _camino(self, X, floja: float) -> tuple[np.ndarray, int]:
        """Del chicote a donde el cordel llega a la cumbrera, y cuántos puntos son del nudo."""
        Y = X @ self.R.T + self.t
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))])
        z = Y[:, 2]
        # El firme llega al nudo y el chicote sale de él por la altura z0: entre nodo y nodo, para que no brinque.
        i = int(np.argmax(z < self.z0))
        j = len(z) - 1 - int(np.argmax(z[::-1] < self.z0))

        def en(a, b):
            return s[a] + (self.z0 - z[a]) / (z[b] - z[a]) * (s[b] - s[a])
        q0, q1 = en(i, i - 1), en(j, j + 1)
        F = np.column_stack([np.interp(np.linspace(q0, 0.0, max(int(q0 / 0.05), 2)), s, Y[:, k]) for k in range(3)])
        F[:, 2] = np.maximum.accumulate(F[:, 2])
        p, W = F[0], self.pivote
        alto = np.arange(self.z0, W[2], 0.1)

        def del_atado(h):
            return np.column_stack([np.interp(h, F[:, 2], F[:, k]) for k in range(2)])

        def derecho(h):
            u = (h - self.z0) / (W[2] - self.z0)
            recta = p[:2] + u[:, None] * (W[:2] - p[:2])
            recta[:, 1] -= floja * COMBA * np.sin(math.pi * np.clip(u, 0.0, 1.0)) ** 2
            w = P.suave((h - self.z0) / ENDEREZA)[:, None]
            return w * recta + (1.0 - w) * del_atado(np.minimum(h, F[-1, 2]))

        firme = np.column_stack([derecho(alto), alto])
        n = int(np.ceil((q1 - q0) / 0.1))
        medio = np.column_stack([np.interp(np.linspace(q1, q0, n), s, Y[:, k]) for k in range(3)])
        cola = np.column_stack([np.interp(np.linspace(s[-1], q1, int((s[-1] - q1) / 0.1) + 2), s, Y[:, k]) for k in range(3)])
        cola[:, :2] += derecho(cola[:, 2]) - del_atado(cola[:, 2])
        return np.vstack([cola, medio[1:], firme[1:], W[None]]), len(cola) + n - 1

    def cuerda(self, k: float, floja: float = 0.0, inclina=None) -> np.ndarray:
        """El cordel en el cuadro k del atado, de la cumbrera al chicote. `floja`: 1, sin tensar. `inclina`: la matriz de lo que
        se mece, alrededor de donde baja de la cumbrera."""
        i = min(int(k), len(self.X) - 1)
        X = self.X[i] + (k - i) * (self.X[min(i + 1, len(self.X) - 1)] - self.X[i])
        W, _ = self._camino(X, floja)
        if inclina is not None:
            W = P.en_el_mundo(inclina, W)
        return T.desde(np.vstack([W, self.arriba[::-1][1:]]), 0.0, H, 0, self.n)[::-1]

    def punta(self, k: float) -> np.ndarray:
        """Lo más bajo de la gaza: donde se apoya el mosquetón."""
        Y = self.nudo(k)
        z = Y[:, 2]
        i = int(np.argmin(z))
        a, b, c = z[i - 1], z[i], z[i + 1]
        w = 0.5 * (a - c) / max(a - 2 * b + c, 1e-9)
        return Y[i] + abs(w) * (Y[i + int(np.sign(w) or 1)] - Y[i])


def mecer(largo: float, suelta=SUELTA, dura: float = MECE_S, paso: int = 20) -> tuple[np.ndarray, np.ndarray]:
    """El farol que la mano suelta corrido `suelta` d: los ángulos (hacia x y hacia y, en radianes) del cordel con su mosquetón,
    `largo` d desde la cumbrera hasta el asa, y los del farol, en cada cuadro. Es un péndulo doble: el cordel no pesa, y el
    farol gira en su asa alrededor de su centro. Al final llega quieto a la vertical."""
    n = _q(dura)
    A, B = np.zeros((n + 1, 2)), np.zeros((n + 1, 2))
    # Las dos ecuaciones, con ángulos chicos: el centro se acelera con la tensión, y el farol gira con ella.
    M = np.array([[largo, CENTRO], [0.0, GIRO2]])
    K = G * np.array([[1.0, 0.0], [-CENTRO, CENTRO]])
    S = np.linalg.solve(M, K)
    v, Q = np.linalg.eig(S)
    w = np.sqrt(v.real)
    t = np.arange(n + 1) / P.FPS
    for i, corrido in enumerate(suelta):
        q0 = np.linalg.solve(Q.real, np.array([corrido / largo, 0.0]))      # cuelga derecho de la mano, con el asa corrida
        # Cada modo empieza quieto y se apaga; el rápido, el del farol sobre su asa, se apaga más pronto.
        q = np.column_stack([q0[m] * np.exp(-c * w[m] * t) * (np.cos(w[m] * r * t) + c / r * np.sin(w[m] * r * t))
                             for m in range(2) for c in [FRENA * (1.0 if w[m] == w.min() else 2.0)] for r in [math.sqrt(1 - c * c)]])
        q *= 1.0 - P.suave((t - (dura - 2.0)) / 2.0)[:, None]
        A[:, i], B[:, i] = (q @ Q.real.T).T
    return A, B


def gira(ang, eje) -> np.ndarray:
    """La matriz que lleva la vertical que cuelga de `eje` a inclinarse `ang` (hacia x y hacia y)."""
    a = np.asarray(ang, float)
    d = float(np.linalg.norm(a))
    if d < 1e-12:
        return np.eye(4)
    u = np.array([-a[1], a[0], 0.0]) / -d                                   # −Z hacia (a, 0)
    K = np.array([[0.0, -u[2], u[1]], [u[2], 0.0, -u[0]], [-u[1], u[0], 0.0]])
    R = np.eye(3) + math.sin(d) * K + (1 - math.cos(d)) * K @ K
    e = np.asarray(eje, float)
    return P.matriz(R, e - R @ e)


def subir(de, a, vuelca, n_traer: int, n_pasa: int, n_baja: int) -> list[np.ndarray]:
    """Las matrices de algo que una mano sube de la mesa y engancha: su punto de apoyo va de `de` hasta el lado de `a`, entra y
    baja a él. `vuelca(u)` da su giro: 1 en la mesa, 0 en el aire. Alrededor de su punto, puesto en el origen."""
    de, a = np.asarray(de, float), np.asarray(a, float)
    lado = a + ENTRA * np.array([1.0, 0.0, 0.0]) + SOBRA * Z
    out = []
    for i in range(n_traer + 1):
        u = float(P.suave(i / n_traer))
        p = de + (lado - de) * np.array([P.suave(min(1.6 * u, 1.0)), P.suave(min(1.6 * u, 1.0)), u])
        out.append(_traslado(p) @ vuelca(1.0 - float(P.suave(min(2.0 * u, 1.0)))))
    for i in range(1, n_pasa + 1):
        out.append(_traslado(lado - ENTRA * float(P.suave(i / n_pasa)) * np.array([1.0, 0.0, 0.0])) @ vuelca(0.0))
    for i in range(1, n_baja + 1):
        out.append(_traslado(a + SOBRA * (1.0 - float(P.suave(i / n_baja))) * Z) @ vuelca(0.0))
    return out


def armar(Xs, fases: dict, fallas: list, cordel: Cordel, mosq: dict, farol: dict, mesa_z: float, camaras: dict,
          aviso=None) -> Escena33:
    """La escena con los cuadros del atado (en la ficha, con sus fases y fallas), el cordel, el mosquetón y el farol del lugar, la
    altura de la mesa y las tomas del horizontal (`planos.tomas`)."""
    from .. import lugares as L
    a4, fin = fases["paso 4"][1], len(cordel.X) - 1
    arriba = np.asarray(mosq["puntos"], float)[0]                           # lo más alto del mosquetón en el lugar
    apoyo = (0.5 + L.MOSQ_R) * Z                                            # de la gaza al centro de la barra que se apoya en ella
    barra = -(L.MOSQ_ALTO - 2 * L.MOSQ_R) * Z                               # de lo más alto del mosquetón a su barra de abajo
    asa = (L.MOSQ_R + L.FAROL_ALAMBRE) * Z                                  # de esa barra al alambre que se apoya en ella
    asa0 = np.asarray(farol["asa"], float)
    X = [cordel.cuerda(k, 1.0) for k in range(a4 + 1)]
    out = {f: v for f, v in fases.items() if f.startswith("paso")}

    def acostado(u):
        R = np.eye(4)
        c, s = math.cos(u * math.pi / 2), math.sin(u * math.pi / 2)
        R[1:3, 1:3] = [[c, -s], [s, c]]                                     # alrededor de x: su plano, de parado a acostado
        return R

    def parado(u):
        return np.eye(4)
    # Enganchar el mosquetón: de la mesa a la gaza, con el nudo quieto.
    g = cordel.punta(a4)
    sube = subir([MOSQ_MESA[0], MOSQ_MESA[1], mesa_z + L.MOSQ_R], g + apoyo, acostado, _q(TRAER_S), _q(PASA_S), _q(BAJA_S))
    Mm = [sube[0]] * (a4 + 1) + sube[1:]
    X += [X[-1]] * (len(sube) - 1)
    out["enganchar"] = (a4, len(X) - 1)
    n_atado = len(X)
    # Apretar: la mano tira del mosquetón, que sigue a la punta de la gaza.
    n = int(round((fin - a4) * DESPACIO))
    for i in range(n + 1):
        k = a4 + (fin - a4) * i / n
        X.append(cordel.cuerda(k, 1.0 - float(P.suave(i / n / TENSA_EN))))
        Mm.append(_traslado(cordel.punta(k) + apoyo))
    out["apretar"] = (n_atado, len(X) - 1)
    quieto = _traslado(np.zeros(3))
    # Colgar el farol: sin la mano que tiraba, el cordel vuelve a aflojarse un poco.
    tope = cordel.punta(fin) + apoyo
    en = tope + barra + asa
    pie = asa0[2] - float(farol["pie"])
    v0 = np.array([SUELTA[0], SUELTA[1], 0.0])
    largo = float(cordel.pivote[2] - en[2])
    A, B = mecer(largo)
    primera = gira(A[0], cordel.pivote)
    en_mano = P.en_el_mundo(primera, en[None])[0]
    trae = subir([*FAROL_MESA, mesa_z + pie], en_mano, parado, _q(TRAER_S), _q(PASA_S), _q(BAJA_S))
    n_lleva, c0 = len(trae) - 1, len(X) - 1
    Mf = [trae[0]] * (c0 + 1) + trae[1:]
    # Mientras el farol entra, la otra mano sostiene el mosquetón corrido, donde la mano lo va a soltar.
    for i in range(1, n_lleva + 1):
        w = float(P.suave(i / _q(TRAER_S)))
        X.append(cordel.cuerda(fin, w, gira(w * A[0], cordel.pivote)))
        Mm.append(gira(w * A[0], cordel.pivote) @ _traslado(tope))
    for i in range(1, len(A)):
        M = gira(A[i], cordel.pivote)
        X.append(cordel.cuerda(fin, 1.0 - float(P.suave(i / _q(CARGA_S))), M))
        Mm.append(M @ _traslado(tope))
        p = P.en_el_mundo(M, en[None])[0]
        Mf.append(gira(B[i], p) @ _traslado(p))
    out["colgar"] = (c0, len(X) - 1)
    F = len(X)
    # Las matrices, sobre el lugar: cada una lleva su punto de apoyo del lugar a donde va.
    Mm = np.array([m @ _traslado(-arriba) for m in Mm])
    Mf = np.array([m @ _traslado(-asa0) for m in Mf])

    fallas = list(fallas)
    malos, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado)
    fallas += malos
    ang, k = peor["X" + P.EN_EL_ATADO]
    if ang > T.DOBLA_MAX:
        fallas.append(f"quiebre de {ang:.0f}° al atar, en el cuadro {k}")
    ks = range(0, F, 6)
    entre = min((T.entre_cuerdas(X[k], H), k) for k in ks)
    if entre[0] < T.CERCA:
        fallas.append(f"dos pedazos de cuerda quedan a {entre[0]:.2f} d uno de otro, en el cuadro {entre[1]}")
    juntas = {"gaza": apoyado([X[k] for k in range(n_atado, F, 6)], [mosq["puntos"]] * F, Mm[n_atado::6], 0.5 + L.MOSQ_R)}
    puntos = arco_del_asa(farol)
    M0 = out["colgar"][0] + n_lleva
    D = [P.en_el_mundo(m, puntos) for m in Mf[M0::6]]
    juntas["asa"] = apoyado(D, [mosq["puntos"]] * F, Mm[M0::6], L.MOSQ_R + L.FAROL_ALAMBRE)
    for nombre, (lo, hi) in juntas.items():
        if max(abs(lo), abs(hi)) > JUNTA:
            fallas.append(f"{nombre}: la barra del mosquetón queda de {lo:.2f} a {hi:.2f} d de donde se apoya")
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "cordel": round(cordel.largo, 1),
               "entre": [round(entre[0], 3), entre[1]], "juntas": {a: [round(x, 3) for x in b] for a, b in juntas.items()},
               "quiebres": peor, "mece": [round(float(np.abs(np.degrees(x)).max()), 2) for x in (A, B)],
               "dura": {f: round((b - a) / P.FPS, 1) for f, (a, b) in out.items()}}
    sigue = {}
    for toma, (sube_, veces) in TOMAS.items():
        pos, mira = (np.asarray(camaras[toma][k], float) for k in ("pos", "target"))
        sigue[toma] = np.tile(np.r_[mira + veces * (pos - mira) + sube_ * Z, mira + sube_ * Z], (F, 1))
    return Escena33(X, out, fallas, medidas, {}, {"mosqueton": Mm, "farol": Mf}, {"mosqueton": mosq, "farol": farol, "sigue": sigue})


def arco_del_asa(farol: dict) -> np.ndarray:
    """El alambre del asa del farol en su lugar (`lugares.farol`)."""
    from .. import lugares as L
    f = np.linspace(0.0, math.pi, 181)
    h = L._horizontal(farol["giro"])
    return np.asarray(farol["asa"], float) - L.FAROL_ASA * Z + L.FAROL_ASA * (np.cos(f)[:, None] * h + np.sin(f)[:, None] * Z)


def apoyado(cuerdas, barras, Ms, junto: float) -> tuple[float, float]:
    """Lo menos y lo más que se separa cada cuerda de su barra (con su matriz), menos lo que mide el contacto: 0, apoyada."""
    from scipy.spatial import cKDTree
    out = []
    for c, b, M in zip(cuerdas, barras, Ms):
        b = np.asarray(b, float)
        s = np.linspace(0, len(b), 40 * len(b), endpoint=False)
        fina = np.column_stack([np.interp(s, np.arange(len(b) + 1), np.r_[b[:, k], b[0, k]]) for k in range(3)])
        out.append(float(cKDTree(P.en_el_mundo(M, fina)).query(np.asarray(c, float))[0].min()) - junto)
    return min(out), max(out)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del ocho doble con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("comedor")
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    p = next(q for _, slug, q in l.nudos if slug == spec.slug)
    lona = l.lona["cumbrera"]
    C = next(c for c in l.cuerdas if c.nombre == "cumbrera").puntos
    cordel = Cordel(Xs, p["gaza"], p["giro"], C, p["x"], lona["z"] + lona["r"] - 0.55)
    return armar(Xs, fases, fallas, cordel, l.objeto("mosqueton").datos, l.objeto("farol").datos,
                 float(l.objeto("taza-1").datos["en"][2]), PL.tomas(l, None, 16 / 9), aviso)
