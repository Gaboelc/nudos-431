"""Los anexos del libro (T12): uno por sección, con los nudos de su progresión, la página de su
ficha y quién los valora. Salen de config/secciones.yaml; el libro los arma con Edge
(nudos/libro.py), en libro/anexos.html.

Los términos propios de cada sección (config/terminos_seccion.txt) solo aparecen en su anexo: el
de la Wak no nombra a la Tropa, y al revés.
"""
from __future__ import annotations

import html
from dataclasses import dataclass
from pathlib import Path

import yaml

from . import RAIZ
from .ficha import TERMINOS, terminos_encontrados, texto_visible
from .spec import Spec

SECCIONES = RAIZ / "config" / "secciones.yaml"
TIPOS = ("basico", "optativo", "dominar")
# Cómo se llama en config/terminos_seccion.txt el grupo de cada sección.
GRUPO_TERMINOS = {"wak": "Wak", "tropa": "Tropa"}


class AnexoError(ValueError):
    """config/secciones.yaml no está bien."""


@dataclass(frozen=True)
class Nudo:
    slug: str
    llama: str | None = None   # cómo lo nombra la sección, si no es el nombre de la ficha
    nota: str | None = None
    tipo: str | None = None    # en la Tropa: uno de TIPOS


@dataclass(frozen=True)
class Grupo:
    nombre: str | None
    nudos: tuple[Nudo, ...]


@dataclass(frozen=True)
class Etapa:
    nombre: str
    grupos: tuple[Grupo, ...]


@dataclass(frozen=True)
class Seccion:
    clave: str
    titulo: str
    intro: str
    valoran: str
    etapas: tuple[Etapa, ...]
    tipos: dict[str, tuple[str, str]]   # {tipo: (nombre, texto)}; vacío si no separa por tipo

    def nudos(self) -> list[Nudo]:
        return [n for e in self.etapas for g in e.grupos for n in g.nudos]


def _texto(v) -> str:
    return " ".join(str(v).split())


def leer_secciones(ruta: Path = SECCIONES, slugs: set[str] | None = None) -> list[Seccion]:
    """Las secciones, en el orden del archivo. Con «slugs», comprueba que cada nudo sea uno de
    ellos (los de la edición)."""
    with open(ruta, encoding="utf-8") as f:
        datos = yaml.safe_load(f)
    out = []
    for clave, s in datos.items():
        if clave not in GRUPO_TERMINOS:
            raise AnexoError(f"{ruta.name}: sección desconocida «{clave}»")
        for t, v in (s.get("tipos") or {}).items():
            if not isinstance(v, dict) or set(v) != {"nombre", "texto"}:
                raise AnexoError(f"{ruta.name}: {clave}: el tipo «{t}» lleva solo «nombre» y «texto» "
                                 "(un texto con coma va entre comillas)")
        tipos = {t: (_texto(v["nombre"]), _texto(v["texto"])) for t, v in (s.get("tipos") or {}).items()}
        if set(tipos) - set(TIPOS):
            raise AnexoError(f"{ruta.name}: {clave}: los tipos son {', '.join(TIPOS)}")
        etapas = []
        for e in s["etapas"]:
            grupos = []
            for g in e["grupos"]:
                nudos = []
                for n in g["nudos"]:
                    sobran = set(n) - {"slug", "llama", "nota", "tipo"}
                    if sobran:
                        raise AnexoError(f"{ruta.name}: {clave}: campos desconocidos: {', '.join(sorted(sobran))}")
                    tipo = n.get("tipo")
                    if tipo is not None and tipo not in tipos:
                        raise AnexoError(f"{ruta.name}: {clave}: «{n['slug']}» tiene el tipo «{tipo}», "
                                         "que la sección no define")
                    if slugs is not None and n["slug"] not in slugs:
                        raise AnexoError(f"{ruta.name}: {clave}: «{n['slug']}» no es un nudo de la edición")
                    nudos.append(Nudo(n["slug"], n.get("llama"), n.get("nota"), tipo))
                grupos.append(Grupo(g.get("nombre"), tuple(nudos)))
            etapas.append(Etapa(e["nombre"], tuple(grupos)))
        out.append(Seccion(clave, _texto(s["titulo"]), _texto(s["intro"]), _texto(s["valoran"]),
                           tuple(etapas), tipos))
    return out


