"""Lo que se apoya: el sonido de una olla o de una taza cuando llega a la madera, en «En la práctica»
(más presencia; Gabriel, 29 nov: un sonido para lo que se apoya, que elige por oído).

Cuatro maneras de hacerlo (`MANERAS`), todas sintetizadas en el procesador, con una semilla fija y sin
grabaciones, por síntesis modal: un golpe corto de ruido excita unos resonadores (`audio._resonador`),
cada uno con su nota y lo que tarda en apagarse. Más grande es más grave, más largo y más fuerte.

- `madera`: solo la madera que recibe el golpe, como el «tac» de la cuerda, más grande.
- `peltre`: la madera y, 12 dB más abajo, el peltre de la olla, apagado enseguida para que no timbre.
- `dos-toques`: el de peltre y, de 60 a 90 ms después, un toque más suave: un borde y después el otro.
- `golpe`: el golpe del cierre, que ya está aprobado (`audio.golpe`), más corto y más bajo.

`prueba_apoyo()` arma la página para elegir (`python -m nudos prueba-apoyo`), en revision/apoyo/: cada
manera sola, con su botón por tamaño, y con la escena (las ollas que bajan a la mesa, las tazas y la
olla que bajan a la repisa), con la música del nudo y con la voz encima. Van sin nombre y en otro orden
(`clave.json`), para elegir a ciegas. La escena es un dibujo de líneas con la cámara del plano: sin
motor, sin Blender y sin la tarjeta. La voz es una frase que ya estaba en el caché.

Todavía no entra al video: cuando Gabriel elija, el montaje la pone en el cuadro en que cada cosa llega
a su lugar.
"""
from __future__ import annotations

import base64
import json
import math
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import RAIZ
from . import audio as A
from . import foley as FO

SR = A.SR
SEMILLA = 431
REVISION = RAIZ / "revision"


# --------------------------------------------------------------------------
# El sonido
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Tamano:
    """Una cosa que se apoya: su nivel (el pico, en dBFS, en la mezcla antes del máster), cuánto más aguda
    suena que la olla mediana y cuánto más dura."""
    nombre: str
    nivel: float
    tono: float
    dura: float


TAMANOS = {"grande": Tamano("Olla de 40 cm", -14.0, 0.72, 1.35), "mediana": Tamano("Olla de 20 cm", -16.0, 1.0, 1.0),
           "taza": Tamano("Taza", -18.5, 1.75, 0.6)}

# Los modos de la madera (un palo libre que recibe el golpe) y del peltre: (nota en Hz, lo que tarda en
# bajar 60 dB en s, amplitud).
MADERA = ((176.0, 0.110, 1.0), (412.0, 0.070, 0.65), (705.0, 0.050, 0.42), (1150.0, 0.034, 0.22), (1820.0, 0.022, 0.10))
PELTRE = ((620.0, 0.085, 1.0), (1480.0, 0.065, 0.7), (2350.0, 0.050, 0.45), (3300.0, 0.030, 0.2))
PELTRE_DB = -12.0        # el peltre, bajo la madera
SEGUNDO_DB = -10.0       # el segundo toque, bajo el primero
SEGUNDO = (0.060, 0.090)   # s entre un toque y el otro
CONTACTO = 0.003         # s que dura el golpe que los excita
DURA = 0.5               # s de cada sonido


def _modos(rng, modos, tono: float, dura: float, n: int) -> np.ndarray:
    """Unos resonadores excitados por un golpe corto de ruido, cada uno con su pico en su amplitud."""
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, t60, amp in modos:
        f *= tono * (1 + 0.015 * rng.standard_normal())
        exc = rng.standard_normal(n) * np.exp(-t / CONTACTO) * np.minimum(1.0, t / 0.0004)
        q = max(math.pi * f * t60 * dura / 6.91, 0.6)
        x = A._resonador(exc, f, q)
        out += amp * x / max(np.abs(x).max(), 1e-12)
    return out


def _peso(tono: float, dura: float, n: int) -> np.ndarray:
    """El peso que llega: un seno grave que baja de nota y se apaga. Es lo que más dice cuánto pesa."""
    t = np.arange(n) / SR
    f = (62.0 + 40.0 * np.exp(-t / 0.03)) * tono ** 0.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.045 * dura)) * np.minimum(1.0, t / 0.002)


def _en_uno(x) -> np.ndarray:
    """Con el pico en 1 y la cola a cero."""
    x = np.asarray(x, float).copy()
    m = int(0.03 * SR)
    x[-m:] *= np.linspace(1, 0, m)
    return x / max(np.abs(x).max(), 1e-12)


