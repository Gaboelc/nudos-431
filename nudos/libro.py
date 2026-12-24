"""El libro impreso (fase 6), entero y en un solo PDF: la portada, la seguridad, el índice, «Cómo
leer una ficha», el glosario, las 36 fichas, los anexos y el colofón.

Lo arma Edge, como la ficha, en un solo documento: cada parte lleva sus estilos encerrados con
@scope, porque los de la ficha y los del material inicial usan los mismos nombres. Lo
imprime con etiquetas de accesibilidad y marcadores (Gabriel, 1 dic: «Sí, así»). El texto
corrido parte palabras con el diccionario de español que el mismo Edge bajó a su perfil
(hyph-es.hyb), copiado a un perfil propio; las fichas no parten palabras («Sí, solo ahí»).

Antes de dar el PDF por bueno se comprueba que:
- nada se sale de su página y todas las imágenes cargaron;
- ningún término propio de una sección aparece fuera de los anexos;
- cada página lleva impreso el número que le toca, el que usan el índice y los anexos;
- cada ficha es de un nudo de publicados.txt, así que su QR abre una dirección que no cambia;
- el PDF tiene las páginas que el índice cuenta, sus etiquetas, su idioma y sus marcadores, y
  solo las fuentes del libro, incrustadas (ninguna de Windows).

Lo que pide la imprenta (D8) va en config/libro.yaml, y la edición, su fecha y el registro de
cambios, en CHANGELOG.md.
"""
from __future__ import annotations

import base64
import html
import os
import re
import shutil
import tempfile
import unicodedata
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import yaml
from PIL import Image

from . import BUILD, RAIZ, URL_BASE
from .estado import leer_edicion
from .exportar import SITIO, rellenar
from .ficha import LIBRO, POR_DETRAS, html_comprobado, html_ficha, terminos_encontrados, texto_visible
from .spec import Spec, cargar

VOCABULARIO = RAIZ / "config" / "vocabulario.txt"
GLOSARIO = LIBRO / "glosario.yaml"
CAMBIOS = RAIZ / "CHANGELOG.md"
CONFIG = RAIZ / "config" / "libro.yaml"
PUBLICADOS = RAIZ / "publicados.txt"
CARTA_MM = (215.9, 279.4)
# El nudo que se usa de ejemplo en la portada y en «Cómo leer una ficha».
EJEMPLO = "as-de-guia"
# La portada (Gabriel, 2 dic: la D2): la cuerda que dibuja los distintivos de las secciones, que
# dibuja Blender aparte (python -m nudos portada, nudos/portada.py) y aquí se pone sobre el azul.
PORTADA = BUILD / "libro" / "portada"
# El orden de las fichas en el libro: por familia, de la más sencilla a la que pide más; dentro
# de cada familia, el orden de config/edicion-1.yaml.
FAMILIAS = ("De tope", "De unión", "De ligadura", "Gazas", "De acortamiento", "De sujeción",
            "Amarres", "Decorativos", "Cuidado de la cuerda")
# Las páginas del material inicial, en orden. Son cinco, impares, para que cada ficha empiece en
# una página izquierda y su pliego se vea entero con el libro abierto (D2).
PAGINAS_INICIO = ("portada", "seguridad", "indice", "como-leer", "glosario")
# Las fuentes que puede llevar el PDF: las del libro, nunca una de Windows.
FUENTES_DEL_LIBRO = ("Literata", "IBMPlexMono", "BigShouldersDisplay")
# Dónde guardan Edge y Chrome los diccionarios de partición que bajan solos.
DATOS_PARTICION = (Path("Microsoft") / "Edge" / "User Data" / "hyphen-data",
                   Path("Google") / "Chrome" / "User Data" / "hyphen-data")
