"""El dibujo de los nudos de dos cuerdas en el video (`tasks/t/dos-cuerdas.md`, fase 1): cada
cuerda de un cuadro con su grosor, su color y su parte del resaltado, y lo que necesitan las mallas
(`video._preparar_malla`), la escena de la prueba del motor y el lote de Blender.

Está aparte de nudos/dos_cuerdas.py porque `animar` importa aquel para atar: lo de aquí importa el
dibujo (`aspecto`, `prueba_atar`, `video`), que no va en la huella del atado (`cache.cierre`).

Un anillo (el cordino del prusik) se dibuja solo hasta su pescador doble, y el pescador doble, con él: el cordino que lo
cruza y da la vuelta en la punta del anillo sigue en la malla del anillo, y sus dos barriles llevan una cada uno. Dónde va
sale del cuadro (`guia_tramos.lugar_del_pescador`)."""
from __future__ import annotations

import math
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


SIGUE = 160.0      # d: lo que la cuerda que cruza un anillo sigue en el campamento, derecho, más allá de cada punta, para salir del
                   # cuadro por los dos lados: en el final, desde lo más lejos, hacen falta 140


def reparto_video(modelo, escena: str | None = None) -> dict | None:
    """Las cuerdas del video de un nudo de varias cuerdas, fijas en todo el video: el primer nodo
    de cada una en X (`cortes`, con la cantidad de nodos al final), su grosor, su color y el estilo
    con que se dibuja (`aspecto.estilo_video`: la azul, «real»; la crema, «real-claro»). None si se
    ata con una sola cuerda. Va en la huella de los cuadros: así, la de los de una cuerda no cambia. En el campamento, un
    nudo con un anillo lleva también `sigue`: la gruesa del prusik va tendida, y de lejos se le veían las puntas, como
    chicotes (22 dic). Solo en el dibujo: no se ata, ni agranda la mesa."""
    from .aspecto import estilo_video
    if not es_de_varias(modelo):
        return None
    p = poses_cuerdas(modelo)[0]
    r = {"cortes": [int(c) for c in p.cortes], "grosores": list(p.grosores), "colores": list(p.colores),
         "estilos": [estilo_video(c) for c in p.colores]}
    m = next((k for k, d in enumerate(p.dos_firmes) if d), None)
    if m is not None:
        # La forma del pescador doble va aquí para que esté en la huella: si cambia, los cuadros se dibujan otra vez.
        r |= {"anillo": m, "pescador": forma_del_pescador(p.h, float(p.grosores[m]) / 2)}
        if escena == "campamento":
            r["sigue"] = SIGUE
    return r


# --------------------------------------------------------------------------
# El pescador doble de un anillo
# --------------------------------------------------------------------------
BARRILES = 2       # las mallas de más de un anillo


def forma_del_pescador(h: float, radio: float) -> dict:
    """El pescador doble en su marco: x, hacia donde apunta; y, hacia el tramo de arriba; z, a la derecha de los dos. El
    centro, en el origen, y un nodo cada h. `llega`: el cordino, del centro del pescador doble a donde le entra el tramo de
    arriba, por dentro de los barriles. `vuelve`: de donde le entra el de abajo, por la punta del anillo, al centro otra vez.
    Los dos con lo que cada punto baja hacia la mesa cuando va acostado (la cuarta columna). `barriles`: las dos cuerdas que
    dan las vueltas, cada una hasta su punta. Es la forma que aprobó Gabriel (22 dic, «Apruebo»), con las puntas más cortas."""
    from .guia_tramos import ADELANTE, ATRAS, CAE, EJE, LADO, _parejo
    from .utileria import _pescador_doble

    def parejo(P):
        largo = float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
        return _parejo(P, max(3, int(round(largo / h)) + 1))

    def baja(lejos):                       # a `lejos` d del centro por el cordino: de su eje a la mesa
        u = np.clip(1.3 - lejos / ATRAS, 0.0, 1.0)
        return (EJE - radio) * (1.0 - u * u * (3 - 2 * u))
    recta = ADELANTE - 2.0                 # de ahí a la punta, media vuelta
    llega = parejo(np.array([[0.0, LADO, 0.0], [-ATRAS, LADO, 0.0]]))
    t = np.linspace(-0.5 * np.pi, 0.5 * np.pi, 60)
    vuelve = parejo(np.vstack([[-ATRAS, -LADO, 0.0],
                               np.column_stack([recta + 2.0 * np.cos(t), LADO * np.sin(t), np.zeros(60)]),
                               [0.0, LADO, 0.0]]))
    falta = np.r_[np.cumsum(np.linalg.norm(np.diff(vuelve, axis=0), axis=1)[::-1])[::-1], 0.0]
    entra = np.clip((vuelve[:, 0] + ATRAS) / 4.0, 0.0, 1.0)
    en_y = vuelve[:, 1] < -0.999 * LADO    # el lado de abajo, derecho: entra a CAE y baja a la mesa
    b = np.where(en_y, CAE + (baja(falta) - CAE) * entra * entra * (3 - 2 * entra), baja(falta))
    # Los barriles, con las puntas hacia afuera y más pegadas al cordino que las de la utilería, para que pasen por la gaza.
    barriles = []
    for q in _pescador_doble(np.array([0.0, LADO, 0.0]), np.array([-1.0, 0.0, 0.0]), radio):
        q = np.asarray(q, float) * [-1, 1, -1]
        fuera = LADO + 2 * radio + 0.02
        q[:, 1] = np.where(q[:, 1] > fuera, fuera + (q[:, 1] - fuera) / 3, q[:, 1])
        barriles.append(parejo(q))
    r5 = lambda P: np.round(np.asarray(P, float), 5).tolist()
    return {"llega": r5(np.column_stack([llega, baja(np.abs(llega[:, 0]))])), "vuelve": r5(np.column_stack([vuelve, b])),
            "barriles": [r5(q) for q in barriles]}


