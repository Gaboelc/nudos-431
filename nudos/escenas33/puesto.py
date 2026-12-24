"""La pieza 0 de las escenas de los 33: el atado en su lugar.

La escena no vuelve a atar el nudo en el mundo: toma los cuadros del atado del video (los pasos y el apretado, como
los da `video.atar`), que ya pasaron por el motor, y los pone en el lugar con una matriz, un giro y un traslado, nunca
un espejo, como pone `nudos/lugares.py` la copia quieta del nudo apretado. Así la escena termina en la copia que ya
se aprobó en su lugar, y un arreglo del atado llega solo a la escena, por su huella.

El nudo se ata en la ficha sobre la mesa; en el lugar, la mesa no está. Lo que en la ficha va acostado (el firme, la
cola que lleva la mano) queda en el plano de la mesa girado con el nudo, como si lo sostuviera una mano. Del firme
solo se ve lo que está a menos de `ENTRA` del centro del nudo terminado: lo de más allá lo pone la escena, que lo lleva
hasta su ancla (`cortes`).

Unidades: diámetros (8 mm) y cuadros de 60 por segundo.
"""
from __future__ import annotations

import math

import numpy as np

FPS = 60
PASO_1 = 0.3            # s: el paso 1, quieto, antes de que empiece a atarse
ENTRA = 5.0             # d: del centro del nudo terminado a donde empieza su firme (`lugares.PERIMETRO_ENTRA`)
SUELO = 0.5             # d: el eje de una cuerda acostada en la tierra


def seguidos(tramos, n_pasos: int, h: float, quieto: float = PASO_1) -> tuple[list, dict, list]:
    """Los tramos del atado uno detrás de otro (`practica.seguidos`), con el paso 1 quieto `quieto` s al principio:
    sus cuadros (en el marco de la ficha), las fases («paso 1» a «paso N» y «apretar») y las fallas."""
    X, visible, fases, fallas = seguidos_creciendo(tramos, n_pasos, h, quieto)
    if visible is not None:
        raise ValueError("este atado es de una plantilla: la cuerda crece (`visible`), y la escena no la lleva; "
                         "usa `seguidos_creciendo`")
    return X, fases, fallas


def seguidos_creciendo(tramos, n_pasos: int, h: float, quieto: float = PASO_1) -> tuple[list, list | None, dict, list]:
    """Como `seguidos`, con `visible`: en las plantillas (los amarres), hasta dónde se ve la cuerda en cada cuadro
    (`animar.cuerda_visible`); sin plantilla, None. Los cuadros traen siempre la cuerda entera, con lo que todavía no
    se ata ya en su lugar: dibujarlos sin `visible` muestra el amarre terminado desde el paso 1."""
    from ..practica import seguidos as en_fila
    X, visible, fases, fallas = en_fila(tramos, n_pasos, h)
    n0 = int(round(quieto * FPS))
    X = [X[0]] * n0 + X
    if visible is not None:
        visible = [visible[0]] * n0 + list(visible)
    fases = {"paso 1": (0, n0), **{k: (a + n0, b + n0) for k, (a, b) in fases.items()}}
    return X, visible, fases, fallas


def en_el_mundo(M, X) -> np.ndarray:
    """Los puntos X (del marco de la ficha) en el mundo, con la matriz M (4 × 4)."""
    M = np.asarray(M, float)
    return np.asarray(X, float) @ M[:3, :3].T + M[:3, 3]


CAE_DESDE = 6.0         # d: la cuerda a más de esto del centro del nudo empieza a caer
CAE_ANCHO = 14.0        # d: y cae entera a esto más allá
CAE_PESO = 0.85         # lo más que cae: la parte del giro de cada tramo hacia abajo


def _hacia_abajo(U, w) -> np.ndarray:
    """Las direcciones U (una por fila) giradas la parte w de su ángulo con la vertical hacia abajo (de una esfera, por
    el camino corto)."""
    U = np.array(U, float)
    w = np.broadcast_to(np.asarray(w, float), (len(U),))
    a = np.array([0.0, 0.0, -1.0])
    arriba = U @ a < -1 + 5e-7                 # derecho hacia arriba: cae hacia un lado cualquiera
    if arriba.any():
        U[arriba] = math.cos(1e-3) * U[arriba] + math.sin(1e-3) * np.array([1.0, 0.0, 0.0])
    th = np.arccos(np.clip(U @ a, -1.0, 1.0))
    gira = (th > 1e-9) & (w > 0)
    out = U.copy()
    t, ww = th[gira], w[gira]
    out[gira] = (np.sin((1 - ww) * t)[:, None] * U[gira] + np.sin(ww * t)[:, None] * a) / np.sin(t)[:, None]
    return out


