"""La prueba de la luz de «En la práctica» (tasks/t/aspecto-videos.md): la luz de hoy y dos intensidades de relleno, en un
lugar de árboles y en uno abierto, con su medida y su lámina. A los videos la lleva nudos/armado.py (RELLENO_33).

    python -m nudos.prueba_luz preparar   # con el procesador: las mallas de los dos lugares
    python -m nudos.prueba_luz dibujar comedor   # y asta. Con la tarjeta: va dentro del candado (docs/comandos.md)
    python -m nudos.prueba_luz lamina     # mide y arma la lámina

Y para los otros siete lugares y un trozo en movimiento, la de hoy y la C:

    python -m nudos.prueba_luz preparar-siete ; preparar-movimiento      # con el procesador
    python -m nudos.prueba_luz dibujar-siete tienda ; dibujar-movimiento  # con la tarjeta, dentro del candado
    python -m nudos.prueba_luz hoja ; movimiento     # la hoja de los siete, y la medida y el video del trozo

El relleno lo explica nudos/luz_practica.py. La elegida es la C (Gabriel, 22 dic: «C, relleno fuerte»).
"""
from __future__ import annotations

import json
import subprocess
import sys

import numpy as np

from .armado import RELLENO_33

OPCIONES = [("A", "La de hoy", 0.0), ("B", "Relleno suave", 0.7), ("C", "Relleno fuerte", RELLENO_33)]
# De 255: por debajo, casi negro. El toldo da 33 % sin comprimir y, en el 4K ya hecho, el 38 % de la revisión del 22 dic.
NEGRO = 24
AJUSTES = {"muestras": 24, "sin_temblor": True}          # los de «En la práctica» en los 33 (armado.AJUSTES_PRACTICA)
# Las filas de la lámina: (nombre, rótulo). Las dos primeras son el mismo lugar con el atado guardado del as de guía.
FILAS = [("toldo", "Entre árboles: el toldo del as de guía"), ("nudo", "Entre árboles: el nudo de cerca"),
         ("asta", "Lugar abierto: el asta")]
SEGUNDOS = {"toldo": 157.0, "nudo": 145.0}
# Los otros siete: el lugar de lejos y una toma de cerca donde hay sombra, de las de nudos/lugares.py.
SIETE = {"cocina": ("La cocina", "lugares-cocina-diagonales"), "tienda": ("La tienda", "lugares-tienda-entrada"),
         "lena": ("La leña", "lugares-lena-rama"), "arboles": ("Los árboles", "lugares-arboles-argollas"),
         "fogon": ("El fogón", "lugares-fogon-olla"), "almacen": ("El almacén", "lugares-almacen-perchero"),
         "arroyo": ("El arroyo", "lugares-arroyo-balde")}
HOY_Y_C = [("A", "Hoy", 0.0), ("C", "Relleno fuerte", RELLENO_33)]
MOVIDOS = 48                  # cuadros seguidos (0,8 s) del toldo del as de guía con viento, desde SEGUNDOS["toldo"]


# --------------------------------------------------------------------------
# Las tomas
# --------------------------------------------------------------------------
def _carpeta():
    from .prueba_aspecto_videos import TRABAJO
    return TRABAJO / "luz"


def _comedor(tomas: dict[str, float], carpeta) -> dict:
    """El lugar del as de guía con el cuadro del video de cada segundo de `tomas`, con su cámara."""
    from . import firme, guion, montaje
    from . import utileria as U
    from . import video as V
    from .prueba_aspecto_videos import _guardado
    slug = "as-de-guia"
    modelo, tramos, err = _guardado(slug)
    ap = firme.en_una_curva({**U.cargar_aplicacion(V.carpeta_cuadros(slug) / "practica"), "huella": "guardada"})
    partes = guion.revisado(modelo.spec)
    mo = montaje.montar(modelo, tramos, "horizontal", montaje.voces_disponibles(partes), partes, errores=err, practica=ap)
    l = U.lugar(U.LUGAR_DE[slug])
    comedor = U.preparar(l, carpeta / "comedor", dinamico=True, slug=slug)
    cs = {n: mo.cuadros[int(round(s * mo.fps))] for n, s in tomas.items()}
    cuad = U.preparar_cuadros(l, mo.practica, [(c.practica, n, "") for n, c in cs.items()], carpeta / "cuadros")
    for t in cuad["trabajos"]:
        c = cs[t["toma"]].camara
        t["camara"] = {"pos": [float(x) for x in c["pos"]], "mira": [float(x) for x in c["target"]], "fov": float(c["fov"])}
        print(f"{t['toma']}: el cuadro {t['k']} del motor, {tomas[t['toma']]:.2f} s de {mo.duracion:.1f}", flush=True)
    return {**comedor, "cuadros": cuad, "tomas": []}


