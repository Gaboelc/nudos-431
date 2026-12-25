"""Cómo se mueve la cuerda en los pasos 2 y 3 de la cabeza de turco en el video, por una posición intermedia.

Entre las poses de `poses_turco`, la guía de siempre (`animar.py`) ataba los cuatro pasos sin fallas, pero en dos no se movía como
la llevaría una mano (24 dic):

- En el 2, las dos gazas crecen y se encaraman mientras el chicote pasa por el firme. Todo a la vez, las gazas se arrugaban. Aquí
  el chicote rodea primero el firme con las gazas quietas: por detrás, dobla y vuelve por delante, como dice la voz. Después, al
  cerrar, crecen, y la derecha se mete debajo de la izquierda.
- En el 3, el chicote volvía cruzado con su propia cola, y al tirar quedaba un rollo pequeño junto al nudo. Aquí deja un seno ancho
  a la derecha, sin cruzarse, y ese seno se cierra al final.

Va aparte de `animar.py`, que está en la huella de los atados.
"""
from __future__ import annotations

import dataclasses
import math
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import CubicHermiteSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq
from scipy.spatial import cKDTree

from . import animar as an
from .cruces import encontrar_cruces

MESA = 0.55          # d: la altura de la cuerda acostada, en las poses del video
SALE = 82.0          # d: donde empieza el chicote de la intermedia del 2, después de la segunda gaza
FIRME = 47.0         # d: hasta aquí es el firme, antes de la primera gaza
VUELTA = 2.2         # d: el radio con que el chicote rodea el firme
COLA = -80.0         # grados: hacia dónde sale la cola de la intermedia del 2: así, la bolsa con que llega la punta no la cruza
SE_VE = 12.0         # d: la cola que se ve después de esa vuelta
LEJOS = 7.0          # la cola de más allá va hasta así de más rápido que VEL_TIRAR, como la que gira en `animar._tramo_largo_barrido`
ESTADOS = 60         # en cuántos estados se cierra
SENO = (113.0, 123.0, 7.0, 2.4)     # d: de dónde a dónde de la pose 3 va el seno de su intermedia, lo que sale derecho y su radio


# --------------------------------------------------------------------------
# Las posiciones intermedias
# --------------------------------------------------------------------------
def _giros(X) -> np.ndarray:
    """Hacia dónde va la cuerda en cada nodo, vista desde arriba (radianes, sin saltos)."""
    d = np.gradient(np.asarray(X)[:, :2], axis=0)
    return np.unwrap(np.arctan2(d[:, 1], d[:, 0]))


def _sigue(X, a: int, giros, N: int, h: float) -> np.ndarray:
    """La cuerda X hasta el nodo a y, de ahí, acostada por `giros`: (largo, grados que dobla). Después sigue derecho hasta N nodos."""
    fino = 8
    k = np.zeros((N - 1 - a) * fino)
    i = 0
    for largo, grados in giros:
        n = max(1, round(largo * fino / h))
        k[i:i + n] = math.radians(grados) / n
        i += n
    k = gaussian_filter1d(k, 0.5 * fino / h, mode="constant")
    th = math.atan2(*(X[a, 1::-1] - X[a - 1, 1::-1])) + np.cumsum(k)
    P = X[a, :2] + np.cumsum(np.column_stack([np.cos(th), np.sin(th)]) * h / fino, axis=0)
    return np.vstack([X[:a + 1], np.column_stack([P[fino - 1::fino], np.full(N - 1 - a, MESA)])])


def _sube(X, h: float, encima, mide) -> np.ndarray:
    """La cuerda X con lo que pasa por encima ya subido, sin alargarse: `encima(sa, sb)` dice si va encima lo de antes (sa < sb)."""
    X = X.copy()
    X[:, 2] = an.alturas(X, h, [(c.sa, c.sb, c.seno, encima(c.sa, c.sb), 1.0) for c in encontrar_cruces(X, h)])
    return _a_largo(X, h, _mide(mide))


def _mide(X) -> np.ndarray:
    """Cuánta cuerda hay hasta cada nodo de X."""
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])


def _a_largo(X, h: float, mide) -> np.ndarray:
    """La misma curva con la cuerda que hay hasta cada nodo en `mide`: lo que gasta en subir lo pone la cola."""
    for _ in range(3):
        s = _mide(X)
        u = np.interp(mide, s, np.arange(len(X)) * h) + np.maximum(mide - s[-1], 0.0)
        X = an._en_v_largo(X, h, u)
    return X


