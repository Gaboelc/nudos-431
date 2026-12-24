"""La falla de un nudo en su poste cuando el firme viene acostado a lo largo del palo, como en la vuelta de braza.

El tirón es el de nudos/en_su_poste.py, con dos diferencias. El firme toca el palo mucho antes de rodearlo, así que
la mano se pone enfrente de donde empieza a rodearlo (`donde_rodea`) y no en medio de lo que toca. Y se ve solo lo
que dice la falla (`recorta`): con el error, hasta que la cuerda deja de abrazar el palo; después, su cola enrollada
se atora entre el palo y la mesa, que están a un grueso de cuerda, y tarda 6 s más en salir. Bien hecho, hasta que
lo que falta es acomodarse unos milímetros. La corrida sigue siendo entera: lo que se ve se corta después de
comprobar que el nudo bien hecho aguanta y que con el error la cuerda queda libre.

Va aparte de en_su_poste.py porque la huella de los errores guardados lleva ese archivo: cambiarlo pide atar otra
vez el del ballestrinque. Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import replace

import numpy as np

from . import en_su_poste as E
from .fisica.usar import FPS, TOMA_FIRME, Usado

NUDOS = ("vuelta-de-braza",)
RODEA = 2.0, 10.0       # d y grados: la cuerda ya rodea el poste si en ese largo gira eso alrededor de él
MAXIMO = 20.0           # s: lo más que dura la corrida (la cola sale a los 16)
ABRAZA = 0.5            # vueltas: con menos de media, la cuerda solo pasa por un lado del palo
EMPALMA = 6.0           # d de la cola en que se reparte lo que su punta queda corrida de la del paso bien hecho
QUIETO = 0.5            # d: el nudo bien hecho ya aguanta si en VENTANA nada se mueve más que esto
VENTANA = 0.5           # s


def va_acostado(spec) -> bool:
    """Si la falla del error es la de este módulo."""
    return E.va_en_un_poste(spec) and spec.slug in NUDOS


def _con_su_cola(E, P):
    """La pose E del error con la cola de la pose P del paso bien hecho, que pasa por encima del palo.
    `animar.pose_con_ficha` la acuesta otra vez en línea recta, sin mirar el anfitrión: en el paso 3 de la braza
    entraba 3,7 d en el palo, y el motor no podía llegar a la pose ni salir de ella."""
    s = np.arange(len(E.X)) * E.h - (E.o + E.largo)
    cola = s > 0
    k = int(np.argmax(cola)) - 1
    u = np.clip(s[cola] / EMPALMA, 0.0, 1.0)[:, None]
    X = np.array(E.X, float)
    X[cola] = P.X[cola] + (X[k] - P.X[k]) * (1 - u * u * (3 - 2 * u))
    return replace(E, X=X)


@contextmanager
def atando(spec):
    """Mientras se ata el error de un nudo de este módulo, `animar.pose_error` da la pose con su cola por encima del
    palo. No se corrige allá porque ese archivo entra al sello del atado de los 36."""
    if not va_acostado(spec):
        yield
        return
    from . import animar
    antes = animar.pose_error

    def pose_error(modelo):
        A, E = antes(modelo)
        return A, _con_su_cola(E, next(p for p in animar.poses_video(modelo) if p.n == E.n))
    animar.pose_error = pose_error
    try:
        yield
    finally:
        animar.pose_error = antes


def donde_rodea(X, poste) -> int:
    """El nodo en que el firme de la cuerda X empieza a rodear el poste: desde que lo toca, el primero en que gira."""
    X = np.asarray(X, float)
    desde = int(E.en_el_poste(X, poste)[0])
    a = np.degrees(np.unwrap(poste.cilindricas(X)[1]))[desde:]
    k = max(1, round(RODEA[0] / float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean())))
    return desde + int(np.argmax(np.abs(a[k:] - a[:-k]) >= RODEA[1]))


def camino(X, poste, n: int = 60) -> np.ndarray:
    """Como `en_su_poste.camino`, con la mano enfrente de donde el firme empieza a rodear el poste."""
    X = np.asarray(X, float)
    k, p0 = donde_rodea(X, poste), X[:TOMA_FIRME].mean(axis=0)
    lado = math.copysign(1.0, p0[1])
    firme = float(np.linalg.norm(np.diff(X[:k + 1], axis=0), axis=1).sum())
    p2 = np.array([X[k, 0], lado * max(poste.rb + firme, abs(p0[1]) + 1.0), p0[2]])
    p1 = np.array([X[k, 0], (p0[1] + p2[1]) / 2, p0[2]])
    u = np.linspace(0, 1, n)[:, None]
    return np.vstack([(1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2, p2 + (0.0, lado, 0.0)])


@contextmanager
def _acostado():
    """`en_su_poste.tirar` con el camino y el máximo de aquí. No son argumentos suyos porque cambiar ese archivo
    vence el error guardado del ballestrinque."""
    antes = E.camino, E.MAXIMO
    E.camino, E.MAXIMO = camino, MAXIMO
    try:
        yield
    finally:
        E.camino, E.MAXIMO = antes


def _hasta(u: Usado, i: int, medida: str) -> Usado:
    """El uso `u` hasta su cuadro i, con lo que dura y, en `medida`, cuándo pasa lo que lo termina."""
    n = min(len(u.X), i + 1)
    medidas = {**u.medidas, "cuadros": n, "segundos": round((n - 1) / FPS, 2), "corrida": u.medidas["segundos"], **{medida: round(i / FPS, 2)}}
    return replace(u, X=u.X[:n], manos=u.manos[:n], fases={k: (a, min(b, n - 1)) for k, (a, b) in u.fases.items() if a < n}, medidas=medidas)


def recorta(ub: Usado, um: Usado, poste) -> tuple[Usado, Usado]:
    """Lo que se ve de cada uso. El del error, hasta E.DESPUES s después de que la cuerda deja de abrazar el poste; el
    bien hecho, hasta que nada se mueve más de QUIETO en VENTANA. Si alguno tiene fallas, va entero."""
    if ub.fallas or um.fallas:
        return ub, um
    abraza = [i for i, x in enumerate(um.X) if E.vueltas(x, poste) >= ABRAZA]
    k = round(VENTANA * FPS)
    mueve = [i for i in range(k, len(ub.X)) if np.linalg.norm(ub.X[i] - ub.X[i - k], axis=1).max() > QUIETO]
    return (_hasta(ub, (mueve[-1] if mueve else 0) + 1, "quieto"),
            _hasta(um, abraza[-1] + 1 + round(E.DESPUES * FPS), "suelta"))


def falla(spec, modelo, pasos=None, terminado=None) -> tuple[Usado, Usado]:
    """Como `en_su_poste.falla`: (bien, mal), con lo que se ve de cada uno."""
    from .anfitrion import solido
    with _acostado():
        ub, um = E.falla(spec, modelo, pasos, terminado)
    return recorta(ub, um, solido(spec.anfitrion))
