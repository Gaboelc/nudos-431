"""Lo que las telas de las escenas de los 33 (`nudos/telas33`) necesitan y el motor de las telas no traía: apoyarse en algo
liso y quieto, no cruzar sus dos capas, ser de varios paños cosidos y encerrar aire.

Va aparte, y `conjunto.py`, `tela.py` y `viento.py` se quedan como están: esos tres cuentan en la huella de «En la práctica»
del as de guía (`video.CODIGO_TOLDO`), y cambiarlos volvería a atarla (cerca de una hora).

Unidades: diámetros (8 mm), newtons y segundos; el aire, en m/s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from types import SimpleNamespace

import numpy as np
import scipy.sparse as sp

from .conjunto import Conjunto
from .materiales import GRAVEDAD
from .tela import BLANDO, D_M, Lona
from .viento import CAPA, CN, CT, RHO, aire_en_tela

# --------------------------------------------------------------------------
# Lo que toca una tela
# --------------------------------------------------------------------------
K_APOYO = 40.0                           # N/d: por nodo; con 6 mN de una ráfaga, la tela entra 1e-4 d
V_ROCE = 0.05                            # d/s: por debajo de esto el roce de un apoyo la sostiene como un freno


@dataclass(eq=False)
class Apoyo:
    """Un cuerpo liso y quieto contra el que se apoyan unos nodos de una tela (la cuerda del tendedero, un palo, la
    pila de leña): un resorte de un solo lado, por la normal de su superficie, y un roce `mu` que se calcula con la
    fuerza y la velocidad del subpaso de antes (así es un freno, y no quita la convergencia). `forma(P)` da la distancia
    con signo de cada punto a la superficie (negativa, adentro) y su normal hacia afuera."""
    nodos: np.ndarray
    forma: object
    k: float = K_APOYO
    mu: float = 0.0

    def empezar(self, X, V):
        """El freno del roce en este subpaso: los nodos y su matriz (3 × 3) por nodo, o None."""
        if self.mu <= 0:
            return None
        d, n = self.forma(X[self.nodos])
        toca = d < 0
        if not np.any(toca):
            return None
        i, n = np.asarray(self.nodos)[toca], n[toca]
        P = np.eye(3) - n[:, :, None] * n[:, None, :]
        v = np.linalg.norm(np.einsum("nij,nj->ni", P, V[i]), axis=1)
        return i, (self.mu * self.k * -d[toca] / np.maximum(v, V_ROCE))[:, None, None] * P

    def evaluar(self, X, orden: int):
        """Su energía, la fuerza que le falta a cada nodo (los nodos y su gradiente) y los bloques del Hessiano."""
        d, n = self.forma(X[self.nodos])
        toca = d < 0
        d, n, i = d[toca], n[toca], np.asarray(self.nodos)[toca]
        E = 0.5 * self.k * float(d @ d)
        if orden == 0:
            return E, [], []
        return E, [(i, self.k * d[:, None] * n)], [(i, i, self.k * n[:, :, None] * n[:, None, :])]


@dataclass(eq=False)
class Capas:
    """Dos capas de una tela que no se cruzan (las mitades de una toalla en la cuerda): el nodo `i` de cada par va delante
    del `j`, a `separa` d o más en la dirección que da `normal(X)` al empezar el subpaso. `pega` (N/d) no las deja correrse
    una sobre otra."""
    i: np.ndarray
    j: np.ndarray
    separa: np.ndarray
    normal: object
    k: float = K_APOYO
    pega: float = 0.0
    _n: np.ndarray | None = None

    def empezar(self, X, V):
        self._n = self.normal(X)
        return None

    def evaluar(self, X, orden: int):
        if self._n is None:
            self._n = self.normal(X)
        n, e = self._n, X[self.i] - X[self.j]
        falta = np.einsum("ni,ni->n", e, n) - self.separa
        k = np.where(falta < 0, self.k, 0.0)
        E = 0.5 * float(k @ falta ** 2)
        nn = n[:, :, None] * n[:, None, :]
        lado = self.pega * (np.eye(3) - nn)
        fl = np.einsum("nij,nj->ni", lado, e)
        E += 0.5 * float(np.sum(fl * e))
        if orden == 0:
            return E, [], []
        f = (k * falta)[:, None] * n + fl
        B = k[:, None, None] * nn + lado
        return E, [(self.i, f), (self.j, -f)], [(self.i, self.i, B), (self.j, self.j, B), (self.i, self.j, -B),
                                                (self.j, self.i, -B)]


class ConApoyos(Conjunto):
    """Un `Conjunto` con `apoyos`: lo liso y quieto que tocan las telas, y sus capas (`Apoyo`, `Capas`)."""

    def __init__(self, *partes, apoyos=(), **mas):
        self.apoyos, self._frenos = list(apoyos), []
        super().__init__(*partes, **mas)

    def _propia(self, x, orden: int, proyectar: bool):
        r = super()._propia(x, orden, proyectar)
        E, g, H = (r, None, None) if orden == 0 else r
        if not math.isfinite(E):
            return r
        X, n3 = x.reshape(-1, 3), 3 * self.N
        f9, c9 = np.divmod(np.arange(9), 3)
        fil, col, val = [], [], []
        for s in self.apoyos:
            Ea, fs, Bs = s.evaluar(X, orden)
            E += Ea
            for i, f in fs:
                np.add.at(g.reshape(-1, 3), i, f)
            for i, j, B in Bs if orden == 2 else ():
                fil.append((3 * i[:, None] + f9).ravel())
                col.append((3 * j[:, None] + c9).ravel())
                val.append(B.ravel())
        if orden == 0:
            return E
        if val:
            H = H + sp.csr_matrix((np.concatenate(val), (np.concatenate(fil), np.concatenate(col))), shape=(n3, n3))
        return E, g, H

    def _newton(self, dt: float, fuerzas) -> bool:
        self._frenos = [r for r in (s.empezar(self.x, self.v) for s in self.apoyos) if r is not None]
        try:
            return super()._newton(dt, fuerzas)
        finally:
            self._frenos = []

    def _aire(self, x, v, t: float):
        """El aire, y el roce de los apoyos en este subpaso, que frena igual: contra la velocidad."""
        A, f0, Ma = super()._aire(x, v, t)
        for i, B in self._frenos:
            np.add.at(A, i, B)
        return A, f0, Ma


# --------------------------------------------------------------------------
# Las telas que no son un rectángulo plano
# --------------------------------------------------------------------------
def areas(X, idx) -> np.ndarray:
    a, b, c = (X[idx[:, k]] for k in range(3))
    return 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)


def isometrica(X, idx) -> sp.csr_matrix:
    """`Lona._isometrica` con solo los triángulos `idx`: la flexión de una parte de la tela."""
    return Lona._isometrica(SimpleNamespace(idx=idx, n=len(X)), X, areas(X, idx))


@dataclass
class Pano:
    """Un paño de una tela cosida: los puntos `P` (n, m, 3) de su rejilla como va puesto, y cuáles son tela (`dentro`).
    Con `afuera`, sus caras miran hacia ahí."""
    P: np.ndarray
    dentro: np.ndarray | None = None
    afuera: np.ndarray | None = None

    def partes(self) -> tuple:
        """Sus triángulos, sus resortes de estirar (los pares y el ancho de tela que les toca) y los de cortar, con los
        números de su rejilla."""
        P = np.asarray(self.P, float)
        n, m = P.shape[:2]
        dentro = np.ones((n, m), bool) if self.dentro is None else self.dentro
        v = np.arange(n * m).reshape(n, m)
        celda = dentro[:-1, :-1] & dentro[1:, :-1] & dentro[1:, 1:] & dentro[:-1, 1:]
        par = (np.add.outer(np.arange(n - 1), np.arange(m - 1)) % 2 == 0)[celda][:, None]
        a, b, c, d = (q[celda] for q in (v[:-1, :-1], v[1:, :-1], v[1:, 1:], v[:-1, 1:]))
        t1 = np.where(par, np.column_stack([a, b, c]), np.column_stack([a, b, d]))
        t2 = np.where(par, np.column_stack([a, c, d]), np.column_stack([b, c, d]))
        idx = np.stack([t1, t2], axis=1).reshape(-1, 3)
        if self.afuera is not None:
            q = P.reshape(-1, 3)
            N = np.cross(q[idx[:, 1]] - q[idx[:, 0]], q[idx[:, 2]] - q[idx[:, 0]]).sum(0)
            idx = idx if N @ np.asarray(self.afuera, float) > 0 else idx[:, ::-1]
        # A cada lado de una celda le toca la mitad de lo que mide la celda al través.
        por_i = np.linalg.norm(np.diff(P, axis=0), axis=2)          # (n − 1, m): los lados a lo largo de i
        por_j = np.linalg.norm(np.diff(P, axis=1), axis=2)
        wi, wj = np.zeros_like(por_i), np.zeros_like(por_j)
        w = np.where(celda, (por_j[:-1] + por_j[1:]) / 4, 0.0)
        wi[:, :-1] += w
        wi[:, 1:] += w
        w = np.where(celda, (por_i[:, :-1] + por_i[:, 1:]) / 4, 0.0)
        wj[:-1] += w
        wj[1:] += w
        pares = np.vstack([np.column_stack([v[:-1][wi > 0], v[1:][wi > 0]]),
                           np.column_stack([v[:, :-1][wj > 0], v[:, 1:][wj > 0]])])
        cortar = np.stack([np.column_stack([a, c]), np.column_stack([b, d])], axis=1).reshape(-1, 2)
        return idx, pares, np.concatenate([wi[wi > 0], wj[wj > 0]]), cortar


class LonaCosida(Lona):
    """La energía de una tela de varios paños (`Pano`), cosidos donde sus puntos coinciden, que en reposo mide lo que mide
    puesta: el largo de cada resorte es el de `P` por `tensa` (menos de 1, la tela puesta ya tira). Cada paño resiste
    doblarse por dentro; por una costura, no. `X0` son sus nodos puestos, y `donde[k]`, el nodo de cada punto del paño k
    (−1 donde no hay tela)."""

    def __init__(self, panos, gramaje: float, k_estirar: float, k_cortar: float, flexion: float, blando: float = BLANDO,
                 tensa: float = 1.0):
        self.blando = float(blando)
        todos, por_pano, base = [], [], 0
        for p in panos:
            idx, pares, ancho, cortar = p.partes()
            usa = np.unique(idx)
            Q = np.asarray(p.P, float).reshape(-1, 3)
            por_pano.append((idx, pares, ancho, cortar, usa, base, len(Q)))
            todos.append(Q[usa])
            base += len(usa)
        T = np.vstack(todos)
        _, primero, cual = np.unique(np.round(T, 5) + 0.0, axis=0, return_index=True, return_inverse=True)
        cual = cual.ravel()
        self.X0 = T[primero]
        self.n = len(self.X0)
        self.donde, idxs, pares, rig, Q = [], [], [], [], sp.csr_matrix((self.n, self.n))
        for idx, par, ancho, cortar, usa, base, largo in por_pano:
            d = np.full(largo, -1)
            d[usa] = cual[base:base + len(usa)]
            self.donde.append(d)
            idxs.append(d[idx])
            L = np.linalg.norm(self.X0[d[par[:, 0]]] - self.X0[d[par[:, 1]]], axis=1)
            pares += [d[par], d[cortar]]
            rig += [k_estirar * ancho / L, np.full(len(cortar), k_cortar)]
            Q = Q + flexion * isometrica(self.X0, idxs[-1])
        self.idx, self.pares, self.rigidez = np.vstack(idxs), np.vstack(pares), np.concatenate(rig)
        self.largos = tensa * np.linalg.norm(self.X0[self.pares[:, 1]] - self.X0[self.pares[:, 0]], axis=1)
        tri = areas(self.X0, self.idx)
        self.area = sum(np.bincount(self.idx[:, k], tri / 3, self.n) for k in range(3))
        self.area_m2 = self.area * D_M ** 2
        self.masa = self.area_m2 * gramaje * D_M
        self.peso = self.area_m2 * gramaje * GRAVEDAD
        self.Q = sp.kron(Q, sp.identity(3), format="csr")
        self._patron()


# --------------------------------------------------------------------------
# El aire en una tela que encierra otro aire
# --------------------------------------------------------------------------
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
