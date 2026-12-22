"""Los cuadros de las pruebas de aspecto de los videos (tasks/t/aspecto-videos.md): el mismo cuadro del video con cada
opción, para que Gabriel elija. Corre dentro de Blender 5.2, sin interfaz, y la llama nudos/prueba_aspecto_videos.py:

    blender --background --factory-startup --python render/blender/prueba_aspecto_videos.py -- --lote <lote.json>

No cambia render/blender/aspecto.py, que está en la huella de todos los cuadros: cada opción solo trae otros valores
para el aspecto (o un estilo de cuerda más), que se ponen al dibujar.

De cada toma escribe `<toma>-<opción>.png` y, para medir el color sin contar bordes ni sombras:
- `<toma>-zonas.png`: cada cosa de un color plano (ZONAS), sin suavizar ni desenfocar;
- `<toma>-largo.npy`, si el lote pide `largo`: en cada píxel de la cuerda, por dónde va a lo largo (la u de su textura), y
  NaN en lo demás. Donde salta de un píxel al de al lado, un tramo pasa por encima de otro;
- `<toma>-sin-sombra.png`: la primera opción con las luces sin sombra. Donde sale igual que con sombra, no la hay.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402
import escena as e  # noqa: E402
import seguidos as seg  # noqa: E402
import video_ajustes  # noqa: E402,F401  (los tres ajustes del 4K de los 33: cambia asp.motor)

# El comienzo del nombre del material → su color plano. Con ceros y unos, ninguna vista los mueve. La segunda cuerda de un
# nudo de dos (la crema) va antes que la primera, porque sus nombres empiezan igual.
ZONAS = {"cuerda-1": (0, 0, 0), "cuerda": (1, 0, 0), "resaltado": (0, 1, 0), "cinta": (0, 0, 1), "madera": (1, 1, 0), "palo": (1, 0, 1),
         "testa": (1, 0, 1), "papel": (0, 1, 1)}


def estilos_nuevos(estilos: dict) -> None:
    """Estilos de cuerda que solo existen en la prueba: {nombre: {"de": uno de los de siempre, campo: valor}}."""
    for nombre, d in estilos.items():
        cambios = {k: tuple(v) if isinstance(v, list) else v for k, v in d.items() if k != "de"}
        asp.tr.ESTILOS[nombre] = dataclasses.replace(asp.tr.ESTILOS[d["de"]], **cambios)


def armar(escena, t: dict, o: dict, motor: str) -> None:
    """La escena de la toma `t` con la opción `o`."""
    a = {**t["aspecto"], **o.get("aspecto", {})}
    asp.vista(escena, a)
    e.vaciar()
    asp.entorno(escena, a, t, motor)
    seg._PUESTAS.clear()        # las cuerdas de la opción anterior ya no están
    for k, c in enumerate(t.get("cuerdas") or [{"malla": t["malla"], "estilo": o.get("estilo", t["estilo"])}]):
        # La opción puede traer otra cinta para la cuerda clara («cinta_clara»).
        suyo = {**a, "cinta": a["cinta_clara"]} if c["estilo"] == "real-claro" and "cinta_clara" in a else a
        nombre = f"cuerda-{k}" if k else "cuerda"
        mat = asp.materiales(suyo, c["estilo"], o.get("resaltado", t["resaltado"]), nombre[6:])
        asp.con_desenfoque(seg.poner_cuerda(nombre, c["malla"], mat))
    asp.camara(escena, t["camara"], t["foco"], a.get("fstop"))


def render(escena, salida: str) -> None:
    t0 = time.time()
    escena.render.filepath = salida
    bpy.ops.render.render(write_still=True)
    print(f"listo: {os.path.basename(salida)} en {time.time() - t0:.1f} s", flush=True)


def zonas(escena, salida: str) -> None:
    """La escena ya armada, con cada material de un color plano."""
    planos = {}
    for m in {m for ob in bpy.data.objects if ob.type == "MESH" for m in ob.data.materials if m is not None}:
        rgb = next((c for n, c in ZONAS.items() if m.name.startswith(n)), (1, 1, 1))
        p = bpy.data.materials.new("plano")
        p.use_nodes = True
        n = p.node_tree.nodes
        n.clear()
        em, sal = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
        em.inputs["Color"].default_value = (*rgb, 1.0)
        p.node_tree.links.new(em.outputs[0], sal.inputs["Surface"])
        planos[m.name] = p
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            for i, m in enumerate(ob.data.materials):
                if m is not None:
                    ob.data.materials[i] = planos[m.name]
    r, ee, v = escena.render, escena.eevee, escena.view_settings
    antes = r.filter_size, r.dither_intensity, r.use_motion_blur, ee.taa_render_samples
    v.view_transform, v.look, v.exposure = "Raw", "None", 0.0
    r.filter_size, r.dither_intensity, r.use_motion_blur, ee.taa_render_samples = 0.01, 0.0, False, 1
    escena.camera.data.dof.use_dof = False
    render(escena, salida)
    r.filter_size, r.dither_intensity, r.use_motion_blur, ee.taa_render_samples = antes


def largo(escena, salida: str) -> None:
    """La escena ya armada, con cada píxel de la cuerda pintado de su lugar a lo largo (el de la segunda, desde 1000). Va después de `zonas`, que ya le quitó
    el desenfoque a la cámara."""
    marca = 7.0         # en el verde y el azul: así se sabe qué es cuerda
    for ob in [x for x in bpy.data.objects if x.name.startswith("cuerda")]:
        p = bpy.data.materials.new("largo")
        p.use_nodes = True
        n, l = p.node_tree.nodes, p.node_tree.links
        n.clear()
        uv, sep, mas = n.new("ShaderNodeUVMap"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeMath")
        com, em, sal = n.new("ShaderNodeCombineXYZ"), n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
        uv.uv_map = "UVMap"
        mas.inputs[1].default_value = 1000.0 * int(ob.name[7:] or 0)
        com.inputs["Y"].default_value = com.inputs["Z"].default_value = marca
        l.new(uv.outputs["UV"], sep.inputs[0])
        l.new(sep.outputs["X"], mas.inputs[0])
        l.new(mas.outputs[0], com.inputs["X"])
        l.new(com.outputs[0], em.inputs["Color"])
        l.new(em.outputs[0], sal.inputs["Surface"])
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = p
    r, ee, im = escena.render, escena.eevee, escena.render.image_settings
    antes = r.filter_size, r.use_motion_blur, ee.taa_render_samples
    r.filter_size, r.use_motion_blur, ee.taa_render_samples = 0.01, False, 1
    im.file_format, im.color_depth = "OPEN_EXR", "32"
    render(escena, salida[:-4] + ".exr")
    im.file_format, im.color_depth = "PNG", "8"
    r.filter_size, r.use_motion_blur, ee.taa_render_samples = antes
    foto = bpy.data.images.load(salida[:-4] + ".exr")
    foto.colorspace_settings.name = "Non-Color"
    w, h = foto.size
    px = np.empty(w * h * foto.channels, np.float32)
    foto.pixels.foreach_get(px)
    px = px.reshape(h, w, foto.channels)[::-1]
    np.save(salida, np.where(np.abs(px[..., 1:3] - marca).max(-1) < 1e-3, px[..., 0], np.nan).astype(np.float32))
    bpy.data.images.remove(foto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lote", required=True)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    with open(args.lote, encoding="utf-8") as f:
        lote = json.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    escena.render.fps = lote["fps"]
    escena.frame_set(asp.CUADRO)
    asp.motor(escena, lote["motor"], lote["ajustes"])
    r = escena.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = lote["ancho"], lote["alto"], 100
    im = r.image_settings
    im.file_format, im.color_mode, im.color_depth = "PNG", "RGB", "8"
    r.use_motion_blur, r.motion_blur_shutter = True, 0.5
    escena.eevee.motion_blur_steps = 1
    estilos_nuevos(lote.get("estilos", {}))
    for t in lote["tomas"]:
        with open(t["escena"], encoding="utf-8") as f:
            t.update(json.load(f))
        base = os.path.join(lote["salida"], t["nombre"])
        for k, o in enumerate(lote["opciones"]):
            armar(escena, t, o, lote["motor"])
            render(escena, f"{base}-{o['clave']}.png")
            if k == 0 and lote.get("medir", True):
                for luz in bpy.data.lights:
                    luz.use_shadow = False
                render(escena, f"{base}-sin-sombra.png")
                zonas(escena, f"{base}-zonas.png")
                if lote.get("largo"):
                    largo(escena, f"{base}-largo.npy")


if __name__ == "__main__":
    main()
