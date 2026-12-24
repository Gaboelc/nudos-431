"""El toldo del comedor con su cumbrera floja, que se tensa (la escena del tensor, `tensor_b`).

El motor ya tiene el toldo del as de guía puesto en su cumbrera tensa, y el viento (`toldo.py`, guardado con su «En la
práctica»). Aquí se parte de ese toldo tenso, justo antes del viento: la cuerda, la lona y las cuerdas de los lados, con
sus largos de reposo sacados de su forma y de la tensión que el motor midió. La cumbrera se alarga `cede` d junto al árbol
B, con el aire espeso, hasta que cuelga con el peso de la lona y queda quieta; y se acorta lo mismo, a la velocidad de la
mano que tira del chicote. Como el estado tenso es el del as de guía, el viento que sigue es el suyo.

Unidades: diámetros (8 mm), newtons y segundos, con la tierra en z = 0.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import puesto as P

CEDE = 8.0              # d: lo que la cumbrera floja mide de más (6,5 cm): el medio baja unos 45 d
AFLOJA_S, QUEDA_S = 2.0, 5.0    # s: lo que tarda en aflojarse y en quedar quieta; no se ven
ASIENTA_S = 1.0         # s: después de tensarla, hasta que se detiene
JUNTO_A_B = 60.0        # d: el pedazo de la cumbrera que se alarga y se acorta, junto al árbol B (lo tapa el tensor)
CADA = 10               # de la cuerda fina del nudo, uno de cada tantos nodos (2 d)
FINA = 600              # los nodos de la cuerda fina que entran: del nodo 0 a unos 25 d más allá del prusik de A
FRENO = 6.0             # 1/s: el aire espeso con que se asienta floja
FRENO_TENSA = 0.3       # 1/s: y mientras sube


@dataclass
class Tensada:
    """La cumbrera (del árbol A al B), la lona y las cuerdas de los lados en cada cuadro, a 60 por segundo: del primero, floja
    y quieta, al último, tensa; y lo que mide de más en cada uno (`cede`)."""
    cumbrera: list
    lona: list
    lados: dict
    cede: list
    fallas: list
    medidas: dict


def tensar(ap: dict, segundos: float, cede: float = CEDE, aviso=print) -> Tensada:
    """La cumbrera de `ap` (el «En la práctica» del as de guía) floja, con `cede` d de más, y tensada en `segundos`."""
    from ..fisica import conjunto as C
    from ..fisica.materiales import CUERDA_8MM
    from ..fisica.tela import LADO, Lona, malla
    from ..fisica.varilla import Varilla
    from ..practica import cuerda_en
    from ..toldo import (ANILLO_N, CELDAS, CUERDA_12MM, INTERNO, K_ANILLO, K_OJAL, LADO_N)
    k = int(ap["fases"]["tensar el toldo"][1])
    med = ap["medidas"]
    T = float(med["tensar el toldo"][-1]["tension"][1])                  # la de la cumbrera tensa
    lejos = np.asarray(cuerda_en(ap, "cumbrera", k), float)[::-1]         # de B al nodo 0
    fina = np.asarray(ap["X"][k], float)
    pa, pb = int(ap["prusiks"]["a"]), len(lejos) - 1 - int(ap["prusiks"]["b"])
    van = np.arange(pa % CADA or CADA, FINA, CADA)
    cuerda = np.vstack([lejos, fina[van]])
    reposo = np.r_[np.linalg.norm(np.diff(lejos, axis=0), axis=1),
                   np.array([P.largo(fina[a:b + 1]) for a, b in zip(np.r_[0, van[:-1]], van)])] / (1 + T / CUERDA_8MM.EA)
    a = len(lejos) + int(np.flatnonzero(van == pa)[0])

    m = malla(celdas=CELDAS)
    ojales = [o[0] for o in m.ojales()]
    tela = np.asarray(ap["deformables"]["toldo"]["pos"][k], float)
    pieza = C.PiezaCuerda(Varilla(reposo, CUERDA_8MM))
    c = C.Conjunto([(pieza, cuerda)], fijos=[0, len(cuerda) - 1])
    lona = C.PiezaLona(Lona(m, pliegue=((0.0, 0.0), (LADO, LADO))), interno=INTERNO)
    base = c.agregar(lona, tela).start
    tiran = med["tiran"]
    c.uniones = [C.Union(base + ojales[i], j, k=K_ANILLO, L=float(np.linalg.norm(tela[ojales[i]] - cuerda[j]))
                         - float(tiran.get(f"anillo-{i}", ANILLO_N)) / K_ANILLO) for i, j in ((0, a), (2, pb))]
    lados = {}
    for nombre, i, material, grosor in (("lado-poste", 1, CUERDA_8MM, 1.0), ("lado-arbol", 3, CUERDA_12MM, 1.5)):
        Q = np.asarray(cuerda_en(ap, nombre, k), float)
        t = float(tiran.get(nombre, LADO_N))
        lado = C.PiezaCuerda(Varilla(np.linalg.norm(np.diff(Q, axis=0), axis=1) / (1 + t / material.EA), material), grosor=grosor)
        s = c.agregar(lado, Q)
        c.uniones.append(C.Union(base + ojales[i], s.start, k=K_OJAL, tira=False))
        c.fijos.append(s.stop - 1)
        lados[nombre] = lado
    cerca = np.flatnonzero(np.abs(cuerda[:, 0]) < LADO / np.sqrt(2) + 10.0)
    c.contactos = [C.ContactoTela(c.x, C.separados(c.x, cerca), np.arange(base, base + lona.N), m.idx)]

    junto = np.cumsum(reposo) < JUNTO_A_B
    propio = float(reposo[junto].sum())

    def largo_de_mas(e: float) -> None:
        l = reposo.copy()
        l[junto] *= 1.0 + e / propio
        pieza.reposo(l)

    c.visc = FRENO * c.masa
    t0 = c.t
    r = C.correr(c, AFLOJA_S + QUEDA_S, lambda t, dt: largo_de_mas(cede * float(P.suave((t - t0) / AFLOJA_S))))
    quieta = float(np.linalg.norm(r.X[-1] - r.X[-31], axis=1).max())
    aviso(f"  la cumbrera, floja: el medio baja a {_medio(r.X[-1][:len(cuerda)]):.0f} d; en el último medio segundo se mueve "
          f"{quieta:.2f} d; {c.sin_converger} subpasos sin converger")
    c.parar()
    c.visc = FRENO_TENSA * c.masa
    t0, cedes = c.t, []

    def en(t: float) -> float:
        return cede * (1.0 - float(P.suave((t - t0) / segundos)))
    c.sin_converger = 0
    r = C.correr(c, segundos + ASIENTA_S, lambda t, dt: largo_de_mas(en(t)), registro=lambda q: cedes.append(en(q.t)))
    fallas = [f"la cumbrera, al tensarla: {f}" for f in C.comprobar(r, c.contactos)]
    n = len(cuerda)
    X = [np.asarray(x[:n][::-1], np.float32) for x in r.X]
    medidas = {"medio_floja": round(_medio(r.X[0][:n]), 1), "medio_tensa": round(_medio(r.X[-1][:n]), 1), "quieta": round(quieta, 3),
               "sin_converger": c.sin_converger, "tension": round(float(np.mean(pieza.tension(c.x[:n])[20:40])), 1),
               "se_aparta": round(float(np.linalg.norm(r.X[-1][base:base + lona.N] - tela, axis=1).max()), 2)}
    if c.sin_converger:
        fallas.append(f"la cumbrera, al tensarla: {c.sin_converger} subpasos sin converger")
    aviso(f"  la cumbrera, tensada: {medidas}")
    return Tensada(X, [np.asarray(x[base:base + lona.N], np.float32) for x in r.X],
                   {q: [np.asarray(x[p.nodos], np.float32) for x in r.X] for q, p in lados.items()}, [cede, *cedes], fallas, medidas)


def _medio(cuerda) -> float:
    """La altura de la cumbrera en x = 0."""
    Q = np.asarray(cuerda, float)
    Q = Q[np.argsort(Q[:, 0])]
    return float(np.interp(0.0, Q[:, 0], Q[:, 2]))
