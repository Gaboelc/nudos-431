"""La utilería de «En la práctica» (T22c) en Blender 5.2: la tierra del campamento y los objetos de un
lugar, desde los datos de nudos/utileria.py (`preparar`). Todo va en diámetros de cuerda (1 d = 8 mm),
con la tierra en z = 0.

- `armar(escena, a, lugar)` arma un lugar en una escena con el aspecto «campamento» `a` (su HDRI, con
  el giro del sol del lugar): la tierra, los árboles, los palos, los postes, las tablas, las ollas, las
  tazas, la lona con sus ojales, las copias de los nudos, las cuerdas de utilería y el pasto. Es lo que
  llama el video (T22b) en las escenas del campamento.
- `main()` dibuja las tomas de la página de prueba (`python -m nudos prueba-utileria`):

    blender --background --factory-startup --python render/blender/utileria.py -- --lote <lote.json>

**La tierra** es el suelo del HDRI J&E Gray 02 proyectado sobre el plano z = 0 desde donde se tomó la
foto (1,7 m). Hasta unos 25 m recibe la luz y las sombras de la utilería: su color es el del HDRI
dividido por la luz que le llega donde nada la tapa, medida con un cuadro chico de la tierra blanca
(EEVEE le da el 63 % de la que se calcula del HDRI). Encima va el detalle de la foto `leafy_grass`,
dividida por su color medio. Más allá de 50 m es el HDRI tal cual, sin luz, para que el horizonte no
tenga costura.

**Las descargas** de Poly Haven (en config/recursos.yaml, en recursos/) las verifica nudos/utileria.py
antes de llamar a Blender: la corteza `bark_bluegum`, el tejido `book_pattern`, la tierra `leafy_grass`,
las matas `grass_bermuda_01` y las ollas `pot_enamel_01`. Y las de ambientCG: las briznas `Foliage001` y
`Foliage002`, las hojas secas `LeafSet013` y la tabla `Wood096`.

**El pasto y las hojas** son copias de unas plantillas, una por punto, con los nodos de geometría. Dónde va cada
una lo dice nudos/pasto.py, que también aparta las que taparían el nudo.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aspecto as asp  # noqa: E402
import escena as e  # noqa: E402
import seguidos as seg  # noqa: E402
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from nudos import pasto as donde  # noqa: E402
from nudos.utileria import Tronco, cumbrera_como_arista  # noqa: E402

CAPTURA = 212.5          # d: la altura desde donde se tomó el HDRI del campamento (1,7 m)
LEJOS = (3000.0, 6000.0)  # d: de 25 a 50 m, la tierra pasa de la de luz a la del HDRI tal cual
PEDAZO, CERCA = 25.0, 1000.0       # d: de qué tamaño son los pedazos de la tierra, y hasta dónde van de ese tamaño
HORIZONTE, CRECE = 400000.0, 1.6   # d: hasta dónde llega, y cuánto crecen de CERCA en adelante
CORTEZA = "texturas/bark_bluegum/bark_bluegum_{}_4k.jpg"
TEJIDO = "texturas/book_pattern/book_pattern_{}_2k.jpg"
SUELO = "texturas/leafy_grass/leafy_grass_{}_2k.jpg"
MATAS = "modelos/grass_bermuda_01/grass_bermuda_01_2k.gltf"
OLLA = "modelos/pot_enamel_01/pot_enamel_01_2k.gltf"
AMBIENTCG = "texturas/{0}/{0}_2K-JPG_{1}.jpg"
OLLA_R = 11.25           # d: el radio del cuerpo de la olla del modelo (18 cm)
N = asp.Nodos


class Estado:
    """Lo de un lugar mientras se arma: la carpeta de recursos, los materiales hechos, los modelos
    importados, lo que aparta el pasto y el azar (el mismo en cada corrida)."""

    def __init__(self, recursos: str, semilla: int = 431):
        self.recursos = recursos
        self.mat = {}
        self.modelos = {}
        self.excluir = []
        self.objetos = {}     # nombre del catálogo → [(objeto de Blender, su matriz en su lugar)]
        self.rng = np.random.default_rng(semilla)


S = Estado("")


# --------------------------------------------------------------------------
# Mallas
# --------------------------------------------------------------------------
def malla(nombre, V, F, uv=None, suave_=True):
    """Una malla de cuadriláteros (F: (m, 4)) o de triángulos (F: (m, 3)), con su uv por vértice o
    por esquina."""
    V = np.asarray(V, np.float32)
    F = np.asarray(F, np.int32)
    k = F.shape[1]
    m = bpy.data.meshes.new(nombre)
    m.vertices.add(len(V))
    m.vertices.foreach_set("co", V.ravel())
    m.loops.add(F.size)
    m.loops.foreach_set("vertex_index", F.ravel())
    m.polygons.add(len(F))
    m.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32))
    m.update(calc_edges=True)
    if uv is not None:
        capa = m.uv_layers.new(name="UVMap")
        uv = np.asarray(uv, np.float32)
        if len(uv) == len(V) and len(uv) != F.size:
            uv = uv[F.ravel()]
        capa.data.foreach_set("uv", uv.ravel())
    m.polygons.foreach_set("use_smooth", np.full(len(F), suave_))
    return m


def objeto(nombre, m, materiales=()):
    for x in materiales:
        m.materials.append(x)
    ob = bpy.data.objects.new(nombre, m)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rejilla(filas, cols):
    """Las caras de una rejilla de filas × cols vértices, cerrada en las columnas (un anillo)."""
    F = []
    for i in range(filas - 1):
        for j in range(cols):
            a, b = i * cols + j, i * cols + (j + 1) % cols
            F.append((a, b, b + cols, a + cols))
    return np.array(F, np.int32)


def uv_vuelta(F, lados, u, v):
    """La uv por esquina de una malla de anillos: u de 0 a 1 en la vuelta y, en las caras que cierran
    el anillo, la columna 0 con u = 1, para que la foto no tenga costura."""
    uvl = np.column_stack([u, v])[F.ravel()].reshape(-1, F.shape[1], 2).copy()
    col = F % lados
    cruza = (col.max(axis=1) == lados - 1) & (col.min(axis=1) == 0)
    uvl[..., 0][cruza[:, None] & (col == 0)] += 1.0
    return uvl.reshape(-1, 2)


def torno(perfil, lados=48, centro=(0, 0, 0)):
    """El sólido de revolución de un perfil [(r, z)] alrededor de z."""
    P = np.asarray(perfil, float)
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    V = np.array([[r * math.cos(a), r * math.sin(a), z] for r, z in P for a in t]) + np.asarray(centro)
    uv = np.array([[a / (2 * math.pi), i / max(1, len(P) - 1)] for i in range(len(P)) for a in t])
    return V, rejilla(len(P), lados), uv


def toro(R, r, lados=40, anillo=16):
    a = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    b = np.linspace(0, 2 * math.pi, anillo, endpoint=False)
    V = np.array([[(R + r * math.cos(bb)) * math.cos(aa), (R + r * math.cos(bb)) * math.sin(aa), r * math.sin(bb)]
                  for aa in a for bb in b])
    F = [(i * anillo + j, ((i + 1) % lados) * anillo + j, ((i + 1) % lados) * anillo + (j + 1) % anillo,
          i * anillo + (j + 1) % anillo) for i in range(lados) for j in range(anillo)]
    return V, np.array(F, np.int32)


def ruido(x, y, semilla, octavas=((0.07, 1.0), (0.19, 0.5), (0.51, 0.25))):
    """Un ruido barato y suave hecho de senos, para deformar las mallas."""
    r = np.random.default_rng(semilla)
    total = 0.0
    for f, amp in octavas:
        for _ in range(3):
            fx, fy, ph = r.normal(0, f), r.normal(0, f), r.uniform(0, 2 * math.pi)
            total = total + amp * np.sin(fx * x + fy * y + ph) / 3
    return total


# --------------------------------------------------------------------------
# Nodos
# --------------------------------------------------------------------------
def lin(c):
    return tuple(float(x) for x in e.lineal(c))


def c4(x):
    if hasattr(x, "is_output"):
        return x
    x = tuple(float(v) for v in x)
    return x if len(x) == 4 else (*x, 1.0)


def mezclar(nn, f, a, b):
    return nn.mezclar(f, c4(a), c4(b))


def principled(nombre):
    m, n, l = e.material(nombre)
    n.clear()
    nn = N(m.node_tree)
    salida = nn.nuevo("ShaderNodeOutputMaterial")
    bsdf = nn.nuevo("ShaderNodeBsdfPrincipled")
    l.new(bsdf.outputs["BSDF"], salida.inputs["Surface"])
    return m, nn, bsdf


def salida_de(m):
    return next(x for x in m.node_tree.nodes if x.bl_idname == "ShaderNodeOutputMaterial")


def coords(nn, tipo="Object"):
    tc = nn.nuevo("ShaderNodeTexCoord")
    sep = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(tc.outputs[tipo], sep.inputs[0])
    return tc, sep


def vector(nn, x, y, z):
    c = nn.nuevo("ShaderNodeCombineXYZ")
    for s, v in zip(c.inputs, (x, y, z)):
        nn.poner(s, v)
    return c.outputs[0]


def ruido_n(nn, vec, escala, detalle=4.0, rugos=0.55):
    t = nn.nuevo("ShaderNodeTexNoise")
    t.inputs["Scale"].default_value = escala
    t.inputs["Detail"].default_value = detalle
    t.inputs["Roughness"].default_value = rugos
    nn.l.new(vec, t.inputs["Vector"])
    return t.outputs["Fac"]


def relieve(nn, bsdf, alto, fuerza, dist, normal=None):
    b = nn.nuevo("ShaderNodeBump")
    b.inputs["Strength"].default_value = fuerza
    b.inputs["Distance"].default_value = dist
    nn.l.new(alto, b.inputs["Height"])
    if normal is not None:
        nn.l.new(normal, b.inputs["Normal"])
    nn.l.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return b


def normales(nn, color, fuerza=1.0):
    """Un mapa de normales en tangente (la uv «UVMap»)."""
    nm = nn.nuevo("ShaderNodeNormalMap")
    nm.space = "TANGENT"
    nm.uv_map = "UVMap"
    nm.inputs["Strength"].default_value = fuerza
    nn.l.new(color, nm.inputs["Color"])
    return nm.outputs["Normal"]


def rojo(nn, color):
    s = nn.nuevo("ShaderNodeSeparateColor")
    nn.l.new(color, s.inputs[0])
    return s.outputs["Red"]


def suave(nn, x, a, b):
    """smoothstep(a, b, x): 0 antes de a, 1 después de b."""
    r = nn.nuevo("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nn.poner(r.inputs["Value"], x)
    r.inputs["From Min"].default_value = a
    r.inputs["From Max"].default_value = b
    return r.outputs["Result"]


def brillo(nn, col, f):
    """El color por un factor (un número o un socket)."""
    g = nn.nuevo("ShaderNodeCombineColor")
    for s in g.inputs[:3]:
        nn.poner(s, f)
    x = nn.nuevo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    x.inputs[0].default_value = 1.0
    nn.poner(nn.entrada(x, "A", "RGBA"), c4(col))
    nn.poner(nn.entrada(x, "B", "RGBA"), g.outputs[0])
    return nn.salida(x, "Result", "RGBA")


def multiplicar(nn, a, b):
    x = nn.nuevo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    x.inputs[0].default_value = 1.0
    nn.poner(nn.entrada(x, "A", "RGBA"), c4(a))
    nn.poner(nn.entrada(x, "B", "RGBA"), c4(b))
    return nn.salida(x, "Result", "RGBA")


def textura(clave, datos=False):
    """Una imagen de recursos/: el color en sRGB y los datos sin color."""
    ruta = os.path.join(S.recursos, clave)
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"falta {ruta} (config/recursos.yaml)")
    img = bpy.data.images.load(ruta, check_existing=True)
    if datos:
        img.colorspace_settings.name = "Non-Color"
    return img


def imagen(nn, img, vec):
    x = nn.nuevo("ShaderNodeTexImage")
    x.image = img
    x.extension = "REPEAT"
    nn.l.new(vec, x.inputs["Vector"])
    return x


def doble(nn, img, a, b, mezcla):
    """Una imagen tomada en dos lugares de la uv, mezclados por un ruido: así no se nota que se repite."""
    return nn.mezclar(mezcla, imagen(nn, img, a).outputs["Color"], imagen(nn, img, b).outputs["Color"])


def media_lineal(img):
    """El color medio de una imagen sRGB, en lineal (como lo ve el material)."""
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    c = px.reshape(-1, 4)[::7, :3].astype(np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).mean(axis=0)


def modelo(clave):
    """Los objetos de malla de un glTF de recursos/, importados una vez por lugar y fuera de la
    escena: se usan de plantilla."""
    if clave in S.modelos:
        return S.modelos[clave]
    ruta = os.path.join(S.recursos, clave)
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"falta {ruta} (config/recursos.yaml)")
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    for o in nuevos:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    S.modelos[clave] = {o.name: o for o in nuevos if o.type == "MESH"}
    return S.modelos[clave]


def mat(clave, f):
    if clave not in S.mat:
        S.mat[clave] = f()
    return S.mat[clave]


# --------------------------------------------------------------------------
# Materiales
# --------------------------------------------------------------------------
def material_corteza(nombre):
    """La corteza fotografiada del eucalipto blanco (`bark_bluegum`), en la uv del tronco: u, la vuelta
    (de 0 a 1, sin costura), y v, la altura medida en vueltas, así que cada tronco la lleva a su escala.
    Más clara y menos saturada que la foto, como los árboles del fondo, y abajo, la tierra que salpica."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "UV")
    so = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(tc.outputs["Object"], so.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    a = vector(nn, u, v, 0.0)
    b = vector(nn, nn.math("ADD", u, 0.37), nn.math("ADD", v, 0.61), 0.0)
    mez = suave(nn, ruido_n(nn, vector(nn, so.outputs["X"], so.outputs["Y"], nn.math("MULTIPLY", so.outputs["Z"], 0.6)),
                            0.012, 2.0, 0.5), 0.42, 0.58)
    mapas = {k: doble(nn, textura(CORTEZA.format(k), k != "diff"), a, b, mez) for k in ("diff", "rough", "nor_gl", "disp")}
    hsv = nn.nuevo("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.78
    hsv.inputs["Value"].default_value = 1.7
    nn.poner(hsv.inputs["Color"], mapas["diff"])
    zona = ruido_n(nn, vector(nn, so.outputs["X"], so.outputs["Y"], nn.math("MULTIPLY", so.outputs["Z"], 0.35)), 0.009, 3.0, 0.55)
    col = brillo(nn, hsv.outputs["Color"], nn.math("ADD", 0.86, nn.math("MULTIPLY", zona, 0.28)))
    z = so.outputs["Z"]
    col = mezclar(nn, nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, suave(nn, z, 0.0, 18.0)), 0.4), col, lin((70, 58, 44)))
    col = brillo(nn, col, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, suave(nn, z, 20.0, 90.0)), 0.3)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.35, nn.math("MULTIPLY", rojo(nn, mapas["rough"]), 0.6)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    relieve(nn, bsdf, rojo(nn, mapas["disp"]), 0.35, 0.5, normales(nn, mapas["nor_gl"]))
    return m