# Las partes de la ficha que «Cómo leer una ficha» señala, con su número: (página, selector,
# dónde va el número, qué es). La página 0 es la izquierda del pliego. El número va en la esquina
# de arriba del elemento («izq» o «der») o a media altura de su borde («izq-medio», «der-medio»),
# para que los que quedan cerca no se tapen entre sí ni tapen el número del paso o los sellos.
PARTES = (
    (0, "h1", "izq-medio", "El nombre del nudo y, debajo, los otros nombres con que lo puedes oír."),
    (0, ".hechos > div:last-child", "der-medio",
     "La familia, cuántos pasos tiene y su número en el Ashley Book of Knots (ABOK), el libro que "
     "reúne los nudos conocidos."),
    (0, ".intro > div:first-child h2", "izq-medio",
     "Para qué sirve, qué cuerda necesitas y cómo leer las imágenes."),
    (0, ".qr", "izq", "El código QR: ábrelo con la cámara del teléfono y ves el nudo en 3D, que "
                      "puedes girar para mirarlo desde cualquier lado."),
    (0, ".paso .img", "der", "Cada paso, con su número, su imagen y lo que haces. En ámbar está el "
                             "tramo que mueves en ese paso."),
    (1, ".error .imgs", "der", "El error más común, junto al paso bien hecho, y lo que pasa si "
                                    "lo cometes."),
    (1, ".terminado figcaption .t", "der-medio", "El nudo terminado, por delante y por detrás, para "
                                        "compararlo con el tuyo."),
    (1, ".verif h2", "der-medio", "Revisa tu nudo: lo que tienes que ver en él para saber que quedó bien."),
    (1, ".detalles h2", "izq-medio", "Los cuidados al usarlo y otros nudos que sirven para algo parecido."),
    (1, ".seguridad", "izq-medio", "Seguridad, cuando el nudo la necesita. Léela siempre antes de usarlo."),
)


class LibroError(Exception):
    """El libro no se puede armar así."""


# --------------------------------------------------------------------------
# La edición y lo que pide la imprenta
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Edicion:
    nombre: str
    fecha: str
    cambios: tuple[str, ...]


def leer_ediciones(ruta: Path = CAMBIOS) -> list[Edicion]:
    """Las ediciones de CHANGELOG.md, la más nueva primero: «## Edición 1 · fecha» y su lista."""
    out = []
    for parte in re.split(r"^## ", ruta.read_text(encoding="utf-8"), flags=re.M)[1:]:
        titulo, _, cuerpo = parte.partition("\n")
        nombre, _, fecha = (t.strip() for t in titulo.partition("·"))
        cambios = tuple(" ".join(c.split()) for c in re.split(r"^- ", cuerpo, flags=re.M)[1:])
        if not (nombre and fecha and cambios):
            raise LibroError(f"{ruta.name}: «{titulo.strip()}» necesita su número, su fecha (## Edición 1 · "
                             "diciembre de 2026) y una lista de cambios")
        out.append(Edicion(nombre, fecha, cambios))
    if not out:
        raise LibroError(f"{ruta.name} no tiene ninguna edición")
    return out


@dataclass(frozen=True)
class Imprenta:
    sangrado: float   # mm
    resorte: float    # mm


def leer_imprenta(ruta: Path = CONFIG) -> Imprenta:
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))["imprenta"]
    if (datos["color"], datos["formato"]) != ("sRGB", "PDF"):
        raise LibroError(f"{ruta.name}: el libro solo sabe salir en sRGB y en PDF común, y pide "
                         f"{datos['color']} y {datos['formato']}. Para otro hay que programar la conversión "
                         "después de imprimir, con el perfil .icc de la imprenta.")
    sangrado, resorte = float(datos["sangrado_mm"]), float(datos["resorte_mm"])
    if not 0 <= sangrado <= 10 or not 12 <= resorte <= 25:
        raise LibroError(f"{ruta.name}: el sangrado va de 0 a 10 mm y el margen del resorte, de 12 a 25 mm")
    return Imprenta(sangrado, resorte)


# --------------------------------------------------------------------------
# El vocabulario y el glosario
# --------------------------------------------------------------------------
def normal(texto: str) -> str:
    """Sin tildes y en minúsculas, para comparar palabras."""
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c)).casefold()


def leer_vocabulario(ruta: Path = VOCABULARIO) -> dict[str, tuple[str, ...]]:
    """{término: (término, otras formas…)}, en el orden del archivo."""
    out: dict[str, tuple[str, ...]] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if linea:
            formas = tuple(f.strip() for f in linea.split("|") if f.strip())
            out[formas[0]] = formas
    return out


@dataclass(frozen=True)
class Entrada:
    termino: str
    definicion: str
    etiqueta: str | None = None   # el nombre que lleva en las imágenes de las fichas


