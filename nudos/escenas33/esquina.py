"""«En la práctica» del prusik: la esquina de A del toldo en la cumbrera (`esquina-en-la-cumbrera`).

Un anillo de cordino de 5,3 mm agarra la cumbrera, de 8 mm: la proporción de la ficha (1 a 1,5), así que el atado va igual, a
escala. Lo que se ve (los planos aprobados, `planos.PLANOS`):
1. **Los pasos,** en la cumbrera ya tensa y todavía sin toldo. La mesa de la ficha queda parada: los tramos terminan hacia abajo,
   que es como cuelga el anillo, y la cara de la ficha mira a sus tomas. El paso 4 trae el apretado: las vueltas se juntan y se
   tira de los tramos. Mientras se ata, el anillo se ve como en el video de la ficha, con el pescador doble cerca; al
   apretar ya no cambia de largo, y el pescador doble baja lo que sale de las vueltas.
2. **Correr:** sin carga, la mano lo lleva por la cumbrera hasta su lugar, con el anillo colgando.
3. **Tensar:** la esquina del toldo ya está en el anillo, y tira cuando se tensa el toldo. Ponerla es un corte que ningún plano
   muestra.
4. **Viento:** el del as de guía. El prusik no se corre: va en el mismo nodo de la cumbrera.

De tensar en adelante, el toldo, la cumbrera y los dos prusiks son los del as de guía (`utileria.prusiks_cuadro`).

La pieza: la cuerda del as de guía en `X`, que es la cumbrera, y el anillo y los dos barriles de su pescador doble en `cuerdas`
(`ANILLO`), con el grosor del cordino en `datos["grosores"]`; los del prusik de B, igual, desde que se tensa.
"""
from __future__ import annotations

import math

import numpy as np

from .. import utileria as U
from . import comedor as Co
from . import puesto as P

ESCENA = "esquina-en-la-cumbrera"
CORRE = 16.0            # d: lo que se corre por la cumbrera desde donde se ata hasta su lugar, hacia el árbol
CORRE_S = 2.5           # s
QUIETO_S = 0.5          # s: y lo que se queda ahí
ANILLO = ("anillo", "barril-1", "barril-2")
ANILLO_B = ("anillo-b", "barril-b1", "barril-b2")
H = 0.12                # d: de un nodo del cordino al siguiente, como en la utilería
REDONDEA = 0.45         # d: a cada lado, el promedio que quita las esquinas del anillo donde abraza el ojal
JUNTOS = 6.0            # diámetros del cordino: los tramos que bajan van juntos hasta esto del nudo, y de ahí se abren
ENTRA_AL_PESCADOR = 8.0 # y a esto del medio del pescador doble ya van como entran en él
ABRE_S = 1.0            # s: al apretar, en lo que pasan a abrirse así
EN_EL_OJAL = (4.0, 9.0) # d: del ojal hasta donde se quitan enteras, y hasta donde llega: en las vueltas no


def del_atado(X, visible, forma: dict) -> list[np.ndarray]:
    """El anillo cerrado y los dos barriles de su pescador doble en un cuadro del atado, como los dibuja el video de la ficha
    (`dos_cuerdas_dibujo.piezas`), medidos desde el eje de la gruesa: aquí ella es la cumbrera, que no se mueve."""
    from ..dos_cuerdas_dibujo import pescador_en
    X = np.asarray(X, float)
    nodos, a, b = float(visible[0]), int(visible[1]), int(visible[2])
    medio = (b - a) // 2 - 0.5
    llega, vuelve, *barriles = pescador_en(X, visible, forma)
    i0, i1 = math.ceil(medio - nodos + 0.3), math.floor(medio + nodos - 0.3)
    anillo = np.vstack([llega, X[a + i0:a + i1 + 1], vuelve])
    gruesa = X[:a][np.argsort(X[:a, 1])]
    eje = lambda Q: Q - np.column_stack([np.interp(Q[:, 1], gruesa[:, 1], gruesa[:, 0]), np.zeros(len(Q)),       # noqa: E731
                                         np.interp(Q[:, 1], gruesa[:, 1], gruesa[:, 2])])
    return [eje(np.asarray(Q, float)[:, :3]) for Q in (anillo, *barriles)]


