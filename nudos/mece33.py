"""El pasto que se mece en las escenas de los 33: cuáles lo llevan, en qué tomas y qué cuadros cambian (Gabriel, 23 dic: «Sí,
que se meza», solo en las escenas que ya tienen viento y con las tomas de lejos quietas; tasks/t/prueba-pasto.md).

- **Qué escenas** (`VIENTOS`): las que tienen la fase «viento», con el mismo campo que mueve su cuerda. Su reloj empieza en
  esa fase, como el del motor: antes no sopla, y el pasto está quieto. Los tres pilotos no entran.
- **Qué tomas** (`de_lejos`): se mece el pasto que queda cerca de la cámara, entero hasta CERCA d y nada desde LEJOS. Si todo el
  que se ve queda más lejos, la toma es de lejos y sale igual que hoy. Va cuadro por cuadro: cuando la cámara se aleja, el
  movimiento se apaga de a poco.
- **Qué cuadros cambian** (`clave`): solo aquellos en que algo se mueve. Los demás de esa escena, y todas las escenas sin viento,
  siguen con su huella y con su guion de Blender (`guion`).

Va aparte de nudos/escenas33/, que entra entera en la huella del motor (`video.codigo_33`): cambiar el pasto no vuelve a atar
ninguna escena. Las cuentas del movimiento, en nudos/mece.py; el dibujo, en render/blender/mece.py.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from . import RAIZ, mece as M

GUION = RAIZ / "render" / "blender" / "viento33.py"      # el pasto y las telas
CODIGO = ("nudos/mece.py", "nudos/mece33.py", "render/blender/mece.py", "render/blender/viento33.py")
FPS = 60
FUERZA = M.FUERZAS["un-poco-mas"]     # rad: con M.PAREJO, el que Gabriel vio y aprobó
CERCA, LEJOS = 180.0, 360.0           # d de la cámara: hasta aquí se mece entero, y desde aquí, nada
QUIETO = 1e-4                         # rad: con menos, en ese cuadro no se mueve nada

ALTO = 20.0                           # d: ninguna mata llega más arriba, ni mecida
JUNTOS, TELA = 0.5, 1.5               # d: lo que separa los puntos con que se cuenta un estorbo; en una tela, con menos basta
MUESTRA = 24                          # de cuántos cuadros se toma por dónde pasan las cuerdas que mueve el viento


# --------------------------------------------------------------------------
# El viento de cada escena
# --------------------------------------------------------------------------
def _dato(e, nombre: str):
    """Un dato de la escena, que llega como Escena33 (el dibujo) o como el diccionario de su pieza (el video)."""
    return e[nombre] if isinstance(e, dict) else getattr(e, nombre)


def _del_tensor(e):
    from .escenas33.tensor import campo
    return campo()


def _de_la_anilla(e):
    from .escenas33.anilla import campo
    c = _dato(e, "cuerdas")["linea"]
    L = np.asarray(c["pos"][int(_dato(e, "fases")["viento"][0]) - int(c["desde"])], float)
    L = L[np.all(np.isfinite(L), axis=1)]
    return campo(L[len(L) // 2])


def _del_redondo(e):
    from .escenas33.redondo import campo
    return campo()


def _del_roto(e):
    from .escenas33.tensor import campo
    return campo()


def _del_toldo(e):
    from .toldo import viento
    return viento()


def _del_arbol(e):
    from .escenas33.arbol import campo          # viene en la rama de las escenas (claude/escenas-33-fila)
    return campo()


def _de_la_cornamusa(e):
    from .escenas33.cornamusa import campo
    return campo()


def _de_la_aguja(e):
    from .escenas33.aguja import campo
    return campo()


def _del_fugitivo(e):
    from .escenas33.fugitivo import campo
    return campo()


def _de_las_argollas(e):
    from .escenas33.argollas import campo
    return campo()


# El campo de cada escena con viento. Una escena nueva que lo tenga se agrega aquí: lo cuida
# `test_mece33.test_toda_escena_con_viento_mece_su_pasto`.
VIENTOS = {"viento-a-la-estaca": _del_tensor, "viento-a-la-anilla": _de_la_anilla, "viento-al-arbol": _del_arbol,
           "asta-de-dos-palos": _del_redondo, "ojal-del-toldo": _del_toldo, "cumbrera-tensa": _del_toldo,
           "viento-roto": _del_roto, "cuerda-del-toldo": _del_toldo,
           "esquina-en-la-cumbrera": _del_toldo,
           "driza-en-la-cornamusa": _de_la_cornamusa, "destorcedor-de-la-bandera": _de_la_aguja,
           "lona-de-la-lena": _del_fugitivo,
           "tendedero-de-argollas": _de_las_argollas, "anillo-del-prusik": _del_toldo}


def movimiento(escena: str, e) -> M.Mece | None:
    """El del pasto de la escena, o None si no tiene viento."""
    if escena not in VIENTOS or "viento" not in _dato(e, "fases"):
        return None
    return M.Mece(VIENTOS[escena](e), FUERZA, (0.0, 0.0), CERCA, LEJOS)


def tiempo(e, k: int) -> float:
    """Los segundos de viento que van en el cuadro k de la escena: negativos si todavía no sopla."""
    return (int(k) - int(_dato(e, "fases")["viento"][0])) / FPS


# --------------------------------------------------------------------------
# Qué tomas quedan de lejos
# --------------------------------------------------------------------------
def pasto_a(camara: dict, aspecto: float) -> float:
    """A cuántos d de la cámara (`pos`, `mira` y `fov`) queda el suelo más cercano que entra en el cuadro: infinito si no se ve."""
    pos, mira = np.asarray(camara["pos"], float), np.asarray(camara["mira"], float)
    f = (mira - pos) / np.linalg.norm(mira - pos)
    der = np.cross(f, [0.0, 0.0, 1.0])
    der /= np.linalg.norm(der)
    k = math.tan(math.radians(float(camara["fov"])) / 2)
    x, y = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(-1, 1, 33))
    R = f + (k * aspecto * x)[..., None] * der + (k * y)[..., None] * np.cross(der, f)
    baja = R[..., 2] < -1e-6
    return float((pos[2] / -R[..., 2][baja] * np.linalg.norm(R[baja], axis=1)).min()) if baja.any() else math.inf


def de_lejos(camara: dict, aspecto: float) -> bool:
    """Si una toma cuenta como de lejos: todo el pasto que se ve queda a LEJOS o más de la cámara."""
    return pasto_a(camara, aspecto) >= LEJOS


def mapa(m: M.Mece | None, e, k: int, camara: dict, aspecto: float) -> np.ndarray | None:
    """El doblez del pasto (`Mece.mapa`) en el cuadro k con esa cámara, o None si en él no se mueve nada."""
    if m is None or tiempo(e, k) <= 0.0 or de_lejos(camara, aspecto):
        return None
    D = m.desde(camara["pos"]).mapa(tiempo(e, k))
    return D if float(np.abs(D).max()) > QUIETO else None


def clave(escena: str, e, k: int, camara: dict, aspecto: float) -> str | None:
    """Lo que el pasto le agrega a la huella de un cuadro de «En la práctica», o None si no lo cambia: entonces sigue con la de
    hoy. Lleva el movimiento de ese cuadro, así que cambiar el viento de una escena solo cambia los suyos."""
    from .video import _codigo, _huella
    D = mapa(movimiento(escena, e), e, k, camara, aspecto)
    if D is None:
        return None
    return _huella("pasto", _codigo(*CODIGO), np.round(D, 4), round(tiempo(e, k), 4))


# --------------------------------------------------------------------------
# Lo que el pasto no puede atravesar
# --------------------------------------------------------------------------
def _uno_por(P, juntos: float) -> np.ndarray:
    """Un punto de P por cada `juntos` d, en su orden."""
    return P[np.sort(np.unique(np.round(P / juntos).astype(int), axis=0, return_index=True)[1])]


def _ralo(P, desde) -> np.ndarray:
    """Los puntos P que el pasto puede alcanzar: ni muy arriba ni lejos de las cámaras."""
    P = np.asarray(P, float)
    P = P[(P[:, 2] < ALTO) & (P[:, 2] > -1.0)]
    if len(P):
        P = P[M.alcanza(P[:, :2], desde, LEJOS + ALTO)]
    return P


def _recta(a, b) -> np.ndarray:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a + np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / JUNTOS) + 1))[:, None] * (b - a)


def _caras(malla) -> np.ndarray:
    """Los puntos de las caras de una tela que llegan al pasto."""
    with np.load(malla) as z:
        V, F = z["vertices"].astype(float), z["caras"]
    Q = V[F[V[F][..., 2].min(1) < ALTO]]
    if not len(Q):
        return np.zeros((0, 3))
    n = int(np.ceil(np.linalg.norm(np.diff(Q, axis=1), axis=2).max() / TELA)) + 1
    s = np.linspace(0, 1, n)
    lado = Q[:, 0, None] * (1 - s)[:, None] + Q[:, 1, None] * s[:, None]
    otro = Q[:, -1, None] * (1 - s)[:, None] + Q[:, 2, None] * s[:, None]
    return _uno_por((lado[:, :, None] * (1 - s)[:, None] + otro[:, :, None] * s[:, None]).reshape(-1, 3), TELA)


def estorbos(datos: dict, e, ks, desde) -> list:
    """Lo que el pasto no puede atravesar cerca de las cámaras `desde`: [(puntos, radio)]. Las cuerdas de la escena por donde
    pasan en los cuadros `ks`, las del lugar, sus palos, estacas, postes y troncos, y la tienda."""
    ks = sorted(set(int(k) for k in ks))
    ks = [ks[i] for i in np.unique(np.linspace(0, len(ks) - 1, min(MUESTRA, len(ks))).astype(int))]
    cuerdas = [np.asarray(P, float) for k in ks for _, P, _ in e.piezas(k) if len(P) > 1]
    sueltos = [(P[np.all(np.isfinite(P), axis=1)], 0.55) for P in cuerdas]
    # De las cuerdas quietas del lugar, la malla: el radio ya va en ella.
    for c in datos["cuerdas"]:
        with np.load(c["malla"]) as z:
            sueltos.append((z["vertices"].astype(float), 0.05))
    for o in datos["objetos"]:
        if "a" in o and "b" in o and "r" in o:
            sueltos.append((_recta(o["a"], o["b"]), float(np.max(o["r"]))))        # los troncos y las ramas traen dos
        elif o["tipo"] in ("arbol", "poste"):
            sueltos.append((_recta([*o["en"], 0.0], [*o["en"], ALTO]), float(o["r"]) * (1.35 if o["tipo"] == "arbol" else 1.0)))
        elif o["tipo"] in ("tienda", "lona-pila") and "malla" in o:
            sueltos.append((_caras(o["malla"]), 0.05))
    por_radio: dict = {}
    for P, r in sueltos:
        P = _ralo(P, desde)
        if len(P):
            por_radio.setdefault(r, []).append(P)
    return [(_uno_por(np.vstack(Ps), JUNTOS), r) for r, Ps in por_radio.items()]


# --------------------------------------------------------------------------
# El lote
# --------------------------------------------------------------------------
def poner(datos: dict, e, escena: str, carpeta: Path, aspecto: float, aviso=print) -> bool:
    """Le agrega al lote de un lugar (`escenas33.dibujo.lote`) el pasto que se mece en sus cuadros: a cada uno, cuál de los
    mapas de `carpeta`/mece.npz lleva (el 0 es el pasto quieto). Si en ninguno se mueve nada, no toca el lote y da False."""
    m = movimiento(escena, e)
    if m is None:
        return False
    trabajos = datos["cuadros"]["trabajos"]
    mapas, focos, ts, cuales = [np.zeros((M.LADO, M.LADO, 2), np.float32)], [[0.0, 0.0, 0.0]], [0.0], []
    for j in trabajos:
        D = mapa(m, e, j["k"], j["camara"], aspecto)
        cuales.append(0 if D is None else len(mapas))
        if D is not None:
            mapas.append(D)
            focos.append([float(x) for x in j["camara"]["pos"]])
            ts.append(tiempo(e, j["k"]))
    if len(mapas) == 1:
        return False
    ruta = Path(carpeta) / "mece.npz"
    np.savez(ruta, mapas=np.stack(mapas), focos=np.array(focos), t=np.array(ts))
    no_toca = estorbos(datos, e, [j["k"] for j, i in zip(trabajos, cuales) if i], focos[1:])
    datos["mece"] = {"fuerza": FUERZA, "parejo": list(M.PAREJO), "lejos": LEJOS, "mapas": str(ruta),
                     "estorbos": [[P.round(2).tolist(), r] for P, r in no_toca]}
    for j, i in zip(trabajos, cuales):
        j["mece"] = i
    aviso(f"  el pasto se mece en {len(mapas) - 1} de {len(trabajos)} cuadros, y no toca {sum(len(P) for P, _ in no_toca)} puntos")
    return True


def guion(lote: Path) -> Path | None:
    """El guion de Blender de un lote en que el viento mece el pasto o mueve una tela, o None si no: entonces, el de siempre."""
    d = json.loads(Path(lote).read_text(encoding="utf-8"))
    mueve = any(L.get("mece") or any(t.get("telas_motor") for t in L["cuadros"]["trabajos"]) for L in d["lugares"])
    return GUION if mueve else None
