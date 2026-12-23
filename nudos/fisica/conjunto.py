"""Cuerdas, telas, sus uniones y el aire en un solo Newton (el viento en el motor, `tasks/t/viento.md`).

Un `Conjunto` junta **piezas** que se sienten unas a otras: cuerdas (`PiezaCuerda`, una `Varilla`) y telas
(`PiezaLona`, una `tela.Lona`), con los nodos de todas en un mismo vector. Las juntan las **uniones**
(resortes entre dos nodos, o de un nodo a un punto: un anillo, un ojal, una mano que tira con una fuerza
máxima), los **contactos** y, si los hay, los **bloques** de la suma de T21e (`acoplado.py`): los cuerpos
rígidos. En pasadas (la tela con la cuerda quieta y después la cuerda con la fuerza de la tela) la cuerda,
que pesa 0,1 kg, tiembla o se va con una lona de 1,35: por eso va todo en el mismo Newton.

**Los contactos** son `acoplado.MallaAcoplada`, con sus candidatos guardados: la barrera, el roce y la CCD
de IPC. Cada uno lleva sus nodos, su distancia, su rigidez y su roce, porque son distintos: la cuerda
consigo misma y con el tronco, a 0,95 d (`ContactoCuerda`); la lona con la cuerda, a 0,5 d de su eje
(`ContactoTela`). En una cuerda con tramos de distinto largo, van en el contacto consigo misma solo los
nodos parejos, y en el de la tela, nodos a SEPARA d: el filtro de vecinos de `MallaContacto` usa el largo
medio, y con uno desparejo deja chocar los de al lado.

**El paso** es BDF2 (Euler en el primero), como potencial incremental: con Euler, una cuerda tensa de
6,4 Hz pierde el 64 % de su amplitud en cada vaivén; con BDF2 a 1/120 s, el 5 %. El aire va implícito en
la velocidad (`viento.py`), y la amortiguación interna de cada pieza es proporcional a su rigidez. La
energía se calcula sobre lo que se mueve en el subpaso: con las posiciones enteras pasa de un millón, y su
redondeo no deja terminar la búsqueda en línea. Un subpaso que no converge, o en el que ir en línea recta
acercaría dos cosas a menos de DMIN_MOVIMIENTO de su distancia mínima, se parte en dos.

No cambia nada de lo de antes: `Sistema`, `MallaContacto` y `acoplado` quedan como están.

Unidades: d (8 mm), newtons y segundos; la masa, en N·s²/d. El aire, en m/s.
"""
from __future__ import annotations

import math
import warnings
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from .acoplado import MallaAcoplada
from .contacto import DHAT, DMIN, EPS_ROCE, VECINOS, Solido, rigidez_barrera
from .materiales import CUERDA_8MM, GRAVEDAD
from .varilla import Varilla
from .viento import CAPA, CD, CN, CT, RHO, aire_en_cuerda, aire_en_tela

G = GRAVEDAD / CUERDA_8MM.diametro_m     # d/s²
FPS = 60
SUBPASOS = 2                             # dt = 1/120 s
TOL = 2e-5                               # N: Newton termina cuando ninguna fuerza pasa esto,
TOL_PASO = 1e-5                          # d: o cuando su paso entero no mueve nada más que esto
MAX_NEWTON = 80
SUBDIVIDIR = 4                           # veces que un subpaso se puede partir en dos
DMIN_MOVIMIENTO = 0.95                   # la parte de dmin que se guarda entre dos estados, en línea recta
RAYLEIGH_CUERDA = 0.003                  # s: la amortiguación interna de la cuerda
INTERNO = 0.010                          # s: la de la lona (con 0,001 la lona tiembla)
# El contacto de la lona con la cuerda: la lona casi no tiene grosor, así que la distancia es el radio.
DMIN_TELA, DHAT_TELA = 0.5, 0.15
KAPPA_TELA = 8.0
EPS_TELA = 2e-4                          # d por paso: con 1e-3, la lona se corría de a poco por la cumbrera
MU_TELA = 0.6
SEPARA = 2.0                             # d: entre dos nodos de la cuerda en el contacto con la tela
K_SUELO = 2000.0                         # N/d: la tierra, para la lona que se apoya


