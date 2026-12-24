"""El dibujo de una escena de los 33 en su lugar (`nudos/lugares.py`, con render/blender/lugares.py).

El lugar se arma quieto una vez (`lugares.preparar`), sin la copia del nudo de la escena, porque la trae la escena, y en
cada cuadro cambian las cuerdas de la escena (la del nudo, `X`, y las de `cuerdas`), los objetos que mueve
(`movimientos`, sobre su lugar) y la cámara de su toma (`planos.tomas`). Es lo que hace `armado._dibujar_practica` con los
pilotos, sin tocar `nudos/utileria.py` ni render/blender/utileria.py: solo los usa. Si la escena trae la lona del comedor que se
mueve (`deformables`), con ella va lo que cuelga del toldo (`Toldo`).

La previa del dibujo va a 30 cuadros por segundo, con los cuadros y las tomas de la previa sencilla (`previa.linea`).
Usa la tarjeta: se corre dentro del candado de videos-scout.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

from .. import mece33
from .previa import FPS_PREVIA, camaras, linea

# El estilo de la cuerda de cada escena: el de la copia de su lugar. El viento de la tienda, crema en el tensor y en la
# liberación (Gabriel, 22 dic: «Crema»): es la misma cuerda, y los otros siete ya son así. La driza de la roldana y la cuerda del
# tendedero, claras (Gabriel, 23 dic: «Claras las dos»). Crema, lo que de lejos se perdía contra la sombra (la gestora, 24 dic;
# falta que Gabriel lo vea): la del ojal del toldo, la del puño de mono en la rama, la de los arneses, la del tronco levantado y la
# de la silla de bombero, que se perdía en las grietas del tronco. La del farol, porque la lona está oscura por debajo.
# La cumbrera, solo en la escena del tensor: en la del prusik sigue negra, porque su cordino es blanco.
ESTILO = {"perimetro-de-estacas": "real-claro", "linterna-en-la-entrada": "crema", "viento-a-la-estaca": "crema",
          "viento-a-la-anilla": "crema", "viento-al-arbol": "crema", "viento-roto": "crema", "driza-en-la-roldana": "crema",
          "driza-en-la-cornamusa": "crema", "destorcedor-de-la-bandera": "crema",
          "tendedero-largo": "real-claro", "tendedero-de-argollas": "real-claro",
          "ojal-del-toldo": "crema", "rama-alta": "crema", "tronco-entre-varios": "crema",
          "tronco-levantado": "crema", "tronco-disparejo": "crema", "farol-del-comedor": "crema", "cumbrera-tensa": "crema",
          "anillo-de-panoleta": "real-claro"}      # el anillo, claro: la negra se pierde en el rojo y el azul de la pañoleta
# Todas las cuerdas de la escena con la misma malla: con menos lados (`utileria.POR_CUADRO`) la marca roja no se ve y la
# misma cuerda parecería dos.
MALLA = {"h": 0.2, "sub": 3, "lados": 64}
# La de lo que va con el toldo (`Toldo`): los mismos lados y menos anillos. La cumbrera sola mide 6 m, y con la otra pesa 60 MB
# en cada cuadro del viento.
MALLA_TOLDO = {"h": 0.36, "sub": 2, "lados": 64}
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
            "atado-de-lena": (("X", -1), ("firme", -1)), "tronco-disparejo": _DOS,
            "tronco-entre-varios": (("X", 0), ("arnes-3", -1)),
            "tronco-levantado": (("firme-1", -1), ("firme-2", -1)), "farol-del-comedor": (("X", -1),),
            "balde-del-arroyo": (("X", -1),),
            # En el comedor, la cumbrera sigue en el as de guía del árbol A.
            "cumbrera-tensa": (("X", -1), ("nudo-a", -1)),
            "viento-roto": (("linea", 0), ("X", -1), ("otra", 0), ("otra", -1)),
            "cuerda-del-toldo": (("X", 0), ("X", -1), ("gruesa", -1), ("nudo-a", -1)),
            # Del cordino del prusik, las dos puntas de su pescador doble: lo demás es un anillo.
            "esquina-en-la-cumbrera": (("X", -1), *((b, -1) for b in ("barril-1", "barril-2", "barril-b1", "barril-b2"))),
            "driza-en-la-cornamusa": (("driza", 0), ("punta", -1)),
            "destorcedor-de-la-bandera": (("driza", 0), ("cola", -1)), "lona-de-la-lena": (("X", 0), ("linea", -1)),
            "punta-por-el-ojal": (("X", 0), ("X", -1), ("algodon", -1)),
            "tendedero-de-argollas": (("nudo-a", 0), ("nudo-b", 0)),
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


def malla(nombre: str, P, antes: float, carpeta: Path, estilo: str, cintas=(False, False), grosor: float = 1.0,
          fina: dict = MALLA) -> dict:
    """La malla de una cuerda, como `utileria.malla_cuerda`, con la trenza contada desde `antes`: así va pegada a la cuerda
    del nudo, aunque la línea que lleva unida se acorte. `cintas`: si lleva cinta su primera punta y la última. `grosor`, en d:
    una más delgada que la del nudo (el cordino del prusik) lleva los nodos más juntos, porque da curvas más cerradas."""
    from ..blender import guardar_trenza, malla_trenza
    from ..trenza import ESTILOS
    from ..utileria import remuestrear
    h = fina["h"] * min(1.0, grosor)
    X = remuestrear(P, h)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))] - antes
    m = malla_trenza(X, radio=0.5 * grosor, grosor=grosor, tramos=tramos_con_cinta(len(X), h, cintas), s=s,
                     sub=fina["sub"], lados=fina["lados"], mosaico=ESTILOS[estilo].mosaico)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "malla": str(ruta), "estilo": estilo}


# Lo demás que una escena no muestra de su lugar: las cuerdas (`Lugar.nudos`) que también trae ella, y los objetos. En la
# del ocho, la driza va sola: la bandera, con lo que la lleva, ya está guardada (Gabriel, 21 dic). En las del tensor y la
# liberación, y en la de la media llave (24 dic: con luz salían dos cuerdas al árbol), solo su viento (`vientos`): los otros
# siete sostienen la tienda.
SIN = {"driza-en-la-roldana": {"nudos": ("driza",), "objetos": ("bandera", "destorcedor", "destorcedor-abajo",
                                                                "ojal-bandera-arriba", "ojal-bandera-abajo")},
       "asta-de-dos-palos": {"nudos": ("driza", "vientos")},
       **dict.fromkeys(("viento-a-la-estaca", "viento-a-la-anilla"), {"vientos": ("viento-alero-1",)}),
       "viento-al-arbol": {"vientos": ("viento-palo-atras",)},
       "viento-roto": {"vientos": ("viento-alero-2",)}, "destorcedor-de-la-bandera": {"nudos": ("driza",)},
       # La linterna cuelga en el mismo sitio que la pañoleta: aquí no va, ni su presilla.
       "anillo-de-panoleta": {"nudos": ("presilla",), "objetos": ("linterna",)},
       "cuerda-en-el-gancho": {"adujas": (3,)}}       # la del medio (`lugares.ADUJA_FOCO`); las otras seis siguen en sus ganchos


# Cuántos grados gira el sol del lugar, con sus árboles y su suelo pintado, solo en esa escena; en las demás es el mismo para todo
# el lugar (`tasks/t/t22c.md`). La colchoneta quedaba entera a la sombra de la tienda, y de cerca la cuerda negra se perdía en la
# espuma: así el sol le llega a 37° de la cámara, como en los amarres (`montaje.SOL_AMARRE`). El anillo de la pañoleta, en la entrada,
# tampoco tenía sol: con el mismo giro, le da. La gestora, 24 dic; falta Gabriel.
SOL = {"colchoneta-enrollada": 83.0, "anillo-de-panoleta": 83.0}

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
    if escena in SOL:               # la toma de referencia es la que fija el sol (`utileria.aspecto_de`, `sol_en_planta`)
        g, mira = math.radians(SOL[escena]), np.asarray(l.referencia["mira"], float)
        x, y, z = np.asarray(l.referencia["pos"], float) - mira
        gira = [x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g), z]
        l.referencia = {**l.referencia, "pos": tuple((mira + gira).tolist())}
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
    """La percha en el gancho del palo de la entrada, y la pañoleta torcida que cuelga de ella (su malla la trae la escena,
    `panoleta_de`)."""
    from .. import lugares as L
    from . import panoleta as PN
    ancho, alto, color = PN.prenda()
    return [*(L.Objeto(f"{n}-panoleta", "percha" if n == "madera" else "gancho", {"puntos": Q.tolist(), "r": r})
              for n, (Q, r) in PN.percha_en_la_tienda().items()),
            L.Objeto("panoleta", "panoleta-enrollada",
                     {"ancho": ancho, "alto": alto, "color": list(color), "ribete": list(L.RIBETE), "ribete_ancho": PN.RIBETE,
                      "cuadro": [list(q) for q in PN.CUADRO]})]


def chicotes(e, k: int, cuales) -> list[np.ndarray]:
    """Dónde están, en el cuadro k, las puntas `cuales` (`CHICOTES`) de las cuerdas que ya se ven. Las de un cordel recién cortado
    (`datos["cortada"]`, desde qué cuadro) no llevan cinta."""
    out = []
    for nombre, i in cuales:
        if nombre == "X" and k >= e.datos.get("cortada", k + 1):
            continue
        if nombre == "X":
            P = e.cuerda(k)
        else:
            c = e.cuerdas[nombre]
            a = k - int(c["desde"])
            P = _sin_nan(c["pos"][a]) if 0 <= a < len(c["pos"]) else ()
        if len(P):
            out.append(np.asarray(P[i], float))
    return out


def cuadros_de(e, k: int, carpeta: Path, estilo: str, hechas: dict, cuales=(), toldo: "Toldo | None" = None) -> list[dict]:
    """Las mallas de las cuerdas de la escena `e` en su cuadro k, en `carpeta`. Una cuerda que no cambió desde el
    cuadro de antes usa la misma malla (`hechas`). `cuales`: los chicotes que llevan cinta (`CHICOTES`). El grosor de cada
    una (en d; la del nudo es «cuerda» o «X») sale de `datos["grosores"]`: la que no está ahí, de 1. `toldo`: las que van con el toldo que
    se mueve las dibuja él."""
    out = []
    puntas = chicotes(e, k, cuales)
    estilos = e.datos.get("estilos", {})        # el de cada cuerda, si no es el de la escena
    grosores = {"cuerda" if n == "X" else n: g for n, g in e.datos.get("grosores", {}).items()}
    for nombre, P, antes in e.piezas(k):
        if len(P) < 2 or (toldo is not None and toldo.lleva(nombre, P)):
            continue
        # Por dónde están y no por su nombre: `piezas` une la cuerda del nudo con la que sigue.
        cintas = tuple(any(np.linalg.norm(P[i] - q) < 1e-6 for q in puntas) for i in (0, -1))
        clave = (nombre, P.tobytes(), cintas)
        if clave not in hechas:
            hechas[clave] = malla(f"{nombre}-{k:05d}", P, antes, carpeta, estilos.get(nombre, estilo), cintas,
                                  float(grosores.get(nombre, 1.0)))
        out.append(hechas[clave])
    return out


# --------------------------------------------------------------------------
# El toldo del comedor que se mueve
# --------------------------------------------------------------------------
# Las escenas que atan ellas mismas los prusiks de las esquinas.
CON_SUS_PRUSIKS = ("esquina-en-la-cumbrera", "anillo-del-prusik")
# Lo que el lugar cuelga del toldo (`lugares.comedor`): el grosor de cada cuerda y qué puntas llevan cinta.
CUELGAN = {"farol": (1.0, (True, True)), "escota-gruesa": (1.5, (True, True)), "escota-cordel": (1.0, (True, True)),
           "algodon": (1.5, (False, True))}
CORDEL_CORTO = 22.5     # d: 18 cm, lo que el cordel del farol mide de menos con el toldo que se mueve (Gabriel, 24 dic: «Sí,
                        # acórtalo»). Con el del lugar, en la ráfaga más fuerte el farol se mete 15 cm en la mesa
FAROL_NUDO = 28.0       # d: lo de abajo de su cordel que va rígido, con el ocho doble
ESCONDIDO = -5000.0     # d: el refuerzo del algodón, mientras el toldo está en el suelo


def con_lona(e) -> bool:
    """Si la escena trae la lona del comedor en cada cuadro (`comedor.ConToldo`)."""
    return bool((getattr(e, "deformables", None) or {}).get("toldo"))


def eje(ruta, lados: int = 64) -> np.ndarray:
    """Por dónde va la cuerda de una malla guardada: el centro de cada anillo, sin las tapas de las puntas, que van al final."""
    from ..blender import TAPA_TRENZA
    with np.load(ruta) as z:
        return z["vertices"].reshape(-1, lados, 3)[:-2 * TAPA_TRENZA[0]].mean(axis=1, dtype=float)


def sin_el_toldo_quieto(datos: dict, e, carpeta: Path) -> dict | None:
    """Le quita al lugar ya preparado (`datos`) lo que se mueve con la lona de la escena, y le pone la malla de ella, como
    `utileria.preparar_cuadros` con los pilotos. Da lo que hace falta para llevarlo en cada cuadro (`Toldo`): por dónde van
    quietas las cuerdas que cuelgan, y los ojales. Sin lona en la escena no toca nada."""
    from .. import lugares as L
    from .. import utileria as U
    if not con_lona(e):
        return None
    tela, color = e.deformables["toldo"], L.lugar("comedor").lona
    ojales = {o["nombre"]: o["pos"] for o in datos["objetos"] if o["nombre"].startswith("ojal-")}
    cuelgan, quedan, poste = {}, [], "real-claro"
    for c in datos["cuerdas"]:
        if c["nombre"] in CUELGAN:
            cuelgan[c["nombre"]] = {"P": eje(c["malla"]), "estilo": c["estilo"]}
        elif c["nombre"] == "viento-poste":
            poste = c["estilo"]
        elif c["nombre"] not in ("cumbrera", "viento-arbol") and not c["nombre"].startswith("prusik-"):
            quedan.append(c)
    datos["cuerdas"] = quedan
    datos["objetos"] = [o for o in datos["objetos"] if o["nombre"] != "toldo" and o["nombre"] not in ojales]
    base = Path(carpeta) / "toldo-malla.npz"
    np.savez(base, vertices=np.asarray(tela["pos"][0], np.float32), caras=np.asarray(tela["idx"], np.int32),
             uv=np.asarray(tela["uv"], np.float32))
    datos["cuadros"]["toldo"] = {"malla": str(base), "color": list(color["color"]), "lado": color["lado"],
                                 "ojal_borde": U.OJAL_BORDE}
    return {"cuelgan": cuelgan, "ojales": ojales, "poste": poste}


def _giro(a, b) -> np.ndarray:
    """El giro más corto que lleva la dirección a a la b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v = np.cross(a, b)
    K = np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]])
    return np.eye(3) + K + K @ K / (1.0 + a @ b)


