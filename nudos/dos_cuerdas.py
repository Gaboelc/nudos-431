"""Los nudos de dos cuerdas en el video: la vuelta de escota, el pescador, el pescador doble, el
rizo y el prusik (`tasks/t/dos-cuerdas.md`).

La ficha de un nudo de varias cuerdas es una sola polilínea, con las cuerdas una detrás de otra
(`libre.Reparto`). El video no puede atarla así: `animar.poses_video` le daba a la vuelta de escota
una sola cuerda de 594 nodos, con un tramo falso de 18 d entre el chicote de la gruesa y el firme
de la delgada, y el motor armaba una sola varilla con él. Aquí cada cuerda tiene su pose: su
depósito, su cola y su largo fijo, que mide lo mismo en todos los pasos, como el de un nudo de una
cuerda (T21b). Las cuerdas van una detrás de otra en `X`, repartidas por `cortes`, que no cambian en
todo el video: el motor arma una varilla por cuerda (`cortes`, como `asentar.contacto`), y el dibujo
una malla por cuerda, con su grosor y su color (`dos_cuerdas_dibujo.cuerdas_del_cuadro`: aparte, porque
`animar` importa este módulo y el dibujo no va en la huella del atado).

Fase 1 (10 dic): las poses, el dibujo y la revisión. Fase 2 (11 dic): el motor y la guía con dos
cuerdas (`animar_cuerdas`): la que se mueve va con la guía de siempre y la otra de pose a pose, y el
motor las ata juntas con una varilla por cuerda (`fisica.atar.seguir` con `cortes`).
"""
from __future__ import annotations

import math
import types
from dataclasses import dataclass, replace

import numpy as np

from .cruces import encontrar_cruces
from .libre import TrazadoError

ALTURA_MESA = 0.6   # d: lo de la ficha más bajo que esto descansa sobre la mesa (como `animar._cola`)
COLA_CERCA = 3.0    # d: junto a la punta, la cola no mira la otra cuerda (como `animar._cola` la suya)
COLA_ENCIMA = 1.05   # la cola que pasa encima de la otra cuerda va a esto de la suma de los radios
COLA_CAIDA = 0.15    # 1/d: donde la cruza, sube y baja en la parábola z = alto − COLA_CAIDA·u²
COLA_EN_U = {"pescador-doble"}   # la cola larga, en U junto al nudo (`_cola_u_entre`; Gabriel, 17 dic: «aplicale lo
                                 # mismo a todos los que consideres», y la gestora puso el pescador doble)


@dataclass
class PoseCuerdas:
    """La pose de un paso en el video de un nudo de varias cuerdas: la de cada cuerda (una
    `animar.PoseVideo` cada una, con su σ desde su firme) y, juntas, X con sus `cortes`. El σ de
    `resaltado` es el de X (σ = j·h en el nodo j), como el de los cuadros del video."""
    n: int
    cuerdas: tuple            # una PoseVideo por cuerda, en el orden de la especificación
    nombres: tuple[str, ...]
    grosores: tuple[float, ...]
    colores: tuple[str, ...]
    esperada: tuple | None
    mueve: int | None         # la cuerda con el resaltado: la que se mueve para llegar a este paso
    resaltado: tuple | None   # en σ de X
    dos_firmes: tuple = ()    # por cuerda, si es un anillo con sus dos firmes (el cordino del prusik)

    @property
    def h(self) -> float:
        return float(self.cuerdas[0].h)

    @property
    def X(self) -> np.ndarray:
        return np.vstack([p.X for p in self.cuerdas])

    @property
    def puntos(self) -> np.ndarray:
        return self.X

    @property
    def cortes(self) -> np.ndarray:
        """El primer nodo de cada cuerda en X y, al final, la cantidad de nodos."""
        return np.cumsum([0, *(len(p.X) for p in self.cuerdas)])

    def _de_la_mano(self) -> int:
        """La cuerda que lleva la mano: la que se mueve o, sin resaltado, la última."""
        return len(self.cuerdas) - 1 if self.mueve is None else self.mueve

    def tramo_ficha(self) -> tuple[int, int]:
        """El tramo de la ficha de la cuerda que se mueve, en nodos de X (como
        `PoseVideo.tramo_ficha`): su último nodo es donde va el foco en la pausa (`video._foco_de`)."""
        k = self._de_la_mano()
        a, b = self.cuerdas[k].tramo_ficha()
        return int(self.cortes[k] + a), int(self.cortes[k] + b)

    @property
    def punta(self) -> int:
        """El nodo de X donde va la mano mientras se ata: la punta de la cuerda que se mueve (con
        una cuerda, el último nodo)."""
        return int(self.cortes[self._de_la_mano() + 1] - 1)

    @property
    def seguido(self) -> np.ndarray:
        """(N-1,) True si el segmento une dos nodos de la misma cuerda (como `Reparto.seguido`)."""
        out = np.ones(int(self.cortes[-1]) - 1, bool)
        out[self.cortes[1:-1] - 1] = False
        return out


def es_de_varias(modelo) -> bool:
    """Si el nudo se ata con varias cuerdas: las tiene la especificación y no es una plantilla."""
    return len(modelo.spec.cuerdas) > 1 and modelo.spec.plantilla is None


def _de_la_cuerda(r, k: int, puntos=None):
    """El paso r de la ficha con solo la cuerda k: sus puntos (o los de `puntos`), su h y su resaltado, si cae
    en ella."""
    a, b = r.reparto.tramos[k]
    h = float(r.h)
    resaltado = None
    if r.resaltado is not None:
        s0, s1 = a * h, b * h
        if s0 - 1e-9 <= r.resaltado[0] <= s1 + 1e-9:
            resaltado = (r.resaltado[0] - s0, min(r.resaltado[1], s1) - s0)
    return types.SimpleNamespace(n=r.n, puntos=np.asarray((r.puntos if puntos is None else puntos)[a:b + 1], float), h=h,
                                 resaltado=resaltado, esperada=r.esperada)


TRAMO_FUERA = 0.2      # d: a más de esto de su recta, el tramo ya entra al nudo
TRAMO_ENTRA = 3.0      # d: antes de ahí, en lo que pasa de ir derecho a ir como en la ficha
CRUZA_TOCA = 0.2       # d: la cuerda que cruza el anillo entra al nudo donde queda a menos de esto de tocarlo
CRUZA_ENTRA = 6.0      # d: antes de ahí, en lo que pasa de ir derecha a ir como en la ficha


def _derecho(T, k: int, d, lado) -> None:
    """Pone los nodos 0 a k de T (la cambia) junto a la recta que sale de T[0] hacia `d`, cada uno a `lado` de ella. Cada
    pedazo mide lo mismo, y el nodo k no se mueve a lo largo: lo que sobra sale por el nodo 0."""
    n = np.array([-d[1], d[0]])
    pasos = np.linalg.norm(np.diff(T[:k + 1], axis=0), axis=1)
    avanza = np.sqrt(np.maximum(pasos ** 2 - np.diff(lado) ** 2 - np.diff(T[:k + 1, 2]) ** 2, 0.0))
    largo = (T[k, :2] - T[0, :2]) @ d - np.r_[np.cumsum(avanza[::-1])[::-1], 0.0]
    T[:k + 1, :2] = T[0, :2] + largo[:, None] * d + lado[:, None] * n


def tramos_derechos(X) -> np.ndarray:
    """La cuerda X de dos firmes con sus dos tramos derechos, de cada firme a donde entra al nudo. En el modelo del
    paso 4 del prusik con el motor, los tramos de 45 d iban en ondas de unos 0,08 d a los lados (hasta 14° de rumbo), y
    se veían en todo el apretado (la gestora, 22 dic). Cada pedazo mide lo mismo: lo que las ondas gastaban sale por el
    firme, 0,1 d. Solo en el video; la ficha no cambia."""
    X = np.array(X, float)
    for T in (X, X[::-1]):                                  # del firme al nudo; las dos son vistas de X
        pasos = np.linalg.norm(np.diff(T, axis=0), axis=1)
        s = np.r_[0.0, np.cumsum(pasos)]
        R = T[:, :2] - T[0, :2]
        k = int(np.searchsorted(s, 4 * TRAMO_ENTRA))
        d = R[min(k, len(R) - 1)] / max(float(np.linalg.norm(R[min(k, len(R) - 1)])), 1e-12)
        for _ in range(8):                                  # la recta por el firme que mejor sigue el tramo entero
            lado = R @ np.array([-d[1], d[0]])
            fuera = np.nonzero(np.abs(lado) > TRAMO_FUERA)[0]
            k = int(fuera[0]) if len(fuera) else len(T) - 1
            g = float(np.sum(s[:k + 1] * lado[:k + 1]) / max(float(np.sum(s[:k + 1] ** 2)), 1e-12))
            d = np.array([d[0] - g * d[1], d[1] + g * d[0]])
            d /= np.linalg.norm(d)
        if s[k] < 2 * TRAMO_ENTRA:
            continue
        n = np.array([-d[1], d[0]])
        u = np.clip(1.0 - (s[k] - s[:k + 1]) / TRAMO_ENTRA, 0.0, 1.0)
        lado = (R[:k + 1] @ n) * u * u * (3 - 2 * u)
        lado[-1] = R[k] @ n
        _derecho(T, k, d, lado)
    return X


