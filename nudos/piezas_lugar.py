"""Las piezas del lugar: el atado de un nudo para una escena de «En la práctica», donde va atado en algo que no es
el poste de su ficha (el poste de la repisa, el árbol, la anilla de la tienda).

`python -m nudos atar-lugar <slug> <carpeta>` ata una. Cada una sale de su receta (`RECETAS`): la especificación de la
ficha con el poste del grosor del lugar y lo que el paso necesita ahí. Un nudo sin receta se ata con su ficha tal
cual, como el video, en esa carpeta. Lo que hace una receta no toca la ficha: cambia funciones de `nudos.animar` y
`nudos.fisica.atar` solo mientras se ata (`_con`), en el proceso del paso. Nada de lo que ata las fichas importa este
módulo, para que sus huellas no dependan de él (`tests/test_piezas_lugar.py`).
"""
from __future__ import annotations

import contextlib
import copy
import dataclasses
import functools
import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from . import SPECS, animar as an
from .fisica import atar as motor


@contextlib.contextmanager
def _con(modulo, **nuevos):
    """Las funciones de `modulo` cambiadas por `nuevos` mientras dura el bloque."""
    antes = {n: getattr(modulo, n) for n in nuevos}
    for n, v in nuevos.items():
        setattr(modulo, n, v)
    try:
        yield
    finally:
        for n, v in antes.items():
            setattr(modulo, n, v)


def _suave5(u):
    return u ** 3 * (10 - 15 * u + 6 * u * u)


def _largo(X) -> float:
    return float(np.linalg.norm(np.diff(X, axis=0), axis=1).sum())


# --------------------------------------------------------------------------
# El palo largo y la otra mano (el ballestrinque doble en el poste de la repisa)
# --------------------------------------------------------------------------
# El motor no frena la cuerda más allá de las puntas del palo. Con el de la ficha (de −14 a 14 d), el lazo que sobra
# se caía por la punta en el paso 2, y en el 3 la cuerda pasaba 1,3 d por dentro del poste de la escena.
PALO_REPISA = (-50.0, 90.0)


def _palo(desde: float, hasta: float):
    """`animar._solido_libre` con el palo de `desde` a `hasta`."""
    libre = an._solido_libre

    def nuevo(spec, n):
        p = libre(spec, n)
        p.desde, p.hasta = desde, hasta
        return p
    return nuevo


@dataclass(frozen=True)
class Mano:
    """La otra mano, que lleva el lazo suelto: lo toma en el cuadro `desde`, como lo dejó el motor, y entre los
    cuadros de `pasa` lo voltea hasta la forma en que se cierra (`voltea`). Es el lazo guiado que el código ya
    tiene (`recoger`), con otra curva. Con `lento`, los últimos d de tirar van despacio. El lazo sale de atar
    la guía sin la otra mano hasta el cuadro `lazo` (`desde` si es None), con el palo de `palo_antes` (el del paso si
    es None) y, con `suave_antes`, la del intento suave de `animar_largo`.

    Los detalles de ese lazo (`lazo`, `suave_antes`, `simple`: en 32 bits) son los de la pieza de la escena: el motor
    da lo mismo con lo mismo, pero una diferencia de 1e-8 d en la cuerda suelta llega a 0,9 d en 200 cuadros."""
    desde: int
    pasa: tuple[int, int]
    voltea: object
    lento: float = 0.0
    palo_antes: tuple[float, float] | None = None
    suave_antes: bool = False
    lazo: int | None = None
    simple: bool = False


def _suave_curva(Y, s: float, sig: float = 1.2):
    """Y (nodos cada s) suavizada con una campana de sig d, menos en las puntas, que quedan donde están."""
    r = int(3 * sig / s)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) * s / sig) ** 2)
    k /= k.sum()
    Z = np.column_stack([np.convolve(np.pad(Y[:, i], r, mode="edge"), k, "valid") for i in range(3)])
    d = np.minimum(np.arange(len(Y)), np.arange(len(Y))[::-1]) * s
    w = np.clip(d / (3 * sig), 0, 1)[:, None]
    return Y + (Z - Y) * (w * w * (3 - 2 * w))


def _pierna(LB):
    """La pierna de la pose, en 401 puntos, con lo que se abre el seno en cada uno (de 0 en sus puntas a 1)."""
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LB, axis=0), axis=1))])
    u = np.linspace(0, 1, 401)
    return u, np.column_stack([np.interp(u * c[-1], c, LB[:, i]) for i in range(3)]), np.sin(np.pi * u) ** 0.5


def _alzada(alza, lo: float, hi: float, largo: float):
    """`alza(q)` con la menor q desde `lo` en que cabe toda la cuerda."""
    if _largo(alza(lo)) < largo:
        for _ in range(30):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if _largo(alza(m)) < largo else (lo, m)
    return alza(lo)


def _rampa(u, a: float, b: float, c: float):
    r = np.clip((u - a) / b, 0, 1) * np.clip((1 - u) / c, 0, 1)
    return r * r * (3 - 2 * r)


