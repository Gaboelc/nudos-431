"""Los nombres de las imágenes de las fichas no se estorban (Gabriel, 24 dic, con la prueba de dibujar los 36): en
siete imágenes un nombre tapaba a otro, o su línea pasaba por la punta del chicote y parecía nombrarla. Se mide en
pantalla lo que coloca `colocarNombres` (render/escena.js), en todas las imágenes de los 36 nudos."""
import numpy as np
import pytest

from nudos.imprimir import CELDA_MM, _servidor, chrome, imagenes, px, trabajo
from nudos.libro import nudos_del_libro

ANCHO, ALTO = px(CELDA_MM[0]), px(CELDA_MM[1])
PUNTA = 1.5    # radios: lo más cerca que pasa la línea de un nombre de la punta del chicote
TAPA = 0.5     # radios: lo que un nombre se puede meter en la cuerda de otro extremo
EXTREMO = 12   # diámetros: hasta dónde llega el extremo que nombra cada uno

MEDIR = """() => {
  const e = window.escenaActual, pr = (x, y, z) => e.proyectar({ x, y, z });
  const tags = [...document.querySelectorAll('.tag')], lineas = [...document.querySelectorAll('.lineas line')];
  const nombres = tags.map((t, i) => [t, lineas[i]]).filter(([t]) => !t.hidden).map(([t, l]) => {
    const b = t.getBoundingClientRect(), v = (k) => +l.getAttribute(k);
    return { texto: t.textContent, caja: [b.left, b.top, b.right, b.bottom], punto: [v('x1'), v('y1')], lugar: [v('x2'), v('y2')] };
  });
  const cuerdas = e.exportar().cuerdas.map((c) => {
    const [x, y, z] = c.espina, a = pr(x, y, z), b = pr(x + c.radio, y, z), d = pr(x, y + c.radio, z), pts = [];
    for (let i = 0; i < c.espina.length; i += 3) { const p = pr(...c.espina.slice(i, i + 3)); pts.push([p.x, p.y]); }
    return { r: Math.max(Math.hypot(b.x - a.x, b.y - a.y), Math.hypot(d.x - a.x, d.y - a.y)), largo: c.L, pts };
  });
  return { nombres, cuerdas };
}"""


def _cruzan(a, b, c, d) -> bool:
    lado = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return lado(a, b, c) * lado(a, b, d) < 0 and lado(c, d, a) * lado(c, d, b) < 0


def _pasa_por(a, b, caja) -> bool:
    x0, y0, x1, y1 = caja
    e = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return any(x0 < p[0] < x1 and y0 < p[1] < y1 for p in (a, b)) or any(_cruzan(a, b, e[k], e[(k + 1) % 4]) for k in range(4))


def _a_la_linea(p, a, b) -> float:
    p, a, b = (np.array(v, float) for v in (p, a, b))
    d = b - a
    return float(np.hypot(*(a + np.clip((p - a) @ d / ((d @ d) or 1), 0, 1) * d - p)))


def _en_la_cuerda(n: dict, X: np.ndarray, r: float) -> int | None:
    """El punto de la cuerda que nombra n; el chicote, su final. None si nombra otra cuerda."""
    d = np.hypot(*(X - n["punto"]).T)
    if n["texto"] == "Chicote":
        return len(X) - 1 if d[-1] < 2 * r else None
    return int(d.argmin()) if d.min() < 1.5 * r else None


