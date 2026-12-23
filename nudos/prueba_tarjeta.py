"""La medida de la tarjeta del paso y un trozo en movimiento (tasks/t/aspecto-videos.md), con el código de los videos
(nudos/lado.py) y el atado guardado, sin mirar su huella. No escribe en las carpetas de los nudos.

    python -m nudos.prueba_tarjeta medir [<slug>…]        # con el procesador: el horizontal y el vertical, de a dos nudos
    python -m nudos.prueba_tarjeta resumen
    python -m nudos.prueba_tarjeta mover <slug> <paso>    # con la tarjeta gráfica, dentro del candado: el paso y el que sigue

La lámina con las tres salidas que vio Gabriel se hizo con el código de bff6dfc6.
"""
from __future__ import annotations

import dataclasses
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from unittest import mock

from .lado import CUENTAS, costo

FORMATOS = ("horizontal", "vertical")
MUCHO = 2.0         # s de lo resaltado: desde aquí, el paso va en la lista de la gestora
ANTES, DESPUES = 4.0, 5.0     # s del trozo en movimiento, a cada lado del cambio de paso


@lru_cache(maxsize=2)
def _guardado(slug: str):
    """El modelo, su atado y sus poses, una vez por nudo: el montaje pide las poses varias veces, y las de la liberación
    rápida toman un minuto o dos cada una."""
    from .animar import poses_atado
    from .prueba_aspecto_videos import _guardado as leer
    modelo, tramos, _ = leer(slug)
    return modelo, tramos, poses_atado(modelo)


def montado(slug: str, formato: str = "horizontal"):
    """El modelo y el montaje de un nudo con su atado guardado."""
    os.environ["NUDOS_MOTOR"] = "1"
    from . import animar, guion, montaje
    modelo, tramos, poses = _guardado(slug)
    reel = formato.endswith("vertical")
    partes = guion.reel(modelo.spec, por_que=True) if reel else guion.revisado(modelo.spec)
    voces = montaje.voces_disponibles(partes)
    with mock.patch.object(animar, "poses_atado", lambda m: list(poses)):
        return modelo, (montaje.montar_reel(modelo, tramos, formato, voces) if reel
                        else montaje.montar(modelo, tramos, formato, voces, partes))


def _uno(slug: str):
    from . import lado
    from .prueba_atar import mallas_anfitrion
    out = {}
    for formato in FORMATOS:
        try:
            modelo, mo = montado(slug, formato)
            out[formato] = lado.medir(mo, mallas_anfitrion(modelo), _trabajo() / "cajas" / f"{slug}.json")
        except Exception as e:       # un nudo que hoy no se arma no detiene a los demás
            out[formato] = {"no se pudo": f"{type(e).__name__}: {e}"[:200]}
    return slug, out


def _trabajo() -> Path:
    from .prueba_aspecto_videos import TRABAJO
    return TRABAJO / "tarjeta"


def _ruta() -> Path:
    return _trabajo() / "lados.json"


def medir(*slugs: str) -> None:
    """Los 33 que tengan el atado guardado."""
    from . import RAIZ
    from .armado import PILOTOS_HECHOS
    from .video import carpeta_cuadros
    slugs = slugs or sorted({p.parent.name for p in carpeta_cuadros("").glob("*/atado.npz")
                             if (RAIZ / "specs" / f"{p.parent.name}.yaml").exists()} - set(PILOTOS_HECHOS))
    os.environ["NUDOS_PROCESOS"] = "1"
    todo = json.loads(_ruta().read_text(encoding="utf-8")) if _ruta().exists() else {}
    with ProcessPoolExecutor(2) as pool:
        for slug, r in pool.map(_uno, slugs):
            todo[slug] = r
            _ruta().parent.mkdir(parents=True, exist_ok=True)
            _ruta().write_text(json.dumps(todo, indent=1, ensure_ascii=False), encoding="utf-8")
            print(slug, {f: x.get("no se pudo") or "".join(v["lado"][0] for v in x.values()) for f, x in r.items()}, flush=True)
    resumen()