def caer(W, centro, desde: float = CAE_DESDE, ancho: float = CAE_ANCHO, peso: float = CAE_PESO) -> np.ndarray:
    """La cuerda W de un nudo (en el mundo) con sus dos puntas cayendo: cada tramo de cuerda que está a más de
    `desde` del centro del nudo gira hacia abajo, más mientras más lejos, como cuelga una cuerda que nadie sostiene
    tensa. El nudo no cambia, y cada tramo conserva su largo. Como el giro depende de dónde está cada nodo y no de su
    número, una cuerda que se mueve sin brincos sigue sin brincos. Lo que llegaría bajo la tierra se asienta en ella
    (`tierra`).

    En la ficha, lo que está lejos del nudo va acostado en la mesa; en el lugar, la mesa no está y su plano puede quedar
    parado junto a la estaca: así, la cola ya no se queda en el aire."""
    W = np.asarray(W, float)
    r = np.linalg.norm(W - np.asarray(centro, float), axis=1)
    s = suave((r - desde) / ancho)
    # Un tramo cae solo si toda la cuerda de ahí a la punta está lejos del nudo: lo que entra al nudo después (la
    # punta que se enhebra) no se mueve. Con el mínimo de lo que sigue, el peso cambia sin saltos.
    hacia_chicote = peso * np.minimum.accumulate(s[::-1])[::-1]
    hacia_firme = peso * np.minimum.accumulate(s)
    out = W.copy()
    if len(W) < 2:
        return out
    # Cada tramo gira solo, sin que importe lo que giró el anterior; la cuerda es la suma de sus tramos girados.
    d = np.diff(out, axis=0)
    L = np.linalg.norm(d, axis=1)
    ok = L > 0
    d[ok] = L[ok, None] * _hacia_abajo(d[ok] / L[ok, None], hacia_chicote[1:][ok])
    out[1:] = out[0] + np.cumsum(d, axis=0)
    d = out[:-1] - out[1:]
    L = np.linalg.norm(d, axis=1)
    ok = L > 0
    d[ok] = L[ok, None] * _hacia_abajo(d[ok] / L[ok, None], hacia_firme[:-1][ok])
    out[:-1] = out[-1] + np.cumsum(d[::-1], axis=0)[::-1]
    out[:, 2] = tierra(out[:, 2])
    return out


ASIENTA = 6.0           # d: lo que tarda en asentarse en la tierra la cuerda que baja a ella


def tierra(z) -> np.ndarray:
    """La altura z de una cuerda que no baja de la tierra: lo que llegaría más abajo queda acostado en ella, y la cuerda
    se asienta doblando, en unos `ASIENTA` d, y no cortada en seco contra ella. A más de 4 `ASIENTA` de la tierra no
    cambia nada."""
    h = np.asarray(z, float) - SUELO
    blanda = 0.5 * (h + np.sqrt(h * h + ASIENTA * ASIENTA))
    w = suave(h / (4 * ASIENTA))
    return SUELO + w * h + (1 - w) * blanda


def matriz(R, t) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = t
    return M


def cortes(X, radio: float = ENTRA) -> tuple[int, int]:
    """Dónde empieza y dónde termina la copia del nudo terminado X: el primer y el último nodo a menos de `radio`
    del centro del nudo (`lugares.nucleo`), como recorta `lugares.recortar`."""
    from ..lugares import nucleo
    X = np.asarray(X, float)
    i = np.flatnonzero(np.linalg.norm(X - nucleo(X), axis=1) < radio)
    if not len(i):
        raise ValueError("el nudo terminado no tiene cuerda cerca de su centro")
    return int(i[0]), int(i[-1])


def salida(X, i: int, hacia: int, nodos: int = 6) -> np.ndarray:
    """La dirección con que la cuerda X sale del nudo en el nodo i, hacia afuera (`hacia` = −1 por el firme, +1 por
    el chicote), medida en `nodos` nodos."""
    X = np.asarray(X, float)
    j = min(max(i + hacia * nodos, 0), len(X) - 1)
    v = X[j] - X[i] if j != i else X[i] - X[min(max(i - hacia * nodos, 0), len(X) - 1)]
    return v / np.linalg.norm(v)


