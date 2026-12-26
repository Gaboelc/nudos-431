"""Los videos de cada nudo (T18).

`python -m nudos video <slug> [...]` (o `--todos`) construye el nudo con el motor, lo ata con el
modo «atar» de T17 (`nudos/animar.py`), arma la línea de tiempo y dibuja en Blender:

- `<slug>-4k.mp4`, el horizontal para YouTube: 3840 × 2160 a 60 cuadros por segundo y 68 Mbps;
- `<slug>-visor.mp4`, su copia en 1920 × 1080 para el visor, con un tope de TOPE_VISOR MB, que
  se copia también a `videos/<slug>.mp4` del repositorio;
- `<slug>-vertical.mp4`, el vertical para Instagram: 1080 × 1920 a 60 fps y 20 Mbps, con su
  propia cámara.

Los tres llevan el audio de nudos/audio.py (el clic de cada título, el golpe del apretado y el
roce de la cuerda), que se pega aparte: cambiarlo no obliga a volver a dibujar.

El aspecto es el de T20b (nudos/aspecto.py): la cuerda real con la trenza en la geometría, en el
estudio de madera, con EEVEE a 32 muestras (aspecto.MOTOR_VIDEO; Gabriel, 27 nov), profundidad
de campo con el foco en la punta, desenfoque de movimiento, y viñeta y grano al armar.

Con `--previa`, el nudo entero en 960 × 540, 30 fps y 16 muestras, para revisar los tiempos, la
cámara, los títulos y el audio antes del render largo. Con `--prueba`, 10 s del paso 4 en 4K.

Todo se puede retomar: el atado se guarda con la huella del nudo y del código de la animación
(todo lo que importa nudos/animar.py, codigo_atar), cada cuadro dibujado con la huella de lo que
muestra, y cada video terminado con la huella de sus cuadros. Volver a correr la orden hace solo
lo que falta. Los cuadros (decenas de GB en 4K) van fuera de A:, en NUDOS_CUADROS, y los videos,
en NUDOS_VIDEOS.

Necesita Edge o Chrome (NUDOS_CHROME), Blender 5.2 y ffmpeg.
"""
from __future__ import annotations

import datetime
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image

from . import RAIZ, SPECS, cache
from .fisica.atar import FPS
from .procesos import _Contexto   # procesos con un hilo de OpenBLAS: sin él, 1,5 GB cada uno

VIDEOS_REPO = RAIZ / "videos"
TOPE_VISOR = 20.0          # MB
PAUSA = 1.5                # s quieta en la pose de cada paso
PAUSA_INICIO = 2.0         # s en el paso 1, con el nombre del nudo
PAUSA_FINAL = 2.5          # s en el nudo apretado
ACERCAR = 0.10             # la cámara se acerca esto en la pausa final
QUIETA = 0.5               # s de la pausa antes de que la cámara se mueva
CAMBIO = 0.8               # s que tarda la cámara en ir de una toma a la siguiente
GIRO = math.radians(8)     # el giro lento a lo largo de un paso
POLAR, AZ, FOV = 0.68, -0.32, 30.0   # la vista «3d» de render/escena.js
ANTES_DEL_NUDO = 6.0       # d: la toma empieza tanto antes del primer cruce
SEMIANCHO_MIN = 8.0        # d
# Los nudos con la cámara cerca (`tomas`; Gabriel, 16 dic, de la media llave: «Acercar la camara»; de la
# cornamusa: «Lo mismo»). Dos cosas: (1) la toma de un paso sin cruces propios empieza en el primer cruce
# del primer paso que sigue y los tiene, y no en el comienzo de la ficha (en el paso 2 de la media llave
# las vueltas al poste no cruzan la cuerda y la toma iba desde el firme, a 36 d del poste); (2) de los
# cuadros del motor cuenta solo lo que pasa a ENCUADRE_MARGEN de la caja de las dos pausas, vista desde
# arriba: la cola que se recoge y la punta en el aire la abrían (en la cornamusa, de 42 a 50 d con las
# pausas a 71 a 80 con el motor; con el margen, de 47 a 56). Un nudo entero, o (nudo, paso) si son solo
# algunos pasos: la liberación rápida 1 a 3 y el fugitivo 1, 2 y 4, donde el nudo queda chico (Gabriel,
# 17 dic: «aplicale lo mismo a todos los que consideres»). La liberación 4 también (Gabriel, 19 dic: «Sí,
# acércala»): la cámara iba a 101–87 d. El pescador doble, desde el 19 dic («Sí, los tres»: la cámara cerca
# en los pasos del medio, donde el nudo quedaba chico): en los pasos 2, 3 y 5, de 87, 85 y 118 d a 50, 55 y
# 51; los pasos 4 y 6 quedan igual (58 a 57 d). La silla de bombero 3 (22 dic): la cuerda del segundo lazo entra por el
# firme de la derecha, y la toma, que la seguía 19 d hacia abajo, se iba de 71 a 92 d. Así queda como estaba. El ocho
# doble 2 a 4 (23 dic: «Más cerca»): de 172, 122 y 156 d a 113, 92 y 98; el nudo se veía chico y asomaba el borde de la mesa.
# Y el mismo día («Más cerca», con `chicos-los-cuatro.png`): la silla 4 y 7, el español 4, 6 y 7, el tensor 5 y 6 y los cuatro
# apretados, que van con el número que sigue al último paso. La cabeza de turco (24 dic) lleva hasta 130 d de cola: entera en la
# toma, el nudo no se veía; así, el paso 6 empieza con el encuadre que aprobó Gabriel ese día.
ENCUADRE_CERCA = {"media-llave-y-dos-cotes", "vuelta-de-cornamusa", "pescador-doble", "cabeza-de-turco",
                  ("nudo-de-liberacion-rapida", 1), ("nudo-de-liberacion-rapida", 2),
                  ("nudo-de-liberacion-rapida", 3), ("nudo-de-liberacion-rapida", 4),
                  ("fugitivo", 1), ("fugitivo", 2), ("fugitivo", 4), ("silla-de-bombero", 3),
                  ("silla-de-bombero", 4), ("silla-de-bombero", 7), ("silla-de-bombero", 8),
                  ("as-de-guia-espanol", 4), ("as-de-guia-espanol", 6), ("as-de-guia-espanol", 7), ("as-de-guia-espanol", 8),
                  ("mariposa-alpina", 8), ("tensor", 5), ("tensor", 6), ("tensor", 7),
                  ("ocho-doble", 2), ("ocho-doble", 3), ("ocho-doble", 4),
                  ("vuelta-de-cornamusa", 4),      # para su `ENCUADRE_PARTE`: el nudo entero ya va cerca
                  ("vuelta-de-escota", 3)}
ENCUADRE_MARGEN = 3.0      # d
# Los pasos en que la toma cuenta con que lo atado sube hasta ese alto (d), aunque la cuerda no llegue. En la cornamusa 4 (24 dic) el
# lazo ya no se levanta: la toma subía la cornamusa en el cuadro, y la tarjeta, que iba arriba, no cabía en ningún lugar.
ENCUADRE_ALTO = {("vuelta-de-cornamusa", 4): 7.5}
# Los nudos de una cuerda en que el firme se dibuja más largo de lo que se ató, sobre la mesa: al atar, el firme entra al nudo
# y su comienzo quedaba a la vista en medio de la mesa (el ocho doble 4, 9 s del video y 6 del reel; la gestora, 23 dic). Es
# solo del dibujo de la mesa del estudio: el atado, el sonido, la mesa y las tarjetas quedan igual (`montaje._firme_que_sigue`).
# En el tensor no se puede: el chicote se ató pasando por donde iría el firme, y del paso 2 al 6 se meterían uno en otro.
FIRME_SIGUE = {"ocho-doble", "silla-de-bombero", "as-de-guia-espanol", "mariposa-alpina", "nudo-aguja", "vuelta-de-braza",
               "media-llave-y-dos-cotes", "vuelta-de-cornamusa", "fugitivo", "margarita", "arnes-de-hombre"}
FIRME_PASA = 6.0           # d que sigue más allá de donde llegó la cuerda: la mesa llega a 330 (`armado.MESA_ESTUDIO`)
# Con 6, el comienzo todavía se veía un rato: en el nudo aguja 3, al borde del cuadro; en el fugitivo y el arnés, en el reel.
# Y con 8, en el nudo aguja 1 del reel, desde que en su pausa se ve la punta (24 dic).
FIRME_PASA_MAS = {"nudo-aguja": 11.0, "fugitivo": 8.0, "arnes-de-hombre": 8.0}
# Los pasos en que el motor enroscó el comienzo del firme, suelto en la mesa: en el constrictor 5, sus primeros 2,5 d se doblaban
# en U 1,5 s (24 dic). Se arregla solo el dibujo (`montaje._firme_sin_gancho`): los primeros GANCHO_LARGO d.
FIRME_GANCHO = {"constrictor": 5}
GANCHO_LARGO = 6.0
FIRME_EMPALME = 3.0        # d desde el nodo 0: dan hacia dónde sigue, y en ellos baja hasta quedar apoyado en la mesa
FIRME_BAJA = 4.0           # d, el radio con que baja el que sale alto: en la vuelta de braza, a 6 d, sobre el tronco
# Cuánto se acerca la toma al empezar y al terminar el paso, cuando entera (1) no se puede; 0 es la de antes. En la silla 7 y el
# tensor 5 y 6, más cerca, la punta se salía mientras se mueve (y en la silla, la tarjeta tapaba el firme todo el paso); la
# mariposa crecía de golpe al apretarla. En la cornamusa 4, que se cierra sin enroscarse (24 dic), la toma se arrimaba al lazo,
# que sube menos, y lo dejaba fuera la mitad del paso: queda a los 59 a 56 d de antes, con el lazo menos rato fuera. La escota 3
# (24 dic) iba a 113 d, y el nudo se veía chico; empieza ahí, donde cabe la tarjeta, y llega a 58, donde empieza el paso 4.
# Con el formato, solo en ese.
ENCUADRE_PARTE = {("silla-de-bombero", 7): (0.0, 1.0), ("mariposa-alpina", 8): (0.5, 1.0),
                  ("vuelta-de-cornamusa", 4): (0.8, 0.8),
                  ("vuelta-de-escota", 3): (0.0, 0.7),
                  ("tensor", 5): (0.0, 0.5), ("tensor", 6): (0.5, 1.0),
                  ("tensor", 5, "vertical"): (0.0, 0.0), ("tensor", 6, "vertical"): (0.25, 1.0)}
# En las pausas, la punta de la cuerda se ve entera (Gabriel, 24 dic: «Sí, en todos»). Por nudo, paso y formato, cuánto se corre la
# toma de llegada hacia la que encuadra lo atado y la punta (1, `_hacia_la_punta`): lo que hace falta para que la punta quede a 40 px
# o más del borde. El paso que sigue sale de ahí. El que va después del último es el apretado. Medido con el montaje entero (24 dic;
# el reel de los que ya no giran, `REEL_GIRA`, otra vez el 25).
ENCUADRE_PUNTA = {(nudo, paso, formato): parte for nudo, formato, partes in (
    ("mariposa-alpina", "horizontal", {1: 0.65, 2: 0.75, 3: 0.7, 4: 0.4, 5: 0.15}),
    ("mariposa-alpina", "vertical", {1: 0.75}),
    ("ocho", "horizontal", {1: 0.5, 2: 0.6}), ("ocho", "vertical", {1: 0.5}), ("arnes-de-hombre", "vertical", {1: 0.8, 6: 0.8}),
    ("ballestrinque-doble", "horizontal", {1: 0.9, 2: 0.65}), ("ballestrinque-doble", "vertical", {1: 0.85, 2: 0.5}),
    ("fugitivo", "horizontal", {2: 0.7}),
    # La 1 y, en el reel, la 2 alejan la cámara más de un 30 % (Gabriel, 24 dic: «Sí, los cuatro»).
    ("nudo-aguja", "horizontal", {1: 0.9, 2: 0.65, 4: 0.4}), ("nudo-aguja", "vertical", {1: 0.85, 2: 0.85, 3: 0.25}),
    ("nudo-de-liberacion-rapida", "horizontal", {3: 0.7}), ("nudo-de-liberacion-rapida", "vertical", {1: 0.6}),
    ("pescador-doble", "vertical", {4: 0.4}), ("presilla-de-alondra", "vertical", {4: 0.15}),
    ("rizo", "horizontal", {1: 0.75, 2: 0.6}), ("rizo", "vertical", {1: 0.65, 2: 0.55, 6: 0.6}),
    ("silla-de-bombero", "vertical", {3: 0.35, 4: 0.35, 5: 0.55}), ("tensor", "horizontal", {5: 0.2}),
    ("vuelta-de-escota", "horizontal", {2: 0.55, 3: 0.3}), ("vuelta-de-escota", "vertical", {1: 0.8, 2: 0.1}),
    ("margarita", "horizontal", {1: 0.75}),
    ("vuelta-de-braza", "horizontal", {1: 0.85, 2: 0.65, 4: 0.35}), ("vuelta-de-braza", "vertical", {4: 0.4}),
    # La cabeza de turco se sale de la regla: la cola que falta tejer mide 127, 99, 69 y 40 d, y con la punta a la vista el nudo
    # queda diminuto (la cámara se aleja de 2,6 a 3,3 veces en las pausas 1 a 3, y de 2,1 a 5,7 en las cuatro del reel). Ahí va de
    # cerca, y la punta se ve solo donde cabe en el 30 %: la 4 del video (la gestora, 24 dic, con `puntas-cerca-o-lejos.png`).
    # Con 1, la cámara llegaba siguiendo la punta, y el firme rozaba el borde al empezar la pausa.
    ("cabeza-de-turco", "horizontal", {4: 0.95}),
) for paso, parte in partes.items()}
# Las que se corren así, pero contando solo el nudo y las puntas, sin el firme: en el reel, su firme largo dejaba el nudo terminado
# contra el borde (el rizo, del 11 al 24 % del ancho; 25 dic).
ENCUADRE_AL_NUDO = {("rizo", 1, "vertical"), ("rizo", 2, "vertical"), ("rizo", 6, "vertical"), ("arnes-de-hombre", 6, "vertical")}
LENTO = 6.0                # d: en una plantilla, la primera cuerda nueva de cada paso va a 1×
RAPIDO, MUY_RAPIDO = 3.0, 5.0   # lo demás de cada paso, y lo de un paso que repite (T18)
RAMPA_VEL = 0.5            # s: lo que tarda un cambio de velocidad
FUNDIDO = 0.25             # s: los títulos
AVISO_CADA = 10            # cuadros: cada cuántos imprime el avance

FORMATOS = {
    # tam, cuadros por segundo, muestras (None: las del motor del video, aspecto.MOTOR_VIDEO),
    # área útil del nudo (x0, y0, x1, y1 en fracciones del cuadro, y hacia abajo), el CSS del
    # título y su escala.
    "horizontal": {"tam": (3840, 2160), "fps": 60, "muestras": None, "area": (0.05, 0.05, 0.95, 0.78),
                   "css": (1920, 1080), "escala": 2.0},
    # El reel (T22a): el nudo entre el 22 % y el 62 % del alto, las tarjetas arriba y los subtítulos
    # entre el 65 % y el 75 %, por encima de donde Instagram pone la descripción.
    "vertical": {"tam": (1080, 1920), "fps": 60, "muestras": None, "area": (0.05, 0.22, 0.95, 0.62),
                 "css": (1080, 1920), "escala": 1.0},
    "previa": {"tam": (960, 540), "fps": 30, "muestras": 16, "area": (0.05, 0.05, 0.95, 0.78),
               "css": (1920, 1080), "escala": 0.5},
    "previa-vertical": {"tam": (540, 960), "fps": 30, "muestras": 16, "area": (0.05, 0.22, 0.95, 0.62),
                        "css": (1080, 1920), "escala": 0.5},
}


class VideoError(Exception):
    """El video no se puede armar así."""


CUADROS_D = Path("D:/nudos/cuadros")   # T22b: un video de 3 min en 4K son unos 350 GB de cuadros


def carpeta_cuadros(slug: str) -> Path:
    """Donde van el atado y los cuadros de un nudo: NUDOS_CUADROS o, desde T22b, D:\\nudos\\cuadros
    (D: tiene 600 GB libres y C:, unos 100). Sin D:, %LOCALAPPDATA%\\nudos\\cuadros, como antes."""
    base = os.environ.get("NUDOS_CUADROS")
    if not base:
        base = str(CUADROS_D) if CUADROS_D.drive and Path(CUADROS_D.drive + "/").exists() else str(
            Path(os.environ.get("LOCALAPPDATA", Path.home())) / "nudos" / "cuadros")
    return Path(base) / slug