def abierto(A, cuanto: float = 1.0) -> np.ndarray:
    """El anillo A de la ficha con sus dos tramos abriéndose parejo desde el nudo (x = -`JUNTOS`) hasta el pescador doble, que en A
    está en sus dos puntas (`del_atado`). En la ficha se abren donde ella lo tiene, más arriba que aquí. `cuanto`, de 0 a 1."""
    A = np.array(A, float)
    x, baja = A[:, 0], float(A[0, 0]) + ENTRA_AL_PESCADOR
    if baja > -JUNTOS - 1.0:
        return A
    for q in (np.arange(len(A)), np.arange(len(A))[::-1]):              # cada tramo, desde el pescador doble
        en_el_nudo = int(np.argmax(x[q] > -JUNTOS))
        if q[0]:                                                        # este primero le da la vuelta por abajo
            q = q[int(np.argmin(x[q[:en_el_nudo]])):en_el_nudo]
        else:
            q = q[:en_el_nudo]
        q = q[x[q] > baja]
        y = np.interp(x[q], [x[q[0]], x[q[-1]]], [A[q[0], 1], A[q[-1], 1]])
        A[q, 1] += cuanto * (y - A[q, 1])
    return A


class EnLaCumbrera:
    """La cumbrera `C` (del nudo del árbol A hacia afuera, sus nodos cada `h` d): lleva a ella lo que en la ficha va
    alrededor de la gruesa."""

    def __init__(self, C, i: float):
        self.C = np.asarray(C, float)
        self.h = float(np.median(np.linalg.norm(np.diff(self.C, axis=0), axis=1)))
        t = U.punto_en(self.C, i - 5) - U.punto_en(self.C, i + 5)       # hacia el toldo
        self.t = t / np.linalg.norm(t)
        lado = np.cross([0.0, 0.0, 1.0], self.t)
        self.lado = lado / np.linalg.norm(lado)                         # hacia donde están sus tomas
        self.arriba = np.cross(self.t, self.lado)

    def pone(self, Q, i: float) -> np.ndarray:
        """Los puntos Q de la ficha, desde el eje de la gruesa, con el medio del nudo en el nodo i."""
        x, y, z = (U.CORDINO * np.asarray(Q, float)).T
        k = np.clip(i - y / self.h, 0.0, len(self.C) - 1.0)
        eje = np.column_stack([np.interp(k, np.arange(len(self.C)), self.C[:, c]) for c in range(3)])
        return eje + np.outer(x, self.arriba) + np.outer(z, self.lado)


def redondo(Q) -> np.ndarray:
    """El anillo cerrado Q (del prusik del as de guía, con sus nodos parejos) sin las esquinas con que dobla en el ojal, que es
    lo más lejos del prusik: ahí, cada nodo es el promedio de los de al lado (`REDONDEA`)."""
    h, Q = P.largo(Q) / (len(Q) - 1), np.asarray(Q, float)[:-1]
    m = int(math.ceil(3 * REDONDEA / h))
    w = np.exp(-0.5 * (np.arange(-m, m + 1) * h / REDONDEA) ** 2)
    S = sum(wi * np.roll(Q, i, axis=0) for i, wi in zip(range(-m, m + 1), w / w.sum()))
    ojal = Q[int(np.argmax(np.linalg.norm(Q - Q[0], axis=1)))]
    g = 1.0 - P.suave((np.linalg.norm(Q - ojal, axis=1) - EN_EL_OJAL[0]) / (EN_EL_OJAL[1] - EN_EL_OJAL[0]))
    Q = Q + g[:, None] * (S - Q)
    return np.vstack([Q, Q[:1]])


