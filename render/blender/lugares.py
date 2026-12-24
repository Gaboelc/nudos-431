"""Los objetos nuevos de los lugares de T19 en Blender 5.2 (nudos/lugares.py): el farol, el mosquetón, el balde, su asa,
el saco, los modelos que visten el lugar (el termo, el bidón, la tabla de picar, la linterna), la tienda canadiense,
las estacas y las anillas de los vientos, la leña (la rama, los troncos, el atado, la pila y su lona), el asta (el
cáncamo, la roldana, la cornamusa, los destorcedores y la bandera), los árboles (los ganchos, la ropa, sus prensas y la
copa), el fogón (la cadena, la olla colgada y su tapa, la leña quemada, el fuego con su luz, la piedra y el agua del
balde), el almacén (su toldo chico) y el arroyo (el cauce cortado en la tierra, con su lecho, y el agua que corre). El
lugar lo arma render/blender/utileria.py, que
aquí se importa como módulo: se le agregan estos tipos a `CONSTRUYE` y se usa su `main`, que dibuja las tomas de la
página de prueba (`python -m nudos prueba-lugares`):

    blender --background --factory-startup --python render/blender/lugares.py -- --lote <lote.json>

Va aparte porque render/blender/utileria.py está en la huella de «En la práctica» de los pilotos (nudos/lugares.py
dice por qué). Por lo mismo, lo que un lugar nuevo necesita en nudos/escenas.py y nudos/pasto.py (sus cámaras, su suelo
fino, lo que tapa la tienda) viene en el lote y se pone en esas tablas antes de armarlo (`escenas_del_lote`). Todo va en
d (1 d = 8 mm), con la tierra en z = 0.

El farol, el termo, el bidón, la tabla de picar y la linterna son modelos de Poly Haven, a su tamaño, con sus
materiales; la tela del saco es la foto de la manta `hessian_230`. Todos son CC0 y están en config/recursos.yaml
(Gabriel, 3 y 4 dic). La corteza de la leña es la foto de `bark_brown_02` y las piedras de su lona, el modelo
`rock_moss_set_01` (CC0; Gabriel, 4 dic); la rama lleva la corteza de las ramas del eucalipto y lo partido, el pino de
la tabla.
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
from nudos import lugares as NL  # noqa: E402  (el cauce del arroyo)
from nudos.utileria import _base, _tubo  # noqa: E402

HESSIAN = "texturas/hessian_230/hessian_230_{}_2k.jpg"
HESSIAN_LADO = 33.6           # d: lo que mide un cuadro de la foto de la manta (27 cm)
TEJIDO_LADO = 37.5            # d: lo que mide un cuadro de la foto del tejido de la lona, `book_pattern` (30 cm)
PISO = (92, 84, 60)           # el piso cosido de la tienda, de lona engomada más oscura
CINTA = (96, 88, 64)          # las cintas de las anillas
DOBLEZ = 45.0                 # d: lo que va, más o menos, de un doblez de guardada al otro (36 cm)
DOBLEZ_LONA = (0.5, 2.4, 0.35)      # los de la lona: lo alto del canto (d), lo ancho de cada lado (d) y lo que queda donde
#   más se borran (de 0 a 1)
DOBLEZ_BANDERA = (0.5, 2.4, 0.0)    # los de la bandera, que el viento estira: se borran del todo a pedazos. Con la luz del
#   asta se notan menos de la mitad que los de la tienda (medido el 23 dic)
CORDON = (196, 186, 156)      # las amarras de las hojas de la puerta
PARTIDA = (196, 160, 112)     # la madera recién partida de la leña, más clara y cálida que la tabla
CORTEZA_LENA = "texturas/bark_brown_02/bark_brown_02_{}_4k.jpg"
CORTEZA_LENA_LADO = 125.0     # d: lo que mide un cuadro de la foto de la corteza de la leña (1 m)
SUBE_LENA = (0.0, 0.53)       # qué parte de la foto va en cada uno de sus dos lugares
PALITO_FINO = 4.0             # la corteza de los palitos del atado, cuatro veces más fina que la de los troncos
# La madera recién cortada de las testas: la tardía (los anillos), el duramen del medio, la albura, el cámbium junto a
# la corteza y las manchas de lo que se oxidó o se ensució.
TESTA = ((82, 54, 32), (104, 70, 42), (132, 96, 60), (70, 48, 30), (98, 80, 60))
TESTA_GRIS = (124, 112, 98)   # la testa de la leña suelta, gris de sol
PIEDRAS = "modelos/rock_moss_set_01/rock_moss_set_01_2k.gltf"
HUNDE = 0.6                   # d: lo que cada piedra hunde la lona
RAMA_RECTA = 230.0            # d: de la corteza del árbol hasta aquí la rama va recta (por ahí pasan las cuerdas)
RAMA_PUNTA_SUBE = 22.0        # d: lo que sube la punta de la rama, después de lo recto
RAMITAS = ((250.0, 70.0, 40.0, 0.3), (285.0, 55.0, -55.0, 0.6), (312.0, 45.0, 20.0, 0.9))   # dónde, largo, giro, fase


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


def material_espuma(nombre, rgb, relieve=True):
    """La espuma de la colchoneta, mate, con la uv en d: su color un poco disparejo y los poros. Con `relieve`, los cuadritos de
    1 cm que lleva por fuera; sin él, la espuma cortada de las bocas del rollo, un poco más clara."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    mancha = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), 1 / 12.0, 4.0, 0.55)
    poros = U.ruido_n(nn, U.vector(nn, X, Y, 5.0), 3.0, 3.0, 0.6)
    claro = 0.9 if relieve else 1.05
    col = U.brillo(nn, U.lin(rgb), nn.math("ADD", claro, nn.math("MULTIPLY", mancha, 0.2)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    bsdf.inputs["Roughness"].default_value = 0.85
    alto = nn.math("MULTIPLY", poros, 0.04)
    if relieve:
        a, b = (nn.math("SINE", nn.math("MULTIPLY", c, math.pi / 1.25)) for c in (X, Y))
        cuadro = nn.math("POWER", nn.math("ABSOLUTE", nn.math("MULTIPLY", a, b)), 0.5)
        alto = nn.math("ADD", alto, nn.math("MULTIPLY", cuadro, 0.14))
    U.relieve(nn, bsdf, alto, 1.0, 1.0)
    return m


def cada_doblez(uv) -> tuple:
    """Cada cuánto va doblada una tela a lo ancho y a lo alto (d): los pedazos iguales más cerca de DOBLEZ."""
    lado = np.ptp(np.asarray(uv, float), axis=0)
    return tuple(float(x) for x in lado / np.maximum(np.round(lado / DOBLEZ), 1.0))


def dobleces(nn, X, Y, cada, forma):
    """Lo alto (d) de los dobleces de una tela que estuvo guardada, para su relieve (Gabriel, 23 dic: «Solo dibujadas»): un
    canto fino cada `cada` d, a lo ancho y a lo alto, no del todo derecho. Uno sale hacia un lado y el siguiente hacia el
    otro, y los de lo alto cambian de lado al cruzar los de lo ancho, como queda una tela doblada. Se borran a pedazos,
    cada uno por su cuenta: parejos, se verían como azulejos. `forma`: DOBLEZ_LONA o DOBLEZ_BANDERA."""
    alto, ancho, queda = forma
    total = None
    for i, (c, otra) in enumerate(((X, Y), (Y, X))):
        tuerce = U.ruido_n(nn, U.vector(nn, otra, c, 7.0 + i), 0.02, 2.0, 0.5)
        k = nn.math("DIVIDE", nn.math("ADD", c, nn.math("MULTIPLY", nn.math("SUBTRACT", tuerce, 0.5), 3.0)), cada[i])
        s = nn.math("MULTIPLY", nn.math("SUBTRACT", k, nn.math("ROUND", k)), cada[i])
        canto = nn.math("EXPONENT", nn.math("DIVIDE", nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", s, s), 0.02)), -ancho))
        lado = nn.math("COSINE", nn.math("MULTIPLY", k, math.pi))
        if i:
            cruza = nn.math("SINE", nn.math("MULTIPLY", otra, math.pi / cada[0]))
            lado = nn.math("MULTIPLY", lado, nn.math("MAXIMUM", nn.math("MINIMUM", nn.math("MULTIPLY", cruza, 2.0), 1.0), -1.0))
        gasta = U.suave(nn, U.ruido_n(nn, U.vector(nn, X, Y, 40.0 * (i + 1)), 0.03, 2.0, 0.5), 0.38, 0.62)
        fuerza = nn.math("ADD", queda, nn.math("MULTIPLY", gasta, 1.0 - queda))
        h = nn.math("MULTIPLY", nn.math("MULTIPLY", canto, lado), nn.math("MULTIPLY", fuerza, alto))
        total = h if total is None else nn.math("ADD", total, h)
    return total


def material_tienda(nombre, rgb, trasluz=0.2, cada=None):
    """La lona de la tienda, con la uv en d: el tejido fotografiado (`book_pattern`, como la lona del toldo), su color con
    manchas grandes y sus hilos, y la luz que pasa por la tela a contraluz (`trasluz`, de lo que se ve). Con `cada`
    (`cada_doblez`), también sus dobleces de guardada."""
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
    hondo = nn.math("ADD", nn.math("MULTIPLY", blando, 0.9), nn.math("MULTIPLY", U.rojo(nn, alto), 0.05))
    if cada:
        hondo = nn.math("ADD", hondo, dobleces(nn, X, Y, cada, DOBLEZ_LONA))
    bump = U.relieve(nn, bsdf, hondo, 1.0, 1.0, U.normales(nn, nor, 1.6))
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    nn.l.new(U.brillo(nn, col, 1.25), tr.inputs["Color"])
    nn.l.new(bump.outputs["Normal"], tr.inputs["Normal"])
    mez = nn.nuevo("ShaderNodeMixShader")
    mez.inputs[0].default_value = trasluz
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


def _azar(nn, por_pedazo=False):
    """El azar de cada objeto o, en la pila suelta, el de cada pedazo (su atributo `azar`)."""
    return U.atributo(nn, "azar") if por_pedazo else nn.nuevo("ShaderNodeObjectInfo").outputs["Random"]


def _corteza_lena(nn, bsdf, diff, nor, rugos, por_pedazo=False):
    """Lo de la corteza de la leña que va en los dos materiales: el color, un poco distinto en cada objeto (o pedazo), la
    aspereza y el relieve de las normales (la foto no trae la altura: los troncos van lisos)."""
    azar = _azar(nn, por_pedazo)
    nn.l.new(U.brillo(nn, diff, nn.math("ADD", 0.88, nn.math("MULTIPLY", azar, 0.24))), bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.25, nn.math("MULTIPLY", U.rojo(nn, rugos), 0.75)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    nn.l.new(U.normales(nn, nor, 1.2), bsdf.inputs["Normal"])


def material_corteza_lena(nombre):
    """La corteza de la leña (`bark_brown_02`; Gabriel, 4 dic) a su medida, en la uv de los troncos (la de los postes: u,
    la vuelta, y v, el largo medido en vueltas), con sus dos lugares de la foto, como la del sauce."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    a, b = U.dos_lugares(nn, sep.outputs["X"], sep.outputs["Y"], U.atributo(nn, "vuelta", "OBJECT"), SUBE_LENA)
    mez = U.atributo(nn, "mez")
    diff, nor, rugos = (U.doble(nn, U.textura(CORTEZA_LENA.format(q), q != "diff"), a, b, mez)
                        for q in ("diff", "nor_gl", "rough"))
    _corteza_lena(nn, bsdf, diff, nor, rugos)
    return m


def material_corteza_pila(nombre, por_pedazo=False):
    """La corteza de la leña (`bark_brown_02`) en los pedazos de la pila, con la uv en d."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    lado = CORTEZA_LENA_LADO
    vec = U.vector(nn, nn.math("DIVIDE", sep.outputs["X"], lado), nn.math("DIVIDE", sep.outputs["Y"], lado), 0.0)
    diff, nor, rugos = (U.imagen(nn, U.textura(CORTEZA_LENA.format(q), q != "diff"), vec).outputs["Color"]
                        for q in ("diff", "nor_gl", "rough"))
    _corteza_lena(nn, bsdf, diff, nor, rugos, por_pedazo)
    return m


def material_testa(nombre, por_pedazo=False):
    """Las testas de la leña: la madera recién cortada, en su tono (Gabriel, 6 dic: «Arreglar las testas»; salían casi
    blancas y lisas, como discos de plástico). El duramen más oscuro en el medio, de borde desparejo, y la albura
    alrededor; los anillos, cada uno de la madera temprana clara que se oscurece hasta la tardía y corta de golpe; las
    fibras y las manchas de lo que se oxidó, las grietas que salen de la médula al secarse, lo más oscuro junto a la
    corteza y las marcas de la sierra, en relieve; mate, sin brillo. Lo que se ve tiene que medir al menos un par de
    pixeles en las tomas: un diámetro, unos 200. La uv va centrada en la médula, en diámetros (la corteza, a 0,5). En la
    pila suelta, cada pedazo con su azar."""
    tardia, duramen, albura, cambium, sucio = (U.lin(c) for c in TESTA)
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    azar = _azar(nn, por_pedazo)
    px, py = sep.outputs["X"], sep.outputs["Y"]
    tuerce = U.ruido_n(nn, U.vector(nn, px, py, nn.math("MULTIPLY", azar, 30.0)), 3.0, 2.0, 0.5)
    ro_borde = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", px, px), nn.math("MULTIPLY", py, py)))
    # La médula, un poco corrida del centro: los anillos no son un blanco de tiro.
    qx = nn.math("ADD", px, nn.math("MULTIPLY", nn.math("SUBTRACT", azar, 0.5), 0.12))
    qy = nn.math("ADD", py, nn.math("MULTIPLY", nn.math("SUBTRACT", tuerce, 0.5), 0.08))
    ro = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", qx, qx), nn.math("MULTIPLY", qy, qy)))
    ro = nn.math("ADD", ro, nn.math("MULTIPLY", nn.math("SUBTRACT", tuerce, 0.5), 0.09))
    vp = U.vector(nn, px, py, nn.math("MULTIPLY", azar, 13.0))
    manchas = U.ruido_n(nn, vp, 5.0, 3.0, 0.55)
    # Los anillos, más juntos hacia afuera y de ancho desparejo, como los años: en cada uno la madera se oscurece de a
    # poco hasta la tardía y vuelve de golpe a la temprana del año siguiente.
    anos = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", ro, 7.0), nn.math("MULTIPLY", azar, 11.0), 0.0), 1.0, 2.0, 0.5)
    vuelta = nn.math("ADD", nn.math("MULTIPLY", nn.math("POWER", nn.math("MAXIMUM", ro, 0.0), 0.8),
                                    nn.math("ADD", 15.0, nn.math("MULTIPLY", azar, 7.0))), nn.math("MULTIPLY", anos, 1.2))
    tardia_f = U.suave(nn, nn.math("FRACT", vuelta), 0.6, 0.93)
    medio = nn.math("ADD", ro, nn.math("MULTIPLY", nn.math("SUBTRACT", manchas, 0.5), 0.12))
    col = U.mezclar(nn, U.suave(nn, medio, 0.2, 0.32), duramen, albura)
    col = U.mezclar(nn, nn.math("MULTIPLY", tardia_f, 0.6), col, tardia)
    # Las fibras: un grano que cambia el tono, de unos pixeles y con todo su contraste (el filtro del ruido se come lo
    # que es fino y suave).
    fibra = U.suave(nn, U.ruido_n(nn, vp, 30.0, 4.0, 0.7), 0.3, 0.7)
    col = U.brillo(nn, col, nn.math("ADD", 0.84, nn.math("MULTIPLY", fibra, 0.3)))
    # Las manchas de lo que se oxidó o se ensució, grises.
    oxido = U.suave(nn, U.ruido_n(nn, U.vector(nn, px, py, nn.math("MULTIPLY", azar, 5.0)), 3.5, 3.0, 0.6), 0.48, 0.68)
    col = U.mezclar(nn, nn.math("MULTIPLY", oxido, 0.55), col, sucio)
    # Las grietas de secado: una a tres rayas finas que salen de la médula, cada una de su largo, y nunca hasta la
    # corteza. Cuáles hay lo dice un ruido que sigue el ángulo (sin costura), y hasta dónde llegan, otro.
    ang = nn.math("ARCTAN2", qy, qx)
    va = U.vector(nn, nn.math("COSINE", ang), nn.math("SINE", ang), nn.math("MULTIPLY", azar, 17.0))
    torcida = nn.math("ADD", ang, nn.math("MULTIPLY", nn.math("SUBTRACT", U.ruido_n(nn, vp, 6.0, 2.0, 0.5), 0.5), 0.35))
    raya = nn.math("ABSOLUTE", nn.math("SINE", nn.math("MULTIPLY", torcida, 3.0)))
    cuales = U.suave(nn, U.ruido_n(nn, va, 1.6, 1.0, 0.5), 0.56, 0.62)
    largo = nn.math("ADD", 0.12, nn.math("MULTIPLY", U.ruido_n(nn, va, 2.3, 1.0, 0.5), 0.3))
    hasta = nn.math("MULTIPLY_ADD", nn.math("SUBTRACT", largo, ro), 25.0, 0.0, clamp=True)
    grieta = nn.math("MULTIPLY", nn.math("MULTIPLY", U.suave(nn, raya, 0.975, 0.995), cuales),
                     nn.math("MULTIPLY", U.suave(nn, ro, 0.02, 0.06), hasta))
    col = U.mezclar(nn, nn.math("MULTIPLY", grieta, 0.8), col, tardia)
    # La sierra: los arcos de la cadena a través de la cara, unos quince en el diámetro, más marcados en unas partes
    # que en otras.
    arco = nn.math("ADD", nn.math("ADD", px, nn.math("MULTIPLY", nn.math("MULTIPLY", py, py), 0.8)),
                   nn.math("MULTIPLY", nn.math("SUBTRACT", U.ruido_n(nn, vp, 4.0, 2.0, 0.5), 0.5), 0.04))
    fuerte = U.suave(nn, U.ruido_n(nn, U.vector(nn, px, py, nn.math("MULTIPLY", azar, 21.0)), 2.5, 2.0, 0.5), 0.35, 0.65)
    sierra = nn.math("MULTIPLY", nn.math("ADD", 0.5, nn.math("MULTIPLY", nn.math("SINE", nn.math("MULTIPLY", arco, 90.0)), 0.5)),
                     fuerte)
    col = U.brillo(nn, col, nn.math("SUBTRACT", 1.03, nn.math("MULTIPLY", sierra, 0.07)))
    # Lo de afuera, junto a la corteza: el cámbium, oscuro, y unas manchas de lo que ya se secó.
    borde = U.suave(nn, ro_borde, 0.44, 0.5)
    seco = nn.math("ADD", nn.math("MULTIPLY", borde, 0.8), nn.math("MULTIPLY", U.suave(nn, tuerce, 0.62, 0.8), 0.2))
    col = U.mezclar(nn, seco, col, cambium)
    if por_pedazo:
        col = U.mezclar(nn, nn.math("MULTIPLY", U.suave(nn, azar, 0.4, 1.0), 0.45),
                        U.brillo(nn, col, nn.math("ADD", 0.85, nn.math("MULTIPLY", azar, 0.4))), U.lin(TESTA_GRIS))
    nn.l.new(col, bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.86, nn.math("MULTIPLY", fibra, 0.12)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    alto = nn.math("ADD", nn.math("MULTIPLY", sierra, 0.35), nn.math("MULTIPLY", fibra, 0.35))
    alto = nn.math("SUBTRACT", alto, nn.math("ADD", nn.math("MULTIPLY", grieta, 0.9), nn.math("MULTIPLY", tardia_f, 0.1)))
    U.relieve(nn, bsdf, alto, 1.0, 0.25)
    return m


def material_partida(nombre):
    """Las caras partidas de la leña: el pino fotografiado de la tabla (`Wood096`, un cuadro de 50 cm) con la veta a lo
    largo del pedazo (la v de la uv, en d), más claro y más áspero que la tabla aserrada."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    vec = U.vector(nn, nn.math("DIVIDE", sep.outputs["X"], 62.5), nn.math("DIVIDE", sep.outputs["Y"], 62.5), 0.0)
    hsv = nn.nuevo("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = 0.8
    nn.l.new(U.ambientcg(nn, "Wood096", "Color", vec), hsv.inputs["Color"])
    nn.l.new(U.mezclar(nn, 0.3, hsv.outputs["Color"], U.lin(PARTIDA)), bsdf.inputs["Base Color"])
    rugos = U.rojo(nn, U.ambientcg(nn, "Wood096", "Roughness", vec))
    nn.l.new(nn.math("ADD", 0.3, nn.math("MULTIPLY", rugos, 0.7)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.3
    U.relieve(nn, bsdf, U.rojo(nn, U.ambientcg(nn, "Wood096", "Displacement", vec)), 0.5, 0.1)
    return m


PARTIDA_VIEJA = (118, 96, 70)   # lo partido de la leña suelta, ya seco al aire: más gris y oscuro que lo recién partido
GRIETA_LENA = (34, 26, 20)


def material_partida_vieja(nombre):
    """Las caras partidas de la leña suelta (la pila chica del fogón), que ya se secaron al aire: el pino de la tabla
    (`Wood096`) más oscuro y gris, cada pedazo de su tono (`azar`), con las fibras en relieve a lo largo (la v de la uv,
    en d), las fibras finas y unas grietas largas y angostas, oscuras; mate."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    azar = _azar(nn, True)
    vec = U.vector(nn, nn.math("DIVIDE", X, 62.5), nn.math("DIVIDE", Y, 62.5), 0.0)
    hsv = nn.nuevo("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = 0.6
    hsv.inputs["Saturation"].default_value = 0.75
    nn.l.new(U.ambientcg(nn, "Wood096", "Color", vec), hsv.inputs["Color"])
    col = U.mezclar(nn, 0.55, hsv.outputs["Color"], U.lin(PARTIDA_VIEJA))
    semilla = nn.math("MULTIPLY", azar, 37.0)
    fibra = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", X, 1.4), nn.math("MULTIPLY", Y, 0.06), semilla), 1.0, 5.0, 0.6)
    fina = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", X, 6.0), nn.math("MULTIPLY", Y, 0.22), semilla), 1.0, 3.0, 0.5)
    raya = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", X, 0.7), nn.math("MULTIPLY", Y, 0.025), semilla), 1.0, 2.0, 0.5)
    grieta = nn.math("SUBTRACT", 1.0, U.suave(nn, nn.math("ABSOLUTE", nn.math("SUBTRACT", raya, 0.5)), 0.0, 0.018))
    col = U.brillo(nn, col, nn.math("ADD", nn.math("ADD", 0.42, nn.math("MULTIPLY", azar, 0.28)),
                                    nn.math("MULTIPLY", nn.math("SUBTRACT", fibra, 0.5), 0.5)))
    col = U.mezclar(nn, nn.math("MULTIPLY", grieta, 0.85), col, U.lin(GRIETA_LENA))
    nn.l.new(col, bsdf.inputs["Base Color"])
    nn.l.new(nn.math("ADD", 0.78, nn.math("MULTIPLY", fina, 0.15)), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    alto = nn.math("SUBTRACT", nn.math("ADD", nn.math("MULTIPLY", fibra, 0.7), nn.math("MULTIPLY", fina, 0.3)),
                   nn.math("MULTIPLY", grieta, 0.8))
    U.relieve(nn, bsdf, alto, 0.9, 0.35)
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
def poner_modelo(clave, en, giro, inclina=0.0, aparta=None, vuelca=0.0):
    """Un modelo de recursos/ a su tamaño (el glTF va en metros), con su origen en `en`, volcado `vuelca` grados
    alrededor de su y, inclinado `inclina` alrededor de su x y girado `giro` alrededor de la vertical (nudos/lugares.py,
    `modelo`), como las ollas de render/blender/utileria.py. El que está en la tierra aparta el pasto de su caja, o
    hasta `aparta` d de su origen."""
    T = (U.Matrix.Translation(U.Vector(en)) @ U.Matrix.Rotation(math.radians(giro), 4, "Z")
         @ U.Matrix.Rotation(math.radians(inclina), 4, "X") @ U.Matrix.Rotation(math.radians(vuelca), 4, "Y")
         @ U.Matrix.Scale(125.0, 4))
    obs = []
    for src in U.modelo(clave).values():
        ob = src.copy()
        U.bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = T @ src.matrix_world
        obs.append(ob)
    if aparta is not None:
        U.S.excluir.append((en[0], en[1], aparta))
    elif en[2] < 5.0:
        esquinas = [ob.matrix_world @ U.Vector(c) for ob in obs for c in ob.bound_box]
        U.S.excluir.append((en[0], en[1], max(math.hypot(q.x - en[0], q.y - en[1]) for q in esquinas) + 1.0))
    return obs[-1]


def farol(o, a):
    """El farol: el modelo Lantern_01, con el pie en `pie` y su asa (en el plano de su x) hacia `giro`."""
    x, y, _ = o["asa"]
    return poner_modelo(o["modelo"], (x, y, o["pie"]), o["giro"])


def modelo(o, a):
    return poner_modelo(o["modelo"], tuple(o["en"]), o["giro"], o.get("inclina", 0.0), o.get("aparta"),
                        o.get("vuelca", 0.0))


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
    if "agua" in o:
        r_ = float(np.interp(o["agua"], [p[1] for p in o["perfil"][1:4]], [p[0] for p in o["perfil"][1:4]])) - 0.3
        V, F, uv = U.torno([(r_, o["agua"]), (0.01, o["agua"])], 64, (x, y, z))
        U.objeto(f"{o['nombre']}-agua", U.malla("agua", V, F, uv), [U.mat("agua", lambda: material_agua("agua"))])
    return ob


def vertices_saco(o, cuello=None):
    """Los vértices del saco y su uv, en anillos, y cuántos lados tiene cada uno. Con `cuello` (nudos/escenas33/saco.py,
    `tela_del_cuello`), los anillos de la boca van más juntos y son los de la tela que la cuerda hunde."""
    x, y, z = o["en"]
    P = np.asarray(o["perfil"], float)
    lados = 72
    z0, z1 = o["boca"]
    hombro = o["hombro"]
    tope = [None] * len(P)
    if cuello is not None:
        lados = cuello["tope"].shape[1]
        abajo = P[:int(np.argmax(P[:, 1] >= cuello["z"][0] - 1e-6))]
        arriba = P[int(np.argmax(P[:, 1] > cuello["z"][-1] + 1e-6)):]
        P = np.vstack([abajo, np.column_stack([cuello["libre"], cuello["z"]]), arriba])
        tope = [None] * len(abajo) + list(cuello["tope"]) + [None] * len(arriba)
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    rng = np.random.default_rng(o["semilla"])
    f1, f2, f3, f4 = rng.uniform(0, 2 * math.pi, 4)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))])
    V, uv = [], []
    for (r, zz), si, hasta in zip(P, s, tope):
        t = min(max((zz - hombro) / (z0 - hombro), 0.0), 1.0)
        frunce = 0.22 * math.sin(math.pi * t) if zz < z0 else 0.0
        arriba = 0.3 * min(max((zz - z1) / 3.0, 0.0), 1.0)
        if hasta is not None:
            frunce = max(frunce, 0.1 - arriba)      # los pliegues siguen por el cuello
        pliegue = (frunce + arriba) * (0.6 * np.sin(9 * th + f1) + 0.4 * np.sin(14 * th + f2))
        cuerpo = 0.035 * np.sin(2 * th + f3) * math.sin(zz / 9.0 + f4) if zz < hombro + 6 else 0.0
        rr = r * (1 + pliegue + cuerpo)
        if hasta is not None:
            rr = np.minimum(rr, hasta)
        V += [(x + rr[k] * math.cos(th[k]), y + rr[k] * math.sin(th[k]), z + zz) for k in range(lados)]
        uv += [(th[k] / (2 * math.pi), si / 75.0) for k in range(lados)]
    return np.array(V), np.array(uv), lados


def saco(o, a):
    """El saco de manta lleno: la revolución de su perfil, con los pliegues que salen de la boca fruncida (ninguno en
    la boca misma, que es del grosor del poste de la ficha del constrictor) y lo que sobra de tela, arriba, abierto en
    ondas. El cuerpo, apenas abombado y desparejo. En su escena, la boca es de tela blanda (`cuello`)."""
    x, y, _ = o["en"]
    V, uv, lados = vertices_saco(o, np.load(o["cuello"]) if "cuello" in o else None)
    F = U.rejilla(len(V) // lados, lados)
    uvl = U.uv_vuelta(F, lados, uv[:, 0], uv[:, 1])
    manta = U.mat("manta", lambda: material_manta("manta"))
    U.S.excluir.append((x, y, 1.1 * max(p[0] for p in o["perfil"]) + 1.0))
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], V, F, uvl), [manta])
    if "cuello" in o:
        TELAS[o["nombre"]] = (ob, o, [o["cuello"]])
    return ob


def vertices_colchoneta(o, tela=None):
    """Los vértices de la colchoneta (nudos/lugares.py, `malla_colchoneta`), con el radio y el alto de un cuadro de su escena
    (`tela`), y lo demás de su malla."""
    m = NL.malla_colchoneta(o) if tela is None else NL.malla_colchoneta(o, tela["r"], float(tela["alto"]))
    return m["V"], m


def colchoneta(o, a):
    """La colchoneta de espuma enrollada en la tierra, con el pasto aparte debajo de ella."""
    V, m = vertices_colchoneta(o, np.load(o["cuello"]) if "cuello" in o else None)
    color = tuple(o["color"])
    me = U.malla(o["nombre"], V, m["F"], m["uv"])
    ob = U.objeto(o["nombre"], me, [U.mat(f"espuma-{color}", lambda: material_espuma(f"espuma-{color}", color)),
                                    U.mat(f"espuma-boca-{color}", lambda: material_espuma(f"espuma-boca-{color}", color, False))])
    me.polygons.foreach_set("material_index", m["material"])
    P = np.asarray(o["perfil"], float)
    for y in np.linspace(P[0, 0] + 5.0, P[-1, 0] - 5.0, 12):
        U.S.excluir.append((o["en"][0] + y * o["eje"][0], o["en"][1] + y * o["eje"][1], 0.8 * float(P[:, 1].max())))
    if "cuello" in o:
        TELAS[o["nombre"]] = (ob, o, [o["cuello"]])
    return ob


def panoleta_enrollada(o, a):
    """La pañoleta torcida en su percha, con la malla del primer cuadro de su escena (nudos/escenas33/panoleta.py) y la tela de la del
    tendedero: la uv dice qué parte de ella se ve. Lleva su ribete y su cuadro blanco a la medida de la de verdad."""
    z, color = np.load(o["cuello"]), tuple(o["color"])
    clave = f"panoleta-enrollada-{color}"
    mt = U.mat(clave, lambda: material_ropa(clave, "panoleta", color, o["ancho"], o["alto"], tuple(o["ribete"]),
                                            torcida=(o["ribete_ancho"], o["cuadro"])))
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], z["V"], z["F"], z["uv"]), [mt])
    TELAS[o["nombre"]] = (ob, o, [o["cuello"]])
    return ob


