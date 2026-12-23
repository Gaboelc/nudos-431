"""El video corto con todo lo elegido junto (tasks/t/aspecto-videos.md): unos 20 s de un nudo en la mesa, con la tarjeta del
paso cambiando de lado, y 10 s de su escena de «En la práctica», a 1920 × 1080 y 30 cuadros por segundo, con las muestras y
el trazado del video final. Para ver en movimiento si algo titila o si las sombras parpadean. No escribe en las carpetas de
los nudos y no pasa por `video`.

    python -m nudos.prueba_junto mesa <slug> <paso>       # con la tarjeta gráfica, dentro del candado
    python -m nudos.prueba_junto preparar <slug> <pkl> <tramo>   # con el procesador: las mallas de un tramo de la escena
    python -m nudos.prueba_junto dibujar <slug> <tramo>   # con la tarjeta gráfica, dentro del candado
    python -m nudos.prueba_junto unir <slug>              # con el procesador: pega los dos trozos y mide el parpadeo

Con «probar» al final, `mesa` dibuja solo unos cuadros, en archivos aparte, para ver que todo anda antes de la tanda larga; en
la escena, «probar» va en lugar del tramo (0, 1, 2…), y es un cuadro de cada toma. Los tramos son de TRAMO cuadros, con Blender
abierto de nuevo en cada uno; los cuadros que ya están no se repiten.

La escena es una ya armada (un .pkl de D:/nudos/escenas-33): necesita nudos/escenas33, que está en main.
"""
from __future__ import annotations

import json
import pickle
import subprocess
import sys
from pathlib import Path
from unittest import mock

import numpy as np

TAM, FPS = (1920, 1080), 30
TRAMO = 100
ANTES, DESPUES = 5.0, 15.0        # s de la mesa, a cada lado del cambio de paso
# Lo que se ve de la escena: lo último de cada toma, en segundos (`escenas33.previa.linea`, la primera vez que sale).
PRACTICA = {"perimetro-de-estacas": (("estaca", 1.0), ("estaca-cerca", 1.5), ("perimetro", 2.5), ("perimetro-tenso", 2.5),
                                     ("perimetro-lejos", 2.5))}
# Donde una toma mira el suelo lejos del centro del lugar, la foto sale estirada (en `perimetro-lejos`, más de tres veces, con las
# hojas blancas hechas rayas) y el césped de lejos es ralo y no la tapa. Ahí va otro pedazo de la foto, más cercano, como en el
# comedor (`escenas.CORRIDA`): hacia dónde (grados), cuánto se corre y entre qué distancias pasa de uno al otro (d). Va en el lote de
# la escena: las otras tomas y las demás escenas de la tienda no cambian.
CORRIDA = {"perimetro-de-estacas": (200.0, 600.0, 200.0, 360.0)}
# La franja de la foto de 16K ya sacada (`escenas.FRANJA`, entera), si está en la carpeta: Blender la lee en vez de abrir la foto
# entera, que ocupa 4,2 GB mientras se arma la escena. La saca `filas_hdr`, de la prueba del pasto (rama prueba-pasto).
FRANJA = "franja.npy"


def _carpeta() -> Path:
    from .prueba_aspecto_videos import TRABAJO
    return TRABAJO / "junto"


def formato() -> dict:
    """El horizontal del video, con sus ajustes, en 1080 y a 30 cuadros por segundo."""
    from .video import FORMATOS
    return {**FORMATOS["horizontal"], "tam": TAM, "fps": FPS, "escala": 1.0}


def pocos(cuadros: list) -> list:
    """El primer cuadro de cada toma: los de la prueba."""
    return [c for i, c in enumerate(cuadros) if i == 0 or c[1] != cuadros[i - 1][1]]


def mesa(slug: str, paso: str, probar: str = "") -> None:
    from . import prueba_tarjeta, video
    _carpeta().mkdir(parents=True, exist_ok=True)
    with mock.patch.dict(video.FORMATOS, {"horizontal": formato()}):
        prueba_tarjeta.mover(slug, paso, "horizontal", *((0.1, 0.1) if probar else (ANTES, DESPUES)),
                             _carpeta() / f"mesa-{slug}{'-prueba' if probar else ''}.mp4")


def trozos(linea: list, tomas) -> list[tuple[int, str]]:
    """De los (cuadro, toma) de la previa, lo último de cada una de `tomas`, [(nombre, segundos)], la primera vez que sale."""
    out = []
    for nombre, s in tomas:
        i = next(j for j, (_, t) in enumerate(linea) if t == nombre)
        f = next((j for j in range(i, len(linea)) if linea[j][1] != nombre), len(linea))
        out += linea[max(i, f - int(round(s * FPS))):f]
    return out


def con_aspecto(lote: dict, slug: str, escena: str = "") -> dict:
    """El lote de una escena con lo elegido para los 33: su cuerda y su luz, y los ajustes del video final; y su CORRIDA."""
    from .armado import AJUSTES_PRACTICA, aspecto_practica
    for x in lote["lugares"]:
        x["aspecto"].update(aspecto_practica(slug))
        if escena in CORRIDA:
            x.setdefault("escenas", {}).setdefault("formas", {})["CORRIDA"] = list(CORRIDA[escena])
    return {**lote, "ajustes": {**lote["ajustes"], **AJUSTES_PRACTICA}}