# --------------------------------------------------------------------------
# Las cuerdas que pone la escena: de un nudo a su ancla o a otro nudo
# --------------------------------------------------------------------------
def largo(P) -> float:
    return float(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum())


SE_TENSA = 0.5          # d: lo que una cuerda atada en sus dos puntas puede perder de largo sin que sea tensarla


def sin_tensar(nombre: str, pos, hechos: int) -> list[str]:
    """La falla si la cuerda de `pos` (sus cuadros) se tensa cuando los nudos de sus dos puntas ya están hechos, en el cuadro
    `hechos`: si se acorta. La regla es para todas las escenas (Gabriel, 23 dic); solo la tensa un tensor que corra. El viento
    y la carga la mueven, pero no la acortan."""
    mide = [largo(Q[np.all(np.isfinite(Q), axis=1)]) for Q in np.asarray(pos, float)[hechos:]]
    pierde = mide[0] - np.array(mide)
    if pierde.max() <= SE_TENSA:
        return []
    return [f"{nombre}: se tensa con sus dos nudos hechos: pierde {pierde.max():.1f} d, desde el cuadro "
            f"{hechos + int(np.argmax(pierde > SE_TENSA))}"]


def remuestrear(P, h: float, n: int | None = None) -> np.ndarray:
    """La curva P con sus puntos cada h a lo largo de ella, desde su principio. Con `n`, exactamente n puntos: los que
    no caben en la curva van como NaN al final (la cuerda que todavía está en la mano)."""
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = int(math.floor(s[-1] / h + 1e-6)) + 1
    q = np.arange(m) * h
    Q = np.column_stack([np.interp(q, s, P[:, k]) for k in range(3)])
    if n is None:
        return Q
    out = np.full((n, 3), np.nan)
    out[:min(n, m)] = Q[:n]
    return out


def repartir(P, h: float, n: int) -> np.ndarray:
    """La curva P en puntos repartidos a lo largo de ella, de punta a punta, a h o un poco menos uno de otro, en n
    puntos: los que sobran van como NaN al final (la cuerda que todavía está en la mano o dentro del nudo)."""
    P = np.asarray(P, float)
    m = int(math.ceil(largo(P) / h - 1e-9)) + 1
    if m > n:
        raise ValueError(f"la curva pide {m} puntos y la cuerda tiene {n}")
    return remuestrear(P, largo(P) / (m - 1), n) if m > 1 else np.vstack([P[:1], np.full((n - 1, 3), np.nan)])


RADIO = 5.0             # d: la cuerda que pone la escena no dobla más cerrado que esto


def curva(p0, t0, p3, t3, comba: float = 0.0, mano: float | None = None, n: int = 400) -> np.ndarray:
    """De p0, saliendo con la dirección t0, a p3, llegando con la dirección t3, con `comba` d hacia abajo en el medio,
    sin bajar de la tierra: lo que llegaría más abajo queda acostado en ella. Como `lugares._tramo`, con tres
    cambios para que la cuerda no haga esquinas:

    - las asas miden `mano` (o un tercio de la distancia, sin `mano`), pero nunca tan poco que la cuerda doble en la
      punta más cerrado que `RADIO`: con asas cortas y una curva larga, la cuerda doblaba de golpe al salir del nudo;
    - la comba va repartida por el largo de la curva y con pendiente cero en las puntas (16 u² (1 − u)²), así no
      cambia la dirección con que la cuerda sale del nudo ni la con que llega; y no pasa de la que dobla la cuerda
      con `RADIO` en las puntas;
    - la cuerda se asienta en la tierra doblando, en unos `ASIENTA` d, y no se corta en seco contra ella."""
    p0, p3 = np.asarray(p0, float), np.asarray(p3, float)
    t0, t3 = np.asarray(t0, float), np.asarray(t3, float)
    L = float(np.linalg.norm(p3 - p0))
    m0 = m3 = L / 3 if mano is None else min(L / 3, mano)
    # En la punta de una Bézier, la curvatura es 2/3 · D · sen θ / m², con D lo que hay de un asa a la otra y θ lo que
    # dobla la cuerda de la dirección de la punta a la de D: se alargan las asas hasta que no pase de 1 / RADIO.
    for _ in range(5):
        D = (p3 - m3 * t3) - (p0 + m0 * t0)
        Dn = float(np.linalg.norm(D))
        if Dn < 1e-9:
            break
        sen = [float(np.linalg.norm(np.cross(t, D / Dn))) for t in (t0, t3)]
        m0, m3 = (min(L / 3, max(m, math.sqrt(2 / 3 * Dn * s * RADIO))) for m, s in zip((m0, m3), sen))
    q = np.linspace(0, 1, n)[:, None]
    p1, p2 = p0 + m0 * t0, p3 - m3 * t3
    P = (1 - q) ** 3 * p0 + 3 * (1 - q) ** 2 * q * p1 + 3 * (1 - q) * q ** 2 * p2 + q ** 3 * p3
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = s / max(s[-1], 1e-9)
    comba = min(comba, s[-1] ** 2 / (32 * RADIO))
    z0 = P[[0, -1], 2]
    P[:, 2] = tierra(P[:, 2] - 16 * comba * (u * (1 - u)) ** 2)
    # La tierra suave levanta un poco la cuerda que va cerca de ella: las puntas vuelven a su lugar, en 4 `ASIENTA` d.
    ell = max(min(4 * ASIENTA, s[-1] / 3), 1e-9)
    P[:, 2] += (z0[0] - P[0, 2]) * (1 - suave(s / ell)) + (z0[1] - P[-1, 2]) * (1 - suave((s[-1] - s) / ell))
    return P


