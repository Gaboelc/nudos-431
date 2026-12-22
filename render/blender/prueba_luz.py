"""Los cuadros de la prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md): un lugar con más luz de relleno, sin
tocar el sol. Corre dentro de Blender 5.2, sin interfaz, y la llama nudos/prueba_luz.py:

    blender --background --factory-startup --python render/blender/prueba_luz.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py, con «relleno» en el aspecto de cada lugar (0: la luz de hoy). No cambia
render/blender/aspecto.py ni utileria.py, que están en la huella de los cuadros: les pone encima lo suyo.
"""
from __future__ import annotations

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lugares as LG  # noqa: E402
import seguidos as seg  # noqa: E402
import video_ajustes  # noqa: E402,F401  (pone en aspecto.motor el que lee «sin_temblor»)
from nudos.prueba_luz import ganancia, lejos_del_sol  # noqa: E402

U = LG.U
TOPE = 0.3      # del HDRI, lo más que cuenta como relleno: el cielo y las hojas, sin el sol
_mundo, _franja, _cielo, _armar = U.asp.mundo_campamento, U.franja, U.cielo, U.armar


def mundo(l, a, hdri):
    """El mundo de siempre, más `relleno` veces la luz del HDRI sin su sol. La calibración del suelo ya la cuenta, así que el
    suelo sigue del color de la foto."""
    _mundo(l, a, hdri)
    k = a.get("relleno", 0.0)
    if not k:
        return
    arbol = bpy.context.scene.world.node_tree
    n, li = arbol.nodes, arbol.links
    for fondo in [x for x in n if x.type == "BACKGROUND"]:
        color = fondo.inputs["Color"].links[0].from_socket
        tope = n.new("ShaderNodeVectorMath")
        tope.operation = "MINIMUM"
        tope.inputs[1].default_value = (TOPE,) * 3
        li.new(color, tope.inputs[0])
        suma = n.new("ShaderNodeVectorMath")
        suma.operation = "MULTIPLY_ADD"
        li.new(tope.outputs[0], suma.inputs[0])
        suma.inputs[1].default_value = (k,) * 3
        li.new(color, suma.inputs[2])
        li.new(suma.outputs[0], fondo.inputs["Color"])


def pixeles(img) -> np.ndarray:
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)


def factores() -> np.ndarray:
    """La ganancia de la foto en 4K (la fila 0 es la de abajo)."""
    def hacer():
        brillo = pixeles(_cielo())[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        return 1.0 + (ganancia(brillo, U.S.lugar["aspecto"]["relleno"]) - 1.0) * lejos_del_sol(brillo)
    return U.mat("ganancia", hacer)


def nueva(nombre: str, px: np.ndarray):
    img = bpy.data.images.new(nombre, px.shape[1], px.shape[0], alpha=False, float_buffer=True)
    img.pixels.foreach_set(px.ravel())
    img.update()
    return img


def cielo_claro():
    px = pixeles(_cielo())
    px[..., :3] *= factores()[..., None]
    return nueva("cielo-claro", px)


def franja():
    """La franja de la foto en 16K, por la ganancia de la de 4K puesta a su tamaño."""
    img = _franja()
    if not U.S.lugar["aspecto"].get("relleno"):
        return img
    px, g = pixeles(img), factores()
    bpy.data.images.remove(img)
    alto, ancho = px.shape[:2]
    abajo, arriba = ((x + 90.0) / 180.0 * g.shape[0] for x in U.formas.FRANJA)
    filas = np.clip(abajo + (np.arange(alto) + 0.5) / alto * (arriba - abajo) - 0.5, 0, g.shape[0] - 1.001)
    columnas = (np.arange(ancho) + 0.5) / ancho * g.shape[1] - 0.5
    for y, f in enumerate(filas):
        i = int(f)
        fila = g[i] * (1 - (f - i)) + g[i + 1] * (f - i)
        px[y, :, :3] *= np.interp(columnas, np.arange(g.shape[1]), fila)[:, None]
    return nueva("franja", px)


def cielo():
    """La foto con la que se pinta el suelo de cerca. La luz sigue saliendo de la de siempre."""
    return U.mat("cielo-claro", cielo_claro) if U.S.lugar["aspecto"].get("relleno") else _cielo()


def armar(escena, a, lugar, carpeta):
    seg._PUESTAS.clear()        # las cuerdas del lugar anterior ya no están
    _armar(escena, a, lugar, carpeta)
    print(f"relleno {a.get('relleno', 0.0)} en {lugar['clave']}", flush=True)


U.asp.mundo_campamento, U.franja, U.cielo, U.armar = mundo, franja, cielo, armar

if __name__ == "__main__":
    LG.escenas_del_lote()
    U.main()
