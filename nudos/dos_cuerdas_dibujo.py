"""El dibujo de los nudos de dos cuerdas en el video (`tasks/t/dos-cuerdas.md`, fase 1): cada
cuerda de un cuadro con su grosor, su color y su parte del resaltado, y lo que necesitan las mallas
(`video._preparar_malla`), la escena de la prueba del motor y el lote de Blender.

Está aparte de nudos/dos_cuerdas.py porque `animar` importa aquel para atar: lo de aquí importa el
dibujo (`aspecto`, `prueba_atar`, `video`), que no va en la huella del atado (`cache.cierre`)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .dos_cuerdas import es_de_varias, poses_cuerdas


def partir(X, cortes) -> list[np.ndarray]:
    """Los nodos de cada cuerda de X."""
    X = np.asarray(X)
    return [X[a:b] for a, b in zip(cortes[:-1], cortes[1:])]


def resaltado_de(resaltado, cortes, h: float, k: int):
    """El resaltado (en σ de X) que cae en la cuerda k, en σ de ella, o None."""
    if resaltado is None:
        return None
    s0, s1 = cortes[k] * h, (cortes[k + 1] - 1) * h
    a, b = max(resaltado[0], s0), min(resaltado[1], s1)
    if b <= a:
        return None
    return a - s0, b - s0


@dataclass(frozen=True)
class CuerdaDibujo:
    """Lo que el dibujo necesita de una cuerda de un cuadro."""
    X: np.ndarray
    radio: float
    grosor: float
    color: str
    resaltado: tuple | None


def cuerdas_del_cuadro(X, cortes, h: float, grosores, colores, resaltado) -> list[CuerdaDibujo]:
    """Las cuerdas de un cuadro del video para dibujarlas, cada una con su grosor (el radio es la
    mitad), su color y su parte del resaltado. Una sola cuerda, si `cortes` es None."""
    if cortes is None:
        return [CuerdaDibujo(np.asarray(X), 0.5, 1.0, colores[0] if colores else "azul", resaltado)]
    return [CuerdaDibujo(Xk, 0.5 * float(g), float(g), c, resaltado_de(resaltado, cortes, h, k))
            for k, (Xk, g, c) in enumerate(zip(partir(X, cortes), grosores, colores))]


def reparto_video(modelo) -> dict | None:
    """Las cuerdas del video de un nudo de varias cuerdas, fijas en todo el video: el primer nodo
    de cada una en X (`cortes`, con la cantidad de nodos al final), su grosor, su color y el estilo
    con que se dibuja (`aspecto.estilo_video`: la azul, «real»; la crema, «real-claro»). None si se
    ata con una sola cuerda. Va en la huella de los cuadros: así, la de los de una cuerda no cambia."""
    from .aspecto import estilo_video
    if not es_de_varias(modelo):
        return None
    p = poses_cuerdas(modelo)[0]
    return {"cortes": [int(c) for c in p.cortes], "grosores": list(p.grosores), "colores": list(p.colores),
            "estilos": [estilo_video(c) for c in p.colores]}


def pose_error_cuerdas(modelo, P) -> tuple[np.ndarray, tuple | None]:
    """La pose del error en el video de un nudo de varias cuerdas, para su cuadro quieto (`montaje._quieto`): la
    del paso del error (P, de `poses_cuerdas`) con la ficha de cada cuerda cambiada por la del error, como
    `animar.pose_error` en un nudo de una cuerda (`animar.pose_con_ficha`: los mismos nodos, el mismo depósito y
    la cuerda de más acostada después de la punta). La cuerda cuya ficha no cambia queda como en P. Da los puntos,
    con los nodos del video, y el resaltado, en σ de X. TrazadoError si la ficha del error de una cuerda no mide
    lo mismo que la del paso."""
    from .animar import pose_con_ficha
    from .dos_cuerdas import _de_la_cuerda
    r, h = modelo.error, P.h
    partes, resaltado = [], None
    for k, q in enumerate(P.cuerdas):
        sub = _de_la_cuerda(r, k)
        if sub.puntos.shape == q.ficha.shape and np.allclose(sub.puntos, q.ficha) and abs(sub.h - q.h_ficha) < 1e-9:
            Xk = q.X
            rk = None if sub.resaltado is None else (q.en_video(sub.resaltado[0]), q.en_video(sub.resaltado[1]))
        else:
            p = pose_con_ficha(q, sub)
            Xk, rk = p.X, p.resaltado
        if rk is not None and resaltado is None:
            o = float(P.cortes[k]) * h
            resaltado = (o + rk[0], o + rk[1])
        partes.append(np.asarray(Xk, float))
    return np.vstack(partes), resaltado


def piezas(X, h: float, resaltado, dos: bool, reparto: dict, velocidad=None) -> list[dict]:
    """Lo que `video._preparar_malla` necesita para la malla de cada cuerda de un cuadro: sus nodos,
    sus tramos de material (`prueba_atar._tramos`, con su parte del resaltado), su velocidad, su
    radio, su grosor y las otras cuerdas, que la aplastan donde aprietan (`blender.malla_trenza`).
    El σ de la trenza de cada una va desde su firme."""
    from .prueba_atar import _tramos
    cortes = reparto["cortes"]
    X = np.asarray(X, float)
    if len(X) != cortes[-1]:
        raise ValueError(f"el cuadro tiene {len(X)} nodos y sus cuerdas suman {cortes[-1]}")
    dibujo = cuerdas_del_cuadro(X, cortes, h, reparto["grosores"], reparto["colores"], resaltado)
    out = []
    for j, c in enumerate(dibujo):
        a, b = cortes[j], cortes[j + 1]
        otras = [(o.X, np.arange(len(o.X)) * h, o.radio, False) for i, o in enumerate(dibujo) if i != j]
        out.append({"X": c.X, "tramos": _tramos(len(c.X), h, c.resaltado, dos), "estilo": reparto["estilos"][j],
                    "velocidad": None if velocidad is None else np.asarray(velocidad)[a:b],
                    "radio": c.radio, "grosor": c.grosor, "otras": otras})
    return out


def escena_cuerdas(X, h: float, resaltado, dos: bool, reparto: dict) -> list[dict]:
    """Las cuerdas de un cuadro como las exporta render/escena.js (`blender.malla_cuerda`): la
    espina, el radio, el grosor, el color de la ficha y los tramos de material de cada una, para la
    prueba del motor (`prueba_atar.renderizar_cuadros`)."""
    return [{"espina": np.asarray(p["X"], float).ravel().tolist(), "radio": p["radio"], "grosor": p["grosor"],
             "color": color, "tramos": p["tramos"]}
            for p, color in zip(piezas(X, h, resaltado, dos, reparto), reparto["colores"])]


def preparar_mallas(piezas_cuadro: list[dict], rutas: list[str], h: float, cuerpos=None, trenza=None) -> None:
    """Las mallas de las cuerdas de un cuadro (`piezas`), una en cada ruta, con
    `video._preparar_malla`: en los procesos que preparan las mallas del video, una sola tarea
    por cuadro."""
    from .video import _preparar_malla
    for p, ruta in zip(piezas_cuadro, rutas):
        _preparar_malla(np.asarray(p["X"], np.float32), p["tramos"], ruta, h, p["velocidad"], p["estilo"], None,
                        cuerpos, trenza, radio=p["radio"], grosor=p["grosor"], otras=p["otras"])


def lote(reparto: dict, resaltado: str) -> list[dict]:
    """Las cuerdas del lote de render/blender/video.py: el estilo de cada una y el del resaltado."""
    return [{"estilo": e, "resaltado": resaltado} for e in reparto["estilos"]]
