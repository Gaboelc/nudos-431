"""Los nudos con que terminan las cuerdas de las escenas (Gabriel, 21 dic: «A, pero también el perímetro»): la media llave
y dos cotes en un árbol o un poste, y el nudo de liberación rápida en la anilla de la tienda.

Cada uno es el de su ficha con el poste del grosor de su lugar (`ficha_en`): la misma especificación con otro radio, y lo
que va sobre la mesa corrido hacia afuera del poste lo que este crece. Se construye sin el motor, y `construir` comprueba
en cada paso los cruces de la ficha: una copia que los cambia no sale (`terminado`).

Los usan las escenas y `lugares.py`, para que la previa y el lugar terminen igual."""
from __future__ import annotations

import functools
import math

import numpy as np

from . import puesto as P

LLAVE = "media-llave-y-dos-cotes"
LIBERACION = "nudo-de-liberacion-rapida"
MARGEN_ARBOL = 5.0       # d: lo que se alejan los cotes del árbol, además de lo que crece: con menos, la cuerda que baja del
                         # tronco dobla a menos de 0,9 d para rodear el firme
MARGEN_POSTE = 0.0
FIRME = 18.5             # d: de la cara del poste (más el margen) a donde termina el firme de la media llave: 7 d después del último
                         # cote, donde ya va en su línea; de ahí sigue la cuerda de la escena
FIRME_SALE = 7.0         # d: de la cara del poste (más el margen) a donde el firme ya salió del último cote (`_por_su_linea`)
FIRME_ANILLA = 18.0      # d: lo mismo, del nudo de liberación
CHICOTE = 12.0           # d: lo que se alarga el chicote de la ficha, que termina al salir del último cote (un palmo)
CHICOTE_DOBLA = 2.0      # d: y el radio con que termina de caer: ya sale hacia abajo
SOBRE_LA_CARA = 0.6      # d: el firme empieza a inclinarse a esto de la cara del poste
INCLINA_R = 4.0          # d: y dobla con este radio
RADIO_ANILLA = 0.5       # d: el radio del poste de la ficha en la anilla: el menor que puede rodear una cuerda sin
                         # quebrarse. El alambre es más fino, y la cuerda lo toca por adentro, de donde tira
MARGEN_ANILLA = 1.0
CUELGA_DESDE = 4.8       # d: a los lados del nudo de liberación, donde el seno y el chicote empiezan a caer
CUELGA_R = 4.0
CUELGA = 60.0            # grados
Z = np.array([0.0, 0.0, 1.0])


def ficha_en(slug: str, radio: float, margen: float = 0.0):
    """La especificación de `slug` con su poste de radio `radio`: lo que va sobre la mesa (los segmentos que no están sobre el
    poste) se corre hacia afuera del poste lo que crece, y `margen` más. No cambia ni los pasos ni los cruces."""
    import yaml

    from .. import SPECS
    from ..spec import desde_datos
    datos = yaml.safe_load((SPECS / f"{slug}.yaml").read_text(encoding="utf-8"))
    d = float(radio) - float(datos["anfitrion"]["radio"]) + margen
    datos["anfitrion"]["radio"] = float(radio)
    for nombre, seg in datos["segmentos"].items():
        if isinstance(seg, list):
            datos["segmentos"][nombre] = [[p[0], p[1] + d * math.copysign(1.0, p[1]), *p[2:]] for p in seg]
    a, b = datos["encuadre"]["y"]
    datos["encuadre"]["y"] = [a - max(d, 0.0), b + max(d, 0.0)]
    return desde_datos(datos, f"{slug} (radio {radio})")


@functools.lru_cache(maxsize=None)
def terminado(slug: str, radio: float, margen: float = 0.0) -> tuple[np.ndarray, float]:
    """El nudo apretado de `ficha_en`, sin el motor, y la altura del eje de su poste. Falla si algún paso no tiene los cruces
    de la ficha o dobla de más."""
    import os

    from ..anfitrion import Poste
    from ..construir import construir
    spec = ficha_en(slug, radio, margen)
    antes = os.environ.pop("NUDOS_MOTOR", None)
    try:
        m = construir(spec)
    finally:
        if antes is not None:
            os.environ["NUDOS_MOTOR"] = antes
    fallas = [f for f in m.fallas if not f.startswith("Error común")]
    if fallas:
        raise ValueError(f"{slug} con el poste de radio {radio}: " + "; ".join(fallas))
    X = np.array(m.apretado.puntos, float)
    X.setflags(write=False)
    return X, float(Poste(spec.anfitrion).zc)


def _desde(X, y: float) -> np.ndarray:
    """La cuerda X (el firme primero, que llega derecho desde −y) desde donde su firme pasa por esa `y`."""
    i = int(np.argmax(X[:, 1] > y))
    p = X[i - 1] + (y - X[i - 1, 1]) / (X[i, 1] - X[i - 1, 1]) * (X[i] - X[i - 1])
    return np.vstack([p, X[i:]])


def _por_su_linea(X, y: float) -> np.ndarray:
    """La media llave X (el firme primero) con el firme derecho sobre x = 0 desde `y`, donde ya salió del último cote. Apretada,
    los cotes corren 0,7 d a lo largo del poste, y el firme de la ficha llega sesgado a su punta, que está sujeta: en la escena
    sigue, y su línea no caía donde el tendedero la espera (0,4 d). Se corre el nudo entero, y el firme sale derecho."""
    X = np.array(X, float)
    x = float(_desde(X, y)[0, 0])
    X[X[:, 1] < y, 0] = x
    return X - [x, 0.0, 0.0]


