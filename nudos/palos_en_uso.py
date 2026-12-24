"""El uso del error en los amarres sobre palos paralelos: el redondo (dos palos) y el trípode (tres). Lo mismo que `fallas.empujar` en los de cruz, con
la misma cuerda, las mismas dos puntas sostenidas y la misma tensión en lo atado; cambia lo que se le hace a los palos.

- **El redondo** (`tirar_a_lo_largo`): una mano tira a lo largo del palo de atrás, que se corre y gira sobre sí mismo. El de delante, el del
  ballestrinque del comienzo y el del cierre, queda quieto.
- **El trípode** (`abrir_las_patas`): acostado, como se amarra, una mano levanta el pie de la pata del medio. Con el amarre flojo se abre y resbala; con el
  bien hecho no resbala. Se muestra `en_la_mesa`. Parado no servía: la pata resbala hacia su pie, el amarre no baja y dos pies quedaban en el aire (24 dic).
- **El diagonal** (BIEN_QUIETO), que va en palos cruzados: solo el flojo se usa, con `fallas.empujar`, después de dejarlo asentarse; el bien hecho se ve
  quieto. En el motor también cede un poco (con 20 N, 3,7°; con 10 N, 2,4°), y atado con cuerda queda firme (Gabriel, 23 dic). Que se mueva el flojo y no
  el bien hecho no se presenta como la misma prueba: por eso no se le hace nada (Gabriel, 24 dic).

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import replace

import numpy as np

from . import fallas as F
from .fisica import cuerpos
from .fisica.atar import FPS
from .fisica.contacto import EPS_ROCE, cilindro
from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, comprobar, inercia_cilindro, mover
from .fisica.integrador import GRAVEDAD
from .fisica.usar import Mano

FLOJO_SE_CORRE, BIEN_SE_CORRE = 2.0, 0.2    # d: lo menos que se corre el palo con el amarre flojo y lo más, con el bien hecho
# El trípode, fijado antes de correrlo (23 dic). Con el amarre bien hecho, la pata no resbala y deja de abrirse; con el flojo, resbala.
# Había otro: que el amarre flojo bajara 1 d más que el bien hecho. No se cumplía (quedaba 4,5 d más alto) y se quitó porque ya no se muestra de pie.
RESBALA, NO_RESBALA = 0.5, 0.2      # d
AGUANTA, SE_DETIENE = 0.5, 1.0      # los últimos s del bien hecho, y los grados que se abre como mucho en ellos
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


def apoyado(p, M) -> np.ndarray:
    """La matriz que apoya en la mesa el trípode con la pata del medio en M: los pies de afuera se quedan donde están, la otra punta de la pata del medio
    no baja de la altura de los palos, y el amarre sube entre los dos. El motor mueve la pata sin mesa, y esa punta la atravesaría."""
    pie = np.array([-p.largo / 2, 0.0, p.zc])
    w = (np.asarray(M, float) @ (p.largo / 2, p.ys[1], p.zc, 1.0))[:3] - pie
    a = min(np.arctan2(w[2], w[0]), 0.0)
    T = np.eye(4)
    T[:3, :3] = [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]
    T[:3, 3] = pie - T[:3, :3] @ pie
    return T


def en_la_mesa(u, anfitrion):
    """El uso del trípode, `apoyado` en cada cuadro: se mueven los tres palos."""
    p = _palos(anfitrion)
    medio = np.asarray(u.movimientos["palo-2"], float)
    T = np.array([apoyado(p, M) for M in medio])
    lleva = lambda i, P: np.asarray(P, float) @ T[i][:3, :3].T + T[i][:3, 3]   # noqa: E731
    return replace(u, X=[lleva(i, x) for i, x in enumerate(u.X)], manos=[[m if m is None else lleva(i, m) for m in ms] for i, ms in enumerate(u.manos)],
                   movimientos={"palo-1": T, "palo-2": T @ medio, "palo-3": T})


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


def bien_hecho(modelo) -> np.ndarray:
    """La cuerda del nudo bien hecho: la del último paso del video, y no la del apretado, como en el cuadrado. Son casi iguales, pero el apretado saca el
    chicote hacia la mano, y el flojo sale del mismo paso: con el chicote en otro lugar, esa parecía la diferencia (la gestora, 24 dic)."""
    from .animar import cuerda_visible, poses_atado
    pose = poses_atado(modelo)[-1]
    return cuerda_visible(pose.X, pose.h, getattr(pose, "visible", None))[0]


def quieto(X, mal):
    """El nudo bien hecho X sin usarlo, DURA_QUIETO s. Los cuerpos que mueve `mal` van en su lugar."""
    from .fisica.usar import Usado
    n = round(DURA_QUIETO * FPS) + 1
    return Usado([X] * n, [[]] * n, None, {"quieto": (0, n - 1)}, [], {"termina": "quieto", "cuadros": n, "segundos": DURA_QUIETO}, [],
                 {nombre: np.tile(np.eye(4), (n, 1, 1)) for nombre in mal.movimientos})


@contextmanager
def con_su_forma():
    """Mientras dura, la cuerda conserva la forma con que se ató. El motor se la quita en `atar.ENDEREZAR` s, y es para la cuerda que se suelta: en un amarre,
    las vueltas de arriba se arqueaban al empezar el uso, también en el bien hecho, que se veía flojo. Va solo en el bien hecho; el flojo sigue con la regla de
    siempre, que lo muestra flojo (la gestora, 24 dic, a confirmar por Gabriel). Los dos no llevan la misma regla, pero lo que se afirma se cumple con las dos:
    el palo del redondo corre 8 d flojo y 0,1 bien hecho, y la pata del trípode resbala 6,5 a 6,8 d y 0,1. No es un argumento de `mover` porque cambiar
    `fisica/cuerpos.py` vence lo atado."""
    antes = cuerpos.ENDEREZAR
    cuerpos.ENDEREZAR = math.inf
    try:
        yield
    finally:
        cuerpos.ENDEREZAR = antes


def falla_del_redondo(bien, flojo, anfitrion):
    """`tirar_a_lo_largo` con el amarre bien hecho y con el flojo: (bien, flojo)."""
    with con_su_forma():
        ub = tirar_a_lo_largo(bien, anfitrion, tension=F.TENSION_AMARRE)
    um = tirar_a_lo_largo(flojo, anfitrion)
    if ub.medidas["corre_max"] > BIEN_SE_CORRE:
        ub.fallas.append(f"bien hecho, el palo se corre con el tirón ({ub.medidas})")
    if um.medidas["corre_max"] < FLOJO_SE_CORRE:
        um.fallas.append(f"flojo, el palo no se corre ({um.medidas}): la falla no se ve")
    return ub, um


def falla_del_tripode(bien, flojo, anfitrion):
    """`abrir_las_patas` con el amarre bien hecho y con el flojo, los dos `en_la_mesa`: (bien, flojo)."""
    with con_su_forma():
        ub = en_la_mesa(abrir_las_patas(bien, anfitrion, tension=F.TENSION_AMARRE), anfitrion)
    um = en_la_mesa(abrir_las_patas(flojo, anfitrion), anfitrion)
    if ub.medidas["resbala_max"] > NO_RESBALA or ub.medidas["sigue"] > SE_DETIENE:
        ub.fallas.append(f"bien hecho, el trípode no aguanta ({ub.medidas})")
    if um.medidas["resbala_max"] < RESBALA:
        um.fallas.append(f"flojo, la pata no resbala ({um.medidas}): la falla no se ve")
    return ub, um


def falla(spec, modelo, terminado, visible=None):
    """El uso del error con los dos nudos: (bien, mal). Como `fallas.falla`."""
    from .animar import cuerda_visible
    mal = np.asarray(terminado, float)
    if visible is not None:
        mal = cuerda_visible(mal, float(np.linalg.norm(np.diff(mal, axis=0), axis=1).mean()), visible)[0]
    if bien_quieto(spec):
        um = empujar_asentado(mal, spec.anfitrion, BIEN_QUIETO[spec.slug])
        return quieto(bien_hecho(modelo), um), um
    return {2: falla_del_redondo, 3: falla_del_tripode}[spec.anfitrion.cantidad](bien_hecho(modelo), mal, spec.anfitrion)


def cuerpos_de(spec) -> list[dict]:
    """Los palos, para dibujarlos en el uso, como `fallas.cuerpos_de`: «palo-1» es el de delante. Los cruzados son los de allá."""
    if spec.anfitrion.tipo != "palos":
        return F.cuerpos_de(spec)
    p = _palos(spec.anfitrion)
    return [{"nombre": f"palo-{i + 1}", "a": [-p.largo / 2, y, p.zc], "b": [p.largo / 2, y, p.zc], "r": p.radio} for i, y in enumerate(p.ys)]
