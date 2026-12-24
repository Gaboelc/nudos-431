"""La falla de un nudo que se suelta de un tirón del chicote, atado en su poste.

Su `falla` pide más que el tirón del firme (nudos/en_su_poste.py): el bien hecho aguanta ese tirón «y solo se suelta al
tirar del chicote». Una mano tira del firme; cuando el nudo aguanta, otra toma el chicote, saca el seno y se abre, y la
del firme, que sigue tirando, se lleva la cuerda. Con el error, el tirón es el de siempre. Y el otro error, apretarlo
tirando del chicote, es la mano del chicote sola, con el firme suelto (`otros`). Esa tira derecho hacia afuera del poste
(`enfrente`): tirando hacia donde apunta la punta, casi a lo largo del poste, nada sujeta el nudo flojo, y se fue entero por
el poste, 42 d, sin abrirse. Hacia afuera, el poste lo detiene: el seno sale, y a los 4 s ya no hay nudo (24 dic).

Los dos usos no parten del mismo nudo: el bien hecho parte apretado, como lo deja el video (`apretado`), y el del error,
flojo, como queda en el último paso, porque con el error el tirón que lo aprieta es el que lo deshace. No es la misma
prueba. Partiendo flojo, el bien hecho siguió atado los 18 s que duraba el uso, pero subiendo todavía hacia el poste, y el
del error se deshizo a los 3,6 s (23 dic). Partiendo apretado, el bien hecho aguanta desde los 0,8 s, y con los mismos 30 N
el chicote sale a poco más de 1 d/s: el firme se suelta a los 19,1 s, y a los 19,5 ya no hay nudo (24 dic). Ese tramo,
de lo mismo, va más rápido en lo que se guarda para el video (`apurado`).

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from . import en_su_poste as E
from .anfitrion import solido
from .dos_manos import AGUANTA, con_manos, del_chicote, del_firme
from .fisica.usar import FPS, Usado

# Lo que hay que sacar el chicote para que salga el seno, en d: su ida y su vuelta, desde donde sale del lazo.
NUDOS = {"nudo-de-liberacion-rapida": 36.0}
# El otro error que es tirar del chicote: su título en la especificación.
OTROS = {"nudo-de-liberacion-rapida": "Tirar del chicote para apretar"}
MAXIMO = 32.0           # s: lo más que dura: el tirón, el chicote y la cuerda que se va
RIZO = 1                # cruces: con uno solo no hay nudo, sea cual sea; es un rizo de la cuerda ya suelta
# Lo que se apura del chicote, en s del motor: desde que lleva SALE tirando hasta ANTES de que no quede nudo, en RAPIDO.
SALE, ANTES, RAPIDO = 1.0, 1.0, 3.0
RAMPA = 0.4             # s: lo que tarda en llegar a esa rapidez, y en volver a la del motor
CADA = 6                # cuadros: cada cuántos se cuentan los cruces


def afuera(X, largo: float = 60.0) -> np.ndarray:
    """Por dónde va la mano del chicote: derecho, hacia donde ya apuntaba la punta, a ras de la mesa."""
    X = np.asarray(X, float)
    d = X[-1] - X[-6]
    d[2] = 0.0
    p = X[-3:].mean(axis=0)
    return np.array([p, p + largo * d / np.linalg.norm(d)])


def enfrente(X, largo: float = 60.0) -> np.ndarray:
    """Por dónde va la mano del chicote cuando nadie tiene el firme: derecho hacia afuera del poste, como la del firme en
    `en_su_poste.camino`, desde donde está la punta y hacia el lado en que ya estaba."""
    p = np.asarray(X, float)[-3:].mean(axis=0)
    return np.array([p, p + (0.0, np.copysign(largo, p[1]), 0.0)])


def deshecho(Xs, h: float) -> int | None:
    """El cuadro desde el que la cuerda ya no se cruza a sí misma, o None si termina con cruces."""
    from .cruces import encontrar_cruces
    ks = [*range(0, len(Xs) - 1, CADA), len(Xs) - 1]
    ultimo = next((i for i in reversed(range(len(ks))) if len(encontrar_cruces(np.asarray(Xs[ks[i]], float), h))), None)
    return 0 if ultimo is None else None if ultimo == len(ks) - 1 else ks[ultimo + 1]


def suelto(Xs, h: float) -> int | None:
    """El primer cuadro en que ya no queda nudo: la cuerda se cruza una vez o ninguna. Lo que haga después la cuerda suelta
    no cuenta. None si siempre se cruza más."""
    from .cruces import encontrar_cruces
    return next((k for k in range(0, len(Xs), CADA) if len(encontrar_cruces(np.asarray(Xs[k], float), h)) <= RIZO), None)


def apurado(u: Usado, a: int, b: int, dura: float = RAPIDO) -> Usado:
    """El uso con sus cuadros de a a b en `dura` s, más rápido y con la entrada y la salida suaves. Entre dos cuadros del
    motor, la cuerda va en línea recta. Si ese tramo ya dura menos, queda como está."""
    n = round(dura * FPS)
    if b - a <= n:
        return u
    s = np.clip(np.minimum(np.arange(n) + 0.5, n - 0.5 - np.arange(n)) / (RAMPA * FPS), 0.0, 1.0)
    s = s * s * (3 - 2 * s)
    paso = 1.0 + (b - a - n) / s.sum() * s              # cuántos cuadros del motor avanza cada uno del video
    q = np.concatenate([np.arange(a + 1), a + np.cumsum(paso), np.arange(b + 1, len(u.X))])
    i = np.clip(np.floor(q + 1e-9).astype(int), 0, len(u.X) - 1)
    j = np.minimum(i + 1, len(u.X) - 1)
    X = [np.asarray(u.X[k], float) + (z - k) * (np.asarray(u.X[m], float) - np.asarray(u.X[k], float)) for z, k, m in zip(q, i, j)]
    va = lambda k: int(np.searchsorted(q, k - 1e-6))   # noqa: E731
    return replace(u, X=X, manos=[u.manos[k] for k in i], fases={k: (va(x), min(va(y), len(q) - 1)) for k, (x, y) in u.fases.items()},
                   medidas={**u.medidas, "apurado": (round(a / FPS, 2), round(b / FPS, 2), round(float(paso.max()), 1)),
                            "cuadros": len(q), "segundos": round((len(q) - 1) / FPS, 2)})


def _hasta(u: Usado, i: int, anfitrion, **medidas) -> Usado:
    """El uso hasta su cuadro i. Lo que la cuerda se corre por el poste se vuelve a mirar en lo que queda."""
    n = min(len(u.X), i + 1)
    poste = solido(anfitrion)
    xs = [np.asarray(x, float)[k, 0] for x in u.X[:n] if len(k := E.en_el_poste(x, poste, E.CERCA))]
    sobre = (round(float(min(x.min() for x in xs)), 1), round(float(max(x.max() for x in xs)), 1)) if xs else None
    fallas = list(u.fallas)
    if sobre is None or (sobre[0] >= poste.desde + 1 and sobre[1] <= poste.hasta - 1):
        fallas = [f for f in fallas if not f.startswith("la cuerda se corre por el poste")]
    return replace(u, X=u.X[:n], manos=u.manos[:n], fases={k: (a, min(b, n - 1)) for k, (a, b) in u.fases.items() if a < n},
                   fallas=fallas, medidas={**u.medidas, "corrida": u.medidas["segundos"], "cuadros": n,
                                           "segundos": round((n - 1) / FPS, 2), "sobre_el_poste": sobre, **medidas})


def _se_deshace(u: Usado, X, anfitrion, de: str = "chicote") -> Usado:
    """El uso, tirando del `de`, hasta E.DESPUES s después de que el nudo se deshace. Tirando del firme, cuando la cuerda ya
    no se cruza, o sale del poste; del chicote, cuando ya no queda nudo (`suelto`): lo que sigue es la cuerda suelta, que
    se corre hasta más allá de la punta del poste."""
    k = (suelto if de == "chicote" else deshecho)(u.X, float(np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1).mean()))
    if k is None and u.medidas["libre"] is None:
        u.fallas.append(f"al tirar del {de}, el nudo no se deshizo ({u.medidas})")
        return u
    return u if k is None else _hasta(u, k + round(E.DESPUES * FPS), anfitrion, deshecho=round(k / FPS, 2))


def apretado(modelo) -> np.ndarray:
    """El nudo bien hecho ya apretado, como lo deja el video: el último cuadro de su atado."""
    from .video import atar
    ultimo = atar(modelo)[0][-1]
    if ultimo.modo != "apretar":
        raise ValueError(f"{modelo.spec.slug}: el video no aprieta el nudo terminado")
    return np.asarray(ultimo.X[-1], float)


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
    u = _se_deshace(u, X, anfitrion)
    k = u.medidas.get("deshecho")
    return u if k is None else apurado(u, round((toma + SALE) * FPS), round((k - ANTES) * FPS))


def con_el_error(X, anfitrion) -> Usado:
    """El nudo con el error: se tira del firme hasta que se deshace. Lo que sigue, la cuerda que sale del poste, no se ve."""
    return _se_deshace(E.tirar(X, anfitrion), X, anfitrion, "firme")


def solo_del_chicote(X, anfitrion, saca: float) -> Usado:
    """Se aprieta tirando del chicote hacia afuera del poste, con el firme suelto."""
    with con_manos(lambda X, firme: [del_chicote(X, enfrente(X), 2 * saca)], MAXIMO):
        return _se_deshace(E.tirar(X, anfitrion), X, anfitrion)


def falla(spec, modelo, pasos=None, terminado=None) -> tuple[Usado, Usado]:
    """Como `en_su_poste.falla`: (bien, mal). El bien hecho parte apretado y el del error, flojo."""
    from .animar import poses_con_error
    mal = poses_con_error(modelo, pasos)[-1].X if terminado is None else terminado
    return aguanta_y_se_suelta(apretado(modelo), spec.anfitrion, NUDOS[spec.slug]), con_el_error(mal, spec.anfitrion)


def otros(spec, modelo) -> dict[str, Usado]:
    """La falla de «Tirar del chicote para apretar», por su lugar en la especificación (`otro-1`…)."""
    from .animar import poses_atado
    return {f"otro-{i}": solo_del_chicote(poses_atado(modelo)[-1].X, spec.anfitrion, NUDOS[spec.slug])
            for i, o in enumerate(spec.error.otros, 1) if o.titulo == OTROS.get(spec.slug)}
