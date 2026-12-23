"""Las escenas de los 33 con viento: el pasto que se mece (mece.py) y las telas que se mueven (telas33.py). Corre dentro de
Blender 5.2, sin interfaz, y lo llama nudos/escenas33/dibujo.py cuando el lote trae una de las dos cosas (`mece33.guion`):

    blender --background --factory-startup --python render/blender/viento33.py -- --lote <lote.json>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mece  # noqa: E402  (con los ajustes y la luz de los 33)
import telas33  # noqa: E402,F401  (después de mece.py: sus telas se ponen antes de cada cuadro)

if __name__ == "__main__":
    mece.LG.escenas_del_lote()
    mece.U.main()
