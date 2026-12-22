"""La prueba de la tarjeta del paso (tasks/t/aspecto-videos.md): cómo dejar de tapar la cuerda. Nada de esto entra en los videos.

    python -m nudos.prueba_tarjeta medir [<slug>…]   # con el procesador: cuánto tapa cada salida, en todos los nudos atados
    python -m nudos.prueba_tarjeta preparar          # con el procesador: el peor cuadro de cada caso, con las dos cámaras
    python -m nudos.prueba_tarjeta dibujar           # con la tarjeta gráfica: va dentro del candado (docs/comandos.md)
    python -m nudos.prueba_tarjeta lamina            # con Edge: pone la tarjeta y arma la lámina

A, la de hoy. B, la tarjeta se ajusta a su texto (con el título en dos renglones le sobra casi la mitad del ancho) y va
abajo al lado libre (`al_lado`): los cuadros de Blender no cambian, porque la tarjeta se pone al componer. C, la
cámara le deja su franja en esos pasos (`franja`): la tarjeta, ya ajustada, no se mueve, pero el nudo sale más chico y esos
cuadros se dibujan de nuevo.
"""
from __future__ import annotations

import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from unittest import mock

import numpy as np

from .prueba_tarjeta_tapa import CADA, FORMATO, MINIMO, cajas, dentro, proyectar

# Las tres peores de la medida entre los 33: el nudo, el paso y su rótulo. Los pilotos no se rehacen.
CASOS = {"liberacion": ("nudo-de-liberacion-rapida", 3, "Liberación rápida, paso 3"),
         "pescador": ("pescador-doble", 5, "Pescador doble, paso 5"),
         "cornamusa": ("vuelta-de-cornamusa", 4, "Vuelta de cornamusa, paso 4")}
OPCIONES = [("A", "La de hoy"), ("B", "Ajustada, abajo y al lado libre"), ("C", "Ajustada, y la cámara le deja su franja")]
ESQUINAS = ("abajo-izquierda", "abajo-derecha")      # arriba no: ahí tapa el palo de los nudos que lo llevan
PESO = 4.0             # tapar lo resaltado pesa esto más que tapar otra cuerda
GANA = 0.5             # la tarjeta se muda solo si así tapa menos de esta parte de lo que tapaba
PALO = 0.03            # la parte de lo que se ve del palo o de la tabla que puede tapar sin contar
AIRE = 24              # px de CSS entre la tarjeta y el nudo, cuando la cámara le deja su franja
CSS = {"abajo-izquierda": "", "abajo-derecha": "left: auto; right: 96px;"}
# Al partirse en dos renglones, el título se queda con todo su ancho máximo: aquí, con el de su renglón más largo.
AJUSTAR = """() => { const t = document.querySelector(".t-paso .titulo"); t.style.width = ""; const r = document.createRange();
  r.selectNodeContents(t); const k = t.getBoundingClientRect().width / t.offsetWidth;
  const xs = [...r.getClientRects()]; const an = Math.max(...xs.map((c) => c.right)) - Math.min(...xs.map((c) => c.left));
  t.style.width = Math.ceil(an / k + 1) + "px"; const q = document.querySelector(".t-paso").getBoundingClientRect();
  return [q.left, q.top, q.right, q.bottom]; }"""
CUENTAS = ("resaltada", "otra", "numeros", "palo")


# --------------------------------------------------------------------------
# Las salidas (solo cuentas)
# --------------------------------------------------------------------------
def en_esquina(caja, esquina: str, css=(1920, 1080)) -> list[float]:
    """La caja de la tarjeta, medida abajo a la izquierda, puesta al otro lado con el mismo margen."""
    x0, y0, x1, y1 = caja
    return [css[0] - x1, y0, css[0] - x0, y1] if esquina.endswith("derecha") else [x0, y0, x1, y1]


def costo(m: dict) -> float:
    """Un número de vuelta tapado pesa como lo resaltado: los dos son lo que el paso enseña."""
    return PESO * (m["resaltada"] + m["numeros"]) + m["otra"] + m["palo"]


def choca(caja, centro, radio: float) -> bool:
    """Si la caja toca el círculo de un número."""
    x, y = centro
    return math.hypot(x - min(max(x, caja[0]), caja[2]), y - min(max(y, caja[1]), caja[3])) < radio


