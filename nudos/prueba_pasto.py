"""La prueba del pasto que se mece (Gabriel, 22 dic; tasks/t/prueba-pasto.md): la misma toma de 5 s del tensor ajustable en
una estaca del asta, con el pasto quieto y con el que se mece, y lo que se mide de las dos. No entra en ningún video.

    python -m nudos.prueba_pasto dibujo                     el dibujo sencillo, sin Blender
    python -m nudos.prueba_pasto tapa                       lo que tapa el nudo y lo que toca la cuerda, sin Blender
    python -m nudos.prueba_pasto toma <versión> [--formato 1080|4k] [--cuadros a:b] [--muestras n]   los cuadros, con Blender
    python -m nudos.prueba_pasto camara <quieto|mece> [los mismos]   los de una escena de verdad, con la cámara que se aleja
    python -m nudos.prueba_pasto parpadeo <corrida> [--referencia <corrida>]   cuánto parpadea
    python -m nudos.prueba_pasto video <versión>            lado a lado: quieto y esa versión
    python -m nudos.prueba_pasto deciden                    lo que falta del 4K, para correrlo a mano (D:/nudos/pasto-4k.ps1)

Las versiones: «quieto», las de `mece.FUERZAS` y las de PAREJAS. `toma` va dentro del candado de la tarjeta. Sale todo en SALIDA.

El lugar es el del lote del 22 dic (`LOTE`), con la luz de relleno y el pasto sin brillo que ya eligió Gabriel: se lee y no
se toca. El viento es el del toldo (`toldo.RACHAS`), que en el asta sopla hacia donde vuela la bandera.

La segunda toma, «camara», es el plano «lejos» del tensor ajustable (planos.PLANOS["viento-a-la-estaca"]), con el pasto como entra
en las escenas (nudos/mece33.py): pasa por todas las distancias, del nudo a la tienda entera.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from . import RAIZ, camara as K, escenas as E, mece as M, pasto as P, toldo as T

SALIDA = Path(os.environ.get("NUDOS_PASTO", "D:/nudos/pruebas-motor/pasto"))
LOTE = Path("D:/nudos/aspecto-videos/trabajo/luz/lote-asta.json")
FPS, SEGUNDOS = 60, 5.0
CUADROS = int(FPS * SEGUNDOS)
DESDE = 1.9                       # s del viento: ya sopla parejo, y en los 5 s pasan dos ráfagas
FOV = 34.0                        # la de la toma «lugares-asta-tensor»
FORMATOS = {"1080": (1920, 1080), "4k": (3840, 2160)}
GUION = RAIZ / "render" / "blender" / "mece.py"
VERSIONES = ("quieto", *M.FUERZAS)
PAREJAS = {"un-poco-mas-parejo-2": "un-poco-mas"}      # con el movimiento parejo y las plantas sueltas (la gestora, 23 dic): su fuerza


# --------------------------------------------------------------------------
# La toma
# --------------------------------------------------------------------------
def lugar() -> dict:
    """El asta del lote del 22 dic, con el relleno fuerte y el pasto sin brillo."""
    L = json.loads(LOTE.read_text(encoding="utf-8"))["lugares"][-1]
    L["aspecto"] = {**L["aspecto"], "relleno": 1.6, "pasto_brillo": 0.0}
    L["tomas"] = []
    return L


def estaca(L: dict) -> dict:
    return next(o for o in L["objetos"] if o["nombre"] == "estaca-3")


def camaras(L: dict) -> list[dict]:
    """La de la toma «lugares-asta-tensor», que gira despacio alrededor de la estaca como en los videos (`camara.DERIVA`)."""
    e = np.asarray(estaca(L)["pie"], float)
    u = e / np.linalg.norm(e)
    mira = e + [0.0, 0.0, 8.0]
    r = e + 60.0 * np.array([u[1], -u[0], 0.0]) + [0.0, 0.0, 30.0] - mira
    out = []
    for a in K.DERIVA * (np.arange(CUADROS) / FPS - SEGUNDOS / 2):
        c, s = math.cos(a), math.sin(a)
        out.append({"pos": (mira + [c * r[0] - s * r[1], s * r[0] + c * r[1], r[2]]).tolist(), "mira": mira.tolist(), "fov": FOV})
    return out


def viento(L: dict) -> dict:
    """El del toldo, hacia donde vuela la bandera del asta: los números de `Campo`, como van en el lote."""
    vuela = next(o for o in L["objetos"] if o["tipo"] == "bandera")["vuela"]
    return {"direccion": [float(x) for x in vuela], "media": T.MEDIA, "desde": T.DESDE, "subir": T.SUBIR,
            "rachas": [{"t": r.t, "dura": r.dura, "sube": r.sube, "centro": r.centro, "ancho": r.ancho} for r in T.RACHAS],
            "intensidad": list(T.INTENSIDAD), "semilla": T.SEMILLA}


def eje_de(malla: str) -> np.ndarray:
    """El eje de una cuerda, de su malla: el medio de cada vuelta de vértices."""
    with np.load(malla) as z:
        V, c = z["vertices"].astype(float), z["caras"][0]
    lados = int(np.max(c) - np.min(c)) // 2 * 2
    lados = next(n for n in (lados, lados - 2, lados + 2, 64, 72, 80) if n and len(V) % n == 0)
    return V.reshape(-1, lados, 3).mean(1)


def estorbos(L: dict) -> list:
    """Lo que el pasto no puede atravesar en esta toma: la cuerda del tensor y su estaca, con su radio (d)."""
    e = estaca(L)
    a, b = np.asarray(e["pie"], float), np.asarray(e["b"], float)
    cuerda = eje_de(next(c for c in L["cuerdas"] if c["nombre"] == "viento-3")["malla"])
    return [(cuerda[cuerda[:, 2] < 40.0], 0.55), (a + np.linspace(-0.1, 1, 80)[:, None] * (b - a), float(e["r"]))]


def lote_mece(L: dict, version: str) -> dict | None:
    if version == "quieto":
        return None
    e = estaca(L)["pie"]
    d = {"campo": viento(L), "fuerza": M.FUERZAS[PAREJAS.get(version, version)], "foco": [float(e[0]), float(e[1])], "cerca": 110.0,
         "lejos": 300.0, "estorbos": [[X.round(3).tolist(), r] for X, r in estorbos(L)]}
    return {**d, "parejo": list(M.PAREJO)} if version in PAREJAS else d


# --------------------------------------------------------------------------
# El césped, sin Blender
# --------------------------------------------------------------------------
def cesped(L: dict, niveles=(0,), cerca: float = 120.0, version: str = "quieto"):
    """Las briznas del lugar a menos de `cerca` d de la estaca, como salen en Blender: sus vértices (n, nv, 3), su color y,
    con los nombres de `mece.briznas`, cómo se mueven."""
    from PIL import Image
    for modulo, tablas in L["escenas"].items():
        for tabla, valor in tablas.items():
            getattr({"formas": E, "donde": P}[modulo], tabla)[L["clave"]] = valor
    with Image.open(Path(L["recursos"]) / "texturas/leafy_grass/leafy_grass_disp_2k.jpg") as im:
        alto = E.altura(np.asarray(im.convert("L"), np.float32) / 255.0)
    clave, objetos, foco = L["clave"], L["objetos"], np.asarray(estaca(L)["pie"][:2], float)
    partes = [p for p in E.matas(clave, E.MIRAN[clave], E.estorbos(objetos)) if p[0] in niveles]
    for nivel, V, F, tono in E.briznas(clave, partes, lambda x, y: E.relieve(clave, objetos, alto, x, y)):
        mov = M.briznas(nivel, V, estorbos(L), M.PAREJO if version in PAREJAS else M.CEDE)
        nv = 2 * (len(E.NIVELES[nivel][4]) - 1) + 1
        ok = np.hypot(*(V.reshape(-1, nv, 3)[:, 0, :2] - foco).T) < cerca
        yield nivel, V.reshape(-1, nv, 3)[ok], tono.reshape(-1, nv, 3)[ok], {k: v.reshape(len(ok), nv, -1)[ok] for k, v in mov.items()}


def mover(m: M.Mece, V, mov: dict, t: float) -> np.ndarray:
    """Las briznas V (n, nv, 3) en el tiempo t."""
    n, nv = V.shape[:2]
    R = mov["raiz"][:, 0].astype(float)
    D = np.repeat(m.doblez(R[:, 0], R[:, 1], t), nv, 0)
    cede = mov["cede"].reshape(-1) * M.vaiven(mov["fase"].reshape(-1), t)
    return M.doblar(V.reshape(-1, 3), mov["raiz"].reshape(-1, 3), D, cede).reshape(n, nv, 3)


def proyectar(c: dict, W: int, H: int):
    """La función que lleva puntos (…, 3) a píxeles y a su distancia delante de la cámara."""
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0, 0, 1.0])
    der /= np.linalg.norm(der)
    arr = np.cross(der, f)
    k = (H / 2) / math.tan(math.radians(c["fov"]) / 2)

    def f_(X):
        Q = np.asarray(X, float) - pos
        z = np.maximum(Q @ f, 1e-3)
        return np.stack([W / 2 + k * (Q @ der) / z, H / 2 - k * (Q @ arr) / z], -1), Q @ f
    return f_


def _movimiento(L: dict, version: str) -> M.Mece | None:
    m = lote_mece(L, version)
    return None if m is None else M.de_lote(m)


NOMBRES = {"quieto": "Hoy: quieto", "apenas": "Apenas", "un-poco-mas": "Un poco más", "el-doble": "El doble",
           "un-poco-mas-parejo-2": "Un poco más, parejo"}


def _escribir_video(ruta: Path, W: int, H: int, fps: int, crf: int = 18):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
                             "-i", "-", "-c:v", "libx264", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(ruta)],
                            stdin=subprocess.PIPE)


def _dibujar_version(v: str, ruta: str, W: int = 640, H: int = 540) -> int:
    from PIL import Image, ImageDraw, ImageFont
    L = lugar()
    cams = camaras(L)
    _, V, tono, mov = next(cesped(L, cerca=75.0, version=v))
    medio = np.concatenate([V[:, :-1].reshape(len(V), -1, 2, 3).mean(2), V[:, -1:]], 1)
    mov = {k: np.concatenate([x[:, :-1:2], x[:, -1:]], 1) for k, x in mov.items()}
    e = estaca(L)
    cuerda = estorbos(L)[0][0][::12]
    color = [tuple(int(c) for c in x) for x in 255 * np.clip(tono[:, -1] * 2.2, 0, 1) ** (1 / 2.2)]
    fuente = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 24)
    m, campo = _movimiento(L, v), _movimiento(L, "apenas").campo
    ff = _escribir_video(Path(ruta), W, H, FPS // 2)
    for k in range(0, CUADROS, 2):
        t = DESDE + k / FPS
        pr = proyectar(cams[k], W, H)
        qc, zc = pr(cuerda)
        qe, _ = pr(np.array([e["pie"], e["b"]]))
        q, z = pr(medio if m is None else mover(m, medio, mov, t))
        ve = (z > 4).all(1) & (q[..., 0] > -40).any(1) & (q[..., 0] < W + 40).any(1) & (q[..., 1] > -40).any(1) & (q[..., 1] < H + 40).any(1)
        im = Image.new("RGB", (W, H), (38, 44, 30))
        d = ImageDraw.Draw(im)
        z0, puesta = float(np.median(zc)), False
        for i in np.flatnonzero(ve)[np.argsort(-z[ve, 0])]:
            if not puesta and z[i, 0] < z0:
                d.line([tuple(p) for p in qe], fill=(150, 143, 130), width=26)
                d.line([tuple(p) for p in qc], fill=(232, 230, 222), width=9, joint="curve")
                puesta = True
            d.line([tuple(p) for p in q[i]], fill=color[i], width=2 if z[i, 0] < 60 else 1)
        d.rectangle([0, 0, W, 38], fill=(20, 22, 18))
        d.text((14, 2), NOMBRES[v], font=fuente, fill=(255, 255, 255))
        # La fuerza del viento en la estaca.
        u = float(np.linalg.norm(campo.velocidad(np.array([[*e["pie"][:2], M.ALTURA]]), t)[0]))
        d.rectangle([W - 330, 10, W - 330 + int(200 * u / 7.0), 28], fill=(120, 170, 220))
        d.text((W - 118, 2), "viento", font=fuente, fill=(120, 170, 220))
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("ffmpeg falló")
    return len(V)


def dibujo(aviso=print) -> Path:
    """El dibujo sencillo: las briznas de cerca como líneas, con la cuerda y la estaca, quietas y con cada fuerza. Un
    proceso por versión."""
    from concurrent.futures import ProcessPoolExecutor
    partes = [SALIDA / f"dibujo-{v}.mp4" for v in VERSIONES]
    with ProcessPoolExecutor(len(VERSIONES)) as pool:
        n = list(pool.map(_dibujar_version, VERSIONES, map(str, partes)))
    aviso(f"{n[0]} briznas")
    ruta = SALIDA / "dibujo-del-movimiento.mp4"
    juntar(partes, ruta)
    for p in partes:
        p.unlink()
    return ruta


def juntar(partes: list[Path], ruta: Path) -> None:
    """Varios videos iguales, uno al lado del otro."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *(x for p in partes for x in ("-i", str(p))), "-filter_complex",
                    f"hstack=inputs={len(partes)}", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(ruta)], check=True)


