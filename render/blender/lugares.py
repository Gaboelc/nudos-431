"""Los objetos nuevos de los lugares de T19 en Blender 5.2 (nudos/lugares.py): el farol, el mosquetón, el balde, su asa,
el saco, los modelos que visten el lugar (el termo, el bidón, la tabla de picar, la linterna), la tienda canadiense,
las estacas y las anillas de los vientos. El lugar lo arma render/blender/utileria.py, que aquí se importa como módulo: se le agregan estos
tipos a `CONSTRUYE` y se usa su `main`, que dibuja las tomas de la página de prueba (`python -m nudos prueba-lugares`):

    blender --background --factory-startup --python render/blender/lugares.py -- --lote <lote.json>

Va aparte porque render/blender/utileria.py está en la huella de «En la práctica» de los pilotos (nudos/lugares.py
dice por qué). Por lo mismo, lo que un lugar nuevo necesita en nudos/escenas.py y nudos/pasto.py (sus cámaras, su suelo
fino, lo que tapa la tienda) viene en el lote y se pone en esas tablas antes de armarlo (`escenas_del_lote`). Todo va en
d (1 d = 8 mm), con la tierra en z = 0.

El farol, el termo, el bidón, la tabla de picar y la linterna son modelos de Poly Haven, a su tamaño, con sus
materiales; la tela del saco es la foto de la manta `hessian_230`. Todos son CC0 y están en config/recursos.yaml
(Gabriel, 3 y 4 dic).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utileria as U  # noqa: E402  (render/blender/utileria.py: el lugar, los materiales y las mallas)
from nudos.utileria import _base, _tubo  # noqa: E402

HESSIAN = "texturas/hessian_230/hessian_230_{}_2k.jpg"
HESSIAN_LADO = 33.6           # d: lo que mide un cuadro de la foto de la manta (27 cm)
TEJIDO_LADO = 37.5            # d: lo que mide un cuadro de la foto del tejido de la lona, `book_pattern` (30 cm)
PISO = (84, 82, 66)           # el piso cosido de la tienda, de lona engomada más oscura
CINTA = (96, 88, 64)          # las cintas de las anillas
CORDON = (196, 186, 156)      # las amarras de las hojas de la puerta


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


def material_tienda(nombre, rgb):
    """La lona de la tienda, con la uv en d: el tejido fotografiado (`book_pattern`, como la lona del toldo), su color con
    manchas grandes y sus hilos, y la luz que pasa por la tela a contraluz."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    c = np.asarray(U.lin(rgb))
    mancha = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), 1 / 45.0, 4.0, 0.55)
    hilo = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", X, 0.2), nn.math("MULTIPLY", Y, 7.0), 0.0), 1.0, 2.0, 0.5)
    col = U.brillo(nn, tuple(c), nn.math("ADD", 0.9, nn.math("MULTIPLY", mancha, 0.2)))
    col = U.brillo(nn, col, nn.math("ADD", 0.955, nn.math("MULTIPLY", hilo, 0.09)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    bsdf.inputs["Sheen Weight"].default_value = 0.2
    bsdf.inputs["Sheen Roughness"].default_value = 0.6
    vt = U.vector(nn, nn.math("DIVIDE", X, TEJIDO_LADO), nn.math("DIVIDE", Y, TEJIDO_LADO), 0.0)
    nor, rugos, alto = (U.imagen(nn, U.textura(U.TEJIDO.format(k), True), vt).outputs["Color"] for k in ("nor_gl", "rough", "disp"))
    nn.l.new(nn.math("ADD", 0.7, nn.math("MULTIPLY", U.rojo(nn, rugos), 0.28)), bsdf.inputs["Roughness"])
    blando = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), 0.025, 3.0, 0.5)
    bump = U.relieve(nn, bsdf, nn.math("ADD", nn.math("MULTIPLY", blando, 0.9), nn.math("MULTIPLY", U.rojo(nn, alto), 0.05)),
                     1.0, 1.0, U.normales(nn, nor, 1.6))
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    nn.l.new(U.brillo(nn, col, 1.25), tr.inputs["Color"])
    nn.l.new(bump.outputs["Normal"], tr.inputs["Normal"])
    mez = nn.nuevo("ShaderNodeMixShader")
    mez.inputs[0].default_value = 0.2
    salida = U.salida_de(m)
    nn.l.new(bsdf.outputs["BSDF"], mez.inputs[1])
    nn.l.new(tr.outputs["BSDF"], mez.inputs[2])
    nn.l.new(mez.outputs[0], salida.inputs["Surface"])
    for prop, val in (("thickness_mode", "SLAB"), ("use_thickness_from_shadow", False)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    if "Thickness" in salida.inputs:
        salida.inputs["Thickness"].default_value = 0.0
    return m


def material_cordon(nombre, rgb):
    """Un cordel de algodón, mate y apenas disparejo."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    f = U.ruido_n(nn, tc.outputs["Object"], 3.0, 3.0, 0.6)
    nn.l.new(U.brillo(nn, U.lin(rgb), nn.math("ADD", 0.85, nn.math("MULTIPLY", f, 0.3))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    U.relieve(nn, bsdf, f, 0.4, 0.1)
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


def tubo_de_tela(nombre, P, r, materiales, lados=24):
    """Un rollo de tela de radio r a lo largo de P, con las puntas redondas y la uv en d (alrededor y a lo largo)."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    borde = np.clip(np.minimum(s, s[-1] - s) / r, 0.0, 1.0)
    radios = r * np.sqrt(np.maximum(1 - (1 - borde) ** 2, 0.0004))
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    e, _, _ = _base(T[0])
    V = []
    for k in range(len(P)):
        e = e - T[k] * (e @ T[k])
        e /= np.linalg.norm(e)
        f = np.cross(T[k], e)
        V.append(P[k] + radios[k] * (np.cos(th)[:, None] * e + np.sin(th)[:, None] * f))
    F = U.rejilla(len(P), lados)
    uv = U.uv_vuelta(F, lados, np.tile(th / (2 * math.pi), len(P)), np.repeat(s, lados))
    uv[:, 0] *= 2 * math.pi * r
    return U.objeto(nombre, U.malla(nombre, np.vstack(V), F, uv), materiales)


def revolucion(nombre, perfil, centro, materiales, lados=48):
    V, F, uv = U.torno(perfil, lados, centro)
    return U.objeto(nombre, U.malla(nombre, V, F, uv), materiales)


# --------------------------------------------------------------------------
# Los objetos
# --------------------------------------------------------------------------
def poner_modelo(clave, en, giro, inclina=0.0):
    """Un modelo de recursos/ a su tamaño (el glTF va en metros), con su origen en `en`, inclinado `inclina` grados
    alrededor de su x y girado `giro` grados alrededor de la vertical (nudos/lugares.py, `modelo`), como las ollas de
    render/blender/utileria.py. El que está en la tierra aparta el pasto de su caja."""
    T = (U.Matrix.Translation(U.Vector(en)) @ U.Matrix.Rotation(math.radians(giro), 4, "Z")
         @ U.Matrix.Rotation(math.radians(inclina), 4, "X") @ U.Matrix.Scale(125.0, 4))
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
    return poner_modelo(o["modelo"], tuple(o["en"]), o["giro"], o.get("inclina", 0.0))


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


def tienda(o, a):
    """La tienda canadiense: la lona quieta de nudos/lugares.py (el piso, con su material), las dos hojas de la puerta
    enrolladas y sus amarras. El pasto no entra: lo aparta su planta, que viene en el lote (`escenas_del_lote`)."""
    z = np.load(o["malla"])
    color = tuple(o["color"])
    lona = U.mat(f"tienda-{color}", lambda: material_tienda(f"tienda-{color}", color))
    piso = U.mat("piso-tienda", lambda: material_tienda("piso-tienda", PISO))
    me = U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"])
    ob = U.objeto(o["nombre"], me, [lona, piso])
    me.polygons.foreach_set("material_index", z["material"].astype(np.int32))
    r = float(z["rollo_r"])
    for k, R in enumerate(z["rollos"]):
        tubo_de_tela(f"{o['nombre']}-hoja-{k}", R, r, [lona])
    cordon = U.mat("cordon", lambda: material_cordon("cordon", CORDON))
    for k, fila in enumerate(z["amarras"].astype(float)):
        V, F = U.toro(r + 0.3, 0.3, 40, 10)
        am = U.objeto(f"{o['nombre']}-amarra-{k}", U.malla("amarra", V, F), [cordon])
        am.matrix_world = U.matriz_ojal(tuple(fila[:3]), tuple(fila[3:]))
    return ob


def estaca(o, a):
    """Una estaca clavada: un palo pelado (como los de render/blender/utileria.py), con la cabeza aplastada por los golpes,
    un poco más ancha, y la tierra levantada al pie."""
    ob = U.palo(o, a)
    r = float(o["r"])
    perfil = [(0.97 * r, -0.9), (1.1 * r, -0.45), (1.17 * r, -0.12), (1.02 * r, 0.08), (0.55 * r, 0.15), (0.01, 0.16)]
    V, F, _ = U.torno(perfil, 48)
    cabeza = U.objeto(f"{o['nombre']}-cabeza", U.malla(f"{o['nombre']}-cabeza", V, F, V[:, :2] / (2 * r)),
                      [U.mat("punta", lambda: U.material_punta("punta"))])
    U.parar(cabeza, o["b"], 2 * np.asarray(o["b"], float) - np.asarray(o["a"], float))
    x, y, _ = o["pie"]
    V, F, _ = U.torno([(r + 0.4, 0.6), (r + 1.8, 0.4), (r + 4.0, 0.1), (r + 6.0, -0.2)], 40, (x, y, 0.0))
    U.objeto(o["nombre"] + "-pie", U.malla(o["nombre"] + "-pie", V, F), [U.bpy.data.materials["tierra"]])
    U.S.excluir.append((x, y, r + 2.5))
    return ob


def anilla(o, a):
    """La anilla de alambre y su cinta: la cinta sale plana de la costura del alero, rodea el alambre del lado de la
    tienda y vuelve, doble, junto a sí misma."""
    acero = U.mat("acero", lambda: material_metal("acero", (128, 128, 124), 0.42))
    V, F = U.toro(o["R"], o["r"], 48, 12)
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], V, F), [acero])
    ob.matrix_world = U.matriz_ojal(tuple(o["centro"]), tuple(o["normal"]))
    c, w, n = (np.asarray(o[k], float) for k in ("centro", "tira", "normal"))
    h = np.cross(n, w)
    D = np.asarray(o["cinta"]["desde"], float)
    ancho = float(o["cinta"]["ancho"])
    e = o["r"] + 0.12
    filas = []
    for t in np.linspace(-ancho / 2, ancho / 2, 9):
        p = c - math.sqrt(max(o["R"] ** 2 - t * t, 0.0)) * w + t * h      # el alambre, del lado de la tienda
        arriba = np.linspace(D + t * h + 0.1 * n, p + e * n, 16)
        vuelta = [p + e * (math.cos(f) * n + math.sin(f) * w) for f in np.linspace(0, math.pi, 13)[1:-1]]
        abajo = np.linspace(p - e * n, D + t * h - 0.1 * n, 16)
        filas.append(np.vstack([arriba, vuelta, abajo]))
    P = np.stack(filas)                                      # (a lo ancho, a lo largo, 3)
    largo = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P[4], axis=0), axis=1))]
    ii, jj = np.meshgrid(np.arange(P.shape[0] - 1), np.arange(P.shape[1] - 1), indexing="ij")
    q = (ii * P.shape[1] + jj).ravel()
    F = np.stack([q, q + 1, q + P.shape[1] + 1, q + P.shape[1]], -1)
    uv = np.stack(np.broadcast_arrays(np.linspace(-ancho / 2, ancho / 2, P.shape[0])[:, None], largo[None]), -1).reshape(-1, 2)
    tela = U.mat("cinta", lambda: material_tienda("cinta", CINTA))
    U.objeto(o["nombre"] + "-cinta", U.malla(o["nombre"] + "-cinta", P.reshape(-1, 3), F, uv), [tela])
    return ob


U.CONSTRUYE.update({"farol": farol, "modelo": modelo, "mosqueton": mosqueton, "asa": asa, "balde": balde, "saco": saco,
                    "tienda": tienda, "estaca": estaca, "anilla": anilla})


def escenas_del_lote():
    """Lo que cada lugar nuevo del lote trae para nudos/escenas.py y nudos/pasto.py (nudos/lugares.py, `escenas_de`): se
    pone en sus tablas, con la clave del lugar, antes de que render/blender/utileria.py lo arme."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--lote", required=True)
    lote = json.loads(open(ap.parse_known_args(argv)[0].lote, encoding="utf-8").read())
    modulos = {"formas": U.formas, "donde": U.donde}
    for L in lote["lugares"]:
        for modulo, tablas in (L.get("escenas") or {}).items():
            for tabla, valor in tablas.items():
                getattr(modulos[modulo], tabla)[L["clave"]] = valor


if __name__ == "__main__":
    escenas_del_lote()
    U.main()
