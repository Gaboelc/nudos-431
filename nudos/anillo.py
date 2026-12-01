"""El último paso de un nudo que termina en un anillo (formato v1.17): el nudo plano del paso
anterior, enrollado en un anillo parado sobre la mesa, sin anfitrión.

1. Cada punto del trazado pasa de su distancia al centro (x = y = 0) a una altura, y conserva su
   ángulo. El centro sube: los senos de adentro quedan arriba y los de afuera abajo, y lo que iba
   encima en la mesa queda por fuera. Los extremos salen por el borde de abajo. Con los senos de
   adentro abajo, y sin voltear nada, saldría el nudo en espejo: las mismas pasadas por encima y
   por debajo, en el mismo orden, pero cada cruce girando al contrario. Por eso, además de la
   secuencia, se comprueba hacia dónde gira cada cruce (giros()).
2. La cuerda se alisa (alisar()): relajar() no sirve aquí, porque sin gravedad no alisa nada y
   quedarían los escalones con que `elevar` la sube en cada cruce.
3. Los extremos se cortan a CORTE diámetros de su último cruce, y el anillo se apoya en la mesa.

Los cruces se buscan en la superficie desenrollada, como sobre el poste (anfitrion._cruces): encima
es lo más lejos del eje. Cada uno guarda su lugar en el plano del paso anterior, así que se compara
con él como los de dos pasos cualquiera (construir.cruces_que_saltan).

El anillo no se aprieta (`terminado: {apretar: false}`), porque ya sale con la cuerda junta, y el
terminado por detrás es el mismo girado media vuelta (girado()). Con el motor sale igual: no se
asienta.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np
from scipy.linalg import solveh_banded
from scipy.spatial import cKDTree

from .anfitrion import _cruces
from .apretar import _remuestrear
from .cruces import Cruce, emparejar, encimas, encontrar_cruces, ocurrencias
from .libre import (H, R, Reparto, Resultado, TrazadoError, _colisiones, _curva, _largos, _limitar_curva,
                    _resultado, elevar)
from .spec import Paso

CORTE = 1.5       # d: lo que queda de cada extremo después de su último cruce
COLA = 3.0        # d: lo que queda mientras se alisa; con menos, la punta se sale de su cruce
ALTURA = 0.9      # cuántos diámetros de altura da cada diámetro de distancia al centro
VUELTAS_MIN = 0.9   # vueltas que el nudo le da al centro: con menos, no hay anillo que enrollar
CENTRO_MIN = 0.5    # d: lo más cerca del centro que puede pasar la cuerda en el plano
# La relajación con rigidez (alisar), elegida con las medidas de «La ondulación» (tasks/t/t8.md).
ITERACIONES = 400
FINALES = 120       # y al final, sin alisar: solo choques y largo
RIGIDEZ = 5.0       # cuánto pesa la flexión en cada vuelta
TENSION = 0.02      # cuánto pesa el largo: apenas la tensa
JUNTAR = 0.1        # cuánto se acercan las dos pasadas en cada vuelta
JUNTAS = 1.02       # d: hasta dónde se acercan
CORRECCIONES = 3    # vueltas de curva y choques por iteración
CADA = 10           # cada cuántas vueltas se vuelve a muestrear a paso parejo
# Dos tramos son pasadas vecinas si en el plano van a menos de CERCA, casi paralelos y a más de
# LEJOS a lo largo de la cuerda.
CERCA, PARALELAS, LEJOS = 1.6, 0.9, 8.0


@dataclass(frozen=True)
class Anillo:
    """La superficie del anillo, un cilindro parado con el eje en x = y = 0, para buscar sus cruces
    como sobre el poste. `radio` es el del eje de la cuerda de adentro. La altura `z0` es la del
    punto que en el plano estaba a `r0` del centro."""
    radio: float
    r0: float
    z0: float

    @property
    def rb(self) -> float:
        return self.radio

    def cilindricas(self, X) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """La altura, el ángulo en radianes (entre -π y π) y la distancia al eje."""
        return X[:, 2], np.arctan2(X[:, 1], X[:, 0]), np.hypot(X[:, 0], X[:, 1])

    def lugar(self, z: float, th: float) -> tuple[float, float]:
        """Dónde estaba en el plano del paso anterior lo que está a esa altura y en ese ángulo."""
        r = self.r0 - (z - self.z0) / ALTURA
        return float(r * math.cos(th)), float(r * math.sin(th))

    def en_el_anillo(self, x: float, y: float) -> tuple[float, float]:
        """La altura y el ángulo de un lugar del plano: lo contrario de lugar()."""
        return self.z0 - (math.hypot(x, y) - self.r0) * ALTURA, math.atan2(y, x)

    def datos(self) -> dict:
        return {"radio": self.radio, "r0": round(self.r0, 4), "z0": round(self.z0, 4)}


def construir_paso(paso: Paso) -> Resultado:
    """El paso del anillo: el trazado del anterior (`paso.puntos`), enrollado."""
    P, h0, _, _ = _curva(paso, ())
    cruces = encontrar_cruces(P, h0)
    etiquetas = emparejar(cruces, paso.secuencia) if len(cruces) * 2 == len(paso.secuencia) else None
    if not cruces or etiquetas is None:
        raise TrazadoError(f"Paso {paso.n}: el trazado del paso anterior no tiene los cruces de su secuencia.")
    arriba = encimas(cruces, paso.secuencia)
    E = elevar(P, h0, cruces, arriba)
    pasadas = [s for s, _, _ in ocurrencias(cruces)]
    a = max(0, int(round((pasadas[0] - COLA) / h0)))
    b = min(len(P) - 1, int(round((pasadas[-1] + COLA) / h0)))
    th, r = np.unwrap(np.arctan2(P[:, 1], P[:, 0])), np.hypot(P[:, 0], P[:, 1])
    th, r, sube = th[a:b + 1], r[a:b + 1], E[a:b + 1, 2] - R
    if abs(th[-1] - th[0]) < VUELTAS_MIN * 2 * math.pi or float(r.min()) < CENTRO_MIN:
        raise TrazadoError(f"Paso {paso.n}: el nudo no rodea el centro (x = y = 0), así que no se puede "
                           "enrollar en un anillo.")
    lejos = paso.anillo + sube
    X = np.column_stack([lejos * np.cos(th), lejos * np.sin(th), ALTURA * (r.max() - r) + R])
    X, h = alisar(X, (a + np.arange(len(X))) * h0, paso.anillo, P, h0)
    X, h = _cortar(X, h, paso.anillo)
    X[:, 2] += R - X[:, 2].min()
    anillo = Anillo(paso.anillo, float((r.min() + r.max()) / 2), float((X[:, 2].min() + X[:, 2].max()) / 2))

    def buscar(Y):
        encontrados, alturas = _cruces(Y, h, np.ones(len(Y), bool), anillo)
        s = np.arange(len(Y)) * h
        z, t, _ = anillo.cilindricas(Y)
        t = np.unwrap(t)
        return [Cruce(c.sa, c.sb, anillo.lugar(float(np.interp(c.sa, s, z)), float(np.interp(c.sa, s, t))), c.seno)
                for c in encontrados], alturas

    en_la_mesa = dict(zip(etiquetas, giros(E, h0, cruces, [(u, not u) for u in arriba], lambda p: (0, 0, 1))))

    def medir(Y):
        encontrados, alturas = buscar(Y)
        ets = emparejar(encontrados, paso.secuencia) if len(encontrados) == len(cruces) else None
        if ets is None:
            return {}, []   # ya es una falla de la secuencia
        en_el_anillo = dict(zip(ets, giros(Y, h, encontrados, alturas, lambda p: (p[0], p[1], 0))))
        mal = sorted((e for e in ets if en_el_anillo[e] != en_la_mesa[e]), key=int)
        return {}, [] if not mal else [
            f"Paso {paso.n}: {len(mal)} de {len(ets)} cruces del anillo giran al contrario que en el paso "
            f"anterior ({', '.join(mal)}): es el nudo en espejo."]

    res = _resultado(paso.n, X, h, paso.secuencia, None, buscar=buscar, medir=medir)
    res.anillo = anillo
    return res


def giros(X, h: float, cruces: list[Cruce], alturas, afuera) -> list[int]:
    """Hacia dónde gira cada cruce (+1 o −1) para quien lo mira desde `afuera(punto)`: el signo del giro
    del tramo de encima al de abajo. El nudo en espejo tiene todos al contrario, con la misma secuencia."""
    s = np.arange(len(X)) * h
    T = np.gradient(X, axis=0)

    def en(M, t):
        return np.array([np.interp(t, s, M[:, k]) for k in range(3)])

    out = []
    for c, (za, zb) in zip(cruces, alturas):
        so, su = (c.sa, c.sb) if za > zb else (c.sb, c.sa)
        out.append(1 if float(np.cross(en(T, so), en(T, su)) @ np.asarray(afuera(en(X, so)), float)) > 0 else -1)
    return out


# --------------------------------------------------------------------------
# La cuerda
# --------------------------------------------------------------------------
def alisar(X, u, radio: float, plano, h_plano: float) -> tuple[np.ndarray, float]:
    """La cuerda X del anillo, relajada con rigidez: en cada vuelta se dobla lo menos posible (un paso
    implícito de flexión, con un poco de tensión), las dos pasadas se acercan hasta tocarse, y se
    separan los tramos que chocan y lo que entra en el hueco, un cilindro de `radio` que no se ve. Las
    puntas se quedan en su lugar. `u` es la posición de cada punto a lo largo del trazado `plano`, que va
    a paso `h_plano`: de él salen las pasadas vecinas. Devuelve la cuerda a paso parejo y su paso."""
    X, u, rep, h = _remuestrear(X.copy(), np.asarray(u, float), Reparto.una(len(X)), H)
    for it in range(ITERACIONES):
        if it % CADA == 0:
            X, u, rep, h = _remuestrear(X, u, rep, H)
            B = _rigidez(len(X))
            salto, r, libre = rep.salto(h), rep.radio, np.ones(len(X), bool)
            i, j = _vecinas(u, plano, h_plano)
        puntas = X[:2].copy(), X[-2:].copy()
        X = solveh_banded(B, X)
        if len(i):
            d = X[j] - X[i]
            largo = np.linalg.norm(d, axis=1)
            m = largo > JUNTAS
            X[i[m]] += JUNTAR / 2 * ((largo[m] - JUNTAS) / largo[m])[:, None] * d[m]
        X[:2], X[-2:] = puntas
        for _ in range(CORRECCIONES):
            _limitar_curva(X, h, libre, rmin=1.1, ganancia=0.35)
            _colisiones(X, salto, libre, rep, r)
            _sacar(X, radio)
    X, u, rep, h = _remuestrear(X, u, rep, H)
    salto, r, libre = rep.salto(h), rep.radio, np.ones(len(X), bool)
    for _ in range(FINALES):
        _limitar_curva(X, h, libre, rmin=1.1, ganancia=0.25)
        _colisiones(X, salto, libre, rep, r)
        _sacar(X, radio)
        _largos(X, h, libre, pasadas=4)
    return X, h


def _sacar(X, radio: float) -> None:
    """Saca del hueco los puntos que entraron, en dirección radial."""
    r = np.hypot(X[:, 0], X[:, 1])
    m = r < radio
    X[m, :2] *= (radio / np.maximum(r[m], 1e-9))[:, None]


def _rigidez(n: int) -> np.ndarray:
    """I + RIGIDEZ·D2ᵀD2 + TENSION·D1ᵀD1 de n puntos con los extremos libres, en la forma de bandas de
    solveh_banded (la de arriba)."""
    dos, una, diag = np.zeros(n), np.zeros(n), np.ones(n)
    for k, c in enumerate((1.0, 4.0, 1.0)):
        diag[k:n - 2 + k] += RIGIDEZ * c
    una[1:n - 1] -= 2 * RIGIDEZ
    una[2:] -= 2 * RIGIDEZ
    dos[2:] += RIGIDEZ
    diag[:-1] += TENSION
    diag[1:] += TENSION
    una[1:] -= TENSION
    return np.stack([dos, una, diag])


def _vecinas(u, plano, h_plano: float) -> tuple[np.ndarray, np.ndarray]:
    """Para cada punto que tiene otra pasada al lado en el plano, el punto más cercano de ella."""
    s = np.arange(len(plano)) * h_plano
    P = np.stack([np.interp(u, s, plano[:, k]) for k in range(2)], 1)
    t = np.gradient(P, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    pares = cKDTree(P).query_pairs(CERCA, output_type="ndarray")
    a, b = pares[:, 0], pares[:, 1]
    m = (np.abs(u[a] - u[b]) > LEJOS) & (np.abs((t[a] * t[b]).sum(1)) > PARALELAS)
    a, b = a[m], b[m]
    a, b = np.concatenate([a, b]), np.concatenate([b, a])
    d = np.linalg.norm(P[a] - P[b], axis=1)
    orden = np.lexsort((b, d, a))
    a, b = a[orden], b[orden]
    primero = np.concatenate([[True], a[1:] != a[:-1]]) if len(a) else np.zeros(0, bool)
    return a[primero], b[primero]


def _cortar(X, h: float, radio: float) -> tuple[np.ndarray, float]:
    """La cuerda con los dos extremos cortados a CORTE de su último cruce, otra vez a paso parejo."""
    cruces, _ = _cruces(X, h, np.ones(len(X), bool), Anillo(radio, 0.0, 0.0))
    s = np.arange(len(X)) * h
    pasadas = [p for p, _, _ in ocurrencias(cruces)] or [s[0], s[-1]]
    a, b = max(0.0, pasadas[0] - CORTE), min(float(s[-1]), pasadas[-1] + CORTE)
    g = np.linspace(a, b, int(round((b - a) / H)) + 1)
    return np.stack([np.interp(g, s, X[:, k]) for k in range(3)], 1), float(g[1] - g[0])


# --------------------------------------------------------------------------
# El terminado
# --------------------------------------------------------------------------
def girado(r: Resultado) -> Resultado:
    """El anillo terminado, visto por detrás: el mismo, girado media vuelta alrededor de su eje. Es un
    giro rígido: la cuerda no se relaja otra vez y la secuencia no cambia."""
    X = r.puntos * [-1.0, -1.0, 1.0]
    return replace(r, puntos=X, resaltado=None, cruces={e: (-x, -y) for e, (x, y) in r.cruces.items()})


def extremos_a_la_vista(r: Resultado, polar: float, az: float) -> tuple[bool, bool]:
    """Si se ven el firme y el chicote del anillo desde una vista de render/escena.js, o si los tapa otro
    tramo. En la ficha, un extremo tapado no lleva su nombre."""
    v = np.array([math.sin(polar) * math.sin(az), -math.sin(polar) * math.cos(az), math.cos(polar)])
    cerca = int(round(2 * CORTE / r.h))
    out = []
    for punta, resto in ((r.puntos[0], r.puntos[cerca:]), (r.puntos[-1], r.puntos[:-cerca])):
        d = resto - punta
        delante = d @ v
        al_lado = np.linalg.norm(d - delante[:, None] * v, axis=1)
        out.append(not bool(((delante > 0) & (al_lado < R)).any()))
    return out[0], out[1]
