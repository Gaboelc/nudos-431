"""Los cuadros de la prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md), en cualquier lugar. Corre dentro de
Blender 5.2, sin interfaz, y la llama nudos/prueba_luz.py:

    blender --background --factory-startup --python render/blender/prueba_luz.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py, con «relleno» en el aspecto de cada lugar (0: la luz de hoy). La luz la pone
luz_practica.py, la misma de los videos. Con «franja» en el lugar (un .npy), la franja de la foto de 16K sale de ahí y no de
la foto entera. El registro dice la memoria al armar, en el primer cuadro y al terminar.
"""
from __future__ import annotations

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lugares as LG  # noqa: E402
import luz_practica  # noqa: E402  (pone el relleno)
import seguidos as seg  # noqa: E402
import video_ajustes  # noqa: E402,F401  (pone en aspecto.motor el que lee «sin_temblor»)

U = LG.U
_armar, _franja = U.armar, luz_practica._franja


def memoria(etapa: str) -> None:
    """Lo que ocupa este Blender, en GB: ahora y lo más que ha ocupado."""
    import ctypes
    from ctypes import wintypes
    c = (ctypes.c_size_t * 9)()              # cb y los fallos van juntos en el primero
    ctypes.cast(c, ctypes.POINTER(wintypes.DWORD))[0] = ctypes.sizeof(c)
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), c, ctypes.sizeof(c))
    print(f"memoria: {etapa}: ocupa {c[2] / 2**30:.2f}, pico {c[1] / 2**30:.2f}", flush=True)


def primer_cuadro(*_):
    bpy.app.handlers.render_write.remove(primer_cuadro)
    memoria("el primer cuadro")


def franja():
    """La de siempre o, si el lote la trae ya sacada, esa: los mismos números sin abrir la foto entera."""
    ruta = U.S.lugar.get("franja")
    if not ruta:
        return _franja()
    px = np.load(ruta, mmap_mode="r")
    img = bpy.data.images.new("franja", px.shape[1], px.shape[0], alpha=False, float_buffer=True)
    img.pixels.foreach_set(px.ravel())
    img.update()
    return img


def armar(escena, a, lugar, carpeta):
    seg._PUESTAS.clear()        # las cuerdas del lugar anterior ya no están
    _armar(escena, a, lugar, carpeta)
    print(f"relleno {a.get('relleno', 0.0)} en {lugar['clave']}", flush=True)
    memoria("la escena armada")


U.armar, luz_practica._franja = armar, franja

if __name__ == "__main__":
    bpy.app.handlers.render_write.append(primer_cuadro)
    LG.escenas_del_lote()
    U.main()
    memoria("al terminar")
