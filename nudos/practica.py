"""«En la práctica» con el motor (T21e, segunda tanda): el as de guía en el comedor de T22c.

El as de guía ata la cumbrera del toldo al árbol A, a 1,9 m. Como no se ven manos, el nudo se ata
en el aire junto al tronco, sobre un apoyo que no se dibuja (`Apoyo`: una losa a la altura del nudo,
del tamaño del nudo y de la gaza, que hace lo que harían las manos que lo sostienen), y lo demás
cuelga con su peso. Gabriel aprobó el diseño el 28 nov (tasks/plan.md, T21e).

1. **Rodear el tronco** (`rodear`): la mano lleva el chicote alrededor del tronco y lo trae de
   vuelta; la cuerda corre detrás de la punta, por el camino de la punta.
2. **Los pasos de la ficha,** con la gaza desviada alrededor del tronco (`fichas_arbol`): el cuerpo
   del nudo es el de la ficha, y la gaza, que fuera del cuerpo no cruza nada, va en dos tramos
   hasta el tronco y lo rodea con su eje a RODEA de la corteza. Se planean con las mismas maneras de
   atar del video (nudos/animar.py), en el plano del apoyo, y la guía se lleva al mundo (`Escena`):
   lo que sale del apoyo va suelto y cuelga. La mano del firme sostiene su punta quieta hacia el
   árbol B (`Escena.ancla`): la cuerda que el nudo pide sube de lo que cuelga, sin que la mano la
   empuje, y al final queda FLOJO_FIRME de holgura.

El plano del apoyo es el de la ficha (z = 0 en su cara de arriba), girado −90° alrededor de z: el
firme (+y de la ficha) apunta hacia el árbol B (+x del mundo) y la gaza (−y), hacia el árbol A.

Unidades: diámetros (8 mm), newtons y segundos, con la tierra en z = 0.
"""
from __future__ import annotations

import math
import types
from dataclasses import dataclass, replace

import numpy as np

from .libre import TrazadoError

# --------------------------------------------------------------------------
# El lugar (T22c, 28 nov)
# --------------------------------------------------------------------------
ARBOL_A = (-344.0, 0.0)   # d: el árbol A del comedor
RADIO_A = 12.5            # d: su tronco, de 20 cm
CUMBRERA_Z = 237.0        # d: el eje de la cumbrera, a 1,9 m de la tierra
RODEA = 0.6               # d: la gaza rodea el tronco con su eje a esto de la corteza
TRONCO_Y = 29.1           # d: el centro del tronco, a esto del origen de la ficha hacia −y: la gaza baja
                          # unos 14 d desde el cuerpo del nudo hasta el tronco
SALIDA_Y = -2.0           # d: la gaza deja la ficha donde baja de esta y (de la ficha)
VUELTA_Y = {"gaza-grande": -5.0, "gaza": -6.0}    # d: y vuelve a ella donde sube de esta (la gaza
                                                   # grande, ya en el chicote, que sube derecho)
JUNTA = 3.5               # d: lo que tarda la gaza en pasar de la ficha a su camino alrededor del tronco
PRIMER_TRAMO = 80.0       # d: el firme que sigue a la ficha en el último paso, el primer tramo de la
                          # cumbrera; con él, la punta de lo simulado queda unos 100 d más allá del
                          # prusik de la esquina del toldo (x = −260)
GAZAS = ("gaza", "gaza-grande")


def centro_tronco() -> np.ndarray:
    """El centro del tronco en el plano de la ficha."""
    return np.array([0.0, -TRONCO_Y])


def radio_camino() -> float:
    """El radio del camino de la gaza alrededor del tronco (su eje)."""
    return RADIO_A + RODEA


# --------------------------------------------------------------------------
# La gaza alrededor del tronco, en el plano de la ficha
# --------------------------------------------------------------------------
def _cruce_y(X, s, desde: float, hasta: float, y: float, bajando: bool) -> float:
    """El σ (de `s`) donde la cuerda X cruza la altura y del plano, bajando o subiendo, entre
    `desde` y `hasta`: el primero bajando y el último subiendo."""
    m = (s >= desde) & (s <= hasta)
    idx = np.flatnonzero(m)
    Y = X[idx, 1]
    if bajando:
        k = np.flatnonzero((Y[:-1] > y) & (Y[1:] <= y))
        if not len(k):
            raise TrazadoError(f"la gaza no baja de y = {y}")
        k = k[0]
    else:
        k = np.flatnonzero((Y[:-1] < y) & (Y[1:] >= y))
        if not len(k):
            raise TrazadoError(f"la gaza no sube de y = {y}")
        k = k[-1]
    i = idx[k]
    t = (y - X[i, 1]) / (X[i + 1, 1] - X[i, 1])
    return float(s[i] + t * (s[i + 1] - s[i]))


def _en_s(X, s, sig) -> np.ndarray:
    return np.array([np.interp(sig, s, X[:, j]) for j in range(X.shape[1])])


def _tangente(X, s, sig, d: float = 0.6) -> np.ndarray:
    a, b = _en_s(X, s, sig - d)[:2], _en_s(X, s, sig + d)[:2]
    t = b - a
    return t / np.linalg.norm(t)


@dataclass(frozen=True)
class Camino:
    """El camino de la gaza alrededor del tronco, el mismo en todos los pasos: de P_in baja recta
    hasta tocar el círculo del camino (T1), lo rodea por detrás, en el sentido de las agujas del
    reloj visto desde arriba, y sube recta desde T2 hasta P_out."""
    p_in: np.ndarray
    p_out: np.ndarray
    centro: np.ndarray
    radio: float

    @property
    def angulos(self) -> tuple[float, float]:
        C, R = self.centro, self.radio
        a = []
        for P, signo in ((self.p_in, -1.0), (self.p_out, 1.0)):
            d = P - C
            phi, beta = math.atan2(d[1], d[0]), math.acos(R / float(np.linalg.norm(d)))
            a.append(phi + signo * beta)
        phi1, phi2 = a
        while phi2 > phi1:
            phi2 -= 2 * math.pi
        return phi1, phi2

    def puntos(self, desde: float, hasta: float, paso: float = 0.1) -> np.ndarray:
        """El camino (M, 2) desde `desde` d después de P_in hasta `hasta` d antes de P_out."""
        C, R = self.centro, self.radio
        phi1, phi2 = self.angulos
        T1 = C + R * np.array([math.cos(phi1), math.sin(phi1)])
        T2 = C + R * np.array([math.cos(phi2), math.sin(phi2)])
        l1 = float(np.linalg.norm(T1 - self.p_in))
        l2 = float(np.linalg.norm(self.p_out - T2))
        arco = R * (phi1 - phi2)
        total = l1 + arco + l2
        u = np.append(np.arange(desde, total - hasta, paso), total - hasta)
        out = np.empty((len(u), 2))
        for i, x in enumerate(u):
            if x <= l1:
                out[i] = self.p_in + (T1 - self.p_in) * x / l1
            elif x <= l1 + arco:
                a = phi1 - (x - l1) / R
                out[i] = C + R * np.array([math.cos(a), math.sin(a)])
            else:
                out[i] = T2 + (self.p_out - T2) * (x - l1 - arco) / l2
        return out

    def largo(self) -> float:
        phi1, phi2 = self.angulos
        C, R = self.centro, self.radio
        T1 = C + R * np.array([math.cos(phi1), math.sin(phi1)])
        T2 = C + R * np.array([math.cos(phi2), math.sin(phi2)])
        return float(np.linalg.norm(T1 - self.p_in) + R * (phi1 - phi2) + np.linalg.norm(self.p_out - T2))


def _hermite(p0, t0, p1, t1, paso: float = 0.1) -> np.ndarray:
    """La cúbica de Hermite de p0 (dirección t0) a p1 (dirección t1), sin sus puntas."""
    L = float(np.linalg.norm(p1 - p0))
    m0, m1 = t0 * L, t1 * L
    n = max(4, int(math.ceil(1.5 * L / paso)))
    u = np.linspace(0.0, 1.0, n + 1)[1:-1, None]
    return ((2 * u ** 3 - 3 * u ** 2 + 1) * p0 + (u ** 3 - 2 * u ** 2 + u) * m0
            + (-2 * u ** 3 + 3 * u ** 2) * p1 + (u ** 3 - u ** 2) * m1)


def _gaza_de(spec, sp) -> tuple[str, float, float]:
    """El segmento de la gaza del paso (`gaza` o `gaza-grande`) y el σ de la ficha de su primer y
    su último punto de control."""
    from . import SPECS
    from .diagnostico import etiquetas, trazado
    nombres = etiquetas(SPECS / f"{spec.slug}.yaml")[sp.n]
    ctrl_s = trazado(spec, sp)[2]
    idx = [i for i, n in enumerate(nombres) if n.split("[")[0] in GAZAS]
    if not idx:
        raise TrazadoError(f"{spec.slug}: el paso {sp.n} no tiene gaza")
    return nombres[idx[0]].split("[")[0], float(ctrl_s[idx[0]]), float(ctrl_s[idx[-1]])


