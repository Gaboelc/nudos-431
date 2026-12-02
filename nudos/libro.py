"""El libro impreso (fase 6). Hoy arma el material inicial (T11): la portada, la seguridad, el
índice, «Cómo leer una ficha» y el glosario. Las fichas y los anexos se le juntan en T12 y T13.

Lo arma Edge, como la ficha: libro/inicio.html con libro/base.css y libro/inicio.css, y lo
imprime con etiquetas de accesibilidad y marcadores (Gabriel, 1 dic: «Sí, así»). El texto
corrido parte palabras con el diccionario de español que el mismo Edge bajó a su perfil
(hyph-es.hyb), copiado a un perfil propio; las fichas no parten palabras («Sí, solo ahí»).

Antes de dar el PDF por bueno se comprueba que:
- nada se sale de su página y todas las imágenes cargaron;
- ningún término propio de una sección aparece fuera de los anexos;
- el PDF tiene las páginas que el índice cuenta, sus etiquetas, su idioma y sus marcadores, y
  solo las fuentes del libro, incrustadas (ninguna de Windows).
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

from . import BUILD, RAIZ
from .estado import leer_edicion
from .exportar import SITIO, rellenar
from .imprimir import Imagen, imagenes, px
from .ficha import LIBRO, POR_DETRAS, html_ficha, terminos_encontrados, texto_visible
from .spec import Spec, cargar

VOCABULARIO = RAIZ / "config" / "vocabulario.txt"
GLOSARIO = LIBRO / "glosario.yaml"
EDICION = "Edición 1"
# El nudo que se usa de ejemplo en la portada y en «Cómo leer una ficha».
EJEMPLO = "as-de-guia"
# La imagen de la portada: el nudo de ejemplo terminado, como en su ficha, pero al doble de una
# celda (CELDA_MM, 58 × 64 mm), con el mismo encuadre y sin los nombres. Gabriel, 2 dic: «Imagen
# más grande». Se dibuja aparte, con Blender: python -m nudos portada.
PORTADA_MM = (116.0, 128.0)
PORTADA = "portada"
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


def html_inicio(specs: list[Spec], ejemplo: dict, imagenes_ejemplo: str) -> str:
    """El material inicial en HTML. «ejemplo» trae las capturas del pliego del nudo de ejemplo
    ({"paginas": [ruta, ruta], "partes": [(x, y) o None, …]}, en fracciones de la página), y
    «imagenes_ejemplo», la carpeta de sus imágenes de impresión."""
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
        "edicion": esc(EDICION),
        "portada": f"{imagenes_ejemplo}/{PORTADA}.png",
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
def imagen_portada(modelo) -> Imagen:
    """El nudo terminado por delante, como en la ficha, sin nombres ni esquina reservada. Con el
    mismo encuadre: PORTADA_MM tiene la proporción de una celda."""
    from dataclasses import replace
    frente = next(img for img in imagenes(modelo) if img.nombre == "terminado-frente")
    return replace(frente, nombre=PORTADA, titulo="Portada", nombres=(), reservado_mm=(0.0, 0.0))


def portada(impresion: Path = BUILD / EJEMPLO / "impresion") -> Path:
    """Dibuja con Blender impresion/portada.png, a PORTADA_MM y 300 ppp."""
    from .construir import construir
    from .imprimir import dibujar_blender
    modelo = construir(cargar(EJEMPLO))
    if modelo.fallas:
        raise LibroError(f"{EJEMPLO} tiene fallas; no se dibuja la portada.")
    return dibujar_blender([imagen_portada(modelo)], impresion, mm=PORTADA_MM)[0]


# --------------------------------------------------------------------------
# El ejemplo de «Cómo leer una ficha»
# --------------------------------------------------------------------------
def capturar_ejemplo(ctx, carpeta: Path, impresion: Path) -> dict:
    """Las dos páginas de la ficha del nudo de ejemplo, a 300 ppp de su tamaño real, y dónde
    queda cada parte que se señala, en fracciones. «impresion» es la carpeta de sus imágenes."""
    from .construir import construir
    modelo = construir(cargar(EJEMPLO))
    origen = carpeta / "ejemplo-ficha.html"
    origen.write_text(html_ficha(modelo, impresion.as_uri()), encoding="utf-8")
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


def _imprimir(ctx, documento: str, origen: Path, paginas_esperadas: int, que: str) -> Path:
    """Escribe el HTML, comprueba que todo cargó y cabe, imprime el PDF etiquetado y con
    marcadores junto al HTML, y lo revisa. «que» nombra la parte del libro en los errores."""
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
        })""")
        if estado["sinCargar"]:
            raise LibroError("Faltan imágenes: " + ", ".join(estado["sinCargar"]))
        if estado["desbordes"]:
            raise LibroError("El contenido no cabe en la página "
                             + " y ".join(map(str, estado["desbordes"])) + f" de {que}.")
        pagina.pdf(path=str(destino), prefer_css_page_size=True, print_background=True,
                   tagged=True, outline=True)
    finally:
        pagina.close()
    problemas = revisar_pdf(destino, paginas_esperadas)
    if problemas:
        raise LibroError(f"El PDF de {que} no está bien: " + "; ".join(problemas) + ".")
    return destino


