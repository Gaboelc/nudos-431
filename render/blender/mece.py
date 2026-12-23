"""El pasto que se mece con el viento, en cualquier lugar (Gabriel, 23 dic; tasks/t/prueba-pasto.md). Corre dentro de Blender 5.2,
sin interfaz, y lo llaman nudos/escenas33/dibujo.py, en las escenas con viento, y nudos/prueba_pasto.py:

    blender --background --factory-startup --python render/blender/mece.py -- --lote <lote.json>

El lote es el de render/blender/lugares.py. Con «mece» en un lugar (nudos/mece33.py, `poner`) su pasto cercano se mece, y cada
cuadro dice en «mece» cuál de los mapas lleva; sin él, todo sale como con lugares.py. Lleva los ajustes y la luz de los 33
(video_ajustes.py y luz_practica.py), que también pide el lote.

**No se guarda una malla por cuadro:** cada brizna lleva una sola vez su raíz, cuánto cede y su fase, y el material la dobla en
la tarjeta (el desplazamiento de verdad de EEVEE). En cada cuadro cambian solo la imagen de 64 × 64 con el doblez de cada lugar
(`Mece.mapa`, que llega ya calculado en un archivo: el viento necesita lo que Blender no trae) y el reloj del vaivén. La cuenta de los nodos es la de `mece.doblar`.

Solo se tocan los materiales del pasto (el césped, las matas de `grass_bermuda_01` y las de los atlas de briznas): el suelo, la
tierra, las hojas caídas y las demás plantas se quedan como están. Va aparte para no cambiar la huella de ningún video.
"""
from __future__ import annotations

import math
import os
import sys
from types import SimpleNamespace

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lugares as LG  # noqa: E402
import luz_practica  # noqa: E402,F401  (la luz de relleno y el pasto sin brillo)
import por_partes  # noqa: E402
import video_ajustes  # noqa: E402,F401  (pone en aspecto.motor el que lee «sin_temblor»)
from nudos import mece as M  # noqa: E402

U = LG.U
N = U.N
_cesped, _esparcir, _armar, _dibujar = U.formas.cesped, U.esparcir, U.armar, U.seg.dibujar
_franja, FRANJA = luz_practica._franja, U.formas.FRANJA
VA: dict = {}          # lo del lugar que se arma: el movimiento, lo que no se toca, lo de cada celda, el mapa y los relojes


def cesped(clave, objetos, alto):
    """El césped de siempre, y lo que hace falta para moverlo, guardado por celda. Las celdas salen iguales y en el mismo orden:
    los números de más viajan pegados al color."""
    ven = {tuple(c) for c in U.S.lugar.get("celdas", ())}           # las que salen en la toma (prueba_pasto.celdas)

    def sale(v, f):
        return not ven or tuple(np.floor(v[f[0, 0], :2] / 160.0).astype(int)) in ven

    if not VA:
        yield from (x for x in _cesped(clave, objetos, alto) if sale(x[1], x[2]))
        return
    F = U.formas
    partes = F.matas(clave, F.MIRAN[clave], F.estorbos(objetos))
    for nivel, V, caras, tono in F.briznas(clave, partes, lambda x, y: F.relieve(clave, objetos, alto, x, y)):
        d = M.briznas(nivel, V, VA["estorbos"], VA["mece"].parejo or M.CEDE)
        d["cede"][~M.alcanza(d["raiz"][:, :2], VA["mece"].focos, VA["mece"].lejos)] = 0.0
        junto = np.column_stack([tono, d["raiz"], d["cede"], d["fase"]]).astype(np.float32)
        for v, f, j in F.en_celdas(V, caras, junto):
            if not sale(v, f):
                continue
            VA["celdas"].append(j[:, 3:].copy())
            yield nivel, v, f, j[:, :3]