def camino(spec, modelo, k: int, holgura: float = 0.0) -> Camino:
    """El camino de la gaza alrededor del tronco tomado de la gaza del paso k (índice): baja desde
    donde ella baja de SALIDA_Y y vuelve a donde ella sube de VUELTA_Y. Con `holgura`, la gaza va
    floja: el círculo crece eso y baja otro tanto, así que se aparta del tronco por detrás y por
    los lados, y arriba, donde no lo toca, sigue igual."""
    sp, r = spec.pasos[k], modelo.pasos[k]
    nombre, s0, s1 = _gaza_de(spec, sp)
    X = np.asarray(r.puntos, float)
    s = np.arange(len(X)) * float(r.h)
    a = _cruce_y(X, s, s0, s1 + 5.0, SALIDA_Y, True)
    b = _cruce_y(X, s, s0, s1 + 5.0, VUELTA_Y[nombre], False)
    return Camino(_en_s(X, s, a)[:2], _en_s(X, s, b)[:2], centro_tronco() - np.array([0.0, holgura]),
                  radio_camino() + holgura)


@dataclass
class FichaArbol:
    """La ficha de un paso con la gaza alrededor del tronco: sus puntos, cada h (el del video, a lo
    largo de la cuerda), el camino de su gaza y dónde la gaza deja la ficha y vuelve a ella (en σ de
    la ficha original, y de la nueva)."""
    n: int
    puntos: np.ndarray
    h: float
    camino: Camino
    entra: float          # σ de la ficha original donde la gaza deja la ficha
    sale: float           # y donde vuelve a ella
    entra_nueva: float    # lo mismo en la ficha nueva (σ a lo largo de la cuerda)
    sale_nueva: float
    resaltado: tuple | None
    esperada: tuple | None
    _largos: np.ndarray = None   # el largo de la ficha original hasta cada nodo
    _h: float = 0.0              # el h de la ficha original

    def a_nueva(self, sig: float) -> float:
        """El σ en la ficha nueva de un punto de la original (dentro del desvío, a la misma
        distancia de su final)."""
        en = lambda x: float(np.interp(x / self._h, np.arange(len(self._largos)), self._largos))   # noqa: E731
        if sig <= self.entra:
            return en(sig)
        if sig >= self.sale:
            return self.sale_nueva + en(sig) - en(self.sale)
        return max(self.entra_nueva, self.sale_nueva - (en(self.sale) - en(sig)))


def _aflojado(cam: Camino, mas: float) -> Camino:
    """El camino con `mas` de holgura además de la que tiene."""
    return replace(cam, centro=cam.centro - np.array([0.0, mas]), radio=cam.radio + mas)


def _desvio(X, s, a: float, b: float, cam: Camino):
    """La ficha X entera, como polilínea, con la gaza desviada por el camino `cam` entre σ = a y
    σ = b, y dónde quedan en ella esos dos puntos (sus índices). El camino empieza JUNTA después de
    donde la ficha lo alcanza y termina JUNTA antes de donde vuelve a ella (proyectada sobre sus
    tramos rectos), y una cúbica de Hermite lo junta con la ficha en cada punta."""
    pa, pb = _en_s(X, s, a), _en_s(X, s, b)
    ta, tb = _tangente(X, s, a), _tangente(X, s, b)
    todo = cam.puntos(0.0, 0.0)
    e1, e2 = todo[1] - todo[0], todo[-1] - todo[-2]
    e1, e2 = e1 / np.linalg.norm(e1), e2 / np.linalg.norm(e2)
    desde = max(0.0, float((pa[:2] - cam.p_in) @ e1)) + JUNTA
    hasta = max(0.0, float((cam.p_out - pb[:2]) @ e2)) + JUNTA
    medio = cam.puntos(desde, hasta)
    D = np.vstack([pa[:2], _hermite(pa[:2], ta, medio[0], e1), medio, _hermite(medio[-1], e2, pb[:2], tb),
                   pb[:2]])
    # La altura va de la de la ficha donde la deja a la de donde vuelve, pareja a lo largo del desvío.
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    D = np.column_stack([D, pa[2] + (pb[2] - pa[2]) * u / u[-1]])
    h = float(s[1] - s[0])
    ia, ib = int(math.floor(a / h - 1e-9)), int(math.ceil(b / h + 1e-9))
    P = np.vstack([X[:ia + 1], D, X[ib:]])
    return P, ia + 1, ia + len(D)


def _largo(P) -> float:
    return float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))


def _donde_desvia(spec, sp, r):
    """La ficha del paso, su σ, y el σ donde la gaza la deja y donde vuelve a ella."""
    nombre, s0, s1 = _gaza_de(spec, sp)
    X = np.asarray(r.puntos, float)
    s = np.arange(len(X)) * float(r.h)
    a = _cruce_y(X, s, s0, s1 + 5.0, SALIDA_Y, True)
    b = _cruce_y(X, s, s0, s1 + 5.0, VUELTA_Y[nombre], False)
    return X, s, a, b


def ficha_arbol(spec, sp, r, cam: Camino, h: float, largo: float | None = None) -> FichaArbol:
    """La ficha del paso (`sp` de la especificación, `r` construido) con la gaza desviada por el
    camino `cam` alrededor del tronco, remuestreada cada h a lo largo de la cuerda. El camino se
    afloja apenas para que la ficha mida `largo` (por omisión, el múltiplo de h más corto que cabe):
    así, con un depósito que también es múltiplo de h, los nodos del video caen en los de la ficha y
    la cuerda se remuestrea una sola vez, como en el video del as de guía."""
    X, s, a, b = _donde_desvia(spec, sp, r)
    L0 = _largo(_desvio(X, s, a, b, cam)[0])
    n = int(math.ceil(L0 / h - 1e-9)) if largo is None else int(round(largo / h))
    meta = n * h
    if L0 > meta + 1e-7:
        raise TrazadoError(f"Paso {sp.n}: la ficha con la gaza alrededor del tronco no cabe en {meta:.2f} d")
    lo, hi = 0.0, 40.0
    for _ in range(100):
        mas = (lo + hi) / 2
        L = _largo(_desvio(X, s, a, b, _aflojado(cam, mas))[0])
        lo, hi = (mas, hi) if L < meta else (lo, mas)
        if abs(L - meta) < 1e-9:
            break
    cam = _aflojado(cam, (lo + hi) / 2)
    P, ja, jb = _desvio(X, s, a, b, cam)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    sg = np.linspace(0.0, l[-1], n + 1)
    Y = np.column_stack([np.interp(sg, l, P[:, j]) for j in range(3)])
    largos = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
    f = FichaArbol(sp.n, Y, l[-1] / n, cam, a, b, float(l[ja]), float(l[jb]), None, r.esperada,
                   largos, float(r.h))
    if r.resaltado:
        f.resaltado = (f.a_nueva(r.resaltado[0]), f.a_nueva(r.resaltado[1]))
    return f


def fichas_arbol(spec, modelo, deposito: float = PRIMER_TRAMO):
    """Las fichas de todos los pasos con la gaza alrededor del tronco y sus poses en el video, con
    largo fijo (`animar.poses_video`). Desde que la gaza tiene su tamaño (la `gaza` de la ficha, el
    paso 4 del as de guía), rodea el tronco a RODEA de la corteza, por el camino de la del último
    paso. Antes (la `gaza-grande`), va floja, por el camino de la gaza grande, y guarda justo la
    cuerda de más que en el video del as de guía guarda la bolsa de la gaza grande: inflada como la
    bolsa, se metía en el tronco. En el paso de la gaza la cinta la achica (`animar._cinta`), como a
    la bolsa. El depósito va redondeado a un múltiplo de h. Da las fichas y las poses."""
    from .animar import poses_video
    h = float(modelo.pasos[-1].h)
    deposito = round(deposito / h) * h
    nombres = [_gaza_de(spec, sp)[0] for sp in spec.pasos]
    ult = {nm: max(k for k, x in enumerate(nombres) if x == nm) for nm in set(nombres)}
    base = {nm: camino(spec, modelo, k) for nm, k in ult.items()}
    fichas = [ficha_arbol(spec, sp, r, base[nm], h) for sp, r, nm in zip(spec.pasos, modelo.pasos, nombres)]
    poses = poses_video(_falso(spec, fichas), deposito)
    flojas = [k for k, nm in enumerate(nombres) if nm != "gaza"]
    for k in flojas:
        p = poses[k]
        sobra = p.bolsa[2] if p.bolsa is not None else p.cola
        if sobra > 1e-6:
            L = (len(fichas[k].puntos) - 1) * h + sobra
            fichas[k] = ficha_arbol(spec, spec.pasos[k], modelo.pasos[k], base[nombres[k]], h, L)
    poses = poses_video(_falso(spec, fichas), deposito)
    for k in flojas:
        p = poses[k]
        if p.bolsa is not None or p.cola > 1e-6:
            raise TrazadoError(f"Paso {p.n}: la gaza floja no guarda toda la cuerda de más")
        # La cinta del paso de la gaza achica la gaza floja, como la bolsa de la gaza grande.
        f = fichas[k]
        p.bolsa = (p.en_video(f.entra_nueva), p.en_video(f.sale_nueva), 0.0)
    return fichas, poses


def _falso(spec, fichas):
    """Un modelo con las fichas del árbol, para `animar.poses_video`."""
    return types.SimpleNamespace(
        spec=spec, pasos=[types.SimpleNamespace(n=f.n, puntos=f.puntos, h=f.h, resaltado=f.resaltado,
                                                esperada=f.esperada) for f in fichas])