def leer_glosario(ruta: Path = GLOSARIO) -> list[Entrada]:
    with open(ruta, encoding="utf-8") as f:
        return [Entrada(e["termino"], " ".join(e["definicion"].split()), e.get("etiqueta"))
                for e in yaml.safe_load(f)]


def terminos_en(texto: str, vocabulario: dict[str, tuple[str, ...]]) -> set[str]:
    """Los términos del vocabulario que aparecen en el texto, en cualquiera de sus formas y
    como palabra completa."""
    t = normal(texto)
    return {termino for termino, formas in vocabulario.items()
            if any(re.search(rf"(?<!\w){re.escape(normal(f))}(?!\w)", t) for f in formas)}


def texto_de_ficha(s: Spec) -> str:
    """Todo lo que se lee en la ficha de un nudo, sin construirlo: su texto, el de la plantilla
    y el de «Por detrás»."""
    partes = [s.nombre, s.familia, *s.otros_nombres, s.usos or "", s.materiales or "",
              s.seguridad or "", *s.verificacion, *s.precauciones]
    partes += [f"{p.titulo} {p.texto}" for p in s.pasos]
    partes += [f"{a.nudo} {a.cuando}" for a in s.alternativas]
    if s.error is not None:
        partes += [s.error.titulo, s.error.texto]
        partes += [f"{o.titulo} {o.texto}" for o in s.error.otros]
    partes.append(POR_DETRAS.get(s.anfitrion and s.anfitrion.tipo, ""))
    partes.append(texto_visible((LIBRO / "ficha.html").read_text(encoding="utf-8")))
    return "\n".join(partes)


# --------------------------------------------------------------------------
# El orden y las páginas
# --------------------------------------------------------------------------
def nudos_del_libro() -> list[Spec]:
    """Las especificaciones de la edición, en el orden del libro."""
    slugs = [s for tanda in leer_edicion().values() for s in tanda]
    specs = [cargar(s) for s in slugs]
    sin_familia = sorted({s.familia for s in specs} - set(FAMILIAS))
    if sin_familia:
        raise LibroError("Familias que el libro no sabe dónde poner (nudos/libro.py, FAMILIAS): "
                         + ", ".join(sin_familia))
    return sorted(specs, key=lambda s: (FAMILIAS.index(s.familia), slugs.index(s.slug)))


def paginas(specs: list[Spec]) -> dict[str, int]:
    """La página donde empieza el pliego de cada ficha: la primera, justo después del
    material inicial, y dos páginas por ficha."""
    primera = len(PAGINAS_INICIO) + 1
    return {s.slug: primera + 2 * k for k, s in enumerate(specs)}


def clave_alfabetica(texto: str) -> tuple:
    """Orden alfabético en español: sin importar tildes ni mayúsculas, con la ñ después de la n."""
    t = unicodedata.normalize("NFC", texto.casefold()).replace("ñ", "n￿")
    return (normal(t), t)


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------
def _entrada_indice(nombre: str, pagina: int, ver: str | None = None) -> str:
    esc = html.escape
    nombre_html = esc(nombre) if ver is None else f'<span class="otro">{esc(nombre)}</span>, mira {esc(ver)}'
    return (f'<li><span class="n">{nombre_html}</span><span class="puntos"></span>'
            f'<span class="p">{pagina}</span></li>')


def indice_por_familia(specs: list[Spec], pags: dict[str, int]) -> str:
    out = []
    for familia in FAMILIAS:
        de_esta = [s for s in specs if s.familia == familia]
        if de_esta:
            out.append(f'<h3>{html.escape(familia)}</h3><ul>'
                       + "".join(_entrada_indice(s.nombre, pags[s.slug]) for s in de_esta)
                       + "</ul>")
    return "\n".join(out)


def indice_alfabetico(specs: list[Spec], pags: dict[str, int]) -> str:
    filas = [(s.nombre, pags[s.slug], None) for s in specs]
    filas += [(otro[:1].upper() + otro[1:], pags[s.slug], s.nombre)
              for s in specs for otro in s.otros_nombres]
    filas.sort(key=lambda f: clave_alfabetica(f[0]))
    return "<ul>" + "".join(_entrada_indice(*f) for f in filas) + "</ul>"


