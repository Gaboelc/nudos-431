"""La malla de contacto del motor, sobre `ipctk` 1.6.1 (D11).

Lo que T14a aprendió de la biblioteca (rama `poc/motor`, `poc/motor/LEEME.md`) queda aquí, y
`tests/test_fisica_contacto.py` lo comprueba:

- La mesa es una malla de dos triángulos grandes, no un `ipctk.Hyperplane`. Un plano de ipctk
  solo ve los nodos a menos de (dmin + dhat)/2, no a menos de dmin + dhat (medido en T15a):
  con dmin 0,95, una cuerda apoyada a 1 diámetro del plano no tenía contacto, y en T14a la
  mesa la sostenía solo la CCD, que recorta el paso sin hacer fuerza. (Y `Hyperplane` recibe
  primero la normal y después el origen.)
- Las distancias de `ipctk` vienen al cuadrado. `distancia_minima` devuelve la distancia.
- Dos nodos cercanos a lo largo de la cuerda no chocan entre sí (sus tramos se tocan siempre).
  Ese filtro tiene que ser nativo (`make_static_obstacle_filter & make_sparse_filter`): una
  función de Python en `can_collide` traba la fase gruesa, que corre en hilos de C++.
- La CCD es la aditiva (`AdditiveCCD`) con `LBVH`: de 0,005 a 0,08 s por llamada, contra los
  7 a 11 s de la que viene por omisión (Tight Inclusion), y deja pasos 15 veces más largos.
- Un palo es una malla de 64 lados: la cara plana queda a menos de 0,003 diámetros de la
  superficie redonda, para radios de hasta 2,5. A lo largo, un prisma es exacto, así que basta
  con un anillo en cada punta: con 24, como en T14a, armar los contactos tardaba 25 veces más.
- Los contactos son los de IPC, los que vienen por omisión. Un nodo sobre una arista de la
  malla suma los contactos con las dos caras, con la arista y con sus vértices, y sobre la
  diagonal de la mesa empuja 4 veces más que sobre una cara (T15c). Eso solo reparte el apoyo:
  ese nodo queda unos 0,03 diámetros más alto y sostiene más, pero la fuerza total y el roce
  total son los de la física (el cabrestante y la tabla inclinada lo comprueban). Los de OGC
  (*Offset Geometric Contact*) empujan parejo, pero su energía salta cuando dos cuerdas se
  cruzan justo en un nodo de cada una (cuenta uno de los cuatro pares de tramos: un paso de
  10⁻⁶ la multiplica por 4), y Newton se traba en el salto.
- Calcular dos veces da lo mismo bit a bit solo con `ipctk` en un hilo (ver abajo): las
  distancias salían iguales en paralelo (T15a), pero las fuerzas de la barrera no (T15c).

Las longitudes van en diámetros de cuerda: el eje de una cuerda apoyada en la mesa queda a 0,5.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import ipctk
import numpy as np
import scipy.sparse as sp

from nudos.fisica.materiales import CUERDA_8MM

# ipctk arma los contactos y suma sus fuerzas en varios hilos, y con más de uno el orden de la
# suma cambia de una corrida a otra (medido en T15c: el choque de dos cuerdas daba otro
# resultado cada vez). Con un hilo da lo mismo bit a bit. `construir` ya reparte los pasos de un
# nudo en procesos (nudos/procesos.py), así que no se pierde velocidad.
ipctk.set_num_threads(1)

DMIN = 0.95    # la distancia mínima entre ejes: la cuerda se comprime hasta un 5 %
DHAT = 0.1     # la barrera actúa entre DMIN y DMIN + DHAT
VECINOS = 1.5  # dos nodos a menos de esto a lo largo de la cuerda no chocan
LADOS = 64     # los lados de la malla de un palo
AIRE = 0.06    # d: los candidatos de contacto valen mientras ningún vértice se mueva más que esto
EPS_ROCE = 1e-3  # diámetros por paso: debajo de esto, el roce es estático (suavizado)


# La cuerda que se aplasta (`Franja.blanda`): cuánto más puede hundirse que lo más apretado, y qué parte
# de la fuerza con que se calibra la barrera (T·h) lleva el nodo que más aprieta. Medida en el as de guía
# terminado: con la barrera de siempre lleva entre el 30 y el 42 %, y con una blanda, entre el 15 y el
# 26 %, porque la cuerda aplastada toca en más nodos y se reparten la fuerza.
FONDO = 0.25
CARGA_NUDO = 0.22


@dataclass(frozen=True)
class Franja:
    """Entre qué distancias de los ejes empuja la barrera, en diámetros: desde dmin + dhat, donde la
    cuerda se toca, hasta dmin, que no se pasa; y dónde queda (`apretada`) el nodo que lleva la parte
    `carga` de la fuerza con que se calibra (`rigidez_barrera`). La de siempre es (DMIN, DHAT), con toda
    la fuerza a media franja."""
    dmin: float = DMIN
    dhat: float = DHAT
    apretada: float = DMIN + DHAT / 2
    carga: float = 1.0

    @classmethod
    def blanda(cls, apretada: float) -> "Franja":
        """La de una cuerda que se aplasta (prueba del 22 dic, `nudos/prueba_cuerda.py`): empieza a
        empujar donde siempre, y donde más aprieta el nudo los ejes quedan a unos `apretada` diámetros.
        Lo que solo se toca sigue redondo, y se aplasta más donde más se aprieta."""
        dmin = apretada - FONDO
        return cls(dmin, DMIN + DHAT - dmin, apretada, CARGA_NUDO)

    def fuerza(self, d: float) -> float:
        """La fuerza de la barrera de rigidez 1 con los ejes a `d`, en N: la derivada de la barrera de
        IPC, −(s − ŝ)²·ln(s/ŝ), con s = d² − dmin² y ŝ = (dmin + dhat)² − dmin². Con la franja de
        siempre y a la mitad de ella da FUERZA_MEDIA_FRANJA."""
        s = d ** 2 - self.dmin ** 2
        tope = (self.dmin + self.dhat) ** 2 - self.dmin ** 2
        if s >= tope:
            return 0.0
        return 2 * d * (2 * (tope - s) * math.log(tope / s) + (tope - s) ** 2 / s)


@dataclass(frozen=True)
class Solido:
    """Un anfitrión fijo, como malla de triángulos: vértices (n, 3) y caras (m, 3), y el roce
    de la cuerda con él (sin `mu`, el de la madera)."""
    V: np.ndarray
    F: np.ndarray
    mu: float | None = None


def cilindro(centro, eje, radio: float, largo: float, lados: int = LADOS, anillos: int = 2,
             mu: float | None = None) -> Solido:
    """Un cilindro abierto de `radio` y `largo` alrededor de `centro`, a lo largo de `eje`
    (un vector, no hace falta que sea unitario)."""
    w = np.asarray(eje, float)
    w = w / np.linalg.norm(w)
    a = np.cross(w, [0.0, 0.0, 1.0] if abs(w[2]) < 0.9 else [1.0, 0.0, 0.0])
    a /= np.linalg.norm(a)
    b = np.cross(w, a)
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    s = np.linspace(-largo / 2, largo / 2, anillos)
    S, T = np.meshgrid(s, t, indexing="ij")
    S, T = S.ravel()[:, None], T.ravel()[:, None]
    V = np.asarray(centro, float) + S * w + radio * (np.cos(T) * a + np.sin(T) * b)
    F = []
    for i in range(anillos - 1):
        for j in range(lados):
            p, q = i * lados + j, i * lados + (j + 1) % lados
            F += [(p, q, q + lados), (p, q + lados, p + lados)]
    return Solido(V, np.array(F, dtype=np.int32), mu)


def mesa(altura: float = 0.0, dmin: float = DMIN, dhat: float = DHAT, medio: float = 500.0,
         radio: float = 0.5) -> Solido:
    """La mesa, como un cuadrado de 2·`medio` de lado en dos triángulos. Queda de modo que el
    eje de una cuerda de `radio` apoyada (z = altura + radio) esté a media franja de la
    barrera, a dmin + dhat/2 de la malla."""
    z = altura + radio - dmin - dhat / 2
    V = np.array([[-medio, -medio, z], [medio, -medio, z], [medio, medio, z], [-medio, medio, z]])
    return Solido(V, np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int32))


# La fuerza con que empuja la barrera de rigidez 1 a un nodo de cuerda a media franja de una
# malla (a dmin + dhat/2), en N. No depende del largo de los tramos (medido en T15c).
FUERZA_MEDIA_FRANJA = 0.5101


def rigidez_barrera(fuerza_por_nodo: float, franja: Franja | None = None) -> float:
    """La rigidez de la barrera para que un nodo que se apoya con `fuerza_por_nodo` (en N)
    quede a media franja. Una cuerda con tensión T que abraza un palo de radio R aprieta T·h/R
    por nodo, con h el largo de los tramos; una que descansa, su peso por nodo. Con `franja`, para que
    quede donde ella dice (`Franja.apretada`)."""
    if franja is None:
        return fuerza_por_nodo / FUERZA_MEDIA_FRANJA
    return fuerza_por_nodo * franja.carga / franja.fuerza(franja.apretada)


def _aristas(F: np.ndarray) -> np.ndarray:
    E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), axis=1)
    return np.unique(E, axis=0)


class MallaContacto:
    """La cuerda (N nodos en fila), los anfitriones fijos y, si hay, la mesa (`altura_mesa`).

    Las distancias van en diámetros de una cuerda de grosor 1. Para otro grosor g, dmin, dhat
    y `vecinos` se multiplican por g y `radio_cuerda` es g/2 (ver ContactoCompuesto). Con
    `parches` (uno por nodo), solo chocan los nodos de parches distintos.

    `X0` da la forma de partida, solo para saber cuántos nodos tiene la cuerda y a qué
    distancia van; las posiciones de cada momento se pasan a cada llamada (`x`, (N, 3)).
    """

    def __init__(self, X0, solidos=(), altura_mesa: float | None = None,
                 dmin: float = DMIN, dhat: float = DHAT, vecinos: float = VECINOS,
                 nodos_por_cuerda=None, mu_cuerda: float = CUERDA_8MM.mu_cuerda,
                 mu_solidos: float = CUERDA_8MM.mu_madera, radio_cuerda: float = 0.5,
                 parches=None):
        X0 = np.asarray(X0, float)
        self.N = N = len(X0)
        self.dmin, self.dhat = dmin, dhat
        cortes = np.cumsum([0, *(nodos_por_cuerda or [N])])
        if cortes[-1] != N or np.any(np.diff(cortes) < 2):
            raise ValueError("nodos_por_cuerda tiene que sumar los nodos de X0, al menos 2 por cuerda")
        self.cortes = cortes
        if altura_mesa is not None:
            solidos = [*solidos, mesa(altura_mesa, dmin, dhat, radio=radio_cuerda)]
        V = [X0]
        E = [np.column_stack([np.arange(a, b - 1), np.arange(a + 1, b)]) for a, b in zip(cortes[:-1], cortes[1:])]
        F = []
        # El roce de cada par es el promedio de los de sus vértices (así lo mezcla ipctk), así
        # que un vértice de un anfitrión lleva 2·μ − μ_cuerda para que cuerda con anfitrión dé μ.
        mu = [np.full(N, mu_cuerda)]
        base = N
        for s in solidos:
            V.append(s.V)
            E.append(_aristas(s.F) + base)
            F.append(s.F + base)
            mu.append(np.full(len(s.V), 2 * (mu_solidos if s.mu is None else s.mu) - mu_cuerda))
            base += len(s.V)
        self.V_fijos = np.vstack(V[1:]) if len(V) > 1 else np.zeros((0, 3))
        self.mu = np.concatenate(mu)
        self.malla = ipctk.CollisionMesh(
            np.asfortranarray(np.vstack(V)),
            np.asfortranarray(np.vstack(E).astype(np.int32)),
            np.asfortranarray(np.vstack(F).astype(np.int32) if F else np.zeros((0, 3), np.int32)))
        # Los anfitriones no chocan entre sí, y los nodos a menos de k tramos a lo largo de una
        # misma cuerda tampoco. Los dos filtros son nativos de ipctk.
        pares = {}
        for a, b in zip(cortes[:-1], cortes[1:]):
            h = float(np.mean(np.linalg.norm(np.diff(X0[a:b], axis=0), axis=1)))
            k = max(2, math.ceil(vecinos / h))
            pares.update({(i, j): False for i in range(a, b) for j in range(i + 1, min(b, i + k + 1))})
        filtro = ipctk.make_static_obstacle_filter(N) & ipctk.make_sparse_filter(pares, True)
        if parches is not None:
            # Solo chocan los nodos de parches distintos (ContactoCompuesto: los de dos grosores).
            todos = np.concatenate([np.asarray(parches, np.int32),
                                    np.full(len(self.V_fijos), -1, np.int32)])
            filtro = filtro & ipctk.make_vertex_patches_filter(todos)
        self.malla.can_collide = filtro
        self._bp, self._ccd = ipctk.LBVH(), ipctk.AdditiveCCD()
        self._donde, self._col = None, None      # la última posición en que se buscaron contactos
        self._cand, self._desde = ipctk.Candidates(), None      # los candidatos (la 26) y dónde se buscaron

    def V(self, x) -> np.ndarray:
        """Los vértices de toda la malla con la cuerda en `x`, como los pide ipctk."""
        return np.asfortranarray(np.vstack([np.asarray(x, float).reshape(self.N, 3), self.V_fijos]))

    def colisiones(self, x) -> ipctk.NormalCollisions:
        """Los pares dentro de la franja de la barrera (a menos de dmin + dhat). Los de la última posición
        se guardan (la 16): Newton los pide al probar un punto y otra vez, en la vuelta siguiente, con su
        Hessiano, y el roce de un subpaso los pide donde terminó el anterior. Son los mismos, y buscarlos
        es de lo que más tarda. Solo con x igual byte a byte, así que da lo mismo bit a bit."""
        donde = np.asarray(x, float).tobytes()
        if donde != self._donde:
            self._col, self._donde = self.pares(self.V(x)), donde
        return self._col

    def _candidatos(self, V) -> ipctk.Candidates:
        """Los pares que se pueden tocar con los vértices en V: los de la última búsqueda, si desde ella
        ninguno se movió más que AIRE. Dan los mismos contactos y el mismo paso libre que buscarlos cada
        vez, que es lo que más tarda. Salen en otro orden, así que las sumas cambian en el redondeo."""
        if self._desde is None or float(np.abs(V - self._desde).max()) > AIRE / math.sqrt(3):
            self._cand.build(self.malla, V, (self.dmin + self.dhat) / 2 + AIRE, self._bp)
            self._desde = V.copy()
        return self._cand

    def pares(self, V) -> ipctk.NormalCollisions:
        """Los pares dentro de la franja con los vértices en V."""
        col = ipctk.NormalCollisions()
        col.build(self._candidatos(V), self.malla, V, self.dhat, self.dmin)
        return col

    def libre(self, V0, V1, dmin=None) -> float:
        """`paso_libre`, con los vértices. Con los candidatos guardados si los dos extremos están cerca de
        donde se buscaron, y si alcanzan: tienen los pares que pueden llegar a dmin + dhat, no más lejos."""
        dmin = self.dmin if dmin is None else dmin
        if dmin <= self.dmin + self.dhat and float(np.abs(V1 - V0).max()) <= AIRE / math.sqrt(3):
            c = self._candidatos(V0)
            if float(np.abs(V1 - self._desde).max()) <= AIRE / math.sqrt(3):
                return min(1.0, c.compute_collision_free_stepsize(self.malla, V0, V1, dmin, self._ccd))
        return min(1.0, ipctk.compute_collision_free_stepsize(
            self.malla, V0, V1, min_distance=dmin, broad_phase=self._bp, narrow_phase_ccd=self._ccd))

    def distancia_minima(self, x) -> float:
        """La menor distancia entre ejes (o a la malla de un palo o de la mesa) de los pares que
        pueden chocar, dentro de la franja; infinito si no hay ninguno. ipctk la da al cuadrado."""
        col = self.colisiones(x)
        if len(col) == 0:
            return math.inf
        return math.sqrt(col.compute_minimum_distance(self.malla, self.V(x)))

    def margen(self, x) -> float:
        """Cuánto le falta al par más cercano para entrar a la barrera: la distancia mínima menos
        dmin (infinito si ningún par está en la franja). Si no es positivo, la energía de la
        barrera no está definida y ipctk no puede proyectar su Hessiano (T15f)."""
        return self.distancia_minima(x) - self.dmin

    def paso_libre(self, x0, x1, dmin: float | None = None) -> float:
        """La fracción de 0 a 1 del paso de x0 a x1 que se puede dar sin que ningún par se
        acerque a menos de dmin (o de la que se dé) en el camino (la CCD)."""
        return self.libre(self.V(x0), self.V(x1), dmin)

    # --- La barrera y el roce (T15c) ---

    def barrera(self, x, kappa: float, orden: int = 2):
        """La barrera de IPC con rigidez `kappa`: su energía, su gradiente (3N,) y su Hessiano
        (3N × 3N, CSR, proyectado a semidefinido par por par), sobre los nodos de la cuerda. Con
        `orden=1`, en vez del Hessiano, la función que lo da (la 24)."""
        V = self.V(x)
        col = self.colisiones(x)
        B = ipctk.BarrierPotential(self.dhat, kappa)
        E = float(B(col, self.malla, V))
        if orden == 0:
            return E
        n = 3 * self.N
        g = np.asarray(B.gradient(col, self.malla, V))[:n]
        return E, g, si_hace_falta(orden, lambda: _recortar(B.hessian(
            col, self.malla, V, project_hessian_to_psd=ipctk.PSDProjectionMethod.CLAMP), n))

    def roce_retrasado(self, x0, kappa: float, eps: float = EPS_ROCE) -> "Roce":
        """El roce de Coulomb suavizado de IPC para un paso que sale de x0, «retrasado»: la
        fuerza normal de cada contacto y su plano tangente son los de x0 (con la barrera de
        rigidez `kappa`). Hasta `eps` diámetros de corrimiento en el paso, el roce crece como un
        resorte hasta μ·N (el estático, suavizado); más allá, es μ·N.

        Un solo μ, el estático, para el estático y el dinámico: en ipctk 1.6.1, con μ_s > μ_k,
        la fuerza crece con el corrimiento hasta μ_k y nunca llega a μ_s (medido en T15c: a
        22°, con μ_s = 0,45 y μ_k = 0,35, la cuerda desliza por la tabla), así que un μ_k
        aparte solo debilita lo que sostiene un nudo."""
        V0 = self.V(x0)
        col = self.colisiones(x0)
        tc = ipctk.TangentialCollisions()
        tc.build(self.malla, V0, col, ipctk.BarrierPotential(self.dhat, kappa), self.mu, self.mu)
        return Roce(self, tc, ipctk.FrictionPotential(eps), V0)


@dataclass
class Roce:
    """El roce de un paso (ver `MallaContacto.roce_retrasado`)."""
    malla: MallaContacto
    colisiones: ipctk.TangentialCollisions
    potencial: ipctk.FrictionPotential
    V0: np.ndarray

    def __len__(self):
        return len(self.colisiones)

    def evaluar(self, x, orden: int = 2):
        """La energía del roce para la cuerda en x, su gradiente y su Hessiano proyectado, como
        `MallaContacto.barrera`. Los anfitriones no se mueven."""
        m = self.malla
        U = np.asfortranarray(m.V(x) - self.V0)
        E = float(self.potencial(self.colisiones, m.malla, U))
        if orden == 0:
            return E
        n = 3 * m.N
        g = np.asarray(self.potencial.gradient(self.colisiones, m.malla, U))[:n]
        return E, g, si_hace_falta(orden, lambda: _recortar(self.potencial.hessian(
            self.colisiones, m.malla, U, project_hessian_to_psd=ipctk.PSDProjectionMethod.CLAMP), n))


def si_hace_falta(orden: int, hessiano):
    """Lo tercero que da una energía: con `orden=2`, su Hessiano; con `orden=1`, la función que lo da, para
    calcularlo solo si hace falta (la 24)."""
    return hessiano() if orden == 2 else hessiano


def _recortar(H, n: int) -> sp.csr_matrix:
    """La parte de la cuerda (las primeras n filas y columnas) de un Hessiano de ipctk."""
    H = sp.csr_matrix(H)[:n, :n]
    H.sort_indices()
    return H


class ContactoCompuesto:
    """El contacto de cuerdas de distinto grosor (T15d), como la vuelta de escota. ipctk tiene
    una sola distancia mínima por malla, así que va una malla por grosor (sus cuerdas entre sí y
    con los anfitriones y la mesa, a la escala de ese grosor) y una por cada par de grosores
    (solo los nodos de uno contra los del otro, a la suma de sus radios). Se usa como una
    MallaContacto en `Sistema`: la barrera y el roce se suman y el paso libre es el menor.

    `partes` son pares (malla, nodos): los nodos de la cuerda entera que lleva esa malla, en su
    orden."""

    def __init__(self, partes, N: int):
        self.N = N
        self.partes = []
        for malla, nodos in partes:
            nodos = np.asarray(nodos, int)
            if malla.N != len(nodos):
                raise ValueError("la malla no tiene los nodos que dice")
            gl = (3 * nodos[:, None] + np.arange(3)).ravel()
            P = sp.csr_matrix((np.ones(len(gl)), (np.arange(len(gl)), gl)), shape=(len(gl), 3 * N))
            self.partes.append((malla, nodos, gl, P))

    def _sub(self, x, nodos):
        return np.asarray(x, float).reshape(self.N, 3)[nodos]

    def barrera(self, x, kappa: float, orden: int = 2):
        return _juntar(3 * self.N, [(malla.barrera(self._sub(x, nodos), kappa, min(orden, 1)), gl, P)
                                    for malla, nodos, gl, P in self.partes], orden)

    def roce_retrasado(self, x0, kappa: float, eps: float = EPS_ROCE) -> "RoceCompuesto":
        return RoceCompuesto(self, [(malla.roce_retrasado(self._sub(x0, nodos), kappa, eps), nodos, gl, P)
                                    for malla, nodos, gl, P in self.partes])

    def margen(self, x) -> float:
        return min(malla.margen(self._sub(x, nodos)) for malla, nodos, _, _ in self.partes)

    def paso_libre(self, x0, x1) -> float:
        return min(malla.paso_libre(self._sub(x0, nodos), self._sub(x1, nodos))
                   for malla, nodos, _, _ in self.partes)


@dataclass
class RoceCompuesto:
    """El roce de un ContactoCompuesto: el de cada una de sus mallas."""
    contacto: ContactoCompuesto
    partes: list

    def __len__(self):
        return sum(len(r) for r, _, _, _ in self.partes)

    def evaluar(self, x, orden: int = 2):
        c = self.contacto
        return _juntar(3 * c.N, [(roce.evaluar(c._sub(x, nodos), min(orden, 1)), gl, P)
                                 for roce, nodos, gl, P in self.partes if len(roce)], orden)


def _juntar(n: int, partes, orden: int):
    """La suma de las energías de las mallas de un ContactoCompuesto, cada una sobre sus nodos: (lo que da
    con orden 0 o 1, sus grados de libertad, su matriz)."""
    E, g = 0.0, np.zeros(n)
    for r, gl, _ in partes:
        E += r if orden == 0 else r[0]       # de a una: el `sum` de Python suma los flotantes de otra forma
        if orden:
            g[gl] += r[1]
    if orden == 0:
        return E

    def hessiano():
        H = sp.csr_matrix((n, n))
        for r, _, P in partes:
            H = H + (P.T @ r[2]() @ P).tocsr()
        H.sort_indices()
        return H
    return E, g, si_hace_falta(orden, hessiano)