def _a_la_izquierda(recogido, w, L0, LB, P0, P1, xx, largo, h):
    """Paso 2 del ballestrinque doble: el lazo pasa por encima de las vueltas y se cierra a la izquierda, como un seno
    a lo largo del poste. Cerrándose a la derecha de la última vuelta, arrastraba la primera."""
    _, P, e = _pierna(LB)
    u = np.linspace(0, 1, 401)
    P[:, 0] -= 30.0 * e
    P[:, 1] += 4.0 * np.sin(2 * np.pi * u)
    P[:, 2] += 0.05 * 30.0 * e
    Z = recogido(P, LB, P0, P1, xx, largo, h)
    if w < 1:
        Y = recogido(L0, LB, P0, P1, xx, largo, h)
        r = _rampa(xx / largo, 0.25, 0.25, 0.12)
        # Gira alrededor de un punto delante de las vueltas (derecho se encogía un 17 %).
        O = np.array([-1.5, -11.0])
        a, b = Y[:, :2] - O, Z[:, :2] - O
        th = (1 - w) * np.arctan2(a[:, 1], a[:, 0]) + w * np.arctan2(b[:, 1], b[:, 0])
        R = (1 - w) * np.hypot(*a.T) + w * np.hypot(*b.T)
        M = np.column_stack([O[0] + R * np.cos(th), O[1] + R * np.sin(th), (1 - w) * Y[:, 2] + w * Z[:, 2]])
        Z = _alzada(lambda q: np.column_stack([M[:, :2], M[:, 2] + q * r]), 5.0 * np.sin(np.pi * w), 16.0, largo)
    return _suave_curva(Z, xx[1])


def _a_la_derecha(recogido, w, L0, LB, P0, P1, xx, largo, h):
    """Paso 4 del ballestrinque doble: el lazo voltea a la derecha a lo largo del poste y se cierra como un seno.
    Salía de la última vuelta hacia abajo y volvía por arriba, cruzado, y al tirar se cerraba en un rollito."""
    zc, rb = 6.0, 5.5      # el eje del poste de radio 5 y a cuánto de él va la cuerda apoyada
    u, B, e = _pierna(LB)
    fi = np.arctan2(B[:, 2] - zc, -B[:, 1]) + 2.6 / rb * np.sin(2 * np.pi * u)
    r = np.hypot(B[:, 1], B[:, 2] - zc) + 0.4 * e
    Z = recogido(np.column_stack([B[:, 0] + 24.0 * e, -r * np.cos(fi), zc + r * np.sin(fi)]), LB, P0, P1, xx, largo, h)
    if w < 1:
        M = (1 - w) * recogido(L0, LB, P0, P1, xx, largo, h) + w * Z
        r = _rampa(xx / largo, 0.4, 0.2, 0.15)
        Z = _alzada(lambda q: M + (q * r)[:, None] * np.array([0.0, -0.6, 0.8]), 2.5 * np.sin(np.pi * w), 14.0, largo)
    q = float(np.clip((largo - 6) / 6, 0, 1))      # el suavizado se apaga de a poco: de golpe, saltaba 0,63 d
    q = q * q * (3 - 2 * q)
    return (1 - q) * Z + q * _suave_curva(Z, xx[1]) if q > 0 else Z


def _otra_mano(mano: Mano):
    """(`_tramo_largo_enhebrar`, `_recogido`) con la otra mano llevando el lazo."""
    enhebrar, recogido = an._tramo_largo_enhebrar, an._recogido
    f0, (f1, f2) = mano.desde, mano.pasa
    cuadro, lazo = [f0 - 1], []

    def curva(L0, LB, P0, P1, x, largo, h):
        cuadro[0] += 1
        f = cuadro[0]
        if f <= f1:
            return recogido(L0, LB, P0, P1, x, largo, h)
        x = np.asarray(x, float)
        xx = np.linspace(0.0, largo, max(int(largo / h) + 1, 3))
        Z = mano.voltea(recogido, _suave5((f - f1) / (f2 - f1)) if f < f2 else 1.0, L0, LB, P0, P1, xx, largo, h)
        c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Z, axis=0), axis=1))])
        return np.column_stack([np.interp(x * c[-1] / largo, c, Z[:, i]) for i in range(3)])

    def guia(A, B, solido, **_):
        # Todos los intentos que pida `animar_largo` arman esta misma guía, y no se vuelve a atar.
        if not lazo:
            antes = copy.copy(solido)
            if mano.palo_antes is not None:
                antes.desde, antes.hasta = mano.palo_antes
            with _con(an, _recogido=recogido):
                tr = enhebrar(A, B, antes, **({"suave": True} if mano.suave_antes else {}))
            f = f0 if mano.lazo is None else mano.lazo
            X = motor.seguir(tr.x0, tr.guia[:f + 1], antes).X[f]
            lazo.append(np.asarray(np.asarray(X, np.float32 if mano.simple else float), float))
        cuadro[0] = f0 - 1
        return enhebrar(A, B, solido, recoger=(f0, lazo[0].copy()), **({"lento": mano.lento} if mano.lento else {}))
    return guia, curva


MANOS_BALLESTRINQUE_DOBLE = {
    2: Mano(638, (690, 890), _a_la_izquierda, an.TIRAR_LENTO, lazo=639, simple=True),
    4: Mano(300, (310, 450), _a_la_derecha, 0.0, (-14.0, 14.0), suave_antes=True),
}