def html_glosario(entradas: list[Entrada]) -> str:
    esc = html.escape
    out = []
    for e in sorted(entradas, key=lambda e: clave_alfabetica(e.termino)):
        etiqueta = ("" if e.etiqueta is None else
                    f' <span class="etiqueta">En las imágenes: {esc(e.etiqueta)}</span>')
        out.append(f'<div class="termino"><dt>{esc(e.termino[:1].upper() + e.termino[1:])}</dt>'
                   f'<dd>{esc(e.definicion)}{etiqueta}</dd></div>')
    return "\n".join(out)


def html_inicio(specs: list[Spec], ejemplo: dict, portada, sangrado: float = 0.0) -> str:
    """El material inicial en HTML. «ejemplo» trae las capturas del pliego del nudo de ejemplo
    ({"paginas": [ruta, ruta], "partes": [(x, y) o None, …]}, en fracciones de la página).
    «portada»: el PNG de la cuerda de la portada y su región en mm."""
    esc = html.escape
    pags = paginas(specs)
    ej = next((s for s in specs if s.slug == EJEMPLO), None) or cargar(EJEMPLO)
    llamadas = ["", ""]
    explicaciones = []
    n = 0
    for (pagina, _, donde, texto), lugar in zip(PARTES, ejemplo["partes"]):
        if lugar is None:   # el nudo de ejemplo no tiene esa parte
            continue
        n += 1
        x, y = lugar
        llamadas[pagina] += (f'<span class="llamada en-{donde}" style="left: {100 * x:.2f}%; '
                             f'top: {100 * y:.2f}%">{n}</span>')
        explicaciones.append(f'<li><span class="num">{n}</span>{esc(texto)}</li>')
    logo = "data:image/svg+xml;base64," + base64.b64encode((LIBRO / "logo-431.svg").read_bytes()).decode("ascii")
    css = "\n".join((LIBRO / n).read_text(encoding="utf-8") for n in ("base.css", "inicio.css"))
    plantilla = (LIBRO / "inicio.html").read_text(encoding="utf-8").replace("{{css}}", css)
    folios = {f"folio_{k}": str(k) for k in range(1, len(PAGINAS_INICIO) + 1)}
    return rellenar(plantilla, {
        "fuentes": (SITIO / "vendor" / "fuentes").as_uri(),
        "logo": logo,
        "edicion": esc(leer_ediciones()[0].nombre),
        "cuerda": Path(portada[0]).as_uri(),
        "cuerda_pos": "left: {:.2f}mm; top: {:.2f}mm; width: {:.2f}mm; height: {:.2f}mm".format(
            *con_sangrado(portada[1], sangrado)),
        "nudos": str(len(specs)),
        "indice_familias": indice_por_familia(specs, pags),
        "indice_az": indice_alfabetico(specs, pags),
        "ejemplo": esc(ej.nombre),
        "ejemplo_pagina": str(pags.get(EJEMPLO, "")),
        "ejemplo_1": Path(ejemplo["paginas"][0]).as_uri(),
        "ejemplo_2": Path(ejemplo["paginas"][1]).as_uri(),
        "llamadas_1": llamadas[0],
        "llamadas_2": llamadas[1],
        "explicaciones": "\n".join(explicaciones),
        "glosario": html_glosario(leer_glosario()),
        **folios,
    })


# --------------------------------------------------------------------------
# Edge con partición de palabras
# --------------------------------------------------------------------------
def datos_particion() -> Path:
    """La carpeta de diccionarios de partición más nueva que tenga el español."""
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    candidatas = [v for d in DATOS_PARTICION if (base / d).is_dir()
                  for v in (base / d).iterdir() if (v / "hyph-es.hyb").is_file()]
    if not candidatas:
        raise LibroError("No encuentro el diccionario de partición de español de Edge "
                         f"(hyph-es.hyb en {base / DATOS_PARTICION[0]}). Abre Edge una vez, con "
                         "red: lo baja solo.")
    return max(candidatas, key=lambda v: tuple(int(x) for x in re.findall(r"\d+", v.name)))