class Toldo:
    """El toldo del comedor que mueve la escena (`deformables`), y en cada cuadro lo que va con él: sus ojales, la cumbrera hasta
    el tensor del árbol B, los prusiks de las esquinas, la cuerda del poste con su vuelta y lo que cuelga: el farol, la vuelta de
    escota y el algodón siguen a sus ojales (Gabriel, 21 dic). Lo mismo que `utileria.preparar_cuadros` con el as de guía, con
    las cuerdas que la escena trae de él (`comedor.cuerda`: «cumbrera», «nudo-a», «lado-poste» y «lado-arbol»). `quieto` es lo
    que da `sin_el_toldo_quieto`."""

    def __init__(self, e, escena: str, quieto: dict):
        from .. import lugares as L
        from .. import utileria as U
        if "cumbrera" not in e.cuerdas:
            raise ValueError(f"{escena}: trae la lona y no la cumbrera, que se mueve con ella (`comedor.cuerda`)")
        self.e, self.quieto, self.l = e, quieto, L.lugar("comedor")
        self.tensor = U._tensor_comedor(self.l)
        self.estaca = next((o.datos for o in self.l.objetos if o.nombre == "estaca"), None)
        # Con el toldo puesto y antes del viento: dónde va cada prusik, a lo largo de su cuerda.
        calma = int(e.fases["viento"][0]) if "viento" in e.fases else len(e.X) - 1
        A, C = self.cuerdas(calma)
        ojales = U.ojales_en(self._ap(calma), calma)
        self.prusiks = None
        if escena not in CON_SUS_PRUSIKS:
            self.prusiks = tuple(_largo_hasta(P, ojales[j][0][0] + lado * U.PRUSIK_DIST) for P, j, lado in ((A, 0, -1), (C, 2, 1)))
        self.quieta = _en_x(next(c.puntos for c in self.l.cuerdas if c.nombre == "cumbrera"), 0.0)

    def _en_medio(self, k: int) -> np.ndarray:
        c = self.e.cuerdas["cumbrera"]
        return _en_x(_sin_nan(c["pos"][min(max(k - int(c["desde"]), 0), len(c["pos"]) - 1)]), 0.0)

    def _suya(self, nombre: str, k: int):
        c = self.e.cuerdas.get(nombre)
        i = k - int(c["desde"]) if c is not None else -1
        return _sin_nan(c["pos"][i]) if c is not None and 0 <= i < len(c["pos"]) else None

    def cuerdas(self, k: int) -> tuple[np.ndarray, np.ndarray]:
        """En el cuadro k, la cuerda del as de guía del árbol A (la del nudo, si la escena no la trae aparte) y la cumbrera entera,
        que sigue de ella hasta el tensor de B."""
        A = self._suya("nudo-a", k)
        A = self.e.cuerda(k) if A is None else A
        C, X = self._suya("cumbrera", k), self.e.cuerda(k)
        if len(X) and np.linalg.norm(X[0] - C[-1]) < 1.0:       # el tensor lo ata la escena
            return A, np.vstack([C, X[1:]])
        con = self.al_tensor(C)
        return A, C if con is None else con

    def al_tensor(self, P) -> np.ndarray | None:
        """La cumbrera `P`, que en el motor llega a la corteza de B, hasta la copia del tensor, y la copia girada hacia ella
        (`utileria.Cumbrera`). None si no llega ahí."""
        from ..utileria import _unitario, catmull_rom_puntos
        T = self.tensor
        if np.linalg.norm(P[-1] - T.centro) > 1.0:
            return None
        P = catmull_rom_puntos(P)
        r = np.linalg.norm(P - T.centro, axis=1)
        i = int(np.flatnonzero(r >= T.largo)[-1])               # el último afuera de la copia
        u = (r[i] - T.largo) / (r[i] - r[i + 1])
        punta = T.centro + T.largo * _unitario(P[i] + u * (P[i + 1] - P[i]) - T.centro)
        return np.vstack([P[:i + 1], T.cuerda(punta)])

    def _ap(self, k: int) -> dict:
        """El cuadro k como lo leen `utileria.lona_en`, `ojales_en` y `prusiks_cuadro`: el toldo ya puesto."""
        A, C = self.cuerdas(k)
        return {"X": {k: A}, "cuerdas": {"cumbrera": {"desde": k, "pos": [C]}}, "deformables": self.e.deformables,
                "fases": {"colocar el toldo": (-1, -1)}}

    def lleva(self, nombre: str, P) -> bool:
        """Si a esa cuerda de la escena la dibuja el toldo."""
        return nombre in ("lado-poste", "lado-arbol") or (nombre == "cumbrera" and self.al_tensor(P) is not None)

    def poner(self, t: dict, k: int, carpeta: Path, hechas: dict) -> None:
        """Le agrega al cuadro k (`t`, el de Blender) la lona, sus ojales y lo que va con ellos."""
        clave = ("toldo", *(np.asarray(P).tobytes() for P in (self.e.deformables["toldo"]["pos"][k], *self.cuerdas(k))),
                 *(P is not None and P.tobytes() for P in (self._suya(n, k) for n in ("lado-poste", "lado-arbol"))))
        if clave not in hechas:
            hechas[clave] = self._cuadro(k, Path(carpeta))
        c = hechas[clave]
        t["toldo"], t["ojales"] = c["toldo"], c["ojales"]
        t["cuerdas"] = t["cuerdas"] + c["cuerdas"]
        t["movimientos"] = {**c["movimientos"], **t.get("movimientos", {})}

    def _cuadro(self, k: int, carpeta: Path) -> dict:
        from .. import utileria as U
        from ..lugares import cuerda_de_algodon
        ap, (A, C) = self._ap(k), self.cuerdas(k)
        ruta = carpeta / f"toldo-{k:05d}.npy"
        np.save(ruta, U.lona_en(ap, k).astype(np.float32))
        ojales = U.ojales_en(ap, k)
        cuerdas, mov = [], {}

        def pone(nombre, P, estilo, cintas, grosor=1.0):
            cuerdas.append(malla(f"{nombre}-{k:05d}", P, 0.0, carpeta, estilo, cintas, grosor, MALLA_TOLDO))
        suya = next((P for n, P, _ in self.e.piezas(k) if n == "cumbrera"), None)
        suya = None if suya is None else self.al_tensor(suya)
        if suya is not None:
            pone("cumbrera", suya, "real", (False, True))
        if self.prusiks is not None:
            a, b = (float(np.interp(s, _largos(P), np.arange(len(P)))) for s, P in zip(self.prusiks, (A, C)))
            for nombre, cordino in U.prusiks_cuadro({**ap, "prusiks": {"a": round(a)}}, k, A, (C, b)):
                cuerdas += U._mallas_prusik(nombre, cordino, carpeta, f"-{k:05d}")
        poste, arbol = self._suya("lado-poste", k), self._suya("lado-arbol", k)
        lados = U._cuerdas_comedor(self.l, ojales, (poste, arbol))
        if poste is not None:
            pone("lado-poste", lados[0].puntos, self.quieto["poste"], (True, True), lados[0].grosor)
        cuelgan = {n: c["P"] for n, c in self.quieto["cuelgan"].items()}
        if arbol is None:                                       # todavía no está, o la escena trae la suya
            cuelgan = {n: P for n, P in cuelgan.items() if not n.startswith("escota-")}
        elif "escota-gruesa" in cuelgan:
            cuelgan.update({n: self._escota(P, ojales[3][0]) for n, P in cuelgan.items() if n.startswith("escota-")})
        else:
            pone("lado-arbol", lados[1].puntos, "real-claro", (True, True), lados[1].grosor)
        if "farol" in cuelgan:
            cuelgan["farol"], baja = self._farol(cuelgan["farol"], self._en_medio(k) - self.quieta)
            mov.update(farol=_traslado(baja), mosqueton=_traslado(baja))
        if "algodon" in cuelgan:
            G, N = ojales[7]
            if G[2] > self.estaca["b"][2]:
                P = cuerda_de_algodon(G, N if N[2] > 0 else -N, self.estaca)[::-1]
                mov["algodon-refuerzo"] = _traslado(P[0] - cuelgan["algodon"][0])
                cuelgan["algodon"] = P
            else:                                               # el toldo está en el suelo
                del cuelgan["algodon"]
                mov["algodon-refuerzo"] = _traslado([0.0, 0.0, ESCONDIDO])
        for n, P in cuelgan.items():
            grosor, cintas = CUELGAN[n]
            pone(n, P, self.quieto["cuelgan"][n]["estilo"], cintas, grosor)
        return {"toldo": str(ruta), "ojales": [{"pos": p.tolist(), "nor": n.tolist()} for p, n in ojales], "cuerdas": cuerdas,
                "movimientos": mov}

    def _escota(self, P, ojal) -> np.ndarray:
        """Las cuerdas de la vuelta de escota con su esquina en `ojal`: giran y se estiran desde el árbol C, donde la vuelta no se
        mueve. Así el nudo no se deforma."""
        from ..utileria import anclas_comedor
        ancla, E = anclas_comedor(self.l)[1], np.asarray(self.quieto["ojales"]["ojal-3"], float)
        a, b = E - ancla, np.asarray(ojal, float) - ancla
        u = np.clip((P - ancla) @ a / (a @ a) / 0.15, 0.0, 1.0)[:, None]
        lleva = ancla + (P - ancla) @ _giro(a, b).T * (np.linalg.norm(b) / np.linalg.norm(a))
        return P + u * u * (3 - 2 * u) * (lleva - P)

    def _farol(self, P, corre) -> tuple[np.ndarray, np.ndarray]:
        """El cordel del farol con la cumbrera corrida `corre` d, y lo que bajan con él el mosquetón y el farol. La cumbrera del
        toldo puesto queda más abajo que la del lugar, y con el viento baja más: el cordel es `CORDEL_CORTO` d más corto, en la
        parte derecha, y el nudo no cambia."""
        abajo = P[:, 2].min() + FAROL_NUDO
        u = np.clip((P[:, 2] - abajo) / (self.quieta[2] - 4.0 - abajo), 0.0, 1.0)[:, None]
        sube = np.array([0.0, 0.0, CORDEL_CORTO])
        return P + corre + (1 - u) * sube, corre + sube