QUIEBRE = 25.0          # grados: un ángulo entre dos tramos vecinos más grande que esto se ve como una esquina


def quiebre(P) -> tuple[float, int]:
    """El peor quiebre de una cuerda P (sin sus NaN ni sus nodos repetidos): el ángulo más grande entre dos tramos
    vecinos, en grados, y el nodo donde está (contado entre los que quedan)."""
    P = np.asarray(P, float)
    P = P[np.all(np.isfinite(P), axis=1)]
    d = np.diff(P, axis=0)
    L = np.linalg.norm(d, axis=1)
    d, L = d[L > 0.02], L[L > 0.02]       # un tramo más corto no se ve: es un nodo repetido
    if len(d) < 2:
        return 0.0, 0
    u = d / L[:, None]
    ang = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(axis=1), -1.0, 1.0)))
    k = int(np.argmax(ang))
    return float(ang[k]), k + 1


def redondear(P, a: int, b: int) -> np.ndarray:
    """La cuerda P con sus nodos de a a b (sin contarlos) puestos en una curva que sale de a con la dirección con que
    la cuerda llega a él y entra a b con la con que sale de él, a la misma distancia uno de otro: un quiebre entre a y
    b queda repartido entre todos esos nodos. Los demás nodos no se mueven."""
    P = np.array(P, float)
    if a < 1 or b > len(P) - 2 or b - a < 2:
        return P
    t0, t3 = P[a] - P[a - 1], P[b + 1] - P[b]
    C = curva(P[a], t0 / np.linalg.norm(t0), P[b], t3 / np.linalg.norm(t3), n=100)
    P[a:b + 1] = remuestrear(C, largo(C) / (b - a))[:b - a + 1] if largo(C) > 0 else P[a:b + 1]
    P[b] = C[-1]
    return P


def arco(p, t0, t1, radio: float, lado=None, paso: float = 0.05) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """La cuerda que sale de p con la dirección t0 y dobla, con `radio`, hasta ir hacia t1 (si t0 y t1 son opuestas,
    dobla hacia `lado`). Da sus puntos, su punta y su dirección al final (t1)."""
    t0, t1 = (np.asarray(v, float) / np.linalg.norm(v) for v in (t0, t1))
    ang = float(np.arccos(np.clip(t0 @ t1, -1.0, 1.0)))
    if ang < 1e-6:
        return np.asarray(p, float)[None], np.asarray(p, float), t1
    gira = t1 - (t1 @ t0) * t0
    if np.linalg.norm(gira) < 1e-6:
        gira = np.asarray(lado, float) - (np.asarray(lado, float) @ t0) * t0
    gira = gira / np.linalg.norm(gira)
    phi = np.linspace(0.0, ang, max(2, int(np.ceil(radio * ang / paso)) + 1))
    C = np.asarray(p, float) + radio * (np.sin(phi)[:, None] * t0 + (1 - np.cos(phi))[:, None] * gira)
    return C, C[-1], t1


