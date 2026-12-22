"""Los cuadros de las pruebas de aspecto de los videos (tasks/t/aspecto-videos.md): el mismo cuadro del video con cada
opción, para que Gabriel elija. Corre dentro de Blender 5.2, sin interfaz, y la llama nudos/prueba_aspecto_videos.py:

    blender --background --factory-startup --python render/blender/prueba_aspecto_videos.py -- --lote <lote.json>

No cambia render/blender/aspecto.py, que está en la huella de todos los cuadros: cada opción solo trae otros valores
para el aspecto (o un estilo de cuerda más), que se ponen al dibujar.

De cada toma escribe `<toma>-<opción>.png` y, para medir el color sin contar bordes ni sombras:
- `<toma>-zonas.png`: cada cosa de un color plano (ZONAS), sin suavizar ni desenfocar;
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402
import escena as e  # noqa: E402
import seguidos as seg  # noqa: E402
import video_ajustes  # noqa: E402,F401  (los tres ajustes del 4K de los 33: cambia asp.motor)

# El comienzo del nombre del material → su color plano. Con ceros y unos, ninguna vista los mueve.
ZONAS = {"cuerda": (1, 0, 0), "resaltado": (0, 1, 0), "cinta": (0, 0, 1), "madera": (1, 1, 0), "palo": (1, 0, 1),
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
    mat = asp.materiales(a, o.get("estilo", t["estilo"]), o.get("resaltado", t["resaltado"]))
    ob = seg.poner_cuerda("cuerda", t["malla"], mat)
    asp.con_desenfoque(ob)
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


if __name__ == "__main__":
    main()