def _largos(P) -> np.ndarray:
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]


def _largo_hasta(P, x: float) -> float:
    """El largo de la cuerda P desde su principio hasta donde pasa más cerca de esa x."""
    return float(_largos(P)[int(np.argmin(np.abs(P[:, 0] - x)))])


def _en_x(P, x: float) -> np.ndarray:
    """El punto de la cumbrera P en esa x."""
    P = P[np.argsort(P[:, 0])]
    return np.array([x, np.interp(x, P[:, 0], P[:, 1]), np.interp(x, P[:, 0], P[:, 2])])


def _traslado(v) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = v
    return M.tolist()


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
    datos["cuadros"] = {"toldo": None}
    quieto = sin_el_toldo_quieto(datos, e, carpeta / "mallas")
    toldo = None if quieto is None else Toldo(e, escena, quieto)
    for o in datos["objetos"]:
        if o["nombre"] in telas[0]:
            o["cuello"] = telas[0][o["nombre"]]
    for i, (k, toma) in enumerate(cuadros):
        c = tomas[toma]
        t = {"k": int(k), "toma": toma, "titulo": "", "salida": str(salida / f"f{i:05d}.png"),
             "cuerdas": cuadros_de(e, k, carpeta / "mallas-cuadros", estilo, hechas, CHICOTES.get(escena, ()), toldo),
             "camara": {"pos": camara[i, :3].tolist(), "mira": camara[i, 3:].tolist(),
                        "fov": float(c["fov"])}}
        if e.movimientos:
            t["movimientos"] = {n: np.asarray(M[k], float).tolist() for n, M in e.movimientos.items()}
        if telas[i]:
            t["telas"] = telas[i]
        if toldo is not None:
            toldo.poner(t, k, carpeta / "mallas-cuadros", hechas)
        trabajos.append(t)
    datos["cuadros"]["trabajos"] = trabajos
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