# --------------------------------------------------------------------------
# El apoyo y el mundo
# --------------------------------------------------------------------------
APOYO = (-24.0, 24.0, -57.0, 33.0)   # d: el apoyo en el plano de la ficha (x de, x a, y de, y a): el
                                     # nudo, la gaza floja alrededor del tronco y las colas acostadas;
                                     # el firme sale por y = 33 y cuelga
APOYO_GRUESO = 2.0                   # d
RAMPA_APOYO = 1.0                    # d: la cuerda que llega al borde del apoyo se suelta en esto
ALTURA_APOYO = CUMBRERA_Z - 0.55     # d: el plano del apoyo; la cuerda apoyada en él (a 0,55, como en
                                     # la mesa) queda a la altura de la cumbrera
FLOJO_FIRME = 12.0                   # d: atado el nudo, la mano del firme lo sostiene esto más cerca
                                     # que derecho (lo que cuelga, en el último paso)
TRONCO_ALTO = 400.0                  # d: el tronco del motor, de la tierra hasta aquí


class Escena:
    """El plano del apoyo en el mundo: la ficha girada −90° alrededor de z, con el centro del tronco
    en ARBOL_A y el plano del apoyo (z = 0 de la ficha) en ALTURA_APOYO. `ancla` es donde la mano del
    firme sostiene la punta de lo simulado mientras se ata: la del último paso, FLOJO_FIRME más cerca
    (`ancla_de`). Quieta, la mano no empuja la cuerda: al rodear el tronco, empujada, la punta se
    adelantaba a la cuerda de al lado y hacía un gancho."""

    def __init__(self, ancla=None):
        self.t = np.array([ARBOL_A[0] + TRONCO_Y, ARBOL_A[1], ALTURA_APOYO])
        self.R = np.array([[0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, 0.0, 1.0]])   # (x, y) → (y, −x)
        self.firme = self.R @ np.array([0.0, 1.0, 0.0])      # hacia el árbol B
        self.ancla = None if ancla is None else np.asarray(ancla, float)

    def ancla_de(self, ultima) -> np.ndarray:
        """El ancla para la pose del último paso: su nodo 0, FLOJO_FIRME más cerca del nudo."""
        return self.mundo(ultima.X[:1])[0] - FLOJO_FIRME * self.firme

    def mundo(self, P) -> np.ndarray:
        return np.asarray(P, float) @ self.R.T + self.t

    def local(self, Q) -> np.ndarray:
        return (np.asarray(Q, float) - self.t) @ self.R

    def vector(self, v) -> np.ndarray:
        return np.asarray(v, float) @ self.R.T

    @staticmethod
    def apoyado(P) -> np.ndarray:
        """Cuánto apoya cada punto de la ficha (en su plano) en el apoyo: 1 adentro, 0 afuera, con
        una rampa de RAMPA_APOYO junto al borde."""
        x0, x1, y0, y1 = APOYO
        P = np.asarray(P, float)
        d = np.minimum.reduce([P[:, 0] - x0, x1 - P[:, 0], P[:, 1] - y0, y1 - P[:, 1]])
        return np.clip(d / RAMPA_APOYO, 0.0, 1.0)

    def al_mundo(self, g):
        """El cuadro de guía `g` (del plano del apoyo) en el mundo: lo que sale del apoyo va suelto,
        sin resorte, y cuelga; la mano del firme (el nodo 0) lo sostiene en el ancla."""
        from .animar import VISC_LIBRE
        from .fisica.atar import VISCOSIDAD
        Gl = np.asarray(g.G, float)
        w = self.apoyado(Gl)
        G = self.mundo(Gl)
        G[0] = self.ancla
        k = np.asarray(g.k, float) * w
        curv = None if g.curvatura is None else self.vector(g.curvatura)
        suelto = 1.0 - w
        if g.suelto is not None:
            suelto = np.maximum(suelto, np.asarray(g.suelto, float))
        suelto[np.asarray(g.manos, int)] = 0.0
        visc = np.full(len(G), VISCOSIDAD) if g.viscosidad is None else np.asarray(g.viscosidad, float).copy()
        visc = VISC_LIBRE + (visc - VISC_LIBRE) * w
        return replace(g, G=G, k=k, curvatura=curv, suelto=suelto, viscosidad=visc, largo_fijo=True)


@dataclass(frozen=True)
class Arbol:
    """El tronco del árbol A y, mientras se ata el nudo, el apoyo que no se ve: lo que toca la cuerda,
    para el contacto del motor. El tronco es un cilindro parado de RADIO_A (T22c le pone la corteza,
    que no se sale más de 0,3 d de él donde pasa la cuerda)."""
    apoyo: bool = True

    def mallas_motor(self, adentro: float) -> list:
        from .fisica.contacto import DHAT, DMIN, Solido, cilindro
        out = [cilindro((ARBOL_A[0], ARBOL_A[1], TRONCO_ALTO / 2), (0, 0, 1), RADIO_A - adentro, TRONCO_ALTO)]
        if self.apoyo:
            esc = Escena()
            x0, x1, y0, y1 = APOYO
            arriba = 0.5 - (DMIN + DHAT / 2)      # como la mesa: la cuerda apoyada queda a 0,5
            V = []
            for z in (arriba, arriba - APOYO_GRUESO):
                V += [esc.mundo([x, y, z]) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            F = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]
            for i in range(4):
                j = (i + 1) % 4
                F += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
            out.append(Solido(np.array(V), np.array(F, dtype=np.int32)))
        return out

    def datos(self) -> dict:
        return {"tipo": "arbol", "x": ARBOL_A[0], "y": ARBOL_A[1], "radio": RADIO_A, "apoyo": self.apoyo}


def _tramo_de(A, B):
    """La guía del paso A al B en el plano del apoyo, con la misma manera de atar que en el video
    del as de guía (`animar.animar_largo` sin anfitrión: el tronco está lejos del cuerpo del nudo)."""
    from .animar import _tramo_largo_enhebrar, _tramo_largo_firme, _tramo_largo_gaza
    if B.modo == "punta" and B.enhebra:
        return _tramo_largo_enhebrar(A, B, None)
    return ((_tramo_largo_gaza(A, B) if B.modo == "firme" else None)
            or _tramo_largo_firme(A, B, mano=B.modo == "punta"))


@dataclass
class Atado:
    """Los cuadros de un tramo atado en el mundo, comprobados (como `animar.Animado`)."""
    n: int
    modo: str
    X: list
    fases: dict
    fallas: list
    medidas: dict


def atar_en_el_mundo(esc: Escena, tr, x0, B, solido: Arbol) -> Atado:
    """El tramo `tr` (planeado en el plano del apoyo) atado con el motor en el mundo, desde la
    cuerda x0 (el final del tramo de antes, con lo que cuelga), con lo que se comprueba en un paso
    del video (`animar.animar_largo`): lo apoyado llega a la pose B, la secuencia de la ficha, nada a
    menos de dmin ni atravesándose y el largo a ±0,5 %. Lo que cuelga no tiene pose: queda donde lo
    dejó el motor."""
    import time

    from .animar import ACERCAR_FIN, LIMITE_FIN
    from .cruces import encontrar_cruces, secuencia_obtenida
    from .fisica.atar import FPS, comprobar, recta, seguir
    t0 = time.time()
    guia = [esc.al_mundo(g) for g in tr.guia]
    c = seguir(np.asarray(x0, float), guia, solido)
    x = c.X[-1]
    Bm = esc.mundo(B.X)
    apoyado = esc.apoyado(B.X) >= 1.0
    fallas = []
    medidas = {"cuadros_guia": len(guia), "esperas": c.esperas, "newton": c.newton}
    d = float(np.max(np.linalg.norm(x[apoyado] - Bm[apoyado], axis=1)))
    medidas["distancia_final"] = round(d, 4)
    if d > LIMITE_FIN:
        fallas.append(f"Paso {B.n}: al final la cuerda queda a {d:.2f} d de la pose; el máximo es {LIMITE_FIN}.")
    if B.esperada is not None:
        a, b = B.tramo_ficha()
        xs = x[a:b + 1]
        obtenida = secuencia_obtenida(xs, B.h, encontrar_cruces(xs, B.h), None)
        if list(obtenida) != list(B.esperada):
            fallas.append(f"Paso {B.n}: al terminar de atarlo, la secuencia es {' '.join(obtenida)} "
                          f"y la declarada, {' '.join(B.esperada)}.")
    n_motor = len(c.X)
    meta = x.copy()
    meta[apoyado] = Bm[apoyado]
    X = list(c.X) + recta(x, meta, max(1, int(round(ACERCAR_FIN * FPS))))
    fallas += [f"Paso {B.n}: {f}" for f in comprobar(X, solido, medio=c.medio)]
    nominal = (len(B.X) - 1) * B.h
    largos = np.array([float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) for y in X]) / nominal
    medidas["largo"] = (round(float(largos.min()), 4), round(float(largos.max()), 4))
    if largos.min() < 0.995 or largos.max() > 1.005:
        fallas.append(f"Paso {B.n}: el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} "
                      "del nominal; el máximo es ±0,5 %.")
    fases = dict(tr.fases)
    fases["acercar"] = (n_motor, len(X) - 1)
    medidas["segundos"] = round(time.time() - t0, 1)
    return Atado(B.n, tr.modo, X, fases, fallas, medidas)


