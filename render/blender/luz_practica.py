"""La luz de relleno de «En la práctica» en los 33 (Gabriel, «C, relleno fuerte», 22 dic), sin tocar el sol. Al importarlo,
render/blender/utileria.py arma cada lugar con el «relleno» de su aspecto (0 o sin él: la luz de siempre). Lo importan
utileria_ajustes.py y la prueba (prueba_luz.py); la cuenta de la foto está en nudos/luz_practica.py. También sube la escena a
la tarjeta por partes antes del primer cuadro (`dibujar`), que no cambia la imagen y baja el pico de la memoria.

Va aparte para no cambiar utileria.py ni aspecto.py, que están en la huella de los pilotos (nudos/armado.CODIGO_PRACTICA):
este entra solo en la de los 33 (nudos/armado.CODIGO_PRACTICA_33).
"""
from __future__ import annotations

import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuerda_33  # noqa: E402,F401  (el naranja y la cinta de los 33: así las escenas los toman con la misma línea)
import por_partes  # noqa: E402
import utileria as U  # noqa: E402
from nudos.luz_practica import despejar, factores as cuenta  # noqa: E402

TOPE = 0.3      # del HDRI, lo más que cuenta como relleno: el cielo y las hojas, sin el sol
_mundo, _franja, _cielo, _armar, _dibujar = U.asp.mundo_campamento, U.franja, U.cielo, U.armar, U.seg.dibujar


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
        return cuenta(brillo, U.S.lugar["aspecto"]["relleno"])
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


# El pasto y las hierbas chicas; las hojas grandes del arroyo, no: ahí el brillo es de la hoja mojada.
PASTO = ("cesped", "atlas-", "grass_", "m-grass", "m-celandine", "m-dandelion")


def armar(escena, a, lugar, carpeta):
    """El lugar de siempre y, con «pasto_brillo» en su aspecto, el pasto con ese reflejo: a contraluz, el de siempre (0,3)
    deja las hojas casi blancas, y con cualquiera que no sea 0 pasa casi lo mismo (tasks/t/aspecto-videos.md)."""
    despejar(lugar["clave"], U.donde.ACOSTADAS, U.formas.MIRAN)
    _armar(escena, a, lugar, carpeta)
    # Desde dónde se mueve cada objeto (`movimientos`). `utileria.armar` lo guarda antes de que Blender calcule lo que se puso con
    # `location`: el asa de la taza que baja a la mesa quedaba en el suelo, en el centro del lugar. `matrix_basis` ya lo sabe.
    for nombre, obs in U.S.objetos.items():
        U.S.objetos[nombre] = [(ob, base if ob.parent else ob.matrix_basis.copy()) for ob, base in obs]
    if "pasto_brillo" not in a:
        return
    for m in bpy.data.materials:
        if m.name.startswith(PASTO) and m.node_tree is not None:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Specular IOR Level"].default_value = a["pasto_brillo"]


def dibujar(escena, trabajos, poner, nombre=str):
    """Los cuadros de siempre, con la escena ya en la tarjeta: sin esto, el primero sube todo junto, y a 1080 el perímetro no cabía
    en la memoria (tasks/t/aspecto-videos.md). Espera la primera tanda, que trae la cámara y la cuerda. Con «por_partes» en el
    lugar, el guion ya la subió al armarlo (render/blender/mece.py)."""
    if len(trabajos) and not U.S.lugar.get("por_partes"):
        n = por_partes.por_partes(escena, lambda: poner(trabajos[0]))
        print(f"en la tarjeta, en {n} partes", flush=True)
    _dibujar(escena, trabajos, poner, nombre)


U.asp.mundo_campamento, U.franja, U.cielo, U.armar, U.seg.dibujar = mundo, franja, cielo, armar, dibujar