def cruza_derecha(X, otra, toca: float) -> np.ndarray:
    """La cuerda X que cruza el anillo (la gruesa del prusik), derecha de una punta a la otra fuera del nudo: hasta donde
    queda a menos de `toca` de `otra`, el cordino. Si no lo toca (el paso 1), derecha entera. En la especificación ondula
    0,4 d a cada lado: es el largo que necesita para subir y bajar sobre el cordino. En la ficha, sin el motor, eso se
    va al relajar; con el motor, que no la deja encogerse, se quedaba en ondas en todo el video (la gestora, 22 dic).
    Cada pedazo mide lo mismo, y lo que sobra sale por las dos puntas, 0,5 d, que no se ven."""
    from scipy.spatial import cKDTree
    X = np.array(X, float)
    cerca = np.flatnonzero(cKDTree(np.asarray(otra, float)).query(X)[0] < toca)
    ult = len(X) - 1
    d = (X[-1, :2] - X[0, :2]) / max(float(np.linalg.norm(X[-1, :2] - X[0, :2])), 1e-12)
    if not len(cerca):
        medio = float((X[ult // 2, :2] - X[0, :2]) @ d)
        X0 = X[0, :2].copy()
        _derecho(X, ult, d, np.zeros(ult + 1))
        X[:, :2] += (medio - float((X[ult // 2, :2] - X0) @ d)) * d          # el medio, donde estaba: sale mitad por cada punta
        return X
    for T, k, d in ((X, int(cerca[0]), d), (X[::-1], ult - int(cerca[-1]), -d)):      # de cada punta al nudo
        if k < 1:
            continue
        # Entra al nudo donde y como iba: una cúbica, sin esquinas ni en el nudo ni donde empieza.
        n = np.array([-d[1], d[0]])
        v = T[k + 1, :2] - T[k - 1, :2]
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(T[:k + 1], axis=0), axis=1))]
        u = np.clip(1.0 - (s[-1] - s) / CRUZA_ENTRA, 0.0, 1.0)
        lado = (u * u * (3 - 2 * u) * float((T[k, :2] - T[0, :2]) @ n)
                - u * u * (1 - u) * CRUZA_ENTRA * float(v @ n) / max(float(v @ d), 1e-12))
        _derecho(T, k, d, lado)
    return X


def con_tramos_derechos(spec, X, tramos) -> np.ndarray:
    """X, los nodos de todas las cuerdas de un paso (`tramos`, (a, b) de cada una), si alguna es un anillo (dos firmes):
    esa, con `tramos_derechos`, y la que lo cruza, con `cruza_derecha`. Sin ningún anillo, X tal cual."""
    if not spec.cuerdas or not any(c.dos_firmes for c in spec.cuerdas):
        return X
    X0, X = np.asarray(X, float), np.array(X, float)
    for c, (a, b) in zip(spec.cuerdas, tramos):
        if c.dos_firmes:
            X[a:b + 1] = tramos_derechos(X0[a:b + 1])
            continue
        otras = [(q, t) for q, t in zip(spec.cuerdas, tramos) if q.dos_firmes]
        X[a:b + 1] = cruza_derecha(X0[a:b + 1], np.vstack([X0[t[0]:t[1] + 1] for _, t in otras]),
                                   0.5 * (float(c.grosor) + max(float(q.grosor) for q, _ in otras)) + CRUZA_TOCA)
    return X


def _apoyar(p, grosor: float) -> None:
    """Lo que la pose de una cuerda agrega a su ficha (el depósito y la cola) descansa a la
    altura de lo que la ficha de esa cuerda tiene sobre la mesa: con una cuerda más gruesa que 1,
    `animar._cola` la dejaba a 0,5 d, hundida en la mesa."""
    if grosor <= 1.0:
        return
    F = p.ficha
    apoyo = F[F[:, 2] < ALTURA_MESA * grosor, 2]
    z = float(np.median(apoyo)) if len(apoyo) else 0.5 * grosor
    a, b = p.tramo_ficha()
    fuera = np.ones(len(p.X), bool)
    fuera[a:b + 1] = False
    p.X[fuera, 2] = np.maximum(p.X[fuera, 2], z)


def _cruza(C, P) -> bool:
    """Si la polilínea C cruza la P, vistas desde arriba."""
    if len(C) < 2 or len(P) < 2:
        return False
    Y = np.vstack([C[:, :2], P[:, :2]])
    validos = np.ones(len(Y) - 1, bool)
    validos[len(C) - 1] = False
    return any((c.sa < (len(C) - 1)) != (c.sb < (len(C) - 1)) for c in encontrar_cruces(Y, 1.0, validos))


def _cola_entre(q, otras):
    """La cola de la pose q de una cuerda (`animar._cola`), acostada lejos también de `otras`
    (las otras cuerdas, con lo que ya tienen puesto): los puntos (M, 3) y su largo desde la punta,
    o None si no cabe. Junto a la punta, la otra cuerda puede estar pegada: en el paso 2 del
    pescador, la punta de la azul sale de la vuelta que la crema le da alrededor. Lo de las otras
    a menos de COLA_CERCA de la punta no cuenta, como lo de la misma cuerda en `animar._cola`,
    mientras la cola no lo cruce; si lo cruza, cuenta cada vez más cerca."""
    from .animar import _cola
    sig = np.arange(len(q.X)) * q.h
    dep = q.X[sig < q.o - 1e-9]
    punta = q.ficha[-1, :2]
    for cerca in (COLA_CERCA, COLA_CERCA / 2, COLA_CERCA / 4, 0.0):
        otros = [dep] + [P[np.linalg.norm(P[:, :2] - punta, axis=1) > cerca] for P in otras]
        C = _cola(q.ficha, q.h_ficha, q.cola + q.h, otros)
        if C is not None and not any(_cruza(C[0], P) for P in otras):
            return C
    return None


def _cola_u_entre(q, otras, meta, caja):
    """La cola de la pose q en U junto al nudo (`animar._cola_u`), lejos también de `otras`, como
    `_cola_entre`: con la punta lo más cerca de `meta`, donde la mano la toma en el siguiente paso de esta
    cuerda, y dentro de `caja`. Acostada derecha, la del pescador doble salía 22 d del nudo (la azul, en la
    pausa 1) y 27 d (la crema, en las pausas 1 a 4), y la mano la traía: la punta viajaba 103 d en el paso
    2 y 183 d en el 5.

    La punta de la crema queda entre las vueltas de la azul, a 2,4 d, y la U no cabe si la mira desde
    COLA_CERCA: no la mira hasta 2·COLA_CERCA, y después la U no pasa a menos de COLA_JUNTO de ella (pasa a
    1,24 d, como la cola derecha). A `_cola_u` le llega primero la propia cuerda, el depósito seguido de la
    ficha, porque toma la dirección del firme de sus primeros nodos (el depósito del pescador doble es de un
    nodo, y le seguía la otra cuerda). None si no cabe."""
    from .animar import COLA_JUNTO, _cola_u
    sig = np.arange(len(q.X)) * q.h
    propia = np.vstack([q.X[sig < q.o - 1e-9], q.ficha[:max(0, len(q.ficha) - 1 - int(round(3.0 / q.h_ficha)))]])
    punta = q.ficha[-1, :2]
    for cerca in (COLA_CERCA, 2 * COLA_CERCA):
        otros = [propia] + [P[np.linalg.norm(P[:, :2] - punta, axis=1) > cerca] for P in otras]
        C = _cola_u(q.ficha, q.h_ficha, q.cola + q.h, otros, None, meta, caja)
        if C is None or any(_cruza(C[0], P) for P in otras):
            continue
        if all(np.min(np.linalg.norm(C[0][:, None, :2] - P[None, :, :2], axis=2)) >= COLA_JUNTO for P in otras):
            return C
    return None


def _cola_encima(q, otras, grosor: float, grosores) -> tuple[np.ndarray, np.ndarray] | None:
    """La cola de la pose q que no cabe acostada junto a las otras cuerdas: acostada como la de
    `animar._cola` (lejos de su propia cuerda), en la dirección que pasa menos largo sobre las
    otras, y encima de ellas donde las cruza, a COLA_ENCIMA de la suma de los radios, con una
    parábola (COLA_CAIDA) que sube y baja sin codos, y que empieza en la punta. En el paso 1 del
    rizo, las dos puntas quedan frente a frente y la cola de la derecha cruza por encima de la izquierda.

    Es la versión corta de la del atado de los 33 (`animar._cola_encima`, la cola que la mano deja
    caer), y se queda: esa pasa a COLA_ENCIMA de un eje de 1 d, y aquí la gruesa de la vuelta de
    escota mide 1,5 d."""
    from scipy.spatial import cKDTree

    from .animar import COLA_ARRANQUE, COLA_JUNTO, COLA_LIBRE, _camino_cola, _direccion
    Xf, hf, largo = q.ficha, q.h_ficha, q.cola + q.h
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    sobre_mesa = Xf[Xf[:, 2] < ALTURA_MESA * grosor, 2]
    apoyo = float(np.median(sobre_mesa)) if len(sobre_mesa) else 0.5 * grosor
    sig = np.arange(len(q.X)) * q.h
    propios = np.vstack([Xf[:max(0, len(Xf) - 1 - int(round(3.0 / hf)))], q.X[sig < q.o - 1e-9]])
    propio = cKDTree(propios[:, :2])
    ajenos = np.vstack(otras)
    alto = np.concatenate([np.full(len(P), 0.5 * (grosor + g)) for P, g in zip(otras, grosores)])
    ajeno = cKDTree(ajenos[:, :2])
    mejor = None
    for g in [0.0] + [s * np.radians(a) for a in range(15, 181, 15) for s in (1.0, -1.0)]:
        pts, u = _camino_cola(p0, t0, largo, g)
        pide = COLA_JUNTO + (COLA_LIBRE - COLA_JUNTO) * np.clip(u / COLA_ARRANQUE, 0, 1)
        if not np.all(propio.query(pts)[0] >= pide):
            continue
        sobre = np.zeros(len(u))
        for i, vecinos in enumerate(ajeno.query_ball_point(pts, float(alto.max()) * COLA_ENCIMA)):
            for j in vecinos:
                R = alto[j] * COLA_ENCIMA
                d = float(np.linalg.norm(pts[i] - ajenos[j, :2]))
                if d < R:
                    sobre[i] = max(sobre[i], ajenos[j, 2] + np.sqrt(R * R - d * d))
        cruzado = float(np.count_nonzero(sobre)) * (u[1] - u[0])
        if mejor is None or cruzado < mejor[0] - 1e-9:
            mejor = (cruzado, pts, u, sobre)
        if cruzado == 0.0:
            break
    if mejor is None:
        return None
    _, pts, u, sobre = mejor
    # La altura: baja de la punta a la mesa en 1 d y, donde cruza, la envolvente de las parábolas.
    t = np.clip(u / 1.0, 0.0, 1.0)
    z = apoyo + (z0 - apoyo) * (1 - t * t * (3 - 2 * t))
    for i in np.flatnonzero(sobre):
        z = np.maximum(z, sobre[i] - COLA_CAIDA * (u - u[i]) ** 2)
    # La cola sale de la punta. Si la otra cuerda pasa cerca, la envolvente subía también el primer punto: en el
    # paso 1 del rizo, la izquierda pasa a 1,37 d de la punta y la cola de la derecha empezaba 0,83 d más arriba,
    # en un tramo de 4,5 h que el motor soltaba estirando la derecha 1,4 % en el paso 2. Ahí sube en línea recta
    # desde la punta, con la menor pendiente que pasa sobre la otra cuerda, hasta juntarse con la envolvente.
    if z[0] > z0 + 1e-9:
        i = np.flatnonzero((sobre > 0) & (u > 1e-9))
        pendiente = max(0.0, float(np.max((sobre[i] - z0) / u[i]))) if len(i) else 0.0
        z = np.minimum(z, z0 + pendiente * u)
    P = np.column_stack([pts, z])
    return P, np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def _poner_cola(q, C) -> None:
    C, l = C
    sig = np.arange(len(q.X)) * q.h
    co = sig > q.fin + 1e-9
    uu = sig[co] - q.fin
    for i in range(3):
        q.X[co, i] = np.interp(uu, l, C[:, i])


def _acostar_colas(cuerdas, nombres, grosores, en_u=None) -> None:
    """Vuelve a acostar la cola de cada cuerda lejos también de las otras (`_cola_entre`): la
    pose de cada una la acostaba sin verlas, y en el paso 2 del pescador la cola de la azul pasaba
    sobre la crema, las dos sobre la mesa. Una por una, cada cola evita lo que las otras ya
    tienen puesto: la ficha, el depósito y las colas ya acostadas. Si en un orden alguna no cabe, se
    prueba en otro. Si en ninguno caben todas, la que no cabe pasa por encima de las otras
    (`_cola_encima`): en el paso 1 del rizo y en el 3 del pescador doble. Con `en_u` (cuerda → meta,
    caja), esa cola prueba antes ir en U (`_cola_u_entre`)."""
    import itertools
    con_cola = [k for k, q in enumerate(cuerdas) if q.cola > 1e-9 and q.bolsa is None
                and q.fin < (len(q.X) - 1) * q.h - 1e-9]
    if not con_cola:
        return
    sin_cola = [q.X[:q.tramo_ficha()[1] + 1] if k in con_cola else q.X for k, q in enumerate(cuerdas)]
    for encima in (False, True):
        for orden in itertools.permutations(con_cola):
            puestas = list(sin_cola)
            colas = {}
            for k in orden:
                otras = [j for j in range(len(cuerdas)) if j != k]
                C = None
                if en_u and en_u.get(k) is not None:
                    C = _cola_u_entre(cuerdas[k], [puestas[j] for j in otras], *en_u[k])
                if C is None:
                    C = _cola_entre(cuerdas[k], [puestas[j] for j in otras])
                if C is None and encima:
                    C = _cola_encima(cuerdas[k], [puestas[j] for j in otras], grosores[k],
                                     [grosores[j] for j in otras])
                if C is None:
                    break
                colas[k] = C
                puestas[k] = np.vstack([sin_cola[k], C[0]])
            else:
                for k, C in colas.items():
                    _poner_cola(cuerdas[k], C)
                return
    raise TrazadoError(f"Paso {cuerdas[0].n}: la cola de la {nombres[orden[-1]]} no cabe acostada "
                       "ni por encima de la otra cuerda.")


TENDIDA = 60.0         # d: lo que la cuerda que cruza un anillo (la gruesa del prusik) lleva de más en el video, mitad por
                       # cada lado, para que sus puntas no salgan en el cuadro. En la ficha llega a 40 d del medio, y la
                       # cámara, girada como la ficha, la ve hasta 57 (en el paso 4, en vertical).


def _dos_firmes(poses, pasos) -> None:
    """La cuerda que termina en otro firme (`dos_firmes`, el cordino del prusik): lo que gana en
    cada paso entra mitad por cada firme. `animar.poses_video` le daba un solo depósito, como a un
    nudo con chicote: en el prusik, los 123,6 d que el cordino gana en el nudo entraban por un tramo y
    corrían por las vueltas alrededor de la gruesa. Aquí lleva dos, el del firme (σ < o) y otro que
    sigue derecho al último tramo de la ficha, del mismo largo; sin cola. Así el medio del anillo (la
    gaza que pasa alrededor de la gruesa) es siempre el mismo pedazo de cordino."""
    from .animar import _direccion, _en, _pose_video
    for p, r in zip(poses, pasos):
        N = len(p.X)
        total = (N - 1) * p.h
        o = 0.5 * (total - p.largo)
        X, _ = _pose_video(p.ficha, p.h_ficha, o, p.largo, 0.0, N, p.h)
        sig = np.arange(N) * p.h
        fin = sig > o + p.largo + 1e-9
        d = _direccion(p.ficha, p.h_ficha, True, largo=p.h_ficha)
        X[fin, :2] = p.ficha[-1, :2] + (sig[fin] - o - p.largo)[:, None] * d
        X[fin, 2] = p.ficha[-1, 2]
        p.X, p.o, p.cola = X, o, 0.0
        if r.resaltado is not None:
            p.resaltado = (o + r.resaltado[0], o + r.resaltado[1])


# Los pasos de dos cuerdas en que la mano lleva la punta derecho por el aire y la gira de lado (`animar._aire_derecho`):
# donde hay gancho (Gabriel, 19 dic: «Sí, donde hay gancho»; el paso 6 del pescador doble, «Sí, los tres»). Por el camino de
# siempre dan vuelta la punta unos 180° con la cuerda casi tirante (atados: el pescador doble 3, 111°, y 4, 99°). El
# pescador simple no la da vuelta (33° a 71°) y queda como está. La vuelta de escota 3 y el rizo 3 y 5 volvieron al
# camino de siempre, con su gancho chico (Gabriel, 20 dic: «Sí, los tres»): con el giro, la cuerda suelta, derecha de la
# mano al nudo, se paraba en un rollo detrás de la mano (`rollo_parado`: 9,2, 4,2 y 1,6 d; sin el giro, 1,1 d o menos).
# La vuelta de escota 2 sigue con el giro: su vuelta queda acostada en la mesa, como la gota del pescador doble.
GIRA = {("pescador-doble", 3), ("pescador-doble", 4), ("pescador-doble", 6), ("vuelta-de-escota", 2)}


def poses_cuerdas(modelo, deposito: float | None = None) -> list[PoseCuerdas]:
    """Las poses de los pasos en el video de un nudo de varias cuerdas: las de cada cuerda con
    `animar.poses_video`, como si fuera un nudo de una cuerda, juntas en cada paso. Cada cuerda
    mide lo mismo en todos los pasos; la que no se mueve en un paso queda igual."""
    from .animar import DEPOSITO_FINAL, poses_video
    if not es_de_varias(modelo):
        raise ValueError(f"{modelo.spec.slug}: no es un nudo libre de varias cuerdas")
    spec = modelo.spec
    deposito = DEPOSITO_FINAL if deposito is None else deposito
    for r in modelo.pasos:
        if r.reparto is None or len(r.reparto.tramos) != len(spec.cuerdas):
            raise TrazadoError(f"Paso {r.n}: la ficha no trae sus {len(spec.cuerdas)} cuerdas.")
    anillo = any(c.dos_firmes for c in spec.cuerdas)
    puntos = [con_tramos_derechos(spec, r.puntos, r.reparto.tramos) for r in modelo.pasos]
    por_cuerda = []
    for k, c in enumerate(spec.cuerdas):
        falso = types.SimpleNamespace(spec=spec, pasos=[_de_la_cuerda(r, k, X) for r, X in zip(modelo.pasos, puntos)])
        tendida = anillo and not c.dos_firmes       # sigue derecho por los dos lados
        lleva = deposito + (TENDIDA if tendida else 0.0)
        try:
            poses = poses_video(falso, lleva)
            # La cuerda que no se mueve en un paso «firme» gana lo que su ficha mide de más o de
            # menos por el h de ese paso: en el pescador doble, la crema empezaba 0,03 d dentro de su
            # ficha en el paso 3 (o < 0). Se le da ese poco más de depósito.
            falta = -min(p.o for p in poses)
            if falta > 1e-9:
                poses = poses_video(falso, lleva + falta)
        except TrazadoError as e:
            raise TrazadoError(f"La cuerda {c.nombre}: {e}") from e
        if c.dos_firmes or tendida:
            _dos_firmes(poses, falso.pasos)
        for p_ in poses:
            p_.gira = (spec.slug, p_.n) in GIRA     # por el aire, derecho y girando de lado (`animar._aire_derecho`)
        por_cuerda.append(poses)
    en_u = _colas_en_u(spec, por_cuerda)
    out = []
    for i, r in enumerate(modelo.pasos):
        cuerdas = tuple(poses[i] for poses in por_cuerda)
        _acostar_colas(cuerdas, [c.nombre for c in spec.cuerdas], [float(c.grosor) for c in spec.cuerdas],
                       en_u[i])
        for p, c in zip(cuerdas, spec.cuerdas):
            _apoyar(p, float(c.grosor))
        mueve = next((k for k, p in enumerate(cuerdas) if p.resaltado is not None), None)
        resaltado = None
        if mueve is not None:
            s0 = sum(len(p.X) for p in cuerdas[:mueve]) * float(cuerdas[mueve].h)
            resaltado = (s0 + cuerdas[mueve].resaltado[0], s0 + cuerdas[mueve].resaltado[1])
        out.append(PoseCuerdas(r.n, cuerdas, tuple(c.nombre for c in spec.cuerdas),
                               tuple(float(c.grosor) for c in spec.cuerdas),
                               tuple(c.color for c in spec.cuerdas),
                               tuple(r.esperada) if r.esperada is not None else None, mueve, resaltado,
                               tuple(bool(c.dos_firmes) for c in spec.cuerdas)))
    _colas_quietas(out)
    return out


def _colas_en_u(spec, por_cuerda) -> list[dict]:
    """En los nudos de COLA_EN_U, de cada pausa, las cuerdas cuya cola larga va en U (`_cola_u_entre`),
    como en `animar.poses_video`: la de COLA_U_MIN o más, con la punta hacia donde empieza el siguiente
    paso de esa cuerda (en el pescador doble, la crema espera de la pausa 1 a la 4 y se mueve en el
    paso 5), dentro del nudo terminado más COLA_U_MARGEN, visto desde arriba.

    Solo antes del primer paso de cada cuerda, el del lazo largo: la punta viene desde el final de la cola
    (en el pescador doble, la azul en el paso 2 y la crema en el 5). Después, la cola sigue derecha. Con la
    azul en U también en la pausa 2, el motor dejaba el paso 3 con 15 o 16 fallas: al tirar de la cola desde
    la U, acostada junto al borde del nudo, la vuelta nueva de la azul (nodos 282 a 318) bajaba 0,9 d hacia
    ella y la atrapaba, y la cola quedaba a 1,9 d de la pose con la azul estirada 0,8 %. Con la cola
    derecha, el paso 3 ataba sin fallas."""
    from .animar import COLA_U_MARGEN, COLA_U_MIN
    n = len(por_cuerda[0])
    out = [{} for _ in range(n)]
    if spec.slug not in COLA_EN_U:
        return out
    fin = np.vstack([poses[-1].ficha[:, :2] for poses in por_cuerda])
    (x0, y0), (x1, y1) = fin.min(axis=0) - COLA_U_MARGEN, fin.max(axis=0) + COLA_U_MARGEN
    for k, poses in enumerate(por_cuerda):
        for i in range(n - 1):
            sig = next((j for j in range(i + 1, n) if poses[j].resaltado is not None), None)
            ya = any(poses[j].resaltado is not None for j in range(1, i + 1))
            if (ya or sig is None or poses[sig].modo != "punta" or poses[sig].r1 is None
                    or poses[i].cola < COLA_U_MIN or poses[i].bolsa is not None):
                continue
            out[i][k] = (poses[sig].ficha[max(0, poses[sig].r1 - 1), :2], (x0, x1, y0, y1))
    return out


def _colas_quietas(poses: list[PoseCuerdas]) -> None:
    """La cola de la cuerda que no se mueve para llegar al paso siguiente queda en la pose de antes
    como en la del siguiente, si ahí no cruza ni roza a la otra: acostada en cada pose por su cuenta,
    en el paso 2 del pescador la de la azul (quieta) giraba 13 d para dejarle lugar a la crema, y en
    el 3 del pescador doble la de la crema, 20 d. Va del último paso al primero, como la mano que
    deja la cola donde la va a necesitar."""
    from .animar import ALINEAR, COLA_LIBRE
    for A, B in zip(poses[-2::-1], poses[:0:-1]):
        if B.mueve is None:
            continue
        for j, (qa, qb) in enumerate(zip(A.cuerdas, B.cuerdas)):
            if j == B.mueve or qa.cola <= 1e-9 or qb.cola <= 1e-9 or qa.bolsa is not None or qb.bolsa is not None:
                continue
            if np.linalg.norm(qa.ficha[-1] - qb.ficha[-1]) > ALINEAR:
                continue
            sig = np.arange(len(qa.X)) * qa.h
            co_a, co_b = sig > qa.fin + 1e-9, sig > qb.fin + 1e-9
            C = np.vstack([qb.ficha[-1:], qb.X[co_b]])
            l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
            uu = sig[co_a] - qa.fin
            if uu[-1] > l[-1] + qa.h:
                continue
            nueva = np.column_stack([np.interp(uu, l, C[:, i]) for i in range(3)])
            punta = qa.ficha[-1, :2]
            otras = [q.X for k, q in enumerate(A.cuerdas) if k != j]
            if any(_cruza(nueva, P) for P in otras):
                continue
            lejos = [P[np.linalg.norm(P[:, :2] - punta, axis=1) > COLA_CERCA] for P in otras]
            if any(len(P) and np.min(np.linalg.norm(nueva[:, None, :2] - P[None, :, :2], axis=2)) < COLA_LIBRE
                   for P in lejos):
                continue
            qa.X[co_a] = nueva


# --------------------------------------------------------------------------
# La revisión
# --------------------------------------------------------------------------
def _lado(p: PoseCuerdas, s: float) -> tuple[int, float, bool]:
    """De qué cuerda es el punto a s a lo largo de X, a qué σ de ella y si cae en el tramo de su
    ficha."""
    h = p.h
    cortes = p.cortes
    k = int(np.searchsorted(cortes, int(round(s / h)), side="right") - 1)
    k = min(k, len(p.cuerdas) - 1)
    sk = s - cortes[k] * h
    q = p.cuerdas[k]
    return k, sk, q.o - 1e-6 <= sk <= q.fin + 1e-6


def _secuencias(X, h, cruces, cuerda_de) -> list[list[str]]:
    """Por cuerda, el «O» o «U» de cada pasada por un cruce, en su orden a lo largo de ella."""
    s = np.arange(len(X)) * h
    pasadas = []
    for c in cruces:
        za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
        pasadas += [(c.sa, "O" if za > zb else "U"), (c.sb, "O" if zb > za else "U")]
    out: dict[int, list] = {}
    for sp, ou in sorted(pasadas):
        out.setdefault(cuerda_de(sp), []).append(ou)
    return out


def comprobar_cuerdas(poses: list[PoseCuerdas], ficha=None) -> list[str]:
    """Las fallas de las poses de un nudo de varias cuerdas, cuerda por cuerda:

    - el largo: cada cuerda tiene los mismos nodos en todos los pasos;
    - la ficha: el tramo de la ficha de cada cuerda (fuera de su bolsa) a más de TOL_FICHA de ella;
    - los cruces: en el tramo de la ficha, cada cuerda pasa por los cruces de la ficha, con su
      encima y su debajo, en el mismo orden, también los que cruza con la otra cuerda; lo agregado
      a la ficha (el depósito y la cola) solo pasa por encima, también de la otra cuerda;
    - el contacto: dos tramos, de la misma cuerda o de las dos, a menos de dmin, con sus grosores.

    `ficha` son los pasos de la ficha (`modelo.pasos`), de donde salen los cruces que se esperan;
    sin ella, solo los de cada cuerda con la ficha de su pose."""
    from .animar import TOL_FICHA, _distancia_a
    from .fisica.asentar import contacto
    fallas = []
    nodos = [len(q.X) for q in poses[0].cuerdas]
    fichas = {r.n: r for r in (ficha or [])}
    for p in poses:
        tienen = [len(q.X) for q in p.cuerdas]
        if tienen != nodos:
            for nombre, a, b in zip(p.nombres, tienen, nodos):
                if a != b:
                    fallas.append(f"Paso {p.n}: la {nombre} tiene {a} nodos y no {b}.")
            continue
        X, h = p.X, p.h
        for nombre, q in zip(p.nombres, p.cuerdas):
            a, b = q.tramo_ficha()
            F = q.ficha
            if q.bolsa_ficha is not None:
                s_f = np.arange(len(F)) * q.h_ficha
                F = F[(s_f < q.bolsa_ficha[0] - 1e-9) | (s_f > q.bolsa_ficha[1] + 1e-9)]
            d = _distancia_a(F, q.X[max(0, a - 1):b + 2])
            if d > TOL_FICHA:
                fallas.append(f"Paso {p.n}: el tramo de la ficha de la {nombre} queda a {d:.3f} d de ella.")
        cruces = encontrar_cruces(X, h, p.seguido)
        en_ficha = []
        for c in cruces:
            ka, sa, fa = _lado(p, c.sa)
            kb, sb, fb = _lado(p, c.sb)
            if fa and fb:
                en_ficha.append(c)
                continue
            s = np.arange(len(X)) * h
            za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
            if fa == fb or (zb > za) != fa:
                fallas.append(f"Paso {p.n}: lo agregado a la ficha pasa por debajo, en la {p.nombres[ka]} "
                              f"a {sa:.1f} d y en la {p.nombres[kb]} a {sb:.1f} d.")
        r = fichas.get(p.n)
        if r is not None:
            Xf, hf = np.asarray(r.puntos, float), float(r.h)
            de_f = _secuencias(Xf, hf, encontrar_cruces(Xf, hf, r.reparto.seguido),
                               lambda s, R=r.reparto: R.de(s, hf))
            del_v = _secuencias(X, h, en_ficha, lambda s: _lado(p, s)[0])
            for k, nombre in enumerate(p.nombres):
                v, f = "".join(del_v.get(k, [])), "".join(de_f.get(k, []))
                if v != f:
                    fallas.append(f"Paso {p.n}: la {nombre} pasa por los cruces «{v or '-'}» en el video "
                                  f"y «{f or '-'}» en la ficha.")
        malla = contacto(X, p.cortes, list(p.grosores))
        m = malla.margen(X)
        if m < -1e-9:
            fallas.append(f"Paso {p.n}: dos tramos quedan {-m:.3f} d más cerca que dmin.")
    return fallas


TOL_CRUCE = 1.0   # d: dos cruces de pasos seguidos son el mismo si sus dos pasadas están a esto


def _cruces_por_cuerda(p: PoseCuerdas) -> list[tuple]:
    """Los cruces de la pose p: ((cuerda, σ en ella) de arriba, (cuerda, σ en ella) de abajo, xy)."""
    s = np.arange(len(p.X)) * p.h
    out = []
    for c in encontrar_cruces(p.X, p.h, p.seguido):
        ka, sa, _ = _lado(p, c.sa)
        kb, sb, _ = _lado(p, c.sb)
        za, zb = np.interp(c.sa, s, p.X[:, 2]), np.interp(c.sb, s, p.X[:, 2])
        out.append(((ka, sa), (kb, sb), c.xy) if za > zb else ((kb, sb), (ka, sa), c.xy))
    return out


def cruces_al_reves(poses: list[PoseCuerdas]) -> list[tuple]:
    """Los cruces que quedan al revés de un paso al siguiente: las mismas dos pasadas (la misma
    cuerda, a menos de TOL_CRUCE de su mismo σ, que con largo fijo es el mismo punto de la cuerda),
    con la de arriba abajo. Atarlo pediría que una cuerda atraviese a la otra (el atado de los 33
    lo vio en el prusik, 10 dic). Da (paso, paso siguiente, arriba, abajo, xy), con arriba y abajo
    como en el primero; la etiqueta la decide Gabriel, con una imagen."""
    out = []
    for A, B in zip(poses, poses[1:]):
        en_B = _cruces_por_cuerda(B)
        for arriba, abajo, xy in _cruces_por_cuerda(A):
            for arriba_B, abajo_B, _ in en_B:
                if (arriba_B[0] == abajo[0] and abajo_B[0] == arriba[0]
                        and abs(arriba_B[1] - abajo[1]) < TOL_CRUCE and abs(abajo_B[1] - arriba[1]) < TOL_CRUCE):
                    out.append((A.n, B.n, arriba, abajo, xy))
                    break
    return out


# --------------------------------------------------------------------------
# Atar con el motor (fase 2)
# --------------------------------------------------------------------------
# En cada paso se mueve una sola cuerda (`PoseCuerdas.mueve`, la del resaltado), y la otra queda
# quieta (a lo más 1,06 d). La que se mueve va con la guía de siempre (`animar._tramo_atado`), con su
# mano en su propia punta; la quieta va de su pose A a la B en línea recta, con el resorte de la guía
# y su firme en la mano. Las dos se juntan en una guía (`_juntar`), con los cruces entre ellas
# levantados como los de una cuerda consigo misma (`_seguir_entre`, `_alturas_entre`), y el motor las
# ata juntas, cada una con su varilla y su grosor (`fisica.atar.seguir` con `cortes`).
HOLGURA_ENTRE = 1.0   # d: a mitad del paso, la cuerda de encima pasa esto sobre la otra (animar.HOLGURA)
SALTO_ENTRE = 1.0     # d: un cruce se sigue de un cuadro al siguiente si se corre menos que esto
TOL_PISTA = 4.0       # d: un cruce que nace o muere en medio del paso es el de A o el de B a esto
SALTO_ALTURAS = 0.35  # d: lo más que cambia de un cuadro al siguiente lo que sube un cruce entre cuerdas
                      # (atar.SALTO); antes, al nacer o morir un cruce, la guía saltaba hasta 3,8 d
SALTO_CORRE = 0.05    # d: lo mismo, en la cuerda quieta, cuando su guía conserva su largo (`_corre`): en el paso
                      # 2 del pescador, la azul subía 2,3 d en 12 cuadros y su firme corría hasta 0,47 d por
                      # cuadro; el motor no alcanzaba a deslizarla y la estiraba 0,96 %. Con 0,1 corría a 0,155 d
                      # por cuadro y la estiraba 0,60 % (en el paso 3, donde sirvió, 0,174 y 0,41 %)
RESORTE_LEVANTA = 50.0   # N/d: el resorte de la cuerda quieta donde la guía la sube del todo
LEVANTA_LLENO = 1.0   # d: lo que tiene que subir para llevar todo RESORTE_LEVANTA
JUNTO_ENTRE = 1.0     # d: dos cruces a menos de esto en una cuerda son la misma pasada entre dos tramos de
                      # la otra (en el pescador doble 3, la crema pasa bajo la azul y sobre su cola en el
                      # mismo punto): no se limitan el ancho de la subida (`_alturas_entre`)


def _cuerda_de_nodo(cortes) -> np.ndarray:
    return np.repeat(np.arange(len(cortes) - 1), np.diff(cortes))


def _seguido(cortes) -> np.ndarray:
    out = np.ones(int(cortes[-1]) - 1, bool)
    out[np.asarray(cortes[1:-1], int) - 1] = False
    return out


def _cruces_entre(G, h: float, cortes) -> list[tuple]:
    """Los cruces de G vista desde arriba entre dos cuerdas distintas: (sa, sb, seno), en σ de G."""
    cuerda = _cuerda_de_nodo(cortes)
    ult = len(G) - 1

    def k(s):
        return cuerda[min(int(s / h), ult)]
    return [(c.sa, c.sb, c.seno) for c in encontrar_cruces(G, h, _seguido(cortes)) if k(c.sa) != k(c.sb)]


def _referencia_entre(X, h: float, cortes) -> list[tuple]:
    """Los cruces entre cuerdas de la pose X: (sa, sb, la primera encima), como `animar._referencia`."""
    s = np.arange(len(X)) * h
    return [(sa, sb, bool(np.interp(sa, s, X[:, 2]) > np.interp(sb, s, X[:, 2])))
            for sa, sb, _ in _cruces_entre(X, h, cortes)]


def _seguir_entre(Gs, h: float, cortes, XA, XB, mueve: int, sueltos=None) -> list[list[tuple]]:
    """Los cruces entre las cuerdas en cada cuadro de la guía, seguidos de un cuadro al siguiente,
    con su encima para toda su vida, como `animar._seguir_cruces`: el de B si llega hasta el final,
    el de A si está desde el principio y, si no, la cuerda que se mueve va encima (lo que se mueve
    pasa sobre lo que está). Uno de A que llega a B al revés es una TrazadoError. Da, por cuadro,
    (sa, sb, seno, primera encima, peso), con el peso que sube en ANTICIPA cuadros antes de que
    aparezca y baja después de que desaparece. Con `sueltos` (por cuadro, los nodos que la guía no
    lleva), no cuenta los cruces de un tramo suelto: su lugar en la guía no es real."""
    from .animar import ANTICIPA, _buscar
    por = [_cruces_entre(G, h, cortes) for G in Gs]
    refA, refB = _referencia_entre(XA, h, cortes), _referencia_entre(XB, h, cortes)
    cuerda = _cuerda_de_nodo(cortes)
    if sueltos is not None:
        # En el paso 5 del rizo, un nodo suelto de la derecha, en su lugar de B, hacía dos cruces con la
        # izquierda que iba llegando, con el encima distinto: la guía la subía contra algo que no está.
        ult = len(cuerda) - 1

        def guiado(f, s):
            i = min(int(s / h), ult)
            return not (sueltos[f][i] or sueltos[f][min(i + 1, ult)])
        por = [[c for c in cr if guiado(f, c[0]) and guiado(f, c[1])] for f, cr in enumerate(por)]
    pistas, activas = [], []
    for f, cruces in enumerate(por):
        nuevas, libres = [], list(range(len(activas)))
        for i, (sa, sb, _) in enumerate(cruces):
            mejor, dmin = None, SALTO_ENTRE
            for j in libres:
                ta, tb = activas[j][3]
                d = abs(sa - ta) + abs(sb - tb)
                if d < dmin:
                    mejor, dmin = j, d
            if mejor is None:
                p = [f, f, [(f, i)], (sa, sb)]
                pistas.append(p)
            else:
                libres.remove(mejor)
                p = activas[mejor]
                p[1], p[3] = f, (sa, sb)
                p[2].append((f, i))
            nuevas.append(p)
        activas = nuevas
    ultimo = len(Gs) - 1
    enc, extra = {}, [[] for _ in Gs]
    for f0, f1, ocur, _ in pistas:
        c0, c1 = por[f0][ocur[0][1]], por[f1][ocur[-1][1]]
        e_b = _buscar(refB, c1[0], c1[1]) if f1 == ultimo else None
        e_a = _buscar(refA, c0[0], c0[1]) if f0 == 0 else None
        if e_a is not None and e_b is not None and e_a != e_b:
            raise TrazadoError(f"el cruce entre las cuerdas a {c1[0]:.1f} y {c1[1]:.1f} d está al revés "
                               "en los dos pasos: atarlo pide que una cuerda atraviese a la otra")
        e = e_b if e_b is not None else e_a
        if e is None:
            # Un cruce casi paralelo corre más de SALTO_ENTRE en un cuadro, su pista se corta y renace:
            # lleva el encima del cruce de B (o de A) de esas mismas dos pasadas, si lo hay. Si no, la
            # pista nueva lo decidía por su cuenta, y en el paso 2 de la vuelta de escota las dos
            # cuerdas quedaban a la misma altura cuatro cuadros.
            e = _buscar(refB, c1[0], c1[1], tol=TOL_PISTA)
            e = _buscar(refA, c0[0], c0[1], tol=TOL_PISTA) if e is None else e
        if e is None:
            e = bool(cuerda[min(int(c0[0] / h), len(cuerda) - 1)] == mueve)
        for f, i in ocur:
            enc[(f, i)] = e
        if f0 > 0:
            for f in range(max(0, f0 - ANTICIPA), f0):
                extra[f].append((*c0, e, (f - f0 + ANTICIPA) / ANTICIPA))
        if f1 < ultimo:
            for f in range(f1 + 1, min(ultimo, f1 + ANTICIPA) + 1):
                extra[f].append((*c1, e, (f1 + ANTICIPA - f) / ANTICIPA))
    return [[(*c, enc[(f, i)], 1.0) for i, c in enumerate(cr)] + extra[f] for f, cr in enumerate(por)]


def _alturas_entre(G, h: float, cortes, grosores, cruces, holgura: float) -> np.ndarray:
    """La altura de G con el tramo de encima de cada cruce entre cuerdas subido sobre el de abajo, a
    la suma de sus radios más `holgura`, como `animar.alturas`: solo sube la cuerda de encima."""
    from .animar import _rampa
    from .libre import _suave
    z = G[:, 2].copy()
    s = np.arange(len(G)) * h
    cuerda = _cuerda_de_nodo(cortes)
    ult = len(G) - 1
    plan = []
    for sa, sb, seno, e, w in cruces:
        so, su = (sa, sb) if e else (sb, sa)
        peso = _rampa(w)
        if peso > 0:
            ko, ku = cuerda[min(int(so / h), ult)], cuerda[min(int(su / h), ult)]
            plan.append((so, su, seno, 0.5 * (grosores[ko] + grosores[ku]), peso, ko))
    # La subida no llega a donde la misma cuerda pasa por debajo de otro cruce, como en `alturas`: en
    # el paso 2 de la vuelta de escota, la delgada pasa bajo un tramo de la gaza y sobre el otro a 3 d,
    # y cada uno subía sobre el otro hasta 15 d.
    # Un cruce a menos de JUNTO_ENTRE no limita la subida solo si su tramo de encima es otra pasada de
    # la otra cuerda (el sándwich del pescador doble 3). Si es el mismo tramo, las dos cuerdas casi
    # paralelas se cruzan dos veces, una encima y otra debajo, y sin límite cada subida levantaba la
    # otra: en el paso 3 del rizo, en el 2 de la vuelta de escota y en los del prusik, la guía subía
    # hasta 15 o 18 d y bajaba de golpe, y el motor dejaba el cruce al revés.
    abajo = [(su, so) for so, su, *_ in plan]
    for _ in range(4):
        for so, su, seno, sep, peso, ko in plan:
            sube = peso * (np.interp(su, s, z) + sep + holgura - np.interp(so, s, z))
            if sube <= 1e-9:
                continue
            w = float(np.clip(2.6 / max(seno, 0.25), 2.6, 5.0)) + holgura
            w = min([w] + [abs(so - b) / 2 for b, pareja in abajo if abs(so - b) > 1e-9 and
                           cuerda[min(int(b / h), ult)] == ko and
                           (abs(so - b) > JUNTO_ENTRE or abs(pareja - su) <= JUNTO_ENTRE)])
            z = z + sube * _suave((1.0 - np.abs(s - so) / w) / 0.65) * (cuerda == ko)
    return z


def _quieta(A, B, cuadros: int, llega: int, resorte) -> list:
    """La guía de la cuerda que no se mueve en el paso (dos `animar.PoseVideo` de la misma cuerda):
    de A a B en línea recta, con arranque y frenado de quinto grado, hasta el cuadro `llega`, y con
    su firme (el nodo 0) en la mano. Su cola descansa en la mesa, sin mano. `resorte(f)` es el
    resorte de la guía en el cuadro f (el de la cuerda que se mueve: al final sube con el asentado)."""
    from .animar import _cuadro_largo, _largos_de, _suave5
    out = []
    for f in range(cuadros):
        u = 1.0 if f >= llega else float(_suave5(f / max(llega, 1)))
        G = A.X + u * (B.X - A.X)
        out.append(_cuadro_largo(G, B.h, np.full(len(G), resorte(f)), [0], suelto=False,
                                 largos=_largos_de(A, B, u)))
    return out


def _juntar(cuadros: list, cortes, h: float):
    """Un CuadroGuia de varias cuerdas, con el de cada una seguidos como sus nodos en X. Lo que queda
    entre dos cuerdas (un largo y dos filas de curvatura) no se usa (`fisica.atar.seguir`)."""
    from .fisica.atar import VISCOSIDAD, CuadroGuia
    n = np.diff(cortes)
    G = np.vstack([c.G for c in cuadros])
    k = np.concatenate([np.asarray(c.k, float) for c in cuadros])
    manos = np.concatenate([np.asarray(c.manos, int) + cortes[i] for i, c in enumerate(cuadros)])
    largos, curv = [], []
    for i, c in enumerate(cuadros):
        if i:
            largos.append([h])
            curv.append(np.zeros((2, 3)))
        largos.append(np.asarray(c.largos, float))
        curv.append(np.zeros((n[i] - 2, 3)) if c.curvatura is None else np.asarray(c.curvatura, float))
    visc = suelto = None
    if any(c.viscosidad is not None for c in cuadros):
        visc = np.concatenate([np.full(n[i], VISCOSIDAD) if c.viscosidad is None else np.asarray(c.viscosidad, float)
                               for i, c in enumerate(cuadros)])
    if any(c.suelto is not None for c in cuadros):
        suelto = np.concatenate([np.zeros(n[i]) if c.suelto is None else np.asarray(c.suelto, float)
                                 for i, c in enumerate(cuadros)])
    return CuadroGuia(G=G, k=k, manos=manos, largos=np.concatenate(largos), curvatura=np.vstack(curv),
                      largo_fijo=True, viscosidad=visc, suelto=suelto)


def guia_cuerdas(A: PoseCuerdas, B: PoseCuerdas, tr, m: int, sin_sueltos: bool = False,
                 corre: bool = False) -> list:
    """La guía de las cuerdas juntas en el paso de A a B: la de la cuerda m (el tramo `tr`, de
    `animar._tramo_atado`) y la de las otras (`_quieta`), con los cruces entre ellas levantados. Con
    `sin_sueltos` (la cuerda m con la otra de anfitrión, `_tramo_que_mueve`), no se siguen ni se levantan
    los cruces de lo que la guía de la cuerda m no lleva (k 0). Solo ahí: en el paso 3 del pescador
    doble, que ata entero, la guía cambiaba. Con `corre`, la cuerda quieta que se levanta conserva su
    largo (`_corre`) y sube más despacio (SALTO_CORRE): es el reintento de `animar_cuerdas` cuando la quieta
    queda estirada."""
    from .animar import RESORTE
    cortes, h = B.cortes, B.h
    F = len(tr.guia)
    llega = tr.fases["asentar"][0] - 1 if "asentar" in tr.fases else F - 1

    def resorte(f):
        return RESORTE if f <= llega else float(np.max(tr.guia[f].k))
    por = [tr.guia if j == m else _quieta(A.cuerdas[j], B.cuerdas[j], F, llega, resorte)
           for j in range(len(B.cuerdas))]
    guia = [_juntar([p[f] for p in por], cortes, h) for f in range(F)]
    sueltos = None
    if sin_sueltos:
        sueltos = []
        for t in tr.guia:
            s = np.zeros(len(B.X), bool)
            s[cortes[m]:cortes[m + 1]] = np.asarray(t.k, float) <= 0
            sueltos.append(s)
    cruces = _seguir_entre([g.G for g in guia], h, cortes, A.X, B.X, m, sueltos)
    # El primer cuadro es la pose A, ya con sus alturas, salvo que la guía de la cuerda que se mueve
    # no parta de ella (al enhebrar, en el paso 3 del pescador, la cola ya va levantada).
    desde = 0 if not np.allclose(tr.guia[0].G, tr.x0) else 1
    sube = np.zeros((F, len(B.X)))
    for f, (g, cr) in enumerate(zip(guia, cruces)):
        if desde <= f < llega and cr:
            sube[f] = _alturas_entre(g.G, h, cortes, B.grosores, cr,
                                     HOLGURA_ENTRE * math.sin(math.pi * f / llega)) - g.G[:, 2]
    quieta = _cuerda_de_nodo(cortes) != m
    sube[desde:llega] = _suavizar_subidas(sube[desde:llega], quieta, corre)
    for f in range(desde, llega):
        if np.any(sube[f] > 0):
            g = guia[f]
            antes = g.G
            g.G = g.G.copy()
            g.G[:, 2] += sube[f]
            if corre:
                for j in range(len(B.cuerdas)):
                    a, b = cortes[j], cortes[j + 1]
                    if j != m and np.any(sube[f, a:b] > 0):
                        g.G[a:b] = _corre(antes[a:b], g.G[a:b])
            # Una mano levanta la cuerda que está quieta para que la otra pase por debajo: con el
            # resorte de la guía, en el paso 2 del pescador la azul se hundía 1 d y la crema le
            # pasaba al lado.
            k = np.array(g.k, float)
            k[quieta] = np.maximum(k[quieta], RESORTE + (RESORTE_LEVANTA - RESORTE) *
                                   np.clip(sube[f, quieta] / LEVANTA_LLENO, 0.0, 1.0))
            g.k = k
    return guia


def _suavizar_subidas(sube, quieta, corre: bool) -> np.ndarray:
    """Lo que suben los nodos en cada cuadro (cuadros × nodos) sin saltos (`_sin_saltos`): a lo más
    SALTO_ALTURAS por cuadro y, en la cuerda quieta (`quieta`, por nodo) con `corre`, SALTO_CORRE."""
    out = _sin_saltos(sube, SALTO_ALTURAS)
    if corre and np.any(quieta):
        out[:, quieta] = _sin_saltos(np.asarray(sube)[:, quieta], SALTO_CORRE)
    return out


def _sin_saltos(sube, salto: float) -> np.ndarray:
    """Lo que suben los nodos en cada cuadro (cuadros × nodos), sin que nada cambie más de `salto` de
    un cuadro al siguiente y sin bajar de lo pedido: sube antes y baja después."""
    out = np.array(sube, float)
    for f in range(1, len(out)):
        out[f] = np.maximum(out[f], out[f - 1] - salto)
    for f in range(len(out) - 2, -1, -1):
        out[f] = np.maximum(out[f], out[f + 1] - salto)
    return out


def _corre(Q0, Q) -> np.ndarray:
    """La cuerda quieta Q, levantada por la guía, con el largo que tiene sin levantar (Q0, los mismos
    nodos): lo que pide la subida lo da la punta más cercana a ella, que corre por su mismo camino hacia
    la subida, como la mano que la sostiene y la deja correr. En los pasos 2 y 3 del pescador, la guía
    subía la azul 2,1 y 2,4 d para que la crema pasara por debajo y medía 4 % más que la cuerda: con el
    firme en la mano y el nudo quieto, el motor la estiraba 0,55 %."""
    s0 = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q0, axis=0), axis=1))])
    s1 = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    e = s1 - s0                                   # lo que la subida agrega hasta cada nodo
    if e[-1] <= 1e-9:
        return Q
    centro = float(np.sum(np.arange(1, len(Q)) * np.diff(e)) / e[-1])   # el nodo donde, en promedio, se agrega
    t = s1 + (e[-1] - e) if centro < (len(Q) - 1) / 2 else s1 - e
    return np.column_stack([np.interp(t, s1, Q[:, i]) for i in range(3)])