def grupos_de_terminos(ruta: Path = TERMINOS) -> dict[str, list[str]]:
    """Los términos de config/terminos_seccion.txt, por grupo: {«Wak»: […], «Tropa»: […],
    «Otras secciones»: […]}. Cada grupo empieza con un comentario que lo nombra."""
    grupos: dict[str, list[str]] = {}
    actual = None
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        limpia = linea.strip()
        if limpia.startswith("#"):
            nombre = limpia.lstrip("#").strip()
            if nombre in ("Wak", "Tropa", "Otras secciones"):
                actual = grupos.setdefault(nombre, [])
            continue
        termino = linea.split("#", 1)[0].strip()
        if termino and actual is not None:
            actual.append(termino)
    return grupos


def ajenos(clave: str, grupos: dict[str, list[str]] | None = None) -> list[str]:
    """Los términos de sección que no pueden aparecer en el anexo de esta sección."""
    grupos = grupos_de_terminos() if grupos is None else grupos
    propio = GRUPO_TERMINOS[clave]
    return [t for g, terminos in grupos.items() if g != propio for t in terminos]


# --------------------------------------------------------------------------
# HTML
# --------------------------------------------------------------------------
def _fila(n: Nudo, specs: dict[str, Spec], pags: dict[str, int], con_tipo: bool,
          tipos: dict[str, tuple[str, str]]) -> str:
    esc = html.escape
    s = specs[n.slug]
    nombre = esc(s.nombre)
    if n.llama and n.llama.casefold() != s.nombre.casefold():
        nombre += f' <span class="llama">({esc(n.llama)})</span>'
    if n.nota:
        nombre += f' <span class="nota">{esc(n.nota)}</span>'
    tipo = ""
    if con_tipo:
        tipo = f'<td class="tipo">{esc(tipos[n.tipo][0]) if n.tipo else "—"}</td>'
    return f'<tr><td class="nombre">{nombre}</td>{tipo}<td class="p">{pags[n.slug]}</td></tr>'


def html_seccion(sec: Seccion, specs: dict[str, Spec], pags: dict[str, int]) -> str:
    """El cuerpo de la página del anexo de una sección."""
    esc = html.escape
    partes = [f'<h1>Anexo: {esc(sec.titulo[:1].lower() + sec.titulo[1:])}</h1>',
              f'<p class="entrada">{esc(sec.intro)}</p>',
              f'<div class="valoran"><h2>Quién lo valora</h2><p>{esc(sec.valoran)}</p></div>']
    if sec.tipos:
        partes.append('<dl class="tipos">' + "".join(
            f'<div><dt>{esc(nombre)}</dt><dd>{esc(texto)}</dd></div>'
            for nombre, texto in sec.tipos.values()) + "</dl>")
    etapas = []
    for e in sec.etapas:
        bloques = [f"<h2>{esc(e.nombre)}</h2>"]
        # La columna del tipo, solo en una etapa que separa sus nudos por tipo.
        con_tipo = any(n.tipo for g in e.grupos for n in g.nudos)
        for g in e.grupos:
            cabeza = ('<thead><tr><th>Nudo</th>' + ('<th class="tipo">Tipo</th>' if con_tipo else "")
                      + '<th class="p">Página</th></tr></thead>')
            titulo = f"<h3>{esc(g.nombre)}</h3>" if g.nombre else ""
            bloques.append(titulo + f'<table>{cabeza}<tbody>'
                           + "".join(_fila(n, specs, pags, con_tipo, sec.tipos) for n in g.nudos)
                           + "</tbody></table>")
        etapas.append('<section class="etapa">' + "".join(bloques) + "</section>")
    partes.append('<div class="etapas">' + "".join(etapas) + "</div>")
    return "\n".join(partes)


def comprobar_terminos(sec: Seccion, documento: str) -> list[str]:
    """Los términos de otra sección que aparecen en el anexo de esta."""
    return terminos_encontrados(texto_visible(documento), ajenos(sec.clave))