def armar(Xs: list, visible: list, fases: dict, fallas: list, ap: dict, forma: dict, aviso=print) -> Co.ConToldo:
    """La escena con los cuadros del atado `Xs` (la gruesa y el anillo, con hasta dónde se ve, sus fases y sus fallas), el
    pescador doble del anillo (`forma`) y el toldo del as de guía."""
    from .cumbrera import _parejos
    f_ap = ap["fases"]
    k0 = int(f_ap["colocar el toldo"][0]) - 1                           # la cumbrera tensa, sin el toldo
    k1, k2, k3 = int(f_ap["tensar el toldo"][0]) + 1, *(int(v) for v in f_ap["viento"])
    a = float(ap["prusiks"]["a"])
    T = EnLaCumbrera(ap["X"][k0], a)
    i0 = a - CORRE / T.h                                                # donde se ata: más cerca del toldo

    # Los pasos. Al apretar, el anillo ya no cambia de largo: se ve hasta el mismo nodo.
    aprieta = int(fases["apretar"][0])
    ve = [np.asarray(v, float) for v in visible]
    ve = ve[:aprieta] + [ve[aprieta]] * (len(Xs) - aprieta)
    nudos = [del_atado(x, v, forma) for x, v in zip(Xs, ve)]
    nudos = [[abierto(q[0], float(P.suave((k - aprieta) / (ABRE_S * P.FPS)))), *q[1:]] if k > aprieta else q
             for k, q in enumerate(nudos)]
    partes = [[T.pone(q, i0) for q in p] for p in nudos]
    f = {p: tuple(int(v) for v in fases[p]) for p in ("paso 1", "paso 2", "paso 3")}
    f["paso 4"] = (int(fases["paso 4"][0]), int(fases["apretar"][1]))

    # Correr: el nudo apretado, entero, por la cumbrera. Va tan lento que el anillo cuelga derecho: se quedaría atrás menos de 1°.
    n = len(partes)
    va = CORRE * P.suave(np.arange(int(round((CORRE_S + QUIETO_S) * P.FPS)) + 1) / (CORRE_S * P.FPS))
    for corre in va[1:]:
        partes.append([T.pone(q, i0 + corre / T.h) for q in nudos[-1]])
    f["correr"] = (n - 1, len(partes) - 1)

    # Con el toldo: el prusik de A y el de B, como en el as de guía.
    n = len(partes)
    ks = list(range(k1, k3 + 1))
    estado = [k0] * n + ks
    cumbrera = Co.cuerda(ap, "cumbrera", estado)
    partes_b = []
    for k, C in zip(ks, cumbrera[n:]):
        (_, A), (_, B) = U.prusiks_cuadro(ap, k, np.asarray(ap["X"][k], float), (np.asarray(C, float), ap["prusiks"]["b"]))
        partes.append([q for q, _ in A])
        partes_b.append([q for q, _ in B])
    f["tensar"] = (n, n + k2 - k1)
    f["viento"] = (n + k2 - k1, len(partes) - 1)

    X = [np.asarray(ap["X"][e], np.float32) for e in estado]
    cuerdas = {"cumbrera": {"desde": 0, "pos": cumbrera}}
    for nombres, lista, desde in ((ANILLO, partes, 0), (ANILLO_B, partes_b, n)):
        for j, nombre in enumerate(nombres):
            nodos = int(round(max(P.largo(p[j]) for p in lista) / H)) + 1
            pos = [_parejos(p[j], nodos) for p in lista]
            if j == 0:
                pos = [q if desde + i < n else redondo(q) for i, q in enumerate(pos)]
            cuerdas[nombre] = {"desde": desde, "pos": np.stack(pos).astype(np.float32)}
    for q in Co.LADOS:
        cuerdas[q] = {"desde": n, "pos": Co.cuerda(ap, q, ks)}
    # Los barriles no: son el dibujo del pescador doble de la ficha, tal cual.
    con_quiebre, peor = P.quiebres(X, {"anillo": cuerdas["anillo"]}, len(X), [("anillo", False)], atado=f["paso 4"][1])
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "corre": CORRE,
               "anillo": [round(P.largo(cuerdas["anillo"]["pos"][k]), 1) for k in (0, f["paso 4"][1], n)], "quiebres": peor,
               "quiebre": max((v for q, (v, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0)}
    cordino = {q: U.CORDINO for q in (*ANILLO, *ANILLO_B)}
    pos = ap["deformables"]["toldo"]["pos"]
    return Co.ConToldo(X, f, list(fallas) + con_quiebre, medidas, cuerdas=cuerdas,
                       datos={"estilos": {**dict.fromkeys(cordino, "real-claro"), "lado-poste": "real", "lado-arbol": "real"},
                              "grosores": {**cordino, "lado-arbol": 1.5}},
                       deformables=Co.lona(ap, [pos[e] for e in estado]))


def escena(spec, modelo, tramos, aviso=print) -> Co.ConToldo:
    """La escena del prusik con los tramos de su atado."""
    from ..dos_cuerdas_dibujo import reparto_video
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar(Xs, visible, fases, fallas, Co.piloto(), reparto_video(modelo)["pescador"], aviso)
