"""El uso del error en los amarres sobre palos paralelos: el redondo (dos palos) y el trípode (tres). Lo mismo que `fallas.empujar` en los de cruz, con
la misma cuerda, las mismas dos puntas sostenidas y la misma tensión en lo atado; cambia lo que se le hace a los palos.

- **El redondo** (`tirar_a_lo_largo`): una mano tira a lo largo del palo de atrás, que se corre y gira sobre sí mismo. El de delante, el del
  ballestrinque del comienzo y el del cierre, queda quieto.
- **El trípode** (`abrir_las_patas`): una mano empuja el pie de la pata del medio, como la olla empuja las patas hacia afuera. Se mueve acostado, desde
  las dos patas de afuera, y se muestra `parado`: en cada cuadro, las patas apoyadas en la mesa y el amarre arriba, que baja cuando se abren.
- **El diagonal** (BIEN_QUIETO), que va en palos cruzados: solo el flojo se usa, con `fallas.empujar`, después de dejarlo asentarse; el bien hecho se ve
  quieto. En el motor también cede un poco (con 20 N, 3,7°; con 10 N, 2,4°), y atado con cuerda queda firme (Gabriel, 23 dic). Que se mueva el flojo y no
  el bien hecho no se presenta como la misma prueba: por eso no se le hace nada (Gabriel, 24 dic).

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from . import fallas as F
from .fisica.atar import FPS
from .fisica.contacto import EPS_ROCE, cilindro
from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, comprobar, inercia_cilindro, mover
from .fisica.integrador import GRAVEDAD
from .fisica.usar import Mano

FLOJO_SE_CORRE, BIEN_SE_CORRE = 2.0, 0.2    # d: lo menos que se corre el palo con el amarre flojo y lo más, con el bien hecho
# El trípode, fijado antes de correrlo (23 dic). Con el amarre bien hecho, la pata no resbala y deja de abrirse; con el flojo, resbala y el trípode baja.
RESBALA, NO_RESBALA = 0.5, 0.2      # d
AGUANTA, SE_DETIENE = 0.5, 1.0      # los últimos s del bien hecho, y los grados que se abre como mucho en ellos
BAJA = 1.0                          # d: lo menos que baja el amarre flojo, comparado con el bien hecho
# Los amarres en que solo el flojo se mueve y el bien hecho va quieto, con los s que el flojo se asienta antes del empujón: con los 0,3 de `fallas.EMPUJA`
# su cuerda todavía se acomodaba y el palo giraba 10,9°; asentado gira 13,0° y se corre 1,01 d, y cumple los topes del cuadrado.
BIEN_QUIETO = {"amarre-diagonal": 2.0}
DURA_QUIETO = 1.0                   # s del bien hecho quieto; el video le suma su pausa del final


def _palos(anfitrion):
    from .anfitrion import Palos
    return Palos(anfitrion)


def un_palo(p, i: int, corre, gira, empujes=(), malla: float = F.MALLA_PALO) -> Cuerpo:
    """El palo i, con su peso de madera; la malla, solo hasta donde llega la cuerda."""
    c = (0.0, p.ys[i], p.zc)
    peso = F._peso(math.pi * p.radio ** 2 * p.largo)
    return Cuerpo(cilindro(c, (1, 0, 0), p.radio - F.ADENTRO, malla, lados=64, anillos=41), peso,
                  inercia_cilindro(peso * F.D / GRAVEDAD, p.radio, p.largo, 0), c, corre=corre, gira=gira, empujes=empujes, freno=0.05)


def tensos(X, p, tension: float) -> np.ndarray:
    """Como `fallas.tensos`, con lo que está junto a cualquiera de los palos paralelos."""
    from .fisica.materiales import CUERDA_8MM
    X = np.asarray(X, float)
    m = (X[1:] + X[:-1]) / 2
    a_madera = np.min([np.hypot(m[:, 1] - y, m[:, 2] - p.zc) for y in p.ys], axis=0) - p.radio
    return np.linalg.norm(np.diff(X, axis=0), axis=1) / (1.0 + tension * ((a_madera < F.ATADO_CERCA) & (np.abs(m[:, 0]) < F.ATADO_HASTA)) / CUERDA_8MM.EA)


def puntas(X) -> list[Mano]:
    """Las dos puntas de la cuerda quedan donde están."""
    n = len(X)
    return [Mano(np.arange(2), (0, 0, 1), 0.0, 1e4, 0.0), Mano(np.arange(n - 2, n), (0, 0, 1), 0.0, 1e4, 0.0)]


def tirar_a_lo_largo(X, anfitrion, tension: float = 0.0, maximo: float = F.TOTAL_EMPUJE, registro=None):
    X, p = np.asarray(X, float), _palos(anfitrion)
    e = Empuje((0.9 * p.largo / 2, p.ys[1], p.zc), (1.0, 0.0, 0.0), F.VEL_EMPUJE, F.FUERZA_EMPUJE, recorrido=F.RECORRIDO_EMPUJE, desde=F.EMPUJA[0], hasta=F.EMPUJA[1])
    c = un_palo(p, 1, [(1.0, 0.0, 0.0)], [(1.0, 0.0, 0.0)], [e])
    quieto = [cilindro((0.0, p.ys[0], p.zc), (1, 0, 0), p.radio - F.ADENTRO, p.largo, lados=64, anillos=41)]
    m = mover(X, [c], round(maximo * FPS), manos=puntas(X), quietos=quieto, mesa=0.0, fuerza=F.FUERZA_CONTACTO, eps_roce=EPS_ROCE,
              largos=tensos(X, p, tension), registro=registro, arranca=ARRANCA)
    M = np.asarray(m.matrices[0], float); k = min(len(M) - 1, round(F.EMPUJA[0] * FPS))
    corre, gira = M[k:, 0, 3] - M[k, 0, 3], np.degrees(np.unwrap(np.arctan2(M[k:, 2, 1], M[k:, 1, 1])))
    medidas = {"corre_max": round(float(np.abs(corre).max()), 2), "corre": round(float(corre[-1]), 2), "gira_max": round(float(np.abs(gira - gira[0]).max()), 1)}
    q = lambda s: min(len(m.X) - 1, round(s * FPS))   # noqa: E731
    fases = {"quieto": (0, q(F.EMPUJA[0])), "empujar": (q(F.EMPUJA[0]), q(F.EMPUJA[1])), "soltar": (q(F.EMPUJA[1]), len(m.X) - 1)}
    return F._usado(m, c, "palo-2", fases, medidas, comprobar(m, [c], quieto, mesa=0.0))


def abrir_las_patas(X, anfitrion, tension: float = 0.0, maximo: float = F.TOTAL_EMPUJE, registro=None, recorrido: float = 16.0,
                    fuerza: float = F.FUERZA_EMPUJE):
    """El trípode, visto desde los dos palos de afuera, que se abren juntos hacia un lado: la pata del medio se abre hacia el otro, alrededor del
    amarre, y puede resbalar a lo largo y de costado. La mano empuja su pie, como la olla empuja las patas hacia afuera."""
    X, p = np.asarray(X, float), _palos(anfitrion)
    e = Empuje((-0.9 * p.largo / 2, p.ys[1], p.zc), (0.0, 0.0, 1.0), F.VEL_EMPUJE, fuerza, recorrido=recorrido, desde=F.EMPUJA[0])
    c = un_palo(p, 1, [(1.0, 0.0, 0.0), (0.0, 0.0, 1.0)], [(0.0, 1.0, 0.0)], [e])
    quietos = [cilindro((0.0, p.ys[i], p.zc), (1, 0, 0), p.radio - F.ADENTRO, p.largo, lados=64, anillos=41) for i in (0, 2)]
    m = mover(X, [c], round(maximo * FPS), manos=puntas(X), quietos=quietos, mesa=None, fuerza=F.FUERZA_CONTACTO, eps_roce=EPS_ROCE,
              largos=tensos(X, p, tension), registro=registro, arranca=ARRANCA)
    M = np.asarray(m.matrices[0], float); k = min(len(M) - 1, round(F.EMPUJA[0] * FPS)); O = np.array([0.0, p.ys[1], p.zc, 1.0])
    abre, donde = np.degrees(np.unwrap(np.arctan2(M[k:, 2, 0], M[k:, 0, 0]))), M[k:] @ O
    resbala = np.einsum("ij,ij->i", donde[:, :3] - O[:3], M[k:, :3, 0])
    medidas = {"abre": round(float(abre[-1] - abre[0]), 1), "abre_max": round(float(np.abs(abre - abre[0]).max()), 1),
               "sigue": round(float(np.ptp(abre[-round(AGUANTA * FPS) - 1:])), 1), "resbala_max": round(float(np.abs(resbala - resbala[0]).max()), 2)}
    q = lambda s: min(len(m.X) - 1, round(s * FPS))   # noqa: E731
    return F._usado(m, c, "palo-2", {"quieto": (0, q(F.EMPUJA[0])), "empujar": (q(F.EMPUJA[0]), len(m.X) - 1)}, medidas, comprobar(m, [c], quietos))


def de_pie(p, M) -> np.ndarray:
    """La matriz que para el trípode con la pata del medio en M: el amarre arriba, las patas de afuera hacia un lado, la del medio hacia el otro y los
    tres pies en la mesa. Las patas son las mitades de los palos hacia -x."""
    afuera, medio = np.array([1.0, 0.0, 0.0]), np.asarray(M, float)[:3, 0]
    arriba = (afuera + medio) / np.linalg.norm(afuera + medio)
    fondo = np.array([0.0, 1.0, 0.0])
    fondo = fondo - arriba * (fondo @ arriba)
    fondo /= np.linalg.norm(fondo)
    G = np.array([np.cross(fondo, arriba), fondo, arriba])
    pie = lambda c, d: G @ (np.asarray(c, float)[:3] - p.largo / 2 * d)   # noqa: E731
    pies = [pie((0.0, p.ys[0], p.zc), afuera), pie(np.asarray(M, float) @ (0.0, p.ys[1], p.zc, 1.0), medio)]
    amarre = G @ np.array([0.0, p.ys[1], p.zc])
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = G, [-amarre[0], -amarre[1], p.radio - min(q[2] for q in pies)]
    return T


def parado(u, anfitrion):
    """El uso del trípode, `de_pie` en cada cuadro: se mueven los tres palos. `alto`: a qué altura queda el amarre al final."""
    p = _palos(anfitrion)
    medio = np.asarray(u.movimientos["palo-2"], float)
    T = np.array([de_pie(p, M) for M in medio])
    lleva = lambda i, P: np.asarray(P, float) @ T[i][:3, :3].T + T[i][:3, 3]   # noqa: E731
    alto = float((T[-1] @ (0.0, p.ys[1], p.zc, 1.0))[2])
    return replace(u, X=[lleva(i, x) for i, x in enumerate(u.X)], manos=[[m if m is None else lleva(i, m) for m in ms] for i, ms in enumerate(u.manos)],
                   movimientos={"palo-1": T, "palo-2": T @ medio, "palo-3": T}, medidas={**u.medidas, "alto": round(alto, 2)})


# --------------------------------------------------------------------------
# Lo que piden el video y prueba-falla, como en `fallas`
# --------------------------------------------------------------------------
def va_aqui(spec) -> bool:
    """Si el uso del error de la especificación es de este módulo: un amarre sobre palos paralelos, o con el bien hecho quieto."""
    return bien_quieto(spec) or spec.anfitrion is not None and spec.anfitrion.tipo == "palos"


def bien_quieto(spec) -> bool:
    """Si en el error de la especificación solo el nudo flojo se usa, y el bien hecho se ve quieto."""
    return spec.slug in BIEN_QUIETO


def empujar_asentado(X, anfitrion, espera: float):
    """`fallas.empujar` con el amarre flojo X, `espera` s después de soltarlo y no a los 0,3 de `fallas.EMPUJA`. Los cuadros empiezan lo mismo de antes del
    empujón que los del cuadrado: lo que se acomoda no se ve. No es un argumento de `empujar` porque cambiar `fallas.py` vence el error del cuadrado."""
    antes, mas = F.EMPUJA, espera - F.EMPUJA[0]
    F.EMPUJA = (espera, antes[1] + mas)
    try:
        u = F.empujar(X, anfitrion, maximo=F.TOTAL_EMPUJE + mas)
    finally:
        F.EMPUJA = antes
    k = round(mas * FPS)
    if u.medidas["gira_max"] < F.FLOJO_GIRA or u.medidas["corre_max"] < F.FLOJO_CORRE:
        u.fallas.append(f"flojo, el palo no gira o no se corre ({u.medidas}): la falla no se ve")
    return replace(u, X=u.X[k:], manos=u.manos[k:], movimientos={n: M[k:] for n, M in u.movimientos.items()},
                   fases={n: (max(a - k, 0), b - k) for n, (a, b) in u.fases.items()},
                   medidas={**u.medidas, "espera": espera, "cuadros": len(u.X) - k, "segundos": round((len(u.X) - k - 1) / FPS, 2)})


def quieto(modelo, mal):
    """El nudo bien hecho sin usarlo, DURA_QUIETO s: la última pose del video, antes de apretar. El flojo sale del mismo paso, así que los dos llevan el
    chicote igual. Los cuerpos que mueve `mal` van en su lugar."""
    from .animar import cuerda_visible, poses_atado
    from .fisica.usar import Usado
    pose = poses_atado(modelo)[-1]
    X, n = cuerda_visible(pose.X, pose.h, getattr(pose, "visible", None))[0], round(DURA_QUIETO * FPS) + 1
    return Usado([X] * n, [[]] * n, None, {"quieto": (0, n - 1)}, [], {"termina": "quieto", "cuadros": n, "segundos": DURA_QUIETO}, [],
                 {nombre: np.tile(np.eye(4), (n, 1, 1)) for nombre in mal.movimientos})


def falla_del_redondo(bien, flojo, anfitrion):
    """`tirar_a_lo_largo` con el amarre bien hecho y con el flojo: (bien, flojo)."""
    ub, um = tirar_a_lo_largo(bien, anfitrion, tension=F.TENSION_AMARRE), tirar_a_lo_largo(flojo, anfitrion)
    if ub.medidas["corre_max"] > BIEN_SE_CORRE:
        ub.fallas.append(f"bien hecho, el palo se corre con el tirón ({ub.medidas})")
    if um.medidas["corre_max"] < FLOJO_SE_CORRE:
        um.fallas.append(f"flojo, el palo no se corre ({um.medidas}): la falla no se ve")
    return ub, um


def falla_del_tripode(bien, flojo, anfitrion):
    """`abrir_las_patas` con el amarre bien hecho y con el flojo, y los dos `parado`: (bien, flojo)."""
    ub, um = (parado(abrir_las_patas(X, anfitrion, tension=s), anfitrion) for X, s in ((bien, F.TENSION_AMARRE), (flojo, 0.0)))
    if ub.medidas["resbala_max"] > NO_RESBALA or ub.medidas["sigue"] > SE_DETIENE:
        ub.fallas.append(f"bien hecho, el trípode no aguanta ({ub.medidas})")
    if um.medidas["resbala_max"] < RESBALA or ub.medidas["alto"] - um.medidas["alto"] < BAJA:
        um.fallas.append(f"flojo, la pata no resbala o el trípode no baja ({um.medidas}): la falla no se ve")
    return ub, um


def falla(spec, modelo, terminado, visible=None):
    """El uso del error con los dos nudos: (bien, mal). Como `fallas.falla`."""
    from .animar import cuerda_visible
    mal = np.asarray(terminado, float)
    if visible is not None:
        mal = cuerda_visible(mal, float(np.linalg.norm(np.diff(mal, axis=0), axis=1).mean()), visible)[0]
    if bien_quieto(spec):
        um = empujar_asentado(mal, spec.anfitrion, BIEN_QUIETO[spec.slug])
        return quieto(modelo, um), um
    return {2: falla_del_redondo, 3: falla_del_tripode}[spec.anfitrion.cantidad](F.bien_hecho(spec, modelo), mal, spec.anfitrion)


def cuerpos_de(spec) -> list[dict]:
    """Los palos, para dibujarlos en el uso, como `fallas.cuerpos_de`: «palo-1» es el de delante. Los cruzados son los de allá."""
    if spec.anfitrion.tipo != "palos":
        return F.cuerpos_de(spec)
    p = _palos(spec.anfitrion)
    return [{"nombre": f"palo-{i + 1}", "a": [-p.largo / 2, y, p.zc], "b": [p.largo / 2, y, p.zc], "r": p.radio} for i, y in enumerate(p.ys)]
