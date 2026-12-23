"""El pasto cercano que se mece un poco con el viento de la escena (Gabriel, 23 dic: «Sí, que se meza»;
tasks/t/prueba-pasto.md): las cuentas. Qué escenas y qué tomas lo llevan, en nudos/mece33.py.

Solo numpy, como nudos/pasto.py y nudos/escenas.py, porque Blender no trae más; el viento se pide solo en `de_lote`, que
corre fuera de Blender. Todo va en diámetros de cuerda (1 d = 8 mm), con la tierra en z = 0, y
el tiempo, en segundos.

- **El viento es el de la escena** (nudos/fisica/viento.py, `Campo`), a `ALTURA` del suelo. `Mece.doblez` dice cuánto y
  hacia dónde se dobla el pasto en un lugar y en un instante: crece con el cuadrado del viento, como su empuje, promediado en
  los últimos `RESPUESTA` s, lo que tarda una brizna en seguirlo. No guarda estado: cualquier cuadro se pide solo.
- **Cada brizna gira alrededor de su raíz,** más cuanto más cerca de la punta (`doblar`): la raíz no se mueve y el largo casi
  no cambia. Las largas ceden más que las cortas y cada una se mece un poco a su paso (`briznas`).
- **Solo el pasto cercano:** entero hasta `cerca` d del foco y nada desde `lejos`. En las escenas, el foco es la cámara
  (`Mece.desde`). El suelo, la tierra y las hojas caídas no se mueven nunca.
- **Nada toca la cuerda:** junto a lo que no se puede atravesar (la cuerda, la estaca) el pasto se queda quieto (`calma`).

render/blender/mece.py hace esta misma cuenta en la tarjeta, sin guardar una malla por cuadro: el doblez de cada cuadro va en
una imagen chica (`Mece.mapa`, calculada antes) y las cuentas de `briznas`, en la malla, una sola vez.

Va aparte a propósito: nudos/pasto.py, nudos/escenas.py y render/blender/utileria.py están en la huella de «En la práctica»
(`armado.CODIGO_PRACTICA`), y tocarlos vuelve a dibujar todos los nudos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

import numpy as np

from . import escenas as E, pasto as P

if TYPE_CHECKING:
    from .fisica.viento import Campo

SEMILLA = 431
ALTURA = 125.0            # d: a qué altura se mide el viento (1 m). Junto al suelo es más lento, y eso ya va en la fuerza
RESPUESTA = 0.35          # s: lo que tarda una brizna en seguir al viento
PASOS = 8                 # en cuántos instantes de esos se toma
LADO = 64                 # los puntos por lado del mapa
LARGO = 5.0               # d: una brizna de este largo (4 cm) se dobla lo que dice la fuerza
CEDE = (0.35, 1.5)        # lo que cede la más corta y la más larga, contra esa
PAREJO = (0.8, 1.0)       # y con el movimiento parejo: la corta se inclina casi como la larga, y las matas también
SUELTA = 0.25             # lo que cambia de una brizna a otra del mismo largo
PULSO, VAIVEN = 1.4, 0.16   # Hz y parte del doblez: el vaivén propio de cada brizna
ONDA = (0.055, 0.041)     # rad/d: cómo cambia el vaivén de un lugar al de al lado: las vecinas van casi juntas
DESFASA = 0.7             # rad: y lo que se aparta cada una
ALTO_MATA = 10.0          # d: a esta altura, una mata de pasto.py se dobla lo que dice la fuerza
CALMA = (0.4, 5.0)        # d: junto a la cuerda, nada; desde aquí, entero
SE_CORRE = 0.40           # lo más que se corre de lado la punta de una mata, contra su alto, con «un poco más»: a esa distancia, entera

# Las fuerzas para elegir: lo que se inclina la punta de una brizna de 4 cm en la ráfaga más fuerte (rad). La tercera, por si
# la segunda no se nota a velocidad real.
FUERZAS = {"apenas": 0.10, "un-poco-mas": 0.20, "el-doble": 0.40}


@dataclass
class Mece:
    """El movimiento del pasto de una escena, cerca de `foco` (en planta) y de su altura `alto`: el punto del suelo que se mira
    (la prueba) o la cámara (`desde`)."""
    campo: Campo
    fuerza: float
    foco: tuple[float, float]
    cerca: float = 110.0
    lejos: float = 300.0
    alto: float = 0.0

    def __post_init__(self):
        w = getattr(self.campo, "campo", self.campo)      # el que cambia de dirección (escenas33/viento.py, `Gira`) lleva otro adentro
        # El viento más fuerte de la escena, sin su turbulencia: ahí el doblez vale la fuerza.
        self.tope = (w.media + max((r.sube for r in w.rachas), default=0.0)) * float(w.perfil(ALTURA * 0.008))

    def desde(self, pos) -> Mece:
        """El mismo movimiento, visto desde una cámara en `pos`: se cuenta lo lejos que queda de ella cada lugar."""
        return replace(self, foco=(float(pos[0]), float(pos[1])), alto=float(pos[2]))

    def alcance(self, x, y) -> np.ndarray:
        """Cuánto se mueve el pasto de cada lugar: 1 cerca del foco y 0 lejos."""
        d = np.hypot(np.asarray(x, float) - self.foco[0], np.asarray(y, float) - self.foco[1])
        return 1.0 - P.suave(np.hypot(d, self.alto), self.cerca, self.lejos)

    def doblez(self, x, y, t: float) -> np.ndarray:
        """Cuánto (rad) y hacia dónde se dobla el pasto en cada lugar, en el tiempo t: (n, 2), en planta."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        Q = np.column_stack([x.ravel(), y.ravel(), np.full(x.size, ALTURA)])
        s = (np.arange(PASOS) + 0.5) / PASOS
        pesos = np.sin(math.pi * s) ** 2
        D = np.zeros((len(Q), 2))
        for u, p in zip(s, pesos / pesos.sum()):
            v = self.campo.velocidad(Q, t - u * RESPUESTA)[:, :2]
            D += p * v * np.hypot(v[:, 0], v[:, 1])[:, None]
        D *= (self.fuerza / self.tope ** 2 * self.alcance(Q[:, 0], Q[:, 1]))[:, None]
        # Con un remolino fuerte no se pasa de largo.
        n = np.hypot(D[:, 0], D[:, 1])
        return D * (1.5 * self.fuerza * np.tanh(n / (1.5 * self.fuerza)) / np.maximum(n, 1e-12))[:, None] if self.fuerza else D

    def mapa(self, t: float, lado: int = LADO) -> np.ndarray:
        """El doblez en una rejilla de lado × lado, de foco − lejos a foco + lejos: [fila (y), columna (x), 2]. El valor de
        cada punto es el del centro de su cuadrito, como en una imagen."""
        c = ((np.arange(lado) + 0.5) / lado * 2 - 1) * self.lejos
        x, y = np.meshgrid(self.foco[0] + c, self.foco[1] + c)
        return self.doblez(x, y, t).reshape(lado, lado, 2).astype(np.float32)


