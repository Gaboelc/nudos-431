"""«En la práctica» del amarre trípode: se ata acostado, se para, se abren las patas y la olla se llena
(`tripode-del-fogon`).

En el fogón (`lugares.fogon`), el trípode está parado sobre el fuego, con la copia del amarre en las patas abiertas
(`lugares.tripode_abierto`) y la olla colgada de su cadena. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** («paso 1» a «paso 6»), con los tres palos juntos y acostados en la tierra, como en la ficha: al lado
   del fogón, hacia afuera desde el pie de la pata 2, para que la toma de cerca los vea de costado. Los palos se
   apoyan en las vueltas del amarre. «paso 6» es el ballestrinque de cierre entero: los pasos 6 y 7 de la ficha y el
   apretar.
2. **Parar el trípode** («paso 7»): los tres palos juntos se levantan sobre el pie de la pata 2 hasta quedar como esa
   pata; después las otras dos se abren, girando alrededor del amarre, hasta sus pies: las dos de afuera se cruzan
   bajo el amarre y la del medio va hacia el otro lado. Mientras se abren, la cuerda pasa a la copia del lugar.
   Al final, la cadena con la olla baja desde arriba hasta su lugar.
3. **Llenar** («llenar»): la olla se llena (`datos["agua"]`, de 0 a 1); el amarre no cede.

La cuerda va en `X`; las patas, la cadena, el gancho y la olla, en `movimientos`; dónde está el amarre en cada
cuadro, en `datos["junta"]` (las tomas de cerca lo siguen mientras está acostado).
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "tripode-del-fogon"
Z = np.array([0.0, 0.0, 1.0])
PATA_PIE = 2            # la pata sobre la que se para el trípode: hacia afuera de su pie no hay nada en el fogón
LEVANTA = 1.8           # s: los palos juntos, de acostados a parados
ABRE = 1.6              # s: las patas se abren
CUELGA = 1.0            # s: la cadena con la olla baja a su lugar
QUIETO = 0.3            # s: entre una cosa y otra
LLENA = 5.0             # s: la olla se llena
CUELGA_SUBE = 190.0     # d: de dónde baja la cadena con la olla: de fuera del cuadro (con 150 aparecía dentro)
LEJOS = -3000.0         # d: dónde espera la olla hasta que baja (fuera de todo cuadro)
RADIO = 0.5             # d: el de la cuerda, que se apoya en la tierra
SUAVE_SUELO = 1.0       # d: lo que se redondea la cuerda donde llega a la tierra
COLGADO = ("cadena", "gancho", "olla-asa", "olla")
RELAJA = 30             # las vueltas de la relajación de la cuerda en cada cuadro mientras se abren las patas


def _rodrigues(eje, ang: float) -> np.ndarray:
    e = np.asarray(eje, float)
    e = e / np.linalg.norm(e)
    K = np.array([[0.0, -e[2], e[1]], [e[2], 0.0, -e[0]], [-e[1], e[0], 0.0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


def _log(R) -> tuple[np.ndarray, float]:
    """El eje y el ángulo del giro R."""
    ang = math.acos(float(np.clip((np.trace(R) - 1) / 2, -1.0, 1.0)))
    if ang < 1e-9:
        return Z.copy(), 0.0
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    if np.linalg.norm(v) < 1e-6:            # 180°: el eje, de la diagonal
        k = int(np.argmax(np.diag(R)))
        v = (R[:, k] + np.eye(3)[k]) / 2
    return v / np.linalg.norm(v), ang


def entre(Ra, Rb, s: float) -> np.ndarray:
    """El giro a la fracción s del camino más corto de Ra a Rb."""
    eje, ang = _log(Rb @ Ra.T)
    return _rodrigues(eje, s * ang) @ Ra


def _matriz(R, t) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3], M[:3, 3] = R, t
    return M


def _aplicar(M, X) -> np.ndarray:
    return np.asarray(X, float) @ M[:3, :3].T + M[:3, 3]


def suelo_de_la_ficha(X, ys, zc: float, rb: float) -> float:
    """Dónde queda la tierra en la ficha, con los palos acostados: bajo lo más bajo de la cuerda junto a los palos
    (las vueltas de abajo), que es donde se apoyan."""
    X = np.asarray(X, float)
    d = np.min([np.hypot(X[:, 1] - y, X[:, 2] - zc) for y in ys], axis=0)
    return float(X[d < rb + 2 * RADIO, 2].min() - RADIO)


def al_suelo(X, g: float) -> np.ndarray:
    """La cuerda en la ficha, sin pasar bajo la tierra (z = g): lo que baja de g + RADIO se queda encima, con la
    esquina redondeada."""
    X = np.array(X, float)
    z0, k = g + RADIO, SUAVE_SUELO
    u = (X[:, 2] - z0) / k
    bajo = u < 1.0
    X[bajo, 2] = z0 + k * np.exp(u[bajo] - 1.0)     # sigue a z con la misma pendiente en z0 + k
    return X


def relajada(Y, vueltas: int = RELAJA) -> np.ndarray:
    """La cuerda con la curva mínima de la relajación de las fichas (`nudos/libre._limitar_curva`, como
    `lugares.tripode_abierto`): solo se mueve donde dobla de más. Sin los largos ni los choques: en medio de la mezcla
    hay tramos estirados y la cuerda puede pasar por sí misma unos cuadros, y emparejarlos o separarla ahí la
    doblaría en zigzag."""
    from ..libre import Reparto, _limitar_curva
    Y = np.array(Y, float)
    h = P.largo(Y) / (len(Y) - 1)
    rep = Reparto.una(len(Y))
    libre = np.ones(len(Y), bool)
    for _ in range(vueltas):
        _limitar_curva(Y, h, libre, rmin=1.1, ganancia=0.35, grosor=rep.grosor, interior=rep.interior)
    return Y


def pesos(X, ys, zc: float, mezcla: float) -> np.ndarray:
    """Cuánto sigue cada punto a cada palo (`lugares.tripode_abierto`)."""
    X = np.asarray(X, float)
    d = np.stack([np.hypot(X[:, 1] - y, X[:, 2] - zc) for y in ys], axis=1)
    w = np.exp(-(d - d.min(axis=1, keepdims=True)) / mezcla)
    return w / w.sum(axis=1, keepdims=True)


def armar(Xs, fases, fallas, tripode: dict, copia, ys, zc: float, rb: float, mezcla: float,
          aviso=print, visible=None, h: float = 0.2) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha), las patas del lugar (`lugares.patas_del_tripode`) y
    `copia`, la cuerda en las patas abiertas (la del lugar). `visible`, hasta dónde se ve la cuerda en cada cuadro del
    atado, con sus nodos cada h."""
    Xs = [np.asarray(x, float) for x in Xs]
    n_atado = len(Xs)
    patas = tripode["patas"]
    M_fin = [np.asarray(p["M"], float) for p in patas]
    O = np.asarray(tripode["centro"], float)
    k = PATA_PIE
    pie = np.asarray(patas[k]["pie"], float)
    # Dónde está el pie de cada pata en la ficha (en su eje).
    x_pie = [float((np.linalg.inv(M) @ [*p["pie"], 1.0])[0]) for M, p in zip(M_fin, patas)]
    g = suelo_de_la_ficha(Xs[-1], ys, zc, rb)

    # Acostados: la ficha con su tierra en la del lugar, las puntas de arriba de los palos hacia afuera del pie.
    d = pie.copy()
    d[2] = 0.0
    d /= np.linalg.norm(d)
    R_l = np.column_stack([-d, np.cross(Z, -d), Z])
    fijo = np.array([x_pie[k], ys[k], zc])
    M_l = _matriz(R_l, pie + (zc - g) * Z - R_l @ fijo)

    def levantado(s: float) -> np.ndarray:
        R = entre(R_l, M_fin[k][:3, :3], s)
        return _matriz(R, pie + (1 - s) * (zc - g) * Z - R @ fijo)

    def abierta(i: int, s: float) -> np.ndarray:
        """La pata i a la fracción s de abrirse: gira alrededor del eje vertical del amarre, de la pata k a la suya."""
        M0, M1 = M_fin[k], M_fin[i]
        c = np.array([0.0, ys[i], zc])
        a0 = M0[:3, :3] @ (np.array([x_pie[i], ys[i], zc]) - c)
        a1 = M1[:3, :3] @ (np.array([x_pie[i], ys[i], zc]) - c)
        phi = math.atan2(a0[0] * a1[1] - a0[1] * a1[0], a0[0] * a1[0] + a0[1] * a1[1])
        Rz = _rodrigues(Z, phi * s)
        resto = (_rodrigues(Z, phi) @ M0[:3, :3]).T @ M1[:3, :3]
        R = Rz @ M0[:3, :3] @ entre(np.eye(3), resto, s)
        pc0 = _aplicar(M0, c)
        fin = O + _rodrigues(Z, phi) @ (pc0 - O)
        pc = O + Rz @ (pc0 - O) + s * (_aplicar(M1, c) - fin)
        return _matriz(R, pc - R @ c)

    Xc = al_suelo(Xs[-1], g)
    W = pesos(Xs[-1], ys, zc, mezcla)

    Y_fin = np.asarray(copia, float)
    # La copia, vista desde cada pata: mientras se abren, cada pata lleva su parte de la cuerda de la ficha a la copia.
    Y_pata = [_aplicar(np.linalg.inv(M), Y_fin) for M in M_fin]

    def mapa(Ms, s: float) -> np.ndarray:
        return sum(W[:, [i]] * _aplicar(M, (1 - s) * Xc + s * Y_pata[i]) for i, M in enumerate(Ms))

    F_ = P.FPS
    n_lev, n_abre, n_cuelga, n_q, n_llena = (int(round(v * F_)) for v in (LEVANTA, ABRE, CUELGA, QUIETO, LLENA))
    X = [_aplicar(M_l, al_suelo(x, g)) for x in Xs]
    Ms = [[M_l] * 3 for _ in Xs]
    for f in range(1, n_lev + 1):
        M = levantado(float(P.suave(f / n_lev)))
        X.append(_aplicar(M, Xc))
        Ms.append([M] * 3)
    for _ in range(n_q):
        X.append(X[-1])
        Ms.append(Ms[-1])
    inicio_abre = len(X)
    for f in range(1, n_abre + 1):
        s = float(P.suave(f / n_abre))
        M3 = [abierta(i, s) for i in range(3)]
        B = mapa(M3, s)
        # En medio del camino, la mezcla de las patas dobla y estira la cuerda: se relaja (nada en las puntas).
        X.append(B + 4 * s * (1 - s) * (relajada(B) - B))
        Ms.append(M3)
    fin_abre = len(X)
    for _ in range(n_q):
        X.append(X[-1])
        Ms.append(Ms[-1])
    sale = len(X)
    for _ in range(n_cuelga + n_q):
        X.append(X[-1])
        Ms.append(Ms[-1])
    llena0 = len(X) - 1
    for _ in range(n_llena):
        X.append(X[-1])
        Ms.append(Ms[-1])
    F = len(X)

    fases_out = {f"paso {i}": fases[f"paso {i}"] for i in range(1, 6)}
    fases_out["paso 6"] = (fases["paso 6"][0], fases["apretar"][1])
    fases_out["paso 7"] = (n_atado - 1, llena0)
    fases_out["llenar"] = (llena0, F - 1)

    movimientos = {}
    for i, M1 in enumerate(M_fin):
        inv = np.linalg.inv(M1)
        movimientos[f"pata-{i}"] = np.stack([m[i] @ inv for m in Ms])
    for nombre in COLGADO:
        m = np.repeat(np.eye(4)[None], F, axis=0)
        m[:sale + 1, 2, 3] = LEJOS
        for f in range(sale + 1, sale + n_cuelga + 1):
            m[f, 2, 3] = CUELGA_SUBE * (1 - float(P.suave((f - sale) / n_cuelga)))
        movimientos[nombre] = m
    agua = np.zeros(F)
    agua[llena0:] = P.suave(np.linspace(0.0, 1.0, F - llena0))
    centro = np.array([0.0, 0.0, zc])
    junta = np.array([np.mean([_aplicar(m[i], centro + [0.0, ys[i], 0.0]) for i in range(3)], axis=0) for m in Ms])

    # Medidas: lo que estira la cuerda mientras pasa a la copia, y lo más cerca que pasan dos patas (sus ejes).
    largo0 = P.largo(Xc)
    estira = max(abs(P.largo(x) / largo0 - 1) for x in X[inicio_abre:fin_abre + 1])

    def eje(M, i):
        return _aplicar(M, np.array([[x_pie[i] - 200.0, ys[i], zc], [x_pie[i], ys[i], zc]]))

    def cerca(A, B):
        s = np.linspace(0, 1, 41)[:, None]
        pa_, pb = A[0] + s * (A[1] - A[0]), B[0] + s * (B[1] - B[0])
        return float(np.min(np.linalg.norm(pa_[:, None] - pb[None], axis=2)))

    patas_cerca = min(cerca(eje(Ms[f][i], i), eje(Ms[f][j], j)) for f in range(inicio_abre + 4, fin_abre + 1)
                      for i, j in ((0, 1), (0, 2), (1, 2)))
    bajo = min(float(_aplicar(m[i], np.array([[x_pie[i], ys[i], zc]]))[0, 2]) for m in Ms[n_atado:] for i in range(3))
    # También mientras se ata: la tierra cambia la cuerda del atado donde llega a ella (`al_suelo`).
    if visible is not None:
        visible = list(visible) + [visible[-1]] * (F - n_atado)
    e = Escena33(X, fases_out, [], {}, movimientos=movimientos, datos={"junta": junta, "agua": agua}, visible=visible,
                 h=h)
    con_quiebre, peor = P.quiebres([e.cuerda(f) for f in range(F)], {}, F, [("X", False)])
    e.fallas = list(fallas) + con_quiebre
    e.medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "suelo_en_la_ficha": round(g, 2), "estira_al_abrir": round(estira, 3),
               "patas_mas_cerca": round(patas_cerca, 2), "pie_mas_bajo": round(bajo, 2),
               "copia_al_final": round(float(np.abs(X[-1] - Y_fin).max()), 4),
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    return e


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del amarre trípode con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    l = L.lugar("fogon")
    p = next(q for nombre, slug, q in l.nudos if slug == spec.slug)
    tripode = L.patas_del_tripode(p["frente"])
    pa = L._palos_de_la_ficha(spec.slug)
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    aviso("  la cuerda en las patas abiertas (la copia del lugar, unos 15 s)")
    copia = L.tripode_abierto(np.asarray(Xs[-1], float), tripode, h, pa)
    return armar(Xs, fases, fallas, tripode, copia, pa.ys, pa.zc, pa.rb, L.TRIPODE_MEZCLA, aviso=aviso,
                 visible=visible, h=h)