ALCANZA = 0.97   # en el aire, la punta va a lo más a esto de la cuerda que tiene suelta (`_que_alcance`)


def _que_alcance(tr, h: float):
    """El tramo `tr` con la punta, mientras va por el aire, a lo más a ALCANZA de la cuerda suelta que
    tiene detrás: entre dos nodos guiados con sueltos en medio, la recta no pasa de lo que mide la cuerda
    entre ellos, y los guiados de más allá se acercan. En el paso 3 de la vuelta de escota, la mano llevaba
    la punta 31,5 d lejos del último nodo guiado de la pierna, y la cuerda entre los dos mide 29,6: la
    delgada, pegada a la gruesa, no corría y el motor la estiraba 0,78 %. None si ningún cuadro cambia.
    Es el reintento de `animar_cuerdas`: a ocho de los doce pasos con punta les falta así cuerda en el
    aire, y el motor la saca de lo suelto sin estirarla."""
    if "aire" not in tr.fases:
        return None
    a0, a1 = tr.fases["aire"]
    guia, cambia = list(tr.guia), False
    for f in range(a0, min(a1 + 1, len(guia))):
        G, k = np.asarray(guia[f].G, float), np.asarray(guia[f].k, float)
        g = np.flatnonzero(k > 0)
        nuevo = None
        for i, j in zip(g[:-1], g[1:]):
            if j - i < 2:
                continue
            X = G if nuevo is None else nuevo
            v = X[j] - X[i]
            d, hay = float(np.linalg.norm(v)), ALCANZA * (j - i) * h
            if d > hay:
                nuevo = X.copy() if nuevo is None else nuevo
                mas = np.zeros(len(G), bool)
                mas[j:] = k[j:] > 0
                nuevo[mas] -= v / d * (d - hay)
        if nuevo is not None:
            guia[f] = replace(guia[f], G=nuevo)
            cambia = True
    return replace(tr, guia=guia) if cambia else None


