"""«En la práctica» del ocho: el tope de la driza, que se traba en la roldana (`driza-en-la-roldana`).

En el asta (`lugares.asta`), la punta de la driza cuelga de la vuelta de cornamusa con el ocho (Gabriel, 9 dic).
Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** del ocho, donde está su copia del lugar, junto a la cornamusa: su firme sube a la cornamusa y su
   chicote cuelga.
2. **Correr** (pieza 5, la cuerda corre por una guía): la driza se suelta de la cornamusa (`SOLTAR`) y la punta
   cuelga derecha, por delante de ella; la bandera baja y la driza corre por su camino: sube por el asta, pasa por la
   garganta de la roldana y baja por el otro lado. El ocho sube con ella hasta que topa en la caja de la roldana.
3. **El tirón:** la bandera rebota, la driza afloja `REBOTE` d y vuelve a tirar: el ocho topa otra vez y se queda.

La driza es una sola cuerda y no se estira: cada punto suyo avanza lo mismo por el camino. La pieza: la driza de la
aguja a la punta (la parte que corre, con el ocho) en `X`; la de la bandera (de la cola del destorcedor de abajo a la
aguja), que baja con la bandera sin cambiar de forma, en `cuerdas["bandera"]`; y la bandera con sus destorcedores y
ojales, en `movimientos`. El ocho, ya apretado, va entero como un cuerpo por el camino.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "driza-en-la-roldana"
Z = np.array([0.0, 0.0, 1.0])
SOLTAR = 1.0            # s: la driza sale de la cornamusa (la punta cae unos 70 d)
ENTRA = 6               # cuadros en que la punta pasa de como cuelga atada a como cuelga suelta
DOBLA = 1.5             # d: el radio con que dobla la driza suelta donde sale (sobre un cuerno de la cornamusa)
LADEA = 0.35            # lo que baja de lado la driza suelta hasta quedar por delante de la cornamusa
JUNTA = 12              # nodos de la driza que se redondean donde llega al firme del ocho, mientras se ata
LIBRE_X = 10.0          # d: la punta suelta cuelga a esto del eje del asta, por delante de la cornamusa
BAJA_K2 = 15.0          # d: bajo la última vuelta de la driza a los amarres, la punta suelta ya cuelga derecha
ACELERA = 1.0           # s: lo que tarda la bandera en tomar su velocidad
VEL = 110.0             # d/s: la bandera que baja (88 cm por segundo)
NUCLEO_R = 2.5          # d: del centro del ocho a donde empieza su firme
REDONDEA = 12           # nodos del firme, antes del ocho, en que se reparte lo que dobla al entrar al nudo
TOPA = 0.5              # d: el ocho topa en la caja de la roldana con su orilla (el radio de la cuerda)
REBOTE = 3.0            # d: lo que la driza afloja cuando la bandera rebota
REBOTE_S = 0.22         # s: lo que dura el rebote
QUIETO = 0.8            # s: trabado, al final
SE_MUEVEN = ("destorcedor", "destorcedor-abajo", "bandera", "ojal-bandera-arriba", "ojal-bandera-abajo")


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def marco_del_ocho(core, en) -> np.ndarray:
    """La matriz que lleva el ocho de la ficha (su firme llega por −x) al asta: su firme sube, su cara mira hacia −x
    (fuera del asta) y su centro `core` queda en `en`."""
    R = np.column_stack([[0.0, 0.0, -1.0], [0.0, -1.0, 0.0], [-1.0, 0.0, 0.0]])
    return P.matriz(R, np.asarray(en, float) - R @ np.asarray(core, float))


def _arco(p, t0, t1, radio: float, lado=None, paso: float = 0.05) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """La cuerda que sale de p con la dirección t0 y dobla, con `radio`, hasta ir hacia t1 (si t0 y t1 son opuestas,
    dobla hacia `lado`). Da sus puntos, su punta y su dirección al final (t1)."""
    t0, t1 = (np.asarray(v, float) / np.linalg.norm(v) for v in (t0, t1))
    ang = float(np.arccos(np.clip(t0 @ t1, -1.0, 1.0)))
    if ang < 1e-6:
        return np.asarray(p, float)[None], np.asarray(p, float), t1
    gira = t1 - (t1 @ t0) * t0
    if np.linalg.norm(gira) < 1e-6:
        gira = np.asarray(lado, float) - (np.asarray(lado, float) @ t0) * t0
    gira = gira / np.linalg.norm(gira)
    phi = np.linspace(0.0, ang, max(2, int(np.ceil(radio * ang / paso)) + 1))
    C = np.asarray(p, float) + radio * (np.sin(phi)[:, None] * t0 + (1 - np.cos(phi))[:, None] * gira)
    return C, C[-1], t1


def colgada(F, tF, destino) -> np.ndarray:
    """La driza que cuelga suelta desde F (por donde sale, con la dirección tF): dobla con radio `DOBLA` hasta bajar
    un poco de lado, hacia la vertical de `destino`; al llegar a ella, dobla otra vez y baja derecha, hasta bajo la
    tierra. (`puesto.curva` deja una punta cuando la cuerda sale hacia arriba y tiene que bajar.)"""
    F, destino = np.asarray(F, float), np.asarray(destino, float)
    lado = destino - F
    lado[2] = 0.0
    lejos = float(np.linalg.norm(lado))
    lado = lado / lejos if lejos > 1e-6 else np.array([-1.0, 0.0, 0.0])
    t1 = -Z + (LADEA * lado if lejos > 2 * DOBLA else 0.0)
    t1 = t1 / np.linalg.norm(t1)
    a1, p1, _ = _arco(F, tF, t1, DOBLA, lado)
    # Lo que falta de lado hasta la vertical de `destino`, sin lo que corre la segunda vuelta.
    falta = destino - p1
    falta[2] = 0.0
    sen = float(np.linalg.norm(np.cross(t1, -Z)))
    resto = float(np.linalg.norm(falta)) - DOBLA * (1 - float(t1 @ -Z))
    L1 = max(resto, 0.0) / sen if sen > 1e-6 else 0.0
    p2 = p1 + L1 * t1
    a2, p3, _ = _arco(p2, t1, -Z, DOBLA, lado)
    return P.unir(a1, np.linspace(p1, p2, max(2, int(L1 / 0.1) + 1)), a2, np.linspace(p3, p3 - 900.0 * Z, 900))


def camino(d: dict) -> np.ndarray:
    """El camino por donde corre la driza suelta, desde el nudo aguja: sube a la roldana, la rodea, baja por fuera de
    los amarres redondos y, bajo el último, cuelga derecha por delante de la cornamusa, hasta bajo la tierra."""
    baja = np.asarray(d["baja"], float)
    K2 = np.asarray(d["K2"], float)
    i = int(np.argmin(np.linalg.norm(baja - K2, axis=1)))
    t = (baja[i] - baja[i - 1]) / np.linalg.norm(baja[i] - baja[i - 1])
    return P.unir(d["sube"], d["vuelta"], baja[:i + 1], colgada(K2, t, [-LIBRE_X, K2[1], K2[2] - BAJA_K2]))


class Camino:
    """El camino G medido a lo largo (w, desde su principio). Antes de su principio sigue derecho hacia atrás."""

    def __init__(self, G):
        self.G = np.asarray(G, float)
        self.w = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(self.G, axis=0), axis=1))]
        self.t0 = (self.G[1] - self.G[0]) / np.linalg.norm(self.G[1] - self.G[0])

    def __call__(self, w) -> np.ndarray:
        w = np.atleast_1d(np.asarray(w, float))
        Q = np.column_stack([np.interp(w, self.w, self.G[:, k]) for k in range(3)])
        antes = w < 0
        Q[antes] = self.G[0] + w[antes, None] * self.t0
        return Q

    def tangente(self, w: float, paso: float = 1.0) -> np.ndarray:
        a, b = self([w - paso, w + paso])
        return (b - a) / np.linalg.norm(b - a)


def _giro(a, b) -> np.ndarray:
    """El giro más chico que lleva la dirección a a la b."""
    a, b = (np.asarray(v, float) / np.linalg.norm(v) for v in (a, b))
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def corrida(s_max: float) -> tuple[np.ndarray, int]:
    """Lo que corre la driza en cada cuadro, desde que sale de la cornamusa: acelera, corre y topa (el cuadro en que
    topa, el segundo de la tupla); rebota y topa otra vez, y se queda."""
    a = VEL / ACELERA
    s_a = 0.5 * a * ACELERA ** 2
    t_topa = (ACELERA + (s_max - s_a) / VEL) if s_max > s_a else (2 * s_max / a) ** 0.5
    n = _q(t_topa)
    t = np.arange(1, n + 1) / P.FPS
    s = np.where(t < ACELERA, 0.5 * a * t ** 2, s_a + VEL * (t - ACELERA))
    s = np.minimum(s, s_max)
    s[-1] = s_max
    r = np.arange(1, _q(2 * REBOTE_S + QUIETO) + 1) / P.FPS
    rebote = np.where(r < 2 * REBOTE_S, REBOTE * np.sin(np.pi * np.minimum(r / (2 * REBOTE_S), 1.0)), 0.0)
    return np.r_[s, s_max - rebote], n


def armar(Xs: list, fases: dict, fallas: list, d: dict, rol: dict, h: float, aviso=print) -> Escena33:
    """La escena con los cuadros del atado del ocho `Xs` (ya en el asta, del firme al chicote, con sus fases y fallas),
    las partes de la driza del lugar `d` (`lugares.partes_de_la_driza`) y la roldana `rol`. Los nodos, cada h."""
    Xs = [np.asarray(x, float) for x in Xs]
    W = Xs[-1]
    n_atado = len(Xs)
    C_ = np.asarray(d["cornamusa"], float)
    t_c = (C_[-1] - C_[-4]) / np.linalg.norm(C_[-1] - C_[-4])
    cuelga = P.curva(C_[-1], t_c, W[0], (W[3] - W[0]) / np.linalg.norm(W[3] - W[0]), mano=6.0, n=80)
    quieta = P.remuestrear(P.unir(d["sube"], d["vuelta"], d["baja"], C_, cuelga), h)
    quieta[-1] = W[0]
    quieta = quieta[:-1]
    n_q = len(quieta)
    # Mientras se ata, el firme del ocho cambia de dirección donde llega la driza: la junta se redondea.
    X = [P.redondear(np.vstack([quieta, x]), n_q - JUNTA, n_q + 2) for x in Xs]

    # Lo que mide cada nodo desde la aguja (la cuerda no se estira) y el camino de la driza suelta.
    Xf = X[-1]
    q = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Xf, axis=0), axis=1))]
    G = Camino(camino(d))
    # El ocho va entero, como un cuerpo, desde donde su firme entra al nudo (j, lo alto del nudo); el firme corre por
    # el camino. Lo que dobla el firme al entrar al nudo se reparte en los `REDONDEA` nodos de antes.
    from ..lugares import nucleo
    core = nucleo(W)
    j = int(np.argmax(np.linalg.norm(W - core, axis=1) < NUCLEO_R))
    n_c = n_q + j
    q_top = q[n_c]
    ocho = W[j:] - W[j]
    abajo = (W[j] - W[j - 3]) / np.linalg.norm(W[j] - W[j - 3])

    def junto(Q, H: Camino, f: float) -> np.ndarray:
        R = _giro(abajo, H.tangente(q_top - f))
        return P.redondear(np.vstack([Q, H(q_top - f)[0] + ocho @ R.T]), n_c - REDONDEA, n_c + 2)

    def en(s: float) -> np.ndarray:
        return junto(G(q[:n_c] - s), G, s)

    # Hasta dónde corre: el ocho topa en la caja de la roldana con su orilla.
    S = np.asarray(rol["centro"], float)
    caja = float(rol["radio"]) + float(rol["sale"]) + TOPA
    i_v = int(np.argmin(np.linalg.norm(G.G - np.asarray(d["adentro"], float), axis=1)))
    w = np.arange(G.w[i_v], G.w[i_v] + 30.0, 0.02)
    w_c = float(w[int(np.argmax(np.linalg.norm(G(w) - S, axis=1) >= caja))])
    s_max = q_top - w_c

    # Sale de la cornamusa como la saca una mano: de la última vuelta a la primera. Lo que ya salió cuelga derecho por
    # delante de ella, desde donde sale; ese punto sube por la cuerda atada, de la punta de la vuelta de cornamusa
    # hasta la última vuelta de la driza a los amarres (K2), y la punta se aparta de la cornamusa poco a poco.
    K2 = np.asarray(d["K2"], float)
    A = Camino(Xf[:n_c + 1])
    q_K2 = q[int(np.argmin(np.linalg.norm(Xf[:n_q] - K2, axis=1)))]
    q_C = q[int(np.argmin(np.linalg.norm(Xf[:n_q] - C_[-1], axis=1)))]

    def colgando(f: float, g: float) -> np.ndarray:
        F = A(f)[0]
        H = Camino(colgada(F, A.tangente(f), [(1 - g) * W[0, 0] - g * LIBRE_X, (1 - g) * W[0, 1] + g * F[1],
                                              F[2] - BAJA_K2]))
        Q = Xf[:n_c].copy()
        sale = q[:n_c] > f
        Q[sale] = H(q[:n_c][sale] - f)
        return junto(Q, H, f)

    n_s = _q(SOLTAR)
    for k in range(1, n_s + 1):
        g = float(P.suave(k / n_s))
        b = min(1.0, k / ENTRA)
        X.append((1 - b) * Xf + b * colgando(q_C + (q_K2 - q_C) * g, g))
    soltar = len(X) - 1
    s, n_topa = corrida(s_max)
    for sk in s:
        X.append(en(float(sk)))
    F = len(X)
    fases = dict(fases)
    fases["correr"] = (n_atado - 1, soltar + n_topa)
    fases["tiron"] = (soltar + n_topa, F - 1)
    corre = np.r_[np.zeros(soltar + 1), s]

    # La bandera y lo que la lleva bajan lo que corre la driza, por la pasada de afuera.
    bandera = P.remuestrear(P.unir(*(d[k] for k in ("cola", "ocho-abajo", "envuelve", "rabiza", "aguja"))), h)
    bandera[-1] = Xf[0]
    baja = -corre[:, None] * G.t0
    pos = bandera[None] + baja[:, None]
    mov = np.repeat(np.eye(4)[None], F, axis=0)
    mov[:, :3, 3] = baja
    cuerdas = {"bandera": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("bandera", False), ("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado, "corre": round(s_max, 1),
               "topa_en": round(float(np.linalg.norm(en(s_max)[n_c] - S)), 2),
               "segundos_corriendo": round(n_topa / P.FPS, 2),
               "lo_mas_bajo_de_la_bandera": round(float(np.nanmin(pos[-1][:, 2])), 1),
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, cuerdas=cuerdas,
                    movimientos={k: mov for k in SE_MUEVEN})


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del ocho con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    l = L.lugar("asta")
    p = next(q for nombre, slug, q in l.nudos if nombre == "driza")
    d = L.partes_de_la_driza("vuelta-de-cornamusa", p, l, aviso)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    # El firme es la punta que no se mueve mientras se ata.
    if np.ptp(np.array([x[0] for x in Xs]), axis=0).max() > np.ptp(np.array([x[-1] for x in Xs]), axis=0).max():
        Xs = [np.asarray(x, float)[::-1] for x in Xs]
    M = marco_del_ocho(L.nucleo(Xs[-1]), L.ocho_de_la_punta(l.objeto("cornamusa").datos))
    Xs = [P.en_el_mundo(M, x) for x in Xs]
    return armar(Xs, fases, fallas, d, l.objeto("roldana").datos, h, aviso=aviso)