def _poses_ballestrinque_doble(modelo) -> list:
    """Las pausas 1 a 5 con la cola en U y 30 d de espacio (14 en la ficha): con el poste grueso, la cola derecha
    quedaba acostada a la izquierda y la punta entraba al revés. En la 1, la U va hacia la izquierda y detrás del
    poste, que en la escena sigue de largo, lejos de donde sale la última vuelta."""
    cola = an._cola_u

    def izquierda(Xf, hf, largo, otros, solido, meta, caja):
        if largo <= 100.0:         # solo la cola de la pausa 1 es tan larga
            return cola(Xf, hf, largo, otros, solido, meta, caja)
        palo = copy.copy(solido)
        palo.desde, palo.hasta = PALO_REPISA
        return cola(Xf, hf, largo, otros, palo, np.array([-14.0, 9.0]), (-68.0, 2.0, 0.0, 70.0))
    pausas = {**an.COLA_U_PAUSAS, modelo.spec.slug: {1, 2, 3, 4, 5}}
    with _con(an, COLA_U_PAUSAS=pausas, COLA_U_MARGEN=30.0, _cola_u=izquierda):
        return an.poses_atado(modelo)


@contextlib.contextmanager
def _paso_ballestrinque_doble(n: int):
    if n > 4:
        yield
        return
    with _con(an, _solido_libre=_palo(*PALO_REPISA)):
        if n not in MANOS_BALLESTRINQUE_DOBLE:
            yield
            return
        guia, curva = _otra_mano(MANOS_BALLESTRINQUE_DOBLE[n])
        with _con(an, _tramo_largo_enhebrar=guia, _recogido=curva):
            yield


CODO_DESDE = 650          # nodo: de aquí a la punta, la cola suelta
CODO_RADIO = 9.0          # nodos: lo ancho de la campana que redondea
CODO_ENTRA = (70, 25)     # cuadros antes del final del paso 5 en que empieza y termina de entrar
CODO_SALE = (45, 90)      # cuadros del paso 6 en que empieza y termina de salir


def _redondea_cola(x, w: float):
    """La cola de x, desde CODO_DESDE, con el rumbo suavizado en `w` (0 a 1) y los mismos largos."""
    d = np.diff(x, axis=0)
    L = np.linalg.norm(d, axis=1)
    t = d / L[:, None]
    q = np.arange(-40, 41)
    g = np.exp(-.5 * (q / CODO_RADIO) ** 2)
    g /= g.sum()
    e = np.vstack([t[:1]] * 40 + [t] + [t[-1:]] * 40)
    U = np.column_stack([np.convolve(e[:, i], g, "valid") for i in range(3)])
    r = _suave5(np.clip((np.arange(len(t)) - CODO_DESDE) / 20, 0, 1))[:, None] * w
    U = (1 - r) * t + r * U
    U /= np.linalg.norm(U, axis=1)[:, None]
    y = x.copy()
    y[1:] = x[0] + np.cumsum(U * L[:, None], axis=0)
    y[:CODO_DESDE] = x[:CODO_DESDE]
    return y


def redondear_codo(pasos: dict[int, list]) -> dict[int, list]:
    """Los cuadros de cada paso sin el codo de la cola entre el 5 y el 6 (dado {paso: cuadros}). Doblaba 56° donde
    toca la mesa de la ficha, y en el poste de la repisa no hay mesa. No usa el motor: solo mueve la punta suelta."""
    a, b = CODO_ENTRA
    c, d = CODO_SALE
    n = len(pasos[5])
    peso = {5: lambda f: _suave5(float(np.clip((f - (n - 1 - a)) / (a - b), 0, 1))),
            6: lambda f: 1 - _suave5(float(np.clip((f - c) / (d - c), 0, 1)))}
    return {k: [_redondea_cola(np.asarray(x, float), peso[k](f)) if k in peso and peso[k](f) > 0 else x
                for f, x in enumerate(X)] for k, X in pasos.items()}


# El apretado, vuelta por vuelta (la gestora, 22 dic). El de la ficha aflojaba la última vuelta (sobraban 1,8 d, y 0,3 al
# terminar el paso 6), y con 111 N el firme se salía de debajo de las dos vueltas antes de 1 s.
VUELTAS = (118, 680)      # nodos: del último cruce del firme bajo las vueltas a la cola que sale de la diagonal
APRIETA_CUADROS = 90
APRIETA_CADA = 0.35       # la parte del apretado que tarda cada tramo en llegar a su lugar
APRIETA_CERCA = 0.955     # d: lo más que se acercan dos cuerdas mientras se aprieta
TENSION = (50, 665, 0.997)   # la tensión que le queda: entre esos nodos, el largo de reposo es esa parte del dibujado


