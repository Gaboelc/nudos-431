"""La tela del motor (T21e): el toldo de «En la práctica» del as de guía.

El toldo es de 3 × 3 m (LADO, 375 d) y lo simula el motor, porque el render de T22b dibuja cada
cuadro por separado (una tela de Blender depende de los cuadros anteriores) y porque el toldo se
apoya en la cumbrera y lo mueve el viento. Va a T22b como `deformables["toldo"]` (`deformable`).

**La malla.** Un cuadrado de `n` × `n` vértices, con la uv de 0 a 1. Las filas de los ojales van a
OJAL_ADENTRO del borde, y entre ellas la malla es pareja, con una cantidad par de celdas: así cada
ojal (las cuatro esquinas y el medio de cada borde) cae justo en un vértice.

**La energía.** Resortes de estirar en los lados de cada celda y de cortar en sus diagonales, y de
doblar entre cada vértice y el que está a dos de él en la misma fila o columna (resisten que la tela
se pliegue sobre sí misma; con poca rigidez, se dobla como una lona). Más el peso, la tierra
(z ≥ GROSOR), los cilindros en que se apoya (la cumbrera, como una fila de puntos con su radio) y las
esquinas pegadas a sus metas. El contacto es un resorte de un solo lado, con mucha rigidez.

**El paso.** Euler implícito: cada subpaso minimiza el potencial incremental (la inercia, la energía
y las fuerzas de fuera) con Newton, con el Hessiano de cada resorte dejado semidefinido positivo (el
de un resorte comprimido pierde su parte transversal). El viento y el aire van como fuerzas de fuera
del comienzo del subpaso.

**Las esquinas.** Cada una puede ir pegada a una meta que se mueve: rígida (`Pegada`, como el ojal
al prusik que va sobre la cuerda) o con una fuerza máxima (`Pegada(..., fuerza=F)`, como una mano
que tira de una esquina y se detiene cuando la tela tira con F).

La tela siente la cuerda, pero la cuerda no siente la tela: la cuerda se simula antes, y cada cuadro
suyo entra acá como cilindros quietos durante ese cuadro.

Las unidades son las del motor: largos en d (8 mm) y fuerzas en N. La masa va en N·s²/d (los kg por
el diámetro en metros), así que una aceleración va en d/s².
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from nudos.fisica.materiales import CUERDA_8MM, GRAVEDAD

D_M = CUERDA_8MM.diametro_m      # m: la unidad de largo del motor
LADO = 375.0                     # d: el toldo de 3 × 3 m
OJAL_ADENTRO = 3.5               # d: los ojales, a esto del borde
CELDAS = 28                      # celdas entre las dos filas de ojales (par: el medio cae en un vértice)
GRAMAJE = 0.15                   # kg/m²: una lona de polietileno
K_ESTIRAR = 50.0                 # N/d: cada lado de una celda de 13 d (un 1 % con 6,6 N)
K_CORTAR = 5.0                   # N/d: cada diagonal
K_DOBLAR = 0.05                  # N/d: entre un vértice y el que está a dos de él
GROSOR = 0.15                    # d: lo que la tela queda afuera de lo que toca (1 mm de lona y margen)
K_CONTACTO = 2000.0              # N/d
K_PEGADA = 400.0                 # N/d: la esquina pegada a su meta
K_LADO = 2.0                     # N/d: lo que la cumbrera tiene centrada la fila que se apoya en ella
LADO_RIEL = 3.0                  # d: más de esto de lado, la fila ya no se apoya en la cumbrera
AIRE = 1e-4                      # N·s/d por vértice: el aire que frena la tela (cae a 1 m/s)
FPS = 60
SUBPASOS = 4
TOL = 1e-5                       # N: Newton termina cuando ninguna fuerza pasa esto (el peso de un
                                 # vértice es 0,014 N)
TOL_CG = 1e-4                    # el gradiente conjugado de cada paso de Newton (Newton inexacto)
MAX_NEWTON = 30
G = GRAVEDAD / D_M               # d/s²


# --------------------------------------------------------------------------
# La malla
# --------------------------------------------------------------------------
def coordenadas(lado: float = LADO, adentro: float = OJAL_ADENTRO, celdas: int = CELDAS) -> np.ndarray:
    """Las coordenadas de las filas (o columnas) de la malla, de 0 a `lado`: el borde, la fila de
    los ojales y `celdas` celdas parejas hasta la otra fila de ojales y el otro borde."""
    if celdas % 2:
        raise ValueError("las celdas entre los ojales tienen que ser pares, para que el medio caiga en un vértice")
    medio = np.linspace(adentro, lado - adentro, celdas + 1)
    return np.concatenate([[0.0], medio, [lado]])


@dataclass
class Malla:
    """La malla de la tela, plana: `P` (v, 2) en d sobre el cuadrado, `uv` (v, 2) de 0 a 1, los
    triángulos `idx` (m, 3) y los resortes (`pares` (s, 2), `largos` (s,) y `rigidez` (s,)). El vértice
    (i, j) es el i·n + j, con i a lo largo de la segunda coordenada."""
    n: int
    P: np.ndarray
    uv: np.ndarray
    idx: np.ndarray
    pares: np.ndarray
    largos: np.ndarray
    rigidez: np.ndarray
    area: np.ndarray        # m² que le tocan a cada vértice

    def vertice(self, i: int, j: int) -> int:
        return i * self.n + j

    def ojales(self) -> list[list[int]]:
        """Los vértices de cada ojal, de `ojal-0` a `ojal-7` (el orden acordado con T22c): las
        esquinas y el medio de cada borde, cada uno con el vértice del ojal primero y después sus
        vecinos en la malla (para que la utilería oriente el ojal). Sobre el cuadrado plano, la
        esquina 0 es (0, 0), la 1 es (lado, 0), la 2 es (lado, lado) y la 3 es (0, lado); los medios
        son los de los bordes 0-1, 1-2, 2-3 y 3-0. Cómo queda el cuadrado en el mundo lo dice quien
        lo coloca (`Tela.colocar`)."""
        a, b, m = 1, self.n - 2, (self.n - 1) // 2
        centros = [(a, a), (a, b), (b, b), (b, a), (a, m), (m, b), (b, m), (m, a)]
        out = []
        for i, j in centros:
            vecinos = [(i + di, j + dj) for di, dj in ((0, -1), (-1, 0), (0, 1), (1, 0))]
            out.append([self.vertice(i, j)] + [self.vertice(p, q) for p, q in vecinos
                                                 if 0 <= p < self.n and 0 <= q < self.n])
        return out


def malla(lado: float = LADO, adentro: float = OJAL_ADENTRO, celdas: int = CELDAS) -> Malla:
    """La malla del toldo (`coordenadas` en las dos direcciones)."""
    c = coordenadas(lado, adentro, celdas)
    n = len(c)
    J, I = np.meshgrid(np.arange(n), np.arange(n))
    P = np.column_stack([c[J.ravel()], c[I.ravel()]])
    uv = P / lado
    v = lambda i, j: i * n + j   # noqa: E731
    tri, pares, rig = [], [], []
    for i in range(n - 1):
        for j in range(n - 1):
            a, b, cc, d = v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)
            # La diagonal alterna, para que la malla no tenga una dirección preferida.
            if (i + j) % 2 == 0:
                tri += [(a, b, cc), (a, cc, d)]
            else:
                tri += [(a, b, d), (b, cc, d)]
            pares += [(a, cc), (b, d)]
            rig += [K_CORTAR, K_CORTAR]
    for i in range(n):
        for j in range(n - 1):
            pares += [(v(i, j), v(i, j + 1)), (v(j, i), v(j + 1, i))]
            rig += [K_ESTIRAR, K_ESTIRAR]
    for i in range(n):
        for j in range(n - 2):
            pares += [(v(i, j), v(i, j + 2)), (v(j, i), v(j + 2, i))]
            rig += [K_DOBLAR, K_DOBLAR]
    pares = np.array(pares, int)
    largos = np.linalg.norm(P[pares[:, 1]] - P[pares[:, 0]], axis=1)
    # El área de cada vértice: la mitad de las celdas vecinas en cada dirección, en m².
    w = np.zeros(n)
    w[:-1] += np.diff(c) / 2
    w[1:] += np.diff(c) / 2
    area = (w[I.ravel()] * w[J.ravel()]) * D_M ** 2
    return Malla(n, P, uv, np.array(tri, int), pares, largos, np.array(rig, float), area)


# --------------------------------------------------------------------------
# Lo que toca la tela y lo que la lleva
# --------------------------------------------------------------------------
@dataclass
class Cilindros:
    """Lo que la tela no atraviesa, como una fila de puntos con su radio (la cuerda, cada h: así la
    distancia a la cuerda es la distancia al punto más cercano, con un error de h²/8 en la recta).
    `puntos` (k, 3) y `radio` en d, el de la cuerda; la tela queda GROSOR más afuera."""
    puntos: np.ndarray
    radio: float = 0.5

    def __post_init__(self):
        from scipy.spatial import cKDTree
        self.puntos = np.asarray(self.puntos, float)
        self.arbol = cKDTree(self.puntos)


@dataclass
class Riel:
    """Una cuerda tensa sobre la que se apoya una fila de vértices de la tela, como la cumbrera bajo
    el doblez del toldo. Con los cilindros solos, la fila (un vértice cada 19 d, sobre una cuerda de
    un diámetro) resbalaba por el costado de la cuerda antes de que los lados del toldo se tensaran, y
    la tela quedaba colgando por debajo, atravesada por la cuerda. Sobre el riel, cada vértice de la
    fila queda encima de la cuerda (`radio` + GROSOR sobre su eje, con el resorte de contacto) mientras
    no se aparte más de LADO_RIEL, y un resorte de lado suave (`lado`) la tiene centrada: hace lo que
    el roce de la cuerda con la tela. `puntos` (k, 3) es la cuerda, en orden a lo largo de x."""
    vertices: np.ndarray
    puntos: np.ndarray
    radio: float = 0.5
    lado: float = K_LADO

    def __post_init__(self):
        self.vertices = np.asarray(self.vertices, int)
        self.puntos = np.asarray(self.puntos, float)

    def en(self, x) -> tuple[np.ndarray, np.ndarray]:
        """La y y la z de la cuerda en cada x."""
        P = self.puntos
        return np.interp(x, P[:, 0], P[:, 1]), np.interp(x, P[:, 0], P[:, 2])


@dataclass
class Pegada:
    """Un vértice de la tela pegado a una meta que se mueve, `meta(t)` en d. Sin `fuerza`, con un
    resorte rígido; con `fuerza` (N), el resorte se satura y nunca tira más que eso, como una mano
    que lleva una esquina y se detiene cuando la tela tira con esa fuerza."""
    vertice: int
    meta: Callable[[float], np.ndarray]
    fuerza: float | None = None
    rigidez: float = K_PEGADA


@dataclass
class Viento:
    """El viento: una presión (Pa) en la dirección `direccion` que cambia con el tiempo
    (`presion(t)`). Empuja cada vértice por su normal, con lo que la tela le da de frente."""
    direccion: np.ndarray
    presion: Callable[[float], float]


def rafagas(desde: float, subir: float, maxima: float, semilla: int = 0) -> Callable[[float], float]:
    """Unas ráfagas que empiezan en `desde` (s) y suben de a poco en `subir` s hasta `maxima` Pa:
    una suma de ondas lentas, siempre positiva, multiplicada por una rampa de quinto grado. Es una
    función del tiempo, así que dos corridas dan lo mismo."""
    rng = np.random.default_rng(semilla)
    frec = rng.uniform(0.15, 0.6, 4)
    fase = rng.uniform(0, 2 * math.pi, 4)

    def presion(t: float) -> float:
        if t <= desde:
            return 0.0
        x = min(1.0, (t - desde) / subir)
        rampa = x ** 3 * (x * (6 * x - 15) + 10)
        onda = 0.6 + 0.4 * float(np.mean(np.sin(2 * math.pi * frec * (t - desde) + fase)))
        return maxima * rampa * onda
    return presion


# --------------------------------------------------------------------------
# La energía
# --------------------------------------------------------------------------
def _resortes(x, pares, largos, rigidez):
    """La energía, el gradiente y el Hessiano (semidefinido positivo) de los resortes."""
    e = x[pares[:, 1]] - x[pares[:, 0]]
    L = np.linalg.norm(e, axis=1)
    L = np.maximum(L, 1e-12)
    u = e / L[:, None]
    estira = L - largos
    E = 0.5 * float(np.sum(rigidez * estira ** 2))
    f = (rigidez * estira)[:, None] * u              # la fuerza sobre el segundo vértice, hacia el primero
    g = np.zeros_like(x)
    np.add.at(g, pares[:, 1], f)
    np.add.at(g, pares[:, 0], -f)
    # H = k [u uᵀ + max(0, 1 − l/L) (I − u uᵀ)]
    transv = rigidez * np.maximum(0.0, 1.0 - largos / L)
    uu = u[:, :, None] * u[:, None, :]
    B = rigidez[:, None, None] * uu + transv[:, None, None] * (np.eye(3)[None] - uu)
    return E, g, B


@dataclass
class _Patron:
    """La forma fija del Hessiano de una malla: los cuatro bloques 3 × 3 de cada resorte y uno en la
    diagonal de cada vértice (la masa, el contacto y las pegadas). Armar la matriz es sumar los
    valores en su lugar (`armar`), sin ordenar nada: con csr_matrix desde coordenadas, armarla
    tardaba más que resolverla."""
    n: int
    donde: np.ndarray
    indices: np.ndarray
    indptr: np.ndarray

    @classmethod
    def de(cls, pares, n: int) -> "_Patron":
        s = len(pares)
        k3 = np.arange(3)
        a, b = pares[:, 0], pares[:, 1]
        fil = np.stack([np.broadcast_to(3 * p[:, None, None] + k3[None, :, None], (s, 3, 3))
                        for p in (a, b, a, b)], axis=1)
        col = np.stack([np.broadcast_to(3 * r[:, None, None] + k3[None, None, :], (s, 3, 3))
                        for r in (a, b, b, a)], axis=1)
        vs = np.arange(n)
        fd = np.broadcast_to(3 * vs[:, None, None] + k3[None, :, None], (n, 3, 3))
        cd = np.broadcast_to(3 * vs[:, None, None] + k3[None, None, :], (n, 3, 3))
        N3 = 3 * n
        lin = np.concatenate([fil.ravel(), fd.ravel()]).astype(np.int64) * N3 + np.concatenate(
            [col.ravel(), cd.ravel()])
        unicos, donde = np.unique(lin, return_inverse=True)
        filas = unicos // N3
        return cls(n, donde, (unicos % N3).astype(np.int32),
                   np.searchsorted(filas, np.arange(N3 + 1)).astype(np.int32))

    def armar(self, B, D) -> sp.csr_matrix:
        """El Hessiano con los bloques B (s, 3, 3) de los resortes y D (n, 3, 3) de la diagonal."""
        S = np.empty((len(B), 4, 3, 3))
        S[:, 0] = S[:, 1] = B
        S[:, 2] = S[:, 3] = -B
        datos = np.bincount(self.donde, weights=np.concatenate([S.ravel(), np.asarray(D).ravel()]),
                            minlength=len(self.indices))
        return sp.csr_matrix((datos, self.indices, self.indptr), shape=(3 * self.n, 3 * self.n))


_NADA = (np.zeros(0, int), np.zeros((0, 3, 3)))


def _contacto(x, cilindros: list[Cilindros]):
    """La tierra y los cilindros: resortes de un solo lado. Da la energía, el gradiente y los
    bloques de la diagonal (los vértices y sus bloques)."""
    E = 0.0
    g = np.zeros_like(x)
    vs, Bs = [_NADA[0]], [_NADA[1]]
    hund = GROSOR - x[:, 2]
    dentro = np.flatnonzero(hund > 0)
    if len(dentro):
        E += 0.5 * K_CONTACTO * float(np.sum(hund[dentro] ** 2))
        g[dentro, 2] -= K_CONTACTO * hund[dentro]
        B = np.zeros((len(dentro), 3, 3))
        B[:, 2, 2] = K_CONTACTO
        vs.append(dentro)
        Bs.append(B)
    for c in cilindros:
        if isinstance(c, Riel):
            v = c.vertices
            P = c.puntos
            sobre = v[(x[v, 0] >= P[0, 0]) & (x[v, 0] <= P[-1, 0])]
            if not len(sobre):
                continue
            yl, zl = c.en(x[sobre, 0])
            dy = x[sobre, 1] - yl
            h = zl + c.radio + GROSOR - x[sobre, 2]
            debajo = (h > 0) & (np.abs(dy) < LADO_RIEL)
            E += 0.5 * K_CONTACTO * float(np.sum(h[debajo] ** 2)) + 0.5 * c.lado * float(np.sum(dy ** 2))
            g[sobre[debajo], 2] -= K_CONTACTO * h[debajo]
            g[sobre, 1] += c.lado * dy
            B = np.zeros((len(sobre), 3, 3))
            B[:, 1, 1] = c.lado
            B[debajo, 2, 2] = K_CONTACTO
            vs.append(sobre)
            Bs.append(B)
            continue
        alcance = c.radio + GROSOR
        dist, cual = c.arbol.query(x, distance_upper_bound=alcance)
        toca = np.flatnonzero(np.isfinite(dist) & (dist > 1e-9))
        if not len(toca):
            continue
        d = x[toca] - c.puntos[cual[toca]]
        r = np.linalg.norm(d, axis=1)
        nrm = d / r[:, None]
        h = alcance - r
        E += 0.5 * K_CONTACTO * float(np.sum(h ** 2))
        g[toca] -= (K_CONTACTO * h)[:, None] * nrm
        vs.append(toca)
        Bs.append(K_CONTACTO * nrm[:, :, None] * nrm[:, None, :])
    return E, g, np.concatenate(vs), np.concatenate(Bs)


def _pegadas(x, pegadas: list[Pegada], t: float):
    """Las esquinas pegadas a sus metas en el tiempo t: la energía, el gradiente y los bloques de
    la diagonal."""
    E = 0.0
    g = np.zeros_like(x)
    vs, Bs = [], []
    for p in pegadas:
        d = x[p.vertice] - np.asarray(p.meta(t), float)
        r = float(np.linalg.norm(d))
        k = p.rigidez
        if p.fuerza is None or r <= p.fuerza / k:
            E += 0.5 * k * r * r
            g[p.vertice] += k * d
            B = k * np.eye(3)
        else:
            F = p.fuerza
            E += F * r - F * F / (2 * k)
            nrm = d / r
            g[p.vertice] += F * nrm
            B = (F / r) * (np.eye(3) - np.outer(nrm, nrm))
        vs.append(p.vertice)
        Bs.append(B)
    if not vs:
        return E, g, *_NADA
    return E, g, np.array(vs, int), np.array(Bs)


def fuerza_de(p: Pegada, x, t: float) -> float:
    """Con cuánta fuerza (N) tira la pegada p del vértice en x (v, 3), en el tiempo t."""
    r = float(np.linalg.norm(np.asarray(x[p.vertice]) - np.asarray(p.meta(t), float)))
    return r * p.rigidez if p.fuerza is None else min(p.fuerza, r * p.rigidez)


def normales(x, idx) -> np.ndarray:
    """La normal de cada vértice, con el área de sus triángulos."""
    a, b, c = x[idx[:, 0]], x[idx[:, 1]], x[idx[:, 2]]
    nt = np.cross(b - a, c - a)
    nv = np.zeros_like(x)
    for k in range(3):
        np.add.at(nv, idx[:, k], nt)
    return nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-12)[:, None]


# --------------------------------------------------------------------------
# La tela que se mueve
# --------------------------------------------------------------------------
@dataclass
class Tela:
    """La tela con su estado: la malla, las posiciones `x` (v, 3) y las velocidades `v`, en d y d/s."""
    m: Malla
    x: np.ndarray
    v: np.ndarray = None
    t: float = 0.0
    pegadas: list = field(default_factory=list)
    viento: Viento | None = None
    newton: int = 0

    def __post_init__(self):
        self.x = np.asarray(self.x, float).copy()
        if self.v is None:
            self.v = np.zeros_like(self.x)
        masa_kg = self.m.area * GRAMAJE
        self.masa = masa_kg * D_M                 # N·s²/d
        self.peso = masa_kg * GRAVEDAD            # N
        self.patron = _Patron.de(self.m.pares, len(self.x))

    @classmethod
    def colocar(cls, m: Malla, origen, eje_u, eje_v, **k) -> "Tela":
        """La tela plana con su esquina (0, 0) en `origen` y sus lados a lo largo de `eje_u` y
        `eje_v` (unitarios, en el mundo)."""
        o, eu, ev = (np.asarray(a, float) for a in (origen, eje_u, eje_v))
        return cls(m, o + m.P[:, :1] * eu + m.P[:, 1:] * ev, **k)

    def _fuera(self, t: float) -> np.ndarray:
        """Las fuerzas de fuera en el tiempo t: el peso, el viento y el aire (con la velocidad de ahora)."""
        f = np.zeros_like(self.x)
        f[:, 2] -= self.peso
        f -= AIRE * self.v
        if self.viento is not None:
            p = float(self.viento.presion(t))
            if p > 0:
                nv = normales(self.x, self.m.idx)
                w = np.asarray(self.viento.direccion, float)
                w = w / np.linalg.norm(w)
                cara = nv @ w
                f += (p * self.m.area * cara)[:, None] * nv
        return f

    def subpaso(self, dt: float, cilindros: list[Cilindros]) -> None:
        """Un paso de Euler implícito de dt s: Newton sobre el potencial incremental, con búsqueda
        en línea, hasta que ninguna fuerza pasa TOL."""
        t1 = self.t + dt
        n = len(self.x)
        M = np.repeat(self.masa, 3)
        y = (self.x + dt * self.v + dt * dt * self._fuera(self.t) / self.masa[:, None]).ravel()

        def evaluar(xv, orden=2):
            X = xv.reshape(n, 3)
            d = xv - y
            E = 0.5 * float(np.sum(M * d * d)) / dt ** 2
            Er, gr, B = _resortes(X, self.m.pares, self.m.largos, self.m.rigidez)
            Ec, gc, vc, bc = _contacto(X, cilindros)
            Ep, gp, vp, bp = _pegadas(X, self.pegadas, t1)
            E += Er + Ec + Ep
            if orden == 0:
                return E
            g = M * d / dt ** 2 + (gr + gc + gp).ravel()
            D = np.zeros((n, 3, 3))
            D[:, [0, 1, 2], [0, 1, 2]] = (self.masa / dt ** 2)[:, None]
            np.add.at(D, vc, bc)
            np.add.at(D, vp, bp)
            return E, g, self.patron.armar(B, D)

        xv = (self.x + dt * self.v).ravel()
        for _ in range(MAX_NEWTON):
            E, g, H = evaluar(xv)
            if float(np.max(np.abs(g))) < TOL:
                break
            # Gradiente conjugado con la diagonal: H es semidefinida positiva más la masa, y en esta
            # malla resuelve en un milisegundo lo que spsolve en 24.
            Mi = sp.diags(1.0 / H.diagonal())
            p, _ = spla.cg(H, -g, rtol=TOL_CG, M=Mi, maxiter=2000)
            a, pendiente = 1.0, float(g @ p)
            for _ in range(30):
                if evaluar(xv + a * p, 0) <= E + 1e-4 * a * pendiente:
                    break
                a *= 0.5
            xv = xv + a * p
            self.newton += 1
            if a * float(np.max(np.abs(p))) < 1e-9:
                break
        X = xv.reshape(n, 3)
        self.v = (X - self.x) / dt
        self.x = X
        self.t = t1

    def cuadro(self, cilindros: list[Cilindros], subpasos: int = SUBPASOS) -> np.ndarray:
        """Un cuadro de 1/FPS s, en `subpasos` subpasos. Da las posiciones."""
        dt = 1.0 / FPS / subpasos
        for _ in range(subpasos):
            self.subpaso(dt, cilindros)
        return self.x.copy()


def deformable(m: Malla, cuadros: list[np.ndarray]) -> dict:
    """La tela para T22b, en el formato acordado de `deformables`: los triángulos, la uv, las
    posiciones de cada cuadro (float32, en d) y los vértices de cada ojal."""
    return {"idx": m.idx.astype(np.int32), "uv": m.uv.astype(np.float32),
            "pos": np.asarray(cuadros, np.float32), "ojales": m.ojales()}
