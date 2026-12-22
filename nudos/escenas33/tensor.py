"""«En la práctica» del tensor ajustable: el viento del alero, a su estaca (`viento-a-la-estaca`).

El viento del alero 1 de la tienda va de su anilla, atado con el nudo de liberación rápida (`puntas.en_la_anilla`;
Gabriel, 21 dic: las cuerdas de las escenas terminan en un nudo), a la estaca 1, donde está el tensor ajustable, puesto con la matriz de la copia del lugar (`lugares._en_la_estaca`).
Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** al pie de la estaca, con la línea a la anilla floja.
2. **Correr** (pieza 5, el nudo corre por una guía): la mano ajusta el nudo (la parte `A_MANO` del apretado del
   atado) y lo corre por la línea, alejándolo de la estaca `CORRE` d. Las vueltas, el cote de afuera y el chicote van
   con él, y la vuelta que vuelve de la estaca se alarga eso mismo; la línea a la anilla lo pierde, y su comba baja.
3. **Tensar:** el nudo se cierra (Gabriel, 21 dic): el resto del apretado del atado. La cuerda que sale del nudo se va
   a la línea, y el nudo corre eso mismo para que no quede floja. Y la tienda tira: con el motor, con las dos puntas de la línea quietas (el nudo no se corre y la anilla
   no se mueve), su largo de reposo baja hasta que el motor mide la comba de los vientos del lugar (`VIENTO_COMBA`).
4. **Viento** (pieza 4): las ráfagas mueven la línea, tensa; el nudo no se mueve.

La pieza: la cuerda del atado (su firme, que llega por la línea, hasta el chicote) en `X`, y la línea de la anilla
al firme, con su nudo en la anilla (`seno` en el código), en `cuerdas["linea"]`.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "viento-a-la-estaca"
VIENTO = "viento-alero-1"
CORRE = 5.0             # d: lo que la mano corre el nudo por la línea
FLOJA = 4.0             # d: la comba de la línea al terminar de correr; tensar la lleva a la del lugar
A_MANO = 0.5            # la parte de la cuerda que sale del nudo al ajustarlo la mano; el resto sale al tensar
QUIETO = 0.005          # d por cuadro: el apretado del atado ya no se mueve
CORRER = 1.2            # s
TENSAR = 1.0            # s: lo que tarda la tienda en tensarla
ASIENTA = 0.5           # s: tensa, hasta quedar quieta
VIENTO_S = 15.0         # s: el viento (las tomas de la ráfaga, del tensor en el viento y de lejos)
H_MOTOR = 0.6           # d: los nodos de la línea en el motor
QUIETOS = 4             # nodos de cada punta de la línea que no se mueven en el motor (el nudo y el seno)
DERECHO = 12.0          # grados: la cuerda que vuelve de la estaca va por la línea
ENTRA = 1.5             # d: antes de las vueltas, donde el firme ya empieza a doblar por ellas
ENDEREZA = 3.0          # d: con lo que corre el nudo, el firme queda derecho de la línea a las vueltas
TOCA = 1.6              # d: a menos de esto de lo demás del nudo, el firme ya entró en él
ENTRA_AL_NUDO = 4.0     # d: lo que tarda el firme en pasar de la recta a como entra al nudo
APOYO = 2.6             # d: del eje de la estaca, lo que está apoyado en ella (la vuelta)
VIENTO_COMBA = 1.5      # d: lo que cuelga un viento tenso (`lugares.VIENTO_COMBA`)
SIGUE = 0.25            # s: lo que se suaviza el nudo que la cámara sigue
ACORTA_MAX = 0.006      # lo más que la tienda acorta la línea al tensarla (0,9 d en 150)


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def partes(X) -> tuple[int, int]:
    """En el tensor apretado de la ficha (la estaca parada en el origen, el firme llega por +x): el último nodo de la
    vuelta a la estaca y el nodo donde la cuerda que vuelve de ella llega a las vueltas (donde x deja de crecer)."""
    X = np.asarray(X, float)
    r = np.hypot(X[:, 0], X[:, 1])
    apoyada = np.nonzero(r < APOYO)[0]
    a = int(apoyada[-1])
    dx = np.diff(X[a:, 0])
    b = a + int(np.argmax(dx < -0.02))
    return a, b


def derecho(X, a: int, b: int) -> tuple[int, int]:
    """El tramo más largo entre los nodos a y b que va por la línea (+x, a menos de `DERECHO` grados)."""
    d = np.diff(np.asarray(X, float)[a:b + 1], axis=0)
    va = np.r_[False, d[:, 0] / np.linalg.norm(d, axis=1) > np.cos(np.radians(DERECHO)), False]
    cambia = np.nonzero(va[1:] != va[:-1])[0].reshape(-1, 2)
    i, j = max(cambia.tolist(), key=lambda t: t[1] - t[0])
    return a + i, a + j


def corrido(Xf, s: float, a: int, b: int, n: int) -> np.ndarray:
    """El tensor de la ficha con el nudo corrido s d por la línea (+x): las vueltas, el cote y el chicote (desde b)
    van s; la cuerda que vuelve de la estaca (de a a b) se estira, de 0 a s, donde va derecha por la línea (`derecho`):
    estirarla donde ya dobla para entrar al nudo le hacía una esquina. En el firme, la onda que le hacen las vueltas va
    con ellas (`_onda`): quieta, quedaba ondulado de la estaca al nudo, con la línea tensa. Su punta y la vuelta a la
    estaca, quietas. Con sus n nodos repartidos de nuevo a lo largo."""
    Xf = np.asarray(Xf, float)
    w = np.zeros(len(Xf))
    i, j = derecho(Xf, a, b)
    s_ij = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Xf[i:j + 1], axis=0), axis=1))]
    w[i:j + 1] = s_ij / s_ij[-1]
    w[j:b] = 1.0
    w[b:] = 1.0
    f = int(np.nonzero(np.hypot(Xf[:, 0], Xf[:, 1]) < APOYO)[0][0])
    w[:f] = _onda(Xf, s, b, f)
    C = Xf + s * w[:, None] * np.array([1.0, 0.0, 0.0])
    return _repartida(_enderezado(C, b, f, float(P.suave(min(s / ENDEREZA, 1.0)))), n)


def _onda(Xf, s: float, b: int, f: int) -> np.ndarray:
    """La parte de s que va cada nodo del firme (de su punta al nodo f, donde llega a la estaca): todo entre las
    vueltas; de ellas a la estaca se estira, y de ellas a la punta, que no se mueve, se acorta."""
    x = Xf[:f, 0]
    entra, sale = float(Xf[b:, 0].min()) - ENTRA, float(Xf[b:, 0].max())
    sale = max(min(sale, float(x[0]) - s - ENTRA), entra + 0.1)
    return np.interp(x, [float(x[-1]), max(entra, float(x[-1]) + 0.1), sale, max(float(x[0]), sale + 0.1)],
                     [0.0, 1.0, 1.0, 0.0])


def _enderezado(C, b: int, f: int, g: float) -> np.ndarray:
    """La cuerda C con su firme, de la punta a donde entra al nudo, llevado a la recta en la parte g: ahí se acorta al
    correr el nudo, y lo que tenía de ondulado se marcaba con la línea tensa. En los últimos `ENTRA_AL_NUDO` d antes
    del nudo pasa poco a poco de la recta a como entra."""
    from scipy.spatial import cKDTree
    cerca = np.nonzero(cKDTree(C[b:]).query(C[:f])[0] < TOCA)[0]
    if not len(cerca) or cerca[0] < 4 or g <= 0:
        return C
    k = int(cerca[0])
    x = C[:k + 1, 0]
    u = np.clip((x - x[-1]) / ENTRA_AL_NUDO, 0.0, 1.0)
    recta = C[0, 1:] + ((x - x[0]) / (x[-1] - x[0]))[:, None] * (C[k, 1:] - C[0, 1:])
    C = C.copy()
    C[:k + 1, 1:] += (g * P.suave(u))[:, None] * (recta - C[:k + 1, 1:])
    return C


def _repartida(C, n: int) -> np.ndarray:
    """La curva C en n puntos repartidos de punta a punta, a lo largo."""
    C = np.asarray(C, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    t = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(t, s, C[:, k]) for k in range(3)])


def _a_lo_largo(Xs: list, k0: int, k1: int) -> list[np.ndarray]:
    """Los cuadros de k0 a k1 (sin k0), arrancando y parando suave, con la misma rapidez en el medio."""
    q = max(int(round(1.5 * (k1 - k0))), 1)
    out = []
    for j in range(1, q + 1):
        t = k0 + (k1 - k0) * float(P.suave(j / q))
        i = min(int(t), k1 - 1)
        out.append((1 - (t - i)) * np.asarray(Xs[i], float) + (t - i) * np.asarray(Xs[i + 1], float))
    return out


def en_dos(Xs: list, fases: dict) -> tuple[list, list]:
    """El atado hasta donde la mano ajusta el nudo, y el resto del apretado, que se cierra al tensar. Se parte donde ya
    salió del nudo la parte `A_MANO` de la cuerda; sin apretado, todo es del atado."""
    if "apretar" not in fases:
        return list(Xs), []
    i0, i1 = fases["apretar"]
    sale = np.array([np.linalg.norm(np.asarray(x, float)[0] - np.asarray(Xs[i0], float)[0]) for x in Xs[i0:i1 + 1]])
    if sale[-1] < 0.5:
        return list(Xs), []
    paso = [np.linalg.norm(np.asarray(B, float) - A, axis=1).max() for A, B in zip(Xs[i0:i1], Xs[i0 + 1:i1 + 1])]
    k1 = i0 + 1 + int(np.nonzero(np.asarray(paso) > QUIETO)[0][-1])
    k0 = i0 + int(np.argmax(sale >= A_MANO * sale[-1]))
    return list(Xs[:i0 + 1]) + _a_lo_largo(Xs, i0, k0), _a_lo_largo(Xs, k0, k1)


def linea(seno, w, X0, d0, largo: float) -> np.ndarray:
    """La línea de la anilla al nudo, sin el seno: de su punta (saliendo hacia `w`) hasta X0 (llegando con d0), con la
    comba que le da `largo` d."""
    p0 = np.asarray(seno[-1], float)

    def con(comba):
        return P.curva(p0, w, X0, d0, comba=comba, n=600)

    if P.largo(con(0.0)) >= largo:
        C = con(0.0)
    else:
        a, b = 0.0, 1.0
        while P.largo(con(b)) < largo and b < 400.0:
            a, b = b, 2.0 * b
        for _ in range(40):
            m = 0.5 * (a + b)
            a, b = (m, b) if P.largo(con(m)) < largo else (a, m)
        C = con(0.5 * (a + b))
    return C


def largo_con_comba(seno, w, X0, d0, comba: float) -> float:
    return P.largo(P.curva(np.asarray(seno[-1], float), w, X0, d0, comba=comba, n=600))


def tensar_quieta(P0, comba_final: float, segundos: float, asienta: float) -> tuple[list, dict]:
    """La línea P0 (sus puntas quietas, `QUIETOS` nodos de cada una) con el motor: su largo de reposo se acorta,
    parejo, hasta que lo que cuelga baja a `comba_final` (lo mide el motor), en a lo más `segundos`; y `asienta` s más,
    quieta. Acorta a lo más `ACORTA_MAX`. Da sus cuadros (a 60 por segundo) y medidas."""
    from ..fisica.conjunto import Conjunto, PiezaCuerda
    from ..fisica.materiales import CUERDA_8MM
    from ..fisica.varilla import Varilla
    from .tensar import comba
    P0 = np.asarray(P0, float)
    n = len(P0)
    l0 = np.linalg.norm(np.diff(P0, axis=0), axis=1)
    pieza = PiezaCuerda(Varilla(l0, CUERDA_8MM))
    fijos = list(range(QUIETOS)) + list(range(n - QUIETOS, n))
    c = Conjunto([(pieza, P0)], fijos=fijos)
    sub = 2
    dt = 1.0 / (P.FPS * sub)
    out = [P0.copy()]
    q = max(_q(segundos), 1)
    acorta, listo = 0.0, None
    for f in range(1, q + _q(asienta) + 1):
        if listo is None and f <= q:
            if comba(c.x) <= comba_final:
                listo = f
            else:
                acorta = ACORTA_MAX * f / q
                pieza.reposo(l0 * (1.0 - acorta))
        for _ in range(sub):
            c.paso(dt)
        out.append(c.x.copy())
    x = out[-1]
    return out[1:], {"tension": round(float(pieza.tension(x).mean()), 2), "sin_converger": c.sin_converger,
                     "acorta": round(acorta * float(l0.sum()), 3), "llega": listo,
                     "comba": round(float(comba(x)), 2),
                     "mueve_al_final": round(float(np.linalg.norm(out[-1] - out[-2], axis=1).max()), 4)}


def campo():
    """El viento de la escena: de la tienda hacia afuera (+x), de través a la línea, con tres ráfagas."""
    from ..fisica.viento import Campo, Racha
    return Campo(np.array([1.0, 0.0, 0.0]), media=4.0, desde=0.0, subir=1.0,
                 rachas=(Racha(2.0, 2.0, 4.0), Racha(6.5, 2.5, 5.0), Racha(11.0, 2.0, 4.0)))


def armar(Xs: list, fases: dict, fallas: list, M, seno, w, h: float, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas), la matriz de la copia
    del lugar `M`, el nudo del viento en su anilla (`seno`, de la punta hacia el viento) y hacia dónde tira la anilla
    (`w`). Los nodos, cada h."""
    from .viento import al_viento
    M = np.asarray(M, float)
    seno = np.asarray(seno, float)
    w = np.asarray(w, float)
    Xs, cierra = en_dos(Xs, fases)
    n = len(Xs[-1])
    fases = {k: v for k, v in fases.items() if k != "apretar"}
    n_atado = len(Xs)
    correr = _q(CORRER)

    def en_mundo(Q):
        return P.en_el_mundo(M, np.asarray(Q, float))

    def llega(W):
        return (W[1] - W[0]) / np.linalg.norm(W[1] - W[0])

    def sale(Q):
        """Lo que sale del nudo hacia la línea desde que la mano lo ajustó."""
        return float(np.linalg.norm(np.asarray(Q, float)[0] - np.asarray(Xs[-1], float)[0]))

    # El largo de la línea: ya cerrado el nudo, con la comba FLOJA; antes, con lo que el nudo todavía no corrió.
    Xa, Xf = np.asarray(Xs[-1], float), np.asarray((cierra or Xs)[-1], float)
    corre = CORRE + sale(Xf)
    Wfin = en_mundo(corrido(Xf, corre, *partes(Xf), n))
    largo_fin = largo_con_comba(seno, w, Wfin[0], llega(Wfin), FLOJA)
    X, lineas = [], []
    for i, Q in enumerate(Xs):
        W = en_mundo(Q)
        X.append(W)
        lineas.append(linea(seno, w, W[0], llega(W), largo_fin + corre))
    a, b = partes(Xa)
    for k in range(1, correr + 1):
        s = CORRE * P.suave(k / correr)
        W = en_mundo(corrido(Xa, s, a, b, n))
        X.append(W)
        lineas.append(linea(seno, w, W[0], llega(W), largo_fin + corre - s))
    fases["correr"] = (fases["paso 4"][1], len(X) - 1)

    # El nudo se cierra: lo que sale de él a la línea lo corre, y la línea sigue con su comba.
    for Q in cierra:
        s = CORRE + sale(Q)
        W = en_mundo(corrido(Q, s, *partes(Q), n))
        X.append(W)
        lineas.append(linea(seno, w, W[0], llega(W), largo_fin + corre - s))

    # Tensar y el viento, con el motor, en nodos cada H_MOTOR; se dibuja cada h.
    W = X[-1]
    # El motor mueve solo la línea: el nudo de la anilla queda quieto.
    L0 = P.remuestrear(lineas[-1], H_MOTOR)
    L0[-1] = W[0]
    tensas, med_t = tensar_quieta(L0, VIENTO_COMBA, TENSAR, ASIENTA)
    lineas += tensas
    X += [W] * len(tensas)
    fases["tensar"] = (fases["correr"][1], len(X) - 1)
    T = max(med_t["tension"], 0.5)
    v = al_viento(tensas[-1], campo(), VIENTO_S, tension=T,
                  fijos=list(range(QUIETOS)) + list(range(len(L0) - QUIETOS, len(L0))))
    lineas += v.X[1:]
    X += [W] * (len(v.X) - 1)
    fases["viento"] = (fases["tensar"][1], len(X) - 1)
    F = len(X)
    lineas = [P.remuestrear(P.unir(seno, np.asarray(q, float)), h) for q in lineas]
    n_l = max(len(q) for q in lineas) + 2
    pos = np.full((F, n_l, 3), np.nan)
    for f, q in enumerate(lineas):
        pos[f, :len(q)] = q[:n_l]
    cuerdas = {"linea": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("linea", False), ("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "corre": round(corre, 2), "cierra": round(sale(Xf), 2), "tensar": med_t, "viento": v.medidas,
               "comba_floja": FLOJA, "comba_tensa": round(_comba_de(tensas[-1]), 2),
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, list(fallas) + con_quiebre + [f"viento: {x}" for x in v.fallas], medidas,
                    cuerdas=cuerdas, datos={"seno": seno.tolist()})


def centro_del_nudo(X, pie) -> np.ndarray:
    """El centro del tensor en la cuerda X: el de sus nodos que tocan otra parte de ella, sin contar los de la estaca."""
    X = np.asarray(X, float)
    i = np.arange(len(X))
    D = np.linalg.norm(X[:, None] - X[None], axis=2)
    D[np.abs(i[:, None] - i[None]) < 20] = np.inf
    return X[(D.min(axis=1) < 1.3) & (np.linalg.norm(X - np.asarray(pie, float), axis=1) > 4.0)].mean(axis=0)


def siguiendo(X: list, desde: int, toma: dict, pie) -> np.ndarray:
    """La cámara (posición y mira) de cada cuadro de la escena para la toma de cerca, desde el cuadro `desde`: la de
    `toma`, con el nudo en el medio, que va con él cuando corre. Quieta, en el horizontal él queda en el borde y en el vertical se sale."""
    from scipy.ndimage import gaussian_filter1d
    K, hechos = [], {}
    for W in X[desde:]:
        if id(W) not in hechos:
            hechos[id(W)] = centro_del_nudo(W, pie)
        K.append(hechos[id(W)])
    mira = gaussian_filter1d(np.asarray(K), SIGUE * P.FPS, axis=0, mode="nearest")
    out = np.hstack([mira + np.asarray(toma["pos"], float) - np.asarray(toma["target"], float), mira])
    return np.vstack([np.repeat(out[:1], desde, axis=0), out])


def _comba_de(L) -> float:
    from .tensar import comba
    return comba(L)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del tensor ajustable con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import planos as PL
    from .puntas import en_la_anilla
    l = L.lugar("tienda")
    p = next(q for nombre, slug, q in l.nudos if slug == "tensor-ajustable")
    v = next(v for v in p["vientos"] if v["nombre"] == VIENTO)
    an = l.objeto(v["anilla"])
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    # El firme llega por +x en la ficha, como la copia del lugar: se decide con el apretado, para todos los cuadros.
    al_reves = Xs[-1][0, 0] < Xs[-1][-1, 0]
    Xs = [np.asarray(x, float)[::-1] if al_reves else np.asarray(x, float) for x in Xs]
    estaca = l.objeto(v["estaca"]).datos
    _, M = L._en_la_estaca(Xs[-1], estaca, an.datos["centro"])
    e = armar(Xs, fases, fallas, M, en_la_anilla(an), an.datos["tira"], h, aviso=aviso)
    # La toma de cerca va con el nudo cuando la mano tensa la línea (Gabriel, 22 dic).
    e.datos["sigue"] = {"tensor-cerca": siguiendo(e.X, e.fases["tensar"][0], PL.tomas(l, None, 16 / 9)["tensor-cerca"],
                                                  estaca["pie"])}
    return e
