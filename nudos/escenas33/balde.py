"""«En la práctica» del ballestrinque doble: el balde que cuelga del poste de la repisa (`balde-en-el-poste`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`):
1. **Los pasos,** en el poste 1 de la repisa, a `ALTO`: el atado del lugar, con el eje de la ficha hacia abajo y su cara
   hacia la cámara. El firme de la ficha termina a 13 d del nudo: aquí sigue suelto, junto al poste, hasta la tierra.
2. **Apretar:** una mano, fuera del cuadro, tira del firme hacia abajo, hacia donde va a colgar el balde.
3. **El balde colgado** (después de un corte): el firme va del nudo al asa, con una media llave y dos cotes. El balde es
   más ancho que lo que el nudo se aparta del poste, así que cuelga arrimado a él y la cuerda baja un poco inclinada.

Falta «llenar», con el motor; por eso todavía no está en `ESCENAS`.

La pieza: la cuerda del nudo en `X`, el firme en `cuerdas` («firme», del nudo hacia abajo) y, en `movimientos`, el balde
y su asa sobre su lugar.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "balde-en-el-poste"
ALTO = 100.0            # d: el nudo sobre la tierra, donde miran las tomas; con más, el lazo del paso 2 llega a la repisa
FONDO = 6.0             # d: el fondo del balde colgado, sobre la tierra
ARRIMADO = 0.1          # d: lo que queda entre el borde del balde y el poste
DOBLA = 5.0             # d: el radio con que el firme se aparta del poste
SUELTO = 20.0           # d: lo que queda del firme acostado en la tierra mientras se ata
RADIO_ASA = 0.5         # d: el poste de la ficha en el alambre del asa: el menor que la cuerda rodea sin quebrarse
QUIETO = 1.0            # s: el balde colgado, sin llenarse
H = 0.2                 # d: entre nodo y nodo del firme
Z = np.array([0.0, 0.0, 1.0])


def matriz(eje, zc: float, alto: float = ALTO) -> np.ndarray:
    """La del nudo en el poste parado en `eje` (en planta): el eje de la ficha hacia abajo, y su cara hacia +y."""
    R = np.column_stack([-Z, [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    return P.matriz(R, np.array([eje[0], eje[1], alto]) - zc * R[:, 2])


def firme_suelto(p, t, hacia) -> np.ndarray:
    """El firme desde el nudo (p, con su dirección t) hacia `hacia`, hasta la tierra, y acostado en ella."""
    A, q, d = P.arco(p, t, hacia, DOBLA)
    acostada = np.array([0.0, 1.0, 0.0])
    ang = math.acos(float(np.clip(d @ acostada, -1.0, 1.0)))
    # Lo que baja al doblar hasta quedar acostada: `DOBLA` · (1 − cos) del ángulo con la tierra.
    baja = DOBLA * (1.0 - math.cos(math.pi - ang if ang > math.pi / 2 else ang))
    s = max((q[2] - 0.5 - baja) / -d[2], 0.0)
    B, r, _ = P.arco(q + s * d, d, acostada, DOBLA)
    return P.unir(A, np.vstack([q, q + s * d]), B, np.vstack([r, r + SUELTO * acostada]))


def _asa(centro, oreja, arriba, radio: float):
    """El marco del asa: la matriz que lleva (oreja, hacia lo alto del asa, la normal) a su lugar."""
    o, u = np.asarray(oreja, float), np.asarray(arriba, float)
    return P.matriz(np.column_stack([o, u, np.cross(o, u)]), np.asarray(centro, float))


def colgado(p, t, eje, r: float, balde: dict, asa: dict) -> dict:
    """El balde colgado del firme que sale del nudo en p con la dirección t, arrimado al poste (en `eje`, de radio r):
    el firme hasta el chicote de su media llave en el asa, y las matrices del balde y del asa sobre su lugar."""
    from .puntas import CHICOTE, CHICOTE_DOBLA, FIRME, LLAVE, _desde, terminado
    p = np.asarray(p, float)
    en, z_oreja = np.asarray(balde["en"], float), float(balde["z_oreja"])
    ancho = max(q[0] for q in balde["perfil"])
    asa_p = np.asarray(asa["puntos"], float)
    R_asa = float(np.linalg.norm(asa_p[0] - asa_p[-1])) / 2
    oreja = np.array([1.0, 0.0, 0.0])
    fondo = np.array([p[0], eje[1] + r + ancho + ARRIMADO, FONDO])
    E = fondo + z_oreja * Z                              # el medio entre las orejas
    Y0, zc = terminado(LLAVE, RADIO_ASA)
    en_asa = float(Y0[Y0[:, 1] > 0.0][:, 0].mean())      # las vueltas, en lo más alto del asa: a un lado, el alambre baja
    Y0 = _desde(Y0, -(RADIO_ASA + FIRME)) - [en_asa, 0.0, zc]
    # Hacia dónde tira: el asa se alinea con la cuerda, y la cuerda sale del nudo doblando con `DOBLA`. El balde se corre
    # a lo largo de sus orejas hasta que la cuerda tira en el plano en que gira el asa.
    d = Z.copy()
    for _ in range(60):
        R = np.column_stack([oreja, -d, np.cross(oreja, -d)])
        q = P.arco(p, t, -d, DOBLA)[1]
        E[0] = q[0] - R[0, 2] * Y0[0, 2] - Y0[0, 0]
        v = q - (E + R[:, 2] * Y0[0, 2] + oreja * Y0[0, 0])
        d = v / np.linalg.norm(v)
    R = np.column_stack([oreja, -d, np.cross(oreja, -d)])
    A, q, _ = P.arco(p, t, -d, DOBLA)
    T = E + (R_asa + RADIO_ASA - float(asa["r"])) * d   # la cuerda toca el alambre por debajo, de donde tira
    Y = Y0 @ R.T + T
    B, c, _ = P.arco(Y[-1], P.salida(Y, len(Y) - 1, +1), -Z, CHICOTE_DOBLA, lado=-d)
    baja = c - np.linspace(0.0, CHICOTE, 60)[:, None] * Z
    firme = P.unir(A, np.vstack([q, Y[0]]), Y, B, baja)
    # Las matrices: de cómo están en su lugar a cómo cuelgan.
    o0 = np.asarray(balde["oreja"], float)
    E0 = en + z_oreja * Z
    alto0 = asa_p[len(asa_p) // 2] - E0
    M_asa = _asa(E, oreja, d, R_asa) @ np.linalg.inv(_asa(E0, o0, alto0 / np.linalg.norm(alto0), R_asa))
    M_balde = _asa(E, oreja, Z, R_asa) @ np.linalg.inv(_asa(E0, o0, Z, R_asa))
    return {"firme": firme, "balde": M_balde, "asa": M_asa, "hacia": -d,
            "inclina": math.degrees(math.acos(float(np.clip(d[2], -1.0, 1.0)))), "junta": float(np.linalg.norm(Y[0] - q))}


def armar(Xs, fases: dict, fallas: list, poste: dict, zc: float, balde: dict, asa: dict) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el poste, el balde y su asa del
    lugar (sus datos)."""
    eje = np.asarray(poste["en"], float)[:2]
    M = matriz(eje, zc)
    X = [P.en_el_mundo(M, x) for x in Xs]
    n_atado = len(X)
    a, b = fases["apretar"]
    fin = X[-1]
    col = colgado(fin[0], P.salida(fin, 0, -1), eje, float(poste["r"]), balde, asa)
    firmes, hecho = [], {}
    for k, W in enumerate(X):
        w = float(P.suave((k - a) / max(b - a, 1)))
        clave = (tuple(np.round(W[0], 6)), round(w, 6))
        if clave not in hecho:
            t = P.salida(W, 0, -1)
            hacia = (1 - w) * -Z + w * col["hacia"]
            hecho[clave] = P.remuestrear(firme_suelto(W[0], t, hacia / np.linalg.norm(hacia)), H)
        firmes.append(hecho[clave])
    atado = P.remuestrear(col["firme"], H)
    n_q = int(round(QUIETO * P.FPS))
    X += [fin] * n_q
    firmes += [atado] * n_q
    F, n = len(X), max(len(f) for f in firmes)
    pos = np.full((F, n, 3), np.nan)
    for k, f in enumerate(firmes):
        pos[k, :len(f)] = f
    fases = {**fases, "colgado": (n_atado, F - 1)}
    mov = {}
    for nombre in ("balde", "asa"):
        m = np.repeat(np.eye(4)[None], F, axis=0)
        m[n_atado:] = col[nombre]
        mov["balde" if nombre == "balde" else "balde-asa"] = m
    cuerdas = {"firme": {"desde": 0, "pos": pos}}
    con_quiebre, peor = P.quiebres(X, cuerdas, F, [("firme", True), ("X", False)], atado=n_atado)
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado,
               "inclina": round(col["inclina"], 1), "quiebres": peor}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, cuerdas, mov)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del balde con los tramos del atado de su lugar (`video.atar`)."""
    from .. import lugares as L
    from ..anfitrion import Poste
    l = L.lugar("cocina")
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar(Xs, fases, fallas, l.objeto("poste-repisa-1").datos, Poste(spec.anfitrion).zc,
                 l.objeto("balde").datos, l.objeto("balde-asa").datos)