# --------------------------------------------------------------------------
# Las piezas
# --------------------------------------------------------------------------
@dataclass(eq=False)
class PiezaCuerda:
    """Una cuerda: su `varilla` (con sus largos de reposo, que pueden cambiar mientras corre: una mano que
    la acorta), y su `grosor` (d) para el aire."""
    varilla: Varilla
    grosor: float = 1.0
    rayleigh: float = RAYLEIGH_CUERDA
    cd: float = CD
    desde: int = -1                      # su primer nodo: lo pone el conjunto

    @property
    def N(self) -> int:
        return self.varilla.N

    @property
    def nodos(self) -> slice:
        return slice(self.desde, self.desde + self.N)

    @property
    def masa(self) -> np.ndarray:
        l = self.varilla.l
        return self.varilla.material.peso_por_d * (np.r_[l, 0.0] + np.r_[0.0, l]) / 2 / G

    def evaluar(self, x, orden: int, proyectar: bool):
        return self.varilla.evaluar(x, orden, proyectar)

    def freno(self, x):
        """La rigidez con que se amortigua a sí misma (N·s/d), o None."""
        return None if self.rayleigh <= 0 else self.rayleigh * self.varilla.evaluar(x, 2, True)[2]

    def aire(self, X, V, campo, t: float, rho: float):
        W = np.zeros_like(X) if campo is None else campo.velocidad(X, t)
        A, f = aire_en_cuerda(X, self.varilla.l, V, W, self.grosor, rho, self.cd)
        return A, f, None

    def tension(self, X) -> np.ndarray:
        """La tensión (N) de cada tramo con los nodos del conjunto en X."""
        L = np.linalg.norm(np.diff(X[self.nodos], axis=0), axis=1)
        return self.varilla.material.EA * (L / self.varilla.l - 1.0)

    def reposo(self, largos, tramos=slice(None)) -> None:
        """Cambia los largos de reposo de unos tramos."""
        v = self.varilla
        v.l[tramos] = largos
        v.k_estirar = v.material.EA / v.l


@dataclass(eq=False)
class PiezaLona:
    """Una tela: su `lona` (tela.Lona) y cómo la mueve el aire (`viento.aire_en_tela`)."""
    lona: object
    cn: float = CN
    ct: float = CT
    capa: float = CAPA
    interno: float = INTERNO
    desde: int = -1

    @property
    def N(self) -> int:
        return self.lona.n

    @property
    def nodos(self) -> slice:
        return slice(self.desde, self.desde + self.N)

    @property
    def masa(self) -> np.ndarray:
        return self.lona.masa

    def evaluar(self, x, orden: int, proyectar: bool):
        return self.lona.evaluar(x, orden)

    def freno(self, x):
        return None if self.interno <= 0 else self.interno * self.lona.evaluar(x, 2)[2]

    def aire(self, X, V, campo, t: float, rho: float):
        W = np.zeros_like(X) if campo is None else campo.velocidad(X, t)
        return aire_en_tela(self.lona.normales(X), self.lona.area_m2, V, W, rho, self.cn, self.ct, self.capa)


@dataclass(eq=False)
class Union:
    """Un resorte de rigidez k (N/d) entre el nodo i y el j, o entre el i y el punto `ancla` (con j = −1).
    Con largo de reposo L. Con `tira`, solo tira (una cuerda); sin él, también empuja. Con `maximo` (N, y
    solo con L = 0 y un ancla) se satura: una mano que tira con esa fuerza y nada más. Una que no está
    `activa` no hace nada. El ancla la mueve quien lo arma, antes de cada subpaso."""
    i: int
    j: int = -1
    k: float = 400.0
    L: float = 0.0
    tira: bool = True
    ancla: np.ndarray | None = None
    maximo: float | None = None
    activa: bool = True

    def _vector(self, X):
        return X[self.i] - (X[self.j] if self.j >= 0 else np.asarray(self.ancla, float))

    def fuerza(self, X) -> float:
        """Con cuánto tira (N), con los nodos en X."""
        if not self.activa:
            return 0.0
        e = float(np.linalg.norm(self._vector(X))) - self.L
        f = self.k * e if (e > 0 or not self.tira) else 0.0
        return f if self.maximo is None else min(f, self.maximo)

    def evaluar(self, X, orden: int):
        """Su energía y, según el orden, la fuerza sobre i (menos la de j) y su Hessiano (3 × 3)."""
        d = self._vector(X)
        r = float(np.linalg.norm(d))
        e = r - self.L
        if not self.activa or (self.tira and e <= 0):
            return 0.0, None, None
        if self.maximo is not None and self.k * r > self.maximo:
            F = self.maximo
            n = d / r
            return F * r - F * F / (2 * self.k), F * n, (F / r) * (np.eye(3) - np.outer(n, n))
        E = 0.5 * self.k * e * e
        if orden == 0:
            return E, 0.0, None
        if self.L <= 0:
            return E, self.k * d, self.k * np.eye(3)
        n = d / max(r, 1e-12)
        nn = np.outer(n, n)
        return E, self.k * e * n, self.k * (nn + max(0.0, 1.0 - self.L / max(r, 1e-12)) * (np.eye(3) - nn))


