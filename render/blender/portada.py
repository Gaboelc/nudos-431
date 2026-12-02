"""Dibuja en Blender la cuerda de la portada del libro (T11, la D2). Corre dentro de Blender 5.2,
sin interfaz, y la llama nudos/portada.py:

    blender --background --factory-startup --python render/blender/portada.py -- --lote <lote.json>

El lote trae la región de la página que se dibuja (x, y, ancho y alto en mm, con y hacia abajo),
el tamaño en píxeles, las muestras y, por cada tramo de cuerda, su malla (un npz con los cabos y
las hebras, en mm) y su color. La cuerda se apoya en una mesa que solo recibe sombras: el PNG
sale en RGBA, con la cuerda y su sombra sobre fondo transparente, para ponerlo sobre el azul.

La luz es la de las fichas (render/blender/escena.py): una de área grande arriba a la izquierda,
un relleno del otro lado y un cielo claro; aquí, un poco más rasante, para que marque el relieve
de los cabos y de sus hebras. Cámara ortográfica, desde arriba.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from escena import ajustes, gpu, hex_lineal, lineal, luz, material, vaciar  # noqa: E402


def material_cuerda(nombre, color_hex):
    """Algodón teñido: mate, con un poco de brillo de fibra (sheen) y de translucidez."""
    m, n, _ = material(nombre)
    bsdf = n.get("Principled BSDF")
    c = hex_lineal(color_hex)
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    bsdf.inputs["Roughness"].default_value = 0.78
    for nombre_in, valor in (("Sheen Weight", 0.6), ("Sheen Roughness", 0.45), ("Specular IOR Level", 0.35),
                             ("Subsurface Weight", 0.08)):
        if nombre_in in bsdf.inputs:
            bsdf.inputs[nombre_in].default_value = valor
    if "Sheen Tint" in bsdf.inputs:
        bsdf.inputs["Sheen Tint"].default_value = (*np.minimum(1, c * 1.4 + 0.2), 1)
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (0.3, 0.2, 0.1)
    return m


def tramo(k, datos):
    z = np.load(datos["malla"])
    V, F = z["vertices"].astype(np.float32), z["caras"].astype(np.int32)
    # De la página (y hacia abajo) a Blender (y hacia arriba).
    V = V * np.array([1, -1, 1], np.float32)
    malla = bpy.data.meshes.new(f"tramo-{k}")
    malla.vertices.add(len(V))
    malla.vertices.foreach_set("co", V.ravel())
    malla.loops.add(F.size)
    malla.loops.foreach_set("vertex_index", F[:, ::-1].ravel())   # el espejo en y da vuelta las caras
    malla.polygons.add(len(F))
    malla.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    malla.update(calc_edges=True)
    malla.polygons.foreach_set("use_smooth", np.ones(len(F), dtype=bool))
    malla.materials.append(material_cuerda(f"cuerda-{k}", datos["color"]))
    malla.validate()
    ob = bpy.data.objects.new(f"tramo-{k}", malla)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def mesa():
    bpy.ops.mesh.primitive_plane_add(size=2000, location=(108, -140, 0))
    ob = bpy.context.active_object
    ob.name = "mesa"
    ob.is_shadow_catcher = True


def luces(cx, cy, escala):
    # La misma luz que llega a la mesa en las fichas (escena.py: la energía sobre la distancia al
    # cuadrado), con la clave más baja y más chica, para que marque el relieve.
    k = escala ** 2
    luz("clave", (cx - 0.9 * escala, cy + 1.0 * escala, 1.25 * escala), (cx, cy, 0), 24 * k, 0.7 * escala)
    luz("relleno", (cx + 1.2 * escala, cy - 1.3 * escala, 0.9 * escala), (cx, cy, 0), 10.6 * k, 1.2 * escala)
    mundo = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = mundo
    try:
        mundo.use_nodes = True
    except AttributeError:
        pass
    fondo = mundo.node_tree.nodes.get("Background") or mundo.node_tree.nodes.new("ShaderNodeBackground")
    fondo.inputs["Color"].default_value = (*lineal((236, 241, 250)), 1)
    fondo.inputs["Strength"].default_value = 0.55


def camara(escena, x, y, w, h):
    datos = bpy.data.cameras.new("camara")
    datos.type = "ORTHO"
    datos.ortho_scale = max(w, h)
    datos.sensor_fit = "AUTO"
    datos.clip_start, datos.clip_end = 1, 1000
    cam = bpy.data.objects.new("camara", datos)
    escena.collection.objects.link(cam)
    cam.location = (x + w / 2, -(y + h / 2), 300)
    cam.rotation_euler = (0, 0, 0)
    escena.camera = cam


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--lote", required=True)
    args = ap.parse_args(argv)
    lote = json.loads(open(args.lote, encoding="utf-8").read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    dispositivo = gpu(escena)
    ajustes(escena, lote["ancho"], lote["alto"], lote.get("muestras", 256))
    inicio = time.time()
    vaciar()
    for k, t in enumerate(lote["tramos"]):
        tramo(k, t)
    mesa()
    x, y, w, h = lote["region"]
    luces(x + w / 2, -(y + h / 2), max(w, h, 60))
    camara(escena, x, y, w, h)
    escena.render.filepath = lote["salida"]
    bpy.ops.render.render(write_still=True)
    print(f"listo: {lote['salida']} en {time.time() - inicio:.1f} s con {dispositivo}", flush=True)


if __name__ == "__main__":
    main()
