"""Dónde una cuerda se atraviesa a sí misma (u otra cuerda) de un cuadro al siguiente.

Una guía del video lleva la cuerda de un cuadro a otro. Si en ese movimiento un tramo pasa a
través de otro, el motor no lo deja (el contacto no se atraviesa): el tramo se queda trabado del otro
lado y el paso termina con cruces de más, aunque la pose final de la guía sea la de la ficha. Ningún
ajuste de alturas, tiempos o resortes lo arregla: hay que cambiar el camino de la guía (el prusik,
21 dic: el gorro atravesaba la vuelta vieja en el paso 3).

Esto lo busca con una detección continua de arista contra arista: cada tramo va en línea recta de un
cuadro al siguiente, y se atraviesan si en algún momento los dos segmentos se cortan. No tiene filtro
de ángulo: dos tramos casi paralelos que se pasan uno a través de otro también cuentan (la prueba de
`tests/test_dos_cuerdas.py` sobre el paso 3 del prusik no los veía).

Sirve para cualquier nudo, de una cuerda o de varias (`cortes`), y no lo importa nada del modelo ni
del video: no cambia la huella del caché.
"""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

VECINOS = 3        # tramos: los que están a esto o menos a lo largo de una misma cuerda no cuentan
CORTA = 0.02       # d: al cortarse, los dos segmentos quedan a menos de esto
MUESTRAS = 8       # en cuántos trozos se busca el cambio de lado entre los dos cuadros
NULO = 1e-6        # d: un tramo más corto que esto (nodos amontonados) no cuenta


@dataclass(frozen=True)
class Atraviesa:
    """El tramo i (del nodo i al i + 1) y el tramo j pasan uno a través del otro, en la fracción t del
    camino del cuadro de antes al de después, en `punto`."""
    i: int
    j: int
    t: float
    punto: tuple[float, float, float]


def _tramos(n: int, cortes) -> np.ndarray:
    """Los tramos de cuerda (su primer nodo): sin los que unen el final de una cuerda con la siguiente."""
    malos = set() if cortes is None else {int(c) - 1 for c in list(cortes)[1:-1]}
    return np.array([i for i in range(n - 1) if i not in malos], int)


def _cuerda(i: np.ndarray, cortes) -> np.ndarray:
    return np.zeros(len(i), int) if cortes is None else np.searchsorted(np.asarray(cortes), i, side="right") - 1


