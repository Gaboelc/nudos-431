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


def _piezas_del_error(modelo, aviso=print) -> dict[str, dict]:
    """El error, el nudo terminado con el error y el uso con el error y bien hecho."""
    from . import fallas as con_cuerpos
    from . import firme_acostado
    from .animar import (animar_error, falla, pasos_con_error, pose_error, poses_con_error,
                         terminar_con_error)
    from .video import falla_en_el_poste
    spec = modelo.spec
    if spec.plantilla is not None:
        return _piezas_de_variante(modelo, aviso)
    out = {}
    t = time.time()
    A, B = pose_error(modelo)
    with firme_acostado.atando(spec):
        e = animar_error(spec, modelo)
    out["error"] = _pieza(e.X, e.fases, e.fallas, e.medidas, B.resaltado,
                          extra={"desde": A.n, "tramo": [list(A.tramo_ficha()), list(B.tramo_ficha())]})
    aviso(f"  {spec.slug}, error: {len(e.X)} cuadros, {len(e.fallas)} fallas, {time.time() - t:.0f} s")
    t = time.time()
    pasos = pasos_con_error(spec)
    PE = poses_con_error(modelo, pasos)
    with firme_acostado.atando(spec):
        tramos = terminar_con_error(spec, modelo, pasos)
    X, fases, fallas = [tramos[0].X[0] if tramos else e.X[-1]], {}, []
    for tr, P in zip(tramos, PE[1:]):
        f0 = len(X) - 1
        X += list(tr.X[1:])
        fases[f"paso {tr.n}"] = (f0, len(X) - 1)
        fallas += tr.fallas
    out["terminar"] = _pieza(X, fases, fallas, {"pasos": [tr.medidas for tr in tramos]}, PE[-1].resaltado,
                             extra={"tramo": [list(PE[0].tramo_ficha()), list(PE[-1].tramo_ficha())]})
    aviso(f"  {spec.slug}, terminado con el error: {len(X)} cuadros, {len(fallas)} fallas, {time.time() - t:.0f} s")
    if spec.error.uso in con_cuerpos.USOS:
        out |= _fallas_con_cuerpos(modelo, X[-1], None, aviso)
        return out
    t = time.time()
    poste = falla_en_el_poste(spec)
    bien, mal = (poste[0].falla if poste else falla)(spec, modelo, terminado=X[-1])
    otras = poste[0].otros(spec, modelo) if poste and hasattr(poste[0], "otros") else {}
    for nombre, u in (("falla-bien", bien), ("falla-mal", mal), *((f"falla-{k}", u) for k, u in otras.items())):
        out[nombre] = _pieza(u.X, u.fases, u.fallas, u.medidas, solido=u.solido, manos=u.manos,
                             utileria=u.utileria)
    aviso(f"  {spec.slug}, falla: bien {bien.medidas['termina']} ({bien.medidas['avance']} d), "
          f"mal {mal.medidas['termina']} ({mal.medidas['avance']} d), {time.time() - t:.0f} s")
    return out


def _fallas_con_cuerpos(modelo, terminado, visible, aviso=print) -> dict[str, dict]:
    """Las fallas con cuerpos que se mueven (nudos/fallas.py): la del error, y las de los otros errores."""
    from . import fallas as F
    from . import palos_en_uso
    spec = modelo.spec
    out = {}
    t = time.time()
    bien, mal = (palos_en_uso if palos_en_uso.va_aqui(spec) else F).falla(spec, modelo, terminado, visible)
    for nombre, u in (("falla-bien", bien), ("falla-mal", mal),
                      *((f"falla-{k}", u) for k, u in F.otros(spec, modelo).items())):
        out[nombre] = _pieza(u.X, u.fases, u.fallas, u.medidas, manos=u.manos, extra={"movimientos": u.movimientos})
        aviso(f"  {spec.slug}, {nombre}: {len(u.X)} cuadros, {len(u.fallas)} fallas, {u.medidas}")
    aviso(f"  {spec.slug}, las fallas en {time.time() - t:.0f} s")
    return out


