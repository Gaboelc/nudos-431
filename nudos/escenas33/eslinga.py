"""«En la práctica» de la eslinga de barril: el balde lleno que sube de la orilla del arroyo (`balde-del-arroyo`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 4,** en el balde lleno de la orilla, en el lugar de la copia (`lugares._poner_eslinga`): el medio nudo se hace
   sobre la boca, se abre y baja por el borde. Las dos puntas suben y se unen encima con un as de guía, como dice el paso 4 de la
   ficha, con el atado de su video: no se vuelve a atar. El asa está caída, para que el anillo pueda bajar.
2. **Tensar** (después de un corte), con el porqué: la cuerda se tensa desde el puente, el anillo se cierra y los extremos que
   suben lo enganchan, como en el apretado del atado.
3. **Despegar y subir:** el balde sube derecho, despacio y parejo, hasta el puente. La eslinga y el as de guía van con él.

La pieza: la cuerda entera en `X`, de la punta que queda en el piso del puente al chicote, y el balde y su asa en `movimientos`,
sobre su lugar. El firme cuelga de `Palo` todo el tiempo: lo que gasta el nudo baja de ahí, fuera del cuadro. Lo que mide de más
el chicote mientras se pasa por el medio nudo está en el suelo, detrás del balde, donde sube la cuerda.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from . import tronco as T
from .pieza import Escena33

ESCENA = "balde-del-arroyo"
GUIA = "as-de-guia"
Z = np.array([0.0, 0.0, 1.0])
H = 0.2                 # d: entre nodo y nodo de la cuerda
GIRO = 76.0             # grados: la eslinga en el balde, como en el lugar: los dos enganches, adelante (−y) y atrás
CARA = 230.7            # grados: hacia dónde mira el as de guía, desde el eje del balde: a las tomas que lo ven
BOCA = 28.0             # d: del borde del balde al centro del as de guía (`lugares.NUDO_GUIA`)
FLOJAS = 0.25           # d: lo que les sobra a las dos piernas con el as de guía recién atado, antes de tensar
GUIA_VEL = 1.2          # veces la velocidad del atado del as de guía: así los pasos duran lo que la voz
SUBE_S = 2.5            # s: las manos llevan las dos puntas del suelo al as de guía
TENSA_S = 5.0           # s
DESPEGA = (25.0, 3.0, 1.0)      # d y s: lo que se despega el balde de la tierra, en cuánto, y lo que se ve quieto en el aire
LLEGA = (62.0, 6.0)     # d y s: hasta dónde sube y lo que tarda: el fondo queda por encima del piso del puente
FIRME = 17.0            # d: la cuerda floja del firme, del borde a la mano, mientras se ata el medio nudo
CAIDA = 86.0            # grados: el asa, apoyada en el borde (`lugares.BALDE_CAIDA`), y no casi parada como en el lugar


def _u(v) -> np.ndarray:
    return np.asarray(v, float) / np.linalg.norm(v)


def _hasta(Y, a: float, b: float) -> np.ndarray:
    """La cuerda Y del nodo a al nodo b (con decimales)."""
    i = np.arange(len(Y))
    ks = np.concatenate([[a], np.arange(math.floor(a) + 1, math.ceil(b)), [b]])
    return np.column_stack([np.interp(ks, i, Y[:, j]) for j in range(3)])


def _tramo(C, s0: float, s1: float) -> np.ndarray:
    """La curva C entre s0 y s1 d de su principio."""
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    q = np.concatenate([[s0], s[(s > s0) & (s < s1)], [s1]])
    return np.column_stack([np.interp(q, s, C[:, j]) for j in range(3)])


# --------------------------------------------------------------------------
# Del barril de la ficha al balde
# --------------------------------------------------------------------------
class Balde:
    """Lleva la eslinga del barril con tapa de la ficha al balde abierto, como `lugares.eslinga_en_el_balde`, y también lo que pasa
    sobre la tapa: en el balde, sobre la boca, de borde a borde. Cada punto queda en su mismo ángulo, a lo que estaba del barril."""

    TRAMO = (6.0, 9.8)          # d: en la ficha, entre qué alturas va el anillo: ahí la cuerda conserva su medida
    LEJOS = 1.6                 # d: más allá, lo que cuelga o se acuesta afuera se abre como el balde

    def __init__(self, centro, giro: float):
        from types import SimpleNamespace
        from scipy.ndimage import gaussian_filter1d
        from scipy.spatial import cKDTree
        from .. import lugares as L
        from ..anfitrion import COSTADO, MESA, TAPA, Barril
        from ..spec import cargar
        b = Barril(cargar("eslinga-de-barril").anfitrion)
        perfil = np.array([(0.0, 0.0), *L.BALDE[1:6], (0.0, L.BALDE[5][1])])
        km, kr, kz, kzona = Barril._contorno(SimpleNamespace(_perfil=perfil), 0.5)
        kz = kz + L.BALDE_SOBRE
        self.centro, self.giro = np.asarray(centro, float)[:2], math.radians(giro)
        self.b, self.k = (b.m, b.mr, b.mz), (km, kr, kz)
        self.arbol = cKDTree(np.column_stack([b.mr, b.mz]))
        lado, klado = b.mzona == COSTADO, kzona == COSTADO
        # Los cinco pedazos del meridiano, uno a uno: la base, su borde, el costado, el borde de la boca y la boca.
        cortes = [(float(m[z == MESA].max()), float(m[l].min()), float(m[l].max()), float(m[z == TAPA].min()), float(m[-1]))
                  for m, z, l in ((b.m, b.mzona, lado), (km, kzona, klado))]
        self.de, self.a = (np.array([0.0, *c]) for c in cortes)
        self.l0 = cortes[0][1]
        self.zs = np.arange(float(b.mz[lado].min()), float(b.mz[lado].max()), 0.02)
        self.rs = gaussian_filter1d(np.interp(self.zs, b.mz[lado], b.mr[lado]), 0.5 / 0.02, mode="nearest")
        self.kzl, self.krl = kz[klado], kr[klado]
        # La altura en el costado: lo que se estira cada d, 1 donde va el anillo y lo que haga falta abajo y arriba.
        z0, z1, (a0, a1) = float(self.zs[0]), float(self.zs[-1]), self.TRAMO
        sube, w = L.ESLINGA_ALTO[1], 0.6
        dentro = P.suave((self.zs - a0 + w) / (2 * w)) * P.suave((a1 + w - self.zs) / (2 * w))
        abajo, arriba = (1 - dentro) * (self.zs < a0 + w), (1 - dentro) * (self.zs > a1 - w)
        i = int(np.searchsorted(self.zs, (a0 + a1) / 2))
        dz = 0.02
        x = ((self.zs[i] + sube - self.kzl[0]) - dentro[:i].sum() * dz) / (abajo[:i].sum() * dz)
        y = ((self.kzl[-1] - self.zs[i] - sube) - dentro[i:].sum() * dz) / (arriba[i:].sum() * dz)
        paso = dentro + x * abajo + y * arriba
        self.alto = self.zs[i] + sube + np.concatenate([[0.0], np.cumsum(paso[:-1])]) * dz - np.sum(paso[:i]) * dz
        self.z0, self.z1 = z0, z1

    def altura(self, z) -> np.ndarray:
        """La altura en el balde de lo que en el barril está a la altura z: en el costado, estirada; por encima de la tapa, lo mismo
        por encima de la boca."""
        z = np.asarray(z, float)
        baja = T.SUELO + (z - T.SUELO) * (self.kzl[0] - T.SUELO) / (self.z0 - T.SUELO)
        tapa, boca = float(self.b[2].max()), float(self.k[2].max())
        sube = np.interp(z, [self.z1, tapa], [self.alto[-1], boca]) + np.maximum(z - tapa, 0.0)
        return np.where(z < self.z0, baja, np.where(z > self.z1, sube, np.interp(z, self.zs, self.alto)))

    def llevar(self, X) -> np.ndarray:
        X = np.asarray(X, float)
        rho, z = np.hypot(X[:, 0], X[:, 1]), X[:, 2]
        bm, br, bz = self.b
        km, kr, kz = self.k
        _, i = self.arbol.query(np.column_stack([rho, z]))
        tr, tz = np.gradient(br, bm)[i], np.gradient(bz, bm)[i]
        n = np.hypot(tr, tz)
        tr, tz = tr / n, tz / n
        m = bm[i] + (rho - br[i]) * tr + (z - bz[i]) * tz
        sobre = (rho - br[i]) * tz - (z - bz[i]) * tr
        fuera = rho - np.interp(z, self.zs, self.rs)
        # Debajo de la base y en su borde: a lo largo del meridiano, y a lo que estaba de él.
        mk = np.interp(m, self.de, self.a)
        nr, nz = np.interp(mk, km, np.gradient(kz, km)), -np.interp(mk, km, np.gradient(kr, km))
        q = np.hypot(nr, nz)
        r0, z0 = np.interp(mk, km, kr) + sobre * nr / q, np.interp(mk, km, kz) + sobre * nz / q
        # En el costado y por encima: por su altura y lo que se aparta del costado. Lo de lejos se abre como el balde; lo de encima
        # de la tapa, de borde a borde.
        z1 = self.altura(z)
        lejos = np.maximum(fuera - self.LEJOS, 0.0)
        lado = np.interp(z1, self.kzl, self.krl)
        r1 = lado + fuera + 2.0 * lejos ** 2 / (lejos + 4.0)
        borde = float(self.rs[-1])
        r1 = np.where((z > self.z1) & (rho < borde), lado * rho / borde, r1)
        debajo = (m < self.l0) & (fuera <= 0.6)
        r, z = np.where(debajo, r0, r1), np.where(debajo, z0, z1)
        a = np.arctan2(X[:, 1], X[:, 0]) + self.giro
        return np.column_stack([self.centro[0] + r * np.cos(a), self.centro[1] + r * np.sin(a), z])


def pegada(Q, centro) -> tuple:
    """Lo que va pegado al balde (la curva Q) como estorbo de lo que pasa por fuera (`por_fuera`): sus puntos sobre un cilindro, su
    radio y el del cilindro."""
    from scipy.spatial import cKDTree
    from .. import lugares as L
    Q, R = np.asarray(Q, float), float(np.mean([r for r, _ in L.BALDE[2:6]]))
    Q = T.parejos(Q, max(int(P.largo(Q) / 0.25), 2))
    d = Q[:, :2] - centro
    r, a = np.hypot(*d.T), np.arctan2(d[:, 1], d[:, 0])
    k = r > R - 3.0
    return cKDTree(np.column_stack([R * np.cos(a), R * np.sin(a), Q[:, 2]])[k]), r[k], R


def por_fuera(Q, centro, otra, separa: float = 1.0) -> np.ndarray:
    """Los puntos Q, a `separa` d por afuera de lo que va pegado al balde (`pegada`): por donde lo cruzan, le pasan por encima."""
    arbol, r1, R = otra
    d = Q[:, :2] - centro
    r, a = np.hypot(*d.T), np.arctan2(d[:, 1], d[:, 0])
    lejos, i = arbol.query(np.column_stack([R * np.cos(a), R * np.sin(a), Q[:, 2]]))
    pide = r1[i] + np.sqrt(np.maximum(separa ** 2 - lejos ** 2, 0.0))
    f = np.where((lejos < separa) & (r > R - 3.0), np.maximum(pide / np.maximum(r, 1e-6), 1.0), 1.0)
    return np.column_stack([centro + d * f[:, None], Q[:, 2]])


# --------------------------------------------------------------------------
# La cuerda floja
# --------------------------------------------------------------------------
class Cadena:
    """Una cuerda floja sostenida por sus dos puntas: no se estira, pesa, se apoya en la tierra y en el balde, y se aquieta. Las
    puntas llegan con su dirección (dos nodos en cada una)."""

    PASO, SUB = 0.5, 8      # d entre nodo y nodo, y los pasos de cada cuadro
    FRENA, RIGIDA, G = 9.0, 0.30, 600.0     # 1/s; lo que se endereza en cada paso; y d/s² (la mitad: la llevan las manos)

    def __init__(self, C, centro):
        n = max(int(round(P.largo(C) / self.PASO)) + 1, 8)
        self.P = T.parejos(np.asarray(C, float), n)
        self.V = np.zeros_like(self.P)
        self.centro = centro

    @staticmethod
    def _estirar(Q, ell: float) -> np.ndarray:
        """Los tramos de Q (menos el primero y el último, que van en las puntas), a su largo: un paso de Newton."""
        from scipy.linalg import solveh_banded
        d = np.diff(Q[1:-1], axis=0)
        c = (d ** 2).sum(1) - ell ** 2
        w = np.ones(len(d) + 1)
        w[0] = w[-1] = 0.0
        A = np.zeros((2, len(d)))
        A[1] = 4 * (w[:-1] + w[1:]) * (d ** 2).sum(1) + 1e-9
        A[0, 1:] = -4 * w[1:-1] * (d[1:] * d[:-1]).sum(1)
        x = solveh_banded(A, c, check_finite=False)[:, None] * 2 * d
        Q = Q.copy()
        Q[1:-2] += w[:-1, None] * x
        Q[2:-1] -= w[1:, None] * x
        return Q

    def cuadro(self, p, tp, q, tq, largo: float, otra=None) -> np.ndarray:
        """Un cuadro más, con las puntas en p (sale hacia tp) y q (llega hacia tq) y lo que mide ahora; `otra`, la cuerda pegada al
        balde por encima de la que pasa (`pegada`)."""
        from ..lugares import fuera_del_balde
        ell, dt = largo / (len(self.P) - 1), 1.0 / P.FPS / self.SUB
        de = self.P[[0, 1, -2, -1]]
        a = np.array([p, np.asarray(p) + ell * _u(tp), np.asarray(q) - ell * _u(tq), q])
        for i in range(1, self.SUB + 1):
            Q = self.P + dt * self.V - self.G * dt ** 2 * Z
            Q[2:-2] += self.RIGIDA * (Q[1:-3] + Q[3:-1] - 2 * Q[2:-2]) / 2
            Q[[0, 1, -2, -1]] = de + (a - de) * i / self.SUB
            for _ in range(2):
                Q = self._estirar(Q, ell)
            R = fuera_del_balde(Q[2:-2], self.centro, 0.55)
            if otra is not None:
                R = por_fuera(R, self.centro, otra)
            R[:, 2] = np.maximum(R[:, 2], T.SUELO)
            Q[2:-2] = R
            self.V = (Q - self.P) / dt * math.exp(-self.FRENA * dt)
            self.P = Q
        return self.P.copy()


# --------------------------------------------------------------------------
# De dónde cuelga la cuerda
# --------------------------------------------------------------------------
class Palo:
    """El palo atravesado sobre los dos pasamanos (`lugares.palo_del_balde`), que sale hasta encima del balde: la cuerda sube por
    delante, le pasa por encima, entre sus dos ramitas, y baja al piso del puente, donde está quien tira."""

    PISO = 33.6                 # d: la altura del eje de la cuerda en el piso del puente
    SIGUE = np.array([0.1, 1.0, 0.0])

    def __init__(self, palo: dict, centro):
        from ..lugares import ARROYO_LLEGA
        self.llega = np.array([*ARROYO_LLEGA, self.PISO])
        a, b = np.asarray(palo["a"], float), np.asarray(palo["b"], float)
        self.x = float(centro[0])
        _, self.y, self.Z = (float(v) for v in a + (self.x - a[0]) / (b[0] - a[0]) * (b - a))
        self.R = float(palo["r"])
        self.rho = self.R + 0.55

    def _toca(self, y: float, z: float, lado: int) -> float:
        d = np.array([y - self.y, z - self.Z])
        return math.atan2(d[1], d[0]) % (2 * math.pi) + lado * math.acos(min(self.rho / np.hypot(*d), 1.0))

    def donde(self, q) -> np.ndarray:
        """Donde la cuerda que sube de q llega al palo."""
        a = self._toca(q[1], q[2], -1)
        return np.array([self.x, self.y + self.rho * math.cos(a), self.Z + self.rho * math.sin(a)])

    def cuerda(self, q, largo: float = 260.0) -> np.ndarray:
        """De q al palo, por encima y al piso del puente: `largo` d, o lo que falte para que alcance."""
        a, b = self._toca(q[1], q[2], -1), self._toca(self.llega[1], self.llega[2], 1) - 2 * math.pi
        f = np.linspace(a, b, 60)
        arco = np.column_stack([np.full(60, self.x), self.y + self.rho * np.cos(f), self.Z + self.rho * np.sin(f)])
        C = P.unir(np.linspace(q, arco[0], 200), arco, np.linspace(arco[-1], self.llega, 300))
        falta = max(largo - P.largo(C), 5.0)
        return np.vstack([C, self.llega + np.linspace(0.2, falta, int(falta / 0.4) + 2)[:, None] * _u(self.SIGUE)])


# --------------------------------------------------------------------------
# La escena
# --------------------------------------------------------------------------
class Guia:
    """El as de guía de su atado, en el aire encima del balde: el firme hacia arriba y las dos piernas hacia abajo."""

    ALTO = 14.0                 # d: en la ficha, la altura donde el firme deja de ser el del atado
    SALE = 256                  # el nodo del firme donde empieza su pierna
    ENTRA = -6.0                # y la altura del chicote donde termina la otra; al principio, en su punta (`TOMA`)
    TOMA = (18, 240)            # entre qué cuadros la mano pasa de la punta a esa altura
    JALA = (640, 770)           # y en cuáles jala el chicote por el ojo: ahí la pierna deja de colgar
    N0 = 4.07                   # la altura del centro del nudo en la ficha

    def __init__(self, Xs):
        self.X = [np.asarray(x, float) for x in Xs]
        a = math.radians(CARA)
        n = np.array([math.cos(a), math.sin(a), 0.0])
        e = np.cross(Z, n)
        self.R = np.column_stack([-e, Z, -n])       # se ve por detrás: así cada pierna baja a su lado, sin cruzarse

    def puesta(self, z: float, centro) -> np.ndarray:
        return P.matriz(self.R, np.array([*centro[:2], z]) - self.R @ [0.0, self.N0, 0.5])

    def cuadro(self, k: float) -> np.ndarray:
        i = min(int(k), len(self.X) - 1)
        return self.X[i] + (k - i) * (self.X[min(i + 1, len(self.X) - 1)] - self.X[i])

    def firme(self, k: float, M) -> np.ndarray:
        """Del firme, arriba, a donde empieza su pierna."""
        X = self.cuadro(k)
        i = int(np.argmax(X[:, 1] < self.ALTO))
        f = (X[i - 1, 1] - self.ALTO) / (X[i - 1, 1] - X[i, 1])
        return P.en_el_mundo(M, np.vstack([X[i - 1] + f * (X[i] - X[i - 1]), X[i:self.SALE + 1]]))

    def chicote(self, k: float, M) -> np.ndarray:
        X = self.cuadro(k)
        n = len(X) - 1
        i = self.SALE + int(np.argmin(X[self.SALE:, 1]))
        i += int(np.argmax(X[i:, 1] >= self.ENTRA)) - 1             # subiendo de lo más bajo, el último que queda por debajo
        c = i + (self.ENTRA - X[i, 1]) / (X[i + 1, 1] - X[i, 1])
        a, b = self.TOMA
        return P.en_el_mundo(M, _hasta(X, n - 2 + (c - n + 2) * float(P.suave((k - a) / (b - a))), n))


class Puesta:
    """La eslinga en el balde en un cuadro de su atado: del corte del firme al del chicote."""

    MEDIO = 222                 # el nodo debajo del centro de la base: el balde está parado encima y no lo deja correr
    CORTE = 8.5                 # d: en la ficha, la altura del costado donde la punta que cuelga deja de ser la del atado
    AL_FINAL = (((960, 24), (1000, 30), (1040, 32), (1100, 34), (1287, 36)),    # y con el anillo ya abajo, el nodo: el del firme
                ((960, 24), (1000, 30), (1040, 32), (1287, 30)))                # y el del chicote, donde ya va hacia arriba
    TENSO = (1437, (37, 31))    # y tenso: el del firme y el del chicote
    SUBE = (246, 290)           # los nodos por donde el chicote sube al borde

    def __init__(self, Xs, balde: Balde):
        self.X, self.balde = [np.asarray(x, float) for x in Xs], balde
        self.n = len(self.X[0])

    def _corte(self, k: float, X, chicote: bool) -> float:
        """El nodo del corte, contado desde esa punta (X empieza en ella)."""
        def cuelga(X):
            i = int(np.argmax(X[:, 2] >= self.CORTE))
            return i - (X[i, 2] - self.CORTE) / (X[i, 2] - X[i - 1, 2]) if i else 0.0
        if k <= 940:
            return cuelga(X)
        tabla = [(940, cuelga(self.X[940][::-1] if chicote else self.X[940])), *self.AL_FINAL[int(chicote)],
                 (self.TENSO[0], self.TENSO[1][int(chicote)])]
        return float(np.interp(k, *zip(*tabla)))

    def _cuadro(self, k: float) -> np.ndarray:
        i = min(int(k), len(self.X) - 1)
        return self.X[i] + (k - i) * (self.X[min(i + 1, len(self.X) - 1)] - self.X[i])

    def en(self, k: float, kc: float | None = None):
        """La cuerda con el lado del firme como en el cuadro k y el del chicote como en kc (si no se da, k), con sus nodos, y los
        de sus dos cortes (con decimales)."""
        from ..lugares import despegar
        kc = k if kc is None else kc
        X = self._cuadro(k)
        if kc != k:
            w = P.suave((np.arange(self.n) - self.MEDIO + 10) / 20.0)[:, None]
            X = (1 - w) * X + w * self._cuadro(kc)
        Y = despegar(self.balde.llevar(X), self.balde.centro)
        return Y, self._corte(k, X, False), self.n - 1 - self._corte(kc, X[::-1], True)


class Atada:
    """La cuerda entera, cuadro por cuadro: se pide en orden, porque lo que cuelga flojo depende del cuadro anterior."""

    PASA = (565, 725)           # los cuadros del atado en que se jala la punta que ya pasó por el medio nudo
    ABAJO = 1040                # y en el que el anillo ya está abajo: de ahí en adelante, las manos suben las dos puntas
    SUBIDO = 1287               # y las dos puntas arriba
    FLOJA = math.radians(51.0)     # hacia dónde sale, detrás del balde, lo que sobra del chicote
    SUAVE, MARGEN = 2.5, 50     # nodos; y los de sobra en cada punta, porque al redondear la cuerda se acorta
    REDONDEA, DOBLA = 8, 21.0    # veces, y grados de un nodo al otro: hasta ahí se redondea lo que dobla el balde
    VUELTA = (675.0, 707.5)     # los cuadros del as de guía en que la vuelta que cuelga se acaba
    CODO = (472, 502, 546, 602) # y sus nodos, contados desde el del medio
    PISO = 60.0                 # d: lo que queda de la cuerda después del palo mientras se ata

    def __init__(self, Xs, Gs, centro, tope, atado: int, asa=None):
        """Los cuadros de los dos atados, en sus fichas; `atado`, el del as de guía ya hecho y sin apretar; y el alambre del asa y su
        radio."""
        from .. import lugares as L
        self.balde = Balde(centro, GIRO)
        self.centro, self.tope = np.asarray(centro, float)[:2], tope
        self.asa = None if asa is None else (pegada(asa[0], self.centro), 0.5 + float(asa[1]))
        self.puesta, self.guia = Puesta(Xs, self.balde), Guia(Gs)
        self.boca = L.BALDE_SOBRE + L.BALDE[5][1]
        self.g0, self.g1 = 18, len(Gs) - 1
        self.antes = self.despues = None
        # Tensa: lo que miden las dos piernas y, con ellas, lo que mide el chicote y lo que hay del firme al as de guía.
        Y, a, b = self.puesta.en(len(Xs) - 1)
        M = self.guia.puesta(self.boca + BOCA, self.centro)
        F, C = self.guia.firme(self.g1, M), self.guia.chicote(self.g1, M)
        E = _hasta(Y, a, b)
        self.piernas = (L.pierna(E[0], E[0] - E[4], F[-1], F[-3] - F[-1], self.centro),
                        L.pierna(E[-1], E[-1] - E[-5], C[0], C[2] - C[0], self.centro))
        m = self.puesta.MEDIO
        self.chicote = P.largo(_hasta(Y, m, b)) + P.largo(self.piernas[1]) + P.largo(C)
        # Recién atado, antes de tensar: el as de guía va más abajo, lo que el anillo todavía no soltó.
        Y, a, b = self.puesta.en(self.SUBIDO)
        E, g = _hasta(Y, a, b), atado
        alcanza = self.chicote - P.largo(_hasta(Y, m, b)) - P.largo(self.guia.chicote(g, M)) - FLOJAS
        lo, hi = 0.0, 8.0
        for _ in range(8):
            z = (lo + hi) / 2
            C = self.guia.chicote(g, self.guia.puesta(self.boca + BOCA - z, self.centro))
            largo = P.largo(L.pierna(E[-1], E[-1] - E[-5], C[0], C[2] - C[0], self.centro))
            lo, hi = (z, hi) if largo > alcanza else (lo, z)
        self.cede = hi
        F = self.guia.firme(g, self.guia.puesta(self.boca + BOCA - hi, self.centro))
        self.firme = (P.largo(L.pierna(E[0], E[0] - E[4], F[-1], F[-3] - F[-1], self.centro)) + FLOJAS, P.largo(self.piernas[0]))
        self.pf = self.pc = self.va = None

    # -- Las puntas mientras se ata el medio nudo
    def _cola(self, p, t, largo: float) -> np.ndarray:
        """La punta que cuelga de p, pegada al costado, y se acuesta en la tierra hacia afuera."""
        u = _u([*(p[:2] - self.centro), 0.0])
        lado, z = np.cross(Z, u), np.arange(p[2], 4.5, -0.2)
        r = np.interp(z, self.balde.kzl, self.balde.krl) + 0.05
        r += np.linalg.norm(p[:2] - self.centro) - r[0]
        f = np.linspace(0.0, math.pi / 2, 30)
        r = np.concatenate([r, r[-1] + 4.0 * (1 - np.cos(f)), r[-1] + 4.0 + np.arange(0.2, 70.0, 0.2)])
        z = np.concatenate([z, z[-1] - (z[-1] - T.SUELO) * np.sin(f), np.full(len(r) - len(z) - 30, T.SUELO)])
        C = np.array([*self.centro, 0.0]) + r[:, None] * u + z[:, None] * Z
        t = _u(t)
        va = float(t @ lado) / max(-float(t[2]), 0.3)               # sigue la inclinación con que sale, sin temblar
        self.va = va if self.va is None else self.va + 0.12 * (va - self.va)
        C += (self.va * 5.0 * (1 - np.exp((z - z[0]) / 5.0)) + 5.0 * P.suave((r - r[0] - 6.0) / 24.0))[:, None] * lado
        return _tramo(C, 0.0, largo)

    def _sobra(self, Y, largo: float) -> np.ndarray:
        """La eslinga con lo que sobra del chicote (`largo`) en la tierra, detrás del balde, antes de subir al borde."""
        i, j = self.puesta.SUBE
        w = float(P.suave(largo / 4.0))
        if w <= 0:
            return Y
        sube = Y[i:j + 1]
        hacia = np.array([math.cos(self.FLOJA), math.sin(self.FLOJA), -0.35])
        puntas = (sube[0], sube[1] - sube[0], sube[-1], sube[-1] - sube[-2])
        C = T.pata(*puntas, max(P.largo(sube) + largo, P.largo(T.pata(*puntas, radio=2.5)) + 0.1), comba=hacia, radio=2.5,
                   apoya=3.0)
        n = len(sube) * 4
        A, B = T.parejos(sube, n), T.parejos(C, n)
        return np.vstack([Y[:i], (1 - w) * A + w * B, Y[j + 1:]])

    # -- Las manos
    def _mano_firme(self, w: float, p, g: float, z: float):
        """La matriz del as de guía por donde lo lleva la mano del firme: de junto al borde (0), en p, a su lugar (1)."""
        M1 = self.guia.puesta(z, self.centro)
        q = self.guia.cuadro(g)[Guia.SALE]
        if w >= 1:
            return M1
        u = _u([*(p[:2] - self.centro), 0.0])
        a, b = np.asarray(p) + 7.0 * u + 9.0 * Z, P.en_el_mundo(M1, q[None])[0]
        c = np.array([*(a[:2] + 0.2 * (b - a)[:2]), b[2] + 4.0])            # primero sube, y pasa el borde por encima
        en = (1 - w) ** 2 * a + 2 * w * (1 - w) * c + w * w * b
        t = _u(self.tope.donde(en) - en)
        v = np.cross(Z, t)
        c = t[2]
        V = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        R = (np.eye(3) + V + V @ V / (1 + c)) @ self.guia.R
        return P.matriz(R, en - R @ q)

    def _mano_chicote(self, w: float, z: float, cola) -> np.ndarray:
        """La matriz de la punta del chicote: acostada en la tierra, al final de `cola` (0), y en su lugar (1)."""
        from scipy.spatial.transform import Rotation, Slerp
        M1 = self.guia.puesta(z, self.centro)
        m = self.guia.cuadro(self.g0)[-1]
        d = _u((cola[-1] - cola[-40]) * [1.0, 1.0, 0.0])
        R0 = np.column_stack([np.cross(d, Z), d, Z])
        a, b = np.array([*cola[-1][:2], T.SUELO]), P.en_el_mundo(M1, m[None])[0]
        c = np.array([*(a[:2] + 0.25 * (b - a)[:2]), b[2]])
        en = (1 - w) ** 2 * a + 2 * w * (1 - w) * c + w * w * b
        R = Slerp([0, 1], Rotation.from_matrix([R0, M1[:3, :3]]))(float(P.suave(4.0 * w))).as_matrix()
        return P.matriz(R, en - R @ m)

    # -- La cuerda
    def cuadro(self, k: float, kc: float, g: float, w: float = 1.0, tensa: float = 0.0, reposo: float = 0.0) -> list:
        """Las partes de la cuerda: k, kc y g, los cuadros de la eslinga (el lado del firme y el del chicote) y del as de guía; w,
        lo que las manos llevan de subir las puntas; tensa, lo que sube el as de guía al tensar (0 a 1), y reposo, lo que las
        piernas ya son las de la cuerda tensa."""
        m = self.puesta.MEDIO
        Y, a, b = self.puesta.en(k, kc)
        z = self.boca + BOCA - self.cede * (1.0 - tensa)
        A, B = (np.array([np.interp(q, np.arange(len(Y)), Y[:, j]) for j in range(3)]) for q in (a, b))
        # El firme: de la mano, por donde está el as de guía, a la eslinga.
        M = self._mano_firme(w, A, g, z)
        F = self.guia.firme(g, M)
        ia = max(int(a), 0)
        ta = Y[max(ia - 4, 0)] - Y[ia + 1] if ia >= 4 else Y[ia] - Y[ia + 4]
        largo = self.firme[0] + tensa * (self.firme[1] - self.firme[0])
        if w < 1:
            largo = max((1 - w) * FIRME + w * largo, float(np.linalg.norm(F[-1] - A)) * 1.02 + 1.0)
        if self.pf is None:
            self.pf = Cadena(self._u(A, F[-1]), self.centro)
            for _ in range(240):
                self.pf.cuadro(A, ta, F[-1], F[-3] - F[-1], largo)
        C1 = self.pf.cuadro(A, ta, F[-1], F[-3] - F[-1], largo)
        # El chicote.
        hecho = P.largo(_hasta(Y, m, b))
        falta = self.chicote - hecho
        ib = min(int(b) + 1, len(Y) - 1)
        tb = Y[min(ib + 3, len(Y) - 1)] - Y[ib - 1]
        if k < self.PASA[0]:
            punta = P.largo(_hasta(Y, m, len(Y) - 1))
            Y2 = self._sobra(Y, self.chicote - punta)
            partes = [_hasta(Y2, a, len(Y2) - 1)]
        elif w <= 0:
            punta = P.largo(_hasta(Y, b, len(Y) - 1)) if k < self.PASA[1] else 0.0
            x = float(P.suave((k - self.PASA[0]) / (self.PASA[1] - self.PASA[0])))
            cola = (1 - x) * punta + x * falta
            Y2 = self._sobra(Y, falta - cola)
            partes = [_hasta(Y2, a, b + len(Y2) - len(Y)), self._cola(B, tb, cola)[1:]]
        else:
            N = self.guia.chicote(g, M if w >= 1 else self._mano_chicote(w, z, self.cola))
            largo = falta - P.largo(N)
            if self.pc is None:
                self.pc = Cadena(_tramo(self.cola, 0.0, largo), self.centro)
            C2 = self.pc.cuadro(B, tb, N[0], N[2] - N[0], largo, pegada(_hasta(Y, a, b - 4.0), self.centro))
            partes = [_hasta(Y, a, b), C2, N]
        if w <= 0 and k >= self.PASA[1]:
            self.cola = partes[-1]
        if reposo > 0:
            L1, L2 = self.piernas
            C1 = (1 - reposo) * C1 + reposo * T.parejos(L1, len(C1))
            partes[1] = (1 - reposo) * C2 + reposo * T.parejos(L2, len(C2))
        return [F, C1[::-1], *partes]

    def da_la_vuelta(self, X: list, g) -> None:
        """La vuelta del chicote que colgaba, cuando se acaba: en los cuadros de `VUELTA` (g, los del as de guía) pasa por afuera de
        abajo del enganche a arriba, en vez de cerrarse en una punta. Cambia los cuadros de X."""
        ks = np.flatnonzero((np.asarray(g) >= self.VUELTA[0]) & (np.asarray(g) <= self.VUELTA[1]))
        if len(ks) < 3:
            return
        a, b = X[ks[0]], X[ks[-1]]
        n = np.arange(len(a)) - self.antes
        n0, n1, n2, n3 = self.CODO
        v = P.suave((n - n0) / (n1 - n0)) * P.suave((n3 - n) / (n3 - n2))
        sale = 1.2 * np.exp(-((n - (n1 + n2) / 2) / 7.0) ** 2 / 2)
        for k in ks[1:-1]:
            u = float(P.suave((k - ks[0]) / (ks[-1] - ks[0])))
            Y = (1 - u) * a + u * b
            r = (Y - [*self.centro, 0.0]) * [1.0, 1.0, 0.0]
            Y = Y + (4 * u * (1 - u) * sale / np.maximum(np.linalg.norm(r, axis=1), 1e-9))[:, None] * r
            X[k] = (X[k] + v[:, None] * (Y - X[k])).astype(a.dtype)

    @staticmethod
    def _deja_pasar(firme, chicote) -> np.ndarray:
        """El firme que baja del palo, apartado de la punta del chicote cuando le pasa al lado por encima del as de guía."""
        from scipy.ndimage import gaussian_filter1d
        from scipy.spatial import cKDTree
        k = max(len(firme) - 200, 0)                                # el pedazo recto que llega al as de guía
        C = np.linspace(firme[k], firme[-1], 400)
        lejos, i = cKDTree(chicote).query(C)
        if lejos.min() >= 1.05:
            return firme
        j = int(lejos.argmin())
        u = _u((C[j] - chicote[i[j]]) * [1.0, 1.0, 0.0])
        paso = np.linalg.norm(C[1] - C[0])
        pide = np.maximum(1.05 - lejos, 0.0)
        ancho = 3.0 / paso
        e = gaussian_filter1d(pide, ancho)
        e *= float((pide / np.maximum(e, 1e-9))[pide > 0].max())
        e *= P.suave((len(C) - 1 - np.arange(len(C))) * paso / 1.5)
        return np.vstack([firme[:k], C + e[:, None] * u])

    @staticmethod
    def _u(p, q) -> np.ndarray:
        """Por dónde cuelga al principio la cuerda del borde a la mano: en U."""
        f = np.linspace(0.0, 1.0, 100)[:, None]
        return np.asarray(p) + f * (np.asarray(q) - p) - 32.0 * f * (1 - f) * Z

    def _afuera(self, X, sube: float) -> np.ndarray:
        """La cuerda X sacada del balde, del asa y de la tierra. Los nodos vecinos salen con los que tocan: así no dobla de golpe."""
        from scipy.ndimage import gaussian_filter1d
        from ..lugares import fuera_del_balde
        for _ in range(6):
            Y = X.copy()
            cerca = X[:, 2] < sube + self.boca + 2.0
            Q = fuera_del_balde(X[cerca] - sube * Z, self.centro, 0.5)
            Y[cerca] = (Q if self.asa is None else por_fuera(Q, self.centro, *self.asa)) + sube * Z
            Y[:, 2] = np.maximum(Y[:, 2], T.SUELO)
            D = Y - X
            m = np.linalg.norm(D, axis=1)
            k = np.flatnonzero(m > 0.01)
            if not len(k):
                break
            S, g = gaussian_filter1d(D, 4.0, axis=0), np.ones(len(X))
            for q in np.split(k, np.flatnonzero(np.diff(k) > 14) + 1):
                f = float((m[q] / np.maximum((S[q] * D[q]).sum(1) / m[q], 0.6 * m[q])).max())
                z = slice(max(q[0] - 14, 0), q[-1] + 15)
                g[z] = np.maximum(g[z], f)
            X = X + S * g[:, None]
        return X

    def entera(self, partes: list, sube: float = 0.0) -> np.ndarray:
        """La cuerda de la punta del piso del puente al chicote, con sus nodos cada H y siempre los mismos."""
        from ..lugares import despegar
        F, C1, E, *resto = [np.asarray(q, float) + sube * Z for q in partes]
        firme = P.largo(F) + P.largo(C1)
        # El nodo del medio, por su lugar: el que queda más cerca del eje, debajo del balde.
        baja = np.flatnonzero(E[:, 2] < sube + 1.0)
        i = baja[int(np.argmin(np.hypot(*(E[baja, :2] - self.centro).T)))]
        hasta = firme + P.largo(E[:i + 1])
        if self.antes is None:
            self.antes = int((hasta + P.largo(self.tope.cuerda(F[0], 0.0)) + self.PISO) / H)
            self.despues = int((self.chicote - 0.6) / H)            # al redondear se acorta: la punta no pasa de donde va
        arriba = self.tope.cuerda(F[0], (self.antes + 60) * H - hasta)[::-1]
        if len(resto) == 2:
            arriba = self._deja_pasar(arriba, resto[1])
        s0 = P.largo(arriba) + hasta
        C = np.vstack([arriba, F[1:], C1[1:], E[1:], *[q[1:] for q in resto]])
        C = np.vstack([C, C[-1] + _u(C[-1] - C[-3]) * np.linspace(0.5, 16.0, 32)[:, None]])
        X = T.desde(C, s0, H, self.antes + self.MARGEN, self.despues + self.MARGEN)
        # Las juntas y lo que el balde abre se redondean; los dos nudos quedan como en su atado.
        s = np.arange(len(X)) * H + s0 - (self.antes + self.MARGEN) * H
        a, b = P.largo(arriba), P.largo(arriba) + P.largo(F)
        w = 1.0 - P.suave((s - a) / 3.0) * P.suave((b - 0.5 - s) / 1.5)
        if len(resto) == 2:
            c = P.largo(arriba) + firme + P.largo(E) + P.largo(resto[0])
            w = np.minimum(w, 1.0 - P.suave((s - c - 1.0) / 3.0))
        from scipy.ndimage import gaussian_filter1d
        X = X + w[:, None] * (gaussian_filter1d(X, self.SUAVE, axis=0, mode="nearest") - X)
        X = self._afuera(X, sube)
        for _ in range(self.REDONDEA):
            # Donde todavía dobla de más (el borde, el pie del balde, la esquina que se jala), se redondea otro poco.
            d = np.diff(X, axis=0)
            ell = np.linalg.norm(d, axis=1)
            d /= ell[:, None]
            ang = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1.0, 1.0))) * 2 * H / (ell[1:] + ell[:-1])
            mal = np.flatnonzero(ang > self.DOBLA) + 1
            if not len(mal):
                break
            v = np.zeros(len(X))
            v[mal] = 1.0
            v = np.minimum(gaussian_filter1d(v, 5.0) * 12.0, 1.0) * w
            X = self._afuera(X + v[:, None] * (gaussian_filter1d(X, 3.0, axis=0, mode="nearest") - X), sube)
        # Y dos pedazos de cuerda que se cruzan en el balde, a su grosor.
        k = np.flatnonzero(X[:, 2] < sube + self.boca + 1.5)
        k = slice(k[0], k[-1] + 1)
        X[k] = despegar(X[k] - sube * Z, self.centro) + sube * Z
        q = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        return T.desde(X, q[self.antes + self.MARGEN], H, self.antes, self.despues)


def del_asa(balde: dict, hacia: float = -CAIDA, como: float | None = None) -> np.ndarray:
    """La matriz del asa: de como está en el lugar (`lugares.BALDE_ASA`) a caída `hacia` grados, apoyada en el borde, hacia atrás:
    parada, el anillo no podría bajar."""
    from scipy.spatial.transform import Rotation
    from .. import lugares as L
    como = L.BALDE_ASA if como is None else como
    h = _u(balde["oreja"])
    p = np.asarray(balde["en"], float) + float(balde["z_oreja"]) * Z
    # `lugares.balde` la inclina de Z hacia Z × h: un giro alrededor de −h.
    R = Rotation.from_rotvec(-math.radians(hacia - como) * h).as_matrix()
    return P.matriz(R, p - R @ p)


def pasos(fases: dict, n_guia: int) -> list[tuple]:
    """Los cuadros de los pasos (`Atada.cuadro`): los de la eslinga, el del as de guía, y lo que las manos llevan de subir las
    puntas. El lado del chicote cuelga como en `ABAJO` hasta que lo jalan por el ojo."""
    a, b = float(Atada.ABAJO), float(Atada.SUBIDO)
    ata = [(float(k), float(k), 18.0, 0.0) for k in range(fases["paso 1"][0], Atada.ABAJO + 1)]
    n = int(round(SUBE_S * P.FPS))
    ata += [(a + (b - a) * i / n, a, 18.0, float(P.suave(i / n))) for i in range(1, n + 1)]
    j0, j1 = Guia.JALA
    return ata + [(b, a + (b - a) * float(P.suave((g - j0) / (j1 - j0))), float(g), 1.0)
                  for g in [*np.arange(18.0, n_guia, GUIA_VEL)[1:], n_guia]]


def armar(Xs, fases: dict, fallas: list, Gs, fg: dict, balde: dict, asa: dict, tope, aviso=None) -> Escena33:
    """La escena con los cuadros de los dos atados (en sus fichas, con sus fases), el balde del lugar, con su asa, y de dónde cuelga
    la cuerda."""
    from scipy.spatial import cKDTree
    centro = np.asarray(balde["en"], float)[:2]
    cae = del_asa(balde)
    alambre = P.en_el_mundo(cae, np.asarray(asa["puntos"], float))
    A = Atada(Xs, Gs, centro, tope, fg["apretar"][0], (alambre, asa["r"]))
    ata = pasos(fases, fg["apretar"][0])
    X = []
    for i, x in enumerate(ata):
        X.append(A.entera(A.cuadro(*x)).astype(np.float32))
        if aviso and i % 600 == 0:
            aviso(f"  la eslinga, cuadro {i} de {len(ata)}")
    A.da_la_vuelta(X, [x[2] for x in ata])
    out = {f: v for f, v in fases.items() if f.startswith("paso")}
    ultimo = max(out, key=lambda f: out[f][1])
    out[ultimo] = (out[ultimo][0], len(X) - 1)
    # Tensar: la cuerda sube al as de guía, que se aprieta, y el anillo se cierra.
    n_atado = len(X)
    n = int(round(TENSA_S * P.FPS))
    a, b, g0, g1 = Atada.SUBIDO, len(A.puesta.X) - 1, fg["apretar"][0], len(A.guia.X) - 1
    for i in range(n + 1):
        u = float(P.suave(i / n / 0.85))
        partes = A.cuadro(a + (b - a) * u, a + (b - a) * u, g0 + (g1 - g0) * u, 1.0, u, float(P.suave((i / n - 0.6) / 0.4)))
        X.append(A.entera(partes).astype(np.float32))
    out["tensar"] = (n_atado, len(X) - 1)
    # Despegar y subir: todo lo que está debajo del palo va con el balde.
    sube = [0.0] * len(X)
    alto, en_s, quieto_s = DESPEGA
    m = int(round(en_s * P.FPS))
    va = [alto * _parejo(i / m) for i in range(1, m + 1)] + [alto] * int(round(quieto_s * P.FPS))
    out["despegar"] = (len(X) - 1, len(X) - 1 + len(va))
    m = int(round(LLEGA[1] * P.FPS))
    va += [alto + (LLEGA[0] - alto) * _parejo(i / m) for i in range(1, m + 1)]
    out["subir"] = (out["despegar"][1], len(X) - 1 + len(va))
    for z in va:
        X.append(A.entera(partes, z).astype(np.float32))
    sube += va
    F = len(X)
    Mb = np.tile(np.eye(4), (F, 1, 1))
    Mb[:, 2, 3] = sube
    Ma = Mb @ cae

    fallas = list(fallas)
    malos, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado)
    fallas += malos
    ang, k = peor["X" + P.EN_EL_ATADO]
    if ang > T.DOBLA_MAX:
        fallas.append(f"quiebre de {ang:.0f}° al atar, en el cuadro {k}")
    entre = min((T.entre_cuerdas(X[k], H), k) for k in range(0, F, 6))
    if entre[0] < T.CERCA:
        fallas.append(f"dos pedazos de cuerda quedan a {entre[0]:.2f} d uno de otro, en el cuadro {entre[1]}")
    arbol = cKDTree(T.parejos(alambre, 400))
    roza = min((float(arbol.query(X[k] - sube[k] * Z)[0].min()) - 0.5 - float(asa["r"]), k) for k in range(0, F, 6))
    if roza[0] < T.CERCA - 1.0:
        fallas.append(f"la cuerda queda a {roza[0]:.2f} d del asa, en el cuadro {roza[1]}")
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado, "cuerda": round((A.antes + A.despues) * H, 1),
               "entre": [round(entre[0], 3), entre[1]], "quiebres": peor, "asa": [round(roza[0], 3), roza[1]],
               "sube": round(sube[-1], 1),
               "piernas": [round(P.largo(q), 1) for q in A.piernas],
               "dura": {f: round((b - a) / P.FPS, 1) for f, (a, b) in out.items()}}
    return Escena33(X, out, fallas, medidas, {}, {"balde": Mb, "balde-asa": Ma})


def _parejo(u: float) -> float:
    """De 0 a 1 sin tirones: arranca y se detiene despacio, y en el medio va parejo."""
    a = 0.3
    v = 1.0 / (1.0 - a)
    if u < a:
        return v * (u * u / (2 * a) - 0.0)
    if u > 1 - a:
        return 1.0 - v * (1 - u) ** 2 / (2 * a)
    return v * (u - a / 2)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la eslinga con los tramos del atado del video (`video.atar`) y los del as de guía del suyo, como quedaron
    guardados."""
    from .. import lugares as L
    from ..construir import construir
    from ..spec import cargar as cargar_spec
    from ..video import carpeta_cuadros
    from .al_dia import exigir, guardados
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    guia = cargar_spec(GUIA)
    mg, tg = construir(guia), guardados(carpeta_cuadros(GUIA))
    exigir(mg, tg, aviso)
    Gs, fg, fallas_g = P.seguidos(tg, len(guia.pasos), float(mg.pasos[-1].h))
    arroyo = L.lugar("arroyo")
    balde, asa = (arroyo.objeto(o).datos for o in ("balde", "balde-asa"))
    palo = Palo(arroyo.objeto("palo-balde").datos, balde["en"])
    return armar(Xs, fases, list(fallas) + [f"as de guía: {x}" for x in fallas_g], Gs, fg, balde, asa, palo, aviso)