def _cuerda_que_mueve(A: PoseCuerdas, B: PoseCuerdas) -> int:
    """La cuerda que se mueve de A a B: la del resaltado de B o, sin resaltado (el paso 6 del
    pescador, en que se tira de los dos firmes), la que más se mueve."""
    if B.mueve is not None:
        return B.mueve
    return int(np.argmax([float(np.mean(np.linalg.norm(b.X - a.X, axis=1)))
                          for a, b in zip(A.cuerdas, B.cuerdas)]))


LAZO_METE = 0.5   # d: el lazo, el barrido o la mano de la cuerda que se mueve se queda si en la guía no se
#                   mete más que esto en la otra cuerda (pescador doble 2 y 5: 0,27 y 0,29; pescador 2 y 4:
#                   0,91 y 0,94; vuelta de escota 2 y 3: 1,12 y 1,04; rizo 3 y 5: 0,70 y 0,85)


class CuerdaQuieta:
    """La otra cuerda como anfitrión de la guía de la que se mueve (`animar._tramo_atado` con `solido`):
    un tubo a lo largo de cada cuerda quieta en la pose B, de radio la suma de los radios de las dos. Con
    él la punta enhebra, la entrada queda antes de donde pasa por debajo de la otra cuerda
    (`animar._entrada`) y no hay lazo ni barrido, que no la conocen. Tiene solo lo que la guía le pide a
    cualquier anfitrión (`penetracion`, `empujar`): lo propio del poste no se activa. El motor no lo usa:
    ya lleva la otra cuerda como varilla."""

    def __init__(self, B: PoseCuerdas, m: int):
        from scipy.spatial import cKDTree
        g = np.asarray(B.grosores, float)
        ejes, radios = [], []
        for j, c in enumerate(B.cuerdas):
            if j == m:
                continue
            X = np.asarray(c.X, float)
            l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
            u = np.arange(0.0, l[-1] + 1e-9, B.h / 4)
            ejes.append(np.column_stack([np.interp(u, l, X[:, i]) for i in range(3)]))
            radios.append(np.full(len(u), (g[m] + g[j]) / 2))
        self.P = np.vstack(ejes)
        self.rb = np.concatenate(radios)
        self._arbol = cKDTree(self.P)

    def penetracion(self, X) -> float:
        """Lo más que entra X en el tubo (0 si no entra)."""
        X = np.asarray(X, float).reshape(-1, 3)
        if not len(X):
            return 0.0
        d, i = self._arbol.query(X)
        return float(max(0.0, np.max(self.rb[i] - d)))

    def empujar(self, X, libre) -> None:
        """Saca del tubo los puntos de `libre` que entraron, desde el punto más cercano de su eje."""
        idx = np.flatnonzero(libre)
        if not len(idx):
            return
        d, i = self._arbol.query(X[idx])
        dentro = d < self.rb[i]
        if dentro.any():
            j, ii = idx[dentro], i[dentro]
            X[j] = self.P[ii] + (X[j] - self.P[ii]) * (self.rb[ii] / np.maximum(d[dentro], 1e-9))[:, None]