def _base(slug: str, tramo: str) -> Path:
    return _carpeta() / f"practica-{slug}{'-prueba' if tramo == 'probar' else ''}"


def del_tramo(cuadros: list, tramo: str) -> tuple[int, list]:
    """Los cuadros del tramo y el número del primero; «probar», uno de cada toma."""
    if tramo == "probar":
        return 0, pocos(cuadros)
    a = int(tramo) * TRAMO
    return a, cuadros[a:a + TRAMO]


def preparar(slug: str, pkl: str, tramo: str) -> None:
    from .escenas33 import dibujo, previa
    from .spec import cargar
    escena = cargar(slug).video.aplicacion.escena
    e = pickle.loads(Path(pkl).read_bytes())
    todos = trozos(previa.linea(e, escena), PRACTICA[escena])
    a, cuadros = del_tramo(todos, tramo)
    base = _base(slug, tramo)
    ruta = dibujo.lote(e, escena, slug, base / f"tramo-{tramo}", cuadros, *TAM, muestras=0)   # las muestras las pone `con_aspecto`
    lote = con_aspecto(json.loads(ruta.read_text(encoding="utf-8")), slug, escena)
    (base / "cuadros").mkdir(exist_ok=True)
    for x in lote["lugares"]:
        x["por_partes"] = True
        if (_carpeta() / FRANJA).exists():
            x["franja"] = str(_carpeta() / FRANJA)
        for i, t in enumerate(x["cuadros"]["trabajos"]):
            t["salida"] = str(base / "cuadros" / f"f{a + i:05d}.png")
    ruta.write_text(json.dumps(lote), encoding="utf-8")
    (base / "tomas.json").write_text(json.dumps([t for _, t in (cuadros if tramo == "probar" else todos)]), encoding="utf-8")
    print(len(cuadros), "cuadros, desde el", a, "de", len(todos))


def faltan(lote: dict) -> dict:
    """El lote sin los cuadros que ya están dibujados."""
    for x in lote["lugares"]:
        x["cuadros"]["trabajos"] = [t for t in x["cuadros"]["trabajos"] if not Path(t["salida"]).exists()]
    return lote


def dibujar(slug: str, tramo: str) -> None:
    from . import RAIZ
    from .video import orden_blender
    base = _base(slug, tramo) / f"tramo-{tramo}"
    lote = faltan(json.loads((base / "lote.json").read_text(encoding="utf-8")))
    n = sum(len(x["cuadros"]["trabajos"]) for x in lote["lugares"])
    if not n:
        return print("ya están todos")
    ruta = base / "faltan.json"
    ruta.write_text(json.dumps(lote), encoding="utf-8")
    # prueba_luz.py es render/blender/lugares.py con la luz, el naranja y la cinta de los 33.
    with open(base / "blender.log", "w", encoding="utf-8") as log:
        r = subprocess.run(orden_blender(RAIZ / "render" / "blender" / "prueba_luz.py", ruta), stdout=log, stderr=subprocess.STDOUT)
    print(*(x for x in (base / "blender.log").read_text(encoding="utf-8", errors="replace").splitlines() if x.startswith("memoria:")), sep="\n")
    if r.returncode:
        raise SystemExit(f"Blender falló ({r.returncode}); ver {base / 'blender.log'}")
    print(n, "cuadros en", base.parent / "cuadros")


def unir(slug: str) -> dict:
    """Los dos trozos en DESTINO/junto-<slug>.mp4, con el color, la viñeta y el grano del video en el segundo (el primero ya
    los trae), y el parpadeo de cada toma, medido antes del grano."""
    from PIL import Image

    from .aspecto import posproceso_video
    from .color import revelar
    from .prueba_aspecto_videos import DESTINO, lab
    from .prueba_luz import parpadeo
    base = _carpeta() / f"practica-{slug}"
    tomas = json.loads((base / "tomas.json").read_text(encoding="utf-8"))
    (base / "terminados").mkdir(exist_ok=True)
    luces: dict[str, list[np.ndarray]] = {}
    for i, toma in enumerate(tomas):
        with Image.open(base / "cuadros" / f"f{i:05d}.png") as im:
            listo = revelar(im.convert("RGB"))
        luces.setdefault(toma, []).append(lab(np.asarray(listo))[..., 0].astype(np.float32))
        posproceso_video(listo, i).save(base / "terminados" / f"f{i:05d}.png")
    medidas = {t: parpadeo(ls) for t, ls in luces.items()}
    for t, v in medidas.items():
        print(t, v, flush=True)
    (base / "parpadeo.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    salida = DESTINO / f"junto-{slug}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(_carpeta() / f"mesa-{slug}.mp4"), "-framerate", str(FPS),
                    "-i", str(base / "terminados" / "f%05d.png"), "-filter_complex",
                    "[0:v]setsar=1,format=yuv420p[a];[1:v]setsar=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[b];"
                    "[a][b]concat=n=2:v=1", "-c:v", "libx264", "-crf", "16", "-colorspace", "bt709", "-color_primaries", "bt709",
                    "-color_trc", "bt709", "-movflags", "+faststart", str(salida)], check=True)
    print(salida)
    return medidas


if __name__ == "__main__":
    {"mesa": mesa, "preparar": preparar, "dibujar": dibujar, "unir": unir}[sys.argv[1]](*sys.argv[2:])
