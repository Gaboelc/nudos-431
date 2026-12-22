"""La previa de una escena con cuerdas y cuerpos que se mueven (T21e, `python -m nudos prueba-falla`):
la repisa de la eslinga y las fallas con la tabla o el palo, para revisar el movimiento. No es el
render del video (el de T22b): cada cuerda es un tubo de un diámetro, y los cuerpos, cilindros y
cajas. EEVEE con pocas muestras.

Se corre así: blender --background --factory-startup --python previa_escena.py -- --lote lote.json

El lote dice `datos` (un .npz con `cuerda-k` (T, N, 3), `cual-k` (F,), el cuadro de la cuerda que se ve
en cada cuadro de la escena, o −1 si ninguno, `matriz-k` (F, 4, 4), `objeto-k` (F, 4, 4) y `camara`
(F, 6): de dónde mira y a qué), cuántas `cuerdas`, los `objetos` (un cilindro de `a` a `b` con radio
`r`, o una caja con su `centro` y sus `medio` lados, y su `color`), `ancho`, `alto`, `muestras` y
`salida`; y, si la previa va con la lente del video, `fov` (en grados, a lo alto). Imprime «listo: f» al guardar cada cuadro.
"""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector


def _material(nombre, rgb, rugosidad=0.7):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rugosidad
    return m


def _objeto(nombre, datos, material=None):
    o = bpy.data.objects.new(nombre, datos)
    bpy.context.scene.collection.objects.link(o)
    if material is not None:
        o.data.materials.append(material)
    return o


def _cilindro(nombre, a, b, r, material, lados=48):
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = b - a
    w = w / np.linalg.norm(w)
    u = np.cross(w, [0.0, 0.0, 1.0] if abs(w[2]) < 0.9 else [1.0, 0.0, 0.0])
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    anillo = np.outer(np.cos(t), u) + np.outer(np.sin(t), v)
    V = np.vstack([a + r * anillo, b + r * anillo])
    F = [(i, (i + 1) % lados, lados + (i + 1) % lados, lados + i) for i in range(lados)]
    F += [tuple(range(lados))[::-1], tuple(range(lados, 2 * lados))]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V.tolist(), [], F)
    for p in me.polygons[:lados]:
        p.use_smooth = True
    return _objeto(nombre, me, material)


def _caja(nombre, centro, medio, material):
    c, m = np.asarray(centro, float), np.asarray(medio, float)
    V = [(c + m * [sx, sy, sz]).tolist() for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V, [], F)
    ob = _objeto(nombre, me, material)
    canto = ob.modifiers.new("canto", "BEVEL")
    canto.width, canto.segments = 0.45, 4
    return ob


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    lote = json.load(open(args[args.index("--lote") + 1], encoding="utf-8"))
    d = np.load(lote["datos"])
    camara = d["camara"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    esc = bpy.context.scene
    esc.render.engine = "BLENDER_EEVEE"
    esc.eevee.taa_render_samples = int(lote.get("muestras", 16))
    esc.render.resolution_x, esc.render.resolution_y = int(lote["ancho"]), int(lote["alto"])
    esc.render.image_settings.file_format = "PNG"
    esc.view_settings.view_transform = "Standard"
    mundo = bpy.data.worlds.new("cielo")
    esc.world = mundo
    mundo.use_nodes = True
    fondo = mundo.node_tree.nodes["Background"]
    fondo.inputs[0].default_value = (0.62, 0.74, 0.88, 1.0)
    fondo.inputs[1].default_value = 0.9
    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy = 3.0
    sol.angle = math.radians(3)
    _objeto("sol", sol).rotation_euler = (math.radians(48), 0.0, math.radians(-35))
    me = bpy.data.meshes.new("tierra")
    me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)])
    _objeto("tierra", me, _material("tierra", (0.28, 0.25, 0.16), 0.95))

    piezas = []
    for k, o in enumerate(lote["objetos"]):
        mat = _material(f"material-{k}", o["color"], 0.75)
        ob = (_cilindro(f"objeto-{k}", o["a"], o["b"], o["r"], mat) if o["tipo"] == "cilindro"
              else _caja(f"objeto-{k}", o["centro"], o["medio"], mat))
        piezas.append((ob, d[f"objeto-{k}"]))
    color = _material("cuerda", (0.90, 0.38, 0.06), 0.5)
    cuerdas = []
    for k in range(int(lote["cuerdas"])):
        cu = bpy.data.curves.new(f"cuerda-{k}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.5
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        cuerdas.append([_objeto(f"cuerda-{k}", cu, color), cu, d[f"cuerda-{k}"], d[f"cual-{k}"], d[f"matriz-{k}"], None])

    cam = bpy.data.cameras.new("camara")
    cam.lens = 35
    if "fov" in lote:                       # la lente del video (en grados, a lo alto), como en utileria.py
        cam.sensor_fit = "VERTICAL"
        cam.angle_y = math.radians(lote["fov"])
    cam.clip_start = 1.0
    cam.clip_end = 20000.0
    co = _objeto("camara", cam)
    esc.camera = co
    for f in range(len(camara)):
        for ob, M in piezas:
            ob.matrix_world = Matrix(M[f].astype(float).tolist())
        for c in cuerdas:
            ob, cu, X, cual, M, visto = c
            i = int(cual[f])
            ob.hide_render = i < 0
            if i < 0:
                continue
            if visto != i:
                P = X[i].astype(float)
                if not cu.splines:
                    cu.splines.new("POLY").points.add(len(P) - 1)
                cu.splines[0].points.foreach_set("co", np.column_stack([P, np.ones(len(P))]).ravel())
                cu.update_tag()
                c[5] = i
            ob.matrix_world = Matrix(M[f].astype(float).tolist())
        de, a = Vector(camara[f, :3].astype(float)), Vector(camara[f, 3:].astype(float))
        co.location = de
        co.rotation_euler = (a - de).to_track_quat("-Z", "Y").to_euler()
        esc.render.filepath = f"{lote['salida']}/f{f:05d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"listo: {f}", flush=True)


if __name__ == "__main__":
    main()
