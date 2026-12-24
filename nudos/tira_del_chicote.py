"""La falla de un nudo que se suelta de un tirón del chicote, atado en su poste.

Su `falla` pide más que el tirón del firme (nudos/en_su_poste.py): el bien hecho aguanta ese tirón «y solo se suelta al
tirar del chicote». Una mano tira del firme; cuando el nudo aguanta, otra toma el chicote, saca el seno y se abre, y la
del firme, que sigue tirando, se lleva la cuerda. Con el error, el tirón es el de siempre. Y el otro error, apretarlo
tirando del chicote, es la mano del chicote sola, con el firme suelto (`otros`).

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from . import en_su_poste as E
from .dos_manos import AGUANTA, con_manos, del_chicote, del_firme
from .fisica.usar import FPS, Usado

# Lo que hay que sacar el chicote para que salga el seno, en d: su ida y su vuelta, desde donde sale del lazo.
NUDOS = {"nudo-de-liberacion-rapida": 36.0}
# El otro error que es tirar del chicote: su título en la especificación.
OTROS = {"nudo-de-liberacion-rapida": "Tirar del chicote para apretar"}
MAXIMO = 18.0           # s: lo más que dura: el tirón, el chicote y la cuerda que se va
CADA = 6                # cuadros: cada cuántos se cuentan los cruces


def afuera(X, largo: float = 60.0) -> np.ndarray:
    """Por dónde va la mano del chicote: derecho, hacia donde ya apuntaba la punta, a ras de la mesa."""
    X = np.asarray(X, float)
    d = X[-1] - X[-6]
    d[2] = 0.0
    p = X[-3:].mean(axis=0)
    return np.array([p, p + largo * d / np.linalg.norm(d)])


def deshecho(Xs, h: float) -> int | None:
    """El cuadro desde el que la cuerda ya no se cruza a sí misma, o None si termina con cruces."""
    from .cruces import encontrar_cruces
    ks = [*range(0, len(Xs) - 1, CADA), len(Xs) - 1]
    ultimo = next((i for i in reversed(range(len(ks))) if len(encontrar_cruces(np.asarray(Xs[ks[i]], float), h))), None)
    return 0 if ultimo is None else None if ultimo == len(ks) - 1 else ks[ultimo + 1]


def _hasta(u: Usado, i: int, **medidas) -> Usado:
    """El uso hasta su cuadro i."""
    n = min(len(u.X), i + 1)
    return replace(u, X=u.X[:n], manos=u.manos[:n], fases={k: (a, min(b, n - 1)) for k, (a, b) in u.fases.items() if a < n},
                   medidas={**u.medidas, "corrida": u.medidas["segundos"], "cuadros": n, "segundos": round((n - 1) / FPS, 2), **medidas})


def _se_deshace(u: Usado, X) -> Usado:
    """El uso hasta E.DESPUES s después de que el nudo se deshace (sin cruces, o con la cuerda fuera del poste)."""
    k = deshecho(u.X, float(np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1).mean()))
    if k is None and u.medidas["libre"] is None:
        u.fallas.append(f"al tirar del chicote, el nudo no se deshizo ({u.medidas})")
        return u
    return u if k is None else _hasta(u, k + round(E.DESPUES * FPS), deshecho=round(k / FPS, 2))


def aguanta_y_se_suelta(X, anfitrion, saca: float) -> Usado:
    """El nudo bien hecho: se tira del firme y, cuando aguanta, del chicote, `saca` d."""
    manos = []

    def arma(X, firme):
        manos.append(del_firme(firme))
        manos.append(del_chicote(X, afuera(X), saca, espera=manos[0]))
        return manos
    with con_manos(arma, MAXIMO):
        u = E.tirar(X, anfitrion)
    toma = manos[1].toma
    u.medidas["aguanta"] = None if toma is None else round(toma - AGUANTA, 2)
    if toma is None:
        u.fallas.append(f"bien hecho, el nudo no aguantó el tirón del firme ({u.medidas})")
        return u
    return _se_deshace(u, X)


def solo_del_chicote(X, anfitrion, saca: float) -> Usado:
    """Se aprieta tirando del chicote, con el firme suelto."""
    with con_manos(lambda X, firme: [del_chicote(X, afuera(X), 2 * saca)], MAXIMO):
        return _se_deshace(E.tirar(X, anfitrion), X)


def falla(spec, modelo, pasos=None, terminado=None) -> tuple[Usado, Usado]:
    """Como `en_su_poste.falla`: (bien, mal)."""
    from .animar import poses_atado, poses_con_error
    mal = poses_con_error(modelo, pasos)[-1].X if terminado is None else terminado
    ub = aguanta_y_se_suelta(poses_atado(modelo)[-1].X, spec.anfitrion, NUDOS[spec.slug])
    um = E.tirar(mal, spec.anfitrion)
    if um.medidas["libre"] is None:
        um.fallas.append(f"con el error, la cuerda no salió del poste ({um.medidas}): la falla no se ve")
    return ub, um


def otros(spec, modelo) -> dict[str, Usado]:
    """La falla de «Tirar del chicote para apretar», por su lugar en la especificación (`otro-1`…)."""
    from .animar import poses_atado
    return {f"otro-{i}": solo_del_chicote(poses_atado(modelo)[-1].X, spec.anfitrion, NUDOS[spec.slug])
            for i, o in enumerate(spec.error.otros, 1) if o.titulo == OTROS.get(spec.slug)}