@dataclass(eq=False)
class Suelo:
    """La tierra para unos nodos (los de una tela, como slice o como sus números): un resorte de un solo
    lado que no los deja bajar de z."""
    nodos: object
    z: float
    k: float = K_SUELO


# Lo que sigue es de las telas de las escenas de los 33 (`escenas33/telas.py`): sin `apoyos`, el conjunto no cambia.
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
    """Dos capas de una tela que no se cruzan (las mitades de una toalla en la cuerda, el frente y la espalda de una
    camisa): el nodo `i` de cada par va delante del `j`, a `separa` d o más en la dirección que da `normal(X)` al empezar
    el subpaso. Donde `cosida`, justo a esa distancia. `pega` (N/d) no las deja correrse una sobre otra."""
    i: np.ndarray
    j: np.ndarray
    separa: np.ndarray
    normal: object
    cosida: np.ndarray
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
        activa = self.cosida | (falta < 0)
        k = np.where(activa, self.k, 0.0)
        E = 0.5 * float(k @ falta ** 2)
        nn = n[:, :, None] * n[:, None, :]
        lado = np.where(self.cosida, self.k, self.pega)[:, None, None] * (np.eye(3) - nn)
        fl = np.einsum("nij,nj->ni", lado, e)
        E += 0.5 * float(np.sum(fl * e))
        if orden == 0:
            return E, [], []
        f = (k * falta)[:, None] * n + fl
        B = k[:, None, None] * nn + lado
        return E, [(self.i, f), (self.j, -f)], [(self.i, self.i, B), (self.j, self.j, B), (self.i, self.j, -B),
                                                (self.j, self.i, -B)]


# --------------------------------------------------------------------------
# Los contactos
# --------------------------------------------------------------------------
class _SoloMalla:
    """Lo que `MallaAcoplada` pide de un bloque para saber sus vértices y sus caras."""

    def __init__(self, V, F, mu):
        self.solido = Solido(np.asarray(V, float), np.asarray(F, np.int32), mu)


class Contacto:
    """Un contacto de IPC entre unas cuerdas (los nodos `cuerda` del conjunto), unas telas (`telas`: sus
    nodos) y unos bloques de T21e, con los sólidos quietos que tenga su `malla`."""

    def __init__(self, malla: MallaAcoplada, cuerda, telas=(), bloques=(), kappa: float = 1.0, eps: float = EPS_ROCE,
                 solidos=()):
        self.malla, self.kappa, self.eps = malla, kappa, eps
        self.cuerda = np.asarray(cuerda, int)
        self.telas = [np.asarray(t, int) for t in telas]
        self.bloques = list(bloques)
        self.dmin = malla.dmin
        self._P = None
        # Dónde están los vértices de cada sólido quieto, después de los de los bloques y las telas.
        fin = malla.rangos[-1][1] if malla.rangos else 0
        cortes = fin + np.cumsum([0, *(len(q.V) for q in solidos)])
        self._solidos = list(zip(cortes[:-1], cortes[1:]))

    def solido(self, k: int) -> np.ndarray:
        """Dónde están los vértices del sólido quieto k."""
        a, b = self._solidos[k]
        return self.malla.V_fijos[a:b]

    def mover(self, k: int, V) -> None:
        """Pone el sólido quieto k en los vértices V, entre un subpaso y el siguiente: el paso no ve su
        movimiento, así que es para lo que se aparta de la cuerda (un apoyo que baja)."""
        a, b = self._solidos[k]
        self.malla.V_fijos[a:b] = V

    def V(self, x, q=None) -> np.ndarray:
        """Los vértices de su malla, con los nodos del conjunto en x (N, 3) y los bloques en q."""
        q = q or {}
        mallas = [x[t] for t in self.telas] + [b.vertices(q.get(id(b), np.zeros(b.n))) for b in self.bloques]
        return self.malla.todos(x[self.cuerda], mallas)

    def lleva(self, N: int, desde: dict, total: int, q) -> sp.csr_matrix:
        """La matriz que lleva las incógnitas (los 3N nodos y los bloques, que empiezan en `desde`) a los
        vértices de su malla, transpuesta."""
        nv = self.malla.N + len(self.malla.V_fijos)
        if self._P is None or self._P.shape != (total, 3 * nv):
            de = np.concatenate([self.cuerda, *self.telas])
            gl = (3 * de[:, None] + np.arange(3)).ravel()
            self._P = sp.csr_matrix((np.ones(len(gl)), (gl, np.arange(len(gl)))), shape=(total, 3 * nv))
        if not self.bloques:
            return self._P
        fil, col, val = [], [], []
        a = 3 * (len(self.cuerda) + sum(len(t) for t in self.telas))
        for b in self.bloques:
            J = sp.coo_matrix(b.jacobiano(q[id(b)]))
            fil.append(J.col + desde[id(b)])
            col.append(J.row + a)
            val.append(J.data)
            a += J.shape[0]
        return self._P + sp.csr_matrix((np.concatenate(val), (np.concatenate(fil), np.concatenate(col))),
                                       shape=self._P.shape)

    def margen(self, x) -> float:
        """Lo que le sobra al par más cercano sobre dmin (infinito si ninguno está en la franja)."""
        return self.malla.margen_de(self.V(x))

    def libre(self, x0, x1, parte: float = DMIN_MOVIMIENTO) -> float:
        """La parte del camino recto de x0 a x1 libre de acercarse a menos de `parte` de dmin."""
        return self.malla.libre(self.V(x0), self.V(x1), parte * self.dmin)


