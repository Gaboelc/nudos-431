"""El toldo del as de guía en las escenas de los 33 del comedor que no son la del ojal: la cumbrera, la vuelta de escota y el
prusik.

El toldo, su cumbrera, el as de guía del árbol A y las cuerdas de los lados salen de la «En la práctica» del as de guía, como
quedó guardada (`video.practica`): no se vuelven a calcular. Cada escena dice qué cuadro de ella va en cada uno de los suyos
(`Piloto.cuadros`) y los lleva en su pieza: las cuerdas en `cuerdas` y la lona en `deformables`, como en la del as de guía
(`ConToldo`), para que el dibujo la mueva.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .pieza import Escena33

LADOS = {"lado-poste": 1, "lado-arbol": 3}       # la cuerda de cada lado y el ojal de donde sale


@dataclass
class ConToldo(Escena33):
    """Una escena con telas que se mueven: `deformables`, como los de `practica.Practica` (`pos`, `idx`, `uv` y `ojales`)."""
    deformables: dict = field(default_factory=dict)

    def extra(self, escena: str) -> dict:
        return {**super().extra(escena), "deformables": self.deformables}


def piloto() -> dict:
    """La «En la práctica» guardada del as de guía."""
    from pathlib import Path
    from ..prueba_falla import cargar
    from ..video import carpeta_cuadros
    return cargar("practica", Path(carpeta_cuadros("as-de-guia")))["aplicacion"]


def antes_del_viento(ap: dict) -> int:
    """El cuadro del as de guía con el toldo puesto y tenso, antes de que sople."""
    return int(ap["fases"]["viento"][0])


def lona(ap: dict, pos: list) -> dict:
    """La tela de la escena, con su forma `pos` en cada cuadro."""
    t = ap["deformables"]["toldo"]
    return {"toldo": {"pos": pos, "idx": t["idx"], "uv": t["uv"], "ojales": t["ojales"]}}


def cuerda(ap: dict, nombre: str, ks) -> np.ndarray:
    """Una de las cuerdas del as de guía («nudo-a», la de su nudo) en los cuadros `ks` de su escena."""
    c = None if nombre == "nudo-a" else ap["cuerdas"][nombre]
    hechas: dict = {}
    for k in ks:
        if k not in hechas:
            hechas[k] = np.asarray(ap["X"][k] if c is None else c["pos"][k - int(c["desde"])], np.float32)
    return np.stack([hechas[k] for k in ks])


def objetos(cuadros: list) -> list[dict]:
    """Lo quieto del comedor para la previa sencilla: los árboles A, B y C y el poste, en cada uno de los `cuadros`."""
    from .. import lugares as L
    from .previa import MADERA
    l, quieto = L.lugar("comedor"), np.repeat(np.eye(4)[None], len(cuadros), axis=0)
    out = []
    for nombre in ("arbol-a", "arbol-b", "arbol-c", "poste"):
        o = l.objeto(nombre).datos
        x, y = (float(v) for v in o["en"][:2])
        out.append({"tipo": "cilindro", "a": [x, y, 0.0], "b": [x, y, float(o.get("alto", 400.0))], "r": float(o["r"]),
                    "color": MADERA, "matriz": quieto})
    return out
