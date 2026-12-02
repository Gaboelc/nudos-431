"""Un paso de la cuerda junto con otras cosas que se mueven y que ella toca (T21e).

El motor de siempre (`integrador.Sistema`) resuelve la cuerda, y los anfitriones y la mesa están
quietos: ipctk da la fuerza de la barrera y del roce sobre todos los vértices, y la de los anfitriones
se descarta. Aquí esa fuerza también cuenta: cada **bloque** (un cuerpo rígido, una tela) trae sus
propias incógnitas y dice dónde quedan sus vértices y cómo se mueven con ellas, y todo se resuelve en el
mismo Newton. La cuerda lo siente y él siente a la cuerda, con la misma barrera, el mismo roce (sobre el
movimiento relativo) y la misma CCD.

Un bloque es cualquier objeto con:

- `n`: cuántas incógnitas tiene, en diámetros;
- `solido`: su malla (`contacto.Solido`) en el lugar de partida, solo para saber sus vértices y sus caras;
- `empezar(dt)`: se llama al empezar cada paso;
- `vertices(q)` (nv, 3) y `jacobiano(q)` (3·nv × n, disperso), con q desde el comienzo del paso;
- `propia(q, orden, proyectar)`: su energía (inercia, peso, rigidez, apoyos) y, según el orden, su
  gradiente y su Hessiano (n × n, disperso);
- `terminar(q, dt)`: queda en q, con su velocidad.

El Hessiano del contacto se lleva a las incógnitas con el jacobiano, sin su segunda derivada: es
semidefinido positivo, y Newton converge igual, con un paso más de vez en cuando.

Nada de lo de siempre cambia: `Sistema`, `MallaContacto` y `seguir` quedan como están, y lo que no usa
bloques da lo mismo bit a bit. Unidades: diámetros, newtons y segundos.
"""
from __future__ import annotations

import math

import ipctk
import numpy as np
import scipy.sparse as sp

from .contacto import EPS_ROCE, MallaContacto, si_hace_falta
from .integrador import Paso, Sistema, newton

AIRE = 0.06      # d: los candidatos de contacto valen mientras ningún vértice se mueva más que esto


class MallaAcoplada(MallaContacto):
    """La cuerda, los anfitriones quietos, la mesa y las mallas de los bloques. Los bloques no chocan
    entre sí ni con los anfitriones ni con la mesa: cada uso se arma para que no haga falta, o el bloque
    trae su propio apoyo."""

    def __init__(self, X0, bloques, solidos=(), altura_mesa=None, **kw):
        self.bloques = list(bloques)
        super().__init__(X0, [b.solido for b in self.bloques] + list(solidos), altura_mesa=altura_mesa, **kw)
        k, self.rangos = 0, []
        for b in self.bloques:
            self.rangos.append((k, k + len(b.solido.V)))
            k += len(b.solido.V)
        self._cand = ipctk.Candidates()
        self._desde = None

    def todos(self, x, mallas) -> np.ndarray:
        """Los vértices de todo: la cuerda en x y cada bloque con su malla donde está."""
        F = self.V_fijos.copy()
        for (a, b), V in zip(self.rangos, mallas):
            F[a:b] = V
        return np.asfortranarray(np.vstack([np.asarray(x, float).reshape(self.N, 3), F]))

    def _candidatos(self, V) -> ipctk.Candidates:
        """Los pares que se pueden tocar con los vértices en V: los de la última búsqueda, si desde ella
        ninguno se movió más que AIRE. Dan los mismos contactos y el mismo paso libre que buscarlos cada
        vez, que es lo que más tarda."""
        if self._desde is None or float(np.abs(V - self._desde).max()) > AIRE / math.sqrt(3):
            self._cand.build(self.malla, V, (self.dmin + self.dhat) / 2 + AIRE, self._bp)
            self._desde = V.copy()
        return self._cand

    def pares(self, V) -> ipctk.NormalCollisions:
        col = ipctk.NormalCollisions()
        col.build(self._candidatos(V), self.malla, V, self.dhat, self.dmin)
        return col

    def margen_de(self, V) -> float:
        col = self.pares(V)
        if len(col) == 0:
            return math.inf
        return math.sqrt(col.compute_minimum_distance(self.malla, V)) - self.dmin

    def libre(self, V0, V1, dmin=None) -> float:
        dmin = self.dmin if dmin is None else dmin
        if float(np.abs(V1 - V0).max()) <= AIRE / math.sqrt(3):
            c = self._candidatos(V0)
            if float(np.abs(V1 - self._desde).max()) <= AIRE / math.sqrt(3):
                return min(1.0, c.compute_collision_free_stepsize(self.malla, V0, V1, dmin, self._ccd))
        return min(1.0, ipctk.compute_collision_free_stepsize(
            self.malla, V0, V1, min_distance=dmin, broad_phase=self._bp, narrow_phase_ccd=self._ccd))

    def barrera_en(self, V, kappa: float, orden: int = 2):
        """La barrera sobre todos los vértices: energía, gradiente y Hessiano proyectado (con `orden=1`,
        la función que lo da)."""
        col = self.pares(V)
        B = ipctk.BarrierPotential(self.dhat, kappa)
        E = float(B(col, self.malla, V))
        if orden == 0:
            return E
        g = np.asarray(B.gradient(col, self.malla, V))
        return E, g, si_hace_falta(orden, lambda: sp.csr_matrix(B.hessian(
            col, self.malla, V, project_hessian_to_psd=ipctk.PSDProjectionMethod.CLAMP)))

    def roce_desde(self, V0, kappa: float, eps: float):
        """El roce «retrasado» de un paso que sale de V0 (como MallaContacto.roce_retrasado): una función
        de los vértices, o None si nada se toca."""
        col = self.pares(V0)
        tc = ipctk.TangentialCollisions()
        tc.build(self.malla, V0, col, ipctk.BarrierPotential(self.dhat, kappa), self.mu, self.mu)
        if len(tc) == 0:
            return None
        P = ipctk.FrictionPotential(eps)

        def evaluar(V, orden: int = 2):
            U = np.asfortranarray(V - V0)
            E = float(P(tc, self.malla, U))
            if orden == 0:
                return E
            g = np.asarray(P.gradient(tc, self.malla, U))
            return E, g, si_hace_falta(orden, lambda: sp.csr_matrix(P.hessian(
                tc, self.malla, U, project_hessian_to_psd=ipctk.PSDProjectionMethod.CLAMP)))
        return evaluar


