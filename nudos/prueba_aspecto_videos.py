"""Las pruebas de aspecto de los videos (tasks/t/aspecto-videos.md): el mismo cuadro con cada opción, con el color, la
viñeta y el grano del video, su medida y una lámina para que Gabriel elija. Nada de esto entra en los videos.

    python -m nudos.prueba_aspecto_videos tomas     # con el procesador: el cuadro de cada caso, del atado guardado
    python -m nudos.prueba_aspecto_videos dibujar   # con la tarjeta: va dentro del candado (docs/comandos.md)
    python -m nudos.prueba_aspecto_videos lamina    # mide y arma la lámina
    # Y tomas-punta, dibujar-punta y lamina-punta: la cinta del chicote junto al naranja nuevo.

Las tomas salen del atado guardado de los tres pilotos (NUDOS_CUADROS), aunque su huella sea de otro código: para ver un
color da lo mismo, y no se vuelve a atar ni se escribe nada ahí.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import RAIZ

DESTINO = Path(os.environ.get("NUDOS_ASPECTO_VIDEOS") or "D:/nudos/aspecto-videos")
TRABAJO = DESTINO / "trabajo"
GUION = RAIZ / "render" / "blender" / "prueba_aspecto_videos.py"
TAM = (1920, 1080)

# Los tres casos: el nudo y el segundo del video (el del 4K aprobado, con sus voces).
CASOS = {
    "cuerda": ("as-de-guia", 64.0, "Cuerda sola"),
    "amarre": ("amarre-cuadrado", 45.0, "Amarre, con sus palos grises"),
    "eslinga": ("eslinga-de-andamio", 47.0, "Eslinga, con su tabla gris"),
}
# Donde el tramo resaltado llega hasta la punta: que la cinta se siga distinguiendo del naranja nuevo.
PUNTA = {"punta": ("as-de-guia", 58.0, "La punta junto al tramo resaltado")}
OPCIONES_PUNTA = [
    {"clave": "roja", "nombre": "Cinta roja, la de hoy", "resaltado": "real-vivo"},
    {"clave": "oscura", "nombre": "Cinta roja oscura", "resaltado": "real-vivo", "aspecto": {"cinta": [150, 8, 24]}},
    {"clave": "blanca", "nombre": "Cinta blanca", "resaltado": "real-vivo", "aspecto": {"cinta": [236, 233, 226]}},
]

# La madera de la mesa del estudio (aspecto.AJUSTES_ESCENA): su tono claro y su veta. El naranja más vivo es el del
# resaltado (trenza.ESTILOS["real-ambar"]), con menos amarillo y más saturado.
ESTILOS = {"real-vivo": {"de": "real-ambar", "claro": [255, 190, 96], "medio": [255, 112, 0], "oscuro": [116, 38, 0]}}
OPCIONES = [
    {"clave": "A", "nombre": "La de hoy"},
    {"clave": "B", "nombre": "Gris cálido", "aspecto": {"madera_claro": [222, 206, 186], "madera_oscuro": [150, 130, 110]}},
    {"clave": "C", "nombre": "Gris casi blanco", "aspecto": {"madera_claro": [236, 232, 225], "madera_oscuro": [176, 171, 163]}},
    {"clave": "D", "nombre": "La de hoy, naranja más vivo", "resaltado": "real-vivo"},
]
# El color plano de cada zona (render/blender/prueba_aspecto_videos.ZONAS).
ZONAS = {"azul": (255, 0, 0), "crema": (0, 0, 0), "naranja": (0, 255, 0), "mesa": (255, 255, 0), "palos": (255, 0, 255)}
CINTA = (0, 0, 255)
PARES = (("naranja", "mesa", "Naranja y mesa"), ("azul", "mesa", "Cuerda y mesa"), ("palos", "mesa", "Palos y mesa"))
SIN_SOMBRA = 0.04       # lo más que cambia el brillo (0-1) un pixel sin sombra al apagar las sombras
BORDE = 3               # px que se le quitan al borde de cada zona
CERCA = 90              # px: la mesa que se compara con cada pieza es la que tiene a menos de esto (la luz cae hacia los bordes)


# --------------------------------------------------------------------------
# Las tomas
# --------------------------------------------------------------------------
def _guardado(slug: str):
    """El modelo del nudo, y el atado y el error guardados, sin mirar si su huella es la del código de ahora."""
    from . import video as V
    modelo = V.construir([slug])[slug]
    dest = V.carpeta_cuadros(slug)
    info = json.loads((dest / "atado.json").read_text(encoding="utf-8"))
    with mock.patch.object(V, "_huella", return_value=info["huella"]), mock.patch.object(V, "codigo_atar", return_value=""):
        tramos, _ = V.atar(modelo)
    if not (dest / "errores.json").exists():
        return modelo, tramos, None
    ei = json.loads((dest / "errores.json").read_text(encoding="utf-8"))
    with mock.patch.object(V, "huella_errores", return_value=(ei["huella"], ei.get("resaltado"))):
        err = V.errores(modelo, solo_guardado=True)
    return modelo, tramos, err


def toma(caso: str) -> str:
    """Prepara la toma de un caso: su escena, la malla de la cuerda y su cámara, en TRABAJO/<caso>*."""
    os.environ["NUDOS_MOTOR"] = "1"
    from . import guion, montaje
    slug, seg, _ = {**CASOS, **PUNTA}[caso]
    modelo, tramos, err = _guardado(slug)
    partes = guion.revisado(modelo.spec)
    mo = montaje.montar(modelo, tramos, "horizontal", montaje.voces_disponibles(partes), partes, errores=err)
    return guardar_toma(caso, modelo, mo, int(round(seg * mo.fps)))


def guardar_toma(caso: str, modelo, mo, k: int) -> str:
    """El cuadro `k` del montaje `mo`: su escena, la malla de la cuerda y su cámara, en TRABAJO/<caso>*."""
    from . import armado as A
    from . import blender
    from . import video as V
    from .aspecto import focos
    from .prueba_atar import mallas_anfitrion
    mallas = mallas_anfitrion(modelo)
    p = next(p for p in mo.planos if p.desde <= k < p.hasta)
    lista, j = mo.cuadros[p.desde:p.hasta], k - p.desde
    c = lista[j]
    info = A.info_escena(modelo, mo, p.escena, list(mallas) + A.utileria(mo, p.escena))
    esc = TRABAJO / f"{caso}-escena.json"
    esc.write_text(json.dumps({"mallas": A.mallas_de(mallas, p), "mesa": info["mesa"], "fondo": info["fondo"],
                               "luz": info["luz"]}), encoding="utf-8")
    V._iniciar_mallas(str(esc), blender.APLASTAR)
    X, s = V.dibujada(c, mo.h)
    malla, vel, dos = TRABAJO / f"{caso}-cuerda.npz", V.velocidad_vista(lista, j, mo.fps, mo.h), modelo.spec.plantilla is not None
    cuerdas = []
    if "cuerdas" in info:
        # Un nudo de dos cuerdas: una malla por cuerda, cada una con su grosor y su color, como en el video.
        from . import dos_cuerdas_dibujo as D
        ps = D.piezas(X, mo.h, c.resaltado, dos, info["cuerdas"], vel)
        cuerdas = [{"malla": str(TRABAJO / f"{caso}-cuerda-{i}.npz"), "estilo": p["estilo"]} for i, p in enumerate(ps)]
        D.preparar_mallas(ps, [x["malla"] for x in cuerdas], mo.h)
    else:
        V._preparar_malla(np.asarray(X, np.float32), V.tramos_de(c, len(X), mo.h, dos), str(malla), mo.h, vel, info["estilo"],
                          None if c.visible is None and s[0] == 0 else s)
    datos = {"nombre": caso, "escena": str(esc), "malla": str(malla), "cuerdas": cuerdas,
             "camara": V._datos_camara(c.camara),
             "foco": focos(lista, mo.fps)[j], "aspecto": info["aspecto"], "estilo": info["estilo"],
             "resaltado": info["resaltado"], "motor": info["motor"], "ajustes": info["ajustes"], "fps": mo.fps}
    (TRABAJO / f"{caso}.json").write_text(json.dumps(datos), encoding="utf-8")
    return f"{caso}: {modelo.spec.slug}, paso {c.paso}, {c.fase}, {k / mo.fps:.1f} s de {mo.duracion:.1f}; resaltado {c.resaltado}"


def tomas(casos=CASOS) -> None:
    TRABAJO.mkdir(parents=True, exist_ok=True)
    # Cada caso en su proceso; dentro de cada uno, construir va en uno solo.
    os.environ["NUDOS_PROCESOS"] = "1"
    with ProcessPoolExecutor(len(casos)) as pool:
        for linea in pool.map(toma, casos):
            print(linea, flush=True)


# --------------------------------------------------------------------------
# Blender
# --------------------------------------------------------------------------
def dibujar(casos=CASOS, opciones=OPCIONES, nombre: str = "mesa", medir: bool = True, tam=TAM,
            largo: bool = False) -> None:
    """Todos los casos con todas las opciones en un solo Blender, con los ajustes del 4K de los 33."""
    from .armado import TRES_AJUSTES
    from .video import orden_blender
    ts = [json.loads((TRABAJO / f"{c}.json").read_text(encoding="utf-8")) for c in casos]
    salida = TRABAJO / nombre
    salida.mkdir(exist_ok=True)
    lote = TRABAJO / f"{nombre}-lote.json"
    lote.write_text(json.dumps({"ancho": tam[0], "alto": tam[1], "largo": largo, "fps": ts[0]["fps"], "motor": ts[0]["motor"],
                                "ajustes": {**ts[0]["ajustes"], **TRES_AJUSTES}, "salida": str(salida), "tomas": ts,
                                "opciones": opciones, "estilos": ESTILOS, "medir": medir}), encoding="utf-8")
    r = subprocess.run(orden_blender(GUION, lote), capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith("listo:")), flush=True)
    if r.returncode:
        raise SystemExit("\n".join((r.stdout + r.stderr).splitlines()[-30:]))


# --------------------------------------------------------------------------
# La medida
# --------------------------------------------------------------------------
def lab(rgb) -> np.ndarray:
    """De sRGB (0-255) a CIELAB (D65)."""
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    t = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(t > 216 / 24389, np.cbrt(t), (24389 / 27 * t + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def encoger(m: np.ndarray, n: int) -> np.ndarray:
    """La máscara sin sus `n` px de borde."""
    for _ in range(n):
        d = np.zeros_like(m)
        d[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
        m = d
    return m


def mascaras(zonas: np.ndarray, con: np.ndarray, sin: np.ndarray) -> dict[str, np.ndarray]:
    """Los píxeles de cada zona, sin su borde y sin los que están en sombra (los que cambian al apagarlas)."""
    claro = np.abs(con.astype(float).mean(-1) - sin.astype(float).mean(-1)) <= SIN_SOMBRA * 255
    return {n: encoger((zonas == np.array(c)).all(-1), BORDE) & claro for n, c in ZONAS.items()}


def cerca(m: np.ndarray, n: int) -> np.ndarray:
    """Los píxeles a menos de `n` px de la máscara (en un cuadrado)."""
    return np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.BoxBlur(n))) > 0


def diferencias(im: np.ndarray, ms: dict[str, np.ndarray]) -> dict[str, float]:
    """La diferencia de color (CIE76) entre la mediana de cada zona y la de la mesa que tiene cerca."""
    L, out = lab(im), {}
    for a, b, _ in PARES:
        junto = ms[b] & cerca(ms[a], CERCA)
        if ms[a].sum() >= 300 and junto.sum() >= 300:
            out[f"{a}-{b}"] = round(float(np.linalg.norm(np.median(L[ms[a]], axis=0) - np.median(L[junto], axis=0))), 1)
    return out


def cinta_y_naranja(im: np.ndarray, zonas: np.ndarray) -> float:
    """La diferencia de color (CIE76) entre la cinta de la punta y el tramo resaltado."""
    L = lab(im)
    a, b = (encoger((zonas == np.array(c)).all(-1), BORDE) for c in (CINTA, ZONAS["naranja"]))
    return round(float(np.linalg.norm(np.median(L[a], axis=0) - np.median(L[b], axis=0))), 1)


def _leer(ruta: Path) -> np.ndarray:
    with Image.open(ruta) as im:
        return np.asarray(im.convert("RGB"))


def terminado(ruta: Path) -> Image.Image:
    """El cuadro como sale en el video: con su color, la viñeta y el grano (`armado._componer`)."""
    from .aspecto import posproceso_video
    from .color import revelar
    with Image.open(ruta) as im:
        return posproceso_video(revelar(im.convert("RGB")), 0).convert("RGB")


# --------------------------------------------------------------------------
# La lámina
# --------------------------------------------------------------------------
def _letra(px: int, fuerte: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if fuerte else "segoeui.ttf"), px)


def lamina(casos=CASOS, opciones=OPCIONES, nombre: str = "mesa", ancho: int = 960) -> dict:
    """Una columna por opción y una fila por caso, con la medida debajo de cada cuadro."""
    carpeta, alto = TRABAJO / nombre, ancho * TAM[1] // TAM[0]
    m, titulo, pie = 24, 84, 84
    hoja = Image.new("RGB", (m + (ancho + m) * len(opciones), titulo + (alto + pie) * len(casos) + m), "white")
    d = ImageDraw.Draw(hoja)
    medidas: dict = {}
    for i, o in enumerate(opciones):
        d.text((m + i * (ancho + m), 16), f"{o['clave']}. {o['nombre']}", fill="#16202f", font=_letra(40, True))
    for f, (c, (_, _, rotulo)) in enumerate(casos.items()):
        ms = mascaras(_leer(carpeta / f"{c}-zonas.png"), _leer(carpeta / f"{c}-{opciones[0]['clave']}.png"),
                      _leer(carpeta / f"{c}-sin-sombra.png"))
        for i, o in enumerate(opciones):
            im = terminado(carpeta / f"{c}-{o['clave']}.png")
            x, y = m + i * (ancho + m), titulo + f * (alto + pie)
            hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
            dif = medidas.setdefault(c, {})[o["clave"]] = diferencias(np.asarray(im), ms)
            texto = "     ".join(f"{r}: {dif[f'{a}-{b}']:.0f}" for a, b, r in PARES if f"{a}-{b}" in dif)
            texto = texto.replace("Palos", "Tabla") if c == "eslinga" else texto
            d.text((x, y + alto + 6), texto, fill="#16202f", font=_letra(32, True))
            if i == 0:
                d.text((x, y + alto + 46), rotulo + ". Diferencia de color: más alta, se distinguen mejor.",
                       fill="#586273", font=_letra(22))
    hoja.save(DESTINO / f"{nombre}.png")
    (carpeta / "medidas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    print(json.dumps(medidas, indent=1))
    return medidas


def lamina_punta(opciones=OPCIONES_PUNTA, ancho: int = 900) -> dict:
    """La punta con cada cinta: el cuadro entero, de cerca y cuánto se separa del naranja."""
    carpeta, zonas = TRABAJO / "punta", _leer(TRABAJO / "punta" / "punta-zonas.png")
    ys, xs = np.nonzero((zonas == np.array(CINTA)).all(-1))
    w, alto = 480, ancho * TAM[1] // TAM[0]
    h = w * alto // ancho
    x0, y0 = int(xs.mean()) - w * 2 // 3, max(int(ys.mean()) - h // 2, 0)
    m, titulo, pie = 24, 84, 70
    hoja = Image.new("RGB", (m + (ancho + m) * len(opciones), titulo + 2 * alto + m + pie), "white")
    d, medidas = ImageDraw.Draw(hoja), {}
    for i, o in enumerate(opciones):
        im = terminado(carpeta / f"punta-{o['clave']}.png")
        x = m + i * (ancho + m)
        d.text((x, 16), f"{'ABC'[i]}. {o['nombre']}", fill="#16202f", font=_letra(40, True))
        hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, titulo))
        hoja.paste(im.crop((x0, y0, x0 + w, y0 + h)).resize((ancho, alto), Image.Resampling.LANCZOS), (x, titulo + alto + m))
        medidas[o["clave"]] = v = cinta_y_naranja(np.asarray(im), zonas)
        d.text((x, titulo + 2 * alto + m + 8), f"Diferencia entre la cinta y el naranja: {v:.0f}", fill="#16202f", font=_letra(32, True))
    hoja.save(DESTINO / "punta.png")
    print(medidas)
    return medidas


if __name__ == "__main__":
    {"tomas": tomas, "dibujar": dibujar, "lamina": lamina, "tomas-punta": lambda: tomas(PUNTA),
     "dibujar-punta": lambda: dibujar(PUNTA, OPCIONES_PUNTA, "punta"), "lamina-punta": lamina_punta}[sys.argv[1]]()
