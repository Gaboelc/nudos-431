"""La prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md): la luz de hoy y dos intensidades de relleno, en un
lugar de árboles y en uno abierto, con su medida y su lámina. Nada de esto entra en los videos.

    python -m nudos.prueba_luz preparar   # con el procesador: las mallas de los dos lugares
    python -m nudos.prueba_luz dibujar comedor   # y asta. Con la tarjeta: va dentro del candado (docs/comandos.md)
    python -m nudos.prueba_luz lamina     # mide y arma la lámina

El relleno `k` es luz de cielo: a la sombra llega `1 + k` veces la luz de hoy, y al sol casi la misma. Entra por dos lados,
porque el lugar tiene dos partes (render/blender/prueba_luz.py):
- los troncos, el toldo, las cuerdas y la utilería reciben más luz del cielo, sin tocar el sol;
- la loma, los árboles de atrás y el color del suelo son la foto del lugar, a la que ninguna luz le llega: ahí se
  multiplica lo que está a la sombra (`ganancia`). Multiplicar guarda su contraste; sumar es lo que la deja lechosa.
"""
from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

OPCIONES = [("A", "La de hoy", 0.0), ("B", "Relleno suave", 0.7), ("C", "Relleno fuerte", 1.6)]
SOMBRA, SOL = 0.015, 0.08     # el brillo de la foto (lineal): hasta aquí es sombra y desde aquí es sol
VELO = (15.0, 50.0)           # grados desde el sol: hasta aquí la foto queda como está y desde aquí lleva todo el relleno
VENTANA, SUAVE = 12, 0.15     # px de la foto en 4K y contraste (en logaritmo, al cuadrado) que se toma por una misma luz
# De 255: por debajo, casi negro. El toldo da 33 % sin comprimir y, en el 4K ya hecho, el 38 % de la revisión del 22 dic.
NEGRO = 24
AJUSTES = {"muestras": 24, "sin_temblor": True}          # los de «En la práctica» en los 33 (armado.AJUSTES_PRACTICA)
# Las filas de la lámina: (nombre, rótulo). Las dos primeras son el mismo lugar con el atado guardado del as de guía.
FILAS = [("toldo", "Entre árboles: el toldo del as de guía"), ("nudo", "Entre árboles: el nudo de cerca"),
         ("asta", "Lugar abierto: el asta")]
SEGUNDOS = {"toldo": 157.0, "nudo": 145.0}


# --------------------------------------------------------------------------
# La foto con relleno (solo numpy: también corre dentro de Blender)
# --------------------------------------------------------------------------
def media(x: np.ndarray, n: int) -> np.ndarray:
    """El promedio de cada pixel con sus vecinos, en un cuadrado de `2n + 1` px."""
    for eje in (0, 1):
        t = x.shape[eje]
        s = np.concatenate([np.zeros_like(np.take(x, [0], eje)), np.cumsum(x, eje)], eje)
        a, b = np.clip(np.arange(t) - n, 0, t), np.clip(np.arange(t) + n + 1, 0, t)
        forma = (-1, 1) if eje == 0 else (1, -1)
        x = (np.take(s, b, eje) - np.take(s, a, eje)) / (b - a).reshape(forma)
    return x


def ganancia(brillo: np.ndarray, k: float) -> np.ndarray:
    """Por cuánto se multiplica cada pixel de la foto: `1 + k` a la sombra y 1 al sol y en el cielo. La sombra se busca en la
    luz de alrededor sin cruzar los bordes (un filtro guiado), así las hojas guardan su contraste y no queda un halo."""
    x = np.log(np.maximum(brillo.astype(np.float64), 1e-5))
    m = media(x, VENTANA)
    v = media(x * x, VENTANA) - m * m
    a = v / (v + SUAVE)
    luz = media(a, VENTANA) * x + media((1.0 - a) * m, VENTANA)
    t = np.clip((luz - np.log(SOMBRA)) / (np.log(SOL) - np.log(SOMBRA)), 0.0, 1.0)
    return (1.0 + k * (1.0 - t * t * (3.0 - 2.0 * t))).astype(np.float32)