# --------------------------------------------------------------------------
# Lo que tapa el nudo y lo que toca la cuerda
# --------------------------------------------------------------------------
def _distancia_a_eje(A, B, eje) -> np.ndarray:
    """De cada tramo A→B (n, 3), lo más cerca que pasa de un eje: con 9 puntos por tramo."""
    from scipy.spatial import cKDTree
    s = np.linspace(0, 1, 9)
    Q = A[:, None] + s[None, :, None] * (B - A)[:, None]
    d, _ = cKDTree(eje).query(Q.reshape(-1, 3), distance_upper_bound=12.0)
    return d.reshape(len(A), -1).min(1)


def _tapa_version(v: str, cada: int) -> dict:
    L = lugar()
    cams = camaras(L)
    W, H = 1920, 1080
    est = estorbos(L)
    cuerda = est[0][0][::3]
    _, V, _, mov = next(cesped(L, cerca=75.0, version=v))
    m = _movimiento(L, v)
    tapadas, tocan, corre = [], [], []
    for k in range(0, CUADROS, cada):
        X = V if m is None else mover(m, V, mov, DESDE + k / FPS)
        medio = np.concatenate([X[:, :-1].reshape(len(X), -1, 2, 3).mean(2), X[:, -1:]], 1)
        A, B = medio[:, :-1].reshape(-1, 3), medio[:, 1:].reshape(-1, 3)
        dentro = np.zeros(len(X), bool)
        for eje, r in est:
            dentro |= (_distancia_a_eje(A, B, eje).reshape(len(X), -1).min(1) < r)
        tocan.append(int(dentro.sum()))
        tapadas.append(_tapada(proyectar(cams[k], W, H), X, cuerda, H))
        corre.append(float(np.percentile(np.linalg.norm(X[:, -1] - V[:, -1], axis=1), 95)))
    return {"tapa_%": [round(100 * float(f(tapadas)), 2) for f in (np.min, np.mean, np.max)],
            "tocan": [min(tocan), max(tocan)], "punta_p95_mm": round(8 * max(corre), 1)}


