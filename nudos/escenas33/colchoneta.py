"""«En la práctica» del rizo: la colchoneta enrollada junto a la entrada de la tienda (`colchoneta-enrollada`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`):
1. **Los pasos,** encima de la colchoneta: el atado del video, con la mesa de la ficha enrollada alrededor de ella
   (`Rollo.a_mundo`: lo que en la ficha va hacia los lados da la vuelta a la colchoneta, y lo que va hacia el fondo, a lo
   largo de ella). Los dos firmes se encuentran debajo: es una sola cuerda, y el rizo une sus dos puntas.
2. **Apretar** y **empujar,** con el motor (`empujar`): la cuerda da una vuelta cerrada, así que aquí no hay de dónde tirar
   de los firmes. Los tira la colchoneta, como dice la voz («Cuando la colchoneta empuja, las dos U se cierran»): mientras se
   ata va hundida bajo la cuerda, porque la aprieta quien ata, y al soltarla se abre. No se usa el apretado de la ficha: ahí
   los firmes quedan sujetos lejos y el nudo se corre 7 d hacia un lado, lo que una vuelta cerrada no permite.

La colchoneta es de espuma, de 60 cm de largo y unos 15 de grueso (`tasks/t/t22c.md`), acostada en la tierra. En cada cuadro
tiene dos medidas: su radio libre (`libre`), lejos de la cuerda, y el del fondo del surco que le hace la cuerda (`fondo`). En
el motor empuja cada nodo hacia afuera con un resorte (`ESPUMA`) que no tira.

La pieza: la cuerda entera en `X`, de la punta izquierda a la derecha, con los mismos nodos en todos los cuadros; y en
`datos["colchoneta"]`, dónde está, su eje, su largo, el ancho del surco y sus dos medidas en cada cuadro. Su malla es
`lugares.malla_colchoneta`, y la pone el dibujo (`dibujo.la_colchoneta`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "colchoneta-enrollada"
EN = (182.5, -75.0)     # d: el medio de la colchoneta (el foco del rizo en el lugar: lo que miran sus dos tomas)
RUMBO = 40.0            # grados: hacia dónde va, desde +x: así las dos U se ven enteras en las dos tomas
LARGO = 75.0            # d: 60 cm
FIRME = 24.6            # d: el firme de cada punta, del medio del nudo a debajo de la colchoneta; con los dos, la vuelta
ANCHO = 7.0             # d: lo ancho del surco, a cada lado de la cuerda (donde le queda 1/e de lo hondo)
ESPUMA = 8.0            # N/d por nodo: lo que empuja la espuma por cada d que la cuerda la hunde
LIBRE = (8.7, 9.3, 9.8)     # d: su radio libre mientras se ata (la aprieta quien ata), apretada y cuando empuja
SE_ABRE = (1.0, 0.45)   # d: lo que sube el fondo del surco al apretar y al empujar
EN_S = (2.6, 2.4)       # s: lo que tarda cada vez, sin tirones: con uno, el rizo se deforma (su ficha)
QUIETA = (0.6, 1.6)     # s: después de cada una
SOLTAR = 0.3            # s: quieta, antes de que se abra
VISCOSIDAD = 0.02       # N·s/d por nodo: el roce con la espuma; sin él, la vuelta giraría sola alrededor de ella
PUNTA = 8.0             # d: lo que mide cada punta suelta, del nudo hacia afuera
PLANO = 3.0             # d: lo más alto que queda el nudo sobre el fondo del surco: más, y ya no es plano
PUNTAS = 3.5            # d: y lo más que se levantan las puntas sueltas
GIRA = 10.0             # grados: lo más que se corre el nudo alrededor de la colchoneta
ALTO = 40.0             # d: dónde va su eje en el motor, lejos de la mesa; después baja a la tierra
Z = np.array([0.0, 0.0, 1.0])


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def cara(y, libre: float, fondo: float) -> np.ndarray:
    """El radio de la colchoneta a `y` d de la cuerda, a lo largo de ella."""
    return libre - (libre - fondo) * np.exp(-(np.asarray(y, float) / ANCHO) ** 2)


@dataclass(frozen=True)
class Rollo:
    """La colchoneta, con su eje a `alto`, y cómo se enrolla en ella la mesa de la ficha."""
    en: tuple = EN
    rumbo: float = RUMBO
    alto: float = ALTO

    @property
    def ejes(self) -> tuple[np.ndarray, np.ndarray]:
        """Hacia dónde van la x de la ficha (de través, arriba) y la y (a lo largo)."""
        a = math.radians(self.rumbo)
        w = np.array([math.cos(a), math.sin(a), 0.0])
        return np.cross(w, Z), w

    @property
    def medio(self) -> np.ndarray:
        return np.array([*self.en, self.alto])

    def a_mundo(self, X, libre: float, fondo: float) -> np.ndarray:
        """Los puntos X de la ficha (sobre la mesa) en la colchoneta: la mesa es su cara. Lo que mide la cuerda acostada
        (con su eje a 0,5 de la mesa) no cambia."""
        X = np.asarray(X, float)
        u, w = self.ejes
        r0 = cara(X[:, 1], libre, fondo)
        a = X[:, 0] / (r0 + 0.5)
        r = r0 + X[:, 2]
        return self.medio + (r * np.sin(a))[:, None] * u + (r * np.cos(a))[:, None] * Z + X[:, 1, None] * w

    def a_ficha(self, W, libre: float, fondo: float) -> np.ndarray:
        """Lo contrario de `a_mundo`, con el ángulo contado a lo largo de la cuerda desde el nudo, arriba."""
        u, w = self.ejes
        d = np.asarray(W, float) - self.medio
        y = d @ w
        r0 = cara(y, libre, fondo)
        a = np.arctan2(d @ u, d @ Z)
        return np.column_stack([a * (r0 + 0.5), y, np.hypot(d @ u, d @ Z) - r0])


def desde(X, cortes, firme: float = FIRME) -> tuple[int, int]:
    """El primer nodo de cada cuerda de la ficha (de su firme a su punta) a menos de `firme` del medio del nudo."""
    return tuple(int(np.argmax(np.abs(np.asarray(X, float)[a:b, 0]) < firme)) for a, b in zip(cortes[:-1], cortes[1:]))


def vuelta(X, cortes, i: tuple) -> np.ndarray:
    """Las dos cuerdas de la ficha (`cortes`) como una sola, de la punta izquierda a la derecha, cada una desde su nodo `i`
    (`desde`): los firmes se encuentran ahí, debajo de la colchoneta."""
    X = np.asarray(X, float)
    return np.vstack([X[cortes[0] + i[0]:cortes[1]][::-1], X[cortes[1] + i[1]:cortes[2]]])


def al_cerrar(X, cortes, i: tuple) -> float:
    """El fondo del surco mientras se ata: con el que los dos firmes se encuentran debajo, a un nodo de distancia."""
    V, n = vuelta(X, cortes, i), cortes[1] - cortes[0] - i[0]
    a, b = V[n - 1], V[n]
    h = float(np.linalg.norm(V[n] - V[n + 1]))
    return (abs(a[0]) + abs(b[0]) + h) / (2 * math.pi) - 0.5


def _sistema():
    """El `Sistema` del motor con la colchoneta que empuja; se arma aquí para no importar el motor al cargar."""
    import scipy.sparse as sp

    from ..fisica.integrador import Sistema

    class ConColchoneta(Sistema):
        def __init__(self, varillas, malla, rollo: Rollo, libre: float, fondo: float, **kw):
            super().__init__(varillas, malla, **kw)
            self.colchoneta = (rollo, libre, fondo)

        def elastica(self, x, orden: int = 2, proyectar: bool = False):
            r = super().elastica(x, orden, proyectar)
            E, g, H = espuma(np.asarray(x, float).reshape(-1, 3), *self.colchoneta, orden, proyectar)
            if orden == 0:
                return r + E
            if orden == 1:
                return r[0] + E, r[1] + g.ravel(), None
            n = len(H)
            f, c = np.divmod(np.arange(9), 3)
            i = 3 * np.repeat(np.arange(n), 9)
            Hs = sp.csr_matrix((H.reshape(n, 9).ravel(), (i + np.tile(f, n), i + np.tile(c, n))), shape=r[2].shape)
            return r[0] + E, r[1] + g.ravel(), r[2] + Hs

    return ConColchoneta


def espuma(X, rollo: Rollo, libre: float, fondo: float, orden: int = 2, proyectar: bool = False):
    """La energía de la espuma que la cuerda X hunde, su gradiente (N, 3) y su hessiano (N, 3, 3): cada nodo que entra en la
    `cara` de la colchoneta recibe `ESPUMA` por cada d que entra, hacia afuera."""
    _, w = rollo.ejes
    d = X - rollo.medio
    y = d @ w
    rad = d - y[:, None] * w
    r = np.linalg.norm(rad, axis=1)
    n = rad / np.maximum(r, 1e-9)[:, None]
    hondo = (libre - fondo) * np.exp(-(y / ANCHO) ** 2)
    entra = np.maximum(libre - hondo + 0.5 - r, 0.0)
    E = 0.5 * ESPUMA * float(entra @ entra)
    if orden == 0:
        return E, None, None
    G = (hondo * 2 * y / ANCHO ** 2)[:, None] * w - n                # la pendiente de la cara a lo largo, y hacia adentro
    g = ESPUMA * entra[:, None] * G
    if orden == 1:
        return E, g, None
    H = ESPUMA * (entra > 0)[:, None, None] * G[:, :, None] * G[:, None, :]
    if not proyectar:
        dds = hondo * (2 / ANCHO ** 2 - 4 * y ** 2 / ANCHO ** 4)
        ww = np.outer(w, w)
        giro = np.eye(3) - ww - n[:, :, None] * n[:, None, :]
        H = H + (ESPUMA * entra)[:, None, None] * (dds[:, None, None] * ww - giro / np.maximum(r, 1e-9)[:, None, None])
    return E, g, H


@dataclass
class Empujada:
    """Lo que da `empujar`: la cuerda y las dos medidas de la colchoneta (libre, fondo) en cada cuadro, las fallas y las
    medidas."""
    X: list
    colchoneta: list
    fallas: list
    medidas: dict


def _va(fondo0: float, por_cuadro: int) -> tuple[np.ndarray, list]:
    """Las dos medidas de la colchoneta (libre, fondo) en cada subpaso, y el cuadro en que empieza y termina cada vez que se
    abre: sale quieta, y cada vez se abre con una curva que arranca y frena suave."""
    lleva = [np.tile([LIBRE[0], fondo0], (_q(SOLTAR) * por_cuadro, 1))]
    veces, desde = [], 0
    for libre, sube, dura, espera in zip(LIBRE[1:], SE_ABRE, EN_S, QUIETA):
        a = lleva[-1][-1]
        b = np.array([libre, a[1] + sube])
        n = _q(dura) * por_cuadro
        u = np.arange(1, n + 1) / n
        s = u ** 3 * (u * (6 * u - 15) + 10)
        lleva += [a + s[:, None] * (b - a), np.tile(b, (_q(espera) * por_cuadro, 1))]
        hasta = sum(map(len, lleva)) // por_cuadro
        veces.append((desde, hasta))
        desde = hasta
    return np.vstack(lleva), veces


def empujar(W0, rollo: Rollo, fondo0: float, aviso=None) -> Empujada:
    """La cuerda W0 atada alrededor de la colchoneta, que se abre dos veces (`_va`). La fuerza no se le da: sale de lo que la
    espuma quisiera abrirse y la cuerda no la deja."""
    from ..fisica.asentar import material_de
    from ..fisica.atar import ENDEREZAR, FPS, RAYLEIGH, SUBPASOS, Cuadros, _mesa_y_anfitrion, _subpaso, comprobar
    from ..fisica.contacto import rigidez_barrera
    from ..fisica.usar import TOL_USO
    from ..fisica.varilla import Varilla
    Sistema = _sistema()
    material = material_de(1.0)
    x = np.array(W0, float)
    v = np.zeros_like(x)
    l0 = np.linalg.norm(np.diff(x, axis=0), axis=1)
    malla = _mesa_y_anfitrion(x, None)
    kappa = rigidez_barrera(max(1.0, 60.0 * float(l0.mean())))
    # La cuerda olvida la forma que tenía, como en el atado, menos en las puntas: quien ata las deja dobladas sobre la
    # colchoneta. Si la olvidaran también, se enderezarían, y la de la derecha quedaba 5 d en el aire.
    memoria = Varilla.curvatura_de(x)
    s = np.r_[0.0, np.cumsum(l0)]
    suelta = np.minimum(s, s[-1] - s)[1:-1]
    queda = 1.0 - P.suave(suelta / PUNTA - 0.5)
    guardada = memoria.copy()
    decae = math.exp(-1.0 / (FPS * ENDEREZAR))
    lleva, veces = _va(fondo0, SUBPASOS)
    out, tiene = Cuadros(X=[x.copy()]), [lleva[0].tolist()]
    antes = lleva[0]
    for i in range(1, len(lleva) // SUBPASOS):
        memoria = memoria * decae
        var = Varilla(l0, material, curvatura=memoria + queda[:, None] * (guardada - memoria))

        def armar(m, var=var):
            return Sistema([var], malla, rollo, float(m[0]), float(m[1]), kappa=kappa, roce=True, tol_fuerza=TOL_USO)

        for j in range(SUBPASOS):
            ahora = lleva[i * SUBPASOS + j]
            x, v = _subpaso(armar, antes, ahora, malla, x, x.copy(), v, 1.0 / (FPS * SUBPASOS), out, i,
                            ultimo=j == SUBPASOS - 1, visc=VISCOSIDAD, rayleigh=RAYLEIGH)
            antes = ahora
        out.X.append(x.copy())
        tiene.append(ahora.tolist())
        if aviso and i % 15 == 0:
            aviso(i, out.X, tiene)
    fallas = comprobar(out.X, None, medio=out.medio)
    L = np.array([P.largo(y) for y in out.X]) / float(l0.sum())
    if L.min() < 0.995 or L.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {L.min():.4f} a {L.max():.4f} del de partida; el máximo es ±0,5 %")
    veces = [(a, min(b, len(out.X) - 1)) for a, b in veces]
    medidas = {"cuadros": len(out.X), "segundos": round((len(out.X) - 1) / FPS, 2), "newton": out.newton,
               "largo": [round(float(L.min()), 4), round(float(L.max()), 4)], "veces": veces,
               "tension": [round(tension(out.X[b], l0, material), 1) for _, b in veces]}
    return Empujada(out.X, tiene, fallas, medidas)


def tension(X, l0, material) -> float:
    """Lo que tira la cuerda debajo de la colchoneta, donde la vuelta se cierra (N): lo que está estirada."""
    s = np.cumsum(l0)
    m = np.abs(s - s[-1] / 2) < 8.0
    return float(material.EA * np.mean(np.linalg.norm(np.diff(X, axis=0), axis=1)[m] / l0[m] - 1.0))


def surco(X, rollo: Rollo) -> float:
    """El radio del fondo del surco que se ve: la cara de abajo de la cuerda, donde los firmes van solos, del otro lado del
    nudo. La espuma del motor queda un poco más afuera: cede lo que la cuerda la aprieta."""
    u, _ = rollo.ejes
    d = np.asarray(X, float) - rollo.medio
    abajo = d @ Z < -np.abs(d @ u)
    return float(np.mean(np.hypot(d @ u, d @ Z)[abajo])) - 0.5


def cuerda_de(X) -> list:
    """Los `cortes` de los cuadros del atado, que traen las dos cuerdas de la ficha una detrás de otra: entre la punta de la
    primera y el firme de la segunda hay un salto."""
    d = np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1)
    k = int(np.argmax(d))
    if d[k] < 10 * np.median(d):
        raise ValueError("el atado del rizo no trae dos cuerdas")
    return [0, k + 1, len(X)]


def armar(Xs: list, fases: dict, fallas: list, motor=empujar, aviso=print) -> Escena33:
    """La escena con los cuadros de los pasos `Xs` (en la ficha, con las dos cuerdas), sus fases y sus fallas."""
    rollo, cortes = Rollo(), cuerda_de(Xs[0])
    i = desde(Xs[-1], cortes)
    fondo0 = al_cerrar(Xs[-1], cortes, i)
    X = [rollo.a_mundo(vuelta(Q, cortes, i), LIBRE[0], fondo0) for Q in Xs]
    n_atado = len(X)
    h = P.largo(X[-1]) / (len(X[-1]) - 1)
    junta = max(float(np.linalg.norm(Y[k] - Y[k - 1])) for Y in X for k in [cortes[1] - cortes[0] - i[0]])
    fallas = list(fallas)
    if junta > 1.5 * h:
        fallas.append(f"los dos firmes no se encuentran debajo de la colchoneta: quedan a {junta:.2f} d")
    em = motor(X[-1], rollo, fondo0)
    fallas += [f"empujar: {f}" for f in em.fallas]
    X += [np.asarray(x, float) for x in em.X[1:]]
    libre = np.r_[np.full(n_atado, LIBRE[0]), [c[0] for c in em.colchoneta[1:]]]
    fases = dict(fases)
    for nombre, (a, b) in zip(("apretar", "empujar"), em.medidas["veces"]):
        fases[nombre] = (n_atado - 1 + a, n_atado - 1 + b)
    F = len(X)

    # El nudo sigue plano, no se corre alrededor de la colchoneta y conserva su lugar.
    u, w = rollo.ejes
    fondo = np.array([surco(x, rollo) for x in X])
    arriba, puntas, gira = [], [], []
    n, p = len(X[0]), int(round(PUNTA / h))
    for x, f in zip(X[n_atado - 1:], fondo[n_atado - 1:]):
        d = x - rollo.medio
        alto = np.hypot(d @ u, d @ Z) - f
        arriba.append(float(alto[p:n - p].max()))
        puntas.append(float(max(alto[:p].max(), alto[n - p:].max())))
        k = n // 2                                          # donde los firmes se encuentran, debajo del nudo
        q = x[k] - rollo.medio
        gira.append(math.degrees(math.atan2(-(q @ u), -(q @ Z))))
    if max(arriba) > PLANO:
        fallas.append(f"el nudo se levanta {max(arriba):.1f} d de la colchoneta: ya no queda plano")
    if max(puntas) > PUNTAS:
        fallas.append(f"una punta suelta se levanta {max(puntas):.1f} d de la colchoneta")
    corre = max(abs(g - gira[0]) for g in gira)
    if corre > GIRA:
        fallas.append(f"el nudo se corre {corre:.0f}° alrededor de la colchoneta")

    # Baja a la tierra: la colchoneta descansa en ella y sube lo que se hincha.
    X = [x + (r - rollo.alto) * Z for x, r in zip(X, libre)]
    bajo = min(float(x[:, 2].min()) for x in X)
    if bajo < P.SUELO - 0.05:
        fallas.append(f"la cuerda entra {P.SUELO - bajo:.2f} d en la tierra")
    con_quiebre, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado, "empujar": em.medidas,
               "nudo_alto": [round(arriba[0], 2), round(arriba[-1], 2)],
               "puntas_alto": [round(puntas[0], 2), round(max(puntas), 2)], "gira": round(corre, 1), "bajo": round(bajo, 2),
               "surco": [round(float(f), 2) for f in (fondo[0], fondo[-1])],
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    datos = {"colchoneta": {"en": list(rollo.en), "eje": w.tolist(), "largo": LARGO, "ancho": ANCHO,
                            "libre": np.round(libre, 4).tolist(), "fondo": np.round(fondo, 4).tolist()}}
    return Escena33(X, fases, fallas + con_quiebre, medidas, datos=datos)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del rizo con los tramos del atado del video (`video.atar`), sin su apretado."""
    pasos = len(spec.pasos)
    Xs, fases, fallas = P.seguidos([t for t in tramos if t.n <= pasos], pasos, float(modelo.pasos[-1].h))
    return armar(Xs, fases, fallas, aviso=aviso)