def esparcir(nombre, plantillas, puntos):
    """Las copias de siempre; las matas de pasto llevan además cuánto cede cada una y, con el movimiento parejo, también las
    plantas sueltas."""
    parejo = VA["mece"].parejo if VA else None
    cede = VA and (nombre == "pasto" or (parejo and nombre.startswith("planta-")))
    alcances = [U.donde.medidas([v.co for v in p.data.vertices]) for p in plantillas] if cede else None
    ob = _esparcir(nombre, plantillas, puntos)
    if alcances and ob is not None:
        ob.data.attributes.new("cede", "FLOAT", "POINT").data.foreach_set("value", M.matas(
            puntos, alcances, VA["estorbos"], parejo, 0 if nombre == "pasto" else sum(nombre.encode())))
        ob.data.update()
        VA["matas"] |= {m for p in plantillas for m in p.data.materials if m is not None}
    return ob


# --------------------------------------------------------------------------
# El doblez, en los nodos del material
# --------------------------------------------------------------------------
def desplazar(m, copia: bool) -> None:
    """El material `m` dobla cada brizna alrededor de su raíz. `copia`: es de las matas, que van una por punto."""
    mv = VA["mece"]
    nn = N(m.node_tree)
    geo = nn.nuevo("ShaderNodeNewGeometry").outputs["Position"]

    def dato(clave, de):
        return nn.nuevo("ShaderNodeAttribute", attribute_type=de, attribute_name=clave)

    def numero(x):
        return next(s for s in x.outputs if s.name in ("Fac", "Factor"))

    if copia:
        info = nn.nuevo("ShaderNodeObjectInfo")
        raiz = info.outputs["Location"]
        z = nn.nuevo("ShaderNodeSeparateXYZ")
        nn.l.new(geo, z.inputs[0])
        alto = nn.math("MAXIMUM", nn.math("DIVIDE", z.outputs["Z"], M.ALTO_MATA), 0.0)
        if not mv.parejo:                                # el tope del movimiento parejo ya va en `cede` (mece.matas)
            alto = nn.math("MINIMUM", alto, M.CEDE[1])
        cede = nn.math("MULTIPLY", numero(dato("cede", "INSTANCER")), alto)
        fase = nn.math("MULTIPLY", info.outputs["Random"], 2 * M.DESFASA)
    else:
        raiz = dato("raiz", "GEOMETRY").outputs["Vector"]
        cede, fase = numero(dato("cede", "GEOMETRY")), numero(dato("fase", "GEOMETRY"))
    # El doblez de ese lugar: rojo, hacia x; verde, hacia y.
    sep = nn.nuevo("ShaderNodeSeparateXYZ")
    nn.l.new(raiz, sep.inputs[0])
    uv = nn.nuevo("ShaderNodeCombineXYZ")
    for eje in "XY":                                     # el foco va con la cámara, cuadro por cuadro
        foco = nn.nuevo("ShaderNodeValue")
        VA["focos"].append(("XY".index(eje), foco.outputs[0]))
        nn.l.new(nn.math("ADD", nn.math("DIVIDE", nn.math("SUBTRACT", sep.outputs[eje], foco.outputs[0]), 2 * mv.lejos), 0.5), uv.inputs[eje])
    if copia:
        fase = nn.math("ADD", fase, nn.math("ADD", nn.math("MULTIPLY", sep.outputs["X"], M.ONDA[0]), nn.math("MULTIPLY", sep.outputs["Y"], M.ONDA[1])))
    tex = nn.nuevo("ShaderNodeTexImage", interpolation="Cubic", extension="EXTEND")
    tex.image = VA["imagen"]
    nn.l.new(uv.outputs[0], tex.inputs["Vector"])
    rg = nn.nuevo("ShaderNodeSeparateColor")
    nn.l.new(tex.outputs["Color"], rg.inputs[0])
    dx, dy = rg.outputs["Red"], rg.outputs["Green"]
    # El eje de giro, acostado y de través al viento; el ángulo, el doblez por lo que cede y su vaivén.
    eje = nn.nuevo("ShaderNodeCombineXYZ")
    nn.l.new(nn.math("MULTIPLY", dy, -1.0), eje.inputs["X"])
    nn.l.new(dx, eje.inputs["Y"])
    largo = nn.nuevo("ShaderNodeVectorMath", operation="LENGTH")
    nn.l.new(eje.outputs[0], largo.inputs[0])
    reloj = nn.nuevo("ShaderNodeValue")
    VA["relojes"].append(reloj.outputs[0])
    vaiven = nn.math("ADD", 1.0, nn.math("MULTIPLY", nn.math("SINE", nn.math("ADD", reloj.outputs[0], fase)), M.VAIVEN))
    gira = nn.nuevo("ShaderNodeVectorRotate", rotation_type="AXIS_ANGLE")
    nn.l.new(geo, gira.inputs["Vector"])
    nn.l.new(raiz, gira.inputs["Center"])
    nn.l.new(eje.outputs[0], gira.inputs["Axis"])
    nn.l.new(nn.math("MULTIPLY", nn.math("MULTIPLY", largo.outputs["Value"], cede), vaiven), gira.inputs["Angle"])
    corre = nn.nuevo("ShaderNodeVectorMath", operation="SUBTRACT")
    nn.l.new(gira.outputs[0], corre.inputs[0])
    nn.l.new(geo, corre.inputs[1])
    nn.l.new(corre.outputs[0], U.salida_de(m).inputs["Displacement"])
    m.displacement_method = "DISPLACEMENT"
    m.max_vertex_displacement = 25.0 * 2 * mv.fuerza