def tapa(aviso=print, cada: int = 15) -> dict:
    """Con el pasto quieto y con cada fuerza, en los cuadros de la toma: qué parte de la cuerda del nudo queda detrás de
    alguna brizna y cuántas briznas entran en la cuerda o en la estaca. Un proceso por versión."""
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(len(VERSIONES)) as pool:
        out = dict(zip(VERSIONES, pool.map(_tapa_version, VERSIONES, [cada] * len(VERSIONES))))
    for v, d in out.items():
        aviso(f"{v}: la cuerda tapada, {d['tapa_%']} % (mínimo, media y máximo); briznas que entran en la cuerda o la "
              f"estaca, {d['tocan']}; la punta se corre hasta {d['punta_p95_mm']} mm (95 % de las briznas)")
    (SALIDA / "tapa.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


def _tapada(pr, X, cuerda, H: int) -> float:
    """Qué parte de la cuerda (su eje y sus dos orillas) tiene una brizna delante."""
    from PIL import Image, ImageDraw
    q, z = pr(cuerda)
    r = 0.5 * H / 2 / math.tan(math.radians(FOV) / 2) / z
    a, b = np.maximum(q.min(0) - 20, 0).astype(int), (q.max(0) + 20).astype(int)
    b = np.minimum(b, [int(H * 16 / 9), H])
    Q, zq = pr(X)
    cae = (Q.max(1) > a).all(1) & (Q.min(1) < b).all(1) & (zq[:, 0] > 2)
    # Por capas: la cuerda, en tramos de distancia parecida, contra lo que tiene delante.
    n = tapados = 0
    for zona in np.array_split(np.argsort(z), 12):
        im = Image.new("1", tuple(int(x) for x in (b - a)))
        d = ImageDraw.Draw(im)
        for i in np.flatnonzero(cae & (zq.min(1) < z[zona].min() - 0.6)):
            p = Q[i] - a
            borde = np.concatenate([p[:-1:2], p[-1:], p[1:-1:2][::-1]])
            d.polygon([tuple(x) for x in borde], fill=1)
        M_ = np.asarray(im)
        for lado in (-0.7, 0.0, 0.7):
            u = np.round(q[zona] - a + np.column_stack([lado * r[zona], np.zeros(len(zona))])).astype(int)
            ok = (u >= 0).all(1) & (u[:, 0] < M_.shape[1]) & (u[:, 1] < M_.shape[0])
            n += int(ok.sum())
            tapados += int(M_[u[ok, 1], u[ok, 0]].sum())
    return tapados / max(n, 1)


# --------------------------------------------------------------------------
# Menos memoria: de la foto de 16K, solo lo que se ve
# --------------------------------------------------------------------------
# utileria.franja carga la foto entera (2,1 GB), la copia entera (otros 2,1) y se queda con la franja de −30° a 40° (0,8). Esta
# toma mira hacia abajo, y lo más lejos que se ve está a 15,4° bajo el horizonte de la foto: con ese pedazo basta, y se saca
# antes de abrir Blender, línea por línea.
SE_VE = (-30.0, -12.0)


def filas_hdr(ruta: Path, desde: int, hasta: int) -> np.ndarray:
    """Las filas `desde`:`hasta` de un .hdr, contadas desde abajo como en Blender: (filas, ancho, 4), sin cargar lo demás."""
    import mmap
    with open(ruta, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as b:
        i = b.find(b"\n\n") + 2
        j = b.find(b"\n", i)
        ejes = b[i:j].split()
        if ejes[0] != b"-Y" or ejes[2] != b"+X":
            raise ValueError(f"{ruta}: no sé leer {ejes}")
        alto, ancho, i = int(ejes[1]), int(ejes[3]), j + 1
        out = np.ones((hasta - desde, ancho, 4), np.float32)
        fila = np.empty(4 * ancho, np.uint8)
        for y in range(alto - 1, desde - 1, -1):
            if b[i] != 2 or b[i + 1] != 2 or b[i + 2] * 256 + b[i + 3] != ancho:
                raise ValueError(f"{ruta}: la fila {y} no viene comprimida por canales")
            i, k, sirve = i + 4, 0, y < hasta
            while k < 4 * ancho:
                n = b[i]
                if n > 128:
                    n -= 128
                    if sirve:
                        fila[k:k + n] = b[i + 1]
                    i += 2
                else:
                    if sirve:
                        fila[k:k + n] = np.frombuffer(b[i + 1:i + 1 + n], np.uint8)
                    i += 1 + n
                k += n
            if sirve:
                c = fila.reshape(4, ancho)
                out[y - desde, :, :3] = (c[:3] * np.where(c[3] > 0, np.ldexp(1.0, c[3].astype(int) - 136), 0.0)).T
    return out


def franja(L: dict, nombre: str = "franja-asta", grados=SE_VE) -> dict:
    """El pedazo de la foto de 16K que se ve en la toma, ya sacado: su archivo y sus grados sobre el horizonte."""
    ruta = SALIDA / f"{nombre}.npy"
    if not ruta.exists():
        foto = Path(L["recursos"]) / "texturas/je_gray_02/je_gray_02_16k.hdr"
        a, b = (int(round((g + 90.0) / 180.0 * 8192)) for g in grados)
        np.save(ruta, filas_hdr(foto, a, b))
    return {"archivo": str(ruta), "grados": list(grados)}


SOL = 21.2                    # grados: la altura del sol del HDRI, su punto más brillante
CELDA = 160.0                 # d: la de escenas.en_celdas


def ligera(malla: str, vueltas: int = 8, lados: int = 2) -> str:
    """La malla de una cuerda que no sale en la toma y solo da sombra, con uno de cada `vueltas` anillos y uno de cada
    `lados` puntos: 16 veces menos. Va sin las puntas redondeadas. Se escribe en SALIDA, y da su ruta."""
    ruta = SALIDA / "ligeras" / Path(malla).name
    with np.load(malla) as z:
        V, F = z["vertices"], z["caras"]
        n = F[0].max() - 1                               # la primera cara es (0, n, n + 1, 1): va del primer anillo al segundo
        # Primero va el cuerpo, donde la cara k sale del punto k; las dos puntas van al final, enganchadas a sus anillos.
        punta = np.flatnonzero(F[:, 0] != np.arange(len(F)))
        anillos = (punta[0] if len(punta) else len(F)) // n + 1
        i, j = np.arange(0, anillos - vueltas, vueltas), np.arange(0, n, lados)
        k = (i[:, None] * n + j[None]).ravel()
        fila, col = F[k] // n - np.repeat(i, len(j))[:, None], F[k] % n - np.tile(j, len(i))[:, None]
        m = n // lados
        caras = (np.repeat(np.arange(len(i)), len(j))[:, None] + fila) * m + (np.tile(np.arange(m), len(i))[:, None] + col) % m
        kv = (np.arange(0, anillos, vueltas)[:len(i) + 1, None] * n + j[None]).ravel()
        d = {c: z[c][kv] if len(z[c]) == len(V) else z[c][k] for c in z.files if c != "caras"}
    if caras.min() < 0 or caras.max() >= len(kv):        # Blender no lo revisa: escribe fuera de la memoria y se cae
        raise ValueError(f"{Path(malla).name}: una cara apunta a un punto que no existe")
    ruta.parent.mkdir(parents=True, exist_ok=True)
    np.savez(ruta, **d, caras=caras.astype(np.int32))
    return str(ruta)


def celdas(L: dict, cams=None, hasta: float = 1500.0) -> list:
    """Las celdas del césped que salen en la toma (o en la de las cámaras `cams`) o dan sombra en ella."""
    a = np.asarray(L["sol"], float) / np.linalg.norm(L["sol"])
    x, y = (g.ravel() for g in np.meshgrid(np.arange(-hasta, hasta, 4.0), np.arange(-hasta, hasta, 4.0)))
    P_ = np.column_stack([x, y, np.zeros(len(x))])
    ve = np.zeros(len(P_), bool)
    for c in cams or camaras(L)[::60]:
        q, z = proyectar(c, 1920, 1080)(P_)
        ve |= (z > 2) & (np.abs(q - [960, 540]) < [960 + 200, 540 + 200]).all(1)
    P_ = P_[ve, :2]
    # Lo que se ve, y lo que hay hacia el sol hasta donde llega la sombra de una brizna de 8 d.
    P_ = np.concatenate([P_ + a * k for k in np.linspace(0, 8 / math.tan(math.radians(SOL)), 6)])
    return np.unique(np.floor(P_ / CELDA).astype(int), axis=0).tolist()


def aligerar(L: dict) -> None:
    """Quita de la escena lo que no cambia esta toma: el césped de fuera, y el detalle de las cuerdas que solo dan sombra."""
    for c in L["cuerdas"] + [o for o in L["objetos"] if o["nombre"] == "amarres"]:
        if c["nombre"] != "viento-3":
            c["malla"] = ligera(c["malla"])
    L["celdas"] = celdas(L)


# --------------------------------------------------------------------------
# Los cuadros, con Blender
# --------------------------------------------------------------------------
ABAJO = 0.45         # la parte del cuadro que se dibuja con `--abajo`: ahí está el pasto más cercano, y pide menos de la tarjeta


def carpeta(version: str, formato: str = "1080", muestras: int | None = None, sufijo: str = "", abajo: bool = False,
            fuerza: float | None = None) -> Path:
    return SALIDA / "cuadros" / (f"{version}-{formato}{f'-{muestras}' if muestras else ''}{'-abajo' if abajo else ''}"
                                 f"{f'-f{fuerza:g}' if fuerza else ''}{sufijo}")


def toma(version: str, formato: str = "1080", cuadros=range(CUADROS), muestras: int | None = None, sufijo: str = "",
         libres: float | None = None, entera: bool = False, abajo: bool = False, fuerza: float | None = None, aviso=print) -> Path:
    """Los cuadros de una versión, con los ajustes del 4K de los 33 (24 muestras y el enfoque sin temblor). `libres`: los GB
    libres que hacen falta para arrancar (ARRANCA). `entera`: con la foto de 16K cargada entera, como hoy, para comparar.
    `abajo`: solo esa parte del cuadro (ABAJO). `fuerza`: otra que la de la versión."""
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    if version not in (*VERSIONES, *PAREJAS):
        raise SystemExit(f"no hay una versión «{version}»: {', '.join((*VERSIONES, *PAREJAS))}")
    destino = carpeta(version, formato, muestras, sufijo, abajo, fuerza)
    destino.mkdir(parents=True, exist_ok=True)
    L = lugar()
    cams = camaras(L)
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    W, H = FORMATOS[formato]
    L["cuadros"] = {"toldo": None, "trabajos": [
        {"k": k, "t": DESDE + k / FPS, "cuerdas": [], "camara": cams[k], "salida": str(destino / f"{k:04d}.png")}
        for k in cuadros]}
    aligerar(L)
    L["franja"] = {**franja(L), "entera": entera}
    L["mece"] = lote_mece(L, version)
    L["por_partes"] = True
    if abajo:
        L["recorte"] = ABAJO
    if L["mece"]:
        L["mece"]["fuerza"] = fuerza or L["mece"]["fuerza"]
        m, ts = M.de_lote(L["mece"]), [j["t"] for j in L["cuadros"]["trabajos"]]
        L["mece"]["mapas"] = str(destino / "mapas.npz")
        np.savez(L["mece"]["mapas"], t=np.array(ts), mapas=np.stack([m.mapa(t) for t in ts]), focos=np.array([[*m.foco, 0.0]] * len(ts)))
        for i, j in enumerate(L["cuadros"]["trabajos"]):
            j["mece"] = i
    return correr(destino, {"motor": motor, "ajustes": {**AJUSTES_MOTOR[motor], "muestras": muestras or 24, "sin_temblor": True},
                            "ancho": W, "alto": H, "salida": str(destino), "lugares": [L]}, libres, aviso)


def correr(destino: Path, lote: dict, libres: float | None = None, aviso=print) -> Path:
    """Dibuja los cuadros que faltan de un lote con render/blender/mece.py, si hay memoria, y mide lo que gastan."""
    from .blender import BlenderError, ejecutable
    from .previa_rapida import cerrar_con_este
    from .video import memoria_libre
    ruta = destino / "lote.json"
    faltan = pendientes(ruta, lote)
    lote["lugares"][0]["cuadros"]["trabajos"] = faltan
    if not faltan:
        aviso(f"{destino.name}: ya están todos los cuadros")
        return destino
    ruta.write_text(json.dumps(lote), encoding="utf-8")
    libre = memoria_libre() / 1024
    hacen = libres or ARRANCA
    if abierto(CEDE_A):
        print(f"está abierto {CEDE_A}: no arranca", flush=True)
        raise SystemExit(75)
    if libre < hacen:
        print(f"quedan {libre:.1f} GB libres y hacen falta {hacen}: no arranca", flush=True)
        raise SystemExit(75)
    t0 = time.time()
    with open(destino / "blender.log", "a", encoding="utf-8") as log:
        r = subprocess.Popen([ejecutable(), "--background", "--factory-startup", "--gpu-backend", "vulkan", "--python-exit-code", "1",
                              "--python", str(GUION), "--", "--lote", str(ruta)], stdout=log, stderr=subprocess.STDOUT)
        cerrar_con_este(r)                          # con Ctrl+C, o si cierran la terminal, no queda un Blender abierto
        medidas = vigilar(r)
    medidas |= {"segundos": round(time.time() - t0, 1), **tiempos(destino)}
    m = destino / "medidas.json"                    # una por corrida: si se cortó, la siguiente sigue donde iba
    m.write_text(json.dumps([*(json.loads(m.read_text(encoding="utf-8")) if m.exists() else []), medidas], indent=1), encoding="utf-8")
    aviso(f"{destino.name}: {medidas}")
    if medidas["cortada"]:
        # El cuadro que se estaba escribiendo pudo quedar a medias.
        hechos = sorted((Path(j["salida"]) for j in faltan if Path(j["salida"]).exists()), key=lambda p: p.stat().st_mtime)
        for p in hechos[-1:]:
            p.unlink()
        print(f"cortada: {medidas['cortada']}", flush=True)
        raise SystemExit(75)
    if r.returncode:
        raise BlenderError(f"Blender falló ({r.returncode}); ver {destino / 'blender.log'}")
    return destino


# --------------------------------------------------------------------------
# La toma con la cámara en movimiento
# --------------------------------------------------------------------------
ESCENA = ("viento-a-la-estaca", "tensor-ajustable", Path("D:/nudos/escenas-33/tensor-sigue-dev.pkl"))
EMPIEZA, LARGO = 480, 420       # cuadros: el plano «lejos» arranca a los 8 s de viento, después de la ráfaga y del tensor de cerca


def camaras_del_plano(l) -> list[dict]:
    """Las del plano «lejos», como las hace el video (planos.metas): del tensor a la anilla y a la tienda, sin pararse."""
    from . import planos as PL
    plano = next(p for p in PL.PLANOS[ESCENA[0]] if p.clave == "lejos")
    T_ = PL.tomas(l, None, 16 / 9)
    fin = LARGO / FPS
    e = PL.EnTiempo("lejos", 0.0, fin, [(a * fin, n) for a, n in plano.camara])
    cams = K.ruta(PL.metas(e, {n: T_[n] for _, n in e.camara}, np.arange(LARGO) / FPS, FPS, 16 / 9), FPS).camaras()
    return [{"pos": [float(x) for x in c["pos"]], "mira": [float(x) for x in c["target"]], "fov": float(c["fov"])} for c in cams]


def camara(version: str, formato: str = "1080", cuadros=range(LARGO), muestras: int | None = None, sufijo: str = "",
           libres: float | None = None, abajo: bool = False, fuerza: float | None = None, aviso=print) -> Path:
    """Los cuadros de la segunda toma: la escena guardada del tensor en su tienda, con el pasto quieto o como entra en las
    escenas («mece»), y con la carga por partes. Lo demás, como `toma`."""
    import pickle

    from . import lugares as LU, mece33 as M3
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    from .escenas33 import dibujo as DI
    if version not in ("quieto", "mece"):
        raise SystemExit("la toma «camara» va «quieto» o «mece»")
    escena, slug, guardada = ESCENA
    M3.FUERZA = fuerza or M3.FUERZA
    destino = carpeta(f"camara-{version}", formato, muestras, sufijo, abajo, fuerza)
    destino.mkdir(parents=True, exist_ok=True)
    with open(guardada, "rb") as f:
        e = pickle.load(f)
    l = DI.lugar_sin_su_nudo(escena, slug)
    cams = camaras_del_plano(l)
    k0 = e.fases["viento"][0] + EMPIEZA
    W, H = FORMATOS[formato]
    mallas = SALIDA / "camara-mallas"                 # las mismas para todas las corridas
    (mallas / "cuadros").mkdir(parents=True, exist_ok=True)
    L = LU.preparar(l, mallas, aviso)
    L["aspecto"] = {**L["aspecto"], "relleno": 1.6, "pasto_brillo": 0.0}
    L["tomas"], hechas = [], {}
    # El movimiento y lo que el pasto no toca salen de la toma entera: así un cuadro es el mismo en cualquier corrida.
    L["cuadros"] = {"toldo": None, "trabajos": [{"k": k0 + i, "camara": c, "salida": str(destino / f"{i:04d}.png")} for i, c in enumerate(cams)]}
    if version == "mece" and not M3.poner(L, e, escena, destino, W / H, aviso):
        raise SystemExit("en esta toma el pasto no se mece")
    L["cuadros"]["trabajos"] = [L["cuadros"]["trabajos"][i] for i in cuadros]
    for j in L["cuadros"]["trabajos"]:
        j["cuerdas"] = DI.cuadros_de(e, j["k"], mallas / "cuadros", DI.ESTILO.get(escena, "real"), hechas)
    L["celdas"] = celdas(L, cams[::30] + cams[-1:], 4000.0)
    L["franja"], L["por_partes"] = franja(L, "franja-entera", E.FRANJA), True
    if abajo:
        L["recorte"] = ABAJO
    z = destino / "zonas.json"                        # para la medida, con los cuadros de las corridas de antes
    nudo = (json.loads(z.read_text(encoding="utf-8"))["nudo"] if z.exists() else {}) | {
        str(int(Path(j["salida"]).stem)): [c["malla"] for c in j["cuerdas"]] for j in L["cuadros"]["trabajos"]}
    z.write_text(json.dumps({"objetos": L["objetos"], "cuerdas": L["cuerdas"], "camaras": cams, "nudo": nudo}), encoding="utf-8")
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    return correr(destino, {"motor": motor, "ajustes": {**AJUSTES_MOTOR[motor], "muestras": muestras or 24, "sin_temblor": True},
                            "ancho": W, "alto": H, "salida": str(destino), "lugares": [L]}, libres, aviso)


def pendientes(ruta: Path, lote: dict) -> list:
    """Los cuadros que faltan de un lote: los ya dibujados con ese mismo lote no se repiten."""
    def sin_cuadros(x):
        return [x[k] for k in ("motor", "ajustes", "ancho", "alto")] + [
            {k: ({**v, "mapas": None} if k == "mece" and v else v) for k, v in L.items()
             if k not in ("cuadros", "por_partes")}               # subirla por partes no cambia la imagen
            for L in x["lugares"]]
    trabajos = lote["lugares"][0]["cuadros"]["trabajos"]
    if not ruta.exists() or sin_cuadros(json.loads(ruta.read_text(encoding="utf-8"))) != sin_cuadros(json.loads(json.dumps(lote))):
        for viejo in ("blender.log", "medidas.json"):
            (ruta.parent / viejo).unlink(missing_ok=True)
        return trabajos
    return [j for j in trabajos if not Path(j["salida"]).exists()]


CEDE_A = "llama-server.exe"  # el PDF2MD de Gabriel: usa la tarjeta casi entera, y si se abre, la corrida se cierra sola
ARRANCA = 9.0               # GB libres en el equipo para abrir Blender
CORTA = 4.0                 # GB libres en el equipo: con menos, la corrida se corta sola


def abierto(programa: str) -> bool:
    r = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {programa}", "/NH"], capture_output=True, text=True, errors="replace")
    return programa.lower() in r.stdout.lower()


def vigilar(proceso, corta: float = CORTA, cada: float = 0.5, cede_a: str = CEDE_A) -> dict:
    """Espera a un proceso midiendo la memoria, y lo cierra (solo a él) si al equipo le quedan menos de `corta` GB o si se abre
    el programa `cede_a`. «cortada» dice por qué, o nada. Da, en GB,
    lo libre al empezar y lo menos que hubo, y el pico del proceso: lo que ocupó en la RAM y lo que comprometió; y el de la
    tarjeta, que cuenta también lo de los demás programas."""
    import ctypes
    from ctypes import wintypes

    from .video import memoria_libre

    class Contadores(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("fallos", wintypes.DWORD),
                    *((n, ctypes.c_size_t) for n in ("pico_ram", "ram", "a", "b", "c", "d", "comprometida", "pico_comprometida"))]
    leer = ctypes.windll.psapi.GetProcessMemoryInfo
    leer.argtypes = [wintypes.HANDLE, ctypes.POINTER(Contadores), wintypes.DWORD]
    G = 1024.0 ** 3
    c = Contadores()
    c.cb = ctypes.sizeof(c)
    libre = memoria_libre() / 1024
    out = {"libre_al_empezar": libre, "libre_minima": libre, "ram_pico": 0.0, "comprometida_pico": 0.0, "tarjeta_antes": _tarjeta(),
           "tarjeta_pico": 0.0, "cortada": ""}
    while proceso.poll() is None:
        libre = memoria_libre() / 1024
        out["libre_minima"] = min(out["libre_minima"], libre)
        if leer(int(proceso._handle), ctypes.byref(c), c.cb):
            out["ram_pico"] = max(out["ram_pico"], c.pico_ram / G)
            out["comprometida_pico"] = max(out["comprometida_pico"], c.pico_comprometida / G)
        out["tarjeta_pico"] = max(out["tarjeta_pico"], _tarjeta())
        por = f"quedaban {libre:.1f} GB libres" if libre < corta else f"se abrió {cede_a}" if cede_a and abierto(cede_a) else ""
        if por:
            out["cortada"] = por
            proceso.kill()
            proceso.wait()
            break
        time.sleep(cada)
    return {k: round(v, 2) if isinstance(v, float) else v for k, v in out.items()}


def _tarjeta() -> float:
    """La memoria de la tarjeta en uso, en GB."""
    r = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True)
    return float(r.stdout.split()[0]) / 1024 if r.returncode == 0 and r.stdout.strip() else 0.0


def tiempos(destino: Path) -> dict:
    """Los segundos por cuadro, del registro de Blender: la mediana, sin los tres primeros."""
    import re
    s = [float(x) for x in re.findall(r"^listo: .* en ([\d.]+) s$", (destino / "blender.log").read_text(encoding="utf-8", errors="replace"), re.M)]
    return {"cuadros": len(s), "s_por_cuadro": round(float(np.median(s[3:])), 3) if len(s) > 3 else None}


# --------------------------------------------------------------------------
# El parpadeo
# --------------------------------------------------------------------------
# El método de D:/nudos/librerias/suelo/medida.py («El parpadeo del pasto», tasks/t/velocidad.md): cada cuadro contra el medio
# del anterior y el siguiente, llevados a él por el movimiento de la cámara sobre la tierra; lo que queda, por cuadritos de
# 24 px, y de todos, la mediana. En 255 niveles. El límite, 1,7, es a un cuarto del 4K (960 × 540).
CUADRITO, LEJOS_TIERRA, LIMITE = 24, 900.0, 1.7
VENTANAS = (20, 76, 132, 200, 262)       # dónde empieza cada tramo de 9 cuadros: con calma, subiendo y en plena ráfaga
VENTANAS_CAMARA = (12, 72, 132, 192, 252, 312, 372)   # en la segunda toma: uno por segundo
SEGUIDOS = 9


def _tierra(c: dict, W: int, H: int) -> np.ndarray:
    """La matriz que lleva (x, y, 1) de la tierra a su píxel."""
    pr = proyectar(c, W, H)
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0, 0, 1.0])
    der /= np.linalg.norm(der)
    arr = np.cross(der, f)
    k = (H / 2) / math.tan(math.radians(c["fov"]) / 2)
    A = np.array([[k, 0, W / 2], [0, -k, H / 2], [0, 0, 1.0]])
    R = np.stack([der, arr, f])
    G = (A @ np.hstack([R, (-R @ pos)[:, None]]))[:, [0, 1, 3]]
    q = G @ [mira[0], mira[1], 1.0]
    assert np.allclose(q[:2] / q[2], pr([mira[0], mira[1], 0.0])[0])
    return G


