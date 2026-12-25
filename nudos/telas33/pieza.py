"""La pieza de cada tela que mueve el viento: una por escena, con su propia huella.

Se corre después de la escena de «En la práctica» (`escenas33`), con su viento y con lo que ella mueve, y se junta con ella al
dibujarla (`dibujo.py`). La escena no la conoce: su atado, su huella y sus movimientos no cambian.

La tienda, la toalla y la lona están como en su lugar hasta que empieza el viento, y de ahí salen. La esquina suelta de la lona
va con la cuerda del fugitivo, que al final la deja ir. La bandera va de sus dos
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
    "destorcedor-de-la-bandera": ("bandera", "aguja"),
    "driza-en-la-cornamusa": ("bandera", "cornamusa"),
    "viento-a-la-estaca": ("tienda", "tensor"),
    "viento-a-la-anilla": ("tienda", "anilla"),
    "viento-al-arbol": ("tienda", "arbol"),
    "viento-roto": ("tienda", "tensor"),
    "tendedero-de-argollas": ("toalla-1", "argollas"),
    "lona-de-la-lena": ("lona-pila", "fugitivo"),
}
OJALES = (("ojal-bandera-arriba", "arriba"), ("ojal-bandera-abajo", "abajo"))
LIBRE_SUELO = 20.0      # d: ninguna bandera baja de aquí (Gabriel, 21 dic: «una bandera nunca puede tocar suelo»)
# d: lo más que una tela se puede meter en sí misma sin que se vea. En la bandera y la toalla, su grueso en el dibujo; en la
# tienda, que se ve de cerca, 0,4 d ya asomaban por el techo como una mancha (23 dic).
# En la de la cornamusa, que vuela cuatro veces más, la esquina doblada junto al ojal de arriba llega a 0,68 d en 16 cuadros
# (24 dic): el video horizontal no los muestra, y en el reel se ven de lejos, 3 píxeles del 4K.
# La toalla del tendedero llega a 0,508 d en su doblez, del cuadro 5257 al 5283 (24 dic), y ninguno sale: el video horizontal
# acaba en el 5067 y el reel en el 4765. En lo que se ve, lo peor es 0,49 d. Si algún montaje se alarga hasta ahí, se revisa.
CRUCE = {"tienda": 0.1, "driza-en-la-cornamusa": 0.8, "tendedero-de-argollas": 0.55}
CRUCE_OTRAS = 0.5
LIBRE_PALO = 0.05       # d: lo menos que la lona de la tienda pasa de sus palos; en 0, el palo asoma por la pared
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
    # La bandera y no su destorcedor, que en la escena del nudo aguja está desde el principio.
    M = e.movimientos.get("bandera", e.movimientos["destorcedor"])
    return int(np.argmax(np.asarray(M)[:, 2, 3] > LEJOS / 2))


def _esquina(e, k0: int):
    """Dónde está la esquina de la lona que sostiene la cuerda, en cada tiempo desde el cuadro k0 (`fugitivo`)."""
    P = np.asarray(e.datos["esquina"]["pos"], float)[k0 - int(e.datos["esquina"]["desde"]):]
    k = np.arange(len(P))
    return lambda t: np.array([np.interp(t * T.FPS, k, P[:, i]) for i in range(3)])


def mover(escena: str, e, aviso=print, guarda=None, **mas) -> dict:
    """La tela de la escena `e` (una `Escena33`) en cada cuadro, desde `desde`: sus vértices, en el mundo (`X`), y las
    matrices de los objetos que van con ella (`movimientos`)."""
    o, _, _ = del_lugar(escena)
    campo, k0 = viento(escena, e), desde(escena, e)
    n = len(e.X) - 1 - k0
    mas = {**mas, "aviso": aviso, "guarda": guarda}
    if o.tipo != "bandera":
        esquina = _esquina(e, k0) if o.tipo == "lona-pila" else None
        t = {"tienda": lambda: T.tienda(campo, n / T.FPS, **mas), "ropa": lambda: T.toalla(o.datos, campo, n / T.FPS, **mas),
             "lona-pila": lambda: T.lona_de_la_lena(o.datos, campo, n / T.FPS, esquina=esquina, **mas)}[o.tipo]()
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
    if o.tipo == "tienda":
        libre = T.libra_los_palos(X)
        med["palos_d"] = round(float(libre.min()), 2)
        if med["palos_d"] < LIBRE_PALO:
            fallas.append(f"un palo queda a {med['palos_d']} d de la lona en el cuadro {p['desde'] + int(libre.argmin())}: asoma")
    med["se_atraviesa"] = T.se_atraviesa(X, F, cada=5)
    if med["se_atraviesa"]["peor_d"] > CRUCE.get(escena, CRUCE.get(o.tipo, CRUCE_OTRAS)):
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
    lleva = np.zeros(0)
    if o.tipo == "bandera":
        lleva = np.asarray(e.movimientos["destorcedor"], float)[k0:]
    elif o.tipo == "lona-pila":
        lleva = np.asarray(e.datos["esquina"]["pos"], float)[k0 - int(e.datos["esquina"]["desde"]):]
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