def _tensada(X, r: float, a: int, b: int) -> np.ndarray:
    """X con la cuerda de los nodos a al b tensa, sin roce, sobre el poste de radio r y sobre las demás cuerdas; lo demás
    queda quieto y lo que se recoge sale por la cola."""
    from scipy.spatial import cKDTree
    h = float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    zc, rb = r + 1.0, r + 0.5

    def cada(Y, s):
        t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]
        return np.column_stack([np.interp(s, t, Y[:, k]) for k in range(3)])
    paso = 2 * h
    M = cada(X[a:b + 1], np.linspace(0.0, _largo(X[a:b + 1]), int(_largo(X[a:b + 1]) / paso) + 1))
    antes, luego = X[:a + 1:2], X[b::2]
    Y = np.vstack([antes[:-1], M, luego[1:]])
    i0 = len(antes) - 1
    i1 = i0 + len(M) - 1
    mov = np.arange(i0 + 1, i1)
    w = np.zeros(len(Y))
    w[mov] = 1.0
    largo = _largo(M)
    for it in range(60000):
        if it % 25 == 0:
            P = cKDTree(Y).query_pairs(1.35, output_type="ndarray")
            P = P[(np.abs(P[:, 0] - P[:, 1]) > int(2.2 / paso)) & (w[P].sum(axis=1) > 0)]
            i, j = P.T
            peso = w[i] + w[j]
        Y[mov] += 0.35 * ((Y[mov - 1] + Y[mov + 1]) / 2 - Y[mov])
        for _ in range(3):
            d = Y[i] - Y[j]
            q = np.linalg.norm(d, axis=1)
            f = 0.6 * np.maximum(1.0 - q, 0.0) / np.maximum(q, 1e-9) / peso
            np.add.at(Y, i, d * (f * w[i])[:, None])
            np.add.at(Y, j, -d * (f * w[j])[:, None])
            e = np.maximum(rb / np.hypot(Y[mov, 1], Y[mov, 2] - zc), 1.0)
            Y[mov, 1] *= e
            Y[mov, 2] = zc + (Y[mov, 2] - zc) * e
        if it % 4000 == 3999:
            ahora = _largo(Y[i0:i1 + 1])
            if largo - ahora < 0.004:
                break
            largo = ahora
    M = Y[i0:i1 + 1]
    n = int(round(_largo(M) / h)) + 1
    Z = np.vstack([X[:a], cada(M, np.linspace(0.0, _largo(M), n)), X[b + 1:]])
    s = np.arange(len(X)) * h
    W = cada(Z, s)
    falta = s - _largo(Z)                      # lo recogido, derecho en la punta de la cola
    t = (Z[-1] - Z[-5]) / np.linalg.norm(Z[-1] - Z[-5])
    W[falta > 0] = Z[-1] + falta[falta > 0, None] * t
    return W


