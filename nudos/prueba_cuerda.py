"""La prueba de la cuerda que se aplasta donde aprieta (Gabriel, 22 dic): el as de guía terminado, por
las dos caras, en tres grados. No toca ninguna ficha ni ningún video, y nada de esto se enciende solo.

    python -m nudos.prueba_cuerda apretar [grados] [--cara frente|reverso]
    python -m nudos.prueba_cuerda escenas        # Edge: la cámara y los nombres de la ficha
    python -m nudos.prueba_cuerda medir
    python -m nudos.prueba_cuerda sencilla       # la lámina sin la tarjeta (PIL)
    python -m nudos.prueba_cuerda blender        # dentro del candado de la tarjeta
    python -m nudos.prueba_cuerda lamina

Cada orden deja lo suyo en DESTINO y la siguiente lo lee de ahí, para correrlas de a una cuando haya
memoria. El apretado es el del motor (`apretar._con_motor`), el que da el final del video, desde el
último paso de hoy; lo único que cambia es la franja del contacto (`contacto.Franja.blanda`) y sus
límites. Con «ficha», es el de la ficha impresa (`apretar.apretar`, sin el motor) con otra holgura.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pickle
import time
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import blender
from .libre import LIMITES, LIMITES_MOTOR, Resultado

DESTINO = Path("D:/nudos/pruebas-motor/cuerda")
SLUG = "as-de-guia"
CARAS = ("frente", "reverso")
MM = (116.0, 128.0)       # el doble de la celda de la ficha: el mismo encuadre, con más detalle


@dataclass(frozen=True)
class Grado:
    titulo: str
    apretada: float | None      # a cuánto queda el eje de lo más apretado; None, el terminado de hoy
    ensanchar: bool = False     # si la sección se ensancha hacia los lados
    ficha: bool = False         # el apretado de la ficha impresa, sin el motor
    curva: float = LIMITES["curvatura_min"]     # el radio de curva mínimo que se le acepta


GRADOS = {
    "hoy": Grado("Hoy", None),
    "poco": Grado("Un poco aplastada", 0.90, True),
    "mas": Grado("Más aplastada", 0.82, True),
    # Lo mismo en la ficha impresa, que se aprieta sin el motor: hoy deja 0,08 d de aire entre tramos. Con
    # la curva de hoy (0,9), una holgura más chica deja el nudo más flojo: las rondas que aprietan doblan
    # la cuerda con radio 0,78 y 0,71 alrededor de otra que está más cerca, y no se aceptan.
    "ficha-hoy": Grado("La ficha de hoy", None, ficha=True),
    "ficha-poco": Grado("Un poco aplastada", 0.90, True, ficha=True, curva=0.75),
    "ficha-mas": Grado("Más aplastada", 0.82, True, ficha=True, curva=0.65),
}
LOS_TRES = ("hoy", "poco", "mas")


def _ruta(nombre: str) -> Path:
    DESTINO.mkdir(parents=True, exist_ok=True)
    return DESTINO / nombre


def _modelo(motor: bool = True):
    """El modelo de hoy, guardado antes de cambiar el código (el caché de los modelos va con él)."""
    return pickle.loads(_ruta("datos/modelo-motor.pickle" if motor else "datos/modelo-ficha.pickle").read_bytes())


def limites(g: Grado) -> dict:
    """Los de la ficha, con la separación que deja esta cuerda: 0,05 d menos que lo más apretado, como hoy
    (1 y 0,95); sin el motor, que no la garantiza, 0,1. La curva, la misma, salvo la que diga el grado."""
    base = LIMITES if g.ficha else LIMITES_MOTOR
    if g.apretada is None:
        return base
    return {**base, "separacion_min": round(g.apretada - (0.1 if g.ficha else 0.05), 4), "curvatura_min": g.curva}


def apretar(nombre: str, cara: str, **kw) -> Resultado:
    """El terminado del grado `nombre` por esa cara, guardado en datos/."""
    from .apretar import _con_motor, apretar as sin_motor, invertida
    g = GRADOS[nombre]
    m = _modelo(not g.ficha)
    paso = m.spec.pasos[-1]
    base, hoy = (m.pasos[-1], m.apretado) if cara == "frente" else (m.reverso, m.reverso_apretado)
    secuencia = paso.secuencia if cara == "frente" else invertida(paso.secuencia)
    t0 = time.time()
    if g.apretada is None:
        r = hoy
    elif g.ficha:
        r = sin_motor(base, secuencia, paso.pasadas, holgura=g.apretada, limites=limites(g))
    else:
        from .fisica.contacto import Franja
        os.environ["NUDOS_MOTOR"] = "1"
        r = _con_motor(m.spec, paso, base, secuencia, franja=Franja.blanda(g.apretada), limites=limites(g), **kw)
    _ruta("datos").mkdir(exist_ok=True)
    _ruta(f"datos/{nombre}-{cara}.pickle").write_bytes(pickle.dumps(r))
    print(f"{nombre} {cara}: {'el último paso, sin apretar' if r is base else 'apretado'}, "
          f"{time.time() - t0:.0f} s, {_corto(r)}", flush=True)
    return r


def _corto(r: Resultado) -> str:
    return ", ".join(f"{k} {v:.3f}" for k, v in r.medidas.items()) + f", {len(r.fallas)} fallas"


def leer(nombre: str, cara: str) -> Resultado:
    return pickle.loads(_ruta(f"datos/{nombre}-{cara}.pickle").read_bytes())


# --------------------------------------------------------------------------
# Las escenas de la ficha y sus mallas
# --------------------------------------------------------------------------
def escenas(nombres) -> None:
    """La escena que exporta Edge con la cámara de la ficha, y los nombres solos, de cada grado y cara."""
    from .imprimir import _exportar, _servidor, chrome, px, terminado
    m = _modelo()      # de él sale solo la especificación
    with _servidor() as base, chrome() as navegador:
        for nombre in nombres:
            for img, cara in zip(terminado(m, leer(nombre, "frente"), leer(nombre, "reverso")), CARAS):
                escena, etiquetas = _exportar(navegador, base, img, px(MM[0]), px(MM[1]))
                _ruta(f"datos/escena-{nombre}-{cara}.json").write_text(json.dumps(escena), encoding="utf-8")
                etiquetas.save(_ruta(f"datos/nombres-{nombre}-{cara}.png"))
                print(f"{nombre} {cara}: escena lista", flush=True)


def escena(nombre: str, cara: str) -> dict:
    return json.loads(_ruta(f"datos/escena-{nombre}-{cara}.json").read_text(encoding="utf-8"))


def _eje(c: dict) -> tuple[np.ndarray, np.ndarray]:
    P = np.asarray(c["espina"], float).reshape(-1, 3)
    return P, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def atraviesa(malla: blender.MallaCuerda, P: np.ndarray, s: np.ndarray, lados: int = blender.LADOS) -> float:
    """Lo más que la superficie dibujada de un tramo entra en la de otro, en diámetros (cero o menos: nada
    se atraviesa). Entre dos tramos que se aprietan, la cara plana está donde los dos ejes quedan igual de
    lejos: un punto de la superficie que queda más cerca del otro eje que del suyo ya pasó esa cara, por la
    mitad de la diferencia. Se miran los vértices y el centro de cada cuadrilátero, a los que tienen a otro
    tramo al alcance."""
    from scipy.spatial import cKDTree
    centros = malla.vertices[malla.caras].mean(axis=1)
    V = np.vstack([malla.vertices, centros])
    propio = np.concatenate([np.repeat(np.arange(len(P)), lados), np.repeat(np.arange(len(P) - 1), lados)])
    peor = -math.inf
    for v, i, cerca in zip(V, propio, cKDTree(P).query_ball_point(V, 0.5 * blender.LADO_MAX + 0.02)):
        cerca = np.asarray(cerca, int)
        otro = cerca[np.abs(s[cerca] - s[i]) >= blender.VECINOS_ARCO]
        if len(otro):
            suyo = np.linalg.norm(P[max(i - 2, 0):i + 4] - v, axis=1).min()
            peor = max(peor, suyo - float(np.linalg.norm(P[otro] - v, axis=1).min()))
    return peor / 2


def medir(nombres) -> dict:
    """Las medidas que pide el encargo, de cada grado y cara, en medidas.json."""
    from scipy.spatial import cKDTree
    ruta = _ruta("datos/medidas.json")
    out = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
    for nombre in nombres:
        g = GRADOS[nombre]
        for cara in CARAS:
            r = leer(nombre, cara)
            P, s = _eje(escena(nombre, cara)["cuerdas"][0])
            pares = cKDTree(P).query_pairs(1.2, output_type="ndarray")
            pares = pares[np.abs(s[pares[:, 0]] - s[pares[:, 1]]) > blender.VECINOS_ARCO]
            dist = np.linalg.norm(P[pares[:, 0]] - P[pares[:, 1]], axis=1)
            malla = blender.malla_cuerda(0, {"cuerdas": escena(nombre, cara)["cuerdas"], "mallas": []},
                                         ensanchar=g.ensanchar)
            radios = np.linalg.norm(malla.vertices.reshape(len(P), blender.LADOS, 3) - P[:, None], axis=2)
            ancho = radios + np.roll(radios, blender.LADOS // 2, axis=1)
            ds = np.gradient(s)
            out[f"{nombre}-{cara}"] = {
                "mismos_cruces": r.secuencia == r.esperada, "cruces": len(r.esperada) // 2,
                "fallas": r.fallas, "separacion_ejes": round(float(dist.min()), 4),
                "curva_min": round(r.medidas["curvatura_min"], 3),
                "estira_max": round(r.medidas["estiramiento_max"], 4),
                "alto": round(r.medidas["altura_max"], 3),
                "aplastado_max": round(float(malla.aplastado.max()), 4),
                "grueso_min": round(float(ancho.min()), 4), "ancho_max": round(float(ancho.max()), 4),
                "cuerda_aplastada_d": round(float(ds[malla.aplastado > 0.03].sum()), 2),
                "cuerda_que_toca_d": round(float(ds[malla.aplastado > 0].sum()), 2),
                "atraviesa": round(atraviesa(malla, P, s), 4),
            }
            print(nombre, cara, json.dumps(out[f"{nombre}-{cara}"], ensure_ascii=False), flush=True)
    ruta.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


# --------------------------------------------------------------------------
# Las láminas
# --------------------------------------------------------------------------
AZUL, REMATE, TRAZADOR = np.array([62, 104, 212.0]), np.array([120, 60, 40.0]), np.array([205, 50, 52.0])
SOL = np.array([-0.35, 0.45, 0.82]) / np.linalg.norm([-0.35, 0.45, 0.82])


def dibujo(nombre: str, cara: str, ancho: int = 900, hondo: int = 2) -> Image.Image:
    """La malla que recibe Blender, con la cámara de la ficha, en PIL: los cuadriláteros de atrás hacia
    adelante, con la luz de lado y el hilo trazador para seguir la trenza."""
    e = escena(nombre, cara)
    g = GRADOS[nombre]
    malla = blender.malla_cuerda(0, {"cuerdas": e["cuerdas"], "mallas": []}, ensanchar=g.ensanchar)
    M = np.asarray(e["camara"]["matriz"], float).reshape(4, 4).T
    W, H = ancho * hondo, round(ancho * MM[1] / MM[0]) * hondo
    f = 1 / math.tan(math.radians(e["camara"]["fov"]) / 2)
    q = (np.c_[malla.vertices, np.ones(len(malla.vertices))] @ np.linalg.inv(M).T)[:, :3]
    pant = np.c_[(1 + f / e["camara"]["aspecto"] * q[:, 0] / -q[:, 2]) * W / 2, (1 - f * q[:, 1] / -q[:, 2]) * H / 2]
    C = malla.vertices[malla.caras]
    n = np.cross(C[:, 1] - C[:, 0], C[:, 3] - C[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    centro = C.mean(axis=1)
    hacia = M[:3, 3] - centro
    hacia /= np.linalg.norm(hacia, axis=1)[:, None]
    de_frente = np.einsum("ij,ij->i", n, hacia)
    if np.median(de_frente[np.argsort(-centro[:, 2])[:200]]) < 0:
        n, de_frente = -n, -de_frente
    luz = 0.38 + 0.66 * np.clip(n @ SOL, 0, 1)
    v = malla.uv[:, 0, 1]
    u = malla.uv[:, 0, 0]
    color = np.where((malla.material == 2)[:, None], REMATE, AZUL)
    hilo = (np.floor(16 * (v + u)) % 16 == 0) & (malla.material != 2)
    color = np.where(hilo[:, None], TRAZADOR, color)
    color = np.clip(color * luz[:, None], 0, 255).astype(int)
    im = Image.new("RGB", (W, H), (244, 244, 242))
    d = ImageDraw.Draw(im)
    ver = np.nonzero(de_frente > 0)[0]
    for k in ver[np.argsort(q[malla.caras[ver], 2].mean(axis=1))]:
        d.polygon([tuple(pant[j]) for j in malla.caras[k]], fill=tuple(color[k]))
    return im.resize((W // hondo, H // hondo), Image.Resampling.LANCZOS)


def _fuente(n: int, fuerte: bool = False):
    return ImageFont.truetype("arialbd.ttf" if fuerte else "arial.ttf", n)


def _caja_del_nudo(im: Image.Image, e: dict, r: Resultado, margen: float = 1.6) -> tuple[int, int, int, int]:
    """Donde cae el nudo en la imagen: la caja de sus cruces, con un margen en diámetros, cuadrada."""
    M = np.linalg.inv(np.asarray(e["camara"]["matriz"], float).reshape(4, 4).T)
    f = 1 / math.tan(math.radians(e["camara"]["fov"]) / 2)
    xy = np.array(list(r.cruces.values()))
    lo, hi = xy.min(axis=0) - margen, xy.max(axis=0) + margen
    esq = np.array([[x, y, 1.0, 1] for x in (lo[0], hi[0]) for y in (lo[1], hi[1])]) @ M.T
    px = (1 + f / e["camara"]["aspecto"] * esq[:, 0] / -esq[:, 2]) * im.width / 2
    py = (1 - f * esq[:, 1] / -esq[:, 2]) * im.height / 2
    c, lado = ((px.min() + px.max()) / 2, (py.min() + py.max()) / 2), max(np.ptp(px), np.ptp(py)) / 2
    return tuple(int(round(v)) for v in (c[0] - lado, c[1] - lado, c[0] + lado, c[1] + lado))


def lamina(nombres, imagenes: dict, salida: str, pie: str, ancho: int = 620) -> Path:
    """Los grados en columnas: el terminado por delante y por detrás y, debajo de cada uno, el nudo de cerca,
    recortado de la misma imagen, siempre en el mismo lugar (el del primer grado)."""
    medidas = json.loads(_ruta("datos/medidas.json").read_text(encoding="utf-8"))
    alto = round(ancho * MM[1] / MM[0])
    cab, filas = 150, [("frente", False), ("frente", True), ("reverso", False), ("reverso", True)]
    W = 40 + len(nombres) * (ancho + 20)
    H = cab + sum((ancho if zoom else alto) + 46 for _, zoom in filas) + 60
    hoja = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(hoja)
    for j, nombre in enumerate(nombres):
        x = 30 + j * (ancho + 20)
        a, b = medidas[f"{nombre}-frente"], medidas[f"{nombre}-reverso"]
        d.text((x, 22), GRADOS[nombre].titulo, fill="black", font=_fuente(34, True))
        coma = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")
        d.text((x, 68), f"Los ejes, a {coma(min(a['separacion_ejes'], b['separacion_ejes']))} d donde más aprieta.",
               fill=(60, 60, 60), font=_fuente(21))
        d.text((x, 98), "La cuerda queda redonda." if a["aplastado_max"] == b["aplastado_max"] == 0 else
               f"Ahí mide {coma(min(a['grueso_min'], b['grueso_min']))} d de grueso y {coma(max(a['ancho_max'], b['ancho_max']))} "
               "d de ancho.", fill=(60, 60, 60), font=_fuente(21))
        y = cab
        for cara, zoom in filas:
            im = imagenes[nombre, cara]
            texto = "Por delante" if cara == "frente" else "Por detrás"
            if zoom:
                caja = _caja_del_nudo(im, escena(nombres[0], cara), leer(nombres[0], cara))
                im, texto = im.crop(caja).resize((ancho, ancho), Image.Resampling.LANCZOS), texto + ", de cerca"
            else:
                im = im.resize((ancho, alto), Image.Resampling.LANCZOS)
            d.text((x, y), texto, fill="black", font=_fuente(22))
            hoja.paste(im, (x, y + 30))
            d.rectangle((x, y + 30, x + ancho - 1, y + 30 + im.height - 1), outline=(200, 205, 210))
            y += im.height + 46
    d.text((30, H - 48), pie, fill=(60, 60, 60), font=_fuente(21))
    hoja.save(_ruta(salida))
    print(_ruta(salida), flush=True)
    return _ruta(salida)


def con_blender(nombres) -> None:
    """Todas las imágenes en una sola corrida de Blender: la ficha tal cual, con otra malla de la cuerda."""
    from .imprimir import _guardar, px
    ancho, alto = px(MM[0]), px(MM[1])
    trabajos = []
    for nombre in nombres:
        for cara in CARAS:
            t = blender.preparar(escena(nombre, cara), _ruta("datos/blender"), f"{nombre}-{cara}",
                                 ensanchar=GRADOS[nombre].ensanchar)
            t["salida"] = str(_ruta(f"datos/blender/{nombre}-{cara}.png"))
            trabajos.append(t)
    t0 = time.time()
    blender.renderizar(trabajos, ancho, alto)
    print(f"Blender: {len(trabajos)} imágenes en {time.time() - t0:.0f} s", flush=True)
    for nombre in nombres:
        for cara in CARAS:
            etiquetas = Image.open(_ruta(f"datos/nombres-{nombre}-{cara}.png")).convert("RGBA")
            im = blender.componer(_ruta(f"datos/blender/{nombre}-{cara}.png"), etiquetas, ancho, alto)
            _guardar(im, _ruta(f"{nombre}-{cara}.png"))


def _cual(nombres) -> str:
    return "-ficha" if GRADOS[nombres[0]].ficha else ""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("orden", choices=("apretar", "escenas", "medir", "sencilla", "blender", "lamina"))
    p.add_argument("grados", nargs="*", default=list(LOS_TRES))
    p.add_argument("--cara", choices=CARAS)
    a = p.parse_args()
    import nudos
    print(nudos.__file__, flush=True)
    if a.orden == "apretar":
        for nombre in a.grados:
            for cara in ([a.cara] if a.cara else CARAS):
                apretar(nombre, cara)
    elif a.orden == "escenas":
        escenas(a.grados)
    elif a.orden == "medir":
        medir(a.grados)
    elif a.orden == "sencilla":
        lamina(a.grados, {(n, c): dibujo(n, c) for n in a.grados for c in CARAS}, f"lamina-sencilla{_cual(a.grados)}.png",
               "Dibujo sencillo de la misma malla que recibe Blender, con la cámara de la ficha. d es el grueso de la cuerda.")
    elif a.orden == "blender":
        con_blender(a.grados)
    else:
        ims = {(n, c): Image.open(_ruta(f"{n}-{c}.png")).convert("RGB") for n in a.grados for c in CARAS}
        lamina(a.grados, ims, f"lamina{_cual(a.grados)}.png",
               "As de guía terminado, en Blender y con la cámara de la ficha. d es el grueso de la cuerda.")


if __name__ == "__main__":
    main()
