"""La prueba de la cinta de la punta en la cuerda crema (tasks/t/aspecto-videos.md): la blanca que eligió Gabriel para la negra,
la de hoy y dos oscuras, en la mesa (el pescador doble) y en «En la práctica» (un viento de la tienda, con la luz C).

    python -m nudos.prueba_cinta preparar      # con el procesador, después de `prueba_brillo preparar`
    python -m nudos.prueba_cinta dibujar mesa  # y practica. Con la tarjeta: va dentro del candado
    python -m nudos.prueba_cinta medir         # las cuatro, contra la crema y el naranja
    python -m nudos.prueba_cinta lamina marino # la blanca, la de hoy y la oscura que se diga
"""
from __future__ import annotations

import json
import sys

import numpy as np

from .armado import CINTA_33, RELLENO_33

OPCIONES = [("blanca", "Blanca", list(CINTA_33)), ("hoy", "La de hoy", [226, 92, 22]), ("marino", "Azul marino", [20, 38, 92]),
            ("negra", "Negra", [24, 24, 28])]
MESA = ("brillo-pescador", "brillo-negro")      # con el tramo resaltado hasta la punta, y sin él
VIENTO, TOMA = "viento-alero-1", "lugares-tienda-tensor"
CERCA, MEDIA = 22.0, 75.0     # d: de la cámara a la punta


def punta(malla: dict, cerca_de) -> np.ndarray:
    """El centro de la cinta de una malla (material 2) que queda más cerca de un punto."""
    with np.load(malla["malla"]) as f:
        pos, caras, mat = np.asarray(f["vertices"], float), f["caras"], f["material"]
    ps = pos[np.unique(caras[mat == 2])]
    k = int(np.argmin(np.linalg.norm(ps - cerca_de, axis=1)))
    return ps[np.linalg.norm(ps - ps[k], axis=1) < 1.6].mean(axis=0)


def preparar() -> None:
    from . import lugares
    from . import utileria as U
    from .prueba_luz import _carpeta, _guardar
    base = _carpeta() / "cinta"
    l = lugares.lugar("tienda")
    datos = lugares.preparar(l, base / "tienda")
    c = U.camara_de(l, next(t for t in l.tomas if t.nombre == TOMA))
    p = punta(next(x for x in datos["cuerdas"] if x["nombre"] == VIENTO), c["mira"])
    d = U._unitario(np.subtract(c["pos"], c["mira"]))
    datos["tomas"] = [{"nombre": n, "camara": {**c, "pos": (p + lejos * d).tolist(), "mira": p.tolist()}}
                      for n, lejos in (("cerca", CERCA), ("media", MEDIA))]
    print("la punta:", np.round(p, 2), "la cámara, a", [round(float(t["camara"]["pos"][2]), 1) for t in datos["tomas"]], "d del suelo")
    _guardar([datos], base)


def dibujar(que: str) -> None:
    from . import prueba_aspecto_videos as P
    from .prueba_luz import _blender, _carpeta
    if que == "mesa":
        ops = [{"clave": c, "resaltado": "real-vivo", "aspecto": {"cinta": list(CINTA_33), "cinta_clara": rgb}}
               for c, _, rgb in OPCIONES]
        P.dibujar(MESA, ops, "cinta", True, (3840, 2160))
    else:
        base = _carpeta() / "cinta"
        _blender("tienda", None, [(c, {"relleno": RELLENO_33, "cinta": rgb}) for c, _, rgb in OPCIONES], base, P.TAM, base=base)


# --------------------------------------------------------------------------
# La medida y la lámina
# --------------------------------------------------------------------------
def cambia(cuadros: list[np.ndarray], minimo: float = 12.0) -> np.ndarray:
    """La máscara de la cinta de la crema: lo único que cambia de una opción a otra (cuadros en CIELAB)."""
    return np.max([np.linalg.norm(c - cuadros[0], axis=-1) for c in cuadros[1:]], axis=0) > minimo


