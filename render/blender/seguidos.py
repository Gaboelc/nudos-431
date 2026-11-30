"""Los cuadros seguidos de un video, para render/blender/video.py y render/blender/utileria.py: cómo se esperan mientras
Python los prepara (nudos/armado.py)."""
from __future__ import annotations

import json
import os
import time

ESPERA_MALLA = 900.0   # s: lo más que se espera la malla de un cuadro


def esperar(ruta: str) -> None:
    t0 = time.time()
    while not os.path.exists(ruta):
        if time.time() - t0 > ESPERA_MALLA:
            raise RuntimeError(f"no llegó la malla {ruta}")
        time.sleep(0.02)


class Trabajos:
    """Los cuadros de un lote, en orden. Cada elemento de la lista es un cuadro o una tanda que todavía se prepara:
    {"tanda": el .json con sus cuadros, "cuantos": cuántos son}, que aparece cuando ya están sus mallas."""

    def __init__(self, lista: list):
        self.donde = [(t, i) for t in lista for i in range(t.get("cuantos", 1))]
        self.ruta, self.tanda = None, []

    def __len__(self) -> int:
        return len(self.donde)

    def __getitem__(self, k: int) -> dict:
        t, i = self.donde[k]
        if "tanda" not in t:
            return t
        if t["tanda"] != self.ruta:
            esperar(t["tanda"])
            with open(t["tanda"], encoding="utf-8") as f:
                self.ruta, self.tanda = t["tanda"], json.load(f)
        return self.tanda[i]