@contextmanager
def edge_con_particion():
    """Edge sin interfaz, con un perfil propio que tiene el diccionario de español. Da el
    contexto del navegador y la versión del diccionario."""
    from playwright.sync_api import Error as PwError, sync_playwright
    datos = datos_particion()
    with tempfile.TemporaryDirectory(prefix="nudos-libro-") as perfil, sync_playwright() as p:
        shutil.copytree(datos, Path(perfil) / "hyphen-data" / datos.name)
        intentos = ([{"executable_path": os.environ["NUDOS_CHROME"]}] if os.environ.get("NUDOS_CHROME")
                    else []) + [{"channel": "msedge"}, {"channel": "chrome"}]
        for opciones in intentos:
            try:
                ctx = p.chromium.launch_persistent_context(
                    perfil, ignore_default_args=["--disable-component-update"],
                    device_scale_factor=300 / 96, **opciones)   # las capturas, a 300 ppp
                break
            except PwError:
                continue
        else:
            raise LibroError("No encuentro Edge. Define NUDOS_CHROME con la ruta de msedge.exe.")
        try:
            yield ctx, datos.name
        finally:
            ctx.close()


# --------------------------------------------------------------------------
# La portada
# --------------------------------------------------------------------------
def cuerda_de_portada(carpeta: Path = PORTADA) -> tuple[Path, list[float]]:
    """El PNG de la cuerda de la portada y la región de la página que ocupa (x, y, ancho y alto,
    en mm), del lote con que la dibujó Blender."""
    png, lote = carpeta / "portada-cuerda.png", carpeta / "lote.json"
    if not png.exists() or not lote.exists():
        raise LibroError(f"Falta la cuerda de la portada ({png}). Dibújala con: python -m nudos portada")
    import json
    datos = json.loads(lote.read_text(encoding="utf-8"))
    if Path(datos.get("final", "")).name != png.name:
        raise LibroError("La última corrida de la portada fue la prueba chica. Dibuja la entera con: "
                         "python -m nudos portada")
    with Image.open(png) as im:
        if im.size != (datos["ancho"], datos["alto"]):
            raise LibroError(f"La cuerda de la portada no mide lo que dice su lote. Vuelve a dibujarla con: "
                             "python -m nudos portada")
    return png, datos["region"]


# --------------------------------------------------------------------------
# El ejemplo de «Cómo leer una ficha»
# --------------------------------------------------------------------------
def con_sangrado(region: list[float], sangrado: float) -> list[float]:
    """La región de la cuerda en una portada con sangrado: se corre con todo lo demás, y si entra por
    el borde izquierdo, crece hacia ese lado, sin deformarse, para que el corte no la deje corta."""
    x, y, ancho, alto = region
    crece = 1 + sangrado / ancho if x <= 0 else 1.0
    return [x + sangrado - ancho * (crece - 1), y + sangrado - alto * (crece - 1) / 2, ancho * crece, alto * crece]


def capturar_ejemplo(ctx, carpeta: Path, impresion: Path, folio: int | None = None) -> dict:
    """Las dos páginas de la ficha del nudo de ejemplo, a 300 ppp de su tamaño real, y dónde
    queda cada parte que se señala, en fracciones. «impresion» es la carpeta de sus imágenes."""
    from .construir import construir
    modelo = construir(cargar(EJEMPLO))
    origen = carpeta / "ejemplo-ficha.html"
    origen.write_text(html_ficha(modelo, impresion.as_uri(), folio), encoding="utf-8")
    pagina = ctx.new_page()
    try:
        pagina.goto(origen.as_uri(), wait_until="load")
        pagina.evaluate("document.fonts.ready.then(() => true)")
        sin_cargar = pagina.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth)"
                                     ".map(i => i.getAttribute('src'))")
        if sin_cargar:
            raise LibroError(f"Faltan las imágenes del ejemplo ({EJEMPLO}). Corre primero: "
                             f"python -m nudos imprimir {EJEMPLO}")
        partes = pagina.evaluate("""(partes) => {
            const pags = [...document.querySelectorAll('.pagina')];
            return partes.map(([k, sel, donde]) => {
                const e = pags[k].querySelector(sel);
                if (!e) return null;
                const p = pags[k].getBoundingClientRect(), r = e.getBoundingClientRect();
                const x = donde.startsWith('der') ? r.right : r.left;
                const y = donde.endsWith('medio') ? (r.top + r.bottom) / 2 : r.top;
                return [(x - p.left) / p.width, (y - p.top) / p.height];
            });
        }""", [[k, sel, donde] for k, sel, donde, _ in PARTES])
        rutas = []
        for k, loc in enumerate(pagina.locator(".pagina").all()):
            ruta = carpeta / f"ejemplo-{k + 1}.png"
            loc.screenshot(path=str(ruta))
            rutas.append(ruta)
    finally:
        pagina.close()
    return {"paginas": rutas, "partes": partes}


