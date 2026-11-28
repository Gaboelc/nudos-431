"""La prueba de T21e: el error, la falla y la aplicación de cada piloto, con el motor.

`python -m nudos prueba-falla [slug ...]` construye cada nudo con el motor, arma sus piezas
(nudos/animar.py y nudos/fisica/usar.py) y deja en build/falla/<slug>/:

- `cuadros.npz` y `cuadros.json`: los cuadros de cada pieza, a 60 por segundo, con sus fases, sus
  medidas, sus fallas y su utilería;
- una previa corta en 960 × 540 de cada pieza, dibujada en Blender con el aspecto de los videos
  (EEVEE con 16 muestras, a 30 cuadros por segundo, sin títulos ni sonido):
  - `error.mp4`: el error atado desde el paso anterior, una pausa en él y la vuelta atrás con los
    mismos cuadros al revés;
  - `terminar.mp4`: el nudo terminado con el error, al doble de velocidad;
  - `falla-mal.mp4` y `falla-bien.mp4`: el mismo uso con el error y bien hecho;
  - `aplicacion.mp4`: la aplicación del video.

Con `--solo-video`, dibuja las previas desde los cuadros guardados, sin volver a atar. Por ahora va
el as de guía: la primera tanda de T21e. Necesita Edge (NUDOS_CHROME), Blender y ffmpeg.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import numpy as np

from . import BUILD

DESTINO = BUILD / "falla"
PILOTOS = ("as-de-guia",)
PAUSA = 1.0          # s quieto en la pose del error y al final de cada uso
DOBLE = 2            # el nudo terminado con el error va a esta velocidad
MARGEN = 4.0         # d alrededor de lo que se encuadra
CERCA_POSTE = 11.0   # d: en un uso, la cámara encuadra la cuerda a menos de esto del poste


# --------------------------------------------------------------------------
# Las piezas
# --------------------------------------------------------------------------
def _pieza(X, fases, fallas, medidas, resaltado=None, solido=None, manos=None, extra=None,
           utileria=None) -> dict:
    return {"X": [np.asarray(x, float) for x in X], "fases": dict(fases), "fallas": list(fallas),
            "medidas": dict(medidas), "resaltado": None if resaltado is None else list(resaltado),
            "solido": None if solido is None else solido.datos(), "utileria": list(utileria or []),
            "manos": None if manos is None else [[list(map(float, p)) for p in fila] for fila in manos],
            **(extra or {})}


def piezas(modelo, aviso=print) -> dict[str, dict]:
    """El error, el nudo terminado con el error, el uso con el error y bien hecho, y la aplicación
    de un nudo construido con el motor."""
    from .animar import (animar_error, aplicacion, falla, pasos_con_error, pose_error,
                         poses_con_error, terminar_con_error)
    from .fisica.calidad import medir
    spec = modelo.spec
    out = {}
    t = time.time()
    A, B = pose_error(modelo)
    e = animar_error(spec, modelo)
    out["error"] = _pieza(e.X, e.fases, e.fallas, e.medidas, B.resaltado,
                          extra={"desde": A.n, "tramo": [list(A.tramo_ficha()), list(B.tramo_ficha())]})
    aviso(f"  {spec.slug}, error: {len(e.X)} cuadros, {len(e.fallas)} fallas, {time.time() - t:.0f} s")
    t = time.time()
    pasos = pasos_con_error(spec)
    PE = poses_con_error(modelo, pasos)
    tramos = terminar_con_error(spec, modelo, pasos)
    X, fases, fallas = [tramos[0].X[0]], {}, []
    for tr, P in zip(tramos, PE[1:]):
        f0 = len(X) - 1
        X += list(tr.X[1:])
        fases[f"paso {tr.n}"] = (f0, len(X) - 1)
        fallas += tr.fallas
    out["terminar"] = _pieza(X, fases, fallas, {"pasos": [tr.medidas for tr in tramos]}, PE[-1].resaltado,
                             extra={"tramo": [list(PE[0].tramo_ficha()), list(PE[-1].tramo_ficha())]})
    aviso(f"  {spec.slug}, terminado con el error: {len(X)} cuadros, {len(fallas)} fallas, {time.time() - t:.0f} s")
    t = time.time()
    bien, mal = falla(spec, modelo, terminado=X[-1])
    for nombre, u in (("falla-bien", bien), ("falla-mal", mal)):
        out[nombre] = _pieza(u.X, u.fases, u.fallas, u.medidas, solido=u.solido, manos=u.manos,
                             utileria=u.utileria)
    aviso(f"  {spec.slug}, falla: bien {bien.medidas['termina']} ({bien.medidas['avance']} d), "
          f"mal {mal.medidas['termina']} ({mal.medidas['avance']} d), {time.time() - t:.0f} s")
    t = time.time()
    ap = aplicacion(spec, modelo)
    out["aplicacion"] = _pieza(ap.usado.X, ap.usado.fases, ap.usado.fallas, ap.usado.medidas,
                               solido=ap.usado.solido, manos=ap.usado.manos, utileria=ap.usado.utileria,
                               extra={"hacia": [float(v) for v in ap.hacia], "abraza": ap.abraza,
                                      "alargado": ap.alargado, "escena": spec.video.aplicacion.escena})
    aviso(f"  {spec.slug}, aplicación: {ap.usado.medidas['termina']}, abraza {ap.abraza}, "
          f"{time.time() - t:.0f} s")
    for nombre, p in out.items():
        q = medir(p["X"], 60)
        p["calidad"] = {k: q[k] for k in ("brincos", "picos", "temblores", "largo", "aceleracion")}
        if nombre == "error":
            q = medir(p["X"][::-1], 60)
            p["calidad_al_reves"] = {k: q[k] for k in ("brincos", "picos", "temblores")}
    return out


def guardar(slug: str, ps: dict, destino: Path = DESTINO) -> Path:
    d = destino / slug
    d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / "cuadros.npz", **{f"{n}-{i:05d}": np.asarray(x, np.float32)
                                              for n, p in ps.items() for i, x in enumerate(p["X"])})
    info = {n: {k: v for k, v in p.items() if k != "X"} | {"cuadros": len(p["X"])} for n, p in ps.items()}
    (d / "cuadros.json").write_text(json.dumps(info, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return d


def cargar(slug: str, destino: Path = DESTINO) -> dict[str, dict]:
    d = destino / slug
    info = json.loads((d / "cuadros.json").read_text(encoding="utf-8"))
    with np.load(d / "cuadros.npz") as z:
        for n, p in info.items():
            p["X"] = [z[f"{n}-{i:05d}"].astype(float) for i in range(p["cuadros"])]
    return info


# --------------------------------------------------------------------------
# Las previas
# --------------------------------------------------------------------------
def _secuencia(nombre: str, p: dict, fps: int) -> list[int]:
    """Los cuadros de la pieza que van en su previa, a `fps`: el error, una pausa y la vuelta atrás;
    el nudo terminado con el error al doble; un uso con una pausa al final."""
    from .fisica.atar import FPS
    n = len(p["X"])
    paso = FPS // fps
    pausa = [n - 1] * int(round(PAUSA * fps))
    if nombre == "error":
        ida = list(range(0, n, paso))
        return ida + pausa + ida[::-1]
    if nombre == "terminar":
        return list(range(0, n, paso * DOBLE)) + pausa
    return list(range(0, n, paso)) + pausa


def _puntos_a_encuadrar(modelo, nombre: str, p: dict) -> np.ndarray:
    """Lo que encuadra la cámara de una previa: el `encuadre` del error de la especificación en el
    error; el nudo (desde ANTES_DEL_NUDO antes de su primer cruce hasta la punta de la ficha) al
    terminarlo con el error; y la cuerda cerca del poste en un uso. El firme lejano sale del cuadro."""
    from .cruces import encontrar_cruces
    from .video import ANTES_DEL_NUDO
    Xs = p["X"]
    if p.get("solido"):
        s = p["solido"]
        c = np.array([s["x"], s["y"]])
        pts = [x[np.linalg.norm(x[:, :2] - c, axis=1) < CERCA_POSTE] for x in Xs[::6]]
        pts.append(np.array([[s["x"] + sx * s["radio"], s["y"] + sy * s["radio"], z]
                             for sx in (-1, 1) for sy in (-1, 1) for z in (0.0, min(s["alto"], 4.0))]))
        return np.vstack(pts)
    e = modelo.spec.error
    if nombre == "error" and e is not None and e.encuadre is not None:
        return np.array([[x, y, z] for x in e.encuadre.x for y in e.encuadre.y for z in (0.0, 2.0)])
    a, b = p["tramo"][-1]
    h = modelo.pasos[-1].h
    fin = np.asarray(Xs[-1], float)
    cruces = encontrar_cruces(fin[a:b + 1], h)
    if cruces:
        a = max(a, a + int((min(min(c.sa, c.sb) for c in cruces) - ANTES_DEL_NUDO) / h))
    # El nudo terminado, con más margen: lo que se mueve al atarlo (la cola de más, la bolsa) puede
    # salir un momento del cuadro.
    pts = fin[a:b + 1]
    c = (pts.min(axis=0) + pts.max(axis=0)) / 2
    r = (pts.max(axis=0) - pts.min(axis=0)) / 2 + 3.0
    return np.vstack([pts, c - r * np.array([1.0, 1.0, 0.0]), c + r * np.array([1.0, 1.0, 0.0])])


def previa(modelo, nombre: str, p: dict, destino: Path, aviso=print) -> Path:
    """La previa de una pieza en 960 × 540, dibujada con el aspecto de los videos."""
    from .video import FORMATOS, POLAR, AZ, Cuadro, dibujar, toma
    F = FORMATOS["previa"]
    fps = F["fps"]
    asp = F["tam"][0] / F["tam"][1]
    pts = _puntos_a_encuadrar(modelo, nombre, p)
    margen = MARGEN / 2 if p.get("solido") else MARGEN
    lo, hi = pts.min(axis=0) - margen, pts.max(axis=0) + margen
    caja = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (0.0, max(hi[2], 1.0))])
    camara = toma(caja, POLAR, AZ, asp, F["area"])
    foco = (lo + hi) / 2
    foco[2] = 0.5
    mallas = p.get("utileria") or []
    res = tuple(p["resaltado"]) if p.get("resaltado") else None
    orden = _secuencia(nombre, p, fps)
    cuadros = [Cuadro(np.asarray(p["X"][i], float), 1, "usar", res, 0, camara=camara, foco=foco)
               for i in orden]
    rutas = dibujar(modelo, cuadros, "previa", mallas, aviso=aviso)
    salida = destino / f"{nombre}.mp4"
    with tempfile.TemporaryDirectory(prefix="nudos-falla-") as tmp:
        for k, r in enumerate(rutas):
            shutil.copyfile(r, Path(tmp) / f"f{k:05d}.png")
        orden_ff = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(Path(tmp) / "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", str(salida)]
        subprocess.run(orden_ff, check=True)
    return salida


# --------------------------------------------------------------------------
# La prueba
# --------------------------------------------------------------------------
def _modelo_de(slug: str, ps: dict):
    """Lo que las previas usan del modelo, sin construirlo: la especificación y el largo de los
    tramos de la cuerda del video (el de los cuadros del error)."""
    import types

    from .spec import cargar as cargar_spec
    X = np.asarray(ps["error"]["X"][0], float)
    h = float(np.mean(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    return types.SimpleNamespace(spec=cargar_spec(slug), pasos=[types.SimpleNamespace(h=h)])


def prueba(slugs=PILOTOS, destino: Path = DESTINO, video: bool = True, solo_video: bool = False,
           aviso=print) -> dict:
    from .prueba_blender import construir_pilotos
    t0 = time.time()
    # Para dibujar desde lo guardado alcanza con la especificación y el largo de los tramos: no se
    # vuelve a construir el nudo con el motor.
    modelos = {} if solo_video else construir_pilotos(tuple(slugs))
    informe = {}
    for slug in slugs:
        if solo_video:
            ps = cargar(slug, destino)
            m = _modelo_de(slug, ps)
        else:
            m = modelos[slug]
            if m.fallas:
                raise RuntimeError(f"{slug}: el nudo tiene fallas con el motor")
            t = time.time()
            ps = piezas(m, aviso)
            guardar(slug, ps, destino)
            aviso(f"{slug}: las piezas en {time.time() - t:.0f} s")
        informe[slug] = {n: {"cuadros": len(p["X"]), "fallas": p["fallas"], "medidas": p["medidas"],
                             "calidad": p.get("calidad"), "calidad_al_reves": p.get("calidad_al_reves")}
                         for n, p in ps.items()}
        if video:
            for n, p in ps.items():
                t = time.time()
                ruta = previa(m, n, p, destino / slug, aviso)
                aviso(f"  {slug}, {n}: {ruta.name} en {time.time() - t:.0f} s")
    informe["segundos"] = round(time.time() - t0, 1)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "informe.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False, default=str),
                                          encoding="utf-8")
    return informe
