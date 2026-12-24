"""El uso del error en los amarres sobre palos paralelos: el redondo (dos palos) y el trípode (tres). Lo mismo que `fallas.empujar` en los de cruz, con
la misma cuerda, las mismas dos puntas sostenidas y la misma tensión en lo atado; cambia lo que se le hace a los palos.

- **El redondo** (`tirar_a_lo_largo`): una mano tira a lo largo del palo de atrás, que se corre y gira sobre sí mismo. El de delante, el del
  ballestrinque del comienzo y el del cierre, queda quieto.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math

import numpy as np

from . import fallas as F
from .fisica.atar import FPS
from .fisica.contacto import EPS_ROCE, cilindro
from .fisica.cuerpos import ARRANCA, Cuerpo, Empuje, comprobar, inercia_cilindro, mover
from .fisica.integrador import GRAVEDAD
from .fisica.usar import Mano

FLOJO_SE_CORRE, BIEN_SE_CORRE = 2.0, 0.2    # d: lo menos que se corre el palo con el amarre flojo y lo más, con el bien hecho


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


def abrir_las_patas(X, anfitrion, tension: float = 0.0, maximo: float = F.TOTAL_EMPUJE, registro=None, recorrido: float = 16.0, fuerza: float = F.FUERZA_EMPUJE):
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
    medidas = {"abre": round(float(abre[-1] - abre[0]), 1), "abre_max": round(float(np.abs(abre - abre[0]).max()), 1), "resbala_max": round(float(np.abs(resbala - resbala[0]).max()), 2)}
    q = lambda s: min(len(m.X) - 1, round(s * FPS))   # noqa: E731
    return F._usado(m, c, "palo-2", {"quieto": (0, q(F.EMPUJA[0])), "empujar": (q(F.EMPUJA[0]), len(m.X) - 1)}, medidas, comprobar(m, [c], quietos))


# --------------------------------------------------------------------------
# Lo que piden el video y prueba-falla, como en `fallas`
# --------------------------------------------------------------------------
def va_aqui(spec) -> bool:
    """Si el uso del error de la especificación es de este módulo: un amarre sobre palos paralelos."""
    return spec.anfitrion is not None and spec.anfitrion.tipo == "palos"


def falla_del_redondo(bien, flojo, anfitrion):
    """`tirar_a_lo_largo` con el amarre bien hecho y con el flojo: (bien, flojo)."""
    ub, um = tirar_a_lo_largo(bien, anfitrion, tension=F.TENSION_AMARRE), tirar_a_lo_largo(flojo, anfitrion)
    if ub.medidas["corre_max"] > BIEN_SE_CORRE:
        ub.fallas.append(f"bien hecho, el palo se corre con el tirón ({ub.medidas})")
    if um.medidas["corre_max"] < FLOJO_SE_CORRE:
        um.fallas.append(f"flojo, el palo no se corre ({um.medidas}): la falla no se ve")
    return ub, um


def falla(spec, modelo, terminado, visible=None):
    """El uso del error con los dos nudos: (bien, mal). Como `fallas.falla`."""
    from .animar import cuerda_visible
    mal = np.asarray(terminado, float)
    if visible is not None:
        mal = cuerda_visible(mal, float(np.linalg.norm(np.diff(mal, axis=0), axis=1).mean()), visible)[0]
    return {2: falla_del_redondo}[spec.anfitrion.cantidad](F.bien_hecho(spec, modelo), mal, spec.anfitrion)


def cuerpos_de(spec) -> list[dict]:
    """Los palos, para dibujarlos en el uso, como `fallas.cuerpos_de`: «palo-1» es el de delante."""
    p = _palos(spec.anfitrion)
    return [{"nombre": f"palo-{i + 1}", "a": [-p.largo / 2, y, p.zc], "b": [p.largo / 2, y, p.zc], "r": p.radio} for i, y in enumerate(p.ys)]
