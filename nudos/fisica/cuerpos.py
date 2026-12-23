"""Cuerpos rígidos que la cuerda mueve y que la mueven a ella (T21e): la tabla de la eslinga y el palo
de arriba del amarre.

Un `Cuerpo` es un bloque de `acoplado.SistemaAcoplado`: una malla rígida con su peso, su inercia y los
grados de libertad que pide su uso. Sus incógnitas en cada paso son lo que se corre y lo que gira desde
donde está; el giro va por RADIO, para que todas se midan en diámetros. Puede llevar apoyos: puntos
suyos que no bajan de una altura (las esquinas de la tabla sobre la mesa), con un resorte y un freno de
costado; topes de sus grados de libertad; y una mano que lo empuja con una fuerza máxima.

`Escena` da los cuadros de la cuerda y de sus cuerpos a 60 por segundo, con las manos que tiran de la
cuerda (`usar.Mano`), y `comprobar` los revisa: en cada cuadro, nada a menos de dmin, y de un estado al
siguiente, la cuerda y los cuerpos en línea recta, libres según la CCD.

Unidades: diámetros, newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .acoplado import MallaAcoplada, SistemaAcoplado
from .atar import DMIN_MOVIMIENTO, ENDEREZAR, FPS, RAYLEIGH, SUBDIVIDIR, SUBPASOS
from .contacto import DHAT, DMIN, VECINOS, Solido, rigidez_barrera
from .integrador import GRAVEDAD
from .varilla import Varilla

RADIO = 10.0              # d: los giros van por esto: una incógnita de giro es un arco de este radio
GIRO_MAX = math.radians(0.5)   # lo que un cuerpo gira, como mucho, en una iteración de Newton: entre la
                               # recta y el arco de un vértice quedan menos de 0,001 d, que la CCD no ve
K_APOYO = 400.0           # N/d: la rigidez de cada apoyo
FRENO_APOYO = 0.02        # N·s/d: lo que frena de costado cada apoyo que toca
FRENO = 0.02              # N·s/d: el aire, para que un cuerpo suelto no se quede meciendo
ARRANCA = 0.3             # s: con `arranca`, al empezar todo va frenado y se suelta de a poco: la pose de la
VISC_ARRANCA = 0.1        # que se parte no trae la tensión del atado, y sin esto se acomoda de golpe en un
FRENO_ARRANCA = 5.0       # cuadro (N·s/d por nodo de la cuerda, y por incógnita de cada cuerpo)


def soltado(t: float, arranca: float) -> float:
    """Cuánto del freno del comienzo queda en el tiempo t: de 1 a 0 en `arranca` s (0, sin freno)."""
    u = min(max(t / arranca, 0.0), 1.0) if arranca > 0 else 1.0
    return 1.0 - u * u * (3.0 - 2.0 * u)


def _cruz(w) -> np.ndarray:
    return np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])


def giro(w) -> np.ndarray:
    """La matriz del giro de vector w."""
    a = float(np.linalg.norm(w))
    K = _cruz(w)
    if a < 1e-9:
        return np.eye(3) + K + 0.5 * K @ K
    return np.eye(3) + math.sin(a) / a * K + (1.0 - math.cos(a)) / a ** 2 * K @ K


def _izquierda(w) -> np.ndarray:
    """El jacobiano por la izquierda del giro: cómo gira el cuerpo cuando cambia w."""
    a = float(np.linalg.norm(w))
    K = _cruz(w)
    if a < 1e-6:
        return np.eye(3) + 0.5 * K + K @ K / 6.0
    return np.eye(3) + (1.0 - math.cos(a)) / a ** 2 * K + (a - math.sin(a)) / a ** 3 * K @ K


def inercia_caja(masa: float, lados) -> np.ndarray:
    """La inercia (3, 3) de una caja de esos lados, en su centro."""
    a, b, c = (float(v) for v in lados)
    return masa / 12.0 * np.diag([b * b + c * c, a * a + c * c, a * a + b * b])


def inercia_cilindro(masa: float, radio: float, largo: float, eje: int) -> np.ndarray:
    """La inercia de un cilindro macizo a lo largo del eje `eje`, en su centro."""
    d = np.full(3, masa * (3 * radio ** 2 + largo ** 2) / 12.0)
    d[eje] = masa * radio ** 2 / 2.0
    return np.diag(d)


@dataclass
class Empuje:
    """Una mano que empuja un punto del cuerpo: hacia `direccion`, a `velocidad` y con `fuerza` como
    mucho, hasta `recorrido` y desde el tiempo `desde`; si el cuerpo no la sigue, se detiene. Con `hasta`,
    ahí lo suelta."""
    punto: np.ndarray           # en el cuerpo, en su lugar de partida
    direccion: np.ndarray
    velocidad: float
    fuerza: float
    recorrido: float = math.inf
    desde: float = 0.0
    hasta: float = math.inf
    rigidez: float = 50.0
    arranque: float = 0.5

    def __post_init__(self):
        self.punto = np.asarray(self.punto, float)
        d = np.asarray(self.direccion, float)
        self.direccion = d / np.linalg.norm(d)
        self.avance = 0.0


class Cuerpo:
    """Un cuerpo rígido con la malla `solido`, su peso (N) en `centro`, su inercia (3, 3, en N·s²·d) y
    sus grados de libertad: `corre`, los ejes a lo largo de los que se puede correr, y `gira`, los ejes
    alrededor de los que puede girar, por `pivote` (por omisión, su centro)."""

    def __init__(self, solido: Solido, peso: float, inercia, centro, corre=np.eye(3), gira=np.eye(3), pivote=None,
                 diametro_m: float = 0.008, apoyos=(), suelo: float = 0.0, empujes=(), freno: float = FRENO,
                 topes=None):
        self.solido = solido
        self.g = GRAVEDAD / diametro_m
        self.peso, self.masa = float(peso), float(peso) / self.g
        self.centro0 = np.asarray(centro, float)
        self.pivote0 = self.centro0 if pivote is None else np.asarray(pivote, float)
        self.inercia0 = np.asarray(inercia, float)
        self.corre = np.atleast_2d(np.asarray(corre, float)) if len(corre) else np.zeros((0, 3))
        self.gira = np.atleast_2d(np.asarray(gira, float)) if len(gira) else np.zeros((0, 3))
        self.nt, self.n = len(self.corre), len(self.corre) + len(self.gira)
        self.apoyos = np.atleast_2d(np.asarray(apoyos, float)) if len(apoyos) else np.zeros((0, 3))
        self.suelo = float(suelo)
        self.empujes = list(empujes)
        self.freno = float(freno)
        self.arranca = 0.0                  # s: el freno del comienzo, que pone `mover`
        self.topes = topes or {}            # incógnita → (desde, hasta) del total, en d o radianes
        self.R, self.p = np.eye(3), np.zeros(3)       # del cuerpo: X = pivote0 + p + R (X0 − pivote0)
        self.v = np.zeros(self.n)
        self.total = np.zeros(self.n)
        self.t = 0.0

    # --- Dónde está ---
    def _mover(self, q):
        w = (q[self.nt:] / RADIO) @ self.gira if self.n > self.nt else np.zeros(3)
        t = q[:self.nt] @ self.corre if self.nt else np.zeros(3)
        return t, w

    def de(self, P0, q=None) -> np.ndarray:
        """Dónde quedan unos puntos del cuerpo, de su lugar de partida, con las incógnitas q."""
        r = (np.atleast_2d(np.asarray(P0, float)) - self.pivote0) @ self.R.T
        t, w = self._mover(np.zeros(self.n) if q is None else np.asarray(q, float))
        return self.pivote0 + self.p + t + r @ giro(w).T

    def _J(self, P0, q) -> np.ndarray:
        """La derivada de `de` (m, 3, n)."""
        r = (np.atleast_2d(np.asarray(P0, float)) - self.pivote0) @ self.R.T
        t, w = self._mover(q)
        r = r @ giro(w).T
        J = np.zeros((len(r), 3, self.n))
        for k in range(self.nt):
            J[:, :, k] = self.corre[k]
        if self.n > self.nt:
            L = _izquierda(w)
            for k, e in enumerate(self.gira):
                J[:, :, self.nt + k] = np.cross(L @ e, r) / RADIO
        return J

    @property
    def matriz(self) -> np.ndarray:
        """Su matriz 4×4: del lugar de partida a donde está."""
        M = np.eye(4)
        M[:3, :3] = self.R
        M[:3, 3] = self.pivote0 + self.p - self.R @ self.pivote0
        return M

    # --- Lo que pide el bloque ---
    def vertices(self, q) -> np.ndarray:
        return self.de(self.solido.V, q)

    def jacobiano(self, q):
        J = self._J(self.solido.V, q)
        return J.reshape(3 * len(self.solido.V), self.n)

    def empezar(self, dt: float) -> None:
        self.dt = float(dt)
        c = (self.centro0 - self.pivote0) @ self.R.T
        I = self.R @ self.inercia0 @ self.R.T + self.masa * (float(c @ c) * np.eye(3) - np.outer(c, c))
        M = np.zeros((self.n, self.n))
        J = self._J(self.centro0, np.zeros(self.n))[0]
        M[:self.nt, :self.nt] = self.masa * self.corre @ self.corre.T
        if self.n > self.nt:
            M[self.nt:, self.nt:] = self.gira @ I @ self.gira.T / RADIO ** 2
            M[:self.nt, self.nt:] = self.masa * self.corre @ J[:, self.nt:]
            M[self.nt:, :self.nt] = M[:self.nt, self.nt:].T
        self.M = M / dt ** 2
        self.C = (self.freno + FRENO_ARRANCA * soltado(self.t, self.arranca)) / dt * np.eye(self.n)
        self.q_libre = dt * self.v
        # Los apoyos que tocan al empezar el paso frenan de costado.
        if len(self.apoyos):
            z = self.de(self.apoyos)
            self._ap0 = z
            self._toca = z[:, 2] < self.suelo + 0.02
        t1 = self.t + dt
        self._emp = []
        for e in self.empujes:
            if not e.desde <= self.t < e.hasta:
                continue
            x = self.de(e.punto)[0]
            if not hasattr(e, "meta"):
                e.meta, e.inicio = x.copy(), x.copy()
            u = min(1.0, (t1 - e.desde) / e.arranque)
            falta = max(0.0, e.recorrido - e.avance)
            vel = e.velocidad * u * u * (3 - 2 * u) * min(1.0, math.sqrt(falta / 3.0))
            e0 = e.fuerza / e.rigidez
            nueva = float((e.meta - e.inicio) @ e.direccion) + vel * dt
            # La mano no se adelanta al cuerpo más de lo que da su fuerza.
            nueva = min(nueva, float((x - e.inicio) @ e.direccion) + e0 + 1.0)
            e.avance = max(e.avance, nueva)
            e.meta = e.inicio + nueva * e.direccion
            self._emp.append((e, e0))

    def propia(self, q, orden: int = 2, proyectar: bool = False):
        q = np.asarray(q, float)
        d = q - self.q_libre
        Md, Cq = self.M @ d, self.C @ q
        E = 0.5 * float(d @ Md) + 0.5 * float(q @ Cq)
        E += self.peso * float(self.de(self.centro0, q)[0, 2])
        g = Md + Cq
        H = self.M + self.C
        if orden:
            g = g + self.peso * self._J(self.centro0, q)[0, 2]
        if len(self.apoyos):
            P = self.de(self.apoyos, q)
            entra = np.minimum(0.0, P[:, 2] - self.suelo)
            corre = (P - self._ap0)[:, :2] * self._toca[:, None]
            f = FRENO_APOYO / self.dt
            E += 0.5 * K_APOYO * float(np.sum(entra ** 2)) + 0.5 * f * float(np.sum(corre ** 2))
            if orden:
                J = self._J(self.apoyos, q)
                g = g + K_APOYO * np.einsum("a,ak->k", entra, J[:, 2]) + f * np.einsum("ai,aik->k", corre, J[:, :2])
                m = (entra < 0)[:, None]
                H = H + K_APOYO * (J[:, 2] * m).T @ (J[:, 2] * m)
                Jc = J[:, :2] * self._toca[:, None, None]
                H = H + f * np.einsum("aik,ail->kl", Jc, Jc)
        for k, (a, b) in self.topes.items():
            escala = 1.0 if k < self.nt else RADIO
            lo, hi = a * escala - self.total[k], b * escala - self.total[k]
            e = min(0.0, q[k] - lo) + max(0.0, q[k] - hi)
            E += 0.5 * K_APOYO * e * e
            if orden:
                g = g.copy()
                g[k] += K_APOYO * e
                if e != 0.0:
                    H = H.copy()
                    H[k, k] += K_APOYO
        for e, e0 in self._emp:
            x = self.de(e.punto, q)[0]
            s = float((e.meta - x) @ e.direccion)
            # Solo empuja (no tira), y no más que su fuerza: la energía de Huber por un lado.
            if s <= 0:
                continue
            sat = s > e0
            E += e.rigidez * (e0 * s - 0.5 * e0 * e0 if sat else 0.5 * s * s)
            if orden:
                Jd = e.direccion @ self._J(e.punto, q)[0]
                g = g - e.rigidez * (e0 if sat else s) * Jd
                if not sat:
                    H = H + e.rigidez * np.outer(Jd, Jd)
        if orden == 0:
            return E
        return E, g, (H if orden == 2 else None)

    def tope(self, p) -> float:
        """Qué parte del paso p se puede dar sin girar más que GIRO_MAX."""
        w = float(np.linalg.norm(p[self.nt:])) / RADIO
        return 1.0 if w <= GIRO_MAX else GIRO_MAX / w

    def terminar(self, q, dt: float) -> None:
        t, w = self._mover(q)
        self.p = self.p + t
        self.R = giro(w) @ self.R
        # Que no se deforme por el redondeo.
        U, _, Vt = np.linalg.svd(self.R)
        self.R = U @ Vt
        self.v = np.asarray(q, float) / dt
        self.total = self.total + q
        self.t += dt

    def fuerza_de(self, e: Empuje) -> float:
        """Con cuánto empuja la mano ahora."""
        if not hasattr(e, "meta") or not e.desde <= self.t < e.hasta:
            return 0.0
        s = float((e.meta - self.de(e.punto)[0]) @ e.direccion)
        return e.rigidez * min(max(s, 0.0), e.fuerza / e.rigidez)

    def estado(self):
        return (self.R.copy(), self.p.copy(), self.v.copy(), self.total.copy(), self.t,
                [(e.avance, getattr(e, "meta", None), getattr(e, "inicio", None)) for e in self.empujes])

    def volver(self, s) -> None:
        self.R, self.p, self.v, self.total, self.t = s[0].copy(), s[1].copy(), s[2].copy(), s[3].copy(), s[4]
        for e, (a, m, i) in zip(self.empujes, s[5]):
            e.avance = a
            if m is None:
                for k in ("meta", "inicio"):
                    if hasattr(e, k):
                        delattr(e, k)
            else:
                e.meta, e.inicio = m.copy(), i.copy()


# --------------------------------------------------------------------------
# Los cuadros
# --------------------------------------------------------------------------
@dataclass
class Movido:
    """Los cuadros de una escena con cuerpos: la cuerda y la matriz de cada cuerpo en cada cuadro, dónde
    está cada mano, los estados de en medio y los pasos de Newton."""
    X: list
    matrices: list                                   # por cuerpo, sus matrices en cada cuadro
    manos: list = field(default_factory=list)
    medio: dict = field(default_factory=dict)        # cuadro → [(x, [matriz de cada cuerpo])]
    newton: int = 0
    sin_converger: int = 0


def malla_acoplada(x, cuerpos, quietos=(), mesa=None) -> MallaAcoplada:
    return MallaAcoplada(x, cuerpos, quietos, altura_mesa=mesa, dmin=DMIN, dhat=DHAT, vecinos=VECINOS)


def mover(x0, cuerpos, cuadros: int, manos=(), quietos=(), mesa=None, fuerza: float = 20.0, antes: float = 0.3,
          material=None, largos=None, memoria=True, eps_roce: float = 1e-4, registro=None, v0=None,
          parar=None, frenar=None, arranca: float = 0.0, viscosidad: float | None = None) -> Movido:
    """Los cuadros de la cuerda x0 y de los `cuerpos`, a 60 por segundo, con las manos que tiran de la
    cuerda (`usar.Mano`), lo quieto (`quietos`, unos `Solido`) y la mesa a la altura `mesa`. `fuerza` es
    lo más que se espera en un contacto, para la barrera. `registro(i, x, cuerpos)` se llama en cada
    cuadro; cuando `frenar(i, x, cuerpos)` da True, las manos se detienen poco a poco donde están; y si
    `parar(i, x, cuerpos)` da True, termina ahí. Con `arranca`, los primeros segundos van frenados.
    `viscosidad`: el aire en cada nodo de la cuerda (N·s/d); por omisión, el de `usar`."""
    from .asentar import material_de
    from .usar import ADELANTE, FRENAR, TOL_USO, VISC_USO, _ConManos
    material = material or material_de(1.0)
    aire = VISC_USO if viscosidad is None else float(viscosidad)
    x = np.array(x0, float)
    v = np.zeros_like(x) if v0 is None else np.array(v0, float)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1) if largos is None else np.asarray(largos, float)
    malla = malla_acoplada(x, cuerpos, quietos, mesa)
    kappa = rigidez_barrera(max(1.0, fuerza * float(largos.mean())))
    mem = Varilla.curvatura_de(x) if memoria else np.zeros((len(x) - 2, 3))
    decae = math.exp(-1.0 / (FPS * ENDEREZAR))
    dt = 1.0 / (FPS * SUBPASOS)
    H = [x[m.nodos].mean(axis=0) for m in manos]
    off = [x[m.nodos] - H[a] for a, m in enumerate(manos)]
    avance = [0.0] * len(manos)
    recorre = [m.recorrido for m in manos]
    frenadas = False
    reloj = [0.0]
    for c in cuerpos:
        c.arranca = arranca

    def donde(y):
        return [(y[m.nodos] - off[a]).mean(axis=0) for a, m in enumerate(manos)]

    out = Movido([x.copy()], [[c.matriz] for c in cuerpos], [donde(x)])

    def avanzar(x, v, metas0, metas1, dt, var, i, ultimo, nivel=0):
        def sistema(metas):
            hs = [(m.nodos, metas[a] + off[a], m.direccion, m.rigidez, m.fuerza / (m.rigidez * len(m.nodos)))
                  for a, m in enumerate(manos)]
            cuerda = _ConManos([var], None, hs, fijos=(), kappa=kappa, roce=False, tol_fuerza=TOL_USO)
            return SistemaAcoplado(cuerda, malla, kappa=kappa, eps_roce=eps_roce, tol_fuerza=TOL_USO)

        estados = [c.estado() for c in cuerpos]
        s = sistema(metas1)
        V0 = s.vertices_ahora(x)
        p = s.paso(x, v, dt, viscosidad=aire + VISC_ARRANCA * soltado(reloj[0], arranca), rayleigh=RAYLEIGH)
        out.newton += p.iteraciones
        if nivel < SUBDIVIDIR and malla.libre(V0, s.vertices_ahora(p.x), malla.dmin * DMIN_MOVIMIENTO) < 1.0:
            for c, e in zip(cuerpos, estados):
                c.volver(e)
            medias = [(a + b) / 2 for a, b in zip(metas0, metas1)]
            x, v = avanzar(x, v, metas0, medias, dt / 2, var, i, False, nivel + 1)
            return avanzar(x, v, medias, metas1, dt / 2, var, i, ultimo, nivel + 1)
        out.sin_converger += 0 if p.convergio else 1
        if not ultimo:
            out.medio.setdefault(i, []).append((p.x.copy(), [c.matriz for c in cuerpos]))
        return p.x, p.v

    for i in range(1, cuadros + 1):
        mem = mem * decae
        var = Varilla(largos, material, curvatura=mem)
        for j in range(1, SUBPASOS + 1):
            t = reloj[0] = (i - 1 + j / SUBPASOS) / FPS
            C = donde(x)
            metas0 = [h.copy() for h in H]
            for a, m in enumerate(manos):
                # Lo que falta de su recorrido, o del que le quedó al frenarlas.
                falta = recorre[a] - avance[a]
                vel = 0.0 if falta <= 0 else min(m.rapidez(t, -1e9, antes), m.velocidad * math.sqrt(falta / FRENAR))
                Hn = H[a] + vel * dt * m.direccion
                adelante = float((Hn - C[a]) @ m.direccion)
                if adelante > ADELANTE:
                    Hn = Hn - (adelante - ADELANTE) * m.direccion
                avance[a] += float((Hn - H[a]) @ m.direccion)
                H[a] = Hn
            x, v = avanzar(x, v, metas0, [h.copy() for h in H], dt, var, i, j == SUBPASOS)
        out.X.append(x.copy())
        for ms, c in zip(out.matrices, cuerpos):
            ms.append(c.matriz)
        out.manos.append(donde(x))
        if registro is not None:
            registro(i, x, cuerpos)
        if frenar is not None and not frenadas and frenar(i, x, cuerpos):
            frenadas = True
            recorre = [a + FRENAR for a in avance]
        if parar is not None and parar(i, x, cuerpos):
            break
    return out


def _puestos(M, V0):
    return V0 @ M[:3, :3].T + M[:3, 3]


def comprobar(m: Movido, cuerpos, quietos=(), mesa=None) -> list[str]:
    """Las fallas de los cuadros, como `atar.comprobar`, con los cuerpos en cada cuadro: un par a menos
    de dmin, o un estado al siguiente en que el movimiento en línea recta acerca dos tramos a menos de
    DMIN_MOVIMIENTO·dmin."""
    malla = malla_acoplada(m.X[0], cuerpos, quietos, mesa)
    todos = lambda x, Ms: malla.todos(x, [_puestos(M, c.solido.V) for c, M in zip(cuerpos, Ms)])   # noqa: E731
    fallas = []
    antes = None
    for i, x in enumerate(m.X):
        V = todos(x, [ms[i] for ms in m.matrices])
        g = malla.margen_de(V)
        if g < -1e-9:
            fallas.append(f"cuadro {i}: un par queda a {g + malla.dmin:.3f}, menos de dmin")
        if antes is not None:
            cadena = [antes, *(todos(y, Ms) for y, Ms in m.medio.get(i, ())), V]
            dm = malla.dmin * DMIN_MOVIMIENTO
            if min(malla.libre(p, q, dm) for p, q in zip(cadena[:-1], cadena[1:])) < 1.0:
                fallas.append(f"cuadro {i}: entre el cuadro {i - 1} y este, algo pasa a menos de {dm:.2f} d")
        antes = V
    return fallas
