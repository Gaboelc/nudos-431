"""Ficha impresa de un nudo: un pliego de dos páginas tamaño carta, con QR al visor.

Se llena desde la especificación con la plantilla libro/ficha.html y libro/ficha.css,
y Chrome la exporta a PDF. Antes de exportar se comprueba que:
- la especificación tiene todo lo que la ficha necesita;
- ningún término propio de una sección aparece en el texto (config/terminos_seccion.txt);
- nada se sale de las dos páginas.
"""
from __future__ import annotations

import base64
import html
import re
import unicodedata
from pathlib import Path

import segno

from . import RAIZ, URL_BASE
from .construir import Modelo
from .exportar import SITIO, lista_o, rellenar
from .imprimir import chrome
from .spec import Spec

LIBRO = RAIZ / "libro"
TERMINOS = RAIZ / "config" / "terminos_seccion.txt"
PASOS_IZQUIERDA = 6   # dos filas de tres en la página izquierda; el resto va en la derecha
# Cómo se mira el nudo terminado por detrás, según el anfitrión (None: sin anfitrión). Cada
# tipo de nudos/spec.py TIPOS_ANFITRION tiene la suya.
POR_DETRAS = {
    None: "Por detrás es como lo ves si lo volteas como la página de un libro.",
    "poste": "Por detrás es como lo ves desde el otro lado del poste.",
    "cruz": "Por detrás es como lo ves si volteas los dos palos juntos como la página de un libro.",
    "palos": "Por detrás es como lo ves si volteas los palos juntos como la página de un libro.",
    "tablon": "Por detrás es como lo ves si volteas el tablón como la página de un libro.",
    "cornamusa": "Por detrás es como lo ves desde el otro lado de la cornamusa.",
    "barril": "Por detrás es como lo ves desde el otro lado del barril.",
    "cabo": "Por detrás es como lo ves si giras el cabo media vuelta.",
    "destorcedor": "Por detrás es como lo ves si volteas el nudo con el destorcedor como la "
                   "página de un libro.",
    "estaca": "Por detrás es como lo ves si sacas la estaca, volteas el nudo como la página de "
              "un libro y la vuelves a clavar.",
}

POR_DETRAS_ANILLO = "Por detrás es como lo ves si giras el anillo media vuelta."


class FichaError(Exception):
    """La ficha no se puede generar así."""


def url_visor(slug: str) -> str:
    return f"{URL_BASE}{slug}/"


def faltan_textos(s: Spec) -> list[str]:
    """Los campos que la ficha necesita y la especificación todavía no tiene."""
    return [campo for campo, valor in (("usos", s.usos), ("materiales", s.materiales),
                                       ("verificacion", s.verificacion),
                                       ("precauciones", s.precauciones),
                                       ("alternativas", s.alternativas), ("error", s.error))
            if not valor]


def faltantes(modelo: Modelo) -> list[str]:
    """Lo que la especificación todavía no tiene y la ficha necesita."""
    s = modelo.spec
    faltan = faltan_textos(s)
    # Una plantilla que se voltea ella misma, como el puño de mono, no tiene reverso construido.
    se_voltea = s.plantilla is not None and hasattr(s.plantilla, "voltear")
    # Un anillo tampoco: por detrás es el mismo, girado.
    if modelo.reverso is None and not se_voltea and not s.en_anillo and (s.anfitrion is None or s.anfitrion.en_la_mesa):
        faltan.append("el nudo terminado por detrás (no se pudo construir el último paso)")
    return faltan


def qr_svg(url: str) -> str:
    """QR vectorial con su margen blanco de cuatro módulos, para que se imprima nítido."""
    return segno.make(url, error="m").svg_inline(dark="#000", light="#fff", border=4, omitsize=True)


# --------------------------------------------------------------------------
# Vocabulario
# --------------------------------------------------------------------------
def _normal(texto: str) -> str:
    sin_tildes = "".join(c for c in unicodedata.normalize("NFKD", texto)
                         if not unicodedata.combining(c))
    return sin_tildes.casefold()


def terminos_de_seccion(ruta: Path = TERMINOS) -> list[str]:
    out = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.split("#", 1)[0].strip()
        if linea:
            out.append(linea)
    return out


def terminos_encontrados(texto: str, terminos: list[str] | None = None) -> list[str]:
    """Los términos de sección que aparecen en el texto, como palabra completa."""
    normal = _normal(texto)
    return [t for t in (terminos if terminos is not None else terminos_de_seccion())
            if re.search(rf"(?<!\w){re.escape(_normal(t))}(?!\w)", normal)]