def unir(*partes) -> np.ndarray:
    """Las cuerdas `partes` (sin sus NaN) una detrás de otra, como una sola: donde una empieza en la punta de la
    anterior, el nodo repetido va una vez. Para medir los quiebres en las juntas."""
    out = []
    for p in partes:
        p = np.asarray(p, float)
        p = p[np.all(np.isfinite(p), axis=1)]
        if out and len(p) and np.linalg.norm(p[0] - out[-1][-1]) < 0.06:
            p = p[1:]
        if len(p):
            out.append(p)
    return np.vstack(out)


def suave(x):
    x = np.clip(np.asarray(x, float), 0.0, 1.0)
    return x * x * (3 - 2 * x)


def mezcla(A, B, w: float, h: float, n: int) -> np.ndarray:
    """Entre la curva A y la B (de la misma punta de partida), por la parte de su largo: la cuerda va de una forma a la
    otra, con sus nodos cada h y NaN en los que no caben."""
    m = 200
    A, B = (np.asarray(C, float)[np.all(np.isfinite(C), axis=1)] for C in (A, B))
    # Una curva de un solo punto (la cuerda que todavía no sale) es ese punto repetido.
    a, b = (remuestrear(C, largo(C) / (m - 1)) if largo(C) > 1e-9 else np.repeat(C[:1], m, axis=0) for C in (A, B))
    k = min(len(a), len(b))
    return repartir((1 - w) * a[:k] + w * b[:k], h, n)


EN_EL_ATADO = " (en el atado)"


def quiebres(X, cuerdas: dict, F: int, piezas: list, cerrada: bool = False, atado: int = 0) -> tuple[list[str], dict]:
    """Los quiebres de una escena (`quiebre`), en cada cuadro: en cada cuerda sola y en cada junta, donde una cuerda
    sigue en la siguiente. `piezas` son las cuerdas en el orden de la cuerda, («X» o el nombre de una de `cuerdas`,
    si va al revés); con `cerrada`, la última sigue en la primera. Las fallas, una por cuerda o junta con un ángulo
    de más de `QUIEBRE`, y el peor ángulo de cada una, con su cuadro. Antes del cuadro `atado`, la cuerda es la del
    atado del video tal cual: lo que se mide ahí va aparte (`EN_EL_ATADO`), sin falla, porque es de ese atado."""
    def en(nombre, al_reves, fr):
        if nombre == "X":
            T = np.asarray(X[fr], float)
        else:
            c = cuerdas[nombre]
            if not 0 <= fr - c["desde"] < len(c["pos"]):
                return None
            T = c["pos"][fr - c["desde"]]
            T = T[np.all(np.isfinite(T), axis=1)]
        return T[::-1] if al_reves else T

    nombres = [n for n, _ in piezas]
    peor = {}

    def mira(nombre, ang, fr):
        nombre = nombre if fr >= atado else nombre + EN_EL_ATADO
        if ang > peor.get(nombre, (-1.0, 0))[0]:
            peor[nombre] = (round(ang, 1), fr)

    for fr in range(F):
        cs = [en(n, r, fr) for n, r in piezas]
        for nombre, C in zip(nombres, cs):
            if C is not None and len(C) > 2:
                mira(nombre, quiebre(C)[0], fr)
        pares = list(zip(range(len(cs)), cs, cs[1:] + (cs[:1] if cerrada else [None])))
        for i, A, B in pares:
            if A is not None and B is not None and len(A) and len(B) and np.linalg.norm(A[-1] - B[0]) < 0.06:
                mira(f"{nombres[i]} / {nombres[(i + 1) % len(nombres)]}", quiebre(unir(A[-4:], B[:4]))[0], fr)
    fallas = [f"quiebre de {a:.0f}° en {n}, en el cuadro {fr}" for n, (a, fr) in peor.items()
              if a > QUIEBRE and not n.endswith(EN_EL_ATADO)]
    return fallas, peor


def prefijo(C, ell: float) -> np.ndarray:
    """La curva C hasta `ell` de largo desde su principio (toda, si es más corta)."""
    C = np.asarray(C, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    if ell >= s[-1]:
        return C
    k = int(np.searchsorted(s, ell, side="right"))
    fin = np.array([np.interp(ell, s, C[:, j]) for j in range(3)])
    return np.vstack([C[:k], fin])