def apretar_vueltas(X) -> list:
    """El apretado del ballestrinque doble desde X, el final del paso 6: la mano recoge lo que sobra en orden, del firme a
    la cola (las dos vueltas, la diagonal, la última), y termina con un tirón corto de la cola. Va alrededor del poste, no
    en línea recta."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    r = RECETAS["ballestrinque-doble"].radio
    zc = r + 1.0
    Z = _tensada(X, r, *VUELTAS)

    def polares(Y):
        return np.column_stack([Y[:, 0], np.unwrap(np.arctan2(-Y[:, 1], Y[:, 2] - zc)), np.hypot(Y[:, 1], Y[:, 2] - zc)])
    A, B = polares(X), polares(Z)
    cuando = np.clip((np.arange(len(X)) - VUELTAS[0]) / (VUELTAS[1] - VUELTAS[0]), 0, 1) * (1 - APRIETA_CADA)
    out = [X]
    for f in range(1, APRIETA_CUADROS + 1):
        u = _suave5(np.clip((f / APRIETA_CUADROS - cuando) / APRIETA_CADA, 0, 1))[:, None]
        x, fi, q = ((1 - u) * A + u * B).T
        Y = np.column_stack([x, -q * np.sin(fi), zc + q * np.cos(fi)])
        # En los cruces, una cuerda llega antes que la otra: la de encima sube lo que le falte para no apretarla de más.
        for _ in range(20):
            i, j = cKDTree(Y).query_pairs(APRIETA_CERCA, output_type="ndarray").T
            k = np.abs(i - j) > 10
            i, j = i[k], j[k]
            if not len(i):
                break
            ri, rj = (np.hypot(Y[n, 1], Y[n, 2] - zc) for n in (i, j))
            k = np.where(ri > rj, i, j)
            falta = np.zeros(len(Y))
            np.maximum.at(falta, k, APRIETA_CERCA - np.linalg.norm(Y[i] - Y[j], axis=1) + 1e-4)
            # Repartido hacia los lados, para que no quede un pico.
            falta = np.max([np.roll(falta, d) * (1 - (d / 9.0) ** 2) ** 2 for d in range(-8, 9)], axis=0)
            e = 1 + falta / np.hypot(Y[:, 1], Y[:, 2] - zc)
            Y[:, 1] *= e
            Y[:, 2] = zc + (Y[:, 2] - zc) * e
        out.append(Y)
    return out


# --------------------------------------------------------------------------
# La anilla de la tienda (el nudo de liberación rápida)
# --------------------------------------------------------------------------
ANILLA_CENTRO = np.array([.47, 2.38, 2.0])   # las medidas, de la sesión de las escenas
ANILLA_RADIO, ANILLA_ALAMBRE = 1.625, .25    # d: del centro al medio del alambre, y el radio del alambre
ANILLA_FUERA, ANILLA_MIN = .27, .05          # el motor mete sus mallas más que el alambre
ANILLA_SIGUE = 1.2                           # d: la mano lleva la punta hasta esto después de pasar el hueco
# Por dónde lleva la mano la punta: por la mesa, bajo el alambre, arriba por el hueco y afuera por encima.
ANILLA_VIA = [(-13.6, 3.2, .7), (-11.5, 4.3, .8), (-7.0, 4.1, .8), (-3.4, 3.4, .75), (-1.5, 2.85, .85),
              (-.35, 2.5, 1.35), (.4, 2.15, 2.15), (.62, 1.75, 3.1)]
CARRIL = 10.0                                # d: en el paso 4, a cuánto de la cola regresa la mano
APRETADO_HASTA, APRETADO_S = 60, 2.0         # el apretado corto: hasta este cuadro, en estos s


class Anilla:
    """El aro entero, para el motor."""

    def mallas_motor(self, adentro):
        from .fisica.contacto import Solido
        from .utileria import _toro
        V, F = _toro(tuple(ANILLA_CENTRO), (0.0, 0.0, 1.0), ANILLA_RADIO + ANILLA_FUERA,
                     max(ANILLA_ALAMBRE - adentro, ANILLA_MIN), 48, 8)
        return [Solido(np.asarray(V, float), np.asarray(F, np.int32))]


@contextlib.contextmanager
def _por_la_anilla():
    """El paso 2: la punta pasa por el hueco, y el motor choca con el aro y no con el palo de la ficha (que sigue en la
    guía). Si hay que guiar el lazo, los últimos d de tirar van despacio: sin eso se estiraba 1,18 %."""
    from scipy.interpolate import CubicSpline
    aro, seguir, comprobar, enhebrar = Anilla(), motor.seguir, motor.comprobar, an._tramo_largo_enhebrar

    def entrada(refs, s0, uf, ufin, h, solido=None, V=None, resto=None, suave=False):
        i = next(i for i in range(len(V)) if V[i, 2] > ANILLA_CENTRO[2]
                 and np.hypot(*(V[i] - ANILLA_CENTRO)[:2]) < ANILLA_RADIO)
        return (i + int(round(ANILLA_SIGUE / h))) * h

    def aire(p0, t0, p1, t1, alto):
        W = np.vstack([p0, ANILLA_VIA, p1])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W, axis=0), axis=1))]
        cs = CubicSpline(s, W, bc_type=((1, np.asarray(t0, float)), (1, np.array([.1, -1.0, .1]))))
        return cs(np.linspace(0, s[-1], 800))

    def guia(*a, recoger=None, **k):
        return enhebrar(*a, recoger=recoger, **({**k, "lento": an.TIRAR_LENTO} if recoger else k))
    with _con(an, _entrada=entrada, _aire=aire, _alejar_aire=lambda Q, *a, **k: Q, _tramo_largo_enhebrar=guia), \
            _con(motor, seguir=lambda x0, g, solido=None, *a, **k: seguir(x0, g, aro, *a, **k),
                 comprobar=lambda X, solido=None, *a, **k: comprobar(X, aro, *a, **k)):
        yield


@contextlib.contextmanager
def _por_el_carril():
    """El paso 4: la mano da media vuelta y regresa por un carril a CARRIL d de la cola. Traída derecho sobre su propia
    cola, la cuerda suelta se arrugaba unos 10 s."""
    aire_ficha = an._aire

    def aire(p0, t0, p1, t1, alto):
        p0, t0, p1, t1 = (np.asarray(x, float) for x in (p0, t0, p1, t1))
        d = t0[:2] / np.linalg.norm(t0[:2])
        n = np.array([d[1], -d[0]])
        if n @ (p1 - p0)[:2] < 0:
            n = -n
        R = CARRIL / 2
        th = np.linspace(0, np.pi, 60)
        arco = p0[:2] + R * np.sin(th)[:, None] * d + R * (1 - np.cos(th))[:, None] * n
        q, v, w = arco[-1], -d, t1[:2] / np.linalg.norm(t1[:2])
        D = np.linalg.norm(p1[:2] - q)
        s = np.linspace(0, 1, 200)[1:, None]
        baja = ((2 * s**3 - 3 * s**2 + 1) * q + (s**3 - 2 * s**2 + s) * v * D
                + (-2 * s**3 + 3 * s**2) * p1[:2] + (s**3 - s**2) * w * D * .8)
        Q = np.vstack([arco, baja])
        O = aire_ficha(p0, t0, p1, t1, alto)       # la altura, la de siempre
        u, uo = (np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] for C in (Q, O[:, :2]))
        return np.column_stack([Q, np.interp(u / u[-1], uo / uo[-1], O[:, 2])])
    with _con(an, _aire=aire):
        yield


def _paso_liberacion(n: int):
    return {2: _por_la_anilla, 4: _por_el_carril}.get(n, contextlib.nullcontext)()


def apretado_corto(X) -> list:
    """El apretado de la liberación en la anilla (Gabriel, 22 dic: «C»; antes, el cuadro 30): los cuadros hasta
    APRETADO_HASTA (la cuerda corre 6,5 d), repartidos en APRETADO_S segundos para que arranque y termine suave. No va
    más allá: en el 75 ya no se suelta con un tirón de 80 N."""
    X = [np.asarray(x, float) for x in X[:APRETADO_HASTA + 1]]
    s = np.maximum.accumulate([np.linalg.norm(x - X[0], axis=1).max() for x in X]) + np.arange(len(X)) * 1e-9
    t = np.linspace(0, 1, int(round(APRETADO_S * motor.FPS)) + 1)
    q = np.interp(s[-1] * t * t * (3 - 2 * t), s, np.arange(len(s)))
    q[0], q[-1] = 0, APRETADO_HASTA
    out = []
    for u in q:
        i = min(int(u), APRETADO_HASTA - 1)
        out.append(X[i] + (u - i) * (X[i + 1] - X[i]))
    return out


# --------------------------------------------------------------------------
# Las recetas y el atado
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Receta:
    """`radio` es el del poste del lugar (el de la ficha si es None) y `margen`, cuánto más lejos de él queda lo de la
    mesa. `poses(modelo)` da las pausas; `paso(n)`, el bloque en que se ata el paso n; `cuadros({n: cuadros})`, lo que
    se les hace a los pasos ya atados, y `apretado(cuadros)`, al apretado. Con `aprieta(X)`, el apretado no es el de la
    ficha: son sus cuadros, desde el último del último paso. Con `tira`, el apretado es el de la ficha, con la mano a esa
    velocidad y el motor siguiéndolo firme (`_aprieta_firme`). `tension` va a lugar.json, para la prueba de carga."""
    radio: float | None = None
    margen: float = 0.0
    poses: object = an.poses_atado
    paso: object = lambda n: contextlib.nullcontext()
    cuadros: object = None
    apretado: object = None
    aprieta: object = None
    tira: float | None = None
    tension: tuple | None = None


PALO_ARBOL = (-60.0, 60.0)   # el tronco de la tienda es más largo que esto a los dos lados del nudo
CRUCE_PEGADO = 2.0           # d: un cruce de la cuerda consigo misma tan cerca no es un cruce, es una bajada en picada
COLA_CERCA, COLA_RADIO = 30.0, 3.0   # d: la punta de la cola del paso 1, a esto del eje del tronco, y el radio de su U
LLEGA = 8.0                  # d: lo que la mano tarda en doblar, al salir de la mesa y al llegar a la corteza
SEPARA_MANO = 1.0            # d: lo que la mano separa la punta de la corteza
SEPARA_ENTRA = 10.0          # d: en cuánto camino, antes de entrar, la separa


def _poses_media_llave(modelo) -> list:
    """Las pausas de la ficha, con la cola del paso 1 en U detrás del tronco y la punta a COLA_CERCA del eje. Derecha,
    la mano traía la punta desde 206 d, y el paso 2 empezaba con 27 s en que no se veía nada (la gestora, 22 dic).
    La U va hacia el lado de donde sale el firme, al revés de las vueltas: así la segunda no pasa por debajo de ella."""
    P = an.poses_atado(modelo)
    X, h = np.asarray(P[0].X, float), P[0].h
    n0 = int(np.argmax(X[:, 1] > 0.0))                     # desde ahí va derecha, hacia atrás
    y0, sobra = X[n0, 1], (len(X) - 1 - n0) * h
    vuelta = np.pi * COLA_RADIO
    recta = (sobra - vuelta + COLA_CERCA - y0) / 2         # de ida; la de vuelta llega a COLA_CERCA
    s = np.arange(len(X) - n0) * h
    a = np.clip((s - recta) / COLA_RADIO, 0.0, np.pi)
    ida, vta = np.minimum(s, recta), np.maximum(s - recta - vuelta, 0.0)
    X = X.copy()
    X[n0:, 0] = X[n0, 0] + COLA_RADIO * (1.0 - np.cos(a))
    X[n0:, 1] = y0 + ida + COLA_RADIO * np.sin(a) - vta
    P[0] = dataclasses.replace(P[0], X=X)
    return P


def _llega_por_detras(Q) -> np.ndarray:
    """El camino de la mano `Q`, desde la punta (sobre la mesa, detrás del tronco) hasta la entrada (detrás, a media
    altura): sale hacia el tronco, sube y llega de abajo hacia arriba, junto a la corteza."""
    p, e = np.asarray(Q[0], float), np.asarray(Q[-1], float)
    a, b = p + LLEGA * np.array([0.0, -0.9, 0.4]), e - LLEGA * np.array([0.0, 0.0, 1.0])
    t = np.linspace(0.0, 1.0, 400)[:, None]
    return (1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * a + 3 * (1 - t) * t ** 2 * b + t ** 3 * e


def _separada(guia, U, entra: float, h: float, palo) -> None:
    """La punta que lleva la mano, separada de la corteza en vez de levantada (`animar.ALTO_MANO`). Levantada, bajando
    por delante del tronco retrocedía 1 d por su propio camino: los últimos 4 d de la guía medían 3,1, y la cuerda que
    sobraba se doblaba en un gancho (la media llave, 22 dic). Lejos del tronco sí va hacia arriba, sin retroceder por su
    camino, y entre el tronco y el suelo, por donde la cuerda pasa justa, no se separa."""
    F = len(U) - 1
    baja = max(1.0, an.ARRANQUE_LARGO * an.FPS)
    for f, g in enumerate(guia):
        atras = (len(g.G) - 1 - np.arange(len(g.G))) * h           # d desde la punta
        w = np.where(atras <= an.PINZA, 1.0, an._suave(1 - (atras - an.PINZA) / an.DETRAS_MANO))
        w = w * (np.asarray(g.k) > 0.0) * float(_suave5(np.clip((U[f] - entra + SEPARA_ENTRA) / SEPARA_ENTRA, 0, 1))) \
            * float(_suave5(np.clip((F - f) / baja, 0, 1)))
        j = np.flatnonzero(w > 0.0)
        if not len(j):
            continue
        y, z = g.G[j, 1], g.G[j, 2] - palo.zc
        r = np.maximum(np.hypot(y, z), 1e-9)
        cerca = (1.0 - _suave5(np.clip((r - palo.rb - 1.0) / 6.0, 0.0, 1.0)))[:, None]
        cabe = _suave5(np.clip((g.G[j, 2] - 0.5) / 3.0, 0.0, 1.0))[:, None]
        corteza = np.column_stack([np.zeros(len(j)), y / r, z / r])
        t = g.G[j[-1]] - g.G[max(j[0], j[-1] - int(an.DETRAS_MANO / h))]     # uno para toda la mano: de a un nodo, tiembla
        t = t / max(float(np.linalg.norm(t)), 1e-9)
        hacia = corteza * cabe * cerca + np.array([0.0, 0.0, 1.0]) * (1.0 - cerca)
        g.G[j] += SEPARA_MANO * w[j, None] * (hacia - (hacia @ t)[:, None] * t)     # nada por su propio camino


def _paso_media_llave(n: int):
    """El paso 2 alrededor del árbol, que tiene cinco veces el radio del palo de la ficha (22 dic):

    - El tronco va entero (PALO_ARBOL): con las puntas del palo de la ficha, 18 d de largo, el lazo suelto se salía
      por una de ellas al tirar, y la cuerda quedaba enredada a 12 d de la pose.
    - La punta entra al camino detrás del tronco, a media altura (`_llega_por_detras`): la cuerda ya pasa por debajo desde
      el paso 1. De ahí enhebra las dos vueltas.
    - Vista desde arriba, la bajada por la corteza va en picada, y ahí se contaban dos cruces de la cuerda consigo misma
      (CRUCE_PEGADO): la punta entraba al final de la segunda vuelta, la mano daba una sola y, al asentar, el motor jalaba
      de golpe la que faltaba (7 % de estirón, a 27 d de la pose).
    - Lo que lleva la mano se saca del tronco, y no se reparte cuerda (`animar._dar_holgura`): el primer nodo que entra
      al camino queda lejos de los que lleva la mano, con el resorte todavía en casi nada, y se contaba como cuerda que
      falta: el firme corría hasta 32 d.
    - La mano separa la punta de la corteza, y no hacia arriba (`_separada`).
    - Por detrás del tronco, donde no se ve, la mano va a VEL_AIRE."""
    if n != 2:
        return contextlib.nullcontext()
    enhebrar, cruces, alturas, recorrido = an._tramo_largo_enhebrar, an._referencia, an.alturas, an._recorrido_largo
    va = {}

    def reales(cc):
        return [c for c in cc if abs(c[0] - c[1]) > CRUCE_PEGADO]

    def tramo(A, B, solido=None, *a, **k):
        palo_r = solido.radio
        X = np.asarray(B.X, float)
        entra = float(np.argmax((X[:, 1] > palo_r) & (X[:, 2] >= palo_r))) * B.h - B.o
        va["entra"] = entra

        def anota(u0, u1, vel):
            def rapida(u):
                detras = entra <= u < u1 and X[min(int((B.o + u) / B.h), len(X) - 1), 1] > 2.0
                return max(vel(u), an.VEL_AIRE) if detras else vel(u)
            va["U"] = recorrido(u0, u1, rapida)
            return va["U"]
        with _con(an, _entrada=lambda *_, **__: entra, _recorrido_largo=anota, ALTO_MANO=0.0):
            return enhebrar(A, B, solido, *a, **k)

    def afuera(guia, h, palo):
        _separada(guia, va["U"], va["entra"], h, palo)
        for g in guia:
            palo.empujar(g.G, np.asarray(g.k) > 0.0)
    return _con(an, _solido_libre=_palo(*PALO_ARBOL), _tramo_largo_enhebrar=tramo, _dar_holgura=afuera,
                _alejar_aire=lambda Q, *_: _llega_por_detras(Q),
                _referencia=lambda X, h: reales(cruces(X, h)),
                alturas=lambda G, h, cc, holgura=None: alturas(G, h, reales(cc), holgura))


RECETAS = {
    "ballestrinque-doble": Receta(5.0, poses=_poses_ballestrinque_doble, paso=_paso_ballestrinque_doble,
                                  cuadros=redondear_codo, aprieta=apretar_vueltas,
                                  tension=TENSION),                              # el poste de la repisa
    "media-llave-y-dos-cotes": Receta(12.5, margen=10.0, poses=_poses_media_llave,
                                      paso=_paso_media_llave, tira=15.0),        # el árbol de la tienda
    "nudo-de-liberacion-rapida": Receta(1.0, paso=_paso_liberacion, apretado=apretado_corto),   # la anilla
}


@contextlib.contextmanager
def _aprieta_firme(vel: float):
    """El apretado con la mano a `vel` d/s y la guía firme (`animar._tramo_apretar`). En el árbol de la tienda los cotes suben
    12 d hasta la corteza: con los resortes flojos, el motor se atrasaba, y la cuerda que baja del tronco se doblaba en un
    gancho de 3,7 a 5,6 s (23 dic). Firme, va derecha, y el apretado dura 4 s en vez de 7,7."""
    with _con(an, VEL_TIRAR=vel, _tramo_apretar=functools.partial(an._tramo_apretar, firme=True)):
        yield


def datos_lugar(slug: str) -> tuple[dict, str]:
    """La especificación de la ficha con el poste del lugar y lo que va sobre la mesa corrido hacia afuera del poste lo
    que este crece (o hacia adentro lo que se achica), y la nota de qué cambia."""
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    receta = RECETAS.get(slug, Receta())
    if receta.radio is None:
        return datos, f"Copia de specs/{slug}.yaml, sin cambios."
    viejo = float(datos["anfitrion"]["radio"])
    d = receta.radio - viejo + receta.margen
    datos["anfitrion"]["radio"] = receta.radio
    for nombre, seg in datos["segmentos"].items():
        if isinstance(seg, list):          # sobre la mesa: [x, y], con el eje del poste en y = 0
            datos["segmentos"][nombre] = [[p[0], p[1] + (d if p[1] > 0 else -d)] for p in seg]
    if "encuadre" in datos:
        y0, y1 = datos["encuadre"]["y"]
        datos["encuadre"]["y"] = [y0 - max(d, 0), y1 + max(d, 0)]
    return datos, (f"Copia de specs/{slug}.yaml solo para la escena de «En la práctica»: el poste de radio "
                   f"{receta.radio} en vez de {viejo}, y lo que va sobre la mesa corrido {d:+.2f} d hacia afuera. "
                   "La ficha no cambia.")


def modelo_lugar(slug: str):
    from .construir import construir
    from .spec import desde_datos
    return construir(desde_datos(datos_lugar(slug)[0], f"{slug} (lugar)"))


def poses_lugar(slug: str, modelo) -> list:
    return RECETAS.get(slug, Receta()).poses(modelo)


def atar_paso(slug: str, spec, A, B):
    """El paso de la pose A a la B, con su receta."""
    with RECETAS.get(slug, Receta()).paso(B.n):
        return an._animar_largo_paso(spec, A, B)


def atar_lugar(slug: str, salida: Path) -> list:
    """Ata la pieza con el motor y la guarda en `salida` como `video.atar` (atado.npz, atado.json), con su
    especificación. Un nudo sin receta, igual que el video. Da los tramos."""
    from . import video
    from .procesos import mapa
    if (salida / "atado.json").exists():
        raise ValueError(f"{salida} ya tiene un atado; dale otra carpeta.")
    antes = os.environ.get("NUDOS_MOTOR")
    os.environ["NUDOS_MOTOR"] = "1"
    try:
        video.codigo_atar()   # si el código acaba de cambiar no se podría guardar: que lo diga antes de atar
        datos, nota = datos_lugar(slug)
        modelo = modelo_lugar(slug)
        # La escena no usa la variante del error común: sus fallas no detienen el atado.
        fallas = [f for f in modelo.fallas if not f.startswith("Error común")]
        if fallas:
            raise ValueError(f"{slug} en su lugar tiene fallas: {'; '.join(fallas)}")
        salida.mkdir(parents=True, exist_ok=True)
        (salida / f"{slug}-lugar.yaml").write_text(
            f"# {nota}\n" + yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")
        cambios, firme = {}, contextlib.nullcontext()
        if slug in RECETAS:
            receta, P = RECETAS[slug], poses_lugar(slug, modelo)
            pasos = [f.result() for f in mapa(atar_paso, [(slug, modelo.spec, A, B) for A, B in zip(P, P[1:])])]
            if receta.cuadros is not None:
                X = receta.cuadros({a.n: a.X for a in pasos})
                pasos = [dataclasses.replace(a, X=X[a.n]) for a in pasos]
            cambios["animar"] = lambda *_: list(pasos)
            if receta.tira is not None:
                firme = _aprieta_firme(receta.tira)
            if receta.aprieta is not None:
                def vueltas(spec, m):
                    X = receta.aprieta(pasos[-1].X[-1])
                    fallas = [f"Apretado: {f}" for f in motor.comprobar(X, an._solido_libre(spec, pasos[-1].n))]
                    return an.Animado(pasos[-1].n + 1, "apretar", X, {}, {}, {"apretar": (1, len(X) - 1)}, fallas,
                                      {"estados": len(X), "salto_max": round(max(motor.saltos(X)), 3),
                                       "distancia": round(float(np.linalg.norm(X[-1] - X[0], axis=1).max()), 3)})
                cambios["animar_apretado"] = vueltas
            if receta.apretado is not None:
                aprieta = an.animar_apretado

                def corto(spec, m):
                    a = aprieta(spec, m)
                    X = receta.apretado(a.X)
                    return dataclasses.replace(a, X=X, fases={"apretar": (1, len(X) - 1)})
                cambios["animar_apretado"] = corto
        with _con(an, **cambios), firme, _con(video, carpeta_cuadros=lambda _: salida):
            tramos, huella = video.atar(modelo, rehacer=True)
    finally:
        if antes is None:
            os.environ.pop("NUDOS_MOTOR")
        else:
            os.environ["NUDOS_MOTOR"] = antes
    (salida / "lugar.json").write_text(json.dumps(
        {"slug": slug, "h": modelo.pasos[-1].h, "huella": huella, "fallas": sum(len(t.fallas) for t in tramos),
         **({"tension": list(RECETAS[slug].tension)} if slug in RECETAS and RECETAS[slug].tension else {})},
        indent=1), encoding="utf-8")
    return tramos