def primera_pagina_anexos(specs: list[Spec]) -> int:
    """Los anexos van después de las fichas."""
    return len(PAGINAS_INICIO) + 2 * len(specs) + 1


def html_anexos(specs: list[Spec], secciones) -> str:
    """Los anexos en HTML: una página por sección, con el folio que le toca en el libro."""
    from .anexos import html_seccion
    pags = paginas(specs)
    por_slug = {s.slug: s for s in specs}
    logo = "data:image/svg+xml;base64," + base64.b64encode((LIBRO / "logo-431.svg").read_bytes()).decode("ascii")
    grupo = (f'<span class="grupo-pie"><img class="logo" src="{logo}" alt=""><span>Grupo Guías y '
             'Scouts Huetares 431 · Libro de nudos</span></span>')
    hojas = []
    for k, sec in enumerate(secciones):
        folio = primera_pagina_anexos(specs) + k
        lado = "izq" if folio % 2 == 0 else "der"
        pie = (f'<span class="folio">{folio}</span>{grupo}' if lado == "izq"
               else f'{grupo}<span class="folio">{folio}</span>')
        hojas.append(f'<section class="pagina {lado} texto anexo" id="anexo-{sec.clave}">\n'
                     f'{html_seccion(sec, por_slug, pags)}\n<footer class="pie">{pie}</footer>\n</section>')
    css = "\n".join((LIBRO / n).read_text(encoding="utf-8") for n in ("base.css", "inicio.css", "anexos.css"))
    plantilla = (LIBRO / "anexos.html").read_text(encoding="utf-8").replace("{{css}}", css)
    return rellenar(plantilla, {"fuentes": (SITIO / "vendor" / "fuentes").as_uri(),
                                "paginas": "\n".join(hojas)})


def libro(carpeta: Path = BUILD / "libro", impresion: Path = BUILD / EJEMPLO / "impresion") -> tuple[list[Path], str]:
    """Escribe en «carpeta» el material inicial (inicio.pdf) y los anexos (anexos.pdf), cada uno
    con su HTML para revisarlo. «impresion» es la carpeta de las imágenes del nudo de ejemplo. Da
    las rutas y la versión del diccionario de partición que usó."""
    from .anexos import comprobar_terminos, leer_secciones
    portada_png = impresion / f"{PORTADA}.png"
    if not portada_png.exists():
        raise LibroError(f"Falta la imagen de la portada ({portada_png}). Dibújala con: "
                         "python -m nudos portada")
    with Image.open(portada_png) as im:
        if im.size != (px(PORTADA_MM[0]), px(PORTADA_MM[1])):
            raise LibroError(f"La imagen de la portada mide {im.size[0]} × {im.size[1]} px y debe "
                             f"medir {px(PORTADA_MM[0])} × {px(PORTADA_MM[1])} (300 ppp). Vuelve a "
                             "dibujarla con: python -m nudos portada")
    carpeta.mkdir(parents=True, exist_ok=True)
    specs = nudos_del_libro()
    secciones = leer_secciones(slugs={s.slug for s in specs})
    with edge_con_particion() as (ctx, version):
        ejemplo = capturar_ejemplo(ctx, carpeta, impresion)
        documento = html_inicio(specs, ejemplo, impresion.as_uri())
        encontrados = terminos_encontrados(texto_visible(documento))
        if encontrados:
            raise LibroError("El material inicial usa términos propios de una sección, que solo "
                             "van en los anexos: " + ", ".join(encontrados))
        inicio = _imprimir(ctx, documento, carpeta / "inicio.html", len(PAGINAS_INICIO),
                           "el material inicial")
        documento = html_anexos(specs, secciones)
        for sec, hoja in zip(secciones, documento.split('<section class="pagina')[1:]):
            ajenos = comprobar_terminos(sec, hoja)
            if ajenos:
                raise LibroError(f"El anexo de {sec.titulo.lower()} usa términos de otra sección: "
                                 + ", ".join(ajenos))
        anexos = _imprimir(ctx, documento, carpeta / "anexos.html", len(secciones), "los anexos")
    return [inicio, anexos], version