# --------------------------------------------------------------------------
# El PDF y sus comprobaciones
# --------------------------------------------------------------------------
def revisar_pdf(ruta: Path, paginas_esperadas: int) -> list[str]:
    """Lo que le falta o le sobra al PDF del libro."""
    import pikepdf
    problemas = []
    with pikepdf.open(ruta) as pdf:
        if len(pdf.pages) != paginas_esperadas:
            problemas.append(f"tiene {len(pdf.pages)} páginas y el índice cuenta {paginas_esperadas}")
        raiz = pdf.Root
        if "/StructTreeRoot" not in raiz:
            problemas.append("no tiene etiquetas de accesibilidad")
        if "/Outlines" not in raiz:
            problemas.append("no tiene marcadores")
        if str(raiz.get("/Lang", "")) != "es":
            problemas.append("no dice que está en español")
        for nombre, embebida in fuentes_pdf(pdf):
            if not embebida:
                problemas.append(f"la fuente {nombre} no está incrustada")
            if not nombre.split("+")[-1].replace("-", "").startswith(FUENTES_DEL_LIBRO):
                problemas.append(f"lleva la fuente {nombre}, que no es del libro")
    return problemas


def fuentes_pdf(pdf) -> set[tuple[str, bool]]:
    """(nombre, si va incrustada) de cada fuente que usan las páginas. Una fuente Type3 es una
    letra que el navegador dibujó él mismo, porque la cara pedida (un peso o una cursiva) no
    está cargada: se informa como «Type3», que no es del libro."""
    out = set()
    for pagina in pdf.pages:
        for f in pagina.obj.get("/Resources", {}).get("/Font", {}).values():
            if f.get("/Subtype") == "/Type3":
                out.add(("Type3 (una cara que el libro no carga)", True))
                continue
            for h in f.get("/DescendantFonts", [f]):
                d = h.get("/FontDescriptor", {})
                embebida = any(k in d for k in ("/FontFile", "/FontFile2", "/FontFile3"))
                out.add((str(h.get("/BaseFont", "?")).lstrip("/"), embebida))
    return out


def poner_cajas(ruta: Path, sangrado: float) -> None:
    """Le dice al PDF dónde se corta la hoja (TrimBox) y hasta dónde llega el color (BleedBox). El
    visor y la impresora de la casa ven la hoja cortada, tamaño carta (CropBox)."""
    import pikepdf
    s = sangrado * 72 / 25.4
    with pikepdf.open(ruta, allow_overwriting_input=True) as pdf:
        for p in pdf.pages:
            x0, y0, x1, y1 = (float(v) for v in p.mediabox)
            p.BleedBox = [x0, y0, x1, y1]
            p.TrimBox = p.CropBox = [round(v, 3) for v in (x0 + s, y0 + s, x1 - s, y1 - s)]
        pdf.save(ruta)


def _imprimir(ctx, documento: str, origen: Path, paginas_esperadas: int, sangrado: float = 0.0) -> Path:
    """Escribe el HTML, comprueba que todo cargó y cabe y que cada página lleva su número, imprime
    el PDF etiquetado y con marcadores junto al HTML, y lo revisa."""
    origen.write_text(documento, encoding="utf-8")
    destino = origen.with_suffix(".pdf")
    pagina = ctx.new_page()
    try:
        pagina.goto(origen.as_uri(), wait_until="load")
        pagina.evaluate("document.fonts.ready.then(() => true)")
        estado = pagina.evaluate("""() => ({
            sinCargar: [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src')),
            desbordes: [...document.querySelectorAll('.pagina')].map((p, k) =>
                p.scrollHeight > p.clientHeight + 1 || p.scrollWidth > p.clientWidth + 1 ? k + 1 : 0).filter(Boolean),
            folios: [...document.querySelectorAll('.pagina')].map(p => {
                const f = p.querySelector('.folio'); return f && f.textContent; }),
        })""")
        if estado["sinCargar"]:
            raise LibroError("Faltan imágenes: " + ", ".join(estado["sinCargar"]))
        if estado["desbordes"]:
            raise LibroError("El contenido no cabe en la página "
                             + " y ".join(map(str, estado["desbordes"])) + ".")
        # La portada no lleva número.
        mal = [k for k, f in enumerate(estado["folios"], 1) if f != (None if k == 1 else str(k))]
        if mal:
            raise LibroError("No llevan impreso su número las páginas " + ", ".join(map(str, mal)) + ".")
        pagina.pdf(path=str(destino), prefer_css_page_size=True, print_background=True,
                   tagged=True, outline=True)
    finally:
        pagina.close()
    poner_cajas(destino, sangrado)
    problemas = revisar_pdf(destino, paginas_esperadas)
    if problemas:
        raise LibroError("El PDF no está bien: " + "; ".join(problemas) + ".")
    return destino