def _piezas_de_variante(modelo, aviso=print) -> dict[str, dict]:
    """El error de una plantilla (su variante), atado con el motor desde la última pose igual hasta la
    del error, el nudo terminado con él y sus fallas."""
    from . import fallas as F
    from .animar import _atar_plantilla, juntar_tramos, poses_de_variante, primer_paso_de
    spec = modelo.spec
    e = spec.error
    if e is None or e.variante is None:
        return {}
    out = {}
    t = time.time()
    P = poses_de_variante(modelo)
    tramos = _atar_plantilla(spec, P[primer_paso_de(spec, e.variante) - 2:])
    k = e.paso - primer_paso_de(spec, e.variante) + 1
    for nombre, trs, pose in (("error", tramos[:k], P[e.paso - 1]), ("terminar", tramos[k:], P[-1])):
        if trs:
            a = juntar_tramos(trs)
            out[nombre] = _pieza(a.X, a.fases, a.fallas, a.medidas, pose.resaltado, extra={"visible": a.visible})
            aviso(f"  {spec.slug}, {nombre}: {len(a.X)} cuadros, {len(a.fallas)} fallas")
    aviso(f"  {spec.slug}, el error atado en {time.time() - t:.0f} s")
    if e.uso in F.USOS:
        ultimo = out["terminar" if "terminar" in out else "error"]
        out |= _fallas_con_cuerpos(modelo, ultimo["X"][-1], ultimo["visible"][-1], aviso)
    return out


def piezas(modelo, aviso=print) -> dict[str, dict]:
    """El error, el nudo terminado con el error, el uso con el error y bien hecho, y la aplicación
    de un nudo construido con el motor."""
    from .practica import Mesa, Practica, aplicacion
    from .repisa import PRACTICAS as REPISA
    spec = modelo.spec
    out = _piezas_del_error(modelo, aviso)
    if spec.video is None or spec.video.aplicacion is None:
        return _con_calidad(out)
    t = time.time()
    escena = spec.video.aplicacion.escena
    ap = REPISA[escena](spec, modelo, aviso) if escena in REPISA else aplicacion(spec, modelo)
    if isinstance(ap, Mesa):
        # La mesa del amarre cuadrado: los cuadros del amarre de la pata explicada (en el marco de la
        # ficha), cada junta con su matriz y el cuadro del amarre que muestra, y el movimiento de cada
        # objeto de la cocina de T22c.
        out["aplicacion"] = _pieza(ap.X, ap.fases, ap.fallas, ap.medidas,
                                   extra={"visible": ap.visible, "juntas": ap.juntas, "movimientos": ap.movimientos,
                                          "cuadros_escena": ap.cuadros, "escena": spec.video.aplicacion.escena})
        aviso(f"  {spec.slug}, aplicación: la mesa en {ap.cuadros} cuadros, {len(ap.fallas)} fallas, "
              f"{time.time() - t:.0f} s")
    elif isinstance(ap, Practica):
        # «En la práctica» (nudos/practica.py y nudos/toldo.py): la cuerda simulada, el toldo en cada cuadro,
        # la cumbrera y las cuerdas de los lados desde que el motor las mueve, y los nodos de los prusiks.
        out["aplicacion"] = _pieza(ap.X, ap.fases, ap.fallas, ap.medidas, solido=ap.solido,
                                   extra=ap.extra(spec.video.aplicacion.escena))
        aviso(f"  {spec.slug}, aplicación: {len(ap.X)} cuadros, {len(ap.fallas)} fallas, {time.time() - t:.0f} s")
    else:
        out["aplicacion"] = _pieza(ap.usado.X, ap.usado.fases, ap.usado.fallas, ap.usado.medidas,
                                   solido=ap.usado.solido, manos=ap.usado.manos, utileria=ap.usado.utileria,
                                   extra={"hacia": [float(v) for v in ap.hacia], "abraza": ap.abraza,
                                          "alargado": ap.alargado, "escena": spec.video.aplicacion.escena})
        aviso(f"  {spec.slug}, aplicación: {ap.usado.medidas['termina']}, abraza {ap.abraza}, "
              f"{time.time() - t:.0f} s")
    return _con_calidad(out)


def calidad_de(p: dict) -> tuple[dict, dict]:
    """Lo que mide `fisica.calidad` de una pieza: de su cuerda y, por nombre, de sus telas y de sus demás
    cuerdas. Una tela que bate acelera más que un brinco, así que en ellas valen los picos y los temblores
    (`tasks/t/viento.md`)."""
    from .fisica.calidad import medir
    q = medir(p["X"], 60)
    otras = {n: t["pos"] for n, t in (p.get("deformables") or {}).items()}
    otras |= {n: c["pos"] for n, c in (p.get("cuerdas") or {}).items()}
    out = {}
    for n, pos in otras.items():
        m = medir(np.asarray(pos, float), 60)
        out[n] = {k: m[k] for k in ("picos", "temblores", "aceleracion")}
    return {k: q[k] for k in ("brincos", "picos", "temblores", "largo", "aceleracion")}, out


