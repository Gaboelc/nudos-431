"""Los cuadros de un video, como render/blender/video.py, con los tres ajustes de la medida del 3 dic (Gabriel, «Sí, los
tres»): sin trazado de rayos y el enfoque sin temblor, que pide el lote en «sin_trazado» y «sin_temblor». Las 24 muestras
van en «muestras», que ya lee `aspecto.motor`. Corre dentro de Blender 5.2, sin interfaz, y la llama nudos/armado.py:

    blender --background --factory-startup --python render/blender/video_ajustes.py -- --lote <lote.json>

También dibuja, en todos los formatos, los nudos de los 33 con cuerda crema, por su cinta (cinta_clara.py).

Va aparte para no cambiar render/blender/aspecto.py, que entra en la huella de todos los cuadros (nudos/video.CODIGO_RENDER
y nudos/armado.CODIGO_PRACTICA): este archivo entra solo en la de los que llevan los tres ajustes (nudos/armado._base), y
los tres pilotos, ya hechos, siguen con su huella y con su sello.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402
import cinta_clara  # noqa: E402,F401  (la cinta de la cuerda crema)
import video  # noqa: E402

_motor = asp.motor


def motor(escena, nombre, aj):
    out = _motor(escena, nombre, aj)
    if nombre != "CYCLES":
        escena.eevee.use_raytracing = not aj.get("sin_trazado", False)
        escena.eevee.use_bokeh_jittered = not aj.get("sin_temblor", False)
    return out


# video.py llama a `asp.motor`, del mismo módulo: con esto, a este.
asp.motor = motor

if __name__ == "__main__":
    video.main()
