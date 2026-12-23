"""El viento del motor: la velocidad del aire en cada lugar y en cada instante, y lo que le hace a una
tela y a una cuerda.

**El campo** (`Campo`) es una función del lugar y del tiempo, con semilla fija y sin estado: dos corridas
dan lo mismo, y cualquier cuadro se puede pedir solo. Es la suma de:

- **la media,** con su perfil logarítmico (más despacio cerca de la tierra), que sube en `subir` s y, si
  se pide, amaina;
- **las ráfagas** (`Racha`), cada una con su hora, su fuerza y su ancho de través, con la forma de la
  racha extrema de la IEC 61400-1 (`sombrero`): el viento afloja un poco, sube y vuelve a aflojar. Viajan
  con el viento: en un lugar corriente abajo llegan después;
- **la turbulencia:** una suma de modos de Fourier con el espectro de von Kármán, cada uno perpendicular
  a su número de onda (sin divergencia), que viaja con la velocidad media (la hipótesis de Taylor) y
  late de a poco. La intensidad es distinta a lo largo, de través y en vertical, y crece con el viento
  del momento.

**El aire sobre las cosas** se linealiza en cada subpaso: por nodo, una matriz A (3 × 3, semidefinida
positiva) y una fuerza f0 con F = f0 − A·v, así que entra implícito en la velocidad y no inestabiliza.

- En una tela (`aire_en_tela`), por vértice: la presión ½ρ·Cn·|v|·vₙ por su normal, con v la velocidad
  del aire respecto de la tela, y un arrastre ½ρ·Ct·|v|·v a lo largo. Es la ley de una placa inclinada:
  la fuerza crece con el seno del ángulo. La tela mueve además una capa de aire con ella (la masa
  agregada, ρ·capa por área, en la dirección de su normal): una lona de 150 g/m² mueve 330 g/m² de aire,
  y sin eso se mueve como papel.
- En una cuerda (`aire_en_cuerda`), el arrastre de un cilindro: ½ρ·Cd·grosor·largo·|v⊥|·v⊥.

Las posiciones van en d (8 mm) y las fuerzas en N; el aire, en m/s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .materiales import CUERDA_8MM

D_M = CUERDA_8MM.diametro_m      # m: la unidad de largo del motor
RHO = 1.1                        # kg/m³: el aire a unos 1000 m de altura
CN = 1.2                         # la presión sobre una placa, de frente
CT = 0.03                        # y el arrastre a lo largo
CAPA = 0.30                      # m: la capa de aire que mueve la tela
CD = 1.1                         # el arrastre de un cilindro (a 4 m/s, una cuerda de 8 mm va a Re = 2000)
Z0 = 0.06                        # m: la rugosidad de un claro con pasto y árboles
VIAJA = 0.8                      # las ráfagas y la turbulencia viajan a esto de la media


def _suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def sombrero(u):
    """La racha extrema de la IEC 61400-1 («sombrero mexicano»), para u de 0 a 1 y con su pico en 1 en
    u = ½: −0,37·sen(3πu)·(1 − cos 2πu), normalizada. Antes y después del pico baja hasta −0,36."""
    u = np.asarray(u, float)
    f = -0.5 * np.sin(3 * math.pi * u) * (1 - np.cos(2 * math.pi * u))
    return np.where((u > 0) & (u < 1), f, 0.0)


@dataclass(frozen=True)
class Racha:
    """Una ráfaga: cuándo pasa su pico por el origen del campo (s), cuánto dura entera (s), cuánto sube
    (m/s), y dónde tiene su centro y su ancho de través (m)."""
    t: float
    dura: float
    sube: float
    centro: float = 0.0
    ancho: float = 3.0


@dataclass
class Campo:
    """El viento. `direccion`: hacia dónde sopla (horizontal). `media` (m/s) es la de la altura `z_ref`."""
    direccion: np.ndarray
    media: float = 4.2
    desde: float = 0.0                        # s: empieza a soplar
    subir: float = 1.7                        # s: lo que tarda en llegar a la media
    hasta: float = math.inf                   # s: desde aquí amaina
    amaina: float = 1.5                       # s: lo que tarda en parar
    rachas: tuple = ()
    intensidad: tuple = (0.20, 0.15, 0.11)    # la turbulencia a lo largo, de través y vertical, sobre la media
    largo: float = 4.0                        # m: la escala de los remolinos grandes
    onda: tuple = (0.45, 14.0)                # m: de qué largo de onda a cuál van los modos
    modos: int = 64
    late: float = 0.35                        # lo que late cada modo, sobre k·u'
    semilla: int = 3
    z0: float = Z0
    z_ref: float = 1.9                        # m
    centro: tuple = (0.0, 0.0, 0.0)           # d: el origen de las ráfagas

    def __post_init__(self):
        w = np.asarray(self.direccion, float)
        self.w = w / np.linalg.norm(w)
        self.c = np.array([-self.w[1], self.w[0], 0.0])
        rng = np.random.default_rng(self.semilla)
        n = self.modos
        # Los números de onda, parejos en logaritmo, cada uno con su dirección al azar en la esfera.
        bordes = np.geomspace(2 * math.pi / self.onda[1], 2 * math.pi / self.onda[0], n + 1)
        k = np.sqrt(bordes[:-1] * bordes[1:])
        kL = k * self.largo
        amplitud = np.sqrt(kL ** 4 / (1 + kL ** 2) ** (17.0 / 6.0) * np.diff(bordes))
        mu, th = rng.uniform(-1, 1, n), rng.uniform(0, 2 * math.pi, n)
        r = np.sqrt(1 - mu ** 2)
        kv = np.column_stack([r * np.cos(th), r * np.sin(th), mu])
        ref = np.where(np.abs(kv[:, 2:3]) < 0.9, [[0.0, 0.0, 1.0]], [[1.0, 0.0, 0.0]])
        a = np.cross(kv, ref)
        a /= np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]
        b = np.cross(kv, a)
        g = rng.uniform(0, 2 * math.pi, n)[:, None]
        self._k = kv * k[:, None]             # en el marco (a lo largo, de través, arriba)
        self._A = amplitud[:, None] * (np.cos(g) * a + np.sin(g) * b)
        self._B = amplitud[:, None] * (-np.sin(g) * a + np.cos(g) * b)
        if n:
            # A las intensidades pedidas, que no son iguales en las tres direcciones: eso rompe un poco
            # la divergencia nula (queda en un 14 % de la de un campo cualquiera).
            var = 0.5 * np.sum(self._A ** 2 + self._B ** 2, axis=0)
            escala = np.asarray(self.intensidad, float) / np.sqrt(np.maximum(var, 1e-30))
            self._A, self._B = self._A * escala, self._B * escala
        self._om = self.late * rng.normal(size=n) * k * float(np.mean(self.intensidad))
        self._viaja = max(VIAJA * self.media, 1.0)

    def perfil(self, z):
        """El perfil logarítmico: la parte de la velocidad de `z_ref` que hay a la altura z (m)."""
        return np.log((np.maximum(z, 0.0) + self.z0) / self.z0) / math.log((self.z_ref + self.z0) / self.z0)

    def fondo(self, t: float, s=0.0, c=0.0):
        """La velocidad a lo largo del viento (m/s), con sus ráfagas y sin turbulencia, en el tiempo t y en
        el lugar a `s` m a lo largo del viento y `c` de través."""
        s, c = np.asarray(s, float), np.asarray(c, float)
        tau = t - s / self._viaja
        u = self.media * _suave((tau - self.desde) / self.subir)
        for r in self.rachas:
            u = u + r.sube * sombrero((tau - r.t) / r.dura + 0.5) * np.exp(-0.5 * ((c - r.centro) / r.ancho) ** 2)
        if math.isfinite(self.hasta):
            u = u * (1.0 - _suave((tau - self.hasta) / self.amaina))
        return np.maximum(u, 0.0)

    def velocidad(self, P, t: float) -> np.ndarray:
        """La velocidad del aire (m/s) en los puntos P (n, 3), en d, en el tiempo t (s)."""
        P = np.asarray(P, float)
        Q = (P - np.asarray(self.centro, float)) * D_M
        s, c, z = Q @ self.w, Q @ self.c, P[:, 2] * D_M
        u = self.fondo(t, s, c) * self.perfil(z)
        T = np.zeros((len(P), 3))
        if self.modos:
            fase = np.column_stack([s - self._viaja * t, c, z]) @ self._k.T + self._om * t
            T = (np.cos(fase) @ self._A + np.sin(fase) @ self._B) * float(self.fondo(t))
        out = (u + T[:, 0])[:, None] * self.w + T[:, 1:2] * self.c
        out[:, 2] += T[:, 2]
        return out


# --------------------------------------------------------------------------
# El aire sobre las cosas
# --------------------------------------------------------------------------
_I3 = np.eye(3)


def aire_en_tela(normales, area, V, W, rho: float = RHO, cn: float = CN, ct: float = CT, capa: float = CAPA):
    """El aire sobre una tela: `normales` (n, 3) y `area` (n,), en m², de cada vértice; su velocidad V, en
    d/s, y la del aire W, en m/s. Da A (n, 3, 3), f0 (n, 3) y la masa agregada (n, 3, 3), en las unidades
    del motor: F = f0 − A·v."""
    mod = np.linalg.norm(W - V * D_M, axis=1)
    nn = normales[:, :, None] * normales[:, None, :]
    a, b = 0.5 * rho * cn * area * mod, 0.5 * rho * ct * area * mod
    M = (a - b)[:, None, None] * nn + b[:, None, None] * _I3
    return M * D_M, np.einsum("nij,nj->ni", M, W), (rho * capa * area * D_M)[:, None, None] * nn


# La presión del viento en un cuerpo cerrado, sobre ½ρ·v², según el coseno entre su normal hacia afuera y el viento: de
# frente empuja; de lado y por detrás, tira hacia afuera. Redondeada de las paredes y los techos de dos aguas de la
# EN 1991-1-4 (7.2.2 y 7.2.5): +0,8 de frente, −0,8 de lado y −0,45 por detrás.
CPE = ((-1.0, 0.8), (-0.7, 0.6), (-0.35, 0.0), (0.0, -0.8), (1.0, -0.45))
CPI = -0.3                       # adentro, con la puerta del lado de donde el viento se va


def aire_en_cuerpo(normales, area, V, W, rho: float = RHO, cn: float = CN, ct: float = CT, capa: float = CAPA,
                   cpi: float = CPI, cpe: tuple = CPE):
    """El aire sobre una tela que encierra otro aire (la tienda, la lona sobre la pila), con las `normales` hacia afuera:
    la diferencia entre la presión de adentro y la de afuera, que infla el techo y las paredes de sotavento, en lugar de
    la de una placa suelta (`aire_en_tela`), que las empujaría como si el viento pasara por la tela. Al moverse, la frena
    como a una placa. Da lo mismo que `aire_en_tela`."""
    A, f0, Ma = aire_en_tela(normales, area, V, W, rho, cn, ct, capa)
    v = np.linalg.norm(W, axis=1)
    c = np.einsum("ni,ni->n", W, normales) / np.maximum(v, 1e-9)
    f0 = f0 - np.einsum("ni,ni->n", f0, normales)[:, None] * normales
    x, y = np.array(cpe).T
    return A, f0 + (0.5 * rho * v * v * area * (cpi - np.interp(c, x, y)))[:, None] * normales, Ma


def aire_en_cuerda(X, largos, V, W, grosor: float = 1.0, rho: float = RHO, cd: float = CD):
    """El aire sobre una cuerda de `grosor` d con los nodos en X (n, 3), los largos de sus tramos (d), su
    velocidad V (d/s) y la del aire W (m/s). Da A (n, 3, 3) y f0 (n, 3): F = f0 − A·v."""
    d = np.diff(X, axis=0)
    tg = np.zeros_like(X)
    tg[:-1] += d
    tg[1:] += d
    tg /= np.maximum(np.linalg.norm(tg, axis=1), 1e-12)[:, None]
    L = (np.r_[largos, 0.0] + np.r_[0.0, largos]) / 2 * D_M
    P = _I3 - tg[:, :, None] * tg[:, None, :]
    v = np.linalg.norm(np.einsum("nij,nj->ni", P, W - V * D_M), axis=1)
    M = (0.5 * rho * cd * grosor * D_M * L * v)[:, None, None] * P
    return M * D_M, np.einsum("nij,nj->ni", M, W)
