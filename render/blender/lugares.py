"""Los objetos nuevos de los lugares de T19 en Blender 5.2 (nudos/lugares.py): el farol, el mosquetón, el balde, su asa
y el saco. El lugar lo arma render/blender/utileria.py, que aquí se importa como módulo: se le agregan estos tipos a
`CONSTRUYE` y se usa su `main`, que dibuja las tomas de la página de prueba (`python -m nudos prueba-lugares`):

    blender --background --factory-startup --python render/blender/lugares.py -- --lote <lote.json>

Va aparte porque render/blender/utileria.py está en la huella de «En la práctica» de los pilotos (nudos/lugares.py
dice por qué). Todo va en d (1 d = 8 mm), con la tierra en z = 0.

El farol es una forma provisional, hecha en código: el pie y la tapa pintados, el vidrio, la reja y el asa. Cuando se
baje el modelo `Lantern_01`, entra en su lugar. La tela del saco es, por ahora, el tejido de la lona (`book_pattern`)
del color de la manta, hasta que se baje `hessian_230`.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utileria as U  # noqa: E402  (render/blender/utileria.py: el lugar, los materiales y las mallas)
from nudos.utileria import _tubo  # noqa: E402

MANTA = (184, 162, 122)       # el color de la manta cruda


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------
def material_pintura(nombre, rgb, rugos=0.42):
    """Lata pintada, con la pintura apenas despareja."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    f = U.ruido_n(nn, tc.outputs["Object"], 0.35, 4.0, 0.6)
    nn.l.new(U.brillo(nn, U.lin(rgb), nn.math("ADD", 0.86, nn.math("MULTIPLY", f, 0.28))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rugos
    bsdf.inputs["Metallic"].default_value = 0.25
    return m


def material_metal(nombre, rgb, rugos):
    """Metal sin pintar (el aluminio del mosquetón, el acero de las asas), con el brillo un poco disparejo."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    f = U.ruido_n(nn, tc.outputs["Object"], 1.1, 4.0, 0.6)
    bsdf.inputs["Base Color"].default_value = U.c4(U.lin(rgb))
    bsdf.inputs["Metallic"].default_value = 1.0
    nn.l.new(nn.math("ADD", rugos - 0.06, nn.math("MULTIPLY", f, 0.12)), bsdf.inputs["Roughness"])
    return m


def material_vidrio(nombre):
    """El vidrio del farol: casi transparente y con reflejos."""
    m, nn, bsdf = U.principled(nombre)
    bsdf.inputs["Base Color"].default_value = (0.92, 0.93, 0.9, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.5
    bsdf.inputs["Alpha"].default_value = 0.22
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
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


def material_manta(nombre, rgb=MANTA, repite=2.0):
    """La manta del saco: el tejido fotografiado de la lona (`book_pattern`) con el color de la manta cruda. La uv va en
    vueltas alrededor y a lo largo del perfil, `repite` veces el cuadro de 30 cm por unidad."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    vt = U.vector(nn, nn.math("MULTIPLY", sep.outputs["X"], repite), nn.math("MULTIPLY", sep.outputs["Y"], repite), 0.0)
    nor, alt = (U.imagen(nn, U.textura(U.TEJIDO.format(k), True), vt).outputs["Color"] for k in ("nor_gl", "disp"))
    f = U.ruido_n(nn, vt, 2.5, 4.0, 0.55)
    nn.l.new(U.brillo(nn, U.lin(rgb), nn.math("ADD", 0.8, nn.math("MULTIPLY", f, 0.32))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    U.relieve(nn, bsdf, U.rojo(nn, alt), 0.6, 0.05, U.normales(nn, nor, 1.4))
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
def farol(o, a):
    """El farol, provisional: el pie, el vidrio con su reja de cuatro alambres, la tapa con la chimenea y el asa, que
    gira en los costados de la tapa (los datos de nudos/lugares.py: `pie`, `r` y los puntos del asa)."""
    x, y, _ = o["asa"]
    z0, R = o["pie"], o["r"]
    pintura = U.mat("farol-pintura", lambda: material_pintura("farol-pintura", (46, 74, 56)))
    acero = U.mat("acero", lambda: material_metal("acero", (128, 128, 124), 0.42))
    vidrio = U.mat("vidrio", lambda: material_vidrio("vidrio"))
    centro = (x, y, z0)
    ob = revolucion(o["nombre"], [(0.01, 0.0), (R, 0.0), (R, 2.4), (R - 0.7, 3.2), (5.4, 3.2), (5.4, 3.6)], centro,
                    [pintura])
    revolucion(o["nombre"] + "-vidrio", [(5.2, 3.0), (5.9, 8.0), (6.2, 12.0), (5.9, 16.5), (5.2, 21.0)], centro,
               [vidrio])
    revolucion(o["nombre"] + "-tapa", [(5.4, 20.8), (6.6, 21.4), (6.6, 22.6), (4.0, 26.5), (2.2, 27.5), (2.2, 29.6),
                                       (2.6, 30.0), (0.01, 30.0)], centro, [pintura])
    for k in range(4):
        q = math.pi / 4 + k * math.pi / 2
        zz = np.linspace(3.2, 21.0, 9)
        rr = 6.35 + 0.45 * np.sin(np.pi * (zz - 3.2) / 17.8)
        P = np.column_stack([x + rr * math.cos(q), y + rr * math.sin(q), z0 + zz])
        tubo(f"{o['nombre']}-reja-{k}", P, 0.18, [acero], lados=8)
    tubo(o["nombre"] + "-asa", o["asa_puntos"], o["r_asa"], [acero], lados=10)
    return ob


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
    return U.objeto(o["nombre"], U.malla(o["nombre"], np.array(V), F, uvl), [manta])


U.CONSTRUYE.update({"farol": farol, "mosqueton": mosqueton, "asa": asa, "balde": balde, "saco": saco})


if __name__ == "__main__":
    U.main()
