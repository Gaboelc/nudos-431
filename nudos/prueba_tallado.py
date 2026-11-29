"""La página de prueba de los amarres tallados: una hoja por amarre, con dos columnas, «Hoy» y
«Tallado», cada una con el terminado por delante y por detrás y dos pasos (el de las vueltas y el
de los ahorcados), para revisarla impresa en papel, en color y en gris. En la hoja del amarre
cuadrado van arriba las fotos del amarre real de Gabriel.

`python -m nudos prueba-tallado [slug ...] [--hoy <carpeta>] [--tallado <carpeta>]` lee de cada
carpeta `terminado-frente.png`, `terminado-reverso.png` y los dos pasos (PASOS), como los deja
`python -m nudos imprimir` en build/<slug>/impresion/ o `referencia` en <carpeta>/<slug>/impresion/:
cada carpeta puede ser build/, una de `referencia` o la de impresión de un solo nudo (por omisión,
build/ en las dos). Sin slugs, los cuatro amarres. Las fotos son entradas/t15e/amarre-cuadrado-*.jpg
(en un worktree, NUDOS_ENTRADAS). Deja en revision/tallado/ (fuera de git, porque lleva fotos)
tallado-color.pdf y tallado-gris.pdf.

Sirve también para comparar otro cambio de un amarre: `--pasos 4,5` elige los pasos, `--nuevo`
nombra la columna de la derecha (por omisión, «Tallado»), `--pregunta` dice qué mirar y
`--carpeta` dónde dejar la página. Así se armó la de los ahorcados apilados sobre el firme
(28 nov).
"""
from __future__ import annotations

import html
import os
from pathlib import Path

from PIL import Image, ImageOps

from . import BUILD, RAIZ
from .mejoras import _pdf

DESTINO = RAIZ / "revision" / "tallado"
HOY = BUILD
AMARRES = ("amarre-cuadrado", "amarre-diagonal", "amarre-redondo", "amarre-tripode")
CON_FOTOS = "amarre-cuadrado"
FOTOS = tuple(Path(os.environ.get("NUDOS_ENTRADAS", RAIZ / "entradas")) / "t15e" / f"amarre-cuadrado-{n}.jpg" for n in (1, 2, 3, 4))
PASOS = {"amarre-diagonal": (4, 6)}     # el de las vueltas y el de los ahorcados; los demás, 3 y 5
NUEVO = "Tallado"                       # la columna de la derecha
ANCHO_MM = 44.0     # cada foto y cada imagen: cuatro fotos en una fila y dos imágenes por columna

ESTILO = f"""<style>
.fotos, .imgs {{ display: grid; grid-template-columns: repeat(4, {ANCHO_MM}mm); gap: 2mm 4mm; }}
.fotos img {{ width: {ANCHO_MM}mm; height: {ANCHO_MM * 4 / 3:.2f}mm; object-fit: cover; }}
.columnas {{ display: grid; grid-template-columns: repeat(2, 92mm); gap: 6mm; margin-top: 4mm; }}
.columnas h2 {{ font-size: 11pt; margin: 0 0 2mm; }}
.imgs {{ grid-template-columns: repeat(2, {ANCHO_MM}mm); }}
.imgs img {{ width: {ANCHO_MM}mm; height: {ANCHO_MM * 64 / 58:.2f}mm; }}
</style>"""


def imagenes(slug: str = CON_FOTOS, pasos=None) -> tuple[tuple[str, str], ...]:
    """Las imágenes de cada columna, con su leyenda: el terminado por delante y por detrás, y los
    pasos de las vueltas y de los ahorcados (o los de `pasos`)."""
    pasos = PASOS.get(slug, (3, 5)) if not pasos else pasos
    return (("terminado-frente", "Terminado, de frente"), ("terminado-reverso", "Terminado, por detrás"),
            *((f"paso-{a}", f"Paso {a}") for a in pasos))


IMAGENES = imagenes()


def impresion(origen: Path, slug: str) -> Path:
    """La carpeta con las imágenes de impresión del nudo: <origen>/<slug>/impresion (build/ o una
    referencia), <origen>/<slug>, o el mismo origen si ya es la de impresión."""
    for carpeta in (Path(origen) / slug / "impresion", Path(origen) / slug):
        if carpeta.is_dir():
            return carpeta
    return Path(origen)


