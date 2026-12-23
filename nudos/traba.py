"""¿El nudo queda trabado, o se desata solo con tirar? Con dos cuerdas y sus puntas fijas, las que ata un paso.

El 22 dic, Gabriel vio que el prusik se desataba: los tramos iban por encima de la gruesa y de la gaza, todo quedaba en
capas y nada trababa el cordino. La secuencia era la declarada y el motor la ataba con 0 fallas: ninguna comprobación
miraba si el nudo es un nudo. Esta sí.

Dos cuerdas no están trabadas si, con las puntas quietas, una se puede dejar entera encima de la otra. Se prueba que NO se
puede con una cuenta que no cambia al mover las cuerdas (los colores de Wirtinger): cada pedazo de cuerda, de donde sale de
debajo de un cruce a donde vuelve a entrar en otro, lleva una permutación, y al pasar por debajo se conjuga con la del que va
encima. Si una cuerda queda entera encima de la otra, las permutaciones de las puntas cumplen dos igualdades; con una sola
manera de ponerlas que no las cumpla, están trabadas. Se prueban todas a la vez, con permutaciones de 4 y luego de 5.

Lo que no dice: que esté trabado no prueba que agarre ni que no se corra (la fricción), y si no se ve la traba, no está
probado que se desate. Con números en vez de permutaciones (una cuenta lineal) no se veía la del prusik bien hecho.
"""
from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np

from .cruces import emparejar, encimas, encontrar_cruces, ocurrencias

MUCHAS = 20_000_000   # maneras a medio poner a la vez: con más, no cabe en la memoria


@lru_cache(maxsize=None)
def _grupo(m: int):
    """Las permutaciones de m, por número: la tabla de g·x·g⁻¹, la de g⁻¹·x·g y una de cada clase."""
    G = np.array(list(itertools.permutations(range(m))))
    peso = m ** np.arange(m)
    orden = np.argsort(G @ peso)
    cual = lambda Q: orden[np.searchsorted((G @ peso)[orden], Q @ peso)].astype(np.int32)
    por = np.stack([cual(g[G]) for g in G])                        # por[g, x] = g·x
    inv = cual(np.argsort(G, axis=1))
    va = por[por, inv[:, None]]
    clases = sorted({int(va[:, x].min()) for x in range(len(G))})
    return va, va[inv], clases


def _alcanza(rel, sabe: set) -> int:
    """Cuántos pedazos tendrían color, si lo tienen los de `sabe`."""
    sabe, crece = set(sabe), True
    while crece:
        crece = False
        for o, a, b in rel:
            if o in sabe and (a in sabe) != (b in sabe):
                sabe |= {a, b}
                crece = True
    return len(sabe)