def vaiven(fase, t: float) -> np.ndarray:
    """El vaivén de cada brizna, sobre su doblez."""
    return 1.0 + VAIVEN * np.sin(2 * math.pi * PULSO * t + np.asarray(fase, float))


def doblar(V, raiz, doblez, cede) -> np.ndarray:
    """Los puntos V (n, 3) girados alrededor de su raíz hacia donde dice `doblez` (n, 2), por `cede` (n,): 0 en la raíz."""
    V, raiz, D = (np.asarray(a, float) for a in (V, raiz, doblez))
    n = np.hypot(D[:, 0], D[:, 1])
    a = n * np.asarray(cede, float)
    u = np.divide(D, np.maximum(n, 1e-12)[:, None])
    r = V - raiz
    al = r[:, 0] * u[:, 0] + r[:, 1] * u[:, 1]          # a lo largo del viento
    ca, sa = np.cos(a), np.sin(a)
    al2, z2 = ca * al + sa * r[:, 2], -sa * al + ca * r[:, 2]
    out = V.copy()
    out[:, :2] += (al2 - al)[:, None] * u
    out[:, 2] += z2 - r[:, 2]
    return out


# --------------------------------------------------------------------------
# El césped, brizna por brizna
# --------------------------------------------------------------------------
def briznas(nivel: int, V, estorbos=None, cede=CEDE) -> dict:
    """De los vértices de un nivel del césped, como los da escenas.briznas (cada brizna, sus vértices seguidos): la raíz
    de cada vértice, cuánto cede y su fase. `estorbos`: lo que no se puede tocar (`calma`). `cede`: CEDE o PAREJO."""
    cortes = np.asarray(E.NIVELES[nivel][4], float)
    nv = 2 * (len(cortes) - 1) + 1
    B = np.asarray(V, float).reshape(-1, nv, 3)
    s = np.r_[np.repeat(cortes[:-1], 2), 1.0]
    raiz = B[:, :2].mean(1)
    medio = np.concatenate([B[:, :-1].reshape(len(B), -1, 2, 3).mean(2), B[:, -1:]], 1)
    largo = np.linalg.norm(np.diff(medio, axis=1), axis=2).sum(1)
    rng = np.random.default_rng((SEMILLA, 31, nivel, len(B)))
    cede = np.clip(largo / LARGO, *cede) * rng.uniform(1 - SUELTA, 1 + SUELTA, len(B))
    if estorbos:
        cede = cede * calma(medio, estorbos)
    fase = raiz[:, 0] * ONDA[0] + raiz[:, 1] * ONDA[1] + rng.normal(0, DESFASA, len(B))
    return {"raiz": np.repeat(raiz, nv, 0).astype(np.float32), "cede": (cede[:, None] * s).ravel().astype(np.float32),
            "fase": np.repeat(fase, nv).astype(np.float32)}