def material_tira(nombre):
    """Las tiras de corteza que se despegan: por fuera, la corteza vieja; por dentro, rojiza."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "Object")
    geo = nn.nuevo("ShaderNodeNewGeometry")
    f = ruido_n(nn, vector(nn, sep.outputs["X"], sep.outputs["Y"], nn.math("MULTIPLY", sep.outputs["Z"], 0.12)), 0.9, 5.0, 0.6)
    fuera = nn.rampa(f, [(0.3, lin((104, 98, 90))), (0.7, lin((156, 150, 140)))])
    dentro = nn.rampa(f, [(0.3, lin((118, 84, 60))), (0.7, lin((162, 120, 86)))])
    nn.l.new(mezclar(nn, geo.outputs["Backfacing"], fuera, dentro), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    relieve(nn, bsdf, f, 0.5, 0.2)
    return m


def material_madera_viva(nombre, claro, oscuro, corteza=0.0):
    """La madera de un poste clavado, con corteza a medias: la veta a lo largo de z local. Los palos pelados
    llevan la del video (aspecto.material_rollizo) y la tabla de la repisa, la suya (material_tabla)."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "Object")
    x, y, z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    fibra = ruido_n(nn, vector(nn, nn.math("MULTIPLY", x, 1.6), nn.math("MULTIPLY", y, 1.6), nn.math("MULTIPLY", z, 0.045)), 3.0, 6.0, 0.62)
    mancha = ruido_n(nn, vector(nn, x, y, nn.math("MULTIPLY", z, 0.2)), 0.12, 3.0, 0.5)
    nudo = nn.nuevo("ShaderNodeTexVoronoi")
    nudo.inputs["Scale"].default_value = 0.05
    nn.l.new(vector(nn, nn.math("MULTIPLY", x, 0.6), nn.math("MULTIPLY", y, 0.6), z), nudo.inputs["Vector"])
    punto = nn.math("SUBTRACT", 1.0, nn.math("DIVIDE", nudo.outputs["Distance"], 0.07), clamp=True)
    col = nn.rampa(fibra, [(0.3, lin(oscuro)), (0.7, lin(claro))])
    col = mezclar(nn, nn.math("MULTIPLY", mancha, 0.5), col, lin((150, 146, 136)))
    col = mezclar(nn, punto, col, lin((84, 60, 40)))
    if corteza:
        sale = ruido_n(nn, vector(nn, nn.math("MULTIPLY", x, 0.5), nn.math("MULTIPLY", y, 0.5), nn.math("MULTIPLY", z, 0.08)), 0.4, 4.0, 0.6)
        cort = nn.rampa(fibra, [(0.3, lin((58, 44, 32))), (0.7, lin((96, 76, 56)))])
        col = mezclar(nn, nn.math("GREATER_THAN", sale, 1.0 - corteza), col, cort)
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    relieve(nn, bsdf, nn.math("ADD", fibra, nn.math("MULTIPLY", punto, -1.0)), 0.35, 0.05)
    return m


def ambientcg(nn, cual, tipo, vec):
    """El color de un mapa de ambientCG: el color en sRGB y los demás sin color."""
    return imagen(nn, textura(AMBIENTCG.format(cual, tipo), tipo != "Color"), vec).outputs["Color"]


