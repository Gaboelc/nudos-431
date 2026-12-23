"""La tela movida (`pieza.py`), junto con el dibujo de su escena. Va aparte de la pieza: un cambio aquí no la vuelve a mover.
Después de juntarla, el lote se dibuja como siempre (`escenas33.dibujo.dibujar`), que ve si trae telas."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .pieza import TELAS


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