VERTICES = {"saco": vertices_saco, "colchoneta": vertices_colchoneta, "panoleta-enrollada": lambda o, tela: (tela["V"], tela)}
# Lo que cambia de forma en cada cuadro (los sacos, la colchoneta y la pañoleta enrollada): el objeto, sus datos y el archivo que
# muestra.
TELAS = {}


def con_telas(dibujar):
    """`seguidos.dibujar`, que antes de cada cuadro pone la tela que la cuerda hunde en él (`telas`, de
    nudos/escenas33/dibujo.py)."""
    def dibujar_con_telas(escena, trabajos, poner, *resto):
        def poner_con_telas(t):
            for nombre, ruta in (t.get("telas") or {}).items():
                ob, o, puesta = TELAS[nombre]
                if puesta[0] != ruta:
                    ob.data.vertices.foreach_set("co", VERTICES[o["tipo"]](o, np.load(ruta))[0].astype(np.float32).ravel())
                    ob.data.update()
                    puesta[0] = ruta
            poner(t)
        return dibujar(escena, trabajos, poner_con_telas, *resto)
    return dibujar_con_telas


U.seg.dibujar = con_telas(U.seg.dibujar)


def tienda(o, a):
    """La tienda canadiense: la lona quieta de nudos/lugares.py (el piso, con su material), las dos hojas de la puerta
    enrolladas y sus amarras. El pasto no entra: lo aparta su planta, que viene en el lote (`escenas_del_lote`)."""
    z = np.load(o["malla"])
    color = tuple(o["color"])
    lona = U.mat(f"tienda-{color}", lambda: material_tienda(f"tienda-{color}", color, cada=cada_doblez(z["uv"])))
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


# --- La leña
def con_corteza(nombre, r0, r1, largo, semilla, lados=180, paso=0.45, tuerce=0.0, fino=1.0):
    """Un tronco con la corteza de la leña (`bark_brown_02`) y sus dos testas aserradas, de largo `largo` en z local,
    del radio r0 en la base al r1 en la punta: la malla de los postes (nudos/escenas.py), sin el hondo de la foto (esta
    no trae la altura), adelgazada si es disparejo y apenas curva con `tuerce` (d, en el medio). `fino`: cuántas veces
    más fina va la corteza (la de las ramas delgadas lo es). Nunca pasa de su radio, el del choque."""
    r = max(r0, r1)
    d = U.formas.poste({"r": r, "alto": largo - U.formas.BAJO_TIERRA}, np.zeros((8, 8), np.float32), semilla, paso, lados)
    V = d["V"].copy()
    V[:, :2] *= ((r0 + (r1 - r0) * V[:, 2] / largo) / r)[:, None]
    V[:, 0] += tuerce * np.sin(math.pi * np.clip(V[:, 2] / largo, 0.0, 1.0))
    me = U.malla(nombre, V, d["F"], d["uv"])
    U.escribir(me, d, ("mez",))
    ob = U.objeto(nombre, me, [U.mat("corteza-lena", lambda: material_corteza_lena("corteza-lena")),
                               U.mat("testa", lambda: material_testa("testa"))])
    me.polygons.foreach_set("material_index", d["punta"])
    ob["vuelta"] = 2 * math.pi * r * fino / CORTEZA_LENA_LADO
    return ob


def tronco(o, a):
    """Un tronco acostado en la tierra (o disparejo), con la corteza de la leña y sus testas."""
    A_, B_ = np.asarray(o["a"], float), np.asarray(o["b"], float)
    ob = con_corteza(o["nombre"], o["r"][0], o["r"][1], float(np.linalg.norm(B_ - A_)), 30 + o["semilla"])
    return U.parar(ob, A_, B_)


