"""Cruces de una cuerda y su secuencia de encima/debajo.

Una secuencia recorre la cuerda desde el firme y anota cada paso por un cruce:
«1U» es pasar por debajo en el cruce 1 y «1O» pasar por encima. En un paso, cada
etiqueta aparece dos veces, una con O y otra con U. Con varias cuerdas, cada una
tiene su secuencia desde su firme y las dos pasadas de un cruce pueden ir en la
misma cuerda o en dos; el resto del código las recibe una tras otra, en el orden
de las cuerdas, como si fueran una sola cuerda.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

_TOKEN = re.compile(r"^(\d+)([OU])$")


class SecuenciaError(ValueError):
    """La secuencia de cruces está mal escrita."""


def leer_secuencias(textos: dict[str, str]) -> dict[str, tuple[str, ...]]:
    """Las secuencias de las cuerdas de un paso, por nombre de cuerda. Cada etiqueta
    aparece dos veces entre todas, una con O y otra con U. Una sola cuerda va sin nombre («»)."""
    out: dict[str, tuple[str, ...]] = {}
    vistas: dict[str, list[str]] = {}
    for cuerda, texto in textos.items():
        donde = f" en la cuerda {cuerda}" if cuerda else ""
        tokens = tuple(texto.split())
        for t in tokens:
            m = _TOKEN.match(t)
            if not m:
                raise SecuenciaError(f"«{t}»{donde} no es un paso por un cruce; se escribe como 1O o 1U")
            vistas.setdefault(m.group(1), []).append(t + donde)
        out[cuerda] = tokens
    for et, pasadas in vistas.items():
        if sorted(p[len(et)] for p in pasadas) != ["O", "U"]:
            # Con varias cuerdas: «1O en la cuerda gruesa y 1O en la cuerda delgada».
            como = " ".join(pasadas) if len(textos) == 1 else " y ".join(pasadas)
            raise SecuenciaError(
                f"el cruce {et} aparece como {como}; cada cruce se pasa dos veces, una por "
                "encima (O) y otra por debajo (U)")
    return out


def etiqueta(token: str) -> str:
    return token[:-1]


def encima(token: str) -> bool:
    return token[-1] == "O"


def numerada(secuencia) -> list[str]:
    """La secuencia con las etiquetas renumeradas en orden de aparición."""
    nuevas: dict[str, str] = {}
    out = []
    for t in secuencia:
        nueva = nuevas.setdefault(etiqueta(t), str(len(nuevas) + 1))
        out.append(nueva + t[-1])
    return out


def consistencia(secuencias: list[tuple[int, tuple[str, ...]]]) -> list[str]:
    """Cada cruce conserva su encima/debajo en todos los pasos donde aparece.

    `secuencias` es una lista de (número de paso, secuencia). Se compara la
    primera pasada de cada cruce, que es la misma pasada física mientras el
    cruce exista."""
    lados: dict[str, dict[bool, list[int]]] = {}
    for n, sec in secuencias:
        primera: dict[str, bool] = {}
        for t in sec:
            primera.setdefault(etiqueta(t), encima(t))
        for et, arriba in primera.items():
            lados.setdefault(et, {True: [], False: []})[arriba].append(n)
    errores = []
    for et in sorted(lados, key=int):
        arriba, abajo = lados[et][True], lados[et][False]
        if arriba and abajo:
            errores.append(
                f"Cruce {et}: la primera pasada va por encima en {_pasos(arriba)} y por "
                f"debajo en {_pasos(abajo)}. Un cruce no cambia de encima a debajo entre "
                "pasos; si de verdad cambia, es otro cruce y lleva otra etiqueta.")
    return errores


def _pasos(ns: list[int]) -> str:
    if len(ns) == 1:
        return f"el paso {ns[0]}"
    return "los pasos " + ", ".join(map(str, ns[:-1])) + f" y {ns[-1]}"


@dataclass(frozen=True)
class Cruce:
    sa: float                 # posición a lo largo de la cuerda de la primera pasada
    sb: float                 # posición de la segunda pasada
    xy: tuple[float, float]   # dónde está sobre la mesa
    seno: float               # |sen| del ángulo entre los dos tramos


def encontrar_cruces(X: np.ndarray, h: float, validos: np.ndarray | None = None) -> list[Cruce]:
    """Cruces de la proyección sobre la mesa de una cuerda muestreada cada h. `validos`
    dice qué segmentos cuentan: con varias cuerdas, el que une el final de una cuerda con
    el comienzo de la siguiente no es cuerda."""
    if validos is None:
        validos = np.ones(len(X) - 1, bool)
    return [Cruce(sa, sb, p, seno) for sa, sb, seno, p in cruces_2d(X[:, :2], validos, h)]


LARGO_CAJA = 10.0   # d: hasta este largo de los segmentos se buscan por cajas (ver _cajas_que_se_tocan)


def _cajas_que_se_tocan(A, B):
    """Los pares de segmentos (A[i], B[i]) que se pueden cruzar, i < j, en el orden de np.triu_indices
    (la 25): los que tienen sus cajas a no más del largo del segmento más largo, barriendo por x.

    Ese aire no es por la geometría sino por el redondeo: con |rxs| apenas sobre 1e-12 (dos segmentos
    casi paralelos), la cuenta de `cruces_2d` puede dar por cruzados dos que quedan a 4e-3·L³ uno de otro
    (L, el largo de los segmentos, en d). Con el aire de L, que es más que eso mientras L no pase de
    LARGO_CAJA, quedan afuera solo pares que la cuenta tampoco cruza, y sale lo mismo bit a bit. Si un
    segmento es más largo, o no es un número, se comparan todos con todos."""
    n = len(A)
    largo = float(np.max(np.hypot(B[:, 0] - A[:, 0], B[:, 1] - A[:, 1])))
    if not largo <= LARGO_CAJA:
        return np.triu_indices(n, k=1)
    lo, hi = np.minimum(A, B), np.maximum(A, B) + largo
    orden = np.argsort(lo[:, 0], kind="stable")
    k = np.arange(n)
    # Por x: cada uno con los que empiezan después que él y antes de que termine.
    cuantos = np.searchsorted(lo[orden, 0], hi[orden, 0], side="right") - k - 1
    a = np.repeat(k, cuantos)
    b = np.arange(len(a)) - np.repeat(np.cumsum(cuantos) - cuantos, cuantos) + a + 1
    a, b = orden[a], orden[b]
    toca = (lo[a, 1] <= hi[b, 1]) & (lo[b, 1] <= hi[a, 1])
    i, j = np.minimum(a[toca], b[toca]), np.maximum(a[toca], b[toca])
    s = np.lexsort((j, i))
    return i[s], j[s]


def cruces_2d(P, validos, h, periodo=None) -> list[tuple[float, float, float, tuple[float, float]]]:
    """Cruces entre los segmentos válidos de una polilínea en un plano: para cada uno, la
    posición a lo largo de la polilínea de sus dos pasadas, el |sen| del ángulo entre ellas
    y el punto del plano donde se cruzan. Con `periodo`, la segunda coordenada es
    periódica: cada par se compara en la vuelta más cercana."""
    idx = np.nonzero(validos)[0]
    if len(idx) < 2:
        return []
    A, B = P[idx], P[idx + 1]
    i, j = np.triu_indices(len(idx), k=1) if periodo is not None else _cajas_que_se_tocan(A, B)
    lejos = idx[j] - idx[i] >= 2
    i, j = i[lejos], j[lejos]
    Ai, Bi, Aj, Bj = A[i], B[i], A[j].copy(), B[j].copy()
    if periodo is not None:
        corr = np.round(((Aj[:, 1] + Bj[:, 1]) - (Ai[:, 1] + Bi[:, 1])) / 2 / periodo) * periodo
        Aj[:, 1] -= corr
        Bj[:, 1] -= corr
    rr, ss = Bi - Ai, Bj - Aj
    qp = Aj - Ai
    rxs = rr[:, 0] * ss[:, 1] - rr[:, 1] * ss[:, 0]
    nz = np.abs(rxs) > 1e-12
    t = np.full(len(i), -1.0)
    v = np.full(len(i), -1.0)
    t[nz] = (qp[nz, 0] * ss[nz, 1] - qp[nz, 1] * ss[nz, 0]) / rxs[nz]
    v[nz] = (qp[nz, 0] * rr[nz, 1] - qp[nz, 1] * rr[nz, 0]) / rxs[nz]
    hit = nz & (t >= 0) & (t < 1) & (v >= 0) & (v < 1)
    out: list[tuple[float, float, float, tuple[float, float]]] = []
    for k in np.nonzero(hit)[0]:
        sa, sb = (idx[i[k]] + t[k]) * h, (idx[j[k]] + v[k]) * h
        if any(abs(a - sa) < 0.3 and abs(b - sb) < 0.3 for a, b, _, _ in out):
            continue
        seno = abs(rxs[k]) / (np.linalg.norm(rr[k]) * np.linalg.norm(ss[k]))
        p = Ai[k] + t[k] * rr[k]
        out.append((float(sa), float(sb), float(seno), (float(p[0]), float(p[1]))))
    return out


def cruces_del_mapa(Q, h: float, periodo: float, validos=None):
    """Como nudos.cruces.cruces_2d, para una polilínea larga del mapa, (x, u) con u periódico:
    solo compara los segmentos que están cerca, con un árbol, en vez de todos con todos."""
    from scipy.spatial import cKDTree
    n = len(Q) - 1
    validos = np.ones(n, bool) if validos is None else validos
    A, B = Q[:-1], Q[1:]
    medio = (A + B) / 2
    x0 = float(medio[:, 0].min()) - 1.0
    caja = [float(medio[:, 0].max()) - x0 + 10.0, periodo]
    datos = np.column_stack([medio[:, 0] - x0, np.mod(medio[:, 1], periodo)])
    largo = float(np.linalg.norm(B - A, axis=1).max())
    pares = cKDTree(datos, boxsize=caja).query_pairs(largo * 1.01 + 1e-9, output_type="ndarray")
    if not len(pares):
        return []
    i, j = np.minimum(pares[:, 0], pares[:, 1]), np.maximum(pares[:, 0], pares[:, 1])
    ok = (j - i >= 2) & validos[i] & validos[j]
    i, j = i[ok], j[ok]
    Ai, Bi, Aj, Bj = A[i], B[i], A[j].copy(), B[j].copy()
    corr = np.round(((Aj[:, 1] + Bj[:, 1]) - (Ai[:, 1] + Bi[:, 1])) / 2 / periodo) * periodo
    Aj[:, 1] -= corr
    Bj[:, 1] -= corr
    rr, ss, qp = Bi - Ai, Bj - Aj, Aj - Ai
    rxs = rr[:, 0] * ss[:, 1] - rr[:, 1] * ss[:, 0]
    nz = np.abs(rxs) > 1e-12
    t = np.full(len(i), -1.0)
    v = np.full(len(i), -1.0)
    t[nz] = (qp[nz, 0] * ss[nz, 1] - qp[nz, 1] * ss[nz, 0]) / rxs[nz]
    v[nz] = (qp[nz, 0] * rr[nz, 1] - qp[nz, 1] * rr[nz, 0]) / rxs[nz]
    hit = nz & (t >= 0) & (t < 1) & (v >= 0) & (v < 1)
    out = []
    for k in np.nonzero(hit)[0][np.argsort((i + t)[hit])]:
        sa, sb = (i[k] + t[k]) * h, (j[k] + v[k]) * h
        if any(abs(a - sa) < 0.3 and abs(b - sb) < 0.3 for a, b, _, _ in out):
            continue
        seno = abs(rxs[k]) / (np.linalg.norm(rr[k]) * np.linalg.norm(ss[k]))
        p = Ai[k] + t[k] * rr[k]
        out.append((float(sa), float(sb), float(seno), (float(p[0]), float(p[1]))))
    return out


def ocurrencias(cruces: list[Cruce]) -> list[tuple[float, int, int]]:
    occ = ([(c.sa, k, 0) for k, c in enumerate(cruces)] +
           [(c.sb, k, 1) for k, c in enumerate(cruces)])
    occ.sort()
    return occ


def _canonica(etiquetas) -> list[int]:
    vistas: dict = {}
    return [vistas.setdefault(e, len(vistas)) for e in etiquetas]


def emparejar(cruces: list[Cruce], secuencia) -> list[str] | None:
    """La etiqueta de la secuencia que corresponde a cada cruce geométrico, o
    None si el orden de los cruces en la cuerda no coincide con la secuencia."""
    occ = ocurrencias(cruces)
    if _canonica(k for _, k, _ in occ) != _canonica(etiqueta(t) for t in secuencia):
        return None
    etiquetas: list[str] = [""] * len(cruces)
    for (_, k, cual), t in zip(occ, secuencia):
        if cual == 0:
            etiquetas[k] = etiqueta(t)
    return etiquetas


def encimas(cruces: list[Cruce], secuencia) -> list[bool]:
    """Para cada cruce geométrico, si su primera pasada va por encima. Supone que
    `emparejar` ya confirmó que el orden coincide."""
    out = [False] * len(cruces)
    for (_, k, cual), t in zip(ocurrencias(cruces), secuencia):
        if cual == 0:
            out[k] = encima(t)
    return out


def secuencia_obtenida(X: np.ndarray, h: float, cruces: list[Cruce], alturas=None) -> list[str]:
    """La secuencia que resulta de la altura de la cuerda en cada cruce, numerada
    en orden de aparición. `alturas` da, para cada cruce, la de sus dos pasadas cuando no
    es la altura sobre la mesa (sobre un poste es la distancia al eje)."""
    s = np.arange(len(X)) * h
    nums: dict[int, int] = {}
    out = []
    for _, k, cual in ocurrencias(cruces):
        c = cruces[k]
        if alturas is None:
            za = np.interp(c.sa, s, X[:, 2])
            zb = np.interp(c.sb, s, X[:, 2])
        else:
            za, zb = alturas[k]
        primera_encima = za > zb
        arriba = primera_encima if cual == 0 else not primera_encima
        n = nums.setdefault(k, len(nums) + 1)
        out.append(f"{n}{'O' if arriba else 'U'}")
    return out