def _lugar(clave: str, tomas: list[int | str], carpeta) -> dict:
    """Un lugar de nudos/lugares.py, quieto, con esas tomas (por su número o su nombre)."""
    from . import lugares
    from . import utileria as U
    l = lugares.lugar(clave)
    por = {**dict(enumerate(l.tomas)), **{t.nombre: t for t in l.tomas}}
    return {**lugares.preparar(l, carpeta / clave),
            "tomas": [{"nombre": clave if i == 0 else f"{clave}-cerca", "camara": U.camara_de(l, por[n])}
                      for i, n in enumerate(tomas)]}


def _guardar(datos: list[dict], carpeta) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "lugares.json").write_text(json.dumps(datos), encoding="utf-8")


def preparar() -> None:
    """Los dos lugares y los cuadros del as de guía, con la cámara del video, en TRABAJO/luz/lugares.json."""
    base = _carpeta()
    base.mkdir(parents=True, exist_ok=True)
    _guardar([_comedor(SEGUNDOS, base), _lugar("asta", [0], base)], base)


def preparar_siete() -> None:
    base = _carpeta() / "siete"
    for clave, (_, de_cerca) in SIETE.items():
        _guardar([_lugar(clave, [0, de_cerca], base)], base / clave)
        print("listo:", clave, flush=True)


def preparar_movimiento() -> None:
    base = _carpeta() / "movimiento"
    base.mkdir(parents=True, exist_ok=True)
    _guardar([_comedor({f"m{i:02d}": SEGUNDOS["toldo"] + i / 60 for i in range(MOVIDOS)}, base)], base)


def dibujar_siete(clave: str) -> None:
    from .prueba_aspecto_videos import TAM
    base = _carpeta() / "siete" / clave
    _blender(clave, None, [(c, {"relleno": k}) for c, _, k in HOY_Y_C], base, TAM, base=base)


def dibujar_movimiento() -> None:
    from .prueba_aspecto_videos import TAM
    base = _carpeta() / "movimiento"
    _blender("comedor", None, [(c, {"relleno": k}) for c, _, k in HOY_Y_C], base, TAM, base=base)


def dibujar(clave_lugar: str, opciones=OPCIONES) -> None:
    """Un lugar con cada relleno, en un solo Blender."""
    from .prueba_aspecto_videos import TAM
    _blender(clave_lugar, None, [(clave, {"relleno": k}) for clave, _, k in opciones], _carpeta(), TAM)


def dibujar_aspectos(clave_lugar: str, toma: str, opciones: list, salida, tam) -> None:
    """Una toma con la luz de hoy y otros valores del aspecto: [(clave, {valor: …})]. Deja `<salida>/practica-<clave>.png`."""
    _blender(clave_lugar, toma, [(clave, {"relleno": 0.0, **a}) for clave, a in opciones], salida, tam, "practica")


def _blender(clave_lugar: str, toma, opciones: list, salida, tam, nombre: str = "", base=None) -> None:
    from . import RAIZ
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    from .video import orden_blender
    base = base or _carpeta()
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