def _madera(rng, s: Tamano, n: int) -> np.ndarray:
    t = np.arange(n) / SR
    x = _modos(rng, MADERA, s.tono, s.dura, n) + 0.8 * _peso(s.tono, s.dura, n)
    return x + 0.12 * A._filtro(rng.standard_normal(n), "high", 2500) * np.exp(-t / 0.0012)


def madera(rng, s: Tamano) -> np.ndarray:
    return _en_uno(_madera(rng, s, int(DURA * SR)))


def _con_peltre(rng, s: Tamano, n: int) -> np.ndarray:
    m = _madera(rng, s, n)
    p = _modos(rng, PELTRE, s.tono, s.dura, n)
    return m / np.abs(m).max() + A.db(PELTRE_DB) * p / np.abs(p).max()


def peltre(rng, s: Tamano) -> np.ndarray:
    return _en_uno(_con_peltre(rng, s, int(DURA * SR)))


def dos_toques(rng, s: Tamano) -> np.ndarray:
    n = int(DURA * SR)
    x = _con_peltre(rng, s, n)
    i = int(rng.uniform(*SEGUNDO) * SR)
    otro = _con_peltre(rng, Tamano(s.nombre, s.nivel, s.tono * 1.06, s.dura * 0.8), n - i)
    x[i:] += A.db(SEGUNDO_DB) * otro / np.abs(otro).max() * np.abs(x).max()
    return _en_uno(x)


def golpe(rng, s: Tamano) -> np.ndarray:
    """El golpe del cierre, más corto, con la nota según el tamaño."""
    g = A.golpe(rng)
    t = np.arange(len(g)) / SR * s.tono
    x = np.interp(t, np.arange(len(g)) / SR, g, right=0.0) * np.exp(-np.arange(len(g)) / SR / (0.09 * s.dura))
    return _en_uno(np.pad(x, (0, max(0, int(DURA * SR) - len(x))))[:int(DURA * SR)])


MANERAS = {"madera": madera, "peltre": peltre, "dos-toques": dos_toques, "golpe": golpe}
GOLPE_DB = -3.0          # el golpe aprobado tiene mucho más grave: va más bajo que los otros
SALA = 0.08              # lo que va a la sala: al aire libre, casi nada


def apoyar(manera: str, tamano: str, t: float = 0.0, x: float = 0.0, semilla: int = SEMILLA) -> FO.Sonido:
    """El sonido de una cosa que se apoya en el instante `t`, en el lugar `x` del cuadro, ya a su nivel."""
    s = TAMANOS[tamano]
    rng = np.random.default_rng([semilla, list(TAMANOS).index(tamano)])
    nivel = s.nivel + (GOLPE_DB if manera == "golpe" else 0.0)
    return FO.Sonido(t, MANERAS[manera](rng, s) * A.db(nivel), x, SALA, "foley", f"apoyo-{tamano}")


# --------------------------------------------------------------------------
# Las escenas de la página
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Cae:
    """Una cosa de la escena: su nombre, su tamaño, dónde se apoya, su radio y su alto, y por dónde llega."""
    nombre: str
    tamano: str
    en: tuple
    r: float
    alto: float
    por: tuple = ((0.0, 0.0, 150.0),)   # los puntos del camino, desde donde se apoya


BAJAR, ENTRE, EMPIEZA, FIN = 1.5, 0.4, 0.5, 1.6    # s: cada cosa baja en BAJAR, con ENTRE entre ellas (T21e)
TOCA = 0.3               # d: suena cuando le falta esto por bajar
FPS, TAM = 20, (640, 360)


