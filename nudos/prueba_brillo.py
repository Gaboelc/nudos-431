"""La prueba del brillo de la cuerda en los videos (tasks/t/aspecto-videos.md): la cuerda de hoy y dos con menos brillo y más
fibra, en 4K, con lo que se leen sus cruces y lo que titilan. Nada de esto entra en los videos.

    python -m nudos.prueba_brillo preparar            # con el procesador: los cuadros de la mesa
    python -m nudos.prueba_brillo dibujar mesa        # y titileo, y practica. Con la tarjeta: dentro del candado
    python -m nudos.prueba_brillo medir               # y lamina, con las medidas

La toma de «En la práctica» es la de nudos/prueba_luz.py (`preparar` de allá), con la luz de hoy.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

TAM = (3840, 2160)
# Lo que cambia es del material de la cuerda (render/blender/aspecto.material_cuerda): `rugosidad`, lo ancho y apagado del
# reflejo; `especular`, cuánto refleja; `anisotropia`, cuánto se estira el reflejo a lo largo del hilo; `sheen`, la pelusa;
# y `filamentos`, el relieve de las fibras.
OPCIONES = [
    {"clave": "A", "nombre": "La de hoy", "aspecto": {}},
    {"clave": "B", "nombre": "Menos brillo y más fibra",
     "aspecto": {"rugosidad": 0.5, "especular": 0.35, "anisotropia": 0.6, "sheen": 0.3, "filamentos": 0.7}},
    {"clave": "C", "nombre": "Casi mate y con mucha fibra",
     "aspecto": {"rugosidad": 0.7, "especular": 0.2, "anisotropia": 0.4, "sheen": 0.35, "filamentos": 1.0}},
]
MESA = {"brillo-as": ("as-de-guia", 64.0, "En la mesa: as de guía"),
        "brillo-pescador": ("pescador-doble", 99.8, "En la mesa: pescador doble, con los cruces apretados"),
        "brillo-negro": ("pescador-doble", 110.0, "Pescador doble ya apretado, sin naranja")}
SEGUIDOS = ("pescador-doble", 89.0, 6)      # el nudo, el segundo y cuántos cuadros seguidos, con la cuerda quieta
SALTO = 0.3             # lo que salta la u (una vuelta de la textura) de un tramo al que tiene debajo: unos 2 diámetros
VENTANA = 14            # px del 4K a cada lado del borde de un cruce
SE_PIERDE = 1.0         # un borde que se separa menos que lo que varía la trenza a cada lado no se lee


# --------------------------------------------------------------------------
# Los cuadros
# --------------------------------------------------------------------------
def _de_un_nudo(slug: str) -> str:
    from .prueba_aspecto_videos import guardar_toma
    from .prueba_tarjeta import montado
    modelo, mo = montado(slug)
    lineas = [guardar_toma(c, modelo, mo, int(round(s * mo.fps))) for c, (x, s, _) in MESA.items() if x == slug]
    if slug == SEGUIDOS[0]:
        k = int(round(SEGUIDOS[1] * mo.fps))
        lineas += [guardar_toma(f"brillo-seguido-{i}", modelo, mo, k + i) for i in range(SEGUIDOS[2])]
    return "\n".join(lineas)


def preparar() -> None:
    os.environ["NUDOS_PROCESOS"] = "1"
    with ProcessPoolExecutor(2) as pool:
        for x in pool.map(_de_un_nudo, sorted({s for s, _, _ in MESA.values()})):
            print(x, flush=True)


def dibujar(que: str) -> None:
    """`mesa`, `titileo` o `practica`: cada tanda, en un solo Blender y con el naranja elegido."""
    from . import prueba_aspecto_videos as P
    ops = [{**o, "resaltado": "real-vivo"} for o in OPCIONES]
    if que == "practica":
        from . import prueba_luz
        prueba_luz.dibujar_aspectos("comedor", "nudo", [(o["clave"], o["aspecto"]) for o in OPCIONES], P.TRABAJO / "brillo", TAM)
    elif que == "mesa":
        P.dibujar(MESA, ops, "brillo", True, TAM, True)
    else:
        P.dibujar([f"brillo-seguido-{i}" for i in range(SEGUIDOS[2])], ops, "brillo", True, TAM, True)


# --------------------------------------------------------------------------
# La medida
# --------------------------------------------------------------------------
def bordes(u: np.ndarray, salto: float = SALTO) -> np.ndarray:
    """Los píxeles (y, x) donde un tramo de cuerda pasa por encima de otro: los dos son cuerda y la u salta."""
    m = np.zeros(u.shape, bool)
    with np.errstate(invalid="ignore"):
        m[:, :-1] |= np.abs(np.diff(u, axis=1)) > salto
        m[:-1] |= np.abs(np.diff(u, axis=0)) > salto
    return np.argwhere(m)


def cruces(L: np.ndarray, u: np.ndarray, zonas: np.ndarray, n: int = 3000) -> dict[str, float]:
    """Cuánto se separan en color los dos tramos del mismo color a cada lado del borde de un cruce. `separa`, la mediana de su
    diferencia (CIE76); `resalta`, esa diferencia entre lo que varía la trenza a cada lado; `pierde`, el % de los bordes que
    no llega a SE_PIERDE."""
    ps = bordes(u)
    ps = ps[(ps >= VENTANA).all(1) & (ps[:, 0] < u.shape[0] - VENTANA) & (ps[:, 1] < u.shape[1] - VENTANA)]
    if len(ps) > n:
        ps = ps[np.random.default_rng(1).choice(len(ps), n, replace=False)]
    dif, veces = [], []
    for y, x in ps:
        v = slice(y - VENTANA, y + VENTANA + 1), slice(x - VENTANA, x + VENTANA + 1)
        w, z, c = u[v], zonas[v], L[v]
        a, b = u[y, x], next(q for q in (u[y, x + 1], u[y + 1, x]) if abs(q - u[y, x]) > SALTO)
        lados = [np.abs(w - q) < SALTO / 2 for q in (a, b)]
        if min(m.sum() for m in lados) < 60 or (np.median(z[lados[0]], axis=0) != np.median(z[lados[1]], axis=0)).any():
            continue
        p, q = (c[m] for m in lados)
        d = float(np.linalg.norm(np.median(p, axis=0) - np.median(q, axis=0)))
        ruido = float(np.mean([np.median(np.linalg.norm(k - np.median(k, axis=0), axis=1)) for k in (p, q)]))
        dif.append(d)
        veces.append(d / max(ruido, 1e-6))
    if not dif:
        return {"separa": 0.0, "resalta": 0.0, "pierde": 0.0, "bordes": 0}
    return {"separa": round(float(np.median(dif)), 1), "resalta": round(float(np.median(veces)), 2),
            "pierde": round(float(np.mean(np.array(veces) < SE_PIERDE) * 100), 1), "bordes": len(dif)}


def brillo(L: np.ndarray, m: np.ndarray) -> dict[str, float]:
    """De la cuerda sin resaltar (máscara `m`): `reflejo`, el % de sus píxeles que se ven casi blancos (claros y sin color), y
    `claro`, su luz media (L*)."""
    q = L[m]
    croma = np.hypot(q[:, 1], q[:, 2])
    return {"reflejo": round(float(((q[:, 0] > 45) & (croma < 15)).mean() * 100), 1), "claro": round(float(q[:, 0].mean()), 1)}


def titileo(ls: list[np.ndarray], m: np.ndarray) -> float:
    """Lo que cambia la luz (L*) de un cuadro al siguiente sin que nada se mueva a esa velocidad: cada cuadro contra la media
    del anterior y el que sigue. El movimiento parejo de la cámara casi se anula."""
    return round(float(np.mean([np.abs(b - (a + c) / 2)[m].mean() for a, b, c in zip(ls, ls[1:], ls[2:])])), 2)


def medir() -> dict:
    """Los cruces y el reflejo de cada cuadro de la mesa y el titileo, con el color del video y sin su grano."""
    from .color import revelar
    from .prueba_aspecto_videos import TRABAJO, ZONAS, _leer, encoger, lab
    base, out = TRABAJO / "brillo", {}

    def de(t, o):
        return lab(np.asarray(revelar(_abrir(base / f"{t}-{o['clave']}.png"))))
    for t in MESA:
        u, z = np.load(base / f"{t}-largo.npy"), _leer(base / f"{t}-zonas.png")
        m = encoger((z == np.array(ZONAS["azul"])).all(-1), 3)
        for o in OPCIONES:
            L = de(t, o)
            out.setdefault(t, {})[o["clave"]] = {**cruces(L, u, z), **brillo(L, m)}
            print(t, o["clave"], out[t][o["clave"]], flush=True)
    seguidos = [f"brillo-seguido-{i}" for i in range(SEGUIDOS[2])]
    dentro = np.all([encoger(np.isfinite(np.load(base / f"{t}-largo.npy")), 6) for t in seguidos], axis=0)
    for o in OPCIONES:
        ls = [de(t, o)[..., 0] for t in seguidos]
        # También a la mitad del tamaño: así lo ve quien mira el video en 1080p.
        chicos = [x.reshape(TAM[1] // 2, 2, TAM[0] // 2, 2).mean((1, 3)) for x in ls]
        out.setdefault("titileo", {})[o["clave"]] = {
            "4k": titileo(ls, dentro), "1080": titileo(chicos, dentro[::2, ::2])}
    print("titileo", out["titileo"], flush=True)
    (base / "medidas.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


def _abrir(ruta):
    from PIL import Image
    with Image.open(ruta) as im:
        return im.convert("RGB")


# Las filas de la lámina: la toma, su rótulo y, si va de cerca, la esquina del recorte del 4K (a tamaño real).
FILAS = [("brillo-as", "En la mesa: as de guía", None),
         ("brillo-pescador", "En la mesa, con cruces apretados: pescador doble", None),
         ("brillo-pescador", "El mismo, de cerca", (1380, 640)), ("practica", "«En la práctica»: as de guía", None),
         ("practica", "El mismo, de cerca", (1650, 820))]


def lamina(ancho: int = 960) -> None:
    """Una columna por opción y una fila por toma, con los cruces que se pierden y el reflejo debajo de las de la mesa."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, TRABAJO, _letra, terminado
    base, alto, m, titulo, pie = TRABAJO / "brillo", ancho * 9 // 16, 24, 84, 88
    medidas = json.loads((base / "medidas.json").read_text(encoding="utf-8"))
    hoja = Image.new("RGB", (m + (ancho + m) * len(OPCIONES), titulo + (alto + pie) * len(FILAS) + m), "white")
    d = ImageDraw.Draw(hoja)
    for i, o in enumerate(OPCIONES):
        x, im = m + i * (ancho + m), {t: terminado(base / f"{t}-{o['clave']}.png") for t in {t for t, _, _ in FILAS}}
        d.text((x, 16), f"{o['clave']}. {o['nombre']}", fill="#16202f", font=_letra(40, True))
        for f, (t, rotulo, esquina) in enumerate(FILAS):
            y = titulo + f * (alto + pie)
            cuadro = (im[t].crop((*esquina, esquina[0] + ancho, esquina[1] + alto)) if esquina
                      else im[t].resize((ancho, alto), Image.Resampling.LANCZOS))
            hoja.paste(cuadro, (x, y))
            if t in medidas and not esquina:
                q = medidas[t][o["clave"]]
                d.text((x, y + alto + 6), f"Bordes de cruce poco claros: {q['pierde']:.0f} %     Reflejo casi blanco: "
                       f"{q['reflejo']:.0f} %", fill="#16202f", font=_letra(30, True))
            if i == 0:
                d.text((x, y + alto + (48 if t in medidas and not esquina else 6)), rotulo, fill="#586273", font=_letra(24))
    hoja.save(DESTINO / "brillo.png")


if __name__ == "__main__":
    {"preparar": preparar, "dibujar": dibujar, "medir": medir, "lamina": lamina}[sys.argv[1]](*sys.argv[2:])