def distancia_tramos(p0, p1, q0, q1) -> np.ndarray:
    """La distancia entre los segmentos p0–p1 y q0–q1 (filas), sin largo cero (Ericson, «Real-Time Collision
    Detection», 5.1.9)."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0
    a, e = (d1 * d1).sum(1), (d2 * d2).sum(1)
    b, c, f = (d1 * d2).sum(1), (d1 * r).sum(1), (d2 * r).sum(1)
    den = a * e - b * b
    s = np.where(den > 1e-12 * a * e, np.clip((b * f - c * e) / np.where(den > 0, den, 1.0), 0.0, 1.0), 0.0)
    t = (b * s + f) / e
    s = np.where(t < 0, np.clip(-c / a, 0.0, 1.0), np.where(t > 1, np.clip((b - c) / a, 0.0, 1.0), s))
    t = np.clip(t, 0.0, 1.0)
    return np.linalg.norm(p0 + s[:, None] * d1 - (q0 + t[:, None] * d2), axis=1)


def _pares(X0, X1, tramos, cortes, vecinos: int, corta: float) -> np.ndarray:
    """Los pares de tramos que se pueden atravesar: cada punto de un tramo se mueve a lo más lo que se mueve la
    más movida de sus puntas, así que dos tramos que empiezan más lejos que lo que se mueven los dos juntos no se
    alcanzan a tocar."""
    L0 = np.linalg.norm(X0[tramos + 1] - X0[tramos], axis=1)
    L1 = np.linalg.norm(X1[tramos + 1] - X1[tramos], axis=1)
    tramos = tramos[(L0 > NULO) & (L1 > NULO)]
    if len(tramos) < 2:
        return np.zeros((0, 2), int)
    D = np.linalg.norm(X1 - X0, axis=1)
    mueve = np.maximum(D[tramos], D[tramos + 1])
    radio = 0.5 * np.maximum(np.linalg.norm(X0[tramos + 1] - X0[tramos], axis=1),
                             np.linalg.norm(X1[tramos + 1] - X1[tramos], axis=1)) + mueve
    M0 = 0.5 * (X0[tramos] + X0[tramos + 1])
    p = cKDTree(M0).query_pairs(2.0 * float(radio.max()) + corta, output_type="ndarray")
    if not len(p):
        return np.zeros((0, 2), int)
    a, b = p[:, 0], p[:, 1]
    p = p[np.linalg.norm(M0[a] - M0[b], axis=1) <= radio[a] + radio[b] + corta]
    i, j = tramos[p[:, 0]], tramos[p[:, 1]]
    i, j = np.minimum(i, j), np.maximum(i, j)
    lejos = (_cuerda(i, cortes) != _cuerda(j, cortes)) | (j - i > vecinos)
    i, j, mi, mj = i[lejos], j[lejos], mueve[p[lejos, 0]], mueve[p[lejos, 1]]
    d0 = distancia_tramos(X0[i], X0[i + 1], X0[j], X0[j + 1])
    alcanza = d0 <= mi + mj + corta
    return np.column_stack([i[alcanza], j[alcanza]])


def _triple(X0, X1, i, j, t):
    t = np.broadcast_to(np.asarray(t, float), i.shape)[:, None]

    def en(k):
        return X0[k] + t * (X1[k] - X0[k])
    p0, p1, q0, q1 = en(i), en(i + 1), en(j), en(j + 1)
    return np.einsum("ij,ij->i", np.cross(p1 - p0, q0 - p0), q1 - p0), (p0, p1, q0, q1)


def atraviesa(X0, X1, cortes=None, vecinos: int = VECINOS, corta: float = CORTA) -> list[Atraviesa]:
    """Los pares de tramos de X0 (nodos × 3) que se atraviesan al ir cada nodo en línea recta a X1. Con
    `cortes`, X tiene varias cuerdas seguidas (la k, de cortes[k] a cortes[k + 1]). Dos segmentos se
    atraviesan si sus cuatro puntas pasan a estar en un mismo plano (el producto triple cambia de signo)
    con los segmentos cortándose ahí; si solo se tocan de punta, no."""
    X0, X1 = np.asarray(X0, float), np.asarray(X1, float)
    if X0.shape != X1.shape:
        raise ValueError(f"los dos cuadros tienen distinta forma: {X0.shape} y {X1.shape}")
    pares = _pares(X0, X1, _tramos(len(X0), cortes), cortes, vecinos, corta)
    if not len(pares):
        return []
    i, j = pares[:, 0], pares[:, 1]
    ts = np.linspace(0.0, 1.0, MUESTRAS + 1)
    vals = [_triple(X0, X1, i, j, t)[0] for t in ts]
    out = {}
    for k in range(MUESTRAS):
        c = np.flatnonzero(np.sign(vals[k]) != np.sign(vals[k + 1]))
        if not len(c):
            continue
        ic, jc = i[c], j[c]
        lo, hi, flo = np.full(len(c), ts[k]), np.full(len(c), ts[k + 1]), vals[k][c]
        for _ in range(30):
            mid = 0.5 * (lo + hi)
            fm, _ = _triple(X0, X1, ic, jc, mid)
            mismo = np.sign(fm) == np.sign(flo)
            lo, flo, hi = np.where(mismo, mid, lo), np.where(mismo, fm, flo), np.where(mismo, hi, mid)
        _, (p0, p1, q0, q1) = _triple(X0, X1, ic, jc, lo)
        d1, d2, r = p1 - p0, q1 - q0, q0 - p0
        a11, a22, a12 = (d1 * d1).sum(1), (d2 * d2).sum(1), (d1 * d2).sum(1)
        den = np.maximum(a11 * a22 - a12 ** 2, 1e-14)
        s = ((r * d1).sum(1) * a22 - (r * d2).sum(1) * a12) / den
        u = ((r * d1).sum(1) * a12 - (r * d2).sum(1) * a11) / den
        P = p0 + np.clip(s, 0, 1)[:, None] * d1
        Q = q0 + np.clip(u, 0, 1)[:, None] * d2
        # Un corte justo en un nodo cuenta una vez: en el tramo que empieza en él.
        corte = (s >= 0) & (s < 1) & (u >= 0) & (u < 1) & (np.linalg.norm(P - Q, axis=1) < corta)
        for q in np.flatnonzero(corte):
            clave = (int(ic[q]), int(jc[q]))
            if clave not in out:
                out[clave] = Atraviesa(clave[0], clave[1], float(lo[q]), tuple(float(v) for v in P[q]))
    return sorted(out.values(), key=lambda a: (a.t, a.i, a.j))


def en_la_guia(cuadros, cortes=None, guiados: bool = True, **kw) -> list[tuple[int, Atraviesa]]:
    """Lo que se atraviesa entre cada cuadro de una guía (`CuadroGuia`, con G y k, o arreglos de nodos × 3)
    y el siguiente: (el número del cuadro de después, Atraviesa). Con `guiados`, solo cuenta si cada uno de
    los dos tramos tiene algún nodo con resorte (k > 0) en el cuadro de después: lo suelto no sigue a la guía,
    y su camino ahí no se le pide al motor. Un nodo que se toma de nuevo cuenta: el resorte lo lleva a su lugar
    en la guía, y si ese lugar queda al otro lado de un tramo, lo engancha (el prusik 3, cuadro 154). Los tramos
    de largo cero (nodos sueltos amontonados en la guía) no cuentan."""
    out = []
    previo = None
    for f, c in enumerate(cuadros):
        X = np.asarray(getattr(c, "G", c), float)
        k = getattr(c, "k", None)
        k = None if k is None else np.asarray(k, float)
        if previo is not None and len(previo) == len(X):
            for a in atraviesa(previo, X, cortes, **kw):
                if guiados and k is not None:
                    kk = k
                    if not (max(kk[a.i], kk[a.i + 1]) > 0 and max(kk[a.j], kk[a.j + 1]) > 0):
                        continue
                out.append((f, a))
        previo = X
    return out


# ==========================================================================
# Los triángulos alternados (no-atan, 21 dic)
# ==========================================================================
# Tres tramos que se cruzan de a dos forman un triángulo, visto desde arriba. Si los encimas van en ciclo (a
# sobre b, b sobre c y c sobre a), el triángulo no se puede cerrar: para juntar los tres cruces en un punto, una
# cuerda tiene que atravesar a otra, y no hay alturas que lo cumplan (`nudos.animar.alturas`, con más pasadas,
# se dispara; con las de siempre, el orden cambia de un cuadro a otro y la cuerda se atraviesa). Una guía que
# cierra un triángulo así tiene que llevar el tramo por otro camino o en otro orden: en la silla de bombero 4 y
# en el as de guía español 4 y 6. Lo encima de cada cruce es el que la guía le pide a `alturas`, no el que
# resulta: por eso se buscan con `cruces_de_alturas`.
CERCA_TRIANGULO = 1.5   # d: tres cruces a menos de esto entre sí, vistos desde arriba, forman un triángulo cerrado
MISMO_TRAMO = 3.0       # d: dos pasadas a menos de esto a lo largo de la cuerda son del mismo tramo


@dataclass(frozen=True)
class Triangulo:
    """Tres tramos (σ de una de sus pasadas) con los encimas en ciclo: a va sobre b, b sobre c y c sobre a,
    con los tres cruces cerca de `punto` (visto desde arriba)."""
    a: float
    b: float
    c: float
    punto: tuple[float, float]


def triangulos(X, h: float, cruces, cerca: float = CERCA_TRIANGULO,
               mismo: float = MISMO_TRAMO) -> list[Triangulo]:
    """Los triángulos alternados de un cuadro: X (nodos × 3, cada h) y sus cruces, cada uno (sa, sb, encima)
    con `encima` si va encima el tramo de sa, o como los recibe `alturas` (sa, sb, seno, encima, peso): los de
    peso menor que 1, que todavía se preparan, no cuentan."""
    X = np.asarray(X, float)
    s = np.arange(len(X)) * h
    cs = []
    for c in cruces:
        sa, sb, enc = (c[0], c[1], c[2]) if len(c) == 3 else (c[0], c[1], c[3])
        if len(c) == 5 and c[4] < 1.0:
            continue
        so, su = (sa, sb) if enc else (sb, sa)
        cs.append((float(so), float(su), np.array([np.interp(sa, s, X[:, 0]), np.interp(sa, s, X[:, 1])])))
    out = []
    for p in range(len(cs)):
        for q in range(p + 1, len(cs)):
            if np.linalg.norm(cs[p][2] - cs[q][2]) > cerca:
                continue
            for r in range(q + 1, len(cs)):
                tres = (cs[p], cs[q], cs[r])
                if max(np.linalg.norm(x[2] - y[2]) for x, y in ((cs[p], cs[r]), (cs[q], cs[r]))) > cerca:
                    continue
                # En ciclo: el tramo de encima de cada cruce va debajo en uno solo de los otros dos, y encima en
                # ninguno de ellos.
                if all(sum(abs(x[0] - y[1]) < mismo for y in tres) == 1
                       and sum(abs(x[0] - y[0]) < mismo for y in tres) == 1 for x in tres):
                    centro = np.mean([x[2] for x in tres], axis=0)
                    out.append(Triangulo(tres[0][0], tres[1][0], tres[2][0], (float(centro[0]), float(centro[1]))))
    return out


def triangulos_en_la_guia(registro, h: float, **kw) -> list[tuple[int, Triangulo]]:
    """Los triángulos alternados de una guía, de lo que guardó `cruces_de_alturas` mientras se armaba: (número de
    la llamada a `alturas`, Triangulo). En `_tramo_largo_firme`, la llamada k es el cuadro k de la guía."""
    out = []
    for f, (G, cr) in enumerate(registro):
        out += [(f, t) for t in triangulos(G, h, cr, **kw)]
    return out


@contextmanager
def cruces_de_alturas():
    """Mientras dura, guarda lo que recibe cada llamada a `nudos.animar.alturas`: (G, cruces), en orden; G es el
    cuadro antes de sus alturas. No cambia nada de animar: la función de siempre vuelve al salir."""
    from . import animar
    guardado = []
    original = animar.alturas

    def alturas(G, h, cruces, holgura=None):
        guardado.append((np.array(G, float), list(cruces)))
        return original(G, h, cruces, holgura)
    animar.alturas = alturas
    try:
        yield guardado
    finally:
        animar.alturas = original