def texto_visible(documento: str) -> str:
    """El texto que se lee en la ficha: sin etiquetas, estilos ni el dibujo del QR."""
    documento = re.sub(r"<(style|svg)\b.*?</\1>", " ", documento, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", documento))


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------
def _pies(nombre: str, url: str, logo: str, folio: int | None) -> tuple[str, str]:
    """Lo que va en el pie de las dos páginas. En el libro («folio», la página izquierda), el número de
    página va en la esquina de afuera, lejos del resorte; en la ficha suelta, «1 de 2» y «2 de 2»."""
    def grupo(texto: str) -> str:
        return f'<span class="grupo"><img class="logo" src="{logo}" alt=""><span>{texto}</span></span>'
    izq, der = grupo("Grupo Guías y Scouts Huetares 431 · Libro de nudos"), grupo("Grupo Guías y Scouts Huetares 431")
    if folio is None:
        return f"{izq}<span>{nombre} · 1 de 2</span>", f"{der}<span>{url} · 2 de 2</span>"
    return (f'<span><span class="folio">{folio}</span>{nombre}</span>{izq}',
            f'{der}<span>{url}<span class="folio">{folio + 1}</span></span>')


def html_ficha(modelo: Modelo, imagenes: str = "impresion", folio: int | None = None) -> str:
    """La ficha en HTML. «imagenes» es la carpeta de las imágenes, relativa al HTML, y «folio», el
    número de su página izquierda en el libro; sin él, es la ficha suelta."""
    s = modelo.spec
    esc = html.escape
    img = lambda nombre: f'{imagenes}/{nombre}.png'

    def paso(p) -> str:
        return (f'    <figure class="paso"><div class="img"><img src="{img(f"paso-{p.n}")}" alt="">'
                f'<span class="num">{p.n}</span></div><figcaption><span class="t">{esc(p.titulo)}</span>'
                f'{esc(p.texto)}</figcaption></figure>')

    hechos = [("Familia", s.familia), ("Pasos", str(len(s.pasos)))]
    if s.abok is not None:
        hechos.append(("ABOK", f"n.º {s.abok}"))
    e = s.error
    # Los errores comunes que no se ven en una imagen van debajo del que sí.
    otros_errores = "".join(f'<span class="otro-error"><span class="aviso">Otro error común</span>'
                            f'<span class="t">{esc(o.titulo)}</span>{esc(o.texto)}</span>'
                            for o in e.otros)
    error = (f'    <figure class="panel error"><div class="imgs">'
             f'<div class="img"><img src="{img("error-correcto")}" alt=""><span class="sello bien">Bien</span></div>'
             f'<div class="img"><img src="{img("error")}" alt=""><span class="sello mal">Así no</span></div>'
             f'</div><figcaption><span class="aviso">Error común · paso {e.paso}</span>'
             f'<span class="t">{esc(e.titulo)}</span>{esc(e.texto)}{otros_errores}</figcaption></figure>')
    detras = POR_DETRAS_ANILLO if s.en_anillo else POR_DETRAS[s.anfitrion and s.anfitrion.tipo]
    terminado = (f'    <figure class="panel terminado"><div class="imgs">'
                 f'<div class="img"><img src="{img("terminado-frente")}" alt=""><span class="sello">Por delante</span></div>'
                 f'<div class="img"><img src="{img("terminado-reverso")}" alt=""><span class="sello">Por detrás</span></div>'
                 f'</div><figcaption><span class="t">El nudo terminado</span>{detras}</figcaption></figure>')
    verificacion = ('    <section class="verif"><h2>Revisa tu nudo</h2><ul>'
                    + "".join(f"<li>{esc(v)}</li>" for v in s.verificacion) + "</ul></section>")
    detalles = ('  <section class="detalles"><div><h2>Precauciones</h2><ul>'
                + "".join(f"<li>{esc(t)}</li>" for t in s.precauciones)
                + '</ul></div><div><h2>Alternativas</h2><ul>'
                + "".join(f'<li><span class="t">{esc(a.nudo)}.</span> {esc(a.cuando)}</li>'
                          for a in s.alternativas)
                + "</ul></div></section>")
    seguridad = ("" if not s.seguridad else
                 f'  <section class="seguridad"><h2>Seguridad</h2><p>{esc(s.seguridad)}</p></section>')
    otros = ("" if not s.otros_nombres else
             f'      <p class="otros">También se llama {esc(lista_o(s.otros_nombres))}.</p>')
    como_leer = ("Ves las cuerdas sobre la mesa, como las verías desde tu silla, cada una con su "
                 "nombre junto a su firme." if s.cuerdas else
                 "Ves la cuerda sobre la mesa, como la verías desde tu silla.")
    # Solo en un nudo con números en sus pasos (formato v2.2), como el prusik (Gabriel, 21 dic: «Sí, agrégala»).
    numeros = (" Los números son las vueltas, en el orden en que las das."
               if any(p.numeros for p in s.pasos) else "")
    url = url_visor(s.slug)
    logo = "data:image/svg+xml;base64," + base64.b64encode((LIBRO / "logo-431.svg").read_bytes()).decode("ascii")
    css = "\n".join((LIBRO / n).read_text(encoding="utf-8") for n in ("base.css", "ficha.css"))
    plantilla = (LIBRO / "ficha.html").read_text(encoding="utf-8").replace("{{css}}", css)
    url_corta = esc(url.removeprefix("https://").rstrip("/"))
    pie_izq, pie_der = _pies(esc(s.nombre), url_corta, logo, folio)
    return rellenar(plantilla, {
        "pie_izq": pie_izq,
        "pie_der": pie_der,
        "fuentes": (SITIO / "vendor" / "fuentes").as_uri(),
        "logo": logo,
        "nombre": esc(s.nombre),
        "otros_nombres": otros,
        "hechos": "\n".join(f"        <div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in hechos),
        "usos": esc(s.usos),
        "materiales": esc(s.materiales),
        "como_leer": como_leer,
        "numeros": numeros,
        "clase_intro": " con-numeros" if numeros else "",
        "qr": "      " + qr_svg(url),
        "url_corta": url_corta,
        "pasos_izq": "\n".join(paso(p) for p in s.pasos[:PASOS_IZQUIERDA]),
        "pasos_der": "\n".join(paso(p) for p in s.pasos[PASOS_IZQUIERDA:]),
        "error": error,
        "terminado": terminado,
        "verificacion": verificacion,
        "detalles": detalles,
        "seguridad": seguridad,
    })


# --------------------------------------------------------------------------
# PDF
# --------------------------------------------------------------------------
def html_comprobado(modelo: Modelo, imagenes: str = "impresion", folio: int | None = None) -> str:
    """html_ficha, si a la especificación no le falta nada, el nudo no tiene fallas y el texto no usa
    términos propios de una sección."""
    faltan = faltantes(modelo)
    if faltan:
        raise FichaError(f"{modelo.spec.slug}: a la especificación le falta {', '.join(faltan)}.")
    if modelo.fallas:
        raise FichaError("El nudo tiene fallas; no se genera la ficha:\n"
                         + "\n".join(f"  - {f}" for f in modelo.fallas))
    documento = html_ficha(modelo, imagenes, folio)
    encontrados = terminos_encontrados(texto_visible(documento))
    if encontrados:
        raise FichaError("La ficha usa términos propios de una sección, que solo van en los anexos: "
                         + ", ".join(encontrados))
    return documento


def ficha(modelo: Modelo, carpeta: Path) -> Path:
    """Escribe carpeta/ficha.pdf (y ficha.html, para revisarla). Las imágenes tienen que
    estar ya en carpeta/impresion: las genera nudos.imprimir."""
    documento = html_comprobado(modelo)
    origen = carpeta / "ficha.html"
    origen.write_text(documento, encoding="utf-8")
    destino = carpeta / "ficha.pdf"
    with chrome() as navegador:
        pagina = navegador.new_page()
        pagina.goto(origen.as_uri(), wait_until="load")
        pagina.evaluate("document.fonts.ready.then(() => true)")
        estado = pagina.evaluate("""() => ({
            sinCargar: [...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.getAttribute('src')),
            desbordes: [...document.querySelectorAll('.pagina')].map((p, k) =>
                p.scrollHeight > p.clientHeight + 1 || p.scrollWidth > p.clientWidth + 1 ? k + 1 : 0).filter(Boolean),
        })""")
        if estado["sinCargar"]:
            raise FichaError("Faltan imágenes: " + ", ".join(estado["sinCargar"])
                             + ". Corre primero: python -m nudos imprimir " + modelo.spec.slug)
        if estado["desbordes"]:
            raise FichaError("El contenido no cabe en la página "
                             + " y ".join(map(str, estado["desbordes"])) + " del pliego.")
        pagina.pdf(path=str(destino), prefer_css_page_size=True, print_background=True)
    return destino
