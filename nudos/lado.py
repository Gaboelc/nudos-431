"""El lado de la tarjeta del paso en los videos de los 33 (Gabriel, «B, al lado libre», 22 dic): ajustada a su texto y del lado
en que no tapa la cuerda. En el horizontal va siempre abajo; en el reel, arriba, donde ya estaba: abajo van los subtítulos y
los botones de YouTube y de Instagram.

`poner(modelo, mo, mallas)` mira, cada CADA s, qué tapa la tarjeta de cada paso a la izquierda y a la derecha, y anota el
«lado» en ella; con eso, tarjetas.py agrega lado.css y lado.js, que la ajustan y la mudan. El lado es uno por paso: cambia
solo entre un paso y otro, con la tarjeta afuera. Los tres pilotos no lo llevan, y sus tarjetas y su huella no cambian.

En el horizontal, si la cuerda llega a la tarjeta en algún momento del paso, `arreglo` la baja un poco y la saca antes de que la
toque (Gabriel, «Apruebo con arreglo», 23 dic); si así no se ve ENTERA segundos, busca otro lugar u otro rato. En los pasos sin
roce no cambia nada.

En el reel la tarjeta es más chica, en un renglón, y el nudo va NUDO_ABAJO px más abajo en el paso a paso; `arreglo` solo la
muda de lado, la saca antes o la hace esperar. Lo decidió la gestora la noche del 23 dic y Gabriel todavía no lo ve: con
REEL_CHICA en False, el reel vuelve entero a como estaba.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

LADOS = ("izquierda", "derecha")
CADA = 0.2             # s: cada cuánto se mira
MINIMO = 0.5           # d de cuerda: un roce con el borde de la tarjeta no es tapar
PESO = 4.0             # tapar lo resaltado pesa esto más que tapar otra cuerda
GANA = 0.5             # la tarjeta se muda solo si así tapa menos de esta parte de lo que tapaba
PALO = 0.03            # la parte de lo que se ve del palo o de la tabla que puede tapar sin contar
AIRE = 16.0            # px de CSS: más cerca que esto, la cuerda, con su grueso, ya toca la tarjeta
CADA_ROCE = 0.1        # s: cada cuánto se mira si la toca
BAJA = 24              # px que baja la tarjeta: queda a 52 del borde
ENTERA = 4.0           # s: lo menos que se ve quieta y completa
ESPERA = 2.0           # s: lo más que se hace esperar, si arriba cabe todo el paso
ENTRA, SALE = 0.7, 0.22       # s: lo que tarda en asentarse y en irse (ENTRADA y SALIDA de tarjetas.js)
# Los nudos en que la tarjeta se aparta también del firme que solo se dibuja (`video.FIRME_SIGUE`): en el nudo aguja, 1 y 2, lo
# tapaba todo el paso. En los otros de `FIRME_SIGUE` solo cuenta la cuerda atada, como cuando Gabriel aprobó sus previas.
FIRME_ENTERO = {"nudo-aguja", "fugitivo", "margarita", "arnes-de-hombre"}
REEL_CHICA = True      # la tarjeta chica del reel y el nudo más abajo: en False, los dos como antes
NUDO_ABAJO = 50        # px de CSS; con más, el nudo llega a los subtítulos
CUENTAS = ("resaltada", "otra", "numeros", "palo")


# --------------------------------------------------------------------------
# Las cuentas
# --------------------------------------------------------------------------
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


def abajo_en_el_reel(slug: str) -> int:
    """Los px que baja el nudo en el paso a paso del reel; en los pilotos, 0."""
    from .armado import PILOTOS_HECHOS
    return NUDO_ABAJO if REEL_CHICA and slug not in PILOTOS_HECHOS else 0


def bajar(c: dict, px: float, css) -> dict:
    """La cámara `c` corrida hacia arriba, sin girarla, para que lo que mira salga `px` más abajo."""
    from .video import _mirar
    pos, target = np.asarray(c["pos"], float), np.asarray(c["target"], float)
    sube = _mirar(pos, target)[:3, 1] * 2 * px / css[1] * np.linalg.norm(pos - target) * math.tan(math.radians(c["fov"]) / 2)
    return {**c, "pos": pos + sube, "target": target + sube}


def al_otro(caja, lado: str, css) -> list[float]:
    """La caja de la tarjeta, medida a la izquierda, puesta en `lado` con el mismo margen."""
    x0, y0, x1, y1 = caja
    return [css[0] - x1, y0, css[0] - x0, y1] if lado == "derecha" else [x0, y0, x1, y1]


def costo(m: dict) -> float:
    """Un número de vuelta tapado pesa como lo resaltado: los dos son lo que el paso enseña."""
    return PESO * (m["resaltada"] + m["numeros"]) + m["otra"] + m["palo"]


def choca(caja, centro, radio: float) -> bool:
    """Si la caja toca el círculo de un número."""
    x, y = centro
    return math.hypot(x - min(max(x, caja[0]), caja[2]), y - min(max(y, caja[1]), caja[3])) < radio


def elegir(pasos: list[dict[str, dict]], antes: list[dict]) -> list[str]:
    """El lado de la tarjeta en cada paso: se queda donde estaba, salvo que tape y al otro lado tape menos de la mitad
    (GANA). Así no salta por todo el cuadro. Nunca va a un lado en que tape lo resaltado más que la de `antes`, la de
    siempre, si en el otro no pasa."""
    esta, out = LADOS[0], []
    for p, a in zip(pasos, antes):
        peor = {e: p[e]["resaltada"] > a["resaltada"] for e in LADOS}
        otro = next(e for e in LADOS if e != esta)
        if not peor[otro] and (peor[esta] or costo(p[otro]) < GANA * costo(p[esta])):
            esta = otro
        out.append(esta)
    return out


def al_aire(xy: np.ndarray, radios: np.ndarray, caja) -> float:
    """Los px que quedan entre la caja y la cuerda, con su grueso; negativo si la tapa."""
    x0, y0, x1, y1 = caja
    dx = np.maximum(np.maximum(x0 - xy[:, 0], xy[:, 0] - x1), 0)
    dy = np.maximum(np.maximum(y0 - xy[:, 1], xy[:, 1] - y1), 0)
    return float((np.hypot(dx, dy) - radios).min())


def rato(libres: list[bool]) -> tuple[int, int]:
    """El rato libre más largo, [a, b); si hay dos iguales, el primero."""
    mejor, a = (0, 0), None
    for i, x in enumerate([*libres, False]):
        if x and a is None:
            a = i
        elif not x and a is not None:
            if i - a > mejor[1] - mejor[0]:
                mejor = (a, i)
            a = None
    return mejor


def arreglo(libres: dict[tuple, list[bool]], lado: str) -> dict | None:
    """Qué hacer con la tarjeta de un paso en que la cuerda la toca. `libres` dice, en cada lugar (lado, arriba, baja) y cada
    CADA_ROCE s, si ahí no toca nada. Da el lugar y el rato, [desde, hasta) en muestras. Lo que menos cambia va primero: que
    salga antes; que se quede todo el paso al otro lado; que espere hasta ESPERA; todo el paso arriba; y, si no, donde más
    dure, con un segundo de ventaja para el lugar en que está. En cada uno, baja solo si así dura más. None si en ninguno se
    ve ENTERA segundos."""
    otro = next(e for e in LADOS if e != lado)
    ratos = {}
    for (e, arriba, baja), xs in sorted(libres.items(), key=lambda q: q[0][2]):
        a, b = rato(xs)
        r = ratos.get((e, arriba))
        if r is None or b - a > r["hasta"] - r["desde"]:
            ratos[e, arriba] = {"lado": e, "arriba": arriba, "baja": baja, "desde": a, "hasta": b}
    n = len(next(iter(libres.values())))
    dura = lambda r: (r["hasta"] - r["desde"]) * CADA_ROCE - ENTRA - SALE  # noqa: E731
    entero = lambda r: (r["desde"], r["hasta"]) == (0, n)  # noqa: E731
    vale = lambda r: dura(r) >= ENTERA - 1e-6 or entero(r)  # noqa: E731
    aqui, valen = ratos[lado, False], [r for r in ratos.values() if vale(r)]
    if not valen:
        return None
    orden = [(aqui, aqui["desde"] == 0), (ratos[otro, False], entero(ratos[otro, False])),
             (aqui, aqui["desde"] * CADA_ROCE <= ESPERA), *((ratos[e, True], entero(ratos[e, True])) for e in (lado, otro) if (e, True) in ratos),
             (max(valen, key=lambda r: dura(r) + (r is aqui)), True)]
    return next(r for r, sirve in orden if sirve and vale(r))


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


def cuadros_del_paso(mo, t: dict, css, palo: np.ndarray, firme: bool = False) -> list[tuple]:
    """Cada CADA_ROCE s del paso: la cuerda en la pantalla (con `firme`, también la que solo se dibuja), su radio ahí, los
    números de vuelta y lo que se ve del palo."""
    from .video import _mirar, dibujada, visto
    cuerda = dibujada if firme else visto
    numeros: dict[int, list] = {}
    for v in mo.tarjetas:
        for t0, x, y in v["ruta"] if v["tipo"] == "vuelta" else ():
            if t0 >= v["desde"]:
                numeros.setdefault(int(round(t0 * mo.fps)), []).append((x, y))
    out = []
    for i in range(int(t["desde"] * mo.fps), min(len(mo.cuadros), int(t["hasta"] * mo.fps)), int(CADA_ROCE * mo.fps)):
        c = mo.cuadros[i]
        X = np.asarray(cuerda(c, mo.h)[0], float)
        M = _mirar(np.asarray(c.camara["pos"], float), np.asarray(c.camara["target"], float))
        hondo = -((X - M[:3, 3]) @ M[:3, :3])[:, 2]
        P = proyectar(c.camara, palo, css) if len(palo) else palo[:, :2]
        out.append((proyectar(c.camara, X, css), 0.5 * css[1] / 2 / (hondo * math.tan(math.radians(c.camara["fov"]) / 2)),
                    numeros.get(i, []), P[dentro(P, (0, 0, *css))]))
    return out


def sin_roce(cuadros: list[tuple], justa, lado: str, css) -> tuple[bool, dict[tuple, list[bool]]]:
    """Si la tarjeta, donde está, no toca la cuerda en todo el paso; y, si la toca, en cada otro lugar y cada momento, si ahí
    no toca la cuerda ni un número ni tapa el palo. Donde ya está, el palo no cuenta: ya se eligió con él. En el reel los
    lugares son dos, los lados: abajo van los subtítulos, y más arriba, los botones."""
    from .montaje import RADIO_NUMERO

    def libre(caja, palo: bool) -> list[bool]:
        return [al_aire(xy, r, caja) >= AIRE and not any(choca(caja, p, RADIO_NUMERO) for p in ns)
                and not (palo and len(P) and float(dentro(P, caja).mean()) > PALO) for xy, r, ns, P in cuadros]

    if all(al_aire(xy, r, al_otro(justa, lado, css)) >= AIRE for xy, r, _, _ in cuadros):
        return True, {}
    out = {}
    for e in LADOS:
        x0, y0, x1, y1 = al_otro(justa, e, css)
        reel = css[0] < css[1]
        for baja in (0,) if reel else (0, BAJA):
            out[e, False, baja] = libre((x0, y0 + baja, x1, y1 + baja), e != lado)
        if reel:
            continue
        out[e, True, 0] = libre((x0, css[1] - y1, x1, css[1] - y0), True)          # arriba, con el mismo margen
    return False, out


# --------------------------------------------------------------------------
# Las cajas, medidas en Edge, y el lado de cada paso
# --------------------------------------------------------------------------
def _medir_cajas(tarjetas: list[dict], formato: str, css) -> dict[str, list]:
    """La caja (px de CSS) de cada tarjeta ya quieta: la de `antes`, la de siempre, y la `justa`, ajustada a su texto; si trae
    «chica», también más chica."""
    from .imprimir import chrome
    from .tarjetas import MARGEN_CAJA, pagina_video
    sin = [{k: v for k, v in t.items() if k not in ("lado", "chica")} for t in tarjetas]
    out = {}
    with chrome() as nav:
        for clave, ts in (("antes", sin), ("justa", [{**t, "lado": LADOS[0]} for t in tarjetas])):
            pg = nav.new_page(viewport={"width": css[0], "height": css[1]})
            pg.set_content(pagina_video(ts, formato), wait_until="load")
            pg.evaluate("() => window.listo")
            out[clave] = []
            for t in ts:
                c = pg.evaluate("t => window.cuadro(t)", (t["desde"] + t["hasta"]) / 2)
                out[clave].append([c[0] + MARGEN_CAJA, c[1] + MARGEN_CAJA, c[2] - MARGEN_CAJA, c[3] - MARGEN_CAJA])
    return out


def cajas(tarjetas: list[dict], formato: str, css, guardar: Path) -> dict[str, list]:
    """`_medir_cajas`, guardadas en `guardar` con la huella de lo que las cambia: los títulos y los archivos de la tarjeta. Así
    un video ya hecho no abre Edge para saber que ya está."""
    from . import tarjetas as T
    h = hashlib.sha256(json.dumps([[t["n"], t["total"], t["titulo"], t.get("chica", False)] for t in tarjetas] + [formato, list(css)]).encode())
    for r in (T.CARPETA / "tarjetas.css", T.CARPETA / "tarjetas.js", T.LADO_CSS, T.LADO_JS):
        h.update(r.read_bytes())
    clave = h.hexdigest()[:16]
    try:
        hechas = json.loads(guardar.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        hechas = {}
    if (hechas.get(formato) or {}).get("huella") != clave:
        hechas[formato] = {"huella": clave, "cajas": _medir_cajas(tarjetas, formato, css)}
        guardar.parent.mkdir(parents=True, exist_ok=True)
        guardar.write_text(json.dumps(hechas), encoding="utf-8")
    return hechas[formato]["cajas"]


def medir(mo, mallas: list[dict], guardar: Path, firme: bool = False) -> dict[int, dict]:
    """Por paso: las dos cajas, lo que tapa la tarjeta de `antes`, lo que tapa ajustada en cada lado (`por`) y el lado. Si
    la cuerda la toca, también el «arreglo», o None si no lo hay."""
    from .video import FORMATOS
    css = FORMATOS[mo.formato]["css"]
    chica = {"chica": True} if REEL_CHICA and css[0] < css[1] else {}
    ts = [{**t, **chica} for t in mo.tarjetas if t["tipo"] == "paso"]
    if not ts:
        return {}
    cs, palo, out = cajas(ts, "vertical" if css[0] < css[1] else "horizontal", css, guardar), muestras(mallas), {}
    for t, ancha, justa in zip(ts, cs["antes"], cs["justa"]):
        q = tapados(mo, t, {"antes": ancha, **{e: al_otro(justa, e, css) for e in LADOS}}, css, palo)
        out[t["n"]] = {"caja": ancha, "ajustada": justa, "antes": q.pop("antes"), "por": q}
    for v, lado in zip(out.values(), elegir([v["por"] for v in out.values()], [v["antes"] for v in out.values()])):
        v["lado"] = lado
    if css[0] > css[1] or REEL_CHICA:
        for t in ts:
            v = out[t["n"]]
            bien, libres = sin_roce(cuadros_del_paso(mo, t, css, palo, firme), v["ajustada"], v["lado"], css)
            if not bien:
                v["arreglo"] = arreglo(libres, v["lado"])
    return out


def poner(modelo, mo, mallas: list[dict], guardar: Path | None = None, aviso=print) -> None:
    """Anota en cada tarjeta del paso de `mo` su lado y, si la cuerda la toca, su arreglo: el lugar y a qué hora entra y sale. Su
    sonido va con ella. En los pilotos, nada."""
    from .armado import PILOTOS_HECHOS
    from .montaje import CLIC
    from .video import FORMATOS, carpeta_cuadros
    slug = modelo.spec.slug
    if slug in PILOTOS_HECHOS:
        return
    lados = medir(mo, mallas, guardar or carpeta_cuadros(slug) / "cajas-paso.json", slug in FIRME_ENTERO)
    ancho, alto = FORMATOS[mo.formato]["css"]
    for t in mo.tarjetas:
        if t["tipo"] != "paso":
            continue
        if REEL_CHICA and ancho < alto:
            t["chica"] = True
        v, clic = lados[t["n"]], t["desde"] + CLIC
        t["lado"] = v["lado"]
        if v.get("arreglo"):
            a, desde, hasta = v["arreglo"], t["desde"], t["hasta"]
            t["lado"] = a["lado"]
            t.update({k: a[k] for k in ("arriba", "baja") if a[k]})
            t["desde"] = desde + a["desde"] * CADA_ROCE
            # Hasta el final del paso, si no toca nada más; si no, afuera antes de la primera muestra en que la toca.
            t["hasta"] = min(hasta, desde + a["hasta"] * CADA_ROCE)
        elif "arreglo" in v:
            aviso(f"{slug}: en el paso {t['n']} la cuerda toca la tarjeta y en ningún lugar se ve {ENTERA:.0f} s; queda como estaba")
        for e in mo.eventos:
            if e.tipo == "tarjeta" and abs(e.t - clic) < 1e-3:
                e.t = t["desde"] + CLIC
                e.x = abs(e.x) if t["lado"] == "derecha" else -abs(e.x)