def ContactoCuerda(X, nodos, solidos=(), altura_mesa=None, kappa: float | None = None, eps: float = EPS_ROCE,
                   bloques=()) -> Contacto:
    """El contacto de una cuerda (los nodos `nodos` de X, parejos) consigo misma, con los sólidos quietos,
    la mesa y los bloques. Sin `kappa`, la de una cuerda con unos 150 N."""
    nodos = np.asarray(nodos, int)
    malla = MallaAcoplada(np.asarray(X, float)[nodos], list(bloques), solidos, altura_mesa=altura_mesa, dmin=DMIN,
                          dhat=DHAT, vecinos=VECINOS)
    return Contacto(malla, nodos, bloques=bloques, kappa=rigidez_barrera(30.0) if kappa is None else kappa, eps=eps,
                    solidos=solidos)


def separados(X, nodos, separa: float = SEPARA) -> np.ndarray:
    """De unos nodos seguidos de una cuerda, los que van quedando a `separa` d o más del anterior."""
    nodos = np.asarray(nodos, int)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(np.asarray(X, float)[nodos], axis=0), axis=1))])
    out, ultimo = [nodos[0]], 0.0
    for n, x in zip(nodos[1:], s[1:]):
        if x - ultimo >= separa - 1e-9:
            out.append(n)
            ultimo = x
    return np.array(out, int)


def ContactoTela(X, cuerda, tela, idx, mu: float = MU_TELA, kappa: float = KAPPA_TELA, eps: float = EPS_TELA,
                 dmin: float = DMIN_TELA, dhat: float = DHAT_TELA) -> Contacto:
    """El contacto de una tela (los nodos `tela` y sus triángulos `idx`) con una cuerda (los nodos `cuerda`,
    en orden, separados al menos SEPARA): sus aristas y sus caras con los tramos de la cuerda, en los dos
    sentidos. La tela no choca consigo misma."""
    X = np.asarray(X, float)
    cuerda, tela = np.asarray(cuerda, int), np.asarray(tela, int)
    malla = MallaAcoplada(X[cuerda], [_SoloMalla(X[tela], idx, mu)], dmin=dmin, dhat=dhat, vecinos=1.5 * (dmin + dhat))
    return Contacto(malla, cuerda, telas=[tela], kappa=kappa, eps=eps)


# --------------------------------------------------------------------------
# El conjunto
# --------------------------------------------------------------------------
def resolver(H: sp.csr_matrix, b: np.ndarray) -> np.ndarray:
    """H p = b con SuperLU en modo simétrico: con una lona de 2000 vértices, un tercio menos que spsolve."""
    op = dict(permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0, options=dict(SymmetricMode=True))
    H = H.tocsc()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            p = spla.splu(H, **op).solve(b)
            if np.all(np.isfinite(p)):
                return p
        except RuntimeError:
            pass
        reg = 1e-8 * max(float(np.max(np.abs(H.diagonal()))), 1.0)
        return spla.splu((H + reg * sp.identity(H.shape[0], format="csc")).tocsc()).solve(b)


