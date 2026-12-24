"""El dibujo de una escena de los 33 en su lugar (`nudos/lugares.py`, con render/blender/lugares.py).

El lugar se arma quieto una vez (`lugares.preparar`), sin la copia del nudo de la escena, porque la trae la escena, y en
cada cuadro cambian las cuerdas de la escena (la del nudo, `X`, y las de `cuerdas`), los objetos que mueve
(`movimientos`, sobre su lugar) y la cámara de su toma (`planos.tomas`). Es lo que hace `armado._dibujar_practica` con los
pilotos, sin tocar `nudos/utileria.py` ni render/blender/utileria.py: solo los usa.

La previa del dibujo va a 30 cuadros por segundo, con los cuadros y las tomas de la previa sencilla (`previa.linea`).
Usa la tarjeta: se corre dentro del candado de videos-scout.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

from .. import mece33
from .previa import FPS_PREVIA, camaras, linea

# El estilo de la cuerda de cada escena: el de la copia de su lugar. El viento de la tienda, crema en el tensor y en la
# liberación (Gabriel, 22 dic: «Crema»): es la misma cuerda, y los otros siete ya son así. La driza de la roldana y la cuerda del
# tendedero, claras (Gabriel, 23 dic: «Claras las dos»).
ESTILO = {"perimetro-de-estacas": "real-claro", "linterna-en-la-entrada": "crema", "viento-a-la-estaca": "crema",
          "viento-a-la-anilla": "crema", "viento-al-arbol": "crema", "driza-en-la-roldana": "crema",
          "tendedero-largo": "real-claro", "tendedero-de-argollas": "real-claro",
          "anillo-de-panoleta": "real-claro"}      # el anillo, claro: la negra se pierde en el rojo y el azul de la pañoleta
# Todas las cuerdas de la escena con la misma malla: con menos lados (`utileria.POR_CUADRO`) la marca roja no se ve y la
# misma cuerda parecería dos.
MALLA = {"h": 0.2, "sub": 3, "lados": 64}
# Los chicotes de verdad, que llevan cinta (Gabriel, 22 dic: «C, blanca» en las cuerdas negras y «C, azul marino» en las
# claras): qué cuerda de la escena («X» es la del nudo) y qué punta, como en las copias de los lugares. Donde la cuerda sigue en
# otra o en la mano no hay cinta: en el perímetro, solo la llevan el nudo del principio y el del final; en la roldana, la punta
# del ocho y no la otra, que está en la mano; en la leña, el firme mientras se ata sigue por la tierra. En los amarres la punta
# que se va viendo la lleva desde el principio, como en la mesa. La linterna no tiene: su cordón es un anillo. El color lo pone
# el aspecto del lote, según el estilo de la cuerda.
_DOS = (("X", 0), ("X", -1))
CHICOTES = {"perimetro-de-estacas": (("principio", -1), ("nudo-1", -1)),
            "viento-a-la-estaca": (("linea", 0), ("X", -1)), "viento-a-la-anilla": (("X", 0), ("linea", -1)),
            "viento-al-arbol": (("linea", 0), ("X", -1)),
            **dict.fromkeys(("saco-de-arroz", "tendedero-largo", "tripode-del-fogon", "diagonales-de-la-mesa"), _DOS),
            "driza-en-la-roldana": (("X", -1),), "ojal-del-toldo": (("X", -1), ("firme", -1)),
            "asta-de-dos-palos": (*_DOS, *((c, i) for c in ("amarre-2", "viento-1", "viento-2", "viento-3", "driza")
                                           for i in (0, -1))),
            "rama-alta": (("X", -1), ("larga", -1)), "balde-en-el-poste": (("X", -1), ("firme", -1)),
            "atado-de-lena": (("X", -1), ("firme", -1)), "tendedero-de-argollas": (("nudo-a", 0), ("nudo-b", 0)),
            "colchoneta-enrollada": _DOS, "cuerda-en-el-gancho": _DOS,
            # En el comedor, la cumbrera sigue en el as de guía del árbol A; y el prusik de B, con las dos puntas de su pescador doble.
            "anillo-del-prusik": (("X", -1), ("cordino", 0), ("cordino", -1), ("barril-b1", -1), ("barril-b2", -1)),
            "anillo-de-panoleta": ()}          # sus dos puntas van cortadas y escondidas por dentro (la ficha)


def tramos_con_cinta(n: int, h: float, cintas=(False, False)) -> list:
    """Los tramos de material de una cuerda de n nodos cada h: la cuerda (0) y, en las puntas que la llevan, la cinta (2), tan
    larga como la de las demás cuerdas (`prueba_atar.REMATE`)."""
    from ..prueba_atar import REMATE
    c, T = max(1, int(round(REMATE / h))), n - 1
    i = min(c, T) if cintas[0] else 0
    j = max(i, T - c) if cintas[1] else T
    return [t for t in ([0, i, 2], [i, j, 0], [j, T, 2]) if t[1] > t[0]]


def malla(nombre: str, P, antes: float, carpeta: Path, estilo: str, cintas=(False, False)) -> dict:
    """La malla de una cuerda, como `utileria.malla_cuerda`, con la trenza contada desde `antes`: así va pegada a la cuerda
    del nudo, aunque la línea que lleva unida se acorte. `cintas`: si lleva cinta su primera punta y la última."""
    from ..blender import guardar_trenza, malla_trenza
    from ..trenza import ESTILOS
    from ..utileria import remuestrear
    X = remuestrear(P, MALLA["h"])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] - antes
    m = malla_trenza(X, radio=0.5, grosor=1.0, tramos=tramos_con_cinta(len(X), MALLA["h"], cintas), s=s,
                     sub=MALLA["sub"], lados=MALLA["lados"], mosaico=ESTILOS[estilo].mosaico)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "malla": str(ruta), "estilo": estilo}


# Lo demás que una escena no muestra de su lugar: las cuerdas (`Lugar.nudos`) que también trae ella, y los objetos. En la
# del ocho, la driza va sola: la bandera, con lo que la lleva, ya está guardada (Gabriel, 21 dic). En las del tensor y la
# liberación, solo su viento (`vientos`): los otros siete sostienen la tienda.
SIN = {"driza-en-la-roldana": {"nudos": ("driza",), "objetos": ("bandera", "destorcedor", "destorcedor-abajo",
                                                                "ojal-bandera-arriba", "ojal-bandera-abajo")},
       "asta-de-dos-palos": {"nudos": ("driza", "vientos")},
       **dict.fromkeys(("viento-a-la-estaca", "viento-a-la-anilla"), {"vientos": ("viento-alero-1",)}),
       # La linterna cuelga en el mismo sitio que la pañoleta: aquí no va, ni su presilla.
       "anillo-de-panoleta": {"nudos": ("presilla",), "objetos": ("linterna",)},
       "cuerda-en-el-gancho": {"adujas": (3,)}}       # la del medio (`lugares.ADUJA_FOCO`); las otras seis siguen en sus ganchos


POR_ADUJA = ("ganchos", "radios", "estilos", "gruesos")        # lo que el lugar dice de cada aduja


def _sin_nan(P) -> np.ndarray:
    P = np.asarray(P, float)
    return P[np.all(np.isfinite(P), axis=1)]


def lugar_sin_su_nudo(escena: str, slug: str):
    """El lugar de la escena sin la copia de su nudo (`Lugar.nudos`), porque esa cuerda la trae la escena, ni lo que
    ella no muestra (`SIN`)."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar(PL.LUGAR[escena])
    sin = SIN.get(escena, {})
    if "vientos" in sin:
        l.nudos = [(n, s, {**p, "vientos": [v for v in p["vientos"] if v["nombre"] not in sin["vientos"]]})
                   if n == "vientos" else (n, s, p) for n, s, p in l.nudos]
    elif "adujas" in sin:
        l.nudos = [(n, s, {c: [x for k, x in enumerate(v) if k not in sin["adujas"]] if c in POR_ADUJA else v for c, v in p.items()})
                   if n == "aduja" else (n, s, p) for n, s, p in l.nudos]
    else:
        l.nudos = [n for n in l.nudos if n[1] != slug and n[0] not in sin.get("nudos", ())]
    l.objetos = [o for o in l.objetos if o.nombre not in sin.get("objetos", ())]
    if escena == "colchoneta-enrollada":            # solo en la suya: las demás de la tienda siguen como se aprobaron
        l.objetos.append(la_colchoneta())
    if escena == "anillo-de-panoleta":
        l.objetos += la_panoleta()
    return l


