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


# El pasto bajo de alrededor de esos nudos (24 dic). Las reglas de nudos/pasto.py no dejan crecer nada pegado al nudo ni en el
# camino a la cámara, y con varias cámaras eso era un claro con borde. Ahí va un césped tupido, más bajo que la cuerda (1 d),
# que sube poco a poco hasta el de siempre.
PISO = 1.15                   # d: la brizna más larga junto al nudo. Doblada, ninguna pasa de 8 mm, lo que mide la cuerda
SUBE = 2.2                    # la brizna crece 1 d por cada tantos que se aleja del nudo o del camino a la cámara
TUPIDO = 2.0                  # matas por d², donde más bajo va
HASTA, CERCA = 6.5, 150.0     # d: hasta qué largo se siembra, cada vez más ralo, y a qué distancia de la cámara


def alto_del_pasto(pasto, clave: str, x, y) -> np.ndarray:
    """Hasta qué alto (d) puede crecer el pasto en cada punto para que suba poco a poco: nunca más de lo que deja
    `pasto.limite` con una brizna, salvo el césped bajo de PISO."""
    n = np.ones(len(x))
    return np.maximum(pasto.limite(clave, x, y, n, SUBE * n), PISO)


def _bajo(pasto, escenas, clave: str, miran, excluir):
    """Las matas del césped bajo, como las que da `escenas.matas`: nivel, pie, tamaño, lo seco y si las recorta `limite` (no)."""
    rng = np.random.default_rng((pasto.SEMILLA, 13))
    cam = np.asarray(miran, float)
    sitios = np.array([(x, y) for x, y, _ in pasto.ACOSTADAS[clave]], float)
    a, b = sitios.min(0) - CERCA, sitios.max(0) + CERCA
    n = int(TUPIDO * np.prod(b - a))
    x, y, azar, tam = rng.uniform(a[0], b[0], n), rng.uniform(a[1], b[1], n), rng.uniform(0, 1, n), rng.uniform(0.75, 1.0, n)
    ok = escenas.distancia([tuple(c) for c in cam], x, y) < CERCA
    x, y, azar, tam = x[ok], y[ok], azar[ok], tam[ok]
    alto = alto_del_pasto(pasto, clave, x, y)
    # Cuanto más alto, menos matas hacen falta; donde llega el de siempre, ninguna.
    ok = (alto < HASTA) & (azar < PISO / alto * (1 - pasto.suave(alto, PISO, HASTA)))
    ok &= pasto.libres(x, y, excluir) & ~pasto.tapado(clave, x, y, 0.4)
    x, y, alto = x[ok], y[ok], alto[ok] * tam[ok]
    return 1, x, y, alto / escenas.LARGO[1], pasto.suave(pasto.ondas(x, y, 29, 0.02, 6), 0.1, 0.8), np.zeros(len(x), bool)


def _sembrar(pasto, escenas) -> None:
    """Cambia, en los lugares de ACOSTADAS_33 y en ningún otro, las matas de `escenas` y las de `pasto`. Va aquí porque esos dos
    archivos están en la huella de los pilotos."""
    if getattr(escenas.matas, "bajo", False):
        return
    cesped, fotos = escenas.matas, pasto.pasto

    def matas(clave, miran, excluir, semilla: int = 431):
        partes = cesped(clave, miran, excluir, semilla)
        if clave not in ACOSTADAS_33 or clave not in pasto.ACOSTADAS:
            return partes
        partes = [(k, x, y, np.minimum(tam, alto_del_pasto(pasto, clave, x, y) / escenas.LARGO[1]), seca, ojo)
                  for k, x, y, tam, seca, ojo in partes]
        return [*partes, _bajo(pasto, escenas, clave, miran, excluir)]

    def de_foto(clave, hierba, R, excluir, pesos, medidas, **mas):
        m = fotos(clave, hierba, R, excluir, pesos, medidas, **mas)
        if clave not in ACOSTADAS_33 or clave not in pasto.ACOSTADAS:
            return m
        alto = np.asarray(medidas, float)[m["cual"], 0]
        tam = np.minimum(m["tam"], alto_del_pasto(pasto, clave, m["pos"][:, 0], m["pos"][:, 1]) / alto)
        ok = tam * alto > pasto.BAJA
        return {**{k: v[ok] for k, v in m.items()}, "tam": tam[ok].astype(np.float32)}

    matas.bajo = True
    escenas.matas, pasto.pasto = matas, de_foto


def despejar(clave: str, acostadas: dict, miran: dict) -> None:
    """Suma a las tablas del pasto (nudos/pasto.ACOSTADAS y nudos/escenas.MIRAN) los nudos acostados de un lugar de los 33."""
    if clave not in ACOSTADAS_33 or clave in acostadas:
        return
    from . import escenas, pasto
    _sembrar(pasto, escenas)
    acostadas[clave] = tuple((x, y, camaras) for sitios, _, camaras in ACOSTADAS_33[clave] for x, y in sitios)
    miran[clave] = [*miran[clave], *((x, y, z, math.degrees(math.atan2(my - y, mx - x)), ANCHO)
                                     for _, (mx, my), camaras in ACOSTADAS_33[clave] for x, y, z in camaras)]