@dataclass
class _Estado:
    x: np.ndarray
    v: np.ndarray
    x1: np.ndarray | None
    v1: np.ndarray | None
    dt1: float
    t: float
    bloques: list


class Conjunto:
    """Las piezas (pares de pieza y sus posiciones de partida), sus `uniones` y sus `contactos`. `fijos` son
    los nodos que no se mueven solos. `aire` es el `Campo` del viento: sin él, el aire está quieto, y con
    `rho` = 0 no hay. `suelos`, la tierra para las telas; `bloques`, los cuerpos de T21e que toca la cuerda;
    `apoyos`, lo liso y quieto que tocan las telas, y sus capas (`Apoyo`, `Capas`).
    `visc` (N·s/d por nodo, un número o uno por nodo) frena todo: sirve para asentar. Con `bdf2` en falso,
    Euler."""

    def __init__(self, piezas=(), uniones=(), contactos=(), fijos=(), aire=None, rho: float = RHO, suelos=(),
                 bloques=(), visc=0.0, bdf2: bool = True, apoyos=()):
        self.piezas = []
        self.x = np.zeros((0, 3))
        self.v = np.zeros((0, 3))
        self._x1 = self._v1 = None
        self._dt1 = 0.0
        self.masa = np.zeros(0)
        self.t = 0.0
        self.uniones, self.contactos = list(uniones), list(contactos)
        self.suelos, self.bloques = list(suelos), list(bloques)
        self.apoyos = list(apoyos)
        self.fijos = list(fijos)
        self.aire, self.rho, self.visc, self.bdf2 = aire, rho, visc, bdf2
        self.newton = self.sin_converger = self.partidos = 0
        self.iteraciones = 0             # las del último subpaso
        self.medio: list = []            # los estados de en medio del último subpaso, si se partió
        for p, X in piezas:
            self.agregar(p, X)

    @property
    def N(self) -> int:
        return len(self.x)

    def agregar(self, pieza, X, V=None) -> slice:
        """Suma una pieza con sus nodos en X, quieta o con la velocidad V. Da sus nodos."""
        X = np.asarray(X, float).reshape(pieza.N, 3).copy()
        V = np.zeros_like(X) if V is None else np.asarray(V, float).reshape(pieza.N, 3).copy()
        pieza.desde = self.N
        self.piezas.append(pieza)
        self.x, self.v = np.vstack([self.x, X]), np.vstack([self.v, V])
        if self._x1 is not None:
            self._x1 = np.vstack([self._x1, X - self._dt1 * V])
            self._v1 = np.vstack([self._v1, V])
        self.masa = np.concatenate([self.masa, pieza.masa])
        return pieza.nodos

    def parar(self) -> None:
        """Deja todo quieto: el siguiente subpaso empieza de nuevo, con Euler."""
        self.v = np.zeros_like(self.x)
        self._x1 = self._v1 = None

    # --- La energía ---
    def _propia(self, x, orden: int, proyectar: bool):
        """La de las piezas, sus uniones y la tierra, sobre x (3N,)."""
        E, n3 = 0.0, 3 * self.N
        g = np.zeros(n3) if orden else None
        Hs = []
        for p in self.piezas:
            a, b = 3 * p.desde, 3 * (p.desde + p.N)
            r = p.evaluar(x[a:b], orden, proyectar)
            if orden == 0:
                E += r
                continue
            E += r[0]
            if not math.isfinite(r[0]):
                return math.inf, g, None
            g[a:b] += r[1]
            Hs.append(r[2])
        X = x.reshape(-1, 3)
        fil, col, val = [], [], []
        f9, c9 = np.divmod(np.arange(9), 3)
        for u in self.uniones:
            Eu, gu, Bu = u.evaluar(X, orden)
            E += Eu
            if orden == 0 or gu is None:
                continue
            g[3 * u.i:3 * u.i + 3] += gu
            pares = [(u.i, u.i, 1.0)]
            if u.j >= 0:
                g[3 * u.j:3 * u.j + 3] -= gu
                pares += [(u.j, u.j, 1.0), (u.i, u.j, -1.0), (u.j, u.i, -1.0)]
            for a, b, s in pares:
                fil.append(3 * a + f9)
                col.append(3 * b + c9)
                val.append(s * Bu.ravel())
        for s in self.suelos:
            z = X[s.nodos, 2]
            hund = np.minimum(0.0, z - s.z)
            E += 0.5 * s.k * float(hund @ hund)
            if orden:
                dof = 3 * np.arange(self.N)[s.nodos] + 2
                g[dof] += s.k * hund
                fil.append(dof)
                col.append(dof)
                val.append(np.where(hund < 0, s.k, 0.0))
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
        if orden == 1:
            return E, g, None
        H = sp.block_diag(Hs, format="csr") if Hs else sp.csr_matrix((n3, n3))
        if fil:
            H = H + sp.csr_matrix((np.concatenate(val), (np.concatenate(fil), np.concatenate(col))), shape=(n3, n3))
        return E, g, H

    def energia(self) -> tuple[float, float]:
        """La energía mecánica de ahora: la cinética (con la del aire que mueven las telas), y la elástica
        con el peso y las uniones."""
        Ma = self._aire(self.x, self.v, self.t)[2]
        cinetica = 0.5 * float(np.sum(self.masa[:, None] * self.v ** 2) + np.einsum("ni,nij,nj->", self.v, Ma, self.v))
        return cinetica, self._propia(self.x.ravel(), 0, False)

    def fuerza_del_aire(self) -> np.ndarray:
        """La fuerza del aire sobre cada nodo (N, 3), con las posiciones y las velocidades de ahora."""
        A, f0, _ = self._aire(self.x, self.v, self.t)
        return f0 - np.einsum("nij,nj->ni", A, self.v)

    def _aire(self, x, v, t: float):
        A, f0, Ma = np.zeros((self.N, 3, 3)), np.zeros((self.N, 3)), np.zeros((self.N, 3, 3))
        if self.rho > 0:
            for p in self.piezas:
                s = p.nodos
                A[s], f0[s], m = p.aire(x[s], v[s], self.aire, t, self.rho)
                if m is not None:
                    Ma[s] = m
        return A, f0, Ma

    # --- El subpaso ---
    def paso(self, dt: float, fuerzas=None) -> int:
        """Un subpaso de dt s, con las `fuerzas` (N, 3) de fuera, si las hay. Da las iteraciones de Newton.
        Las posiciones, las velocidades y el tiempo quedan en `x`, `v` y `t`."""
        self.medio = []
        antes = self.newton
        self._paso(float(dt), fuerzas, 0)
        self.iteraciones = self.newton - antes
        return self.iteraciones

    def _guardado(self) -> _Estado:
        return _Estado(self.x, self.v, self._x1, self._v1, self._dt1, self.t, [b.estado() for b in self.bloques])

    def _volver(self, e: _Estado) -> None:
        self.x, self.v, self._x1, self._v1, self._dt1, self.t = e.x, e.v, e.x1, e.v1, e.dt1, e.t
        for b, s in zip(self.bloques, e.bloques):
            b.volver(s)

    def _paso(self, dt: float, fuerzas, nivel: int) -> None:
        e = self._guardado()
        # Dónde están los bloques al empezar, para la recta de la CCD.
        antes = [c.V(self.x) for c in self.contactos]
        converge = self._newton(dt, fuerzas)
        bien = converge and all(c.malla.libre(V0, c.V(self.x), DMIN_MOVIMIENTO * c.dmin) >= 1.0
                                for c, V0 in zip(self.contactos, antes))
        if bien or nivel >= SUBDIVIDIR:
            self.sin_converger += 0 if converge else 1
            return
        self._volver(e)
        self.partidos += 1
        self._paso(dt / 2, fuerzas, nivel + 1)
        self.medio.append(self.x.copy())
        self._paso(dt / 2, fuerzas, nivel + 1)

    def _newton(self, dt: float, fuerzas) -> bool:
        x0, v0 = self.x, self.v
        # BDF2 con paso variable: x = x̂ + γ·v, con x̂ de los dos estados de antes (Euler, con uno).
        if self.bdf2 and self._x1 is not None:
            w = dt / self._dt1
            a, b = (1 + w) ** 2 / (1 + 2 * w), w * w / (1 + 2 * w)
            gam = dt * (1 + w) / (1 + 2 * w)
            xt, vt = a * x0 - b * self._x1, a * v0 - b * self._v1
        else:
            gam, xt, vt = dt, x0, v0
        xh = xt + gam * vt
        t1 = self.t + dt
        N, n3 = self.N, 3 * self.N
        A, f0, M = self._aire(x0, v0, t1)
        dg = np.arange(3)
        M[:, dg, dg] += self.masa[:, None]
        C = A / gam
        for s in self.apoyos:
            r = s.empezar(x0, v0)
            if r is not None:
                np.add.at(C, r[0], r[1] / gam)
        if np.any(self.visc):
            C[:, dg, dg] += np.broadcast_to(np.asarray(self.visc, float), (N,))[:, None] / gam
        In = M / gam ** 2
        # Todo sobre lo que se mueve, d = y − x0: ½ dᵀ(In + C + D)d + lineal·d.
        lin = np.einsum("nij,nj->ni", In, x0 - xh) + np.einsum("nij,nj->ni", C, x0 - xt) - f0
        if fuerzas is not None:
            lin = lin - fuerzas
        lin = lin.ravel()
        Hq = sp.bsr_matrix((In + C, np.arange(N), np.arange(N + 1)), shape=(n3, n3)).tocsr()
        Ds = []
        for p in self.piezas:
            K = p.freno(x0[p.nodos].ravel())
            Ds.append(sp.csr_matrix((3 * p.N, 3 * p.N)) if K is None else K / gam)
        D = sp.block_diag(Ds, format="csr")
        lin = lin + D @ (x0 - xt).ravel()
        Hq = Hq + D
        x0r = x0.ravel()
        # Los bloques de T21e: sus incógnitas, desde donde están.
        desde, total = {}, n3
        for bl in self.bloques:
            bl.empezar(dt)
            desde[id(bl)] = total
            total += bl.n
        libre = np.ones(total, bool)
        for n in self.fijos:
            libre[3 * n:3 * n + 3] = False
        dof = np.flatnonzero(libre)

        def qs(d):
            return {id(bl): d[desde[id(bl)]:desde[id(bl)] + bl.n] for bl in self.bloques}

        roces = []
        for c in self.contactos:
            r = c.malla.roce_desde(c.V(x0), c.kappa, c.eps) if c.eps > 0 else None
            if r is not None:
                roces.append((c, r))

        def evaluar(d, orden: int):
            dx, q = d[:n3], qs(d)
            y = x0r + dx
            X = y.reshape(N, 3)
            Hd = Hq @ dx
            E = 0.5 * float(dx @ Hd) + float(lin @ dx)
            if orden == 0:
                E += self._propia(y, 0, False)
                E += sum(bl.propia(q[id(bl)], 0) for bl in self.bloques)
                E += sum(c.malla.barrera_en(c.V(X, q), c.kappa, 0) for c in self.contactos)
                return E + sum(r(c.V(X, q), 0) for c, r in roces)
            Ee, ge, _ = self._propia(y, 1, False)
            E += Ee
            if not math.isfinite(Ee):
                return E, None, None
            g = Hd + lin + ge
            if self.bloques:
                gs = [g]
                for bl in self.bloques:
                    Eb, gb, _ = bl.propia(q[id(bl)], 1)
                    E += Eb
                    gs.append(gb)
                g = np.concatenate(gs)
            partes = [(c, c.malla.barrera_en(c.V(X, q), c.kappa, 1)) for c in self.contactos]
            partes += [(c, r(c.V(X, q), 1)) for c, r in roces]
            partes = [(c.lleva(N, desde, total, q), p) for c, p in partes]
            for P, (Ec, gc, _) in partes:
                E += Ec
                g = g + P @ gc

            def hessiano(proyectar: bool):
                H = self._propia(y, 2, proyectar)[2] + Hq
                if self.bloques:
                    H = sp.block_diag([H, *(sp.csr_matrix(bl.propia(q[id(bl)], 2, proyectar)[2])
                                            for bl in self.bloques)], format="csr")
                for P, (_, _, hess) in partes:
                    H = H + (P @ hess() @ P.T).tocsr()
                return H
            return E, g, hessiano

        def camino(d0, d1) -> float:
            """La parte del paso de d0 a d1 libre de choques."""
            a = 1.0
            for bl in self.bloques:
                if hasattr(bl, "tope"):
                    k = desde[id(bl)]
                    a = min(a, bl.tope((d1 - d0)[k:k + bl.n]))
            d1 = d0 + a * (d1 - d0)
            Xa, Xb = (x0r + d0[:n3]).reshape(N, 3), (x0r + d1[:n3]).reshape(N, 3)
            qa, qb = qs(d0), qs(d1)
            return a * min([1.0] + [c.malla.libre(c.V(Xa, qa), c.V(Xb, qb)) for c in self.contactos])

        # Se parte de la predicción, recortada.
        d = np.zeros(total)
        p0 = np.zeros(total)
        p0[:n3] = (xh - x0).ravel()
        p0[~libre] = 0.0
        if np.any(p0):
            a = camino(d, p0)
            prueba = (1.0 if a >= 1 else 0.8 * a) * p0
            if math.isfinite(evaluar(prueba, 0)):
                d = prueba
        converge = False
        for _ in range(MAX_NEWTON):
            E, g, hessiano = evaluar(d, 1)          # el Hessiano, solo si hace falta (la 24)
            if g is None:
                break
            gl = g[dof]
            if not len(dof) or float(np.max(np.abs(gl))) < TOL:
                converge = True
                break
            p = np.zeros(total)
            p[dof] = resolver(hessiano(False)[dof][:, dof], -gl)
            pend = float(gl @ p[dof])
            if not pend < 0:             # el exacto no baja: el proyectado
                p[dof] = resolver(hessiano(True)[dof][:, dof], -gl)
                pend = float(gl @ p[dof])
            if not pend < 0:             # tampoco: el gradiente
                p[dof] = -gl
                pend = -float(gl @ gl)
            alfa = camino(d, d + p)
            if alfa < 1.0:
                alfa *= 0.95
            entero = alfa >= 1.0
            while alfa > 1e-10:
                En = evaluar(d + alfa * p, 0)
                # Cerca del mínimo, la energía baja menos que su redondeo.
                if math.isfinite(En) and En <= E + 1e-4 * alfa * pend + 1e-12 * abs(E):
                    break
                alfa *= 0.5
            else:
                break
            d = d + alfa * p
            self.newton += 1
            if entero and alfa == 1.0 and float(np.max(np.abs(p))) < TOL_PASO:
                converge = True
                break
        x1 = (x0r + d[:n3]).reshape(N, 3)
        for bl, q in zip(self.bloques, qs(d).values()):
            bl.terminar(q, dt)
        self._x1, self._v1, self._dt1 = x0, v0, dt
        self.x, self.v, self.t = x1, (x1 - xt) / gam, t1
        return converge


