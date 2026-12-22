"""La pieza 3 de las escenas de los 33: levantar un cuerpo, como lo llevaría una mano.

La mano toma el cuerpo de un punto (`agarre`) y lo lleva por su camino: sube `sube` d y se corre `lado` d, con la
velocidad de una mano (empieza y termina despacio). El cuerpo cuelga de la mano: es un péndulo desde el agarre, con su
centro de masa a `largo` d debajo, y se queda atrás cuando la mano acelera de lado y se mece un poco cuando para, hasta
quedar quieto. Da la matriz del cuerpo en cada cuadro, sobre donde estaba.

Unidades: d (8 mm) y segundos.
"""
from __future__ import annotations

import math

import numpy as np

FPS = 60
G = 9.81 / 0.008        # d/s²: la gravedad
AMORTIGUA = 1.5         # 1/s: lo que se apaga el mecerse (un saco de tela, lleno)


def suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * x * (10 + x * (-15 + 6 * x))


def _giro(eje, a: float) -> np.ndarray:
    eje = np.asarray(eje, float) / np.linalg.norm(eje)
    K = np.array([[0, -eje[2], eje[1]], [eje[2], 0, -eje[0]], [-eje[1], eje[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def levantar(agarre, largo: float, sube: float, lado, segundos: float, quieto: float = 0.0,
             amortigua: float = AMORTIGUA, mece=(0.0, 0.0)) -> tuple[list[np.ndarray], dict]:
    """Las matrices del cuerpo (4 × 4, en cada cuadro, a 60 por segundo) mientras la mano lo sube en `segundos` y lo
    tiene `quieto` s más arriba; y las medidas: lo que subió, lo más que se inclinó (en grados), lo que se mece al
    final y cómo queda el péndulo (`mece`: su ángulo, en radianes, y su velocidad, alrededor de z × lado). `lado`: el
    vector (en d) de lo que la mano se corre de lado mientras sube. Con `mece`, el péndulo empieza así (sigue a otro
    tramo de la mano)."""
    agarre = np.asarray(agarre, float)
    lado = np.asarray(lado, float)
    n_sube = max(2, int(round(segundos * FPS)))
    n = n_sube + int(round(quieto * FPS))
    dt = 1.0 / FPS
    s = np.arange(n) / (n_sube - 1)
    w = suave(s)
    camino = agarre + w[:, None] * (sube * np.array([0.0, 0.0, 1.0]) + lado)
    # La aceleración de la mano, de lado: la que mece al cuerpo. Con diferencias de su camino.
    vel = np.gradient(camino, dt, axis=0)
    acc = np.gradient(vel, dt, axis=0)
    eje = np.cross([0.0, 0.0, 1.0], lado) if np.linalg.norm(lado) > 1e-9 else np.array([1.0, 0.0, 0.0])
    ux = np.cross(eje / np.linalg.norm(eje), [0.0, 0.0, 1.0])          # hacia donde va la mano, de lado
    th, om = (float(v) for v in mece)
    sub = 8
    out, angs = [], []
    for k in range(n):
        a_lat = float(acc[k] @ ux)
        a_sube = float(acc[k][2])
        for _ in range(sub):
            # El péndulo en el marco de la mano: la gravedad (más lo que acelera hacia arriba) lo endereza, y lo que
            # acelera de lado lo deja atrás. Con th > 0 (el giro alrededor de z × lado), el fondo queda hacia −lado.
            alfa = (-(G + a_sube) * math.sin(th) + a_lat * math.cos(th)) / largo - amortigua * om
            om += alfa * dt / sub
            th += om * dt / sub
        R = _giro(eje, th)
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = camino[k] - R @ agarre
        out.append(M)
        angs.append(abs(math.degrees(th)))
    medidas = {"sube": round(float(camino[-1][2] - agarre[2]), 2), "inclina": round(max(angs), 2),
               "mece_al_final": round(angs[-1], 3), "mece": (th, om)}
    return out, medidas