def al_lado(pasos: list[dict[str, dict]], hoy: list[dict]) -> list[str]:
    """El lado de la tarjeta en cada paso, siempre abajo: se queda donde estaba, salvo que tape y al otro lado tape menos de la
    mitad (GANA). Así no salta por todo el cuadro. Nunca va a un lado en que tape lo resaltado más que la de `hoy`."""
    esta, out = ESQUINAS[0], []
    for p, a in zip(pasos, hoy):
        peor = {e: p[e]["resaltada"] > a["resaltada"] for e in ESQUINAS}
        otro = next(e for e in ESQUINAS if e != esta)
        if not peor[otro] and (peor[esta] or costo(p[otro]) < GANA * costo(p[esta])):
            esta = otro
        out.append(esta)
    return out


def franja(area, caja, css=(1920, 1080)) -> tuple:
    """El área útil del cuadro sin la franja de la tarjeta: termina AIRE px arriba de ella."""
    return (*area[:3], min(area[3], (caja[1] - AIRE) / css[1]))


# --------------------------------------------------------------------------
# El montaje con cada salida
# --------------------------------------------------------------------------
@lru_cache(maxsize=2)
def _guardado(slug: str):
    """El modelo, su atado y sus poses, una vez por nudo: el montaje pide las poses varias veces, y las de la liberación
    rápida toman un minuto o dos cada una."""
    from .animar import poses_atado
    from .prueba_aspecto_videos import _guardado as leer
    modelo, tramos, _ = leer(slug)
    return modelo, tramos, poses_atado(modelo)


def montado(slug: str, areas: dict | None = None):
    """El modelo y el montaje de un nudo con su atado guardado. `areas`: por paso, el área útil que usa su cámara."""
    os.environ["NUDOS_MOTOR"] = "1"
    from . import animar, guion, montaje
    from . import video as V
    modelo, tramos, poses = _guardado(slug)
    partes = guion.revisado(modelo.spec)
    hoy = V.tomas

    def tomas(*a, **kw):
        ts, az = hoy(*a, **kw)
        for area in sorted(set((areas or {}).values())):
            with mock.patch.dict(V.FORMATOS[FORMATO], area=area):
                otras, _ = hoy(*a, **kw)
            ts = {n: otras[n] if areas.get(n) == area else t for n, t in ts.items()}
        return ts, az

    with mock.patch.object(V, "tomas", tomas), mock.patch.object(animar, "poses_atado", lambda m: list(poses)):
        return modelo, montaje.montar(modelo, tramos, FORMATO, montaje.voces_disponibles(partes), partes)


def ajustadas(tarjetas: list[dict], css) -> list:
    """La caja de cada tarjeta del paso ajustada a su texto, medida en Edge."""
    from .imprimir import chrome
    from .tarjetas import pagina_video
    with chrome() as nav:
        pg = nav.new_page(viewport={"width": css[0], "height": css[1]})
        pg.set_content(pagina_video(tarjetas, FORMATO), wait_until="load")
        pg.evaluate("() => window.listo")
        out = []
        for t in tarjetas:
            pg.evaluate("t => window.cuadro(t)", (t["desde"] + t["hasta"]) / 2)
            out.append(pg.evaluate(AJUSTAR))
    return out


def muestras(mallas: list[dict], n: int = 1500) -> np.ndarray:
    """Puntos repartidos parejo en la superficie del palo o de la tabla."""
    ts = [np.asarray(m["pos"], float).reshape(-1, 3)[np.asarray(m["idx"], int).reshape(-1, 3)] for m in mallas]
    if not ts:
        return np.empty((0, 3))
    T = np.vstack(ts)
    area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    azar = np.random.default_rng(1)
    k = azar.choice(len(T), n, p=area / area.sum())
    u, v = np.sqrt(azar.random(n)), azar.random(n)
    return T[k, 0] * (1 - u)[:, None] + T[k, 1] * (u * (1 - v))[:, None] + T[k, 2] * (u * v)[:, None]


