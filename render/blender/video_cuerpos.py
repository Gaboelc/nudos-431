"""Como render/blender/video_ajustes.py, con cuerpos que se mueven y no son de madera: el balde de la eslinga de barril.

`aspecto.anfitrion` anota qué cuerpo es cada malla solo en la madera y la testa; las demás salen de `escena.malla_generica`,
sin su nombre, y video.py no las encontraba para moverlas (la eslinga, 26 dic: «KeyError: 'balde'»). Va aparte para no
cambiar aspecto.py ni video_ajustes.py, que entran en la huella de los cuadros ya dibujados. La pide nudos/armado.py
(`guion`) solo cuando el lote trae uno de esos cuerpos.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402
import video_ajustes  # noqa: E402

_anfitrion = asp.anfitrion


def anfitrion(i, m, *resto, **claves):
    ob = _anfitrion(i, m, *resto, **claves)
    if m.get("cuerpo"):
        ob["cuerpo"] = m["cuerpo"]
    return ob


# `asp.entorno` llama a `anfitrion`, del mismo módulo: con esto, a este.
asp.anfitrion = anfitrion

if __name__ == "__main__":
    video_ajustes.video.main()
