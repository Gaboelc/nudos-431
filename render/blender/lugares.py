"""Los objetos nuevos de los lugares de T19 en Blender 5.2 (nudos/lugares.py): el farol, el mosquetón, el balde, su asa,
el saco y los modelos que visten el lugar (el termo, el bidón, la tabla de picar). El lugar lo arma
render/blender/utileria.py, que aquí se importa como módulo: se le agregan estos tipos a `CONSTRUYE` y se usa su
`main`, que dibuja las tomas de la página de prueba (`python -m nudos prueba-lugares`):

    blender --background --factory-startup --python render/blender/lugares.py -- --lote <lote.json>

Va aparte porque render/blender/utileria.py está en la huella de «En la práctica» de los pilotos (nudos/lugares.py
dice por qué). Todo va en d (1 d = 8 mm), con la tierra en z = 0.

El farol, el termo, el bidón y la tabla de picar son modelos de Poly Haven, a su tamaño, con sus materiales; la tela
del saco es la foto de la manta `hessian_230`. Todos son CC0 y están en config/recursos.yaml (Gabriel, 3 dic).
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utileria as U  # noqa: E402  (render/blender/utileria.py: el lugar, los materiales y las mallas)
from nudos.utileria import _tubo  # noqa: E402

HESSIAN = "texturas/hessian_230/hessian_230_{}_2k.jpg"
HESSIAN_LADO = 33.6           # d: lo que mide un cuadro de la foto de la manta (27 cm)


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------
def material_metal(nombre, rgb, rugos):
    """Metal sin pintar (el aluminio del mosquetón, el acero de las asas), con el brillo un poco disparejo."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    f = U.ruido_n(nn, tc.outputs["Object"], 1.1, 4.0, 0.6)
    bsdf.inputs["Base Color"].default_value = U.c4(U.lin(rgb))
    bsdf.inputs["Metallic"].default_value = 1.0
    nn.l.new(nn.math("ADD", rugos - 0.06, nn.math("MULTIPLY", f, 0.12)), bsdf.inputs["Roughness"])
    return m


def material_plastico(nombre, rgb):
    """El plástico del balde, con el color un poco gastado."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    f = U.ruido_n(nn, tc.outputs["Object"], 0.25, 3.0, 0.55)
    nn.l.new(U.brillo(nn, U.lin(rgb), nn.math("ADD", 0.88, nn.math("MULTIPLY", f, 0.24))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Coat Weight"].default_value = 0.15
    return m


def material_manta(nombre, vueltas=2.0, largo=75.0 / HESSIAN_LADO):
    """La manta del saco: la foto de `hessian_230`, con su color, su relieve y lo áspero. La uv va en vueltas alrededor
    (`vueltas` cuadros por vuelta, entero para que no se note la costura) y a lo largo del perfil, 75 d por unidad."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    vt = U.vector(nn, nn.math("MULTIPLY", sep.outputs["X"], vueltas), nn.math("MULTIPLY", sep.outputs["Y"], largo), 0.0)
    color = U.imagen(nn, U.textura(HESSIAN.format("diff")), vt).outputs["Color"]
    nor, rugos = (U.imagen(nn, U.textura(HESSIAN.format(k), True), vt).outputs["Color"] for k in ("nor_gl", "rough"))
    nn.l.new(color, bsdf.inputs["Base Color"])
    nn.l.new(U.rojo(nn, rugos), bsdf.inputs["Roughness"])
    nn.l.new(U.normales(nn, nor), bsdf.inputs["Normal"])
    return m


# --------------------------------------------------------------------------
# Mallas
# --------------------------------------------------------------------------
def tubo(nombre, P, r, materiales, cerrado=False, lados=16):
    """Un alambre o una barra de radio r a lo largo de la polilínea P (cerrada, si se pide)."""
    P = np.asarray(P, float)
    if cerrado:
        P = np.vstack([P, P[:1]])
    V, F = _tubo(P, r, lados)
    return U.objeto(nombre, U.malla(nombre, V, F), materiales)


def revolucion(nombre, perfil, centro, materiales, lados=48):
    V, F, uv = U.torno(perfil, lados, centro)
    return U.objeto(nombre, U.malla(nombre, V, F, uv), materiales)


# --------------------------------------------------------------------------
# Los objetos
# --------------------------------------------------------------------------
def poner_modelo(clave, en, giro):
    """Un modelo de recursos/ a su tamaño (el glTF va en metros), con el pie en `en` y girado `giro` grados alrededor de
    la vertical, como las ollas de render/blender/utileria.py. El que está en la tierra aparta el pasto de su caja."""
    T = U.Matrix.Translation(U.Vector(en)) @ U.Matrix.Rotation(math.radians(giro), 4, "Z") @ U.Matrix.Scale(125.0, 4)
    obs = []
    for src in U.modelo(clave).values():
        ob = src.copy()
        U.bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = T @ src.matrix_world
        obs.append(ob)
    if en[2] < 5.0:
        esquinas = [ob.matrix_world @ U.Vector(c) for ob in obs for c in ob.bound_box]
        U.S.excluir.append((en[0], en[1], max(math.hypot(q.x - en[0], q.y - en[1]) for q in esquinas) + 1.0))
    return obs[-1]