def _metido(guia, cortes, grosores) -> float:
    """Lo más que una cuerda se mete en otra en la guía de varias cuerdas, entre nodos guiados (k > 0)."""
    from scipy.spatial import cKDTree
    de = _cuerda_de_nodo(cortes)
    gr = np.asarray(grosores, float)
    peor = 0.0
    for c in guia:
        X, k = np.asarray(c.G, float), np.asarray(c.k, float)
        pares = cKDTree(X).query_pairs(float(gr.max()), output_type="ndarray")
        if not len(pares):
            continue
        a, b = pares[:, 0], pares[:, 1]
        sel = (de[a] != de[b]) & (k[a] > 0) & (k[b] > 0)
        if sel.any():
            a, b = a[sel], b[sel]
            peor = max(peor, float(np.max((gr[de[a]] + gr[de[b]]) / 2 - np.linalg.norm(X[a] - X[b], axis=1))))
    return peor


def _tramo_que_mueve(A: PoseCuerdas, B: PoseCuerdas, m: int, vuelta: bool = False):
    """El tramo de la cuerda m (`animar._tramo_atado`), su `tira` y el anfitrión de su guía (None o la
    `CuerdaQuieta`). Un lazo, un barrido o la mano que en la guía se mete más de LAZO_METE en la otra
    cuerda se cambia por el camino con la otra cuerda de anfitrión: en el paso 2 del pescador, el lazo
    dejaba la vuelta de la crema alrededor de la azul en la pierna suelta, más allá de la entrada, y al
    tirar la crema se le subía encima; en los pasos 2 y 3 de la vuelta de escota y 3 y 5 del rizo, la
    mano acomodaba la punta nodo a nodo de lado contra la otra cuerda, sin enhebrarla."""
    from .animar import _tramo_atado
    tr, tira = _tramo_atado(A.cuerdas[m], B.cuerdas[m], None, vuelta)
    if (tr.modo in ("lazo", "barrido", "mano")
            and _metido(guia_cuerdas(A, B, tr, m), B.cortes, B.grosores) > LAZO_METE):
        quieta = CuerdaQuieta(B, m)
        tr, tira = _tramo_atado(A.cuerdas[m], B.cuerdas[m], quieta, vuelta)
        return tr, tira, quieta
    return tr, tira, None


def _recoge(tr, c, cortes, m: int):
    """Desde dónde se guía lo suelto de la cuerda m al tirar (`animar._tramo_largo_punta` con
    `recoger`), como `recoge` de `animar_largo`: el cuadro de tirar, antes de que el motor lo suba más,
    en que lo suelto va más bajo, y la cuerda m del motor en él. None si al tirar no hay nada suelto."""
    if "tirar" not in tr.fases:
        return None
    a, b = int(cortes[m]), int(cortes[m + 1])
    i0, i1 = tr.fases["tirar"]
    i1 = min(i1, len(tr.guia) - 1, len(c.X) - 1)
    if i1 < i0:
        return None
    tope = np.maximum(c.X[i0][a:b, 2], c.X[i1][a:b, 2])
    S = []
    for f in range(i0, i1 + 1):
        libre = np.asarray(tr.guia[f].k, float) <= 0.0
        if libre.any():
            z = c.X[f][a:b][libre, 2]
            S.append((f, float(np.max(z - tope[libre])), float(np.max(z))))
    if not S:
        return None
    pico = max(range(len(S)), key=lambda i: S[i][1])
    f = min(S[:pico + 1], key=lambda s: s[2])[0]
    return f, np.asarray(c.X[f][a:b], float).copy()


# --------------------------------------------------------------------------
# La gaza: el cordino del prusik
# --------------------------------------------------------------------------
# Gabriel, 17 dic («Sí, así»): la mano lleva el medio de la gaza como si fuera una punta, por encima de la
# gruesa, por detrás, por debajo de ella y por debajo de los tramos, y ahí se abren las dos hebras, en
# espejo. Antes el cordino iba de A a B nodo a nodo (`animar._tramo_largo_firme`): cada vuelta nacía a un
# lado de la gruesa y se corría de costado sobre ella, y terminaba por debajo donde iba por encima (65
# fallas en los pasos 2 a 4, 15 dic).
GAZA_VEL = 6.0         # d/s: la mano que lleva la gaza
GAZA_CORRE = 0.085     # d por cuadro: lo más rápido que corre la cuerda por su camino. La mano que sostiene el
                       # primer firme (`fisica.atar`) avanza unos 0,09 d por cuadro, porque espera al tramo de la mesa:
                       # con la guía a 0,24 o 0,34 se quedaba hasta 6 d atrás y el cordino se estiraba un 2,6 % (17 dic);
                       # a 0,15, 1,4 d atrás y un 0,7 % (21 dic), y el máximo es 0,5 %
GAZA_SUELTA = 3.0      # d: lo suelto entre la mano y cada hebra llega hasta esto antes de donde la hebra pasa
                       # por debajo de la gruesa en B, la primera vez desde el medio
GAZA_FRENTE = 1.3      # d: la mano sube frente a la gruesa, a esto de su eje (con 1,1 entraba 0,2 d en ella): ahí
                       # los tramos ya se apartaron
                       # casi lo bastante del medio (en los pasos 3 y 4, la gaza está debajo de ellos)
GAZA_ALTO = 1.8        # d: la mano pasa esto sobre lo más alto de la gruesa
GAZA_DETRAS = 3.0      # d: y baja a esto detrás de su eje
GAZA_LEVANTA = 1.2     # d: lo que se levanta la gruesa mientras la gaza pasa por debajo
GAZA_BORDE = 2.5       # d: lo que tarda la gruesa levantada en volver a la mesa, a lo largo
GAZA_MANO = 0          # nodos a cada lado del par del medio que lleva la mano: con más, al subir frente a
                       # la gruesa, la mano chocaba con los tramos (0,45 d en los pasos 3 y 4)
GAZA_ARRANCA = 0.3     # s: lo que tarda la guía en ir de la pose A a su camino
GAZA_ACOMODA = 1.0     # s: al final, la gaza suelta va a su lugar y la gruesa baja
GAZA_HOLGURA = 0.4     # d: lo que se aflojan, hacia afuera, las vueltas que abrazan la gruesa mientras la cuerda
                       # corre por ellas
GAZA_SUELTA_T = 0.5    # s: lo que tardan en aflojarse al arrancar
GAZA_ABRE = 0.15       # d: lo que queda entre la mano y los tramos que se abren para dejarla pasar
GAZA_PASA = 1.5        # d: si una hebra no pasa por encima de la gruesa después de pasar por debajo, dónde se toma
GAZA_SOBRA = 0.6       # d: lo que le sobra a cada hebra entre la mano y lo guiado. La cuerda entra solo lo que la mano
                       # tira de ella (`_lo_mas_corto`): cuando entraba por su cuenta, le sobraban de 6 a 7 d de los 8 a
                       # 10 que van sueltos, y la gaza se quebraba en zigzag y se enroscaba (la previa del 21 dic)
# Pasos 3 y 4 (Gabriel, 21 dic: «Junto a los tramos», y la ficha nueva, «Sí, apruebo»): cada vuelta nueva queda junto a
# los tramos y empuja las viejas hacia afuera. Primero las vueltas viejas se corren hacia afuera por la gruesa, cada
# una a su lugar en B, y lo que va entre ellas y hasta el tramo se estira en la mesa: la cuerda corre desde el firme
# por su camino, que se mueve (`_camino_que_corre`). Después la mano da la vuelta nueva en el medio, junto a los
# tramos, como en el paso 2, por donde ya no hay nada. Con la ficha de antes, cada vuelta nueva iba por fuera de las
# viejas, y la gaza, que la mano lleva en el medio, tenía que pasar a través de ellas para llegar ahí (21 dic: el
# paso 3 ataba con 10 fallas, y su guía atravesaba el cordino en los cuadros 154 y 155).
CORRE_ANTES = 5.0     # d: cada vuelta, desde esto antes de donde pasa por debajo de la gruesa (su salida, arriba)
CORRE_DESPUES = 2.0   # d: hasta esto después de donde pasa por encima
CORRE_JUNTA = 4.5     # d: la pista de B queda quieta hasta esto después de donde la vuelta nueva pasa por encima
CORRE_TRAMO = -16.0   # x: desde aquí hacia el firme, el tramo es el mismo en A y en B
CORRE_ENCIMA = 1.1    # d: lo que va más cerca del firme pasa por encima de lo que va más cerca del medio, a esto de
                      # centro a centro (en la ficha, siempre así: el tramo sobre la gaza, cada pierna sobre la siguiente)
CORRE_MUESTRAS = 40   # para medir lo que corre la cuerda mientras se corren las vueltas
HORARIO_MUESTRAS = 120   # en cuántos lugares del camino de la mano se calcula lo que entra de cada hebra
PASO_HORARIO = 0.1       # d: de a cuánto se busca
HORARIO_SUAVE = 0.8      # d del camino de la mano: en cuánto, a cada lado, se promedia
RITMO_ARRANCA = 0.15     # la parte de la vuelta en que la mano arranca, y en que para


def es_gaza(B: PoseCuerdas, m: int) -> bool:
    """Si la cuerda m es un anillo con sus dos firmes (el cordino del prusik), de dos cuerdas."""
    return len(B.cuerdas) == 2 and bool(B.dos_firmes) and bool(B.dos_firmes[m])


def _lo_mas_corto(P, H, eje, R: float, giro: float) -> float:
    """El largo de lo más corto que va de P a H alrededor de un cilindro de radio R a lo largo de y, con el eje en
    `eje` (x, z): derecho si no lo toca, y si no, tangente, pegado a él y tangente. `giro` es el ángulo de P a H alrededor
    del eje, desenrollado: con más de media vuelta, lo más corto en línea recta pasaría por el otro lado."""
    rP, rH = (max(R, math.hypot(q[0] - eje[0], q[2] - eje[1])) for q in (P, H))
    d = abs(giro)
    libre = math.acos(R / rP) + math.acos(R / rH)
    if d <= libre:
        plano = math.sqrt(max(0.0, rP * rP + rH * rH - 2 * rP * rH * math.cos(d)))
    else:
        plano = math.sqrt(rP * rP - R * R) + math.sqrt(rH * rH - R * R) + R * (d - libre)
    return math.hypot(plano, float(H[1]) - float(P[1]))


def _al_paso(t, cuadros) -> np.ndarray:
    """Dónde va, en cada cuadro, algo que avanza por `t` (creciente) y tarda `cuadros` por unidad en cada lugar: nunca
    va más rápido que eso. Arranca y para derecho, en RITMO_ARRANCA de lo que dura, y en el medio va parejo."""
    T = np.concatenate([[0.0], np.cumsum(0.5 * (cuadros[1:] + cuadros[:-1]) * np.diff(t))])
    e = RITMO_ARRANCA
    n = max(2, int(math.ceil(T[-1] / (1.0 - e))))
    u = np.arange(n + 1) / n
    a = np.where(u < e, u * u / (2 * e), np.where(u > 1 - e, (1 - e) - (1 - u) ** 2 / (2 * e), u - e / 2)) / (1 - e)
    return np.interp(a * T[-1], T, t)


def _lento_antes(cuadros, r: int) -> np.ndarray:
    """El promedio, en r a cada lado, de lo más lento de alrededor: frena antes de llegar a donde va más lento."""
    if r < 1:
        return np.asarray(cuadros, float)
    alto = np.max(np.lib.stride_tricks.sliding_window_view(np.pad(cuadros, r, mode="edge"), 2 * r + 1), axis=1)
    return np.convolve(np.pad(alto, r, mode="edge"), np.ones(2 * r + 1) / (2 * r + 1), mode="valid")


def _ritmo(S: float, horarios, fps: float) -> np.ndarray:
    """Dónde va la mano en cada cuadro de su camino, de 0 a S: a GAZA_VEL y, donde la cuerda corre más que GAZA_CORRE por
    cuadro (`horarios`, el de cada hebra), lo que ella le deje."""
    s = np.linspace(0.0, S, 1001)
    corre = np.max([np.abs(np.gradient(np.interp(s, *hr), s)) for hr in horarios], axis=0)
    cuadros = np.maximum(fps / GAZA_VEL, corre / GAZA_CORRE)              # por d de la mano
    return _al_paso(s, _lento_antes(cuadros, int(round(HORARIO_SUAVE / S * 1000))))


def _pista(Y, h: float):
    """Los puntos de la polilínea Y (de a h) a las distancias u desde su primer punto; más allá del
    último, derecho en la dirección del último tramo."""
    Y = np.asarray(Y, float)
    d = Y[-1] - Y[-2]
    d = d / max(float(np.linalg.norm(d)), 1e-12)

    def en(u):
        u = np.asarray(u, float)
        k = np.clip(u / h, 0.0, None)
        i = np.clip(np.floor(k).astype(int), 0, len(Y) - 2)
        t = np.clip(k - i, 0.0, None)[:, None]
        P = Y[i] + np.minimum(t, 1.0) * (Y[i + 1] - Y[i])
        fuera = k > len(Y) - 1
        P[fuera] = Y[-1] + ((k[fuera] - (len(Y) - 1)) * h)[:, None] * d
        return P
    return en


def _camino_mano(puntos, paso: float = 0.05, suave: float = 0.6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """El camino de la mano por los `puntos`: la polilínea de a `paso`, con las esquinas redondeadas en
    `suave` d (un promedio móvil), sin bajar de la mesa, su largo acumulado y dónde pasa por cada punto."""
    P = np.asarray(puntos, float)
    pts = [P[0]]
    hitos = [0]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(math.ceil(float(np.linalg.norm(b - a)) / paso)))
        pts += [a + (b - a) * (i / n) for i in range(1, n + 1)]
        hitos.append(len(pts) - 1)
    Q = np.array(pts)
    w = max(1, int(round(suave / paso)))
    if len(Q) > 2 * w + 1:
        K = np.ones(2 * w + 1) / (2 * w + 1)
        R = np.vstack([np.full((w, 3), Q[0]), Q, np.full((w, 3), Q[-1])])
        Q = np.column_stack([np.convolve(R[:, i], K, mode="valid") for i in range(3)])
    Q[:, 2] = np.maximum(Q[:, 2], min(float(P[0, 2]), float(P[-1, 2]), 0.5))
    return Q, np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]), np.array(hitos)


def _en_camino(Q, l, s: float) -> np.ndarray:
    return np.array([np.interp(s, l, Q[:, i]) for i in range(3)])


def _cruces_de_hebra(B: PoseCuerdas, m: int, medio: int, arriba: bool) -> list[tuple[float, bool]]:
    """Los cruces de una hebra de la cuerda m con la otra en B: (u, encima), con u su distancia al medio de
    la gaza a lo largo de la cuerda y encima si la hebra pasa por encima."""
    h = B.h
    a = int(B.cortes[m])
    s = np.arange(len(B.X)) * h
    out = []
    for sa, sb, _ in _cruces_entre(B.X, h, B.cortes):
        sc, so = (sa, sb) if a * h <= sa < B.cortes[m + 1] * h else (sb, sa)
        i = sc / h - a
        if (i <= medio) != arriba:
            continue
        u = (medio - i) * h if arriba else (i - medio - 1) * h
        out.append((float(u), bool(np.interp(sc, s, B.X[:, 2]) > np.interp(so, s, B.X[:, 2]))))
    return sorted(out)


def _cortes_hebra(cr, desde: float, hasta: float) -> list[float]:
    """Los cortes entre las piezas de una hebra, en su largo desde el medio de la gaza: lo que va en la mesa y cada
    vuelta, de CORRE_ANTES antes de donde pasa por debajo de la gruesa a CORRE_DESPUES después de donde pasa por
    encima. `cr`: sus cruces con la gruesa desde el medio, (u, encima), de a dos por vuelta."""
    out = [float(desde)]
    for (un, e1), (ov, e2) in zip(cr[::2], cr[1::2]):
        if e1 or not e2:
            raise TrazadoError(f"la hebra no pasa por debajo y por encima de la gruesa en cada vuelta: {cr}")
        out += [un - CORRE_ANTES, ov + CORRE_DESPUES]
    return out + [float(hasta)]