def _mesa(t: str) -> tuple[dict, np.ndarray]:
    from .prueba_aspecto_videos import TRABAJO, encoger, lab, terminado
    ls = {c: lab(np.asarray(terminado(TRABAJO / "cinta" / f"{t}-{c}.png"))) for c, _, _ in OPCIONES}
    return ls, encoger(cambia(list(ls.values())), 4)


def medir() -> dict:
    """La diferencia (CIE76) de cada cinta contra la cuerda crema y contra el naranja, con el color de cada zona en su mediana,
    como sale en el video."""
    from .prueba_aspecto_videos import TRABAJO, ZONAS, _leer, encoger
    ls, m = _mesa(MESA[0])
    z = _leer(TRABAJO / "cinta" / f"{MESA[0]}-zonas.png")
    crema, naranja = (encoger((z == np.array(ZONAS[k])).all(-1), 3) & ~m for k in ("crema", "naranja"))
    print("px de cinta, crema y naranja:", int(m.sum()), int(crema.sum()), int(naranja.sum()))
    out = {}
    for c, L in ls.items():
        cinta = np.median(L[m], axis=0)
        out[c] = {k: round(float(np.linalg.norm(cinta - np.median(L[q], axis=0))), 1)
                  for k, q in (("crema", crema), ("naranja", naranja))}
        print(c, out[c], flush=True)
    (TRABAJO / "cinta" / "medidas.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def _recorte(centro, ancho: int, tam: tuple[int, int]) -> tuple[int, int, int, int]:
    """La caja de 16:9 y `ancho` px alrededor de un punto (x, y), sin salirse del cuadro."""
    alto = ancho * 9 // 16
    x, y = (int(np.clip(c - n // 2, 0, t - n)) for c, n, t in zip(centro, (ancho, alto), tam))
    return x, y, x + ancho, y + alto


def lamina(oscura: str, ancho: int = 960) -> None:
    """Una columna por cinta: la punta de un viento de la tienda, de cerca y en toma media, y la mesa con el naranja y sin él."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, TRABAJO, _letra, terminado
    from .prueba_luz import _carpeta
    q = json.loads((TRABAJO / "cinta" / "medidas.json").read_text(encoding="utf-8"))
    cols = [o for o in OPCIONES if o[0] in ("blanca", "hoy", oscura)]
    centros = {t: np.argwhere(_mesa(t)[1]).mean(0)[::-1] for t in MESA}
    filas = [("cerca", None, "«En la práctica», de cerca: un viento de la tienda, con la luz C"), ("media", None, "El mismo, en toma media"),
             (MESA[0], 1920, "En la mesa: pescador doble, con el tramo resaltado"), (MESA[1], 1920, "En la mesa, sin tramo resaltado"),
             (MESA[1], 640, "La punta de la crema, de cerca")]
    alto, m, titulo, pie = ancho * 9 // 16, 24, 120, 48
    hoja = Image.new("RGB", (m + (ancho + m) * len(cols), titulo + (alto + pie) * len(filas)), "white")
    d = ImageDraw.Draw(hoja)
    for i, (c, nombre, _) in enumerate(cols):
        x = m + i * (ancho + m)
        d.text((x, 14), f"{'ABC'[i]}. {nombre}", fill="#16202f", font=_letra(40, True))
        d.text((x, 68), f"Diferencia: {q[c]['crema']:.0f} con la crema, {q[c]['naranja']:.0f} con el naranja", fill="#16202f", font=_letra(28))
        for f, (t, corte, rotulo) in enumerate(filas):
            y = titulo + f * (alto + pie)
            im = terminado((TRABAJO if corte else _carpeta()) / "cinta" / f"{t}-{c}.png")
            if corte:
                im = im.crop(_recorte(centros[t], corte, im.size))
            hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
            if i == 0:
                d.text((x, y + alto + 6), rotulo, fill="#586273", font=_letra(26))
    hoja.save(DESTINO / "punta-crema.png")


if __name__ == "__main__":
    {"preparar": preparar, "dibujar": dibujar, "medir": medir, "lamina": lamina}[sys.argv[1]](*sys.argv[2:])
