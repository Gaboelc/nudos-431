"""Los cuadros de la prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md), en cualquier lugar. Corre dentro de
Blender 5.2, sin interfaz, y la llama nudos/prueba_luz.py:

    blender --background --factory-startup --python render/blender/prueba_luz.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py, con «relleno» en el aspecto de cada lugar (0: la luz de hoy). La luz la pone
luz_practica.py, la misma de los videos.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lugares as LG  # noqa: E402
import luz_practica  # noqa: E402,F401  (pone el relleno)
import seguidos as seg  # noqa: E402
import video_ajustes  # noqa: E402,F401  (pone en aspecto.motor el que lee «sin_temblor»)

U = LG.U
_armar = U.armar


def armar(escena, a, lugar, carpeta):
    seg._PUESTAS.clear()        # las cuerdas del lugar anterior ya no están
    _armar(escena, a, lugar, carpeta)
    print(f"relleno {a.get('relleno', 0.0)} en {lugar['clave']}", flush=True)


U.armar = armar

if __name__ == "__main__":
    LG.escenas_del_lote()
    U.main()
