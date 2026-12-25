"""Cómo se mueve la cuerda en los pasos de la cabeza de turco en el video.

Entre las poses de `poses_turco`, la guía de siempre (`animar.py`) ataba los cuatro pasos sin fallas, pero la cuerda no se movía como
la llevaría una mano (24 dic):

- En el 2, las dos gazas crecen y se encaraman mientras el chicote pasa por el firme. Todo a la vez, las gazas se arrugaban. Aquí
  el chicote rodea primero el firme con las gazas quietas: por detrás, dobla y vuelve por delante, como dice la voz. Después, al
  cerrar, crecen, y la derecha se mete debajo de la izquierda.
- En el 3, el chicote volvía cruzado con su propia cola, y al tirar quedaba un rollo pequeño junto al nudo. Aquí deja un seno ancho
  a la derecha, sin cruzarse, y ese seno se cierra al final.
- En el 4 y en el 5, lo que sobra mientras la punta teje quedaba suelto: en el 4 se cruzaba consigo mismo a la izquierda y se cerraba
  en un pliegue, y en el 5 se paraba en el aire como una horquilla. Aquí todo el sobrante va en un seno ancho, acostado en la mesa,
  que se achica a medida que la punta avanza y se cierra al final. La mano lleva la cola hasta la entrada en una sola curva.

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

# Los pasos 4 y 5, con el sobrante en un seno acostado
SENOS = {4: (134.4, 139.6), 5: (172.3, 177.0)}      # d: de dónde sale el seno en la pose, y dónde vuelve a entrar al nudo
TEJE = {4: 176.6}    # d: hasta dónde teje la punta en la pose; de ahí en adelante, la mano tira de la cola. En el 5 teje hasta el final
VEL_LLEVA = {4: 35.0, 5: 22.0}      # d/s: lo más rápido que va la cola hasta la entrada (en el 4, la punta sale de fuera del cuadro)
VEL_TEJE = 2.8       # d/s: la punta mientras teje, como en `animar`
ABRE = 650.0         # cuánto se abre el seno, contra lo que cuesta doblarlo: sin eso, sus dos piernas se tocaban junto al nudo
TRAMOS = 100         # los tramos con que se calcula la forma del seno
CADA = 0.25          # d: lo que avanza la punta de un estado al siguiente
GRUESO = 1.1         # d: de eje a eje, donde una cuerda pasa por encima de otra
RAMPA = 3.0          # d: en cuánto sube y en cuánto baja, a cada lado de lo que cruza
ALZA = 2.0           # d: cuánto levanta la mano la cola al llevarla a la entrada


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


def _guia_intermedia(A: an.PoseVideo, B: an.PoseVideo) -> an.Tramo:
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
# Los pasos 4 y 5: el sobrante, en un seno acostado
# --------------------------------------------------------------------------
def _rumbos(P) -> np.ndarray:
    """Hacia dónde va cada tramo de la cuerda, vista desde arriba (radianes, sin saltos)."""
    d = np.diff(np.asarray(P)[:, :2], axis=0)
    return np.unwrap(np.arctan2(d[:, 1], d[:, 0]))


def _camino(th, l) -> np.ndarray:
    """Los puntos de una cuerda acostada de tramos `l` que van hacia `th`, desde el origen."""
    pasos = np.broadcast_to(l, th.shape)[:, None] * np.column_stack([np.cos(th), np.sin(th)])
    return np.vstack([[0.0, 0.0], np.cumsum(pasos, axis=0)])


def _forma(th, l: float, meta, abre: float) -> np.ndarray:
    """Los rumbos del seno de tramos `l` que va del origen a `meta` y sale y llega como los de `th`: la cuerda que menos se dobla, con
    un empuje hacia afuera (`abre`, por el área que encierra). Por Newton, desde `th`."""
    n = len(th)
    th, tira = th.copy(), np.zeros(2)
    K = np.diag(np.r_[1.0, np.full(n - 2, 2.0), 1.0]) - np.eye(n, k=1) - np.eye(n, k=-1)
    antes = np.sign(np.arange(n)[:, None] - np.arange(n)[None, :])
    w = 0.5 * abre / n ** 3
    libre = slice(1, n - 1)
    for _ in range(80):
        co, se = np.cos(th), np.sin(th)
        falta = np.array([l * co.sum() - meta[0], l * se.sum() - meta[1]])
        J = np.vstack([-l * se, l * co])
        D = th[:, None] - th[None, :]
        S = antes * np.sin(D)
        g = K @ th + J.T @ tira - w * (antes * np.cos(D)).sum(axis=1)
        H = K - np.diag(l * co * tira[0] + l * se * tira[1]) - w * (S - np.diag(S.sum(axis=1)))
        M = np.block([[H[libre, libre], J[:, libre].T], [J[:, libre], np.zeros((2, 2))]])
        d = np.linalg.solve(M, -np.r_[g[libre], falta])
        mas = np.abs(d[:-2]).max()
        paso = min(1.0, 0.3 / max(mas, 1e-9))
        th[libre] += paso * d[:-2]
        tira += paso * d[-2:]
        if mas < 1e-9:
            return th
    raise an.TrazadoError(f"El seno de {l * n:.1f} d no toma forma.")


def _senos(X, a: int, e: int, h: float, largos) -> list[np.ndarray]:
    """El seno entre los nodos a y e de la pose X, visto desde arriba, con cada uno de los `largos`, del mayor al menor. Al final toma
    la forma que tiene ahí la pose."""
    meta, corto = X[e, :2] - X[a, :2], (e - a) * h
    rumbo = _rumbos(X)
    pose = np.interp(np.linspace(a, e - 1, TRAMOS), np.arange(len(rumbo)), rumbo)
    s = np.linspace(0.0, 1.0, TRAMOS)
    th = rumbo[a] + (rumbo[e] - rumbo[a]) * s - 1.2 * np.sin(2 * math.pi * s)
    out = []
    for L in largos:
        if L > corto + 0.25:
            th = _forma(th, L / TRAMOS, meta, ABRE * (L / largos[0]) ** 1.5)
        g = an._suave5(float(np.clip((corto + 5.0 - L) / 5.0, 0.0, 1.0)))
        P = _camino((1 - g) * th + g * pose, L / TRAMOS)
        out.append(X[a, :2] + P + np.outer(np.linspace(0.0, 1.0, TRAMOS + 1), meta - P[-1]))
    return out


def _por_encima(Y, X, h: float, deja: float) -> np.ndarray:
    """La altura de la cuerda Y para pasar por encima de lo que cruza, X: sube y baja en RAMPA. `deja` (de 0 a 1) es cuánto deja de subir
    en su último trecho, que va a meterse por debajo de una hebra."""
    pide = np.zeros(len(Y))
    for i, js in enumerate(cKDTree(X[:, :2]).query_ball_point(Y[:, :2], GRUESO)):
        if js:
            d = np.linalg.norm(X[js, :2] - Y[i, :2], axis=1)
            pide[i] = max(0.0, float((X[js, 2] + np.sqrt(GRUESO ** 2 - d ** 2)).max()) - Y[i, 2])
    falta = np.arange(len(Y))[::-1] * h
    pide *= 1 - deja * (1 - an._suave5(np.clip(falta - 0.4, 0.0, 1.0)))
    n = int(RAMPA / h)
    rampa = 1 - an._suave5(np.abs(np.arange(-n, n + 1)) / n)
    q = np.pad(pide, n)
    sube = np.array([(q[k:k + 2 * n + 1] * rampa).max() for k in range(len(Y))])
    sube *= 1 - deja * (1 - an._suave5(np.clip(falta / 2.0, 0.0, 1.0)))
    return Y[:, 2] + gaussian_filter1d(sube, 0.6 / h, mode="nearest")


def _acomoda(A: an.PoseVideo, B: an.PoseVideo, a: int, e: int):
    """El nudo de A, hasta el nodo a, que se acomoda como en B: una función (p, u) → sus nodos. Cada parte lo hace cuando la punta, que
    va p d después del nodo e, pasa junto a ella; y la que sigue a la cola, y lo que la toca, mientras llega el seno (u de 0 a 1)."""
    h, XA, XB = B.h, A.X[:a], B.X[:a]
    s = np.arange(a) * h
    d, j = cKDTree(B.X[e:, :2]).query(XB[:, :2], k=60)
    j = np.where(d < 2.2, j, len(B.X)).min(axis=1)
    toca = j < len(B.X)
    pasa = np.interp(s, s[toca], j[toca] * h)
    cola = np.clip((s - (a * h - 15.0)) / 10.0, 0.0, 1.0)
    juntos = [cKDTree(X).query_ball_point(X, 1.35) for X in (XA, XB)]
    cola = np.array([max(cola[juntos[0][i]].max(), cola[juntos[1][i]].max()) for i in range(a)])
    cola = an._suave5(np.maximum(cola, gaussian_filter1d(cola, 2.0 / h, mode="nearest")))

    def nudo(p: float, u: float) -> np.ndarray:
        w = np.maximum(an._suave5(np.clip((p - pasa + 4.5) / 3.5, 0.0, 1.0)), cola * an._suave5(u))
        return XA + gaussian_filter1d(w, 1.2 / h, mode="nearest")[:, None] * (XB - XA)
    return nudo


def estados_cola(A: an.PoseVideo, B: an.PoseVideo):
    """Por dónde va la cuerda en el 4 o en el 5: los estados mientras la mano lleva la cola de A hasta la entrada, los que siguen, hasta B,
    y cuánto entró la punta en cada uno de estos. Desde la entrada, la punta va por su camino de B, y el seno pone la cuerda."""
    h, N = B.h, len(B.X)
    a, e = (int(round(x / h)) for x in SENOS[B.n])
    s = np.arange(N) * h
    entra = np.linspace(0.0, s[-1] - e * h, int(math.ceil((s[-1] - e * h) / CADA)) + 1)
    largos = s[-1] - a * h - entra
    nudo = _acomoda(A, B, a, e)
    cerca = a - int(3.0 / h)                 # de ahí en adelante es la misma cuerda que sale hacia el seno
    c, corto = s[a:] - a * h, (e - a) * h
    E = []
    for p, L, P in zip(entra, largos, _senos(B.X, a, e, h, largos)):
        K = nudo(p, 1.0)
        en = c <= L + 1e-9
        m, x = np.linspace(0.0, L, TRAMOS + 1), c[en]
        baja = (B.X[a, 2] - MESA) * (1 - an._suave5(np.clip(x / min(3.0, L / 2), 0.0, 1.0)))
        llega = (B.X[e, 2] - MESA) * an._suave5(np.clip((x - L) / min(2.0, L / 2) + 1, 0.0, 1.0))
        S = np.column_stack([np.interp(x, m, P[:, 0]), np.interp(x, m, P[:, 1]), MESA + baja + llega])
        g = an._suave5(float(np.clip((L - corto) / 5.0, 0.0, 1.0)))
        S[:, 2] = g * _por_encima(S, K[:cerca], h, 1.0) + (1 - g) * np.interp(x / L, np.linspace(0.0, 1.0, e - a + 1), B.X[a:e + 1, 2])
        E.append(np.vstack([K, S] + ([an._en_v_largo(B.X, h, e * h + c[~en] - L)] if not en.all() else [])))
    mA, mB = _mide(A.X), _mide(B.X)
    E = [_a_largo(X, h, mB) for X in E[:-1]] + [B.X.copy()]

    # La cola, de A al primer seno: cada tramo gira de a poco, y toda ella hace una sola curva.
    rA, rE = _rumbos(A.X[a:]), _rumbos(E[0][a:])
    rE -= 2 * math.pi * round((rE[0] - rA[0]) / (2 * math.pi))
    lA, lE = (np.linalg.norm(np.diff(X[a:, :2], axis=0), axis=1) for X in (A.X, E[0]))
    F = [A.X.copy()]
    for w in np.linspace(0.0, 1.0, ESTADOS + 1)[1:-1]:
        mezcla = (1 - w) * A.X[a:] + w * E[0][a:]
        P = mezcla[0, :2] + _camino((1 - w) * rA + w * rE, (1 - w) * lA + w * lE)
        lejos = float(np.linalg.norm(P[-1] - E[0][-1, :2]))
        K = nudo(-np.inf, float(w))
        z = _por_encima(np.column_stack([P, mezcla[:, 2]]), K[:cerca], h, 1 - float(an._suave5(np.clip((lejos - 0.1) / 0.9, 0.0, 1.0))))
        z += ALZA * math.sin(math.pi * w) * an._suave5(np.clip((c - 4.0) / 12.0, 0.0, 1.0))
        F.append(_a_largo(np.vstack([K, np.column_stack([P, z])]), h, (1 - w) * mA + w * mB))
    return np.array(F + [E[0]]), np.array(E), entra


def _en_estado(E, en, x: float) -> np.ndarray:
    """La cuerda en x, entre los estados E, que van en `en`."""
    k = min(int(np.searchsorted(en, x, side="right")) - 1, len(E) - 2)
    return E[k] + (E[k + 1] - E[k]) * (x - en[k]) / (en[k + 1] - en[k])


def _avance(fin: float, hasta: float) -> np.ndarray:
    """Cuánto entró la punta en cada cuadro: a VEL_TEJE hasta `hasta` y, lo que queda hasta `fin`, a VEL_TIRAR; arranca y para de a poco."""
    x = np.linspace(0.0, fin, 4000)
    v = np.exp(gaussian_filter1d(np.log(np.where(x <= hasta, VEL_TEJE, an.VEL_TIRAR)), 1.2 / x[1], mode="nearest"))
    v *= np.minimum(1.0, np.sqrt(np.minimum((x + 0.02) / 0.6, (fin - x + 0.02) / (3.0 if hasta < fin else 0.6))))
    t = np.concatenate([[0.0], np.cumsum(2 * np.diff(x) / (v[1:] + v[:-1]))])
    n = int(math.ceil(t[-1] * an.FPS))
    return np.interp(np.arange(1, n + 1) * t[-1] / n, t, x)


def _guia_cola(A: an.PoseVideo, B: an.PoseVideo) -> an.Tramo:
    """La guía del paso 4 o del 5: la mano lleva la cola hasta la entrada, la punta teje, y el seno pone la cuerda y se cierra al final."""
    h, N = B.h, len(B.X)
    F, E, entra = estados_cola(A, B)
    d = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=2).max(axis=1))])
    n = int(math.ceil(1.5 * d[-1] / VEL_LLEVA[B.n] * an.FPS))            # 1,5: lo más rápido de `_suave_t`
    # Lo que va la punta: al bajar el seno del firme, sobra cuerda, y la cola corre más de lo que la punta entró.
    va = np.maximum(np.diff(entra), np.linalg.norm(np.diff(E[:, -1], axis=0), axis=1))
    va = np.concatenate([[0.0], np.cumsum(va)])
    hasta = float(np.interp(TEJE[B.n] - round(SENOS[B.n][1] / h) * h, entra, va)) if B.n in TEJE else va[-1]
    p = _avance(va[-1], hasta)
    G = [A.X] + [_en_estado(F, d, u * d[-1]) for u in an._suave_t(n + 1)[1:]] + [_en_estado(E, va, x) for x in p]
    G = gaussian_filter1d(np.array(G), 2.5, axis=0, mode="nearest")      # al pasar de un estado al siguiente, sin tirones
    mA, mB = _mide(A.X), _mide(B.X)
    w = np.minimum(np.arange(len(G)) / n, 1.0)
    G = [A.X.copy()] + [_a_largo(X, h, (1 - u) * mA + u * mB) for X, u in zip(G[1:-1], w[1:-1])] + [B.X.copy()]
    cuadros = [an._cuadro_largo(X, h, np.full(N, an.RESORTE), [0, N - 1], suelto=False, largos=an._largos_de(A, B, float(u)))
               for X, u in zip(G, w)]
    teje = n + int(np.searchsorted(p, hasta)) if B.n in TEJE else len(G) - 1
    fases = {"aire": (0, n), "enhebrar": (n, teje)} | ({"tirar": (teje, len(G) - 1)} if B.n in TEJE else {})
    cuadros += an._asentado(A, B)
    return an.Tramo(B.n, "lazo", A.X.copy(), B.X.copy(), cuadros, fases | {"asentar": (len(G), len(cuadros) - 1)})


def guia(A: an.PoseVideo, B: an.PoseVideo) -> an.Tramo:
    """La guía del paso de A a B."""
    return (_guia_intermedia if B.n in (2, 3) else _guia_cola)(A, B)


# --------------------------------------------------------------------------
# El motor
# --------------------------------------------------------------------------
def animar(spec, A: an.PoseVideo, B: an.PoseVideo):
    """El tramo de A a B atado con el motor y comprobado, como `animar._animar_largo_paso`."""
    from .practica import atar_en_el_mundo
    en_la_mesa = SimpleNamespace(al_mundo=lambda g: g, mundo=lambda X: X, apoyado=lambda X: np.ones(len(X)))
    return atar_en_el_mundo(en_la_mesa, guia(A, B), A.X, B, None)
