"""El fuego del fogón (T19), simulado con Mantaflow, el fuego y el humo de Blender (Gabriel, 7 dic: «Simulación de
fuego»). Se calcula una sola vez, en metros y a la escala de verdad, y se guarda el último cuadro en un OpenVDB: las
tomas solo lo leen (render/blender/lugares.py, `fuego`).

Lo arma desde un JSON (nudos/lugares.py, `datos_del_fuego`): las puntas quemadas de la leña, las brasas, la olla (que
el humo rodea), el tamaño del dominio, su resolución y los cuadros. En el dominio, lo que arde son las puntas de la
leña y el lecho de brasas; el fuego sube con el calor, se rompe con la vorticidad y deja humo que se deshace arriba.

Uso: blender --background --factory-startup --python render/blender/fuego.py -- --datos <json> --salida <carpeta>
"""
import argparse
import json
import math
import shutil
import sys
import time
from pathlib import Path

import bpy


def malla(nombre, V, F):
    m = bpy.data.meshes.new(nombre)
    m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    m.update()
    ob = bpy.data.objects.new(nombre, m)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def caja(nombre, x0, x1, y0, y1, z0, z1):
    V = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return malla(nombre, V, F)


def cilindro(nombre, a, b, r, lados=16):
    """Un cilindro cerrado de a a b, de radio r."""
    a, b = [float(x) for x in a], [float(x) for x in b]
    t = [b[i] - a[i] for i in range(3)]
    L = math.sqrt(sum(x * x for x in t))
    t = [x / L for x in t]
    ref = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)
    e = [t[1] * ref[2] - t[2] * ref[1], t[2] * ref[0] - t[0] * ref[2], t[0] * ref[1] - t[1] * ref[0]]
    n = math.sqrt(sum(x * x for x in e))
    e = [x / n for x in e]
    f = [t[1] * e[2] - t[2] * e[1], t[2] * e[0] - t[0] * e[2], t[0] * e[1] - t[1] * e[0]]
    V = []
    for p in (a, b):
        for k in range(lados):
            q = 2 * math.pi * k / lados
            V.append([p[i] + r * (math.cos(q) * e[i] + math.sin(q) * f[i]) for i in range(3)])
    V += [a, b]
    F = [(k, (k + 1) % lados, lados + (k + 1) % lados, lados + k) for k in range(lados)]
    F += [(2 * lados, (k + 1) % lados, k) for k in range(lados)]
    F += [(2 * lados + 1, lados + k, lados + (k + 1) % lados) for k in range(lados)]
    return malla(nombre, V, F)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("--datos", required=True)
    ap.add_argument("--salida", required=True)
    args = ap.parse_args(argv)
    d = json.loads(Path(args.datos).read_text(encoding="utf-8"))
    salida = Path(args.salida)
    trabajo = salida / "calculo"
    if trabajo.exists():
        shutil.rmtree(trabajo)
    trabajo.mkdir(parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    escena.render.fps = int(d["fps"])
    escena.frame_start, escena.frame_end = 1, int(d["cuadros"])

    (x0, x1), (y0, y1), (z0, z1) = d["dominio"]
    dominio = caja("dominio", x0, x1, y0, y1, z0, z1)
    md = dominio.modifiers.new("fluido", "FLUID")
    md.fluid_type = "DOMAIN"
    ds = md.domain_settings
    ds.domain_type = "GAS"
    ds.resolution_max = int(d["resolucion"])
    ds.cache_directory = str(trabajo)
    ds.cache_type = "ALL"
    ds.cache_data_format = "OPENVDB"
    ds.openvdb_cache_compress_type = "BLOSC"
    ds.openvdb_data_depth = "16"
    ds.cache_frame_start, ds.cache_frame_end = 1, int(d["cuadros"])
    ds.use_noise = False
    ds.use_adaptive_domain = False
    g = d["gas"]
    ds.alpha, ds.beta, ds.vorticity = g["alpha"], g["beta"], g["vorticidad"]
    ds.burning_rate, ds.flame_smoke, ds.flame_vorticity = g["quema"], g["humo"], g["vorticidad_llama"]
    ds.flame_ignition, ds.flame_max_temp = g["ignicion"], g["temperatura_max"]
    ds.flame_smoke_color = (0.7, 0.7, 0.7)
    ds.use_dissolve_smoke = True
    ds.dissolve_speed = int(g["se_deshace"])
    ds.use_dissolve_smoke_log = True
    ds.time_scale = g["tiempo"]
    # Las paredes abiertas, para que el humo salga por arriba y por los lados.
    for lado in ("use_collision_border_front", "use_collision_border_back", "use_collision_border_right",
                 "use_collision_border_left", "use_collision_border_top", "use_collision_border_bottom"):
        if hasattr(ds, lado):
            setattr(ds, lado, lado.endswith("bottom"))

    # Lo que arde: las puntas de la leña y el lecho de brasas, con un ruido que rompe la llama.
    ruido = bpy.data.textures.new("ruido", "CLOUDS")
    ruido.noise_scale = 0.4
    ruido.noise_depth = 2
    for k, (a, b, r) in enumerate(d["puntas"]):
        fuente = cilindro(f"punta-{k}", a, b, r)
        _fuente(fuente, d["flujo"], ruido)
    (bx, by, bz), br, bh = d["brasas"]
    fuente = cilindro("brasas", (bx, by, bz), (bx, by, bz + bh), br, 24)
    _fuente(fuente, d["flujo"], ruido)
    # La olla, que el humo rodea.
    (ox, oy, oz), orr, oh = d["olla"]
    olla = cilindro("olla", (ox, oy, oz), (ox, oy, oz + oh), orr, 24)
    mo = olla.modifiers.new("fluido", "FLUID")
    mo.fluid_type = "EFFECTOR"
    mo.effector_settings.effector_type = "COLLISION"

    t0 = time.time()
    bpy.context.view_layer.objects.active = dominio
    dominio.select_set(True)
    with bpy.context.temp_override(scene=escena, object=dominio, active_object=dominio,
                                   selected_objects=[dominio]):
        r = bpy.ops.fluid.bake_data()
    print(f"calculo: {r} en {time.time() - t0:.1f} s", flush=True)
    ultimo = trabajo / "data" / f"fluid_data_{int(d['cuadros']):04d}.vdb"
    if not ultimo.exists():
        hay = sorted(p.name for p in (trabajo / "data").glob("*"))[-5:] if (trabajo / "data").exists() else []
        raise SystemExit(f"falta {ultimo}; hay {hay}")
    shutil.copyfile(ultimo, salida / "fuego.vdb")
    pesa = sum(p.stat().st_size for p in trabajo.rglob("*") if p.is_file())
    print(f"guardado: {salida / 'fuego.vdb'} ({ultimo.stat().st_size / 1e6:.1f} MB; el cálculo entero, "
          f"{pesa / 1e6:.0f} MB)", flush=True)
    medida = medir(salida / "fuego.vdb", z0)
    (salida / "fuego.json").write_text(json.dumps(medida, indent=1), encoding="utf-8")
    print(f"llama: hasta {medida['llama']:.0f} d; el humo, hasta {medida['humo']:.0f} d", flush=True)
    if not d.get("guardar_calculo"):
        shutil.rmtree(trabajo)


def medir(ruta, z0, umbral=0.1):
    """Hasta dónde llegan la llama y el humo en el último cuadro (d, desde la tierra): lo más alto donde pasan de
    `umbral`. El tamaño de la celda también (d)."""
    import numpy as np
    import openvdb
    out = {}
    for grid, clave in (("flame", "llama"), ("density", "humo")):
        g = openvdb.read(str(ruta), grid)
        (i0, j0, k0), (i1, j1, k1) = g.evalActiveVoxelBoundingBox()
        a = np.zeros((i1 - i0 + 1, j1 - j0 + 1, k1 - k0 + 1), np.float32)
        g.copyToArray(a, ijk=(i0, j0, k0))
        dz = g.transform.voxelSize()[2]
        k = np.flatnonzero(a.max(axis=(0, 1)) > umbral * (1.0 if grid == "flame" else 0.5))
        out[clave] = 125.0 * (z0 + (k.max() + k0 + 0.5) * dz) if len(k) else 0.0
        out["celda"] = 125.0 * dz
    return out


def _fuente(ob, flujo, ruido):
    m = ob.modifiers.new("fluido", "FLUID")
    m.fluid_type = "FLOW"
    fs = m.flow_settings
    fs.flow_type = "BOTH"
    fs.flow_behavior = "INFLOW"
    fs.flow_source = "MESH"
    fs.surface_distance = flujo["superficie"]
    fs.fuel_amount = flujo["combustible"]
    fs.temperature = flujo["calor"]
    fs.density = flujo["densidad"]
    fs.smoke_color = (0.6, 0.6, 0.6)
    fs.use_texture = True
    fs.noise_texture = ruido
    fs.texture_map_type = "AUTO"
    fs.texture_size = flujo["ruido"]
    fs.subframes = 1


if __name__ == "__main__":
    main()