def estorbos(v: dict) -> list[str]:
    """Lo que se estorban los nombres de una imagen medida con MEDIR."""
    out, r = [], max(c["r"] for c in v["cuerdas"])
    for i, a in enumerate(v["nombres"]):
        for j, b in enumerate(v["nombres"]):
            if i == j:
                continue
            A, B = a["caja"], b["caja"]
            if i < j and min(A[2], B[2]) > max(A[0], B[0]) and min(A[3], B[3]) > max(A[1], B[1]):
                out.append(f"«{a['texto']}» y «{b['texto']}» se tapan")
            if _pasa_por(a["punto"], a["lugar"], B):
                out.append(f"la línea de «{a['texto']}» pasa por «{b['texto']}»")
            if i < j and _cruzan(a["punto"], a["lugar"], b["punto"], b["lugar"]):
                out.append(f"las líneas de «{a['texto']}» y «{b['texto']}» se cruzan")
            if b["texto"] == "Chicote" and _a_la_linea(b["punto"], a["punto"], a["lugar"]) < PUNTA * r:
                out.append(f"la línea de «{a['texto']}» pasa por la punta del chicote")
            for c in v["cuerdas"]:
                X = np.array(c["pts"])
                kb = _en_la_cuerda(b, X, c["r"])
                if kb is None:
                    continue
                ka, s = _en_la_cuerda(a, X, c["r"]), np.arange(len(X)) * c["largo"] / (len(X) - 1)
                db = np.abs(s - s[kb])
                ajena = (db <= EXTREMO) & (True if ka is None else db < np.abs(s - s[ka]))
                dentro = np.hypot(np.clip(np.maximum(A[0] - X[:, 0], X[:, 0] - A[2]), 0, None),
                                  np.clip(np.maximum(A[1] - X[:, 1], X[:, 1] - A[3]), 0, None)) < c["r"] * (1 - TAPA)
                if (ajena & dentro).any():
                    out.append(f"«{a['texto']}» tapa la cuerda de «{b['texto']}»")
    return out


@pytest.fixture(scope="module")
def pagina_de_impresion(con_chrome):
    with _servidor() as base, chrome() as navegador:
        def medir(img) -> dict:
            contexto = navegador.new_context(viewport={"width": ANCHO, "height": ALTO})
            try:
                pagina = contexto.new_page()
                pagina.goto(base + "index.html", wait_until="load")
                pagina.wait_for_function("window.impresionLista === true", timeout=30000)
                # Sin las mejoras del dibujo, que no mueven los nombres y tardan.
                pagina.evaluate("t => window.dibujar(t)", {**trabajo(img), "mejoras": []})
                return pagina.evaluate(MEDIR)
            finally:
                contexto.close()
        yield medir


@pytest.mark.parametrize("slug", [s.slug for s in nudos_del_libro()])
def test_los_nombres_no_se_estorban(pagina_de_impresion, modelos, slug):
    malas = {}
    for img in imagenes(modelos[slug]):
        v = pagina_de_impresion(img)
        for n in v["nombres"]:
            x0, y0, x1, y1 = n["caja"]
            assert x0 >= 0 and y0 >= 0 and x1 <= ANCHO and y1 <= ALTO, (img.nombre, n["texto"])
        if q := estorbos(v):
            malas[img.nombre] = q
    assert malas == {}


def test_se_nota_cuando_los_nombres_se_estorban():
    """La medida misma, con una cuerda recta: bien puestos no dicen nada, y cada estorbo se nota."""
    cuerda = {"r": 10, "largo": 30, "pts": [[x, 300] for x in range(0, 601, 5)]}
    n = lambda texto, x, y, px_, py=300: {"texto": texto, "caja": [x - 50, y - 15, x + 50, y + 15], "punto": [px_, py], "lugar": [x, y]}
    ver = lambda *nombres: " ".join(estorbos({"nombres": list(nombres), "cuerdas": [cuerda]}))
    chicote = n("Chicote", 600, 240, 600)
    assert ver(n("Firme", 40, 240, 40), chicote) == ""
    assert "se tapan" in ver(n("Firme", 560, 240, 40), chicote)
    assert "pasa por «Chicote»" in ver(n("Firme", 600, 180, 560), chicote)
    assert "punta del chicote" in ver(n("Firme", 700, 318, 560), n("Chicote", 520, 200, 600))
    assert "tapa la cuerda de «Chicote»" in ver(n("Firme", 560, 300, 40), chicote)
