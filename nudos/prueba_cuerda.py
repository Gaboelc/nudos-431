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
from dataclasses import dataclass, field, replace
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
    ajuste: dict = field(default_factory=dict)  # lo demás que cambia de `apretar.apretar`, sin el motor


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
    # Lo que cierra el nudo, ¿es aplastar o apretar más? (la gestora, 22 dic). Las dos primeras, con la cuerda
    # redonda y los límites de hoy: solo más rondas, como en AJUSTES (rama claude/apretar-tres), y además con menos
    # holgura y la curva corregida de a poco: con 0,35 la cuerda hace zigzag y las rondas apretadas no se aceptan. La
    # tercera aplasta lo que deja la curva de hoy: al abrazar a otra, el radio de la cuerda es la distancia entre ejes.
    "ficha-rondas": Grado("Redonda, con más rondas", None, ficha=True, ajuste={"rondas": 75}),
    "ficha-junta": Grado("Redonda y más junta", 1.03, ficha=True, ajuste={"rondas": 75, "curva": 0.2}),
    "ficha-curva": Grado("Aplastada, sin pasar la curva", 1.0, True, ficha=True, ajuste={"rondas": 75, "curva": 0.2}),
}
LOS_TRES = ("hoy", "poco", "mas")
# Lo que se dibuja de cada cara: el terminado con la cámara de la ficha, el nudo de cerca (el mismo ancho en
# todos los grados, en d) y el cruce donde más se aplasta, el mismo en todos.
VISTAS = {"entera": "", "nudo": ", de cerca", "detalle": ", donde más aprieta"}
ANCHO_NUDO, ANCHO_DETALLE = 7.6, 3.4
DETALLE = {"frente": "ficha-poco", "reverso": "ficha-poco"}      # el grado que dice cuál es ese cruce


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
    if g.apretada is None or g.apretada > 1:      # la cuerda sigue redonda
        return base
    return {**base, "separacion_min": round(g.apretada - (0.1 if g.ficha else 0.05), 4), "curvatura_min": g.curva}


def apretar(nombre: str, cara: str, **kw) -> Resultado:
    """El terminado del grado `nombre` por esa cara, guardado en datos/."""
    from .apretar import HOLGURA, _con_motor, apretar as sin_motor, invertida
    g = GRADOS[nombre]
    m = _modelo(not g.ficha)
    paso = m.spec.pasos[-1]
    base, hoy = (m.pasos[-1], m.apretado) if cara == "frente" else (m.reverso, m.reverso_apretado)
    secuencia = paso.secuencia if cara == "frente" else invertida(paso.secuencia)
    t0 = time.time()
    if g.apretada is None and not g.ajuste:
        r = hoy
    elif g.ficha:
        r = sin_motor(base, secuencia, paso.pasadas, holgura=g.apretada or HOLGURA, limites=limites(g), **g.ajuste)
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


def cuerpo(r: Resultado) -> tuple[float, list[float]]:
    """La cuerda que queda dentro del nudo, sin la gaza, y el ancho y el alto de la caja de sus cruces (d)."""
    from .apretar import NUDO, _partes, encontrar_cruces, ocurrencias
    from .libre import Reparto
    cruces = encontrar_cruces(r.puntos, r.h)
    partes = _partes(r.puntos, r.h, r.reparto or Reparto.una(len(r.puntos)), cruces)
    pasa = [q for q, _, _ in ocurrencias(cruces)]
    dentro = (partes == NUDO)[int(min(pasa) / r.h):int(max(pasa) / r.h) + 1].sum() * r.h
    return round(float(dentro), 1), np.round(np.ptp([c.xy for c in cruces], axis=0), 2).tolist()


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
                "largo": round(r.medidas["largo"], 1), "nudo": cuerpo(r)[0], "caja": cuerpo(r)[1],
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


def camara(nombre: str, cara: str, vista: str) -> dict:
    """La cámara de la ficha, o la misma corrida sobre el nudo y con menos ángulo."""
    e, r = escena(nombre, cara), leer(nombre, cara)
    if vista == "entera":
        return e["camara"]
    if vista == "nudo":
        xy = np.array(list(r.cruces.values()))
        donde, ancho = (xy.min(axis=0) + xy.max(axis=0)) / 2, ANCHO_NUDO
    else:
        donde, ancho = r.cruces[cruce_mas_aplastado(cara)], ANCHO_DETALLE
    c = {**e["camara"], "matriz": list(e["camara"]["matriz"])}
    c["matriz"][12:14] = [float(v) for v in donde]
    c["fov"] = math.degrees(2 * math.atan(ancho / c["aspecto"] / 2 / (c["matriz"][14] - 1.0)))
    return c


def cruce_mas_aplastado(cara: str) -> str:
    nombre = DETALLE[cara]
    e, r = escena(nombre, cara), leer(nombre, cara)
    P, _ = _eje(e["cuerdas"][0])
    a = blender.malla_cuerda(0, {"cuerdas": e["cuerdas"], "mallas": []}, ensanchar=True).aplastado
    return max(r.cruces, key=lambda k: a[np.linalg.norm(P[:, :2] - r.cruces[k], axis=1) < 0.5].mean())


def dibujo(nombre: str, cara: str, vista: str = "entera", ancho: int = 900, hondo: int = 2) -> Image.Image:
    """La malla que recibe Blender, con la cámara de la ficha, en PIL: los cuadriláteros de atrás hacia
    adelante, con la luz de lado y el hilo trazador para seguir la trenza."""
    e = {**escena(nombre, cara), "camara": camara(nombre, cara, vista)}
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


