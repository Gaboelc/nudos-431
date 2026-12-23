"""La cuerda de los videos de los 33 (Gabriel, 22 dic): el tramo resaltado con el naranja más vivo («La D») y la cinta de la
punta según la cuerda, la crema con una azul marino y la negra con la blanca («C, azul marino»). `aspecto.materiales` lee una
sola cinta por lote («cinta») y el naranja de nudos/trenza.py; con este módulo importado, mira antes el aspecto del lote:

- «cintas»: la cinta de cada estilo de cuerda; el que no está, la de siempre.
- «naranja»: los colores del tramo resaltado (claro, medio y oscuro). Sin él, el de siempre.

El brillo («B, menos brillo») no necesita nada de aquí: aspecto.py ya lo lee del lote.

Lo importan video_ajustes.py (el estudio y la mesa) y luz_practica.py («En la práctica» y las escenas). Va aparte para no
cambiar aspecto.py ni trenza.py, que están en la huella de los pilotos: los valores los pone nudos/armado.py, solo en los 33.
"""
from __future__ import annotations

import dataclasses
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402

_materiales = asp.materiales


def materiales(a: dict, estilo: str, resaltado: str, sufijo: str = "") -> list:
    suya = a.get("cintas", {}).get(estilo)
    if a.get("naranja"):
        # Con su nombre propio: aspecto.py guarda las texturas por estilo.
        vivo = resaltado + "-vivo"
        asp.tr.ESTILOS[vivo] = dataclasses.replace(asp.tr.ESTILOS[resaltado], **{k: tuple(v) for k, v in a["naranja"].items()})
        resaltado = vivo
    return _materiales({**a, "cinta": suya} if suya else a, estilo, resaltado, sufijo)


asp.materiales = materiales