# --------------------------------------------------------------------------
# Los cuadros
# --------------------------------------------------------------------------
@dataclass
class Corrida:
    """Los cuadros de un conjunto, a 60 por segundo: `X`, los nodos de todo en cada uno (el primero es de
    donde parte); `medio`, los estados de en medio de cada cuadro; y los pasos de Newton."""
    X: list
    medio: dict = field(default_factory=dict)
    newton: int = 0


def correr(c: Conjunto, segundos: float, antes=None, registro=None, subpasos: int = SUBPASOS, fuerzas=None,
           corrida: Corrida | None = None, parar=None) -> Corrida:
    """Corre el conjunto `segundos` s y da sus cuadros, o los suma a `corrida` (que termina en el estado de
    ahora). `antes(t, dt)` se llama antes de cada subpaso, con el tiempo al que va a llegar (mueve las
    anclas, cambia los largos); `registro(c)`, al terminar cada cuadro; `fuerzas(t)` da las de fuera, y si
    `parar(c)` da True al terminar un cuadro, termina ahí."""
    dt = 1.0 / (FPS * subpasos)
    out = corrida or Corrida([c.x.copy()])
    for _ in range(int(round(segundos * FPS))):
        medio = []
        for j in range(subpasos):
            if antes is not None:
                antes(c.t + dt, dt)
            out.newton += c.paso(dt, None if fuerzas is None else fuerzas(c.t + dt))
            medio += c.medio
            if j < subpasos - 1:
                medio.append(c.x.copy())
        out.X.append(c.x.copy())
        out.medio[len(out.X) - 1] = medio
        if registro is not None:
            registro(c)
        if parar is not None and parar(c):
            break
    return out


def comprobar(corrida: Corrida, contactos, desde: int = 0) -> list[str]:
    """Las fallas de los cuadros de una corrida, desde uno: en cada uno, que ningún par de un contacto quede
    a menos de dmin, y de un estado al siguiente, en línea recta, que nada pase a menos de
    DMIN_MOVIMIENTO·dmin (la CCD)."""
    fallas = []
    for i in range(desde, len(corrida.X)):
        x = corrida.X[i]
        for c in contactos:
            m = c.margen(x)
            if m < -1e-9:
                fallas.append(f"cuadro {i}: un par queda a {m + c.dmin:.3f}, menos de {c.dmin}")
            if i > desde:
                cadena = [corrida.X[i - 1], *corrida.medio.get(i, ()), x]
                if min(c.libre(p, q) for p, q in zip(cadena[:-1], cadena[1:])) < 1.0:
                    fallas.append(f"cuadro {i}: entre el cuadro {i - 1} y este, algo pasa a menos de "
                                  f"{DMIN_MOVIMIENTO * c.dmin:.2f} d")
    return fallas