def cambios(lados: list[str]) -> int:
    return sum(a != b for a, b in zip(lados, lados[1:]))


def resumen() -> None:
    """Por formato: el total de la de antes y de la nueva, los cambios de lado y los pasos que todavía tapan."""
    todo = json.loads(_ruta().read_text(encoding="utf-8"))
    for f in FORMATOS:
        r = {s: x[f] for s, x in todo.items() if "no se pudo" not in x[f]}
        pasos = [(s, n, v["antes"], v["por"][v["lado"]]) for s, x in r.items() for n, v in x.items()]
        print(f"{f}: {len(r)} nudos, {len(pasos)} pasos; no se pudo:", {s: x[f]["no se pudo"] for s, x in todo.items() if s not in r})
        for rotulo, i in (("antes", 2), ("ahora", 3)):
            print(" ", rotulo, {k: round(sum(p[i][k] for p in pasos), 1) for k in CUENTAS}, sum(costo(p[i]) > 0 for p in pasos), "pasos")
        ls = [cambios([v["lado"] for v in x.values()]) for x in r.values()]
        print("  cambia de lado", sum(ls), "veces en", sum(n > 0 for n in ls), "nudos")
        print("  tapa más que antes:", [p[:2] for p in pasos if p[3]["resaltada"] > p[2]["resaltada"]])
        for s, n, a, b in sorted(pasos, key=lambda p: -p[3]["resaltada"]):
            if b["resaltada"] or b["otra"] >= MUCHO:
                print("  OJO" if b["resaltada"] > MUCHO else "     ", s, n, "resaltada", b["resaltada"], "antes", a["resaltada"],
                      "otra", b["otra"], "antes", a["otra"])


def trozo(mo, t0: float, t1: float):
    """El montaje de [t0, t1) s, con sus tarjetas corridas a su comienzo. Solo sirve para el paso a paso."""
    a, b = int(round(t0 * mo.fps)), int(round(t1 * mo.fps))
    s = a / mo.fps
    planos = [dataclasses.replace(p, desde=max(p.desde, a) - a, hasta=min(p.hasta, b) - a) for p in mo.planos
              if p.desde < b and p.hasta > a]
    # Los pasos van todos: cada tarjeta dice cuántos son. Los que quedan fuera no se ven.
    tarjetas = [{**t, "desde": round(t["desde"] - s, 3), "hasta": round(t["hasta"] - s, 3)} for t in mo.tarjetas
                if t["tipo"] == "paso"]
    return dataclasses.replace(mo, cuadros=mo.cuadros[a:b], planos=planos, tarjetas=tarjetas, dichos=[], eventos=[], quietos={},
                               capitulos=[], golpe=None)


def mover(slug: str, paso: str, formato: str = "previa", antes: float = ANTES, despues: float = DESPUES, salida=None) -> None:
    """Un trozo de video, sin sonido, con el cambio del paso `paso` al que sigue, dibujado como en los videos."""
    from . import armado, lado
    from .prueba_aspecto_videos import DESTINO
    from .prueba_atar import mallas_anfitrion
    modelo, mo = montado(slug, formato)
    mallas = mallas_anfitrion(modelo)
    lado.poner(modelo, mo, mallas, _trabajo() / "cajas" / f"{slug}.json")
    t = next(t for t in mo.tarjetas if t["tipo"] == "paso" and t["n"] == int(paso) + 1)["desde"]
    print("lados:", [(x["lado"], x["desde"]) for x in mo.tarjetas if x["tipo"] == "paso"], "cambio a los", t, "s", flush=True)
    os.environ["NUDOS_CUADROS"] = str(_trabajo() / "cuadros")
    print(armado.armar(modelo, trozo(mo, t - antes, t + despues), salida or DESTINO / f"tarjeta-{slug}-{paso}.mp4", mallas))


if __name__ == "__main__":
    {"medir": medir, "resumen": resumen, "mover": mover}[sys.argv[1]](*sys.argv[2:])
