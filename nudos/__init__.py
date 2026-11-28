"""Libro de nudos del Grupo 431: de la especificación de cada nudo a sus modelos."""
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SPECS = RAIZ / "specs"
BUILD = RAIZ / "build"

# Dirección del sitio. Va impresa en los QR, así que no cambia nunca.
URL_BASE = "https://gaboelc.github.io/nudos-431/"

# Cuándo empezó este proceso a importar nudos, en ns. El caché de los modelos (nudos/cache.py) no
# confía en el código si algún archivo cambió después: lo que está en memoria puede ser de antes.
INICIO = time.time_ns()
