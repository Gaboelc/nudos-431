"""La prueba de la tarjeta del paso (tasks/t/aspecto-videos.md): cómo dejar de tapar la cuerda. Nada de esto entra en los videos.

    python -m nudos.prueba_tarjeta medir [<slug>…]   # con el procesador: cuánto tapa cada salida, en todos los nudos atados
    python -m nudos.prueba_tarjeta preparar          # con el procesador: el peor cuadro de cada caso, con las dos cámaras
    python -m nudos.prueba_tarjeta dibujar           # con la tarjeta gráfica: va dentro del candado (docs/comandos.md)
    python -m nudos.prueba_tarjeta lamina            # con Edge: pone la tarjeta y arma la lámina

A, la de hoy. B, la tarjeta va a otra esquina en los pasos en que tapa (`elegir`): los cuadros de Blender no cambian, porque
la tarjeta se pone al componer. C, la cámara le deja su franja en esos pasos (`con_franja`): la tarjeta no se mueve, pero el
nudo sale más chico y esos cuadros se dibujan de nuevo.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest import mock

import numpy as np

from .prueba_tarjeta_tapa import CADA, FORMATO, MINIMO, cajas, dentro, proyectar

# La peor de la medida del 22 dic y las dos de la revisión: el nudo, el paso y su rótulo.
CASOS = {"liberacion": ("nudo-de-liberacion-rapida", 3, "Liberación rápida, paso 3"),
         "as": ("as-de-guia", 5, "As de guía, paso 5"),
         "eslinga": ("eslinga-de-andamio", 4, "Eslinga de andamio, paso 4")}
OPCIONES = [("A", "La de hoy"), ("B", "La tarjeta cambia de esquina"), ("C", "La cámara le deja su franja")]
ESQUINAS = ("abajo-izquierda", "abajo-derecha", "arriba-izquierda", "arriba-derecha")      # en el orden en que se prefieren
PESO = 4.0             # tapar lo resaltado pesa esto más que tapar otra cuerda
GANA = 0.5             # la tarjeta se muda solo si así tapa menos de esta parte de lo que tapaba
AIRE = 24              # px de CSS entre la tarjeta y el nudo, cuando la cámara le deja su franja
CSS = {"abajo-izquierda": "", "abajo-derecha": "left: auto; right: 96px;", "arriba-izquierda": "bottom: auto; top: 76px;",
       "arriba-derecha": "left: auto; right: 96px; bottom: auto; top: 76px;"}


# --------------------------------------------------------------------------
# Las salidas (solo cuentas)
# --------------------------------------------------------------------------
def en_esquina(caja, esquina: str, css=(1920, 1080)) -> list[float]:
    """La caja de la tarjeta, medida abajo a la izquierda, puesta en otra esquina con los mismos márgenes."""
    x0, y0, x1, y1 = caja
    if esquina.endswith("derecha"):
        x0, x1 = css[0] - x1, css[0] - x0
    if esquina.startswith("arriba"):
        y0, y1 = css[1] - y1, css[1] - y0
    return [x0, y0, x1, y1]


def costo(m: dict) -> float:
    return PESO * m["resaltada"] + m["otra"]


def elegir(por_esquina: dict[str, dict]) -> str:
    """La esquina de la tarjeta en un paso: la de siempre, salvo que tape cuerda y haya otra que tape mucho menos."""
    hoy = por_esquina[ESQUINAS[0]]
    mejor = min(ESQUINAS, key=lambda e: (costo(por_esquina[e]), ESQUINAS.index(e)))
    return mejor if costo(por_esquina[mejor]) < GANA * costo(hoy) else ESQUINAS[0]


def franja(area, caja, css=(1920, 1080)) -> tuple:
    """El área útil del cuadro sin la franja de la tarjeta: termina AIRE px arriba de ella."""
    return (*area[:3], min(area[3], (caja[1] - AIRE) / css[1]))


# --------------------------------------------------------------------------
# El montaje con cada salida
# --------------------------------------------------------------------------
def montado(slug: str, areas: dict | None = None):
    """El modelo y el montaje de un nudo con su atado guardado. `areas`: por paso, el área útil que usa su cámara."""
    os.environ["NUDOS_MOTOR"] = "1"
    from . import guion, montaje
    from . import video as V
    from .prueba_aspecto_videos import _guardado
    modelo, tramos, _ = _guardado(slug)
    partes = guion.revisado(modelo.spec)
    hoy = V.tomas

    def tomas(*a, **kw):
        ts, az = hoy(*a, **kw)
        for area in sorted(set((areas or {}).values())):
            with mock.patch.dict(V.FORMATOS[FORMATO], area=area):
                otras, _ = hoy(*a, **kw)
            ts = {n: otras[n] if areas.get(n) == area else t for n, t in ts.items()}
        return ts, az

    with mock.patch.object(V, "tomas", tomas):
        return modelo, montaje.montar(modelo, tramos, FORMATO, montaje.voces_disponibles(partes), partes)


def tapado(mo, t: dict, caja, css) -> dict:
    """En el paso de la tarjeta `t`: los segundos en que `caja` tapa lo resaltado y otra cuerda, el cuadro en que más tapa, y
    cuánto mide la cuerda en la pantalla (la mediana de px por d)."""
    from .video import visto
    out, peor, escalas = {"resaltada": 0.0, "otra": 0.0, "cuadro": None}, 0.0, []
    for i in range(int(t["desde"] * mo.fps), min(len(mo.cuadros), int(t["hasta"] * mo.fps)), int(CADA * mo.fps)):
        c = mo.cuadros[i]
        X, s = visto(c, mo.h)
        xy = proyectar(c.camara, np.asarray(X, float), css)
        tapa = dentro(xy, caja)
        r = np.zeros(len(X), bool) if not c.resaltado else (s >= c.resaltado[0]) & (s <= c.resaltado[1])
        a, b = float((tapa & r).sum() * mo.h), float((tapa & ~r).sum() * mo.h)
        out["resaltada"] += CADA * (a > MINIMO)
        out["otra"] += CADA * (b > MINIMO)
        if PESO * a + b > peor:
            peor, out["cuadro"] = PESO * a + b, i
        d = float(np.linalg.norm(np.asarray(c.camara["pos"], float) - np.asarray(c.camara["target"], float)))
        escalas.append(css[1] / (2 * d * math.tan(math.radians(c.camara["fov"]) / 2)))
    out["px_por_d"] = float(np.median(escalas)) if escalas else 0.0
    return {k: round(v, 1) if isinstance(v, float) else v for k, v in out.items()}


def medir(slug: str) -> dict:
    """Por paso, cuánto tapa la tarjeta hoy (A), en la esquina elegida (B) y con la cámara que le deja su franja (C)."""
    from .video import FORMATOS
    css, area = FORMATOS[FORMATO]["css"], FORMATOS[FORMATO]["area"]
    _, mo = montado(slug)
    ts = [t for t in mo.tarjetas if t["tipo"] == "paso"]
    cs = cajas(ts, css)
    out = {}
    for t, caja in zip(ts, cs):
        por = {e: tapado(mo, t, en_esquina(caja, e, css), css) for e in ESQUINAS}
        e = elegir(por)
        out[t["n"]] = {"caja": caja, "esquina": e, "A": por[ESQUINAS[0]], "B": por[e]}
    mal = {n: franja(area, v["caja"], css) for n, v in out.items() if costo(v["A"]) > 0}
    otro = montado(slug, mal)[1] if mal else mo
    for t in (t for t in otro.tarjetas if t["tipo"] == "paso"):
        out[t["n"]]["C"] = tapado(otro, t, out[t["n"]]["caja"], css)
    return out


def _uno(slug: str):
    try:
        return slug, medir(slug)
    except Exception as e:       # un nudo que hoy no se arma no detiene a los demás
        return slug, {"no se pudo": f"{type(e).__name__}: {e}"[:200]}


def _ruta() -> Path:
    from .prueba_aspecto_videos import TRABAJO
    return TRABAJO / "tarjeta-salidas.json"


def medir_todos(*slugs: str) -> dict:
    """Todos los nudos con el atado guardado, de a tres, y el total de cada salida."""
    from . import RAIZ
    from .video import carpeta_cuadros
    slugs = slugs or sorted(p.parent.name for p in carpeta_cuadros("").glob("*/atado.npz")
                            if (RAIZ / "specs" / f"{p.parent.name}.yaml").exists())
    os.environ["NUDOS_PROCESOS"] = "1"
    todo = json.loads(_ruta().read_text(encoding="utf-8")) if _ruta().exists() else {}
    with ProcessPoolExecutor(3) as pool:
        for slug, r in pool.map(_uno, slugs):
            todo[slug] = r
            _ruta().write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
            if "no se pudo" in r:
                print(slug, r, flush=True)
                continue
            for n, v in r.items():
                if costo(v["A"]):
                    print(slug, n, v["esquina"], {o: (v[o]["resaltada"], v[o]["otra"], v[o]["px_por_d"]) for o in "ABC"},
                          flush=True)
    for o in "ABC":
        vs = [v[o] for r in todo.values() if "no se pudo" not in r for v in r.values()]
        print(o, "lo resaltado", round(sum(v["resaltada"] for v in vs), 1), "s; otra cuerda",
              round(sum(v["otra"] for v in vs), 1), "s;", sum(costo(v) > 0 for v in vs), "pasos")
    return todo


# --------------------------------------------------------------------------
# Los cuadros de la lámina
# --------------------------------------------------------------------------
def _preparar_uno(caso: str) -> str:
    """El cuadro en que más tapa, con la cámara de hoy (para A y B) y con la que deja la franja (para C)."""
    from .prueba_aspecto_videos import TRABAJO, guardar_toma
    from .video import FORMATOS
    slug, n, _ = CASOS[caso]
    css, area = FORMATOS[FORMATO]["css"], FORMATOS[FORMATO]["area"]
    v = medir(slug)
    k = v[n]["A"]["cuadro"]
    mal = {m: franja(area, x["caja"], css) for m, x in v.items() if costo(x["A"]) > 0}
    modelo, mo = montado(slug)
    lineas = [guardar_toma(f"tarjeta-{caso}", modelo, mo, k)]
    modelo, mo_c = montado(slug, mal)
    lineas.append(guardar_toma(f"tarjeta-{caso}-C", modelo, mo_c, k))
    (TRABAJO / f"tarjeta-{caso}-datos.json").write_text(json.dumps(
        {"tarjetas": [t for t in mo.tarjetas if t["tipo"] == "paso"], "t": k / mo.fps, "medida": v[n]}), encoding="utf-8")
    return "\n".join(lineas)


def preparar() -> None:
    os.environ["NUDOS_PROCESOS"] = "1"
    with ProcessPoolExecutor(len(CASOS)) as pool:
        for x in pool.map(_preparar_uno, CASOS):
            print(x, flush=True)


def dibujar() -> None:
    """Las dos cámaras de cada caso, con el naranja elegido, en un solo Blender."""
    from . import prueba_aspecto_videos as P
    casos = [f"tarjeta-{c}{x}" for c in CASOS for x in ("", "-C")]
    P.dibujar(casos, [{"clave": "D", "resaltado": "real-vivo"}], "tarjeta", False)


def con_tarjeta(im, tarjetas: list[dict], t: float, esquina: str):
    """El cuadro ya terminado con la tarjeta del paso encima, con su vidrio, como la pone `armado._componer`."""
    import io

    from PIL import Image

    from .armado import DESENFOQUE_VIDRIO, vidrio
    from .imprimir import chrome
    from .tarjetas import pagina_video
    tam = im.size
    with chrome() as nav:
        pg = nav.new_page(viewport={"width": tam[0], "height": tam[1]})
        pg.set_content(pagina_video(tarjetas, FORMATO), wait_until="load")
        pg.evaluate("() => window.listo")
        pg.add_style_tag(content=f".t-paso {{ {CSS[esquina]} }}")
        pg.evaluate("t => window.cuadro(t)", t)
        ver = Image.open(io.BytesIO(pg.screenshot(type="png", omit_background=True))).convert("RGBA")
        pg.evaluate("() => window.vidrio(true)")
        forma = Image.open(io.BytesIO(pg.screenshot(type="png", omit_background=True))).getchannel("A")
    im = vidrio(im.convert("RGB"), forma, (0, 0), DESENFOQUE_VIDRIO).convert("RGBA")
    im.alpha_composite(ver)
    return im.convert("RGB")


def lamina(ancho: int = 960) -> None:
    """Una columna por salida y una fila por caso, con los segundos en que tapa lo resaltado y otra cuerda."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, TRABAJO, _letra, terminado
    alto, m, titulo, pie = ancho * 9 // 16, 24, 84, 96
    hoja = Image.new("RGB", (m + (ancho + m) * 3, titulo + (alto + pie) * len(CASOS) + m), "white")
    d = ImageDraw.Draw(hoja)
    for i, (o, rotulo) in enumerate(OPCIONES):
        d.text((m + i * (ancho + m), 16), f"{o}. {rotulo}", fill="#16202f", font=_letra(40, True))
        for f, (caso, (_, _, nombre)) in enumerate(CASOS.items()):
            x = json.loads((TRABAJO / f"tarjeta-{caso}-datos.json").read_text(encoding="utf-8"))
            q = x["medida"]
            im = terminado(TRABAJO / "tarjeta" / f"tarjeta-{caso}{'-C' if o == 'C' else ''}-D.png")
            im = con_tarjeta(im, x["tarjetas"], x["t"], q["esquina"] if o == "B" else ESQUINAS[0])
            px, py = m + i * (ancho + m), titulo + f * (alto + pie)
            hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (px, py))
            tapa = f"Tapa lo resaltado: {q[o]['resaltada']:.0f} s     Otra cuerda: {q[o]['otra']:.0f} s"
            d.text((px, py + alto + 6), tapa, fill="#16202f", font=_letra(30, True))
            chico = f"Nudo {100 * (1 - q['C']['px_por_d'] / q['A']['px_por_d']):.0f} % más chico" if o == "C" else ""
            d.text((px, py + alto + 48), nombre if i == 0 else chico, fill="#586273", font=_letra(24))
    hoja.save(DESTINO / "tarjeta.png")


if __name__ == "__main__":
    {"medir": medir_todos, "preparar": preparar, "dibujar": dibujar, "lamina": lamina}[sys.argv[1]](*sys.argv[2:])
