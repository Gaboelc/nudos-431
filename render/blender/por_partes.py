"""La carga por partes: la escena sube a la tarjeta de a poco, antes del primer cuadro (medida en tasks/t/aspecto-videos.md, rama
`claude/aspecto-videos-c9f9ef`, commit 2bfd89e0: `prueba_luz.por_partes`, aquí tal cual). Corre dentro de Blender 5.2.

Al juntar las dos ramas queda una sola. Con el pasto que se mece tiene que ir después de render/blender/mece.py (`armar`), que
todavía agrega datos a las mallas del césped.
"""
from __future__ import annotations

import bpy

PARTE = 350.0        # MB nuevos, entre mallas y fotos, en cada parte


def _fotos(arbol, vistos: set) -> set:
    """Las fotos de un árbol de nodos, con las de sus grupos."""
    if arbol is None or arbol in vistos:
        return set()
    vistos.add(arbol)
    out = {n.image for n in arbol.nodes if getattr(n, "image", None)}
    return out.union(*(_fotos(n.node_tree, vistos) for n in arbol.nodes if n.type == "GROUP"))


def por_partes(escena, camara) -> int:
    """Antes del primer cuadro, cuadritos de 64 × 36 que van sumando objetos, el primero solo con el cielo, con la cámara ya puesta
    por `camara()`. En el primer cuadro Blender sube a la tarjeta todas las mallas y las fotos juntas, y la copia, que ocupa unos
    4 GB mientras tanto, no cabía en la memoria. La imagen no cambia. Da en cuántas partes subió."""
    r, ee = escena.render, escena.eevee
    antes = r.resolution_x, r.resolution_y, ee.taa_render_samples
    camara()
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
    return len(tandas)