def _colores(rel, n: int, m: int) -> np.ndarray:
    """Todas las maneras de darle a cada uno de los n pedazos una permutación de m que cumplen `rel`, una por fila. La del
    primero, una de cada clase: las demás son las mismas con otros nombres. Se pone un pedazo, sale lo que sale de él y se
    borra lo que no cumple, antes de poner el siguiente: el que más deje salir."""
    va, viene, clases = _grupo(m)
    G, quedan = len(va), list(rel)
    sabe: set = set()
    X = np.zeros((1, n), np.int16)
    while len(sabe) < n:
        nuevo = max((k for k in range(n) if k not in sabe), key=lambda k: _alcanza(quedan, sabe | {k}))
        valores = np.array(clases if not sabe else range(G), np.int16)
        if len(X) * len(valores) > MUCHAS:
            raise MemoryError(f"{len(X) * len(valores)} maneras de poner los colores: el dibujo tiene demasiados cruces")
        X = np.repeat(X, len(valores), axis=0)
        X[:, nuevo] = np.tile(valores, len(X) // len(valores))
        sabe.add(nuevo)
        crece = True
        while crece:
            crece = False
            for r in list(quedan):
                o, a, b = r
                if o not in sabe or not (a in sabe or b in sabe):
                    continue
                if a in sabe and b in sabe:
                    X = X[va[X[:, o], X[:, a]] == X[:, b]]
                elif a in sabe:
                    X[:, b] = va[X[:, o], X[:, a]]
                else:
                    X[:, a] = viene[X[:, o], X[:, b]]
                sabe |= {a, b}
                quedan.remove(r)
                crece = True
    return X


def trabadas(P, h: float, cuerda, cruces, primera_encima) -> bool:
    """Si las dos cuerdas de la polilínea P, (N, 2 o más) con un punto cada h, quedan trabadas con las puntas fijas. `cuerda`
    es de cuál es cada punto (0 y 1, una detrás de otra); `cruces`, los de `encontrar_cruces`, y `primera_encima`, si la
    primera pasada de cada uno va por encima. Se mira el dibujo desde arriba, con las puntas en el borde."""
    P, cuerda = np.asarray(P, float)[:, :2], np.asarray(cuerda, int)
    if set(cuerda.tolist()) != {0, 1}:
        raise ValueError("la traba se mira entre dos cuerdas")
    en = lambda s: min(int(s / h), len(P) - 2)
    # Los pedazos de cada cuerda: uno nuevo al salir de debajo de cada cruce.
    n, puntas, arriba, abajo = 2, {0: [0, 0], 1: [1, 1]}, {}, {}
    for s, k, cual in ocurrencias(cruces):
        c, hacia = int(cuerda[en(s)]), P[en(s) + 1] - P[en(s)]
        if (cual == 0) == bool(primera_encima[k]):
            arriba[k] = (puntas[c][1], c, hacia)
        else:
            abajo[k] = (puntas[c][1], n, c, hacia)
            puntas[c][1] = n
            n += 1
    rel, pasa = [], [0, 0]          # `pasa`: las veces que cada cuerda pasa por encima de la otra, con signo
    for k, (entra, sale, cu, vu) in abajo.items():
        o, co, vo = arriba[k]
        signo = 1 if vo[0] * vu[1] - vo[1] * vu[0] > 0 else -1
        rel.append((o, entra, sale) if signo > 0 else (o, sale, entra))      # el segundo es g·x·g⁻¹ del primero
        if co != cu:
            pasa[co] += signo
    if pasa[0] and pasa[1]:
        return True
    puede = [pasa[1] == 0, pasa[0] == 0]             # ¿puede ir entera encima la 0?, ¿y la 1?
    for m in (4, 5):
        va, viene = _grupo(m)[:2]
        X = _colores(rel, n, m)
        for c in (0, 1):
            (i0, i1), (j0, j1) = puntas[c], puntas[1 - c]
            # La de encima no cambia, y la de abajo, solo por pasar bajo ella, contado con signo.
            debe = X[:, j0]
            for _ in range(abs(pasa[c])):
                debe = (va if pasa[c] > 0 else viene)[X[:, i0], debe]
            puede[c] = puede[c] and bool(np.all((X[:, i1] == X[:, i0]) & (X[:, j1] == debe)))
        if not any(puede):
            return True
    return False


def paso_trabado(spec, paso, invierte=()) -> bool:
    """`trabadas` en un paso de la especificación de un nudo de dos cuerdas: su trazado y su secuencia, sin construirlo.
    `invierte` son las etiquetas de los cruces que van al revés, como en el error común."""
    from .libre import _curva
    X, h, _, rep = _curva(paso, spec.cuerdas)
    if rep is None or len(rep.inicios) != 2:
        raise ValueError(f"{spec.slug}: la traba se mira entre dos cuerdas")
    cruces = encontrar_cruces(X, h, rep.seguido)
    etiquetas = emparejar(cruces, paso.secuencia)
    if etiquetas is None:
        raise ValueError(f"{spec.slug}, paso {paso.n}: el trazado no pasa por los cruces de la secuencia")
    al_reves = {str(e) for e in invierte}
    arriba = [a != (e in al_reves) for a, e in zip(encimas(cruces, paso.secuencia), etiquetas)]
    return trabadas(X, h, rep.cuerda, cruces, arriba)
