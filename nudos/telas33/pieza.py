"""La pieza de cada tela que mueve el viento: una por escena, con su propia huella.

Se corre después de la escena de «En la práctica» (`escenas33`), con su viento y con lo que ella mueve, y se junta con ella al
dibujarla (`en_el_lote`, y render/blender/telas33.py). La escena no la conoce: su atado, su huella y sus movimientos no cambian.

La tienda, la toalla y la lona están como en su lugar hasta que empieza el viento, y de ahí salen. La bandera va de sus dos
ojales desde que aparece, con lo que la sube y con lo que se mece el asta.
"""
from __future__ import annotations

import importlib
import json
import os
import time
from pathlib import Path

import numpy as np

from .. import lugares as L
from . import telas as T

# De cada escena con viento, el objeto de su lugar que se mueve y el módulo de `escenas33` que tiene su viento (`campo`). Las
# que van con None no están armadas todavía: cuando lo estén, aquí se pone su módulo.
TELAS = {
    "asta-de-dos-palos": ("bandera", "redondo"),
    "destorcedor-de-la-bandera": ("bandera", None),
    "driza-en-la-cornamusa": ("bandera", None),
    "viento-a-la-estaca": ("tienda", "tensor"),
    "viento-a-la-anilla": ("tienda", "anilla"),
    "viento-al-arbol": ("tienda", "arbol"),
    "viento-roto": ("tienda", None),
    "tendedero-de-argollas": ("toalla-1", None),       # el viento con que se probó: `telas.campo_toalla`
    "lona-de-la-lena": ("lona-pila", None),            # y `telas.campo_lena`
}
OJALES = (("ojal-bandera-arriba", "arriba"), ("ojal-bandera-abajo", "abajo"))
LIBRE_SUELO = 20.0      # d: ninguna bandera baja de aquí (Gabriel, 21 dic: «una bandera nunca puede tocar suelo»)
CRUCE = 0.5             # d: lo más que una tela se puede meter en sí misma sin que se vea, su grueso en el dibujo
# Lo que cambia el movimiento, además del viento, la malla y lo que mueve la escena.
CODIGO = ("nudos/telas33/telas.py", "nudos/telas33/pieza.py",
          *(f"nudos/fisica/{n}.py" for n in ("telas", "conjunto", "tela", "viento", "acoplado", "materiales")))


class TelaMala(ValueError):
    """La tela movida no sirve: toca el suelo, se cruza, no converge o no sale de la forma aprobada."""


