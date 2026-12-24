"""«En la práctica» de la presilla de alondra: la linterna en la entrada de la tienda (`linterna-en-la-entrada`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`, y su diseño, `D:/nudos/escenas-33/presilla-y-cola.md`):
1. **Los pasos y el apretado,** en el palo de la entrada, a 1,1 m: el atado del video puesto en el palo con la matriz
   de la copia del lugar (`lugares._poner_presilla`: el poste de la ficha es el palo, las patas salen hacia +x y la cara
   mira hacia −y), con sus dos patas cayendo (`puesto.caer`).
2. **Colgar,** a velocidad real:
   - **traer** (`TRAER`): una mano sube la linterna desde la tierra, junto al palo, hasta `ALZA` más arriba de donde
     cuelga, con la barra del asa entre las dos patas;
   - **pasar** (`PASAR`): las dos patas bajan, por debajo de la barra, hasta juntarse: el anillo de la copia del lugar
     (`lugares.cordon_bajo_la_barra`). Lo que les falta de largo sale de la mano;
   - **cargar,** con el motor (`colgar`): la mano suelta la linterna y su peso (`PESO`) tensa el cordón; la presilla
     no se mueve;
   - **quieta** (`QUIETA`).

La pieza: la cuerda del nudo, sin sus patas (lo que está a menos de `ENTRA` de su centro), en `X`, y las patas en
`cuerdas`: «pata-1» (desde el principio del nudo hacia afuera) y «pata-2» (desde su final), con NaN en los nodos que
todavía están en la mano. La linterna, en `movimientos` (sobre su lugar en la tienda).
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "linterna-en-la-entrada"
ENTRA = 3.0              # d: el nudo, sin sus patas. Con los 6 de `lugares.PRESILLA_ENTRA` quedaba quieto un trozo de cada pata y
                         # hacía un codo donde empezaba a colgar (Gabriel, 23 dic)
TRAER = 1.2              # s
PASAR = 0.6              # s
QUIETA = 2.0             # s
ALZA = 3.0               # d: lo que la mano sube la linterna sobre donde cuelga
AFUERA = 8.0             # d: lo que se aparta del palo mientras sube
PESO = 8.0               # N: una linterna de 6 V con su pila, unos 800 g (sin medir: Gabriel puede dar la suya)
MANO_BAJA = 3.0          # d: las asas del cordón que baja a la barra (las de la copia del lugar)
Z = np.array([0.0, 0.0, 1.0])


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def matriz(palo: dict, alto: float, zc: float) -> np.ndarray:
    """La de la copia del lugar (`lugares._poner_presilla`)."""
    R = np.column_stack([Z, [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])
    return P.matriz(R, np.array([palo["a"][0], palo["a"][1], alto]) - zc * R[:, 2])


def _traslado(v) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = v
    return M


def _relleno(T, n: int) -> np.ndarray:
    out = np.full((n, 3), np.nan)
    T = np.asarray(T, float)
    out[:len(T)] = T
    return out


def anillo(core, V) -> tuple[np.ndarray, np.ndarray]:
    """Lo que hacen las patas en el lugar: de la punta del nudo (`core`) bajan a la barra, pasan por debajo (`V`) y se
    juntan en su medio. Da (pata-1, pata-2), cada una desde el nudo; como el lugar, por el lado en que se separan más."""
    sale_1 = P.salida(core, 0, -1, nodos=2)
    sale_2 = P.salida(core, len(core) - 1, +1, nodos=2)
    mejor = None
    for W in (V, V[::-1]):
        baja = P.curva(core[-1], sale_2, W[0], P.salida(W, 0, +1, nodos=3), mano=MANO_BAJA, n=120)
        sube = P.curva(core[0], sale_1, W[-1], P.salida(W, len(W) - 1, -1, nodos=3), mano=MANO_BAJA, n=120)
        aparte = float(np.linalg.norm(baja[20:-20, None] - sube[None, 20:-20], axis=-1).min())
        if mejor is None or aparte > mejor[0]:
            m = len(W) // 2
            mejor = (aparte, P.unir(sube, W[::-1][:len(W) - m]), P.unir(baja, W[:m + 1]))
    return mejor[1], mejor[2]


def holgada(pata, n_barra: int) -> np.ndarray:
    """La pata (del nudo a la barra y por debajo de ella, con sus últimos `n_barra` // 2 + 1 puntos en la barra) con la
    linterna alzada ALZA: lo de la barra sube ALZA, y lo que baja a ella se abre hacia su lado (el de la punta de la
    barra por donde entra, desde el medio) lo que haga falta para que la pata siga midiendo lo mismo; al soltar la
    linterna, su peso la deja como estaba."""
    pata = np.asarray(pata, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pata, axis=0), axis=1))])
    entra = len(pata) - (n_barra // 2 + 1)
    Ld = s[entra]                               # lo que baja hasta la barra
    lado = pata[entra] - pata[-1]
    lado[2] = 0.0
    lado /= np.linalg.norm(lado)
    u = np.clip(s / Ld, 0.0, 1.0)
    sube = ALZA * P.suave(u)[:, None] * Z
    bulto = (np.sin(math.pi * u) ** 2)[:, None] * np.asarray(lado, float)
    meta = P.largo(pata)
    a, b = 0.0, 20.0
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if P.largo(pata + sube + m * bulto) < meta else (a, m)
    return pata + sube + (a + b) / 2 * bulto


def armar(Xs: list, fases: dict, fallas: list, palo: dict, alto: float, zc: float, linterna: dict, h: float,
          colgar=None, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas), el palo de la
    entrada (`palo`, sus datos), la presilla a `alto`, la linterna (sus datos en la tienda) y los nodos cada h. `colgar`
    es la pieza 2 (`colgar.colgar`); se puede cambiar en las pruebas."""
    from .. import lugares as L
    from .colgar import colgar as colgar_motor, debajo
    colgar = colgar or colgar_motor
    M = matriz(palo, alto, zc)
    Xf = np.asarray(Xs[-1], float)
    centro = P.en_el_mundo(M, L.nucleo(Xf))
    i0, i1 = P.cortes(Xf, radio=ENTRA)
    n_atado = len(Xs)
    caidos = {}

    def mundo(i):
        if i not in caidos:
            caidos[i] = P.caer(P.en_el_mundo(M, np.asarray(Xs[i], float)), centro)
        return caidos[i]

    # La línea de tiempo de colgar.
    t = {}
    f = n_atado - 1
    for nombre, dura in (("traer", TRAER), ("pasar", PASAR)):
        t[nombre] = (f, f + _q(dura))
        f = t[nombre][1]

    # Las patas: como caen al final del atado (A) y como quedan bajo la barra, con la linterna alzada (B).
    W = mundo(n_atado - 1)
    core = W[i0:i1 + 1]
    V = L.cordon_bajo_la_barra(linterna)
    A = (W[:i0 + 1][::-1], W[i1:])
    abajo = anillo(core, V)               # como quedan colgadas: las del lugar
    B = tuple(holgada(p, len(V)) for p in abajo)
    n_p = max(int(math.ceil(1.1 * max(P.largo(a), P.largo(b)) / h)) + 2 for a, b in zip(A, B))

    def patas(W):
        return _relleno(W[:i0 + 1][::-1], n_p), _relleno(W[i1:], n_p)

    X, pata = [], ([], [])
    for fr in range(t["pasar"][0]):
        W = mundo(min(fr, n_atado - 1))
        X.append(W[i0:i1 + 1])
        for k, p in enumerate(patas(W)):
            pata[k].append(p)
    a, b = t["pasar"]
    for fr in range(a, b + 1):
        w = float(P.suave((fr - a) / max(b - a, 1)))
        X.append(core)
        for k in range(2):
            # La pata sale de la mano siguiendo su camino: crece desde el nudo, y su forma va de la que tenía a esa.
            ell = P.largo(A[k]) + (P.largo(B[k]) - P.largo(A[k])) * w
            if P.largo(A[k]) < 3 * h:     # no había pata: crece por su camino, sin cambiar de forma
                pata[k].append(P.repartir(P.prefijo(B[k], max(ell, 1e-6)), h, n_p))
            else:
                pata[k].append(P.mezcla(A[k], P.prefijo(B[k], ell), w, h, n_p))

    # Cargar, con el motor: el anillo de la punta de la pata 2 (por la barra) a la de la pata 1.
    p1, p2 = (np.asarray(p[-1])[np.all(np.isfinite(p[-1]), axis=1)] for p in pata)
    k2 = len(p2)
    ring = np.vstack([p2, p1[::-1][1:]])
    nodos = debajo(ring, V + ALZA * Z)
    aviso(f"  colgar: {len(ring)} nodos, {len(nodos)} bajo la barra, {PESO:.0f} N")
    col = colgar(ring, nodos, PESO, ALZA + 3.0)
    for x in col.X[1:]:
        x = np.asarray(x, float)
        X.append(core)
        pata[1].append(_relleno(x[:k2], n_p))
        pata[0].append(_relleno(x[k2 - 1:][::-1], n_p))
    t["cargar"] = (b, b + len(col.X) - 1)
    f = t["cargar"][1]
    t["quieta"] = (f, f + _q(QUIETA))
    for _ in range(_q(QUIETA)):
        X.append(core)
        for k in range(2):
            pata[k].append(pata[k][-1])
    F = len(X)
    fases = dict(fases)
    fases["colgar"] = (n_atado - 1, F - 1)
    cuerdas = {f"pata-{k + 1}": {"desde": 0, "pos": np.asarray(pata[k])} for k in range(2)}

    # La linterna, sobre su lugar en la tienda: en la tierra junto al palo, la mano la sube a ALZA sobre donde cuelga
    # (apartándola del palo a medio camino) y al soltarla baja lo que da el cordón.
    suelo = -_mas_bajo(linterna)
    mov = np.empty((F, 4, 4))
    a0, a1 = t["traer"]
    c0 = t["cargar"][0]
    for fr in range(F):
        if fr <= a0:
            v = [0.0, 0.0, suelo]
        elif fr <= a1:
            u = (fr - a0) / max(a1 - a0, 1)
            s = float(P.suave(u))
            v = [AFUERA * math.sin(math.pi * s), 0.0, (1 - s) * suelo + s * ALZA]
        elif fr <= c0:
            v = [0.0, 0.0, ALZA]
        else:
            v = [0.0, 0.0, ALZA - col.baja[min(fr - c0, len(col.baja) - 1)]]
        mov[fr] = _traslado(v)

    fallas = list(fallas) + [f"colgar: {x}" for x in col.fallas]
    fallas += juntas(X, cuerdas, F, desde=t["cargar"][0])
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("pata-1", True), ("X", False), ("pata-2", False)], cerrada=True,
                                   atado=t["pasar"][0])
    fallas += con_quiebre
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "colgar": col.medidas,
               "baja": col.medidas["baja"], "queda": round(ALZA - col.baja[-1], 2),
               "quiebre": max(a for n, (a, _) in peor.items() if not n.endswith(P.EN_EL_ATADO)), "quiebres": peor,
               "linea": {k: list(v) for k, v in t.items()}}
    return Escena33(X, fases, fallas, medidas, cuerdas, {"linterna": mov}, {"linterna": linterna})