def _pose(B: an.PoseVideo, X, fin: float, cambia: float) -> an.PoseVideo:
    """La pose B con la cuerda X, que llega hasta `fin` y cambia desde `cambia`."""
    h, o = B.h, B.o
    return dataclasses.replace(B, X=X, largo=fin - o, cola=(len(X) - 1) * h - fin, ficha=X[int(o / h):int(fin / h) + 1], h_ficha=h,
                               r1=int((cambia - o) / h) + 1)


def intermedia_2(A: an.PoseVideo, B: an.PoseVideo) -> an.PoseVideo:
    """Las dos gazas del paso 1, quietas, y el chicote ya alrededor del firme: por detrás, dobla y vuelve por delante."""
    h, N = B.h, len(B.X)
    a = int(round(SALE / h))
    g = (125.0 - math.degrees(_giros(A.X)[a])) % 360.0 - 360.0          # hacia el firme, por el lado de abajo
    X = _sigue(A.X, a, [(math.radians(-g) * 3.6, g), (3.4, 0.0), (math.pi * VUELTA, 180.0), (3.0, 0.0),
                        (math.radians(abs(COLA + 55.0)) * 4.0, COLA + 55.0)], N, h)
    vuelve = max(c.sb for c in encontrar_cruces(X, h) if c.sa < FIRME)
    return _pose(B, _sube(X, h, lambda sa, sb: sb < vuelve - 0.5, A.X), vuelve + 2.0, SALE)


def intermedia_3(B: an.PoseVideo) -> an.PoseVideo:
    """La pose 3 con un seno ancho a la derecha, entre el nudo y donde el chicote vuelve a entrar en él."""
    h, X, N = B.h, B.X, len(B.X)
    desde, entra, recto, radio = SENO
    a, e = int(round(desde / h)), int(round(entra / h))
    th = _giros(X)
    g = (17.0 - math.degrees(math.atan2(*(X[a, 1::-1] - X[a - 1, 1::-1]))) + 180.0) % 360.0 - 180.0

    def seno(recto):
        """El seno con lo que sale derecho, y cuánta cuerda lleva."""
        giros = [(max(0.6, 3.0 * math.radians(abs(g))), g), (recto, 0.0), (math.pi * radio, 180.0)]
        Y = _sigue(X, a, giros, a + 1 + int(round(sum(l for l, _ in giros) / h)), h)[a:, :2]
        t, L = Y[-1] - Y[-2], np.linalg.norm(X[e, :2] - Y[-1])
        vuelve = CubicHermiteSpline([0, 1], [Y[-1], X[e, :2]], [t / np.linalg.norm(t) * L, np.array([math.cos(th[e]), math.sin(th[e])]) * L])
        P = np.vstack([Y, vuelve(np.linspace(0, 1, 400))[1:]])
        return P, _mide(P)
    P, s = seno(recto)
    n = int(math.ceil(s[-1] / h))
    P, s = seno(brentq(lambda r: seno(r)[1][-1] - n * h, recto - 1.0, recto + 1.0))       # un número entero de nodos
    en = np.arange(n + 1) * h
    z = np.full(n + 1, MESA)
    z[:15] += (X[a, 2] - MESA) * (1 - an._suave5(np.arange(15) / 14))
    z[-15:] += (X[e, 2] - MESA) * an._suave5(np.arange(15) / 14)
    G = np.vstack([X[:a], np.column_stack([np.interp(en, s, P[:, 0]), np.interp(en, s, P[:, 1]), z]), X[e + 1:]])[:N]
    return _pose(B, G, B.fin + (n - (e - a)) * h, desde)


# --------------------------------------------------------------------------
# Cómo se cierra el nudo desde ellas
# --------------------------------------------------------------------------
def _pares(M: an.PoseVideo, B: an.PoseVideo):
    """Qué punto de M es cuál de B: donde la cuerda va hacia el mismo lado. Da los pares (en M, en B), el lugar donde empieza la
    vuelta por el firme y su mitad, en cada una."""
    h = B.h
    i0 = int(FIRME / h)
    s = np.arange(len(M.X)) * h
    fM = max(c.sb for c in encontrar_cruces(M.X, h) if c.sa < FIRME)
    fB = max(c.sb for c in encontrar_cruces(B.X, h) if c.sb < B.fin)
    tM, tB = np.degrees(_giros(M.X)), np.degrees(_giros(B.X))
    pM = i0 + int(tM[i0:int(SALE / h)].argmax())
    pB = i0 + int(tB[i0:int((fB - 3.0) / h)].argmax())
    pares = [(0.0, 0.0), (46.0, 46.0)]
    pares += [(s[i0 + int(np.argmax(tM[i0:pM + 1] >= g))], s[i0 + int(np.argmax(tB[i0:pB + 1] >= g))])
              for g in np.arange(100.0, min(tM[pM], tB[pB]) - 5.0, 30.0)]
    crece, mitad = (s[pM], s[pB]), (fM - 4.2, fB - 1.9)
    H = [pares[0]]
    for p in [*pares[1:], crece, mitad, (fM + 5.4, fB + 3.0)]:
        if p[0] > H[-1][0] + 0.4 and p[1] > H[-1][1] + 0.4:
            H.append(p)
    H.append((H[-1][0] + 200.0, H[-1][1] + 200.0))
    return np.array(H), crece, mitad


