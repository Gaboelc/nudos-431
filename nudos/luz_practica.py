"""La luz de relleno de «En la práctica» en los videos de los 33 (Gabriel, «C, relleno fuerte», 22 dic; tasks/t/aspecto-videos.md):
la cuenta de la foto con relleno. Solo usa numpy, porque también corre dentro de Blender (render/blender/luz_practica.py).

El relleno `k` es luz de cielo: a la sombra llega `1 + k` veces la luz de antes, y al sol casi la misma. Entra por dos lados,
porque el lugar tiene dos partes:
- los troncos, el toldo, las cuerdas y la utilería reciben más luz del cielo, sin tocar el sol;
- la loma, los árboles de atrás y el color del suelo son la foto del lugar, a la que ninguna luz le llega: ahí se
  multiplica lo que está a la sombra (`ganancia`). Multiplicar guarda su contraste; sumar es lo que la deja lechosa.
"""
from __future__ import annotations

import numpy as np

SOMBRA, SOL = 0.015, 0.08     # el brillo de la foto (lineal): hasta aquí es sombra y desde aquí es sol
VELO = (15.0, 50.0)           # grados desde el sol: hasta aquí la foto queda como está y desde aquí lleva todo el relleno
VENTANA, SUAVE = 12, 0.15     # px de la foto en 4K y contraste (en logaritmo, al cuadrado) que se toma por una misma luz


def media(x: np.ndarray, n: int) -> np.ndarray:
    """El promedio de cada pixel con sus vecinos, en un cuadrado de `2n + 1` px."""
    for eje in (0, 1):
        t = x.shape[eje]
        s = np.concatenate([np.zeros_like(np.take(x, [0], eje)), np.cumsum(x, eje)], eje)
        a, b = np.clip(np.arange(t) - n, 0, t), np.clip(np.arange(t) + n + 1, 0, t)
        forma = (-1, 1) if eje == 0 else (1, -1)
        x = (np.take(s, b, eje) - np.take(s, a, eje)) / (b - a).reshape(forma)
    return x


def ganancia(brillo: np.ndarray, k: float) -> np.ndarray:
    """Por cuánto se multiplica cada pixel de la foto: `1 + k` a la sombra y 1 al sol y en el cielo. La sombra se busca en la
    luz de alrededor sin cruzar los bordes (un filtro guiado), así las hojas guardan su contraste y no queda un halo."""
    x = np.log(np.maximum(brillo.astype(np.float64), 1e-5))
    m = media(x, VENTANA)
    v = media(x * x, VENTANA) - m * m
    a = v / (v + SUAVE)
    luz = media(a, VENTANA) * x + media((1.0 - a) * m, VENTANA)
    t = np.clip((luz - np.log(SOMBRA)) / (np.log(SOL) - np.log(SOMBRA)), 0.0, 1.0)
    return (1.0 + k * (1.0 - t * t * (3.0 - 2.0 * t))).astype(np.float32)


def lejos_del_sol(brillo: np.ndarray) -> np.ndarray:
    """Cuánto del relleno va en cada pixel de la foto entera: nada cerca del sol y todo lejos (VELO). La lente ya dejó ahí un
    velo claro sobre los árboles, que no es sombra: con relleno, se ven lavados."""
    alto, ancho = brillo.shape
    i, j = np.unravel_index(np.argmax(brillo), brillo.shape)
    elev = (np.arange(alto) + 0.5) / alto * np.pi - np.pi / 2
    giro = (np.arange(ancho) - j) / ancho * 2 * np.pi
    c = np.sin(elev)[:, None] * np.sin(elev[i]) + np.cos(elev)[:, None] * np.cos(elev[i]) * np.cos(giro)
    t = np.clip((np.degrees(np.arccos(np.clip(c, -1.0, 1.0))) - VELO[0]) / (VELO[1] - VELO[0]), 0.0, 1.0)
    return (t * t * (3.0 - 2.0 * t)).astype(np.float32)


def factores(brillo: np.ndarray, k: float) -> np.ndarray:
    """La `ganancia` de la foto entera, sin relleno cerca del sol."""
    return 1.0 + (ganancia(brillo, k) - 1.0) * lejos_del_sol(brillo)
