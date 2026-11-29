"""La previa de «En la práctica» (T21e, `python -m nudos prueba-falla`): la cuerda, el toldo y la
utilería en Blender, cuadro por cuadro, para revisar el movimiento.

No es el render del video: ese es de T22b (render/blender/video.py), que todavía no dibuja telas.
Esta previa dibuja lo mínimo para ver lo que hace el motor: la cuerda como un tubo de un diámetro,
la cuerda quieta de la cumbrera hasta el árbol B y las de los lados del toldo como rectas, el toldo
(su malla en cada cuadro, de dos caras), los troncos y el poste como cilindros, la tierra y un cielo
parejo. EEVEE con pocas muestras.

Se corre así: blender --background --factory-startup --python previa_practica.py -- --lote lote.json

El lote dice `datos` (un .npz con `cuerda` (F, N, 3), `tela` (F, V, 3), `idx` (M, 3), `camara`
(F, 6): de dónde mira y a qué, y `lados` (F, 2, 3), las esquinas de los lados, con NaN mientras no
tienen cuerda), `b` (dónde termina la cumbrera), `poste_c` ((2, 3): adónde van las cuerdas de los
lados), `troncos` (x, y, radio, alto), `ancho`, `alto`, `muestras` y `salida` (la carpeta de los
PNG). Imprime «listo: f» al guardar cada cuadro.
"""
import json
import math
import sys

import bpy
import numpy as np
from mathutils import Vector


def _material(nombre, rgb, rugosidad=0.7, dos_caras=False):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rugosidad
    m.use_backface_culling = not dos_caras
    return m


def _objeto(nombre, datos, material=None):
    o = bpy.data.objects.new(nombre, datos)
    bpy.context.scene.collection.objects.link(o)
    if material is not None:
        o.data.materials.append(material)
    return o


def _cilindro(nombre, x, y, radio, alto, material, lados=48):
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    V = [(x + radio * math.cos(a), y + radio * math.sin(a), z) for z in (0.0, alto) for a in t]
    F = [(i, (i + 1) % lados, lados + (i + 1) % lados, lados + i) for i in range(lados)]
    F.append(tuple(range(lados, 2 * lados)))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(V, [], F)
    for p in me.polygons[:-1]:
        p.use_smooth = True
    return _objeto(nombre, me, material)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    lote = json.load(open(args[args.index("--lote") + 1], encoding="utf-8"))
    d = np.load(lote["datos"])
    cuerda, tela, idx, camara, lados = d["cuerda"], d["tela"], d["idx"], d["camara"], d["lados"]
    F, N = cuerda.shape[:2]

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
    o = _objeto("sol", sol)
    o.rotation_euler = (math.radians(48), 0.0, math.radians(-35))

    tierra = _material("tierra", (0.28, 0.25, 0.16), 0.95)
    me = bpy.data.meshes.new("tierra")
    me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)])
    _objeto("tierra", me, tierra)
    corteza = _material("corteza", (0.30, 0.22, 0.16), 0.9)
    for k, (x, y, r, alto) in enumerate(lote["troncos"]):
        _cilindro(f"tronco-{k}", x, y, r, alto, corteza)

    cuerda_mat = _material("cuerda", (0.90, 0.38, 0.06), 0.5)
    cu = bpy.data.curves.new("cuerda", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.5
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sim = cu.splines.new("POLY")
    sim.points.add(N - 1)
    quieta = cu.splines.new("POLY")
    quieta.points.add(1)
    lado_sp = []
    for _ in range(2):
        s = cu.splines.new("POLY")
        s.points.add(1)
        lado_sp.append(s)
    _objeto("cuerda", cu, cuerda_mat)

    lona = _material("lona", (0.74, 0.62, 0.42), 0.8, dos_caras=True)
    mt = bpy.data.meshes.new("toldo")
    mt.from_pydata(tela[0].astype(float).tolist(), [], idx.astype(int).tolist())
    for p in mt.polygons:
        p.use_smooth = True
    _objeto("toldo", mt, lona)

    cam = bpy.data.cameras.new("camara")
    cam.lens = 35
    cam.clip_start = 1.0
    cam.clip_end = 20000.0
    co = _objeto("camara", cam)
    esc.camera = co

    b = lote["b"]
    destinos = lote["poste_c"]
    for f in range(F):
        P = cuerda[f].astype(float)
        sim.points.foreach_set("co", np.column_stack([P, np.ones(N)]).ravel())
        quieta.points[0].co = (*P[0], 1.0)
        quieta.points[1].co = (*b, 1.0)
        for k in range(2):
            q = lados[f, k]
            if np.all(np.isfinite(q)):
                lado_sp[k].points[0].co = (*q.astype(float), 1.0)
                lado_sp[k].points[1].co = (*destinos[k], 1.0)
            else:
                # Sin cuerda todavía: escondida dentro de la tierra.
                lado_sp[k].points[0].co = (0.0, 0.0, -50.0, 1.0)
                lado_sp[k].points[1].co = (0.0, 0.1, -50.0, 1.0)
        mt.vertices.foreach_set("co", tela[f].astype(float).ravel())
        mt.update()
        de, a = Vector(camara[f, :3].astype(float)), Vector(camara[f, 3:].astype(float))
        co.location = de
        co.rotation_euler = (a - de).to_track_quat("-Z", "Y").to_euler()
        esc.render.filepath = f"{lote['salida']}/f{f:05d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"listo: {f}", flush=True)


if __name__ == "__main__":
    main()
