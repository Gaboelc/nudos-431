"""La falla de un nudo que se afloja cuando lo mueven, y no al tirar de él: el constrictor con el error, que es un
ballestrinque.

Tirando del firme, los dos aguantan. Gabriel lo probó con cuerda de 8 mm y un palo (23 dic): con el error se afloja
«muy poco, solo cuando lo muevo». Dos manos tiran de los dos extremos hasta que el nudo aprieta; a los SUELTA s, la del
chicote se abre y la del firme deja de tirar y mueve la cuerda de lado a lado. El bien hecho sigue pegado al palo; con
el error, las vueltas se separan un poco. Lo que se separa se mide en los nodos que abrazaban el palo al soltar
(`afloja`), y no se exagera: se ve lo que da el motor. Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import en_su_poste as E
from .dos_manos import ManoATurnos, con_manos, del_chicote, del_firme
from .fisica import usar as U
from .fisica.usar import FPS, Usado

NUDOS = ("constrictor",)
SUELTA = 3.6            # s: cuándo sueltan las manos. Los dos nudos ya están quietos y tirantes desde los 3 s
CEDE = 2.0              # d: lo que la mano del firme se acerca al palo antes de moverla. Con menos de 1,3, a LADO d de
                        # donde estaba, la cuerda (unos 25 d) se vuelve a estirar
LADO = 8.0              # d: lo que lleva la cuerda a cada lado
VECES = 2               # idas y vueltas
VEL_MUEVE = 16.0        # d/s: a qué velocidad la mueve
REPOSO = 0.8            # s: lo que se ve después de moverla
SE_AFLOJA = 0.15        # d: con el error, lo menos que se separan las vueltas del palo, en promedio, para que se vea
SIGUE = 0.5             # y el bien hecho, como mucho, esta parte de lo que se separa el del error


def de_lado_a_lado(p, hacia: float, n: int = 60) -> np.ndarray:
    """El camino desde `p` de una mano que cede CEDE d hacia el palo (`hacia` es el lado del palo, en y) y después lleva
    la cuerda LADO d a cada lado, VECES veces, y termina enfrente del nudo."""
    u = np.linspace(0, 1, n * VECES + 1)
    lados = np.column_stack([LADO * np.sin(2 * math.pi * VECES * u), np.full(len(u), hacia * CEDE), 0 * u])
    return np.asarray(p, float) + np.vstack([np.zeros(3), lados])


@dataclass
class ManoQueMueve(ManoATurnos):
    """La mano del firme: tira como las demás y a los SUELTA s deja de tirar y sigue por `de_lado_a_lado`.

    Mientras tira, su meta va ADELANTE d por delante de la cuerda, y el resorte solo tiene tope hacia donde va la mano: si
    cambia de dirección con la meta adelante, tira con más de 200 N. Por eso, al soltar, la meta vuelve primero a la cuerda."""
    movida: float | None = None

    def rapidez(self, t: float, avance: float, antes: float = U.ANTES) -> float:
        if self.movida is None and t >= SUELTA:
            self.movida = t
            s = np.append(0.0, np.cumsum(np.linalg.norm(np.diff(self.puntos, axis=0), axis=1)))
            meta = np.array([np.interp(avance, s, c) for c in self.puntos.T])
            hacia = -math.copysign(1.0, meta[1])
            nuevo = np.vstack([meta, de_lado_a_lado(meta + (0.0, hacia * U.ADELANTE, 0.0), hacia)])
            self.puntos = np.vstack([self.puntos[s < avance - 1e-6], nuevo])
            self.recorrido = avance + float(np.linalg.norm(np.diff(nuevo, axis=0), axis=1).sum())
            self.velocidad = VEL_MUEVE
            super().rapidez(t, avance, antes)
            return U.ADELANTE * FPS * U.SUBPASOS
        v = super().rapidez(t, avance, antes)
        return v if self.movida is None else v * U._suave5(min(1.0, (t - self.movida) / U.ARRANQUE))


def dura() -> float:
    """Los segundos del uso: tirar, mover la cuerda y REPOSO. Los mismos para los dos nudos."""
    camino = float(np.linalg.norm(np.diff(de_lado_a_lado((0, 0, 0), 1.0), axis=0), axis=1).sum())
    return SUELTA + U.ARRANQUE + camino / VEL_MUEVE + REPOSO


def tirar_y_mover(X, anfitrion) -> Usado:
    """El uso con el nudo X: se tira de los dos extremos, se sueltan y se mueve la cuerda."""
    from .anfitrion import solido

    def manos(X, firme):
        alto = solido(anfitrion)
        alto.zc += E.ALZA
        return [del_firme(firme, ManoQueMueve, suelta=math.inf), del_chicote(X, E.camino(X[::-1], alto), suelta=SUELTA)]
    with con_manos(manos, dura()):
        u = E.tirar(X, anfitrion)
    u.medidas["afloja"] = afloja(u.X, solido(anfitrion))
    return u


def afloja(Xs, poste) -> float:
    """Lo que se separan del palo, en promedio, las vueltas que lo abrazaban justo antes de soltar, hasta el último cuadro."""
    k = min(len(Xs) - 1, round(SUELTA * FPS) - 1)
    toca = E.en_el_poste(Xs[k], poste)
    r = [poste.cilindricas(np.asarray(x, float))[2][toca[0]:toca[-1] + 1] for x in (Xs[k], Xs[-1])]
    return round(float((r[1] - r[0]).mean()), 3)


def bien_y_mal(bien, mal, anfitrion) -> tuple[Usado, Usado]:
    """El mismo uso con el nudo bien hecho y con el error, con lo que la falla tiene que mostrar."""
    ub, um = tirar_y_mover(bien, anfitrion), tirar_y_mover(mal, anfitrion)
    b, m = ub.medidas["afloja"], um.medidas["afloja"]
    if um.medidas["libre"] is not None or ub.medidas["libre"] is not None:
        (um if um.medidas["libre"] is not None else ub).fallas.append("la cuerda salió del poste, y solo se tiene que aflojar")
    if m < SE_AFLOJA:
        um.fallas.append(f"con el error, las vueltas se separan {m} d del palo: la falla no se ve")
    if b > SIGUE * max(m, SE_AFLOJA):
        ub.fallas.append(f"bien hecho, las vueltas se separan {b} d del palo y con el error {m}: no se nota la diferencia")
    return ub, um


def falla(spec, modelo, pasos=None, terminado=None) -> tuple[Usado, Usado]:
    """Como `en_su_poste.falla`: (bien, mal)."""
    from .animar import poses_atado, poses_con_error
    mal = poses_con_error(modelo, pasos)[-1].X if terminado is None else terminado
    return bien_y_mal(poses_atado(modelo)[-1].X, mal, spec.anfitrion)