class SistemaAcoplado:
    """La cuerda (`cuerda`, un `Sistema` sin malla, con sus varillas, sus manos y sus resortes) y los
    bloques de `malla` (una `MallaAcoplada`), en un solo Newton."""

    def __init__(self, cuerda: Sistema, malla: MallaAcoplada, kappa: float = 1.0, roce: bool = True,
                 eps_roce: float = EPS_ROCE, tol_fuerza: float = 1e-5, max_newton: int = 300):
        self.cuerda, self.malla = cuerda, malla
        self.kappa, self.roce, self.eps = kappa, roce, eps_roce
        self.tol_fuerza, self.max_newton = tol_fuerza, max_newton
        self.bloques = malla.bloques
        self.nx = 3 * cuerda.N
        self.cortes = np.cumsum([self.nx, *(b.n for b in self.bloques)])

    def _partes(self, y):
        return y[:self.nx], [y[a:b] for a, b in zip(self.cortes[:-1], self.cortes[1:])]

    def vertices(self, y) -> np.ndarray:
        x, qs = self._partes(y)
        return self.malla.todos(x, [b.vertices(q) for b, q in zip(self.bloques, qs)])

    def _lleva(self, qs) -> sp.csr_matrix:
        """La matriz que lleva las incógnitas a todos los vértices: la cuerda, tal cual; los bloques, con
        su jacobiano; y lo quieto, nada."""
        filas = [sp.hstack([sp.identity(self.nx, format="csr"),
                            sp.csr_matrix((self.nx, self.cortes[-1] - self.nx))], format="csr")]
        nq = self.cortes[-1]
        for b, q, (c0, c1) in zip(self.bloques, qs, zip(self.cortes[:-1], self.cortes[1:])):
            J = sp.csr_matrix(b.jacobiano(q))
            filas.append(sp.hstack([sp.csr_matrix((J.shape[0], c0)), J, sp.csr_matrix((J.shape[0], nq - c1))],
                                   format="csr"))
        faltan = 3 * (self.malla.N + len(self.malla.V_fijos)) - sum(f.shape[0] for f in filas)
        if faltan:
            filas.append(sp.csr_matrix((faltan, nq)))
        return sp.vstack(filas, format="csr")

    def paso(self, x, v, dt: float, viscosidad=0.0, rayleigh: float = 0.0) -> Paso:
        """Un paso de Euler implícito de la cuerda en x con velocidad v, y de los bloques desde donde
        están. Como `Sistema.paso`, y al terminar los bloques quedan movidos (`terminar`)."""
        c, m = self.cuerda, self.malla
        x0 = np.asarray(x, float).reshape(c.N, 3)
        v0 = np.asarray(v, float).reshape(c.N, 3)
        visc = np.broadcast_to(np.asarray(viscosidad, float), (c.N,))
        A = np.repeat(c.masa, 3) / dt ** 2 + np.repeat(visc, 3) / dt
        meta = (x0 + dt * v0 * (c.masa / (c.masa + visc * dt))[:, None]).ravel()
        D = None
        if rayleigh > 0:
            D = (rayleigh / dt) * sp.block_diag(
                [var.evaluar(x0.ravel()[3 * a:3 * b], 2, True)[2]
                 for var, a, b in zip(c.varillas, c.cortes[:-1], c.cortes[1:])], format="csr")
        for b in self.bloques:
            b.empezar(dt)
        y0 = np.concatenate([x0.ravel(), np.zeros(self.cortes[-1] - self.nx)])
        V0 = self.vertices(y0)
        roce = m.roce_desde(V0, self.kappa, self.eps) if self.roce else None
        nq = self.cortes[-1]

        def evaluar(y, orden):
            xq, qs = self._partes(y)
            d = xq - meta
            E = 0.5 * float(np.sum(A * d * d))
            if D is not None:
                e = xq - x0.ravel()
                De = D @ e
                E += 0.5 * float(e @ De)
            V = self.vertices(y)
            if orden == 0:
                E += c.elastica(xq, 0)
                E += sum(b.propia(q, 0) for b, q in zip(self.bloques, qs))
                E += m.barrera_en(V, self.kappa, 0)
                return E + (roce(V, 0) if roce is not None else 0.0)
            Ee, ge, _ = c.elastica(xq, 1)
            gx = ge + A * d
            if D is not None:
                gx = gx + De
            E += Ee
            gs = [gx]
            for b, q in zip(self.bloques, qs):
                Eb, gb, _ = b.propia(q, 1)
                E += Eb
                gs.append(gb)
            g = np.concatenate(gs)
            P = self._lleva(qs)
            partes = [m.barrera_en(V, self.kappa, 1), *((roce(V, 1),) if roce is not None else ())]
            for parte in partes:
                E += parte[0]
                g = g + P.T @ parte[1]

            def hessiano(proyectar):
                Hx = c.elastica(xq, 2, proyectar)[2] + sp.diags(A, format="csr")
                if D is not None:
                    Hx = Hx + D
                Hs = [sp.csr_matrix(b.propia(q, 2, proyectar)[2]) for b, q in zip(self.bloques, qs)]
                H = sp.block_diag([Hx, *Hs], format="csr")
                for parte in partes:
                    H = H + P.T @ parte[2]() @ P
                return sp.csr_matrix(H)
            return E, g, hessiano

        def paso_maximo(y, p):
            # Entre dos iteraciones cada vértice va en línea recta: el bloque que gira se limita él mismo.
            a = min([1.0] + [b.tope(p[c0:c1]) for b, c0, c1 in zip(self.bloques, self.cortes[:-1], self.cortes[1:])
                             if hasattr(b, "tope")])
            return a * m.libre(self.vertices(y), self.vertices(y + a * p))

        r = newton(evaluar, y0, fijos=c.fijos, tol_fuerza=self.tol_fuerza, max_iter=self.max_newton,
                   paso_maximo=paso_maximo)
        x1, qs = self._partes(r.x)
        x1 = x1.reshape(c.N, 3)
        for b, q in zip(self.bloques, qs):
            b.terminar(q, dt)
        self.V0, self.V1 = V0, self.vertices_ahora(x1)
        return Paso(x1, (x1 - x0) / dt, r.iteraciones, r.fuerza, r.convergio)

    def vertices_ahora(self, x) -> np.ndarray:
        """Los vértices con los bloques donde están."""
        return self.malla.todos(x, [b.vertices(np.zeros(b.n)) for b in self.bloques])