def _tubo_de_rama(nombre, P, rad, r_uv, material):
    """Un tubo a lo largo de P con el radio `rad` en cada punto y la uv de la corteza en vueltas de radio `r_uv` (como
    las ramas del eucalipto de render/blender/utileria.py)."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    lados = 32
    aa = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    e, _, _ = _base(T[0])
    V = []
    for k in range(len(P)):
        e = e - T[k] * (e @ T[k])
        e /= np.linalg.norm(e)
        f = np.cross(T[k], e)
        V.append(P[k] + rad[k] * (np.cos(aa)[:, None] * e + np.sin(aa)[:, None] * f))
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    F = U.rejilla(len(P), lados)
    uv = U.uv_vuelta(F, lados, np.tile(aa / (2 * math.pi), len(P)), np.repeat(s / (2 * math.pi * r_uv), lados))
    ob = U.objeto(nombre, U.malla(nombre, np.vstack(V), F, uv), [material])
    ob["vuelta"] = 2 * math.pi * r_uv / U.formas.CORTEZA_LADO
    return ob


def rama(o, a):
    if "perfil" in o:
        return rama_alta(o, a)
    return _rama_lena(o, a)


def _rama_lena(o, a):
    """La rama que sale del tronco del árbol, con la corteza de las ramas del eucalipto: empieza en el eje del tronco,
    donde queda tapada, con el cuello que se abre en la corteza; va recta hasta RAMA_RECTA, el choque del motor, por
    donde pasan las cuerdas, y después la punta sube un poco, con tres ramitas."""
    A_, B_ = np.asarray(o["a"], float), np.asarray(o["b"], float)
    L = float(np.linalg.norm(B_ - A_))
    w = (B_ - A_) / L
    arriba_ = np.array([0.0, 0.0, 1.0]) - w[2] * w
    arriba_ /= np.linalg.norm(arriba_)
    r0, r1 = o["r"]
    sale = o["sale"]
    s = np.r_[np.linspace(0.0, L, 140), L + 0.8, L + 1.4]
    rad = np.interp(s, [0.0, sale, L], [r0, r0, r1])
    rad *= 1 + 0.45 * np.exp(-np.maximum(s - sale, 0.0) / 9.0)          # el cuello, en la corteza del árbol
    rad[-2:] = 0.6 * r1, 0.05
    f = np.clip((s - sale - RAMA_RECTA) / (L - sale - RAMA_RECTA), 0.0, None)
    P = A_ + s[:, None] * w + (RAMA_PUNTA_SUBE * f ** 2)[:, None] * arriba_
    corteza = U.mat("corteza-rama", lambda: U.material_corteza("corteza-rama", False))
    ob = _tubo_de_rama(o["nombre"], P, rad, r0, corteza)
    h = np.cross(w, arriba_)
    for k, (donde, largo, giro, fase) in enumerate(RAMITAS):
        i = int(np.argmin(np.abs(s - sale - donde)))
        g = math.radians(giro)
        d = math.cos(math.radians(40)) * w + math.sin(math.radians(40)) * (math.cos(g) * arriba_ + math.sin(g) * h)
        t_ = np.linspace(0.0, 1.0, 24)
        Q = P[i] + t_[:, None] * largo * d + (6.0 * np.sin(math.pi * t_ + fase) * t_)[:, None] * arriba_
        rr = np.r_[np.interp(t_[:-1], [0.0, 1.0], [0.45 * rad[i], 0.12]), 0.03]
        _tubo_de_rama(f"{o['nombre']}-ramita-{k}", Q, rr, 0.45 * r0, corteza)
    return ob


def atado(o, a):
    """El atado de leña menuda: cada palito con la corteza de la leña, un poco más largo o más corto y apenas torcido."""
    A_, B_ = np.asarray(o["a"], float), np.asarray(o["b"], float)
    L = float(np.linalg.norm(B_ - A_))
    w = (B_ - A_) / L
    h = np.cross([0.0, 0.0, 1.0], w)
    h /= np.linalg.norm(h)
    n = np.cross(w, h)
    c = (A_ + B_) / 2
    primero = None
    for k, p in enumerate(o["palitos"]):
        largo = L + p["antes"] + p["despues"]
        ob = con_corteza(f"{o['nombre']}-{k}", p["r"], 0.9 * p["r"], largo, 60 + 31 * o["semilla"] + k, 48, 1.0,
                         p["tuerce"], PALITO_FINO)
        eje = c + p["u"] * h + p["v"] * n
        U.parar(ob, eje - (L / 2 + p["antes"]) * w, eje + (L / 2 + p["despues"]) * w)
        primero = ob if primero is None else primero
    return primero


def pila(o, a):
    """La pila de leña partida de nudos/lugares.py: la corteza, lo partido y las testas, cada uno con su material. La
    suelta, a la vista, con el tono de cada pedazo (su `azar`) y lo partido ya seco."""
    z = np.load(o["malla"])
    me = U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"])
    if "azar" in z.files:
        U.escribir(me, {"azar": z["azar"]}, ("azar",))
        materiales = [U.mat("corteza-suelta", lambda: material_corteza_pila("corteza-suelta", True)),
                      U.mat("partida-vieja", lambda: material_partida_vieja("partida-vieja")),
                      U.mat("testa-suelta", lambda: material_testa("testa-suelta", True))]
    else:
        materiales = [U.mat("corteza-pila", lambda: material_corteza_pila("corteza-pila")),
                      U.mat("partida", lambda: material_partida("partida")),
                      U.mat("testa", lambda: material_testa("testa"))]
    ob = U.objeto(o["nombre"], me, materiales)
    me.polygons.foreach_set("material_index", z["material"].astype(np.int32))
    return ob


def lona_pila(o, a):
    """La lona café sobre la pila, quieta como la dejó nudos/lugares.py, con la tela de la tienda, y las tres piedras
    que la aprietan."""
    z = np.load(o["malla"])
    color = tuple(o["color"])
    lona = U.mat(f"tienda-{color}", lambda: material_tienda(f"tienda-{color}", color, cada=cada_doblez(z["uv"])))
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"]), [lona])
    for k, p in enumerate(o.get("piedras", [])):
        piedra(f"{o['nombre']}-piedra-{k}", p["cual"], p["en"], p["escala"], p["giro"])
    return ob


TOLDO_TRASLUZ = 0.45          # el toldo del almacén se ve desde abajo, a la sombra: la luz que pasa por la lona lo ilumina


def toldo_quieto(o, a):
    """El toldo chico del almacén, quieto como lo dejó nudos/lugares.py (`malla_toldo`), con la tela de la tienda; como
    se ve desde abajo, deja pasar más luz."""
    z = np.load(o["malla"])
    color = tuple(o["color"])
    lona = U.mat(f"toldo-{color}", lambda: material_tienda(f"toldo-{color}", color, TOLDO_TRASLUZ, cada_doblez(z["uv"])))
    return U.objeto(o["nombre"], U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"]), [lona])


def piedra(nombre, cual, en, escala, giro):
    """Una piedra de `rock_moss_set_01` (seis peñascos de 2 a 3 m), achicada a `escala` y girada `giro` grados, con lo de
    más abajo HUNDE d bajo `en` (donde aprieta la lona) y su centro encima."""
    src = U.modelo(PIEDRAS)[cual]
    M0 = src.matrix_world.copy()
    M0.translation = (0.0, 0.0, 0.0)
    R = U.Matrix.Rotation(math.radians(giro), 4, "Z") @ U.Matrix.Scale(125.0 * escala, 4) @ M0
    esquinas = [R @ U.Vector(c) for c in src.bound_box]
    cx, cy = (sum(q.x for q in esquinas) / 8, sum(q.y for q in esquinas) / 8)
    z0 = min(q.z for q in esquinas)
    ob = src.copy()
    U.bpy.context.scene.collection.objects.link(ob)
    ob.name = nombre
    ob.matrix_world = U.Matrix.Translation(U.Vector((en[0] - cx, en[1] - cy, en[2] - HUNDE - z0))) @ R
    return ob


# --- El asta
def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _matriz_de(R, t):
    M = U.Matrix.Identity(4)
    for i in range(3):
        for j in range(3):
            M[i][j] = float(R[i][j])
        M[i][3] = float(t[i])
    return M


def _placa(nombre, contorno, e1, e2, n, c, grosor, materiales):
    """Una placa plana convexa: el contorno [(u, v)] en el plano (e1, e2) desde c, con su grosor a lo largo de n."""
    C = np.asarray(contorno, float)
    k = len(C)
    base = np.asarray(c, float)[None] + C[:, :1] * e1 + C[:, 1:] * e2
    V = np.vstack([base - grosor / 2 * n, base + grosor / 2 * n])
    F = [f for i in range(k) for f in ((i, (i + 1) % k, k + (i + 1) % k), (i, k + (i + 1) % k, k + i))]
    F += [(0, i + 1, i) for i in range(1, k - 1)] + [(k, k + i, k + i + 1) for i in range(1, k - 1)]
    return U.objeto(nombre, U.malla(nombre, V, F, suave_=False), materiales)


def cancamo(o, a):
    """El cáncamo de acero: la espiga, que entra en el palo, y su ojo."""
    acero = U.mat("acero", lambda: material_metal("acero", (128, 128, 124), 0.42))
    raiz, w, c, n = (np.asarray(o[k], float) for k in ("raiz", "hacia", "ojo", "normal"))
    tubo(f"{o['nombre']}-espiga", np.linspace(raiz - 1.5 * w, c - (o["R"] - 0.5 * o["r"]) * w, 8), o["espiga"], [acero])
    V, F = U.toro(o["R"], o["r"], 48, 12)
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], V, F), [acero])
    ob.matrix_world = U.matriz_ojal(tuple(c), tuple(n))
    return ob


def roldana(o, a):
    """La roldana en su caja: la roldana de nailon con su garganta, los dos cachetes de acero, su eje, y el grillete
    que la cuelga del ojo del cáncamo."""
    acero = U.mat("acero", lambda: material_metal("acero", (128, 128, 124), 0.42))
    nailon = U.mat("nailon", lambda: material_plastico("nailon", (232, 228, 216)))
    S, n = np.asarray(o["centro"], float), _unit(o["eje"])
    rr, ancho, cachete, sale = o["radio"], o["ancho"], o["cachete"], o["sale"]
    h = ancho / 2 - 0.05
    perfil = [(0.45, -h), (rr + 0.6, -h), (rr + 0.6, -h + 0.12), (rr + 0.12, -0.32), (rr, 0.0), (rr + 0.12, 0.32),
              (rr + 0.6, h - 0.12), (rr + 0.6, h), (0.45, h), (0.45, -h)]
    ob = revolucion(o["nombre"], perfil, (0.0, 0.0, 0.0), [nailon], lados=64)
    ob.matrix_world = U.matriz_ojal(tuple(S), tuple(n))
    g = o["grillete"]
    e1 = _unit(np.cross(n, [0.0, 0.0, 1.0]))
    e2 = np.array([0.0, 0.0, 1.0])
    Rc = rr + sale
    arriba = g["centro"][2] - g["R"] + 0.45 - S[2]
    ang = np.radians(np.linspace(-200.0, 20.0, 40))
    contorno = [(Rc * math.cos(t_), Rc * math.sin(t_)) for t_ in ang] + [(0.9, arriba), (-0.9, arriba)]
    for s in (-1, 1):
        _placa(f"{o['nombre']}-cachete-{'ab'[s > 0]}", contorno, e1, e2, n, S + s * (ancho / 2 + cachete / 2) * n,
               cachete, [acero])
    largo = ancho + 2 * cachete + 0.3
    tubo(f"{o['nombre']}-eje", [S - largo / 2 * n, S + largo / 2 * n], 0.42, [acero])
    gc = np.asarray(g["centro"], float)
    pasador = gc - g["R"] * e2
    tubo(f"{o['nombre']}-pasador", [pasador - largo / 2 * n, pasador + largo / 2 * n], g["r"] + 0.05, [acero])
    V, F = U.toro(g["R"], g["r"], 40, 10)
    gr = U.objeto(f"{o['nombre']}-grillete", U.malla(f"{o['nombre']}-grillete", V, F), [acero])
    gr.matrix_world = U.matriz_ojal(tuple(gc), tuple(g["normal"]))
    return ob


def cornamusa(o, a):
    """La cornamusa de la ficha, de nailon gris: la barra de los cuernos, con las puntas redondas, y su pie, en el marco
    de la ficha y llevada al palo."""
    nailon = U.mat("nailon-gris", lambda: material_plastico("nailon-gris", (92, 94, 98)))
    r, largo, zc, pie = o["radio"], o["largo"], o["zc"], o["pie"]
    P = np.column_stack([np.linspace(-largo / 2, largo / 2, 60), np.zeros(60), np.full(60, zc)])
    ob = tubo_de_tela(o["nombre"], P, r, [nailon], lados=24)
    a_ = np.radians(np.linspace(-90.0, 90.0, 12))
    medio = pie / 2 - r
    contorno = ([(medio + r * math.cos(t_), r * math.sin(t_)) for t_ in a_]
                + [(-medio - r * math.cos(t_), -r * math.sin(t_)) for t_ in a_])
    base = _placa(f"{o['nombre']}-pie", contorno, np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]),
                  np.array([0.0, 0.0, 1.0]), (0.0, 0.0, zc / 2), zc, [nailon])
    M = _matriz_de(o["R"], o["base"])
    for x in (ob, base):
        x.matrix_world = M
    return ob


def destorcedor(o, a):
    """El destorcedor de acero: su ojo, un anillo cuyo alambre pasa por donde la ficha del nudo aguja tiene su cilindro
    (así la gaza pasa por el ojo), el cuerpo que gira y la argolla del gancho, que pasa por el ojal de la bandera."""
    acero = U.mat("acero-pulido", lambda: material_metal("acero-pulido", (170, 170, 168), 0.28))
    oj, an_ = o["ojo"], o["anillo"]
    co, b, g = (np.asarray(x, float) for x in (oj["centro"], o["baja"], an_["centro"]))
    R, t_ = oj["radio"], oj["alambre"]
    V, F = U.toro(R, t_, 48, 16)
    ob = U.objeto(o["nombre"], U.malla(o["nombre"], V, F), [acero])
    ob.matrix_world = U.matriz_ojal(tuple(co), tuple(_unit(oj["normal"])))
    c = co + (R + t_ - 0.2) * b
    tubo(f"{o['nombre']}-cuerpo", [c, c + 1.4 * b], 0.35, [acero], lados=12)
    revolucion(f"{o['nombre']}-barril", [(0.01, 0.0), (0.7, 0.05), (0.85, 0.6), (0.85, 2.4), (0.7, 3.0), (0.01, 3.05)],
               (0.0, 0.0, 0.0), [acero], lados=32).matrix_world = U.matriz_ojal(tuple(c + 1.4 * b), tuple(b))
    tubo(f"{o['nombre']}-alambre", [c + 4.4 * b, g - (an_["R"] - 0.1) * b], 0.3, [acero], lados=12)
    V, F = U.toro(an_["R"], an_["r"], 40, 10)
    an = U.objeto(f"{o['nombre']}-anillo", U.malla(f"{o['nombre']}-anillo", V, F), [acero])
    an.matrix_world = U.matriz_ojal(tuple(g), tuple(_unit(an_["normal"])))
    return ob


BANDERA_HILO = 4.0            # d: lo que mide un cuadro de la foto del tejido en la bandera, de hilo fino
BANDERA_REFUERZO = 5.0        # d: el ancho de la tela doblada de la orilla del asta, donde van los ojales (4 cm)


def material_bandera(nombre, rgb, borde, alto, cada=None):
    """La tela de la bandera, de poliéster: su color vivo, apenas disparejo; el tejido fino (la foto de la lona de la
    tienda, a la medida del hilo de una bandera), un poco de brillo de tela, y la luz que pasa por ella a contraluz, del
    color de la franja (Gabriel, 6 dic: no una lámina, ni oscura a contraluz, ni de plástico). En la orilla del asta,
    la tela doblada con su costura, y los huecos de los dos ojales (a `borde` d de las orillas; la uv va en d). Con `cada`
    (`cada_doblez`), también sus dobleces de guardada."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    mancha = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), 1 / 30.0, 3.0, 0.5)
    refuerzo = nn.math("SUBTRACT", 1.0, U.suave(nn, X, BANDERA_REFUERZO - 0.1, BANDERA_REFUERZO + 0.1))
    costura = nn.math("MULTIPLY", U.linea(nn, X, BANDERA_REFUERZO - 0.45, 0.12), U.puntada(nn, Y, 0.5))
    oscuro = nn.math("SUBTRACT", nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", refuerzo, 0.06)),
                     nn.math("MULTIPLY", costura, 0.3))
    col = U.brillo(nn, U.lin(rgb), nn.math("MULTIPLY", oscuro, nn.math("ADD", 0.94, nn.math("MULTIPLY", mancha, 0.12))))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    bsdf.inputs["Sheen Weight"].default_value = 0.2
    bsdf.inputs["Sheen Roughness"].default_value = 0.5
    nn.l.new(col, bsdf.inputs["Sheen Tint"])
    vt = U.vector(nn, nn.math("DIVIDE", X, BANDERA_HILO), nn.math("DIVIDE", Y, BANDERA_HILO), 0.0)
    nor = U.imagen(nn, U.textura(U.TEJIDO.format("nor_gl"), True), vt).outputs["Color"]
    normal = U.normales(nn, nor, 0.6)
    if cada:
        normal = U.relieve(nn, bsdf, dobleces(nn, X, Y, cada, DOBLEZ_BANDERA), 1.0, 1.0, normal).outputs["Normal"]
    nn.l.new(normal, bsdf.inputs["Normal"])
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    nn.l.new(col, tr.inputs["Color"])
    nn.l.new(normal, tr.inputs["Normal"])
    mez = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(nn.math("SUBTRACT", 0.4, nn.math("MULTIPLY", refuerzo, 0.2)), mez.inputs[0])
    salida = U.salida_de(m)
    nn.l.new(bsdf.outputs["BSDF"], mez.inputs[1])
    nn.l.new(tr.outputs["BSDF"], mez.inputs[2])
    # Los huecos de los ojales: la argolla del destorcedor pasa por ahí, y el ojal tapa el corte de la tela.
    dx = nn.math("SUBTRACT", X, borde)
    r = None
    for yo in (borde, alto - borde):
        dy = nn.math("SUBTRACT", Y, yo)
        ri = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", dx, dx), nn.math("MULTIPLY", dy, dy)))
        r = ri if r is None else nn.math("MINIMUM", r, ri)
    hueco = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(U.suave(nn, r, 0.98, 1.02), hueco.inputs[0])
    nn.l.new(nn.nuevo("ShaderNodeBsdfTransparent").outputs["BSDF"], hueco.inputs[1])
    nn.l.new(mez.outputs[0], hueco.inputs[2])
    nn.l.new(hueco.outputs[0], salida.inputs["Surface"])
    for prop, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True),
                      ("thickness_mode", "SLAB"), ("use_thickness_from_shadow", False)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    if "Thickness" in salida.inputs:
        salida.inputs["Thickness"].default_value = 0.0
    return m


def bandera(o, a):
    """La bandera de Costa Rica de nudos/lugares.py, la tela que cuelga de sus dos destorcedores al viento, por sus dos
    ojales: cada franja con su color."""
    z = np.load(o["malla"])
    cada = cada_doblez(z["uv"])
    mats = [U.mat(f"bandera-{tuple(c)}", lambda c=tuple(c): material_bandera(f"bandera-{c}", c, o["borde"], o["alto"], cada))
            for c in o["colores"]]
    me = U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"])
    ob = U.objeto(o["nombre"], me, mats)
    me.polygons.foreach_set("material_index", z["material"].astype(np.int32))
    return ob


# --- Los árboles
GANCHO_ACERO = (160, 160, 156)  # el alambre de acero galvanizado de los ganchos en S
ROPA_FOTO = "texturas/{0}/{0}_{1}_2k.jpg"
FOTOS_ROPA = {"cotton_jersey": (32.95, 0.4298, 0.802), "terry_cloth": (45.88, 0.0709, 0.687),
              "jersey_melange": (36.33, 0.251, 0.559)}
#   las fotos de tela de Poly Haven (CC0; Gabriel, 7 dic: «Apruebo bajar todas»): lo que mide su cuadro (d), el brillo
#   medio de su color (lineal) y su aspereza media. De su color se toma solo cómo varía: el color lo pone el material
ROPA_TELA = {"toalla": ("terry_cloth", 1.0, 2.0, 0.97, 0.4, 0.3), "camisa": ("cotton_jersey", 1.0, 1.0, 0.85, 0.15, 0.5),
             "panoleta": ("cotton_jersey", 1.0, 1.0, 0.78, 0.15, 0.6), "media": ("jersey_melange", 0.6, 1.0, 0.92, 0.3, 0.1)}
#   cada prenda: la foto de su tela, cuánto toma de cómo varía su color, la fuerza de su relieve, lo áspero (en
#   promedio), el brillo de tela y la luz que pasa por ella
CUELLO_CANALES = 180.0        # los canales del ribete del cuello, por radián alrededor (uno cada 0,35 d)
CAMISA_REVES = 0.6            # lo que se oscurece la camisa por dentro
ROPA_TRASLUZ = 1.3            # lo que la luz que pasa por la tela sale más clara que la que refleja
TRASLUZ_VIVO = 0.8            # y su color, algo más apagado (con 1,6 y todo el color, de lejos parecía neón)
ROPA_VIVO = {"camisa": 0.62, "panoleta": 0.6, "toalla": 0.62}
#   lo que queda del color de cada tela (1: todo; 0: gris): Gabriel, 7 dic, de lejos la ropa se leía como recortes de
#   color
TOALLA_FRANJAS = (4.0, 7.0, 9.0)   # d: la franja tejida cerca de cada punta de la toalla (de dónde a dónde) y la raya
CAMISA_DOBLADILLO = 2.0       # d: el dobladillo de abajo y de las mangas de la camisa (1,6 cm), con su doble costura
MEDIA_CANAL = 0.5             # d: cada canal del puño de la media (4 mm)
ROPA_RELIEVE = {"media": 0.08, "camisa": 0.05}   # d: lo alto del relieve propio (los canales)
RIBETE_ANCHO = 2.5            # d: el ribete azul de la pañoleta (2 cm)
PANOLETA_BLANCO = (226, 222, 212)   # el cuadro blanco de la pañoleta torcida
CUELLO_RIBETE = 1.5           # d: el ribete tejido del cuello de la camisa (su forma viene de nudos/lugares.py)
ARRUGAS = (0.12, 0.45)        # las ondas de la ropa secada al sol: su escala (por d) y su fuerza
QUIEBRES = {"camisa": 0.2, "panoleta": 0.16, "toalla": 0.08, "media": 0.06}
#   la fuerza de los quiebres de cada tela: arrugas finas y marcadas, casi verticales, de unos 7 d entre una y otra, solo
#   a parches (parejas y fuertes, el 7 dic, parecían veta de madera)
ARRUGADA = {"camisa": (5.0, 0.35), "panoleta": (5.0, 0.3), "toalla": (7.0, 0.15)}
#   lo arrugado de cada tela lavada: el ancho de sus celdas (d; a lo largo de lo que cuelga, el doble) y la fuerza de sus
#   lomos
GRANO = (2.5, 0.12)           # el grano de la tela (por d, unos 3 mm) y su fuerza
PLIEGUES = {"camisa": (2.2, 0.4, 0.12), "panoleta": (2.0, 0.4, 0.12), "toalla": (1.6, 0.35, 0.08)}
#   lo que se oscurece la tela en el fondo de sus pliegues y se aclara en sus lomos: por d de hondo, lo más que se
#   oscurece y lo más que se aclara (Gabriel, 7 dic: de lejos, sin eso, eran recortes de color)
ROPA_GROSOR = {"toalla": 0.24}
#   d: el grueso de la toalla, de rizo, para que sus orillas tomen luz. Las telas delgadas van sin grueso: su cara de
#   adelante le hacía sombra a la de atrás y, a contraluz, no pasaba la luz (la pañoleta, de lejos, salía casi negra)
PUNO_MEDIA = 6.0              # d: el puño tejido de cada media, arriba
PRENSA_ABRE = 0.9             # d: del centro de la cuerda a la cara de adentro de cada mitad de la prensa (cuerda y tela)
PRENSA_BAJA = 2.2             # d: lo que la prensa baja por debajo del centro de la cuerda (sus mandíbulas)
MADERA_PRENSA = (214, 186, 140)
MADERA_PERCHA = (178, 138, 92)
RAMA_LADOS = 24               # los lados de las ramas del eucalipto de render/blender/utileria.py (`arbol`)
COPA_RAMITAS = (7, (0.3, 0.95), (110.0, 190.0))   # ramitas por rama, dónde salen (a lo largo de la rama) y su largo (d)
COPA_RAMILLETES = (9, (16, 26))   # ramilletes en la mitad de afuera de cada ramita, y hojas en cada uno
HOJA = (20.0, 3.4)            # d: la hoja adulta del eucalipto, larga, angosta y colgante (16 × 2,7 cm)
HOJA_COLOR = ((78, 98, 74), (96, 118, 88), (124, 136, 98))   # su verde gris, de la más oscura a la más clara


def gancho(o, a):
    acero = U.mat("acero-gancho", lambda: material_metal("acero-gancho", GANCHO_ACERO, 0.32))
    return tubo(o["nombre"], o["puntos"], o["r"], [acero], lados=12)