def tapados(mo, t: dict, cajas_: dict, css, palo: np.ndarray) -> dict:
    """En el paso de la tarjeta `t`, para cada caja: los segundos en que tapa lo resaltado, otra cuerda, un número de vuelta y
    el palo o la tabla; el cuadro en que más cuerda tapa; y cuánto mide la cuerda en la pantalla (la mediana de px por d)."""
    from .montaje import RADIO_NUMERO
    from .video import visto
    numeros: dict[int, list] = {}
    for v in mo.tarjetas:
        for t0, x, y in v["ruta"] if v["tipo"] == "vuelta" else ():
            if t0 >= v["desde"]:
                numeros.setdefault(int(round(t0 * mo.fps)), []).append((x, y))
    out = {e: {**dict.fromkeys(CUENTAS, 0.0), "cuadro": None, "peor": 0.0} for e in cajas_}
    escalas = []
    for i in range(int(t["desde"] * mo.fps), min(len(mo.cuadros), int(t["hasta"] * mo.fps)), int(CADA * mo.fps)):
        c = mo.cuadros[i]
        X, s = visto(c, mo.h)
        xy = proyectar(c.camara, np.asarray(X, float), css)
        r = np.zeros(len(X), bool) if not c.resaltado else (s >= c.resaltado[0]) & (s <= c.resaltado[1])
        P = proyectar(c.camara, palo, css) if len(palo) else palo[:, :2]
        P = P[dentro(P, (0, 0, *css))]
        for e, caja in cajas_.items():
            tapa, m = dentro(xy, caja), out[e]
            a, b = float((tapa & r).sum() * mo.h), float((tapa & ~r).sum() * mo.h)
            m["resaltada"] += CADA * (a > MINIMO)
            m["otra"] += CADA * (b > MINIMO)
            m["numeros"] += CADA * any(choca(caja, p, RADIO_NUMERO) for p in numeros.get(i, ()))
            m["palo"] += CADA * (len(P) > 0 and float(dentro(P, caja).mean()) > PALO)
            if PESO * a + b > m["peor"]:
                m["peor"], m["cuadro"] = PESO * a + b, i
        d = float(np.linalg.norm(np.asarray(c.camara["pos"], float) - np.asarray(c.camara["target"], float)))
        escalas.append(css[1] / (2 * d * math.tan(math.radians(c.camara["fov"]) / 2)))
    px = float(np.median(escalas)) if escalas else 0.0
    return {e: {k: round(v, 1) if isinstance(v, float) else v for k, v in {**m, "px_por_d": px}.items()} for e, m in out.items()}


def cambian(mo, otro) -> int:
    """Los cuadros en que la cámara de `otro` no es la de `mo`: hay que dibujarlos otra vez."""
    def cam(c):
        return np.r_[np.asarray(c.camara["pos"], float), np.asarray(c.camara["target"], float), c.camara["fov"]]
    return sum(a.camara is not None and not np.allclose(cam(a), cam(b), atol=1e-4) for a, b in zip(mo.cuadros, otro.cuadros))


def medir(slug: str) -> dict:
    """Por paso, cuánto tapa la tarjeta hoy (A), ajustada a su texto a cada lado (`por`) y en el elegido (B), y ajustada
    con la cámara que le deja su franja (C)."""
    from .prueba_atar import mallas_anfitrion
    from .video import FORMATOS
    css, area = FORMATOS[FORMATO]["css"], FORMATOS[FORMATO]["area"]
    modelo, mo = montado(slug)
    palo = muestras(mallas_anfitrion(modelo))
    ts = [t for t in mo.tarjetas if t["tipo"] == "paso"]
    out = {}
    for t, ancha, justa in zip(ts, cajas(ts, css), ajustadas(ts, css)):
        q = tapados(mo, t, {"A": ancha, **{e: en_esquina(justa, e, css) for e in ESQUINAS}}, css, palo)
        out[t["n"]] = {"caja": ancha, "ajustada": justa, "A": q.pop("A"), "por": q}
    mal = {n: franja(area, v["caja"], css) for n, v in out.items() if v["A"]["resaltada"] or v["A"]["otra"]}
    otro = montado(slug, mal)[1] if mal else mo
    rehacer = {"rehacer": cambian(mo, otro), "cuadros": len(mo.cuadros)}
    for t, lado in zip((t for t in otro.tarjetas if t["tipo"] == "paso"), al_lado([v["por"] for v in out.values()], [v["A"] for v in out.values()])):
        v = out[t["n"]]
        v["esquina"], v["B"] = lado, v["por"][lado]
        v["C"] = {**tapados(otro, t, {"C": v["ajustada"]}, css, palo)["C"], **rehacer}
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
    """Todos los nudos con el atado guardado, de a dos, y el total de cada salida."""
    from . import RAIZ
    from .video import carpeta_cuadros
    slugs = slugs or sorted(p.parent.name for p in carpeta_cuadros("").glob("*/atado.npz")
                            if (RAIZ / "specs" / f"{p.parent.name}.yaml").exists())
    os.environ["NUDOS_PROCESOS"] = "1"
    todo = json.loads(_ruta().read_text(encoding="utf-8")) if _ruta().exists() else {}
    with ProcessPoolExecutor(2) as pool:
        for slug, r in pool.map(_uno, slugs):
            todo[slug] = r
            _ruta().write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
            if "no se pudo" in r:
                print(slug, r, flush=True)
                continue
            for n, v in r.items():
                if costo(v["A"]) or costo(v["B"]):
                    print(slug, n, v["esquina"], {o: [v[o][x] for x in (*CUENTAS, "px_por_d")] for o in "ABC"},
                          v["C"]["rehacer"], "de", v["C"]["cuadros"], flush=True)
    pasos = [v for r in todo.values() if "no se pudo" not in r for v in r.values()]
    for rotulo, de in (("A", lambda v: v["A"]), ("Ajustada, sin moverla", lambda v: v["por"][ESQUINAS[0]]),
                       ("B", lambda v: v["B"]), ("C", lambda v: v["C"])):
        print(rotulo, {k: round(sum(de(v)[k] for v in pasos), 1) for k in CUENTAS},
              sum(costo(de(v)) > 0 for v in pasos), "pasos", flush=True)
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
    v = {int(m): x for m, x in json.loads(_ruta().read_text(encoding="utf-8"))[slug].items()}      # de `medir`
    k = v[n]["A"]["cuadro"]
    mal = {m: franja(area, x["caja"], css) for m, x in v.items() if x["A"]["resaltada"] or x["A"]["otra"]}
    modelo, mo = montado(slug)
    lineas = [guardar_toma(f"tarjeta-{caso}", modelo, mo, k)]
    modelo, mo_c = montado(slug, mal)
    lineas.append(guardar_toma(f"tarjeta-{caso}-C", modelo, mo_c, k))
    (TRABAJO / f"tarjeta-{caso}-datos.json").write_text(json.dumps(
        {"tarjetas": [t for t in mo.tarjetas if t["tipo"] == "paso"], "t": k / mo.fps}), encoding="utf-8")
    return "\n".join(lineas)