def hacia(eje, r: float, meta) -> np.ndarray:
    """En planta, hacia dónde sale el firme de la media llave de un poste de radio r en `eje` para que su línea pase por
    `meta`: el firme toca el poste de lado, no en medio."""
    v = np.asarray(meta, float)[:2] - np.asarray(eje, float)[:2]
    L = float(np.linalg.norm(v))
    a = math.atan2(v[1], v[0]) - math.asin((r + 0.5) / L)
    return np.array([math.cos(a), math.sin(a), 0.0])


def media_llave(eje, r: float, z: float, meta, margen: float = MARGEN_POSTE, tronco=None) -> np.ndarray:
    """La media llave y dos cotes en un poste parado en `eje` (en planta), de radio r, con el firme a la altura z y su línea
    hacia `meta` (con su altura): del chicote, que cuelga, a la punta del firme. Con `tronco`, las vueltas van pegadas a su
    corteza, que no es un cilindro."""
    from .redondo import _hasta, doblado
    X, zc = terminado(LLAVE, float(r), margen)
    d = hacia(eje, r, meta)
    # El eje del poste (x) va hacia arriba: las vueltas bajan, y el chicote sale hacia abajo.
    R = np.column_stack([Z, -d, np.cross(Z, -d)])
    o = np.array([float(eje[0]), float(eje[1]), z])
    X = _por_su_linea(X, -(r + margen + FIRME_SALE))
    Y = (_desde(X, -(r + margen + FIRME)) - [0.0, 0.0, zc]) @ R.T + o
    A, q, _ = P.arco(Y[-1], P.salida(Y, len(Y) - 1, +1), -Z, CHICOTE_DOBLA, lado=d)
    Y = np.vstack([Y, A[1:], q - np.linspace(0.0, CHICOTE, 60)[1:, None] * Z])
    if tronco is not None:
        Y = _en_la_corteza(Y, r, tronco)
    desde = r + SOBRE_LA_CARA
    v = Z if float(np.asarray(meta, float)[2]) >= z else -Z
    Y = doblado(Y, o, d, v, desde, INCLINA_R, _hasta(Y, 0, meta, o, d, v, desde, INCLINA_R))
    return Y[::-1]


def _en_la_corteza(Y, r: float, tronco) -> np.ndarray:
    """La cuerda Y de un cilindro de radio r llevada a la corteza de `tronco` a su altura: cada nodo de las vueltas se
    acerca o se aleja del eje lo que la corteza en su ángulo; hacia los cotes, cada vez menos."""
    Y = np.array(Y, float)
    for k, (x, y, z) in enumerate(Y):
        cx, cy = (float(v) for v in tronco.eje(z))
        a, q = math.atan2(y - cy, x - cx), math.hypot(x - cx, y - cy)
        w = 1.0 - float(P.suave((q - r - 1.0) / 15.0))
        q += w * (float(tronco.radio(a, z)) - r)
        Y[k, :2] = cx + q * math.cos(a), cy + q * math.sin(a)
    return Y


def en_el_arbol(o: dict, z: float, meta) -> np.ndarray:
    """La media llave y dos cotes en el árbol `o` (los datos de su objeto) a la altura z, con su línea hacia `meta`: del
    chicote a la punta del firme."""
    from .. import utileria as U
    T = U.Tronco(o)
    eje = tuple(float(v) for v in T.eje(z))
    return media_llave(eje, o["r"], z, meta, MARGEN_ARBOL, T)


def tendido(b: dict, c: dict, z: float) -> tuple[np.ndarray, np.ndarray]:
    """Una cuerda tendida del árbol `b` al `c` a la altura z, amarrada en los dos con `en_el_arbol`: donde termina el nudo de
    cada uno. Las dos líneas pasan por el medio entre los ejes, así que son la misma."""
    from .. import utileria as U
    ejes = [np.array([*(float(v) for v in U.Tronco(o).eje(z)), z]) for o in (b, c)]
    M = 0.5 * (ejes[0] + ejes[1])
    out = []
    for e, o in zip(ejes, (b, c)):
        d = hacia(e, o["r"], M)
        out.append(e + (o["r"] + 0.5) * np.cross(Z, d) + (o["r"] + MARGEN_ARBOL + FIRME) * d)
    return out[0], out[1]


def en_la_anilla(o) -> np.ndarray:
    """El nudo de liberación rápida en la anilla `o` (el objeto o sus datos): del chicote al firme, que sale hacia donde
    tira la anilla. El seno del que se jala y el chicote caen a los lados."""
    from .redondo import doblado
    d = o if isinstance(o, dict) else o.datos
    c, w, n = (np.asarray(d[k], float) for k in ("centro", "tira", "normal"))
    X, zc = terminado(LIBERACION, RADIO_ANILLA, MARGEN_ANILLA)
    rodea = X[X[:, 1] > 0.0]
    R = np.column_stack([np.cross(-w, n), -w, n])
    F = c + d["R"] * w
    # La cuerda, de radio 0,5, toca el alambre por adentro de la anilla.
    F = F + (RADIO_ANILLA - d["r"]) * w
    Y = (_desde(X, -FIRME_ANILLA) - [float(rodea[:, 0].mean()), 0.0, zc]) @ R.T + F
    baja = -n if n[2] >= 0 else n
    for lado in (R[:, 0], -R[:, 0]):
        Y = doblado(Y, F, lado, baja, CUELGA_DESDE, CUELGA_R, math.radians(CUELGA))
    return Y[::-1]
