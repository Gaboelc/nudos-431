import pickle
import sys
from pathlib import Path

import nudos

from .pieza import pieza

if __name__ == "__main__":
    print(nudos.__file__, flush=True)
    escena, guardada, carpeta = sys.argv[1:]
    e = pickle.loads(Path(guardada).read_bytes())
    # Solo lo que usa la tela: una escena entera ocupa más de 1 GB mientras el motor corre.
    e.X, e.cuerdas = [None] * len(e.X), {k: c for k, c in e.cuerdas.items() if k == "linea"}
    pieza(escena, e, Path(carpeta), aviso=lambda *a, **k: print(*a, **{**k, "flush": True}))