def percha(o, a):
    """La percha de madera de la pañoleta: una barra a lo largo de `puntos`, con las puntas redondas y la veta a lo largo."""
    P, r = np.asarray(o["puntos"], float), o["r"]
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    punta = np.linspace(0.0, r, 12)                 # más puntos en las puntas, para que salgan redondas
    u = np.unique(np.concatenate([punta, np.linspace(r, s[-1] - r, 40), s[-1] - punta]))
    eje = int(np.abs(P[-1] - P[0]).argmax())
    madera = U.mat(f"madera-percha-{eje}", lambda: material_madera_percha(f"madera-percha-{eje}", eje))
    return tubo_de_tela(o["nombre"], np.column_stack([np.interp(u, s, P[:, k]) for k in range(3)]), r, [madera])


def bolsa(o, a):
    """La bolsa de tela: el saco de manta, más chico (nudos/lugares.py le da su perfil), colgada: no aparta el pasto."""
    ob = saco(o, a)
    U.S.excluir.pop()
    return ob


def taza_colgada(o, a):
    """La taza de peltre de render/blender/utileria.py, armada con el pie en el origen y llevada a donde cuelga de su
    asa, ladeada (`matriz`, de nudos/lugares.py). El borde azul sigue en su lugar: va en las coordenadas de la taza."""
    import bpy
    M = _matriz_de(np.asarray(o["matriz"], float)[:3, :3], np.asarray(o["matriz"], float)[:3, 3])
    ob = U.taza({"nombre": o["nombre"], "en": [0.0, 0.0, 0.0], "r": o["r"]}, a)
    asa = bpy.data.objects[o["nombre"] + "-asa"]
    for x in (ob, asa):
        x.matrix_world = M @ x.matrix_basis
    return ob


def _borde_panoleta(nn, X, Y, ancho, alto, larga=True):
    """Lo que hay (d) de un punto de la pañoleta a su orilla más cercana: la de arriba (si `larga`) o una de las dos
    inclinadas (la uv en d: X a lo largo, desde un lado, y Y hacia abajo, desde la cuerda). Afuera del triángulo, menos
    de cero."""
    a = ancho / 2
    u = nn.math("ABSOLUTE", nn.math("SUBTRACT", X, a))
    inclinada = nn.math("MULTIPLY", nn.math("SUBTRACT", nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, nn.math("DIVIDE", u, a)),
                                                                alto), Y), a / math.hypot(a, alto))
    return nn.math("MINIMUM", Y, inclinada) if larga else inclinada


def _en_el_cuadro(nn, u, Y, alto, cuadro):
    """Lo que hay (d) de un punto de la pañoleta al borde de su cuadro blanco (`cuadro`: sus cuatro esquinas, a lo largo desde el
    medio y desde la punta hacia la orilla larga); afuera de él, menos de cero."""
    dentro = None
    for (x0, y0), (x1, y1) in zip(cuadro, [*cuadro[1:], cuadro[0]]):
        l = math.hypot(x1 - x0, y1 - y0)
        dx, dy = (x1 - x0) / l, (y1 - y0) / l
        d = nn.math("SUBTRACT", dx * (alto - y0) + dy * x0, nn.math("ADD", nn.math("MULTIPLY", Y, dx), nn.math("MULTIPLY", u, dy)))
        dentro = d if dentro is None else nn.math("MINIMUM", dentro, d)
    return dentro


def _apagado(rgb, vivo):
    """El color (sRGB, de 0 a 255) en lineal, con solo `vivo` de su saturación: lo demás, el gris de su mismo brillo."""
    c = np.asarray(U.lin(rgb), float)
    g = float(c @ (0.2126, 0.7152, 0.0722))
    return tuple(float(x) for x in g + vivo * (c - g))