def _luz(ruta: Path, reduce: int, alto: int | None = None) -> np.ndarray:
    """La luz de un cuadro. Si solo trae la parte de abajo (`toma --abajo`), va en su lugar de uno de `alto` px, y lo demás en 0."""
    from PIL import Image
    with Image.open(ruta) as im:
        im = im.convert("RGB")
        x = np.asarray(im.reduce(reduce) if reduce > 1 else im, np.float32)
    x = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    return np.vstack([np.zeros((alto - len(x), x.shape[1]), np.float32), x]) if alto and len(x) < alto else x


def _zonas(L: dict, c: dict, W: int, H: int) -> tuple[dict, np.ndarray]:
    """Los píxeles de cada zona de la imagen: el pasto que se mece, el de más atrás y lo que no se mueve nunca (la cuerda y la
    estaca)."""
    from PIL import Image, ImageDraw
    G = np.linalg.inv(_tierra(c, W, H))
    v, u = np.mgrid[0:H, 0:W] + 0.5
    g = G @ np.stack([u.ravel(), v.ravel(), np.ones(u.size)])
    X = (g[:2] / g[2]).reshape(2, H, W)
    pos = np.asarray(c["pos"], float)
    d = np.sqrt((X[0] - pos[0]) ** 2 + (X[1] - pos[1]) ** 2 + pos[2] ** 2)
    delante = ((X[0] - pos[0]) * (c["mira"][0] - pos[0]) + (X[1] - pos[1]) * (c["mira"][1] - pos[1])) > 0
    e = estaca(L)
    foco = np.hypot(X[0] - e["pie"][0], X[1] - e["pie"][1])
    pr = proyectar(c, W, H)
    im, gr = Image.new("L", (W, H)), Image.new("L", (W, H))
    q, z = pr(estorbos(L)[0][0][::4])
    r = H / 2 / math.tan(math.radians(c["fov"]) / 2) / z
    for x, cuanto, dib in ((0.3, 1, ImageDraw.Draw(im)), (1.3, 1, ImageDraw.Draw(gr))):
        for (a, b), k in zip(q, r):
            dib.ellipse([a - x * k, b - x * k, a + x * k, b + x * k], fill=255)
        p, zp = pr(np.array([e["pie"], e["b"]]) + [[0, 0, 4.0], [0, 0, 0]])
        dib.line([tuple(y) for y in p], fill=255, width=max(1, int(2 * (e["r"] + x - 1.0) * float(H / 2 / math.tan(math.radians(c["fov"]) / 2) / zp.mean()))))
    quieto, cerca = np.asarray(im) > 0, np.asarray(gr) > 0
    tierra = delante & (d < LEJOS_TIERRA) & ~cerca
    return {"mece": tierra & (foco < 110.0), "atras": tierra & (foco > 300.0), "quieto": quieto}, tierra