def lejos_del_sol(brillo: np.ndarray) -> np.ndarray:
    """Cuánto del relleno va en cada pixel de la foto entera: nada cerca del sol y todo lejos (VELO). La lente ya dejó ahí un
    velo claro sobre los árboles, que no es sombra: con relleno, se ven lavados."""
    alto, ancho = brillo.shape
    i, j = np.unravel_index(np.argmax(brillo), brillo.shape)
    elev = (np.arange(alto) + 0.5) / alto * np.pi - np.pi / 2
    giro = (np.arange(ancho) - j) / ancho * 2 * np.pi
    c = np.sin(elev)[:, None] * np.sin(elev[i]) + np.cos(elev)[:, None] * np.cos(elev[i]) * np.cos(giro)
    t = np.clip((np.degrees(np.arccos(np.clip(c, -1.0, 1.0))) - VELO[0]) / (VELO[1] - VELO[0]), 0.0, 1.0)
    return (t * t * (3.0 - 2.0 * t)).astype(np.float32)


# --------------------------------------------------------------------------
# Las tomas
# --------------------------------------------------------------------------
def _carpeta():
    from .prueba_aspecto_videos import TRABAJO
    return TRABAJO / "luz"


def preparar() -> None:
    """Los dos lugares y los cuadros del as de guía, con la cámara del video, en TRABAJO/luz/lugares.json."""
    from . import firme, guion, lugares, montaje
    from . import utileria as U
    from . import video as V
    from .prueba_aspecto_videos import _guardado
    base = _carpeta()
    base.mkdir(parents=True, exist_ok=True)
    slug = "as-de-guia"
    modelo, tramos, err = _guardado(slug)
    ap = firme.en_una_curva({**U.cargar_aplicacion(V.carpeta_cuadros(slug) / "practica"), "huella": "guardada"})
    partes = guion.revisado(modelo.spec)
    mo = montaje.montar(modelo, tramos, "horizontal", montaje.voces_disponibles(partes), partes, errores=err, practica=ap)
    l = U.lugar(U.LUGAR_DE[slug])
    comedor = U.preparar(l, base / "comedor", dinamico=True, slug=slug)
    cs = {n: mo.cuadros[int(round(s * mo.fps))] for n, s in SEGUNDOS.items()}
    cuad = U.preparar_cuadros(l, mo.practica, [(c.practica, n, "") for n, c in cs.items()], base / "cuadros")
    for t in cuad["trabajos"]:
        c = cs[t["toma"]].camara
        t["camara"] = {"pos": [float(x) for x in c["pos"]], "mira": [float(x) for x in c["target"]], "fov": float(c["fov"])}
        print(f"{t['toma']}: el cuadro {t['k']} del motor, {SEGUNDOS[t['toma']]} s de {mo.duracion:.1f}", flush=True)
    a = lugares.lugar("asta")
    asta = lugares.preparar(a, base / "asta")
    (base / "lugares.json").write_text(json.dumps([
        {**comedor, "cuadros": cuad, "tomas": []},
        {**asta, "tomas": [{"nombre": "asta", "camara": U.camara_de(a, a.tomas[0])}]}]), encoding="utf-8")


def dibujar(clave_lugar: str, opciones=OPCIONES) -> None:
    """Un lugar con cada relleno, en un solo Blender."""
    from .prueba_aspecto_videos import TAM
    _blender(clave_lugar, None, [(clave, {"relleno": k}) for clave, _, k in opciones], _carpeta(), TAM)


def dibujar_aspectos(clave_lugar: str, toma: str, opciones: list, salida, tam) -> None:
    """Una toma con la luz de hoy y otros valores del aspecto: [(clave, {valor: …})]. Deja `<salida>/practica-<clave>.png`."""
    _blender(clave_lugar, toma, [(clave, {"relleno": 0.0, **a}) for clave, a in opciones], salida, tam, "practica")


