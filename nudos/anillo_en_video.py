"""La cabeza de turco en el video: lo que piden `video.py` y `montaje.py` de un nudo que termina en un anillo.

Los pasos 1 a 5 se atan con el motor entre las poses de `poses_turco`, el 2 y el 3 con la guía de `guia_turco`. El 6 no se ata: lo mueve `parar_anillo`, al ritmo de la voz
(`al_ritmo`), y cuando ella dice «corta» hay un corte de toma y queda el anillo de la ficha, con los extremos ya cortados
(Gabriel, 24 dic: «Apruebo»). Va aparte de `animar.py`, que está en la huella de los atados.
"""
from __future__ import annotations

import math

import numpy as np

from . import animar as an, guia_turco, parar_anillo, poses_turco
from .cortado import PoseCortada

MODO = "parar-anillo"        # el del tramo que no se ata; «anillo» es otro: el del prusik, que se enrolla con uno
POLAR = math.radians(55)     # desde dónde se mira el anillo parado, como en la ficha: desde más arriba no se ve su altura
CAMARA = 0.65                # la cámara llega a él en esta parte del paso, antes de que se ajuste
# Lo que la voz dice en cada momento del paso, y cuánto después empieza lo que se ve (s).
DICE = {"mete": 0.55, "ajústalo": 0.0, "corta": 0.35}
ENCUADRA = 190.0             # d: lo que se encuadra del anillo parado: él entero y un poco del firme
QUIETO = 0.25                # s: el anillo ajustado, quieto, antes del corte de toma


def _una_vez(modelo, nombre: str, hacer):
    """Lo que da `hacer(modelo)`, calculado una sola vez por modelo: el video y el reel lo piden varias veces."""
    hechos = modelo.__dict__.setdefault("_en_video", {})
    if nombre not in hechos:
        hechos[nombre] = hacer(modelo)
    return hechos[nombre]


def _parado(modelo) -> parar_anillo.Parado:
    return _una_vez(modelo, "parado", parar_anillo.parar)


def poses(modelo) -> list[an.PoseVideo]:
    """Las poses del video: las cinco que se atan y el anillo parado, todavía con sus dos extremos."""
    def armar(m):
        p = _parado(m)
        X = p.X[-1]
        o = (len(X) - 1) * p.h - ENCUADRA
        return [*poses_turco.poses(m), an.PoseVideo(m.pasos[-1].n, X, p.h, o, ENCUADRA, 0.0, X[int(o / p.h):], p.h, None, None, MODO)]
    return list(_una_vez(modelo, "poses", armar))


def atar(spec, modelo) -> list[an.Animado]:
    """Los tramos de los pasos 2 a 5 con el motor, como `animar.animar`."""
    from .procesos import mapa
    P = poses(modelo)[:-1]
    return [f.result() for f in mapa(guia_turco.animar, [(spec, A, B) for A, B in zip(P[:-1], P[1:])])]


def tramo(modelo):
    """El tramo del último paso, que no se ata."""
    from .video import Tramo
    p = _parado(modelo)
    return Tramo(modelo.pasos[-1].n, MODO, p.X, dict(p.fases), [], {})


def cortada(modelo) -> PoseCortada:
    """La pose que se ve desde el corte de toma hasta el cierre: el anillo de la ficha."""
    X, h = parar_anillo.cortado(modelo), float(modelo.pasos[-1].h)
    return PoseCortada(modelo.pasos[-1].n, X, h, 0.0, (len(X) - 1) * h, 0.0, X, h, None, None, polar=POLAR)


def al_ritmo(cuadros: list, fases: dict, L, estirar, tras: float, termina: float, fps: float = 60.0):
    """Los cuadros del paso al ritmo de su voz L: el nudo se levanta con «Mete los dedos», se ajusta con «Ajústalo» y los extremos
    se cortan con «corta». Si la voz no lo dice (la del reel es solo el título), se mueve de seguido, empieza `tras` s después de
    ella y se estira o se encoge entre `estirar` para acabar `termina` s después. Da los cuadros, cuándo empiezan y cuándo
    se corta, desde el comienzo de la voz, y cuánto se estiran."""
    n1 = fases["levantar"][1]
    dura = (len(cuadros) - 1) / fps
    dichas = {p.texto.strip(" .,;:¡!¿?").lower(): float(p.inicio) for p in reversed(L.palabras)}
    if not set(DICE) <= set(dichas):
        s = float(np.clip((float(L.segundos) + termina - tras) / dura, *estirar))
        return cuadros, tras, tras + dura * s + QUIETO, s
    mete, ajusta, corta = (dichas[p] + d for p, d in DICE.items())
    espera = max(0, round((ajusta - mete) * fps) - n1)
    lista = cuadros[:n1] + [cuadros[n1]] * espera + cuadros[n1:]
    return lista, mete, max(corta, mete + (len(lista) - 1) / fps + QUIETO), 1.0


def frente(X, camara) -> int:
    """El nodo del anillo X que queda más al frente visto desde `camara`, a media altura: donde va la ✓."""
    X = np.asarray(X, float)
    c = (X.min(axis=0) + X.max(axis=0)) / 2
    hacia = np.asarray(camara["pos"], float)[:2] - c[:2]
    lugar = c + np.r_[hacia / np.linalg.norm(hacia) * np.linalg.norm(X[:, :2] - c[:2], axis=1).max(), 0.0]
    return int(np.argmin(np.linalg.norm(X - lugar, axis=1)))