def _con_calidad(out: dict[str, dict]) -> dict[str, dict]:
    """Las piezas con su calidad (`calidad_de`)."""
    from .fisica.calidad import medir
    for nombre, p in out.items():
        p["calidad"], otras = calidad_de(p)
        if otras:
            p["calidad_otras"] = otras
        if nombre == "error":
            q = medir(p["X"][::-1], 60)
            p["calidad_al_reves"] = {k: q[k] for k in ("brincos", "picos", "temblores")}
    return out


def guardar(slug: str, ps: dict, destino: Path = DESTINO) -> Path:
    """Los cuadros de cada pieza en cuadros.npz (`<pieza>-<cuadro>`) y lo demás en cuadros.json. Las
    telas de una pieza (`deformables`, en «En la práctica») van en el npz como `<pieza>-<tela>-pos`
    (cuadros, v, 3), y su malla (`idx`, `uv` y `ojales`) en el json. Sus demás cuerdas (`cuerdas`: la
    cumbrera y las de los lados) van en el npz como `<pieza>-cuerda-<nombre>` (cuadros − desde, n, 3), y
    desde qué cuadro están, en el json."""
    d = destino / slug
    d.mkdir(parents=True, exist_ok=True)
    datos = {f"{n}-{i:05d}": np.asarray(x, np.float32) for n, p in ps.items() for i, x in enumerate(p["X"])}
    for n, p in ps.items():
        for nombre, t in (p.get("deformables") or {}).items():
            datos[f"{n}-{nombre}-pos"] = np.asarray(t["pos"], np.float32)
        for nombre, c in (p.get("cuerdas") or {}).items():
            datos[f"{n}-cuerda-{nombre}"] = np.asarray(c["pos"], np.float32)
        for k, j in enumerate(p.get("juntas") or []):
            datos[f"{n}-junta-{k}-matriz"] = np.asarray(j["matriz"], np.float32)
            datos[f"{n}-junta-{k}-atado"] = np.asarray(j["atado"], np.int32)
        for nombre, M in (p.get("movimientos") or {}).items():
            datos[f"{n}-mov-{nombre}"] = np.asarray(M, np.float32)
    np.savez_compressed(d / "cuadros.npz", **datos)
    info = {}
    for n, p in ps.items():
        q = {k: v for k, v in p.items() if k not in ("X", "deformables", "cuerdas", "juntas", "movimientos")}
        q["cuadros"] = len(p["X"])
        if p.get("juntas"):
            q["juntas"] = [j["nombre"] for j in p["juntas"]]
        if p.get("movimientos"):
            q["movimientos"] = sorted(p["movimientos"])
        if p.get("deformables"):
            q["deformables"] = {nombre: {"idx": np.asarray(t["idx"]).tolist(), "uv": np.asarray(t["uv"]).tolist(),
                                         "ojales": [list(map(int, o)) for o in t["ojales"]]}
                                for nombre, t in p["deformables"].items()}
        if p.get("cuerdas"):
            q["cuerdas"] = {nombre: {"desde": int(c["desde"])} for nombre, c in p["cuerdas"].items()}
        info[n] = q
    (d / "cuadros.json").write_text(json.dumps(info, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    return d


def cargar(slug: str, destino: Path = DESTINO) -> dict[str, dict]:
    """Las piezas de `guardar`, con los cuadros de vuelta en `X` y las telas en `deformables`, en el
    formato acordado con T22b (`idx` (m, 3) int32, `uv` (v, 2) float32, `pos` (cuadros, v, 3)
    float32 y `ojales`), y sus demás cuerdas en `cuerdas` (`desde` y `pos` (cuadros − desde, n, 3))."""
    d = destino / slug
    info = json.loads((d / "cuadros.json").read_text(encoding="utf-8"))
    with np.load(d / "cuadros.npz") as z:
        for n, p in info.items():
            p["X"] = [z[f"{n}-{i:05d}"].astype(float) for i in range(p["cuadros"])]
            for nombre, t in (p.get("deformables") or {}).items():
                t["idx"] = np.asarray(t["idx"], np.int32)
                t["uv"] = np.asarray(t["uv"], np.float32)
                t["pos"] = z[f"{n}-{nombre}-pos"]
            for nombre, c in (p.get("cuerdas") or {}).items():
                c["pos"] = z[f"{n}-cuerda-{nombre}"]
            if p.get("juntas"):
                p["juntas"] = [{"nombre": nombre, "matriz": z[f"{n}-junta-{k}-matriz"],
                                "atado": z[f"{n}-junta-{k}-atado"]} for k, nombre in enumerate(p["juntas"])]
            if p.get("movimientos"):
                p["movimientos"] = {nombre: z[f"{n}-mov-{nombre}"] for nombre in p["movimientos"]}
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
    if modelo.spec.plantilla is not None:
        fin = np.asarray(Xs[-1], float)
        return fin[np.linalg.norm(fin[:, :2], axis=1) < CERCA_POSTE]
    if "tramo" not in p:      # el uso en el poste del nudo (nudos/en_su_poste.py): como lo encuadra el video
        from .montaje import _dentro
        return _dentro(Xs[0], modelo.spec.encuadre)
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


_MALLAS: dict[str, list] = {}


def _anfitrion(modelo) -> list[dict]:
    """Las mallas del anfitrión del nudo (los palos, el tablón), para dibujarlas en su previa."""
    from .prueba_atar import mallas_anfitrion
    if modelo.spec.anfitrion is None:
        return []
    if modelo.spec.slug not in _MALLAS:
        _MALLAS[modelo.spec.slug] = mallas_anfitrion(modelo)
    return _MALLAS[modelo.spec.slug]


def previa(modelo, nombre: str, p: dict, destino: Path, aviso=print) -> Path:
    """La previa de una pieza en 960 × 540, dibujada con el aspecto de los videos."""
    from .video import FORMATOS, POLAR, Cuadro, az_de_la_ficha, dibujar, toma
    F = FORMATOS["previa"]
    fps = F["fps"]
    asp = F["tam"][0] / F["tam"][1]
    pts = _puntos_a_encuadrar(modelo, nombre, p)
    margen = MARGEN / 2 if p.get("solido") else MARGEN
    lo, hi = pts.min(axis=0) - margen, pts.max(axis=0) + margen
    caja = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (0.0, max(hi[2], 1.0))])
    camara = toma(caja, POLAR, az_de_la_ficha(modelo.spec), asp, F["area"])
    foco = (lo + hi) / 2
    foco[2] = 0.5
    mallas = p.get("utileria") or _anfitrion(modelo)
    res = tuple(p["resaltado"]) if p.get("resaltado") else None
    orden = _secuencia(nombre, p, fps)
    vis = p.get("visible")
    cuadros = [Cuadro(np.asarray(p["X"][i], float), 1, "usar", res, 0, camara=camara, foco=foco,
                      visible=None if vis is None else vis[i]) for i in orden]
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
# La previa de «En la práctica» (con el toldo)
# --------------------------------------------------------------------------
PREVIA_PRACTICA = {"ancho": 960, "alto": 540, "fps": 30, "muestras": 16}
ATAR_RAPIDO = 2        # el atado va a esta velocidad en la previa
VIENTO_CERCA = (3.3, 8.9)   # s: lo que se mira el nudo de cerca con el viento, desde que empieza
CAMBIO_CAMARA = 0.0    # s: lo que tarda la cámara en ir del nudo al toldo, y de vuelta (0: un corte;
                       # al ir de una a otra, la cámara pasaba por el toldo)