def pescador_en(X, visible, forma: dict) -> list[np.ndarray]:
    """El pescador doble en su lugar en el cuadro X: `llega`, `vuelve` y los dos barriles (`forma_del_pescador`)."""
    from .guia_tramos import _unit, lugar_del_pescador
    arriba, abajo, centro, u = lugar_del_pescador(X, visible)
    v = _unit((arriba - abajo) - ((arriba - abajo) @ u) * u)
    M = np.array([u, v, np.cross(u, v)])
    out = []
    for P in (forma["llega"], forma["vuelve"], *forma["barriles"]):
        P = np.asarray(P, float)
        Q = centro + P[:, :3] @ M
        if P.shape[1] == 4:
            Q[:, 2] -= P[:, 3] * math.hypot(u[0], u[1])
        out.append(Q)
    return out


def vecinos(lista, j: int, fps: float) -> tuple | None:
    """Los cuadros de al lado del j de un plano, de donde sale la velocidad del pescador doble: (X, visible) del de antes y
    del de después, y los segundos entre los dos. None si el cuadro no es de un anillo o está solo."""
    if lista is None or not np.ndim(lista[j].visible):
        return None
    a, b = max(j - 1, 0), min(j + 1, len(lista) - 1)
    if a == b:
        return None
    return (lista[a].X, lista[a].visible), (lista[b].X, lista[b].visible), (b - a) / fps


def _anillo_del_cuadro(X, h: float, resaltado, reparto: dict, velocidad, visible, al_lado) -> tuple[dict, list[dict]]:
    """El anillo de un cuadro hasta su pescador doble, y los barriles, para `piezas`. El resaltado va en las dos hebras: la
    ficha resalta la vuelta nueva a cada lado de los tramos, y un paso guarda solo la primera; la otra es su espejo. El
    pescador doble no se resalta nunca: al empezar un paso, la vuelta nueva todavía está recogida en él."""
    if not np.ndim(visible):
        raise ValueError("un cuadro con un anillo necesita saber hasta dónde se ve (`guia_tramos.visible_de`)")
    from .prueba_atar import _tramos
    m, forma = reparto["anillo"], reparto["pescador"]
    nodos, a, b = float(visible[0]), int(visible[1]), int(visible[2])
    medio = (b - a) // 2 - 0.5
    llega, vuelve, *barriles = pescador_en(X, visible, forma)
    # Los nodos que se ven; el último de cada lado, a no menos de 0,3·h de donde entra (un tramo tan corto dobla la malla).
    i0, i1 = math.ceil(medio - nodos + 0.3), math.floor(medio + nodos - 0.3)
    P = np.vstack([llega, X[a + i0:a + i1 + 1], vuelve])
    lejos = lambda F: np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(np.asarray(F, float)[:, :3], axis=0), axis=1))]
    s0, s1 = (medio - nodos) * h, (medio + nodos) * h
    s = np.concatenate([s0 - lejos(forma["llega"][::-1])[::-1], np.arange(i0, i1 + 1) * h, s1 + lejos(forma["vuelve"])])
    en = 0.5 * (s[:-1] + s[1:])
    r = resaltado_de(resaltado, reparto["cortes"], h, m)
    ambar = np.zeros(len(en), bool)
    if r is not None:
        for r0, r1 in (r, (2 * medio * h - r[1], 2 * medio * h - r[0])):
            ambar |= (en >= max(r0, s0)) & (en <= min(r1, s1))
    cambia = [0, *(np.flatnonzero(np.diff(ambar.astype(int))) + 1).tolist(), len(en)]
    tramos = [[int(i), int(j), int(ambar[i])] for i, j in zip(cambia[:-1], cambia[1:])]
    v, vb = None, [None] * len(barriles)
    if velocidad is not None:
        velocidad = np.asarray(velocidad, float)
        if al_lado is None:
            antes = despues = [llega, vuelve, *barriles]
            dt = 1.0
        else:
            (Xa, va), (Xb, vb_), dt = al_lado
            antes, despues = pescador_en(Xa, va, forma), pescador_en(Xb, vb_, forma)
        vl, vv, *vb = [(q - p) / dt for p, q in zip(antes, despues)]
        v = np.vstack([vl, velocidad[a + i0:a + i1 + 1], vv])
    comun = {"estilo": reparto["estilos"][m], "radio": 0.5 * reparto["grosores"][m], "grosor": float(reparto["grosores"][m])}
    anillo = {"X": P, "s": s, "tramos": tramos, "velocidad": v, **comun}
    return anillo, [{"X": q, "s": lejos(q), "tramos": _tramos(len(q), h, None, False), "velocidad": w, **comun, "otras": []}
                    for q, w in zip(barriles, vb)]