def carpeta_videos(slug: str | None = None) -> Path:
    """Donde quedan los videos: build/videos/<slug>/ en la carpeta del libro (Gabriel, 25 nov),
    o NUDOS_VIDEOS."""
    base = Path(os.environ.get("NUDOS_VIDEOS") or RAIZ / "build" / "videos")
    return base if slug is None else base / slug


def _huella(*partes) -> str:
    h = hashlib.sha256()
    for p in partes:
        if isinstance(p, np.ndarray):
            h.update(np.ascontiguousarray(p, np.float64).tobytes())
        elif isinstance(p, (bytes, bytearray)):
            h.update(p)
        else:
            h.update(json.dumps(p, sort_keys=True, default=str).encode())
    return h.hexdigest()[:16]


def _codigo(*rutas) -> bytes:
    return b"".join((RAIZ / r).read_bytes() for r in rutas)


# --------------------------------------------------------------------------
# El atado, guardado
# --------------------------------------------------------------------------
def codigo_atar() -> str:
    """La huella del código del atado: el de todos los módulos que importa nudos/animar.py, sacados
    de sus importaciones, sus datos, las versiones y las variables NUDOS_* que lo cambian, como
    NUDOS_MOTOR y NUDOS_TALLAR (cache.huella_codigo)."""
    codigo = cache.huella_codigo("nudos.animar")
    if codigo is None:
        raise VideoError("El código del atado cambió después de que empezó la orden, y lo que está en "
                         "memoria puede ser de antes: vuelve a correrla.")
    return codigo


@dataclass
class Tramo:
    """Lo que guarda el atado de un tramo (del paso n − 1 al n, o el apretado)."""
    n: int
    modo: str
    X: list
    fases: dict
    fallas: list
    medidas: dict
    visible: list | None = None   # en una plantilla (T21d), hasta dónde se ve la cuerda en cada cuadro; en un
                                  # anillo, `guia_tramos.visible_de`


def poses_de(modelo) -> list:
    """Las poses del video: las del atado (`animar.poses_atado`) y, en un nudo que termina en un anillo, las suyas, con la del
    paso que no se ata (`anillo_en_video.poses`)."""
    if modelo.spec.en_anillo:
        from .anillo_en_video import poses
        return poses(modelo)
    from .poses import poses_atado
    return poses_atado(modelo)


