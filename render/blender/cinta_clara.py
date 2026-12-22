"""La cinta de la punta según la cuerda, en los videos de los 33: la crema lleva una azul marino y la negra, la blanca
(Gabriel, «C, azul marino», 22 dic). `aspecto.materiales` lee una sola cinta por lote («cinta»); con este módulo importado,
primero mira la del estilo de la cuerda en «cintas» y, si no está, usa la de siempre.

Lo importan video_ajustes.py (el estudio y la mesa) y luz_practica.py («En la práctica» y las escenas). Va aparte para no
cambiar aspecto.py, que está en la huella de los pilotos: los colores los pone nudos/armado.py, solo en los 33.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402

_materiales = asp.materiales


def materiales(a: dict, estilo: str, resaltado: str, sufijo: str = "") -> list:
    suya = a.get("cintas", {}).get(estilo)
    return _materiales({**a, "cinta": suya} if suya else a, estilo, resaltado, sufijo)


asp.materiales = materiales
