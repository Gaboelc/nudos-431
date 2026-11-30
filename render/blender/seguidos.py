"""Los cuadros seguidos de un video, para render/blender/video.py y render/blender/utileria.py: cómo se esperan mientras
Python los prepara (nudos/armado.py) y cómo se dibujan rápido sin cambiar la imagen (medido el 30 de noviembre; está en
tasks/t/librerias.md):

- `poner_cuerda` mueve los vértices de la malla que ya está, si la nueva tiene las mismas caras, en lugar de cambiarla.
- `dibujar` hace un solo render animado: Blender no vuelve a evaluar la escena entera en cada cuadro. Pone cada cuadro
  cuando Blender pasa a él, y escribe con otro nombre, que cambia por el del cuadro cuando ya está entero.

Dos corridas de EEVEE no dan lo mismo bit a bit: difieren en 1 de 255 en menos del 0,1 % de los píxeles, y esto, igual.
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback

import bpy
import numpy as np

import aspecto as asp

ESPERA_MALLA = 900.0   # s: lo más que se espera la malla de un cuadro
POR_RENDER = 240       # cuadros de cada render animado


def se_lee(ruta: str) -> bool:
    """Si el archivo ya está y se puede abrir: en Windows, recién renombrado, puede no dejarse por un momento."""
    try:
        with open(ruta, "rb"):
            return True
    except (FileNotFoundError, PermissionError):
        return False


def esperar(ruta: str) -> None:
    t0 = time.time()
    while not se_lee(ruta):
        if time.time() - t0 > ESPERA_MALLA:
            raise RuntimeError(f"no llegó la malla {ruta}")
        time.sleep(0.02)


class Trabajos:
    """Los cuadros de un lote, en orden. Cada elemento de la lista es un cuadro o una tanda que todavía se prepara:
    {"tanda": el .json con sus cuadros, "cuantos": cuántos son}, que aparece cuando ya están sus mallas."""

    def __init__(self, lista: list):
        self.donde = [(t, i) for t in lista for i in range(t.get("cuantos", 1))]
        self.ruta, self.tanda = None, []

    def __len__(self) -> int:
        return len(self.donde)

    def __getitem__(self, k: int) -> dict:
        t, i = self.donde[k]
        if "tanda" not in t:
            return t
        if t["tanda"] != self.ruta:
            esperar(t["tanda"])
            with open(t["tanda"], encoding="utf-8") as f:
                self.ruta, self.tanda = t["tanda"], json.load(f)
        return self.tanda[i]


# --------------------------------------------------------------------------
# La malla de cada cuadro
# --------------------------------------------------------------------------
_PUESTAS: dict = {}     # por objeto: de qué archivo salió su malla y sus números
VECTORES = ("fibra_a", "fibra_b", "velocidad")


def poner_cuerda(nombre, ruta, materiales, previo=None):
    """Como `aspecto.poner_cuerda` con la trenza: si el objeto ya tiene una malla con las mismas caras, le cambia solo los
    números que cambiaron."""
    antes_ruta, antes = _PUESTAS.get(nombre, (None, {}))
    if previo is not None and antes_ruta == ruta:
        return previo
    with np.load(ruta) as z:
        d = {n: z[n] for n in z.files}
    igual = {n: n in antes and np.array_equal(d[n], antes[n]) for n in d}
    _PUESTAS[nombre] = (ruta, d)
    if previo is None or set(d) != set(antes) or not igual["caras"] or len(d["vertices"]) != len(antes["vertices"]):
        return asp.poner_cuerda(nombre, ruta, materiales, True, previo)
    m = previo.data
    if not igual["vertices"]:
        m.vertices.foreach_set("co", d["vertices"].ravel())
    if not igual["uv"]:
        m.uv_layers["UVMap"].data.foreach_set("uv", d["uv"].ravel())
    if not igual["material"]:
        m.polygons.foreach_set("material_index", d["material"].astype(np.int32))
    for n in VECTORES:
        if n in d and not igual[n]:
            m.attributes[n].data.foreach_set("vector", d[n].ravel())
    if not all(igual.values()):
        m.update()
    return previo


# --------------------------------------------------------------------------
# El render
# --------------------------------------------------------------------------
def _archivo(escena, salida: str) -> None:
    """Un .tif va sin comprimir: los mismos píxeles que el PNG, y en 4K se escribe en la mitad de tiempo."""
    if salida.endswith(".tif"):
        im = escena.render.image_settings
        im.file_format, im.color_mode, im.color_depth, im.tiff_codec = "TIFF", "RGB", "8", "NONE"


def dibujar(escena, trabajos, poner, nombre=str) -> None:
    """Dibuja los `trabajos`, en orden: `poner(t)` pone en la escena lo de un cuadro y `t["salida"]` dice dónde va.
    Escribe «listo: <nombre(k)>» al terminar cada uno. Si algo falla en medio del render, Blender se cierra con error:
    si no, seguiría con la escena del cuadro anterior y lo escribiría como si fuera este."""
    va = {"k": -1, "t": None, "inicio": time.time(), "escritos": 0}

    def poner_k(k: int, cuadro: int) -> None:
        va.update(k=k, t=trabajos[k], inicio=time.time())
        poner(va["t"])
        _mover_desde(cuadro)

    for a in range(0, len(trabajos), POR_RENDER):
        cuantos = min(POR_RENDER, len(trabajos) - a)
        # El primero, antes de empezar: los objetos, los materiales y la cámara ya existen cuando arranca el render.
        poner_k(a, asp.CUADRO)
        carpeta, ext = os.path.dirname(va["t"]["salida"]), os.path.splitext(va["t"]["salida"])[1]
        base = os.path.join(carpeta, f"tmp-{os.getpid()}-")
        _archivo(escena, va["t"]["salida"])
        escena.frame_start, escena.frame_end = asp.CUADRO, asp.CUADRO + cuantos - 1
        escena.render.filepath = base + "####" + ext

        def cambia(sc, *_):
            # El desenfoque mira también antes y después del cuadro, con fracciones; y al terminar, Blender vuelve al primero.
            k = a + sc.frame_current - asp.CUADRO
            if sc.frame_subframe == 0.0 and k > va["k"]:
                _o_cerrar(poner_k, k, sc.frame_current)

        def escrito(sc, *_):
            _o_cerrar(guardar, sc.frame_current)

        def guardar(cuadro):
            k = a + cuadro - asp.CUADRO
            if k != va["k"] or k != va["escritos"]:
                raise RuntimeError(f"se dibujó el cuadro {k} con la escena del {va['k']}")
            os.replace(f"{base}{cuadro:04d}{ext}", va["t"]["salida"])
            va["escritos"] += 1
            print(f"listo: {nombre(k)} en {time.time() - va['inicio']:.2f} s", flush=True)

        antes, despues = bpy.app.handlers.frame_change_pre, bpy.app.handlers.render_write
        antes.append(cambia)
        despues.append(escrito)
        try:
            bpy.ops.render.render(animation=True)
        finally:
            antes.remove(cambia)
            despues.remove(escrito)
        if va["escritos"] != a + cuantos:
            raise RuntimeError(f"faltaron cuadros: {va['escritos']} de {a + cuantos}")


def _mover_desde(cuadro: int) -> None:
    """La cuerda se mueve por su velocidad desde el cuadro de la escena en que se dibuja (aspecto.mover_por_velocidad)."""
    g = bpy.data.node_groups.get("mover-por-velocidad")
    for n in g.nodes if g is not None else ():
        if n.type == "MATH" and n.operation == "SUBTRACT":
            n.inputs[1].default_value = cuadro


def _o_cerrar(f, *a) -> None:
    try:
        f(*a)
    except BaseException:
        traceback.print_exc()
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(1)
