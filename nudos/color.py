"""El color del video: un revelado que va en la composición, sobre los cuadros ya dibujados.

Gabriel lo eligió a ciegas, entre seis, el 30 de noviembre («Con los luts, elijo A»). Es un cubo de
color, `config/color/tarde.cube`, que lleva la imagen de Blender (AgX, «Base Contrast», en sRGB) a la
de una película de fotos impresa en papel. Va antes de la viñeta, el grano, el vidrio y las tarjetas:
las tarjetas, la ✓ y la ✗ conservan su color.

No está en la huella de ningún cuadro: cambiarlo vuelve a componer los tramos, sin dibujar nada. Por
eso no va en `nudos/aspecto.py`, que sí está en la de «En la práctica». Ojo con el 4K: sus cuadros se
borran al componer cada tramo, así que cambiar el color después sí los vuelve a dibujar.

`NUDOS_COLOR=no` lo apaga, para comparar: los tramos con el color y sin él tienen su propia huella, y
conviven. Cómo se hizo el cubo está en `tasks/t/librerias.md`.
"""
from __future__ import annotations

import hashlib
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from . import RAIZ

CUBO = RAIZ / "config" / "color" / "tarde.cube"
APAGADO = ("no", "0")


class ColorError(RuntimeError):
    """El cubo de color no está o no se puede leer."""


def puesto() -> bool:
    """Si el video lleva el color (`NUDOS_COLOR=no` lo apaga)."""
    return os.environ.get("NUDOS_COLOR", "").strip().lower() not in APAGADO


@lru_cache(maxsize=4)
def leer(ruta: Path = CUBO) -> np.ndarray:
    """La tabla de un .cube: (n, n, n, 3), con el azul en el primer eje y el rojo en el tercero."""
    if not Path(ruta).exists():
        raise ColorError(f"falta {ruta}: el color del video (NUDOS_COLOR=no arma el video sin él)")
    n, filas = 0, []
    for linea in Path(ruta).read_text(encoding="ascii").splitlines():
        if linea.startswith("LUT_3D_SIZE"):
            n = int(linea.split()[1])
        elif linea[:1].isdigit():
            filas.append(linea)
    tabla = np.array(" ".join(filas).split(), np.float64)
    if n < 2 or tabla.size != 3 * n ** 3:
        raise ColorError(f"{ruta} no es un cubo de color entero: {tabla.size // 3} colores de {n}³")
    return tabla.reshape(n, n, n, 3)


@lru_cache(maxsize=1)
def _filtro() -> ImageFilter.Color3DLUT:
    t = leer()
    return ImageFilter.Color3DLUT(t.shape[0], t.ravel().tolist())


@lru_cache(maxsize=1)
def _sello() -> str:
    leer()
    return hashlib.sha256(CUBO.read_bytes()).hexdigest()[:16]


def huella() -> str:
    """Lo que cambia con el color, para la huella de lo compuesto."""
    return _sello() if puesto() else "sin color"


def revelar(im: Image.Image) -> Image.Image:
    """La imagen con el color del video (RGB), o tal cual si está apagado."""
    return im.filter(_filtro()) if puesto() else im
