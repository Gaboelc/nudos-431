"""La luz de relleno de «En la práctica» en los videos de los 33 (Gabriel, «C, relleno fuerte», 22 dic; tasks/t/aspecto-videos.md):
la cuenta de la foto con relleno. Solo usa numpy, porque también corre dentro de Blender (render/blender/luz_practica.py).

El relleno `k` es luz de cielo: a la sombra llega `1 + k` veces la luz de antes, y al sol casi la misma. Entra por dos lados,
porque el lugar tiene dos partes:
- los troncos, el toldo, las cuerdas y la utilería reciben más luz del cielo, sin tocar el sol;
- la loma, los árboles de atrás y el color del suelo son la foto del lugar, a la que ninguna luz le llega: ahí se
  multiplica lo que está a la sombra (`ganancia`). Multiplicar guarda su contraste; sumar es lo que la deja lechosa.
"""
from __future__ import annotations

import math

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


# Los nudos de los 33 que se atan acostados en la tierra, fuera de la mesa. Por lugar, sus nudos, y de cada uno: su sitio en
# planta (nudos/pasto.CUBRE cubre su cuerda en todos los pasos), hacia dónde mira la cámara y desde dónde. Sin esto, las
# matas les crecían delante y el suelo de cerca se quedaba sin césped fino. Van aquí porque nudos/pasto.py y nudos/escenas.py
# están en la huella de los pilotos, y por lugar, no por lote: un video se dibuja en pedazos y el pasto es el mismo en todos.
ACOSTADAS_33 = {
    "asta": ((((158.0, -279.0),), (158.0, -273.7), ((128.1, -290.9, 47.6), (135.6, -286.6, 36.6), (119.2, -296.1, 60.9), (121.1, -295.0, 58.1))),),
    "fogon": ((((-62.0, 326.0), (-64.0, 342.0)), (-59.5, 335.5), ((-113.1, 356.0, 37.7), (-98.6, 339.5, 26.2), (-129.1, 362.1, 49.8), (-116.9, 339.3, 42.1))),),
    "lena": (
        # El arnés: con luz, una hoja seca tapaba medio nudo (24 dic).
        (((130.0, -282.0),), (130.0, -282.5), ((85.0, -300.0, 40.0), (100.0, -292.0, 22.0), (71.5, -305.2, 51.4), (91.0, -294.8, 28.0))),
        # La vuelta de braza: una brizna borrosa tapaba el borde de abajo del nudo (24 dic). Las cámaras, al empezar y al
        # terminar la toma, porque derivan.
        (((51.0, 150.0), (47.0, 172.0)), (51.4, 150.3), ((-12.1, 110.2, 47.4), (-8.2, 104.6, 47.4), (20.0, 130.0, 25.0),
                                                         (21.1, 128.4, 25.0), (-18.5, 129.4, 43.2), (-17.6, 127.9, 43.2))),
    ),
    # El tensor ajustable, que se ata bajo junto a la estaca de adelante: el pasto tapaba un tercio de la cuerda al empezar (24 dic).
    "tienda": ((((137.5, -270.0), (138.0, -247.0)), (137.5, -272.0), ((94.9, -305.9, 28.0), (97.7, -309.1, 28.0), (111.2, -279.8, 16.8),
                                                                      (112.0, -269.5, 19.2), (110.9, -268.2, 19.2))),),
    "almacen": (
        # El adujado, en la tierra: el pasto tapaba una cuarta parte mientras se ata (24 dic).
        (((0.0, -40.0), (10.0, -40.0)), (0.0, -40.0), ((-57.8, -77.6, 59.9), (-55.6, -80.8, 59.9), (-15.8, -50.3, 53.7), (-15.2, -51.0, 53.7))),
        # Y su cuerda, cuando cae del gancho y queda regada: la tapaban el pasto y una hoja.
        (((10.0, -8.0), (33.0, -34.0)), (0.0, -30.0), ((-54.1, -102.0, 68.1), (-52.3, -103.4, 68.1))),
    ),
}
ANCHO = 29.0                  # grados: la mitad de lo que ve una cámara a lo ancho, como en nudos/escenas.MIRAN


def despejar(clave: str, acostadas: dict, miran: dict) -> None:
    """Suma a las tablas del pasto (nudos/pasto.ACOSTADAS y nudos/escenas.MIRAN) los nudos acostados de un lugar de los 33."""
    if clave not in ACOSTADAS_33 or clave in acostadas:
        return
    acostadas[clave] = tuple((x, y, camaras) for sitios, _, camaras in ACOSTADAS_33[clave] for x, y in sitios)
    miran[clave] = [*miran[clave], *((x, y, z, math.degrees(math.atan2(my - y, mx - x)), ANCHO)
                                     for _, (mx, my), camaras in ACOSTADAS_33[clave] for x, y, z in camaras)]