def preparar() -> None:
    os.environ["NUDOS_PROCESOS"] = "1"
    with ProcessPoolExecutor(2) as pool:
        for x in pool.map(_preparar_uno, CASOS):
            print(x, flush=True)


def dibujar() -> None:
    """Las dos cámaras de cada caso, con el naranja elegido, en un solo Blender."""
    from . import prueba_aspecto_videos as P
    casos = [f"tarjeta-{c}{x}" for c in CASOS for x in ("", "-C")]
    P.dibujar(casos, [{"clave": "D", "resaltado": "real-vivo"}], "tarjeta", False)


def con_tarjeta(im, tarjetas: list[dict], t: float, esquina: str, ajustada: bool):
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
        if ajustada:
            pg.evaluate(AJUSTAR)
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
    d, salidas = ImageDraw.Draw(hoja), json.loads(_ruta().read_text(encoding="utf-8"))
    for i, (o, rotulo) in enumerate(OPCIONES):
        d.text((m + i * (ancho + m), 16), f"{o}. {rotulo}", fill="#16202f", font=_letra(40, True))
        for f, (caso, (slug, n, nombre)) in enumerate(CASOS.items()):
            x = json.loads((TRABAJO / f"tarjeta-{caso}-datos.json").read_text(encoding="utf-8"))
            q = salidas[slug][str(n)]
            im = terminado(TRABAJO / "tarjeta" / f"tarjeta-{caso}{'-C' if o == 'C' else ''}-D.png")
            im = con_tarjeta(im, x["tarjetas"], x["t"], q["esquina"] if o == "B" else ESQUINAS[0], o != "A")
            px, py = m + i * (ancho + m), titulo + f * (alto + pie)
            hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (px, py))
            tapa = f"Tapa lo resaltado: {q[o]['resaltada']:.0f} s     Otra cuerda: {q[o]['otra']:.0f} s"
            d.text((px, py + alto + 6), tapa, fill="#16202f", font=_letra(30, True))
            chico = (f"Nudo {100 * (1 - q['C']['px_por_d'] / q['A']['px_por_d']):.0f} % más chico. Se dibujan otra vez "
                     f"{q['C']['rehacer']} de {q['C']['cuadros']} cuadros" if o == "C" else "")
            d.text((px, py + alto + 48), nombre if i == 0 else chico, fill="#586273", font=_letra(24))
    hoja.save(DESTINO / "tarjeta.png")


if __name__ == "__main__":
    {"medir": medir_todos, "preparar": preparar, "dibujar": dibujar, "lamina": lamina}[sys.argv[1]](*sys.argv[2:])