# --------------------------------------------------------------------------
# La memoria
# --------------------------------------------------------------------------
def franja():
    """La foto del lugar en 16K: si el lote ya trae sacado el pedazo que se ve (prueba_pasto.franja), solo ese."""
    d = U.S.lugar.get("franja")
    if not d:
        return _franja()
    px = np.load(d["archivo"], mmap_mode="r")
    if d.get("entera"):
        # Como hoy, con la franja entera; y se compara el pedazo sacado con lo que lee Blender.
        img = _franja()
        todo = luz_practica.pixeles(img)
        dif = np.abs(todo[:len(px), :, :3] - px[..., :3])
        print(f"la foto entera contra el pedazo: {len(px)} filas, diferencia máxima {dif.max():.3g}, media {dif.mean():.3g}", flush=True)
        return img
    img = bpy.data.images.new("franja", px.shape[1], px.shape[0], alpha=False, float_buffer=True)
    img.pixels.foreach_set(px.ravel())
    img.update()
    return img


def memoria(etapa: str) -> None:
    """Lo que ocupa este Blender, en GB: ahora y lo más que ha ocupado."""
    import ctypes
    from ctypes import wintypes
    c = (ctypes.c_size_t * 9)()              # cb y los fallos van juntos en el primero
    ctypes.cast(c, ctypes.POINTER(wintypes.DWORD))[0] = ctypes.sizeof(c)
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), c, ctypes.sizeof(c))
    G = 1024 ** 3
    print(f"memoria: {etapa}: ocupa {c[2] / G:.2f}, pico {c[1] / G:.2f}; compromete {c[7] / G:.2f}, pico {c[8] / G:.2f}", flush=True)


def _contando(nombre):
    f = getattr(U, nombre)

    def g(*x, **k):
        r = f(*x, **k)
        memoria(nombre)
        return r
    return g


def armar(escena, a, lugar, carpeta):
    """El lugar de siempre, con el pasto listo para mecerse. Con «por_partes», ya queda en la tarjeta."""
    _mecer(escena, a, lugar, carpeta)
    if lugar.get("por_partes"):
        n = por_partes.por_partes(escena, lambda: U.camara(escena, lugar["cuadros"]["trabajos"][0]["camara"], a))
        memoria(f"en la tarjeta, en {n} partes")


