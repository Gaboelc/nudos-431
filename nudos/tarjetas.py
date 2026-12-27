"""La maqueta animada de las tarjetas del video (T22a): `python -m nudos prueba-tarjetas`.

Arma build/tarjetas/maqueta.html, una sola página que se abre con doble clic: las tarjetas de
render/tarjetas/ (tarjetas.css y tarjetas.js, las mismas que dibujará Edge en T22b) con los textos
de un nudo, sobre un cuadro del video, en una secuencia de muestra de cada tipo: el nombre, lo que
necesitas, los pasos, las de capítulo con su fondo de lygia, la ✓ de la revisión, la ✗ del error y
la ✓ del correcto, otro error, la seguridad, el cierre con la pantalla final y el reel vertical con
sus subtítulos palabra por palabra. Las fuentes, lygia, las paletas, el logo del grupo y los fondos
van dentro de la página.
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

from . import RAIZ

CARPETA = RAIZ / "render" / "tarjetas"
SALIDA = RAIZ / "build" / "tarjetas"
FUENTES = RAIZ / "sitio" / "vendor" / "fuentes"
LYGIA = RAIZ / "sitio" / "vendor" / "lygia" / "lygia.js"
PALETAS = CARPETA / "paletas.json"     # las paletas de colores del video
PALETA = "huetares"                     # la de los videos: la del logo del grupo (Gabriel, 28 nov)
LOGO = RAIZ / "libro" / "logo-431.svg"  # el logo del grupo, el mismo de la ficha
GRUPO = "Grupo Guías y Scouts Huetares 431"
# El llamado al video completo del reel (Gabriel, 4 dic), aparte: solo entra a la página y a la huella de las tarjetas de un
# video que lo lleva, para que las de los demás (los pilotos, los largos) sigan iguales. Ver llamado.js.
LLAMADO_CSS = CARPETA / "llamado.css"
LLAMADO_JS = CARPETA / "llamado.js"
# La tarjeta del paso ajustada y del lado libre, en los 33: también aparte, solo si alguna trae «lado» (nudos/lado.py).
LADO_CSS = CARPETA / "lado.css"
LADO_JS = CARPETA / "lado.js"
# La etiqueta de una ✓ a su izquierda: también aparte, solo si alguna trae «izquierda» (montaje.ETIQUETA_IZQUIERDA).
IZQUIERDA_CSS = CARPETA / "izquierda.css"
IZQUIERDA_JS = CARPETA / "izquierda.js"
# px de CSS: la letra del nombre en el cierre, donde con la de siempre no cabe (25 dic). En el video (168) llegaba al borde o pasaba
# a dos renglones, y va en uno, con el margen de la izquierda; en el reel (150) pasaba a tres y la dirección bajaba hasta el nudo.
# Va aparte de tarjetas.css, para que las tarjetas de los demás no se venzan. Que quepan todos lo mira tests/test_tarjetas.py.
LETRA_CIERRE = {("Media llave y dos cotes", "horizontal"): 156, ("Nudo de liberación rápida", "horizontal"): 143,
                ("Nudo de liberación rápida", "vertical"): 133}
LETRA_CSS = ".t-cierre .grande, .vertical .t-cierre .grande { font-size: %dpx; }"

ICONOS = {"materiales": "cuerda", "pasos": "pasos", "verificacion": "si", "errores": "no", "aplicacion": "tienda",
          "seguridad": "escudo"}

# Dónde va la ✓ de cada revisión sobre el cuadro de muestra (el paso 4 del as de guía en 4K, a
# 1920 × 1080): la gaza grande y el chicote junto a la gaza pequeña. Con otro fondo, no calzan.
PUNTOS_MUESTRA = ((1196, 636), (858, 470))


# --------------------------------------------------------------------------
# Las paletas
# --------------------------------------------------------------------------
CAPITULOS_CON_COLOR = ("materiales", "verificacion", "errores", "aplicacion", "seguridad")
# Sobre qué puede quedar el vidrio de una tarjeta: el estudio claro, la madera y algo oscuro.
FONDOS = {"claro": (200, 200, 200), "madera": (176, 140, 100), "oscuro": (60, 60, 60)}


def paletas() -> dict:
    return json.loads(PALETAS.read_text(encoding="utf-8"))


def _rgba(c: str) -> tuple[float, float, float, float]:
    c = c.strip()
    if c.startswith("#"):
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (1.0,)
    n = [float(x) for x in re.findall(r"[\d.]+", c)]
    return (n[0], n[1], n[2], n[3] if len(n) > 3 else 1.0)


def _sobre(c, fondo) -> tuple[float, float, float]:
    r, g, b, a = c
    return tuple(a * x + (1 - a) * y for x, y in zip((r, g, b), fondo))


def contraste(a, b) -> float:
    """El contraste de WCAG 2 entre dos colores RGB."""
    def lum(rgb):
        def canal(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, b_ = (canal(v) for v in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b_
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def problemas_de_paleta(p: dict) -> list[str]:
    """Lo que no se lee bien en una paleta: la letra sobre el vidrio (puesto sobre FONDOS) con 4,5
    y las etiquetas de color con 3; el número de la insignia, el resaltado de los subtítulos y el
    ícono de la seguridad con 3; la letra de cada tarjeta de capítulo con 3, y la marca blanca de
    la ✓ y la ✗ con 2,5."""
    css, out = p["css"], []
    for nombre, fondo in FONDOS.items():
        vidrio = _sobre(_rgba(css["--vidrio"]), fondo)
        for var, minimo in (("--tinta", 4.5), ("--suave", 3.0), ("--si", 3.0), ("--no", 3.0), ("--mat", 3.0),
                            ("--seg-etiqueta", 3.0)):
            c = contraste(_rgba(css[var])[:3], vidrio)
            if c < minimo:
                out.append(f"{var} sobre el vidrio ({nombre}): {c:.2f} < {minimo}")
    for a, b in (("--insignia-tinta", "--insignia-1"), ("--insignia-tinta", "--insignia-2"),
                 ("--acento-tinta", "--acento"), ("--seg-icono", "--seg-1"), ("--seg-icono", "--seg-2")):
        c = contraste(_rgba(css[a])[:3], _rgba(css[b])[:3])
        if c < 3.0:
            out.append(f"{a} sobre {b}: {c:.2f} < 3")
    for cap, colores in p["capitulos"].items():
        letra = (22, 32, 47) if cap in p["oscuros"] else (255, 255, 255)
        for c in colores:
            k = contraste(letra, _rgba(c)[:3])
            if k < 3.0:
                out.append(f"la letra del capítulo {cap} sobre {c}: {k:.2f} < 3")
    for var in ("--si-1", "--si-2", "--no-1", "--no-2"):
        k = contraste((255, 255, 255), _rgba(css[var])[:3])
        if k < 2.5:
            out.append(f"la marca blanca sobre {var}: {k:.2f} < 2,5")
    return out


def _datos(ruta: Path, tipo: str) -> str:
    return f"data:{tipo};base64,{base64.b64encode(ruta.read_bytes()).decode('ascii')}"


def _fuentes() -> str:
    caras = (("Big Shoulders Display", 700, "big-shoulders-display-latin-700-normal.woff2"),
             ("Big Shoulders Display", 800, "big-shoulders-display-latin-800-normal.woff2"),
             ("IBM Plex Mono", 500, "ibm-plex-mono-latin-500-normal.woff2"),
             ("Literata", 400, "literata-latin-400-normal.woff2"),
             ("Literata", 600, "literata-latin-600-normal.woff2"))
    return "\n".join(f'@font-face {{ font-family: "{f}"; font-weight: {p}; '
                     f'src: url({_datos(FUENTES / a, "font/woff2")}) format("woff2"); }}' for f, p, a in caras)


def _lygia() -> str:
    """lygia.js sin cambios, como guion clásico: lo que exporta queda en window.lygia."""
    texto = LYGIA.read_text(encoding="utf-8")
    texto = texto.replace("export function glsl(", "function glsl(")
    if "export " in texto:
        raise ValueError("lygia.js exporta algo más que glsl()")
    return "(function () {\n" + texto + "\nwindow.lygia = { glsl };\n})();"


def palabras(texto: str, desde: float) -> list[dict]:
    """Las palabras de una frase con su tiempo estimado (el de la voz de Gabriel, `guion.estimar`):
    en el video salen del alineador (Qwen3-ForcedAligner)."""
    from .guion import POR_COMA, POR_PUNTO, POR_SILABA
    from .voz import para_decir, silabas
    out, t = [], desde + 0.2
    for p in para_decir(texto):
        d = max(0.12, POR_SILABA * sum(silabas(w) for w in p.dicha.split()))
        out.append({"texto": p.texto, "desde": round(t, 3), "hasta": round(t + d, 3)})
        t += d + (POR_PUNTO + 0.1 if p.texto.endswith((".", ":", ";")) else POR_COMA + 0.05 if p.texto.endswith(",") else 0.04)
    return out


def trozos(palabras_: list[dict], largo: int = 4) -> list[dict]:
    """Los subtítulos del reel van de a `largo` palabras como mucho, y cada frase empieza un trozo:
    a cada palabra le pone el número de su trozo."""
    n, en = 0, 0
    for k, p in enumerate(palabras_):
        if k and (en == largo or palabras_[k - 1]["texto"].endswith((".", ":", "?", "!"))):
            n, en = n + 1, 0
        p["trozo"] = n
        en += 1
    return palabras_


def frases(texto: str, desde: float) -> list[dict]:
    """El texto partido en frases (por punto o punto y coma), con su tiempo estimado."""
    partes = [p.strip() for p in re.findall(r"[^.;]+[.;]?", " ".join(texto.split())) if p.strip()]
    out, t = [], desde
    for p in partes:
        ps = palabras(p, t)
        fin = ps[-1]["hasta"] + 0.25 if ps else t + 1.0
        out.append({"texto": p, "desde": round(t, 3), "hasta": round(fin, 3)})
        t = fin
    return out


def _capitulo(cap: str, desde: float, titulo: str, sub: str = "", dura: float = 1.9) -> dict:
    """Una tarjeta de capítulo; sus colores salen de la paleta (paletas.json)."""
    return {"tipo": "capitulo", "desde": desde, "hasta": desde + dura, "titulo": titulo, "sub": sub,
            "icono": ICONOS[cap], "cap": cap}


# «…, el que sigue es la vuelta de escota.» El amarre cuadrado, ya en 4K, dice «el que necesitas es».
_SIGUE = re.compile(r"\bel que (?:sigue|necesitas) es (?:el |la )?([^.,;:]+)")


def _siguiente(spec) -> str:
    """El nudo que sigue: el que nombra la voz en el cierre, después de «el que sigue es»."""
    m = _SIGUE.search(" ".join((spec.video.cierre or "").split()))
    if m is None:
        raise ValueError(f"{spec.slug}: «video.cierre» no dice «el que sigue es …», y de ahí sale el nudo que sigue: "
                         f"{spec.video.cierre!r}")
    return m[1][0].upper() + m[1][1:]


def horizontal(spec, otro=None) -> tuple[list[dict], list[tuple[str, float]]]:
    """La secuencia de muestra del video horizontal y dónde empieza cada parte, para saltar."""
    from .guion import NOMBRES, url
    v = spec.video
    total = len(spec.pasos)
    tarjetas, saltos = [], []

    def marca(nombre, t):
        saltos.append((nombre, round(max(0.0, t - 0.3), 2)))
    marca("Nombre", 0.0)
    tarjetas.append({"tipo": "nombre", "desde": 0.5, "hasta": 4.6, "nombre": spec.nombre, "sub": GRUPO})
    t = 5.2
    if spec.materiales:
        marca("Lo que necesitas", t)
        tarjetas.append(_capitulo("materiales", t, NOMBRES["materiales"]))
        tarjetas.append({"tipo": "materiales", "desde": t + 2.0, "hasta": t + 6.0, "texto": spec.materiales})
        t += 6.6
    marca("Pasos", t)
    for p in spec.pasos[:3]:
        tarjetas.append({"tipo": "paso", "desde": round(t, 2), "hasta": round(t + 3.6, 2), "n": p.n, "total": total,
                         "titulo": p.titulo})
        t += 3.9
    marca("Cómo saber que quedó bien", t)
    tarjetas.append(_capitulo("verificacion", t, NOMBRES["verificacion"]))
    t += 2.1
    for r, (x, y) in zip(v.verificacion[:2], PUNTOS_MUESTRA):
        tarjetas.append({"tipo": "revisa", "desde": round(t, 2), "hasta": round(t + 3.0, 2),
                         "etiqueta": r.etiqueta or "", "x": x, "y": y})
        t += 3.3
    if spec.error is not None:
        marca("Error y correcto", t)
        tarjetas.append(_capitulo("errores", t, NOMBRES["errores"]))
        t += 2.1
        tarjetas.append({"tipo": "error", "desde": round(t, 2), "hasta": round(t + 3.4, 2), "titulo": spec.error.titulo})
        t += 3.7
        tarjetas.append({"tipo": "error", "si": True, "desde": round(t, 2), "hasta": round(t + 3.0, 2),
                         "titulo": spec.pasos[spec.error.paso - 1].titulo})
        t += 3.3
    otros = (spec.error.otros if spec.error is not None else ()) or (otro.error.otros if otro is not None else ())
    if otros:
        marca("Otro error" + ("" if spec.error and spec.error.otros else f" (del {otro.nombre.lower()})"), t)
        tarjetas.append({"tipo": "error", "mono": "Otro error", "desde": round(t, 2), "hasta": round(t + 3.2, 2),
                         "titulo": otros[0].titulo})
        t += 3.6
    if v.aplicacion is not None:
        marca("En la práctica", t)
        tarjetas.append(_capitulo("aplicacion", t, NOMBRES["aplicacion"], v.aplicacion.titulo, dura=2.6))
        t += 3.0
    if v.seguridad:
        marca("Seguridad", t)
        fs = frases(v.seguridad, t + 0.5)
        tarjetas.append({"tipo": "seguridad", "desde": round(t, 2), "hasta": round(fs[-1]["hasta"] + 0.3, 2), "frases": fs})
        t = fs[-1]["hasta"] + 0.9
    marca("Cierre", t)
    golpe = t + 0.4
    tarjetas.append({"tipo": "cierre", "desde": round(t, 2), "golpe": round(golpe, 2), "final": round(golpe + 1.6, 2),
                     "hasta": round(golpe + 8.0, 2), "nombre": spec.nombre, "url": url(spec.slug).removeprefix("https://"),
                     "grupo": GRUPO,
                     "finales": [{"x": 1250, "y": 250, "w": 560, "h": 315,
                                  "texto": f"Pantalla final de YouTube: el video que sigue ({_siguiente(spec)})"},
                                 {"x": 1250, "y": 610, "w": 560, "h": 150, "texto": "Pantalla final: suscribirse"}]})
    return tarjetas, saltos


def vertical(spec) -> tuple[list[dict], list[tuple[str, float]]]:
    """La secuencia de muestra del reel: el gancho, los primeros pasos, el error y el cierre, con los
    subtítulos de cada frase palabra por palabra."""
    from .guion import reel, url
    partes = {p.clave: p for p in reel(spec)}
    total = len(spec.pasos)
    tarjetas, saltos, dichas = [], [("Gancho", 0.0)], []
    gancho = partes["gancho"].voz
    tarjetas.append({"tipo": "nombre", "desde": 0.3, "hasta": 4.4, "nombre": spec.nombre, "sub": GRUPO})
    dichas.append(palabras(gancho, 0.4))
    t = 4.8
    saltos.append(("Pasos", round(t - 0.3, 2)))
    for p in spec.pasos[:3]:
        tarjetas.append({"tipo": "paso", "desde": round(t, 2), "hasta": round(t + 3.3, 2), "n": p.n, "total": total,
                         "titulo": p.titulo})
        dichas.append(palabras(partes[f"paso-{p.n}"].voz, t + 0.1))
        t += 3.6
    if spec.error is not None:
        saltos.append(("Error", round(t - 0.3, 2)))
        tarjetas.append({"tipo": "error", "desde": round(t, 2), "hasta": round(t + 3.6, 2), "titulo": spec.error.titulo})
        dichas.append(palabras(partes["error"].voz, t + 0.1))
        t += 3.9
        tarjetas.append({"tipo": "error", "si": True, "desde": round(t, 2), "hasta": round(t + 2.4, 2),
                         "titulo": spec.pasos[spec.error.paso - 1].titulo})
        t += 2.7
    saltos.append(("Cierre", round(t - 0.3, 2)))
    if "cierre" in partes:
        dichas.append(palabras(partes["cierre"].voz, t + 0.5))
    tarjetas.append({"tipo": "cierre", "desde": round(t, 2), "golpe": round(t + 0.4, 2), "final": round(t + 2.0, 2),
                     "hasta": round(t + 5.6, 2), "nombre": spec.nombre, "url": url(spec.slug).removeprefix("https://"),
                     "grupo": GRUPO, **({"llamado": partes["cierre"].tarjeta["llamado"]}
                                       if "llamado" in getattr(partes.get("cierre"), "tarjeta", {}) else {})})
    tarjetas.append({"tipo": "subtitulos", "desde": 0.0, "hasta": round(t + 5.6, 2),
                     "palabras": trozos([w for ws in dichas for w in ws])})
    return tarjetas, saltos


def maqueta(slug: str = "as-de-guia", fondo=None, fondo_vertical=None) -> Path:
    """Arma build/tarjetas/maqueta.html con los textos de `slug` y, si se dan, los cuadros de fondo."""
    from .ficha import terminos_encontrados
    from .spec import cargar
    spec = cargar(slug)
    otro = cargar("amarre-cuadrado") if not (spec.error and spec.error.otros) else None
    th, sh = horizontal(spec, otro)
    tv, sv = vertical(spec)
    textos = json.dumps([th, tv], ensure_ascii=False)
    malos = terminos_encontrados(textos)
    if malos:
        raise ValueError(f"{slug}: las tarjetas usan términos de sección: {', '.join(malos)}")
    logo = _datos(LOGO, "image/svg+xml")
    datos = {"nombre": spec.nombre,
             "horizontal": {"formato": "horizontal", "tarjetas": th, "saltos": sh, "logo": logo,
                            "fondo": _datos(Path(fondo), "image/jpeg" if str(fondo).lower().endswith((".jpg", ".jpeg"))
                                            else "image/png") if fondo else None},
             "vertical": {"formato": "vertical", "tarjetas": tv, "saltos": sv, "logo": logo,
                          "fondo": _datos(Path(fondo_vertical), "image/jpeg" if str(fondo_vertical).lower().endswith(
                              (".jpg", ".jpeg")) else "image/png") if fondo_vertical else None}}
    pagina = (CARPETA / "maqueta.html").read_text(encoding="utf-8")
    css, js = _css_js(llamado=True)
    for marca, valor in (("/*FUENTES*/", _fuentes()), ("/*TARJETAS_CSS*/", css),
                         ("/*LYGIA*/", _lygia()), ("/*PALETAS*/", "window.PALETAS = " + PALETAS.read_text(encoding="utf-8")
                                                    .strip() + ";"),
                         ("/*TARJETAS_JS*/", js),
                         ("/*DATOS*/", json.dumps(datos, ensure_ascii=False)), ("__NOMBRE__", spec.nombre)):
        if marca not in pagina:
            raise ValueError(f"maqueta.html no tiene {marca}")
        pagina = pagina.replace(marca, valor)
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / "maqueta.html"
    ruta.write_text(pagina, encoding="utf-8")
    return ruta


# --------------------------------------------------------------------------
# Las tarjetas del video, cuadro por cuadro (T22b)
# --------------------------------------------------------------------------
# Edge dibuja cada cuadro con el mismo tarjetas.js de la maqueta (`pintar(t)`), sobre fondo
# transparente, y recorta lo que se ve. Aparte, la forma del vidrio sola, en blanco: con ella,
# Pillow desenfoca el cuadro de atrás (nudos/armado.py), porque Edge no ve el video.
VERSION_VIDEO = "2"        # súbela si cambia cómo se dibujan las tarjetas del video (la 2: sin rasterizar en la GPU)
# Sin rasterizar en la GPU, solo aquí (Gabriel, «Sí, así», 4 dic): así Edge dibuja siempre igual la misma página. Con la
# GPU, una tarjeta quieta sale en dos versiones que se turnan al azar, y dos Edge pueden quedarse cada uno con una distinta
# (hasta 36 niveles en unos 200 px de los bordes); el fondo de lygia de los capítulos sale distinto en cada corrida. Además
# tarda un 13 % menos.
RASTER_VIDEO = ("--disable-gpu-rasterization",)
MARGEN_CAJA = 64           # px de CSS alrededor de lo que se ve: las sombras de las tarjetas

PAGINA_VIDEO = """<!doctype html><html><head><meta charset="utf-8"><style>
/*FUENTES*/
html, body { margin: 0; background: transparent; overflow: hidden; }
/*TARJETAS_CSS*/
</style></head><body><div id="e" class="video"></div>
<script>/*LYGIA*/</script>
<script>/*PALETAS*/</script>
<script>/*TARJETAS_JS*/</script>
<script>
"use strict";
const DATOS = /*DATOS*/;
const MARGEN = /*MARGEN*/;
const esc = document.getElementById("e");
const montado = Tarjetas.montar(esc, DATOS, { finales: false });
const W = esc.offsetWidth, H = esc.offsetHeight;
function opacidad(el) {
  let o = 1;
  for (let x = el; x && x !== esc; x = x.parentElement) {
    const cs = getComputedStyle(x);
    if (cs.display === "none") return 0;
    o *= parseFloat(cs.opacity);
  }
  return o;
}
function caja(lista, margen) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const el of lista) {
    if (!el || getComputedStyle(el).visibility !== "visible" || opacidad(el) < 0.003) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) continue;
    x0 = Math.min(x0, r.left - margen); y0 = Math.min(y0, r.top - margen);
    x1 = Math.max(x1, r.right + margen); y1 = Math.max(y1, r.bottom + margen);
  }
  if (x0 === Infinity) return null;
  x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(W, x1); y1 = Math.min(H, y1);
  return x1 > x0 && y1 > y0 ? [x0, y0, x1, y1] : null;
}
window.cuadro = (t) => {
  esc.classList.remove("solo-vidrio");
  montado.pintar(t);
  return caja([...esc.querySelectorAll(".capa > *"), esc.querySelector(".tinte")], MARGEN);
};
window.vidrio = (si) => {
  esc.classList.toggle("solo-vidrio", si);
  return si ? caja(esc.querySelectorAll(".vidrio"), 3) : null;
};
window.listo = document.fonts.ready.then(() => true);
</script></body></html>"""


def _con_llamado(tarjetas: list[dict]) -> bool:
    return any("llamado" in d for d in tarjetas)


def _con_lado(tarjetas: list[dict]) -> bool:
    return any("lado" in d for d in tarjetas)


def _con_izquierda(tarjetas: list[dict]) -> bool:
    return any("izquierda" in d for d in tarjetas)


def letra_cierre(nombre: str, formato: str) -> dict:
    """Lo que lleva la tarjeta del cierre si el nombre no cabe con la letra de siempre (`formato`: «horizontal» o «vertical»)."""
    n = LETRA_CIERRE.get((nombre, formato))
    return {} if n is None else {"letra": n}


def _css_letra(tarjetas: list[dict]) -> str:
    return "".join("\n" + LETRA_CSS % d["letra"] for d in tarjetas if "letra" in d)


def _css_js(llamado: bool, lado: bool = False, izquierda: bool = False) -> tuple[str, str]:
    """tarjetas.css y tarjetas.js; con `llamado`, seguidos de llamado.css y llamado.js; con `lado`, de lado.css y lado.js, y con
    `izquierda`, de izquierda.css e izquierda.js."""
    css, js = ((CARPETA / f"tarjetas.{x}").read_text(encoding="utf-8") for x in ("css", "js"))
    if llamado:
        css += "\n" + LLAMADO_CSS.read_text(encoding="utf-8")
        js += "\n" + LLAMADO_JS.read_text(encoding="utf-8")
    if lado:
        css += "\n" + LADO_CSS.read_text(encoding="utf-8")
        js += "\n" + LADO_JS.read_text(encoding="utf-8")
    if izquierda:
        css += "\n" + IZQUIERDA_CSS.read_text(encoding="utf-8")
        js += "\n" + IZQUIERDA_JS.read_text(encoding="utf-8")
    return css, js


def pagina_video(tarjetas: list[dict], formato: str) -> str:
    """La página que dibuja las tarjetas de un video en Edge: `formato` es «horizontal» (1920 × 1080
    de CSS) o «vertical» (1080 × 1920)."""
    datos = {"formato": formato, "tarjetas": tarjetas, "logo": _datos(LOGO, "image/svg+xml"), "fondo": None}
    css, js = _css_js(_con_llamado(tarjetas), _con_lado(tarjetas), _con_izquierda(tarjetas))
    css += _css_letra(tarjetas)
    pagina = PAGINA_VIDEO
    for marca, valor in (("/*FUENTES*/", _fuentes()),
                         ("/*TARJETAS_CSS*/", css),
                         ("/*LYGIA*/", _lygia()),
                         ("/*PALETAS*/", "window.PALETAS = " + PALETAS.read_text(encoding="utf-8").strip() + ";"),
                         ("/*TARJETAS_JS*/", js),
                         ("/*DATOS*/", json.dumps(datos, ensure_ascii=False)), ("/*MARGEN*/", str(MARGEN_CAJA))):
        pagina = pagina.replace(marca, valor)
    return pagina


def huella_video(tarjetas: list[dict], formato: str, tam, fps: int, n: int) -> str:
    """Sin llamado ni lado, la de siempre: la de los 4K hechos de los pilotos no se mueve (la gestora, 4 dic)."""
    import hashlib
    h = hashlib.sha256()
    partes = (VERSION_VIDEO, json.dumps(tarjetas, sort_keys=True, ensure_ascii=False), formato, list(tam), fps, n,
              (CARPETA / "tarjetas.css").read_bytes(), (CARPETA / "tarjetas.js").read_bytes(), PALETAS.read_bytes(),
              LOGO.read_bytes(), PAGINA_VIDEO)
    if _con_llamado(tarjetas):
        partes += (LLAMADO_CSS.read_bytes(), LLAMADO_JS.read_bytes())
    if _con_lado(tarjetas):
        partes += (LADO_CSS.read_bytes(), LADO_JS.read_bytes())
    if _con_izquierda(tarjetas):
        partes += (IZQUIERDA_CSS.read_bytes(), IZQUIERDA_JS.read_bytes())
    if _css_letra(tarjetas):
        partes += (_css_letra(tarjetas),)
    for parte in partes:
        h.update(parte if isinstance(parte, bytes) else json.dumps(parte, default=str).encode())
    return h.hexdigest()[:16]


def _redondear(caja, paso: int, css) -> tuple[int, int, int, int]:
    """La caja en px de CSS enteros y múltiplos de `paso`, para que en el cuadro caiga en px enteros."""
    import math
    x0 = int(math.floor(caja[0] / paso) * paso)
    y0 = int(math.floor(caja[1] / paso) * paso)
    x1 = min(int(css[0]), int(math.ceil(caja[2] / paso) * paso))
    y1 = min(int(css[1]), int(math.ceil(caja[3] / paso) * paso))
    return x0, y0, x1, y1


# La 31: si la página quedó igual que en el cuadro anterior, la imagen también, y se copia en vez de pedírsela a
# Edge (en la previa del as de guía, Edge dibujaba 4757 cuadros y solo 2181 eran distintos). Todo lo que pinta
# tarjetas.js queda en el DOM: estilos, clases, textos y el tamaño de los canvas. Lo único que no es el fondo de
# lygia de los capítulos, que se mueve con t: con un canvas a la vista, cada cuadro es otro. Va aparte de la
# página (PAGINA_VIDEO), que está en la huella de las tarjetas y de los tramos.
IGUAL_AL_ANTERIOR = """(t) => {
  const esc = document.getElementById("e");
  const vivo = [...esc.querySelectorAll("canvas")].some((c) => {
    if (getComputedStyle(c).visibility !== "visible") return false;
    for (let x = c; x && x !== esc; x = x.parentElement) {
      const cs = getComputedStyle(x);
      if (cs.display === "none" || parseFloat(cs.opacity) === 0) return false;
    }
    return true;
  });
  const clave = esc.outerHTML + (vivo ? "|" + t : "");
  const igual = clave === window.claveAnterior;
  window.claveAnterior = clave;
  return igual;
}"""
# Pero no a ciegas (Gabriel, «Sí, así», 4 dic): Edge a veces dibuja un cuadro suelto de una tarjeta quieta unos niveles
# distinto, en cualquier cuadro (en test_tarjetas, hasta 2,8 sobre blanco en unos 6000 px). Se copia solo cuando Edge ya
# dibujó la página repetida dos veces seguidas con los mismos bytes, para que un cuadro suelto no quede en todo el tramo.


def _trozo_video(args) -> tuple[dict, list[int]]:
    """Dibuja en un Edge propio los cuadros (i, t) de un trozo y da, por cuadro, dónde va lo que
    se ve y el vidrio (en px del cuadro), o None si no se ve nada; y cuáles se copiaron del cuadro
    anterior: los que se veían igual (IGUAL_AL_ANTERIOR) después de que Edge dibujó la página repetida
    dos veces seguidas con los mismos bytes. Con un sexto argumento falso, no copia ninguno."""
    import io
    import math
    import shutil

    from PIL import Image

    from .imprimir import chrome
    ruta, cuadros, css, escala, carpeta, *resto = args
    reusar = resto[0] if resto else True
    carpeta = Path(carpeta)
    paso = max(1, int(math.ceil(1 / escala - 1e-9)))
    # anterior: lo que Edge dibujó en el cuadro de antes; segura: Edge dibujó la página repetida igual dos veces seguidas.
    out, previo, copiados, anterior, segura = {}, None, [], None, False
    with chrome(RASTER_VIDEO) as nav:
        ctx = nav.new_context(viewport={"width": css[0], "height": css[1]}, device_scale_factor=escala,
                              color_scheme="light")
        try:
            pag = ctx.new_page()
            pag.goto(Path(ruta).as_uri(), wait_until="load")
            pag.evaluate("() => window.listo")
            for i, t in cuadros:
                caja = pag.evaluate("(t) => window.cuadro(t)", t)
                igual = reusar and pag.evaluate(IGUAL_AL_ANTERIOR, t)
                if caja is None:
                    out[i], previo, anterior, segura = None, None, None, False
                    continue
                if igual and segura and previo is not None:
                    shutil.copyfile(carpeta / f"t{previo:06d}.png", carpeta / f"t{i:06d}.png")
                    if out[previo][2] is not None:
                        shutil.copyfile(carpeta / f"v{previo:06d}.png", carpeta / f"v{i:06d}.png")
                    out[i], previo = list(out[previo]), i
                    copiados.append(i)
                    continue
                previo = i
                x0, y0, x1, y1 = _redondear(caja, paso, css)
                png = pag.screenshot(type="png", omit_background=True,
                                     clip={"x": x0, "y": y0, "width": x1 - x0, "height": y1 - y0})
                (carpeta / f"t{i:06d}.png").write_bytes(png)
                segura, anterior = bool(igual) and png == anterior, png
                v = pag.evaluate("() => window.vidrio(true)")
                vid = None
                if v is not None:
                    a0, b0, a1, b1 = _redondear(v, paso, css)
                    m = pag.screenshot(type="png", omit_background=True,
                                       clip={"x": a0, "y": b0, "width": a1 - a0, "height": b1 - b0})
                    Image.open(io.BytesIO(m)).getchannel("A").save(carpeta / f"v{i:06d}.png")
                    vid = [round(a0 * escala), round(b0 * escala)]
                pag.evaluate("() => window.vidrio(false)")
                out[i] = [round(x0 * escala), round(y0 * escala), vid]
        finally:
            ctx.close()
    return out, copiados


def guardadas(huella: str, carpeta: Path) -> dict | None:
    """Dónde va cada tarjeta, si `carpeta` ya tiene las de esta huella (`huella_video`); si no, None."""
    try:
        datos = json.loads((Path(carpeta) / "indice.json").read_text(encoding="utf-8"))
        return {int(k): v for k, v in datos["cuadros"].items()} if datos.get("huella") == huella else None
    except (OSError, ValueError):
        return None


def dibujar_video(tarjetas: list[dict], formato_css: str, css, tam, fps: int, n: int, carpeta: Path,
                  procesos: int = 3, aviso=print) -> dict:
    """Las tarjetas de los n cuadros de un video, dibujadas por Edge en `carpeta`: t<i>.png (lo que
    se ve, recortado) y v<i>.png (la forma del vidrio, en gris), con un índice que dice dónde va
    cada una. Si la carpeta ya tiene las de estas tarjetas (la misma huella), no dibuja nada."""
    import time
    from concurrent.futures import ProcessPoolExecutor
    carpeta = Path(carpeta)
    huella = huella_video(tarjetas, formato_css, tam, fps, n)
    indice = carpeta / "indice.json"
    hechas = guardadas(huella, carpeta)
    if hechas is not None:
        return hechas
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob("*.png"):
        viejo.unlink()
    ruta = carpeta / "tarjetas.html"
    ruta.write_text(pagina_video(tarjetas, formato_css), encoding="utf-8")
    escala = tam[0] / css[0]
    t0 = time.time()
    largo = max(1, -(-n // max(1, procesos)))
    trozos = [[(i, round(i / fps, 6)) for i in range(a, min(n, a + largo))] for a in range(0, n, largo)]
    cuadros: dict = {}
    copiados = 0
    from .procesos import _Contexto
    with ProcessPoolExecutor(len(trozos), mp_context=_Contexto()) as pool:
        for parte, k in pool.map(_trozo_video, [(str(ruta), tr, list(css), escala, str(carpeta)) for tr in trozos]):
            cuadros.update(parte)
            copiados += len(k)
    indice.write_text(json.dumps({"huella": huella, "cuadros": {str(k): v for k, v in sorted(cuadros.items())}}),
                      encoding="utf-8")
    aviso(f"  tarjetas: {n} cuadros en {time.time() - t0:.0f} s, {sum(v is not None for v in cuadros.values())} con algo, "
          f"{copiados} copiados del anterior")
    return cuadros