def atar_seguido(esc: Escena, tramos: list, poses: list, x0, solido: Arbol) -> list[Atado]:
    """Los tramos (planeados en el plano del apoyo, cada uno de su pose A a la B de `poses`) atados
    con el motor en el mundo en un solo tramo, uno detrás del otro, desde la cuerda x0. Entre dos
    pasos no hay acercamiento a la pose: con él, lo que cuelga quedaba quieto unos cuadros mientras
    lo apoyado se acercaba, y al seguir arrancaba de golpe (un brinco al empezar cada paso). Cada
    paso se comprueba en su último cuadro como en `atar_en_el_mundo`: lo apoyado cerca de su pose y
    la secuencia de la ficha; y todos los cuadros, como los del video. Da un `Atado` por paso."""
    import time

    from .animar import LIMITE_FIN
    from .cruces import encontrar_cruces, secuencia_obtenida
    from .fisica.atar import comprobar, seguir
    t0 = time.time()
    guia, cortes = [], []
    for k, tr in enumerate(tramos):
        g = [esc.al_mundo(c) for c in tr.guia]
        guia += g if k == 0 else g[1:]
        cortes.append(len(guia) - 1)
    c = seguir(np.asarray(x0, float), guia, solido)
    fallas_todo = comprobar(c.X, solido, medio=c.medio)
    out = []
    desde = 0
    for k, (tr, B, hasta) in enumerate(zip(tramos, poses, cortes)):
        X = list(c.X[desde:hasta + 1])
        x = X[-1]
        Bm = esc.mundo(B.X)
        apoyado = esc.apoyado(B.X) >= 1.0
        fallas = []
        d = float(np.max(np.linalg.norm(x[apoyado] - Bm[apoyado], axis=1)))
        if d > LIMITE_FIN:
            fallas.append(f"Paso {B.n}: al final la cuerda queda a {d:.2f} d de la pose; el máximo es {LIMITE_FIN}.")
        if B.esperada is not None:
            a, b = B.tramo_ficha()
            xs = x[a:b + 1]
            obtenida = secuencia_obtenida(xs, B.h, encontrar_cruces(xs, B.h), None)
            if list(obtenida) != list(B.esperada):
                fallas.append(f"Paso {B.n}: al terminar de atarlo, la secuencia es {' '.join(obtenida)} "
                              f"y la declarada, {' '.join(B.esperada)}.")
        # Las fallas de `comprobar` dicen su cuadro: van con el paso en que caen.
        for f in fallas_todo:
            i = int(f.split(":")[0].split()[-1]) if f.startswith("cuadro") else -1
            if desde < i <= hasta or (k == 0 and i == 0):
                fallas.append(f"Paso {B.n}: {f}")
        nominal = (len(B.X) - 1) * B.h
        largos = np.array([float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) for y in X]) / nominal
        if largos.min() < 0.995 or largos.max() > 1.005:
            fallas.append(f"Paso {B.n}: el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} "
                          "del nominal; el máximo es ±0,5 %.")
        medidas = {"cuadros_guia": hasta - desde + 1, "distancia_final": round(d, 4),
                   "largo": (round(float(largos.min()), 4), round(float(largos.max()), 4))}
        out.append(Atado(B.n, tr.modo, X, dict(tr.fases), fallas, medidas))
        desde = hasta
    out[-1].medidas["segundos"] = round(time.time() - t0, 1)
    out[-1].medidas["newton"] = c.newton
    return out


# --------------------------------------------------------------------------
# Rodear el tronco
# --------------------------------------------------------------------------
VEL_RODEAR = 15.0     # d/s: la punta que rodea el tronco (no enseña nada del nudo: va rápido)
COLGAR = 1.5          # s: al empezar, la cuerda se asienta en el apoyo y colgando del ancla, sin verse


def _pista(P1, D: float):
    """El camino por el que corre la cuerda al rodear el tronco: la pose del paso 1 (de su firme a
    su punta) y, antes del firme, D más de firme derecho."""
    X, h = P1.X, P1.h
    e = X[0] - X[1]
    e /= np.linalg.norm(e)

    def en(u):
        u = np.asarray(u, float)
        out = np.empty((len(u), 3))
        fuera = u < 0
        out[fuera] = X[0] + (-u[fuera])[:, None] * e
        dentro = ~fuera
        uu = np.clip(u[dentro] / h, 0.0, len(X) - 1)
        i = np.minimum(np.floor(uu).astype(int), len(X) - 2)
        t = (uu - i)[:, None]
        out[dentro] = X[i] + t * (X[i + 1] - X[i])
        return out

    return en


def rodear(P1, fichas, vel: float = VEL_RODEAR, colgar: float = COLGAR):
    """El paso nuevo del árbol (antes del 1): la punta empieza donde la gaza llega al tronco y la
    mano la lleva alrededor del tronco y de vuelta al nudo, por el camino de la pose del paso 1; la
    cuerda corre detrás de ella, desde el firme. Antes, `colgar` s con la guía quieta: la cuerda, que
    empieza colgando del ancla (`colgada`), se asienta sin verse, en el mismo tramo del motor que lo
    que sigue; en otro, empezaba otra vez quieta y daba un brinco. Da la pose de partida y la guía
    (en el plano)."""
    from .animar import Tramo, _asentado, _cuadro_largo, _largos_de, _recorrido_largo
    from .fisica.atar import RESORTE
    h, N = P1.h, len(P1.X)
    total = (N - 1) * h
    cam = fichas[0].camino
    dist = np.linalg.norm(P1.X[:, :2] - cam.centro, axis=1)
    i0 = int(round(P1.en_video(fichas[0].entra) / h))
    cerca = np.flatnonzero(dist[i0:] <= cam.radio + 0.3)
    if not len(cerca):
        raise TrazadoError("la gaza del paso 1 no llega al tronco")
    s_punta = (i0 + int(cerca[0])) * h
    D = total - s_punta
    en = _pista(P1, D)
    sig = np.arange(N) * h
    X0 = en(sig - D)
    P0 = replace(P1, n=0, X=X0, o=P1.o + D, largo=s_punta - P1.o, cola=0.0, resaltado=None, esperada=None,
                 modo="rodear", r1=None, bolsa=None, bolsa_ficha=None, mapa=None, enhebra=False)
    c = _recorrido_largo(-D, 0.0, lambda u: vel)
    nc = int(round(colgar * 60))
    quieta = _cuadro_largo(X0.copy(), h, np.full(N, RESORTE), [0, N - 1], suelto=False,
                           largos=_largos_de(P0, P1, 0.0))
    guia = [quieta] * nc
    for f, cf in enumerate(c):
        G = en(sig + cf)
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), [0, N - 1], suelto=False,
                                  largos=_largos_de(P0, P1, f / max(1, len(c) - 1))))
    nf = len(guia) - 1
    guia += _asentado(P0, P1)
    return P0, Tramo(0, "rodear", X0.copy(), P1.X.copy(), guia,
                     {"colgar": (0, nc), "rodear": (nc, nf), "asentar": (nf + 1, len(guia) - 1)})


def _catenaria(L: float, S: float):
    """El parámetro a de la catenaria de largo L entre dos puntos a la misma altura y S de distancia
    (L > S): 2·a·senh(S / 2a) = L."""
    lo, hi = 1e-3, 1e7
    for _ in range(200):
        a = math.sqrt(lo * hi)
        lo, hi = (a, hi) if 2 * a * math.sinh(min(S / (2 * a), 700.0)) > L else (lo, a)
    return math.sqrt(lo * hi)


BORDE_LIBRE = 1.2     # d: lo que cuelga empieza a bajar esto más allá del borde del apoyo, donde la
                      # cuerda ya no lo toca (la barrera la deja a un diámetro de la madera)


def colgada(esc: Escena, P) -> np.ndarray:
    """La cuerda de la pose P en el mundo con lo que sale del apoyo colgando: el firme sigue derecho
    hasta BORDE_LIBRE más allá del borde del apoyo y de ahí al ancla cuelga en una catenaria, con el
    largo de esa cuerda."""
    X = esc.mundo(P.X)
    y_e = APOYO[3] + BORDE_LIBRE
    dentro = P.X[:, 1] <= y_e                      # el firme va derecho por +y desde su punta
    ie = int(np.argmax(dentro))                    # el primer nodo que sigue derecho
    if ie == 0:
        return X
    E, A = X[ie], esc.ancla
    S = float(np.linalg.norm((A - E)[:2]))
    L = ie * P.h
    if L <= S + 1e-6:
        raise TrazadoError("lo que cuelga del firme no alcanza el ancla")
    a = _catenaria(L, S)
    e = (A - E)[:2] / S
    t0 = math.sinh(S / (2 * a))
    s = (ie - np.arange(ie)) * P.h                 # lo que va del borde del apoyo a cada nodo
    u = a * np.arcsinh(s / a - t0)                 # su lugar desde el medio, a lo largo de la cuerda
    z = E[2] - a * (math.cosh(S / (2 * a)) - np.cosh(u / a))
    X[:ie, :2] = E[:2] + (S / 2 + u)[:, None] * e
    X[:ie, 2] = z
    return X