def _camaras_practica(p: dict, orden: list[int], fps: int) -> np.ndarray:
    """De dónde mira la cámara y a qué en cada cuadro de la previa: de cerca al nudo y al tronco
    mientras se ata, se peina, se tensa la cumbrera y se quita el apoyo; de lejos al toldo mientras se
    coloca, se tensa y sopla el viento, y otra vez al nudo en el medio del viento (VIENTO_CERCA), con un
    paso suave de una a otra."""
    from .practica import ARBOL_A, CUMBRERA_Z, TRONCO_Y
    a_nudo = np.array([ARBOL_A[0] + TRONCO_Y * 0.6, 0.0, CUMBRERA_Z])
    cerca = np.concatenate([a_nudo + np.array([22.0, -72.0, 88.0]), a_nudo])
    lejos = np.concatenate([np.array([-260.0, -1150.0, 430.0]), np.array([0.0, 0.0, 150.0])])
    f = p["fases"]
    v0 = f["viento"][0]
    tramos_lejos = [(f["colocar el toldo"][0], v0 + int(60 * VIENTO_CERCA[0])),
                    (v0 + int(60 * VIENTO_CERCA[1]), len(p["X"]))]
    paso = max(CAMBIO_CAMARA * 60, 1e-9)

    def peso(i):
        w = 0.0
        for a, b in tramos_lejos:
            sube = np.clip((i - a) / paso, 0.0, 1.0) if i >= a else 0.0
            baja = (np.clip((b - i) / paso, 0.0, 1.0) if i < b else 0.0) if b < len(p["X"]) else 1.0
            w = max(w, min(sube, baja))
        return w * w * (3 - 2 * w)

    return np.array([cerca + peso(i) * (lejos - cerca) for i in orden])