def _limites_de_hoy(nombre: str, a: dict, b: dict) -> str:
    base = LIMITES if GRADOS[nombre].ficha else LIMITES_MOTOR
    fuera = [texto for k, texto in (("separacion_ejes", "la separación"), ("curva_min", "la curva"))
             if min(a[k], b[k]) < base["separacion_min" if k == "separacion_ejes" else "curvatura_min"]]
    return f"Pasa el límite de hoy en {' y '.join(fuera)}." if fuera else "Cumple los límites de hoy."


def lamina(nombres, imagenes: dict, salida: str, pie: str, ancho: int = 620) -> Path:
    """Los grados en columnas, con las VISTAS que haya de cada cara (`imagenes`: grado, cara y vista)."""
    medidas = json.loads(_ruta("datos/medidas.json").read_text(encoding="utf-8"))
    alto = round(ancho * MM[1] / MM[0])
    cab, filas = 180, [(c, v) for c in CARAS for v in VISTAS if (nombres[0], c, v) in imagenes]
    W = 40 + len(nombres) * (ancho + 20)
    H = cab + sum((alto if v == "entera" else ancho) + 46 for _, v in filas) + 60
    hoja = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(hoja)
    for j, nombre in enumerate(nombres):
        x = 30 + j * (ancho + 20)
        a, b = medidas[f"{nombre}-frente"], medidas[f"{nombre}-reverso"]
        d.text((x, 22), GRADOS[nombre].titulo, fill="black", font=_fuente(34, True))
        coma = lambda v, n=2: f"{v:.{n}f}".replace(".", ",")
        d.text((x, 68), f"Los ejes, a {coma(min(a['separacion_ejes'], b['separacion_ejes']))} d donde más aprieta.",
               fill=(60, 60, 60), font=_fuente(21))
        d.text((x, 98), "La cuerda queda redonda." if max(a["aplastado_max"], b["aplastado_max"]) < 0.01 else
               f"Ahí mide {coma(min(a['grueso_min'], b['grueso_min']))} d de grueso y {coma(max(a['ancho_max'], b['ancho_max']))} "
               "d de ancho.", fill=(60, 60, 60), font=_fuente(21))
        d.text((x, 128), _limites_de_hoy(nombre, a, b), fill=(60, 60, 60), font=_fuente(21))
        y = cab
        for cara, vista in filas:
            im = imagenes[nombre, cara, vista]
            texto = ("Por delante" if cara == "frente" else "Por detrás") + VISTAS[vista]
            if vista != "entera":       # el cuadrado del medio
                y0 = (im.height - im.width) // 2
                im = im.crop((0, y0, im.width, y0 + im.width))
            im = im.resize((ancho, alto if vista == "entera" else ancho), Image.Resampling.LANCZOS)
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
    trabajos, tomas = [], [(n, c, v) for n in nombres for c in CARAS for v in VISTAS]
    for nombre, cara, vista in tomas:
        t = blender.preparar(escena(nombre, cara), _ruta("datos/blender"), f"{nombre}-{cara}",
                             ensanchar=GRADOS[nombre].ensanchar)
        t["salida"] = str(_ruta(f"datos/blender/{nombre}-{cara}-{vista}.png"))
        t["camara"] = camara(nombre, cara, vista)
        trabajos.append(t)
    t0 = time.time()
    blender.renderizar(trabajos, ancho, alto)
    print(f"Blender: {len(trabajos)} imágenes en {time.time() - t0:.0f} s", flush=True)
    for nombre, cara, vista in tomas:
        etiquetas = None
        if vista == "entera":
            etiquetas = Image.open(_ruta(f"datos/nombres-{nombre}-{cara}.png")).convert("RGBA")
        im = blender.componer(_ruta(f"datos/blender/{nombre}-{cara}-{vista}.png"), etiquetas, ancho, alto)
        _guardar(im, _ruta(f"{nombre}-{cara}-{vista}.png"))


def _cual(nombres) -> str:
    return "-ficha" if GRADOS[nombres[0]].ficha else ""


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("orden", choices=("apretar", "escenas", "medir", "sencilla", "blender", "lamina"))
    p.add_argument("grados", nargs="*", default=list(LOS_TRES))
    p.add_argument("--cara", choices=CARAS)
    p.add_argument("--vistas", nargs="+", choices=VISTAS, default=list(VISTAS))
    p.add_argument("--salida", help="el nombre de la lámina, sin .png")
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
        ims = {(n, c, v): dibujo(n, c, v) for n in a.grados for c in CARAS for v in a.vistas}
        lamina(a.grados, ims, f"{a.salida or 'lamina-sencilla' + _cual(a.grados)}.png",
               "Dibujo sencillo de la misma malla que recibe Blender, con la cámara de la ficha. d es el grueso de la cuerda.")
    elif a.orden == "blender":
        con_blender(a.grados)
    else:
        ims = {(n, c, v): Image.open(_ruta(f"{n}-{c}-{v}.png")).convert("RGB")
               for n in a.grados for c in CARAS for v in a.vistas}
        lamina(a.grados, ims, f"{a.salida or 'lamina' + _cual(a.grados)}.png",
               "As de guía terminado, en Blender y con la cámara de la ficha. d es el grueso de la cuerda.")


if __name__ == "__main__":
    main()