def _tapado(z: dict, k: int, W: int, H: int) -> np.ndarray:
    """Los píxeles que tapa lo que no es pasto en el cuadro k de la segunda toma: la tienda, las cuerdas, las estacas y los
    troncos, con un borde."""
    from PIL import Image, ImageDraw
    c = z["camaras"][k]
    pr, im = proyectar(c, W, H), Image.new("L", (W, H))
    d, f = ImageDraw.Draw(im), H / 2 / math.tan(math.radians(c["fov"]) / 2)

    def linea(P, r):
        q, zp = pr(np.asarray(P, float))
        for i in np.flatnonzero((zp[1:] > 1.0) & (zp[:-1] > 1.0)):
            d.line([tuple(q[i]), tuple(q[i + 1])], fill=255, width=max(3, int(2 * (r + 1.0) * f / zp[i]) + 2))
    for m in [x["malla"] for x in z["cuerdas"]] + z["nudo"][str(k)]:
        linea(eje_de(m)[::4], 0.55)
    for o in z["objetos"]:
        if "a" in o and "b" in o:
            linea(np.linspace(o["a"], o["b"], 20), o["r"])
        elif o["tipo"] in ("arbol", "poste"):
            linea(np.linspace([*o["en"], 0.0], [*o["en"], 700.0], 60), o["r"] * 1.35)
        elif o["tipo"] == "tienda":
            with np.load(o["malla"]) as m:
                q, zp = pr(m["vertices"].astype(float))
                for F in m["caras"]:
                    if (zp[F] > 1.0).all():
                        d.polygon([tuple(x) for x in q[F]], fill=255, outline=255)
    return np.asarray(im) > 0