def farol(o, a):
    """El farol: el modelo Lantern_01, con el pie en `pie` y su asa (en el plano de su x) hacia `giro`."""
    x, y, _ = o["asa"]
    return poner_modelo(o["modelo"], (x, y, o["pie"]), o["giro"])


def modelo(o, a):
    return poner_modelo(o["modelo"], tuple(o["en"]), o["giro"])


def mosqueton(o, a):
    """El mosquetón de aluminio: una barra cerrada a lo largo de su línea del centro."""
    aluminio = U.mat("aluminio", lambda: material_metal("aluminio", (198, 200, 206), 0.3))
    return tubo(o["nombre"], o["puntos"], o["r"], [aluminio], cerrado=True, lados=20)


def asa(o, a):
    acero = U.mat("acero", lambda: material_metal("acero", (128, 128, 124), 0.42))
    return tubo(o["nombre"], o["puntos"], o["r"], [acero], lados=10)


def balde(o, a):
    """El balde de plástico, del perfil de nudos/lugares.py, con las dos orejas donde gira el asa."""
    x, y, z = o["en"]
    color = tuple(o["color"])
    plastico = U.mat(f"plastico-{color}", lambda: material_plastico(f"plastico-{color}", color))
    ob = revolucion(o["nombre"], [tuple(p) for p in o["perfil"]], (x, y, z), [plastico], lados=64)
    h = np.asarray(o["oreja"], float)
    r_ = float(np.interp(o["z_oreja"], [p[1] for p in o["perfil"][1:4]], [p[0] for p in o["perfil"][1:4]]))
    for s in (-1, 1):
        c = np.array([x, y, z + o["z_oreja"]]) + s * (r_ + 0.25) * h
        V, F, uv = U.torno([(0.01, -0.5), (1.1, -0.5), (1.1, 0.5), (0.01, 0.5)], 16)
        oreja = U.objeto(f"{o['nombre']}-oreja-{'ab'[s > 0]}", U.malla("oreja", V, F, uv), [plastico])
        eje = U.Vector(tuple(s * h))
        oreja.matrix_world = U.Matrix.Translation(U.Vector(tuple(c))) @ U.Vector((0, 0, 1)).rotation_difference(eje).to_matrix().to_4x4()
    U.S.excluir.append((x, y, max(p[0] for p in o["perfil"]) + 1.0))
    return ob


def saco(o, a):
    """El saco de manta lleno: la revolución de su perfil, con los pliegues que salen de la boca fruncida (ninguno en
    la boca misma, que es del grosor del poste de la ficha del constrictor) y lo que sobra de tela, arriba, abierto en
    ondas. El cuerpo, apenas abombado y desparejo."""
    x, y, z = o["en"]
    P = np.asarray(o["perfil"], float)
    lados = 72
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    rng = np.random.default_rng(o["semilla"])
    f1, f2, f3, f4 = rng.uniform(0, 2 * math.pi, 4)
    z0, z1 = o["boca"]
    hombro = o["hombro"]
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))])
    V, uv = [], []
    for (r, zz), si in zip(P, s):
        t = min(max((zz - hombro) / (z0 - hombro), 0.0), 1.0)
        frunce = 0.22 * math.sin(math.pi * t) if zz < z0 else 0.0
        arriba = 0.3 * min(max((zz - z1) / 3.0, 0.0), 1.0)
        pliegue = (frunce + arriba) * (0.6 * np.sin(9 * th + f1) + 0.4 * np.sin(14 * th + f2))
        cuerpo = 0.035 * np.sin(2 * th + f3) * math.sin(zz / 9.0 + f4) if zz < hombro + 6 else 0.0
        rr = r * (1 + pliegue + cuerpo)
        V += [(x + rr[k] * math.cos(th[k]), y + rr[k] * math.sin(th[k]), z + zz) for k in range(lados)]
        uv += [(th[k] / (2 * math.pi), si / 75.0) for k in range(lados)]
    F = U.rejilla(len(P), lados)
    uvl = U.uv_vuelta(F, lados, np.array([u for u, _ in uv]), np.array([v for _, v in uv]))
    manta = U.mat("manta", lambda: material_manta("manta"))
    U.S.excluir.append((x, y, 1.1 * P[:, 0].max() + 1.0))
    return U.objeto(o["nombre"], U.malla(o["nombre"], np.array(V), F, uvl), [manta])


U.CONSTRUYE.update({"farol": farol, "modelo": modelo, "mosqueton": mosqueton, "asa": asa, "balde": balde, "saco": saco})


if __name__ == "__main__":
    U.main()