def _mas_bajo(linterna: dict) -> float:
    """La altura de lo más bajo de la caja de la linterna en su lugar."""
    from ..lugares import LINTERNA_CAJA, _giro_de_modelo
    R = _giro_de_modelo(linterna["giro"], linterna["inclina"])
    esquinas = np.array([[x, y, z] for x in LINTERNA_CAJA[0] for y in LINTERNA_CAJA[1] for z in LINTERNA_CAJA[2]])
    return float((esquinas @ R.T + np.asarray(linterna["en"], float))[:, 2].min())


JUNTA = 0.05             # d: lo más que se separan dos cuerdas donde se tocan


def juntas(X, cuerdas: dict, F: int, desde: int) -> list[str]:
    """Que cada pata empiece en su punta del nudo, en cada cuadro, y que las dos se junten bajo la barra desde el
    cuadro `desde` (al cargar)."""
    fallas = []
    for k, i in ((1, 0), (2, -1)):
        pos = cuerdas[f"pata-{k}"]["pos"]
        for fr in range(F):
            if np.linalg.norm(pos[fr][0] - np.asarray(X[fr])[i]) > JUNTA:
                fallas.append(f"pata-{k}: en el cuadro {fr} no empieza en el nudo")
                break

    def ultimo(T):
        return T[np.flatnonzero(np.all(np.isfinite(T), axis=1))[-1]]

    for fr in range(desde, F):
        if np.linalg.norm(ultimo(cuerdas["pata-1"]["pos"][fr]) - ultimo(cuerdas["pata-2"]["pos"][fr])) > JUNTA:
            fallas.append(f"las patas no se juntan bajo la barra en el cuadro {fr}")
            break
    return fallas


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la presilla con los tramos del atado del video (`video.atar`)."""
    from ..anfitrion import Poste
    from .. import lugares as L
    l = L.lugar("tienda")
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    return armar(Xs, fases, fallas, l.objeto("palo-adelante").datos, L.PRESILLA_ALTO, Poste(spec.anfitrion).zc,
                 l.objeto("linterna").datos, h, aviso=aviso)