def _nombre(slug: str) -> str:
    """El nombre del nudo, de su especificación (si no se puede leer, del slug)."""
    try:
        from .spec import cargar
        return cargar(slug).nombre
    except Exception:  # noqa: BLE001  (la página se arma igual)
        return slug.replace("-", " ").capitalize()


def _preparar(ruta: Path, carpeta: Path, gris: bool, nombre: str) -> str:
    """La dirección de la imagen para el documento; en gris, una copia en carpeta/gris/."""
    if not ruta.is_file():
        raise FileNotFoundError(f"falta {ruta}")
    if not gris:
        return ruta.resolve().as_uri()
    destino = carpeta / "gris" / f"{nombre}.png"
    destino.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(ruta) as im:
        ImageOps.grayscale(im).save(destino)
    return destino.resolve().as_uri()


def hoja(hoy: Path, tallado: Path, carpeta: Path, gris: bool, fotos=FOTOS, slug: str = CON_FOTOS,
         pasos=None, nuevo: str = NUEVO, pregunta: str | None = None) -> str:
    """El HTML de la hoja de un amarre, en color o en gris (las copias en gris se escriben en
    carpeta/gris/). Las fotos van solo en la del amarre cuadrado. La columna de la derecha se
    llama `nuevo`, y `pregunta`, si se da, dice qué mirar."""
    fotos = tuple(fotos) if slug == CON_FOTOS else ()
    fotos_html = "".join(
        f'<figure><img src="{_preparar(Path(f), carpeta, gris, f"foto-{i}")}">'
        f'<figcaption>Amarre real<span>{html.escape(Path(f).name)}</span></figcaption></figure>'
        for i, f in enumerate(fotos, 1))
    columnas = ""
    for clave, titulo, origen in (("hoy", "Hoy", hoy), ("tallado", nuevo, tallado)):
        de = impresion(origen, slug)
        celdas = "".join(
            f'<figure><img src="{_preparar(de / f"{n}.png", carpeta, gris, f"{slug}-{clave}-{n}")}">'
            f'<figcaption>{t}</figcaption></figure>' for n, t in imagenes(slug, pasos))
        columnas += f'<div><h2>{html.escape(titulo)}</h2><div class="imgs">{celdas}</div></div>'
    modo = "escala de grises" if gris else "color"
    derecha = "el tallado" if nuevo == NUEVO else f"«{html.escape(nuevo)}»"
    if fotos:
        intro = ("Arriba, el amarre real. Abajo, a la izquierda, el del libro como sale hoy y, a la "
                 f"derecha, {derecha}.")
        pregunta = pregunta or "¿Se ve tan apretado como el real?"
    else:
        intro = f"A la izquierda, el del libro como sale hoy y, a la derecha, {derecha}."
        pregunta = pregunta or "¿Se ve apretado, sin lazos sueltos?"
    titulo = "tallado" if nuevo == NUEVO else html.escape(nuevo.lower())
    return (f'<section class="hoja"><header><h1>{html.escape(_nombre(slug))}, {titulo} · {modo}</h1>'
            f'<p>{intro} Las imágenes van al 76 % ({ANCHO_MM:g} mm de ancho en vez de 58); la línea '
            f'mide 50 mm. {pregunta} ¿Se sigue viendo qué tramo va encima en cada cruce?</p>'
            f'<div class="regla"></div></header>'
            f'<div class="fotos">{fotos_html}</div><div class="columnas">{columnas}</div></section>')


def pagina(hoy: Path = HOY, tallado: Path | None = None, carpeta: Path = DESTINO,
           fotos=FOTOS, pdf: bool = True, slugs=(CON_FOTOS,), pasos=None, nuevo: str = NUEVO,
           pregunta: str | None = None) -> list[Path]:
    """Escribe carpeta/tallado-color.pdf y tallado-gris.pdf, con una hoja por amarre de `slugs` (o,
    con pdf=False, solo los .html)."""
    tallado = hoy if tallado is None else tallado
    carpeta.mkdir(parents=True, exist_ok=True)
    salidas = []
    for gris in (False, True):
        nombre = "tallado-gris" if gris else "tallado-color"
        cuerpo = ESTILO + "\n".join(hoja(hoy, tallado, carpeta, gris, fotos, s, pasos, nuevo, pregunta)
                                    for s in slugs)
        if pdf:
            salidas.append(_pdf(cuerpo, carpeta, nombre))
        else:
            ruta = carpeta / f"{nombre}.html"
            ruta.write_text(cuerpo, encoding="utf-8")
            salidas.append(ruta)
    return salidas
