"""El dibujo de «En la práctica» de los 33 en su video: la escena de nudos/escenas33 en su lugar de nudos/lugares.py.

Lo usa `armado._dibujar_practica` con los nudos que no están en `utileria.LUGAR_DE`, que son los pilotos. Hace lo mismo que
`utileria.preparar` y `utileria.preparar_cuadros` con ellos, con las piezas de la previa (escenas33/dibujo.py): el lugar se
arma quieto una vez (`preparar`) y cada cuadro lleva sus cuerdas, lo que se mueve y la tela que mueve la cuerda (`tanda`). La
cámara y dónde se escribe los pone el video.

Va aparte de nudos/escenas33, que entra en la huella del motor (`video.codigo_33`): cambiar el dibujo no vuelve a atar nada.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

from . import RAIZ

# Con la luz de relleno, la cinta, el enfoque sin temblor y, si hay viento, el pasto y las telas que se mueven.
GUION = RAIZ / "render" / "blender" / "viento33.py"
# Lo que dibuja estos cuadros, además de `armado.CODIGO_PRACTICA_33`.
CODIGO = ("nudos/practica33.py", "nudos/escenas33/dibujo.py", "nudos/escenas33/pieza.py", "nudos/lugares.py",
          "render/blender/lugares.py", "render/blender/viento33.py", "render/blender/mece.py", "render/blender/telas33.py")


def escena_de(ap: dict):
    """La escena (`Escena33`), de vuelta de su pieza guardada (`video.practica`)."""
    from .escenas33.pieza import Escena33
    e = Escena33(ap["X"], ap["fases"], ap["fallas"], ap["medidas"], ap.get("cuerdas") or {}, ap.get("movimientos") or {},
                 ap.get("datos") or {}, ap.get("visible"), ap.get("h"))
    e.deformables = ap.get("deformables") or {}         # la lona del comedor que se mueve, si la trae
    return e


def _falta_tela(slug: str, escena: str) -> str:
    from .telas33.pieza import TELAS
    return (f"{slug}: falta la tela que mueve el viento ({TELAS[escena][0]}, en {escena}), o es de una escena de antes. Sin ella "
            f"saldría quieta: no se dibuja. La mueve el motor al armar «En la práctica» (`video.practica`)")


def con_tela(ap: dict, slug: str, carpeta: Path, mover: bool = True, aviso=print) -> dict:
    """«En la práctica» con la tela que mueve su viento (nudos/telas33: la bandera, la tienda, la toalla o la lona), si su
    escena lleva una: en «tela», dónde está guardada, su huella y desde qué cuadro se mueve. Si falta, la mueve el motor (de 3 a
    12 min) o, sin `mover`, se niega (`TelaMala`): sin ella, la tela saldría quieta en el video (24 dic)."""
    from .telas33 import pieza as T
    if ap["escena"] not in T.TELAS:
        return ap
    p = T.pieza(ap["escena"], escena_de(ap), Path(carpeta), solo_guardada=not mover, aviso=aviso)
    if p is None:
        raise T.TelaMala(_falta_tela(slug, ap["escena"]))
    return {**ap, "tela": {"carpeta": str(carpeta), "huella": p["huella"], "desde": p["desde"]}}


def clave_tela(ap: dict, c) -> str | None:
    """Lo que la tela que mueve el viento le agrega a la huella del cuadro c del video, o None si en él está quieta."""
    t = ap.get("tela")
    return t["huella"] if t is not None and c.practica >= t["desde"] else None


def _tela_de(ap: dict, slug: str, ks: list[int], carpeta: Path) -> dict[int, dict]:
    """De cada cuadro de `ks` en que la tela se mueve, el archivo de sus vértices (render/blender/telas33.py) y lo que va con
    ella. Una escena que lleva tela y viene sin ella (`con_tela`) no se dibuja."""
    from .telas33 import pieza as T
    if ap["escena"] not in T.TELAS:
        return {}
    if "tela" not in ap:
        raise T.TelaMala(_falta_tela(slug, ap["escena"]))
    p, nombre, out = T.leer(ap["tela"]["carpeta"]), T.TELAS[ap["escena"]][0], {}
    if p is None or p["huella"] != ap["tela"]["huella"]:
        raise T.TelaMala(f"{slug}: la tela guardada en {ap['tela']['carpeta']} cambió después de montar el video")
    carpeta.mkdir(parents=True, exist_ok=True)
    for k in ks:
        i = k - p["desde"]
        if i >= 0:
            ruta = carpeta / f"{nombre}-{k:05d}.npy"
            np.save(ruta, p["X"][i])
            out[k] = {"telas_motor": {nombre: str(ruta)},
                      "movimientos": {n: np.asarray(M[i], float).tolist() for n, M in p["movimientos"].items()}}
    return out


def _mira(camara: dict) -> dict:
    """La cámara del video como la lee el lote de Blender."""
    return {"pos": [float(x) for x in camara["pos"]], "mira": [float(x) for x in camara["target"]], "fov": float(camara["fov"])}


def clave_pasto(ap: dict, c, aspecto: float) -> str | None:
    """Lo que el pasto que se mece le agrega a la huella del cuadro c del video (`mece33.clave`), o None."""
    from . import mece33
    return mece33.clave(ap["escena"], ap, c.practica, _mira(c.camara), aspecto) if ap["escena"] in mece33.VIENTOS else None


def preparar(ap: dict, escena: str, slug: str, vistos: list, carpeta: Path, aspecto: float,
             aviso=print) -> tuple[dict, dict, list[dict]]:
    """Lo que no cambia entre cuadros: el lugar sin la copia del nudo, como lo lee render/blender/lugares.py. Y lo que ya está
    preparado de `vistos`, los cuadros del video que se dibujan (cuadro de la escena y cámara): por cuadro de la escena, la
    tela que mueve la cuerda, que se suaviza con los de al lado, y la que mueve el viento (`con_tela`); y por cuadro del video, el
    pasto que se mece. Si la escena trae la lona del comedor, el lugar va sin lo que se mueve con ella, que queda en «toldo» para
    ponerlo en cada cuadro."""
    from . import mece33
    from . import lugares as L
    from .escenas33 import dibujo as D
    l = D.lugar_sin_su_nudo(escena, slug)
    datos = L.preparar(l, Path(carpeta) / "mallas", aviso)
    ks, e = sorted({k for k, _ in vistos}), escena_de(ap)
    trabajos = [{"k": k, "camara": _mira(c)} for k, c in vistos]
    datos["cuadros"] = {"toldo": None, "trabajos": trabajos}
    toldo = D.sin_el_toldo_quieto(datos, e, Path(carpeta) / "mallas")
    mece33.poner(datos, e, escena, Path(carpeta), aspecto, aviso)
    del datos["cuadros"]["trabajos"]
    telas = D.telas_de(e, escena, ks, Path(carpeta) / "mallas")
    for o in datos["objetos"]:
        if o["nombre"] in telas[0]:
            o["cuello"] = telas[0][o["nombre"]]
    motor = _tela_de(ap, slug, ks, Path(carpeta) / "telas")
    fijo = {k: {**({"telas": t} if t else {}), **motor.get(k, {})} for k, t in zip(ks, telas) if t or k in motor}
    return datos, fijo if toldo is None else {**fijo, "toldo": toldo}, [{"mece": t["mece"]} if "mece" in t else {} for t in trabajos]


def _pesos(pasos: list, taus) -> list[np.ndarray]:
    """Cuánto cuenta en cada instante cada toma de un plano, con el arranque y la llegada suaves de `planos.metas`."""
    ts = np.array([t for t, _ in pasos], float)
    P = np.eye(len(ts))
    out = np.tile(P[0], (len(taus), 1))
    for i in range(len(ts) - 1):
        u = np.clip((np.asarray(taus, float) - ts[i]) / max(ts[i + 1] - ts[i], 1e-6), 0.0, 1.0)
        u = u * u * (3 - 2 * u)
        dentro = taus >= ts[i]
        out[dentro] = P[i] + (P[i + 1] - P[i]) * u[dentro, None]
    return list(out.T)


def mover_camaras(cams: list[dict], e, planos: list, ks: list[int], taus, ap: dict, tomas: dict, lugar) -> list[dict]:
    """Las cámaras de un plano del video (`planos.cuadros`) con lo que les agrega la escena: lo que se mueve la toma que sigue
    algo (`previa.camaras`: el saco que sube, el amarre acostado), sumado a la cámara del video, y, en el primer plano que
    muestra una toma que entra corrida o se acerca, `planos.entrando`, desde que empieza el plano."""
    from . import planos as PL
    from .escenas33.previa import camaras
    pasos = e.camara or [(e.desde, next(iter(tomas)))]
    v = escena_de(ap)
    C = np.array([[*c["pos"], *c["target"]] for c in cams], float)
    for (_, n), w in zip(pasos, _pesos(pasos, taus)):
        quieta = np.r_[tomas[n]["pos"], tomas[n]["target"]]
        C += w[:, None] * (camaras(v, ap["escena"], lugar, [(k, n) for k in ks], tomas, entran=False) - quieta)
    una = pasos[0][1]
    toma = PL.TOMAS[lugar.clave][una]
    primero = next((p for p in planos if una in [n for _, n in p.camara]), e)
    if primero.desde == e.desde and any(x.startswith(("entra", "acerca")) for x in toma):
        C = np.array([PL.entrando(c, toma, max(t - e.desde, 0.0), tomas[una]["aspecto"]) for c, t in zip(C, taus)])
    return [{**c, "pos": x[:3], "target": x[3:]} for c, x in zip(cams, C)]


# En cada proceso que prepara: la escena, su nombre, lo que ya está preparado y el toldo, si se mueve.
_E = _ESCENA = _FIJO = _TOLDO = None


def iniciar(ap: dict, escena: str, fijo: dict) -> None:
    from .escenas33.dibujo import Toldo
    global _E, _ESCENA, _FIJO, _TOLDO
    _E, _ESCENA, _FIJO = escena_de(ap), escena, fijo
    _TOLDO = Toldo(_E, escena, fijo["toldo"]) if "toldo" in fijo else None


def tanda(ks: list[int], carpeta: str) -> list[dict]:
    """Los cuadros `ks` de la escena, con sus mallas en `carpeta`: sus cuerdas, dónde va lo que se mueve y su tela."""
    from .escenas33 import dibujo as D
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    estilo, cuales, hechas = D.ESTILO.get(_ESCENA, "real"), D.CHICOTES.get(_ESCENA, ()), {}
    out = []
    for k in ks:
        fijo = _FIJO.get(k, {})
        t = {"k": int(k), "toma": "", "titulo": "", "cuerdas": D.cuadros_de(_E, k, carpeta, estilo, hechas, cuales, _TOLDO), **fijo,
             "movimientos": {**{n: np.asarray(M[k], float).tolist() for n, M in _E.movimientos.items()}, **fijo.get("movimientos", {})}}
        if _TOLDO is not None:
            _TOLDO.poner(t, k, carpeta, hechas)
        out.append(t)
    return out
