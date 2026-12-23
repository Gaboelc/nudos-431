"""«En la práctica» del nudo de liberación rápida: el viento del alero, a su anilla (`viento-a-la-anilla`).

El viento del alero 1 de la tienda se ata en su anilla con el nudo de la lección, y baja a la estaca 1, donde lo espera
el tensor ajustable de la ficha (el del lugar: `lugares.tensor_hacia`). Lo que se ve (los planos aprobados,
`tasks/t/planos-33.md`):
1. **Los pasos,** en la anilla, con la línea a la estaca floja. En la ficha la cola va acostada en la mesa; aquí, lo que
   está lejos del nudo cuelga (`puesto.caer`).
2. **Apretar:** el firme tira, y la línea queda tensa, con la comba de los vientos del lugar. La mano suelta el seno y el
   chicote, y caen a los lados, con el motor.
3. **Viento:** una sola ráfaga mueve la línea, que termina quieta. El nudo no se mueve.
4. **Soltar:** con el motor, una mano tira del chicote: el seno se sale, el nudo se deshace entero y la cuerda cae.

La pieza: la cuerda del atado en `X`, del chicote al firme, y en `cuerdas["linea"]` lo que sigue, hasta la estaca.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "viento-a-la-anilla"
VIENTO = "viento-alero-1"
FLOJA = 4.0             # d: la comba de la línea mientras se ata
COMBA = 1.5             # d: la de los vientos del lugar (`lugares.VIENTO_COMBA`)
CAE_DESDE = 12.0        # d: del nudo, donde la cola empieza a colgar mientras se ata; más cerca, tocaba el seno
CAE_ANCHO = 14.0
CAE_PESO = 0.5
CUELGA_S = 1.5          # s: después de apretar, lo que tardan el seno y el chicote en caer, con el motor
RAFAGA_S = 7.0          # s: el viento, con su ráfaga, hasta quedar quieto
QUIETOS = 4             # nodos de cada punta de la línea que no se mueven en el viento
ALAMBRE_MIN = 0.05      # d: el radio de la malla del alambre, que es más fino que lo que el motor mete sus mallas
POR_FUERA = 0.31        # d: y por eso la malla va esto más afuera: tensa, la cuerda toca el alambre que se dibuja (con 0,27, la del
                        # apretado corto empezaba 0,02 d adentro y el motor no arranca)
SOSTIENE = 400.0        # N: lo que aguanta el tensor de la estaca
TIRON = 14.0            # d/s: la mano que tira del chicote
TIRON_FUERZA = 80.0     # N: unos 8 kg, lo que pide el apretado que eligió Gabriel (22 dic: «C»); con 60 no se soltó en 6,5 s
TIRON_BAJA = 0.35       # lo que el tirón va hacia abajo por cada d hacia el lado
CAE_S = 2.5             # s: lo que se ve caer la cuerda suelta
AIRE = 3e-6             # N·s/d por nodo: el aire mientras cae. Con el de `usar` (0,003, para lo que tira una mano), bajaba a
                        # 0,1 d/s y la punta quedaba flotando; con este caería, como mucho, a 100 d/s
ENTRA_MAX = 0.08        # d: lo que la cuerda, que es blanda, se puede hundir en el alambre
NODOS = 600             # de la línea, para pasar de floja a tensa
Z = np.array([0.0, 0.0, 1.0])


def _q(s: float) -> int:
    return int(round(s * P.FPS))


@dataclass(frozen=True)
class Aro:
    """La anilla para el motor: el aro entero, así la cuerda que lo rodea no se puede salir de lado."""
    centro: tuple
    normal: tuple
    R: float
    r: float

    def mallas_motor(self, adentro: float) -> list:
        from ..fisica.contacto import Solido
        from ..utileria import _toro
        V, F = _toro(self.centro, self.normal, self.R, max(self.r - adentro, ALAMBRE_MIN), 48, 8)
        return [Solido(np.asarray(V, float), np.asarray(F, np.int32))]


def en_la_anilla(o, X, radio: float, zc: float) -> tuple[np.ndarray, np.ndarray]:
    """La matriz que lleva la ficha a la anilla `o` (sus datos), con el nudo terminado X en el medio del alambre, y el centro
    de su poste. Como `puntas.en_la_anilla`, con el poste del atado: la cuerda toca el alambre por adentro."""
    c, w, n = (np.asarray(o[k], float) for k in ("centro", "tira", "normal"))
    R = np.column_stack([np.cross(-w, n), -w, n])
    F = c + (o["R"] + radio - o["r"]) * w
    X = np.asarray(X, float)
    medio = float(X[X[:, 1] > 0.0][:, 0].mean())
    return P.matriz(R, F - R @ np.array([medio, 0.0, zc])), F


def al_alambre(X, o) -> float:
    """Lo más cerca que está el eje de la cuerda X del eje del alambre de la anilla `o`."""
    c, n = (np.asarray(o[k], float) for k in ("centro", "normal"))
    D = np.asarray(X, float) - c
    z = D @ n
    return float(np.hypot(np.linalg.norm(D - z[:, None] * n, axis=1) - o["R"], z).min())


def en_el_alambre(Xs: list, o) -> list[str]:
    """La falla de los cuadros en que la cuerda atraviesa el alambre: el atado se hizo con un poste, y a los lados de una
    anilla no hay por dónde pasar."""
    limite = o["r"] + 0.5 - ENTRA_MAX
    d = np.array([al_alambre(X, o) for X in Xs])
    mal = np.nonzero(d < limite)[0]
    if not len(mal):
        return []
    return [f"la cuerda entra en el alambre de la anilla en {len(mal)} cuadros, del {mal[0]} al {mal[-1]}: a {d.min():.2f} d "
            f"en el {int(d.argmin())}, y se tocan a {o['r'] + 0.5:.2f}"]


def colgado(W, F) -> np.ndarray:
    """La cuerda W (del chicote al firme) mientras se ata: lo que está lejos del nudo (en F) cuelga a medias, como de la mano
    que lo lleva. El firme no cae."""
    # `caer` deja quieta la punta que ya está en el nudo: con el centro después del firme, este no cae.
    return P.caer(np.vstack([np.asarray(W, float), F]), F, desde=CAE_DESDE, ancho=CAE_ANCHO, peso=CAE_PESO)[:-1]


def campo(centro):
    """El viento de la escena, de través a la línea: una sola ráfaga, que sube, pasa por `centro` y amaina. Más fuerte que
    en la del tensor: la línea es más corta, y a ras de la tierra llega poco."""
    from ..fisica.viento import Campo, Racha
    return Campo(np.array([1.0, 0.0, 0.0]), media=6.0, desde=0.0, subir=1.0, hasta=3.0, amaina=1.5,
                 rachas=(Racha(1.8, 2.2, 10.0),), centro=tuple(centro))


def rafaga(L, segundos: float = RAFAGA_S):
    """La línea L, tensa, en la ráfaga: sus cuadros, que terminan donde empezaron, y las fallas y medidas del viento."""
    from ..fisica.materiales import CUERDA_8MM
    from .viento import al_viento
    L = np.asarray(L, float)
    n = len(L)
    D = float(np.linalg.norm(L[-1] - L[0]))
    # La tensión con que la cuerda cuelga COMBA: su peso por metro, por el largo al cuadrado, sobre 8 veces la comba.
    T = CUERDA_8MM.peso_por_d * D * D / (8.0 * COMBA)
    v = al_viento(L, campo(L[n // 2]), segundos, tension=T, fijos=list(range(QUIETOS)) + list(range(n - QUIETOS, n)))
    X = [np.asarray(q, float) for q in v.X[1:]]
    # Lo poco que le falta para volver a su lugar se reparte en el último segundo.
    q = _q(1.0)
    falta = L - X[-1]
    for k in range(q):
        X[len(X) - q + k] = X[len(X) - q + k] + P.suave((k + 1) / q) * falta
    med = {**v.medidas, "tension": round(T, 2), "vuelve": round(float(np.linalg.norm(falta, axis=1).max()), 3)}
    return X, list(v.fallas), med


def con_motor(W, s: Aro, chicote=None, maximo: float = 8.0) -> tuple[list, list[str], dict]:
    """La cuerda W, del chicote al tensor de la estaca, que la sostiene: suelta o, con `chicote`, con una mano que tira de
    su principio hacia ahí hasta que el nudo se deshace. Con el motor, en el mundo: la tierra es su mesa."""
    from ..fisica.usar import Mano, usar
    n = len(W)
    manos = [Mano(np.arange(n - QUIETOS, n), Z, velocidad=0.0, fuerza=SOSTIENE, recorrido=0.0)]
    if chicote is not None:
        manos.append(Mano(np.arange(QUIETOS), chicote, velocidad=TIRON, fuerza=TIRON_FUERZA))
    u = usar(np.asarray(W, float), manos, solido=s, maximo=maximo)
    return u.X, list(u.fallas), u.medidas


def suelta(W, s: Aro, segundos: float = CAE_S) -> tuple[list, list[str], dict]:
    """La cuerda W, del chicote al tensor de la estaca, que la sostiene, cuando la mano la suelta: cae con su peso hasta la
    tierra. Con el motor, como `con_motor`, pero casi sin el freno del aire."""
    from ..fisica.asentar import material_de
    from ..fisica.atar import ENDEREZAR, FPS, RAYLEIGH, SUBPASOS, Cuadros, _mesa_y_anfitrion, _subpaso, comprobar
    from ..fisica.contacto import rigidez_barrera
    from ..fisica.integrador import Sistema
    from ..fisica.usar import TOL_USO
    from ..fisica.varilla import Varilla
    x = np.array(W, float)
    v = np.zeros_like(x)
    fijos = list(range(len(x) - QUIETOS, len(x)))
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1)
    malla, kappa = _mesa_y_anfitrion(x, s), rigidez_barrera(max(1.0, SOSTIENE * float(largos.mean())))
    memoria, decae = Varilla.curvatura_de(x), math.exp(-1.0 / (FPS * ENDEREZAR))
    out = Cuadros(X=[x.copy()])
    for i in range(1, int(round(segundos * FPS)) + 1):
        memoria = memoria * decae
        var = Varilla(largos, material_de(1.0), curvatura=memoria)

        def armar(_, var=var):
            return Sistema([var], malla, fijos=fijos, kappa=kappa, roce=True, tol_fuerza=TOL_USO)
        for j in range(1, SUBPASOS + 1):
            x, v = _subpaso(armar, x, x, malla, x, x.copy(), v, 1.0 / (FPS * SUBPASOS), out, i, ultimo=j == SUBPASOS,
                            visc=AIRE, rayleigh=RAYLEIGH)
        out.X.append(x.copy())
    baja = float(out.X[0][0, 2] - out.X[-1][0, 2])
    return out.X, comprobar(out.X, s, medio=out.medio), {"cuadros": len(out.X), "baja": round(baja, 1), "newton": out.newton}


def no_se_suelta(med: dict) -> list[str]:
    """La falla si el tirón del chicote (sus medidas, de `con_motor`) no deshizo el nudo: apretado de más, se traba."""
    if med["termina"] == "deshecho":
        return []
    a, b = med["cruces"]
    return [f"el nudo no se suelta: el tirón del chicote termina por «{med['termina']}» y sus cruces pasan de {a} a {b}"]


def armar(Xs: list, fases: dict, fallas: list, anilla: dict, Y, radio: float, zc: float, h: float, motor=con_motor,
          caida=suelta, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, del chicote al firme, con sus fases y fallas), los
    datos de la anilla, el tensor de la estaca `Y` (del firme al chicote), y el radio del poste del atado con la altura
    de su eje. Los nodos, cada h."""
    from .redondo import _u, linea
    from .tensor import _repartida
    M, F = en_la_anilla(anilla, Xs[-1], radio, zc)
    w, n = np.asarray(anilla["tira"], float), np.asarray(anilla["normal"], float)
    eje = np.cross(-w, n)
    s = Aro(tuple(anilla["centro"]), tuple(anilla["normal"]), float(anilla["R"]) + POR_FUERA, float(anilla["r"]))
    Y = np.asarray(Y, float)
    i0, i1 = fases["apretar"]
    X, lineas = [], []
    for k, Q in enumerate(Xs):
        W = colgado(P.en_el_mundo(M, Q), F)
        X.append(W)
        # Floja, la línea sigue en una sola curva, sin esquina donde sale del firme; tensa va derecha entre los dos nudos.
        g = float(P.suave((k - i0) / (i1 - i0)))
        p, w0, q, w1 = W[-1], _u(W[-1] - W[-4]), Y[0], _u(Y[3] - Y[0])
        L = _repartida(P.unir(*linea(p, w0, q, w1, COMBA)), NODOS)
        lineas.append(g * L + (1.0 - g) * _repartida(P.curva(p, w0, q, w1, comba=FLOJA), NODOS))
    lineas[-1] = P.remuestrear(lineas[-1], h)
    nudo, med, malas = len(X[-1]), {}, []

    def seguir(nombre, fase, mueve):
        """`mueve` lleva el nudo y su línea, en una sola cuerda, desde el último cuadro."""
        Q, f, med[nombre] = mueve(np.vstack([X[-1], lineas[-1][1:]]))
        malas.extend(f"{nombre}: {x}" for x in f)
        fases[fase] = (fases[fase][0] if fase in fases else len(X) - 1, len(X) + len(Q) - 2)
        X.extend(np.asarray(q, float)[:nudo] for q in Q[1:])
        lineas.extend(np.asarray(q, float)[nudo - 1:] for q in Q[1:])

    seguir("cuelga", "apretar", lambda W: motor(W, s, None, CUELGA_S))
    sopla, f, med["viento"] = rafaga(lineas[-1])
    malas += [f"viento: {x}" for x in f]
    fases["viento"] = (len(X) - 1, len(X) - 1 + len(sopla))
    X += [X[-1]] * len(sopla)
    lineas += sopla
    lado = math.copysign(1.0, float((X[-1][0] - F) @ eje)) * eje
    seguir("tirón", "soltar", lambda W: motor(W, s, lado - TIRON_BAJA * Z, 8.0))
    malas += [f"tirón: {x}" for x in no_se_suelta(med["tirón"])]
    seguir("cae", "soltar", lambda W: caida(W, s))

    lineas = [P.remuestrear(P.unir(q, Y), h) for q in lineas]
    pos = np.full((len(X), max(len(q) for q in lineas), 3), np.nan)
    for k, q in enumerate(lineas):
        pos[k, :len(q)] = q
    cuerdas = {"linea": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, len(X), [("linea", False), ("X", False)], atado=i0)
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), **med,
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, list(fallas) + en_el_alambre(X, anilla) + con_quiebre + malas, medidas, cuerdas=cuerdas, datos={"centro": F.tolist()})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del nudo de liberación con los tramos de su atado en la anilla (`puntas.ficha_en`: la ficha con el poste
    más fino)."""
    from .. import lugares as L
    from ..anfitrion import Poste
    l = L.lugar("tienda")
    v = next(v for _, slug, q in l.nudos if slug == "tensor-ajustable" for v in q["vientos"] if v["nombre"] == VIENTO)
    a = l.objeto(v["anilla"]).datos
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    Xs = [np.asarray(x, float)[::-1] for x in Xs]        # en la ficha, el firme va primero
    from .puntas import en_la_anilla as copia
    Y = L.tensor_hacia(L.tensor_de_la_ficha(), l.objeto(v["estaca"]).datos, copia(a)[-1])
    p = Poste(spec.anfitrion)
    return armar(Xs, fases, fallas, a, Y, float(spec.anfitrion.radio), float(p.zc), h, aviso=aviso)