def _blender(clave_lugar: str, toma, opciones: list, salida, tam, nombre: str = "") -> None:
    from . import RAIZ
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    from .video import orden_blender
    base = _carpeta()
    salida.mkdir(parents=True, exist_ok=True)
    motor, _ = motor_y_muestras(MOTOR_VIDEO)
    ls = []
    for clave, a in opciones:
        for x in json.loads((base / "lugares.json").read_text(encoding="utf-8")):
            if x["clave"] != clave_lugar:
                continue
            x["aspecto"].update(a)
            if toma and x.get("cuadros"):
                x["cuadros"]["trabajos"] = [t for t in x["cuadros"]["trabajos"] if t["toma"] == toma]
            for t in (x.get("cuadros") or {}).get("trabajos", []):
                t["salida"] = str(salida / f"{nombre or t['toma']}-{clave}.png")
            for t in x["tomas"]:
                t["nombre"] += f"-{clave}"
            ls.append(x)
    lote = salida / f"lote-{clave_lugar}.json"
    lote.write_text(json.dumps({"motor": motor, "ajustes": {**AJUSTES_MOTOR[motor], **AJUSTES}, "ancho": tam[0], "alto": tam[1],
                                "salida": str(salida), "lugares": ls}), encoding="utf-8")
    r = subprocess.run(orden_blender(RAIZ / "render" / "blender" / "prueba_luz.py", lote), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    (salida / f"blender-{clave_lugar}.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith(("listo:", "tierra", "relleno"))), flush=True)
    if r.returncode:
        raise SystemExit("\n".join((r.stdout + r.stderr).splitlines()[-30:]))


# --------------------------------------------------------------------------
# La medida y la lámina
# --------------------------------------------------------------------------
def medida(im: np.ndarray) -> dict[str, float]:
    """De un cuadro terminado (0-255): `negro`, el % casi negro; `piso`, su tono más oscuro (percentil 1, de 255), que sube si
    queda lechoso; `contraste`, lo que hay de lo oscuro a lo claro (percentiles 5 y 95 de L*, 0-100); y `medio`, su brillo."""
    from .prueba_aspecto_videos import lab
    y = im.astype(float) @ np.array([0.2126, 0.7152, 0.0722])
    L = lab(im)[..., 0]
    a, b = np.percentile(L, [5, 95])
    return {"negro": round(float((y < NEGRO).mean() * 100), 1), "piso": round(float(np.percentile(y, 1)), 1),
            "contraste": round(float(b - a), 1), "medio": round(float(y.mean()), 1)}


def lamina(opciones=OPCIONES, filas=FILAS, nombre: str = "luz", ancho: int = 960) -> dict:
    """Una columna por opción y una fila por toma, con la medida debajo de cada cuadro."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, _letra, terminado
    base, alto = _carpeta(), ancho * 9 // 16
    m, titulo, pie = 24, 84, 90
    hoja = Image.new("RGB", (m + (ancho + m) * len(opciones), titulo + (alto + pie) * len(filas) + m), "white")
    d = ImageDraw.Draw(hoja)
    medidas: dict = {}
    for i, (clave, rotulo, _) in enumerate(opciones):
        x = m + i * (ancho + m)
        d.text((x, 16), f"{clave}. {rotulo}", fill="#16202f", font=_letra(40, True))
        for f, (toma, titulo_fila) in enumerate(filas):
            im = terminado(base / f"{toma}-{clave}.png")
            y = titulo + f * (alto + pie)
            hoja.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
            q = medidas.setdefault(toma, {})[clave] = medida(np.asarray(im))
            d.text((x, y + alto + 6), f"Casi negro: {q['negro']:.0f} %     Contraste: {q['contraste']:.0f}", fill="#16202f",
                   font=_letra(32, True))
            if i == 0:
                d.text((x, y + alto + 48), titulo_fila, fill="#586273", font=_letra(24))
    hoja.save(DESTINO / f"{nombre}.png")
    (base / "medidas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    for toma, q in medidas.items():
        for clave, v in q.items():
            print(toma, clave, v)
    return medidas


if __name__ == "__main__":
    {"preparar": preparar, "dibujar": dibujar, "lamina": lamina}[sys.argv[1]](*sys.argv[2:])