def _capas(X, h: float, orden) -> np.ndarray:
    """La altura de la cuerda X, donde se pisa a sí misma: va encima lo que tiene más `orden`."""
    grueso = 1.1
    z = np.full(len(X), MESA)
    p = np.array(sorted(cKDTree(X[:, :2]).query_pairs(grueso)))
    p = p[(p[:, 1] - p[:, 0]) * h > 3.0]
    if len(p):
        d = np.linalg.norm(X[p[:, 0], :2] - X[p[:, 1], :2], axis=1)
        arriba = np.where(orden[p[:, 0]] > orden[p[:, 1]], p[:, 0], p[:, 1])
        for _ in range(6):          # lo que va sobre algo ya subido sube también
            np.maximum.at(z, arriba, z[p.sum(axis=1) - arriba] + np.sqrt(np.maximum(grueso ** 2 - d ** 2, 0.0)))
    return np.maximum(gaussian_filter1d(z, 0.35 / h), MESA)


def estados_2(M: an.PoseVideo, B: an.PoseVideo) -> np.ndarray:
    """La cuerda de la intermedia M a la pose B: las gazas crecen, la derecha se mete debajo de la izquierda y la vuelta del chicote
    se cierra sin soltar el firme. Cada estado mezcla los largos y los giros de los pares (`_pares`), así que ninguna curva se
    aplasta, como al mezclar los lugares."""
    h, N = B.h, len(B.X)
    H, crece, mitad = _pares(M, B)
    q = np.arange(0.0, H[-1, 0] + 1e-9, h / 4)
    enB = PchipInterpolator(H[:, 0], H[:, 1])(q)
    m = (np.arange(N - 1) + 0.5) * h

    def tramos(X, s):
        """Lo que mide desde arriba y hacia dónde va la cuerda X en cada tramo de s."""
        d = np.diff(X[:, :2], axis=0)
        en = (s[1:] + s[:-1]) / 2
        return (np.interp(en, m, np.linalg.norm(d, axis=1)) / h * np.diff(s),
                np.interp(en, m, np.unwrap(np.arctan2(d[:, 1], d[:, 0]))), np.diff(s))
    (lM, tM, dM), (lB, tB, dB) = tramos(M.X, q), tramos(B.X, enB)
    vuelta = an._suave5(np.clip(((q[1:] + q[:-1]) / 2 - crece[0]) / (mitad[0] - crece[0]), 0.0, 1.0))
    sostiene = an._suave5(np.clip((q - crece[0] + 4.0) / (mitad[0] - crece[0] + 2.0), 0.0, 1.0))
    iv = int(np.searchsorted(q, mitad[0]))
    pM, pB = an._en(M.X, h, mitad[0])[:2], an._en(B.X, h, mitad[1])[:2]
    s = np.arange(N) * h

    def orden(corta):
        """Va encima lo de antes, menos el chicote después de la mitad de la vuelta, que pasa por delante del firme."""
        return np.where(s > corta, 1e4 + s, -s)
    # Al salir de M y al llegar a B, la cuerda tiene la altura que le dio el motor en ellas.
    sM, sB = (X.X[:, 2] - _capas(X.X, h, orden(c)) for X, c in ((M, mitad[0]), (B, mitad[1])))
    out = []
    for t in np.linspace(0.0, 1.0, ESTADOS + 1):
        w = 1 - (1 - t) ** 1.35           # las gazas van un poco adelante de la vuelta
        w = w + (t - w) * vuelta
        th, l = (1 - w) * tM + w * tB, (1 - w) * lM + w * lB
        P = np.vstack([[0.0, 0.0], np.cumsum(l[:, None] * np.column_stack([np.cos(th), np.sin(th)]), axis=0)])
        P += (1 - t) * M.X[0, :2] + t * B.X[0, :2]
        P += sostiene[:, None] * ((1 - t) * pM + t * pB - P[iv])        # la vuelta no suelta el firme
        ahora = np.linalg.norm(np.diff(P, axis=0), axis=1)
        S = np.concatenate([[0.0], np.cumsum(ahora * ((1 - w) * dM + w * dB) / np.maximum(l, 1e-9))])
        X = np.column_stack([np.interp(s, S, P[:, 0]), np.interp(s, S, P[:, 1]), np.zeros(N)])
        X[:, 2] = _capas(X, h, orden(S[iv])) + (1 - an._suave5(min(1.0, 8 * t))) * sM + (1 - an._suave5(min(1.0, 8 * (1 - t)))) * sB
        out.append(X)
    E = gaussian_filter1d(np.array(out), 1.5, axis=0, mode="nearest")      # donde nace un cruce, la altura cambia de a poco
    return np.array([M.X, *(_a_largo(X, h, (1 - t) * _mide(M.X) + t * _mide(B.X))
                            for X, t in zip(E[1:-1], np.linspace(0.0, 1.0, ESTADOS + 1)[1:-1])), B.X])