def primera_pagina_anexos(specs: list[Spec]) -> int:
    """Los anexos van después de las fichas."""
    return len(PAGINAS_INICIO) + 2 * len(specs) + 1


def _hoja(folio: int, clase: str, id_: str, cuerpo: str) -> str:
    """Una página de texto con su pie: el número, hacia afuera, lejos del resorte."""
    logo = "data:image/svg+xml;base64," + base64.b64encode((LIBRO / "logo-431.svg").read_bytes()).decode("ascii")
    grupo = (f'<span class="grupo-pie"><img class="logo" src="{logo}" alt=""><span>Grupo Guías y '
             'Scouts Huetares 431 · Libro de nudos</span></span>')
    lado = "izq" if folio % 2 == 0 else "der"
    pie = (f'<span class="folio">{folio}</span>{grupo}' if lado == "izq"
           else f'{grupo}<span class="folio">{folio}</span>')
    return (f'<section class="pagina {lado} texto {clase}" id="{id_}">\n{cuerpo}\n'
            f'<footer class="pie">{pie}</footer>\n</section>')


def html_anexos(specs: list[Spec], secciones) -> str:
    """Los anexos en HTML: una página por sección, con el folio que le toca en el libro."""
    from .anexos import html_seccion
    pags = paginas(specs)
    por_slug = {s.slug: s for s in specs}
    hojas = [_hoja(primera_pagina_anexos(specs) + k, "anexo", f"anexo-{sec.clave}", html_seccion(sec, por_slug, pags))
             for k, sec in enumerate(secciones)]
    css = "\n".join((LIBRO / n).read_text(encoding="utf-8") for n in ("base.css", "inicio.css", "anexos.css"))
    plantilla = (LIBRO / "anexos.html").read_text(encoding="utf-8").replace("{{css}}", css)
    return rellenar(plantilla, {"fuentes": (SITIO / "vendor" / "fuentes").as_uri(),
                                "paginas": "\n".join(hojas)})


def html_colofon(folio: int) -> str:
    """El cuerpo de la última página: la edición, el sitio, cómo está hecho y el registro de cambios."""
    esc = html.escape
    ediciones = leer_ediciones()
    cambios = "\n".join(f"<h3>{esc(e.nombre)}, {esc(e.fecha)}</h3><ul>"
                        + "".join(f"<li>{esc(c)}</li>" for c in e.cambios) + "</ul>" for e in ediciones)
    cuerpo = rellenar((LIBRO / "colofon.html").read_text(encoding="utf-8"), {
        "edicion": esc(ediciones[0].nombre), "fecha": esc(ediciones[0].fecha), "cambios": cambios,
        "sitio": esc(URL_BASE.removeprefix("https://").rstrip("/"))})
    return _hoja(folio, "colofon", "colofon", cuerpo)


def _cuerpo(documento: str) -> str:
    return re.search(r"<body>(.*)</body>", documento, re.S).group(1)