def material_ropa(nombre, prenda, rgb, ancho, alto, ribete, cana=None, forma=None, torcida=None):
    """La tela de una prenda, con la uv en d (a lo largo, desde un lado; hacia abajo, desde la cuerda; la toalla y la
    camisa van dobladas encima de la cuerda: la uv va de 0 a dos veces lo que cuelga, con el doblez en medio). Gabriel,
    7 dic: se veía plana y de juguete. Ahora:
    - el color, desteñido a manchas y apagado (`ROPA_VIVO`);
    - sus orillas, como se cosen: la toalla, con sus orillas tejidas y su franja cerca de cada punta, sin rizo; la
      camisa, cortada con su forma (`forma`: el cuerpo y las mangas que bajan desde el hombro), con el dobladillo de
      abajo y de los puños y su doble costura, las sisas y el cuello redondo (más hondo adelante, del lado de +n),
      abierto en las dos capas, con su ribete en canales; la pañoleta, cortada
      derecha en sus orillas inclinadas, con su ribete azul cosido (la torcida, `torcida`: lo ancho de su ribete, solo en
      sus dos lados cortos, y las esquinas de su cuadro blanco); la media, con el puño tejido en canales y el talón
      y la punta reforzados, más oscuros;
    - la foto de su tela (Poly Haven, a su medida): el punto de la camisa y la pañoleta, el rizo de la toalla y el
      punto jaspeado de las medias, con su relieve, su aspereza y cómo varía su color;
    - el relieve: los canales del puño y del cuello, arrugas finas y lo arrugado de la ropa lavada, en todas
      direcciones;
    - el fondo de sus pliegues más oscuro y sus lomos más claros (el atributo `pliegue`), y la camisa, por dentro, a la
      sombra (`adentro`);
    - poco brillo de tela (con más, los colores salían lavados) y la luz que pasa por ella, sumada a la que refleja
      (Gabriel, 7 dic: de lejos, a contraluz, eran recortes de color)."""
    foto, varia, fuerza, rugos, brillo_tela, pasa = ROPA_TELA[prenda]
    lado, media_f, aspera_f = FOTOS_ROPA[foto]
    if prenda == "media":
        lado = 2 * ancho          # un cuadro justo alrededor, para que no se note la costura (el punto, más fino)
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    u = nn.math("SUBTRACT", X, ancho / 2)
    vt = U.vector(nn, nn.math("DIVIDE", X, lado), nn.math("DIVIDE", Y, lado), 0.0)
    mancha = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), 1 / 40.0, 3.0, 0.5)
    # La foto de la tela: cómo varía su color (el hilo, el punto, el rizo), alrededor del color de la prenda.
    gris = nn.nuevo("ShaderNodeRGBToBW")
    nn.l.new(U.imagen(nn, U.textura(ROPA_FOTO.format(foto, "diff")), vt).outputs["Color"], gris.inputs[0])
    tela = nn.math("ADD", 1.0 - varia, nn.math("MULTIPLY", gris.outputs[0], varia / media_f))
    f = nn.math("MULTIPLY", nn.math("ADD", 0.85, nn.math("MULTIPLY", mancha, 0.3)), tela)
    col = U.brillo(nn, _apagado(rgb, ROPA_VIVO.get(prenda, 1.0)), f)
    oscuro = None                 # lo que se oscurece (0 a 1): costuras, dobladillos, refuerzos
    relieve = None                # el alto del relieve propio de la prenda (los canales)
    liso = None                   # 1 donde la tela va lisa, sin el relieve de su foto (las franjas de la toalla)
    queda = None                  # 1 donde hay tela; 0 donde el material la corta

    def sumar(a_, b_):
        return b_ if a_ is None else nn.math("MAXIMUM", a_, b_)

    def costura(d, a0, *lineas):
        """El dobladillo hasta `a0` d de la orilla (d: lo que hay hasta ella) y sus costuras."""
        x = nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, U.suave(nn, d, a0 - 0.1, a0 + 0.1)), 0.12)
        for l_ in lineas:
            x = nn.math("MAXIMUM", x, nn.math("MULTIPLY", U.linea(nn, d, l_, 0.07), 0.35))
        return x

    if prenda == "toalla":
        punta = nn.math("MINIMUM", Y, nn.math("SUBTRACT", 2 * alto, Y))
        orilla = nn.math("MINIMUM", nn.math("MINIMUM", X, nn.math("SUBTRACT", ancho, X)), punta)
        a0, a1, a2 = TOALLA_FRANJAS
        franja = nn.math("MULTIPLY", U.suave(nn, punta, a0 - 0.3, a0 + 0.3),
                         nn.math("SUBTRACT", 1.0, U.suave(nn, punta, a1 - 0.3, a1 + 0.3)))
        franja = nn.math("MAXIMUM", franja, U.linea(nn, punta, a2, 0.4))
        col = U.mezclar(nn, franja, col, U.brillo(nn, col, 0.55))
        liso = nn.math("MAXIMUM", franja, nn.math("SUBTRACT", 1.0, U.suave(nn, orilla, 1.1, 1.3)))
        oscuro = costura(orilla, 1.2, 1.0)
    elif prenda == "camisa":
        # Su forma (nudos/lugares.py, `en_la_manga`): el cuerpo, las mangas que bajan desde el hombro y el cuello.
        cuerpo = forma["cuerpo"] * ancho
        m_largo, m_sisa, m_puno, m_ang = forma["manga"]
        c_ancho, c_frente, c_espalda = forma["cuello"]
        au = nn.math("ABSOLUTE", u)
        baja = nn.math("ABSOLUTE", nn.math("SUBTRACT", Y, alto))
        cx = nn.math("DIVIDE", u, c_ancho * ancho)
        hondo = nn.math("ADD", c_espalda * alto, nn.math("MULTIPLY", nn.math("LESS_THAN", Y, alto),
                                                         (c_frente - c_espalda) * alto))
        cy = nn.math("DIVIDE", nn.math("SUBTRACT", Y, alto), hondo)
        r = nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", cx, cx), nn.math("MULTIPLY", cy, cy)))
        al_borde = nn.math("MULTIPLY", nn.math("SUBTRACT", r, 1.0), hondo)
        banda = nn.math("MULTIPLY", U.suave(nn, al_borde, -0.2, 0.0),
                        nn.math("SUBTRACT", 1.0, U.suave(nn, al_borde, CUELLO_RIBETE, CUELLO_RIBETE + 0.2)))
        oscuro = nn.math("MULTIPLY", banda, 0.12)
        # El ribete, tejido en canales que van de la orilla hacia afuera (con todo liso parecía dibujado).
        canal = nn.math("ADD", 0.5, nn.math("MULTIPLY", nn.math("SINE", nn.math(
            "MULTIPLY", nn.math("ARCTAN2", cy, cx), CUELLO_CANALES)), 0.5))
        relieve = nn.math("MULTIPLY", canal, banda)
        oscuro = sumar(oscuro, nn.math("MULTIPLY", nn.math("MULTIPLY", canal, banda), 0.1))
        oscuro = sumar(oscuro, nn.math("MULTIPLY", U.linea(nn, al_borde, CUELLO_RIBETE + 0.2, 0.06), 0.35))
        # La manga: lo que avanza desde el hombro y lo que baja de su orilla de arriba.
        c_, s_ = math.cos(math.radians(m_ang)), math.sin(math.radians(m_ang))
        x_ = nn.math("SUBTRACT", au, cuerpo)
        a_ = nn.math("ADD", nn.math("MULTIPLY", x_, c_), nn.math("MULTIPLY", baja, s_))
        b_ = nn.math("SUBTRACT", nn.math("MULTIPLY", baja, c_), nn.math("MULTIPLY", x_, s_))
        en_manga = nn.math("MULTIPLY", nn.math("MULTIPLY", nn.math("GREATER_THAN", a_, 0.0), nn.math("LESS_THAN", a_, m_largo)),
                           nn.math("MULTIPLY", nn.math("GREATER_THAN", b_, 0.0), nn.math("LESS_THAN", b_, nn.math(
                               "ADD", m_sisa, nn.math("MULTIPLY", a_, (m_puno - m_sisa) / m_largo)))))
        # Lo que queda: el cuerpo y las mangas, cortados derechos (la malla pasa un poco de sus orillas inclinadas),
        # sin el cuello, abierto en el frente y en la espalda: por él se ve el revés de la espalda y, arriba, lo de
        # atrás (oscurecido y sin abrir, el 7 dic, salía un óvalo de fantasma).
        queda = nn.math("MULTIPLY", nn.math("MAXIMUM", nn.math("LESS_THAN", au, cuerpo), en_manga),
                        nn.math("GREATER_THAN", al_borde, 0.0))
        # Las sisas: la costura de cada manga con el cuerpo, del hombro a la axila.
        sisa = nn.math("MULTIPLY", U.linea(nn, au, cuerpo, 0.08), nn.math("LESS_THAN", baja, forma["axila"]))
        oscuro = sumar(oscuro, nn.math("MULTIPLY", sisa, 0.35))
        abajo = nn.math("MINIMUM", Y, nn.math("SUBTRACT", 2 * alto, Y))
        oscuro = sumar(oscuro, costura(abajo, CAMISA_DOBLADILLO, CAMISA_DOBLADILLO - 0.25, CAMISA_DOBLADILLO - 0.55))
        # Las mangas: lo que sale del cuerpo; su dobladillo, en el puño.
        manga = U.suave(nn, au, cuerpo - 0.1, cuerpo + 0.1)
        al_puno = nn.math("SUBTRACT", m_largo, a_)
        oscuro = sumar(oscuro, nn.math("MULTIPLY", costura(al_puno, CAMISA_DOBLADILLO, CAMISA_DOBLADILLO - 0.3), manga))
    elif prenda == "panoleta":
        al_ribete, cuadro = torcida or (RIBETE_ANCHO, None)
        borde = _borde_panoleta(nn, X, Y, ancho, alto, torcida is None)
        if cuadro:
            dentro = _en_el_cuadro(nn, u, Y, alto, cuadro)
            col = U.mezclar(nn, U.suave(nn, dentro, -0.15, 0.15), col,
                            U.brillo(nn, U.lin(PANOLETA_BLANCO), nn.math("ADD", 0.86, nn.math("MULTIPLY", mancha, 0.22))))
        col = U.mezclar(nn, nn.math("SUBTRACT", 1.0, U.suave(nn, borde, al_ribete - 0.15, al_ribete + 0.15)), col,
                        U.brillo(nn, _apagado(ribete, ROPA_VIVO[prenda]), nn.math("ADD", 0.86, nn.math("MULTIPLY", mancha, 0.22))))
        oscuro = nn.math("MULTIPLY", U.linea(nn, borde, al_ribete + 0.25, 0.06), 0.35)
        oscuro = sumar(oscuro, nn.math("MULTIPLY", U.linea(nn, borde, 0.25, 0.06), 0.3))
        if cuadro:
            oscuro = sumar(oscuro, nn.math("MULTIPLY", U.linea(nn, dentro, 0.25, 0.06), 0.3))
        else:
            queda = nn.math("GREATER_THAN", borde, 0.0)          # la torcida ya viene cortada
    elif prenda == "media":
        # La uv de la media: alrededor, X de 0 a dos veces su ancho (en medio, la orilla de atrás: la del talón); a lo
        # largo, Y desde el puño hasta la punta (`alto`), con el talón en `cana`.
        puno = nn.math("SUBTRACT", 1.0, U.suave(nn, Y, PUNO_MEDIA - 0.3, PUNO_MEDIA + 0.3))
        canal = nn.math("MULTIPLY", nn.math("ADD", 0.5, nn.math("MULTIPLY", nn.math("SINE", nn.math(
            "MULTIPLY", X, 2 * math.pi / MEDIA_CANAL)), 0.5)), puno)
        punto = nn.math("ADD", 0.5, nn.math("MULTIPLY", nn.math("SINE", nn.math("MULTIPLY", X, 2 * math.pi / 0.3)), 0.5))
        relieve = nn.math("MAXIMUM", canal, nn.math("MULTIPLY", punto, 0.4))
        atras = nn.math("SUBTRACT", 1.0, U.suave(nn, nn.math("ABSOLUTE", nn.math("SUBTRACT", X, ancho)), 0.28 * ancho, 0.36 * ancho))
        talon = nn.math("MULTIPLY", atras, nn.math("MULTIPLY", U.suave(nn, Y, cana - 2.5, cana - 1.5),
                                                   nn.math("SUBTRACT", 1.0, U.suave(nn, Y, cana + 6.0, cana + 7.0))))
        dedos = U.suave(nn, Y, alto - 5.5, alto - 4.5)
        oscuro = nn.math("MAXIMUM", nn.math("MULTIPLY", nn.math("MAXIMUM", talon, dedos), 0.35), nn.math("MULTIPLY", puno, 0.12))
    if oscuro is not None:
        col = U.brillo(nn, col, nn.math("SUBTRACT", 1.0, oscuro))
    if prenda in PLIEGUES:
        # Los pliegues (`_pliegues`): el fondo de cada uno, visto del lado de la cámara, más oscuro; sus lomos, más
        # claros.
        k, mas, menos = PLIEGUES[prenda]
        pv = nn.nuevo("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="pliegue")
        punto = nn.nuevo("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        nn.l.new(pv.outputs["Vector"], punto.inputs[0])
        nn.l.new(nn.nuevo("ShaderNodeNewGeometry").outputs["Normal"], punto.inputs[1])
        hondo = nn.math("MULTIPLY", next(x for x in punto.outputs if x.name == "Value"), k)
        f_ = nn.math("SUBTRACT", nn.math("ADD", 1.0, nn.math("MINIMUM", nn.math("MAXIMUM", nn.math("MULTIPLY", hondo, -1.0),
                                                                                         0.0), menos)),
                     nn.math("MINIMUM", nn.math("MAXIMUM", hondo, 0.0), mas))
        col = U.brillo(nn, col, f_)
    if prenda == "camisa":
        # Por dentro (el atributo `adentro`, de `ropa`), a la sombra: es lo que se ve por la abertura del cuello y por
        # debajo. El frente no hace sombra (ver `ropa`), así que el sol daba de lleno en el revés de la espalda.
        ad = nn.nuevo("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="adentro")
        punto = nn.nuevo("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        nn.l.new(ad.outputs["Vector"], punto.inputs[0])
        nn.l.new(nn.nuevo("ShaderNodeNewGeometry").outputs["Normal"], punto.inputs[1])
        reves = U.suave(nn, next(x for x in punto.outputs if x.name == "Value"), 0.0, 0.3)
        col = U.brillo(nn, col, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", reves, CAMISA_REVES)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    rug = U.rojo(nn, U.imagen(nn, U.textura(ROPA_FOTO.format(foto, "rough"), True), vt).outputs["Color"])
    nn.l.new(nn.math("ADD", rugos - aspera_f, rug), bsdf.inputs["Roughness"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    bsdf.inputs["Sheen Weight"].default_value = brillo_tela
    bsdf.inputs["Sheen Roughness"].default_value = 0.8
    nn.l.new(U.brillo(nn, col, 0.8), bsdf.inputs["Sheen Tint"])
    nor = U.imagen(nn, U.textura(ROPA_FOTO.format(foto, "nor_gl"), True), vt).outputs["Color"]
    normal = U.normales(nn, nor, fuerza)
    if liso is not None:
        nn.l.new(nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, liso), fuerza), normal.node.inputs["Strength"])
    arruga = U.ruido_n(nn, U.vector(nn, X, nn.math("MULTIPLY", Y, 0.5), 0.0), ARRUGAS[0], 3.0, 0.55)
    normal = U.relieve(nn, bsdf, arruga, ARRUGAS[1], 1.0, normal).outputs["Normal"]
    # Los quiebres: bandas torcidas a lo largo de lo que cuelga, con la cresta afilada.
    ola = nn.nuevo("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    ola.inputs["Scale"].default_value = 2 * math.pi / (20 * 7.0)
    ola.inputs["Distortion"].default_value = 9.0
    ola.inputs["Detail"].default_value = 3.0
    ola.inputs["Detail Scale"].default_value = 1.5
    nn.l.new(U.vector(nn, X, nn.math("MULTIPLY", Y, 0.3), 0.0), ola.inputs["Vector"])
    quiebre = nn.math("SUBTRACT", 1.0, nn.math("ABSOLUTE", nn.math("SUBTRACT", nn.math("MULTIPLY", ola.outputs["Fac"], 2.0), 1.0)))
    parche = U.suave(nn, U.ruido_n(nn, U.vector(nn, X, Y, 3.7), 1 / 30.0, 2.0, 0.5), 0.48, 0.66)
    quiebre = nn.math("MULTIPLY", quiebre, parche)
    normal = U.relieve(nn, bsdf, quiebre, QUIEBRES[prenda], 0.3, normal).outputs["Normal"]
    if prenda in ARRUGADA:
        # Lo arrugado de la ropa lavada: lomos finos en todas direcciones (más a lo largo de lo que cuelga), que el sol
        # de frente sí marca; las de los quiebres, casi derechas, a esta luz casi no se ven.
        celda, fuerza_a = ARRUGADA[prenda]
        vor = nn.nuevo("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        vor.inputs["Scale"].default_value = 1.0 / celda
        tuerce = U.ruido_n(nn, U.vector(nn, X, Y, 7.3), 1 / 8.0, 2.0, 0.5)
        nn.l.new(U.vector(nn, nn.math("ADD", X, nn.math("MULTIPLY", tuerce, 3.0)), nn.math("MULTIPLY", Y, 0.45), 0.0),
                 vor.inputs["Vector"])
        lomo = nn.math("SUBTRACT", 1.0, U.suave(nn, vor.outputs["Distance"], 0.0, 0.12))
        lomo = nn.math("MULTIPLY", lomo, U.suave(nn, U.ruido_n(nn, U.vector(nn, X, Y, 1.9), 1 / 22.0, 2.0, 0.5), 0.35, 0.6))
        normal = U.relieve(nn, bsdf, lomo, fuerza_a, 0.4, normal).outputs["Normal"]
    grano = U.ruido_n(nn, U.vector(nn, X, Y, 0.0), GRANO[0], 2.0, 0.6)
    normal = U.relieve(nn, bsdf, grano, GRANO[1], 0.05, normal).outputs["Normal"]
    if relieve is not None:
        normal = U.relieve(nn, bsdf, relieve, 0.6, ROPA_RELIEVE[prenda], normal).outputs["Normal"]
    # La luz que pasa, sumada a la que refleja: mezclada, le quitaba luz a la cara que da al sol. La que pasa sale de
    # un color más vivo (ROPA_TRASLUZ): a contraluz, de lejos, la ropa casi negra parecía recortada.
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    gris = nn.nuevo("ShaderNodeHueSaturation")
    gris.inputs["Saturation"].default_value = TRASLUZ_VIVO
    nn.l.new(col, gris.inputs["Color"])
    nn.l.new(U.brillo(nn, gris.outputs["Color"], ROPA_TRASLUZ * pasa), tr.inputs["Color"])
    nn.l.new(normal, tr.inputs["Normal"])
    mez = nn.nuevo("ShaderNodeAddShader")
    nn.l.new(bsdf.outputs["BSDF"], mez.inputs[0])
    nn.l.new(tr.outputs["BSDF"], mez.inputs[1])
    fin = mez.outputs[0]
    if queda is not None:
        corte = nn.nuevo("ShaderNodeMixShader")
        nn.l.new(queda, corte.inputs[0])
        nn.l.new(nn.nuevo("ShaderNodeBsdfTransparent").outputs["BSDF"], corte.inputs[1])
        nn.l.new(fin, corte.inputs[2])
        fin = corte.outputs[0]
    salida = U.salida_de(m)
    nn.l.new(fin, salida.inputs["Surface"])
    for prop, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True),
                      ("thickness_mode", "SLAB"), ("use_thickness_from_shadow", False)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    if "Thickness" in salida.inputs:
        salida.inputs["Thickness"].default_value = 0.0
    return m


def _pliegues(V, F):
    """Lo hondo de cada punto de una tela de cuadriláteros: cuánto se mete respecto de sus vecinos (d), suavizado, por
    su normal: apunta hacia el lado desde el que ese punto es el fondo de un pliegue (al revés, en un lomo). El material
    lo mide contra la normal del lado que ve la cámara."""
    V, F = np.asarray(V, float), np.asarray(F)
    nor = np.zeros_like(V)
    cr = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]])
    for k in range(4):
        np.add.at(nor, F[:, k], cr)
    nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-9)
    E = np.unique(np.sort(np.concatenate([F[:, [k, (k + 1) % 4]] for k in range(4)]), axis=1), axis=0)
    grado = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)

    def vecinos(X):
        s_ = np.zeros_like(X)
        np.add.at(s_, E[:, 0], X[E[:, 1]])
        np.add.at(s_, E[:, 1], X[E[:, 0]])
        return s_ / (grado[:, None] if X.ndim == 2 else grado)
    h = np.sum((vecinos(V) - V) * nor, axis=1)
    for _ in range(2):
        h = 0.5 * h + 0.5 * vecinos(h)
    return h[:, None] * nor


def ropa(o, a):
    """Una prenda del tendedero: la tela que cae de sus prensas (nudos/lugares.py, `malla_ropa`), con su material, lo
    hondo de sus pliegues (`_pliegues`) y, la toalla, su grueso. La camisa va en dos: el frente y la espalda."""
    z = np.load(o["malla"])
    color = tuple(o["color"])
    clave = f"ropa-{o['prenda']}-{color}"
    mt = U.mat(clave, lambda: material_ropa(clave, o["prenda"], color, o["ancho"], o["alto"], tuple(o["ribete"]),
                                            o.get("cana"), o.get("forma")))
    V, F, uv = z["vertices"], z["caras"], z["uv"]
    pliegue = _pliegues(V, F) if o["prenda"] in PLIEGUES else None
    partes, adentro = [(o["nombre"], np.ones(len(F), bool), True)], None
    if o["prenda"] == "camisa":
        # El frente y la espalda, aparte: el frente, del lado del sol, no le hace sombra a la espalda, que a contraluz
        # deja pasar su luz (con la del frente encima, de lejos salía negra). La espalda sí hace la sombra de las dos.
        frente = uv[F][:, :, 1].mean(axis=1) < o["alto"]
        partes = [(o["nombre"], frente, False), (o["nombre"] + "-espalda", ~frente, True)]
        n_ = _unit(np.cross([0.0, 0.0, 1.0], o["w"]))
        adentro = np.where(uv[:, 1] < o["alto"], -1.0, 1.0)[:, None] * n_
    for nombre, cuales, sombra in partes:
        Fp = F[cuales]
        usados = np.unique(Fp)
        nuevo = np.zeros(len(V), np.int32)
        nuevo[usados] = np.arange(len(usados))
        uv_ = uv[usados] if len(uv) == len(V) else uv.reshape(len(F), -1, 2)[cuales].reshape(-1, 2)   # la media: por esquina
        me = U.malla(nombre, V[usados], nuevo[Fp], uv_)
        for at, x in (("pliegue", pliegue), ("adentro", adentro)):
            if x is not None:
                me.attributes.new(at, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", x[usados].astype(np.float32).ravel())
        ob = U.objeto(nombre, me, [mt])
        ob.visible_shadow = sombra
        if o["prenda"] in ROPA_GROSOR:
            s = ob.modifiers.new("grosor", "SOLIDIFY")
            s.thickness = ROPA_GROSOR[o["prenda"]]
            s.offset = 0.0
    return ob


def material_madera_prensa(nombre):
    """La madera clara de las prensas, con la veta a lo largo."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "Object")
    vt = U.vector(nn, nn.math("MULTIPLY", sep.outputs["X"], 0.4), nn.math("MULTIPLY", sep.outputs["Y"], 0.4),
                  nn.math("MULTIPLY", sep.outputs["Z"], 5.0))
    veta = U.ruido_n(nn, vt, 1.0, 3.0, 0.5)
    nn.l.new(U.brillo(nn, U.lin(MADERA_PRENSA), nn.math("ADD", 0.86, nn.math("MULTIPLY", veta, 0.24))),
             bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    return m


def material_madera_percha(nombre, eje):
    """La madera barnizada de la percha, con la veta a lo largo de `eje` (0, 1 o 2)."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "Object")
    veta = U.ruido_n(nn, U.vector(nn, *(nn.math("MULTIPLY", sep.outputs[c], 0.25 if k == eje else 3.0) for k, c in enumerate("XYZ"))),
                     1.0, 3.0, 0.5)
    nn.l.new(U.brillo(nn, U.lin(MADERA_PERCHA), nn.math("ADD", 0.7, nn.math("MULTIPLY", veta, 0.6))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    return m


def caja(nombre, centro, ejes, medias, materiales):
    """Una caja con sus medias `medias` a lo largo de sus tres `ejes` (unitarios), con los cantos apenas redondeados.
    La malla va en el marco de la caja, para que la veta siga su largo (el tercer eje)."""
    V = np.array([(sx * medias[0], sy * medias[1], sz * medias[2]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
    F = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    ob = U.objeto(nombre, U.malla(nombre, V, F, suave_=False), materiales)
    ob.matrix_world = _matriz_de(np.column_stack(ejes), np.asarray(centro, float))
    b = ob.modifiers.new("canto", "BEVEL")
    b.width = min(medias) * 0.35
    b.segments = 2
    return ob


def prensa(o, a):
    """La prensa de ropa de madera: sus dos mitades a los lados de la cuerda, que aprietan con la tela, un poco más
    juntas arriba, y el resorte de alambre: dos vueltas y media entre ellas, a lo ancho, con una pata por fuera de cada
    mitad."""
    largo, ancho, grueso = o["medidas"]
    en, w = np.asarray(o["en"], float), _unit(o["w"])
    Zv = np.array([0.0, 0.0, 1.0])
    n = _unit(np.cross(Zv, w))
    madera = U.mat("madera-prensa", lambda: material_madera_prensa("madera-prensa"))
    acero = U.mat("acero-prensa", lambda: material_metal("acero-prensa", (128, 128, 124), 0.42))
    arriba = {}
    for s in (-1, 1):
        ab = en - PRENSA_BAJA * Zv + s * (PRENSA_ABRE + grueso / 2) * n
        ar = en + (largo - PRENSA_BAJA) * Zv + s * (PRENSA_ABRE + grueso / 2 - 0.3) * n
        eje = _unit(ar - ab)
        caja(f"{o['nombre']}-{'ab'[s > 0]}", (ab + ar) / 2, [w, _unit(np.cross(eje, w)), eje],
             [ancho / 2, grueso / 2, float(np.linalg.norm(ar - ab)) / 2], [madera])
        arriba[s] = ar - 1.2 * eje + s * (grueso / 2 + 0.09) * n
    centro = en + (0.45 * largo - PRENSA_BAJA) * Zv
    q = np.linspace(0.0, 5 * math.pi, 60)
    vueltas = centro + ((q / (5 * math.pi) - 0.5) * 0.6)[:, None] * w + 0.4 * (np.cos(q)[:, None] * n + np.sin(q)[:, None] * Zv)
    P = np.vstack([arriba[1], vueltas, arriba[-1]])
    return tubo(f"{o['nombre']}-resorte", P, 0.08, [acero], lados=8)


def material_hoja(nombre):
    """La hoja del eucalipto: su verde gris, que cambia de un ramillete a otro (el atributo `tinte`), la vena del medio
    más clara, la forma de lanza recortada (la uv: de 0 en el pecíolo a 1 en la punta, y de 0 a 1 a lo ancho) y la luz
    que pasa por ella."""
    m, nn, bsdf = U.principled(nombre)
    _, sep = U.coords(nn, "UV")
    X, Y = sep.outputs["X"], sep.outputs["Y"]
    tinte = U.atributo(nn, "tinte")
    c0, c1, c2 = (U.lin(c) for c in HOJA_COLOR)
    col = U.mezclar(nn, U.suave(nn, tinte, 0.0, 0.55), c0, c1)
    col = U.mezclar(nn, U.suave(nn, tinte, 0.55, 1.0), col, c2)
    col = U.brillo(nn, col, nn.math("ADD", 1.0, nn.math("MULTIPLY", U.linea(nn, Y, 0.5, 0.04), 0.3)))
    nn.l.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Specular IOR Level"].default_value = 0.4
    ancho = nn.math("MULTIPLY", nn.math("POWER", nn.math("SINE", nn.math("MULTIPLY", X, math.pi)), 0.8),
                    nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", X, 0.35)))
    dentro = nn.math("LESS_THAN", nn.math("ABSOLUTE", nn.math("SUBTRACT", Y, 0.5)), nn.math("MULTIPLY", ancho, 0.5))
    tr = nn.nuevo("ShaderNodeBsdfTranslucent")
    nn.l.new(U.brillo(nn, col, 1.2), tr.inputs["Color"])
    mez = nn.nuevo("ShaderNodeMixShader")
    mez.inputs[0].default_value = 0.35
    nn.l.new(bsdf.outputs["BSDF"], mez.inputs[1])
    nn.l.new(tr.outputs["BSDF"], mez.inputs[2])
    corte = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(dentro, corte.inputs[0])
    nn.l.new(nn.nuevo("ShaderNodeBsdfTransparent").outputs["BSDF"], corte.inputs[1])
    nn.l.new(mez.outputs[0], corte.inputs[2])
    nn.l.new(corte.outputs[0], U.salida_de(m).inputs["Surface"])
    for prop, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    return m


def copa(o, a):
    """La copa del eucalipto, en las tres ramas de su árbol (render/blender/utileria.py, `arbol`, ya armado): de la
    parte de afuera de cada rama salen ramitas, que se abren y caen en la punta, y de su mitad de afuera cuelgan los
    ramilletes de hojas, cada hoja una tarjeta en forma de lanza, colgante y un poco torcida."""
    import bpy
    rng = np.random.default_rng((431, 97, o["semilla"]))
    corteza = U.mat("corteza-rama", lambda: U.material_corteza("corteza-rama", False))
    Zv = np.array([0.0, 0.0, 1.0])
    n_ram, (t0, t1), (l0, l1) = COPA_RAMITAS
    n_mil, _ = COPA_RAMILLETES
    hojas = _Hojas(rng)
    ramillete = hojas.ramillete

    k = 0
    while (rama_ := bpy.data.objects.get(f"{o['arbol']}-rama-{k}")) is not None:
        co = np.empty(len(rama_.data.vertices) * 3)
        rama_.data.vertices.foreach_get("co", co)
        anillos = co.reshape(-1, RAMA_LADOS, 3)
        C = anillos.mean(axis=1)
        rad = np.linalg.norm(anillos[:, 0] - C, axis=1)
        for j in range(n_ram):
            i = int(rng.uniform(t0, t1) * (len(C) - 2))
            eje = _unit(C[i + 1] - C[i])
            q = rng.uniform(0, 2 * math.pi)
            u1 = _unit(np.cross(eje, Zv))
            u2 = np.cross(eje, u1)
            d = _unit(0.5 * eje + 0.8 * (math.cos(q) * u1 + math.sin(q) * u2) + 0.3 * Zv)
            L = rng.uniform(l0, l1)
            t = np.linspace(0.0, 1.0, 24)
            Q = C[i] + t[:, None] * L * d - (0.18 * L * t ** 2)[:, None] * Zv
            rr = np.r_[np.interp(t[:-1], [0.0, 1.0], [0.35 * rad[i], 0.25]), 0.05]
            _tubo_de_rama(f"{o['nombre']}-ramita-{k}-{j}", Q, rr, max(rad[i], 1.0), corteza)
            afuera = _unit(d * [1.0, 1.0, 0.0] + 1e-6)
            for s in np.linspace(0.45, 1.0, n_mil):
                ramillete(Q[int(s * 23)] - 2.0 * Zv, afuera)
        ramillete(C[-1], _unit((C[-1] - C[0]) * [1.0, 1.0, 0.0]))
        k += 1
    return hojas.objeto(o["nombre"])


class _Hojas:
    """Las hojas del eucalipto en tarjetas, de a ramilletes: cada hoja, una tarjeta en forma de lanza que cuelga hacia
    abajo y hacia afuera, un poco torcida, del verde de su ramillete (el atributo `tinte`)."""

    def __init__(self, rng):
        self.rng, self.V, self.uv, self.tinte = rng, [], [], []

    def ramillete(self, c, afuera, cuantas=None):
        rng, Zv = self.rng, np.array([0.0, 0.0, 1.0])
        largo, ancho = HOJA
        h0, h1 = COPA_RAMILLETES[1]
        tono = rng.uniform()
        for _ in range(cuantas or int(rng.integers(h0, h1 + 1))):
            p = c + rng.normal(0.0, 4.0, 3)
            d = _unit(-Zv * rng.uniform(0.6, 1.0) + afuera * rng.uniform(-0.1, 0.6) + rng.normal(0.0, 0.3, 3))
            lado = _unit(np.cross(d, rng.normal(0.0, 1.0, 3)))
            self.V.extend([p - lado * ancho / 2, p + lado * ancho / 2, p + d * largo + lado * ancho / 2,
                           p + d * largo - lado * ancho / 2])
            self.uv.extend([(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)])
            self.tinte.extend([float(np.clip(tono + rng.normal(0.0, 0.12), 0.0, 1.0))] * 4)

    def objeto(self, nombre):
        F = np.arange(len(self.V)).reshape(-1, 4)
        me = U.malla(nombre, np.asarray(self.V), F, np.asarray(self.uv), suave_=False)
        U.escribir(me, {"tinte": np.asarray(self.tinte, np.float32)}, ("tinte",))
        return U.objeto(nombre, me, [U.mat("hoja-eucalipto", lambda: material_hoja("hoja-eucalipto"))])


# --- La rama alta de los árboles
RAMA_LOMO = 0.22              # lo que se hincha la rama alrededor de cada nudo, por su radio
RAMA_HOJAS = 2                # ramilletes de hojas en cada ramita de la rama alta, y uno en su punta


def _tubo_nudoso(nombre, P, rad, r_uv, material, nudos=()):
    """Como `_tubo_de_rama`, con el lomo de cada nudo: la rama se hincha hacia donde sale su muñón. `nudos`: (índice del
    anillo, dirección unitaria del muñón, radio del muñón)."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    lados = 32
    aa = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    e, _, _ = _base(T[0])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    V = []
    for k in range(len(P)):
        e = e - T[k] * (e @ T[k])
        e /= np.linalg.norm(e)
        f = np.cross(T[k], e)
        d = np.cos(aa)[:, None] * e + np.sin(aa)[:, None] * f
        r = np.full(lados, rad[k])
        for i, hacia, rn in nudos:
            cerca = math.exp(-((s[k] - s[i]) / (2.2 * rn)) ** 2)
            r = r + RAMA_LOMO * rad[i] * cerca * np.maximum(0.0, d @ hacia) ** 3 + 0.4 * rn * cerca * np.maximum(0.0, d @ hacia) ** 8
        V.append(P[k] + r[:, None] * d)
    F = U.rejilla(len(P), lados)
    uv = U.uv_vuelta(F, lados, np.tile(aa / (2 * math.pi), len(P)), np.repeat(s / (2 * math.pi * r_uv), lados))
    ob = U.objeto(nombre, U.malla(nombre, np.vstack(V), F, uv), [material])
    ob["vuelta"] = 2 * math.pi * r_uv / U.formas.CORTEZA_LADO
    return ob


def rama_alta(o, a):
    """La rama alta de los árboles (nudos/lugares.py, `rama_alta`), con la corteza del eucalipto: empieza en el eje del
    tronco, donde queda tapada, con el cuello que se abre en la corteza; gruesa ahí y cada vez más delgada (su
    `perfil`), recta hasta `b` y con la punta curva; los nudos, con su lomo y su muñón cortado; sus ramitas, y unas
    hojas en las ramitas y en la punta."""
    A_, B_ = np.asarray(o["a"], float), np.asarray(o["b"], float)
    sale = o["sale"]
    w = _unit(B_ - A_)
    recta = float(np.linalg.norm(B_ - A_)) - sale
    punta = np.asarray(o["punta"], float)
    P = np.vstack([A_ + np.linspace(0.0, sale + recta, 130)[:-1, None] * w, punta])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] - sale     # desde la corteza
    perfil = np.asarray(o["perfil"], float)
    rad = np.interp(s, perfil[:, 0], perfil[:, 1])
    rad *= 1 + 0.45 * np.exp(-np.maximum(s, 0.0) / 9.0)          # el cuello, en la corteza del árbol
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Zv = np.array([0.0, 0.0, 1.0])

    def hacia(i, grados):
        arriba = _unit(Zv - (Zv @ T[i]) * T[i])
        lado = np.cross(T[i], arriba)
        if lado[1] < 0:
            lado = -lado
        g = math.radians(grados)
        return math.cos(g) * arriba + math.sin(g) * lado

    nudos = []
    for donde, grados, largo, rn in o["nudos"]:
        i = int(np.argmin(np.abs(s - donde)))
        nudos.append((i, hacia(i, grados), rn))
    corteza = U.mat("corteza-rama", lambda: U.material_corteza("corteza-rama", False))
    P = np.vstack([P, P[-1] + 0.8 * T[-1], P[-1] + 1.4 * T[-1]])
    rad = np.r_[rad, 0.6 * rad[-1], 0.05]
    ob = _tubo_nudoso(o["nombre"], P, rad, perfil[0, 1], corteza, nudos)
    rng = np.random.default_rng((431, 98, len(o["nudos"])))
    # Los muñones: ramitas viejas, cortadas o quebradas, que salen del lomo de cada nudo.
    for k, ((donde, grados, largo, rn), (i, d, _)) in enumerate(zip(o["nudos"], nudos)):
        t_ = np.linspace(0.0, 1.0, 8)
        dd = _unit(d + 0.3 * T[i])
        Q = P[i] + (0.6 * rad[i] + t_ * (largo + 0.4 * rad[i]))[:, None] * dd
        rr = np.r_[np.interp(t_, [0.0, 1.0], [rn * 1.25, rn * 0.8])[:-1], rn * 0.3]
        _tubo_de_rama(f"{o['nombre']}-nudo-{k}", Q, rr, max(rn, 1.0), corteza)
    # Las ramitas de la punta, con hojas.
    hojas = _Hojas(rng)
    for k, (donde, largo, giro, fase) in enumerate(o["ramitas"]):
        i = int(np.argmin(np.abs(s - donde)))
        d = _unit(math.cos(math.radians(40)) * T[i] + math.sin(math.radians(40)) * hacia(i, giro))
        t_ = np.linspace(0.0, 1.0, 24)
        Q = P[i] + t_[:, None] * largo * d + (6.0 * np.sin(math.pi * t_ + fase) * t_)[:, None] * Zv
        rr = np.r_[np.interp(t_[:-1], [0.0, 1.0], [0.45 * rad[i], 0.12]), 0.03]
        _tubo_de_rama(f"{o['nombre']}-ramita-{k}", Q, rr, max(0.45 * rad[i], 1.0), corteza)
        afuera = _unit(d * [1.0, 1.0, 0.0] + 1e-6)
        for t in np.linspace(0.6, 1.0, RAMA_HOJAS):
            hojas.ramillete(Q[int(t * 23)] - 1.5 * Zv, afuera)
    hojas.ramillete(P[-1] - 1.5 * Zv, _unit(T[-1] * [1.0, 1.0, 0.0] + 1e-6))
    hojas.objeto(f"{o['nombre']}-hojas")
    return ob


_tierra = U.tierra


# --- El fogón (Gabriel, 7 dic: «Pedir cambios»; las llamas parecían velas, las brasas una red, la ceniza un disco, los
# troncos sin quemar y la olla, la de cerámica del comedor)
BRASA = ((0.7, 0.05, 0.005), (1.0, 0.26, 0.02), 3.5)   # las brasas: el rojo de lo que apenas brilla, el naranja de lo vivo
                                                    # y su fuerza
QUEMADA = (0.016, 0.014, 0.012)                     # el carbón, casi negro
TOSTADA = (0.055, 0.034, 0.02)                      # la corteza tostada, antes del carbón
CENIZA = ((0.22, 0.212, 0.2), (0.075, 0.072, 0.068), (0.034, 0.029, 0.024))   # la ceniza: la blanca, la gris y la tierra
                                                                          # quemada de alrededor
CENIZA_ALTO = 5.0             # d: lo alto del montón de ceniza en el medio (4 cm)
TIERRA_QUEMADA = 80.0         # d: hasta dónde llega la tierra quemada (en parches, de 74 a 86): todo lo de adentro del
                              # aro, bajo sus piedras (Gabriel, 7 dic: sin pasto ni musgo adentro)
CARBONES = (90, (0.4, 1.4), (6.0, 50.0))   # los carboncitos apagados sobre la ceniza: cuántos, su tamaño y dónde
FUEGO_LUZ = ((1.0, 0.55, 0.25), 5000.0, 12.0)            # la luz del fuego: su color, su fuerza (W) y su radio (d)
BRASAS_LUZ = ((1.0, 0.42, 0.12), 2500.0, 9.0, 7.0)       # la de las brasas, baja: pinta lo de adentro de las piedras; y
                                                         # su alto (d)
FUEGO = ((0.0, (0.0, 0.0, 0.0)), (0.06, (0.35, 0.03, 0.0)), (0.2, (1.0, 0.18, 0.01)), (0.45, (1.0, 0.42, 0.06)),
         (0.7, (1.0, 0.65, 0.22)), (0.9, (1.0, 0.85, 0.55)))
#   el color del fuego simulado por lo que arde en cada punto (`flame`, de 0 a casi 1): rojo oscuro y transparente en
#   las puntas que se rompen, naranja, y claro en el centro, que es lo más caliente
FUEGO_BRILLO = 40.0           # lo que brilla el fuego donde más arde (va con lo que arde a la 1,5: las orillas
                              # se apagan pronto), por metro que lo atraviesa la vista
HUMO = ((0.42, 0.42, 0.44), 20.0)   # el humo simulado: su color y su densidad, por metro y por la del cálculo
OLLA_METAL = (0.36, 0.36, 0.37)                          # el aluminio de la olla, gris mate
HOLLIN = (0.012, 0.011, 0.01)                            # el hollín
BRONCE = (0.3, 0.17, 0.08)                               # el metal quemado, entre el hollín y lo limpio
AGUA = (0.03, 0.05, 0.05)                                # el agua del balde, vista desde arriba


def _antes(bsdf, k):
    """Lo que entra en la entrada k del material: su enlace o su valor."""
    x = bsdf.inputs[k]
    if x.links:
        return x.links[0].from_socket
    return U.c4(x.default_value) if k == "Base Color" else x.default_value


def _quemar(m, tuesta=(0.2, 0.4), carbon=(0.38, 0.52), brilla=(0.9, 1.0)):
    """Quema la punta de adentro de un pedazo de leña, según el atributo `quema` de cada vértice (de 0 en la punta de
    afuera a 1 en la de adentro): de `tuesta`, la corteza se tuesta, café muy oscura; de `carbon`, es carbón negro con su
    brillo de plata, partido en cuadros hondos (como piel de lagarto, más largos en la vuelta que a lo largo), con
    manchas de ceniza blanca hacia la punta; en la punta (`brilla`), sus grietas brillan. (Con la z del objeto por un
    atributo del objeto no se quemaba.)"""
    nn = U.N(m.node_tree)
    bsdf = next(x for x in m.node_tree.nodes if x.bl_idname == "ShaderNodeBsdfPrincipled")
    tc, sep = U.coords(nn, "Object")
    s = U.atributo(nn, "quema")
    ruido = U.ruido_n(nn, tc.outputs["Object"], 0.35, 3.0, 0.6)
    s = nn.math("ADD", s, nn.math("MULTIPLY", nn.math("SUBTRACT", ruido, 0.5), 0.2))
    ft, fc = U.suave(nn, s, *tuesta), U.suave(nn, s, *carbon)
    vor = nn.nuevo("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    vor.inputs["Scale"].default_value = 0.5
    tuerce = U.ruido_n(nn, tc.outputs["Object"], 0.6, 2.0, 0.5)
    nn.l.new(U.vector(nn, nn.math("ADD", sep.outputs["X"], nn.math("MULTIPLY", tuerce, 1.2)),
                      nn.math("ADD", sep.outputs["Y"], nn.math("MULTIPLY", tuerce, 1.2)),
                      nn.math("MULTIPLY", sep.outputs["Z"], 1.5)), vor.inputs["Vector"])
    grieta = nn.math("SUBTRACT", 1.0, U.suave(nn, vor.outputs["Distance"], 0.0, 0.035))
    lomo = U.suave(nn, vor.outputs["Distance"], 0.035, 0.25)
    fino = U.ruido_n(nn, tc.outputs["Object"], 3.0, 3.0, 0.6)
    carbon_ = U.brillo(nn, QUEMADA, nn.math("MULTIPLY", nn.math("ADD", 0.6, nn.math("MULTIPLY", fino, 0.8)),
                                            nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", grieta, 0.7))))
    ceniza = nn.math("MULTIPLY", U.suave(nn, nn.math("ADD", U.ruido_n(nn, tc.outputs["Object"], 0.8, 3.0, 0.6),
                                                     nn.math("MULTIPLY", nn.math("SUBTRACT", s, 0.75), 0.8)),
                                         0.55, 0.68), nn.math("MULTIPLY", fc, lomo))
    color = U.mezclar(nn, nn.math("MULTIPLY", ft, 0.9), _antes(bsdf, "Base Color"),
                      U.brillo(nn, TOSTADA, nn.math("ADD", 0.6, nn.math("MULTIPLY", ruido, 0.8))))
    color = U.mezclar(nn, fc, color, carbon_)
    color = U.mezclar(nn, ceniza, color, CENIZA[0])
    nn.l.new(color, bsdf.inputs["Base Color"])
    rug = _antes(bsdf, "Roughness")
    quemado = nn.math("ADD", 0.78, nn.math("MULTIPLY", grieta, 0.2))
    nn.l.new(nn.math("ADD", nn.math("MULTIPLY", rug, nn.math("SUBTRACT", 1.0, fc)), nn.math("MULTIPLY", quemado, fc)),
             bsdf.inputs["Roughness"])
    normal = bsdf.inputs["Normal"].links[0].from_socket if bsdf.inputs["Normal"].links else None
    alto = nn.math("MULTIPLY", nn.math("SUBTRACT", nn.math("ADD", lomo, nn.math("MULTIPLY", fino, 0.2)), grieta), fc)
    U.relieve(nn, bsdf, alto, 0.6, 0.25, normal)
    brillo_ = nn.math("MULTIPLY", nn.math("MULTIPLY", U.suave(nn, s, *brilla), grieta), U.suave(nn, ruido, 0.45, 0.7))
    nn.poner(bsdf.inputs["Emission Color"], U.c4(BRASA[0]))
    nn.l.new(nn.math("MULTIPLY", brillo_, BRASA[2] * 0.5), bsdf.inputs["Emission Strength"])
    return m


def lena_fogon(o, a):
    """La leña del fuego, en estrella: cada pedazo con la corteza de la leña y sus testas, con la punta de adentro
    quemada (`_quemar`) y comida por el fuego: se adelgaza y se vuelve despareja hacia la punta."""
    corteza = U.mat("corteza-quemada", lambda: _quemar(material_corteza_lena("corteza-quemada")))
    testa = U.mat("testa-quemada", lambda: _quemar(material_testa("testa-quemada")))
    ob = None
    for k, p in enumerate(o["pedazos"]):
        A_, B_ = np.asarray(p["a"], float), np.asarray(p["b"], float)
        largo = float(np.linalg.norm(B_ - A_))
        ob = con_corteza(f"{o['nombre']}-{k}", p["r"], p["r"], largo, p["semilla"])
        ob.data.materials[0], ob.data.materials[1] = corteza, testa
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        q = np.clip(co[:, 2] / largo, 0.0, 1.0)
        ang = np.arctan2(co[:, 1], co[:, 0])
        come = np.clip((q - 0.7) / 0.3, 0.0, 1.0)
        come = come * come * (3 - 2 * come)
        roto = 1 + 0.35 * (np.sin(3 * ang + 1.7 * k) * 0.5 + np.sin(5 * ang + co[:, 2] * 0.6 + k) * 0.5)
        co[:, :2] *= (1 - 0.42 * come * roto)[:, None]
        ob.data.vertices.foreach_set("co", co.ravel())
        ob.data.update()
        U.escribir(ob.data, {"quema": q}, ("quema",))
        U.parar(ob, A_, B_)
    U.S.excluir.append((0.0, 0.0, max(np.hypot(*p["a"][:2]) for p in o["pedazos"]) + 6.0))
    return ob


def _esfera(r, lados=10, filas=7):
    q = np.linspace(-0.5 * math.pi, 0.5 * math.pi, filas)
    return U.torno([(max(r * math.cos(x), 0.01), r * math.sin(x)) for x in q], lados)


def _terron(s, rng):
    """Un terrón de carbón de tamaño s: una esfera aplastada y abollada (la abolladura sigue la dirección de cada
    vértice: los polos no se abren)."""
    V, F, _ = _esfera(s, 9, 7)
    d = V / np.maximum(np.linalg.norm(V, axis=1), 1e-9)[:, None]
    f = rng.normal(0.0, 2.5, (3, 3))
    ab = 1 + 0.22 * np.sin(d @ f[0] + rng.uniform(0, 6)) + 0.12 * np.sin(d @ f[1] * 2 + rng.uniform(0, 6))
    V = V * ab[:, None] * [1.0, rng.uniform(0.6, 1.0), rng.uniform(0.45, 0.75)]
    return V, F


def material_brasa(nombre):
    """Las brasas: carbón casi negro, con su costra y ceniza gris encima, que brilla por manchas, de rojo apagado a
    naranja vivo, según su `brillo` (un atributo de cada brasa; con 0, carbón apagado)."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    p = tc.outputs["Object"]
    br = U.atributo(nn, "brillo")
    n1 = U.ruido_n(nn, p, 0.8, 4.0, 0.6)
    n2 = U.ruido_n(nn, p, 2.6, 3.0, 0.55)
    vivo = nn.math("MULTIPLY", U.suave(nn, nn.math("ADD", n1, nn.math("MULTIPLY", nn.math("SUBTRACT", br, 0.5), 0.5)),
                                       0.4, 0.62), br)
    calor = nn.math("MULTIPLY", vivo, nn.math("ADD", 0.7, nn.math("MULTIPLY", n2, 0.6)))
    ceniza = nn.math("MULTIPLY", U.suave(nn, n2, 0.58, 0.7), nn.math("SUBTRACT", 1.0, vivo))
    col = U.brillo(nn, QUEMADA, nn.math("ADD", 0.6, nn.math("MULTIPLY", n2, 0.8)))
    nn.l.new(U.mezclar(nn, nn.math("MULTIPLY", ceniza, 0.8), col, CENIZA[1]), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    nn.l.new(nn.rampa(calor, [(0.0, BRASA[0]), (1.0, BRASA[1])]), bsdf.inputs["Emission Color"])
    nn.l.new(nn.math("MULTIPLY", calor, BRASA[2]), bsdf.inputs["Emission Strength"])
    U.relieve(nn, bsdf, n2, 0.6, 0.2)
    return m


def material_ceniza(nombre):
    """La ceniza: casi blanca donde ya se quemó todo y gris en manchas, con motas de carbón, y la tierra quemada,
    oscura, desde su orilla (el atributo `orilla`, de 0 en el medio a 1 en la orilla de la ceniza); mate, en polvo y
    con sus grumos. En el medio, bajo las brasas, brilla apenas por los huecos (el atributo `calor`)."""
    m, nn, bsdf = U.principled(nombre)
    tc, _ = U.coords(nn, "Object")
    p = tc.outputs["Object"]
    f = U.ruido_n(nn, p, 0.12, 4.0, 0.65)
    g = U.ruido_n(nn, p, 0.8, 3.0, 0.6)
    polvo = U.ruido_n(nn, p, 6.0, 2.0, 0.5)
    col = U.mezclar(nn, U.suave(nn, nn.math("ADD", f, nn.math("MULTIPLY", g, 0.35)), 0.42, 0.72), CENIZA[0], CENIZA[1])
    vor = nn.nuevo("ShaderNodeTexVoronoi", feature="F1")
    vor.inputs["Scale"].default_value = 0.9
    nn.l.new(p, vor.inputs["Vector"])
    mota = nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, U.suave(nn, vor.outputs["Distance"], 0.05, 0.2)),
                   U.suave(nn, U.rojo(nn, vor.outputs["Color"]), 0.45, 0.47))
    col = U.mezclar(nn, mota, col, QUEMADA)
    orilla = U.suave(nn, nn.math("ADD", U.atributo(nn, "orilla"), nn.math("MULTIPLY", nn.math("SUBTRACT", g, 0.5), 0.5)),
                     0.75, 1.1)
    # La tierra quemada, de grano grueso y con piedritas.
    grano = nn.nuevo("ShaderNodeTexVoronoi", feature="F1")
    grano.inputs["Scale"].default_value = 2.5
    nn.l.new(p, grano.inputs["Vector"])
    piedrita = nn.math("SUBTRACT", 1.0, U.suave(nn, grano.outputs["Distance"], 0.0, 0.32))
    tierra = U.brillo(nn, CENIZA[2], nn.math("MULTIPLY", nn.math("ADD", 0.55, nn.math("MULTIPLY", f, 0.9)),
                                             nn.math("ADD", 0.7, nn.math("MULTIPLY", U.rojo(nn, grano.outputs["Color"]), 0.7))))
    suelta = nn.math("MULTIPLY", U.suave(nn, nn.math("ADD", U.ruido_n(nn, p, 0.3, 3.0, 0.6),
                                                     nn.math("MULTIPLY", polvo, 0.15)), 0.55, 0.72), 0.7)
    tierra = U.mezclar(nn, suelta, tierra, CENIZA[1])
    col = U.mezclar(nn, orilla, col, tierra)
    nn.l.new(U.brillo(nn, col, nn.math("ADD", 0.9, nn.math("MULTIPLY", polvo, 0.2))), bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    calor = nn.math("MULTIPLY", U.atributo(nn, "calor"), U.suave(nn, g, 0.55, 0.75))
    nn.l.new(nn.rampa(calor, [(0.0, BRASA[0]), (1.0, BRASA[1])]), bsdf.inputs["Emission Color"])
    nn.l.new(nn.math("MULTIPLY", calor, BRASA[2] * 0.6), bsdf.inputs["Emission Strength"])
    U.relieve(nn, bsdf, nn.math("ADD", nn.math("ADD", g, nn.math("MULTIPLY", polvo, 0.3)),
                                nn.math("MULTIPLY", piedrita, nn.math("MULTIPLY", orilla, 0.6))), 0.7, 0.4)
    return m


def material_fuego(nombre):
    """El fuego y el humo simulados (render/blender/fuego.py), en un volumen: el humo, gris, de la densidad del
    cálculo; el fuego, que brilla con el color de lo que arde en cada punto (`FUEGO`) y más donde más arde."""
    m, nn, bsdf = U.principled(nombre)
    m.node_tree.nodes.remove(bsdf)
    llama = U.atributo(nn, "flame")
    vol = nn.nuevo("ShaderNodeVolumePrincipled")
    color, densidad = HUMO
    vol.inputs["Color"].default_value = U.c4(color)
    vol.inputs["Density"].default_value = densidad          # por la del atributo `density`
    nn.l.new(nn.rampa(llama, [(x, c) for x, c in FUEGO]), vol.inputs["Emission Color"])
    nn.l.new(nn.math("MULTIPLY", nn.math("POWER", llama, 1.5), FUEGO_BRILLO), vol.inputs["Emission Strength"])
    nn.l.new(vol.outputs[0], U.salida_de(m).inputs["Volume"])
    return m


def fuego(o, a):
    """El fuego: el montón de ceniza (con sus grumos) y la tierra quemada, que llega bajo las piedras del aro y se
    hunde en parches; las brasas (terrones de carbón con su brillo) y los carboncitos apagados encima; el fuego y el
    humo simulados con Mantaflow (Gabriel, 7 dic: «Simulación de fuego»), el último cuadro que calculó
    render/blender/fuego.py (`vdb`, en metros, con la esquina de su dominio en `vdb_en`), y su luz, naranja, con la de
    las brasas, baja."""
    cx, cy, cz = o["centro"]
    r = float(o["ceniza"])
    rng = np.random.default_rng(o.get("semilla", 7))
    sem = int(rng.integers(1 << 30))

    def borde(t):
        return 1.0 + 0.07 * np.sin(3 * t + 1.0) + 0.05 * np.sin(7 * t + 2.0) + 0.03 * np.sin(13 * t + 0.5)

    def monton(x, y):
        """Lo alto de la ceniza en (x, y), relativo al centro del fuego, y lo que va de 0 en el medio a 1 en la orilla
        de la ceniza. Afuera, la tierra quemada, apenas sobre la tierra, y en su orilla se hunde."""
        rr = np.hypot(x, y) / (r * borde(np.arctan2(y, x)))
        perfil = np.clip(1.0 - rr * rr, 0.0, None) ** 1.3
        grumos = U.ruido(x, y, sem, ((0.15, 1.0), (0.4, 0.5), (1.1, 0.25)))
        parches = U.ruido(x, y, sem + 1, ((0.12, 1.0), (0.35, 0.5), (0.8, 0.3)))
        hunde = np.clip((np.hypot(x, y) - TIERRA_QUEMADA * (1 + 0.07 * parches)) / 2.0, 0.0, 1.0)
        return (CENIZA_ALTO * perfil + 0.4 * CENIZA_ALTO * grumos * np.clip(perfil * 3, 0.0, 1.0)
                + 0.08 + 0.25 * np.clip(grumos, 0.0, None) - 0.5 * hunde), rr

    nr, nt = 64, 144
    rr_, tt = np.meshgrid(np.linspace(1.15 * TIERRA_QUEMADA / r, 0.0, nr), np.linspace(0.0, 2 * math.pi, nt,
                                                                                     endpoint=False), indexing="ij")
    X = (rr_ * r * borde(tt) * np.cos(tt)).ravel()
    Y = (rr_ * r * borde(tt) * np.sin(tt)).ravel()
    Zc, orilla = monton(X, Y)
    me = U.malla("ceniza", np.column_stack([X + cx, Y + cy, Zc]), U.rejilla(nr, nt))
    U.escribir(me, {"orilla": np.clip(orilla, 0.0, 4.0), "calor": np.clip(1.0 - orilla / 0.35, 0.0, 1.0)},
               ("orilla", "calor"))
    ceniza = U.objeto(f"{o['nombre']}-ceniza", me, [U.mat("ceniza", lambda: material_ceniza("ceniza"))])
    # Las brasas y los carboncitos, sobre la ceniza.
    Vs, Fs, brillos = [], [], []

    def terron(x, y, z, s, giro, br, largo=1.0):
        Vb, Fb = _terron(s, rng)
        Vb[:, 0] *= largo
        c, sn = math.cos(giro), math.sin(giro)
        Vb = Vb @ np.array([[c, -sn, 0.0], [sn, c, 0.0], [0.0, 0.0, 1.0]]).T + [cx + x, cy + y, z]
        Fs.append(np.asarray(Fb) + sum(len(v) for v in Vs))
        Vs.append(Vb)
        brillos.append(np.full(len(Vb), br, np.float32))

    for x, y, z, s, giro, br in o["brasas"]:
        terron(x, y, z + float(monton(x, y)[0]), s, giro, br)
    n, (s0, s1), (d0, d1) = CARBONES
    for _ in range(n):
        d, q = rng.uniform(d0, d1), rng.uniform(0, 2 * math.pi)
        x, y, s = d * math.cos(q), d * math.sin(q), rng.uniform(s0, s1)
        terron(x, y, float(monton(x, y)[0]) + 0.2 * s, s, rng.uniform(0, 2 * math.pi), 0.0, rng.uniform(1.0, 2.6))
    me = U.malla(f"{o['nombre']}-brasas", np.vstack(Vs), np.vstack(Fs))
    U.escribir(me, {"brillo": np.concatenate(brillos)}, ("brillo",))
    U.objeto(f"{o['nombre']}-brasas", me, [U.mat("brasa", lambda: material_brasa("brasa"))])
    # El fuego y el humo, simulados: un volumen con el OpenVDB, en metros (la escala, 125), con el centro de su primera
    # celda donde va.
    if not o.get("vdb"):
        raise RuntimeError("falta el fuego calculado del fogón: python -m nudos fuego")
    vol = U.bpy.data.volumes.new(f"{o['nombre']}-fuego")
    vol.filepath = o["vdb"]
    vol.grids.load()
    celda = next(g for g in vol.grids if g.name == "flame").matrix_object[0][0]
    vol.materials.append(U.mat("fuego", lambda: material_fuego("fuego")))
    llamas = U.bpy.data.objects.new(f"{o['nombre']}-fuego", vol)
    U.bpy.context.scene.collection.objects.link(llamas)
    llamas.location = [x + 62.5 * celda for x in o["vdb_en"]]
    llamas.scale = (125.0, 125.0, 125.0)
    escena = U.bpy.context.scene
    for prop, valor in (("volumetric_end", 3000.0), ("volumetric_start", 5.0), ("volumetric_tile_size", "4"),
                        ("volumetric_samples", 96)):
        if hasattr(escena.eevee, prop):
            setattr(escena.eevee, prop, valor)
    for nombre_, (color, energia, radio), donde in ((f"{o['nombre']}-luz", FUEGO_LUZ, tuple(o["luz"])),
                                                     (f"{o['nombre']}-luz-brasas", BRASAS_LUZ[:3],
                                                      (cx, cy, BRASAS_LUZ[3]))):
        luz = U.bpy.data.lights.new(nombre_, "POINT")
        luz.color, luz.energy, luz.shadow_soft_size = color, energia, radio
        ob = U.bpy.data.objects.new(nombre_, luz)
        U.bpy.context.scene.collection.objects.link(ob)
        ob.location = donde
    U.S.excluir.append((cx, cy, 1.1 * TIERRA_QUEMADA))
    return ceniza


def cadena(o, a):
    """La cadena: cada eslabón, un alambre cerrado a lo largo de su línea del centro; todos en una malla."""
    Vs, Fs = [], []
    for P in o["eslabones"]:
        P = np.asarray(P, float)
        V, F = _tubo(np.vstack([P, P[:1]]), o["r"], 8)
        Fs.append(np.asarray(F) + sum(len(v) for v in Vs))
        Vs.append(V)
    acero = U.mat("acero-gancho", lambda: material_metal("acero-gancho", GANCHO_ACERO, 0.32))
    return U.objeto(o["nombre"], U.malla(o["nombre"], np.vstack(Vs), np.vstack(Fs)), [acero])


def material_olla_tiznada(nombre, hasta, adentro=True):
    """La olla de metal tiznada por el fuego (Gabriel, 7 dic: la de cerámica con llamas pintadas no va): aluminio gris
    mate, con el hollín negro y en polvo que sube por fuera desde el fondo, en manchas y chorreones, hasta `hasta` (m,
    en la malla del modelo), y entre los dos el metal quemado, color bronce; por dentro, limpia y algo más oscura
    (`adentro`: lo de dentro es lo que mira hacia el eje). Las coordenadas, las del modelo (m)."""
    m, nn, bsdf = U.principled(nombre)
    tc, sep = U.coords(nn, "Object")
    X, Y, Z = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    geo = nn.nuevo("ShaderNodeNewGeometry")
    vt = nn.nuevo("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
    nn.l.new(geo.outputs["Normal"], vt.inputs["Vector"])
    ns = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(vt.outputs["Vector"], ns.inputs[0])
    if adentro:
        # Lo de afuera mira lejos del eje o hacia abajo (el fondo); lo de adentro, hacia el eje o hacia arriba.
        largo_n = nn.nuevo("ShaderNodeVectorMath", operation="LENGTH")
        nn.l.new(vt.outputs["Vector"], largo_n.inputs[0])
        r_ = nn.math("MAXIMUM", nn.math("SQRT", nn.math("ADD", nn.math("MULTIPLY", X, X), nn.math("MULTIPLY", Y, Y))), 1e-4)
        radial = nn.math("DIVIDE", nn.math("ADD", nn.math("MULTIPLY", ns.outputs["X"], X),
                                           nn.math("MULTIPLY", ns.outputs["Y"], Y)), r_)
        cara = nn.math("DIVIDE", nn.math("SUBTRACT", radial, ns.outputs["Z"]), nn.math("MAXIMUM", largo_n.outputs["Value"], 1e-6))
        afuera = U.suave(nn, cara, -0.15, 0.15)
    else:
        afuera = 1.0
    chorreo = U.ruido_n(nn, U.vector(nn, nn.math("MULTIPLY", X, 40.0), nn.math("MULTIPLY", Y, 40.0),
                                     nn.math("MULTIPLY", Z, 5.0)), 1.0, 4.0, 0.6)
    manchas = U.ruido_n(nn, tc.outputs["Object"], 25.0, 3.0, 0.55)
    fino = U.ruido_n(nn, tc.outputs["Object"], 400.0, 2.0, 0.5)
    alto = nn.math("ADD", Z, nn.math("ADD", nn.math("MULTIPLY", nn.math("SUBTRACT", chorreo, 0.5), 0.05),
                                     nn.math("MULTIPLY", nn.math("SUBTRACT", manchas, 0.5), 0.02)))
    hollin = nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, U.suave(nn, alto, *hasta)), afuera)
    humo = nn.math("MULTIPLY", nn.math("MULTIPLY", U.suave(nn, chorreo, 0.45, 0.8), 0.55), afuera)
    hollin = nn.math("MAXIMUM", hollin, humo)
    quemado = nn.math("MULTIPLY", nn.math("MULTIPLY", U.suave(nn, alto, hasta[0], hasta[1]),
                                          nn.math("SUBTRACT", 1.0, U.suave(nn, alto, hasta[1], hasta[1] + 0.035))), afuera)
    metal = U.brillo(nn, OLLA_METAL, nn.math("ADD", nn.math("SUBTRACT", 0.65, nn.math("MULTIPLY", afuera, -0.3)),
                                             nn.math("MULTIPLY", manchas, 0.25)))
    col = U.mezclar(nn, nn.math("MULTIPLY", quemado, 0.6), metal, BRONCE)
    col = U.mezclar(nn, hollin, col, U.brillo(nn, HOLLIN, nn.math("ADD", 0.7, nn.math("MULTIPLY", fino, 0.6))))
    nn.l.new(col, bsdf.inputs["Base Color"])
    nn.l.new(nn.math("MULTIPLY", nn.math("SUBTRACT", 1.0, hollin), 0.5), bsdf.inputs["Specular IOR Level"])
    nn.l.new(nn.math("SUBTRACT", 1.0, hollin), bsdf.inputs["Metallic"])
    nn.l.new(nn.math("ADD", nn.math("MULTIPLY", nn.math("ADD", 0.52, nn.math("MULTIPLY", manchas, 0.2)),
                                    nn.math("SUBTRACT", 1.0, hollin)), nn.math("MULTIPLY", hollin, 0.92)),
             bsdf.inputs["Roughness"])
    U.relieve(nn, bsdf, nn.math("ADD", nn.math("MULTIPLY", fino, hollin), nn.math("MULTIPLY", manchas, 0.3)), 0.4, 0.15)
    return m


def _olla(o, parte):
    """Una parte del modelo de la olla (`pot_enamel_01`): su cuerpo o su tapa, a la escala de su radio, girada `giro`
    grados (sus asas, a lo largo de su x), con su origen en `en`. Va de metal tiznado (`material_olla_tiznada`), no con
    el esmalte del modelo: el cuerpo, con el hollín hasta media altura; la tapa, apenas en su orilla."""
    esc = o["r"] / U.OLLA_R * 125.0
    T = (U.Matrix.Translation(U.Vector(o["en"])) @ U.Matrix.Rotation(math.radians(o.get("giro", 0.0)), 4, "Z")
         @ U.Matrix.Scale(esc, 4))
    if parte == "tapa":
        metal = U.mat("tapa-tiznada", lambda: material_olla_tiznada("tapa-tiznada", (0.128, 0.142), False))
    else:
        metal = U.mat("olla-tiznada", lambda: material_olla_tiznada("olla-tiznada", (0.05, 0.11)))
    ob = None
    for nombre, src in U.modelo(U.OLLA).items():
        if ("lid" in nombre) != (parte == "tapa"):
            continue
        ob = src.copy()
        U.bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = T @ src.matrix_world
        for ranura in ob.material_slots:
            ranura.link = "OBJECT"
            ranura.material = metal
    return ob


def olla_colgada(o, a):
    """La olla de metal colgada: el cuerpo del modelo, sin la tapa."""
    return _olla(o, "cuerpo")


def tapa(o, a):
    """La tapa de la olla, apoyada en la tierra: lo de abajo de la tapa está a 0,129 m del origen del modelo."""
    esc = o["r"] / U.OLLA_R * 125.0
    en = list(o["en"])
    en[2] -= 0.129 * esc
    ob = _olla({**o, "en": en}, "tapa")
    U.S.excluir.append((o["en"][0], o["en"][1], 0.0902 * esc + 1.0))
    return ob


def piedra_suelta(o, a):
    """Una piedra de `rock_moss_set_01` en la tierra; el pasto no crece debajo."""
    ob = piedra(o["nombre"], o["cual"], o["en"], o["escala"], o["giro"])
    U.S.excluir.append((o["en"][0], o["en"][1], 125.0 * o["escala"] * 1.4))
    return ob


def material_agua(nombre):
    """El agua quieta de un balde, vista desde arriba: oscura, con el reflejo del cielo."""
    m, nn, bsdf = U.principled(nombre)
    bsdf.inputs["Base Color"].default_value = U.c4(AGUA)
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    bsdf.inputs["IOR"].default_value = 1.33
    return m


# --- El arroyo
LECHO = "texturas/river_small_rocks/river_small_rocks_{}_2k.jpg"
LECHO_LADO = 125.0            # d: lo que mide un cuadro de la foto del lecho (1 m)
LECHO_CAJA = 0.3              # la foto del lecho se proyecta de frente en cada pared de la barranca (en caja, con
                              # este borde suave), no desde arriba: desde arriba se estiraba en lo empinado
LECHO_MOJADO = (8.0, 0.5, 0.2)    # d: hasta dónde sube lo mojado sobre el agua; y cuánto se oscurece y se alisa ahí.
                                  # Más lisa, de lejos la orilla mojada reflejaba el cielo: una raya pálida junto al agua
LECHO_HONDO = ((0.3, 0.4, 0.33), 32.0, 0.7, 12.0)   # lo que el agua tiñe el lecho (verdoso y más oscuro: la luz del
                                                   # sol llega a él por el agua, y el agua se la come) y a qué hondo
                                                   # del agua llega a tanto (d); la tierra de la orilla bajo el agua,
                                                   # también, y más oscura (lodo mojado), ya a este hondo: con el
                                                   # tinte del lecho, el musgo bajo el agua se veía seco. Más claro,
                                                   # de lejos el lecho se veía a través del agua como piedrilla
                                                   # pálida
LECHO_SECO = 2.0              # d bajo el agua: de aquí para abajo, el lecho no brilla
LECHO_HASTA = (-15.0, -8.0, 3.0, 0.03)   # d sobre el agua (bajo ella, negativo): las piedritas del lecho llegan enteras
                                         # hasta aquí y se acaban aquí; esa línea sube y baja tanto, con un ruido de
                                         # esta escala (por d). Más arriba, la orilla es de tierra con musgo, también
                                         # bajo el agua: con las piedritas hasta sobre el agua, la orilla del fondo se
                                         # leía como un muro de piedra
ORILLA = "texturas/brown_mud_leaves_01/brown_mud_leaves_01_{}_2k.jpg"   # la tierra de la orilla, con musgo y plantitas
ORILLA_LADO = 162.5           # d: lo que mide un cuadro de la foto de la orilla (1,3 m)
AGUA_ARROYO = ((0.68, 0.74, 0.68), (0.018, 0.028, 0.018), 32.0)   # el agua del arroyo: lo que deja pasar (algo
                                                                  # verdoso), el color de lo turbio (verde oliva
                                                                  # oscuro) y en cuánto camino por el agua lo turbio
                                                                  # tapa el lecho en 1 − 1/e (d): clara en la orilla,
                                                                  # oscura en el medio y más mirada de lado. Más clara,
                                                                  # de lejos el lecho se veía gris a través del agua
AGUA_REFLEJO = (1.33, 0.04, 0.05)   # el agua refleja como el agua (su índice), casi como un espejo, y al menos tanto:
                                     # desde arriba, con lo que refleja el agua de veras (el 2 %), no se veía su
                                     # superficie
AGUA_TAPADO = (0.2, 0.25)     # lo que refleja el agua donde la orilla o el puente le tapan el cielo (`cielo_del_agua`):
                              # su tierra y su madera, más oscuras que el cielo; y lo que dejan ver del cielo bajo los
                              # árboles del lugar (en la foto del fondo): de lejos, con el cielo bajo entero, el agua se
                              # veía como una franja lechosa
ONDAS = ((0.022, 0.6, 2.5), (0.09, 0.35, 1.4), (0.35, 0.03, 1.0))
#   las ondas del agua, de la grande a la chica: su escala (por d), su alto (d) y cuánto se alargan a lo largo del cauce.
#   Suaves, las de la corriente: las dos grandes, el doble y el triple de las de antes, con las que el agua, vista desde
#   arriba, casi no se veía; la chica, igual: más alta, de lejos el agua brillaba como escarcha
ONDAS_CAMBIAN = 0.25          # lo que cambian las ondas mientras avanzan, por segundo
ONDAS_LEJOS = (150.0, 450.0, 0.12)   # d: de lejos las ondas no se distinguen: entre estas distancias de la cámara se
                                     # aplanan y el reflejo se hace así de áspero. Si no, cada onda reflejaba otra
                                     # altura de la foto del lugar (árboles o cielo) y de lejos el agua salía granulada,
                                     # como un camino de piedrilla
CAUCES = set()                # los lugares del lote que llevan el cauce del arroyo (`escenas_del_lote`)


def con_cauce(base):
    """`escenas.relieve` con el cauce del arroyo (nudos/lugares.py, `hondo_del_cauce`) en los lugares de CAUCES: así la
    malla de la tierra, el césped y lo que se apoya siguen el cauce, sin tocar nudos/escenas.py."""
    def relieve(clave, objetos, alto, x, y):
        z = base(clave, objetos, alto, x, y)
        return z + NL.hondo_del_cauce(x, y) if clave in CAUCES else z
    return relieve


def _fotos_en_caja(nn, m, ruta, lado, tc, sep, desfase):
    """Los cuatro mapas de una foto de Poly Haven (color, relieve, aspereza y altura), tomados en dos lugares mezclados
    por un ruido (`U.doble`) y proyectados en caja (LECHO_CAJA): de frente en cada pared, sin estirarse en lo empinado."""
    x_, y_, z_ = sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]
    va = U.vector(nn, *(nn.math("DIVIDE", s, lado) for s in (x_, y_, z_)))
    vb = U.vector(nn, *(nn.math("ADD", nn.math("DIVIDE", s, lado), d + desfase) for s, d in ((x_, 0.37), (y_, 0.61), (z_, 0.23))))
    mez = U.suave(nn, U.ruido_n(nn, tc.outputs["Object"], 0.006, 2.0, 0.5), 0.42, 0.58)
    imgs = {k: U.textura(ruta.format(k), k != "diff") for k in ("diff", "nor_gl", "rough", "disp")}
    habia = {n.name for n in m.node_tree.nodes}
    fotos = [U.doble(nn, imgs[k], va, vb, mez) for k in ("diff", "nor_gl", "rough", "disp")]
    for n in m.node_tree.nodes:
        if n.name not in habia and n.type == "TEX_IMAGE":
            n.projection, n.projection_blend = "BOX", LECHO_CAJA
    return fotos


def lecho(ob):
    """El cauce del arroyo, en el material de la tierra de `ob`, donde la malla baja con él (su atributo «cauce»): abajo,
    en lo mojado, las piedritas de la foto de `river_small_rocks`, teñidas por el agua según lo hondo; en la orilla, sobre
    el agua, la tierra con musgo de `brown_mud_leaves_01`, más oscura junto al agua. La línea entre las dos sube y baja
    (LECHO_HASTA). Arriba, donde la orilla llega al pasto, queda la tierra del lugar. La pared del tazón usa el mismo
    material, sin ese atributo: ahí no cambia."""
    me = ob.data
    V = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    f = np.clip((-NL.hondo_del_cauce(V[:, 0], V[:, 1]) - 0.3) / 2.7, 0.0, 1.0)
    U.escribir(me, {"cauce": f * f * (3 - 2 * f)}, ("cauce",))
    m = me.materials[0]
    nn = U.N(m.node_tree)
    salida = U.salida_de(m)
    antes = salida.inputs["Surface"].links[0].from_socket
    tc, sep = U.coords(nn, "Object")
    z_ = sep.outputs["Z"]
    sube, oscuro, liso = LECHO_MOJADO
    mojado = U.suave(nn, nn.math("SUBTRACT", NL.AGUA_Z + sube, z_), 0.0, sube)
    # Las piedritas, abajo.
    bsdf = nn.nuevo("ShaderNodeBsdfPrincipled")
    dif, nor, rug, alt = _fotos_en_caja(nn, m, LECHO, LECHO_LADO, tc, sep, 0.0)
    tinte, hondo, lodo, hondo_t = LECHO_HONDO
    bajo = U.suave(nn, nn.math("SUBTRACT", NL.AGUA_Z, z_), 0.0, hondo)
    col = U.brillo(nn, dif, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", mojado, oscuro)))
    col = U.mezclar(nn, bajo, col, U.multiplicar(nn, col, tinte))
    nn.l.new(col, bsdf.inputs["Base Color"])
    nn.l.new(nn.math("MULTIPLY", U.rojo(nn, rug), nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", mojado, liso))),
             bsdf.inputs["Roughness"])
    U.relieve(nn, bsdf, U.rojo(nn, alt), 0.6, 0.8, U.normales(nn, nor))
    # Bajo el agua, las piedritas no brillan con el sol: el brillo es del agua.
    nn.l.new(nn.math("MULTIPLY", 0.5, nn.math("SUBTRACT", 1.0, U.suave(nn, nn.math("SUBTRACT", NL.AGUA_Z, z_), 0.0,
                                                                        LECHO_SECO))),
             bsdf.inputs["Specular IOR Level"])
    # La tierra de la orilla, encima.
    tierra = nn.nuevo("ShaderNodeBsdfPrincipled")
    dif_t, nor_t, rug_t, alt_t = _fotos_en_caja(nn, m, ORILLA, ORILLA_LADO, tc, sep, 0.5)
    col_t = U.brillo(nn, dif_t, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", mojado, oscuro)))
    bajo_t = U.suave(nn, nn.math("SUBTRACT", NL.AGUA_Z, z_), 0.0, hondo_t)
    nn.l.new(U.mezclar(nn, bajo_t, col_t, U.multiplicar(nn, col_t, tuple(lodo * c for c in tinte))),
             tierra.inputs["Base Color"])   # bajo el agua
    nn.l.new(nn.math("MULTIPLY", U.rojo(nn, rug_t), nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", mojado, liso))),
             tierra.inputs["Roughness"])
    U.relieve(nn, tierra, U.rojo(nn, alt_t), 0.6, 0.8, U.normales(nn, nor_t))
    lleno, nada, cuanto, escala = LECHO_HASTA
    linea = nn.math("ADD", nn.math("SUBTRACT", z_, NL.AGUA_Z),
                    nn.math("MULTIPLY", nn.math("SUBTRACT", U.ruido_n(nn, tc.outputs["Object"], escala, 3.0, 0.6), 0.5), 2 * cuanto))
    piedritas = nn.math("SUBTRACT", 1.0, U.suave(nn, linea, lleno, nada))
    cauce = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(piedritas, cauce.inputs[0])
    nn.l.new(tierra.outputs["BSDF"], cauce.inputs[1])
    nn.l.new(bsdf.outputs["BSDF"], cauce.inputs[2])
    mz = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(U.atributo(nn, "cauce"), mz.inputs[0])
    nn.l.new(antes, mz.inputs[1])
    nn.l.new(cauce.outputs[0], mz.inputs[2])
    nn.l.new(mz.outputs[0], salida.inputs["Surface"])


def _incoming_z(nn):
    """La z de la dirección hacia la cámara (`Incoming`): el seno de la altura de la vista sobre el agua."""
    vista = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(nn.nuevo("ShaderNodeNewGeometry").outputs["Incoming"], vista.inputs[0])
    return vista.outputs["Z"]


def _cos_en_el_agua(nn):
    """El coseno del rayo de la vista (`Incoming`) ya quebrado por el agua (AGUA_REFLEJO), no menos de 0,3: el camino de
    la vista por el agua hasta lo que está a un hondo h bajo ella es h sobre él."""
    ior = AGUA_REFLEJO[0]
    cos_i = nn.math("ABSOLUTE", _incoming_z(nn))
    cos_t = nn.math("SQRT", nn.math("SUBTRACT", 1.0, nn.math("DIVIDE", nn.math("SUBTRACT", 1.0,
                                                                                 nn.math("MULTIPLY", cos_i, cos_i)),
                                                                 ior * ior)))
    return nn.math("MAXIMUM", cos_t, 0.3)


def material_agua_arroyo(nombre, corre):
    """El agua del arroyo: deja ver el lecho y refleja el cielo de lado (Fresnel), menos donde la orilla o el puente se lo
    tapan (`cielo_del_agua`, AGUA_TAPADO), turbia según lo que la vista anda por ella hasta el lecho (AGUA_ARROYO: clara
    en la orilla, oscura en el medio y más de lado), con ondas
    que avanzan a lo largo del cauce a `corre` d por segundo (la uv de la cinta va en d: a lo largo y a lo ancho) y
    cambian mientras avanzan. Sin trazado de rayos también: es transparencia, no refracción."""
    m, nn, bsdf = U.principled(nombre)
    salida = U.salida_de(m)
    m.node_tree.nodes.remove(bsdf)
    ior, rugos, minimo = AGUA_REFLEJO
    deja, turbio, lejos = AGUA_ARROYO
    # Lo turbio: el camino de la vista por el agua hasta el lecho (lo hondo de la malla, `malla_agua`, sobre el coseno
    # del rayo ya quebrado por el agua), y lo que ese camino tapa del lecho.
    camino = nn.math("DIVIDE", U.atributo(nn, "hondo"), _cos_en_el_agua(nn))
    tapa = nn.math("SUBTRACT", 1.0, nn.math("EXPONENT", nn.math("DIVIDE", camino, -lejos)))
    reloj = nn.nuevo("ShaderNodeValue")
    d = reloj.outputs[0].driver_add("default_value").driver
    d.type = "SCRIPTED"
    d.expression = f"frame / {float(U.asp.FPS)}"
    t = reloj.outputs[0]
    sep = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(nn.nuevo("ShaderNodeTexCoord").outputs["UV"], sep.inputs[0])
    u = nn.math("SUBTRACT", sep.outputs["X"], nn.math("MULTIPLY", t, corre))
    v = sep.outputs["Y"]
    alto = None
    for k, (escala, cuanto, alarga) in enumerate(ONDAS):
        vec = U.vector(nn, nn.math("MULTIPLY", u, escala / alarga), nn.math("MULTIPLY", v, escala),
                       nn.math("ADD", nn.math("MULTIPLY", t, ONDAS_CAMBIAN), 7.3 * k))
        h = nn.math("MULTIPLY", nn.math("SUBTRACT", U.ruido_n(nn, vec, 1.0, 3.0, 0.5), 0.5), cuanto)
        alto = h if alto is None else nn.math("ADD", alto, h)
    bump = nn.nuevo("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 1.0
    nn.l.new(alto, bump.inputs["Height"])
    d0, d1, aspera = ONDAS_LEJOS
    lejos_ = U.suave(nn, nn.nuevo("ShaderNodeCameraData").outputs["View Distance"], d0, d1)
    nn.l.new(nn.math("SUBTRACT", 1.0, lejos_), bump.inputs["Strength"])
    fresnel = nn.nuevo("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = ior
    nn.l.new(bump.outputs["Normal"], fresnel.inputs["Normal"])
    pasa = nn.nuevo("ShaderNodeBsdfTransparent")
    pasa.inputs["Color"].default_value = U.c4(deja)
    brillo = nn.nuevo("ShaderNodeBsdfGlossy")
    nn.l.new(nn.math("ADD", rugos, nn.math("MULTIPLY", lejos_, aspera)), brillo.inputs["Roughness"])
    nn.l.new(bump.outputs["Normal"], brillo.inputs["Normal"])
    # El reflejo: lo que el agua ve del cielo a la altura de la vista (de lejos, las alturas bajas; de cerca, las altas;
    # `cielo_del_agua`); donde la orilla o el puente lo tapan, refleja lo de ellos, más oscuro (AGUA_TAPADO).
    cos_i = nn.math("ABSOLUTE", _incoming_z(nn))
    de_arriba = U.suave(nn, cos_i, math.sin(math.radians(20.0)), math.sin(math.radians(40.0)))
    tapado, arboles = AGUA_TAPADO
    bajo = nn.math("MULTIPLY", U.atributo(nn, "cielo_bajo"), arboles)
    cielo = nn.math("ADD", bajo, nn.math("MULTIPLY", de_arriba, nn.math("SUBTRACT", U.atributo(nn, "cielo_alto"), bajo)))
    ve = nn.math("ADD", tapado, nn.math("MULTIPLY", 1.0 - tapado, cielo))
    g = nn.nuevo("ShaderNodeCombineColor")
    for s in g.inputs[:3]:
        nn.poner(s, ve)
    nn.l.new(g.outputs[0], brillo.inputs["Color"])
    # Lo turbio está en el agua, no en su superficie: sin las ondas. Con ellas, el sol bajo lo aclaraba y lo oscurecía
    # onda por onda, y de lejos el agua se veía gris y granulada, como un camino de piedrilla.
    lodo = nn.nuevo("ShaderNodeBsdfDiffuse")
    lodo.inputs["Color"].default_value = U.c4(turbio)
    a = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(tapa, a.inputs[0])
    nn.l.new(pasa.outputs[0], a.inputs[1])
    nn.l.new(lodo.outputs[0], a.inputs[2])
    b = nn.nuevo("ShaderNodeMixShader")
    nn.l.new(nn.math("ADD", minimo, nn.math("MULTIPLY", 1.0 - minimo, fresnel.outputs[0])), b.inputs[0])
    nn.l.new(a.outputs[0], b.inputs[1])
    nn.l.new(brillo.outputs[0], b.inputs[2])
    nn.l.new(b.outputs[0], salida.inputs["Surface"])
    for prop, val in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    return m


def agua_arroyo(o, a):
    """El agua del arroyo: la cinta de nudos/lugares.py (`malla_agua`), con lo hondo en cada vértice, que no da sombra
    en el lecho."""
    z = np.load(o["malla"])
    me = U.malla(o["nombre"], z["vertices"], z["caras"], z["uv"])
    claves = ("hondo", "cielo_bajo", "cielo_alto")
    U.escribir(me, {k: z[k] for k in claves}, claves)
    ob = U.objeto(o["nombre"], me,
                  [U.mat("agua-arroyo", lambda: material_agua_arroyo("agua-arroyo", float(o["corre"])))])
    ob.visible_shadow = False
    return ob


def tierra(escena, a, lugar, carpeta):
    """La tierra de render/blender/utileria.py, con la pared del tazón toda foto. Esa pared usa el material de la tierra
    sin su atributo `lejos`, así que su pie, hasta 1,3 m de alto, salía como tierra iluminada con el detalle del pasto:
    se veía como una franja de matas cortada, donde se junta con la tierra (en el asta de lejos, el 6 dic). Va aquí y no
    allá porque aquel archivo está en la huella de «En la práctica». En el arroyo, también el lecho (`lecho`)."""
    ob = _tierra(escena, a, lugar, carpeta)
    import bpy
    f = bpy.data.objects.get("fondo")
    if f is not None and "lejos" not in f.data.attributes:
        U.escribir(f.data, {"lejos": np.ones(len(f.data.vertices), np.float32)}, ("lejos",))
    if lugar["clave"] in CAUCES:
        lecho(ob)
    return ob


U.tierra = tierra


def al_suelo_del_cauce(f):
    """`f` (las plantas o las hojas de render/blender/utileria.py), con lo que reparte bajado a la orilla del cauce: esos
    puntos van a la altura del suelo sin el cauce, y en la orilla quedaban en el aire. El pasto ya sigue el cauce
    (`con_cauce`). Solo cambia sus objetos de puntos: las plantillas tienen caras."""
    def con_cauce_(a, lugar):
        import bpy
        habia = {o.name for o in bpy.data.objects}
        out = f(a, lugar)
        if lugar["clave"] in CAUCES:
            for ob in bpy.data.objects:
                me = ob.data
                if ob.name in habia or ob.type != "MESH" or len(me.polygons) or not len(me.vertices):
                    continue
                V = np.empty(len(me.vertices) * 3, np.float32)
                me.vertices.foreach_get("co", V)
                V = V.reshape(-1, 3)
                V[:, 2] += NL.hondo_del_cauce(V[:, 0], V[:, 1]).astype(np.float32)
                me.vertices.foreach_set("co", V.ravel())
                me.update()
        return out
    return con_cauce_


PEZ_COLOR = ((0.66, 0.67, 0.64), (0.56, 0.58, 0.55), (0.08, 0.085, 0.04), (0.7, 0.58, 0.32))
#   la sardina: la panza blanca, los costados de plata, el lomo oliva oscuro y las aletas amarillentas. Desde arriba se
#   ve la raya oscura del lomo junto a la plata del costado: así se distingue sobre las piedritas del lecho. Con lo que el
#   agua las aclara (`material_pez`), la plata llega a 0,85: más clara, se veía blanca y plana, como pegada
PEZ_BRILLO = (0.7, 0.28, 0.2, 0.55)   # lo metálico de los costados y del lomo, su aspereza y lo que se ve de las aletas
PEZ_LOMO = (0.3, 0.72)                # dónde pasa el costado al lomo (`lomo`, de la panza, −1, al lomo, 1), poco a poco


def material_pez(nombre):
    """La sardina (los atributos de `nudos.lugares.malla_pez`): el lomo oliva oscuro, los costados de plata, la panza
    blanca, las dos manchas negras, el ojo negro y las aletas amarillentas, que dejan ver a través. El agua
    (`material_agua_arroyo`) le pone encima lo turbio de todo su hondo hasta el lecho, pero la sardina nada más arriba:
    su color va aclarado en lo que ese turbio de más la oscurece, exp((hondo − el suyo) / (cos · lejos)), así se ve como
    con el agua que de veras tiene encima."""
    m, nn, bsdf = U.principled(nombre)
    panza, plata, lomo_c, aleta_c = PEZ_COLOR
    metal, rugos, metal_lomo, se_ve = PEZ_BRILLO
    lomo, aleta = U.atributo(nn, "lomo"), U.atributo(nn, "aleta")
    costado = U.suave(nn, lomo, -0.6, -0.1)
    arriba = U.suave(nn, lomo, *PEZ_LOMO)
    col = U.mezclar(nn, arriba, U.mezclar(nn, costado, panza, plata), lomo_c)
    col = U.brillo(nn, col, nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", 0.9, U.atributo(nn, "mancha"))))
    col = U.mezclar(nn, U.suave(nn, U.atributo(nn, "ojo"), 0.35, 0.5), col, (0.01, 0.01, 0.01))
    col = U.mezclar(nn, aleta, col, U.brillo(nn, aleta_c, nn.math("SUBTRACT", 1.0, nn.math(
        "MULTIPLY", 0.8, U.atributo(nn, "mancha")))))
    donde = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(nn.nuevo("ShaderNodeNewGeometry").outputs["Position"], donde.inputs[0])
    suyo = nn.math("MAXIMUM", nn.math("SUBTRACT", NL.AGUA_Z, donde.outputs["Z"]), 0.0)
    de_mas = nn.math("MAXIMUM", nn.math("SUBTRACT", U.atributo(nn, "hondo"), suyo), 0.0)
    aclara = nn.math("EXPONENT", nn.math("DIVIDE", de_mas, nn.math("MULTIPLY", _cos_en_el_agua(nn), AGUA_ARROYO[2])))
    g = nn.nuevo("ShaderNodeCombineColor")
    for s in g.inputs[:3]:
        nn.poner(s, aclara)
    x = nn.nuevo("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", clamp_result=True)
    x.inputs[0].default_value = 1.0
    nn.poner(nn.entrada(x, "A", "RGBA"), col)
    nn.poner(nn.entrada(x, "B", "RGBA"), g.outputs[0])
    col = nn.salida(x, "Result", "RGBA")
    nn.l.new(col, bsdf.inputs["Base Color"])
    cuerpo = nn.math("SUBTRACT", 1.0, aleta)
    nn.l.new(nn.math("MULTIPLY", cuerpo, nn.math("ADD", metal, nn.math("MULTIPLY", arriba, metal_lomo - metal))),
             bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = rugos
    nn.l.new(nn.math("SUBTRACT", 1.0, nn.math("MULTIPLY", aleta, 1.0 - se_ve)), bsdf.inputs["Alpha"])
    for prop, val in (("surface_render_method", "DITHERED"), ("use_backface_culling", False)):
        if hasattr(m, prop):
            setattr(m, prop, val)
    return m


def peces(o, a):
    """El cardumen de sardinas del arroyo: las mallas de nudos/lugares.py (`malla_peces`), con sus atributos."""
    z = np.load(o["malla"])
    me = U.malla(o["nombre"], z["vertices"], z["caras"])
    claves = ("lomo", "aleta", "ojo", "mancha", "hondo")
    U.escribir(me, {k: z[k] for k in claves}, claves)
    return U.objeto(o["nombre"], me, [U.mat("pez", lambda: material_pez("pez"))])


PLANTA_LUZ = 0.3                 # la luz que pasa a través de las hojas de las plantas de la orilla
PLANTA_INCLINA = 0.06            # radianes: lo que se inclina cada una, al azar


def plantas_orilla(o, a):
    """Las plantas de las orillas del arroyo (nudos/lugares.py, `plantas_del_arroyo`): por cada modelo, sus variantes
    de plantilla, con su opacidad (`U.material_planta`), y una copia en cada lugar (`U.esparcir`)."""
    por = {}
    for cual, x, y, z, giro, e, k in o["plantas"]:
        por.setdefault(cual, []).append((x, y, z, giro, e, k))
    rng = np.random.default_rng((431, 89))
    ob = None
    for cual, ps in sorted(por.items()):
        obs = U.plantillas(cual, "2k", (), U.material_planta(cual, "2k", PLANTA_LUZ))
        P = np.array(ps, float)
        n = len(P)
        inclina = rng.uniform(-PLANTA_INCLINA, PLANTA_INCLINA, (n, 2))
        giro = np.column_stack([inclina, np.radians(P[:, 3])])
        ob = U.esparcir("orilla-" + cual, obs, {"pos": P[:, :3].astype(np.float32), "giro": giro.astype(np.float32),
                                                "tam": P[:, 4].astype(np.float32),
                                                "cual": (P[:, 5].astype(int) % len(obs)).astype(np.int32)})
    return ob


U.plantas = al_suelo_del_cauce(U.plantas)
U.hojas = al_suelo_del_cauce(U.hojas)


U.CONSTRUYE.update({"farol": farol, "modelo": modelo, "mosqueton": mosqueton, "asa": asa, "balde": balde, "saco": saco,
                    "tienda": tienda, "estaca": estaca, "anilla": anilla, "tronco": tronco, "rama": rama,
                    "atado": atado, "pila": pila, "lona-pila": lona_pila, "cancamo": cancamo, "roldana": roldana,
                    "cornamusa": cornamusa, "destorcedor": destorcedor, "bandera": bandera, "gancho": gancho,
                    "bolsa": bolsa, "taza-colgada": taza_colgada, "ropa": ropa, "prensa": prensa, "copa": copa,
                    "cadena": cadena, "olla-colgada": olla_colgada, "tapa": tapa, "lena-fogon": lena_fogon,
                    "fuego": fuego, "piedra": piedra_suelta, "toldo-quieto": toldo_quieto, "agua-arroyo": agua_arroyo,
                    "peces": peces, "plantas-orilla": plantas_orilla, "colchoneta": colchoneta,
                    "panoleta-enrollada": panoleta_enrollada, "percha": percha})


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
        if L.get("cauce"):
            CAUCES.add(L["clave"])
    if CAUCES:
        U.formas.relieve = con_cauce(U.formas.relieve)


if __name__ == "__main__":
    escenas_del_lote()
    U.main()