# --------------------------------------------------------------------------
# Tensar la cumbrera y quitar el apoyo
# --------------------------------------------------------------------------
TENSION = 100.0       # N: la cumbrera tensa (la mano en la punta de lo simulado, hacia el árbol B)
VEL_TENSAR = 8.0      # d/s
QUITAR = 2.5          # s: lo que se mira la cuerda después de quitar el apoyo
PRUSIK_X = -260.0     # d: el prusik de la esquina del toldo en −x, sobre la cumbrera (el ojal 0)


def tensar(esc: Escena, x, solido: Arbol):
    """La mano tira de la punta de lo simulado hacia el árbol B, a VEL_TENSAR y con TENSION como
    mucho (`fisica.usar`): se lleva lo flojo, la gaza se ajusta al tronco y el nudo aguanta. Da el
    uso (un `Usado`)."""
    from .fisica.usar import TOMA_FIRME, Mano, usar
    mano = Mano(np.arange(TOMA_FIRME), esc.firme, VEL_TENSAR, TENSION, FLOJO_FIRME + 30.0)
    return usar(x, [mano], solido, maximo=8.0)


SOSTENER = 1.5        # la mano que sostiene la cumbrera mientras se quita el apoyo aguanta esto por
                      # la tensión, sin correrse


def quitar_apoyo(esc: Escena, x):
    """Se quita el apoyo: la mano de la cumbrera se queda donde está (aguanta hasta SOSTENER por la
    tensión), y la gaza queda contra el tronco, con el nudo colgando de ella. Da el uso.

    El uso parte de la cuerda quieta y toma su largo de reposo del de ahora (`fisica.usar`), así que
    la cumbrera olvida lo que la estiraban los 100 N: aguanta con lo que tira el nudo al colgar (unos
    15 N). Volver a tirarla hasta 100 N la estiraba otra vez, un 0,7 % en total."""
    from .fisica.usar import TOMA_FIRME, Mano, usar
    mano = Mano(np.arange(TOMA_FIRME), esc.firme, 0.0, SOSTENER * TENSION, 0.0)
    return usar(x, [mano], Arbol(apoyo=False), maximo=QUITAR)


def nodo_prusik(x, x_prusik: float = PRUSIK_X) -> int:
    """El nodo de la cumbrera (del firme, antes del nudo) más cerca de x = `x_prusik` con la
    cumbrera tensa: ahí va el prusik de la esquina del toldo en −x."""
    x = np.asarray(x, float)
    lejos = np.flatnonzero(x[:, 0] > x_prusik)
    if not len(lejos):
        raise TrazadoError("la cumbrera simulada no llega al prusik")
    tramo = np.arange(0, int(lejos[-1]) + 2)
    return int(tramo[np.argmin(np.abs(x[tramo, 0] - x_prusik))])


# --------------------------------------------------------------------------
# El toldo (nudos/fisica/tela.py)
# --------------------------------------------------------------------------
ARBOL_B = (344.0, 0.0)   # d: la cuerda quieta de T22c sigue de la punta de lo simulado hasta aquí
OJAL_Z = 1.2             # d: el ojal de una esquina de la cumbrera queda esto sobre el eje de la cuerda
ESQUINA_LADO = 240.0     # d: las manos llevan las esquinas de los lados hacia (0, ±240, 140)
ALTO_LADO = 140.0
FUERZA_LADO = 30.0       # N: y se detienen cuando la tela tira con esto
DOBLADO_Y = 40.0         # d: el toldo doblado espera en la tierra con el doblez en y = esto
ALTO_LLEVAR = 300.0      # d: las manos lo llevan a esta altura, por encima de la cumbrera
TIEMPOS_TOLDO = {"levantar": 3.0, "llevar": 1.5, "extender": 2.5, "bajar": 3.0, "tensar": 1.5}
VIENTO = (0.0, -1.0, 0.0)   # de dónde a dónde sopla: de +y a −y, de través al toldo
VIENTO_MAX = 12.0           # Pa: unas ráfagas de 4 a 5 m/s
VIENTO_SUBE = 3.0           # s
VIENTO_DURA = 6.0           # s