def _hasta_el_tramo(Y, h: float, desde: float) -> float:
    """Dónde, en el largo de la polilínea Y (de a h), llega por primera vez a x = CORRE_TRAMO después de `desde`."""
    k0 = int(math.ceil(desde / h))
    k = k0 + int(np.argmax(Y[k0:, 0] <= CORRE_TRAMO))
    if Y[k, 0] > CORRE_TRAMO:
        raise TrazadoError(f"la hebra no llega a x = {CORRE_TRAMO}")
    return k * h


def _de_a(Y, h: float) -> tuple[np.ndarray, float]:
    """La polilínea Y remuestreada de a h por su largo, y su largo."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))])
    s = np.arange(0.0, l[-1] + 1e-9, h)
    return np.column_stack([np.interp(s, l, Y[:, i]) for i in range(3)]), float(l[-1])


def _camino_que_corre(PA, PB, cortesA, cortesB, tau: float, mano=None, punta: float = 0.0, fin: float = 0.0,
                      paso: float = 0.1) -> np.ndarray:
    """El camino de una hebra mientras sus vueltas viejas se corren (pasos 3 y 4 del prusik), a `tau` de A (0) a B
    (1): desde donde empieza la pista quieta de B hasta el tramo, de a `paso` más o menos. Pieza por pieza
    (`_cortes_hebra`; la vuelta j de A va a la j + 1 de B, porque la nueva es la primera desde el medio), cada punto
    de A va a su punto de B en línea recta, por su largo: las vueltas se corren por la gruesa (en las poses tienen
    la misma forma, 9,1 d más afuera) y lo de la mesa se estira. Lo de la mesa más cerca del firme pasa por encima
    de lo de la mesa más cerca del medio y del gorro (en línea recta de la `mano` a lo que está a `punta` en la
    primera pieza), a CORRE_ENCIMA de centro a centro, como en la ficha: el tramo sobre la gaza y cada pierna sobre
    la siguiente. Después del tramo, el camino de B hasta `fin` (el mismo en A): derecho más allá del último punto,
    desde uno tan cerca, el firme se iba hasta 3 d de costado (21 dic)."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from scipy.spatial import cKDTree
    piezas = []
    for i in range(len(cortesA) - 1):
        la, lb = cortesA[i + 1] - cortesA[i], cortesB[i + 1] - cortesB[i]
        s = np.linspace(0.0, 1.0, max(2, int(math.ceil(max(la, lb) / paso)) + 1))
        Pa, Pb = PA(cortesA[i] + s * la), PB(cortesB[i] + s * lb)
        piezas.append(Pa + tau * (Pb - Pa))
    debajo = []
    r = max(1, int(round(0.5 / paso)))
    for i in range(0, len(piezas), 2):
        P = piezas[i]
        if debajo:
            Q = np.vstack(debajo)
            cerca = cKDTree(Q[:, :2]).query_ball_point(P[:, :2], CORRE_ENCIMA)
            falta = np.zeros(len(P))
            for j, ids in enumerate(cerca):
                if ids:
                    d = np.linalg.norm(Q[ids, :2] - P[j, :2], axis=1)
                    falta[j] = max(0.0, float(np.max(Q[ids, 2] + np.sqrt(CORRE_ENCIMA ** 2 - d ** 2))) - P[j, 2])
            if falta.any():
                P = P.copy()
                P[:, 2] += uniform_filter1d(maximum_filter1d(falta, 2 * r + 1, mode="nearest"), 2 * r + 1,
                                            mode="nearest")
                piezas[i] = P
        elif mano is not None:
            l0 = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            otra = np.array([np.interp(min(punta, l0[-1]), l0, P[:, k]) for k in range(3)])
            mano = np.asarray(mano, float)
            t = np.linspace(0.0, 1.0, max(2, int(math.ceil(float(np.linalg.norm(otra - mano)) / paso)) + 1))[:, None]
            debajo.append(mano + t * (otra - mano))
        debajo.append(piezas[i])
    cola = PB(cortesB[-1] + np.arange(paso, max(fin - cortesB[-1], 0.0) + 1e-9, paso))
    return np.vstack([piezas[0]] + [p[1:] for p in piezas[1:]] + [cola])


