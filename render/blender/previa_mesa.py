"""La previa de la mesa del amarre cuadrado (T21e, `python -m nudos prueba-falla amarre-cuadrado`):
los palos, el tablero, las ollas y el amarre de cada junta, cuadro por cuadro, para revisar el
movimiento. No es el render del video (el de T22b); dibuja lo mínimo: los palos y las tablas como
cilindros, las ollas y la taza como cilindros bajos, cada amarre como un tubo de un diámetro, la
tierra y un cielo parejo. EEVEE con pocas muestras.

Se corre así: blender --background --factory-startup --python previa_mesa.py -- --lote lote.json

El lote dice `datos` (un .npz con `cuerda` (T, N, 3): los cuadros del amarre en el marco de la
ficha; `vistos` (T,): cuántos nodos se ven en cada uno; `juntas` (F, J, 4, 4) y `atado` (F, J): la
matriz de cada junta y el cuadro del amarre que muestra, −1 si todavía no; `objetos` (F, K, 4, 4): la
matriz de cada objeto sobre su lugar; y `camara` (F, 6): de dónde mira y a qué), `objetos` (cada uno
con su tipo y su lugar: los palos de `a` a `b` con su radio; las ollas en `en`, con su radio y su
alto), `ancho`, `alto`, `muestras` y `salida`. Imprime «listo: f» al guardar cada cuadro.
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


def _cilindro(nombre, a, b, r, material, lados=32):
    """Un cilindro de a a b (en su lugar final), con tapas."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = b - a
    L = float(np.linalg.norm(w))
    w = w / L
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


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    lote = json.load(open(args[args.index("--lote") + 1], encoding="utf-8"))
    d = np.load(lote["datos"])
    cuerda, vistos, juntas, atado, objetos, camara = (d["cuerda"], d["vistos"], d["juntas"], d["atado"],
                                                       d["objetos"], d["camara"])
    F, J = atado.shape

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
    tierra = _material("tierra", (0.28, 0.25, 0.16), 0.95)
    me = bpy.data.meshes.new("tierra")
    me.from_pydata([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], [], [(0, 1, 2, 3)])
    _objeto("tierra", me, tierra)

    madera = _material("palo", (0.57, 0.55, 0.51), 0.8)
    tabla = _material("tabla", (0.66, 0.52, 0.36), 0.8)
    peltre = _material("peltre", (0.25, 0.32, 0.42), 0.4)
    piezas = []
    for k, o in enumerate(lote["objetos"]):
        if o["tipo"] == "palo":
            mat = tabla if o["nombre"].startswith("tablero") else madera
            ob = _cilindro(o["nombre"], o["a"], o["b"], o["r"], mat)
        else:
            en = np.asarray(o["en"], float)
            ob = _cilindro(o["nombre"], en, en + np.array([0.0, 0.0, o.get("alto", 6.0)]), o["r"], peltre)
        piezas.append(ob)

    cuerda_mat = _material("cuerda", (0.90, 0.38, 0.06), 0.5)
    amarres = []
    for j in range(J):
        cu = bpy.data.curves.new(f"amarre-{j}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.5
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        amarres.append((_objeto(f"amarre-{j}", cu, cuerda_mat), cu))

    cam = bpy.data.cameras.new("camara")
    cam.lens = 35
    cam.clip_start = 1.0
    cam.clip_end = 20000.0
    co = _objeto("camara", cam)
    esc.camera = co
    mostrado = [None] * J
    for f in range(F):
        for k, ob in enumerate(piezas):
            ob.matrix_world = Matrix(objetos[f, k].astype(float).tolist())
        for j, (ob, cu) in enumerate(amarres):
            i = int(atado[f, j])
            if i < 0:
                ob.hide_render = True
                continue
            ob.hide_render = False
            if mostrado[j] != i:
                n = max(2, int(vistos[i]))
                cu.splines.clear()
                sp = cu.splines.new("POLY")
                sp.points.add(n - 1)
                P = cuerda[i, :n].astype(float)
                sp.points.foreach_set("co", np.column_stack([P, np.ones(n)]).ravel())
                mostrado[j] = i
            ob.matrix_world = Matrix(juntas[f, j].astype(float).tolist())
        de, a = Vector(camara[f, :3].astype(float)), Vector(camara[f, 3:].astype(float))
        co.location = de
        co.rotation_euler = (a - de).to_track_quat("-Z", "Y").to_euler()
        esc.render.filepath = f"{lote['salida']}/f{f:05d}.png"
        bpy.ops.render.render(write_still=True)
        print(f"listo: {f}", flush=True)


if __name__ == "__main__":
    main()