def _suave(x):
    x = min(max(float(x), 0.0), 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def _en_el_toldo(m, doblado: bool) -> np.ndarray:
    """Los vértices del toldo en el mundo: en rombo, con la diagonal del ojal 0 al 2 a lo largo de
    x (sobre la cumbrera) y el ojal 1 hacia −y. Doblado, la mitad del ojal 1 va sobre la otra, en
    la tierra, con el doblez en y = DOBLADO_Y."""
    from .fisica.tela import GROSOR, LADO
    c = LADO / 2
    u, v = m.P[:, 0] - c, m.P[:, 1] - c
    x, y = (u + v) / math.sqrt(2), (v - u) / math.sqrt(2)
    z = np.full(len(x), CUMBRERA_Z + OJAL_Z)
    if doblado:
        arriba = y < 0
        y = np.abs(y) + DOBLADO_Y
        z = np.where(arriba, 3 * GROSOR, GROSOR)
    return np.column_stack([x, y, z])


def _cumbrera(x, fila=None):
    """La cumbrera para la tela: la cuerda simulada y, de su punta hasta el árbol B, la cuerda quieta
    de T22c, recta, como cilindros; y con `fila` (los vértices del doblez del toldo), también como el
    riel en que se apoya esa fila (`tela.Riel`): el primer tramo de la cumbrera, del nudo a su punta,
    y la cuerda quieta."""
    from .fisica.tela import Cilindros, Riel
    x = np.asarray(x, float)
    p0 = x[0]
    fin = np.array([ARBOL_B[0], ARBOL_B[1], CUMBRERA_Z])
    L = float(np.linalg.norm(fin - p0))
    recta = p0 + np.linspace(0.0, 1.0, int(math.ceil(L / 0.25)) + 1)[:, None] * (fin - p0)
    out = [Cilindros(np.vstack([x, recta]))]
    if fila is not None:
        # El primer tramo de la cumbrera: del nodo 0 hacia el nudo, mientras x baja.
        k = int(np.argmax(np.diff(x[:, 0]) >= 0)) if np.any(np.diff(x[:, 0]) >= 0) else len(x) - 1
        tramo = x[:k + 1][::-1]
        out.append(Riel(fila, np.vstack([tramo, recta[1:]])))
    return out


def toldo(cuerda, prusik: int, f_colocar: int, f_viento: int, semilla: int = 3):
    """El toldo en cada cuadro de la cuerda (`cuerda`, la lista de cuadros de toda la escena), con
    su cumbrera: doblado en la tierra hasta el cuadro `f_colocar`; entonces las manos lo levantan
    por las puntas del doblez y por la punta del triángulo, lo llevan sobre la cumbrera, lo
    extienden (la mano del ojal 1 pasa su mitad por encima del doblez hacia −y), bajan las esquinas
    de la cumbrera a sus prusiks y las de los lados hacia (0, ±ESQUINA_LADO, ALTO_LADO), donde se
    detienen cuando la tela tira con FUERZA_LADO; ahí las cuerdas de los lados las dejan quietas.
    Desde el cuadro `f_viento`, unas ráfagas que suben de a poco. Da las posiciones de la tela en
    cada cuadro (la tela no mueve la cuerda) y los cuadros de cada fase."""
    from .fisica.atar import FPS
    from .fisica.tela import Pegada, Tela, Viento, malla, rafagas
    m = malla()
    oj = [o[0] for o in m.ojales()]
    X0 = _en_el_toldo(m, doblado=True)
    plano = _en_el_toldo(m, doblado=False)
    tela = Tela(m, X0)
    T = TIEMPOS_TOLDO
    t_fin = {}
    acc = 0.0
    for k, d in T.items():
        acc += d
        t_fin[k] = acc
    inicio = {k: t_fin[k] - T[k] for k in T}
    cuadro0 = lambda t: f_colocar + int(round(t * FPS))   # noqa: E731
    fin_colocar = cuadro0(t_fin["tensar"])

    def prusik_en(t):
        f = min(len(cuerda) - 1, cuadro0(t))
        return np.asarray(cuerda[f][prusik], float) + np.array([0.0, 0.0, OJAL_Z])

    # Las manos: lo que tiene cada una en cada momento (su meta).
    alto = np.array([0.0, 0.0, ALTO_LLEVAR])
    corre = np.array([0.0, -DOBLADO_Y, 0.0])
    puntas = {k: X0[oj[k]].copy() for k in range(4)}

    def mano(k):
        def meta(t):
            p = puntas[k].copy()
            subir = _suave((t - inicio["levantar"]) / T["levantar"])
            llevar = _suave((t - inicio["llevar"]) / T["llevar"])
            p = p + subir * (alto - np.array([0.0, 0.0, p[2]])) + llevar * corre
            if k == 1:
                # La mitad del ojal 1 pasa sobre el doblez, en un arco, hacia −y.
                a = math.pi * _suave((t - inicio["extender"]) / T["extender"])
                y0 = p[1]
                p = np.array([p[0], y0 * math.cos(a), p[2] + 0.5 * y0 * math.sin(a)])
            bajar = _suave((t - inicio["bajar"]) / T["bajar"])
            if bajar > 0:
                destino = {0: prusik_en(t), 2: np.array([plano[oj[2], 0], 0.0, CUMBRERA_Z + OJAL_Z]),
                           1: np.array([0.0, -ESQUINA_LADO, ALTO_LADO]), 3: np.array([0.0, ESQUINA_LADO, ALTO_LADO])}[k]
                p = p + bajar * (destino - p)
            return p
        return meta

    # La fila del doblez (la diagonal u = v del ojal 0 al 2) se apoya en la cumbrera desde que bajan.
    fila = np.array([m.vertice(i, i) for i in range(m.n)])
    f_bajar = cuadro0(inicio["bajar"])
    tela.pegadas = [Pegada(oj[0], mano(0)), Pegada(oj[2], mano(2)),
                    Pegada(oj[1], mano(1), FUERZA_LADO), Pegada(oj[3], mano(3), FUERZA_LADO)]
    pos = [X0.copy() for _ in range(min(f_colocar, len(cuerda)) + 1)]
    fijas = False
    for f in range(f_colocar + 1, len(cuerda)):
        if f >= fin_colocar and not fijas:
            # Las cuerdas de los lados dejan las esquinas donde quedaron.
            quietas = [tela.x[oj[1]].copy(), tela.x[oj[3]].copy()]
            tela.pegadas[2] = Pegada(oj[1], (lambda q: (lambda t: q))(quietas[0]))
            tela.pegadas[3] = Pegada(oj[3], (lambda q: (lambda t: q))(quietas[1]))
            tela.pegadas[0] = Pegada(oj[0], prusik_en)
            fijas = True
        if f == f_viento:
            t0 = tela.t
            tela.viento = Viento(np.array(VIENTO), rafagas(t0, VIENTO_SUBE, VIENTO_MAX, semilla))
        pos.append(tela.cuadro(_cumbrera(cuerda[f], fila if f >= f_bajar else None)))
    fases = {"colocar el toldo": (f_colocar, cuadro0(t_fin["bajar"])),
             "tensar el toldo": (cuadro0(t_fin["bajar"]), fin_colocar)}
    return m, pos, fases


# --------------------------------------------------------------------------
# La escena entera
# --------------------------------------------------------------------------
QUIETO_TOLDO = 0.5    # s: la cumbrera tensa, quieta, antes de que se coloque el toldo


@dataclass
class Practica:
    """«En la práctica» del as de guía con el motor, para T22b y T22c: la cuerda en cada cuadro (60
    por segundo), sus fases y fallas, las medidas, el tronco (`solido`), el toldo en cada cuadro
    (`deformables`, el formato acordado con T22b), el nodo del prusik de la esquina en −x y hacia
    dónde sigue la cumbrera desde el nodo 0 (la cuerda quieta de T22c, hasta el árbol B)."""
    X: list
    fases: dict
    fallas: list
    medidas: dict
    solido: Arbol
    deformables: dict
    prusik: int
    hacia: np.ndarray


def _juntar(X, fases, fallas, medidas):
    """Lo que agrega cada fase a la escena: sus cuadros (el primero es el último de antes)."""
    def agregar(nombre, cuadros, fallas_, medidas_):
        f0 = max(0, len(X) - 1)
        X.extend(list(cuadros) if not X else list(cuadros)[1:])
        fases[nombre] = (f0, len(X) - 1)
        fallas.extend(f"{nombre}: {f}" for f in fallas_)
        medidas[nombre] = medidas_
    return agregar


def atar_y_tensar(spec, modelo, aviso=print):
    """La primera parte de la escena: la cuerda se asienta colgando (sin verse), la punta rodea el
    tronco, los pasos de la ficha y la mano tensa la cumbrera. Da la escena, la cuerda en cada cuadro,
    sus fases, sus fallas y sus medidas."""
    import time
    sol = Arbol(apoyo=True)
    fichas, poses = fichas_arbol(spec, modelo)
    esc = Escena()
    esc.ancla = esc.ancla_de(poses[-1])
    P0, tr0 = rodear(poses[0], fichas)
    X, fases, fallas, medidas = [], {}, [], {}
    agregar = _juntar(X, fases, fallas, medidas)
    X.append(colgada(esc, P0))
    t = time.time()
    tramos = [tr0] + [_tramo_de(A, B) for A, B in zip(poses[:-1], poses[1:])]
    atados = atar_seguido(esc, tramos, poses, X[-1], sol)
    for a, B in zip(atados, poses):
        nombre = "rodear el tronco" if B.n == poses[0].n and a is atados[0] else f"paso {B.n}"
        if a is atados[0]:
            # Lo primero del tramo es la cuerda que se asienta colgando: no se ve.
            nc = tr0.fases["colgar"][1]
            fases["colgar"] = (0, nc)
            X.extend(a.X[1:nc + 1])
            agregar(nombre, a.X[nc:], a.fallas, a.medidas)
        else:
            agregar(nombre, a.X, a.fallas, a.medidas)
        aviso(f"  {nombre}: {len(a.X)} cuadros, {len(a.fallas)} fallas")
    aviso(f"  el atado: {time.time() - t:.0f} s")
    t = time.time()
    u = tensar(esc, X[-1], sol)
    agregar("tensar la cumbrera", u.X, u.fallas, u.medidas)
    aviso(f"  tensar la cumbrera: {u.medidas['termina']}, {u.medidas['fuerza_max']} N, {time.time() - t:.0f} s")
    return esc, X, fases, fallas, medidas


def colocar_el_toldo(esc: Escena, X, fases, fallas, medidas, aviso=print) -> Practica:
    """La segunda parte, desde la cumbrera tensa (el último cuadro de X): se coloca y se tensa el
    toldo, se quita el apoyo y sopla el viento. Agrega a X, `fases`, `fallas` y `medidas`."""
    import time

    from .fisica.atar import FPS
    from .fisica.calidad import largo as largo_de
    from .fisica.tela import deformable
    agregar = _juntar(X, fases, fallas, medidas)
    prusik = nodo_prusik(X[-1])
    f_colocar = len(X) - 1 + int(round(QUIETO_TOLDO * FPS))
    n_toldo = int(round((QUIETO_TOLDO + sum(TIEMPOS_TOLDO.values())) * FPS))
    X.extend([X[-1].copy() for _ in range(n_toldo)])
    t = time.time()
    q = quitar_apoyo(esc, X[-1])
    agregar("quitar el apoyo", q.X, q.fallas, q.medidas)
    aviso(f"  quitar el apoyo: {q.medidas['termina']}, {time.time() - t:.0f} s")
    f_viento = len(X) - 1
    X.extend([X[-1].copy() for _ in range(int(round(VIENTO_DURA * FPS)))])
    fases["viento"] = (f_viento, len(X) - 1)
    t = time.time()
    m, pos, fases_toldo = toldo(X, prusik, f_colocar, f_viento)
    fases.update(fases_toldo)
    aviso(f"  el toldo: {len(pos)} cuadros, {time.time() - t:.0f} s")
    L0 = largo_de(X[0])
    Ls = np.array([largo_de(y) for y in X]) / L0
    medidas["largo"] = (round(float(Ls.min()), 4), round(float(Ls.max()), 4))
    medidas["prusik"] = prusik
    medidas["nodos"] = len(X[0])
    if Ls.min() < 0.995 or Ls.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {Ls.min():.4f} a {Ls.max():.4f}; el máximo es ±0,5 %")
    return Practica(X, fases, fallas, medidas, Arbol(apoyo=False), {"toldo": deformable(m, pos)}, prusik,
                    np.asarray(esc.firme, float))


def en_el_arbol(spec, modelo, aviso=print) -> Practica:
    """El as de guía en el árbol A del comedor: la cuerda se asienta colgando del apoyo, la punta
    rodea el tronco, los pasos de la ficha, la mano tensa la cumbrera, se coloca y se tensa el toldo,
    se quita el apoyo y sopla el viento."""
    esc, X, fases, fallas, medidas = atar_y_tensar(spec, modelo, aviso)
    return colocar_el_toldo(esc, X, fases, fallas, medidas, aviso)


PRACTICAS = {"toldo": en_el_arbol}   # la escena de `video.aplicacion` → su «En la práctica»


def aplicacion(spec, modelo):
    """La aplicación del video de un nudo con el motor: su «En la práctica» (una `Practica`) si su
    escena la tiene (PRACTICAS), y si no, la de `animar.aplicacion` (una `Aplicacion`). Está acá y no
    en nudos/animar.py porque la huella del atado del video es la del cierre de animar.py: con esta
    escena adentro, cada cambio de ella volvía a atar todos los nudos del video."""
    from .animar import aplicacion as desde_el_apretado
    ap = spec.video.aplicacion if spec.video is not None else None
    if ap is not None and ap.escena in PRACTICAS:
        return PRACTICAS[ap.escena](spec, modelo)
    return desde_el_apretado(spec, modelo)


# ==========================================================================
# El amarre cuadrado: se arma la mesa de la cocina de T22c (`utileria.cocina`)
# ==========================================================================
# El motor ata un solo amarre, el de la pata explicada, como en el video de los pasos (T21d: la
# cuerda sale de la mano y el apretado es el tallado). En las otras siete juntas se repiten sus
# cuadros, más rápido, con la matriz de la junta: el mismo amarre, solo con giros. Los palos y los
# costados se mueven rígidos, como si los llevara una mano. Gabriel aprobó el diseño el 28 nov; el
# orden de las juntas y sus matrices son los de T22c (`utileria.matriz_junta`).
#
# Cómo se arma, sin que nada se atraviese:
# 1. El primer costado (pata-1, pata-2 y travesano-largo-1) está acostado como la cruz de la ficha,
#    con los pies donde quedan y las patas hacia +y; se ata la pata explicada (pata-1) y, rápido, la
#    otra; el costado se para girando sobre los pies (el travesaño queda afuera, en −y).
# 2. El segundo costado se ata acostado MESA_LADO_2 más allá en x, con sus dos amarres a la vez
#    (Gabriel, 29 nov), fuera de la mesa: acostado sobre
#    lo que va a ser la mesa chocaría con el primero, que ya está parado. Es la cruz de la ficha girada
#    medio giro (un giro, no un espejo), con las patas hacia −y; se para y corre hasta su lugar.
# 3. Los travesaños cortos suben de la tierra a su altura afuera de la mesa y entran de costado, por
#    debajo de los largos, y se atan sus dos juntas a la vez.
# 4. Las tablas del tablero, una tras otra, desde una pila; y las ollas y la taza, que bajan de fuera
#    del cuadro, también una tras otra, con la mesa cargada un momento al final.
RAPIDO = 6              # las juntas que siguen a la pata explicada se atan esto más rápido
PARARSE = 2.0           # s: un costado que se para
CORRER = 2.0            # s: el segundo costado, parado, hasta su lugar
LLEGAR = 1.5            # s: un palo que llega a su lugar
MESA_LADO_2 = 260.0     # d: el segundo costado se ata acostado esto más allá en x
TABLA = 0.8             # s: cada tabla
ENTRE_TABLAS = 0.25     # s: entre una tabla y la siguiente
SOBRE_MESA = 115.0      # d: las tablas y las ollas pasan a esta altura, sobre los travesaños largos
TABLAS_POR_CAPA = 8     # las tablas esperan en una pila de capas de esto
OLLA = 1.5              # s: cada cosa que se apoya en la mesa
ENTRE_OLLAS = 0.4       # s: entre una y la siguiente
OLLAS_ARRIBA = 150.0    # d: baja derecho desde esto por encima de su lugar
OLLAS_ESPERAN = 20000.0 # d: y hasta que le toca, espera lejos, arriba: ni ella ni su sombra se ven
QUIETO_MESA = 3.0       # s al final, con la mesa cargada


def _T(v) -> np.ndarray:
    M = np.eye(4)
    M[:3, 3] = v
    return M


def _Rx(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], float)