def html_libro(partes: list[tuple[str, str, tuple[str, ...]]], imprenta: Imprenta) -> str:
    """El libro en un solo documento. Cada parte es (clase, cuerpo, hojas de estilo), con sus estilos
    encerrados con @scope."""
    leer = lambda n: (LIBRO / n).read_text(encoding="utf-8")
    s = imprenta.sangrado
    css = [leer("base.css"),
           f"@page {{ size: {CARTA_MM[0] + 2 * s:g}mm {CARTA_MM[1] + 2 * s:g}mm; margin: 0; }}",
           f":root {{ --resorte: {imprenta.resorte:g}mm; --sangre: {s:g}mm; }}",
           ".parte { break-after: page; } .parte:last-child { break-after: auto; }"]
    css += [f"@scope (.{clase}) {{\n" + "\n".join(map(leer, hojas)) + "\n}" for clase, _, hojas in partes]
    css.append(f".parte .pagina:not(.portada) {{ margin: {s:g}mm 0 0 {s:g}mm; }}")
    estilos = "\n".join(css).replace("{{fuentes}}", (SITIO / "vendor" / "fuentes").as_uri())
    cuerpos = "\n".join(f'<div class="parte {clase}">{cuerpo}</div>' for clase, cuerpo, _ in partes)
    return ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<title>Libro de nudos · Grupo '
            f'Guías y Scouts Huetares 431</title>\n<style>\n{estilos}\n</style>\n</head>\n<body>\n{cuerpos}\n'
            '</body>\n</html>\n')


def sin_imagenes(specs: list[Spec], imagenes: Path) -> list[str]:
    """Los nudos a los que les falta alguna imagen de su ficha en imagenes/<slug>/impresion."""
    nombres = ("error", "error-correcto", "terminado-frente", "terminado-reverso")
    return [s.slug for s in specs
            if not all((imagenes / s.slug / "impresion" / f"{n}.png").is_file()
                       for n in (*nombres, *(f"paso-{p.n}" for p in s.pasos)))]


def libro(carpeta: Path = BUILD / "libro", imagenes: Path = BUILD, portada: Path = PORTADA) -> tuple[Path, str]:
    """Escribe en «carpeta» el libro entero, libro.pdf, con su HTML para revisarlo. Las imágenes de
    cada nudo tienen que estar ya en imagenes/<slug>/impresion. Da la ruta y la versión del
    diccionario de partición que usó."""
    from .anexos import comprobar_terminos, leer_secciones
    from .construir import construir
    imprenta = leer_imprenta()
    specs = nudos_del_libro()
    publicados = {l.split("#", 1)[0].strip() for l in PUBLICADOS.read_text(encoding="utf-8").splitlines()}
    fuera = [s.slug for s in specs if s.slug not in publicados]
    if fuera:
        raise LibroError("Su QR no abriría nada, porque no están en publicados.txt: " + ", ".join(fuera))
    cuerda = cuerda_de_portada(portada)
    faltan = sin_imagenes(specs, imagenes)
    if faltan:
        raise LibroError("Faltan imágenes de estos nudos. Dibújalas con:\n"
                         + "\n".join(f"  python -m nudos imprimir {s}" for s in faltan))
    carpeta.mkdir(parents=True, exist_ok=True)
    secciones = leer_secciones(slugs={s.slug for s in specs})
    pags = paginas(specs)
    impresion = lambda slug: (imagenes / slug / "impresion").resolve()
    fichas = "\n".join(_cuerpo(html_comprobado(construir(s), impresion(s.slug).as_uri(), pags[s.slug]))
                       for s in specs)
    anexos = _cuerpo(html_anexos(specs, secciones))
    for sec, hoja in zip(secciones, anexos.split('<section class="pagina')[1:]):
        ajenos = comprobar_terminos(sec, hoja)
        if ajenos:
            raise LibroError(f"El anexo de {sec.titulo.lower()} usa términos de otra sección: "
                             + ", ".join(ajenos))
    ultima = primera_pagina_anexos(specs) + len(secciones)
    colofon = html_colofon(ultima)
    with edge_con_particion() as (ctx, version):
        ejemplo = capturar_ejemplo(ctx, carpeta, impresion(EJEMPLO), pags[EJEMPLO])
        inicio = _cuerpo(html_inicio(specs, ejemplo, cuerda, imprenta.sangrado))
        encontrados = terminos_encontrados(texto_visible(inicio + colofon))
        if encontrados:
            raise LibroError("El material inicial o el colofón usan términos propios de una sección, que "
                             "solo van en los anexos: " + ", ".join(encontrados))
        documento = html_libro([("p-inicio", inicio, ("inicio.css",)),
                                ("p-fichas", fichas, ("ficha.css",)),
                                ("p-anexos", anexos, ("inicio.css", "anexos.css")),
                                ("p-colofon", colofon, ("inicio.css", "colofon.css"))], imprenta)
        destino = _imprimir(ctx, documento, carpeta / "libro.html", ultima, imprenta.sangrado)
    return destino, version
