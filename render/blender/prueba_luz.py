"""Los cuadros de la prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md), en cualquier lugar. Corre dentro de
Blender 5.2, sin interfaz, y la llama nudos/prueba_luz.py:

    blender --background --factory-startup --python render/blender/prueba_luz.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py, con «relleno» en el aspecto de cada lugar (0: la luz de hoy). La luz la pone
luz_practica.py, la misma de los videos. Con «franja» en el lugar (un .npy), la franja de la foto de 16K sale de ahí y no de
la foto entera; y con «por_partes», la escena sube a la tarjeta de a poco (`por_partes`). El registro dice la memoria al
armar, en el primer cuadro y al terminar.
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
PARTE = 350.0        # MB nuevos, entre mallas y fotos, en cada parte de `por_partes`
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


def _fotos(arbol, vistos: set) -> set:
    """Las fotos de un árbol de nodos, con las de sus grupos."""
    if arbol is None or arbol in vistos:
        return set()
    vistos.add(arbol)
    out = {n.image for n in arbol.nodes if getattr(n, "image", None)}
    return out.union(*(_fotos(n.node_tree, vistos) for n in arbol.nodes if n.type == "GROUP"))


def por_partes(escena, a, lugar) -> None:
    """Antes del primer cuadro, cuadritos de 64 × 36 que van sumando objetos, el primero solo con el cielo. En el primer cuadro
    Blender sube a la tarjeta todas las mallas y las fotos juntas, y la copia, que ocupa unos 4 GB mientras tanto, no cabía en
    la memoria. La imagen no cambia (tasks/t/aspecto-videos.md)."""
    r, ee = escena.render, escena.eevee
    antes = r.resolution_x, r.resolution_y, ee.taa_render_samples
    U.camara(escena, lugar["cuadros"]["trabajos"][0]["camara"], a)
    obs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render]
    obs.sort(key=lambda o: (o.active_material.name if o.active_material else "", o.data.name))
    mallas, fotos, tandas, peso = set(), set(), [[]], 0.0
    for o in obs:
        nuevas = set().union(*(_fotos(m.node_tree, set()) for m in o.data.materials if m)) - fotos
        w = sum(i.size[0] * i.size[1] * (16 if i.is_float else 4) for i in nuevas) / 2**20
        if o.data not in mallas:
            w += len(o.data.loops) * 80 / 2**20          # unos 80 bytes por esquina, con las fibras de la cuerda
        if not tandas[-1] or peso + w > PARTE:
            tandas.append([])
            peso = 0.0
        tandas[-1].append(o)
        peso += w
        mallas.add(o.data)
        fotos |= nuevas
        o.hide_render = True
    r.resolution_x, r.resolution_y, ee.taa_render_samples = 64, 36, 1
    for tanda in tandas:
        for o in tanda:
            o.hide_render = False
        bpy.ops.render.render()
    r.resolution_x, r.resolution_y, ee.taa_render_samples = antes
    memoria(f"la escena en la tarjeta, en {len(tandas)} partes")


def armar(escena, a, lugar, carpeta):
    seg._PUESTAS.clear()        # las cuerdas del lugar anterior ya no están
    _armar(escena, a, lugar, carpeta)
    print(f"relleno {a.get('relleno', 0.0)} en {lugar['clave']}", flush=True)
    memoria("la escena armada")
    if lugar.get("por_partes"):
        por_partes(escena, a, lugar)


U.armar, luz_practica._franja = armar, franja

if __name__ == "__main__":
    bpy.app.handlers.render_write.append(primer_cuadro)
    LG.escenas_del_lote()
    U.main()
    memoria("al terminar")
