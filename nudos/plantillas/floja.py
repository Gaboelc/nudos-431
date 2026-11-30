"""El amarre flojo: la variante `floja` de los cuatro amarres, su error más común (Gabriel, 29 nov).

Es la misma cuerda del método, con los mismos cruces y en el mismo orden, dada sin tirar: las vueltas
quedan separadas de los palos y los ahorcados, abiertos. Sale de las fotos del amarre cuadrado que
Gabriel ató flojo con cuerda real: las vueltas van a 1,2 a 1,4 d una de otra (bien hechas, a 1,1) y los
ahorcados se apartan de los palos entre 2,7 y 3,8 d en el medio de cada costado.

No es otra plantilla: parte de la cuerda del bien hecho, ya relajada, y le da holgura (`inflar`). En
rondas, la cuerda se aparta un poco de los palos (las vueltas, por la normal de los palos; los ahorcados,
además, hacia afuera del cruce), se vuelve a medir cada h, así que se alarga, y se corrige como al
relajar: los choques, el largo, la curva, los palos y la mesa. Como cada ronda la mueve menos que su
radio y los choques la detienen, ningún tramo pasa a través de otro: los cruces son los mismos, y la
comprobación del paso lo confirma como siempre. El comienzo (el ballestrinque o la vuelta de braza) y lo
que sigue suelto sobre la mesa no cambian.

Con el motor, el paso se asienta después sin tensión de atado (`pasos.construir_flojo`): la cuerda se
acomoda con su peso y queda floja de verdad.
"""
from __future__ import annotations

import math

import numpy as np

NOMBRE = "floja"
VUELTAS = 0.75       # d: lo que las vueltas se apartan de los palos
AHORCADOS = 0.35     # d: y los ahorcados, del mismo modo,
AFUERA = 1.0         # además de esto hacia afuera del cruce
ABRE = 0.22          # las vueltas se separan esto a lo largo de los palos (de 1,1 a 1,34 d una de otra)
VARIA = 0.45         # de una vuelta a otra, más o menos esto de lo suyo: no es un resorte
ENTRA = 5.0          # d de cuerda: lo que tarda en aflojarse después del comienzo, y antes de lo suelto
# Cuánto de cada cosa lleva cada amarre (apartarse, abrirse, separarse): en el trípode, lo flojo son los
# ahorcados, y las vueltas apenas, porque demasiado apretadas también es un error suyo.
MEDIDAS = {"amarre-tripode": (0.75, 0.8, 0.0)}
QUIETO, CAMBIO = 0.85, 4.0   # donde la vuelta pasa a ser ahorcado, se aparta esto menos, a esta distancia
FIRME = 0.35         # 1 − coseno: hasta qué ángulo, a cada lado del firme, los ahorcados se abren menos
ABRE_HASTA = 4.0     # d
RONDAS = 16
CORREGIR = 14        # vueltas de corrección en cada ronda
AL_FINAL = 150       # y al final
CERCA = 0.7          # d: hasta cuánto más lejos que el palo más cercano pesa otro palo en la normal