def vecinos(Q, eje, tope: float) -> np.ndarray:
    """Los puntos de Q que pueden estar a menos de `tope` de alguno de `eje`, en planta: los demás no se miran."""
    q, c = (np.floor(np.asarray(X, float)[:, :2] / tope).astype(int) for X in (Q, eje))
    a, lados = c.min(0) - 1, c.max(0) - c.min(0) + 3
    hay = np.zeros(lados, bool)
    for dx in (0, 1, 2):
        for dy in (0, 1, 2):
            hay[c[:, 0] - a[0] - 1 + dx, c[:, 1] - a[1] - 1 + dy] = True
    q -= a
    i = np.flatnonzero(((q >= 0) & (q < lados)).all(1))
    return i[hay[q[i, 0], q[i, 1]]]


def cerca_de(Q, eje, tope: float) -> np.ndarray:
    """La distancia de cada punto de Q (n, k) al más cercano de `eje` (m, k), y `tope` si es más. Sin scipy."""
    Q, eje = np.asarray(Q, float), np.asarray(eje, float)
    out = np.full(len(Q), float(tope))
    if not len(Q) or not len(eje):
        return out
    van = vecinos(Q, eje, tope)
    # El eje por tramos seguidos: cada uno mira solo los puntos de su caja.
    for E_ in np.array_split(eje, max(1, len(eje) // 64)):
        i = van[((Q[van] > E_.min(0) - tope) & (Q[van] < E_.max(0) + tope)).all(1)]
        for j in np.array_split(i, max(1, len(i) // 20000)):
            out[j] = np.minimum(out[j], np.sqrt(((Q[j, None] - E_[None]) ** 2).sum(-1).min(1)))
    return out


def alcanza(xy, desde, lejos: float) -> np.ndarray:
    """Los lugares xy (n, 2) que quedan a menos de `lejos` d de alguna de las cámaras `desde` (m, 3): los demás no se mueven en
    ningún cuadro."""
    xy, desde = np.asarray(xy, float), np.unique(np.round(np.asarray(desde, float) / 5.0), axis=0) * 5.0
    out = np.zeros(len(xy), bool)
    for c in desde:
        out |= ((xy - c[:2]) ** 2).sum(1) + c[2] ** 2 < (lejos + 5.0) ** 2
    return out


def calma(B, estorbos, margen=CALMA) -> np.ndarray:
    """De 0 a 1, cuánto se deja mover cada brizna B (n, k, 3): nada si alguno de sus puntos llega a CALMA[0] d de algo que
    no se puede atravesar, y entero desde CALMA[1]. `estorbos`: [(puntos (m, 3), radio)], el eje de cada cosa."""
    B = np.asarray(B, float)
    k = np.linspace(0, B.shape[1] - 1, 3 * (B.shape[1] - 1) + 1)
    i = np.minimum(k.astype(int), B.shape[1] - 2)
    Q = B[:, i] + (k - i)[None, :, None] * (B[:, i + 1] - B[:, i])
    out = np.ones(len(B))
    for eje, r in estorbos:
        d = cerca_de(Q.reshape(-1, 3), eje, r + margen[1] + 0.1)
        out = np.minimum(out, P.suave(d.reshape(len(B), -1).min(1) - r, *margen))
    return out


# --------------------------------------------------------------------------
# Las matas de pasto.py (copias de una plantilla)
# --------------------------------------------------------------------------
def matas(puntos: dict, alcances, estorbos=None, parejo=None, tanda: int = 0) -> np.ndarray:
    """Cuánto cede cada mata (una copia en cada punto): distinta de una a otra, y quieta junto a lo que no se puede tocar.
    `alcances`: el alto y el alcance de cada plantilla (pasto.medidas). `parejo` (PAREJO): la punta se inclina casi lo mismo
    sea cual sea el alto, y la mata que no llega a la altura de la cuerda se mece debajo de ella; sin él, según su altura, y
    la calma se cuenta en planta. `tanda`: 0 las matas de pasto.py; otra, cada planta suelta."""
    n = len(puntos["pos"])
    cede = np.random.default_rng((SEMILLA, 32, tanda) if tanda else (SEMILLA, 32)).uniform(1 - SUELTA, 1 + SUELTA, n)
    M = np.asarray(alcances, float)[puntos["cual"]] * np.asarray(puntos["tam"], float)[:, None]
    if parejo:
        h = np.maximum(M[:, 0] / ALTO_MATA, 1e-3)
        cede = cede * np.clip(h, *parejo) / h
    if estorbos and n and parejo:
        for eje, r in estorbos:
            cede = cede * P.suave(hueco(puntos["pos"], M, eje) - r, CALMA[0], np.maximum(1.5, SE_CORRE * M[:, 0]))
    elif estorbos and n:
        for eje, r in estorbos:
            eje = np.asarray(eje, float)
            eje = eje[eje[:, 2] < M[:, 0].max() + r + CALMA[1]]
            if len(eje):
                d = cerca_de(np.asarray(puntos["pos"], float)[:, :2], eje[:, :2], r + M[:, 1].max() + CALMA[1] + 0.1)
                cede = cede * P.suave(d - r - M[:, 1], *CALMA)
    return cede.astype(np.float32)


def hueco(pos, M, eje) -> np.ndarray:
    """Lo que hay de cada mata, tomada como un cilindro de su alto y su alcance (M), al eje de una cosa."""
    pos, M, eje = (np.asarray(a, float) for a in (pos, M, eje))
    out = np.full(len(pos), 1e9)
    if not len(pos) or not len(eje):
        return out
    # Más lejos que esto ya se mece entera (`matas`).
    van = vecinos(pos, eje, float(M[:, 1].max() + SE_CORRE * M[:, 0].max()) + 5.0)
    for E_ in np.array_split(eje, len(eje) // 400 + 1):
        for i in np.array_split(van, len(van) // 1000 + 1):
            p, m = pos[i], M[i]
            plano = np.hypot(p[:, None, 0] - E_[None, :, 0], p[:, None, 1] - E_[None, :, 1])
            h = np.hypot(np.maximum(plano - m[:, 1:], 0), np.maximum(E_[None, :, 2] - p[:, 2:] - m[:, :1], 0)).min(1)
            out[i] = np.minimum(out[i], h)
    return out


def cede_en_mata(z, cede, tope: float | None = CEDE[1]) -> np.ndarray:
    """Cuánto cede un punto de una mata a la altura z: 0 en la tierra. Con el movimiento parejo va sin `tope`: ya lo trae `matas`."""
    return np.asarray(cede, float) * np.clip(np.asarray(z, float) / ALTO_MATA, 0.0, tope)


def de_lote(m: dict) -> Mece:
    """El movimiento que pide un lote: {"campo": los números de `Campo`, "fuerza", "foco", "cerca", "lejos"}."""
    from .fisica.viento import Campo, Racha
    c = dict(m["campo"])
    c["direccion"] = np.asarray(c["direccion"], float)
    c["rachas"] = tuple(Racha(**r) for r in c.get("rachas", ()))
    return Mece(Campo(**c), float(m["fuerza"]), tuple(m["foco"]), float(m.get("cerca", 110.0)), float(m.get("lejos", 300.0)))