def _orden_practica(p: dict, fps: int) -> list[int]:
    """Los cuadros de la escena que van en la previa: sin la caída del principio (no se ve), el
    atado a ATAR_RAPIDO y lo demás a su velocidad."""
    from .fisica.atar import FPS
    f = p["fases"]
    paso = FPS // fps
    desde = f["colgar"][1] if "colgar" in f else 0
    atado = f["tensar la cumbrera"][0]
    return list(range(desde, atado, paso * ATAR_RAPIDO)) + list(range(atado, len(p["X"]), paso))


def previa_practica(p: dict, destino: Path, nombre: str = "aplicacion", aviso=print) -> Path:
    """La previa de «En la práctica» (render/blender/previa_practica.py), con el toldo: la cuerda,
    la cumbrera, el toldo, las cuerdas de los lados, los troncos y el poste, con una cámara que va del
    nudo al toldo."""
    from . import RAIZ, blender
    from .practica import ARBOL_A, ARBOL_B, CUMBRERA_Z, RADIO_A, RADIO_B, cuerda_en
    from .toldo import ARBOL_C, RADIO_C
    C = PREVIA_PRACTICA
    orden = _orden_practica(p, C["fps"])
    t = p["deformables"]["toldo"]

    def en_cada(cual):
        """Los puntos de la cuerda en cada cuadro de la previa, con NaN mientras el motor no la mueve."""
        nada = np.full(np.shape(p["cuerdas"][cual]["pos"])[1:], np.nan)
        cuadros = [cuerda_en(p, cual, i) for i in orden]
        return np.array([nada if P is None else P for P in cuadros], np.float32)

    salida = destino / f"{nombre}.mp4"
    destino.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nudos-practica-") as tmp:
        tmp = Path(tmp)
        np.savez(tmp / "datos.npz", cuerda=np.asarray([p["X"][i] for i in orden], np.float32),
                 tela=np.asarray(t["pos"], np.float32)[orden], idx=np.asarray(t["idx"], np.int32),
                 camara=_camaras_practica(p, orden, C["fps"]).astype(np.float32),
                 **{f"mas-{n}": en_cada(n) for n in p["cuerdas"]})
        lote = {"datos": str(tmp / "datos.npz"), "b": [ARBOL_B[0] - RADIO_B, ARBOL_B[1], CUMBRERA_Z],
                "cuerdas": sorted(p["cuerdas"]),
                "troncos": [[ARBOL_A[0], ARBOL_A[1], RADIO_A, 1200.0], [ARBOL_B[0], ARBOL_B[1], RADIO_B, 1200.0],
                            [float(ARBOL_C[0]), float(ARBOL_C[1]), RADIO_C, 1200.0], [0.0, -430.0, 4.375, 150.0]],
                "ancho": C["ancho"], "alto": C["alto"], "muestras": C["muestras"], "salida": str(tmp)}
        (tmp / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
        orden_b = [blender.ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1",
                   "--python", str(RAIZ / "render" / "blender" / "previa_practica.py"), "--", "--lote",
                   str(tmp / "lote.json")]
        proc = subprocess.Popen(orden_b, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace")
        cola = []
        for linea in proc.stdout:
            cola = (cola + [linea.rstrip()])[-20:]
            if linea.startswith("listo:") and int(linea.split()[1]) % 300 == 0:
                aviso(f"    previa de {nombre}: cuadro {linea.split()[1]} de {len(orden)}")
        if proc.wait() != 0:
            raise RuntimeError("Blender no pudo dibujar la previa de «En la práctica»:\n" + "\n".join(cola))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(C["fps"]), "-i",
                        str(tmp / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-movflags", "+faststart", str(salida)], check=True)
    return salida


def previa_mesa(p: dict, destino: Path, nombre: str = "aplicacion", aviso=print) -> Path:
    """La previa de la mesa del amarre cuadrado (render/blender/previa_mesa.py): los palos, el
    tablero, las ollas y el amarre de cada junta, con la cámara de cerca en la pata explicada y de
    lejos en lo demás. El amarre explicado va al doble y lo demás a su velocidad."""
    from . import RAIZ, blender
    from .utileria import lugar
    C = PREVIA_PRACTICA
    paso = 60 // C["fps"]
    a, b = p["fases"]["pata explicada"]
    F = int(p["cuadros_escena"])
    orden = list(range(0, b, paso * ATAR_RAPIDO)) + list(range(b, F, paso))
    juntas = p["juntas"]
    nombres = sorted(p["movimientos"])
    cocina = lugar("cocina")
    objetos = []
    for n_ in nombres:
        o = cocina.objeto(n_)
        objetos.append({"nombre": n_, "tipo": o.tipo, **o.datos})
    X = np.asarray(p["X"], np.float32)
    h = float(np.mean(np.linalg.norm(np.diff(X[-1], axis=0), axis=1)))
    vis = p.get("visible")
    vistos = (np.full(len(X), X.shape[1]) if vis is None
              else np.minimum(X.shape[1], np.floor(np.asarray(vis, float) / h + 1e-6).astype(int) + 1))
    J0 = np.asarray(juntas[0]["matriz"], float)
    foco = J0[0][:3, 3] + np.array([0.0, 0.0, 4.0])
    cerca = np.concatenate([foco + np.array([28.0, -62.0, 58.0]), foco])
    lejos = np.concatenate([np.array([-120.0, -520.0, 260.0]), np.array([90.0, 0.0, 40.0])])
    camara = np.array([cerca if i < b else lejos for i in orden], np.float32)
    salida = destino / f"{nombre}.mp4"
    destino.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nudos-mesa-") as tmp:
        tmp = Path(tmp)
        np.savez(tmp / "datos.npz", cuerda=X, vistos=vistos.astype(np.int32),
                 juntas=np.stack([np.asarray(j["matriz"], np.float32)[orden] for j in juntas], axis=1),
                 atado=np.stack([np.asarray(j["atado"], np.int32)[orden] for j in juntas], axis=1),
                 objetos=np.stack([np.asarray(p["movimientos"][n_], np.float32)[orden] for n_ in nombres], axis=1),
                 camara=camara)
        lote = {"datos": str(tmp / "datos.npz"), "objetos": objetos, "ancho": C["ancho"], "alto": C["alto"],
                "muestras": C["muestras"], "salida": str(tmp)}
        (tmp / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
        orden_b = [blender.ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1",
                   "--python", str(RAIZ / "render" / "blender" / "previa_mesa.py"), "--", "--lote",
                   str(tmp / "lote.json")]
        proc = subprocess.Popen(orden_b, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace")
        cola = []
        for linea in proc.stdout:
            cola = (cola + [linea.rstrip()])[-20:]
            if linea.startswith("listo:") and int(linea.split()[1]) % 300 == 0:
                aviso(f"    previa de la mesa: cuadro {linea.split()[1]} de {len(orden)}")
        if proc.wait() != 0:
            raise RuntimeError("Blender no pudo dibujar la previa de la mesa:\n" + "\n".join(cola))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(C["fps"]), "-i",
                        str(tmp / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-movflags", "+faststart", str(salida)], check=True)
    return salida


def previa_escena(cuerdas, objetos, camara, destino: Path, nombre: str, aviso=print, fov: float | None = None) -> Path:
    """Una previa con cuerdas y cuerpos que se mueven (render/blender/previa_escena.py), para revisar el
    movimiento: `cuerdas` son (cuadros (T, N, 3), el cuadro que muestra en cada uno (F,) y su matriz
    (F, 4, 4)); `objetos`, cilindros {a, b, r} o cajas {centro, medio}, con su `color` y su `matriz`
    (F, 4, 4); y `camara` (F, 6), de dónde mira y a qué. `fov`: la lente del video, en grados a lo alto; sin él, una
    fija de 35 mm, que en horizontal ve un 6 % menos y en vertical, 1,7 veces más."""
    from . import RAIZ, blender
    C = PREVIA_PRACTICA
    F = len(camara)
    salida = destino / f"{nombre}.mp4"
    destino.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nudos-escena-") as tmp:
        tmp = Path(tmp)
        datos = {"camara": np.asarray(camara, np.float32)}
        for k, (X, cual, M) in enumerate(cuerdas):
            datos[f"cuerda-{k}"] = np.asarray(X, np.float32)
            datos[f"cual-{k}"] = np.asarray(cual, np.int32)
            datos[f"matriz-{k}"] = np.asarray(M, np.float32)
        for k, o in enumerate(objetos):
            datos[f"objeto-{k}"] = np.asarray(o["matriz"], np.float32)
        np.savez(tmp / "datos.npz", **datos)
        lote = {"datos": str(tmp / "datos.npz"), "cuerdas": len(cuerdas),
                "objetos": [{k: v for k, v in o.items() if k != "matriz"} for o in objetos],
                "ancho": C["ancho"], "alto": C["alto"], "muestras": C["muestras"], "salida": str(tmp)}
        if fov is not None:
            lote["fov"] = float(fov)
        (tmp / "lote.json").write_text(json.dumps(lote), encoding="utf-8")
        orden_b = [blender.ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1",
                   "--python", str(RAIZ / "render" / "blender" / "previa_escena.py"), "--", "--lote",
                   str(tmp / "lote.json")]
        proc = subprocess.Popen(orden_b, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                encoding="utf-8", errors="replace")
        cola = []
        for linea in proc.stdout:
            cola = (cola + [linea.rstrip()])[-20:]
            if linea.startswith("listo:") and int(linea.split()[1]) % 300 == 0:
                aviso(f"    previa {nombre}: cuadro {linea.split()[1]} de {F}")
        if proc.wait() != 0:
            raise RuntimeError("Blender no pudo dibujar la previa:\n" + "\n".join(cola))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(C["fps"]), "-i",
                        str(tmp / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                        "-movflags", "+faststart", str(salida)], check=True)
    return salida


PELTRE, MADERA, TABLA = (0.25, 0.32, 0.42), (0.57, 0.55, 0.51), (0.66, 0.52, 0.36)


def objetos_previa(lugar, nombres, movimientos: dict, orden) -> list[dict]:
    """Los objetos de un lugar de la utilería, con su movimiento en cada cuadro de `orden`, como los
    dibuja `previa_escena`: los palos y los postes, las tablas y las ollas y tazas."""
    quieto = np.repeat(np.eye(4)[None], len(orden), axis=0)
    out = []
    for n in nombres:
        o = lugar.objeto(n)
        d = o.datos
        M = np.asarray(movimientos[n])[orden] if n in movimientos else quieto
        if o.tipo == "palo":
            f = {"tipo": "cilindro", "a": d["a"], "b": d["b"], "r": d["r"], "color": MADERA}
        elif o.tipo == "poste":
            f = {"tipo": "cilindro", "a": [*d["en"], 0.0], "b": [*d["en"], d["alto"]], "r": d["r"], "color": MADERA}
        elif o.tipo == "tabla":
            f = {"tipo": "caja", "centro": d["centro"], "medio": [d["largo"] / 2, d["ancho"] / 2, d["grueso"] / 2],
                 "color": TABLA}
        else:
            en = d["en"]
            f = {"tipo": "cilindro", "a": en, "b": [en[0], en[1], en[2] + d.get("alto", 10.0)], "r": d["r"],
                 "color": PELTRE}
        out.append({**f, "matriz": M})
    return out


def previa_repisa(p: dict, destino: Path, nombre: str = "aplicacion", aviso=print) -> Path:
    """La previa de la repisa de la eslinga (nudos/repisa.py), a su velocidad: la eslinga de la punta
    derecha de cerca mientras la tabla está vacía, la carga de medio plano y, al final, la eslinga
    cargada otra vez de cerca."""
    from .utileria import lugar
    paso = 60 // PREVIA_PRACTICA["fps"]
    F = int(p["cuadros_escena"])
    orden = list(range(0, F, paso))
    cocina = lugar("cocina")
    nombres = ["palo-repisa", "poste-repisa-1", "poste-repisa-2", *sorted(p["movimientos"])]
    objetos = objetos_previa(cocina, nombres, p["movimientos"], orden)
    cuerdas = [(p["X"], np.asarray(j["atado"])[orden], np.asarray(j["matriz"])[orden]) for j in p["juntas"]]
    M0 = np.asarray(p["juntas"][0]["matriz"][-1], float)
    foco = M0[:3, 3] + np.array([-5.7, 0.0, 10.0])
    tabla = np.asarray(cocina.objeto("tabla-repisa").datos["centro"], float)
    cerca = np.concatenate([foco + np.array([34.0, -62.0, 22.0]), foco])
    media = np.concatenate([tabla + np.array([60.0, -190.0, 60.0]), tabla + np.array([0.0, 0.0, 14.0])])
    a, b = p["fases"]["colgada"][1], p["fases"]["olla-3"][1]
    cam = []
    for i in orden:
        u = min(max((i - 0.5 * a) / (0.5 * a), 0.0), 1.0)
        u = u * u * (3 - 2 * u)
        w = min(max((i - b - 24) / 60.0, 0.0), 1.0)
        w = w * w * (3 - 2 * w)
        c = cerca + u * (media - cerca)
        cam.append(c + w * (cerca - c))
    return previa_escena(cuerdas, objetos, np.array(cam), destino, nombre, aviso)


def previa_falla(spec, p: dict, destino: Path, nombre: str, aviso=print) -> Path:
    """La previa de una falla con cuerpos (nudos/fallas.py), a su velocidad y con una pausa al final: de
    cerca, el nudo; en la de la tabla que se levanta de una punta, la tabla entera."""
    from . import fallas as F
    orden = _secuencia(nombre, p, PREVIA_PRACTICA["fps"])
    quieto = np.repeat(np.eye(4)[None], len(orden), axis=0)
    objetos = []
    for c in F.cuerpos_de(spec):
        M = np.asarray(p["movimientos"][c["nombre"]])[orden] if c["nombre"] in p["movimientos"] else quieto
        tipo = {"tipo": "caja", "color": TABLA} if "medio" in c else {"tipo": "cilindro", "color": MADERA}
        objetos.append({**{k: v for k, v in c.items() if k != "nombre"}, **tipo, "matriz": M})
    if spec.anfitrion.tipo == "cruz":
        foco, desde = np.array([0.0, 0.0, 6.0]), np.array([16.0, -46.0, 44.0])
    elif nombre in ("falla-bien", "falla-mal"):
        foco, desde = np.array([-10.0, 0.0, 10.0]), np.array([42.0, -74.0, 30.0])
    else:
        foco, desde = np.array([-58.0, 0.0, 22.0]), np.array([40.0, -230.0, 60.0])
    camara = np.repeat(np.concatenate([foco + desde, foco])[None], len(orden), axis=0)
    X = np.asarray([p["X"][i] for i in orden], np.float32)
    return previa_escena([(X, np.arange(len(orden)), quieto)], objetos, camara, destino, nombre, aviso)


# --------------------------------------------------------------------------
# La prueba
# --------------------------------------------------------------------------
def _modelo_de(slug: str, ps: dict):
    """Lo que las previas usan del modelo, sin construirlo: la especificación y el largo de los
    tramos de la cuerda del video (el de los cuadros del error). Con anfitrión, el modelo entero (del
    caché), que hace falta para dibujarlo."""
    import types

    from .spec import cargar as cargar_spec
    if cargar_spec(slug).anfitrion is not None:
        from .prueba_blender import construir_pilotos
        return construir_pilotos((slug,))[slug]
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
                             "calidad": p.get("calidad"), "calidad_al_reves": p.get("calidad_al_reves"),
                             "calidad_otras": p.get("calidad_otras")}
                         for n, p in ps.items()}
        if video:
            for n, p in ps.items():
                t = time.time()
                if p.get("juntas") and "tabla-repisa" in p["movimientos"]:
                    ruta = previa_repisa(p, destino / slug, n, aviso)
                elif p.get("juntas"):
                    ruta = previa_mesa(p, destino / slug, n, aviso)
                elif p.get("movimientos"):
                    ruta = previa_falla(m.spec, p, destino / slug, n, aviso)
                elif p.get("deformables"):
                    ruta = previa_practica(p, destino / slug, n, aviso)
                else:
                    ruta = previa(m, n, p, destino / slug, aviso)
                aviso(f"  {slug}, {n}: {ruta.name} en {time.time() - t:.0f} s")
    informe["segundos"] = round(time.time() - t0, 1)
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "informe.json").write_text(json.dumps(informe, indent=1, ensure_ascii=False, default=str),
                                          encoding="utf-8")
    return informe
