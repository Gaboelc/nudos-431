"""La falla de un nudo que va en un poste: se tira del firme contra su propio poste (T21e).

Es el uso `tirar-del-firme` de la especificación. En un nudo sin poste, como el as de guía, ese uso pone uno
dentro de la gaza (`fisica.usar.tirar_del_firme`); un nudo que va en un poste (`va_en_un_poste`) usa el suyo,
que no se mueve y que el video ya dibuja. Una mano toma la punta del firme, se pone enfrente del nudo y tira
derecho hacia afuera del poste: el nudo bien hecho aprieta y aguanta; con el error, las vueltas se desenrollan
hasta que la cuerda queda libre.

Va en su propio módulo, que `animar` no importa: agregarlo no vence el atado de los 36, ni las fallas con
cuerpos de los pilotos (nudos/fallas.py). Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass, replace

import numpy as np

from .fisica import usar as U
from .fisica.usar import FPS, TOMA_FIRME, Mano, Usado, usar

MAXIMO = 16.0           # s: lo más que dura, para que la cuerda alcance a salir
FUERZA = 30.0           # N: con lo que tira la mano
AIRE = 3e-6             # N·s/d por nodo: el aire en la cuerda, el de las escenas (escenas33/anilla.py). Con el de `usar`
                        # (3e-3), las vueltas multiplican lo que frena a la cola: el ballestrinque con el error
                        # tardaba más de 16 s en soltarse
SOBRA = 25.0            # d: lo que la mano sigue, más allá del largo que da vueltas, para que la cuerda salga
LARGO = 20.0            # d: lo que se alarga el poste a cada lado, solo aquí: la cuerda no sale por su punta
CERCA = 0.5             # d: a menos de esto de tocar el poste, la cuerda todavía está en él
DESPUES = 0.5           # s: lo que se ve de la cuerda ya libre
ALZA = 0.15             # d: lo que sube el poste, con su nudo, mientras se tira (1,2 mm)
RODEA = 2.0, 10.0       # d y grados: la cuerda ya rodea el poste si en ese largo gira eso alrededor de él
AFLOJA = 0.5            # y lo más que pierde el nudo bien hecho al apretarse


def va_en_un_poste(spec) -> bool:
    """Si la falla del error es tirar del firme de un nudo que va en un poste: la arma este módulo."""
    return (spec.error is not None and spec.error.uso == "tirar-del-firme"
            and spec.anfitrion is not None and spec.anfitrion.tipo == "poste")


def vueltas(X, poste) -> float:
    """Cuántas vueltas da la cuerda X alrededor del eje del poste, de un extremo al otro de lo que avanza."""
    _, a, _ = poste.cilindricas(np.asarray(X, float))
    return float(np.ptp(np.unwrap(a)) / (2 * math.pi))


@dataclass
class ManoEnfrente(Mano):
    """Una mano que no va derecho: sigue el camino `puntos` (n, 3), que empieza donde está, y después sigue en su
    última dirección. `usar` lee la dirección de la mano después de pedirle la rapidez, así que se pone ahí."""
    puntos: np.ndarray | None = None

    def rapidez(self, t: float, avance: float, antes: float = U.ANTES) -> float:
        d = np.diff(self.puntos, axis=0)
        s = np.append(0.0, np.cumsum(np.linalg.norm(d, axis=1)))
        k = min(int(np.searchsorted(s, avance, side="right")) - 1, len(d) - 1)
        self.direccion = d[max(k, 0)] / np.linalg.norm(d[max(k, 0)])
        return super().rapidez(t, avance, antes)


def en_el_poste(X, poste, cerca: float = 0.15) -> np.ndarray:
    """Los nodos de la cuerda X que tocan el poste (o están a menos de `cerca` de tocarlo)."""
    X = np.asarray(X, float)
    return np.flatnonzero(poste.cilindricas(X)[2] < poste.rb + cerca)


def donde_rodea(X, poste) -> int:
    """El nodo en que el firme de la cuerda X empieza a rodear el poste: desde que lo toca, el primero en que gira. En la vuelta de braza el firme viene acostado a lo largo del palo: lo toca, y todavía no lo rodea."""
    X = np.asarray(X, float)
    desde = int(en_el_poste(X, poste)[0])
    a = np.degrees(np.unwrap(poste.cilindricas(X)[1]))[desde:]
    k = max(1, round(RODEA[0] / float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean())))
    return desde + int(np.argmax(np.abs(a[k:] - a[:-k]) >= RODEA[1]))


def camino(X, poste, n: int = 60) -> np.ndarray:
    """Por dónde va la mano que tiene la punta del firme: en una curva hasta quedar enfrente del nudo, justo cuando
    el firme se estira, y de ahí derecho hacia afuera del poste, hacia el lado en que ya estaba esa punta."""
    X = np.asarray(X, float)
    toca, desde = en_el_poste(X, poste), donde_rodea(X, poste)
    p0 = X[:TOMA_FIRME].mean(axis=0)
    lado = math.copysign(1.0, p0[1])
    firme = float(np.linalg.norm(np.diff(X[:desde + 1], axis=0), axis=1).sum())
    x = float(X[toca, 0].mean() if desde == toca[0] else X[desde, 0])     # acostado, enfrente de donde dobla
    lejos = max(poste.rb + firme, abs(p0[1]) + 1.0)
    p2 = np.array([x, lado * lejos, p0[2]])
    p1 = np.array([x, (p0[1] + p2[1]) / 2, p0[2]])
    u = np.linspace(0, 1, n)[:, None]
    return np.vstack([(1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2, p2 + (0.0, lado, 0.0)])


@contextmanager
def _sigue_y_con_poco_aire():
    """`usar` termina DESHECHO s después del último cruce, y ahí la cuerda todavía abraza el poste: aquí sigue. Y
    lleva AIRE. No son argumentos de `usar` porque cambiar ese archivo vence el atado de los 36."""
    antes = U.DESHECHO, U.VISC_USO
    U.DESHECHO, U.VISC_USO = 2 * MAXIMO, AIRE
    try:
        yield
    finally:
        U.DESHECHO, U.VISC_USO = antes


def tirar(X, anfitrion) -> Usado:
    """Una mano toma la punta del firme del nudo X, se pone enfrente del nudo (`camino`) y tira derecho hacia afuera
    de su poste. Termina cuando el nudo aguanta, o DESPUES s después de que la cuerda queda libre. El poste es el de
    la ficha: no va en la utilería, porque el video ya lo dibuja.

    El poste está a un grueso de cuerda de la mesa, así que la mesa aprieta la cuerda que pasa por debajo: en el
    ballestrinque, de 4 a 7 N, y con dos vueltas eso solo ya sostiene el tirón. Por eso se tira con el poste y el
    nudo ALZA más arriba, y los cuadros se devuelven a su altura."""
    from .anfitrion import solido
    X, alza = np.asarray(X, float), np.array([0.0, 0.0, ALZA])
    poste, alto = solido(anfitrion), solido(anfitrion)
    alto.zc += ALZA
    alto.desde, alto.hasta = alto.desde - LARGO, alto.hasta + LARGO
    por = camino(X, poste) + alza
    largo = float(np.linalg.norm(np.diff(X[donde_rodea(X, poste):], axis=0), axis=1).sum())
    recorrido = float(np.linalg.norm(np.diff(por, axis=0), axis=1).sum()) + largo + SOBRA
    mano = ManoEnfrente(np.arange(TOMA_FIRME), por[1] - por[0], U.VEL_MANO, FUERZA, recorrido, puntos=por)
    with _sigue_y_con_poco_aire():
        u = usar(X + alza, [mano], alto, maximo=MAXIMO)
    Xs = [x - alza for x in u.X]
    tocan = [en_el_poste(x, poste, CERCA) for x in Xs]
    libre = next((i for i, k in enumerate(tocan) if not len(k)), None)
    if libre is not None:
        Xs = Xs[:libre + int(round(DESPUES * FPS)) + 1]
    n = len(Xs)
    xs = [x[k, 0] for x, k in zip(Xs, tocan) if len(k)]
    sobre = (round(float(min(x.min() for x in xs)), 1), round(float(max(x.max() for x in xs)), 1))
    fallas = list(u.fallas)
    if sobre[0] < poste.desde + 1 or sobre[1] > poste.hasta - 1:
        fallas.append(f"la cuerda se corre por el poste de {sobre[0]} a {sobre[1]}, y el poste va de {poste.desde} a {poste.hasta}")
    medidas = {**u.medidas, "cuadros": n, "segundos": round((n - 1) / FPS, 2), "sobre_el_poste": sobre,
               "libre": None if libre is None else round(libre / FPS, 2),
               "vueltas": tuple(round(vueltas(x, poste), 2) for x in (Xs[0], Xs[-1]))}
    return replace(u, X=Xs, manos=[[q - alza for q in qs] for qs in u.manos[:n]], solido=None, utileria=[],
                   fases={k: (a, min(b, n - 1)) for k, (a, b) in u.fases.items()}, fallas=fallas, medidas=medidas)


def bien_y_mal(bien, mal, anfitrion) -> tuple[Usado, Usado]:
    """El mismo tirón con el nudo bien hecho y con el error: (bien, mal), con lo que la falla tiene que mostrar."""
    ub, um = tirar(bien, anfitrion), tirar(mal, anfitrion)
    v0, v1 = ub.medidas["vueltas"]
    if ub.medidas["termina"] != "detenida" or v0 - v1 > AFLOJA:
        ub.fallas.append(f"bien hecho, el nudo no aguantó el tirón ({ub.medidas})")
    if um.medidas["libre"] is None:
        um.fallas.append(f"con el error, la cuerda no salió del poste ({um.medidas}): la falla no se ve")
    return ub, um


def falla(spec, modelo, pasos=None, terminado=None) -> tuple[Usado, Usado]:
    """Como `animar.falla`, para un nudo que va en un poste: (bien, mal), con la última pose del video y con
    el nudo terminado con el error (la última de `poses_con_error`, o `terminado`)."""
    from .animar import poses_atado, poses_con_error
    mal = poses_con_error(modelo, pasos)[-1].X if terminado is None else terminado
    return bien_y_mal(poses_atado(modelo)[-1].X, mal, spec.anfitrion)