def estados_3(M: an.PoseVideo, B: an.PoseVideo) -> np.ndarray:
    """La cuerda de la intermedia M a la pose B: el seno se cierra, y lo de después corre por su propio camino. El resto del nudo queda
    quieto: por la guía de siempre (`animar._tramo_por_intermedia`), subía entero en cada cruce y volvía a bajar."""
    h, mas = B.h, M.fin - B.fin
    desde, entra = SENO[0], SENO[1] + mas
    a, e = int(round(desde / h)), int(round(entra / h))
    s = np.arange(len(B.X)) * h
    corre = np.interp(s, [desde, entra], [0.0, mas])
    out = []
    for w in np.linspace(0.0, 1.0, ESTADOS + 1):
        X = an._en_v_largo(B.X, h, s - (1 - w) * corre)
        X[a:e + 1] = an._corre_por_angulos(M.X[a:], B.X[a:], h, corre[a:e + 1], float(w))
        out.append(X)
    return np.array(out)


def guia(A: an.PoseVideo, B: an.PoseVideo) -> an.Tramo:
    """La guía del paso 2 o del 3 en un solo tramo: la punta llega a la posición intermedia, y de ahí el nudo se cierra."""
    h, N = B.h, len(B.X)
    M, estados = (intermedia_2(A, B), estados_2) if B.n == 2 else (intermedia_3(B), estados_3)
    ida, _ = an._tramo_atado(A, M)
    if ida.modo != "lazo":
        raise an.TrazadoError(f"Paso {B.n}: la cola no cabe en una bolsa, y la punta vendría por el aire ({ida.modo}).")
    llega = ida.fases["asentar"][0]
    cuadros = ida.guia[:llega]
    E = estados(M, B)
    d = np.linalg.norm(np.diff(E, axis=0), axis=2)
    d[:, int((M.fin - 2.0 + SE_VE) / h):] /= LEJOS
    s = np.concatenate([[0.0], np.cumsum(d.max(axis=1))])
    n = int(math.ceil(1.5 * s[-1] / an.VEL_TIRAR * an.FPS))              # 1,5: lo más rápido de `_suave_t`
    for u in an._suave_t(n + 1)[1:]:
        k = min(int(np.searchsorted(s, u * s[-1], side="right")) - 1, len(E) - 2)
        G = E[k] + (E[k + 1] - E[k]) * (u * s[-1] - s[k]) / (s[k + 1] - s[k])
        cuadros.append(an._cuadro_largo(G, h, np.full(N, an.RESORTE), [0, N - 1], suelto=False, largos=an._largos_de(M, B, float(u))))
    cierra = len(cuadros)
    cuadros += an._asentado(M, B)
    fases = ida.fases | {"cerrar": (llega, cierra - 1), "asentar": (cierra, len(cuadros) - 1)}
    return an.Tramo(B.n, ida.modo, A.X.copy(), B.X.copy(), cuadros, fases)


# --------------------------------------------------------------------------
# El motor
# --------------------------------------------------------------------------
def animar(spec, A: an.PoseVideo, B: an.PoseVideo):
    """El tramo de A a B atado con el motor y comprobado, como `animar._animar_largo_paso`."""
    if B.n not in (2, 3):
        return an._animar_largo_paso(spec, A, B)
    from .practica import atar_en_el_mundo
    en_la_mesa = SimpleNamespace(al_mundo=lambda g: g, mundo=lambda X: X, apoyado=lambda X: np.ones(len(X)))
    return atar_en_el_mundo(en_la_mesa, guia(A, B), A.X, B, None)
