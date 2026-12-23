"""«En la práctica», como render/blender/utileria.py, con los ajustes que Gabriel eligió para ella en los 33 («Todos menos el
del trazado», 4 dic): el enfoque sin temblor, que pide el lote en «sin_temblor», y 24 muestras, en «muestras», que ya lee
`aspecto.motor`. El trazado de rayos se queda. Y con la luz de relleno («C, relleno fuerte», 22 dic), que pone luz_practica.py
con el «relleno» del aspecto. Las previas de los 33 también van con este guion, por la luz, sin los ajustes. Corre dentro de Blender 5.2, sin interfaz, y la llama nudos/armado.py:

    blender --background --factory-startup --python render/blender/utileria_ajustes.py -- --lote <lote.json>

El `motor` que lee «sin_temblor» (y «sin_trazado», que aquí no va) es el de video_ajustes.py, el del estudio y la mesa.
Va aparte para no cambiar render/blender/utileria.py ni render/blender/aspecto.py, que entran en la huella de los cuadros
de «En la práctica» de todos los nudos (nudos/armado.CODIGO_PRACTICA): este archivo, video_ajustes.py y luz_practica.py entran
solo en la de los 33 (nudos/armado.CODIGO_PRACTICA_33), y los tres pilotos, ya hechos, siguen con la suya.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import luz_practica  # noqa: E402,F401  (pone la luz de relleno en utileria)
import utileria  # noqa: E402
import video_ajustes  # noqa: E402,F401  (pone en aspecto.motor el que lee «sin_temblor»)

if __name__ == "__main__":
    utileria.main()