def _mecer(escena, a, lugar, carpeta):
    U.seg._PUESTAS.clear()
    d = lugar.get("franja")
    U.formas.FRANJA = tuple(d["grados"]) if d and not d.get("entera") else FRANJA
    VA.clear()
    if lugar.get("mece"):
        mv = SimpleNamespace(**{k: lugar["mece"][k] for k in ("fuerza", "lejos")}, parejo=lugar["mece"].get("parejo"))
        with np.load(lugar["mece"]["mapas"]) as z:
            mv.t, mv.mapas, mv.focos = z["t"], z["mapas"], z["focos"]
        VA.update(mece=mv, estorbos=[(np.asarray(X, float), float(r)) for X, r in lugar["mece"].get("estorbos", [])], celdas=[], matas=set(),
                  relojes=[], focos=[])
    _armar(escena, a, lugar, carpeta)
    if not VA:
        print("el pasto, quieto", flush=True)
        return
    img = bpy.data.images.new("mece", M.LADO, M.LADO, alpha=False, float_buffer=True, is_data=True)
    VA["imagen"] = img
    celdas, VA["celdas"] = VA["celdas"], len(VA["celdas"])
    movidas, movido = 0, None
    for i in range(len(celdas)):
        d, celdas[i] = celdas[i], None                # ya puesto en la malla, no hace falta dos veces
        if not d[:, 3].any():                         # lejos de todas las cámaras: sigue con el material de siempre
            continue
        me = bpy.data.objects[f"cesped-{i}"].data
        if movido is None:
            movido = me.materials[0].copy()
            desplazar(movido, False)
        me.materials[0] = movido
        movidas += 1
        if len(me.vertices) != len(d):
            raise RuntimeError(f"cesped-{i}: {len(me.vertices)} vértices y {len(d)} raíces")
        me.attributes.new("raiz", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.ascontiguousarray(d[:, :3]).ravel())
        for k, clave in ((3, "cede"), (4, "fase")):
            me.attributes.new(clave, "FLOAT", "POINT").data.foreach_set("value", np.ascontiguousarray(d[:, k]))
    for m in VA["matas"]:
        desplazar(m, True)
    print(f"el pasto se mece: fuerza {VA['mece'].fuerza} rad, {movidas} de {VA['celdas']} celdas y {len(VA['matas'])} materiales de matas", flush=True)


def poner_viento(i: int) -> None:
    """El pasto con el mapa i del viento, en su instante y alrededor de su foco."""
    img = VA["imagen"]
    px = np.zeros((M.LADO, M.LADO, 4), np.float32)
    mv = VA["mece"]
    px[..., :2] = mv.mapas[i]
    px[..., 3] = 1.0
    img.pixels.foreach_set(px.ravel())
    img.update()
    for r in VA["relojes"]:
        r.default_value = 2 * math.pi * M.PULSO * float(mv.t[i])
    for eje, f in VA["focos"]:
        f.default_value = float(mv.focos[i][eje])


def dibujar(escena, trabajos, poner, nombre=str):
    alto = U.S.lugar.get("recorte")               # solo la parte de abajo del cuadro, para medir (prueba_pasto.ABAJO)
    if alto:
        r = escena.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.0, 1.0, 0.0, alto

    def con_viento(t):
        poner(t)
        if "imagen" in VA:
            poner_viento(t["mece"])
        memoria("cuadro")
    _dibujar(escena, trabajos, con_viento, nombre)


for _n in ("tierra", "matas", "cesped", "relleno", "plantas", "hojas"):
    setattr(U, _n, _contando(_n))
U.formas.cesped, U.esparcir, U.armar, U.seg.dibujar = cesped, esparcir, armar, dibujar
luz_practica._franja = franja                 # la luz de relleno la aclara igual, sea cual sea el pedazo

if __name__ == "__main__":
    LG.escenas_del_lote()
    U.main()