def atar(modelo, rehacer: bool = False) -> tuple[list[Tramo], str]:
    """Los tramos atados del nudo, desde lo guardado si la huella coincide. Da también la
    huella. En un anillo, el último paso no se ata ni se guarda: se calcula cada vez."""
    from .animar import animar, animar_apretado, apretado_quieto
    P, sin_atar, suyo = poses_de(modelo), [], []
    if modelo.spec.en_anillo:
        from .anillo_en_video import atar as animar, tramo
        P, sin_atar, suyo = P[:-1], [tramo(modelo)], [_codigo("nudos/guia_turco.py")]
    # El depósito y la cola de la última pose van con el apretado (`animar._apretado_en_la_pose`, cuerda
    # por cuerda); la bolsa no. Solo estorba si el video aprieta el nudo terminado: en la eslinga de
    # andamio, el motor no lo aprieta (`apretado_quieto`) y su cola acostada se queda como está (T21e).
    if modelo.spec.plantilla is None and modelo.apretado is not None and not apretado_quieto(modelo) and any(
            q.bolsa is not None for q in getattr(P[-1], "cuerdas", (P[-1],))):
        raise VideoError(f"{modelo.spec.slug}: el último paso guarda cuerda de más en una bolsa, y el "
                         "apretado del video todavía no la sabe llevar")
    ap = modelo.apretado.puntos if modelo.apretado is not None else np.zeros((0, 3))
    huella = _huella(*[p.puntos for p in P], ap, codigo_atar(), *suyo)
    dest = carpeta_cuadros(modelo.spec.slug)
    ruta_npz, ruta_json = dest / "atado.npz", dest / "atado.json"
    if not rehacer and ruta_json.exists() and ruta_npz.exists():
        info = json.loads(ruta_json.read_text(encoding="utf-8"))
        if info.get("huella") == huella:
            with np.load(ruta_npz) as z:
                tramos = [Tramo(t["n"], t["modo"],
                                [z[f"t{k}c{i}"].astype(float) for i in range(t["cuadros"])],
                                {a: tuple(b) for a, b in t["fases"].items()}, t["fallas"], t["medidas"],
                                None if not t.get("visible") else
                                z[f"t{k}v"].tolist() if z[f"t{k}v"].ndim == 1 else list(z[f"t{k}v"]))
                          for k, t in enumerate(info["tramos"])]
            return tramos + sin_atar, huella
    animados = animar(modelo.spec, modelo)
    final = None if sin_atar else animar_apretado(modelo.spec, modelo)
    if final is not None:
        animados.append(final)
    tramos = [Tramo(a.n, a.modo, [np.asarray(x, float) for x in a.X], dict(a.fases), list(a.fallas),
                    dict(a.medidas), getattr(a, "visible", None)) for a in animados]
    dest.mkdir(parents=True, exist_ok=True)
    arrays = {f"t{k}c{i}": np.asarray(x, np.float32) for k, t in enumerate(tramos)
              for i, x in enumerate(t.X)}
    arrays.update({f"t{k}v": np.asarray(t.visible, np.float64) for k, t in enumerate(tramos)
                   if t.visible is not None})
    np.savez_compressed(ruta_npz, **arrays)
    info = {"huella": huella, "tramos": [{"n": t.n, "modo": t.modo, "cuadros": len(t.X),
                                          "fases": t.fases, "fallas": t.fallas, "medidas": t.medidas,
                                          "visible": t.visible is not None}
                                         for t in tramos]}
    ruta_json.write_text(json.dumps(info, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    # Lo guardado vuelve como float32: se relee para que el video no dependa de si se ató ahora.
    return atar(modelo)[0], huella


# --------------------------------------------------------------------------
# El error con imagen, atado y usado (T21e), guardado
# --------------------------------------------------------------------------
# Los usos que el motor ya arma (nudos/fisica/usar.py: usar_error; con cuerpos que se mueven,
# nudos/fallas.py). Con otro, el video deja el hueco del error sin gastar los minutos de atarlo.
USOS_DEL_MOTOR = ("tirar-del-firme", "subir-la-tabla", "empujar")


@dataclass
class Errores:
    """El error con imagen como lo muestra el video, a 60 cuadros por segundo y con los nodos de la
    cuerda del video: el error atado desde la pose del paso anterior (`error`; para volver atrás, los
    mismos cuadros al revés), el nudo terminado con el error (`terminar`) y el mismo uso con el error
    (`mal`) y con el nudo bien hecho (`bien`). `utileria` son las mallas de lo que se usa (el poste),
    con su nombre, y `solido`, sus datos (para encuadrarlo)."""
    error: list
    resaltado: tuple | None
    terminar: list
    mal: list
    bien: list
    utileria: list
    solido: dict | None
    medidas: dict = field(default_factory=dict)
    # Con el error de una plantilla, hasta dónde se ve la cuerda en cada cuadro de `error` y `terminar`. Con
    # las fallas de nudos/fallas.py, la matriz de cada cuerpo en cada cuadro: pieza → nombre → (F, 4, 4); y
    # en `otras`, los cuadros de las de los otros errores, por su id.
    visible: dict = field(default_factory=dict)
    movimientos: dict = field(default_factory=dict)
    otras: dict = field(default_factory=dict)


CODIGO_FALLAS = ("nudos/fallas.py", "nudos/fisica/cuerpos.py", "nudos/fisica/acoplado.py")
# Los módulos que arman la falla de un nudo en su poste cuando no basta con tirar del firme (nudos/en_su_poste.py), cada
# uno con sus NUDOS, y los archivos de cada uno que van en la huella del error. No se juntan en uno: cambiar un archivo
# pide atar otra vez los errores que lo llevan.
EN_EL_POSTE = {"firme_acostado": ("nudos/firme_acostado.py",),
               "tira_del_chicote": ("nudos/dos_manos.py", "nudos/tira_del_chicote.py", "nudos/suelta_en_u.py")}


def falla_en_el_poste(spec) -> tuple | None:
    """El módulo que arma la falla de un nudo que va en un poste y sus archivos para la huella, o None si no va en uno."""
    from importlib import import_module

    from . import en_su_poste
    if not en_su_poste.va_en_un_poste(spec):
        return None
    for nombre, archivos in EN_EL_POSTE.items():
        modulo = import_module(f"nudos.{nombre}")
        if spec.slug in modulo.NUDOS:
            return modulo, ("nudos/en_su_poste.py", *archivos)
    return en_su_poste, ("nudos/en_su_poste.py",)


def errores(modelo, rehacer: bool = False, aviso=print, solo_guardado: bool = False) -> Errores | None:
    """El error con imagen atado y usado con el motor (`animar_error`, `terminar_con_error` y `falla`
    de nudos/animar.py, de T21e), desde lo guardado si la huella coincide: la de las poses, el error y
    el código del atado (codigo_atar(), que tiene también fisica/usar.py, las manos y los sólidos).
    None si el nudo no tiene error con imagen o si el motor todavía no lo arma (un `uso` que no está en
    USOS_DEL_MOTOR): el video deja su hueco. Atarlo toma unos 20 min en el as de guía; con
    `solo_guardado`, None si no está guardado (lo que mide `calidad` sin atar). Si el error se ve quieto (`uso:
    ninguno`) y otro va animado, solo trae `otras` (`_solo_otros`). Si los dos van animados, el otro se suma
    a lo guardado del principal, sin entrar en su huella (`_sumar_otro`)."""
    from . import fallas as con_cuerpos
    from . import firme_acostado, palos_en_uso, suelta_en_u
    from .animar import animar_error, falla, pasos_con_error, terminar_con_error
    spec = modelo.spec
    if spec.error is not None and spec.error.uso == "ninguno":
        return _solo_otros(modelo, rehacer, solo_guardado)
    if spec.error is None or spec.error.uso not in USOS_DEL_MOTOR:
        return None
    hr = huella_errores(modelo)
    if hr is None:
        return None
    huella, resaltado = hr
    dest = carpeta_cuadros(spec.slug)
    ruta_npz, ruta_json = dest / "errores.npz", dest / "errores.json"
    piezas = ("error", "terminar", "mal", "bien")
    if not rehacer and ruta_json.exists() and ruta_npz.exists():
        info = json.loads(ruta_json.read_text(encoding="utf-8"))
        if info.get("huella") == huella:
            with np.load(ruta_npz) as z:
                X = {n: [z[f"{n}{i}"].astype(float) for i in range(k)] for n, k in info["cuadros"].items()}
                mov = {n: {c: z[f"{n}-mov-{c}"].astype(float) for c in cs}
                       for n, cs in info.get("movimientos", {}).items()}
            res = info.get("resaltado")
            err = Errores(X["error"], None if res is None else tuple(res), X["terminar"], X["mal"], X["bien"],
                          info["utileria"], info["solido"], info.get("medidas", {}), info.get("visible", {}), mov,
                          {n: x for n, x in X.items() if n not in piezas})
            _sumar_otro(modelo, err, False, solo_guardado)
            return err
    if solo_guardado:
        return None
    t = time.time()
    aviso(f"  {spec.slug}: atando el error con el motor (unos 20 min)")
    with firme_acostado.atando(spec), suelta_en_u.atando(modelo):
        e = animar_error(spec, modelo)
        pasos = pasos_con_error(spec)
        tramos = terminar_con_error(spec, modelo, pasos)
    # Con el error en el último paso no queda nada por atar: el nudo ya está terminado con el error.
    T = [np.asarray(tramos[0].X[0] if tramos else e.X[-1], float)] + [np.asarray(x, float) for tr in tramos for x in tr.X[1:]]
    visible, otras = {}, {}
    if e.visible is not None:
        visible = {"error": list(map(float, e.visible)),
                   "terminar": [float(tramos[0].visible[0]), *(float(u) for tr in tramos for u in tr.visible[1:])]}
    if spec.error.uso in con_cuerpos.USOS:
        quien = palos_en_uso if palos_en_uso.va_aqui(spec) else con_cuerpos
        bien, mal = quien.falla(spec, modelo, T[-1], visible["terminar"][-1] if visible else None)
        otras = con_cuerpos.otros(spec, modelo)
    else:
        poste = falla_en_el_poste(spec)
        bien, mal = (poste[0].falla if poste else falla)(spec, modelo, pasos, terminado=T[-1])
        if poste and hasattr(poste[0], "otros"):
            otras = poste[0].otros(spec, modelo)
    fallas = ([f"error: {f}" for f in e.fallas] + [f"terminado con el error: {f}" for tr in tramos for f in tr.fallas]
              + [f"uso con el error: {f}" for f in mal.fallas] + [f"uso bien hecho: {f}" for f in bien.fallas]
              + [f"{k}: {f}" for k, u in otras.items() for f in u.fallas])
    if fallas:
        raise VideoError(f"{spec.slug}: el error tiene fallas con el motor:\n  " + "\n  ".join(fallas))
    X = {"error": e.X, "terminar": T, "mal": mal.X, "bien": bien.X} | {k: u.X for k, u in otras.items()}
    mov = {n: u.movimientos for n, u in (("mal", mal), ("bien", bien), *otras.items()) if u.movimientos}
    dest.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(ruta_npz, **{f"{n}{i}": np.asarray(x, np.float32) for n in X for i, x in enumerate(X[n])},
                        **{f"{n}-mov-{c}": np.asarray(M, np.float32) for n, cs in mov.items() for c, M in cs.items()})
    medidas = {"mal": mal.medidas, "bien": bien.medidas, "segundos": round(time.time() - t, 1)}
    info = {"huella": huella, "cuadros": {n: len(X[n]) for n in X}, "visible": visible,
            "movimientos": {n: sorted(cs) for n, cs in mov.items()},
            "resaltado": resaltado,
            "utileria": list(bien.utileria), "solido": None if bien.solido is None else bien.solido.datos(),
            "medidas": medidas}
    ruta_json.write_text(json.dumps(info, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    aviso(f"  {spec.slug}: el error atado en {medidas['segundos'] / 60:.0f} min "
          f"(bien: {bien.medidas.get('termina')}; mal: {mal.medidas.get('termina')})")
    err = errores(modelo, aviso=aviso)
    if rehacer:
        _sumar_otro(modelo, err, True, False)
    return err


ANTES_DE_SOLTAR = 54    # cuadros: lo que se ve la carga sostenida antes de que la mano suelte: 0,6 s a VEL_FALLA (nudos/montaje.py)


def _solo_otros(modelo, rehacer: bool, solo_guardado: bool) -> Errores | None:
    """Lo animado de un nudo cuyo error con imagen se ve quieto: un otro error (nudos/otros_en_uso.py, que lo guarda aparte y
    con su huella), en `otras`. Las piezas del error van vacías, y el montaje lo muestra quieto. None si no lleva."""
    err = Errores([], None, [], [], [], [], None)
    return err if _sumar_otro(modelo, err, rehacer, solo_guardado) else None


def _sumar_otro(modelo, err: Errores, rehacer: bool, solo_guardado: bool) -> bool:
    """Suma a `err` el otro error que anima nudos/otros_en_uso.py. False si el nudo no lleva uno o no está atado."""
    from . import otros_en_uso
    que = otros_en_uso.clave(modelo.spec)
    u = otros_en_uso.atado(modelo, rehacer, solo_guardado) if que else None
    if u is None:
        return False
    desde = max(0, u.fases["cargar"][1] - ANTES_DE_SOLTAR) if "cargar" in u.fases else 0
    err.medidas[que], err.otras[que] = u.medidas, u.X[desde:]
    if u.movimientos:
        err.movimientos[que] = u.movimientos
    return True


def huella_errores(modelo) -> tuple[str, list | None] | None:
    """La huella del error atado de `errores` y el resaltado de su pose: la de las poses, la del error (`pose_error`), su
    texto y el código del atado. None si el error no se puede trazar."""
    from . import fallas as con_cuerpos
    from . import palos_en_uso
    from .poses import poses_atado
    pe = pose_error_guardada(modelo)
    if pe is None:
        return None
    puntos, resaltado = pe
    spec = modelo.spec
    huella = _huella(*[p.puntos for p in poses_atado(modelo)], puntos, str(spec.error), codigo_atar())
    if spec.error.uso in con_cuerpos.USOS:
        huella = _huella(huella, _codigo(*CODIGO_FALLAS))
        if palos_en_uso.va_aqui(spec):
            huella = _huella(huella, _codigo("nudos/palos_en_uso.py"))
    elif (poste := falla_en_el_poste(spec)) is not None:
        huella = _huella(huella, _codigo(*poste[1]))
        if hasattr(poste[0], "apretado") and modelo.apretado is not None:     # su falla parte del nudo apretado
            huella = _huella(huella, modelo.apretado.puntos)
    return huella, resaltado


def pose_error_guardada(modelo) -> tuple[np.ndarray, list | None] | None:
    """Los puntos y el resaltado de la pose del error (`animar.pose_error`), que van en la huella de `errores`. En una
    plantilla los arma el motor con la variante (4 min en el amarre), y antes se armaban en cada orden aunque el error ya
    estuviera atado (la mejora 32, 1 dic). Se guardan junto al error, con la huella de lo que los arma: la clave del
    modelo (`cache.clave`: la especificación, el código de construir, las versiones y las variables) y el código del
    atado. Dan los mismos bytes que `pose_error`, así que la huella del error no cambia. Con NUDOS_SIN_CACHE, o si la
    especificación no tiene clave, se arman cada vez. None si el error no se puede trazar."""
    import zipfile

    from .animar import pose_error
    from .libre import TrazadoError
    spec = modelo.spec
    k = cache.clave(spec)
    h = None if k is None else _huella("pose-error", k, codigo_atar())
    ruta = carpeta_cuadros(spec.slug) / "pose-error.npz"
    if h is not None and ruta.exists():
        try:
            with np.load(ruta) as z:
                if str(z["huella"]) == h:
                    return z["puntos"], json.loads(str(z["resaltado"]))
        except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile):
            pass                 # dañado o a medias: se arma otra vez
    try:
        _, E = pose_error(modelo)
    except TrazadoError:
        return None
    r = getattr(E, "resaltado", None)       # una pose de mentira, en las pruebas, puede no traerlo
    puntos, resaltado = np.asarray(E.puntos), None if r is None else list(r)
    if h is not None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        tmp = ruta.with_name("pose-error.tmp.npz")
        np.savez(tmp, huella=np.array(h), puntos=puntos, resaltado=np.array(json.dumps(resaltado, default=str)))
        os.replace(tmp, ruta)
    return puntos, resaltado


# --------------------------------------------------------------------------
# «En la práctica» con el motor (T21e) y la utilería (T22c), guardada
# --------------------------------------------------------------------------
CODIGO_PRACTICA = ("nudos/practica.py", "nudos/utileria.py", "nudos/diagnostico.py")
# La del toldo y su viento, que es la del as de guía: cambiarlos no vuelve a atar la mesa ni la repisa, y
# cambiar la utilería no vuelve a atar el toldo (56 min), porque su motor no la usa.
CODIGO_TOLDO = ("nudos/practica.py", "nudos/diagnostico.py", "nudos/toldo.py", "nudos/fisica/tela.py",
                "nudos/fisica/viento.py", "nudos/fisica/conjunto.py", "nudos/fisica/acoplado.py")


def codigo_33() -> tuple[str, ...]:
    """El código de las escenas de los 33 (nudos/escenas33), los lugares de T19 de donde toman sus objetos y
    `practica.seguidos`, con el que siguen el atado. La previa y el dibujo no cuentan: no cambian lo que hace el motor."""
    escenas = sorted(f"nudos/escenas33/{p.name}" for p in (RAIZ / "nudos" / "escenas33").glob("*.py")
                     if p.name not in ("previa.py", "dibujo.py"))
    return (*escenas, "nudos/lugares.py", "nudos/practica.py")


def codigo_practica(escena: str | None = None) -> str:
    """La huella del código de «En la práctica»: la del atado (`codigo_atar`: el cierre de nudos/animar.py,
    con el motor) y la de nudos/practica.py, los lugares de la utilería y el diagnóstico que usa; la del
    toldo, CODIGO_TOLDO; la de una escena de los 33, `codigo_33`. No es la del cierre entero de nudos/practica.py:
    por sus importaciones ese cierre llega al video y al montaje, y a las variables de los recursos y de las
    entradas, y cada cambio del montaje volvía a atar «En la práctica» (51 min en el as de guía)."""
    from .escenas33 import ESCENAS
    if escena in ESCENAS:
        return _huella(codigo_atar(), _codigo(*codigo_33()))
    return _huella(codigo_atar(), _codigo(*(CODIGO_TOLDO if escena == "toldo" else CODIGO_PRACTICA)))


def practica(modelo, rehacer: bool = False, aviso=print, solo_guardado: bool = False, mover_tela: bool = True) -> dict | None:
    """«En la práctica» de un nudo atada con el motor (`practica.aplicacion`, de T21e), desde lo
    guardado si la huella coincide, como la lee la utilería de T22c (`utileria.cargar_aplicacion`):
    en el árbol (el as de guía), la cuerda en cada cuadro (`X`, en el mundo y a 60 por segundo), las
    fases, los nodos de los prusiks, `hacia`, el tronco (`solido`), el toldo (`deformables`) y la cumbrera y
    las cuerdas de los lados (`cuerdas`); en la mesa (el
    amarre cuadrado), los cuadros del amarre de la pata explicada (`X` y `visible`), las juntas, los
    movimientos de la utilería y los cuadros de la escena (`cuadros_escena`). None si su escena todavía
    no tiene «En la práctica» con la utilería (practica.PRACTICAS y utileria.LUGAR_DE) ni en las de los 33
    (nudos/escenas33: el atado del video puesto en su lugar, con las demás cuerdas en `cuerdas`): el video deja
    el hueco. Atarla toma cerca de una hora en el as de guía; con `solo_guardado`, None si no está
    guardada. En los 33 con una tela que mueve el viento también la mueve (de 3 a 12 min); sin `mover_tela`, como la pide el
    video, se niega si falta (`practica33.con_tela`)."""
    from . import firme
    from . import practica as PR
    from . import prueba_falla as PF
    from . import repisa as RP
    from . import utileria as U
    spec = modelo.spec
    from . import escenas33 as E33
    ap = spec.video.aplicacion if spec.video is not None else None
    repisa = ap is not None and ap.escena in RP.PRACTICAS
    # Las de los 33 (nudos/escenas33) parten del atado del video, puesto en su lugar de nudos/lugares.py.
    de_33 = ap is not None and E33.tiene(spec) and spec.slug not in U.LUGAR_DE
    if not de_33 and (ap is None or not (repisa or ap.escena in PR.PRACTICAS) or spec.slug not in U.LUGAR_DE):
        return None
    P = poses_de(modelo)
    # De la aplicación, solo la escena: la voz y el título no cambian lo que hace el motor, y con ellos en la
    # huella cambiar una palabra volvía a atarla (51 min en el as de guía). Las de los 33 llevan también el
    # apretado: con las poses y el código del atado, es la huella de su atado (`atar`).
    huella = _huella(*[p.puntos for p in P], ap.escena, codigo_practica(ap.escena),
                     *([_codigo("nudos/repisa.py")] if repisa else []),
                     *([modelo.apretado.puntos if modelo.apretado is not None else np.zeros((0, 3))] if de_33 else []))
    dest = carpeta_cuadros(spec.slug)
    carpeta = dest / "practica"
    ruta_huella = carpeta / "huella.txt"

    def lista():
        """Como quedó guardada y, en los 33, con la tela que mueve su viento (practica33.con_tela)."""
        ap_ = {**U.cargar_aplicacion(carpeta), "huella": huella}
        if de_33:
            from .practica33 import con_tela
            try:
                ap_ = con_tela(ap_, spec.slug, dest / "tela", mover_tela and not solo_guardado, aviso)
            except ValueError as x:                 # falta, o salió con fallas
                if solo_guardado:
                    aviso(f"  {x}")
                    return None
                raise VideoError(str(x) if str(x).startswith(spec.slug) else f"{spec.slug}: {x}") from x
        return ap_ if de_33 else firme.en_una_curva(ap_)     # su cumbrera, si la hay, está puesta desde el primer cuadro
    if not rehacer and ruta_huella.exists() and ruta_huella.read_text(encoding="utf-8").strip() == huella \
            and (carpeta / "cuadros.npz").exists():
        return lista()
    if solo_guardado:
        return None
    t = time.time()
    aviso(f"  {spec.slug}: atando «En la práctica» con el motor (cerca de una hora)")
    if de_33:
        p = E33.aplicacion(spec, modelo, atar(modelo)[0], aviso)
    else:
        p = RP.PRACTICAS[ap.escena](spec, modelo, aviso) if repisa else PR.aplicacion(spec, modelo)
    if p.fallas:
        raise VideoError(f"{spec.slug}: «En la práctica» tiene fallas con el motor:\n  " + "\n  ".join(p.fallas))
    # Como la guarda prueba-falla (T21e): la mesa del amarre (`Mesa`), con sus juntas y sus movimientos, o el
    # árbol con el toldo (`Practica`).
    if de_33:
        pieza = p.pieza(ap.escena)
    elif isinstance(p, PR.Mesa):
        pieza = PF._pieza(p.X, p.fases, p.fallas, p.medidas,
                          extra={"visible": p.visible, "juntas": p.juntas, "movimientos": p.movimientos,
                                 "cuadros_escena": p.cuadros, "escena": ap.escena})
    else:
        pieza = PF._pieza(p.X, p.fases, p.fallas, p.medidas, solido=p.solido, extra=p.extra(ap.escena))
    PF.guardar("practica", {"aplicacion": pieza}, destino=dest)
    ruta_huella.write_text(huella, encoding="utf-8")
    aviso(f"  {spec.slug}: «En la práctica» atada en {(time.time() - t) / 60:.0f} min, "
          f"{getattr(p, 'cuadros', len(p.X))} cuadros")
    return lista()


# --------------------------------------------------------------------------
# La línea de tiempo
# --------------------------------------------------------------------------
@dataclass
class Cuadro:
    X: np.ndarray
    paso: int              # el paso al que va (o en el que está quieto); N + 1 es el apretado
    fase: str
    resaltado: tuple | None   # a lo largo de la cuerda (con largo fijo, en σ)
    titulo: int = 0        # el paso cuyo título se ve (0: el nombre del nudo solo)
    alfa: float = 1.0      # el del título
    camara: dict | None = None
    acercar: float = 0.0
    foco: np.ndarray | None = None   # el punto que sigue el foco (sin él, la punta de la cuerda)
    visible: float | None = None     # en una plantilla (T21d), hasta dónde se ve la cuerda (σ): lo de
                                     # después está en la mano, sin dibujarse. En un anillo, hasta su pescador
                                     # doble (`guia_tramos.visible_de`)
    # El video completo (T22b, nudos/montaje.py): la escena de su capítulo, el capítulo y, en un
    # cuadro quieto, la clave de su render (uno solo para todo el plano) y cuánto se acerca la
    # composición (1: el render entero; 1,08: el centro, un 8 % más cerca).
    escena: str = "estudio"
    capitulo: str = ""
    quieto: str | None = None
    zoom: float = 1.0
    # En «En la práctica» (T22b), el cuadro del motor que muestra: la cuerda, el toldo y lo demás de la
    # utilería los dibuja render/blender/utileria.py (T22c) con los datos de `video.practica`.
    practica: int | None = None
    # En una falla con cuerpos (nudos/fallas.py), dónde está cada uno: nombre → su matriz (4, 4). Y dónde lo puso
    # el motor, si se ve en otro lugar (una tabla que se zafa se apoya en la mesa): ahí se oye la cuerda.
    cuerpos: dict | None = None
    en_el_motor: dict | None = None
    # Si las puntas llevan la cinta: un cordel recién cortado (nudos/cortado.py), no.
    cinta: bool = True
    # Hasta dónde sigue el firme que se dibuja antes del nodo 0 (x, y), para que no se vea dónde empieza (`FIRME_SIGUE`,
    # `dibujada`).
    firme: np.ndarray | None = None

    def __post_init__(self):
        # Un anillo, con lo que no se ve recogido en su pescador doble: ningún cuadro lleva cuerda que no se dibuja.
        if np.ndim(self.visible):
            from .guia_tramos import recogido
            self.X = recogido(self.X, self.visible)

    @property
    def para_oir(self) -> dict | None:
        return self.en_el_motor or self.cuerpos


def _es_serie(spec, n: int) -> bool:
    """En una plantilla, un paso que termina una serie (`vueltas`, `ahorcados`): repite el
    movimiento del paso de antes."""
    if spec.plantilla is None or n > len(spec.pasos):
        return False
    hasta = spec.pasos[n - 1].hasta or ""
    return "-" not in hasta and hasta not in ("inicio", "cierre")


FOCO_MANO = (6.0, 12.0)   # d: el foco va pasando a la mano cuando la punta está a menos de esto
                          # de la punta del paso (con largo fijo, la punta de la cuerda puede estar
                          # lejos, al final de la cola de más)


def _foco_de(p) -> np.ndarray | None:
    """Con largo fijo (T21), la punta del tramo de la ficha de la pose; en un anillo, que no tiene punta, el medio del
    nudo: donde la otra cuerda pasa más cerca del medio de la gaza; si no, nada (el foco sigue la punta de la cuerda)."""
    if not hasattr(p, "tramo_ficha"):
        return None
    vis = getattr(p, "visible", None)
    if np.ndim(vis):
        return _medio_del_anillo(p.X, vis)[0]
    return np.asarray(p.X[p.tramo_ficha()[1]], float)


def _medio_del_anillo(X, visible) -> tuple[np.ndarray, np.ndarray]:
    """Donde la otra cuerda pasa más cerca del medio de la gaza, y el medio de la gaza."""
    X, a, b = np.asarray(X, float), int(visible[1]), int(visible[2])
    otra, gaza = np.vstack([X[:a], X[b:]]), X[(a + b) // 2]
    return otra[np.argmin(np.linalg.norm(otra - gaza, axis=1))], gaza


def _foco_apretado(X, visible) -> np.ndarray | None:
    """El foco al apretar un anillo: el nudo, entre la gaza y la cuerda que lleva las vueltas. En el pescador doble no puede ir:
    con el tirón queda detrás de la cámara, y la imagen salía negra y después borrosa. En los demás nudos, None (la punta)."""
    return np.mean(_medio_del_anillo(X, visible), axis=0) if np.ndim(visible) else None


def mano(X, h: float, visible=None) -> np.ndarray:
    """Dónde está la mano: la punta de la cuerda; en una plantilla (T21d), donde sale la cuerda, y en un anillo, el
    pescador doble."""
    if np.ndim(visible):
        from .guia_tramos import lugar_del_pescador
        return lugar_del_pescador(X, visible)[2]
    from .animar import cuerda_visible
    return np.asarray(cuerda_visible(X, h, visible)[0][-1], float)


def _foco_mano(p, destino) -> np.ndarray | None:
    """El foco mientras se ata: la punta del paso de llegada, y la mano `p` a medida que se
    acerca a ella."""
    if destino is None:
        return None
    p = np.asarray(p, float)
    d = float(np.linalg.norm((p - destino)[:2]))
    w = float(np.clip((FOCO_MANO[1] - d) / (FOCO_MANO[1] - FOCO_MANO[0]), 0.0, 1.0))
    w = w * w * (3 - 2 * w)
    return w * p + (1 - w) * destino


def simulacion(modelo, tramos: list[Tramo]) -> tuple[list[Cuadro], np.ndarray]:
    """Los cuadros de la simulación con sus pausas, y la velocidad del video en cada uno."""
    from .animar import _sin_corte
    spec = modelo.spec
    P = {p.n: p for p in poses_de(modelo)}
    ultimo = _sin_corte(modelo)[-1].n
    out: list[Cuadro] = []
    vel: list[float] = []
    h = modelo.pasos[-1].h

    def pausa(X, n, seg, res, titulo, foco=None, visible=None):
        for _ in range(round(seg * FPS)):
            out.append(Cuadro(np.asarray(X, float), n, "pausa", res, titulo, foco=foco, visible=visible))
            vel.append(1.0)

    primero = P[modelo.pasos[0].n]
    pausa(primero.puntos, primero.n, PAUSA_INICIO, primero.resaltado, primero.n, _foco_de(primero),
          getattr(primero, "visible", None))
    for t in tramos:
        apretar = t.modo == "apretar"
        res = None if apretar else P[t.n].resaltado
        destino = None if apretar else _foco_de(P[t.n])
        punta = None if apretar else getattr(P[t.n], "punta", None)
        fase_de = {}
        for nombre, (f0, f1) in t.fases.items():
            for f in range(f0, f1 + 1):
                fase_de[f] = nombre
        N0 = len(t.X[0])
        vis = getattr(t, "visible", None)
        for i, X in enumerate(t.X[1:], start=1):
            fase = fase_de.get(i, "recta")
            v = 1.0
            # La cámara rápida de T18, en una plantilla que todavía da cuerda; con la cuerda que sale
            # de la mano (T21d), el motor ya va a la velocidad del video.
            if spec.plantilla is not None and vis is None and fase in ("enhebrar", "recoger") and not apretar:
                if (len(X) - N0) * h >= LENTO:
                    v = MUY_RAPIDO if _es_serie(spec, t.n) else RAPIDO
            vi = None if vis is None else vis[i]
            # Con varias cuerdas, la mano lleva la punta de la que se mueve (`PoseCuerdas.punta`) o el pescador doble.
            en_mano = mano(X, h, vi) if punta is None or np.ndim(vi) else np.asarray(X[punta], float)
            out.append(Cuadro(np.asarray(X, float), t.n, fase, res, 0 if apretar else t.n,
                              foco=_foco_apretado(X, vi) if apretar else _foco_mano(en_mano, destino), visible=vi))
            vel.append(v)
        if apretar:
            vi = vis[-1] if vis is not None and np.ndim(vis[-1]) else None
            pausa(t.X[-1], t.n, PAUSA_FINAL, None, 0, _foco_apretado(t.X[-1], vi), vi)
        else:
            pausa(P[t.n].puntos, t.n, PAUSA, res, t.n, destino, getattr(P[t.n], "visible", None))
    if tramos and tramos[-1].modo != "apretar":
        pausa(P[ultimo].puntos, ultimo, PAUSA_FINAL - PAUSA, P[ultimo].resaltado, ultimo,
              _foco_de(P[ultimo]), getattr(P[ultimo], "visible", None))
    v = np.array(vel)
    # Los cambios de velocidad, suaves.
    k = max(1, int(RAMPA_VEL * FPS))
    v = np.convolve(np.pad(v, (k // 2, k - 1 - k // 2), mode="edge"), np.ones(k) / k, mode="valid")
    # El promedio de unos da 0,9999999999999999, y `retiempo` corría un cuadro cada tanto.
    v = np.where(np.abs(v - 1.0) < 1e-9, 1.0, v)
    return out, v


def retiempo(sim: list[Cuadro], vel: np.ndarray, fps: int) -> list[Cuadro]:
    """Los cuadros del video a `fps`, recorriendo la simulación a la velocidad `vel`. Un cuadro
    que cae entre dos de la simulación se interpola en línea recta, que es lo que `comprobar`
    verificó como libre; donde cambia la cantidad de nodos, se toma el más cercano."""
    paso_sim = FPS / fps                      # cuadros de la simulación por cuadro del video a 1×
    tau = np.concatenate([[0.0], np.cumsum(1.0 / vel[:-1])])   # el tiempo del video, en cuadros de 60
    out = []
    f = 0.0
    while f <= tau[-1] + 1e-9:
        k = int(np.clip(np.searchsorted(tau, f, side="right") - 1, 0, len(sim) - 1))
        c = sim[k]
        X, foco, vis = c.X, c.foco, c.visible
        if k + 1 < len(sim):
            u = (f - tau[k]) * vel[k]
            b = sim[k + 1]
            if len(b.X) == len(X) and u > 1e-9:
                X = X + u * (b.X - X)
                if foco is not None and b.foco is not None:
                    foco = foco + u * (b.foco - foco)
                if vis is not None and b.visible is not None:
                    vis = vis + u * (b.visible - vis)
            elif u > 0.5:
                c, X, foco, vis = b, b.X, b.foco, b.visible
        out.append(Cuadro(X, c.paso, c.fase, c.resaltado, c.titulo, foco=foco, visible=vis))
        f += paso_sim
    return out


def alfas(cuadros: list[Cuadro], fps: int) -> None:
    """El fundido de los títulos: cada uno aparece y se va en FUNDIDO s."""
    k = max(1, int(round(FUNDIDO * fps)))
    n = len(cuadros)
    i = 0
    while i < n:
        j = i
        while j < n and cuadros[j].titulo == cuadros[i].titulo:
            j += 1
        for m in range(i, j):
            a = 1.0
            if i > 0:
                a = min(a, (m - i + 1) / k)
            if j < n:
                a = min(a, (j - m) / k)
            cuadros[m].alfa = float(np.clip(a, 0.0, 1.0))
        i = j


# --------------------------------------------------------------------------
# La cámara
# --------------------------------------------------------------------------
def _mirar(pos, target):
    from .prueba_atar import _mirar as m
    return m(pos, target)


def az_de_la_ficha(spec) -> float:
    """Desde dónde se mira el nudo: la vista «3d» de la ficha (`AZ`) y, si la ficha lo gira (`Spec.giro`, formato
    v2.2), la cámara gira al revés alrededor de él, que en la imagen es lo mismo (Gabriel, 21 dic, en el prusik: «Sí,
    girarla»). La cuerda no se toca, así que el atado es el mismo. La luz y las demás cámaras salen de la primera."""
    return AZ - math.radians(spec.giro) if spec.giro else AZ


def toma(puntos, polar, az, aspecto, area=(0.03, 0.03, 0.97, 0.97), fov=FOV, justa: bool = False) -> dict:
    """La cámara que encuadra la caja de los puntos (de la mesa a lo más alto) dentro del área
    útil del cuadro (x0, y0, x1, y1, en fracciones, con y hacia abajo). `justa`, los puntos en vez de su caja."""
    P = np.asarray(puntos, float)
    x0, y0 = P[:, :2].min(axis=0)
    x1, y1 = P[:, :2].max(axis=0)
    z1 = max(float(P[:, 2].max()), 1.0)
    esquinas = P if justa else np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0.0, z1)])
    ax0, ay0, ax1, ay1 = area
    cx_t, cy_t = (ax0 + ax1) - 1.0, 1.0 - (ay0 + ay1)        # el centro del área, en [-1, 1]
    wx_t, wy_t = 2 * (ax1 - ax0), 2 * (ay1 - ay0)
    t = np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.5])
    d = 60.0
    th = math.tan(math.radians(fov) / 2)
    direc = np.array([math.sin(polar) * math.sin(az), -math.sin(polar) * math.cos(az), math.cos(polar)])
    for _ in range(12):
        M = _mirar(t + d * direc, t)
        R, pos = M[:3, :3], M[:3, 3]
        q = (esquinas - pos) @ R
        px = q[:, 0] / (-q[:, 2] * th * aspecto)
        py = q[:, 1] / (-q[:, 2] * th)
        hw, hh = d * th * aspecto, d * th
        t = t + R[:, 0] * ((px.min() + px.max()) / 2 - cx_t) * hw \
              + R[:, 1] * ((py.min() + py.max()) / 2 - cy_t) * hh
        d *= max((px.max() - px.min()) / wx_t, (py.max() - py.min()) / wy_t)
    return {"pos": t + d * direc, "target": t, "fov": fov, "aspecto": aspecto, "d": d,
            "centro": [float((x0 + x1) / 2), float((y0 + y1) / 2)],
            "extension": float(max(x1 - x0, y1 - y0) / 2)}


# d: más allá, la cámara de Blender no dibuja nada. Crece con la cámara a más de LEJOS_CRECE de lo que mira: en los últimos 2 s del reel
# del amarre diagonal desaparecían la mesa y el amarre, y el cierre del puño de mono salía vacío (25 dic). Que alcance en todos los
# videos lo mira `tests/test_montaje_de_todos.py`.
LEJOS = 500.0
LEJOS_CRECE = 375.0


def _lejos(c: dict) -> float:
    d = float(np.linalg.norm(np.subtract(c["pos"], c["target"])))
    return LEJOS if d <= LEJOS_CRECE else 2.0 * d


def _clave_lejos(c: dict) -> tuple:
    """Lo que pone el límite en la huella de un cuadro: nada con el de siempre, para que los cuadros hechos sirvan."""
    return () if _lejos(c) == LEJOS else (("lejos", round(_lejos(c), 3)),)


def _datos_camara(c: dict) -> dict:
    M = _mirar(np.asarray(c["pos"]), np.asarray(c["target"]))
    return {"matriz": M.T.ravel().tolist(), "fov": c["fov"], "aspecto": c["aspecto"],
            "cerca": 0.5, "lejos": _lejos(c)}


def _primer_cruce(X, h) -> float | None:
    from .cruces import encontrar_cruces
    return min((min(c.sa, c.sb) for c in encontrar_cruces(np.asarray(X, float), h)), default=None)


def puntos_del_nudo(X, h, s0=None, corrido: int = 0) -> np.ndarray:
    """La cuerda desde ANTES_DEL_NUDO d antes de su primer cruce (vista desde arriba) hasta la
    punta: el firme lejano sale del cuadro. Sin cruces, desde `s0` (el primer cruce del paso
    siguiente), con los nodos `corrido` que ese paso tiene de más en el firme."""
    X = np.asarray(X, float)
    propio = _primer_cruce(X, h)
    if propio is not None:
        return X[max(0, int((propio - ANTES_DEL_NUDO) / h)):]
    if s0 is not None:
        return X[max(0, int((s0 - ANTES_DEL_NUDO) / h) - corrido):]
    return X


def _sigma_primer_cruce(p) -> float | None:
    """El primer cruce del tramo de la ficha de una pose con largo fijo, en σ."""
    a, b = p.tramo_ficha()
    c = _primer_cruce(p.X[a:b + 1], p.h)
    return None if c is None else a * p.h + c


def _es_anillo(p) -> bool:
    """Si la cuerda de la toma es un anillo con sus dos firmes (el cordino del prusik): su ficha no termina en
    una punta, sino en el otro firme, y se ve hasta su pescador doble."""
    df = getattr(p, "dos_firmes", ())
    return bool(df) and bool(df[p._de_la_mano()])


def _nudo_del_video(p, s_otro=None, visible=None) -> tuple[int, int]:
    """Los nodos de una pose con largo fijo que encuadra la cámara: desde ANTES_DEL_NUDO antes
    de su primer cruce (sin cruces, del `s_otro` del paso siguiente) hasta la punta de la ficha. En un anillo
    (`_es_anillo`), lo que se dibuja: de una punta del pescador doble a la otra, por la gaza (lo que no se ve sigue
    derecho por donde va él), con lo que se ve en la pose o, apretado, con `visible`."""
    if _es_anillo(p):
        from .guia_tramos import ADELANTE, ATRAS
        nodos, a, b = p.visible if visible is None else visible
        lejos = int(math.ceil(nodos + (ATRAS + ADELANTE) / p.h))
        return max(int(a), int(a + b) // 2 - lejos), min(int(b) - 1, int(a + b) // 2 + lejos)
    a, b = p.tramo_ficha()
    s = _sigma_primer_cruce(p)
    s = s_otro if s is None else s
    return (a if s is None else max(a, int((s - ANTES_DEL_NUDO) / p.h))), b


def _poses_de_la_toma(P: dict, n: int) -> tuple:
    """Las poses de antes y de después del paso n con que se encuadra su toma. En un nudo de varias
    cuerdas, la de antes encuadra la cuerda que se mueve en el paso n: con la suya, que puede ser la otra,
    los nodos de la toma iban de una cuerda a la otra. En el pescador doble, en los pasos 2 y 5 (el
    primero de cada cuerda), entraban el depósito y la cola de las dos, y la cámara quedaba a 192 y 159 d;
    en los demás, a 56 u 80."""
    import dataclasses
    pa = P[n - 1] if n - 1 in P else P[n]
    pb = P[n] if n in P else pa
    mueve = getattr(pb, "mueve", None)
    if mueve is not None and getattr(pa, "mueve", mueve) != mueve:
        pa = dataclasses.replace(pa, mueve=mueve)
    return pa, pb


def _con_minimo(pts: np.ndarray) -> np.ndarray:
    """Los puntos, con una caja de SEMIANCHO_MIN d como mínimo alrededor de su centro."""
    c = (pts[:, :2].min(axis=0) + pts[:, :2].max(axis=0)) / 2
    caja = np.array([[c[0] + sx * SEMIANCHO_MIN, c[1] + sy * SEMIANCHO_MIN, 0.0]
                     for sx in (-1, 1) for sy in (-1, 1)])
    return np.vstack([pts, caja])


# Los que giran en el reel: los que así se ven al menos un 5 % más grandes al terminar (25 dic; medidos en los 36), menos el prusik,
# que mira como la ficha (Gabriel, 21 dic). El as de guía y el ballestrinque ganan menos, pero su 4K ya está aprobado así. La mariposa
# y la vuelta de braza giran porque sin girar, para que se vea la punta en una pausa (la 3 y la 4), la cámara se alejaba más del 30 %.
REEL_GIRA = {"eslinga-de-andamio", "fugitivo", "margarita", "media-llave-y-dos-cotes", "nudo-aguja", "nudo-de-liberacion-rapida",
             "presilla-de-alondra", "tensor-ajustable", "as-de-guia", "ballestrinque", "mariposa-alpina",
             "vuelta-de-braza"}


def tomas(modelo, sim: list[Cuadro], formato: str, continuo: float | None = None,
          elegidas: dict | None = None) -> tuple[dict, float]:
    """La toma de cada paso animado (al empezar, al terminar) en el formato, y el ángulo
    alrededor de la mesa de un nudo libre. En una plantilla, cada paso elige el ángulo que menos
    tapa la cuerda nueva; con `continuo` (rad, T22b), solo entre los que quedan a esa distancia del
    paso anterior, para que la cámara no dé media vuelta alrededor del nudo entre dos pasos.
    `elegidas` da, por paso, lo que no se elige solo (`montaje.TOMAS_ELEGIDAS`)."""
    from .animar import APRETAR_RECTO, cuerda_visible, de_plantilla, firmes_sujetos
    from .prueba_atar import _tapado
    F = FORMATOS[formato]
    asp = F["tam"][0] / F["tam"][1]
    area = F["area"]
    spec = modelo.spec
    P = {p.n: p for p in poses_de(modelo)}
    h = modelo.pasos[-1].h
    movidos: dict[int, list] = {}
    for c in sim:
        if c.fase != "pausa":
            # En una plantilla (T21d), solo lo que se ve: lo que está en la mano espera donde va a
            # quedar, y abriría la toma de los primeros pasos hasta el amarre terminado.
            movidos.setdefault(c.paso, []).append(cuerda_visible(c.X, h, c.visible)[0])

    def vista(p):
        return cuerda_visible(p.puntos, h, getattr(p, "visible", None))[0]

    pts_de, enteros = {}, {}
    # El pescador doble de un anillo va lejos cuando está en la mesa y alto cuando está cerca: con la caja, que lo supone alto
    # y lejos, la cámara quedaba hasta un tercio más atrás.
    justa = spec.plantilla is None and _es_anillo(P[max(P)])
    parado = max(P) if spec.en_anillo else None      # el paso que levanta el anillo
    for n, Xs in movidos.items():
        if n == parado:
            pts_de[n] = P[n].X[slice(*_nudo_del_video(P[n]))]
            continue
        A = vista(P[n - 1]) if n - 1 in P else vista(P[n])
        B = vista(P[n]) if n in P else Xs[-1]
        if spec.plantilla is None:
            # Con largo fijo (T21), los mismos nodos son la misma cuerda en todos los pasos: la
            # toma va de ANTES_DEL_NUDO antes del primer cruce a la punta de la ficha, sin el
            # depósito ni la cola de más.
            pa, pb = _poses_de_la_toma(P, n)
            if n not in P and spec.slug in APRETAR_RECTO:
                # El firme que gira para quedar recto no aleja la cámara: cuenta donde estaba. Con él, el nudo apretado
                # salía un cuarto más chico.
                Xs = [np.array(x, float) for x in Xs]
                for a, b in firmes_sujetos(pb):
                    for x in Xs:
                        x[a:b] = pb.X[a:b]

            def lo_de(sB):
                """Lo que cuenta en las dos pausas y mientras se mueve, si la toma empieza en el cruce sB."""
                ia, ib = _nudo_del_video(pa, sB), _nudo_del_video(pb, sB)
                i0, i1 = min(ia[0], ib[0]), max(ia[1], ib[1])
                return (np.vstack([pa.X[ia[0]:ia[1] + 1], pb.X[ib[0]:ib[1] + 1]]),
                        np.vstack([np.asarray(x)[i0:i1 + 1] for x in Xs[::10]]))

            sB = _sigma_primer_cruce(pb)
            if (spec.slug, n) in ENCUADRE_CERCA:        # la toma de antes, también si el paso no tiene cruces propios
                enteros[n] = _con_minimo(np.vstack(lo_de(sB)))
            cerca = spec.slug in ENCUADRE_CERCA or (spec.slug, n) in ENCUADRE_CERCA
            if sB is None and cerca:
                sB = next((x for k in sorted(P) if k > pb.n and (x := _sigma_primer_cruce(P[k])) is not None),
                          None)
            pausas, mov = lo_de(sB)
            if cerca:
                lo, hi = pausas[:, :2].min(axis=0) - ENCUADRE_MARGEN, pausas[:, :2].max(axis=0) + ENCUADRE_MARGEN
                mov = mov[np.all((mov[:, :2] >= lo) & (mov[:, :2] <= hi), axis=1)]
                if alto := ENCUADRE_ALTO.get((spec.slug, n)):
                    mov = np.vstack([mov, np.c_[pausas[:, :2], np.full(len(pausas), alto)]])
            if _es_anillo(pb) and n not in P:
                # Apretado, las vueltas quedan en 8 d de los 53 que tenían: la toma llega cerca del nudo, y el pescador doble
                # sale del cuadro con el tirón.
                from .vueltas_juntas import de_cerca
                pts_de[n] = de_cerca(Xs[-1], pb)
                continue
            if _es_anillo(pb):
                # En un anillo, el pescador doble sale siempre en el cuadro (Gabriel, 22 dic: «Apruebo»). Lo que no se ve
                # ya está recogido en él (`Cuadro`).
                a, b = (int(q) for q in pb.visible[1:])
                mov = np.vstack([np.asarray(x)[a:b] for x in Xs[::10]])
            pts = _con_minimo(np.vstack([pausas, mov]))
        else:
            pts = np.vstack([A, B] + [np.asarray(x) for x in Xs[::10]])
            e = spec.encuadre
            if e is not None:
                m = 3.0
                dentro = ((pts[:, 0] > e.x[0] - m) & (pts[:, 0] < e.x[1] + m)
                          & (pts[:, 1] > e.y[0] - m) & (pts[:, 1] < e.y[1] + m))
                pts = pts[dentro]
        pts_de[n] = pts
    az_ficha = az_libre = az_de_la_ficha(spec)
    if spec.plantilla is None and asp < 1 and parado is None and spec.slug in REEL_GIRA:
        # El vertical puede girar el nudo hasta 90° respecto de la ficha (Gabriel, 25 nov), para
        # que salga más grande: el ángulo que deja la cámara más cerca del nudo
        # terminado. La previa del reel, igual que el 4K (25 dic). Un apretado que se acerca solo
        # (`ENCUADRE_CERCA`) no cambia el ángulo de los demás pasos.
        ultimo = max(n for n in pts_de if n in P or not justa)
        fin = enteros.get(ultimo, pts_de[ultimo])
        cands = [az_ficha + math.radians(30 * k) for k in range(-3, 4)]
        az_libre = min(cands, key=lambda a: (round(toma(fin, POLAR, a, asp, area, justa=justa)["d"], 1),
                                             abs(a - az_ficha)))
    out = {}
    for n, pts in pts_de.items():
        az = az_libre
        if spec.plantilla is not None:
            ref = n if n in P else max(P)
            solido, _ = de_plantilla(spec, ref)
            B = P[ref].puntos
            res = P[ref].resaltado
            r0 = int(round(res[0] / h)) if res else 0
            r1 = int(round(res[1] / h)) if res else len(B)
            nueva = B[r0:r1:4] if r1 > r0 else B[::8]
            mejor = None
            previo = out[max(out)][2] if (continuo is not None and out) else None
            if previo is None:
                candidatos = [(AZ + math.radians(30 * k), min(k, 12 - k)) for k in range(12)]
            else:
                pasos_ = int(math.floor(continuo / math.radians(30) + 1e-9))
                candidatos = [(previo + math.radians(30 * j), abs(j)) for j in range(-pasos_, pasos_ + 1)]
            if previo is not None and (elegidas or {}).get(n, {}).get("sin_giro"):
                candidatos = [(previo, 0)]
            for cand, lejos in candidatos:
                c = toma(pts, POLAR, cand, asp, area)
                clave = (round(_tapado(c, nueva, solido), 2), lejos)
                if mejor is None or clave < mejor[0]:
                    mejor = (clave, cand)
            az = mejor[1]
            if n not in P:      # el apretado mira como el último paso
                az = out[max(out)][2] if out else az
        out[n] = (*(toma(pts, POLAR, az + g, asp, area, justa=justa) for g in (-GIRO / 2, GIRO / 2)), az)
        parte = ENCUADRE_PARTE.get((spec.slug, n, formato), ENCUADRE_PARTE.get((spec.slug, n)))
        if parte is not None and n in enteros:
            lejos = (toma(enteros[n], POLAR, az + g, asp, area, justa=justa) for g in (-GIRO / 2, GIRO / 2))
            out[n] = (*(_mezclar(a, c, u) for a, c, u in zip(lejos, out[n], parte)), az)
        for i, k in enumerate((n - 1, n)):      # la partida, con la punta donde la dejó el paso de antes; la llegada, con la suya
            clave = (spec.slug, k, "vertical" if asp < 1 else "horizontal")
            if parte := ENCUADRE_PUNTA.get(clave):
                X = P[k].puntos if k in P else movidos[k][-1]
                atado = entre_cruces(X, h) if clave in ENCUADRE_AL_NUDO else lo_atado(P, k, X, spec.plantilla is not None)
                c = _hacia_la_punta(out[n][i], atado,
                                    puntas_vistas(X, h, P.get(k, P[max(P)]), k not in P), az + (i - 0.5) * GIRO, asp, area, parte)
                out[n] = (c, *out[n][1:]) if i == 0 else (out[n][0], c, az)
        if (justa and n not in P or n == parado) and n - 1 in out:       # el anillo se junta, o se levanta, desde la toma de antes
            out[n] = (out[n - 1][1], *out[n][1:])
    for n, e in (elegidas or {}).items():
        if "llega" in e and n in out:
            giro, polar = map(math.radians, e["llega"])
            c = toma(pts_de[n], polar, AZ + giro, asp, area)
            out[n] = (out[n][0], c, out[n][2])
            if n + 1 in out:       # el siguiente sale de ahí: entre los dos, la cámara no se mueve
                out[n + 1] = (c, *out[n + 1][1:])
    return {n: v[:2] for n, v in out.items()}, az_libre


def lo_atado(P: dict, k: int, X, plantilla: bool) -> np.ndarray:
    """Lo que hay que ver de la cuerda X en la pausa del paso k (o ya apretada, después del último), sin el camino de la mano:
    el nudo, como en `tomas`, o en una plantilla todo lo que se ve."""
    from .animar import cuerda_visible
    p = P.get(k, P[max(P)])
    if plantilla:
        return cuerda_visible(X, p.h, getattr(p, "visible", None))[0] if k in P else np.asarray(X, float)
    s = next((x for m in sorted(P) if m >= p.n and (x := _sigma_primer_cruce(P[m])) is not None), None)
    a, b = _nudo_del_video(p, s)
    if a >= b:          # el primer cruce que viene queda más allá de la punta de este paso (la margarita, 1)
        a, b = p.tramo_ficha()
    return np.asarray(X, float)[a:b + 1]


def entre_cruces(X, h: float) -> np.ndarray:
    """El nudo solo: de cada cuerda de X, del primer cruce al último, con 1 d de más a cada lado."""
    from .cruces import encontrar_cruces
    X = np.asarray(X, float)
    junto = np.linalg.norm(np.diff(X, axis=0), axis=1) <= 3 * h      # lo que une una cuerda con la otra no es cuerda
    s = np.sort([v for c in encontrar_cruces(X, h, junto) for v in (c.sa, c.sb)]) / h
    cortes = [0, *np.flatnonzero(~junto) + 1, len(X)]
    return np.vstack([X[max(i, int(q[0] - 1 / h)):min(j, int(q[-1] + 1 / h) + 1)]
                      for i, j in zip(cortes, cortes[1:]) if len(q := s[(s >= i) & (s < j)])])


def _hacia_la_punta(c0: dict, nudo: np.ndarray, puntas: np.ndarray, az: float, asp: float, area, parte: float) -> dict:
    """La toma c0, corrida una parte hacia la que encuadra lo atado y la punta. No se acerca nunca."""
    c = toma(np.vstack([nudo, puntas]), POLAR, az, asp, area, justa=True)
    v = c["pos"] - c["target"]
    c["pos"] = c["target"] + v * max(1.0, float(np.linalg.norm(np.subtract(c0["pos"], c0["target"])) / np.linalg.norm(v)))
    return _mezclar(c0, c, parte)


def _mezclar(c0: dict, c1: dict, u: float) -> dict:
    from .prueba_atar import _mezclar as m
    return m(c0, c1, u)


def _acercada(c: dict, u: float) -> dict:
    out = dict(c)
    pos, t = np.asarray(c["pos"]), np.asarray(c["target"])
    out["pos"] = t + (1 - u * u * (3 - 2 * u) * ACERCAR) * (pos - t)
    return out


def poner_camaras(cuadros: list[Cuadro], ts: dict, fps: int) -> None:
    """La cámara de cada cuadro: dentro de un paso, de su toma de partida a la de llegada (el
    giro lento); en la pausa, quieta QUIETA s y después, en CAMBIO s, hasta la del paso
    siguiente. En la pausa final, se acerca un ACERCAR."""
    pasos = sorted(ts)
    rango = {}
    for i, c in enumerate(cuadros):
        if c.fase != "pausa":
            r = rango.setdefault(c.paso, [i, i])
            r[1] = i
    for i, c in enumerate(cuadros):
        if c.fase != "pausa":
            f0, f1 = rango[c.paso]
            c.camara = _mezclar(*ts[c.paso], (i - f0) / max(1, f1 - f0))
    final = [i for i, c in enumerate(cuadros) if c.fase == "pausa" and c.paso == pasos[-1]
             and i > rango[pasos[-1]][1]]
    for i, c in enumerate(cuadros):
        if c.fase != "pausa":
            continue
        if c.paso not in rango or i < rango[c.paso][0]:
            c.camara = ts[pasos[0]][0]
            continue
        j = pasos.index(c.paso)
        t = (i - rango[c.paso][1]) / fps
        if j + 1 < len(pasos):
            u = min(1.0, max(0.0, (t - QUIETA) / CAMBIO))
            c.camara = _mezclar(ts[c.paso][1], ts[pasos[j + 1]][0], u)
        else:
            u = (i - final[0]) / max(1, len(final) - 1) if final else 0.0
            c.camara = _acercada(ts[c.paso][1], u)


# --------------------------------------------------------------------------
# Los títulos
# --------------------------------------------------------------------------
TITULO_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face {{ font-family: "Big Shoulders Display"; font-weight: 700; src: url("fuentes/big-shoulders-display-latin-700-normal.woff2"); }}
@font-face {{ font-family: "Big Shoulders Display"; font-weight: 800; src: url("fuentes/big-shoulders-display-latin-800-normal.woff2"); }}
@font-face {{ font-family: "IBM Plex Mono"; font-weight: 500; src: url("fuentes/ibm-plex-mono-latin-500-normal.woff2"); }}
@font-face {{ font-family: "Literata"; font-weight: 600; src: url("fuentes/literata-latin-600-normal.woff2"); }}
html, body {{ margin: 0; background: transparent; }}
body {{ width: {w}px; height: {h}px; position: relative; overflow: hidden; }}
.tarjeta {{ position: absolute; {lugar} max-width: {ancho}px; padding: {pad}px {padx}px;
  background: rgba(247, 249, 250, 0.90); border-radius: {radio}px; color: #16202f;
  box-shadow: 0 {sombra}px {sombra2}px rgba(22, 32, 47, 0.10); }}
.nudo {{ font-family: "Big Shoulders Display"; font-weight: 800; text-transform: uppercase;
  font-size: {f_nudo}px; line-height: 0.9; letter-spacing: 0.01em; }}
.fila {{ display: flex; align-items: baseline; gap: {gap}px; }}
.num {{ font-family: "Big Shoulders Display"; font-weight: 700; font-size: {f_num}px; line-height: 0.9;
  color: #d1801a; font-variant-numeric: tabular-nums; }}
.de {{ font-family: "IBM Plex Mono"; font-weight: 500; font-size: {f_de}px; text-transform: uppercase;
  letter-spacing: 0.09em; color: #586273; }}
.t {{ font-family: "Literata"; font-weight: 600; font-size: {f_t}px; line-height: 1.18; margin-top: {mt}px;
  text-wrap: balance; }}
.nudo + .fila {{ margin-top: {mt}px; }}
</style></head><body><div class="tarjeta" id="t">{contenido}</div></body></html>"""


def _html_titulo(formato: str, nudo: str, n: int | None, total: int, titulo: str | None) -> str:
    import html as h
    F = FORMATOS[formato]
    w, hh = F["css"]
    vertical = formato == "vertical"
    if vertical:
        lugar = f"left: {round(w * 0.06)}px; top: {round(hh * 0.11)}px;"
        ancho = round(w * 0.86)
        f = 1.6
    else:
        lugar = f"left: {round(w * 0.05)}px; bottom: {round(hh * 0.06)}px;"
        ancho = round(w * 0.55)
        f = 1.15
    partes = []
    if n is None or n == 1:
        partes.append(f'<div class="nudo">{h.escape(nudo)}</div>')
    if n is not None:
        partes.append(f'<div class="fila"><span class="num">{n}</span>'
                      f'<span class="de">Paso {n} de {total}</span></div>')
        partes.append(f'<div class="t" id="texto">{h.escape(titulo or "")}</div>')
    return TITULO_HTML.format(
        w=w, h=hh, lugar=lugar, ancho=ancho, pad=round(18 * f), padx=round(26 * f), radio=round(14 * f),
        sombra=round(4 * f), sombra2=round(18 * f), f_nudo=round(64 * f), f_num=round(58 * f),
        f_de=round(19 * f), f_t=round(40 * f), gap=round(14 * f), mt=round(6 * f),
        contenido="".join(partes))


def titulos(modelo, formatos: list[str]) -> dict[tuple[str, int], Image.Image]:
    """La imagen del título de cada paso (y la del nombre del nudo solo, con la clave 0) en
    cada formato, dibujada por Edge con las fuentes del sitio sobre fondo transparente."""
    from .exportar import SITIO
    from .ficha import terminos_encontrados
    from .imprimir import chrome
    spec = modelo.spec
    total = len(spec.pasos)
    textos = {p.n: p.titulo for p in spec.pasos}
    malos = terminos_encontrados(" ".join([spec.nombre, *textos.values()]))
    if malos:
        raise VideoError(f"{spec.slug}: el título usa términos de sección: {', '.join(malos)}")
    out = {}
    with tempfile.TemporaryDirectory(prefix="nudos-titulos-") as tmp, chrome() as navegador:
        raiz = Path(tmp)
        shutil.copytree(SITIO / "vendor" / "fuentes", raiz / "fuentes")
        srv, url = _servir(raiz)
        for formato in formatos:
            F = FORMATOS[formato]
            w, hh = F["css"]
            ctx = navegador.new_context(viewport={"width": w, "height": hh},
                                        device_scale_factor=F["tam"][0] / w, color_scheme="light")
            try:
                pagina = ctx.new_page()
                for n in [0, *textos]:
                    ruta = raiz / f"{formato}-{n}.html"
                    ruta.write_text(_html_titulo(formato, spec.nombre, n or None, total,
                                                 textos.get(n)), encoding="utf-8")
                    pagina.goto(url + ruta.name, wait_until="load")
                    pagina.evaluate("async () => { await document.fonts.ready; return true; }")
                    if n:
                        lineas = pagina.evaluate(
                            "() => { const e = document.getElementById('texto');"
                            " return Math.round(e.getBoundingClientRect().height /"
                            " parseFloat(getComputedStyle(e).lineHeight)); }")
                        if lineas > 2:
                            raise VideoError(f"{spec.slug}: el título del paso {n} no cabe en dos "
                                             f"líneas en el formato {formato} ({lineas}).")
                    png = pagina.screenshot(type="png", omit_background=True)
                    im = Image.open(io.BytesIO(png)).convert("RGBA")
                    if im.size != tuple(F["tam"]):
                        im = im.resize(F["tam"], Image.Resampling.LANCZOS)
                    out[(formato, n)] = im
            finally:
                ctx.close()
        srv.shutdown()
        srv.server_close()
    return out


def _servir(raiz: Path):
    """Un servidor local de la carpeta: Chrome no carga fuentes desde file://."""
    import functools
    import http.server
    import threading

    class Callado(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Callado, directory=str(raiz)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


# --------------------------------------------------------------------------
# Blender y ffmpeg
# --------------------------------------------------------------------------
# Lo que cambia el dibujo de un cuadro: la escena y los materiales del aspecto de T20b.
CODIGO_RENDER = ("render/blender/escena.py", "render/blender/aspecto.py", "render/blender/video.py",
                 "render/blender/seguidos.py", "nudos/blender.py", "nudos/trenza.py")


def puntas_vistas(X, h: float, pose, apretado: bool = False) -> np.ndarray:
    """La punta que se ve de la cuerda X de `pose`: donde termina o, en una plantilla, donde sale de la mano. Con varias
    cuerdas, la de la que se mueve; al apretar, la de cada una (y X es ya lo que se ve)."""
    from .animar import cuerda_visible
    X, cortes = np.asarray(X, float), getattr(pose, "cortes", None)
    if cortes is not None:
        return X[np.asarray(cortes[1:]) - 1 if apretado else [pose.punta]]
    return (X if apretado else cuerda_visible(X, h, getattr(pose, "visible", None))[0])[-1:]


def visto(c: Cuadro, h: float) -> tuple[np.ndarray, np.ndarray]:
    """Lo que se dibuja de la cuerda de un cuadro y el σ de cada punto: toda, o en una plantilla
    (T21d) hasta donde sale de la mano."""
    from .animar import cuerda_visible
    return cuerda_visible(c.X, h, c.visible)


def rumbo_firme(X, h: float) -> np.ndarray:
    """Hacia dónde sigue el firme más allá del nodo 0, visto desde arriba (unitario)."""
    d = np.asarray(X[0], float)[:2] - np.asarray(X[int(round(FIRME_EMPALME / h))], float)[:2]
    return d / np.linalg.norm(d)


def _firme_que_se_agrega(X, h: float, lejos) -> np.ndarray:
    """Los nodos del firme que se dibuja más largo, desde el punto `lejos` (x, y) hasta el nodo que está a FIRME_EMPALME d del
    arranque, sin él: apoyados en la mesa y en la dirección de la cuerda; derecho, si `lejos` queda por ahí, y si no, con una
    curva suave, para que lo de lejos no se mueva cuando el arranque gira. Ninguno, si el arranque ya llega hasta `lejos`."""
    X, m = np.asarray(X, float), int(round(FIRME_EMPALME / h))
    p, d = X[m, :2], rumbo_firme(X, h)
    v = np.asarray(lejos, float) - p
    largo = float(v @ d)
    if largo < FIRME_EMPALME + 1:
        return np.zeros((0, 3))
    # Cerca del punto, lo que falta de lado doblaría la cuerda de golpe: ahí sigue derecho.
    e = p + largo * d + (v - largo * d) * float(np.clip((largo - 5) / 20, 0, 1))
    q = p + d * 0.4 * min(largo, 25.0)
    u = np.linspace(0, 1, 400)[:, None]
    C = (1 - u) ** 2 * p + 2 * (1 - u) * u * q + u ** 2 * e
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    a = np.arange(int(s[-1] / h), 0, -1) * h
    baja = max(FIRME_EMPALME, min(math.sqrt(6 * FIRME_BAJA * max(X[m, 2] - 1.5, 0.0)), 0.8 * float(s[-1])))
    t = np.clip(a / baja, 0, 1)
    sube = (X[m, 2] - X[m + 1, 2]) / h * baja
    z = X[m, 2] * (2 * t ** 3 - 3 * t ** 2 + 1) + sube * (t ** 3 - 2 * t ** 2 + t) + 0.5 * (3 * t ** 2 - 2 * t ** 3)
    return np.c_[np.interp(a, s, C[:, 0]), np.interp(a, s, C[:, 1]), np.maximum(z, 0.5)]


def dibujada(c, h: float) -> tuple[np.ndarray, np.ndarray]:
    """La cuerda que dibuja Blender y el σ de cada punto: lo que se ve (`visto`) y, con `Cuadro.firme`, más firme antes del
    nodo 0. Su σ es negativo: la trenza sigue de largo. Los primeros FIRME_EMPALME d van con el tramo de más: ahí el motor
    sujeta la cuerda, y al empujarla se levantaba en unos pocos cuadros."""
    X, s = visto(c, h)
    mas = np.zeros((0, 3)) if getattr(c, "firme", None) is None else _firme_que_se_agrega(X, h, c.firme)
    if not len(mas):
        return X, s
    m = int(round(FIRME_EMPALME / h))
    return np.vstack([mas, X[m:]]), np.concatenate([s[m] - np.arange(len(mas), 0, -1) * h, s[m:]])


def firme_de_mas(c, h: float) -> int:
    """Los nodos que se dibujan antes del nodo 0 (`Cuadro.firme`)."""
    if getattr(c, "firme", None) is None:
        return 0
    return max(0, len(_firme_que_se_agrega(visto(c, h)[0], h, c.firme)) - int(round(FIRME_EMPALME / h)))


def velocidad_vista(cuadros: list[Cuadro], i: int, fps: int, h: float):
    """La velocidad de cada punto de lo que se dibuja (`_velocidad`); la del firme de más, con lo que se movió él."""
    v = _velocidad(cuadros, i, fps, h)
    if v is None or getattr(cuadros[i], "firme", None) is None:
        return v
    mas = [_firme_que_se_agrega(visto(c, h)[0], h, c.firme) if c is not None and c.firme is not None
           and len(c.X) == len(cuadros[i].X) else np.zeros((0, 3))
           for c in (cuadros[i - 1] if i else None, cuadros[i], cuadros[i + 1] if i + 1 < len(cuadros) else None)]
    if not len(mas[1]):
        return v
    m = int(round(FIRME_EMPALME / h))
    a, b = (0 if len(mas[0]) else 1), (2 if len(mas[2]) else 1)
    n = min(len(mas[a]), len(mas[b]))
    if a == b:
        w = np.repeat(np.asarray(v[m:m + 1], float), len(mas[1]), axis=0)
    else:
        w = (mas[b][-n:] - mas[a][-n:]) * (fps / (b - a))
        w = np.vstack([np.repeat(w[:1], max(0, len(mas[1]) - n), axis=0), w])[-len(mas[1]):]
    return np.vstack([w, v[m:]])


def _velocidad(cuadros: list[Cuadro], i: int, fps: int, h: float):
    """La velocidad (d/s) de cada punto de lo que se dibuja en el cuadro i (`visto`), para el
    desenfoque de movimiento: la de sus nodos y, en una plantilla (T21d), la de la punta que sale
    de la mano, con las de los cuadros vecinos. None si la cuerda cambia de largo ahí."""
    from .aspecto import velocidad_nodos
    c = cuadros[i]
    v = velocidad_nodos(cuadros, i, fps)
    if v is None or c.visible is None or np.ndim(c.visible):
        return v
    X, s = visto(c, h)
    out = np.array(v[:len(X)], float)
    if s[-1] - (len(X) - 1) * h > 1e-9 or len(X) < len(c.X):
        def punta(j):
            return visto(cuadros[j], h)[0][-1]
        a = punta(i - 1) if i > 0 and cuadros[i - 1].visible is not None else None
        b = punta(i + 1) if i + 1 < len(cuadros) and cuadros[i + 1].visible is not None else None
        p = X[-1]
        if a is not None and b is not None:
            out[-1] = (b - a) * (fps / 2)
        elif b is not None:
            out[-1] = (b - p) * fps
        elif a is not None:
            out[-1] = (p - a) * fps
    return out


def tramos_de(c, n: int, h: float, dos: bool) -> list:
    """Los tramos de material de los n nodos que se dibujan de un cuadro (`dibujada`, `prueba_atar._tramos`). Sin la cinta
    (`Cuadro.cinta`), las puntas son de cuerda."""
    from .prueba_atar import _tramos
    k = firme_de_mas(c, h)
    tramos = _tramos(n - k, h, c.resaltado, dos and not k)
    if k:
        tramos = [[0, k, 0]] + [[a + k, b + k, m] for a, b, m in tramos]
    return tramos if getattr(c, "cinta", True) else [[a, b, 0 if m == 2 else m] for a, b, m in tramos]


def _clave(c: Cuadro, h: float, dos: bool, formato: str, base: str, foco: float = 0.0, vel=None) -> str:
    cam = _datos_camara(c.camara)
    X, s = dibujada(c, h)
    # La punta que sale de la mano (T21d) se dibuja en su σ: va en la huella con la cuerda. En un anillo, hasta dónde se ve.
    extra = [] if c.visible is None else np.round(c.visible, 4).tolist() if np.ndim(c.visible) else [round(float(s[-1]), 4)]
    return _huella(np.round(X, 5), tramos_de(c, len(X), h, dos), *extra,
                   np.round(cam["matriz"], 6).tolist(), c.camara["centro"], round(c.camara["extension"], 4),
                   formato, base, round(foco, 3), None if vel is None else np.round(vel, 2), *_clave_lejos(c.camara))


def rutas_de(modelo, cuadros: list[Cuadro], formato: str, mallas) -> list[Path]:
    """La ruta del render de cada cuadro, con la huella de lo que muestra: la cuerda, la cámara,
    el foco y la velocidad (el desenfoque de movimiento). Cuadros iguales (las pausas) comparten
    ruta."""
    from . import blender
    from .aspecto import focos
    F = FORMATOS[formato]
    h = modelo.pasos[-1].h
    dos = modelo.spec.plantilla is not None
    dest = carpeta_cuadros(modelo.spec.slug) / formato
    base = _huella(mallas, F["muestras"], F["tam"], _codigo(*CODIGO_RENDER), blender.APLASTAR, CYCLES,
                   PUNTA, "tapas", "sigma", _aspecto_video(modelo, cuadros, mallas), GPU_VIDEO)
    fs = focos(cuadros, F["fps"])
    return [dest / f"r-{_clave(c, h, dos, formato, base, fs[i], velocidad_vista(cuadros, i, F['fps'], h))}.png"
            for i, c in enumerate(cuadros)]


def _aspecto_video(modelo, cuadros: list[Cuadro], mallas) -> dict:
    """Lo que el lote de render/blender/video.py lleva del aspecto (T20b): el motor, sus ajustes,
    el aspecto, la mesa, el fondo, la luz y el estilo de la cuerda."""
    from .aspecto import ESCENA_VIDEO, VIDEO, escenario_video, estilo_video, lote_video
    az = _az_de(cuadros)
    color = modelo.spec.cuerdas[0].color if modelo.spec.cuerdas else "azul"
    return {**lote_video(ESCENA_VIDEO, az), **escenario_video([c.X for c in cuadros], mallas, az),
            "estilo": estilo_video(color), "resaltado": VIDEO[ESCENA_VIDEO].resaltado}


def _az_de(cuadros: list[Cuadro]) -> float:
    """El azimut de la cámara del primer cuadro: la luz y el sol se orientan según él."""
    c = cuadros[0].camara
    d = np.asarray(c["pos"], float) - np.asarray(c["target"], float)
    return float(math.atan2(d[0], -d[1]))


RENDER_VIDEO = RAIZ / "render" / "blender" / "video.py"
# Con qué dibuja Blender el video (la mejora 28; Gabriel: «Sí, prográmala», 1 dic): con Vulkan, del 7 al 19 % menos por
# cuadro que con OpenGL, y a ciegas no se vio diferencia. Ocupa más tarjeta (armado.MEMORIA). Va en la huella de cada
# cuadro. Las fichas (render/blender/escena.py, con Cycles) se abren como siempre.
GPU_VIDEO = "vulkan"
ADELANTE = 48              # mallas que se preparan por delante de Blender, como mucho


def orden_blender(guion, lote, gpu: str = GPU_VIDEO) -> list[str]:
    """La orden que abre Blender sin ventana para dibujar el `lote` con el `guion`, con la GPU `gpu` (vulkan u opengl)."""
    from . import blender
    return [blender.ejecutable(), "--gpu-backend", gpu, "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(guion), "--", "--lote", str(lote)]
# Lo que cambia cómo dibuja Cycles en el video (render/blender/video.py; Gabriel, 26 nov): el
# cuadro entero de una vez y el muestreo adaptativo más permisivo (Blender trae 0,01). Va en la
# huella de cada cuadro.
CYCLES = {"teselas": False, "umbral_adaptativo": 0.03}


def _procesos() -> int:
    """Los procesos para las mallas y para armar: los núcleos que quedan, hasta 8, o menos si
    NUDOS_PROCESOS lo pide. Con otras sesiones corriendo, armar el 4K con 8 procesos dejaba la
    computadora sin memoria (28 nov), y con 2 se armó."""
    n = max(1, min(8, (os.cpu_count() or 4) - 2))
    if os.environ.get("NUDOS_PROCESOS", "").strip():
        from .procesos import cuantos
        n = min(n, cuantos())
    return n


# Lo que cada proceso de las mallas carga una vez: las mallas del anfitrión y sus muestras.
_MALLAS = None
_SOLIDOS = None
_CUERPOS: list = []


def _iniciar_mallas(escena: str, aplastar: bool) -> None:
    global _MALLAS, _SOLIDOS, _CUERPOS
    from . import blender
    _MALLAS = json.loads(Path(escena).read_text(encoding="utf-8"))["mallas"]
    _SOLIDOS = blender._muestras_solidos(_MALLAS) if aplastar else None
    # El cuerpo de cada sólido, en el mismo orden (None si no se mueve).
    _CUERPOS = [m.get("cuerpo") for m in _MALLAS if m["rol"] in blender.SOLIDOS]


PUNTA = (1.5, 25.0)   # d y grados: el largo de la punta que se suaviza, y el codo desde el que se suaviza


def punta_suave(X, h: float, largo: float = PUNTA[0], umbral: float = PUNTA[1]) -> np.ndarray:
    """La cuerda con la punta sin codo, para dibujarla: si en los últimos `largo` d la cuerda
    dobla más de `umbral` grados en un solo nodo, esa parte se dibuja sobre una curva suave
    (Bézier cuadrática) que sale con la dirección de la cuerda y llega a la misma punta. En los
    cuadros del motor, la mano que lleva la punta puede doblar el último tramo en ángulo, y el
    remate se veía como un codo (T18). La punta no se mueve; solo cambia cómo llega a ella."""
    X = np.asarray(X, float)
    k = int(round(largo / h))
    if len(X) < k + 3:
        return X
    P = X[-k - 2:]
    d = np.diff(P, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-12)[:, None]
    giro = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", d[:-1], d[1:]), -1, 1)))
    if giro.max() <= umbral:
        return X
    p0, p2 = X[-k - 1], X[-1]
    t0 = d[0]
    p1 = p0 + t0 * np.linalg.norm(p2 - p0) / 2
    u = np.linspace(0, 1, k + 1)[:, None]
    out = X.copy()
    out[-k - 1:] = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u ** 2 * p2
    return out


def _preparar_malla(X, tramos, ruta: str, h: float, velocidad=None, estilo: str = "real", s=None,
                    cuerpos: dict | None = None, trenza: tuple[int, int] | None = None, radio: float = 0.5,
                    grosor: float = 1.0, otras=()) -> None:
    """La malla de la cuerda de un cuadro, con la trenza en la geometría (T20b) y la velocidad de
    cada vértice, en un npz que Blender espera: se escribe con otro nombre y se renombra, para
    que Blender nunca lea uno a medias. `s` es el σ de cada punto (por omisión, j·h). Con `cuerpos`, los
    sólidos que se mueven van donde están en el cuadro. `trenza`: los anillos por tramo y los lados de cada anillo (por
    omisión, los de siempre: `armado.TRENZA` los baja en la previa). En un nudo de varias cuerdas
    (`dos_cuerdas_dibujo.piezas`), `radio` y `grosor` son los de esta cuerda y `otras`, las demás, que la aplastan donde
    aprietan (como en `blender.malla_trenza`)."""
    from . import blender
    from .cuerpos_video import solidos_movidos
    from .trenza import ESTILOS
    X = punta_suave(np.asarray(X, float), h)
    # La trenza sale de la coordenada de material (T21): el nodo j es siempre el punto σ = j·h
    # de la cuerda, así que la trenza va pegada a ella aunque se mueva. En una plantilla (T21d),
    # la punta que sale de la mano va en su σ, entre dos nodos.
    s = np.arange(len(X)) * h if s is None else np.asarray(s, float)
    m = blender.malla_trenza(X, radio=radio, grosor=grosor, tramos=tramos, mosaico=ESTILOS[estilo].mosaico,
                             otras=[(X, s, radio, True), *otras],
                             solidos=_SOLIDOS if _SOLIDOS is None else solidos_movidos(_SOLIDOS, _CUERPOS, cuerpos),
                             velocidad=velocidad, s=s,
                             **({} if trenza is None else {"sub": trenza[0], "lados": trenza[1]}))
    tmp = ruta + ".tmp.npz"
    blender.guardar_trenza(m, tmp)
    os.replace(tmp, ruta)


def dibujar(modelo, cuadros: list[Cuadro], formato: str, mallas, aviso=print, solo: range | None = None) -> list[Path]:
    """Dibuja con Blender los cuadros que faltan y da la ruta del render de cada cuadro (PNG
    RGB, con el aspecto de T20b: la escena entera, sin la viñeta ni el grano, que van al
    armar). Cuadros iguales se dibujan una vez.

    Una sola llamada a Blender (render/blender/video.py) dibuja todos los que faltan, con la
    escena armada una vez. Mientras tanto, varios procesos preparan las mallas de la cuerda, a
    lo más ADELANTE cuadros por delante. Cada cuadro se guarda en cuanto Blender lo termina, así
    que si la orden se corta, al volver a correrla sigue desde ahí.

    Con `solo`, dibuja solo esos cuadros (la prueba de 10 s), con la escena, el foco y la huella
    que tienen en el video entero."""
    import threading
    from concurrent.futures import ProcessPoolExecutor

    from . import blender
    from .aspecto import focos
    F = FORMATOS[formato]
    ancho, alto = F["tam"]
    h = modelo.pasos[-1].h
    dos = modelo.spec.plantilla is not None
    rutas = rutas_de(modelo, cuadros, formato, mallas)
    rutas[0].parent.mkdir(parents=True, exist_ok=True)
    fs = focos(cuadros, F["fps"])
    faltan = {}
    for i, (c, r) in enumerate(zip(cuadros, rutas)):
        if solo is not None and i not in solo:
            continue
        if r not in faltan and not (r.exists() and r.stat().st_size > 0):
            faltan[r] = i
    pendientes = [(r, cuadros[i], i) for r, i in faltan.items()]
    aviso(f"  {formato}: {len(cuadros)} cuadros, {len(set(rutas))} distintos, faltan {len(pendientes)}")
    if not pendientes:
        return rutas
    t0 = time.time()
    estado = {"listos": 0}
    errores: list[BaseException] = []
    with tempfile.TemporaryDirectory(prefix="nudos-video-") as tmp:
        tmp = Path(tmp)
        esc = tmp / "escena.json"
        aspecto = _aspecto_video(modelo, cuadros, mallas)
        esc.write_text(json.dumps({"mallas": mallas, "mesa": aspecto["mesa"], "fondo": aspecto["fondo"],
                                   "luz": aspecto["luz"]}), encoding="utf-8")
        trabajos = [{"cuerdas": [{"malla": str(tmp / f"c{k:05d}.npz")}], "camara": _datos_camara(c.camara),
                     "foco": fs[i], "salida": str(ruta.with_suffix(".tmp.png"))}
                    for k, (ruta, c, i) in enumerate(pendientes)]
        ajustes = {**aspecto["ajustes"], "umbral": CYCLES["umbral_adaptativo"]}
        if F["muestras"]:
            ajustes["muestras"] = F["muestras"]
        lote = tmp / "lote.json"
        lote.write_text(json.dumps({"ancho": ancho, "alto": alto, "fps": F["fps"], "motor": aspecto["motor"],
                                    "ajustes": ajustes, "aspecto": aspecto["aspecto"], "escena": str(esc),
                                    "cuerdas": [{"estilo": aspecto["estilo"], "resaltado": aspecto["resaltado"]}],
                                    "desenfoque": True, "obturador": 0.5, "trabajos": trabajos}),
                        encoding="utf-8")
        proc = subprocess.Popen(orden_blender(RENDER_VIDEO, lote), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace")
        hay_lugar = threading.Condition()

        def revisar(f):
            if f.exception() is not None:
                errores.append(f.exception())
                proc.kill()

        def dar_mallas(pool):
            for k, (ruta, c, i) in enumerate(pendientes):
                with hay_lugar:
                    hay_lugar.wait_for(lambda: k < estado["listos"] + ADELANTE or bool(errores)
                                       or proc.poll() is not None)
                if errores or proc.poll() is not None:
                    return
                X, s = dibujada(c, h)
                f = pool.submit(_preparar_malla, np.asarray(X, np.float32),
                                tramos_de(c, len(X), h, dos), trabajos[k]["cuerdas"][0]["malla"], h,
                                velocidad_vista(cuadros, i, F["fps"], h), aspecto["estilo"],
                                None if c.visible is None and s[0] == 0 else s)
                f.add_done_callback(revisar)

        cola: list[str] = []
        with ProcessPoolExecutor(_procesos(), mp_context=_Contexto(), initializer=_iniciar_mallas,
                                 initargs=(str(esc), blender.APLASTAR)) as pool:
            hilo = threading.Thread(target=dar_mallas, args=(pool,), daemon=True)
            hilo.start()
            try:
                for linea in proc.stdout:
                    cola = (cola + [linea.rstrip()])[-25:]
                    if not linea.startswith("listo:"):
                        continue
                    k = int(linea.split()[1])
                    ruta = pendientes[k][0]
                    try:
                        _reemplazar(ruta.with_suffix(".tmp.png"), ruta)
                        Path(trabajos[k]["cuerdas"][0]["malla"]).unlink(missing_ok=True)
                    except OSError as e:
                        # Que se sepa enseguida: si no, Blender sigue dibujando hasta quedarse sin
                        # mallas y la orden se ve trabada (T20b, con la máquina muy cargada).
                        aviso(f"  {modelo.spec.slug}, {formato}: no se pudo guardar el cuadro {k}: {e}")
                        raise
                    with hay_lugar:
                        estado["listos"] = k + 1
                        hay_lugar.notify_all()
                    n = estado["listos"]
                    if n % AVISO_CADA == 0 or n == len(pendientes):
                        seg = time.time() - t0
                        falta = seg / n * (len(pendientes) - n)
                        aviso(f"  {modelo.spec.slug}, {formato}: {n}/{len(pendientes)} cuadros "
                              f"({100 * n / len(pendientes):.0f} %), {seg / n:.1f} s cada uno, "
                              f"faltan {int(falta // 3600)} h {int(falta % 3600 // 60)} min")
            finally:
                codigo = proc.wait()
                with hay_lugar:
                    hay_lugar.notify_all()
                hilo.join()
    if errores:
        raise VideoError(f"no se pudo preparar la malla de un cuadro: {errores[0]}")
    if codigo != 0 or estado["listos"] < len(pendientes):
        raise blender.BlenderError(f"Blender no pudo dibujar el video (código {codigo}):\n" + "\n".join(cola))
    return rutas


def _reemplazar(origen: Path, destino: Path, intentos: int = 50) -> None:
    """os.replace con reintentos: en Windows, el antivirus o el indexador pueden tener abierto un
    PNG recién escrito unos instantes."""
    for k in range(intentos):
        try:
            origen.replace(destino)
            return
        except PermissionError:
            if k == intentos - 1:
                raise
            time.sleep(0.2)


COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
# El codificador toma las etiquetas de los cuadros y no las de COLOR, así que se las pone el último filtro. No cambia ningún
# píxel, y no va en el sello de los videos: los que ya están no se vuelven a codificar.
ETIQUETAS = "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"


# Los hilos de x264 en el 4K y en el reel. Con los de siempre (uno y medio por núcleo), el 4K comprometía 7,6 GB mientras
# Blender dibujaba, y la computadora se quedaba sin margen. Con 8 compromete 3,4 y codifica a 18 cuadros por segundo, de
# sobra, porque Blender da uno cada 2 s. El VMAF, el mismo: 98,866 contra 98,864, en 10 s del as de guía (1 dic).
HILOS_X264 = 8


def _codificar(formato: str) -> list[str]:
    if formato == "horizontal":
        return ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-level", "5.2",
                "-b:v", "68M", "-maxrate", "68M", "-bufsize", "136M", "-g", "30", "-bf", "2", "-threads", str(HILOS_X264)]
    if formato == "vertical":
        return ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-level", "4.2",
                "-b:v", "20M", "-maxrate", "25M", "-bufsize", "40M", "-g", "30", "-bf", "2", "-threads", str(HILOS_X264)]
    return ["-c:v", "libx264", "-preset", "medium", "-crf", "20"]


# Lo que cada proceso de armar carga una vez: las imágenes de los títulos, y el último render
# que abrió (las pausas repiten el mismo).
_TITULOS: dict = {}
_ULTIMO: tuple = (None, None)


def _iniciar_armar(titulos: dict) -> None:
    global _TITULOS
    _TITULOS = {k: Image.open(v).convert("RGBA") for k, v in titulos.items()}


def _componer(args) -> str:
    """El cuadro del video: el render con el color del video (nudos/color.py), la viñeta y el grano de
    T20b (un grano distinto en cada cuadro, con la semilla de su número) y el título encima con su
    fundido. Lo escribe en
    RGB crudo en `crudo` y da esa ruta: un cuadro de 4K son 25 MB, y mandarlos de vuelta por la
    tubería del proceso hacía fallar a Windows («recursos insuficientes», T20b)."""
    global _ULTIMO
    from . import color
    from .aspecto import posproceso_video
    ruta, titulo, alfa, indice, crudo = args
    clave = (ruta, color.huella())
    if _ULTIMO[0] != clave:
        with Image.open(ruta) as im:
            fondo = Image.new("RGBA", im.size, (255, 255, 255, 255))
            fondo.alpha_composite(im.convert("RGBA"))
        _ULTIMO = (clave, color.revelar(fondo.convert("RGB")))
    im = posproceso_video(_ULTIMO[1], indice).convert("RGBA")
    t = _TITULOS.get(titulo)
    if t is not None and alfa > 0:
        im.alpha_composite(t if alfa >= 1 else _con_alfa(t, alfa))
    Path(crudo).write_bytes(im.convert("RGB").tobytes())
    return crudo


def armar(cuadros: list[Cuadro], rutas: list[Path], tits: dict, formato: str, salida: Path) -> None:
    """Le pone a cada render la viñeta y el grano, y el título encima con su fundido, y se lo
    pasa a ffmpeg. Los cuadros se componen en varios procesos, cada uno a un archivo crudo, con
    a lo más EN_VUELO por delante de ffmpeg (así el disco no se llena si ffmpeg va más lento), y
    pasan a ffmpeg en orden."""
    from collections import deque
    from concurrent.futures import ProcessPoolExecutor
    F = FORMATOS[formato]
    ancho, alto = F["tam"]
    salida.parent.mkdir(parents=True, exist_ok=True)
    tmp = salida.with_suffix(".tmp.mp4")
    orden = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{ancho}x{alto}", "-r", str(F["fps"]), "-i", "-", "-an",
             "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{ETIQUETAS}",
             *_codificar(formato), *COLOR, "-r", str(F["fps"]), "-movflags", "+faststart", str(tmp)]
    with tempfile.TemporaryDirectory(prefix="nudos-titulos-") as carpeta:
        rutas_tit = {}
        for (f, n), im in tits.items():
            if f == formato:
                rutas_tit[n] = str(Path(carpeta) / f"t{n}.png")
                im.save(rutas_tit[n])
        args = iter([(str(r), c.titulo, c.alfa, i, str(Path(carpeta) / f"c{i:06d}.rgb"))
                     for i, (c, r) in enumerate(zip(cuadros, rutas))])
        proc = subprocess.Popen(orden, stdin=subprocess.PIPE)
        try:
            n = _procesos()
            with ProcessPoolExecutor(n, mp_context=_Contexto(), initializer=_iniciar_armar,
                                     initargs=(rutas_tit,)) as pool:
                en_vuelo = deque()

                def lanzar():
                    a = next(args, None)
                    if a is not None:
                        en_vuelo.append(pool.submit(_componer, a))

                for _ in range(EN_VUELO * n):
                    lanzar()
                while en_vuelo:
                    crudo = Path(en_vuelo.popleft().result())
                    proc.stdin.write(crudo.read_bytes())
                    crudo.unlink()
                    lanzar()
            proc.stdin.close()
        except BrokenPipeError:
            pass
        if proc.wait() != 0:
            raise VideoError(f"ffmpeg no pudo armar {salida.name}")
    tmp.replace(salida)


EN_VUELO = 2     # cuadros compuestos por proceso que pueden esperar a ffmpeg


def _con_alfa(im: Image.Image, a: float) -> Image.Image:
    r, g, b, al = im.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge("RGBA", (r, g, b, al))


def visor(origen: Path, salida: Path) -> float:
    """La copia del visor: el 4K bajado a 1920 × 1080, con su audio tal cual, y el tope de
    TOPE_VISOR MB. Da los MB."""
    tmp = salida.with_suffix(".tmp.mp4")
    orden = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(origen), "-c:a", "copy",
             "-vf", f"scale=1920:1080:flags=lanczos,{ETIQUETAS}", "-c:v", "libx264", "-preset", "slow",
             "-profile:v", "high", "-level", "4.2", "-crf", "20", "-maxrate", "4M", "-bufsize", "8M",
             "-g", "60", "-pix_fmt", "yuv420p", *COLOR, "-movflags", "+faststart", str(tmp)]
    subprocess.run(orden, check=True)
    mb = tmp.stat().st_size / 1e6
    tmp.replace(salida)
    if mb > TOPE_VISOR:
        raise VideoError(f"{salida.name} pesa {mb:.1f} MB; el tope del visor es {TOPE_VISOR} MB.")
    return mb


# --------------------------------------------------------------------------
# Un nudo y la cola
# --------------------------------------------------------------------------
def construir(slugs: list[str]) -> dict:
    from .prueba_blender import construir_pilotos
    return construir_pilotos(tuple(slugs))


def cuadros_de(modelo, tramos, formato: str) -> list[Cuadro]:
    F = FORMATOS[formato]
    sim, vel = simulacion(modelo, tramos)
    ts, _ = tomas(modelo, sim, formato)
    cuadros = retiempo(sim, vel, F["fps"])
    alfas(cuadros, F["fps"])
    poner_camaras(cuadros, ts, F["fps"])
    return cuadros


def calidad(modelo, formato: str = "horizontal") -> dict:
    """La calidad del movimiento (T21a) en los cuadros del video, sin dibujarlo: la cuerda
    (nudos/fisica/calidad.py), el resaltado del tramo que se mueve y la cámara. Usa el atado
    guardado si su huella coincide."""
    from .fisica.calidad import largo, medir
    from .prueba_atar import _tramos
    tramos, _ = atar(modelo)
    F = FORMATOS[formato]
    cuadros = cuadros_de(modelo, tramos, formato)
    h = modelo.pasos[-1].h
    dos = modelo.spec.plantilla is not None
    # En una plantilla (T21d), la punta es la que se ve, donde sale la cuerda de la mano: entra a la
    # medida como un nodo más. El largo es el de toda la cuerda, con lo que la mano todavía lleva.
    puntas = None
    if any(c.visible is not None for c in cuadros):
        puntas = [mano(c.X, h, c.visible) for c in cuadros]
    informe = medir([c.X for c in cuadros], F["fps"], fases=[c.fase for c in cuadros], puntas=puntas,
                    largos=[largo(c.X) for c in cuadros])
    # El resaltado va por índice de nodo: si la cuerda se acorta por debajo de donde empieza,
    # o la pausa de una plantilla la corta en el hito, se achica o no se ve. Con la cuerda que sale
    # de la mano (T21d), cuenta lo que ya salió.
    con = vacio = corto = 0
    for c in cuadros:
        if not c.resaltado:
            continue
        con += 1
        X, _ = visto(c, h)
        fin = c.resaltado[1] if c.visible is None or np.ndim(c.visible) else min(c.resaltado[1], c.visible)
        nominal = fin - c.resaltado[0]
        verde = sum((b - a) * h for a, b, m in _tramos(len(X), h, c.resaltado, dos) if m == 1)
        vacio += int(verde <= 0)
        corto += int(0 < verde < nominal / 2)
    informe["resaltado"] = {"cuadros": con, "vacio": vacio, "corto": corto}
    informe["camara"] = medir([np.asarray(c.camara["pos"], float).reshape(1, 3) for c in cuadros],
                              F["fps"])
    return informe


ARMADO = "2"   # súbela si cambia cómo se arma un video desde sus cuadros (componer o codificar)


def firma_imagen(rutas: list[Path], cuadros: list[Cuadro], tits: dict, formato: str) -> str:
    """Lo que decide la imagen de un video: sus cuadros (la ruta de cada render lleva la huella
    de lo que muestra y de cómo se dibujó), sus títulos con su fundido, cómo se arma y el color. No
    el código de este módulo: con los cuadros ya borrados, cambiarlo obligaría a dibujar todo otra
    vez, unas 5 horas por nudo en 4K."""
    from . import color
    return _huella([r.name for r in rutas], [(c.titulo, round(c.alfa, 3)) for c in cuadros],
                   [np.asarray(tits[(formato, k)]).sum() for k in sorted(k for f, k in tits if f == formato)],
                   ARMADO, color.huella(), _codificar(formato), COLOR)


def _leer(ruta: Path) -> dict:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def cuadros_del_video(ruta: Path) -> int | None:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_frames", "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, timeout=60)
    try:
        return int(r.stdout.strip())
    except ValueError:
        return None


def ya_armado(salida: Path, sello: dict, firma: str, n_cuadros: int) -> bool:
    """Si el video ya está armado con esta imagen. Uno armado antes de que el sello dependiera
    solo de la imagen (26 nov), que trae «firma» y no «imagen», se reconoce por su cantidad de
    cuadros: sus cuadros ya se borraron, y dibujarlo de nuevo son horas."""
    if not salida.exists():
        return False
    if sello.get("imagen") == firma:
        return True
    return "imagen" not in sello and "firma" in sello and cuadros_del_video(salida) == n_cuadros


def ondas_del_atado(slug: str, tramos: list[Tramo]) -> list[str]:
    """Los pasos del atado donde la cuerda se arruga en ondas (`prueba_atar.fallas_de_ondas`): el nudo, el
    paso y los cuadros de cada uno."""
    from .prueba_atar import fallas_de_ondas, tope_de_ondas
    return [f"{slug}, {'el apretado' if t.modo == 'apretar' else f'paso {t.n}'}: {f}"
            for t in tramos for f in fallas_de_ondas(t.X, t.visible, tope=tope_de_ondas(t.modo))]


def video(modelo, previa: bool = False, solo: str | None = None, aviso=print, estimadas: bool = False,
          con_ondas: bool = False) -> dict:
    """El video completo de un nudo ya construido con el motor (T22b, nudos/armado.py): los
    capítulos de T22a con la voz, la música y las tarjetas, el reel vertical, los subtítulos, los
    capítulos para YouTube y la copia del visor. Con `previa`, en 960 × 540. Da un informe."""
    from .armado import hacer
    return hacer(modelo, previa=previa, solo=solo, aviso=aviso, estimadas=estimadas, con_ondas=con_ondas)


def video_pasos(modelo, previa: bool = False, solo: str | None = None, aviso=print) -> dict:
    """Los videos de T18, solo con los pasos: el horizontal, su copia del visor y el vertical, con
    los títulos de T18 y el audio de nudos/audio.py. El video completo (T22b) es `video`."""
    from .prueba_atar import mallas_anfitrion
    slug = modelo.spec.slug
    os.environ["NUDOS_MOTOR"] = "1"
    if modelo.fallas:
        raise VideoError(f"{slug}: el nudo tiene fallas con el motor:\n  " + "\n  ".join(modelo.fallas))
    t0 = time.time()
    tramos, huella = atar(modelo)
    fallas = [f for t in tramos for f in t.fallas]
    informe = {"slug": slug, "segundos_atar": round(time.time() - t0, 1), "fallas": fallas,
               "tramos": {t.n: t.medidas for t in tramos}}
    if fallas:
        raise VideoError(f"{slug}: el atado tiene fallas:\n  " + "\n  ".join(fallas))
    formatos = ["previa"] if previa else [f for f in ("horizontal", "vertical") if solo in (None, f)]
    dest = carpeta_videos(slug)
    tits = titulos(modelo, formatos)
    mallas = mallas_anfitrion(modelo)
    nombres = {"horizontal": f"{slug}-4k.mp4", "vertical": f"{slug}-vertical.mp4",
               "previa": f"{slug}-previa.mp4"}
    from . import audio
    audios: dict = {}      # el horizontal y el vertical tienen los mismos cuadros: el mismo audio
    for formato in formatos:
        t1 = time.time()
        F = FORMATOS[formato]
        cuadros = cuadros_de(modelo, tramos, formato)
        salida = dest / nombres[formato]
        ruta_sello = salida.with_suffix(".json")
        sello = _leer(ruta_sello)
        rutas = rutas_de(modelo, cuadros, formato, mallas)
        firma = firma_imagen(rutas, cuadros, tits, formato)
        if ya_armado(salida, sello, firma, len(cuadros)):
            aviso(f"  {slug}, {formato}: ya está armado")
            if sello.get("imagen") != firma:
                sello = {"imagen": firma, "cuadros": len(cuadros), "fecha": sello.get("fecha")}
        else:
            dibujar(modelo, cuadros, formato, mallas, aviso)
            armar(cuadros, rutas, tits, formato, salida)
            sello = {"imagen": firma, "cuadros": len(cuadros),
                     "fecha": datetime.datetime.now().isoformat(timespec="seconds")}
        ruta_sello.write_text(json.dumps(sello), encoding="utf-8")
        # El audio va aparte: si cambia, se pega otra vez sin volver a dibujar.
        firma_audio = _huella(firma, _codigo("nudos/audio.py"))
        if sello.get("audio") != firma_audio:
            clave = (F["fps"], len(cuadros))
            if clave not in audios:
                aviso(f"  {slug}, {formato}: el audio")
                audios[clave] = audio.pista(cuadros, F["fps"], modelo.pasos[-1].h, mallas)
            audio.pegar(salida, audios[clave])
            sello["audio"] = firma_audio
            ruta_sello.write_text(json.dumps(sello), encoding="utf-8")
        informe[formato] = {"segundos": round(len(cuadros) / F["fps"], 1),
                            "cuadros": len(cuadros), "mb": round(salida.stat().st_size / 1e6, 1),
                            "minutos": round((time.time() - t1) / 60, 1), "ruta": str(salida)}
        aviso(f"  {salida}: {informe[formato]['segundos']} s, {informe[formato]['mb']} MB")
        if formato == "horizontal":
            v = dest / f"{slug}-visor.mp4"
            ruta_sv = v.with_suffix(".json")
            origen = _huella(firma, sello.get("audio"))
            if v.exists() and _leer(ruta_sv).get("origen") == origen:
                mb = v.stat().st_size / 1e6
            else:
                mb = visor(salida, v)
                ruta_sv.write_text(json.dumps({"origen": origen}), encoding="utf-8")
            informe["visor"] = {"mb": round(mb, 1), "ruta": str(v)}
            al_repositorio(slug, v, mb)
        # Con el video armado, sus cuadros sobran: en 4K pesan unos 33 MB cada uno, unos 78 GB
        # por nudo, y C: no aguanta los de dos nudos.
        borrar_cuadros(slug, formato)
    return informe


PRUEBA_PASO = 4             # la prueba del aspecto (T20b): el medio de este paso
PRUEBA_SEGUNDOS = 10.0


def ventana(cuadros: list[Cuadro], paso: int = PRUEBA_PASO, segundos: float = PRUEBA_SEGUNDOS,
            fps: int = 60) -> list[Cuadro]:
    """Los cuadros de `segundos` alrededor del medio de lo que se mueve en el paso."""
    mov = [i for i, c in enumerate(cuadros) if c.paso == paso and c.fase != "pausa"]
    if not mov:
        raise VideoError(f"el video no tiene movimiento en el paso {paso}")
    n = min(len(cuadros), int(round(segundos * fps)))
    a = max(0, min(len(cuadros) - n, mov[len(mov) // 2] - n // 2))
    return cuadros[a:a + n]


def prueba(modelo, segundos: float = PRUEBA_SEGUNDOS, aviso=print) -> Path:
    """La prueba del aspecto de T20b: `segundos` del medio del paso PRUEBA_PASO en 4K, con su
    título, la viñeta y el grano, sin audio, en <slug>-prueba-4k.mp4. Los cuadros se quedan en
    NUDOS_CUADROS: el video entero, con el mismo código, los vuelve a usar."""
    from .prueba_atar import mallas_anfitrion
    os.environ["NUDOS_MOTOR"] = "1"
    if modelo.fallas:
        raise VideoError(f"{modelo.spec.slug}: el nudo tiene fallas con el motor")
    tramos, _ = atar(modelo)
    F = FORMATOS["horizontal"]
    todos = cuadros_de(modelo, tramos, "horizontal")
    cuadros = ventana(todos, segundos=segundos, fps=F["fps"])
    a = next(i for i, c in enumerate(todos) if c is cuadros[0])
    mallas = mallas_anfitrion(modelo)
    tits = titulos(modelo, ["horizontal"])
    t0 = time.time()
    rutas = dibujar(modelo, todos, "horizontal", mallas, aviso, solo=range(a, a + len(cuadros)))
    salida = carpeta_videos(modelo.spec.slug) / f"{modelo.spec.slug}-prueba-4k.mp4"
    armar(cuadros, rutas[a:a + len(cuadros)], tits, "horizontal", salida)
    aviso(f"  {salida}: {len(cuadros) / F['fps']:.1f} s, en {(time.time() - t0) / 60:.0f} min")
    return salida


def borrar_cuadros(slug: str, formato: str) -> None:
    carpeta = carpeta_cuadros(slug) / formato
    if carpeta.is_dir():
        shutil.rmtree(carpeta, ignore_errors=True)


def al_repositorio(slug: str, origen: Path, mb: float) -> Path:
    """Copia el video del visor a videos/<slug>.mp4 y anota de dónde salió en videos/LEEME.txt."""
    VIDEOS_REPO.mkdir(exist_ok=True)
    destino = VIDEOS_REPO / f"{slug}.mp4"
    if not destino.exists() or destino.read_bytes() != origen.read_bytes():
        shutil.copyfile(origen, destino)
    leeme = VIDEOS_REPO / "LEEME.txt"
    cabecera = ("Los videos del visor (T18), uno por nudo: la copia en 1920 × 1080 del video en 4K\n"
                "que arma `python -m nudos video <slug>`. `python -m nudos sitio` los copia a\n"
                "<slug>/video.mp4 de los nudos publicados. No se editan a mano.\n\n")
    lineas = []
    if leeme.exists():
        lineas = [l for l in leeme.read_text(encoding="utf-8").splitlines()[4:]
                  if l.strip() and not l.startswith(slug + " ")]
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RAIZ, capture_output=True,
                                text=True).stdout.strip()
    except OSError:
        commit = "?"
    lineas.append(f"{slug}  {datetime.date.today().isoformat()}  código {commit}  {mb:.1f} MB")
    leeme.write_text(cabecera + "\n".join(sorted(lineas)) + "\n", encoding="utf-8")
    return destino


def todos() -> list[str]:
    from .referencia import nudos_hechos
    return nudos_hechos()


def cola(slugs: list[str], previa: bool = False, solo: str | None = None, estimadas: bool = False,
         con_ondas: bool = False) -> int:
    """Los videos de varios nudos, uno tras otro. Un nudo que falla no detiene la cola; cada
    uno se anota en NUDOS_VIDEOS/cola.txt. Al final repite las ondas de los que se dibujaron con ellas.
    Da cuántos fallaron."""
    os.environ["NUDOS_MOTOR"] = "1"     # el apretado del video es el del motor, como el de la ficha
    slugs = list(dict.fromkeys(slugs))
    registro = carpeta_videos() / "cola.txt"
    registro.parent.mkdir(parents=True, exist_ok=True)

    # En una terminal, el avance se reescribe en su lugar; los hechos quedan arriba (nudos/avance.py).
    from .avance import Avance
    av = Avance(slugs, registro.parent)

    def anotar(texto):
        av(texto)
        with registro.open("a", encoding="utf-8") as f:
            f.write(texto + "\n")

    anotar(f"\n{datetime.datetime.now():%Y-%m-%d %H:%M}: cola de {len(slugs)} nudos: {' '.join(slugs)}")
    malos, ondas = 0, []
    # Mientras Blender dibuja un nudo (la tarjeta), el siguiente se construye y se ata con el motor (el procesador),
    # con su error y su «En la práctica» (la 33): en otro proceso (`adelantar`), y el nudo, cuando le toca, sale de
    # lo guardado. El primero, sin nada que dibujar al lado, se prepara aquí, con todos los procesos.
    from concurrent.futures import ThreadPoolExecutor
    adelante = ThreadPoolExecutor(1)
    futuros = {}

    def pedir(i):
        if i < len(slugs) and slugs[i] not in futuros:
            futuros[slugs[i]] = (adelante.submit(preparar, slugs[i]) if i == 0 else
                                 adelante.submit(adelantar, slugs[i], aviso=av))

    pedir(0)
    try:
        for i, slug in enumerate(slugs):
            t0 = time.time()
            av.marcar("nudo", i=i)
            try:
                hecho = futuros.pop(slug).result()
                modelo = hecho if i == 0 else preparar(slug)
                pedir(i + 1)
                inf = video(modelo, previa=previa, solo=solo, aviso=av, estimadas=estimadas, con_ondas=con_ondas)
                ondas += inf.get("ondas", [])
                hechos = ", ".join(f"{k} {v['segundos']} s" for k, v in inf.items()
                                   if isinstance(v, dict) and "segundos" in v)
                av.marcar("nudo_listo", ok=True)
                anotar(f"{datetime.datetime.now():%H:%M} {slug}: listo en {(time.time() - t0) / 60:.0f} min ({hechos})")
            except Exception as e:      # la cola sigue con el siguiente nudo
                malos += 1
                av.marcar("nudo_listo", ok=False)
                anotar(f"{datetime.datetime.now():%H:%M} {slug}: FALLÓ en {(time.time() - t0) / 60:.0f} min: "
                       + str(e).replace("\n", " | "))
            pedir(i + 1)
        adelante.shutdown()
        av.marcar("fin")
        anotar(f"{datetime.datetime.now():%Y-%m-%d %H:%M}: cola terminada, {malos} con fallas")
        if ondas:
            anotar("\nOJO: LA CUERDA SE ARRUGA EN ONDAS. Revísalo antes del 4K:\n" + "\n".join(f"  {o}" for o in ondas))
    finally:
        if not av.terminado:
            av.marcar("fin", cortada=True)
    return malos


def preparar(slug: str):
    """El nudo construido con el motor y atado (el atado queda guardado). Si el nudo tiene
    fallas o el atado falla, la falla sale al pedir el resultado, con su nudo."""
    modelo = construir([slug])[slug]
    if not modelo.fallas:
        atar(modelo)
    return modelo


# La 33: lo que se adelanta del nudo siguiente mientras se dibuja otro. Va con poca memoria: con las escenas, Blender deja
# 2,9 GB libres, y x264 a 8 hilos unos 7 (librerías y escenas, 1 dic). Un proceso del motor lleva la pieza entera, 1,25 GB.
ADELANTE_PROCESOS = 1
ADELANTE_MEMORIA = 2500       # MB libres (y sin comprometer) para empezar cada parte
ADELANTE_ESPERA = 30.0        # s entre dos miradas a la memoria
DEBAJO_DE_LO_NORMAL = 0x4000  # la prioridad del proceso en Windows (BELOW_NORMAL_PRIORITY_CLASS): Blender y x264 van antes


def memoria_libre() -> int:
    """Los MB que se pueden pedir sin que falte: los libres de la memoria y los que quedan sin comprometer, lo menor.
    Si no se sabe (fuera de Windows), muchos."""
    import ctypes

    class Estado(ctypes.Structure):
        _fields_ = [("largo", ctypes.c_ulong), ("carga", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                    ("libre", ctypes.c_ulonglong), ("total_comprometible", ctypes.c_ulonglong),
                    ("comprometible", ctypes.c_ulonglong), ("total_virtual", ctypes.c_ulonglong),
                    ("virtual", ctypes.c_ulonglong), ("extendida", ctypes.c_ulonglong)]
    try:
        e = Estado()
        e.largo = ctypes.sizeof(Estado)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)):
            return int(min(e.libre, e.comprometible) // 2 ** 20)
    except (AttributeError, OSError):
        pass
    return 1 << 30


def esperar_memoria(mb: int = ADELANTE_MEMORIA, espera: float = ADELANTE_ESPERA) -> float:
    """Espera a que haya `mb` MB libres. Da los segundos que esperó."""
    t = time.time()
    while memoria_libre() < mb:
        time.sleep(espera)
    return time.time() - t


def adelantar(slug: str, aviso=print) -> bool:
    """Construye y ata el nudo en otro proceso, con ADELANTE_PROCESOS procesos del motor y debajo de la prioridad
    normal, y le ata su error y su «En la práctica» (`_adelantar_aqui`): todo queda guardado. Da si salió; si no, lo
    que falte lo hará la cola cuando le toque el nudo, como antes, y su falla saldrá ahí. Lo que escribe el otro
    proceso se guarda y no sale: en la cola, el `aviso` es el avance (nudos/avance.py), que es el único que escribe en
    la terminal y en avance.json, y lo único que se le dice es que no se pudo."""
    r = subprocess.run([sys.executable, "-c", f"from nudos.video import _adelantar_aqui; _adelantar_aqui({slug!r})"],
                       cwd=RAIZ, env={**os.environ, "NUDOS_PROCESOS": str(ADELANTE_PROCESOS), "NUDOS_MOTOR": "1"},
                       creationflags=DEBAJO_DE_LO_NORMAL if os.name == "nt" else 0, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode:
        por = (r.stderr or r.stdout).strip()[-300:].replace("\n", " | ")
        aviso(f"  {slug}: no se pudo adelantar; se hace cuando le toque ({por})")
    return r.returncode == 0


def _adelantar_aqui(slug: str) -> None:
    """Lo que hace `adelantar` en su proceso: cada parte, cuando hay memoria. Un nudo con fallas se deja: la cola las
    dirá cuando le toque."""
    esperar_memoria()
    modelo = construir([slug])[slug]
    if modelo.fallas:
        return
    for parte in (atar, errores, practica):
        esperar_memoria()
        parte(modelo)