def de_cada_malla(reparto: dict, campo: str) -> list:
    """El color o el estilo de cada malla de un cuadro: el de cada cuerda y, con un anillo, el suyo en cada barril."""
    return [*reparto[campo], *([reparto[campo][reparto["anillo"]]] * BARRILES if "anillo" in reparto else [])]


def pose_error_cuerdas(modelo, P) -> tuple[np.ndarray, tuple | None, np.ndarray | None]:
    """La pose del error en el video de un nudo de varias cuerdas, para su cuadro quieto (`montaje._quieto`): la
    del paso del error (P, de `poses_cuerdas`) con la ficha de cada cuerda cambiada por la del error, como
    `animar.pose_error` en un nudo de una cuerda (`animar.pose_con_ficha`: los mismos nodos, el mismo depósito y
    la cuerda de más después de la punta). La cuerda cuya ficha no cambia queda como en P, y la que termina donde termina
    en P conserva también su cola: derecha después de la punta, la de la azul del pescador pasaba por dentro de la vuelta
    de la crema (23 dic). Da los puntos,
    con los nodos del video, el resaltado, en σ de X, y hasta dónde se ve un anillo (`PoseCuerdas.visible`). TrazadoError si
    la ficha del error de una cuerda no mide lo mismo que la del paso.

    La cuerda que espera con la cola en curva (`dos_cuerdas.COLA_EN_CURVA`) la empieza antes de la punta de la ficha: la del
    error llega hasta ahí, y la cola queda como en P."""
    import types

    from .animar import pose_con_ficha
    from .dos_cuerdas import COLA_EN_CURVA, _de_la_cuerda
    from .otros import con_su_cola
    r, h = modelo.error, P.h
    partes, resaltado = [], None
    for k, q in enumerate(P.cuerdas):
        sub = _de_la_cuerda(r, k)
        if sub.puntos.shape == q.ficha.shape and np.allclose(sub.puntos, q.ficha) and abs(sub.h - q.h_ficha) < 1e-9:
            Xk = q.X
            rk = None if sub.resaltado is None else (q.en_video(sub.resaltado[0]), q.en_video(sub.resaltado[1]))
        else:
            en_curva = (modelo.spec.slug, modelo.spec.cuerdas[k].nombre) in COLA_EN_CURVA
            if en_curva:
                s, sf = np.arange(len(sub.puntos)) * sub.h, np.arange(len(q.ficha)) * q.h_ficha
                hasta = np.column_stack([np.interp(sf, s, sub.puntos[:, i]) for i in range(3)])
                sub = types.SimpleNamespace(n=sub.n, puntos=hasta, h=q.h_ficha, resaltado=sub.resaltado, esperada=sub.esperada)
            p = pose_con_ficha(q, sub)
            Xk, rk = con_su_cola(p, q), p.resaltado
        if rk is not None and resaltado is None:
            o = float(P.cortes[k]) * h
            resaltado = (o + rk[0], o + rk[1])
        partes.append(np.asarray(Xk, float))
    X, visible = np.vstack(partes), P.visible
    if visible is not None:
        # El anillo del error entra en su pescador doble como el del paso (`guia_tramos.junto_al_pescador`).
        from .guia_tramos import hasta_el_pescador, junto_al_pescador, visible_de
        a, b = int(visible[1]), int(visible[2])
        visible = visible_de(hasta_el_pescador(X[a:b]) - 0.5, a, b)
        X[a:b] = junto_al_pescador(X[a:b])
    return X, resaltado, visible