def _Rz(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)


def _girar_en_x(y0: float, a: float) -> np.ndarray:
    """El giro a alrededor de la recta paralela a x que pasa por (y0, z = 0)."""
    return _T((0.0, y0, 0.0)) @ _Rx(a) @ _T((0.0, -y0, 0.0))


def _camino(puntos, u: float) -> np.ndarray:
    """El punto a la parte u (de 0 a 1, con arranque y frenado suaves) de la polilínea `puntos`,
    a lo largo de su largo."""
    P = np.asarray(puntos, float)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = _suave(u) * l[-1]
    return np.array([np.interp(s, l, P[:, j]) for j in range(3)])


@dataclass
class Mesa:
    """La mesa que se arma, para T22b y T22c, a 60 cuadros por segundo: los cuadros del amarre de la
    pata explicada en el marco de la ficha (`X`, con `visible` en una plantilla: hasta dónde se ve la
    cuerda), cada junta con su matriz en cada cuadro de la escena y el cuadro del amarre que muestra
    (`atado`: −1 si todavía no se ata), el movimiento de cada objeto de la cocina (su matriz en cada
    cuadro, sobre su lugar en `utileria.cocina`: la identidad al final), las fases, las fallas y las
    medidas."""
    X: list
    visible: list | None
    juntas: list            # [{"nombre", "matriz": (F, 4, 4), "atado": (F,)}]
    movimientos: dict       # nombre → (F, 4, 4)
    fases: dict
    fallas: list
    medidas: dict
    cuadros: int


def atar_pata(spec, modelo) -> tuple[list, list | None, dict, list]:
    """El amarre de la pata explicada: los tramos del video de los pasos (`animar.animar` y el
    apretado), seguidos. Da sus cuadros, `visible`, las fases (los pasos) y las fallas."""
    from .animar import animar, animar_apretado
    tramos = animar(spec, modelo)
    final = animar_apretado(spec, modelo)
    if final is not None:
        tramos.append(final)
    return seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))


def seguidos(tramos, n_pasos: int, h: float) -> tuple[list, list | None, dict, list]:
    """Los tramos del video de los pasos (con el apretado al final), uno detrás del otro: sus
    cuadros, `visible`, las fases y las fallas."""
    X, visible, fases, fallas = [], [], {}, []
    hay_visible = any(getattr(t, "visible", None) is not None for t in tramos)
    for t in tramos:
        f0 = max(0, len(X) - 1)
        nuevos = list(t.X) if not X else list(t.X)[1:]
        X += [np.asarray(x, float) for x in nuevos]
        if hay_visible:
            v = getattr(t, "visible", None)
            v = [float((len(t.X[0]) - 1) * h)] * len(t.X) if v is None else list(v)
            visible += v if f0 == 0 and not visible else v[1:]
        fases[f"paso {t.n}" if t.n <= n_pasos else "apretar"] = (f0, len(X) - 1)
        fallas += [f"paso {t.n}: {f}" for f in t.fallas]
    return X, (visible if hay_visible else None), fases, fallas


def cosas_de_la_mesa(cocina) -> list[str]:
    """Las ollas y las tazas que van en la mesa, en el orden en que se apoyan: el de la cocina, y las
    grandes (de más de 30 cm) al final. Las de la repisa no están sobre la mesa."""
    x, y = np.abs([o.datos["a"][:2] for o in cocina.objetos if o.nombre.startswith("pata-")]).max(axis=0)
    cosas = [o for o in cocina.objetos if o.tipo in ("olla", "taza")
             and abs(o.datos["en"][0]) <= x and abs(o.datos["en"][1]) <= y]
    return [o.nombre for o in sorted(cosas, key=lambda o: 2 * o.datos["r"] * 0.8 > 30.0)]


