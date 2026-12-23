"""Las telas que mueve el viento en las escenas de los 33 (nudos/telas33). Corre dentro de Blender 5.2, sin interfaz:

    blender --background --factory-startup --python render/blender/telas33.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py. En cada cuadro con «telas_motor» (`dibujo.en_el_lote`), la malla de esa tela se pone
con los vértices del motor; en los demás, como está en su lugar. Las caras y la uv no cambian: el dibujo de la tela (el tejido,
los ribetes, los dobleces) va pegado a ella.

Basta importarlo para que funcione, después de los otros ajustes de las 33. Va aparte de lugares.py, que solo usa.
"""
from __future__ import annotations

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lugares as LG  # noqa: E402

U = LG.U
_dibujar = U.seg.dibujar
QUIETAS: dict = {}       # de cada tela que se movió, sus vértices en su lugar y el archivo que muestra


def poner(nombre: str, ruta) -> None:
    """La tela `nombre` con los vértices de `ruta` o, sin ella, como en su lugar."""
    me = bpy.data.objects[nombre].data
    if nombre not in QUIETAS:
        V = np.empty(3 * len(me.vertices), np.float32)
        me.vertices.foreach_get("co", V)
        QUIETAS[nombre] = [V.reshape(-1, 3), None]
    quieta, puesta = QUIETAS[nombre]
    if ruta == puesta:
        return
    V = quieta if ruta is None else np.load(ruta).astype(np.float32)
    if V.shape != quieta.shape:
        raise RuntimeError(f"{nombre}: {len(quieta)} vértices en su lugar y {len(V)} en {ruta}")
    me.vertices.foreach_set("co", V.ravel())
    if "pliegue" in me.attributes:                       # lo hondo de los pliegues de la ropa depende de su forma
        F = np.empty(4 * len(me.polygons), np.int32)
        me.polygons.foreach_get("vertices", F)
        me.attributes["pliegue"].data.foreach_set("vector", LG._pliegues(V, F.reshape(-1, 4)).astype(np.float32).ravel())
    me.update()
    QUIETAS[nombre][1] = ruta


def dibujar(escena, trabajos, pone, *resto):
    def con_telas(t):
        suyas = t.get("telas_motor", {})
        for n in {*QUIETAS, *suyas}:            # las que ya se movieron y este cuadro no trae, a su lugar
            poner(n, suyas.get(n))
        pone(t)
    return _dibujar(escena, trabajos, con_telas, *resto)


U.seg.dibujar = dibujar

if __name__ == "__main__":
    LG.escenas_del_lote()
    U.main()
