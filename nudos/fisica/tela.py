"""La tela del motor: la lona del toldo de «En la práctica» del as de guía, y las demás (la bandera, la ropa).

La mueve `conjunto.Conjunto`, en el mismo Newton que las cuerdas (tasks/t/viento.md). El toldo es de
3 × 3 m (LADO, 375 d), y va a T22b y T22c como `deformables["toldo"]` (`deformable`): el render dibuja
cada cuadro por separado, y una tela de Blender depende de los cuadros anteriores.

**La malla.** Un rectángulo de filas y columnas (`Malla`), con la uv de 0 a 1 y la diagonal alterna. En
el toldo (`malla`) las filas de los ojales van a OJAL_ADENTRO del borde, y entre ellas la malla es
pareja, con una cantidad par de celdas: así cada ojal (las cuatro esquinas y el medio de cada borde)
cae justo en un vértice.

**La energía** (`Lona`), sin la inercia ni el aire, que los pone el conjunto:

- **resortes de estirar** en los lados de las celdas, cada uno con el ancho de tela que le toca (en el
  borde, más el del dobladillo), y **de cortar** en las diagonales. Al comprimirse ceden `blando` veces
  menos: una lona no empuja, se arruga;
- **la flexión isométrica** de Bergou y otros (2006): cuadrática, así que su Hessiano es constante. En
  esta malla, doblarla cuesta de 3 veces (a lo largo de sus filas) a 4,5 (en diagonal) lo que diría su
  rigidez, y es con esa con la que se eligió FLEXION;
- **el peso.**

El Hessiano de cada resorte se deja semidefinido positivo (el de uno comprimido pierde su parte
transversal).

Una tela que se va a doblar sobre una recta (el toldo, sobre su diagonal) no lleva los resortes de
cortar que la cruzan: doblada, sus dos puntas quedan juntas, y el resorte empujaría con toda su fuerza
en cualquier dirección.

**Los dobleces que se guardan** (`Dobleces`; una prueba, apagada: `guarda` = 0). Con la flexión sola, la
tela vuelve a quedar lisa. Con `guarda`, cada doblez lleva además un roce, el de los hilos entre sí: un
resorte hasta su ángulo de reposo, que se corre cuando el resorte pasa de su tope. La idea es la de Miguel
y otros (2013), «Modeling and Estimation of Internal Friction in Cloth», con un tope fijo en vez de su
curva.

Las unidades son las del motor: largos en d (8 mm) y fuerzas en N. La masa va en N·s²/d (los kg por
el diámetro en metros), así que una aceleración va en d/s².
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp

from nudos.fisica.materiales import CUERDA_8MM, GRAVEDAD

D_M = CUERDA_8MM.diametro_m      # m: la unidad de largo del motor
LADO = 375.0                     # d: el toldo de 3 × 3 m
OJAL_ADENTRO = 3.5               # d: los ojales, a esto del borde
CELDAS = 42                      # celdas entre las dos filas de ojales (par: el medio cae en un vértice)
GRAMAJE = 0.15                   # kg/m²: una lona de polietileno
K_ESTIRAR = 50.0                 # N/d: lo que tira una tira de lona tan ancha como larga (6,6 N, un 1 % de 13 d)
K_CORTAR = 5.0                   # N/d: cada diagonal
BLANDO = 0.3                     # al comprimirse, los resortes ceden a esta parte de su rigidez
DOBLADILLO = 2 * 3.1             # d: en el borde, dos vueltas más de 2,5 cm
FLEXION = 0.06                   # N·d: lo que resiste doblarse
GROSOR = 0.15                    # d: lo que la tela queda afuera de lo que toca (1 mm de lona y margen)
ROCE_VECES = 4.0                 # el resorte del roce de un doblez, en veces la flexión (solo con `guarda`)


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
    """La malla de una tela, plana: las coordenadas de sus columnas `x` (n,) y de sus filas `y` (m,), en
    d; los vértices `P` (m·n, 2) y su `uv`, de 0 a 1; los triángulos `idx`; y los resortes: `pares`, sus
    `largos` y su `clase` (0, a lo largo de x; 1, a lo largo de y; 2, de cortar). El vértice (i, j) es el
    i·n + j, con i a lo largo de la segunda coordenada."""
    x: np.ndarray
    y: np.ndarray
    P: np.ndarray
    uv: np.ndarray
    idx: np.ndarray
    pares: np.ndarray
    largos: np.ndarray
    clase: np.ndarray

    @property
    def n(self) -> int:
        return len(self.x)

    def vertice(self, i: int, j: int) -> int:
        return i * self.n + j

    def ojales(self) -> list[list[int]]:
        """Los vértices de cada ojal del toldo, de `ojal-0` a `ojal-7` (el orden acordado con T22c): las
        esquinas y el medio de cada borde, cada uno con el vértice del ojal primero y después sus
        vecinos en la malla (para que la utilería oriente el ojal). Sobre el cuadrado plano, la
        esquina 0 es (0, 0), la 1 es (lado, 0), la 2 es (lado, lado) y la 3 es (0, lado); los medios
        son los de los bordes 0-1, 1-2, 2-3 y 3-0."""
        a, b, m = 1, self.n - 2, (self.n - 1) // 2
        centros = [(a, a), (a, b), (b, b), (b, a), (a, m), (m, b), (b, m), (m, a)]
        out = []
        for i, j in centros:
            vecinos = [(i + di, j + dj) for di, dj in ((0, -1), (-1, 0), (0, 1), (1, 0))]
            out.append([self.vertice(i, j)] + [self.vertice(p, q) for p, q in vecinos
                                                 if 0 <= p < self.n and 0 <= q < self.n])
        return out


def _malla(x, y) -> Malla:
    x, y = np.asarray(x, float), np.asarray(y, float)
    n, m = len(x), len(y)
    J, I = np.meshgrid(np.arange(n), np.arange(m))
    P = np.column_stack([x[J.ravel()], y[I.ravel()]])
    v = np.arange(n * m).reshape(m, n)
    a, b, c, d = (q.ravel() for q in (v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]))
    # La diagonal alterna, para que la malla no tenga una dirección preferida.
    par = ((I[:-1, :-1] + J[:-1, :-1]) % 2 == 0).ravel()[:, None]
    t1 = np.where(par, np.column_stack([a, b, c]), np.column_stack([a, b, d]))
    t2 = np.where(par, np.column_stack([a, c, d]), np.column_stack([b, c, d]))
    idx = np.stack([t1, t2], axis=1).reshape(-1, 3)
    lados_x = np.column_stack([v[:, :-1].ravel(), v[:, 1:].ravel()])
    lados_y = np.column_stack([v[:-1].ravel(), v[1:].ravel()])
    cortar = np.stack([np.column_stack([a, c]), np.column_stack([b, d])], axis=1).reshape(-1, 2)
    pares = np.vstack([lados_x, lados_y, cortar])
    clase = np.repeat([0, 1, 2], [len(lados_x), len(lados_y), len(cortar)])
    largos = np.linalg.norm(P[pares[:, 1]] - P[pares[:, 0]], axis=1)
    return Malla(x, y, P, P / [x[-1], y[-1]], idx, pares, largos, clase)


def malla(lado: float = LADO, adentro: float = OJAL_ADENTRO, celdas: int = CELDAS) -> Malla:
    """La malla del toldo (`coordenadas` en las dos direcciones)."""
    c = coordenadas(lado, adentro, celdas)
    return _malla(c, c)


def malla_rect(largo: float, alto: float, nx: int, ny: int) -> Malla:
    """La malla de una tela de `largo` × `alto` d, con nx × ny celdas parejas (una bandera, la ropa)."""
    return _malla(np.linspace(0.0, largo, nx + 1), np.linspace(0.0, alto, ny + 1))


def normales(x, idx) -> np.ndarray:
    """La normal de cada vértice, con el área de sus triángulos."""
    x = np.asarray(x, float)
    a, b, c = x[idx[:, 0]], x[idx[:, 1]], x[idx[:, 2]]
    nt = np.cross(b - a, c - a)
    nv = np.zeros_like(x)
    for k in range(3):
        for j in range(3):
            nv[:, j] += np.bincount(idx[:, k], nt[:, j], len(x))
    return nv / np.maximum(np.linalg.norm(nv, axis=1), 1e-12)[:, None]


# --------------------------------------------------------------------------
# Los dobleces que se guardan (prueba)
# --------------------------------------------------------------------------
class Dobleces:
    """El roce interno de una tela, en cada arista con dos caras (`vs`, sus cuatro vértices, y `K` y `coef`,
    los de la flexión isométrica).

    La medida de un doblez es c = N·Σ Kᵢxᵢ, con N la normal de la arista: su largo por 2·sen(θ/2), con θ lo que
    dobla. La flexión tira de c hacia 0; el roce, `veces` más duro, hacia su reposo r, y cuando la fuerza llega
    a su tope, r se corre: es lo que la tela recuerda. El tope es la fuerza de la flexión a la curvatura
    `guarda` (1/d): suelta y sin peso, la tela se queda con esa curvatura como mucho, en cualquier malla.

    En un subpaso N queda quieta, la del comienzo: c es lineal en las posiciones y la energía es convexa, con
    el Hessiano semidefinido positivo. r se corre al terminar (`terminar`). Lo que recuerda un subpaso que se
    deshace vuelve con `estado` y `volver`."""

    def __init__(self, plana, vs, K, coef, flexion: float, guarda: float, veces: float = ROCE_VECES):
        self.n, self.vs, self.K = len(plana), vs, K
        self.k = veces * flexion * coef                  # N/d
        self.tope = guarda * 3.0 / coef / veces          # d: lo que c se aparta de r antes de correrlo
        self.r, self.c = np.zeros(len(vs)), np.zeros(len(vs))
        self._lado = np.ones(len(vs))
        self._lado = np.where(self._normal(plana)[:, 2] < 0, -1.0, 1.0)      # todas hacia el mismo lado
        i = (3 * vs[:, :, None] + np.arange(3)).reshape(-1, 12)
        N = 3 * self.n
        unicos, donde = np.unique((i[:, :, None] * N + i[:, None, :]).ravel(), return_inverse=True)
        self._i, self._donde = i, donde.ravel()
        self._indices = (unicos % N).astype(np.int32)
        self._indptr = np.searchsorted(unicos // N, np.arange(N + 1)).astype(np.int32)
        self.empezar(plana)

    def _normal(self, X) -> np.ndarray:
        """La normal de cada arista: la de en medio de sus dos caras. Doblada más de 120°, la recta que parte su
        ángulo, del lado hacia el que ya doblaba: así sigue bien al llegar a 180°, donde las normales de las dos
        caras se anulan."""
        p, q, r, s = (X[self.vs[:, j]] for j in range(4))
        e = q - p
        a, b = np.cross(e, r - p), np.cross(s - p, e)
        a /= np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]
        b /= np.maximum(np.linalg.norm(b, axis=1), 1e-12)[:, None]
        N = (a + b) * self._lado[:, None]
        cerrado = (np.sum(a * b, axis=1) < -0.5) & (self.c != 0)
        if np.any(cerrado):
            m = np.einsum("ek,ekc->ec", self.K[cerrado], X[self.vs[cerrado]])
            N[cerrado] = np.sign(self.c[cerrado])[:, None] * m
        return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]

    def empezar(self, X) -> None:
        """El subpaso empieza con la tela en X (n, 3): fija las normales."""
        X = np.asarray(X, float).reshape(self.n, 3)
        self._G = (self.K[:, :, None] * self._normal(X)[:, None, :]).reshape(-1, 12)
        self._GG = None

    def medida(self, x) -> np.ndarray:
        """c en cada arista, con las normales de `empezar`."""
        return np.einsum("ei,ei->e", self._G, np.asarray(x, float).ravel()[self._i])

    def terminar(self, x) -> None:
        """El subpaso termina en x: el reposo de los dobleces que pasaron de su tope se corre."""
        self.c = self.medida(x)
        d = self.c - self.r
        self.r = self.r + d - np.clip(d, -self.tope, self.tope)

    def estado(self) -> tuple:
        return self.r, self.c

    def volver(self, e: tuple) -> None:
        self.r, self.c = e

    def evaluar(self, x, orden: int):
        """La energía del roce en el subpaso; según el orden, su gradiente y su Hessiano."""
        d = self.medida(x) - self.r
        a = np.abs(d)
        pega = a <= self.tope
        E = float(np.sum(self.k * np.where(pega, 0.5 * d * d, self.tope * (a - 0.5 * self.tope))))
        if orden == 0:
            return E
        f = self.k * np.clip(d, -self.tope, self.tope)
        g = np.bincount(self._i.ravel(), (f[:, None] * self._G).ravel(), 3 * self.n)
        if orden == 1:
            return E, g, None
        if self._GG is None:
            self._GG = (self.k[:, None, None] * self._G[:, :, None] * self._G[:, None, :]).reshape(-1, 144)
        datos = np.bincount(self._donde, weights=(self._GG * pega[:, None]).ravel(), minlength=len(self._indices))
        return E, g, sp.csr_matrix((datos, self._indices, self._indptr), shape=(3 * self.n, 3 * self.n))


# --------------------------------------------------------------------------
# La lona
# --------------------------------------------------------------------------
class Lona:
    """La energía de una tela con la malla `m` (ver arriba). `pliegue` es la recta por la que se va a
    doblar, como dos puntos de la malla plana. `guarda` (1/d), la curvatura que la tela puede guardar de sus
    dobleces: con 0, ninguna, como siempre (`Dobleces`; `roce_veces`, lo duro de ese roce)."""

    def __init__(self, m: Malla, gramaje: float = GRAMAJE, k_estirar: float = K_ESTIRAR, k_cortar: float = K_CORTAR,
                 flexion: float = FLEXION, blando: float = BLANDO, dobladillo: float = DOBLADILLO, pliegue=None,
                 guarda: float = 0.0, roce_veces: float = ROCE_VECES):
        self.m, self.idx, self.n, self.blando = m, m.idx, len(m.P), float(blando)
        usa = np.ones(len(m.pares), bool)
        if pliegue is not None:
            p, q = np.asarray(pliegue, float)
            e = (q - p) / np.linalg.norm(q - p)
            lado = (m.P - p) @ np.array([-e[1], e[0]])
            a, b = lado[m.pares[:, 0]], lado[m.pares[:, 1]]
            usa = (m.clase != 2) | (a * b > -1e-9)
        self.pares, self.largos = m.pares[usa], m.largos[usa]
        clase = m.clase[usa]
        # La rigidez de un resorte de estirar es E·ancho/largo: el ancho, el de la fila por la que va.
        wx, wy = self._anchos(m.x, dobladillo), self._anchos(m.y, dobladillo)
        fila, col = np.divmod(self.pares[:, 0], m.n)
        ancho = np.where(clase == 0, wy[fila], wx[col])
        self.rigidez = np.where(clase == 2, k_cortar, k_estirar * ancho / self.largos)
        plana = np.column_stack([m.P, np.zeros(self.n)])
        a, b, c = (plana[self.idx[:, k]] for k in range(3))
        tri = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
        self.area = sum(np.bincount(self.idx[:, k], tri / 3, self.n) for k in range(3))     # d² por vértice
        self.area_m2 = self.area * D_M ** 2
        self.masa = self.area_m2 * gramaje * D_M                                           # N·s²/d
        self.peso = self.area_m2 * gramaje * GRAVEDAD                                      # N
        self.Q = sp.kron(flexion * self._isometrica(plana, tri), sp.identity(3), format="csr")
        self.dobleces = Dobleces(plana, *self._aristas, flexion, guarda, roce_veces) if guarda > 0 else None
        self._patron()

    @staticmethod
    def _anchos(c, dobladillo: float) -> np.ndarray:
        """El ancho de tela que le toca a cada fila (o columna)."""
        w = np.zeros(len(c))
        w[:-1] += np.diff(c) / 2
        w[1:] += np.diff(c) / 2
        w[[0, -1]] += dobladillo
        return w

    def _isometrica(self, X, tri) -> sp.csr_matrix:
        """La matriz de la flexión isométrica, sobre la tela plana: la de cada arista con dos caras."""
        lados: dict = {}
        for t, (a, b, c) in enumerate(self.idx.tolist()):
            for p, q, o in ((a, b, c), (b, c, a), (c, a, b)):
                lados.setdefault((min(p, q), max(p, q)), []).append((o, t))
        vs, K, coef = [], [], []

        def cot(u, w):
            return float(u @ w) / float(np.linalg.norm(np.cross(u, w)))

        for (p, q), caras in lados.items():
            if len(caras) != 2:
                continue
            (r, t0), (s, t1) = caras
            e0, e1, e2 = X[q] - X[p], X[r] - X[p], X[s] - X[p]
            e3, e4 = X[r] - X[q], X[s] - X[q]
            c1, c2, c3, c4 = cot(e0, e1), cot(e0, e2), cot(-e0, e3), cot(-e0, e4)
            vs.append((p, q, r, s))
            K.append((c3 + c4, c1 + c2, -c1 - c3, -c2 - c4))
            coef.append(3.0 / (tri[t0] + tri[t1]))
        vs, K = np.array(vs, int).reshape(-1, 4), np.array(K).reshape(-1, 4)
        self._aristas = vs, K, np.asarray(coef)
        val = np.asarray(coef)[:, None, None] * K[:, :, None] * K[:, None, :]
        fil = np.broadcast_to(vs[:, :, None], val.shape)
        col = np.broadcast_to(vs[:, None, :], val.shape)
        return sp.csr_matrix((val.ravel(), (fil.ravel(), col.ravel())), shape=(self.n, self.n))

    def _patron(self) -> None:
        """La forma fija del Hessiano de los resortes: armarlo es sumar los valores en su lugar."""
        a, b = self.pares[:, 0], self.pares[:, 1]
        k = np.arange(3)
        forma = (len(a), 3, 3)
        fil = np.stack([np.broadcast_to(3 * p[:, None, None] + k[None, :, None], forma) for p in (a, b, a, b)], 1)
        col = np.stack([np.broadcast_to(3 * p[:, None, None] + k[None, None, :], forma) for p in (a, b, b, a)], 1)
        N = 3 * self.n
        unicos, self._donde = np.unique(fil.ravel().astype(np.int64) * N + col.ravel(), return_inverse=True)
        self._donde = self._donde.ravel()
        self._indices = (unicos % N).astype(np.int32)
        self._indptr = np.searchsorted(unicos // N, np.arange(N + 1)).astype(np.int32)

    def evaluar(self, x, orden: int = 2, roce: bool = True):
        """La energía de la tela en x (3n,); con orden 1, también su gradiente, y con 2, su Hessiano
        (semidefinido positivo). Una tela que guarda sus dobleces suma su roce, salvo con `roce` en falso."""
        if self.dobleces is not None and roce:
            a, b = self.evaluar(x, orden, False), self.dobleces.evaluar(x, orden)
            if orden == 0:
                return a + b
            return a[0] + b[0], a[1] + b[1], None if orden == 1 else a[2] + b[2]
        X = np.asarray(x, float).reshape(self.n, 3)
        e = X[self.pares[:, 1]] - X[self.pares[:, 0]]
        L = np.maximum(np.linalg.norm(e, axis=1), 1e-12)
        estira = L - self.largos
        k = np.where(estira > 0, self.rigidez, self.rigidez * self.blando)
        Qx = self.Q @ X.ravel()
        E = 0.5 * float(np.sum(k * estira ** 2)) + 0.5 * float(X.ravel() @ Qx) + float(self.peso @ X[:, 2])
        if orden == 0:
            return E
        u = e / L[:, None]
        f = (k * estira)[:, None] * u
        g = np.column_stack([np.bincount(self.pares[:, 1], f[:, c], self.n)
                             - np.bincount(self.pares[:, 0], f[:, c], self.n) for c in range(3)])
        g[:, 2] += self.peso
        g = g.ravel() + Qx
        if orden == 1:
            return E, g, None
        # H = k [u uᵀ + max(0, 1 − l/L) (I − u uᵀ)]
        uu = u[:, :, None] * u[:, None, :]
        transv = k * np.maximum(0.0, 1.0 - self.largos / L)
        B = (k - transv)[:, None, None] * uu + transv[:, None, None] * np.eye(3)
        S = np.stack([B, B, -B, -B], axis=1)
        datos = np.bincount(self._donde, weights=S.ravel(), minlength=len(self._indices))
        H = sp.csr_matrix((datos, self._indices, self._indptr), shape=(3 * self.n, 3 * self.n))
        return E, g, H + self.Q

    def normales(self, X) -> np.ndarray:
        """La normal de cada vértice con la tela en X (n, 3)."""
        return normales(X, self.idx)


def deformable(m: Malla, cuadros: list[np.ndarray]) -> dict:
    """La tela para T22b, en el formato acordado de `deformables`: los triángulos, la uv, las
    posiciones de cada cuadro (float32, en d) y los vértices de cada ojal."""
    return {"idx": m.idx.astype(np.int32), "uv": m.uv.astype(np.float32),
            "pos": np.asarray(cuadros, np.float32), "ojales": m.ojales()}
