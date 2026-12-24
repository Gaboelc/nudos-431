"""Los otros errores que son un nudo mal apretado, calculados con el motor: la cuerda del último paso, tirada con otras manos.

    python -m nudos.otros_tirados [nombre …]

Trazar a mano un nudo apretado de un solo lado no se entiende: apenas cambia. Aquí el motor tira solo de donde dice el error
y la cuerda queda como quedaría. No ata nada: parte de un paso ya hecho, y tarda entre 10 segundos y 5 minutos. Cada cuerda se
guarda en specs/otros/cuerdas/<nombre>.txt, un punto cada CADA nodos, y la lee nudos/otros.py (`cuerda`), que no usa el motor.
Va aparte de todo lo que entra al sello del atado. Unidades: diámetros de 8 mm y newtons.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Callable

import numpy as np

FUERZA = 60.0     # N, la del apretado (fisica/asentar.FUERZA_APRETAR)
CADA = 4          # nodos entre dos puntos guardados: 0,8 d


@dataclass(frozen=True)
class Receta:
    slug: str
    manos: Callable          # de la cuerda, las fuerzas de cada nodo y los nodos que se sostienen
    pasos: int               # cuántos pasos del motor se tira
    afloja: int = 0          # y cuántos se deja quieta después, con su roce y su rigidez
    paso: int | None = None  # desde qué paso; por omisión, el último


def _tira(X, de: dict[int, float], sostiene=()) -> tuple[np.ndarray, list[int]]:
    """Tira de las puntas de la cuerda (0 o −1) hacia donde salen, sobre la mesa, con esa parte de FUERZA."""
    F = np.zeros_like(X)
    for i, parte in de.items():
        u = (X[0] - X[5] if i == 0 else X[-1] - X[-6]) * [1.0, 1.0, 0.0]
        F[i] = FUERZA * parte * u / np.linalg.norm(u)
    return F, list(sostiene)


def _mariposa(X):
    """Solo del firme de la derecha, con la punta de la gaza en la mano."""
    return _tira(X, {0: 1.0}, np.flatnonzero(X[:, 1] > 13.0))


def _arnes(X):
    """De los dos firmes, sin sostener la gaza."""
    return _tira(X, {0: 1.0, -1: 1.0})


def _espanol(X):
    """De una sola gaza, la de la derecha, con los dos firmes en la otra mano: la cuerda de la izquierda pasa a ella."""
    F, firmes = _tira(X, {}, [0, len(X) - 1])
    gaza = np.flatnonzero((X[:, 1] > 15.2) & (X[:, 0] > 0))
    F[gaza] = FUERZA * np.array([0.5, 0.85, 0.0]) / len(gaza)
    return F, firmes


def _puno(X):
    """Solo del firme, con el chicote quieto."""
    return _tira(X, {0: 1.0}, range(len(X) - 3, len(X)))


def _turco(X):
    """Fuerte de un solo extremo, el chicote, con el otro quieto."""
    return _tira(X, {-1: 1.0}, [0])


RECETAS = {
    "mariposa-de-un-lado": Receta("mariposa-alpina", _mariposa, 230),
    "arnes-gaza-suelta": Receta("arnes-de-hombre", _arnes, 70),
    "espanol-de-un-lado": Receta("as-de-guia-espanol", _espanol, 200, afloja=40),
    "puno-solo-del-firme": Receta("puno-de-mono", _puno, 440, paso=5),
    "turco-de-una-vez": Receta("cabeza-de-turco", _turco, 45),
}


def partida(r: Receta) -> tuple[np.ndarray, float]:
    """La cuerda del paso del que se tira, la que ya se ve en el video. La cabeza de turco todavía no tiene poses del video, y
    va la de su anillo. En el puño, sin lo que falta por atar ni la mayor parte del firme, que sigue derecho por la mesa."""
    from .animar import poses_atado
    from .construir import construir
    from .fisica.asentar import separar
    from .spec import cargar
    m = construir(cargar(r.slug))
    if m.spec.slug == "cabeza-de-turco":
        p = m.pasos[-1]
        return separar(np.asarray(p.puntos, float), float(p.h)), float(p.h)
    p = poses_atado(m)[(r.paso or len(m.spec.pasos)) - 1]
    X, h = np.asarray(p.puntos, float), float(p.h)
    if r.slug == "puno-de-mono":
        X = X[:int(p.visible / h) - 6]
        cerca = np.linalg.norm(X[:, :2] - X[len(X) // 2:, :2].mean(axis=0), axis=1) < 11.0
        X = X[max(0, int(np.argmax(cerca)) - 40):]
    return X, h


def tira(r: Receta, cada_uno=None) -> tuple[np.ndarray, float]:
    """La cuerda con el error. `cada_uno`: una lista a la que se le agrega la de cada paso del motor."""
    from .fisica.asentar import asentar
    from .fisica.manos import Manos
    X, h = partida(r)
    todas = [X.copy()] if cada_uno is None else cada_uno
    if cada_uno is not None:
        todas.append(X.copy())
    una = ([0, len(X)], [1.0])
    F, fijos = r.manos(X)
    X = asentar(X, *una, Manos(np.asarray(sorted(fijos), int), F, None), memoria=False, roce=False, max_pasos=r.pasos,
                trayectoria=todas).X
    if r.afloja:
        X = asentar(X, *una, Manos(np.asarray([0, len(X) - 1], int), np.zeros_like(X), None), memoria=False,
                    max_pasos=r.afloja, trayectoria=todas).X
    return X, h


def main(nombres) -> None:
    from .otros import CUERDAS
    CUERDAS.mkdir(exist_ok=True)
    for nombre in nombres or RECETAS:
        r = RECETAS[nombre]
        X, _ = tira(r)
        k = np.unique([*range(0, len(X), CADA), len(X) - 1])
        np.savetxt(CUERDAS / f"{nombre}.txt", X[k], fmt="%.3f", encoding="utf-8", newline="\n",
                   header=f"{r.slug}: calculada con `python -m nudos.otros_tirados {nombre}`; no se edita a mano")
        print(nombre, len(k), "puntos", flush=True)


if __name__ == "__main__":
    import os
    os.environ["NUDOS_MOTOR"] = "1"
    main(sys.argv[1:])