def la_colchoneta():
    """La colchoneta del rizo, donde la pone su escena, con el radio que tiene mientras se ata."""
    from .. import lugares as L
    from . import colchoneta as CO
    return L.colchoneta("colchoneta", CO.EN, CO.Rollo().ejes[1], CO.LARGO, CO.LIBRE[0])


def la_panoleta() -> list:
    """El gancho del palo de la entrada y la pañoleta enrollada que cuelga de él (su malla la trae la escena, `panoleta_de`)."""
    from .. import lugares as L
    from . import panoleta as PN
    ancho, alto, color = PN.prenda()
    return [L.Objeto("gancho-panoleta", "gancho", {"puntos": PN.gancho_en_la_tienda().tolist(), "r": PN.ALAMBRE}),
            L.Objeto("panoleta", "panoleta-enrollada", {"ancho": ancho, "alto": alto, "color": list(color), "ribete": list(L.RIBETE)})]


def chicotes(e, k: int, cuales) -> list[np.ndarray]:
    """Dónde están, en el cuadro k, las puntas `cuales` (`CHICOTES`) de las cuerdas que ya se ven."""
    out = []
    for nombre, i in cuales:
        if nombre == "X":
            P = e.cuerda(k)
        else:
            c = e.cuerdas[nombre]
            a = k - int(c["desde"])
            P = _sin_nan(c["pos"][a]) if 0 <= a < len(c["pos"]) else ()
        if len(P):
            out.append(np.asarray(P[i], float))
    return out