def armar_mesa(spec, X, visible, fases_pata, fallas_pata) -> Mesa:
    """La mesa que se arma alrededor del amarre de la pata explicada (`atar_pata`)."""
    from .anfitrion import Cruz
    from .utileria import lugar, matriz_junta
    FPS = 60
    cocina = lugar("cocina")
    zb = Cruz(spec.anfitrion).zb
    patas = [(-69.0, -44.0), (69.0, -44.0), (-69.0, 44.0), (69.0, 44.0)]
    largo_h, corto_h = 87.5, 60.0
    # Las juntas, en el orden de T22c: de cada pata, la del largo y la del corto.
    juntas = []
    for k, (px, py) in enumerate(patas):
        largo = "travesano-largo-1" if py < 0 else "travesano-largo-2"
        corto = "travesano-corto-1" if px < 0 else "travesano-corto-2"
        juntas.append({"nombre": f"pata-{k + 1}+{largo}", "final": matriz_junta((px, py), largo_h, 0.0 if py < 0 else math.pi, zb),
                       "costado": 1 if py < 0 else 2})
        juntas.append({"nombre": f"pata-{k + 1}+{corto}", "final": matriz_junta((px, py), corto_h, math.pi / 2 if px > 0 else -math.pi / 2, zb),
                       "costado": None, "corto": corto})
    n_atar = len(X)
    n_rapido = int(math.ceil((n_atar - 1) / RAPIDO)) + 1

    # La línea de tiempo, en cuadros.
    t = {}
    f = n_atar - 1
    t["pata explicada"] = (0, f)
    t["la otra pata"] = (f, f + n_rapido - 1); f = t["la otra pata"][1]
    t["parar el costado"] = (f, f + int(round(PARARSE * FPS))); f = t["parar el costado"][1]
    # Los dos amarres de un mismo palo se atan a la vez (Gabriel, 29 nov): los del segundo costado y
    # los de cada travesaño corto.
    t["el otro costado"] = (f, f + n_rapido - 1); f = t["el otro costado"][1]
    t["parar el otro costado"] = (f, f + int(round((PARARSE + CORRER) * FPS))); f = t["parar el otro costado"][1]
    llegar = int(round(LLEGAR * FPS))
    t["travesano-corto-1"] = (f, f + llegar + n_rapido - 1); f = t["travesano-corto-1"][1]
    t["travesano-corto-2"] = (f, f + llegar + n_rapido - 1); f = t["travesano-corto-2"][1]
    tablas = sorted(o.nombre for o in cocina.objetos if o.nombre.startswith("tablero-"))
    tablas.sort(key=lambda n: int(n.split("-")[1]))
    paso_tabla, una = int(round(ENTRE_TABLAS * FPS)), int(round(TABLA * FPS))
    t["tablero"] = (f, f + paso_tabla * (len(tablas) - 1) + una); f = t["tablero"][1]
    # Lo que se apoya en la mesa, una cosa tras otra: cada una con su fase, dentro de «ollas».
    ollas = cosas_de_la_mesa(cocina)
    una_olla, entre_ollas = int(round(OLLA * FPS)), int(round(ENTRE_OLLAS * FPS))
    t["ollas"] = (f, f + len(ollas) * una_olla + max(0, len(ollas) - 1) * entre_ollas)
    for nombre in ollas:
        t[nombre] = (f, f + una_olla)
        f += una_olla + entre_ollas
    f = t["ollas"][1]
    F = f + int(round(QUIETO_MESA * FPS)) + 1

    def u_en(fr, a, b):
        return float(np.clip((fr - a) / max(b - a, 1), 0.0, 1.0))

    # Los costados: el primero se para girando sobre sus pies; el segundo, acostado MESA_LADO_2 más
    # allá, se para y corre a su lugar.
    y1, y2 = -44.0 + zb, 44.0 - zb
    a1, b1 = t["parar el costado"]
    a2, b2 = t["parar el otro costado"]
    m2 = a2 + int(round(PARARSE * FPS))

    def costado(c, fr):
        if c == 1:
            return _girar_en_x(y1, -math.pi / 2 * (1 - _suave(u_en(fr, a1, b1))))
        giro = _girar_en_x(y2, math.pi / 2 * (1 - _suave(u_en(fr, a2, m2))))
        return _T((MESA_LADO_2 * (1 - _suave(u_en(fr, m2, b2))), 0.0, 0.0)) @ giro

    mov = {}
    cuadros = range(F)
    for nombre, c in (("pata-1", 1), ("pata-2", 1), ("travesano-largo-1", 1),
                      ("pata-3", 2), ("pata-4", 2), ("travesano-largo-2", 2)):
        mov[nombre] = np.array([costado(c, fr) for fr in cuadros])

    # Los travesaños cortos: de la tierra, afuera de la mesa, suben a su altura y entran de costado.
    def llega(fin, puntos, a, b):
        fin = np.asarray(fin, float)
        out = np.empty((F, 4, 4))
        for fr in cuadros:
            out[fr] = _T(_camino(puntos, u_en(fr, a, b)) - fin)
        return out

    r = Cruz(spec.anfitrion).radio
    for k, (nombre, s) in enumerate((("travesano-corto-1", -1.0), ("travesano-corto-2", 1.0))):
        o = cocina.objeto(nombre)
        fin = (np.asarray(o.datos["a"]) + np.asarray(o.datos["b"])) / 2
        x_fuera = s * 150.0
        y0 = 0.0 if s < 0 else -200.0      # el segundo espera lejos del camino del otro costado
        puntos = [(x_fuera, y0, r), (x_fuera, y0, corto_h), (x_fuera, fin[1], corto_h), tuple(fin)]
        a, _ = t[nombre]
        mov[nombre] = llega(fin, puntos, a, a + llegar)
    # Las tablas: de una pila en la tierra, delante de la mesa (TABLAS_POR_CAPA por capa), por
    # encima de los travesaños largos; se llevan de arriba abajo.
    pila = np.array([0.0, -190.0, 0.0])
    for j, nombre in enumerate(tablas):
        o = cocina.objeto(nombre)
        fin = (np.asarray(o.datos["a"]) + np.asarray(o.datos["b"])) / 2
        rt = float(o.datos["r"])
        capa, col = divmod(len(tablas) - 1 - j, TABLAS_POR_CAPA)
        en_pila = pila + np.array([(col - (TABLAS_POR_CAPA - 1) / 2) * (2 * rt + 0.3), 0.0, rt + 2 * rt * capa])
        a = t["tablero"][0] + paso_tabla * j
        puntos = [tuple(en_pila), (en_pila[0], en_pila[1], SOBRE_MESA), (fin[0], fin[1], SOBRE_MESA), tuple(fin)]
        mov[nombre] = llega(fin, puntos, a, a + una)
    # Las ollas y la taza: bajan derecho, de fuera del cuadro a su lugar en la mesa.
    for nombre in ollas:
        fin = np.asarray(cocina.objeto(nombre).datos["en"], float)
        a, b = t[nombre]
        mov[nombre] = llega(fin, [tuple(fin + (0.0, 0.0, OLLAS_ARRIBA)), tuple(fin)], a, b)
        mov[nombre][:a, 2, 3] = OLLAS_ESPERAN

    # Las juntas: su matriz en cada cuadro y el cuadro del amarre que muestra.
    orden = {0: t["pata explicada"][0], 2: t["la otra pata"][0],
             4: t["el otro costado"][0], 6: t["el otro costado"][0],
             1: t["travesano-corto-1"][0] + llegar, 5: t["travesano-corto-1"][0] + llegar,
             3: t["travesano-corto-2"][0] + llegar, 7: t["travesano-corto-2"][0] + llegar}
    out_juntas = []
    for k, j in enumerate(juntas):
        if j["costado"] is not None:
            M = np.array([costado(j["costado"], fr) @ j["final"] for fr in cuadros])
        else:
            M = np.repeat(j["final"][None], F, axis=0)
        f0 = orden[k]
        vel = 1 if k == 0 else RAPIDO
        atado = np.array([-1 if fr < f0 else min(n_atar - 1, (fr - f0) * vel) for fr in cuadros], np.int32)
        out_juntas.append({"nombre": j["nombre"], "matriz": M, "atado": atado})
    fases = {k: v for k, v in t.items()}
    medidas = {"cuadros": F, "segundos": round(F / FPS, 2), "cuadros_amarre": n_atar,
               "pasos_amarre": dict(fases_pata)}
    fallas = list(fallas_pata)
    for (a, b), (fr, d) in choques_de_mesa(mov, F, cocina).items():
        fallas.append(f"{a} y {b} se atraviesan desde el cuadro {fr} ({d} d)")
    return Mesa(X, visible, out_juntas, mov, fases, fallas, medidas, F)


def _segmentos(p1, q1, p2, q2):
    """La distancia entre los segmentos p1q1 y p2q2 (arreglos (n, 3)), vectorizada."""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a = np.einsum("ij,ij->i", d1, d1); e = np.einsum("ij,ij->i", d2, d2)
    f = np.einsum("ij,ij->i", d2, r); c = np.einsum("ij,ij->i", d1, r); b = np.einsum("ij,ij->i", d1, d2)
    den = a * e - b * b
    s = np.where(den > 1e-12, np.clip((b * f - c * e) / np.maximum(den, 1e-12), 0, 1), 0.0)
    t = np.clip((b * s + f) / np.maximum(e, 1e-12), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-12), 0, 1)
    return np.linalg.norm(p1 + d1 * s[:, None] - p2 - d2 * t[:, None], axis=1)


def choques_de_mesa(movimientos: dict, cuadros: int, cocina, cada: int = 2, holgura: float = 0.05) -> dict:
    """Los pares de objetos de la cocina que se atraviesan en algún cuadro de la mesa que se arma, con
    el primer cuadro y lo más que entran: los palos son cápsulas (cilindros de puntas redondas), y las
    ollas y la taza, cilindros parados de fondo plano. Se mira cada `cada` cuadros."""
    nombres = sorted(movimientos)
    geo = []
    for n in nombres:
        o = cocina.objeto(n)
        if o.tipo == "palo":
            geo.append(("palo", np.asarray(o.datos["a"], float), np.asarray(o.datos["b"], float), float(o.datos["r"])))
        else:
            en = np.asarray(o.datos["en"], float)
            geo.append(("olla", en, en + np.array([0, 0, o.datos.get("alto", 6.0)]), float(o.datos["r"])))
    out = {}
    I, J = np.triu_indices(len(nombres), 1)
    tipo = np.array([g[0] for g in geo])
    R = np.array([g[3] for g in geo])
    for f in range(0, cuadros, cada):
        P = np.array([movimientos[n][f][:3, :3] @ g[1] + movimientos[n][f][:3, 3] for n, g in zip(nombres, geo)])
        Q = np.array([movimientos[n][f][:3, :3] @ g[2] + movimientos[n][f][:3, 3] for n, g in zip(nombres, geo)])
        d = _segmentos(P[I], Q[I], P[J], Q[J])
        malo = d < R[I] + R[J] - holgura
        for k in np.flatnonzero(malo):
            i, j = I[k], J[k]
            if "olla" in (tipo[i], tipo[j]):
                # Un cilindro parado de fondo plano: choca si las alturas se cruzan y, de lado, se acercan.
                o, x = (i, j) if tipo[i] == "olla" else (j, i)
                z0, z1 = P[o][2], Q[o][2]
                lo, hi = min(P[x][2], Q[x][2]) - R[x], max(P[x][2], Q[x][2]) + R[x]
                if hi <= z0 + holgura or lo >= z1 - holgura:
                    continue
                pa, pb = P[o].copy(), Q[o].copy()
                pa[2] = pb[2] = 0.0
                qa, qb = P[x].copy(), Q[x].copy()
                qa[2] = qb[2] = 0.0
                if _segmentos(pa[None], pb[None], qa[None], qb[None])[0] >= R[i] + R[j] - holgura:
                    continue
            par = (nombres[i], nombres[j])
            if par not in out:
                out[par] = (f, round(float(R[i] + R[j] - d[k]), 2))
    return out


def mesa_de_campamento(spec, modelo, aviso=print) -> Mesa:
    """La mesa del amarre cuadrado: el amarre de la pata explicada con el motor y la mesa que se
    arma alrededor de él."""
    import time
    t = time.time()
    X, visible, fases, fallas = atar_pata(spec, modelo)
    aviso(f"  la pata explicada: {len(X)} cuadros, {len(fallas)} fallas, {time.time() - t:.0f} s")
    return armar_mesa(spec, X, visible, fases, fallas)


PRACTICAS["mesa-de-campamento"] = mesa_de_campamento