def guia_gaza(A: PoseCuerdas, B: PoseCuerdas, m: int) -> tuple[list, dict, dict]:
    """La guía de un paso de la gaza (`es_gaza`): la de las dos cuerdas juntas, sus fases y lo que se mide.

    La mano lleva el par de nodos del medio de la gaza (y GAZA_MANO a cada lado, con la forma que tienen en
    B): sale por debajo de los tramos hasta frente a la gruesa, sube, pasa por encima de ella, baja por
    detrás, vuelve por debajo y llega por debajo de los tramos a su lugar en B. Cada hebra, desde su firme
    hasta GAZA_SUELTA antes de su primer cruce por debajo de la gruesa en B, va por su camino de B: la
    cuerda corre por él, desde donde está en A, como entra por los dos firmes. Una hebra llega a GAZA_PASA
    de donde pasa por encima de la gruesa, en la vuelta nueva, cuando la mano pasa sobre ella, y a GAZA_PASA
    de donde pasa por debajo cuando la mano ya pasó por debajo. Entre la mano y cada hebra, la gaza va suelta.
    Mientras pasa por debajo, la gruesa se levanta GAZA_LEVANTA a lo largo de la vuelta nueva, y lo que va
    encima de ella sube con ella. Al final, la gaza suelta va a su lugar y la gruesa baja (GAZA_ACOMODA), y
    se asienta.

    Pasos 3 y 4: antes, con la mano quieta, las vueltas viejas se corren hacia afuera, cada una a su lugar en B
    (`_camino_que_corre`, los cuadros de `medidas["corre"]`, al comienzo de «aire»), y lo guiado llega a
    CORRE_PUNTA de la pista quieta de B; la gruesa se corre con ellas (`gruesa_corrida`) y se levanta
    GAZA_HOLGURA a lo largo de todas, para que se aflojen. Luego la mano da la vuelta nueva junto a los tramos."""
    from .animar import ASENTAR, RESORTE_FIN, _cuadro_largo, _largos_de, _suave5
    from .fisica.atar import FPS, RESORTE
    h, cortes = B.h, B.cortes
    g = 1 - m
    a, b = int(cortes[m]), int(cortes[m + 1])
    ga, gb = int(cortes[g]), int(cortes[g + 1])
    n = b - a
    medio = n // 2 - 1                     # el par del medio: medio y medio + 1
    XA, XB = A.X, B.X
    CA, CB = XA[a:b], XB[a:b]
    HA, HB = XA[ga:gb], XB[ga:gb]
    # La gruesa, por su y: su eje en B.
    orden = np.argsort(HB[:, 1])
    hy, hx, hz = HB[orden, 1], HB[orden, 0], HB[orden, 2]
    radios = 0.5 * (B.grosores[m] + B.grosores[g])
    cA = 0.5 * (CA[medio] + CA[medio + 1])
    cB = 0.5 * (CB[medio] + CB[medio + 1])
    x0, z_eje = float(np.interp(0.0, hy, hx)), float(np.interp(0.0, hy, hz))
    alto = z_eje + 0.5 * B.grosores[g]
    mesa = float(min(cA[2], cB[2]))
    puntos = [cA]
    if cA[0] < x0 - GAZA_FRENTE - 0.5:
        puntos.append([x0 - GAZA_FRENTE, 0.0, mesa])
    puntos += [[x0 - GAZA_FRENTE, 0.0, alto + 1.0], [x0 - 0.5, 0.0, alto + GAZA_ALTO],
               [x0 + 1.2, 0.0, alto + GAZA_ALTO], [x0 + GAZA_DETRAS, 0.0, alto + 0.6],
               [x0 + GAZA_DETRAS, 0.0, mesa + 0.1], [x0 + 1.4, 0.0, mesa], [x0 - GAZA_FRENTE, 0.0, mesa], cB]
    Q, lq, hitos = _camino_mano(puntos)
    s_arriba = float(lq[hitos[-6]])        # la mano pasa sobre la gruesa
    s_detras = float(lq[hitos[-4]])        # la mano ya bajó detrás de ella
    s_paso = float(lq[hitos[-2]])          # la mano ya pasó por debajo
    S = float(lq[-1])
    # Las vueltas que ya están (pasos 3 y 4), por hebra.
    viejas = len([c for c, e in _cruces_de_hebra(A, m, medio, True) if not e])
    # Las hebras: desde el medio hacia cada firme.
    hebras = []
    for arriba in (True, False):
        idx = np.arange(medio, -1, -1) if arriba else np.arange(medio + 1, n)
        u = (np.arange(len(idx))) * h
        cruces = _cruces_de_hebra(B, m, medio, arriba)
        debajo = [c for c, e in cruces if not e]
        if not debajo:
            raise TrazadoError(f"Paso {B.n}: la gaza de la {B.nombres[m]} no pasa por debajo de la {B.nombres[g]}")
        u_un = debajo[0]
        u_ov = next((c for c, e in cruces if e and c > u_un), u_un + GAZA_PASA)
        suelta = u_un - GAZA_SUELTA
        hb = dict(idx=idx, u=u, pista=_pista(CB[idx], h), suelta=suelta, u_un=u_un, u_ov=u_ov)
        hb["crB"] = cruces
        if viejas:
            crA = _cruces_de_hebra(A, m, medio, arriba)
            hb["crA"] = crA
            if len(cruces) != len(crA) + 2:
                raise TrazadoError(f"Paso {B.n}: la {B.nombres[m]} no tiene en B una vuelta más que en A")
            junta = u_ov + CORRE_JUNTA
            YA = CA[idx]
            hb.update(junta=junta, pistaA=_pista(YA, h),
                      cortesA=_cortes_hebra(crA, 0.0, _hasta_el_tramo(YA, h, crA[-1][0] + CORRE_DESPUES)),
                      cortesB=_cortes_hebra(cruces[2:], junta,
                                            _hasta_el_tramo(CB[idx], h, cruces[-1][0] + CORRE_DESPUES)))
        else:
            hb["s0"] = suelta + float(A.cuerdas[m].o - B.cuerdas[m].o)
        hb["y_lejos"] = max(abs(float(CB[idx[min(int(round(c / h)), len(idx) - 1)], 1])) for c, _ in cruces)
        hebras.append(hb)
    y_vuelta = max(abs(float(CB[hb["idx"][int(round(hb["u_un"] / h))], 1])) for hb in hebras)
    # Hasta dónde se levanta la gruesa con la holgura: también donde están las vueltas viejas (pasos 3 y 4), que
    # se aflojan mientras la cuerda corre por ellas y mientras se corren.
    y_lejos = max([y_vuelta] + [hb["y_lejos"] for hb in hebras])
    lev = GAZA_LEVANTA
    mesa_c = 0.5 * B.grosores[m]
    oA = np.argsort(HA[:, 1])
    corre_y = [0.0, 0.0]
    if viejas:
        # Lo que se corren hacia afuera, en y, las vueltas viejas de cada hebra (9,1 d en la ficha).
        corre_y = [float(np.mean([abs(CB[hb["idx"][int(round(cb / h))], 1]) - abs(CA[hb["idx"][int(round(ca / h))], 1])
                                  for (ca, _), (cb, _) in zip(hb["crA"], hb["crB"][2:])])) for hb in hebras]

    def gruesa_corrida(tau):
        """La gruesa mientras se corren las vueltas viejas (pasos 3 y 4): lo que sube sobre ellas se corre con ellas,
        `corre_y`·tau hacia afuera a cada lado del medio, y lo de en medio queda derecho; por su largo desde el nodo
        del medio, para que no se estire. Si la gruesa se quedaba como en A, la vuelta vieja pasaba en su lugar nuevo
        por debajo de ella sin que se levantara, metida 1 d en ella (21 dic)."""
        y = HA[:, 1]
        dy = np.where(y >= 0, corre_y[0], corre_y[1]) * tau
        ys = np.sign(y) * np.maximum(np.abs(y) - dy, 0.0)
        X = np.column_stack([np.interp(ys, HA[oA, 1], HA[oA, 0]), y, np.interp(ys, HA[oA, 1], HA[oA, 2])])
        i0 = int(np.argmin(np.abs(y)))
        lA = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(HA, axis=0), axis=1))])
        lX = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        s = lA - lA[i0] + lX[i0]
        return np.column_stack([np.interp(s, lX, X[:, j]) for j in range(3)])
    HM = gruesa_corrida(1.0) if viejas else HA
    mano = np.r_[np.arange(medio - GAZA_MANO, medio + 1), np.arange(medio + 1, medio + 2 + GAZA_MANO)]
    forma_A, forma_B = CA[mano] - cA, CB[mano] - cB

    def curva_t(f, F):
        return float(_suave5(f / max(F, 1)))
    nb = max(1, int(round(GAZA_ARRANCA * FPS)))
    nC = max(1, int(round(GAZA_ACOMODA * FPS)))
    nA = max(1, int(round(ASENTAR * FPS)))
    nS = max(1, int(round(GAZA_SUELTA_T * FPS)))
    qa, qb = A.cuerdas[m], B.cuerdas[m]
    ra, rb = A.cuerdas[g], B.cuerdas[g]

    def levanta(y, w, wh=0.0):
        """Lo que se levanta la gruesa en y: GAZA_LEVANTA (con w) a lo largo de la vuelta nueva, por donde pasa la
        mano, y GAZA_HOLGURA (con wh) también a lo largo de las viejas."""
        return np.maximum(lev * w * _suave5((y_vuelta + 1.5 + GAZA_BORDE - np.abs(y)) / GAZA_BORDE),
                          GAZA_HOLGURA * wh * _suave5((y_lejos + 1.5 + GAZA_BORDE - np.abs(y)) / GAZA_BORDE))

    def repartir(v, r):
        """v (por nodo, una o varias columnas) con su máximo y su promedio en r nodos a cada lado."""
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        return uniform_filter1d(maximum_filter1d(v, 2 * r + 1, axis=0, mode="nearest"), 2 * r + 1, axis=0,
                                mode="nearest")

    def sobre_la_gruesa(P, w, wh, mano=None, eje=None):
        """Lo guiado de una hebra (P, desde lo suelto hacia el firme) con lo que va sobre la gruesa subido sobre
        ella levantada (`levanta`, con w), lo justo para no entrar, y lo que la abraza apartado GAZA_HOLGURA (con
        wh), hacia afuera de su eje; repartido en 1 d a lo largo y vuelto a repartir de a lo que medía, desde lo
        suelto, para que no se estire (lo de más sale por el firme). Con la `mano`, lo que le queda cerca se aparta
        de ella hacia el costado: los tramos se abren para que pase la gaza. Con `eje` (y, x, z por y), la gruesa
        es esa y no la de B."""
        if w <= 0 and wh <= 0 and mano is None:
            return P
        from scipy.ndimage import uniform_filter1d
        ey, ex_, ez_ = (hy, hx, hz) if eje is None else eje
        ex = np.interp(P[:, 1], ey, ex_)
        ez = np.interp(P[:, 1], ey, ez_)
        r = max(1, int(round(0.5 / h)))
        Q = P.copy()
        lv = levanta(P[:, 1], w, wh)
        if lv.any():
            # Con un margen que crece con lo levantado: en la pose B, lo que va sobre la gruesa la toca justo. Solo
            # lo que pasa sobre ella, visto desde arriba: en el paso 2, el tramo que va por la mesa subía también a
            # 9 d de ella, y lo guiado se encogía un 8 % donde volvía a bajar (21 dic).
            wl = max(w, wh * GAZA_HOLGURA / lev)
            tope = ez + lv + np.sqrt(np.clip((radios + 0.05 * wl) ** 2 - (P[:, 0] - ex) ** 2, 0.0, None))
            sobre = (P[:, 2] > ez) * _suave5((radios + 0.4 - np.abs(P[:, 0] - ex)) / 0.8)
            falta = sobre * np.clip(tope - P[:, 2], 0.0, None)
            Q[:, 2] += repartir(falta, r)
        if wh > 0:
            # La holgura: lo que abraza la gruesa (levantada) se aparta de su eje, en x y hacia arriba, nunca hacia
            # la mesa. Mientras la cuerda corre por las vueltas que ya están, apretadas contra la gruesa, el motor
            # paraba la mano del firme (`atar.HOLGURA_MANO`) y el cordino se estiraba un 2,5 % (17 dic).
            # Solo lo que va por encima y a los lados: lo de abajo ya lo afloja la gruesa que sube, y su dirección
            # cambiaría de lado de un nodo al siguiente.
            ezl = ez + lv
            dx, dz = Q[:, 0] - ex, Q[:, 2] - ezl
            rr = np.hypot(dx, dz)
            cuanto = (GAZA_HOLGURA * wh * _suave5((radios + GAZA_HOLGURA - rr) / GAZA_HOLGURA)
                      * _suave5((dz + 0.7 * radios) / (0.5 * radios)))
            mueve = uniform_filter1d((cuanto / np.maximum(rr, 1e-9))[:, None] * np.column_stack([dx, dz]),
                                     2 * r + 1, axis=0, mode="nearest")
            Q[:, 0] += mueve[:, 0]
            Q[:, 2] += mueve[:, 1]
        if mano is not None:
            # La gaza sale de debajo de los tramos y sube entre ellos frente a la gruesa, donde van a 0,65 y 0,9 d
            # del medio: la mano entraba 0,15 d en ellos.
            R = B.grosores[m] + GAZA_ABRE
            d = Q - mano
            falta = np.sqrt(np.clip(R ** 2 - d[:, 0] ** 2 - d[:, 2] ** 2, 0.0, None)) - np.abs(d[:, 1])
            Q[:, 1] += repartir(np.clip(falta, 0.0, None), r) * np.where(d[:, 1] >= 0, 1.0, -1.0)
        if np.allclose(Q, P):
            return P
        # Lo apartado, sin esquinas: lo guiado se encogía donde quedaban.
        Q = P + uniform_filter1d(Q - P, 2 * r + 1, axis=0, mode="nearest")
        Q[:, 2] = np.maximum(Q[:, 2], np.minimum(P[:, 2], mesa_c))
        # Más allá del firme, derecho: subir lo que baja detrás de la gruesa también puede acortarla.
        d = Q[-1] - Q[-2]
        Q = np.vstack([Q, Q[-1] + d * (10.0 / max(float(np.linalg.norm(d)), 1e-12))])
        P = np.vstack([P, Q[-1:]])
        l0 = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])[:-1]
        l1 = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        return np.column_stack([np.interp(l0, l1, Q[:, i]) for i in range(3)])

    def levantada(s):
        """Cuánto se levanta la gruesa (GAZA_LEVANTA) con la mano en s: desde que pasa sobre ella hasta que baja detrás."""
        return float(_suave5((s - s_arriba) / max(s_detras - s_arriba, 1e-9)))

    def horario(hb):
        """Por dónde va lo guiado de la hebra en su pista, con la mano en cada lugar de su camino: la cuerda entra solo
        lo que la mano tira de ella, para que entre la mano y lo guiado le sobre GAZA_SOBRA. Al llegar, lo que le sobra
        en la pose B. No vuelve a salir: donde la mano se acerca, sobra un poco más."""
        ss = np.linspace(0.0, S, HORARIO_MUESTRAS + 1)
        largo, pista = hb["suelta"], hb["pista"]
        vuelta_de = lambda q, eje: math.atan2(q[2] - eje[1], -(q[0] - eje[0]))           # 0, del lado de los tramos

        def sobra(v, s, tH, tP):
            """Lo que sobra con la mano en s y lo guiado en v, y el ángulo de cada uno alrededor de la gruesa."""
            wAB = float(_suave5(s / S))
            w, wh = levantada(s), 1.0 if viejas else min(1.0, s / max(s_arriba, 1e-9))
            G = HM + (HB - HM) * wAB
            o = np.argsort(G[:, 1])
            ejes = (G[o, 1], G[o, 0], G[o, 2])
            Qv = sobre_la_gruesa(pista(v + np.arange(int(3.0 / h)) * h), w, wh, None, ejes)[0]
            Hs = _en_camino(Q, lq, s)
            ym = 0.5 * float(Qv[1] + Hs[1])
            eje = (float(np.interp(ym, ejes[0], ejes[1])),
                   float(np.interp(ym, ejes[0], ejes[2])) + float(levanta(np.array([ym]), w, wh)[0]))
            cerca = lambda t, t0: t0 + (t - t0 + math.pi) % (2 * math.pi) - math.pi
            tH, tP = cerca(vuelta_de(Hs, eje), tH), cerca(vuelta_de(Qv, eje), tP)
            return largo - _lo_mas_corto(Qv, Hs, eje, radios, tH - tP), tH, tP

        # El ángulo de lo guiado, siguiendo su pista hacia el medio: sale del lado de los tramos, pasa por encima de la
        # gruesa y vuelve por debajo.
        vs = np.arange(hb["suelta"], hb["s0"] + 0.5 * PASO_HORARIO, PASO_HORARIO)[::-1]
        z = float(np.interp(0.0, hy, hz))
        tPs = np.unwrap([vuelta_de(q, (float(np.interp(q[1], hy, hx)), z)) for q in pista(vs)])
        fin = sobra(hb["suelta"], S, 1.75 * math.pi, float(tPs[-1]))[0]
        k, tH, out = 0, 0.0, []
        for s in ss:
            meta = GAZA_SOBRA + (fin - GAZA_SOBRA) * float(_suave5((s - s_paso) / max(S - s_paso, 1e-9)))
            x, tH, _ = sobra(vs[k], s, tH, float(tPs[k]))
            while x < meta and k + 1 < len(vs):
                k += 1
                x = sobra(vs[k], s, tH, float(tPs[k]))[0]
            out.append(float(vs[k]))
        out[-1] = hb["suelta"]
        # Sin escalones: el promedio en HORARIO_SUAVE de cada lado, que no lo cambia de sentido.
        r = max(1, int(round(HORARIO_SUAVE * HORARIO_MUESTRAS / S)))
        v = np.pad(np.minimum.accumulate(out), r, mode="edge")
        v = np.convolve(v, np.ones(2 * r + 1) / (2 * r + 1), mode="valid")
        v[0], v[-1] = hb["s0"], hb["suelta"]
        return ss, v

    guia, medidas = [], {"mano": [], "hebras": [], "levanta": [], "gorro": []}
    for hb in hebras:
        hb["sel"] = hb["u"] >= hb["suelta"] - 1e-9
        hb["gor"] = np.flatnonzero(~hb["sel"] & ~np.isin(hb["idx"], mano))

    def gorro_en_linea(C, hb):
        """La gaza suelta de la hebra (entre la mano y lo guiado) en línea recta. El motor no la sigue (su resorte es
        0), pero en la guía, un tramo entre un nodo guiado y uno suelto que quedaba donde estaba en A o en B, lejos,
        atravesaba lo demás (`atraviesa.en_la_guia`; 21 dic, el paso 2 en sus cuadros 162 y 187)."""
        j = hb["gor"]
        if len(j):
            p0, p1 = C[hb["idx"][j[0] - 1]], C[hb["idx"][j[-1] + 1]]
            t = ((j - j[0] + 1) / (len(j) + 1))[:, None]
            C[hb["idx"][j]] = p0 + t * (p1 - p0)

    def cuadro(C, k, Gg, kg, suelto, wAB):
        cuadros = [None, None]
        cuadros[m] = _cuadro_largo(C, h, k, [0, n - 1] + list(mano), suelto=suelto, largos=_largos_de(qa, qb, wAB))
        cuadros[g] = _cuadro_largo(Gg, h, kg, [0], suelto=False, largos=_largos_de(ra, rb, wAB))
        guia.append(_juntar(cuadros, cortes, h))

    # Pasos 3 y 4: las vueltas viejas se corren hacia afuera, con la mano quieta.
    C0, G0 = CA, HA
    nP = 0
    if viejas:
        def puntas(hb):
            """A cada tau, a qué distancia de su comienzo empieza lo guiado en el camino que corre: donde la gaza, de ahí
            a la mano quieta, queda tirante. Antes se acercaba a la mano hasta 2 d, y le sobraba casi la mitad."""
            taus = np.linspace(0.0, 1.0, CORRE_MUESTRAS + 1)
            lejos = lambda q: np.linalg.norm(q - cA, axis=1)
            d0 = float(lejos(hb["pistaA"](np.array([hb["suelta"]])))[0])
            d1 = min(hb["suelta"] - GAZA_SOBRA, d0 + 2.0)
            out = [hb["suelta"]]
            for tau in taus[1:]:
                Y = _de_a(_camino_que_corre(hb["pistaA"], hb["pista"], hb["cortesA"], hb["cortesB"], tau, cA, out[-1],
                                            hb["u"][-1]), h)[0]
                d = lejos(Y[: int(3 * hb["suelta"] / h)])
                pasa = np.flatnonzero(d >= d0 + (d1 - d0) * tau)
                out.append(float(pasa[0]) * h if len(pasa) else float(np.argmax(d)) * h)
            return taus, np.convolve(np.pad(out, 2, mode="edge"), np.ones(5) / 5, mode="valid")

        def corre(hb, tau):
            """Lo guiado de la hebra a tau, de lo suelto al firme, y lo que corrió la cuerda (como `hebras`)."""
            punta = float(np.interp(tau, *hb["puntas"]))
            Y, L = _de_a(_camino_que_corre(hb["pistaA"], hb["pista"], hb["cortesA"], hb["cortesB"], tau,
                                           cA, punta, hb["u"][-1]), h)
            L -= hb["u"][-1] - hb["cortesB"][-1]      # hasta el tramo
            u_ = hb["u"][hb["u"] >= hb["suelta"] - 1e-9]
            return _pista(Y, h)(u_ - hb["suelta"] + punta), hb["junta"] + punta - (L - hb["L1"])
        for hb in hebras:
            hb["puntas"] = puntas(hb)
            hb["puntas"][1][0] = hb["suelta"]
            hb["s0"] = hb["junta"] + float(hb["puntas"][1][-1])
            hb["L1"] = 0.0
            hb["L1"] = hb["s0"] - corre(hb, 1.0)[1]
        # Que ningún nodo corra más rápido que GAZA_CORRE, ni la cuerda por el tramo, a cada tau.
        taus = np.linspace(0.0, 1.0, CORRE_MUESTRAS + 1)
        rapido = np.zeros(CORRE_MUESTRAS)
        for hb in hebras:
            Ps, rs = zip(*(corre(hb, t) for t in taus))
            rapido = np.maximum(rapido, np.max(np.linalg.norm(np.diff(np.array(Ps), axis=0), axis=2), axis=1))
            rapido = np.maximum(rapido, np.abs(np.diff(rs)))
        medios = np.concatenate([[rapido[0]], np.maximum(rapido[1:], rapido[:-1]), [rapido[-1]]])
        taus_ = _al_paso(taus, _lento_antes(medios * CORRE_MUESTRAS / GAZA_CORRE, 2))
        nP = len(taus_)
        for f in range(nP):
            tau = float(taus_[f])
            wh = float(_suave5(f / nS))
            w = 0.0
            C = CA.copy()
            k = np.zeros(n)
            C[mano] = cA + forma_A
            k[mano] = RESORTE
            lleva_de = []
            Gc = gruesa_corrida(tau)
            oc = np.argsort(Gc[:, 1])
            eje = (Gc[oc, 1], Gc[oc, 0], Gc[oc, 2])
            for hb in hebras:
                P, corrio = corre(hb, tau)
                i = hb["idx"][hb["sel"]]
                C[i] = sobre_la_gruesa(P, w, wh, cA, eje)
                k[i] = RESORTE
                gorro_en_linea(C, hb)
                lleva_de.append(corrio)
            Gg = Gc.copy()
            Gg[:, 2] += levanta(Gg[:, 1], w, wh)
            cuadro(C, k, Gg, np.full(gb - ga, RESORTE), True, 0.0)
            medidas["mano"].append(cA.copy())
            medidas["hebras"].append(lleva_de)
            medidas["levanta"].append(w)
            medidas["gorro"].append([])
            C0, G0 = C, Gg
    # La mano da la vuelta nueva.
    for hb in hebras:
        hb["horario"] = horario(hb)
    sH_ = _ritmo(S, [hb["horario"] for hb in hebras], FPS)
    nF = len(sH_) - 1
    for f in range(nF + nC + nA):
        sH = float(sH_[min(f, nF)])
        # La gruesa se levanta desde que la mano pasa sobre ella hasta que baja detrás, y vuelve a la mesa
        # mientras la gaza se acomoda.
        if f <= nF:
            w = levantada(sH)
        else:
            w = 1.0 - float(_suave5((f - nF) / nC))
        # La holgura: de 0 a 1 al arrancar (GAZA_SUELTA_T; en los pasos 3 y 4, mientras se corren las vueltas
        # viejas) y de vuelta a 0 mientras la gaza se acomoda.
        if f > nF:
            wh = w
        else:
            wh = 1.0 if viejas else float(_suave5(f / nS))
        # Con la holgura, la gruesa también se levanta GAZA_HOLGURA desde el comienzo (`levanta`): así se aflojan
        # también las vueltas que pasan por debajo de ella.
        wAB = curva_t(min(f, nF), nF)
        C = CB.copy()
        k = np.zeros(n)
        # La mano.
        Hm = _en_camino(Q, lq, sH) if f <= nF else cB
        C[mano] = Hm + forma_A + (forma_B - forma_A) * wAB
        k[mano] = RESORTE
        # La gruesa: de A (o de donde quedó al correrse las vueltas viejas) a B; lo guiado sube sobre ella y se
        # aparta de ella, la de este cuadro.
        Gb = HM + (HB - HM) * wAB
        ob = np.argsort(Gb[:, 1])
        eje = (Gb[ob, 1], Gb[ob, 0], Gb[ob, 2])
        # Las hebras, por su camino.
        lleva_de = []
        for hb in hebras:
            sL = float(np.interp(sH, *hb["horario"])) if f <= nF else hb["suelta"]
            sel = hb["sel"]
            i = hb["idx"][sel]
            v = hb["u"][sel] + (sL - hb["suelta"])
            C[i] = sobre_la_gruesa(hb["pista"](v), w, wh, Hm if f <= nF else None, eje)
            k[i] = RESORTE
            if f <= nF:
                gorro_en_linea(C, hb)
                hb["linea"] = C[hb["idx"][hb["gor"]]].copy()
            else:
                # Mientras se acomoda, de la línea a su lugar en B, con su resorte.
                j = hb["idx"][hb["gor"]]
                C[j] = hb["linea"] + (C[j] - hb["linea"]) * float(_suave5((f - nF) / nC))
            lleva_de.append(float(sL))
        if f > nF:
            # La gaza suelta va a su lugar: su resorte sube de 0 al de la guía.
            k[k == 0] = RESORTE * float(_suave5((f - nF) / nC))
        if f >= nF + nC:
            k[:] = RESORTE + (RESORTE_FIN - RESORTE) * ((f - nF - nC + 1) / nA) ** 2
        # La gruesa, levantada.
        Gg = Gb.copy()
        Gg[:, 2] += levanta(Gg[:, 1], w, wh)
        kg = np.full(gb - ga, RESORTE if f < nF + nC else float(k.max()))
        # Al arrancar, de la pose A (o de donde quedaron las vueltas viejas) a su camino.
        if f < nb:
            s = float(_suave5((f + 1) / nb))
            C = C0 + (C - C0) * s
            Gg = G0 + (Gg - G0) * s
        cuadro(C, k, Gg, kg, f < nF + nC, wAB)
        medidas["mano"].append(Hm.copy())
        medidas["hebras"].append(lleva_de)
        medidas["levanta"].append(w)
        medidas["gorro"].append([])
    paso = nP + min(nF, int(np.searchsorted(sH_, s_paso)))
    fases = {"aire": (0, paso), "enhebrar": (paso + 1, nP + nF), "acomodar": (nP + nF + 1, nP + nF + nC - 1),
             "asentar": (nP + nF + nC, nP + nF + nC + nA - 1)}
    medidas.update(camino=Q, hitos=hitos, y_vuelta=y_vuelta, corre=(0, nP - 1) if nP else None,
                   hebras_datos=[{k_: v for k_, v in hb.items() if not callable(v)} for hb in hebras])
    return guia, fases, medidas