def cuadros_de(e, k: int, carpeta: Path, estilo: str, hechas: dict, cuales=()) -> list[dict]:
    """Las mallas de las cuerdas de la escena `e` en su cuadro k, en `carpeta`. Una cuerda que no cambió desde el
    cuadro de antes usa la misma malla (`hechas`). `cuales`: los chicotes que llevan cinta (`CHICOTES`)."""
    out = []
    puntas = chicotes(e, k, cuales)
    estilos = e.datos.get("estilos", {})        # el de cada cuerda, si no es el de la escena
    for nombre, P, antes in e.piezas(k):
        if len(P) < 2:
            continue
        # Por dónde están y no por su nombre: `piezas` une la cuerda del nudo con la que sigue.
        cintas = tuple(any(np.linalg.norm(P[i] - q) < 1e-6 for q in puntas) for i in (0, -1))
        clave = (nombre, P.tobytes(), cintas)
        if clave not in hechas:
            hechas[clave] = malla(f"{nombre}-{k:05d}", P, antes, carpeta, estilos.get(nombre, estilo), cintas)
        out.append(hechas[clave])
    return out


def telas_de(e, escena: str, cuadros: list[int], carpeta: Path) -> list[dict]:
    """La tela que la cuerda mueve (el cuello del saco, o la colchoneta que empuja) en cada uno de los `cuadros` que se dibujan,
    en `carpeta`: el objeto y su archivo. La cuerda se lleva al saco parado en su lugar, así que mientras lo levantan la tela es
    la misma."""
    if escena == "colchoneta-enrollada":
        return colchoneta_de(e, cuadros, carpeta)
    if escena == "anillo-de-panoleta":
        return panoleta_de(e, cuadros, carpeta)
    if escena != "saco-de-arroz":
        return [{} for _ in cuadros]
    from .saco import tela_del_cuello, tela_suave
    hechas, telas = {}, []
    for k in cuadros:
        M = np.linalg.inv(np.asarray(e.movimientos["saco"][k], float))
        W = np.round(_sin_nan(e.cuerda(k)) @ M[:3, :3].T + M[:3, 3], 4)
        clave = W.tobytes()
        if clave not in hechas:
            hechas[clave] = tela_del_cuello(W, e.datos["saco"])
        telas.append(hechas[clave])
    out, rutas = [], {}
    for i, (t, tope) in enumerate(zip(telas, tela_suave([t["tope"] for t in telas], cuadros))):
        clave = np.round(tope, 5).tobytes()
        if clave not in rutas:
            rutas[clave] = str(carpeta / f"tela-saco-{i:05d}.npz")
            np.savez(rutas[clave], z=t["z"], libre=t["libre"], tope=tope)
        out.append({"saco": rutas[clave]})
    return out


def colchoneta_de(e, cuadros: list[int], carpeta: Path) -> list[dict]:
    """El radio de la colchoneta a lo largo y lo alto de su eje en cada uno de los `cuadros`, los que le dio el motor
    (`colchoneta.cara`), en `carpeta`: el mismo archivo mientras no cambia."""
    from .colchoneta import cara
    d, y = e.datos["colchoneta"], np.asarray(la_colchoneta().datos["perfil"], float)[:, 0]
    out, rutas = [], {}
    for k in cuadros:
        clave = (float(d["libre"][k]), float(d["fondo"][k]))
        if clave not in rutas:
            rutas[clave] = str(carpeta / f"colchoneta-{k:05d}.npz")
            np.savez(rutas[clave], r=cara(y, *clave), alto=clave[0])
        out.append({"colchoneta": rutas[clave]})
    return out


def panoleta_de(e, cuadros: list[int], carpeta: Path) -> list[dict]:
    """La pañoleta en cada uno de los `cuadros`, en `carpeta`: el mismo archivo mientras no cambia."""
    from .panoleta import tela_de
    T, rutas, out = tela_de(e), {}, []
    for k in cuadros:
        V = T.V(k).reshape(-1, 3)
        clave = V.tobytes()
        if clave not in rutas:
            rutas[clave] = str(carpeta / f"panoleta-{k:05d}.npz")
            np.savez(rutas[clave], V=V, F=T.F, uv=T.uv.reshape(-1, 2))
        out.append({"panoleta": rutas[clave]})
    return out