def viento(escena: str, e):
    """El viento de la escena, el mismo con que se movió su cuerda."""
    objeto, modulo = TELAS[escena]
    if modulo is None:
        raise ValueError(f"la escena {escena} todavía no está armada: falta el módulo de su viento en TELAS")
    campo = importlib.import_module(f"nudos.escenas33.{modulo}").campo
    if escena != "viento-a-la-anilla":
        return campo()
    # El de la anilla pasa por el medio de su línea, tensa.
    c = e.cuerdas["linea"]
    P = np.asarray(c["pos"][e.fases["viento"][0] - c["desde"]], float)
    P = P[np.isfinite(P).all(1)]
    return campo(P[len(P) // 2])


def del_lugar(escena: str) -> tuple:
    """El objeto de la tela en el lugar de la escena, y su malla quieta: los vértices y las caras (sin el piso)."""
    from ..planos import LUGAR
    o = L.lugar(LUGAR[escena]).objeto(TELAS[escena][0])
    d = o.datos
    if o.tipo == "tienda":
        m = L.malla_tienda()
        return o, m["V"], m["F"][m["material"] == 0]
    m = {"bandera": lambda: L.malla_bandera(d), "ropa": lambda: L.malla_ropa(d),
         "lona-pila": lambda: L.lona_sobre_la_pila(d["pila"], d["esquina"])}[o.tipo]()
    return o, m["V"], m["F"]


def desde(escena: str, e) -> int:
    """El primer cuadro en que la tela se mueve: con el viento, o la bandera, cuando aparece."""
    if TELAS[escena][0] != "bandera":
        return int(e.fases["viento"][0])
    from ..escenas33.redondo import LEJOS
    return int(np.argmax(np.asarray(e.movimientos["destorcedor"])[:, 2, 3] > LEJOS / 2))


def mover(escena: str, e, aviso=print, guarda=None, **mas) -> dict:
    """La tela de la escena `e` (una `Escena33`) en cada cuadro, desde `desde`: sus vértices, en el mundo (`X`), y las
    matrices de los objetos que van con ella (`movimientos`)."""
    o, _, _ = del_lugar(escena)
    campo, k0 = viento(escena, e), desde(escena, e)
    n = len(e.X) - 1 - k0
    mas = {**mas, "aviso": aviso, "guarda": guarda}
    if o.tipo != "bandera":
        t = {"tienda": lambda: T.tienda(campo, n / T.FPS, **mas), "ropa": lambda: T.toalla(o.datos, campo, n / T.FPS, **mas),
             "lona-pila": lambda: T.lona_de_la_lena(o.datos, campo, n / T.FPS, **mas)}[o.tipo]()
        return {"X": t.X, "desde": k0, "movimientos": {}, "medidas": t.medidas}
    # Lo que mueve a la bandera entera, sin girar: los destorcedores, que van en sus dos ojales.
    from scipy.interpolate import CubicSpline
    M = np.asarray(e.movimientos["destorcedor"], float)[k0:]
    ojales = np.array([o.datos[q] for _, q in OJALES], float)
    van = CubicSpline(np.arange(len(M)), np.einsum("kij,nj->kni", M[:, :3, :3], ojales) + M[:, None, :3, 3])
    t0 = (k0 - e.fases["viento"][0]) / T.FPS
    t = T.bandera(o.datos, T.ya_sopla(campo), n / T.FPS, anclas=lambda t: van(np.clip((t - t0) * T.FPS, 0, n)), inicio=t0, **mas)
    en_ella = np.stack([(X - m[:3, 3]) @ m[:3, :3] for X, m in zip(t.X, M)])
    giro = T.giro_de_la_orilla(en_ella, *([mas["n"]] if "n" in mas else []), w=o.datos["vuela"])
    movimientos = {"bandera": np.repeat(np.eye(4)[None], len(M), axis=0)}      # sus vértices ya van en el mundo
    for j, (nombre, _) in enumerate(OJALES):
        c, s = np.cos(giro[:, j]), np.sin(giro[:, j])
        G = np.repeat(np.eye(4)[None], len(M), axis=0)
        G[:, 0, 0], G[:, 0, 1], G[:, 1, 0], G[:, 1, 1] = c, -s, s, c
        G[:, :3, 3] = ojales[j] - np.einsum("kij,j->ki", G[:, :3, :3], ojales[j])
        movimientos[nombre] = M @ G
    return {"X": t.X, "desde": k0, "movimientos": movimientos, "medidas": t.medidas}


def revisar(escena: str, p: dict) -> tuple[list[str], dict]:
    """Las fallas de la tela movida `p` (`mover`) y lo que se midió."""
    o, V, F = del_lugar(escena)
    X = np.asarray(p["X"], float)
    fallas, med = [], {**p["medidas"], "suelo_d": round(float(X[:, :, 2].min()), 1),
                       "recorre_d": round(float(np.linalg.norm(np.ptp(X, axis=0), axis=1).max()), 1)}
    if med["sin_converger"]:
        fallas.append(f"{med['sin_converger']} subpasos sin converger")
    if o.tipo == "bandera":
        if med["suelo_d"] < LIBRE_SUELO:
            fallas.append(f"la bandera baja a {med['suelo_d']} d del suelo en el cuadro "
                          f"{p['desde'] + int(X[:, :, 2].min(1).argmin())}: nunca puede tocarlo, ni quedar a menos de "
                          f"{LIBRE_SUELO:.0f} d")
    else:
        med["primer_cuadro_d"] = round(float(np.abs(X[0] - V).max()), 4)
        if med["primer_cuadro_d"] > 1e-2:
            fallas.append(f"empieza a {med['primer_cuadro_d']} d de la forma aprobada")
    med["se_atraviesa"] = T.se_atraviesa(X, F, cada=5)
    if med["se_atraviesa"]["peor_d"] > CRUCE:
        fallas.append(f"se atraviesa {med['se_atraviesa']['peor_d']} d en el cuadro "
                      f"{p['desde'] + med['se_atraviesa']['peor_cuadro']}")
    return fallas, med


def huella(escena: str, e) -> str:
    """La de la pieza: su código, su malla, su viento y lo que la escena mueve. Otra escena con lo mismo da la misma tela."""
    from ..video import _codigo, _huella
    o, V, _ = del_lugar(escena)
    k0 = desde(escena, e)
    campo, n = viento(escena, e), len(e.X) - 1 - k0
    t = np.arange(0.0, n / T.FPS + 0.25, 0.25) + (k0 - e.fases["viento"][0]) / T.FPS
    sopla = np.round([campo.velocidad(V[::97], q) for q in t], 6)
    lleva = np.asarray(e.movimientos["destorcedor"], float)[k0:] if o.tipo == "bandera" else np.zeros(0)
    return _huella(_codigo(*CODIGO), np.round(V, 6), o.datos, [L.PALO_TIENDA_R, L.DRIZA_R], sopla, n, lleva)


def leer(carpeta: Path) -> dict | None:
    ruta = Path(carpeta) / "tela.npz"
    if not ruta.exists():
        return None
    with np.load(ruta) as z:
        d = {k: z[k] for k in z.files}
    return {"X": d["X"], "desde": int(d["desde"]), "medidas": json.loads(str(d["medidas"])), "huella": str(d["huella"]),
            "escena": str(d["escena"]), "movimientos": {k[2:]: v for k, v in d.items() if k.startswith("m-")}}


def pieza(escena: str, e, carpeta: Path, rehacer: bool = False, solo_guardada: bool = False, aviso=print) -> dict | None:
    """La tela de la escena `e`, guardada en `carpeta` si la huella coincide; si no, la mueve el motor (de 3 a 10 min) y la
    guarda. Con fallas no se guarda (`TelaMala`), y una corrida que se paró sigue donde iba."""
    carpeta = Path(carpeta)
    h = huella(escena, e)
    p = leer(carpeta)
    if p is not None and p["huella"] == h and not rehacer:
        return p
    if solo_guardada:
        return None
    carpeta.mkdir(parents=True, exist_ok=True)
    t0, va = time.time(), carpeta / f"va-{h}.npz"
    p = mover(escena, e, aviso, va)
    fallas, medidas = revisar(escena, p)
    aviso(json.dumps(medidas, ensure_ascii=False))
    if fallas:
        raise TelaMala(f"{escena}: " + "; ".join(fallas))
    nueva = carpeta / "tela.nueva.npz"
    np.savez_compressed(nueva, X=np.asarray(p["X"], np.float32), desde=p["desde"], medidas=json.dumps(medidas), huella=h,
                        escena=escena, **{f"m-{n}": M for n, M in p["movimientos"].items()})
    os.replace(nueva, carpeta / "tela.npz")
    va.unlink(missing_ok=True)
    aviso(f"  {escena}: {TELAS[escena][0]} movida en {(time.time() - t0) / 60:.1f} min, {len(p['X'])} cuadros")
    return leer(carpeta)


def en_el_lote(ruta: Path, p: dict) -> None:
    """Junta la pieza `p` con el lote ya escrito de su escena (`escenas33.dibujo.lote`): en cada cuadro en que la tela se
    mueve, el archivo de sus vértices (`telas_motor`, para render/blender/telas33.py) y los objetos que van con ella."""
    ruta = Path(ruta)
    lote = json.loads(ruta.read_text(encoding="utf-8"))
    nombre = TELAS[p["escena"]][0]
    (ruta.parent / "telas").mkdir(exist_ok=True)
    for t in lote["lugares"][0]["cuadros"]["trabajos"]:
        i = t["k"] - p["desde"]
        if i < 0:
            continue
        suya = ruta.parent / "telas" / f"{nombre}-{t['k']:05d}.npy"
        if not suya.exists():
            np.save(suya, p["X"][i])
        t["telas_motor"] = {nombre: str(suya)}
        t["movimientos"] = {**t.get("movimientos", {}), **{n: M[i].tolist() for n, M in p["movimientos"].items()}}
    ruta.write_text(json.dumps(lote), encoding="utf-8")