# El rollo parado (Gabriel, 20 dic: «Buscar la causa»): con el giro, en la vuelta de escota y el rizo, la cuerda suelta se
# paraba en un rollo detrás de la mano. La punta solo (`gancho`, los últimos 30 nodos) no lo veía. Colgando de la mano, la
# cuerda suelta no sube más de lo que subió la mano: lo que pasa de eso se paró sola. Atados: sin el giro, la escota y el
# rizo, hasta 1,1 d; el pescador doble con el giro, aprobado, hasta 1,8 d (su U se levanta un poco al acostarse); con el
# giro, la escota 3, 9,2 d, el rizo 3, 4,2 d (los rollos) y el rizo 5, 1,6 d (un aro chico, que esto no ve).
ROLLO_PARADO = 2.0   # d: con más que esto, la cuerda suelta se paró en un rollo, y es una falla (`animar_cuerdas`)
ROLLO_TOCA = 1.2     # d: no cuenta la cuerda que va a esto de la otra (se apoya en ella, en el nudo)


def rollo_parado(X, cortes, m: int, h: float, cuadros, gaza: float | None = None,
                 toca: float = ROLLO_TOCA) -> tuple[float, int]:
    """Lo más que se para la cuerda m, suelta, en los cuadros `cuadros` (los del aire) de X: en cada cuadro, lo que sube
    cada nodo suyo sobre lo más alto que fue lo que lleva la mano (`animar.PUNTA_GUIA` desde la punta) hasta ese cuadro
    y sobre donde estaba él en el primero; sin lo que lleva la mano ni lo que va a `toca` de otra cuerda. En una gaza
    (el prusik) la mano lleva el medio de la cuerda y no la punta, y lo suelto es lo que va de ella a cada hebra: `gaza` d
    a cada lado. Con la punta, que ahí es el otro firme, quieto en la mesa, contaba lo que subía la mano (3,6 d en el paso
    3 sin ningún rollo, 21 dic). Devuelve lo más que sube (d) y en qué cuadro (−1 sin cuadros). Con más de ROLLO_PARADO
    hay un rollo parado."""
    from .animar import PUNTA_GUIA
    cuadros = [f for f in cuadros if 0 <= f < len(X)]
    if not cuadros:
        return 0.0, -1
    a, b = int(cortes[m]), int(cortes[m + 1])
    if gaza is None:
        q = max(1, int(round(PUNTA_GUIA / h)))
        lleva, suelta = np.arange(b - a - q, b - a), np.arange(b - a - q)
    else:
        medio, k = (b - a) // 2 - 1, int(round(gaza / h))
        lleva = np.arange(medio - GAZA_MANO, medio + 2 + GAZA_MANO)
        suelta = np.r_[np.arange(max(0, medio - k), lleva[0]), np.arange(lleva[-1] + 1, min(b - a, medio + 2 + k))]
    otras = [j for j in range(len(cortes) - 1) if j != m]
    z0 = np.asarray(X[cuadros[0]], float)[a:b][suelta, 2]
    mano, mejor = -math.inf, (-math.inf, -1)
    for f in cuadros:
        x = np.asarray(X[f], float)
        R = x[a:b]
        mano = max(mano, float(R[lleva, 2].max()))
        F = R[suelta]
        sube = F[:, 2] - np.maximum(mano, z0)
        if otras:
            O = np.vstack([x[cortes[j]:cortes[j + 1]] for j in otras])
            lejos = np.min(np.linalg.norm(F[:, None, :] - O[None, :, :], axis=2), axis=1) > toca
            sube = sube[lejos]
        if len(sube) and float(sube.max()) > mejor[0]:
            mejor = (float(sube.max()), f)
    return (max(0.0, mejor[0]), mejor[1]) if mejor[1] >= 0 else (0.0, -1)


def animar_cuerdas(A: PoseCuerdas, B: PoseCuerdas, vuelta: bool = False) -> "Animado":
    """El tramo de la pose A a la B de un nudo de varias cuerdas, como `animar.animar_largo`: la
    guía (`guia_cuerdas`), los cuadros del motor con una varilla por cuerda, el acercamiento final
    a la pose exacta y la comprobación de todos los cuadros: nada a menos de dmin (con los grosores
    de las dos), la cantidad de nodos fija, el largo de cada cuerda a ±0,5 % y, al terminar, cada
    cuerda pasando por los cruces del tramo de su ficha como en la pose B. Si al tirar de la cola la
    cuerda se estira más del ±0,5 %, se repite con el final de tirar más lento (TIRAR_LENTO). Si la que
    se mueve queda estirada, se repite con la punta del aire a lo que le alcanza la cuerda (`_que_alcance`);
    si la quieta queda estirada, con la quieta que conserva su largo al levantarse (`_corre`). En las
    medidas, `alcanza` y `corre`: None si no se intentó; si no, si sirvió, los números del intento de antes
    y del reintento (`antes` e `intento`: el largo de cada cuerda, su peor cuadro, las fallas al terminar y la
    distancia a la pose) y, en `corre`, cuánto corrió la punta de la quieta, en d. Con el aire, en `rollo_parado`, lo
    más que se para la cuerda suelta y en qué cuadro (`rollo_parado`). La gaza del prusik (`es_gaza`) va con su propia
    guía (`guia_gaza`) y sin esos reintentos."""
    import time

    from .animar import ACERCAR_FIN, ASENTAR_MAS, FPS, LIMITE_FIN, TIRAR_LENTO, Animado, _tramo_largo_enhebrar
    from .fisica.atar import comprobar, recta, seguir
    t0 = time.time()
    cortes, h, grosores = B.cortes, B.h, list(B.grosores)
    if list(A.cortes) != list(cortes):
        raise ValueError(f"Paso {B.n}: las cuerdas cambian de nodos de un paso al siguiente")
    m = _cuerda_que_mueve(A, B)
    # La gaza del prusik va con su guía (`guia_gaza`), sin los reintentos, que son de una punta.
    gaza = es_gaza(B, m)
    if gaza:
        tr, tira, quieta = None, False, None
        x0 = np.asarray(A.X, float).copy()
    else:
        tr, tira, quieta = _tramo_que_mueve(A, B, m, vuelta)
        x0 = np.vstack([tr.x0 if j == m else A.cuerdas[j].X for j in range(len(B.cuerdas))])
    nominal = np.diff(cortes - np.arange(len(cortes))) * h    # (N_k − 1)·h de cada cuerda

    suelta = []                                               # lo suelto de cada lado de la mano, en una gaza

    def atar(tr, corre=False):
        if gaza:
            guia, fases, med = guia_gaza(A, B, m)
            suelta[:] = [hb["suelta"] for hb in med["hebras_datos"]]
        else:
            guia = guia_cuerdas(A, B, tr, m, sin_sueltos=quieta is not None, corre=corre)
            fases = dict(tr.fases)
        c = seguir(x0, guia, None, cortes=cortes, grosores=grosores)
        for mas_s in ASENTAR_MAS:
            if np.max(np.linalg.norm(c.X[-1] - B.X, axis=1)) <= LIMITE_FIN or "asentar" not in fases:
                break
            # Sigue desde donde quedó el motor (`seguir` con `desde`): lo mismo que atar otra vez la guía
            # alargada, sin repetir lo hecho.
            guia = guia + [guia[-1]] * max(1, int(round(mas_s * FPS)))
            c = seguir(x0, guia, None, cortes=cortes, grosores=grosores, desde=c)
            fases["asentar"] = (fases["asentar"][0], len(guia) - 1)
        return c, fases, guia

    def largos(X):
        return np.array([[float(np.sum(np.linalg.norm(np.diff(y[a:b], axis=0), axis=1)))
                          for a, b in zip(cortes[:-1], cortes[1:])] for y in X]) / nominal

    def estira(c):
        return float(np.max(np.abs(largos(c.X) - 1)))

    def al_terminar(c):
        """Lo que falla al terminar: la distancia a la pose y los cruces de cada cuerda."""
        x = c.X[-1]
        d = float(np.max(np.linalg.norm(x - B.X, axis=1)))
        out = []
        if d > LIMITE_FIN:
            out.append(f"Paso {B.n}: al final las cuerdas quedan a {d:.2f} d de la pose; el máximo es "
                       f"{LIMITE_FIN}.")
        seq_x, seq_b = (_secuencias(y, h, [c_ for c_ in encontrar_cruces(y, h, B.seguido)
                                          if _lado(B, c_.sa)[2] and _lado(B, c_.sb)[2]],
                                    lambda s: _lado(B, s)[0]) for y in (x, B.X))
        for k, nombre in enumerate(B.nombres):
            v, e = "".join(seq_x.get(k, [])), "".join(seq_b.get(k, []))
            if v != e:
                out.append(f"Paso {B.n}: al terminar de atarlo, la {nombre} pasa por los cruces «{v or '-'}» "
                           f"y en la pose, por «{e or '-'}».")
        return out, d

    c, fases, guia = atar(tr)
    usado = {}
    if tira and estira(c) > 0.005:
        tr2 = _tramo_largo_enhebrar(A.cuerdas[m], B.cuerdas[m], quieta, lento=TIRAR_LENTO)
        c2, fases2, guia2 = atar(tr2)
        if estira(c2) < estira(c):
            tr, c, fases, guia, usado = tr2, c2, fases2, guia2, {"lento": TIRAR_LENTO}
    # Con la otra cuerda de anfitrión, si no llega a la pose o termina con un cruce al revés, se repite
    # con lo suelto guiado al tirar desde que va más bajo (`recoger`, como en `animar_largo`), y la otra
    # cuerda lo aparta (`CuerdaQuieta.empujar`): en los pasos 3 del rizo y 2 de la vuelta de escota, la
    # pierna suelta entraba al final por dentro de la otra cuerda. Solo entonces, y solo si mejora.
    # medidas["recoger"]: None si no se intentó; si no, desde qué cuadro y si se quedó con él.
    recogido = None
    if not gaza and quieta is not None and tr.modo == "punta":
        malo, d = al_terminar(c)
        rec = _recoge(tr, c, cortes, m) if malo else None
        if rec is not None:
            tr5 = _tramo_largo_enhebrar(A.cuerdas[m], B.cuerdas[m], quieta, recoger=rec, **usado)
            c5, fases5, guia5 = atar(tr5)
            malo5, d5 = al_terminar(c5)
            sirve = (len(malo5), d5) < (len(malo), d) and estira(c5) <= max(estira(c), 0.005)
            recogido = {"desde": int(rec[0]), "sirvio": bool(sirve)}
            if sirve:
                tr, c, fases, guia = tr5, c5, fases5, guia5

    # Dos reintentos más, como TIRAR_LENTO: solo si una cuerda quedó estirada más del ±0,5 %, y se quedan
    # solo si la estiran menos sin que termine peor. Los pasos que hoy pasan no cambian.
    def estira_de(c, cuerdas):
        return float(np.max(np.abs(largos(c.X)[:, cuerdas] - 1)))

    def mejor(c_nuevo, c_viejo, cuerdas):
        return (estira_de(c_nuevo, cuerdas) < estira_de(c_viejo, cuerdas)
                and len(al_terminar(c_nuevo)[0]) <= len(al_terminar(c_viejo)[0]))

    def numeros(c):
        """Lo que se compara de un intento, para las medidas: el largo de cada cuerda (el menor y el mayor), el
        cuadro donde más se aparta del nominal, las fallas al terminar y la distancia a la pose. Un reintento que
        se descarta no se guarda: en el paso 2 del pescador, `corre` no sirvió y no se sabía por qué."""
        L = largos(c.X)
        malo, d = al_terminar(c)
        return {"largo": [(round(float(L[:, k].min()), 4), round(float(L[:, k].max()), 4)) for k in range(L.shape[1])],
                "peor_cuadro": [int(np.argmax(np.abs(L[:, k] - 1))) for k in range(L.shape[1])],
                "fallas": len(malo), "distancia": round(d, 4)}
    # La que se mueve, con la punta del aire a lo que le alcanza la cuerda (`_que_alcance`): el paso 3 de
    # la vuelta de escota.
    alcanza = None
    if not gaza and estira_de(c, [m]) > 0.005:
        tr6 = _que_alcance(tr, h)
        if tr6 is not None:
            c6, fases6, guia6 = atar(tr6)
            alcanza = {"sirvio": bool(mejor(c6, c, [m])), "antes": numeros(c), "intento": numeros(c6)}
            if alcanza["sirvio"]:
                tr, c, fases, guia = tr6, c6, fases6, guia6
    # La quieta que la guía levanta, con su largo: corre la punta más cercana (`_corre`). Los pasos 2 y 3
    # del pescador.
    corrida = None
    otras = [j for j in range(len(B.cuerdas)) if j != m]
    if not gaza and estira_de(c, otras) > 0.005:
        c7, fases7, guia7 = atar(tr, corre=True)
        cuanto = max(float(np.linalg.norm(g7.G[i] - g.G[i]))
                     for g7, g in zip(guia7, guia) for j in otras for i in (cortes[j], cortes[j + 1] - 1))
        corrida = {"cuanto": round(cuanto, 3), "sirvio": bool(mejor(c7, c, otras)), "antes": numeros(c),
                   "intento": numeros(c7)}
        if corrida["sirvio"]:
            c, fases, guia = c7, fases7, guia7
    medidas = {"cuadros_guia": len(guia), "esperas": c.esperas, "newton": c.newton,
               "segundos_seguir": round(time.time() - t0, 1), "mueve": B.nombres[m], "recoger": recogido,
               "alcanza": alcanza, "corre": corrida}
    fallas, d = al_terminar(c)
    x = c.X[-1]
    medidas["distancia_final"] = round(d, 4)
    n_motor = len(c.X)
    X = list(c.X) + recta(x, B.X, max(1, int(round(ACERCAR_FIN * FPS))))
    fallas += [f"Paso {B.n}: {f}" for f in comprobar(X, None, medio=c.medio, cortes=cortes, grosores=grosores)]
    if any(len(y) != len(B.X) for y in X):
        fallas.append(f"Paso {B.n}: las cuerdas cambian de cantidad de nodos.")
    L = largos(X)
    medidas["largo"] = [(round(float(L[:, k].min()), 4), round(float(L[:, k].max()), 4))
                        for k in range(len(B.cuerdas))]
    for k, nombre in enumerate(B.nombres):
        if L[:, k].min() < 0.995 or L[:, k].max() > 1.005:
            fallas.append(f"Paso {B.n}: el largo de la {nombre} va de {L[:, k].min():.4f} a "
                          f"{L[:, k].max():.4f} del nominal; el máximo es ±0,5 %.")
    fases["acercar"] = (n_motor, len(X) - 1)
    if "aire" in fases:
        # En una gaza, también mientras la mano vuelve hacia los tramos: lo suelto sigue suelto.
        hasta = fases["enhebrar" if gaza else "aire"][1]
        kw = dict(gaza=min(suelta), toca=ROLLO_TOCA * 0.5 * sum(grosores)) if gaza else {}
        sube, f_sube = rollo_parado(X, cortes, m, h, range(fases["aire"][0], hasta + 1), **kw)
        medidas["rollo_parado"] = (round(sube, 2), f_sube)
        if sube > ROLLO_PARADO:
            # Antes solo se anotaba, y el zigzag y los rizos de la gaza del prusik pasaron sin aviso (21 dic). Lo aprobado
            # llega a 1,89 d (la escota 3). En las de una cuerda no se mide todavía.
            fallas.append(f"Paso {B.n}: la cuerda suelta se para {sube:.2f} d sobre la mano en el cuadro {f_sube}; "
                          f"el máximo es {ROLLO_PARADO}.")
    medidas["segundos_motor"] = round(time.time() - t0, 1)
    return Animado(B.n, "gaza" if gaza else tr.modo, X, {}, {}, fases, fallas, medidas)


def animar_cuerdas_paso(spec, A: PoseCuerdas, B: PoseCuerdas) -> "Animado":
    """`animar_cuerdas` de un paso, para `animar.animar` (en un proceso, como `_animar_largo_paso`)."""
    from .animar import VUELTA_NUDOS
    return animar_cuerdas(A, B, vuelta=spec.slug in VUELTA_NUDOS)