def lote(e, escena: str, slug: str, carpeta: Path, cuadros: list[tuple[int, str]], ancho: int, alto: int,
         muestras: int, aviso=print) -> Path:
    """El lote de render/blender/lugares.py con la escena `e` en su lugar: un cuadro por cada (cuadro de la escena,
    toma) de `cuadros`, en `carpeta`/cuadros/f00000.png…"""
    from .. import lugares as L
    from .. import planos as PL
    from ..armado import aspecto_practica
    from ..aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    t0 = time.time()
    l = lugar_sin_su_nudo(escena, slug)
    datos = L.preparar(l, carpeta / "mallas", aviso)
    datos["aspecto"].update(aspecto_practica(slug))         # la cinta y la luz de relleno (Gabriel, 22 dic)
    datos["tomas"] = []
    tomas = PL.tomas(l, None, ancho / alto)
    salida = carpeta / "cuadros"
    salida.mkdir(parents=True, exist_ok=True)
    (carpeta / "mallas-cuadros").mkdir(parents=True, exist_ok=True)
    estilo = ESTILO.get(escena, "real")
    hechas: dict = {}
    trabajos = []
    camara = camaras(e, escena, l, cuadros, tomas)
    telas = telas_de(e, escena, [k for k, _ in cuadros], carpeta / "mallas-cuadros")
    for o in datos["objetos"]:
        if o["nombre"] in telas[0]:
            o["cuello"] = telas[0][o["nombre"]]
    for i, (k, toma) in enumerate(cuadros):
        c = tomas[toma]
        t = {"k": int(k), "toma": toma, "titulo": "", "salida": str(salida / f"f{i:05d}.png"),
             "cuerdas": cuadros_de(e, k, carpeta / "mallas-cuadros", estilo, hechas, CHICOTES.get(escena, ())),
             "camara": {"pos": camara[i, :3].tolist(), "mira": camara[i, 3:].tolist(),
                        "fov": float(c["fov"])}}
        if e.movimientos:
            t["movimientos"] = {n: np.asarray(M[k], float).tolist() for n, M in e.movimientos.items()}
        if telas[i]:
            t["telas"] = telas[i]
        trabajos.append(t)
    datos["cuadros"] = {"toldo": None, "trabajos": trabajos}
    mece33.poner(datos, e, escena, carpeta, ancho / alto, aviso)        # el pasto, solo en las escenas con viento
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    ruta = carpeta / "lote.json"
    ruta.write_text(json.dumps({"motor": motor, "ajustes": {**AJUSTES_MOTOR[motor], "muestras": muestras},
                                "ancho": ancho, "alto": alto, "salida": str(carpeta), "lugares": [datos]}),
                    encoding="utf-8")
    aviso(f"  {escena} en su lugar: {len(trabajos)} cuadros, {len(hechas)} mallas, {time.time() - t0:.0f} s")
    return ruta


def dibujar(ruta: Path, aviso=print) -> None:
    """Llama a Blender con el lote y el guion del video (`mece33.GUION`): la luz de relleno, la cinta y, si hay viento, lo que
    mueve."""
    from ..blender import ejecutable
    orden = [ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
             str(mece33.GUION), "--", "--lote", str(ruta)]
    t0 = time.time()
    with open(ruta.parent / "blender.log", "w", encoding="utf-8") as log:
        r = subprocess.run(orden, stdout=log, stderr=subprocess.STDOUT)
    if r.returncode:
        raise RuntimeError(f"Blender falló con el dibujo ({r.returncode}); ver {ruta.parent / 'blender.log'}")
    aviso(f"  Blender en {time.time() - t0:.0f} s")


def previa(e, escena: str, slug: str, destino: Path, nombre: str, ancho: int = 960, alto: int = 540,
           muestras: int = 16, solo: list[int] | None = None, aviso=print) -> Path:
    """La previa del dibujo de la escena en su lugar, en `destino`/<nombre>.mp4, con los cuadros y las tomas de la
    previa sencilla. Con `solo`, solo esos cuadros de la previa, como imágenes."""
    destino = Path(destino)
    trabajo = destino / f"{nombre}-trabajo"
    shutil.rmtree(trabajo, ignore_errors=True)
    lin = linea(e, escena)
    if solo is not None:
        lin = [lin[i] for i in solo]
    dibujar(lote(e, escena, slug, trabajo, lin, ancho, alto, muestras, aviso), aviso)
    if solo is not None:
        return trabajo / "cuadros"
    salida = destino / f"{nombre}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS_PREVIA), "-i",
                    str(trabajo / "cuadros" / "f%05d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                    "-movflags", "+faststart", str(salida)], check=True)
    return salida