def hoja(ancho: int = 900) -> dict:
    """La hoja de los siete lugares: en cada fila, de lejos con la de hoy y con la C, y de cerca con las dos."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, _letra, terminado
    alto, m, titulo, pie = ancho * 9 // 16, 20, 84, 84
    im_ = Image.new("RGB", (m + 4 * (ancho + m), titulo + (alto + pie) * len(SIETE) + m), "white")
    d, medidas = ImageDraw.Draw(im_), {}
    for i in range(4):
        d.text((m + i * (ancho + m), 18), ("Hoy", "Con la luz C")[i % 2], fill="#16202f", font=_letra(40, True))
    for f, (clave, (rotulo, _)) in enumerate(SIETE.items()):
        for i, (toma, op) in enumerate((t, o) for t in (clave, f"{clave}-cerca") for o in ("A", "C")):
            im = terminado(_carpeta() / "siete" / clave / f"{toma}-{op}.png")
            x, y = m + i * (ancho + m), titulo + f * (alto + pie)
            im_.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
            q = medidas.setdefault(toma, {})[op] = medida(np.asarray(im))
            d.text((x, y + alto + 6), f"{rotulo}. Casi negro: {q['negro']:.0f} %     Contraste: {q['contraste']:.0f}",
                   fill="#16202f", font=_letra(28, True))
    im_.save(DESTINO / "luz-lugares.png")
    (_carpeta() / "siete" / "medidas.json").write_text(json.dumps(medidas, indent=1), encoding="utf-8")
    for toma, q in medidas.items():
        print(toma, q)
    return medidas


# El pasto con el brillo de siempre y sin brillo («pasto_brillo» de render/blender/luz_practica.py), los dos con la luz C.
PASTO = {"tienda-cerca": "La tienda, de cerca", "fogon-cerca": "El fogón, de cerca", "arroyo-cerca": "El arroyo, de cerca",
         "cocina": "La cocina, de lejos", "arboles": "Los árboles, de lejos"}


def dibujar_pasto(*claves: str) -> None:
    from .prueba_aspecto_videos import TAM
    for clave in claves or dict.fromkeys(t.split("-")[0] for t in PASTO):
        _blender(clave, None, [("P", {"relleno": RELLENO_33, "pasto_brillo": 0.0})], _carpeta() / "pasto", TAM,
                 base=_carpeta() / "siete" / clave)


def lamina_pasto(ancho: int = 960) -> dict:
    """El antes y el después de cada toma; la primera es la cuerda del perímetro en la estaca (`nudos.prueba_cinta`, «media»)."""
    from PIL import Image, ImageDraw

    from .prueba_aspecto_videos import DESTINO, _letra, terminado
    base, alto, m, titulo, pie = _carpeta(), ancho * 9 // 16, 24, 84, 62
    filas = {"anilla": "El viento en la estaca de la tienda", **PASTO}
    hoja_ = Image.new("RGB", (m + 2 * (ancho + m), titulo + (alto + pie) * len(filas) + m), "white")
    d, medidas = ImageDraw.Draw(hoja_), {}
    for i, rotulo in enumerate(("Hoy, con la luz C", "El pasto sin brillo")):
        d.text((m + i * (ancho + m), 16), rotulo, fill="#16202f", font=_letra(40, True))
    for f, (toma, rotulo) in enumerate(filas.items()):
        antes = base / "siete" / toma.split("-")[0] if toma in PASTO else base / "pasto"
        for i, ruta in enumerate((antes / f"{toma}-C.png", base / "pasto" / f"{toma}-P.png")):
            im = terminado(ruta)
            x, y = m + i * (ancho + m), titulo + f * (alto + pie)
            hoja_.paste(im.resize((ancho, alto), Image.Resampling.LANCZOS), (x, y))
            q = medidas.setdefault(toma, {})["CP"[i]] = medida(np.asarray(im))
            d.text((x, y + alto + 6), f"{rotulo}. Casi negro: {q['negro']:.0f} %", fill="#16202f", font=_letra(28, True))
    hoja_.save(DESTINO / "pasto.png")
    for toma, q in medidas.items():
        print(toma, q)
    return medidas


def parpadeo(ls: list[np.ndarray]) -> dict[str, float]:
    """De los cuadros seguidos (L*, 0-100): `media`, lo que cada uno se aparta de la media del anterior y el que sigue, que
    casi quita el movimiento parejo; `peor`, el cuadro que más; y `todo`, lo mismo del brillo del cuadro entero, que es lo
    que se vería como un parpadeo de la luz."""
    x = [float(np.abs(b - (a + c) / 2).mean()) for a, b, c in zip(ls, ls[1:], ls[2:])]
    y = [float(v.mean()) for v in ls]
    z = [abs(b - (a + c) / 2) for a, b, c in zip(y, y[1:], y[2:])]
    return {"media": round(float(np.mean(x)), 2), "peor": round(max(x), 2), "todo": round(max(z), 3)}


def movimiento() -> dict:
    """Mide el trozo en movimiento y arma su video, hoy a la izquierda y la C a la derecha, a la cuarta parte de la velocidad."""
    from .color import revelar
    from .prueba_aspecto_videos import DESTINO, _leer, lab
    from PIL import Image
    base, out, por = _carpeta() / "movimiento", {}, {}
    for op, *_ in HOY_Y_C:
        por[op] = [np.asarray(revelar(Image.fromarray(_leer(base / f"m{i:02d}-{op}.png")))) for i in range(MOVIDOS)]
        ls = [lab(x)[..., 0] for x in por[op]]
        oscuro = np.mean(ls, axis=0) < 35         # la sombra, que es lo que la C aclara
        out[op] = {**parpadeo(ls), "sombra": parpadeo([np.where(oscuro, v, 0.0) for v in ls])["media"] / float(oscuro.mean())}
        print(op, out[op], flush=True)
    for i, (a, c) in enumerate(zip(por["A"], por["C"])):
        Image.fromarray(np.hstack([a, c])).save(base / f"par-{i:02d}.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "15", "-i", str(base / "par-%02d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "16", "-movflags", "+faststart", str(DESTINO / "luz-movimiento.mp4")], check=True)
    (base / "medidas.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    {"preparar": preparar, "dibujar": dibujar, "lamina": lamina, "preparar-siete": preparar_siete, "hoja": hoja,
     "dibujar-pasto": dibujar_pasto, "lamina-pasto": lamina_pasto,
     "preparar-movimiento": preparar_movimiento, "dibujar-siete": dibujar_siete, "dibujar-movimiento": dibujar_movimiento,
     "movimiento": movimiento}[sys.argv[1]](*sys.argv[2:])