def material_tabla(nombre):
    """La tabla aserrada de la repisa: pino fotografiado con sus nudos (`Wood096`, un cuadro de 50 cm), con la veta
    a lo largo de z local. Algo más oscura y cálida que la foto: con el color del video quedaba rosada."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "Object")
    vec = vector(nn, nn.math("DIVIDE", nn.math("ADD", sep.outputs["X"], sep.outputs["Y"]), 62.5),
                 nn.math("DIVIDE", sep.outputs["Z"], 62.5), 0.0)
    hsv = nn.nuevo("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = 0.85
    nn.l.new(ambientcg(nn, "Wood096", "Color", vec), hsv.inputs["Color"])
    nn.l.new(mezclar(nn, 0.3, hsv.outputs["Color"], lin((206, 168, 116))), bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.1, nn.math("MULTIPLY", rojo(nn, ambientcg(nn, "Wood096", "Roughness", vec)), 0.9)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    relieve(nn, bsdf, rojo(nn, ambientcg(nn, "Wood096", "Displacement", vec)), 0.3, 0.06)
    return m


def material_peltre(nombre, base=(236, 234, 228), borde=(22, 44, 110)):
    """El peltre de las tazas: blanco con el borde azul (el atributo «alto_borde» del objeto) y algún
    golpe saltado."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "Object")
    arriba = nn.nuevo("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="alto_borde")
    alto = next(s for s in arriba.outputs if s.name in ("Fac", "Factor"))
    col = mezclar(nn, nn.math("GREATER_THAN", sep.outputs["Z"], alto), lin(base), lin(borde))
    golpe = nn.nuevo("ShaderNodeTexVoronoi")
    golpe.inputs["Scale"].default_value = 0.35
    nn.l.new(tc.outputs["Object"], golpe.inputs["Vector"])
    col = mezclar(nn, nn.math("LESS_THAN", golpe.outputs["Distance"], 0.045), col, lin((20, 20, 22)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Coat Weight"].default_value = 0.4
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    return m


def material_suelo_removido(nombre):
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn)
    f = ruido_n(nn, tc.outputs["Object"], 0.9, 6.0, 0.6)
    nn.l.new(nn.rampa(f, [(0.3, lin((62, 48, 36))), (0.7, lin((104, 84, 62)))]), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    relieve(nn, bsdf, f, 0.8, 0.3)
    return m


def material_laton(nombre):
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "Object")
    f = ruido_n(nn, tc.outputs["Object"], 1.3, 4.0, 0.6)
    nn.l.new(nn.rampa(f, [(0.35, lin((150, 120, 70))), (0.7, lin((206, 176, 112)))]), bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 1.0
    nn.l.new(nn.math("ADD", 0.26, nn.math("MULTIPLY", f, 0.25)), bsdf.inputs["Roughness"])
    return m


def linea(nn, x, d0, medio=0.05):
    """1 sobre la línea x = d0 (de unos 2·medio d de ancho), 0 lejos de ella."""
    return nn.math("SUBTRACT", 1.0, suave(nn, nn.math("ABSOLUTE", nn.math("SUBTRACT", x, d0)), medio * 0.6, medio * 1.6))


def puntada(nn, a_lo_largo, largo=0.45, lleno=0.68):
    """Las puntadas de una costura: 1 en cada puntada y 0 entre ellas, a lo largo de la costura."""
    return nn.math("LESS_THAN", nn.math("FRACT", nn.math("DIVIDE", a_lo_largo, largo)), lleno)


def abanico(nn, U, V, pu, pv, pico, n, fase):
    """Las arrugas que salen de un ojal hacia el centro de la tela: rayos de un abanico (n por vuelta),
    más marcados a `pico` d del ojal y que se pierden lejos de él."""
    du, dv = nn.math("SUBTRACT", U, pu), nn.math("SUBTRACT", V, pv)
    r = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", du, du), nn.math("MULTIPLY", dv, dv)))
    ola = nn.math("SINE", nn.math("ADD", nn.math("MULTIPLY", nn.math("ARCTAN2", dv, du), n), fase))
    x = nn.math("DIVIDE", r, pico)
    return nn.math("MULTIPLY", ola, nn.math("MULTIPLY", x, nn.math("EXPONENT", nn.math("SUBTRACT", 1.0, x))))


def material_lona(nombre, rgb, lado=375.0, borde=3.5):
    """Una lona de algodón de `lado` d, igual por las dos caras, con la uv de 0 a 1 en las esquinas de la
    tela (como la de T21e): el relieve del tejido fotografiado (`book_pattern`, un cuadro de 30 cm),
    el dobladillo de 2,5 cm con sus dos costuras, la costura del medio (es de dos paños, en u = ½), los
    refuerzos de las esquinas y de los ojales del medio, las arrugas que salen de cada ojal (a `borde` d
    de los bordes), los dobleces de cuando estuvo guardada, la cara de arriba gastada por el sol, tierra
    cerca de las esquinas de los lados y la luz que pasa por la tela."""
    m, nn, bsdf = principled(nombre)
    tc, sep = coords(nn, "UV")
    L = lado
    U, V = nn.math("MULTIPLY", sep.outputs["X"], L), nn.math("MULTIPLY", sep.outputs["Y"], L)
    du = nn.math("MINIMUM", U, nn.math("SUBTRACT", L, U))
    dv = nn.math("MINIMUM", V, nn.math("SUBTRACT", L, V))
    filo = nn.math("MINIMUM", du, dv)
    a_lo_largo = nn.mezclar(nn.math("LESS_THAN", dv, du), V, U, tipo="FLOAT")
    dobladillo = nn.math("SUBTRACT", 1.0, suave(nn, filo, 3.0, 3.25))
    pliegue = linea(nn, filo, 3.1, 0.25)
    costura = nn.math("MULTIPLY", nn.math("MAXIMUM", linea(nn, filo, 0.55), linea(nn, filo, 2.55)), puntada(nn, a_lo_largo))
    esq = nn.math("MAXIMUM", du, dv)
    parche_e = nn.math("SUBTRACT", 1.0, suave(nn, esq, 15.6, 15.9))
    costura = nn.math("MAXIMUM", costura, nn.math("MULTIPLY", linea(nn, esq, 15.1), puntada(nn, nn.math("ADD", U, V))))
    centro_u = nn.math("ABSOLUTE", nn.math("SUBTRACT", U, L / 2))
    centro_v = nn.math("ABSOLUTE", nn.math("SUBTRACT", V, L / 2))
    mm = nn.math("MINIMUM", nn.math("MAXIMUM", nn.math("DIVIDE", centro_u, 7.0), nn.math("DIVIDE", dv, 10.0)),
                 nn.math("MAXIMUM", nn.math("DIVIDE", centro_v, 7.0), nn.math("DIVIDE", du, 10.0)))
    parche_m = nn.math("SUBTRACT", 1.0, suave(nn, mm, 0.975, 1.0))
    costura = nn.math("MAXIMUM", costura, nn.math("MULTIPLY", linea(nn, mm, 0.94, 0.006), puntada(nn, nn.math("ADD", U, V))))
    panos = nn.math("SUBTRACT", 1.0, suave(nn, centro_u, 0.7, 0.95))
    costura = nn.math("MAXIMUM", costura, nn.math("MULTIPLY", linea(nn, centro_u, 0.45), puntada(nn, V)))
    doble_ = nn.math("MAXIMUM", nn.math("MAXIMUM", dobladillo, parche_e), nn.math("MAXIMUM", parche_m, panos))
    # Las arrugas: un abanico desde cada ojal, torcido por un ruido, cada arruga con su fuerza.
    fase = nn.math("MULTIPLY", ruido_n(nn, vector(nn, U, V, 0.0), 0.03, 3.0, 0.5), 9.0)
    b, h = borde, L / 2
    ojales = [((b, b), 18.0, 14.0, 0.5), ((L - b, b), 18.0, 14.0, 0.5), ((L - b, L - b), 18.0, 14.0, 0.5),
              ((b, L - b), 18.0, 14.0, 0.5), ((h, b), 9.0, 18.0, 0.5), ((L - b, h), 9.0, 18.0, 0.5),
              ((h, L - b), 9.0, 18.0, 0.5), ((b, h), 9.0, 18.0, 0.5)]
    arr = None
    for k, ((pu, pv), pico, n, peso) in enumerate(ojales):
        a = nn.math("MULTIPLY", abanico(nn, U, V, pu, pv, pico, n, nn.math("ADD", fase, 1.7 * k)), peso)
        arr = a if arr is None else nn.math("ADD", arr, a)
    fuerza = ruido_n(nn, vector(nn, nn.math("ADD", U, V), 0.0, 0.0), 0.08, 2.0, 0.5)
    arr = nn.math("MULTIPLY", arr, nn.math("ADD", 0.3, nn.math("MULTIPLY", fuerza, 1.4)))
    blando = ruido_n(nn, vector(nn, U, V, 0.0), 0.025, 3.0, 0.5)
    doblez = None
    for coord, otra in ((U, V), (V, U)):
        tor = nn.math("MULTIPLY", ruido_n(nn, vector(nn, otra, coord, 0.0), 0.02, 2.0, 0.5), 3.0)
        f = nn.math("FRACT", nn.math("DIVIDE", nn.math("ADD", coord, tor), L / 8))
        d = nn.math("MULTIPLY", nn.math("ABSOLUTE", nn.math("SUBTRACT", f, 0.5)), L / 8)
        lin_ = nn.math("SUBTRACT", 1.0, suave(nn, nn.math("SUBTRACT", L / 16, d), 0.0, 1.6))
        doblez = lin_ if doblez is None else nn.math("MAXIMUM", doblez, lin_)
    hilo_u = ruido_n(nn, vector(nn, nn.math("MULTIPLY", U, 0.2), nn.math("MULTIPLY", V, 7.0), 0.0), 1.0, 2.0, 0.5)
    hilo_v = ruido_n(nn, vector(nn, nn.math("MULTIPLY", U, 7.0), nn.math("MULTIPLY", V, 0.2), 0.0), 1.0, 2.0, 0.5)
    # El color: manchas grandes, hilos más gruesos, la cara de arriba gastada y tierra cerca de las
    # esquinas de los lados.
    c = np.asarray(lin(rgb))
    mancha = ruido_n(nn, vector(nn, U, V, 0.0), 1 / 45.0, 4.0, 0.55)
    col = brillo(nn, tuple(c), nn.math("ADD", 0.9, nn.math("MULTIPLY", mancha, 0.2)))
    col = brillo(nn, col, nn.math("ADD", 0.955, nn.math("MULTIPLY", nn.math("ADD", hilo_u, hilo_v), 0.045)))
    geo = nn.nuevo("ShaderNodeNewGeometry")
    gastado = nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, geo.outputs["Backfacing"]),
                      nn.math("ADD", 0.06, nn.math("MULTIPLY", mancha, 0.12)))
    col = brillo(nn, col, nn.math("ADD", 0.96, nn.math("MULTIPLY", ruido_n(nn, vector(nn, U, V, 0.0), 0.7, 3.0, 0.5), 0.08)))
    col = mezclar(nn, gastado, col, tuple(c * 0.55 + np.asarray(lin((150, 150, 132))) * 0.55))
    tierra_ = None
    for pu, pv in ((L, 0), (0, L)):
        d2 = nn.math("ADD", nn.math("MULTIPLY", nn.math("SUBTRACT", U, pu), nn.math("SUBTRACT", U, pu)),
                     nn.math("MULTIPLY", nn.math("SUBTRACT", V, pv), nn.math("SUBTRACT", V, pv)))
        t = nn.math("EXPONENT", nn.math("DIVIDE", nn.math("SQRT", d2), -55.0))
        tierra_ = t if tierra_ is None else nn.math("MAXIMUM", tierra_, t)
    sucio = nn.math("MULTIPLY", tierra_, suave(nn, ruido_n(nn, vector(nn, U, V, 0.0), 0.25, 5.0, 0.65), 0.45, 0.8))
    col = mezclar(nn, nn.math("MULTIPLY", sucio, 0.3), col, lin((96, 84, 62)))
    col = brillo(nn, col, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", doble_, 0.06)))
    col = mezclar(nn, nn.math("MULTIPLY", costura, 0.85), col, lin((170, 162, 124)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    bsdf.inputs["Sheen Weight"].default_value = 0.2
    bsdf.inputs["Sheen Roughness"].default_value = 0.6
    alto = nn.math("ADD", nn.math("MULTIPLY", arr, 0.6), nn.math("MULTIPLY", blando, 0.9))
    alto = nn.math("ADD", alto, nn.math("MULTIPLY", nn.math("MULTIPLY", doblez, suave(nn, blando, 0.35, 0.65)), 0.08))
    alto = nn.math("ADD", alto, nn.math("MULTIPLY", doble_, 0.12))
    alto = nn.math("ADD", alto, nn.math("MULTIPLY", pliegue, -0.08))
    alto = nn.math("ADD", alto, nn.math("MULTIPLY", costura, 0.05))
    # El tejido fotografiado: un cuadro de 30 cm (37,5 d), su relieve y su aspereza, sin su color.
    vt = vector(nn, nn.math("DIVIDE", U, 37.5), nn.math("DIVIDE", V, 37.5), 0.0)
    nor_t, rug_t, alt_t = (imagen(nn, textura(TEJIDO.format(k), True), vt).outputs["Color"] for k in ("nor_gl", "rough", "disp"))
    alto = nn.math("ADD", alto, nn.math("MULTIPLY", rojo(nn, alt_t), 0.05))
    nn.l.new(nn.math("ADD", 0.7, nn.math("MULTIPLY", rojo(nn, rug_t), 0.28)), bsdf.inputs["Roughness"])
    bump = relieve(nn, bsdf, alto, 1.0, 1.0, normales(nn, nor_t, 1.6))
    # La luz que pasa por la tela (menos donde va doble), como una lona de verdad a contraluz.
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    nn.l.new(brillo(nn, col, 1.25), tr.inputs["Color"])
    nn.l.new(bump.outputs["Normal"], tr.inputs["Normal"])
    mez = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(nn.math("MULTIPLY", 0.24, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", doble_, 0.6))), mez.inputs[0])
    salida = salida_de(m)
    nn.l.new(bsdf.outputs["BSDF"], mez.inputs[1])
    nn.l.new(tr.outputs["BSDF"], mez.inputs[2])
    nn.l.new(mez.outputs[0], salida.inputs["Surface"])
    for prop, val in (("thickness_mode", "SLAB"), ("use_thickness_from_shadow", False)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    if "Thickness" in salida.inputs:
        salida.inputs["Thickness"].default_value = 0.0
    return m


# --------------------------------------------------------------------------
# La tierra
# --------------------------------------------------------------------------
def irradiancia(img):
    """La irradiancia del HDRI sobre un plano horizontal (en las unidades de sus píxeles)."""
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3].astype(np.float64)
    elev = (np.arange(h) + 0.5) / h * math.pi - math.pi / 2          # fila 0: abajo
    peso = np.where(elev > 0, np.sin(elev) * np.cos(elev), 0.0) * (math.pi / h) * (2 * math.pi / w)
    return (px * peso[:, None, None]).sum(axis=(0, 1))


def calibrar(escena, ob, sol, carpeta):
    """La luz que EEVEE le da a la tierra donde nada la tapa, por canal (E/π de un blanco): un cuadro
    de 48 × 27 de la tierra blanca, en OpenEXR y vista Standard, desde 4 m sobre un punto a 20 m del
    centro hacia el sol."""
    blanco, nn, bsdf = principled("blanco-calibra")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    viejo = ob.data.materials[0]
    ob.data.materials[0] = blanco
    vs, rd = escena.view_settings, escena.render
    im = rd.image_settings
    guardado = (vs.view_transform, vs.look, vs.exposure, rd.resolution_x, rd.resolution_y, rd.resolution_percentage,
                im.file_format, im.color_depth, im.color_mode, escena.camera, rd.filepath)
    vs.view_transform, vs.look, vs.exposure = "Standard", "None", 0.0
    rd.resolution_x, rd.resolution_y, rd.resolution_percentage = 48, 27, 100
    im.file_format, im.color_depth, im.color_mode = "OPEN_EXR", "32", "RGB"
    cam = bpy.data.objects.new("calibra", bpy.data.cameras.new("calibra"))
    escena.collection.objects.link(cam)
    cam.location = Vector((sol[0] * 2500.0, sol[1] * 2500.0, 500.0))
    cam.data.angle = math.radians(20.0)
    cam.data.clip_end = 2000.0
    escena.camera = cam
    ruta = os.path.join(carpeta, "_calibra.exr")
    rd.filepath = ruta
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(ruta)
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    medio = px.reshape(-1, 4)[:, :3].mean(axis=0)
    bpy.data.images.remove(img)
    os.remove(ruta)
    ob.data.materials[0] = viejo
    (vs.view_transform, vs.look, vs.exposure, rd.resolution_x, rd.resolution_y, rd.resolution_percentage,
     im.file_format, im.color_depth, im.color_mode, escena.camera, rd.filepath) = guardado
    bpy.data.objects.remove(cam)
    bpy.data.materials.remove(blanco)
    return medio


def en_pedazos():
    """La tierra, en pedazos de PEDAZO d hasta CERCA y cada vez más grandes hasta HORIZONTE: los vértices, las caras y la
    uv. En un solo cuadrado, con los vértices a 400 000 d, los 32 bits de la tarjeta no alcanzan: el plano caía en otro
    lugar en cada cuadro, la foto se corría hasta medio píxel, y las hojas, la tierra removida y la lona doblada
    aparecían y desaparecían (Gabriel, 30 nov: «se mueven y parpadean»)."""
    x = list(np.arange(0.0, CERCA + 1e-6, PEDAZO))
    while x[-1] < HORIZONTE:
        x.append(min(HORIZONTE, x[-1] * CRECE))
    x = np.array([-v for v in x[:0:-1]] + x)
    n = len(x)
    X, Y = np.meshgrid(x, x, indexing="ij")
    V = np.stack([X.ravel(), Y.ravel(), np.zeros(n * n)], axis=1)
    a = np.arange(n * n).reshape(n, n)[:-1, :-1].ravel()
    return V, np.stack([a, a + n, a + n + 1, a + 1], axis=1), V[:, :2] / 250.0


def tierra(escena, a, sol, carpeta):
    """La tierra: el suelo del HDRI proyectado desde CAPTURA, con la luz calibrada y el detalle de
    `leafy_grass` (dividido por su color medio, tomado dos veces para que no se repita), y más allá de
    LEJOS, el HDRI tal cual. Devuelve el objeto."""
    img = next(i for i in bpy.data.images if i.filepath and i.filepath.endswith(".hdr"))
    E = irradiancia(img)
    m, nn, bsdf = principled("tierra")
    geo = nn.nuevo("ShaderNodeNewGeometry")
    rel = nn.nuevo("ShaderNodeVectorMath", operation="SUBTRACT")
    nn.l.new(geo.outputs["Position"], rel.inputs[0])
    rel.inputs[1].default_value = (0.0, 0.0, CAPTURA)
    dirn = nn.nuevo("ShaderNodeVectorMath", operation="NORMALIZE")
    nn.l.new(rel.outputs["Vector"], dirn.inputs[0])
    mapa = nn.nuevo("ShaderNodeMapping")
    mapa.inputs["Rotation"].default_value = (0.0, 0.0, a.get("hdri_giro", 0.0))
    nn.l.new(dirn.outputs["Vector"], mapa.inputs["Vector"])
    env = nn.nuevo("ShaderNodeTexEnvironment")
    env.image = img
    nn.l.new(mapa.outputs["Vector"], env.inputs["Vector"])
    proy = nn.nuevo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    proy.inputs[0].default_value = 1.0
    nn.poner(nn.entrada(proy, "A", "RGBA"), env.outputs["Color"])
    factor = nn.entrada(proy, "B", "RGBA")
    factor.default_value = (*[float(x) for x in math.pi / E], 1.0)
    tc, sep = coords(nn, "Object")
    x_, y_ = sep.outputs["X"], sep.outputs["Y"]
    va = vector(nn, nn.math("DIVIDE", x_, 250.0), nn.math("DIVIDE", y_, 250.0), 0.0)
    vb = vector(nn, nn.math("ADD", nn.math("DIVIDE", y_, 250.0), 0.43), nn.math("ADD", nn.math("DIVIDE", x_, -250.0), 0.17), 0.0)
    mez = suave(nn, ruido_n(nn, tc.outputs["Object"], 0.004, 2.0, 0.5), 0.42, 0.58)
    imgs = {k: textura(SUELO.format(k), k != "diff") for k in ("diff", "nor_gl", "rough", "disp")}
    dif, nor, rug, alt = (doble(nn, imgs[k], va, vb, mez) for k in ("diff", "nor_gl", "rough", "disp"))
    media = media_lineal(imgs["diff"])
    det = multiplicar(nn, dif, (*[float(1.0 / max(x, 1e-4)) for x in media], 1.0))
    det = mezclar(nn, 0.85, (1.0, 1.0, 1.0), det)
    nn.l.new(multiplicar(nn, nn.salida(proy, "Result", "RGBA"), det), bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.72, nn.math("MULTIPLY", rojo(nn, rug), 0.28)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    relieve(nn, bsdf, rojo(nn, alt), 0.5, 0.6, normales(nn, nor))
    emi = nn.nuevo("ShaderNodeEmission")
    nn.l.new(env.outputs["Color"], emi.inputs["Color"])
    emi.inputs["Strength"].default_value = float(a.get("hdri_fuerza", 1.0)) * float(a.get("luz", 1.0))
    rr = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", x_, x_), nn.math("MULTIPLY", y_, y_)))
    lejos = nn.nuevo("ShaderNodeMapRange")
    lejos.inputs["From Min"].default_value, lejos.inputs["From Max"].default_value = LEJOS
    nn.l.new(rr, lejos.inputs["Value"])
    mz = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(lejos.outputs["Result"], mz.inputs[0])
    nn.l.new(bsdf.outputs["BSDF"], mz.inputs[1])
    nn.l.new(emi.outputs["Emission"], mz.inputs[2])
    nn.l.new(mz.outputs[0], salida_de(m).inputs["Surface"])
    V, F, uv = en_pedazos()
    ob = objeto("tierra", malla("tierra", V, F, uv), [m])
    # Sin sombra propia: con ella, la tierra se sombreaba a sí misma en algunos cuadros, según
    # dónde quedaban los palos que se mueven (en la mesa, el brillo saltaba de 64 a 43 y las hojas brillaban
    # como puntos blancos; lo encontró T22b el 29 nov). Nada queda debajo de la tierra que pueda tapar.
    ob.visible_shadow = False
    luz = calibrar(escena, ob, sol, carpeta)
    factor.default_value = (*[float(1.0 / max(x, 1e-6)) for x in luz], 1.0)
    print(f"tierra: E/π medido {luz.round(4)}, con el HDRI {(E / math.pi).round(4)}", flush=True)
    return ob


def color_del_suelo(nn, a):
    """El color de la tierra en ese punto: el del HDRI proyectado, con la calibración de `tierra`. Así cada mata
    toma el tono y las sombras de la foto donde crece, y no se ve pegada."""
    m = bpy.data.materials["tierra"]
    env = next(x for x in m.node_tree.nodes if x.bl_idname == "ShaderNodeTexEnvironment")
    mult = next(k.to_node for k in env.outputs["Color"].links if k.to_node.bl_idname == "ShaderNodeMix")
    factor = next(x for x in mult.inputs if x.name == "B" and x.type == "RGBA").default_value
    geo = nn.nuevo("ShaderNodeNewGeometry")
    sep = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(geo.outputs["Position"], sep.inputs[0])
    dirn = nn.nuevo("ShaderNodeVectorMath", operation="NORMALIZE")
    nn.l.new(vector(nn, sep.outputs["X"], sep.outputs["Y"], -CAPTURA), dirn.inputs[0])
    mapa = nn.nuevo("ShaderNodeMapping")
    mapa.inputs["Rotation"].default_value = (0.0, 0.0, a.get("hdri_giro", 0.0))
    nn.l.new(dirn.outputs["Vector"], mapa.inputs["Vector"])
    x = nn.nuevo("ShaderNodeTexEnvironment")
    x.image = env.image
    nn.l.new(mapa.outputs["Vector"], x.inputs["Vector"])
    return multiplicar(nn, x.outputs["Color"], tuple(float(v) for v in factor))


def atada(nn, bsdf, col, a, media, cuanto):
    """El color de la foto, llevado en `cuanto` al tono de la tierra de ese punto."""
    relativo = multiplicar(nn, col, tuple(float(1 / x) for x in media))
    suelo = multiplicar(nn, color_del_suelo(nn, a), relativo)
    nn.l.new(mezclar(nn, cuanto, col, brillo(nn, suelo, 1.15)), bsdf.inputs["Base Color"])


def hacia_arriba(nn, bsdf, normal=None, cuanto=0.8):
    """La normal de la brizna, llevada en `cuanto` hacia arriba: se ilumina como la tierra donde crece. Con la suya,
    el pasto salía casi negro a contraluz."""
    if normal is None:
        normal = nn.nuevo("ShaderNodeNewGeometry").outputs["Normal"]
    mz = nn.nuevo("ShaderNodeMix", data_type="VECTOR")
    mz.inputs[0].default_value = cuanto
    a, b = [x for x in mz.inputs if x.enabled and x.type == "VECTOR"]
    nn.l.new(normal, a)
    nn.l.new(vector(nn, 0.0, 0.0, 1.0), b)
    nz = nn.nuevo("ShaderNodeVectorMath", operation="NORMALIZE")
    nn.l.new(next(x for x in mz.outputs if x.enabled and x.type == "VECTOR"), nz.inputs[0])
    nn.l.new(nz.outputs["Vector"], bsdf.inputs["Normal"])


def translucida(m, nn, bsdf, cuanto=0.22):
    """Un poco de la luz pasa a través de la hoja."""
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    for k in bsdf.inputs["Base Color"].links:
        nn.l.new(k.from_socket, tr.inputs["Color"])
    mz = nn.nuevo("ShaderNodeMixShader")
    mz.inputs[0].default_value = cuanto
    nn.l.new(bsdf.outputs["BSDF"], mz.inputs[1])
    nn.l.new(tr.outputs["BSDF"], mz.inputs[2])
    nn.l.new(mz.outputs[0], salida_de(m).inputs["Surface"])


def recortada(m):
    for prop, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        if hasattr(m, prop):
            setattr(m, prop, val)


def opacidad(img):
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(img.size[1], img.size[0], 4)[..., 0]


def media_pintada(img, op=None):
    """El color medio, en lineal, de lo que se ve de una imagen: donde la opacidad pasa de la mitad o, sin ella,
    donde no es negra."""
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    c = px.reshape(-1, 4)[:, :3]
    c = c[op.ravel() > 0.5] if op is not None else c[c.max(axis=1) > 0.02]
    c = c[::11].astype(float)
    return np.maximum(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).mean(axis=0), 1e-3)


def material_atlas(nombre, cual, a, tono=None, cuanto=0.5, arriba=True):
    """El material de un atlas de ambientCG (briznas u hojas), recortado por su opacidad y llevado en `cuanto` al
    tono de la tierra. `tono`: (cuánto, color), para secar una hoja verde. Da el material, las cajas de sus piezas
    y el ancho de la foto entre su alto."""
    m, nn, bsdf = principled(nombre)
    uv = coords(nn, "UV")[0].outputs["UV"]
    col = ambientcg(nn, cual, "Color", uv)
    op = opacidad(textura(AMBIENTCG.format(cual, "Opacity"), True))
    media = media_pintada(textura(AMBIENTCG.format(cual, "Color")), op)
    if tono is not None:
        gris = nn.nuevo("ShaderNodeRGBToBW")
        nn.l.new(col, gris.inputs[0])
        col = mezclar(nn, tono[0], col, brillo(nn, lin(tono[1]), nn.math("DIVIDE", gris.outputs[0], float(media.mean()))))
        media = (1 - tono[0]) * media + tono[0] * np.array(lin(tono[1]))
    atada(nn, bsdf, col, a, media, cuanto)
    nn.l.new(rojo(nn, ambientcg(nn, cual, "Opacity", uv)), bsdf.inputs["Alpha"])
    nn.l.new(nn.math("ADD", 0.25, nn.math("MULTIPLY", rojo(nn, ambientcg(nn, cual, "Roughness", uv)), 0.7)), bsdf.inputs["Roughness"])
    nor = normales(nn, ambientcg(nn, cual, "NormalGL", uv), 0.8)
    if arriba:
        hacia_arriba(nn, bsdf, nor)
    else:
        nn.l.new(nor, bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    translucida(m, nn, bsdf)
    recortada(m)
    return m, donde.componentes(op), op.shape[1] / op.shape[0]


def plantillas_bermuda(a):
    """Las 21 matas de `grass_bermuda_01` (de 5 a 15 cm), con su color llevado al tono de la tierra, y cuánto pesa
    cada una: las secas y las aplastadas, menos. El glTF trae el color sobre fondo negro y sin canal alfa (Poly
    Haven da el alfa aparte): el alfa sale del mismo color."""
    salida, pesos, material = [], [], None
    for nombre, o in sorted(modelo(MATAS).items()):
        me = o.data
        me.calc_loop_triangles()
        capa = me.uv_layers.active.data
        Mw = o.matrix_world.copy()
        V = np.array([list(Mw @ v.co) for v in me.vertices], float)
        V[:, 0] -= Mw.translation.x
        V[:, 1] -= Mw.translation.y
        tri = np.array([list(x.vertices) for x in me.loop_triangles], np.int32)
        uv = np.array([[list(capa[k].uv) for k in x.loops] for x in me.loop_triangles], np.float32)
        salida.append((V * 125.0, tri, uv.reshape(-1, 2)))
        pesos.append(0.35 if ("dead" in nombre or "flattened" in nombre) else 1.0)
        material = material or (me.materials[0] if len(me.materials) else None)
    nt = material.node_tree
    bsdf = next(x for x in nt.nodes if x.bl_idname == "ShaderNodeBsdfPrincipled")
    img = next(x for x in nt.nodes if x.bl_idname == "ShaderNodeTexImage" and x.image and "diff" in x.image.name)
    nn = N(nt)
    sc = nn.nuevo("ShaderNodeSeparateColor")
    nn.l.new(img.outputs["Color"], sc.inputs[0])
    mx = nn.math("MAXIMUM", nn.math("MAXIMUM", sc.outputs["Red"], sc.outputs["Green"]), sc.outputs["Blue"])
    nn.l.new(suave(nn, mx, 0.012, 0.04), bsdf.inputs["Alpha"])
    atada(nn, bsdf, brillo(nn, img.outputs["Color"], 1.3), a, 1.3 * media_pintada(img.image), 0.45)   # como el pasto al sol
    hacia_arriba(nn, bsdf)
    recortada(material)
    return salida, pesos, material


def esparcir(nombre, plantillas, puntos):
    """Una copia en cada punto: un objeto de puntos con los atributos `giro`, `tam` y `cual`, y los nodos de
    geometría que ponen ahí la plantilla `cual`. Las plantillas van en una colección fuera de la escena."""
    if not len(puntos["pos"]):
        return None
    col = bpy.data.collections.new("plantillas-" + nombre)
    for i, p in enumerate(plantillas):
        p.name = f"{nombre}-{i:03d}"                  # los nodos las ordenan por nombre
        for c in list(p.users_collection):
            c.objects.unlink(p)
        col.objects.link(p)
    m = bpy.data.meshes.new(nombre)
    m.vertices.add(len(puntos["pos"]))
    m.vertices.foreach_set("co", puntos["pos"].ravel())
    for k, tipo, prop in (("giro", "FLOAT_VECTOR", "vector"), ("tam", "FLOAT", "value"), ("cual", "INT", "value")):
        m.attributes.new(k, tipo, "POINT").data.foreach_set(prop, np.ascontiguousarray(puntos[k]).ravel())
    m.update()
    ob = objeto(nombre, m)
    ng = bpy.data.node_groups.new("esparce-" + nombre, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    ent, sal = ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")
    info = ng.nodes.new("GeometryNodeCollectionInfo")
    info.inputs["Collection"].default_value = col
    info.inputs["Separate Children"].default_value = True
    info.inputs["Reset Children"].default_value = True
    inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True

    def atributo(clave, tipo):
        x = ng.nodes.new("GeometryNodeInputNamedAttribute")
        x.data_type = tipo
        x.inputs["Name"].default_value = clave
        return next((s for s in x.outputs if s.name == "Attribute" and s.enabled), x.outputs[0])

    k = ng.links
    k.new(ent.outputs[0], inst.inputs["Points"])
    k.new(info.outputs[0], inst.inputs["Instance"])
    k.new(atributo("cual", "INT"), inst.inputs["Instance Index"])
    k.new(atributo("giro", "FLOAT_VECTOR"), inst.inputs["Rotation"])   # un vector entra como ángulos de Euler
    k.new(atributo("tam", "FLOAT"), inst.inputs["Scale"])
    k.new(inst.outputs[0], sal.inputs[0])
    ob.modifiers.new("esparce", "NODES").node_group = ng
    print(f"{nombre}: {len(puntos['pos'])} copias de {len(plantillas)} plantillas", flush=True)
    return ob


def matas(a, lugar):
    """El pasto del lugar: las matas de `grass_bermuda_01` y las de briznas de foto, donde dice nudos/pasto.py."""
    pl, pesos, material = plantillas_bermuda(a)
    n0 = len(pl)
    objetos = [objeto("mata", malla("mata", V, F, uv), [material]) for V, F, uv in pl]
    medidas = [donde.medidas(V) for V, _, _ in pl]
    for k, (cual, n, peso, _) in enumerate(donde.ATLAS):
        m, cajas, prop = material_atlas("atlas-" + cual, cual, a)
        for V, F, uv in donde.plantillas_mata(k, cajas, prop):
            objetos.append(objeto("mata", malla("mata", V, F, uv), [m]))
            medidas.append(donde.medidas(V))
            pesos.append(peso * n0 / n * 0.5)
    esparcir("pasto", objetos, donde.pasto(lugar["clave"], lugar["hierba"], lugar["tierra"].get("cerca", 700.0), S.excluir, pesos, medidas))


def hojas(a, lugar):
    """Las hojas secas del lugar, de foto (`LeafSet013`, secada), donde dice nudos/pasto.py."""
    m, cajas, prop = material_atlas("atlas-hoja", donde.ATLAS_HOJA, a, tono=(0.8, (104, 78, 52)), cuanto=0.15, arriba=False)
    objetos = [objeto("hoja", malla("hoja", V, F, uv), [m]) for V, F, uv in donde.plantillas_hoja(cajas, prop)]
    arboles = [(o["en"][0], o["en"][1], o["r"]) for o in lugar["objetos"] if o["tipo"] == "arbol"]
    esparcir("hojas", objetos, donde.hojas(lugar["clave"], lugar["tierra"].get("cerca", 700.0), arboles, S.excluir, len(objetos)))


# --------------------------------------------------------------------------
# Los árboles
# --------------------------------------------------------------------------
def tiras(T, nombre):
    """Las tiras de corteza que se despegan y cuelgan del tronco (lejos de la franja del nudo) y las que
    ya cayeron, enroscadas, al pie."""
    r = np.random.default_rng(T.sem + 100)
    V, F = [], []

    def cinta(P, lado, nor, ancho, curva, adentro_arriba=False):
        nt, ns = len(P), 5
        s = np.linspace(-1, 1, ns)
        base = len(V)
        for i in range(nt):
            for k in range(ns):
                V.append(P[i] + lado[i] * s[k] * ancho[i] / 2 + nor[i] * curva * s[k] ** 2 * ancho[i] / 2)
        for i in range(nt - 1):
            for k in range(ns - 1):
                a = base + i * ns + k
                F.append((a, a + 1, a + ns + 1, a + ns) if adentro_arriba else (a, a + ns, a + ns + 1, a + 1))

    hechas, quiere = 0, int(r.integers(7, 13))
    for _ in range(120):
        if hechas >= quiere:
            break
        phi, arriba = r.uniform(0, 2 * math.pi), r.uniform(40, 460)
        L, w = r.uniform(18, 90), r.uniform(2.0, 5.5)
        abajo = arriba - L
        if abajo < 4 or (T.zn > 0 and not (abajo > T.zn + T.franja + 10 or arriba < T.zn - T.franja - 30)):
            continue
        nt = 16
        t = np.linspace(0, 1, nt)
        z = arriba - L * t
        ph = phi + r.uniform(-0.12, 0.12) * t
        R = np.array([float(np.atleast_1d(T.radio(np.array([ph[i]]), z[i]))[0]) for i in range(nt)])
        R = R + 0.12 + r.uniform(1.0, 6.0) * t ** 1.8
        ex, ey = T.eje(z)
        P = np.column_stack([ex + R * np.cos(ph), ey + R * np.sin(ph), z])
        nor = np.column_stack([np.cos(ph), np.sin(ph), np.zeros(nt)])
        lado = np.column_stack([-np.sin(ph), np.cos(ph), np.zeros(nt)])
        cinta(P, lado, nor, w * (0.55 + 0.45 * np.sin(np.pi * np.clip(t, 0.08, 1.0)) ** 0.6)
              * (0.8 + 0.2 * np.sin(t * r.uniform(5, 11) + r.uniform(0, 6))), r.uniform(-0.3, 1.2))
        hechas += 1
    for _ in range(int(r.integers(4, 8))):
        a, d = r.uniform(0, 2 * math.pi), T.r0 * 1.6 + r.uniform(3, 60)
        L, w, az = r.uniform(10, 36), r.uniform(2.0, 4.5), r.uniform(0, 2 * math.pi)
        nt = 12
        t = np.linspace(-0.5, 0.5, nt)
        c = np.array([T.cx + d * math.cos(a), T.cy + d * math.sin(a)])
        P = np.column_stack([c[0] + t * L * math.cos(az), c[1] + t * L * math.sin(az),
                             0.35 + 0.8 * (2 * t) ** 2 * r.uniform(0, 1)])
        cinta(P, np.tile([-math.sin(az), math.cos(az), 0.0], (nt, 1)), np.tile([0.0, 0.0, 1.0], (nt, 1)),
              w * (0.6 + 0.4 * np.cos(np.pi * t)), r.uniform(1.2, 2.2), adentro_arriba=True)
    if F:
        objeto(f"{nombre}-tiras", malla(f"{nombre}-tiras", np.array(V), np.array(F)), [mat("tira", lambda: material_tira("tira"))])


def arbol(o, a):
    """Un eucalipto: el tronco (Tronco) con la corteza fotografiada, sus tiras de corteza y tres ramas
    desde 5 m, que salen del cuadro."""
    T = Tronco(o)
    r0 = T.r0
    r = np.random.default_rng(T.sem + 1)
    zs = np.concatenate([np.arange(-6, 60, 2.0), np.arange(60, 160, 5.0), np.arange(160, 340, 1.5),
                         np.arange(340, 700, 8.0), np.arange(700, T.alto + 1, 20.0)])
    lados = 160
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    V = []
    for z in zs:
        ex, ey = T.eje(z)
        R = T.radio(th, z)
        V.append(np.column_stack([ex + R * np.cos(th), ey + R * np.sin(th), np.full(lados, z)]))
    F = rejilla(len(zs), lados)
    uv = uv_vuelta(F, lados, np.tile(th / (2 * math.pi), len(zs)), np.repeat(zs / (2 * math.pi * r0), lados))
    corteza = mat("corteza", lambda: material_corteza("corteza"))
    ob = objeto(o["nombre"], malla(o["nombre"], np.vstack(V), F, uv), [corteza])
    tiras(T, o["nombre"])
    for k in range(3):
        z0 = r.uniform(620, 820)
        bx, by = T.eje(z0)
        az, ang, L = r.uniform(0, 2 * math.pi), math.radians(r.uniform(30, 48)), r.uniform(380, 560)
        n = 30
        t = np.linspace(0, 1, n)
        d = np.array([math.cos(az) * math.sin(ang), math.sin(az) * math.sin(ang), math.cos(ang)])
        P = np.array([float(bx), float(by), z0]) + t[:, None] * L * d
        P[:, 2] += 40 * t ** 2
        rad = r0 * 0.42 * (1 - 0.8 * t)
        lados_r = 24
        aa = np.linspace(0, 2 * math.pi, lados_r, endpoint=False)
        u1 = np.cross(d, [0, 0, 1])
        u1 /= np.linalg.norm(u1)
        u2 = np.cross(d, u1)
        VV = np.array([P[i] + rad[i] * (math.cos(q) * u1 + math.sin(q) * u2) for i in range(n) for q in aa])
        Fr = rejilla(n, lados_r)
        UVr = uv_vuelta(Fr, lados_r, np.tile(aa / (2 * math.pi), n), np.repeat(t * L / (2 * math.pi * r0 * 0.42), lados_r))
        objeto(f"{o['nombre']}-rama-{k}", malla(f"rama-{k}", VV, Fr, UVr), [corteza])
    S.excluir.append((T.cx, T.cy, r0 * 1.9))
    return ob


# --------------------------------------------------------------------------
# Los demás objetos
# --------------------------------------------------------------------------
def cilindro(nombre, a, b, r, materiales, lados=48, irregular=0.02, semilla=0, tapas=True):
    """Un palo recto de a a b, apenas irregular, con su eje en z local (el objeto lleva su matriz)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = float(np.linalg.norm(b - a))
    n = max(2, int(L / 4.0) + 1)
    t = np.linspace(0, 1, n)
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    rr = r * (1 + irregular * ruido(np.cos(th)[None, :] * 3 + np.sin(th)[None, :] * 2, t[:, None] * L * 0.3, semilla))
    V = [(rr[i, k] * math.cos(th[k]), rr[i, k] * math.sin(th[k]), t[i] * L) for i in range(n) for k in range(lados)]
    F = list(rejilla(n, lados))
    if tapas:
        for extremo, z in ((0, 0.0), (n - 1, L)):
            c0 = len(V)
            V.extend((0.02 * math.cos(q), 0.02 * math.sin(q), z) for q in th)
            for k in range(lados):
                p, q = extremo * lados + k, extremo * lados + (k + 1) % lados
                F.append((p, q, c0 + (k + 1) % lados, c0 + k) if extremo else (q, p, c0 + k, c0 + (k + 1) % lados))
    ob = objeto(nombre, malla(nombre, np.array(V), np.array(F)), materiales)
    rot = Vector((0, 0, 1)).rotation_difference(Vector((b - a) / L)).to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation(Vector(a)) @ rot
    return ob


def palo(o, a):
    """Un palo pelado, con el rollizo gris de los palos del video (aspecto.material_rollizo)."""
    m = mat("rollizo", lambda: asp.material_rollizo("rollizo-utileria", e.lineal(a.get("palo", (146, 140, 130))), 2, [0.0, 0.0, 0.0]))
    return cilindro(o["nombre"], o["a"], o["b"], o["r"], [m], semilla=sum(map(ord, o["nombre"])) % 1000)


def poste(o, a):
    """Un poste clavado, con corteza a medias y la tierra removida al pie."""
    x, y = o["en"]
    ob = cilindro(o["nombre"], (x, y, -3.0), (x, y, o["alto"]), o["r"],
                  [mat("poste", lambda: material_madera_viva("poste", (196, 168, 126), (130, 100, 70), corteza=0.55))],
                  irregular=0.05, semilla=7)
    V, F, uv = torno([(o["r"] + 0.3, 0.9), (o["r"] + 2.5, 0.6), (o["r"] + 6.0, 0.15), (o["r"] + 9.0, -0.2)], 48, (x, y, 0))
    objeto(o["nombre"] + "-pie", malla(o["nombre"] + "-pie", V, F), [mat("suelo-removido", lambda: material_suelo_removido("suelo-removido"))])
    S.excluir.append((x, y, o["r"] + 3.0))
    return ob


def tabla(o, a):
    """Una tabla aserrada: una caja con el largo en z local (la veta), acostada a lo largo de x."""
    cx, cy, cz = o["centro"]
    L, b, g = o["largo"], o["ancho"] / 2, o["grueso"] / 2
    V = [(x, y, z) for z in (0.0, L) for y in (-b, b) for x in (-g, g)]
    F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    ob = objeto(o["nombre"], malla(o["nombre"], V, F, suave_=False),
                [mat("aserrada", lambda: material_tabla("aserrada"))])
    ob.matrix_world = Matrix.Translation(Vector((cx - L / 2, cy, cz))) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    bis = ob.modifiers.new("bisel", "BEVEL")
    bis.width = 0.3
    bis.segments = 3
    return ob


def olla(o, a):
    """Una olla de peltre: el modelo `pot_enamel_01` (cuerpo de 18 cm, con tapa), a la escala de su
    radio y girada al azar o, si lo dice, su `giro`. El azar se gasta igual: si no, cambiaría el de lo que
    viene después."""
    x, y, z = o["en"]
    esc = o["r"] / OLLA_R * 125.0
    azar = S.rng.uniform(0, 2 * math.pi)
    giro = Matrix.Rotation(o.get("giro", azar), 4, "Z")
    ob = None
    for src in modelo(OLLA).values():
        ob = src.copy()
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix.Translation(Vector((x, y, z))) @ giro @ Matrix.Scale(esc, 4) @ src.matrix_world
    return ob


def taza(o, a):
    x, y, z = o["en"]
    r = o["r"]
    h = 2.1 * r
    perfil = [(0.01, 0.35), (r - 0.3, 0.35), (r - 0.28, h), (r - 0.1, h + 0.18), (r, h), (r, 0.3), (r - 0.25, 0.0), (0.01, 0.0)]
    V, F, uv = torno(perfil, 48, (x, y, z))
    mt = mat("peltre", lambda: material_peltre("peltre"))
    ob = objeto(o["nombre"], malla(o["nombre"], V, F, uv), [mt])
    ob["alto_borde"] = z + h - 0.7
    Vt, Ft = toro(2.6, 0.45, 24, 10)
    asa = objeto(o["nombre"] + "-asa", malla("asa", Vt, Ft), [mt])
    asa.location = (x + r + 1.6, y, z + h * 0.55)
    asa.rotation_euler = (math.pi / 2, 0.0, 0.0)
    asa["alto_borde"] = -1e9
    return ob


def malla_tela(nombre, V, caras, uv, pliegues=()):
    """Una tela de caras de 3 o 4 vértices, con su uv por vértice y las aristas `pliegues` marcadas
    para que el suavizado no las redondee."""
    V = np.asarray(V, np.float32)
    plano = np.array([i for f in caras for i in f], np.int32)
    inicio = np.cumsum([0] + [len(f) for f in caras[:-1]]).astype(np.int32)
    m = bpy.data.meshes.new(nombre)
    m.vertices.add(len(V))
    m.vertices.foreach_set("co", V.ravel())
    m.loops.add(len(plano))
    m.loops.foreach_set("vertex_index", plano)
    m.polygons.add(len(caras))
    m.polygons.foreach_set("loop_start", inicio)
    m.update(calc_edges=True)
    m.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32)[plano].ravel())
    m.polygons.foreach_set("use_smooth", np.ones(len(caras), dtype=bool))
    if pliegues:
        indice = {tuple(sorted(ed.vertices)): ed.index for ed in m.edges}
        valores = np.zeros(len(m.edges), np.float32)
        for p in pliegues:
            valores[indice[tuple(sorted(p))]] = 1.0
        capa = m.attributes.get("crease_edge") or m.attributes.new("crease_edge", "FLOAT", "EDGE")
        capa.data.foreach_set("value", valores)
    return m


def lona(o, a):
    """Una lona quieta (la forma de numpy; si se mueve, la tela del motor): suavizada con Catmull-Clark
    sin redondear las esquinas, con la cumbrera como pliegue (si el suavizado la baja, la cuerda se ve a
    través de la tela) y de una sola cara, para que la luz pase."""
    z = np.load(o["malla"])
    caras, cumbrera = cumbrera_como_arista(z["caras"], z["uv"])
    ob = objeto(o["nombre"], malla_tela(o["nombre"], z["vertices"], caras, z["uv"], cumbrera),
                [material_lona("lona-" + o["nombre"], o["color"], o.get("lado", 375.0), o.get("ojal_borde", 3.5))])
    s = ob.modifiers.new("suave", "SUBSURF")
    s.levels = s.render_levels = 2
    s.boundary_smooth = "PRESERVE_CORNERS"
    s.use_creases = True
    return ob


def matriz_ojal(pos, nor):
    rot = Vector((0, 0, 1)).rotation_difference(Vector(nor)).to_matrix().to_4x4()
    return Matrix.Translation(Vector(pos)) @ rot


def ojal(o, a):
    """Un ojal de latón de 16 mm por dentro y 26 por fuera: el cañón y una arandela de cada lado."""
    perfil = [(1.0, -0.2), (1.0, 0.2), (1.08, 0.3), (1.5, 0.28), (1.65, 0.18), (1.66, 0.07),
              (1.66, -0.07), (1.65, -0.18), (1.5, -0.28), (1.08, -0.3), (1.0, -0.2)]
    V, F, uv = torno(perfil, 56)
    ob = objeto(o["nombre"], malla(o["nombre"], V, F, uv), [mat("laton", lambda: material_laton("laton"))])
    ob.matrix_world = matriz_ojal(o["pos"], o["nor"])
    return ob


def copias(o, a):
    """Las copias quietas del nudo apretado de una ficha: la misma malla, cada una con su matriz."""
    mats = asp.materiales(a, o["estilo"], "real-ambar", "-" + o["nombre"])
    base = asp.poner_cuerda(o["nombre"] + "-0", o["malla"], mats, True)
    for k, M_ in enumerate(o["matrices"]):
        ob = base
        if k:
            ob = base.copy()
            bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix(M_)
    return base


CONSTRUYE = {"arbol": arbol, "palo": palo, "poste": poste, "tabla": tabla, "olla": olla, "taza": taza,
             "lona": lona, "ojal": ojal, "copias": copias}


# --------------------------------------------------------------------------
# Un lugar
# --------------------------------------------------------------------------
def armar(escena, a: dict, lugar: dict, carpeta: str) -> None:
    """Arma el lugar en la escena (vacía) con el aspecto «campamento» `a` (`lugar["aspecto"]` lleva el
    giro del sol del lugar): el mundo, la tierra calibrada, los objetos, las cuerdas de utilería, las
    matas y las hojas. `carpeta`: donde se escribe, un momento, el cuadro de la calibración."""
    global S
    S = Estado(lugar["recursos"])
    for grupo in (bpy.data.node_groups, bpy.data.collections):
        for x in list(grupo):
            grupo.remove(x)
    t0 = time.time()
    asp.mundo_campamento({"az": 0.0}, a, a["hdri"])
    tierra(escena, a, lugar["sol"], carpeta)
    for o in lugar["objetos"]:
        antes = set(bpy.data.objects)
        CONSTRUYE[o["tipo"]](o, a)
        S.objetos[o["nombre"]] = [(ob, ob.matrix_world.copy()) for ob in bpy.data.objects if ob not in antes]
    mats = {}
    for c in lugar["cuerdas"]:
        if c["estilo"] not in mats:
            mats[c["estilo"]] = asp.materiales(a, c["estilo"], "real-ambar", "-" + c["estilo"])
        asp.poner_cuerda(c["nombre"], c["malla"], mats[c["estilo"]], True)
    # Las patas paradas también apartan el pasto.
    for o in lugar["objetos"]:
        if o["tipo"] == "palo" and abs(o["a"][2]) < 1 and abs(o["a"][0] - o["b"][0]) < 1e-6 and abs(o["a"][1] - o["b"][1]) < 1e-6:
            S.excluir.append((o["a"][0], o["a"][1], o["r"] + 1.0))
    matas(a, lugar)
    hojas(a, lugar)
    print(f"tierra y utilería de {lugar['clave']} en {time.time() - t0:.1f} s", flush=True)


def cuadros(escena, a: dict, lugar: dict) -> None:
    """Los cuadros de la aplicación de un nudo sobre el lugar ya armado (`armar`), con lo que mueve el
    motor (T21e): la cuerda, la cumbrera quieta que la sigue hasta el árbol B, la lona con sus ojales y
    las cuerdas de sus esquinas. La lona se arma una vez y en cada cuadro cambian sus vértices. Los cuadros pueden venir
    en tandas que todavía se preparan (`seguidos.Trabajos`)."""
    c = lugar["cuadros"]
    tela, ojales = None, []
    if c["toldo"]:
        d = c["toldo"]
        z = np.load(d["malla"])
        caras, cumbrera = cumbrera_como_arista(z["caras"], z["uv"])
        tela = objeto("toldo", malla_tela("toldo", z["vertices"], caras, z["uv"], cumbrera),
                      [material_lona("lona-toldo", d["color"], d.get("lado", 375.0), d.get("ojal_borde", 3.5))])
        s = tela.modifiers.new("suave", "SUBSURF")
        s.levels = s.render_levels = 2
        s.boundary_smooth = "PRESERVE_CORNERS"
        s.use_creases = True
    mats, cuerdas, juntas = {}, {}, []
    trabajos = seg.Trabajos(c["trabajos"])

    def ver(ob, si):
        # Cambiarlo, aunque quede igual, vuelve a armar la escena entera.
        if ob.hide_render == si:
            ob.hide_render = not si

    def poner(t):
        # Lo que mueve el motor (la mesa en la cámara rápida): cada objeto, desde su lugar.
        for nombre, M in (t.get("movimientos") or {}).items():
            for ob, base in S.objetos.get(nombre, []):
                ob.matrix_world = Matrix(M) @ base
        for j, J in enumerate(t.get("juntas") or []):
            if j == len(juntas):
                juntas.append(None)
            if J is None:
                if juntas[j] is not None:
                    ver(juntas[j], False)
                continue
            if "real" not in mats:
                mats["real"] = asp.materiales(a, "real", "real-ambar", "-real")
            juntas[j] = seg.poner_cuerda(f"junta-{j}", J["malla"], mats["real"], juntas[j])
            ver(juntas[j], True)
            juntas[j].matrix_world = Matrix(J["matriz"])
        if tela is not None:
            tela.data.vertices.foreach_set("co", np.load(t["toldo"]).astype(np.float32).ravel())
            tela.data.update()
            for i, o in enumerate(t["ojales"]):
                if i == len(ojales):
                    ojales.append(ojal({"nombre": f"ojal-{i}", **o}, a))
                ojales[i].matrix_world = matriz_ojal(o["pos"], o["nor"])
        vistas = set()
        for cu in t["cuerdas"]:
            clave = cu["nombre"].rsplit("-", 1)[0] if cu["nombre"][-5:].isdigit() else cu["nombre"]
            if cu["estilo"] not in mats:
                mats[cu["estilo"]] = asp.materiales(a, cu["estilo"], "real-ambar", "-" + cu["estilo"])
            cuerdas[clave] = seg.poner_cuerda(clave, cu["malla"], mats[cu["estilo"]], cuerdas.get(clave))
            vistas.add(clave)
        for clave, ob in cuerdas.items():
            ver(ob, clave in vistas)
        camara(escena, t["camara"], a)

    seg.dibujar(escena, trabajos, poner, lambda n: f"cuadro {trabajos[n]['k']}")


def camara(escena, c, a):
    cam = bpy.data.objects.get("camara")
    if cam is None:
        cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
        escena.collection.objects.link(cam)
    d = cam.data
    d.sensor_fit = "VERTICAL"
    d.angle_y = math.radians(c["fov"])
    d.clip_start, d.clip_end = 1.0, 150000.0
    pos, mira = Vector(c["pos"]), Vector(c["mira"])
    cam.location = pos
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (mira - pos).to_track_quat("-Z", "Y")
    d.dof.use_dof = True
    d.dof.focus_distance = (mira - pos).length
    d.dof.aperture_fstop = float(a.get("fstop", 11.0)) * asp.MM_POR_D / 1000.0
    d.dof.aperture_blades = 0
    escena.camera = cam


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--lote", required=True)
    lote = json.loads(open(ap.parse_args(argv).lote, encoding="utf-8").read())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Las texturas de cerca (el tejido, la corteza) vistas de lado: sin el filtrado anisótropo, borrosas.
    bpy.context.preferences.system.anisotropic_filter = "FILTER_16"
    escena = bpy.context.scene
    escena.render.fps = asp.FPS
    escena.frame_set(asp.CUADRO)
    asp.motor(escena, lote["motor"], lote["ajustes"])
    escena.render.resolution_x, escena.render.resolution_y = lote["ancho"], lote["alto"]
    escena.render.resolution_percentage = 100
    escena.render.image_settings.file_format = "PNG"
    escena.render.image_settings.color_mode = "RGB"
    escena.render.film_transparent = False
    for L in lote["lugares"]:
        e.vaciar()
        a = L["aspecto"]
        # «En la práctica» va a la sombra y la mesa, al sol: cada una con su exposición (Gabriel, 30 nov). La
        # calibración de la tierra la apaga y la devuelve.
        asp.vista(escena, {**a, "exposicion": a.get("exposicion_practica", a["exposicion"])})
        armar(escena, a, L, lote["salida"])
        if L.get("cuadros"):
            cuadros(escena, a, L)
        for t in L["tomas"]:
            camara(escena, t["camara"], a)
            escena.render.filepath = os.path.join(lote["salida"], t["nombre"] + ".png")
            t1 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"listo: {t['nombre']} en {time.time() - t1:.1f} s", flush=True)


if __name__ == "__main__":
    main()