def _seguida(X, h: float, resaltado, velocidad, sigue: float) -> tuple:
    """Una cuerda que sigue derecho `sigue` d más allá de cada punta, a su altura: sus nodos, su resaltado, su velocidad y el
    σ de cada nodo, que en los de antes no cambia (la trenza queda donde estaba)."""
    X, n = np.asarray(X, float), int(math.ceil(sigue / h))

    def mas(fin, antes):
        u = (X[fin] - X[antes]) * [1.0, 1.0, 0.0]
        return X[fin] + np.arange(1, n + 1)[:, None] * h * u / np.linalg.norm(u)
    return (np.vstack([mas(0, 10)[::-1], X, mas(-1, -11)]),
            None if resaltado is None else (resaltado[0] + n * h, resaltado[1] + n * h),
            None if velocidad is None else np.pad(np.asarray(velocidad, float), ((n, n), (0, 0)), mode="edge"),
            (np.arange(len(X) + 2 * n) - n) * h)


def piezas(X, h: float, resaltado, dos: bool, reparto: dict, velocidad=None, visible=None, al_lado=None) -> list[dict]:
    """Lo que `video._preparar_malla` necesita para la malla de cada cuerda de un cuadro: sus nodos,
    sus tramos de material (`prueba_atar._tramos`, con su parte del resaltado), su velocidad, su
    radio, su grosor y las otras cuerdas, que la aplastan donde aprietan (`blender.malla_trenza`).
    El σ de la trenza de cada una va desde su firme. Con un anillo, `visible` es hasta dónde se ve en el cuadro
    (`guia_tramos.visible_de`) y `al_lado`, sus `vecinos`: el anillo va hasta su pescador doble, y los barriles, después de
    las cuerdas."""
    from .prueba_atar import _tramos
    cortes = reparto["cortes"]
    X = np.asarray(X, float)
    if len(X) != cortes[-1]:
        raise ValueError(f"el cuadro tiene {len(X)} nodos y sus cuerdas suman {cortes[-1]}")
    dibujo = cuerdas_del_cuadro(X, cortes, h, reparto["grosores"], reparto["colores"], resaltado)
    if "anillo" in reparto:
        anillo, barriles = _anillo_del_cuadro(X, h, resaltado, reparto, velocidad, visible, al_lado)
        m = reparto["anillo"]
        dibujo[m] = CuerdaDibujo(anillo["X"], anillo["radio"], anillo["grosor"], dibujo[m].color, None)
    out = []
    for j, c in enumerate(dibujo):
        a, b = cortes[j], cortes[j + 1]
        otras = [(o.X, np.arange(len(o.X)) * h, o.radio, False) for i, o in enumerate(dibujo) if i != j]
        if j == reparto.get("anillo"):
            out.append({**anillo, "otras": otras})
            continue
        Xj, res, v, s = c.X, c.resaltado, None if velocidad is None else np.asarray(velocidad)[a:b], {}
        if "sigue" in reparto:
            Xj, res, v, s["s"] = _seguida(Xj, h, res, v, reparto["sigue"])
        out.append({"X": Xj, "tramos": _tramos(len(Xj), h, res, dos), "estilo": reparto["estilos"][j],
                    "velocidad": v, "radio": c.radio, "grosor": c.grosor, "otras": otras, **s})
    return out + (barriles if "anillo" in reparto else [])


def escena_cuerdas(X, h: float, resaltado, dos: bool, reparto: dict, visible=None) -> list[dict]:
    """Las cuerdas de un cuadro como las exporta render/escena.js (`blender.malla_cuerda`): la
    espina, el radio, el grosor, el color de la ficha y los tramos de material de cada una, para la
    prueba del motor (`prueba_atar.renderizar_cuadros`)."""
    return [{"espina": np.asarray(p["X"], float).ravel().tolist(), "radio": p["radio"], "grosor": p["grosor"],
             "color": color, "tramos": p["tramos"]}
            for p, color in zip(piezas(X, h, resaltado, dos, reparto, visible=visible), de_cada_malla(reparto, "colores"))]


def preparar_mallas(piezas_cuadro: list[dict], rutas: list[str], h: float, cuerpos=None, trenza=None) -> None:
    """Las mallas de las cuerdas de un cuadro (`piezas`), una en cada ruta, con
    `video._preparar_malla`: en los procesos que preparan las mallas del video, una sola tarea
    por cuadro."""
    from .video import _preparar_malla
    for p, ruta in zip(piezas_cuadro, rutas):
        _preparar_malla(np.asarray(p["X"], np.float32), p["tramos"], ruta, h, p["velocidad"], p["estilo"], p.get("s"),
                        cuerpos, trenza, radio=p["radio"], grosor=p["grosor"], otras=p["otras"])


def lote(reparto: dict, resaltado: str) -> list[dict]:
    """Las cuerdas del lote de render/blender/video.py: el estilo de cada una y el del resaltado."""
    return [{"estilo": e, "resaltado": resaltado} for e in de_cada_malla(reparto, "estilos")]