def _zonas_de_la_camara(z: dict, k: int, W: int, H: int) -> dict:
    """Las de la segunda toma: el pasto por lo lejos que queda de la cámara, como en `mece33` («mece», entero; «medio», donde se
    apaga; «atras», quieto)."""
    from . import mece33 as M3
    c = z["camaras"][k]
    g = np.linalg.inv(_tierra(c, W, H)) @ np.stack([x.ravel() for x in (*np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5),
                                                                       np.ones((H, W)))])
    X = (g[:2] / g[2]).reshape(2, H, W)
    pos, mira = np.asarray(c["pos"], float), np.asarray(c["mira"], float)
    d = np.sqrt((X[0] - pos[0]) ** 2 + (X[1] - pos[1]) ** 2 + pos[2] ** 2)
    delante = ((X[0] - pos[0]) * (mira[0] - pos[0]) + (X[1] - pos[1]) * (mira[1] - pos[1])) > 0
    va = delante & (d < LEJOS_TIERRA) & ~_tapado(z, k, W, H)
    return {"mece": va & (d < M3.CERCA), "medio": va & (d >= M3.CERCA) & (d < M3.LEJOS), "atras": va & (d >= M3.LEJOS)}


def _resto(Is: list, Gs: list, t: int) -> np.ndarray:
    """Lo que el cuadro t no comparte con el medio de sus vecinos, quitado el movimiento de la cámara sobre la tierra."""
    from scipy import ndimage as ndi
    H, W = Is[t].shape
    v, u = np.mgrid[0:H, 0:W] + 0.5
    p = np.stack([u.ravel(), v.ravel(), np.ones(u.size)])
    lados = []
    for o in (t - 1, t + 1):
        q = Gs[o] @ np.linalg.inv(Gs[t]) @ p
        lados.append(ndi.map_coordinates(Is[o], [(q[1] / q[2]).reshape(H, W) - 0.5, (q[0] / q[2]).reshape(H, W) - 0.5], order=3, mode="nearest"))
    return (Is[t] - 0.5 * (lados[0] + lados[1])) * math.sqrt(2 / 3)


def _nivel(r: np.ndarray, zona: np.ndarray) -> float | None:
    """La mediana, entre los cuadritos de la zona, de la raíz de la media de r²."""
    H, W = r.shape
    h, w = H // CUADRITO, W // CUADRITO
    f = lambda x: x[:h * CUADRITO, :w * CUADRITO].reshape(h, CUADRITO, w, CUADRITO).swapaxes(1, 2).reshape(h, w, -1)   # noqa: E731
    m = f(zona)
    ok = m.mean(-1) > 0.5
    if not ok.any():
        return None
    return float(np.median(np.sqrt((f(r) ** 2 * m).sum(-1)[ok] / m.sum(-1)[ok])))


