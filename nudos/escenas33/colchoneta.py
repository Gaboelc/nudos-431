"""«En la práctica» del rizo: la colchoneta enrollada junto a la entrada de la tienda (`colchoneta-enrollada`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`):
1. **Los pasos,** encima de la colchoneta: el atado del video, con la mesa de la ficha enrollada alrededor de ella
   (`Rollo.a_mundo`: lo que en la ficha va hacia los lados da la vuelta a la colchoneta, y lo que va hacia el fondo, a lo
   largo de ella). Los dos firmes se encuentran debajo: es una sola cuerda, y el rizo une sus dos puntas.
2. **Apretar** y **empujar,** con el motor (`empujar`): la cuerda da una vuelta cerrada, así que aquí no hay de dónde tirar
   de los firmes. Los tira la colchoneta, como dice la voz («Cuando la colchoneta empuja, las dos U se cierran»): mientras se
   ata va hundida bajo la cuerda, porque la aprieta quien ata, y al soltarla se abre. No se usa el apretado de la ficha: ahí
   los firmes quedan sujetos lejos y el nudo se corre 7 d hacia un lado, lo que una vuelta cerrada no permite.

La colchoneta es de espuma, de 60 cm de largo y 15 de grueso (`tasks/t/t22c.md`). En el motor empuja cada nodo de la cuerda
hacia afuera con un resorte (`ESPUMA`) que no tira: `_ConColchoneta`.

La pieza: la cuerda entera en `X`, de la punta izquierda a la derecha, con los mismos nodos en todos los cuadros; y en
`datos["colchoneta"]`, su medio, su eje, su largo, su radio y lo que la cuerda la hunde en cada cuadro (`hunde`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "colchoneta-enrollada"
EN = (182.5, -75.0)     # d: el medio de la colchoneta (el foco del rizo en el lugar: lo que miran sus dos tomas)
RUMBO = 28.0            # grados: hacia dónde va, desde +x. Así la toma ve una punta, con su espiral, del lado del sol
LARGO, RADIO = 75.0, 9.375      # d: 60 cm por 15 cm
FIRME = 24.6            # d: el firme de cada punta, del medio del nudo a debajo de la colchoneta; con los dos, la vuelta
ANCHO = 7.0             # d: a lo largo de la colchoneta, hasta dónde se hunde bajo la cuerda
ESPUMA = 2.0            # N/d por nodo: lo que empuja la espuma por cada d que la cuerda la hunde
AL_APRETAR = 1.35       # d: lo que se abre la colchoneta al soltarla
AL_EMPUJAR = 0.9        # d: y lo que se abre después, cuando empuja para desenrollarse
ABRE = (1.6, 2.0)       # s: lo que tarda cada vez, sin tirones
QUIETA = (0.6, 2.0)     # s: después de cada una
VISCOSIDAD = 0.02       # N·s/d por nodo: el roce con la espuma; sin él, la vuelta giraría sola alrededor de ella
SOLTAR = 0.3            # s: quieta, antes de que se abra
SIGUE_PLANO = 3.4       # d: lo más alto que queda el eje de la cuerda sobre la colchoneta, si el nudo no se volcó
Z = np.array([0.0, 0.0, 1.0])


def _q(s: float) -> int:
    return int(round(s * P.FPS))


@dataclass(frozen=True)
class Rollo:
    """La colchoneta acostada en la tierra y cómo se enrolla en ella la mesa de la ficha. `hunde`: lo que la cuerda la
    hunde donde va, que se pierde en `ANCHO` d a los lados."""
    en: tuple = EN
    rumbo: float = RUMBO
    radio: float = RADIO
    largo: float = LARGO

    @property
    def ejes(self) -> tuple[np.ndarray, np.ndarray]:
        """Hacia dónde van la x de la ficha (de través, arriba) y la y (a lo largo)."""
        a = math.radians(self.rumbo)
        w = np.array([math.cos(a), math.sin(a), 0.0])
        return np.cross(w, Z), w

    @property
    def medio(self) -> np.ndarray:
        return np.array([*self.en, self.radio])

    def cara(self, y, hunde: float) -> np.ndarray:
        """El radio de la colchoneta a `y` d de la cuerda, a lo largo de ella."""
        return self.radio - hunde * np.exp(-(np.asarray(y, float) / ANCHO) ** 2)

    def a_mundo(self, X, hunde: float) -> np.ndarray:
        """Los puntos X de la ficha (sobre la mesa) en la colchoneta: la mesa es su cara. Lo que mide la cuerda acostada
        (con su eje a 0,5 de la mesa) no cambia."""
        X = np.asarray(X, float)
        u, w = self.ejes
        r0 = self.cara(X[:, 1], hunde)
        a = X[:, 0] / (r0 + 0.5)
        r = r0 + X[:, 2]
        return self.medio + (r * np.sin(a))[:, None] * u + (r * np.cos(a))[:, None] * Z + X[:, 1, None] * w

    def a_ficha(self, W, hunde: float) -> np.ndarray:
        """Lo contrario de `a_mundo`, con el ángulo contado a lo largo de la cuerda desde el nudo, arriba."""
        u, w = self.ejes
        d = np.asarray(W, float) - self.medio
        y = d @ w
        r0 = self.cara(y, hunde)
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
    """Lo que hunde la colchoneta mientras se ata: lo que hace falta para que los dos firmes se encuentren debajo, a un nodo
    de distancia."""
    V, n = vuelta(X, cortes, i), cortes[1] - cortes[0] - i[0]
    a, b = V[n - 1], V[n]
    h = float(np.linalg.norm(V[n] - V[n + 1]))
    return RADIO + 0.5 - (abs(a[0]) + abs(b[0]) + h) / (2 * math.pi)


class _Sistema:
    """El de `integrador.Sistema`, con la colchoneta que empuja: se arma aquí para no importar el motor al cargar."""

    def __new__(cls, varillas, malla, rollo: Rollo, hunde: float, **kw):
        import scipy.sparse as sp

        from ..fisica.integrador import Sistema

        class ConColchoneta(Sistema):
            def elastica(self, x, orden: int = 2, proyectar: bool = False):
                r = super().elastica(x, orden, proyectar)
                E, g, H = espuma(np.asarray(x, float).reshape(-1, 3), rollo, hunde, orden, proyectar)
                if orden == 0:
                    return r + E
                if orden == 1:
                    return r[0] + E, r[1] + g.ravel(), None
                n = len(H)
                f, c = np.divmod(np.arange(9), 3)
                i = 3 * np.repeat(np.arange(n), 9)
                Hs = sp.csr_matrix((H.reshape(n, 9).ravel(), (i + np.tile(f, n), i + np.tile(c, n))), shape=r[2].shape)
                return r[0] + E, r[1] + g.ravel(), r[2] + Hs

        return ConColchoneta(varillas, malla, **kw)


def espuma(X, rollo: Rollo, hunde: float, orden: int = 2, proyectar: bool = False):
    """La energía de la espuma que la cuerda X hunde, su gradiente (N, 3) y su hessiano (N, 3, 3): cada nodo que entra en la
    cara de la colchoneta (abierta hasta `hunde`) recibe `ESPUMA` por cada d que entra, hacia afuera."""
    _, w = rollo.ejes
    d = X - rollo.medio
    y = d @ w
    rad = d - y[:, None] * w
    r = np.linalg.norm(rad, axis=1)
    n = rad / np.maximum(r, 1e-9)[:, None]
    campana = np.exp(-(y / ANCHO) ** 2)
    entra = np.maximum(rollo.radio - hunde * campana + 0.5 - r, 0.0)
    E = 0.5 * ESPUMA * float(entra @ entra)
    if orden == 0:
        return E, None, None
    ds = hunde * campana * 2 * y / ANCHO ** 2                         # la pendiente de la cara a lo largo
    G = ds[:, None] * w - n
    g = ESPUMA * entra[:, None] * G
    if orden == 1:
        return E, g, None
    H = ESPUMA * (entra > 0)[:, None, None] * G[:, :, None] * G[:, None, :]
    if not proyectar:
        dds = hunde * campana * (2 / ANCHO ** 2 - 4 * y ** 2 / ANCHO ** 4)
        ww = np.outer(w, w)
        giro = np.eye(3) - ww - n[:, :, None] * n[:, None, :]
        H = H + (ESPUMA * entra)[:, None, None] * (dds[:, None, None] * ww - giro / np.maximum(r, 1e-9)[:, None, None])
    return E, g, H


@dataclass
class Empujada:
    """Lo que da `empujar`: la cuerda y lo que se hunde la colchoneta (sin la cuerda) en cada cuadro, las fallas y las
    medidas."""
    X: list
    hunde: list
    fallas: list
    medidas: dict


def empujar(W0, rollo: Rollo, hunde0: float, abre=(AL_APRETAR, AL_EMPUJAR), en=ABRE, quieta=QUIETA) -> Empujada:
    """La cuerda W0 atada alrededor de la colchoneta, que se abre `abre` d en `en` segundos, una vez tras otra, sin
    tirones. La fuerza no se le da: sale de lo que la espuma quisiera abrirse y la cuerda no la deja."""
    from ..fisica.asentar import material_de
    from ..fisica.atar import ENDEREZAR, FPS, RAYLEIGH, SUBPASOS, Cuadros, _mesa_y_anfitrion, _subpaso, comprobar
    from ..fisica.contacto import rigidez_barrera
    from ..fisica.usar import TOL_USO
    from ..fisica.varilla import Varilla
    material = material_de(1.0)
    x = np.array(W0, float)
    v = np.zeros_like(x)
    l0 = np.linalg.norm(np.diff(x, axis=0), axis=1)
    malla = _mesa_y_anfitrion(x, None)
    kappa = rigidez_barrera(max(1.0, 60.0 * float(l0.mean())))
    memoria, decae = Varilla.curvatura_de(x), math.exp(-1.0 / (FPS * ENDEREZAR))
    # Lo que se hunde en cada subpaso: quieta, y cada vez que se abre, una curva suave.
    tramos, h = [np.full(_q(SOLTAR) * SUBPASOS, hunde0)], hunde0
    fases = []
    for abre_d, dura, espera in zip(abre, en, quieta):
        n = _q(dura) * SUBPASOS
        u = np.arange(1, n + 1) / n
        a = sum(map(len, tramos)) // SUBPASOS
        tramos += [h - abre_d * u ** 3 * (u * (6 * u - 15) + 10), np.full(_q(espera) * SUBPASOS, h - abre_d)]
        h -= abre_d
        fases.append((a, sum(map(len, tramos)) // SUBPASOS))
    lleva = np.concatenate(tramos)
    out, hundida = Cuadros(X=[x.copy()]), [hunde0]
    antes = hunde0
    for i in range(1, len(lleva) // SUBPASOS + 1):
        memoria = memoria * decae
        var = Varilla(l0, material, curvatura=memoria)

        def armar(m, var=var):
            return _Sistema([var], malla, rollo, float(m[0]), kappa=kappa, roce=True, tol_fuerza=TOL_USO)

        for j in range(SUBPASOS):
            ahora = float(lleva[(i - 1) * SUBPASOS + j])
            x, v = _subpaso(armar, np.array([antes]), np.array([ahora]), malla, x, x.copy(), v, 1.0 / (FPS * SUBPASOS), out, i,
                            ultimo=j == SUBPASOS - 1, visc=VISCOSIDAD, rayleigh=RAYLEIGH)
            antes = ahora
        out.X.append(x.copy())
        hundida.append(ahora)
    fallas = comprobar(out.X, None, medio=out.medio)
    L = np.array([P.largo(y) for y in out.X]) / float(l0.sum())
    if L.min() < 0.995 or L.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {L.min():.4f} a {L.max():.4f} del de partida; el máximo es ±0,5 %")
    medidas = {"cuadros": len(out.X), "segundos": round((len(out.X) - 1) / FPS, 2), "newton": out.newton,
               "largo": (round(float(L.min()), 4), round(float(L.max()), 4)), "fases": fases,
               "tension": [round(tension(out.X[b], l0, material), 1) for _, b in fases]}
    return Empujada(out.X, hundida, fallas, medidas)


def tension(X, l0, material) -> float:
    """Lo que tira la cuerda debajo de la colchoneta, donde la vuelta se cierra (N): lo que está estirada."""
    s = np.cumsum(l0)
    m = np.abs(s - s[-1] / 2) < 8.0
    return float(material.EA * np.mean(np.linalg.norm(np.diff(X, axis=0), axis=1)[m] / l0[m] - 1.0))
