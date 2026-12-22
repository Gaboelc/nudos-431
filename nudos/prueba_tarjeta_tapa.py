"""Dónde la tarjeta del paso tapa la cuerda, en el paso a paso del video, sin dibujar nada (tasks/t/aspecto-videos.md):

    python -m nudos.prueba_tarjeta_tapa [<slug>…]

Monta el video de cada nudo con su atado guardado y proyecta, cada CADA s, la cuerda que se ve; la caja de la tarjeta la
da Edge. Cuenta los segundos con la tarjeta puesta en que tapa la parte resaltada y en que tapa cualquier otra. Un paso
cuenta cuando tapa más de MINIMO d de cuerda.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

CADA = 0.2
MINIMO = 0.5      # d de cuerda: un roce con el borde de la tarjeta no es tapar
FORMATO = "horizontal"


def dentro(xy: np.ndarray, caja) -> np.ndarray:
    x0, y0, x1, y1 = caja
    return (xy[:, 0] > x0) & (xy[:, 0] < x1) & (xy[:, 1] > y0) & (xy[:, 1] < y1)


def proyectar(c: dict, P: np.ndarray, css) -> np.ndarray:
    """Como `montaje._proyectar`, con todos los puntos a la vez."""
    from .video import _mirar
    M = _mirar(np.asarray(c["pos"], float), np.asarray(c["target"], float))
    q = (P - M[:3, 3]) @ M[:3, :3]
    k = -q[:, 2] * np.tan(np.radians(c["fov"]) / 2)
    return np.column_stack([css[0] / 2 * (1 + q[:, 0] / (k * c["aspecto"])), css[1] / 2 * (1 - q[:, 1] / k)])


def cajas(tarjetas: list[dict], css) -> list:
    """La caja (px de CSS) de cada tarjeta, ya quieta, medida en Edge."""
    from .imprimir import chrome
    from .tarjetas import MARGEN_CAJA, pagina_video
    with chrome() as navegador:
        pg = navegador.new_page(viewport={"width": css[0], "height": css[1]})
        pg.set_content(pagina_video(tarjetas, FORMATO), wait_until="load")
        pg.evaluate("() => window.listo")
        out = []
        for t in tarjetas:
            c = pg.evaluate("t => window.cuadro(t)", (t["desde"] + t["hasta"]) / 2)
            out.append([c[0] + MARGEN_CAJA, c[1] + MARGEN_CAJA, c[2] - MARGEN_CAJA, c[3] - MARGEN_CAJA])
    return out


def medir(slug: str) -> dict:
    os.environ["NUDOS_MOTOR"] = "1"
    from . import guion, montaje
    from .prueba_aspecto_videos import _guardado
    from .video import FORMATOS, visto
    modelo, tramos, _ = _guardado(slug)
    partes = guion.revisado(modelo.spec)
    mo = montaje.montar(modelo, tramos, FORMATO, montaje.voces_disponibles(partes), partes)
    css = FORMATOS[FORMATO]["css"]
    ts = [t for t in mo.tarjetas if t["tipo"] == "paso"]
    pasos = {}
    for t, caja in zip(ts, cajas(ts, css)):
        n = {"resaltada": 0, "otra": 0, "todos": 0}
        mas = 0.0
        for i in range(int(t["desde"] * mo.fps), min(len(mo.cuadros), int(t["hasta"] * mo.fps)), int(CADA * mo.fps)):
            c = mo.cuadros[i]
            X, s = visto(c, mo.h)
            tapa = dentro(proyectar(c.camara, np.asarray(X, float), css), caja)
            r = np.zeros(len(X), bool) if not c.resaltado else (s >= c.resaltado[0]) & (s <= c.resaltado[1])
            n["todos"] += 1
            n["resaltada"] += int((tapa & r).sum() * mo.h > MINIMO)
            n["otra"] += int((tapa & ~r).sum() * mo.h > MINIMO)
            mas = max(mas, float(tapa.sum() * mo.h))
        pasos[t["n"]] = {"segundos": round(n["todos"] * CADA, 1), "tapa_resaltada": round(n["resaltada"] * CADA, 1),
                         "tapa_otra": round(n["otra"] * CADA, 1), "lo_mas_d": round(mas, 1),
                         "caja": [round(v) for v in caja]}
    return pasos


def _uno(slug: str):
    try:
        return slug, medir(slug)
    except Exception as e:       # un nudo que hoy no se arma no detiene a los demás
        return slug, {"no se pudo": f"{type(e).__name__}: {e}"[:200]}


def main(slugs: list[str]) -> None:
    from .prueba_aspecto_videos import TRABAJO
    from . import RAIZ
    from .video import carpeta_cuadros
    slugs = slugs or sorted(p.parent.name for p in carpeta_cuadros("").glob("*/atado.npz")
                            if (RAIZ / "specs" / f"{p.parent.name}.yaml").exists())
    os.environ["NUDOS_PROCESOS"] = "1"
    ruta = TRABAJO / "tarjeta.json"
    todo = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    with ProcessPoolExecutor(3) as pool:
        for slug, r in pool.map(_uno, slugs):
            todo[slug] = r
            ruta.write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
            print(slug, r if "no se pudo" in r else {n: (v["tapa_resaltada"], v["tapa_otra"], v["lo_mas_d"]) for n, v in r.items()},
                  flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