def _medir_tramo(args) -> dict:
    destino, referencia, k0, reduce, formato, abajo = args
    z = Path(destino) / "zonas.json"
    z = json.loads(z.read_text(encoding="utf-8")) if z.exists() else None          # la segunda toma
    L = None if z else lugar()
    cams = z["camaras"] if z else camaras(L)
    W, H = (x // reduce for x in FORMATOS[formato])
    ks = range(k0, k0 + SEGUIDOS)
    Gs = [_tierra(cams[k], W, H) for k in ks]
    Is = [_luz(Path(destino) / f"{k:04d}.png", reduce, H) for k in ks]
    Rs = [_luz(Path(referencia) / f"{k:04d}.png", reduce, H) for k in ks] if referencia else None
    out: dict = {"k0": k0, "reduce": reduce}
    for t in range(1, SEGUIDOS - 1):
        zonas = _zonas_de_la_camara(z, ks[t], W, H) if z else _zonas(L, cams[ks[t]], W, H)[0]
        if abajo:                                    # sin el borde: el cuadro vecino, corrido, trae de más arriba
            for m in zonas.values():
                m[:H - int(H * ABAJO) + CUADRITO] = False
        partes = {"todo": _resto(Is, Gs, t)}
        if Rs:
            # Con muchas muestras casi no hay ruido: lo que queda es el movimiento. Lo demás es parpadeo.
            partes["movimiento"] = _resto(Rs, Gs, t)
            partes["parpadeo"] = partes["todo"] - partes["movimiento"]
        for que, r in partes.items():
            for zona, m in zonas.items():
                n = _nivel(r, m)
                if n is not None:
                    out.setdefault(f"{zona}/{que}", []).append(n)
    return out


def parpadeo(destino: Path, referencia: Path | None = None, formato: str = "1080", abajo: bool = False, procesos: int = 4) -> dict:
    """Cuánto parpadea una corrida, por zona, a un cuarto y a la mitad del 4K. Con `referencia` (la misma, con muchas más
    muestras), separa lo que se mueve de lo que parpadea. `abajo`: mira solo esa parte del cuadro (ABAJO); las corridas que
    solo dibujaron esa parte la llevan siempre."""
    abajo = abajo or "-abajo" in Path(destino).name
    from concurrent.futures import ProcessPoolExecutor
    ancho = FORMATOS[formato][0]
    hay = lambda c, k0: all((Path(c) / f"{k:04d}.png").exists() for k in range(k0, k0 + SEGUIDOS))   # noqa: E731
    ventanas = [k for k in (VENTANAS_CAMARA if (Path(destino) / "zonas.json").exists() else VENTANAS)
                if hay(destino, k) and (referencia is None or hay(referencia, k))]
    trabajos = [(str(destino), referencia and str(referencia), k, r, formato, abajo) for r in (ancho // 960, ancho // 1920) for k in ventanas]
    out: dict = {}
    with ProcessPoolExecutor(procesos) as pool:
        for d in pool.map(_medir_tramo, trabajos):
            escala = "cuarto" if ancho // d["reduce"] == 960 else "mitad"
            for k, v in d.items():
                if "/" in k:
                    out.setdefault(escala, {}).setdefault(k, []).append(round(float(np.median(v)), 3))
    return {"ventanas": ventanas, **{e: {k: {"tramos": v, "peor": max(v)} for k, v in d.items()} for e, d in out.items()}}


# --------------------------------------------------------------------------
# El video
# --------------------------------------------------------------------------
def video(version: str, formato: str = "1080") -> Path:
    """Lado a lado: el pasto quieto y el de `version`, la misma toma. Cada lado es el medio de la imagen, a tamaño real."""
    W, H = FORMATOS[formato]
    fuente = "C\\:/Windows/Fonts/segoeui.ttf"
    ruta = SALIDA / f"lado-a-lado-{version}.mp4"
    lados = []
    for i, v in enumerate(("quieto", version)):
        nombre = NOMBRES[v].replace(":", "\\:")          # para ffmpeg, los dos puntos separan opciones
        lados.append(f"[{i}:v]crop={W // 2}:{H}:{W // 4}:0,drawbox=0:0:iw:54:black@0.55:fill,"
                     f"drawtext=fontfile='{fuente}':text='{nombre}':x=20:y=9:fontsize=30:fontcolor=white[v{i}]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *(x for v in ("quieto", version) for x in
                    ("-framerate", str(FPS), "-i", str(carpeta(v, formato) / "%04d.png"))), "-filter_complex",
                    ";".join(lados) + ";[v0][v1]hstack", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(ruta)], check=True)
    return ruta


# --------------------------------------------------------------------------
# Lo que falta del 4K, para correrlo a mano (Gabriel, 23 dic: «yo quiero ejecutar los 4K con un comando»)
# --------------------------------------------------------------------------
# Las referencias de 256 muestras de las dos tomas mecidas: qué es, la orden, la corrida que mide, sus ventanas y los GB libres
# para arrancar. Van por orden de lo que deciden: en la primera caen las tres ventanas de la cámara con pasto que se mece.
DECIDEN = (("la cámara en movimiento, primera parte", ("camara", "mece"), "camara-mece-4k", (12, 132, 192), 12.8),
           ("la cámara en movimiento, segunda parte", ("camara", "mece"), "camara-mece-4k", (252, 312), 12.8),
           ("la estaca, primera parte", ("toma", "un-poco-mas-parejo-2"), "un-poco-mas-parejo-2-4k", (20, 76, 132), 10.0),
           ("la estaca, segunda parte", ("toma", "un-poco-mas-parejo-2"), "un-poco-mas-parejo-2-4k", (200, 262), 10.0))
TARJETA = 11000                 # MB libres en la tarjeta para arrancar
SCOUT = Path("A:/Scouts/06 Identidad/Diseños Propios/Videos Scout/.venv/Scripts/python.exe")     # el del candado


_DICHO = {"que": "", "cuando": 0.0}


def _di(texto: str, sigue: bool = False) -> None:
    """Una línea en la pantalla, con la hora. Con `sigue` es algo que se repite: solo sale si cambia algo más que los números, o
    una vez por minuto."""
    que = "".join(x for x in texto if not x.isdigit())
    if sigue and que == _DICHO["que"] and time.time() - _DICHO["cuando"] < 60.0:
        return
    _DICHO.update(que=que, cuando=time.time())
    print(f"{time.strftime('%H:%M')}  {texto}", flush=True)


def _estorba(gb: float, tarjeta: int) -> str:
    """Lo que falta para poder arrancar, dicho para la pantalla; nada si se puede."""
    from .armado import _memoria_libre
    from .blender import ejecutable
    from .video import memoria_libre
    libre, t = memoria_libre() / 1024, _memoria_libre()
    return "; ".join(x for x in (
        f"memoria: hay {libre:.1f} GB libres y hacen falta {gb:g}" if libre < gb else "",
        f"tarjeta: hay {t / 1024:.1f} GB libres y hacen falta {tarjeta / 1024:.1f}" if t < tarjeta else "",
        "hay otro Blender dibujando" if abierto(Path(ejecutable()).name) else "",
        "está abierto el PDF2MD" if abierto(CEDE_A) else "") if x).replace(".", ",")


def _esperar(titulo: str, gb: float, tarjeta: int, calma: float, cada: float = 5.0) -> None:
    """Espera a que se pueda arrancar durante `calma` segundos seguidos, y dice qué espera."""
    desde = None
    while True:
        falta = _estorba(gb, tarjeta)
        desde = None if falta else desde or time.time()
        queda = calma if falta else calma - (time.time() - desde)
        if not falta and queda <= 0:
            return
        _di(f"{titulo}. Espero. {falta[0].upper()}{falta[1:]}" if falta else f"{titulo}. Todo libre: arranca en {math.ceil(queda)} s si sigue así", True)
        time.sleep(min(cada, max(queda, 0.1)))


def _hijo(orden: list[str], registro: Path, mira=lambda: None) -> tuple[int, str]:
    """Corre una orden con su salida en `registro`. Da el código y la última línea que escribió."""
    with open(registro, "ab") as f:
        a = f.tell()
        p = subprocess.Popen(orden, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        while p.poll() is None:
            mira()
            time.sleep(1.0)
    with open(registro, "rb") as f:
        f.seek(a)
        lineas = [x for x in f.read().decode("utf-8", "replace").splitlines() if x.strip()]
    return p.returncode, lineas[-1].strip() if lineas else ""


def deciden(calma: float = 180.0, memoria: float | None = None, tarjeta: int = TARJETA) -> int:
    """Las corridas de DECIDEN, de a una y dentro del candado; después de cada una, su medida contra LIMITE. Lo dibujado no se
    repite: si se corta, la misma orden sigue donde quedó."""
    from types import SimpleNamespace

    from .previa_rapida import cerrar_con_este
    cerrar_con_este(SimpleNamespace(_handle=-1, poll=lambda: None))     # este y todo lo que abra: si se cierra, se cierran
    registro, yo = SALIDA / "deciden-4k.log", [sys.executable, "-m", "nudos.prueba_pasto"]
    fallas = 0
    for i, (que, orden, corrida, ventanas, gb) in enumerate(DECIDEN, 1):
        titulo, gb = f"Corrida {i} de {len(DECIDEN)}: {que}", memoria or gb
        referencia = f"{corrida}-256"
        cuadros = [SALIDA / "cuadros" / referencia / f"{k:04d}.png" for a in ventanas for k in range(a, a + SEGUIDOS)]
        tramos = ",".join(f"{a}:{a + SEGUIDOS}" for a in ventanas)
        hechos = lambda: sum(p.exists() for p in cuadros)               # noqa: E731
        if hechos() == len(cuadros):
            _di(f"{titulo}. Ya estaba dibujada.")
        while hechos() < len(cuadros):
            _esperar(titulo, gb, tarjeta, calma)
            t0, n0 = time.time(), hechos()
            _di(f"{titulo}. Empieza: faltan {len(cuadros) - n0} de {len(cuadros)} cuadros. Con Ctrl+C se corta y no se pierde lo hecho.")

            def mira():
                n = hechos()
                _di(f"{titulo}. " + (f"Van {n} de {len(cuadros)} cuadros" if n > n0 else "Preparando la escena, unos 2 minutos"), True)
            c, dijo = _hijo([str(SCOUT), "-m", "videoscout", "con", "gpu", "--sin-esperar", "--", *yo, *orden, "--formato", "4k", "--muestras", "256",
                             "--cuadros", tramos, "--libres", str(gb)], registro, mira)
            if c == 75:                              # el candado ocupado, o se cortó por la memoria o por el PDF2MD
                por = "la tarjeta la tiene otra sesión" if "ocupada" in dijo else dijo.rstrip(".")
                _di(f"{titulo}. Me detuve: {por}. Van {hechos()} de {len(cuadros)}; sigo cuando se pueda.")
                time.sleep(min(60.0, calma))
            elif c or hechos() < len(cuadros):
                fallas += 1
                _di(f"{titulo}. Falló ({c}): {dijo}. El registro: {registro}")
                if fallas > 1:
                    _di("Falló dos veces: lo dejo aquí. Lo dibujado queda guardado.")
                    return 1
            else:
                _di(f"{titulo}. Lista en {(time.time() - t0) / 60:.0f} min.")
        medida = SALIDA / f"parpadeo-{corrida}.json"
        if not medida.exists() or medida.stat().st_mtime < max(p.stat().st_mtime for p in cuadros):
            _di(f"{titulo}. Midiendo el parpadeo, menos de un minuto")
            c, dijo = _hijo([*yo, "parpadeo", corrida, "--referencia", referencia, "--formato", "4k"], registro)
            if c:
                _di(f"No pude medir ({c}): {dijo}. El registro: {registro}")
                return 1
        r = json.loads(medida.read_text(encoding="utf-8"))["cuarto"]["mece/parpadeo"]
        _di(f"{que.split(',')[0].capitalize()}: el pasto que se mece parpadea {r['peor']:.2f} como mucho. ".replace(".", ",", 1)
            + (f"Cumple: el límite es {LIMITE}." if r["peor"] <= LIMITE else f"PASA del límite, que es {LIMITE}.").replace("1.7", "1,7"))
    _di("Terminó todo. Dile a la gestora que ya están los números.")
    return 0


def main():
    ap = argparse.ArgumentParser(prog="python -m nudos.prueba_pasto")
    o = ap.add_subparsers(dest="orden", required=True)
    o.add_parser("dibujo")
    o.add_parser("tapa")
    for cual, n in (("toma", CUADROS), ("camara", LARGO)):
        p = o.add_parser(cual)
        p.add_argument("version")
        p.add_argument("--formato", default="1080", choices=FORMATOS)
        p.add_argument("--cuadros", default=f"0:{n}", help="de cuál a cuál, sin el último; varios tramos, con comas: 20:29,76:85")
        p.add_argument("--muestras", type=int)
        p.add_argument("--sufijo", default="")
        p.add_argument("--libres", type=float, help=f"los GB libres para arrancar (por omisión, {ARRANCA})")
        p.add_argument("--abajo", action="store_true", help="dibuja solo la parte de abajo del cuadro, para medir")
        p.add_argument("--fuerza", type=float, help="otra fuerza que la de la versión, en radianes")
        if cual == "toma":
            p.add_argument("--foto-entera", action="store_true", help="carga la foto de 16K entera, como hoy")
    p = o.add_parser("parpadeo")
    p.add_argument("corrida", help="la carpeta de los cuadros, en SALIDA/cuadros")
    p.add_argument("--referencia", help="la misma corrida, con muchas más muestras")
    p.add_argument("--formato", default="1080", choices=FORMATOS)
    p.add_argument("--abajo", action="store_true", help="mide solo la parte de abajo de un cuadro entero, para compararlas")
    p = o.add_parser("video")
    p.add_argument("version")
    p = o.add_parser("deciden")
    p.add_argument("--calma", type=float, default=180.0, help="los segundos seguidos con todo libre antes de arrancar")
    p.add_argument("--memoria", type=float, help="los GB libres para arrancar, para ensayarla")
    p.add_argument("--tarjeta", type=int, default=TARJETA, help="los MB libres de la tarjeta para arrancar, para ensayarla")
    a = ap.parse_args()
    if a.orden == "deciden":
        try:
            raise SystemExit(deciden(a.calma, a.memoria, a.tarjeta))
        except KeyboardInterrupt:
            print("\nCortado. Lo dibujado queda guardado: con el mismo comando sigue donde quedó.", flush=True)
            raise SystemExit(130) from None
    import nudos
    print(f"nudos: {nudos.__file__}", flush=True)
    SALIDA.mkdir(parents=True, exist_ok=True)
    if a.orden == "dibujo":
        print(dibujo())
    elif a.orden == "tapa":
        tapa()
    elif a.orden in ("toma", "camara"):
        ks = [k for x in a.cuadros.split(",") for k in range(*map(int, x.split(":")))]
        d = (toma(a.version, a.formato, ks, a.muestras, a.sufijo, a.libres, a.foto_entera, a.abajo, a.fuerza) if a.orden == "toma"
             else camara(a.version, a.formato, ks, a.muestras, a.sufijo, a.libres, a.abajo, a.fuerza))
        print(tiempos(d))
    elif a.orden == "parpadeo":
        c = SALIDA / "cuadros"
        r = parpadeo(c / a.corrida, c / a.referencia if a.referencia else None, a.formato, a.abajo)
        (SALIDA / f"parpadeo-{a.corrida}{'-medido-abajo' if a.abajo else ''}.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print("ventanas:", r.pop("ventanas"))
        for escala, d in r.items():
            for k, v in d.items():
                print(f"{a.corrida} {escala} {k}: {v['tramos']} peor {v['peor']}")
    elif a.orden == "video":
        print(video(a.version))


if __name__ == "__main__":
    main()
