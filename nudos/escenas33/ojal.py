"""«En la práctica» del simple: el tope en el ojal del toldo (`ojal-del-toldo`).

La cuerda de la esquina del poste sube del poste, pasa por el ojal de esa esquina de abajo arriba y sigue sobre la lona;
en su punta va el simple. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos y el apretado,** sobre la lona: el atado del video acostado en ella (la mesa de la ficha es la lona),
   con el firme recto hacia el ojal, a `LIBRE` d de él. La cuerda de abajo cuelga floja.
2. **Correr** (`VEL`): la cuerda corre por el ojal hasta que el nudo topa con él; lo que sobra abajo se recoge en el
   poste, y la cuerda queda tensa. Después el toldo jala: el nudo va con el ojal.
3. **Viento:** las ráfagas mueven la lona; el nudo sigue trabado contra el ojal.

El toldo (dónde está el ojal, su normal, la lona y la cuerda de abajo en cada cuadro) viene de afuera (`Toldo`): el del
as de guía (`toldo_del_piloto`), o uno quieto. La escena no lo mueve: solo lo sigue.

La pieza: la cuerda del nudo, desde un poco antes de donde el firme entra en él, en `X`; y el firme, de ahí al ojal, por
él, y hasta el poste con su vuelta, en `cuerdas["firme"]`.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "ojal-del-toldo"
LIBRE = 10.0            # d: el firme sobre la lona, del nudo al ojal, mientras se ata
VEL = 10.0              # d/s: lo que corre la cuerda por el ojal
DOBLA = 1.0             # d: el radio con que la cuerda se dobla para pasar por el ojal
ENCIMA = 0.5            # d: el eje de la cuerda sobre la lona (la mesa de la ficha)
SOBRE_EL_ARO = 0.35     # d: lo que sube el nudo trabado, apoyado en el aro del ojal
ANTES = 0.4             # d: X empieza esto antes de donde el firme entra en el nudo
RECTA = 5.0             # °: el firme de la ficha va derecho mientras no se aparta más que esto de su dirección
BAJA = 8.0              # d: de la cuerda del motor, la escena cambia esto, junto al ojal, por la que sale de él (con
                        # 4 d, la vuelta de 70° bajo el ojal quedaba de radio 0,45: un quiebre de 26°)
ANTES_POSTE, DESPUES_POSTE = 4.0, 2.0   # d: lo que se redondea antes y después de donde la cuerda llega al poste


@dataclass
class Toldo:
    """El toldo en cada cuadro de su escena: el ojal (`c`, su centro, y `n`, su normal hacia arriba), la lona (sus
    vértices) y la cuerda del ojal al poste que da el motor (None si todavía no la mueve). `ancla`, donde la cuerda
    llega al poste, y `fin`, la vuelta en él, desde el ancla."""
    c: list
    n: list
    lona: list
    abajo: list
    ancla: np.ndarray
    fin: np.ndarray

    def __len__(self) -> int:
        return len(self.c)


def _unitario(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / max(float(np.linalg.norm(v)), 1e-12)


def hacia(c, n, ancla) -> np.ndarray:
    """La dirección en la lona del ojal hacia el poste: por ella llega el firme al ojal, desde el nudo."""
    d = np.asarray(ancla, float) - c
    return _unitario(d - (d @ n) * n)


def matriz(c, n, u, a, s: float, alza: float) -> np.ndarray:
    """La del atado acostado en la lona: la mesa de la ficha en la lona, el firme de la ficha (+y) hacia el ojal, y el
    punto `a` de la ficha (donde empieza X en el apretado) a `LIBRE` − s d antes de donde el firme empieza a doblarse
    para entrar al ojal, `alza` d más alto."""
    R = np.column_stack([np.cross(u, n), u, n])
    A = entrada(c, n, u) + alza * n
    a = np.asarray(a, float)
    return P.matriz(R, A - R @ (a + np.array([0.0, LIBRE - s, 0.0])))


def entrada(c, n, u) -> np.ndarray:
    """Donde el firme, sobre la lona, empieza a doblarse para pasar por el ojal."""
    return c - DOBLA * u + ENCIMA * n


def por_el_ojal(c, n, u, alza: float = 0.0, puntos: int = 12) -> np.ndarray:
    """El cuarto de vuelta con que el firme pasa por el ojal: de la entrada, yendo hacia u, a abajo del ojal, yendo
    hacia −n."""
    O = c - DOBLA * u + (ENCIMA + alza - DOBLA) * n
    a = np.linspace(0.0, math.pi / 2, puntos)[:, None]
    return O + DOBLA * (np.cos(a) * n + np.sin(a) * u)


def recto_hasta(X, giro: float = RECTA) -> int:
    """El primer nodo de la cuerda X (en la ficha) donde el firme deja de ir derecho: donde la cuerda se aparta más de
    `giro` grados de la dirección con que llega desde su punta. Ahí entra en el nudo."""
    X = np.asarray(X, float)
    D = np.diff(X, axis=0)
    D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-12)
    ang = np.degrees(np.arccos(np.clip(D @ D[0], -1.0, 1.0)))
    return int(np.argmax(ang > giro))


def sobre_la_lona(W, lona, c, n, desde=None, radio: float = 40.0) -> np.ndarray:
    """Los puntos W (puestos sobre el plano del ojal) corridos a lo largo de n lo que la lona se aparta de ese plano
    debajo de ellos: una superficie suave (de segundo grado, por mínimos cuadrados) por los vértices de la lona a menos
    de `radio` del ojal. Con la malla de la lona, de 8,5 d, un promedio de los vértices cercanos le hacía quiebres. Con
    `desde`, lo que se aparta más que en ese punto: ahí la cuerda sigue en el firme, que entra al ojal."""
    L = np.asarray(lona, float)
    W = np.asarray(W, float)
    a = _unitario(np.cross(n, [1.0, 0.0, 0.0]) if abs(n[0]) < 0.9 else np.cross(n, [0.0, 1.0, 0.0]))
    b = np.cross(n, a)
    dL = L - c
    x, y, hL = dL @ a, dL @ b, dL @ n
    cerca = np.hypot(x, y) < radio
    if cerca.sum() < 8:
        return W
    x, y, hL = x[cerca], y[cerca], hL[cerca]

    def base(x, y):
        return np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])

    coef = np.linalg.lstsq(base(x, y), hL, rcond=None)[0]
    dW = W - c
    h = base(dW @ a, dW @ b) @ coef
    if desde is not None:
        d0 = np.asarray(desde, float) - c
        h = h - float((base(np.array([d0 @ a]), np.array([d0 @ b])) @ coef)[0])
    return W + h[:, None] * n


def _abajo_tenso(c, n, u, Q, alza: float, h: float) -> np.ndarray:
    """La cuerda de abajo con la del motor (`Q`, del ojal al ancla): sale del ojal hacia abajo y se une a ella a
    `BAJA` d del ojal."""
    D = P.remuestrear(np.asarray(Q, float), h)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    i = int(np.searchsorted(s, BAJA))
    t = _unitario(D[min(i + 2, len(D) - 1)] - D[max(i - 2, 0)])
    B = por_el_ojal(c, n, u, alza)[-1]
    return P.unir(P.curva(B, -n, D[i], t, n=80), D[i:])


def _abajo_flojo(c, n, u, ancla, llega, largo: float, alza: float) -> np.ndarray:
    """La cuerda de abajo floja, del ojal al ancla, con `largo` d: la comba que le da ese largo."""
    B = por_el_ojal(c, n, u, alza)[-1]

    def con(comba):
        return P.curva(B, -n, ancla, llega, comba=comba, n=400)

    if P.largo(con(0.0)) >= largo:
        return con(0.0)
    a, b = 0.0, 1.0
    while P.largo(con(b)) < largo and b < 400.0:
        a, b = b, 2.0 * b
    for _ in range(40):
        m = 0.5 * (a + b)
        a, b = (m, b) if P.largo(con(m)) < largo else (a, m)
    return con(0.5 * (a + b))


def _relleno(T, n: int) -> np.ndarray:
    out = np.full((n, 3), np.nan)
    T = np.asarray(T, float)
    out[:len(T)] = T[:n]
    return out


def armar(Xs: list, fases: dict, fallas: list, toldo_de, h: float, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas) y el toldo:
    `toldo_de(cuadros_atado, cuadros_correr)` da el `Toldo` de cada cuadro de la escena y desde qué cuadro de ella el
    toldo jala (la cuerda ya tensa). Los nodos, cada h."""
    Xf = np.asarray(Xs[-1], float)
    entra = recto_hasta(Xf)
    j0 = max(0, entra - int(round(ANTES / h)))
    a_x = Xf[j0].copy()                       # el firme es recto hasta ahí en todos los cuadros del atado
    n_atado = len(Xs)
    correr = max(2, int(round(LIBRE / VEL * P.FPS)))
    T, viento = toldo_de(n_atado, correr)
    F = len(T)
    fases = dict(fases)
    fases["correr"] = (n_atado - 1, viento)
    fases["viento"] = (viento, F - 1)

    # Lo que la cuerda de abajo mide tensa, cuando el nudo topa: con ese largo, más lo que todavía está sobre la lona,
    # cuelga floja mientras corre.
    k_tensa = next((k for k in range(F) if T.abajo[k] is not None), None)
    if k_tensa is None:
        tensa = None
    else:
        c, n = np.asarray(T.c[k_tensa], float), np.asarray(T.n[k_tensa], float)
        tensa = P.largo(_abajo_tenso(c, n, hacia(c, n, T.ancla), T.abajo[k_tensa], SOBRE_EL_ARO, h))
    llega = _unitario(T.fin[1] - T.fin[0]) if len(T.fin) > 1 else None

    X, firme = [], []
    for f in range(F):
        c, n = np.asarray(T.c[f], float), np.asarray(T.n[f], float)
        u = hacia(c, n, T.ancla)
        if f < n_atado:
            s, alza, Q = 0.0, 0.0, Xs[f]
        else:
            g = min(1.0, (f - n_atado + 1) / correr)
            g = g * g * (3 - 2 * g)
            s, alza, Q = g * LIBRE, g * SOBRE_EL_ARO, Xf
        W = P.en_el_mundo(matriz(c, n, u, a_x, s, alza), np.asarray(Q, float)[j0:])
        A = entrada(c, n, u) + alza * n
        W = sobre_la_lona(W, T.lona[f], c, n, desde=A)
        X.append(W)
        encima = np.array([W[0], A]) if np.linalg.norm(A - W[0]) > 0.05 else np.array([A])
        arco = por_el_ojal(c, n, u, alza)
        if T.abajo[f] is not None:
            abajo = _abajo_tenso(c, n, u, T.abajo[f], alza, h)
        else:
            largo = (tensa if tensa is not None else 1.02 * float(np.linalg.norm(T.ancla - arco[-1]))) + (LIBRE - s)
            abajo = _abajo_flojo(c, n, u, T.ancla, llega if llega is not None else -n, largo, alza)
        Fm = P.remuestrear(P.unir(P.remuestrear(encima, h) if len(encima) > 1 else encima, arco, abajo, T.fin), h)
        # La cuerda del motor llega derecha al poste, y la vuelta de utilería sale de lado: se redondea esa junta.
        i_a = int(np.argmin(np.linalg.norm(Fm - T.ancla, axis=1)))
        firme.append(P.redondear(Fm, max(i_a - int(ANTES_POSTE / h), 1), min(i_a + int(DESPUES_POSTE / h), len(Fm) - 2)))
    n_f = max(len(q) for q in firme) + 2
    cuerdas = {"firme": {"desde": 0, "pos": np.array([_relleno(q, n_f) for q in firme])}}
    fallas_q, peor = P.quiebres(X, cuerdas, F, [("firme", True), ("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "libre": LIBRE, "corre": round(LIBRE, 2),
               "quiebre": max((a for nombre, (a, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor, "nodos_firme": n_f}
    return Escena33(X, fases, list(fallas) + fallas_q, medidas, cuerdas=cuerdas,
                    datos={"ojal": {"c": [np.asarray(c, float).tolist() for c in T.c],
                                    "n": [np.asarray(n, float).tolist() for n in T.n]}})


def toldo_del_piloto(ap: dict, l):
    """El toldo del as de guía (`ap`, su «En la práctica»), en el comedor `l`: quieto como queda puesto mientras se
    ata y corre la cuerda, y después lo que hace en «tensar el toldo» (jala la esquina hacia el poste) y en «viento».
    Da `toldo_de` para `armar`."""
    from .. import utileria as U
    from ..practica import cuerda_en
    a, b = (int(v) for v in ap["fases"]["tensar el toldo"])
    v1 = int(ap["fases"]["viento"][1])
    p = l.objeto("poste").datos
    ancla = np.asarray(U.anclas_comedor(l)[0], float)
    fin = U.vuelta(p["en"], p["r"], ancla[2], tuple(ancla[:2]))
    hechos: dict = {}

    def en(k):
        if k not in hechos:
            c, n = U.ojales_en(ap, k)[1]
            Q = cuerda_en(ap, "lado-poste", k)
            hechos[k] = (np.asarray(c, float), np.asarray(n, float), U.lona_en(ap, k),
                         None if Q is None else U.catmull_rom_puntos(Q))
        return hechos[k]

    def toldo_de(n_atado: int, correr: int):
        ks = [a] * (n_atado + correr - 1) + list(range(a, v1 + 1))
        cs, ns, lonas, abajos = zip(*(en(k) for k in ks))
        viento = n_atado + correr - 2 + (b - a)
        return Toldo(list(cs), list(ns), list(lonas), list(abajos), ancla, fin), viento

    return toldo_de


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del simple con los tramos del atado del video (`video.atar`) y el toldo del as de guía, como quedó
    guardado (`video.practica`)."""
    from pathlib import Path
    from .. import lugares as L
    from ..prueba_falla import cargar
    from ..video import carpeta_cuadros
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    ap = cargar("practica", Path(carpeta_cuadros("as-de-guia")))["aplicacion"]
    return armar(Xs, fases, fallas, toldo_del_piloto(ap, L.lugar("comedor")), h, aviso=aviso)