def _suave(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return u ** 3 * (u * (6 * u - 15) + 10)


def donde(c: Cae, u: float) -> np.ndarray:
    """Dónde está la cosa a la parte u de su camino, que termina en su lugar."""
    P = np.array([*c.por, (0.0, 0.0, 0.0)], float) + np.asarray(c.en, float)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = _suave(u) * l[-1]
    return np.array([np.interp(s, l, P[:, k]) for k in range(3)])


def llega(c: Cae, k: int) -> float:
    """Cuándo suena la cosa k de la escena: cuando le falta TOCA por bajar."""
    us = np.linspace(0.5, 1.0, 400)
    u = next(x for x in us if donde(c, x)[2] - c.en[2] <= TOCA)
    return EMPIEZA + k * (BAJAR + ENTRE) + u * BAJAR


def escena_mesa(l) -> list[Cae]:
    """Las ollas y la taza de la mesa y, al final, la olla de 40 cm (su lugar lo pone T22c: el de aquí es
    solo para la página)."""
    out = []
    for n, t in (("olla-1", "mediana"), ("olla-2", "mediana"), ("taza-1", "taza")):
        o = l.objeto(n)
        out.append(Cae(n, t, tuple(o.datos["en"]), o.datos["r"], o.datos.get("alto", 7.0)))
    z = out[0].en[2]
    return out + [Cae("olla-grande", "grande", (-2.0, -34.0, z), 25.0, 26.0)]


def escena_repisa(l) -> list[Cae]:
    """Las tazas y la olla de la repisa: bajan por delante del palo y entran (T21e)."""
    out = []
    for n, t in (("taza-2", "taza"), ("taza-3", "taza"), ("olla-3", "mediana")):
        o = l.objeto(n)
        out.append(Cae(n, t, tuple(o.datos["en"]), o.datos["r"], o.datos.get("alto", 7.0),
                       ((0.0, -20.0, 110.0), (0.0, -20.0, 14.0), (0.0, 0.0, 6.0))))
    return out


ESCENAS = {"mesa": ("amarre-cuadrado", "carga", escena_mesa, "Con amarres cuadrados se arma la mesa del campamento, "
                    "uno en cada cruce."),
           "repisa": ("eslinga-de-andamio", "repisa-media", escena_repisa, "En la cocina del campamento, dos eslingas "
                      "de andamio cuelgan una tabla de un palo, y queda una repisa para las ollas, lejos del suelo.")}


def dura_escena(cosas: list[Cae]) -> float:
    return EMPIEZA + len(cosas) * (BAJAR + ENTRE) - ENTRE + FIN


def sonidos(cosas: list[Cae], manera: str, cam: dict) -> list[FO.Sonido]:
    """Cada cosa, cuando llega y donde se ve."""
    from .montaje import _proyectar
    out = []
    for k, c in enumerate(cosas):
        x, _ = _proyectar(cam, c.en, (2, 2))
        out.append(apoyar(manera, c.tamano, llega(c, k), float(np.clip(x - 1.0, -1, 1)), SEMILLA + k))
    return out


# --------------------------------------------------------------------------
# El dibujo de la escena (líneas, con Pillow)
# --------------------------------------------------------------------------
def _proy(cam: dict, P, tam) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    P = np.atleast_2d(np.asarray(P, float))
    pos, t = np.asarray(cam["pos"], float), np.asarray(cam["target"], float)
    f = (t - pos) / np.linalg.norm(t - pos)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    d = P - pos
    z = np.maximum(d @ f, 0.5)
    k = 1 / math.tan(math.radians(cam["fov"]) / 2)
    return ((d @ r * k / z / cam["aspecto"] + 1) / 2 * tam[0], (1 - d @ np.cross(r, f) * k / z) / 2 * tam[1], z)


def _piezas(l, cam: dict, tam, cuerdas) -> list:
    """Los palos, los postes, la tabla y las cuerdas, en segmentos gruesos con su profundidad."""
    k = tam[1] / 2 / math.tan(math.radians(cam["fov"]) / 2)
    out = []

    def agregar(P, r, color):
        x, y, z = _proy(cam, P, tam)
        for i in range(len(P) - 1):
            out.append(((z[i] + z[i + 1]) / 2, (x[i], y[i], x[i + 1], y[i + 1]), max(1, int(2 * r * k / z[i])), color))

    T = np.linspace(0, 1, 30)[:, None]
    for o in l.objetos:
        d = o.datos
        if o.tipo == "palo":
            agregar(np.asarray(d["a"], float) + T * (np.asarray(d["b"], float) - np.asarray(d["a"], float)), d["r"],
                    (176, 164, 148))
        elif o.tipo == "poste":
            e = d["en"]
            agregar(np.array([e[0], e[1], 0.0]) + T * [0, 0, d["alto"]], d["r"], (150, 132, 112))
        elif o.tipo == "tabla":
            c, a = np.asarray(d["centro"], float), d["ancho"] / 2
            for y in np.linspace(-a, a, 7):
                agregar(c + np.column_stack([(2 * T[:, 0] - 1) * d["largo"] / 2, np.full(len(T), y), np.zeros(len(T))]),
                        d["grueso"] / 2, (196, 168, 128))
    for P in cuerdas:
        agregar(np.asarray(P, float), 0.5, (25, 80, 170))
    return out


def _cuerdas_mesa(l) -> list:
    """Los ocho amarres, con la cuerda apretada que guardó el motor; sin ella, la mesa va sin amarres."""
    from .video import carpeta_cuadros
    d = carpeta_cuadros("amarre-cuadrado") / "practica"
    if not (d / "cuadros.npz").exists():
        return []
    info = json.loads((d / "cuadros.json").read_text(encoding="utf-8"))["aplicacion"]
    with np.load(d / "cuadros.npz") as z:
        X = z[f"aplicacion-{info['cuadros'] - 1:05d}"].astype(float)
        M = [z[f"aplicacion-junta-{k}-matriz"][-1] for k in range(len(info["juntas"]))]
    h = float(np.median(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    X = X[:max(2, int(info["visible"][-1] / h)):4] if info.get("visible") else X[::4]
    return [X @ m[:3, :3].T + m[:3, 3] for m in M]


def _cuerdas_repisa(l) -> list:
    """Las dos eslingas, en líneas: la tabla, el as de guía que une los extremos, la cuerda y el palo."""
    c = np.asarray(l.objeto("tabla-repisa").datos["centro"], float)
    zp = float(l.objeto("palo-repisa").datos["a"][2])
    out = []
    for x in (-54.0, 54.0):
        y, z = c[1], c[2]
        th = np.linspace(0, 2 * np.pi, 20)
        out += [[(x, y - 6.6, z - 2), (x, y - 6.6, z + 2), (x, y, z + 16)], [(x, y + 6.6, z - 2), (x, y + 6.6, z + 2), (x, y, z + 16)],
                [(x, y - 6.6, z - 2), (x, y + 6.6, z - 2)], [(x, y, z + 16), (x, y, zp - 3)],
                np.column_stack([np.full(20, x), y + 3.1 * np.cos(th), zp + 3.1 * np.sin(th)])]
    return out


def _dibujar(l, cam: dict, cosas: list[Cae], cuerdas, salida: Path) -> None:
    """La escena en un video corto y mudo: el fondo quieto y las cosas que bajan, en su orden."""
    from PIL import Image, ImageDraw
    esc = 2
    tam = (TAM[0] * esc, TAM[1] * esc)
    piezas = sorted(_piezas(l, cam, tam, cuerdas), key=lambda p: -p[0])
    cerca = min(float(_proy(cam, [c.en], tam)[2][0]) - c.r for c in cosas)

    def linea(dr, caja, w, color):
        dr.line(caja, fill=tuple(int(v * 0.5) for v in color), width=w)
        dr.line(caja, fill=color, width=max(1, w - 4 if w > 6 else w - 1))

    fondo = Image.new("RGB", tam, (238, 240, 238))
    frente = Image.new("RGBA", tam, (0, 0, 0, 0))
    for z, caja, w, color in piezas:
        linea(ImageDraw.Draw(fondo if z > cerca else frente), caja, w, color)
    orden = [(a, i) for i, a in enumerate(cosas)]
    n = int(round(dura_escena(cosas) * FPS))
    with tempfile.TemporaryDirectory(prefix="nudos-apoyo-") as tmp:
        for f in range(n):
            t = f / FPS
            im = fondo.copy()
            dr = ImageDraw.Draw(im)
            vistas = []
            for c, k in orden:
                u = (t - EMPIEZA - k * (BAJAR + ENTRE)) / BAJAR
                if u > 0:
                    p = donde(c, u)
                    vistas.append((float(_proy(cam, [p], tam)[2][0]), c, p))
            for _, c, p in sorted(vistas, key=lambda v: -v[0]):
                th = np.linspace(0, 2 * np.pi, 40)
                anillo = lambda z: np.column_stack([p[0] + c.r * np.cos(th), p[1] + c.r * np.sin(th), np.full(40, p[2] + z)])   # noqa: E731
                xs, ys, _ = _proy(cam, np.vstack([anillo(0.0), anillo(c.alto)]), tam)
                from scipy.spatial import ConvexHull
                Q = np.column_stack([xs, ys])
                dr.polygon([tuple(q) for q in Q[ConvexHull(Q).vertices]], fill=(150, 62, 48), outline=(84, 30, 22))
                dr.polygon([tuple(q) for q in Q[40:]], fill=(104, 40, 30), outline=(84, 30, 22))
            im.paste(frente, (0, 0), frente)
            im.resize(TAM, Image.Resampling.LANCZOS).save(Path(tmp) / f"{f:04d}.png")
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i",
                        str(Path(tmp) / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26",
                        "-movflags", "+faststart", str(salida)], check=True, timeout=300)


# --------------------------------------------------------------------------
# La página
# --------------------------------------------------------------------------
def _voz_en_cache(texto: str):
    """Una locución que ya está en el caché, o None: la página no genera voz."""
    from . import voz as V
    try:
        return V.en_cache([texto], V.VOZ)[0]
    except Exception:            # sin la muestra de la voz (un clon sin entradas)
        return None


def mezcla_escena(slug: str, dura: float, sons, dicho=None, instrumentos=None, aviso=print) -> np.ndarray:
    """La escena como va en la mezcla del video: la canción del nudo en «En la práctica», lo que se apoya y,
    con `dicho`, la voz encima. Va a la misma ganancia con voz o sin ella (la que deja la voz en −14 LUFS):
    si se nivelara cada una, sin voz todo sonaría más fuerte que en el video."""
    from . import mezcla as MZ
    from . import musica as M
    from . import sonoridad as so
    p = MZ.pista(dura, capitulos=[M.Capitulo("aplicacion", 0.0, dura)], slug=slug, sonidos=sons, instrumentos=instrumentos,
                 dichos=[MZ.Dicho(0.4, dicho)] if dicho is not None else (), aviso=aviso)
    x = sum(np.asarray(b, float) for b in p.buses.values()) * A.db(MZ.OBJETIVO - MZ.NIVEL_VOZ)
    n = int(0.25 * SR)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return so.limitar_pico(x, SR, MZ.TECHO)


def orden_a_ciegas(semilla: int = 20261129) -> list[str]:
    """Las maneras en el orden de la página, que no es el de aquí."""
    return [str(m) for m in np.random.default_rng(semilla).permutation(list(MANERAS))]


def _url(ruta: Path, tipo: str) -> str:
    return f"data:{tipo};base64,{base64.b64encode(ruta.read_bytes()).decode('ascii')}"


PAGINA = """<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lo que se apoya</title>
<style>
:root {{ color-scheme: light dark; --tinta: #16202f; --suave: #586273; --fondo: #eceff1; --hoja: #f9fafb; --linea: #ccd4db;
        --azul: #1c4f9c; }}
@media (prefers-color-scheme: dark) {{ :root {{ --tinta: #e8edf3; --suave: #a3afbe; --fondo: #10161f; --hoja: #18212d;
        --linea: #2c3948; --azul: #7fb0ff; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--fondo); color: var(--tinta); font: 17px/1.5 Georgia, serif; }}
main {{ max-width: 860px; margin: 0 auto; padding: 24px 16px 80px; }}
h1 {{ font: 800 34px/1.1 system-ui, sans-serif; margin: 0 0 6px; }}
h2 {{ font: 800 24px/1.1 system-ui, sans-serif; margin: 0 0 10px; color: var(--azul); }}
p {{ margin: 0 0 12px; max-width: 68ch; }} .suave {{ color: var(--suave); font-size: 15px; }}
section {{ background: var(--hoja); border: 1px solid var(--linea); border-radius: 14px; padding: 16px; margin: 18px 0; }}
.botones {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 14px; }}
button {{ font: 600 16px/1 system-ui, sans-serif; padding: 12px 16px; border-radius: 10px; border: 1px solid var(--azul);
         background: transparent; color: var(--azul); cursor: pointer; }}
button.sonando {{ background: var(--azul); color: var(--hoja); }}
.escenas {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.escenas h3 {{ font: 600 16px/1.2 system-ui, sans-serif; margin: 0 0 6px; }}
video {{ width: 100%; border-radius: 10px; display: block; background: #222; }}
audio {{ display: none; }}
@media (max-width: 640px) {{ .escenas {{ grid-template-columns: 1fr; }} }}
</style></head><body><main>
<h1>Lo que se apoya</h1>
<p>Cuatro sonidos para cuando una olla o una taza llega a la madera, en «En la práctica». En cada uno, los botones lo
ponen solo, y los videos lo ponen en su escena: las ollas en la mesa del amarre cuadrado, y las tazas y la olla en la
repisa de la eslinga. La escena es un dibujo de líneas: mira solo que suene cuando llega.</p>
<p class="suave">Elige por oído: dime el número, o «ninguno». Van sin nombre. Óyelos con el mismo volumen con el que ves
un video, y mejor con audífonos: el más grave casi no se oye en el parlante del celular.{nota}</p>
{bloques}
</main><script>
let actual = null;
function parar() {{ document.querySelectorAll('audio').forEach(a => {{ a.pause(); a.currentTime = 0; }});
  document.querySelectorAll('button').forEach(b => b.classList.remove('sonando')); }}
document.querySelectorAll('button').forEach(b => {{ const a = b.nextElementSibling;
  b.addEventListener('click', () => {{ document.querySelectorAll('video').forEach(v => v.pause()); parar();
    b.classList.add('sonando'); a.play(); }});
  a.addEventListener('ended', () => b.classList.remove('sonando')); }});
document.querySelectorAll('video').forEach(v => v.addEventListener('play', () => {{ parar();
  document.querySelectorAll('video').forEach(o => {{ if (o !== v) o.pause(); }}); }}));
</script></body></html>
"""


def prueba_apoyo(destino: Path | None = None, instrumentos=None, voz: bool = True, aviso=print) -> Path:
    """Arma revision/apoyo/index.html, con todo adentro (un solo archivo), y clave.json, que dice cuál es
    cada número. Necesita ffmpeg y los bancos de la música; nada usa la tarjeta."""
    from . import planos as PL
    from . import utileria as U
    from .prueba_sonido import _m4a
    destino = destino or REVISION / "apoyo"
    destino.mkdir(parents=True, exist_ok=True)
    cams, cosas, mudos, locs, notas = {}, {}, {}, {}, []
    for clave, (slug, toma, arma, texto) in ESCENAS.items():
        l = U.lugar("cocina")
        cams[clave] = PL.tomas(l, None, 16 / 9)[toma]
        cosas[clave] = arma(l)
        mudos[clave] = destino / f"{clave}.mp4"
        _dibujar(l, cams[clave], cosas[clave], (_cuerdas_mesa if clave == "mesa" else _cuerdas_repisa)(l), mudos[clave])
        locs[clave] = _voz_en_cache(texto) if voz else None
        aviso(f"  la escena de la {clave}: {dura_escena(cosas[clave]):.1f} s, "
              f"{'con una frase del caché' if locs[clave] is not None else 'sin voz'}")
    bloques = []
    orden = orden_a_ciegas()
    for i, manera in enumerate(orden, 1):
        aviso(f"  sonido {i}")
        botones, escenas = [], []
        for tam, s in TAMANOS.items():
            son = apoyar(manera, tam)
            ruta = destino / f"{i}-{tam}.m4a"
            # Solo, 6 dB más fuerte que en la mezcla: ahí se oye con la música y la voz.
            _m4a(ruta, np.concatenate([np.zeros(int(0.05 * SR)), son.audio * A.db(6.0), np.zeros(int(0.3 * SR))]), SR, 160)
            botones.append(f'<button>{s.nombre}</button><audio preload="auto" src="{_url(ruta, "audio/mp4")}"></audio>')
        for clave, (slug, *_) in ESCENAS.items():
            sons = sonidos(cosas[clave], manera, cams[clave])
            for con_voz in ((False, True) if locs[clave] is not None else (False,)):
                x = mezcla_escena(slug, dura_escena(cosas[clave]), sons, locs[clave] if con_voz else None, instrumentos, aviso)
                m4a = destino / f"{i}-{clave}{'-voz' if con_voz else ''}.m4a"
                _m4a(m4a, x, SR, 160)
                mp4 = m4a.with_suffix(".mp4")
                subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", str(mudos[clave]), "-i", str(m4a), "-c",
                                "copy", "-shortest", "-movflags", "+faststart", str(mp4)], check=True, timeout=120)
                titulo = {"mesa": "La mesa", "repisa": "La repisa"}[clave] + (", con la voz encima" if con_voz else ", con la música")
                escenas.append(f'<div><h3>{titulo}</h3><video controls preload="metadata" src="{_url(mp4, "video/mp4")}"></video></div>')
        bloques.append(f'<section><h2>Sonido {i}</h2><div class="botones">{"".join(botones)}</div>'
                       f'<div class="escenas">{"".join(escenas)}</div></section>')
    if any(v is not None for v in locs.values()):
        notas.append(" La voz de los videos es una frase que ya estaba dicha: la nueva todavía no se genera.")
    (destino / "index.html").write_text(PAGINA.format(bloques="\n".join(bloques), nota="".join(notas)), encoding="utf-8")
    (destino / "clave.json").write_text(json.dumps({str(i): m for i, m in enumerate(orden, 1)}, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    for p in destino.glob("*.m4a"):
        p.unlink()
    for p in destino.glob("*.mp4"):
        p.unlink()
    return destino / "index.html"