def _suave(u):
    u = np.clip(np.asarray(u, float), 0.0, 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def _ejes(solido) -> list[tuple[np.ndarray, np.ndarray]]:
    """Los palos del sólido: un punto de su eje y su dirección."""
    if hasattr(solido, "ys"):
        return [(np.array([0.0, y, solido.zc]), np.array([1.0, 0.0, 0.0])) for y in solido.ys]
    return [(np.array([0.0, 0.0, solido.zb]), np.array([0.0, 1.0, 0.0])),
            (np.array([0.0, 0.0, solido.zt]), np.array([1.0, 0.0, 0.0]))]


def normal(P, ejes) -> np.ndarray:
    """Hacia dónde se aparta de los palos cada punto: la normal del más cercano, mezclada con la de los
    que están casi a la misma distancia, para que entre un palo y otro gire sin saltos."""
    ds, ns = [], []
    for c, u in ejes:
        v = P - c
        v = v - np.outer(v @ u, u)
        d = np.linalg.norm(v, axis=1)
        ds.append(d)
        ns.append(v / np.maximum(d, 1e-9)[:, None])
    d = np.array(ds)
    w = np.exp(-(d - d.min(axis=0)) / CERCA)
    return np.einsum("kp,kpi->pi", w / w.sum(axis=0), np.array(ns))


def _inicio(X, s, ini: float, solido):
    """Hacia dónde, vista desde el cruce, queda el ballestrinque de inicio sobre el palo de abajo, o None
    si el comienzo va en el cruce (la vuelta de braza del diagonal) o los palos son paralelos."""
    if hasattr(solido, "ys"):
        return None
    m = X[s <= ini, :2].mean(axis=0)
    r = float(np.linalg.norm(m))
    return None if r < 4.0 else m / r


def _afuera(P, solido, inicio=None) -> np.ndarray:
    """Hacia dónde se abren los ahorcados: en la cruz, hacia afuera del cruce; en los palos paralelos,
    hacia arriba de las vueltas, menos en el hueco, donde no hay a dónde ir (y abajo está la mesa)."""
    if not hasattr(solido, "ys"):
        r = np.hypot(P[:, 0], P[:, 1])
        u = P[:, :2] / np.maximum(r, 1e-9)[:, None]
        # Donde pasan por encima del firme, sobre el palo de abajo, quedan donde están: más afuera, el
        # firme todavía va en el aire, sobre el ballestrinque de inicio, y ahí no se ve quién va encima.
        if inicio is not None:
            u = u * (1.0 - np.exp(-((1.0 - u @ inicio) / FIRME) ** 2))[:, None]
        return np.column_stack([u, np.zeros(len(P))])
    z = P[:, 2] - solido.zc
    return np.column_stack([np.zeros((len(P), 2)), _suave((z - 1.5) / 2.0)])


def _abrir(P, solido, x0: float) -> np.ndarray:
    """Hacia dónde se separan las vueltas a lo largo de los palos: desde la más pegada al cruce o, en los
    palos paralelos, desde el medio. Más allá de ABRE_HASTA, todo corre lo mismo."""
    if hasattr(solido, "ys"):
        return np.column_stack([np.clip(P[:, 0] - x0, -ABRE_HASTA, ABRE_HASTA), np.zeros((len(P), 2))])
    u = np.sign(P[:, :2]) * np.clip(np.abs(P[:, :2]) - solido.rb, 0.0, ABRE_HASTA)
    return np.column_stack([u, np.zeros(len(P))])


def cuanto(s, hitos: dict[str, float], hasta: float) -> tuple[np.ndarray, np.ndarray]:
    """Lo que se aparta de los palos y lo que se abre hacia afuera cada punto, a `s` a lo largo de la
    cuerda: nada en el comienzo ni en lo que sigue suelto sobre la mesa (desde `hasta`). `hitos` da
    dónde termina cada parte."""
    ini = hitos["inicio"]
    vueltas = [k for k in hitos if k.startswith("vuelta-") or k.startswith("segunda-")]
    ahorc = [k for k in hitos if k.startswith("ahorcado-")]
    n, a = np.zeros(len(s)), np.zeros(len(s))
    desde = ini
    for i, k in enumerate(sorted(vueltas, key=lambda k: hitos[k])):
        n[(s >= desde) & (s <= hitos[k])] = VUELTAS * (1.0 + VARIA * math.sin(2.4 * i + 0.6))
        desde = hitos[k]
    for i, k in enumerate(sorted(ahorc, key=lambda k: hitos[k])):
        m = (s > desde) & (s <= hitos[k])
        n[m] = AHORCADOS
        a[m] = AFUERA * (0.8 + 0.3 * i) * (1.0 + 0.5 * VARIA * math.sin(1.9 * i + 2.0))
        desde = hitos[k]
    h = float(s[1] - s[0])
    k = max(3, int(round(4.0 / h)) | 1)
    g = np.hanning(k + 2)[1:-1]
    g /= g.sum()
    w = _suave((s - ini) / ENTRA) * _suave((hasta - s) / ENTRA)
    # Donde la última vuelta pasa a ser el primer ahorcado, la cuerda cambia de mapa: ahí casi no se
    # mueve, para que el cruce del ahorcado consigo mismo quede en el suyo.
    fin_v = max(hitos[k] for k in vueltas)
    w = w * (1.0 - QUIETO * np.exp(-((s - fin_v) / CAMBIO) ** 2))
    suave = lambda v: w * np.convolve(np.pad(v, k // 2, mode="edge"), g, mode="valid")   # noqa: E731
    return suave(n), suave(a)


def inflar(X, h: float, hitos: dict[str, float], hasta: float, solido, quietos=None, tipo: str = ""):
    """La cuerda X (cada h) con holgura. Da la cuerda, otra vez cada h y más larga, y de dónde viene cada
    punto en X (su índice, con decimales)."""
    from ..libre import Reparto, _colisiones, _largos, _limitar_curva
    X = np.array(X, float)
    s = np.arange(len(X)) * h
    n, a = cuanto(s, hitos, hasta)
    m_n, m_a, m_abre = MEDIDAS.get(tipo, (1.0, 1.0, 1.0))
    vueltas = s <= max(hitos[k] for k in hitos if k.startswith(("vuelta-", "segunda-")))
    n, a = np.where(vueltas, m_n, 1.0) * n, m_a * a
    entra = _suave((s - hitos["inicio"]) / ENTRA) * _suave((hasta - s) / ENTRA)
    x0 = float(np.median(X[(s > hitos["inicio"]) & (s < hasta), 0]))
    de = np.arange(len(X), dtype=float)
    ejes = _ejes(solido)
    inicio = _inicio(X, s, hitos["inicio"], solido)
    fijo0 = np.zeros(len(X), bool) if quietos is None else np.asarray(quietos, bool)

    def corregir(X, veces, ganancia, libre, rep, pasadas):
        for _ in range(veces):
            _limitar_curva(X, h, libre, rmin=1.15, ganancia=ganancia, grosor=rep.grosor, interior=rep.interior)
            _colisiones(X, rep.salto(h), libre, rep, rep.radio)
            X[:, 2] = np.maximum(X[:, 2], rep.radio)
            solido.empujar(X, libre)
            _largos(X, h, libre, pasadas=pasadas, seguido=rep.seguido)

    for _ in range(RONDAS):
        dn = np.interp(de, np.arange(len(n)), n) / RONDAS
        da = np.interp(de, np.arange(len(a)), a) / RONDAS
        # Contra la mesa, la cuerda no tiene a dónde apartarse.
        libra = _suave((X[:, 2] - 0.55) / 0.9)[:, None]
        abre = np.interp(de, np.arange(len(entra)), entra)[:, None] * m_abre * ABRE / RONDAS
        X = X + abre * _abrir(X, solido, x0) + libra * (dn[:, None] * normal(X, ejes) + da[:, None] * _afuera(X, solido, inicio))
        X[:, 2] = np.maximum(X[:, 2], 0.5)
        l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        m = max(len(X), int(round(l[-1] / h)) + 1)
        u = np.linspace(0.0, l[-1], m)
        X = np.column_stack([np.interp(u, l, X[:, j]) for j in range(3)])
        de = np.interp(u, l, de)
        libre = ~(fijo0[np.clip(np.round(de).astype(int), 0, len(fijo0) - 1)])
        libre[:3] = False
        corregir(X, CORREGIR, 0.35, libre, Reparto.una(len(X)), 6)
    corregir(X, AL_FINAL, 0.25, libre, Reparto.una(len(X)), 16)
    return X, de
