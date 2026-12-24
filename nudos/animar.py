"""La animación entre pasos (T17): la guía que sigue el motor al atar.

Entre la pose de un paso de la ficha (A) y la del siguiente (B), la guía dice cuadro a cuadro
dónde va cada nodo, sin física. La planea esto, y el motor la sigue (`nudos/fisica/atar.py`):

- **Alinear** (`alinear`): lo que no cambia al comienzo de la cuerda se alinea desde el firme, y
  lo que no cambia al final, desde la punta. Si el final coincide (la gaza pequeña del as de
  guía se forma en el medio), la cuerda que falta entra por el extremo del firme («firme»); si
  no, la mano da cuerda o la recoge en el chicote («punta»).
- **Los movimientos**, en este orden: recoger lo que el paso siguiente vuelve a trazar,
  acomodar lo que solo cambia de forma (en línea recta, de A a B) y enhebrar la cuerda nueva
  (la mano lleva la punta por el camino de B y cada nodo nuevo sale de ella).
- **Las alturas** (`alturas`, en un nudo libre): en cada cuadro se buscan los cruces de la guía
  vista desde arriba, y el tramo que va encima sube sobre el otro con una holgura: el de B si el
  cruce está en B, el de A si solo está en A, y el que más se mueve si aparece y desaparece. Si
  un cruce de A sigue en B con el encima al revés, la cuerda tendría que atravesarse: la guía
  falla. Cuando la cuerda nueva pasa por debajo de un tramo, sube el tramo: es la mano que lo
  levanta.
- **En una plantilla**, B ya trae sus alturas sobre los palos: la guía no las toca, y lo atado
  lleva la tensión de atado (`tensiones_de_amarre`) mientras avanza la mano.

Los tiempos (la mano a VEL, más lenta cerca de los cruces) salen en cuadros de 1/FPS s.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .cruces import encontrar_cruces
from .fisica.atar import FPS, RESORTE, VISCOSIDAD as VISCOSIDAD_GUIA, CuadroGuia
from .fisica.varilla import Varilla
from .libre import TrazadoError, _suave

VEL = 5.0             # d/s: la mano
VEL_CRUCE = 2.5       # d/s: a menos de CERCA_CRUCE de un cruce de la cuerda nueva
CERCA_CRUCE = 2.0
VEL_RAPIDA = 10.0     # d/s: en una plantilla, después de los primeros LENTO d de cuerda nueva.
# Con más, la mano daría más de un nodo por cuadro, y los nodos nuevos se amontonaban en
# la punta hasta doblar la cuerda (medido en el amarre a 30 d/s).
LENTO = 10.0
ARRANQUE = 0.3        # s: lo que tarda la mano en llegar a su velocidad y en frenar
ALINEAR = 0.5         # d: dos nodos a menos de esto están en el mismo lugar
SUFIJO_FIRME = 10.0   # d: con tanto final igual, la cuerda entra por el firme
HOLGURA = 1.0         # d: la cuerda que cruza pasa esto por encima de la otra
ALTO_MANO = 1.0       # d: la mano lleva la punta así de levantada
DETRAS_MANO = 3.0     # d: lo que la cuerda tarda en apoyarse detrás de la mano
ANTES_CRUCE = 4.0     # d: el tramo de encima sube antes de que llegue la punta
DESPUES_CRUCE = 3.0
ACOMODAR_MIN = 0.5    # s
MARGEN_MANO = 0.5     # d: en una plantilla, la mano va así de afuera de la madera
LIBRE_MANO = 1.1      # d: sin acercarse más que esto a la cuerda que ya está
VECINOS_MANO = 2.0    # d: lo que hay detrás de la mano a lo largo de la cuerda no cuenta
ANTICIPA = 15         # cuadros: un cruce nuevo se prepara antes de aparecer
RAMPA = 1.5           # d: lo que tarda en subir o bajar un tramo, a lo largo de la cuerda
RADIO_GUIA = 1.5      # d: en un nudo libre, la cuerda no sigue a la guía en curvas más cerradas
                      # (T18; el lazo más chico de las fichas, la gaza pequeña, mide 1,55)


@dataclass
class Tramo:
    """La guía de un paso al siguiente (n es el paso de destino)."""
    n: int
    modo: str                  # «punta» o «firme»
    x0: np.ndarray             # de dónde parte la cuerda (A, o A con el firme alargado)
    B: np.ndarray
    guia: list[CuadroGuia]
    fases: dict = field(default_factory=dict)   # nombre → (primer cuadro, último)
    visible: list | None = None   # en una plantilla (T21d), dónde sale la cuerda de la mano (σ)


# --------------------------------------------------------------------------
# Alinear
# --------------------------------------------------------------------------
def alinear(A, B, r: int):
    """El modo y, en «punta», el primer nodo r1 ≥ r de B que no coincide con A (lo que se
    recoge y se vuelve a dar); en «firme», cuántos nodos entran por el firme."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    n = min(len(A), len(B))
    cola = np.linalg.norm(A[::-1][:n] - B[::-1][:n], axis=1) > ALINEAR
    q = int(np.argmax(cola)) if cola.any() else n
    h = float(np.mean(np.linalg.norm(np.diff(B, axis=0), axis=1)))
    if q * h >= SUFIJO_FIRME and len(B) >= len(A):
        return "firme", len(B) - len(A)
    r1 = max(1, min(r, len(A)))
    while r1 < min(len(A), len(B)) and np.linalg.norm(A[r1] - B[r1]) <= ALINEAR:
        r1 += 1
    return "punta", r1


def _en(X, h, s) -> np.ndarray:
    """El punto de la cuerda X en la posición s a lo largo de ella, contada en nodos (s/h): el
    nodo i está en i·h, aunque sus tramos no midan justo h (la cuerda asentada, elevada)."""
    u = float(np.clip(s / h, 0.0, len(X) - 1))
    i = int(min(math.floor(u), len(X) - 2))
    t = u - i
    return X[i] + t * (X[i + 1] - X[i])


# --------------------------------------------------------------------------
# Las alturas
# --------------------------------------------------------------------------
def _referencia(X, h, desplazar: int = 0):
    """Los cruces de una pose vista desde arriba: (sa, sb, la primera encima), con las
    posiciones corridas `desplazar` nodos (A en el modo «firme»)."""
    s = np.arange(len(X)) * h
    out = []
    for c in encontrar_cruces(X, h):
        za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
        out.append((c.sa + desplazar * h, c.sb + desplazar * h, bool(za > zb)))
    return out


def _buscar(refs, sa, sb, tol=1.5):
    for ra, rb, enc in refs:
        if abs(ra - sa) < tol and abs(rb - sb) < tol:
            return enc
    return None


# --------------------------------------------------------------------------
# Los tiempos
# --------------------------------------------------------------------------
def _recorrido(s0, s1, velocidad) -> np.ndarray:
    """Las posiciones de la mano en cada cuadro al ir de s0 a s1 (a lo largo de su camino),
    con la velocidad `velocidad(s)` en d/s, arrancando y frenando en ARRANQUE s."""
    if abs(s1 - s0) < 1e-9:
        return np.array([s1])
    ss = np.linspace(s0, s1, max(2, int(abs(s1 - s0) / 0.01)))
    v = np.array([velocidad(x) for x in ss])
    dt = np.abs(np.diff(ss)) / ((v[:-1] + v[1:]) / 2)
    t = np.concatenate([[0.0], np.cumsum(dt)])
    T = t[-1]
    # Arranque y frenado: el tiempo se estira cerca de las puntas.
    a = min(ARRANQUE, T / 3)
    if a > 0:
        T2 = T + 2 * a
        tt = np.linspace(0.0, T2, max(2, int(round(T2 * FPS)) + 1))
        # u(tt) en [0, T]: la posición en el tiempo sin arranque, con una curva suave.
        u = np.empty_like(tt)
        for k, x in enumerate(tt):
            if x < 2 * a:
                u[k] = x * x / (4 * a)
            elif x > T2 - 2 * a:
                y = T2 - x
                u[k] = T - y * y / (4 * a)
            else:
                u[k] = x - a
        return np.interp(u, t, ss)
    return np.array([s0, s1])


def _radios(P) -> np.ndarray:
    """El radio de curvatura en cada nodo interior de P (N, 2): el largo medio de sus dos
    tramos sobre el ángulo que gira la cuerda en él."""
    d1, d2 = P[1:-1] - P[:-2], P[2:] - P[1:-1]
    l1, l2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1)
    cruz = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    punto = (d1 * d2).sum(axis=1)
    giro = np.abs(np.arctan2(cruz, punto))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(giro > 1e-9, (l1 + l2) / 2 / np.maximum(giro, 1e-12), np.inf)


def radio_minimo(X, mov=None) -> float:
    """El radio de curvatura más chico de la cuerda vista desde arriba (en los nodos que se
    mueven, si se da `mov`)."""
    R = _radios(np.asarray(X, float)[:, :2])
    if mov is not None:
        R = R[np.asarray(mov)[1:-1] > 0.05]
    return float(R.min()) if len(R) else math.inf


def _suave_t(n: int) -> np.ndarray:
    u = np.linspace(0, 1, n)
    return u * u * (3 - 2 * u)


# --------------------------------------------------------------------------
# La guía
# --------------------------------------------------------------------------
def tramo(n, A, B, h, resaltado, plantilla=None, solido=None) -> Tramo:
    """La guía del paso n − 1 (A) al paso n (B). `resaltado` es el del paso n (a lo largo de
    la cuerda). `plantilla`, en un nudo de plantilla, es una función (N, hasta) → tensión de
    atado por tramo (N,); sin ella, el nudo es libre y la guía planea las alturas."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    r = int(round(resaltado[0] / h)) if resaltado else 0
    modo, valor = alinear(A, B, r)
    libre = plantilla is None
    if modo == "firme":
        return _tramo_firme(n, A, B, h, valor, libre)
    return _tramo_punta(n, A, B, h, valor, plantilla, solido)


def _cuadro(G, h, manos, plantilla=None, hasta=None, ultimo=None, cambio=0, recoge=False):
    N = len(G)
    largos = np.full(N - 1, float(h))
    if ultimo is not None:
        largos[-1] = ultimo
    k = np.full(N, RESORTE)
    curvatura = Varilla.curvatura_de(G)
    if plantilla is not None:
        from .fisica.asentar import material_de
        T = plantilla(N, hasta)[:N - 1]
        largos = largos / (1 + T / material_de(1.0).EA)
    else:
        k, curvatura = _aflojar(G, h, k, curvatura)
    return CuadroGuia(G=G, k=k, manos=np.asarray(manos, int), largos=largos,
                      curvatura=curvatura, cambio=cambio, recoge=recoge)


def _aflojar(G, h, k, curvatura):
    """Donde la guía, vista desde arriba, dobla más cerrado que RADIO_GUIA, la cuerda no la
    sigue: el resorte hacia la guía se afloja y la memoria no pide más curva que esa (T18). Al
    formar un lazo en medio de la cuerda, la recta de A a B pasa por una cúspide (la cuerda
    doblada sobre sí misma); el motor no puede doblarla así, se cargaba y la soltaba de golpe:
    la gaza pequeña del as de guía saltaba 0,6 d en un cuadro (T17)."""
    R = _radios(np.asarray(G, float)[:, :2])
    f = np.clip(R / RADIO_GUIA, 0.0, 1.0) ** 2
    # La cúspide afloja también a sus vecinos, a 1,5 d a cada lado.
    w = max(1, int(round(1.5 / h)))
    f = np.minimum.reduce([np.roll(np.pad(f, w, mode="edge"), j)[w:-w] for j in range(-w, w + 1)])
    k = k.copy()
    k[1:-1] *= f
    tope = 2 * math.tan(h / (2 * RADIO_GUIA))
    norma = np.linalg.norm(curvatura, axis=1)
    escala = np.where(norma > tope, tope / np.maximum(norma, 1e-12), 1.0)
    return k, curvatura * escala[:, None]


@dataclass
class _Borrador:
    """Un cuadro de la guía antes de sus alturas. G puede llevar nodos de más: los que la guía
    mira más allá de la mano. Solo quedan los primeros `n`."""
    G: np.ndarray
    n: int
    manos: list
    hasta: float
    ultimo: float | None = None
    cambio: int = 0
    mov: np.ndarray | None = None      # cuánto se mueve cada nodo: decide los cruces nuevos
    holgura: object = None             # (sa, sb) → (holgura, peso)
    exacto: np.ndarray | None = None   # el cuadro es exactamente esto (A al empezar, B al final)
    recoge: bool = False               # la mano recoge cuerda


def _rampa(x) -> float:
    return float(_suave(np.clip(x, 0.0, 1.0)))


def _seguir_cruces(borradores, h, refs_A, refs_B, libre, salto: float = 1.0, nacidos=None,
                   breves: int = 0):
    """Los cruces de la guía vista desde arriba en cada cuadro, seguidos de un cuadro al
    siguiente (si se corren menos de `salto` a lo largo de las dos cuerdas), con su encima
    decidido para toda su vida: el de B si el cruce llega hasta el final, el de A si está desde
    el principio, el del tramo que más se mueve si no. Un cruce de A que llega a B con el encima
    al revés es una TrazadoError. Da, por cuadro, la lista de (sa, sb, seno, primera encima).
    En la lista `nacidos`, si se da, deja los que nacen en medio del tramo: (cuadro, sa, sb,
    primera encima). Un cruce que nace y muere en medio del tramo en `breves` cuadros o menos es
    un roce (dos cuerdas que se tocan vistas desde arriba justo donde nace un par) y no cuenta."""
    por_cuadro = [encontrar_cruces(b.G, h) if libre else [] for b in borradores]
    pistas = []          # [primer cuadro, último cuadro, [(cuadro, k)], (sa, sb) del último]
    activas = []
    for f, cruces in enumerate(por_cuadro):
        nuevas = []
        libres = list(range(len(activas)))
        for k, c in enumerate(cruces):
            mejor, dmin = None, salto
            for j in libres:
                ta, tb = activas[j][3]
                d = abs(c.sa - ta) + abs(c.sb - tb)
                if d < dmin:
                    mejor, dmin = j, d
            if mejor is None:
                p = [f, f, [(f, k)], (c.sa, c.sb)]
                pistas.append(p)
            else:
                libres.remove(mejor)
                p = activas[mejor]
                p[1], p[3] = f, (c.sa, c.sb)
                p[2].append((f, k))
            nuevas.append(p)
        activas = nuevas
    ultimo = len(borradores) - 1
    enc = {}
    extra = [[] for _ in borradores]
    fuera = set()
    for f0, f1, ocur, _ in pistas:
        if 0 < f0 and f1 < ultimo and f1 - f0 < breves:
            fuera.update(ocur)
            continue
        c0 = por_cuadro[f0][ocur[0][1]]
        c1 = por_cuadro[f1][ocur[-1][1]]
        e_b = _buscar(refs_B, c1.sa, c1.sb) if f1 == ultimo else None
        e_a = _buscar(refs_A, c0.sa, c0.sb) if f0 == 0 else None
        if e_a is not None and e_b is not None and e_a != e_b:
            raise TrazadoError(
                f"el cruce de {c1.sa:.1f} y {c1.sb:.1f} d a lo largo de la cuerda está al revés en "
                "los dos pasos: atarlo pide que la cuerda se atraviese")
        e = e_b if e_b is not None else e_a
        if e is None:
            mov = borradores[f0].mov
            s = np.arange(len(mov)) * h
            e = bool(np.interp(c0.sa, s, mov) >= np.interp(c0.sb, s, mov))
        for f, k in ocur:
            enc[(f, k)] = e
        if nacidos is not None and f0 > 0:
            nacidos.append((f0, c0.sa, c0.sb, e))
        # Un cruce que aparece en medio del tramo se prepara antes: el tramo de encima sube
        # durante ANTICIPA cuadros antes de que los dos se toquen vistos desde arriba, y uno
        # que desaparece baja después. Si no, el tramo saltaría de golpe.
        if f0 > 0:
            for f in range(max(0, f0 - ANTICIPA), f0):
                extra[f].append((c0.sa, c0.sb, c0.seno, e, (f - f0 + ANTICIPA) / ANTICIPA))
        if f1 < ultimo:
            for f in range(f1 + 1, min(ultimo, f1 + ANTICIPA) + 1):
                extra[f].append((c1.sa, c1.sb, c1.seno, e, (f1 + ANTICIPA - f) / ANTICIPA))
    return [[(c.sa, c.sb, c.seno, enc[(f, k)], 1.0) for k, c in enumerate(cr) if (f, k) not in fuera]
            + extra[f]
            for f, cr in enumerate(por_cuadro)]


def alturas(G, h, cruces, holgura=None) -> np.ndarray:
    """La altura de la guía G (N, 3): la suya, con el tramo de encima de cada cruce (sa, sb,
    seno, primera encima, peso) subido sobre el otro, con la holgura y por el peso que diga
    `holgura(sa, sb)`. El peso deja subir de a poco un tramo cuando un cruce aparece."""
    z = G[:, 2].copy()
    if not cruces:
        return z
    s = np.arange(len(G)) * h
    plan = []
    for sa, sb, seno, enc, w in cruces:
        so, su = (sa, sb) if enc else (sb, sa)
        hol, peso = holgura(sa, sb) if holgura is not None else (0.0, 1.0)
        peso *= _rampa(w)
        if peso > 0:
            plan.append((so, su, seno, hol, peso))
    for _ in range(4):
        for so, su, seno, hol, peso in plan:
            sube = peso * (np.interp(su, s, z) + 1.0 + hol - np.interp(so, s, z))
            if sube <= 1e-9:
                continue
            # El ancho de la subida no llega al tramo de abajo: en un lazo que se cierra, las
            # dos pasadas están cerca a lo largo de la cuerda y subirían juntas.
            w = min(float(np.clip(2.6 / max(seno, 0.25), 2.6, 5.0)) + hol, abs(so - su) / 2)
            b = _suave((1.0 - np.abs(s - so) / w) / 0.65)
            z = z + sube * b
    return z


def _terminar(borradores, h, refs_A, refs_B, plantilla) -> list[CuadroGuia]:
    libre = plantilla is None
    cruces = _seguir_cruces(borradores, h, refs_A, refs_B, libre)
    guia = []
    for b, cr in zip(borradores, cruces):
        G = b.G.copy()
        if libre:
            G[:, 2] = alturas(G, h, cr, b.holgura)
        G = G[:b.n]
        if b.exacto is not None:
            G = b.exacto.copy()
        guia.append(_cuadro(G, h, b.manos, plantilla, b.hasta, b.ultimo, b.cambio, b.recoge))
    return guia


def _tramo_firme(n, A, B, h, delta, libre) -> Tramo:
    """La cuerda entra por el firme: A alargada detrás de su primer nodo, y cada nodo de B va
    en línea recta desde su lugar en A (corrido delta nodos)."""
    d = A[0] - A[1]
    d = d / np.linalg.norm(d)
    ext = np.array([A[0] + d * h * (delta - i) for i in range(delta)]).reshape(-1, 3)
    S = np.vstack([ext, A])
    mov = np.linalg.norm(B - S, axis=1)
    nf = max(int(round(max(ACOMODAR_MIN, float(mov.max()) / VEL) * FPS)), 2)
    refs_A, refs_B = _referencia(A, h, delta), _referencia(B, h)
    borr = []
    for u in _suave_t(nf + 1):
        env = math.sin(math.pi * u)
        borr.append(_Borrador(S + u * (B - S), len(B), [0, len(B) - 1], (len(B) - 1) * h,
                              mov=mov, holgura=lambda a, b, env=env: (HOLGURA * env, 1.0),
                              exacto=B if u == 1.0 else (S if u == 0.0 else None)))
    plantilla = None if libre else (lambda N, s: np.zeros(N))
    guia = _terminar(borr, h, refs_A, refs_B, plantilla)
    return Tramo(n, "firme", S, B, guia, {"acomodar": (0, nf)})


def _afuera(solido, P) -> np.ndarray:
    """MARGEN_MANO hacia afuera de la madera desde el punto P, si está junto a un palo de la
    cruz (a menos de un diámetro de cuerda de su superficie); si no, nada. Así la mano que da
    vueltas no se arrastra sobre la cuerda que ya está en el palo."""
    if solido is None or not hasattr(solido, "zb"):
        return np.zeros(3)
    out = np.zeros(3)
    for eje, zc in ((1, solido.zb), (0, solido.zt)):
        otro = 1 - eje
        d = np.array([0.0, 0.0, P[2] - zc])
        d[otro] = P[otro]
        r = float(np.linalg.norm(d))
        if r < solido.radio + 1.5 and abs(P[eje]) < solido.largo / 2:
            out = d / max(r, 1e-9) * MARGEN_MANO
    return out


def _afuera_libre(solido, B, h, s, mm) -> np.ndarray:
    """`_afuera`, pero solo hasta donde la mano no se acerca a la cuerda que ya está (los
    nodos de B detrás de ella) a menos de LIBRE_MANO: entre los dos palos, los ahorcados pasan
    justos, y afuera de la madera está la vuelta de al lado."""
    P = _en(B, h, s)
    off = _afuera(solido, P)
    if not off.any():
        return off
    detras = B[:max(0, mm - int(VECINOS_MANO / h))]
    if not len(detras):
        return off
    for f in (1.0, 0.5, 0.25):
        if np.min(np.linalg.norm(detras - (P + f * off), axis=1)) >= LIBRE_MANO:
            return f * off
    return np.zeros(3)


def _tramo_punta(n, A, B, h, r1, plantilla, solido=None) -> Tramo:
    libre = plantilla is None
    borr: list[_Borrador] = []
    fases = {}
    refs_A, refs_B = _referencia(A, h), _referencia(B, h)
    nuevos = [c for c in refs_B if max(c[0], c[1]) >= (r1 - 1) * h]

    def nodos(s):
        return int(math.floor(s / h + 0.5)) + 1

    def con_mano(G, s_mano, lift, mano):
        """Sube la punta (el nodo `mano`, en la posición s_mano) y lo que va detrás de ella,
        ALTO_MANO por `lift`. En una plantilla, no: la cuerda va pegada a la madera y a las
        vueltas que ya están, y subirla la empuja contra ellas; ahí la mano va hacia afuera
        de la madera (`_afuera`)."""
        if lift <= 0 or not libre:
            return G
        arco = np.arange(len(G)) * h
        arco[mano] = s_mano
        arco[mano + 1:] = np.inf
        dist = (s_mano - arco) / DETRAS_MANO
        G[:, 2] += ALTO_MANO * lift * _suave(1 - np.clip(dist, 0, 1)) * (dist >= -1e-9)
        return G

    def cerca(s):
        return min((min(abs(s - a), abs(s - b)) for a, b, _ in nuevos), default=math.inf)

    def sin_holgura(a, b):
        return 0.0, 1.0

    # 1. Recoger lo que el paso siguiente vuelve a trazar.
    if r1 < len(A):
        vel_r = VEL if libre else VEL_RAPIDA
        S_rec = _recorrido((len(A) - 1) * h, (r1 - 1) * h, lambda s: vel_r)
        n_prev = len(A)
        for k, s in enumerate(S_rec):
            m = len(A) if k == 0 else max(nodos(s), r1)
            G = A[:m].copy()
            G[-1] = _en(A, h, s)
            G = con_mano(G, s, min(1.0, k / (ARRANQUE * FPS)), m - 1)
            borr.append(_Borrador(G, m, [0, m - 1], s, s - (m - 2) * h, m - n_prev,
                                  mov=np.zeros(m), holgura=sin_holgura, recoge=True,
                                  exacto=A if k == 0 else None))
            n_prev = m
        fases["recoger"] = (0, len(borr) - 1)
        inicio = borr[-1].G.copy()
    else:
        inicio = A.copy()
        borr.append(_Borrador(A.copy(), len(A), [0, len(A) - 1], (len(A) - 1) * h,
                              mov=np.zeros(len(A)), holgura=sin_holgura, exacto=A))

    # 2. Acomodar: cada nodo de los que quedan, de donde está a su lugar en B.
    m = len(inicio)
    meta = B[:m].copy()
    mov = np.linalg.norm(meta - inicio, axis=1)
    if mov.max() > 0.05:
        nf = max(int(round(max(ACOMODAR_MIN, float(mov.max()) / VEL) * FPS)), 2)
        f0 = len(borr)
        for u in _suave_t(nf + 1)[1:]:
            env = math.sin(math.pi * u)
            borr.append(_Borrador(inicio + u * (meta - inicio), m, [0, m - 1], (m - 1) * h,
                                  mov=mov, holgura=lambda a, b, env=env: (HOLGURA * env, 1.0)))
        fases["acomodar"] = (f0, len(borr) - 1)

    # 3. Enhebrar la cuerda nueva por el camino de B.
    s0, s1 = (m - 1) * h, (len(B) - 1) * h
    if s1 > s0 + 1e-9:
        def vel(s):
            if not libre:
                return VEL if s - s0 < LENTO else VEL_RAPIDA
            return VEL_CRUCE if cerca(s) < CERCA_CRUCE else VEL
        S_enh = _recorrido(s0, s1, vel)
        f0 = len(borr)
        n_prev = m
        for k, s in enumerate(S_enh[1:], start=1):
            fin = k == len(S_enh) - 1
            mm = len(B) if fin else max(nodos(s), m)
            # La guía mira más allá de la mano, para que el tramo que va encima ya esté
            # arriba cuando llegue la punta.
            mira = min(len(B), mm + int((ANTES_CRUCE + RAMPA) / h))
            G = B[:mira].copy()
            lift = min(1.0, k / (ARRANQUE * FPS), (len(S_enh) - 1 - k) / (ARRANQUE * FPS))
            G[mm - 1] = _en(B, h, s) + _afuera_libre(solido, B, h, s, mm) * lift
            G = con_mano(G, s, lift, mm - 1)

            def hol(a, b, sm=s, lift=lift):
                nueva = max(a, b)
                if nueva < s0 - 1e-9:
                    return 0.0, 1.0
                d = sm - nueva       # > 0: la punta ya pasó el cruce
                antes = _rampa((d + ANTES_CRUCE + RAMPA) / RAMPA)
                despues = _rampa((DESPUES_CRUCE + RAMPA - d) / RAMPA)
                return HOLGURA * lift * antes * despues, (antes if d < 0 else 1.0)

            mv = np.zeros(mira)
            mv[m:] = 1.0
            borr.append(_Borrador(G, mm, [0, mm - 1], s, s - (mm - 2) * h, mm - n_prev,
                                  mov=mv, holgura=hol, exacto=B if fin else None))
            n_prev = mm
        fases["enhebrar"] = (f0, len(borr) - 1)
    guia = _terminar(borr, h, refs_A, refs_B, plantilla)
    return Tramo(n, "punta", A, B, guia, fases)


# --------------------------------------------------------------------------
# Un tramo con el motor, comprobado
# --------------------------------------------------------------------------
LIMITE_ENCAJE = 0.3   # d: lo más lejos de la ficha que puede quedar la cuerda antes de la recta
RECTA = 0.2           # s: de donde quedó a la pose exacta de la ficha
ENCAJE = 0.4          # s


@dataclass
class Animado:
    """Los cuadros de un tramo (del paso n − 1 al n), ya comprobados."""
    n: int
    modo: str
    X: list                    # (N, 3) por cuadro; el primero es la pose de partida
    partido: dict
    quitado: dict
    fases: dict                # nombre → (primer cuadro, último)
    fallas: list
    medidas: dict
    visible: list | None = None   # en una plantilla (T21d), hasta dónde se ve la cuerda en cada cuadro (σ); en un
                                  # anillo, hasta su pescador doble (`guia_tramos.visible_de`)
    finales: dict | None = None   # en el apretado, los finales que se compararon: «motor» y «ficha», con sus nodos
    elige: str | None = None      # ...y con cuál termina


def animar_tramo(n, A, B, h, resaltado, solido=None, plantilla=None, esperada=None) -> Animado:
    """El tramo del paso n − 1 (A) al n (B) con el motor: la guía, los cuadros, el encaje, la
    recta hasta la pose exacta de B y la comprobación de todos los cuadros. `esperada` es la
    secuencia declarada de B, numerada: en un nudo libre se compara con la del último cuadro
    del motor, antes de la recta."""
    import time

    from .cruces import secuencia_obtenida
    from .fisica.atar import comprobar, encajar, recta, seguir
    t0 = time.time()
    tr = tramo(n, A, B, h, resaltado, plantilla, solido)
    c = seguir(tr.x0, tr.guia, solido)
    t_seguir = time.time() - t0
    fallas = []
    medidas = {"cuadros_guia": len(tr.guia), "esperas": c.esperas, "newton": c.newton,
               "segundos_motor": 0.0}
    enc, d = encajar(c.X[-1], B, solido, cuadros=max(1, round(ENCAJE * FPS)))
    medidas["distancia_encaje"] = d
    if d > LIMITE_ENCAJE:
        fallas.append(f"Paso {n}: después del encaje la cuerda queda a {d:.2f} d de la ficha; "
                      f"el máximo es {LIMITE_ENCAJE}.")
    if esperada is not None and plantilla is None:
        x = enc[-1]
        obtenida = secuencia_obtenida(x, h, encontrar_cruces(x, h))
        if list(obtenida) != list(esperada):
            fallas.append(f"Paso {n}: al terminar de atarlo, la secuencia es {' '.join(obtenida)} "
                          f"y la declarada, {' '.join(esperada)}.")
    from .fisica.atar import repartir_saltos
    X, partido, quitado, medio, nuevo_de = repartir_saltos(c.X, c.partido, c.quitado, c.medio)
    medidas["cuadros_repartidos"] = len(X) - len(c.X)
    n_seguir = len(X)
    X = X + enc + recta(enc[-1], B, max(1, round(RECTA * FPS)))
    fallas += [f"Paso {n}: {f}" for f in comprobar(X, solido, partido, quitado, medio)]
    fases = {nombre: (nuevo_de[f0], nuevo_de[f1]) for nombre, (f0, f1) in tr.fases.items()}
    fases["encaje"] = (n_seguir, len(X) - 1)
    medidas["segundos_motor"] = round(time.time() - t0, 1)
    medidas["segundos_seguir"] = round(t_seguir, 1)
    from .fisica.atar import SALTO, saltos
    sal = saltos(X, partido, quitado)
    medidas["salto_max"] = round(max(sal, default=0.0), 3)
    grandes = [v for v in sal if v > SALTO]
    if grandes:
        fallas.append(f"Paso {n}: en {len(grandes)} cuadros un nodo salta más de {SALTO} d (hasta "
                      f"{max(sal):.2f}).")
    return Animado(n, tr.modo, X, partido, quitado, fases, fallas, medidas)


# --------------------------------------------------------------------------
# Un nudo entero
# --------------------------------------------------------------------------
def de_plantilla(spec, n: int):
    """En un nudo de plantilla, su sólido y la tensión de atado del paso n como función
    (N, hasta) → (N,), como la arma `plantillas.pasos.construir_paso` con el motor: la del paso
    en lo atado hasta donde va la mano (sin pasar el hito del paso), más en los ahorcados, y
    nada en lo que sigue suelto sobre la mesa. Sin plantilla, (None, None)."""
    if spec.plantilla is None:
        return None, None
    from .fisica.asentar import tensiones_de_amarre
    from .libre import catmull_rom, remuestrear
    from .plantillas.pasos import _CuerdaDeAmarre, geometria
    g = geometria(spec)
    c = g.cuerda()
    paso = spec.pasos[n - 1]
    previo = spec.pasos[n - 2].hasta if n > 1 else None
    t = c.trazo(paso.hasta, previo)
    D, ctrl = catmull_rom(t.puntos)
    _, h, s_ctrl = remuestrear(D, ctrl)
    hitos = c.c.hitos if isinstance(c, _CuerdaDeAmarre) else {}
    s_hitos = {k: float(s_ctrl[i]) for k, i in hitos.items() if i <= t.fin}
    s_fin = float(s_ctrl[t.fin])
    tension = getattr(g.plantilla, "TENSION", "ajustada")

    def T(N, hasta):
        return tensiones_de_amarre(N, s_hitos, h, min(float(hasta), s_fin), tension)

    return g.solido, T


def _animar_paso(spec, n, A, B, h, resaltado, esperada) -> Animado:
    solido, plantilla = de_plantilla(spec, n)
    if solido is None and spec.plantilla is None:
        from .libre import _en_la_mesa
        solido = _en_la_mesa(spec.anfitrion, n).get("anfitrion") if spec.anfitrion else None
    return animar_tramo(n, A, B, h, resaltado, solido, plantilla, esperada)


COLA_MANO = 4.0       # d: en una plantilla, la cola que queda en la mano en cada pausa (T18)
APRETAR = 1.5         # s: el nudo terminado se aprieta en esto (T18)


@dataclass
class Pose:
    """La pose de un paso en el video: la de la ficha o, en una plantilla, la de la ficha
    hasta el hito del paso más COLA_MANO de cola en la mano (T18)."""
    n: int
    puntos: np.ndarray
    h: float
    resaltado: tuple | None
    esperada: tuple | None


def poses(modelo) -> list[Pose]:
    """Las poses de los pasos en el video. En una plantilla, la ficha deja unos 20 d de cola
    sobre la mesa en cada paso, y atarlos pedía recogerlos y volver a darlos en cada paso (27 s
    de los 94 del amarre en T17): en el video, cada pausa salvo la última muestra la cuerda hasta
    el hito, con la cola en la mano."""
    out = []
    P = modelo.pasos
    for k, r in enumerate(P):
        X = np.asarray(r.puntos, float)
        if modelo.spec.plantilla is not None and k < len(P) - 1 and r.resaltado:
            fin = int(round(r.resaltado[1] / r.h)) + int(math.ceil(COLA_MANO / r.h)) + 1
            X = X[:min(len(X), max(fin, 2))]
        out.append(Pose(r.n, X, r.h, r.resaltado, r.esperada))
    return out


def animar(spec, modelo, pasos=None) -> list[Animado]:
    """Los tramos animados de un nudo ya construido con el motor (`modelo`): del paso 1 al 2,
    del 2 al 3… (o solo los que terminan en los pasos de `pasos`), cada uno en un proceso, con
    largo fijo (T21): un nudo libre, entre las poses de `poses_video()`; una plantilla, entre las
    de `poses_plantilla()`, con la cuerda que sale de la mano (T21d); uno de varias cuerdas, entre
    las de `dos_cuerdas.poses_cuerdas()`, con una varilla por cuerda."""
    from .procesos import mapa
    from .dos_cuerdas import animar_cuerdas_paso, es_de_varias, poses_cuerdas
    if es_de_varias(modelo):
        PC = poses_cuerdas(modelo)
        args = [(spec, A, B) for A, B in zip(PC[:-1], PC[1:]) if pasos is None or B.n in pasos]
        return [f.result() for f in mapa(animar_cuerdas_paso, args)]
    if spec.plantilla is None:
        PV = poses_video(modelo)
        args = [(spec, A, B) for A, B in zip(PV[:-1], PV[1:]) if pasos is None or B.n in pasos]
        return [f.result() for f in mapa(_animar_largo_paso, args)]
    PP = poses_plantilla(modelo)
    args = [(spec, A, B) for A, B in zip(PP[:-1], PP[1:]) if pasos is None or B.n in pasos]
    return [f.result() for f in mapa(_animar_plantilla_paso, args)]


def apretado_quieto(modelo) -> bool:
    """Si el nudo terminado no se aprieta en el video: sin apretado, con otra cantidad de nodos (se
    construyó sin el motor) o con el mismo del último paso. Los de `apretar.AJUSTES` tienen siempre otra
    cantidad, porque van por las rondas de la ficha también con el motor, y sí se aprietan (22 dic: el
    tensor ajustable terminaba flojo). En la eslinga de andamio, el motor no lo aprieta sin que cambie
    lo que se ve, y su apretado es el paso 4. Entonces `animar_apretado` da None, y la cuerda de más
    que lleva la última pose del video (en la eslinga, 16,6 d de cola acostada después de la punta)
    se queda como está: no hay apretado que tenga que llevarla."""
    final, apretado = modelo.pasos[-1], modelo.apretado
    if apretado is None or apretado is final:
        return True
    if len(apretado.puntos) != len(final.puntos):
        from .apretar import AJUSTES
        return modelo.spec.slug not in AJUSTES
    Z, A = np.asarray(apretado.puntos, float), np.asarray(final.puntos, float)
    return float(np.max(np.linalg.norm(Z - A, axis=1))) < 1e-6


def _cuerdas_de_la_ficha(r) -> dict:
    """Los `cortes` y `grosores` de `fisica.atar.comprobar` para la ficha r de un nudo de varias
    cuerdas (por su `reparto`, como `asentar.apretar`), o nada con una cuerda: así el tramo que va
    del final de una cuerda al comienzo de la siguiente no cuenta como cuerda."""
    from .fisica.asentar import _cortes_y_grosores
    rep = getattr(r, "reparto", None)
    if rep is None or len(rep.tramos) < 2:
        return {}
    cortes, grosores = _cortes_y_grosores(len(r.puntos), rep)
    return {"cortes": cortes, "grosores": grosores}


COLA_APRETAR = 0.3     # de lo que avanza el apretado: en esto, la cola acostada de la pose pasa a salir
                       # derecha del chicote (`_apretado_en_la_pose`)


def _apretado_en_la_pose(estados: list, final, pose) -> list:
    """Los estados del apretado (con los nodos de la ficha del último paso `final`) llevados a la cuerda
    del video de la última pose (`pose`, una PoseVideo o una PoseCuerdas), cuerda por cuerda:

    - el tramo de la ficha va donde lo pone el motor, remuestreado en los σ de la pose (σ − o, como
      `_pose_video`);
    - el depósito se corre con el firme, que el motor sostiene;
    - la cola sale derecha del chicote, en la dirección de su último tramo, y baja a la mesa en 1 d.
      En el primer COLA_APRETAR de lo que avanza el apretado, pasa de la cola acostada de la pose
      (corrida con el chicote) a esa.

    El primer estado es la pose, tal cual. Si la pose no lleva nada de más (sin depósito, sin cola y
    con los nodos de la ficha), los estados quedan como están. Con una bolsa, ValueError (`video.atar`
    no deja llegar aquí). En el pescador, cada cuerda termina con 2,0 d de cola, y sin esto el video no
    lo apretaba."""
    cuerdas = list(getattr(pose, "cuerdas", (pose,)))
    rep = getattr(final, "reparto", None)
    tramos = (list(rep.tramos) if rep is not None and len(rep.tramos) == len(cuerdas)
              else [(0, len(final.puntos) - 1)])
    if len(tramos) != len(cuerdas):
        raise ValueError(f"Paso {final.n}: la ficha y la pose no tienen las mismas cuerdas")
    if any(q.bolsa is not None for q in cuerdas):
        raise ValueError(f"Paso {final.n}: la pose guarda cuerda de más en una bolsa")
    if all(q.o == 0 and q.cola == 0 and len(q.X) == b - a + 1 for q, (a, b) in zip(cuerdas, tramos)):
        return estados
    hf = float(final.h)
    F = np.asarray(estados[0], float)
    d = np.array([0.0] + [float(np.max(np.linalg.norm(np.asarray(y) - np.asarray(x), axis=1)))
                          for x, y in zip(estados[:-1], estados[1:])])
    avance = np.cumsum(d) / d.sum() if d.sum() > 0 else np.zeros(len(d))
    out = []
    for i, Y in enumerate(estados):
        Y = np.asarray(Y, float)
        w = float(_suave(np.clip(avance[i] / COLA_APRETAR, 0.0, 1.0)))
        partes = []
        for q, (a, b) in zip(cuerdas, tramos):
            Yk, Fk = Y[a:b + 1], F[a:b + 1]
            sig = np.arange(len(q.X)) * q.h
            fin = q.o + (len(Yk) - 1) * hf
            dep, co = sig < q.o - 1e-9, sig > fin + 1e-9
            X = np.empty_like(q.X)
            X[dep] = q.X[dep] + (Yk[0] - Fk[0])
            X[~dep & ~co] = _en_v(Yk, hf, sig[~dep & ~co] - q.o)
            if co.any():
                u = sig[co] - fin
                t = _direccion(Yk, hf, True, largo=hf)
                derecha = np.empty((len(u), 3))
                derecha[:, :2] = Yk[-1, :2] + u[:, None] * t
                derecha[:, 2] = Yk[-1, 2] + (q.X[-1, 2] - Yk[-1, 2]) * _suave(np.clip(u, 0.0, 1.0))
                X[co] = (1.0 - w) * (q.X[co] + (Yk[-1] - Fk[-1])) + w * derecha
            partes.append(X)
        out.append(np.vstack(partes))
    out[0] = np.vstack([q.X for q in cuerdas])
    return out


# El apretado del video nunca termina más flojo que el terminado de la ficha impresa (el apretado sin el
# motor, `apretar.apretar`), y donde el motor aprieta más, termina como el del motor: el más apretado de
# los dos. Empezó en el tensor ajustable (Gabriel, 16 dic: «Que quede más ajustado»: el del motor dejaba
# 74,6 d de cuerda entre las vueltas, abiertas, y el de la ficha 67,1, cerradas sobre el firme) y la
# presilla; el 17 dic, en todos, como la ficha («Sí, en todos»), y el 18, el más apretado de los dos
# («me gusta que quede bien apretado, como en la vida real»; «bien apretado» en todos: «Sí, en todos»).
# Vale para los nudos libres de una cuerda: los amarres ya siguen el cálculo de la ficha
# (`plantillas.pasos.apretado_con_motor`), y los de dos cuerdas, con el del motor, que en ellos aprieta más (19 dic, por
# cuerda: el rizo 11,4 contra 16,6 y 14,4 de la ficha), salvo los de
# `apretar.AJUSTES`: los dos pescadores y la vuelta de escota terminan siempre como la ficha. El constrictor va siempre
# con el del motor (Gabriel lo vio el 18 dic; su ficha no se aprieta: el apretado es el último paso).
# El nudo aguja iba aquí, porque con la ficha quedaba abierto en un rectángulo; desde el 22 dic la ficha junta sus vueltas
# (`apretar.AJUSTES`) y el video termina como ella.
# Y el as de guía (Gabriel, 22 dic: «A, el de hoy»): con el motor, 69,0 d, queda derecho y parejo; el de la ficha, 66,4,
# ganaba por poco y dejaba torcidos el firme y el lazo de arriba.
# El prusik no va con ninguno de los dos: sus vueltas se juntan lado a lado (`vueltas_juntas`; Gabriel, 22 dic: «B, juntas»).
APRETAR_CON_EL_MOTOR = {"constrictor", "as-de-guia"}
# Los que van siempre con las rondas de la ficha, sin compararlas con el motor, y cómo (Gabriel, 22 dic, del as de guía
# español: «lo quiero más apretado»). En los dos primeros, el motor tira más de un firme que del otro y deja el nudo
# torcido, y la medida del cuerpo (`aprieta_mas_el_motor`) lo daba por más apretado:
# - as de guía español: los dos lazos chicos quedaban abiertos (151 d de cuerda entre el primer y el último cruce,
#   contra 136 con la ficha). Con más rondas que ella (`rondas`) se cierran del todo sobre cada gaza;
# - arnés de hombre: el nudo se torcía hacia un lado y el lazo de arriba quedaba de canto. Con las rondas de la ficha,
#   parejo y casi igual de apretado (47 d de cuerda, contra 45). Gabriel vio los dos y eligió este (22 dic: «B, como
#   la ficha»). Con más rondas no aprieta más: la última que cumple es la 22;
# - fugitivo: los dos empatan (94,36 d de cuerpo con el motor y 94,33 con la ficha) y al atarlo
#   de nuevo podía salir cualquiera. Va el de la ficha (la gestora, 22 dic; falta que Gabriel lo vea);
# - eslinga de barril: el motor arrastra el firme hacia atrás y lo deja por fuera del balde. Hoy la medida elige el de la
#   ficha por solo 2 d (78 contra 80), y al atarla de nuevo podía salir el otro (Gabriel, 23 dic: «A, el de la ficha»).
# La silla de bombero pasó a `apretar.AJUSTES`: su ficha impresa también se aprieta más. Aquí la ficha no cambia: esto es
# solo del video.
APRETAR_POR_RONDAS: dict = {"as-de-guia-espanol": {"rondas": 90}, "arnes-de-hombre": {}, "fugitivo": {},
                            "eslinga-de-barril": {}}
# Los que se aprietan con los firmes rectos hasta el final (`_firmes_rectos`). El rizo (Gabriel, 23 dic: «Con la cuerda
# recta»): lo que queda a más de 6 d de los cruces está sujeto, el nudo jala el resto, y cada firme quedaba con una esquina
# de 33° a 9,4 d del medio. La ficha impresa termina igual, pero su encuadre corta en 9,0. En los demás no se ve: la silla
# de bombero, 16° en el borde del cuadro, y la vuelta de escota, 10° fuera de él.
APRETAR_RECTO = {"rizo"}
RECTO_BRAZO = 4.0      # d: el tramo junto al nudo que da la dirección del firme
RECTO_BORDE = 1.5      # d: lo que se mete en el nudo desde lo sujeto, donde la esquina todavía es redonda
RECTO_SUAVE = 0.35     # s: lo que tarda en tomar cada giro. Sin esto, cuando la cuerda se tensa (a los 0,5 s) la punta, a
                       # 20 d, arrancaba de golpe: de 3 a 14 d/s en tres cuadros
CONTACTO = 1.25        # d: dos nodos de la cuerda a menos de esto se tocan (el grueso es 1 d)
CONTACTO_LEJOS = 4.0   # d: a lo largo de la cuerda, lo menos que separa a dos nodos que se tocan (los
                       # vecinos siempre están cerca)


def aprieta_como_ficha(spec) -> bool:
    """Si el apretado del video puede terminar como el de la ficha (`_rondas_como_ficha`): los nudos
    libres de una cuerda, salvo los de APRETAR_CON_EL_MOTOR. Termina así si el del motor no aprieta
    más (`aprieta_mas_el_motor`). Los de `apretar.AJUSTES`, siempre, y son los únicos de dos cuerdas."""
    if spec.plantilla is not None:
        return False
    from .apretar import AJUSTES
    if spec.slug in AJUSTES:
        return True
    return not spec.cuerdas and spec.slug not in APRETAR_CON_EL_MOTOR


def cuerpo(X) -> float:
    """El largo del cuerpo del nudo X: la cuerda del primer al último nodo que toca a otro (a menos de
    CONTACTO, separados más de CONTACTO_LEJOS a lo largo de ella). Más corto, más apretado. Sobre un
    poste sirve igual: la cuerda pegada al poste engaña, porque cuenta la cola que cae junto a él (en el
    constrictor, la diferencia entre el motor y la ficha era casi toda el chicote en el aire). Sin
    contactos, infinito."""
    pares, L = _contactos(X)
    if not len(pares):
        return math.inf
    return float(L[pares.max()] - L[pares.min()])


def _contactos(X) -> tuple[np.ndarray, np.ndarray]:
    """Los pares de nodos de X que se tocan (`cuerpo`) y el largo de la cuerda hasta cada nodo."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    pares = cKDTree(X).query_pairs(CONTACTO, output_type="ndarray")
    if len(pares):
        pares = pares[np.abs(L[pares[:, 0]] - L[pares[:, 1]]) > CONTACTO_LEJOS]
    return pares, L


def cuerda_dentro(X, h: float, reparto=None) -> float | None:
    """La cuerda (d) entre el primer y el último cruce de X, vista desde arriba; con varias cuerdas, la suma. Menos,
    más apretado. En el as de guía español acierta donde `cuerpo`, que va de contacto a contacto, se equivoca; sobre un
    poste es menos segura, y ninguna de las dos dice si el nudo queda torcido. None sin cruces. Solo para avisar
    (`prueba_atar`): el final lo sigue eligiendo `aprieta_mas_el_motor`."""
    from .cruces import encontrar_cruces, ocurrencias
    X = np.asarray(X, float)
    varias = reparto is not None and len(reparto.tramos) > 1
    s = np.array([q for q, _, _ in ocurrencias(encontrar_cruces(X, h, reparto.seguido) if varias else encontrar_cruces(X, h))])
    if not len(s):
        return None
    grupos = [(a * h, b * h) for a, b in reparto.tramos] if varias else [(-math.inf, math.inf)]
    return float(sum(np.ptp(s[(s >= a) & (s <= b)]) for a, b in grupos if ((s >= a) & (s <= b)).any()))


def aprieta_mas_el_motor(motor, ficha, tramos=None) -> bool:
    """Si el apretado del motor (`motor`) queda más apretado que el de las rondas de la ficha
    (`ficha`): su cuerpo es más corto (`cuerpo`). Con varias cuerdas (`tramos`, (a, b) de cada una), la
    suma de lo que cada una deja dentro del nudo (`cuerpo_cuerdas`)."""
    if tramos is not None:
        return sum(cuerpo_cuerdas(motor, tramos)) < sum(cuerpo_cuerdas(ficha, tramos))
    return cuerpo(motor) < cuerpo(ficha)


def cuerpo_cuerdas(X, tramos) -> list[float]:
    """Lo que cada cuerda deja dentro del nudo: de su primer a su último nodo que toca a otra cuerda o a otro
    tramo de sí misma (a menos de CONTACTO, separados más de CONTACTO_LEJOS a lo largo de ella). Con `cuerpo`, en
    un nudo de dos cuerdas contaba también, entre las dos, el chicote de una y el firme de la otra: el pescador
    doble daba 154 d con la ficha y 187 con el motor, y por cuerda son 59,1 y 77,3. Sin contactos, infinito."""
    from scipy.spatial import cKDTree
    X = np.asarray(X, float)
    L = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    pares = cKDTree(X).query_pairs(CONTACTO, output_type="ndarray")
    cuerda = np.full(len(X), -1)
    for k, (a, b) in enumerate(tramos):
        cuerda[a:b + 1] = k
    out = []
    for k, (a, b) in enumerate(tramos):
        toca = set()
        for i, j in pares:
            if cuerda[i] != cuerda[j] or abs(L[i] - L[j]) > CONTACTO_LEJOS:
                toca.update(x for x in (i, j) if cuerda[x] == k)
        out.append(float(L[max(toca)] - L[min(toca)]) if toca else math.inf)
    return out


# Gabriel, 18 dic, del constrictor: el apretado del motor dejaba el chicote derecho en el aire, 7 d sobre
# el palo a la altura de la vuelta de arriba (desde la cámara, parado). Al final, la cuerda suelta
# después del último contacto cae como en la última pausa, sin que se mueva nada del nudo.
CHICOTE_A_LA_MESA = {"constrictor"}
CHICOTE_SUELTO = 0.5   # d: el chicote se dobla desde esto después del último contacto
CHICOTE_DOBLA = 2.5    # d: en esto pasa de ir derecho a caer, y otra vez de caer a acostarse. Antes giraba entero
                       # en un nodo, 63°, y en la escena del saco se veía una esquina (21 dic)
CHICOTE_BAJA = math.radians(60.0)   # la pendiente con que cae
CHICOTE_CAE = 1.0      # s: lo que tarda en caer
CHICOTE_ANTES = 0.4    # s: cuánto antes de que el nudo termine de cerrarse empieza a caer
CHICOTE_ESTADOS = 8    # estados en que cae (`_repartir_apretado` les da el tiempo)


def _chicote_a_la_mesa(Y, P, estados: int = CHICOTE_ESTADOS) -> list[np.ndarray]:
    """Los estados en que el chicote del apretado Y cae a la mesa de la pose P (la última pausa): desde
    CHICOTE_SUELTO después del último contacto, sale como va, baja con CHICOTE_BAJA y se acuesta, doblando
    de a poco (CHICOTE_DOBLA), sin girar visto desde arriba y con el mismo largo. Nada antes de ahí se
    mueve. Sin contactos, o si la cola de Y es muy corta, nada."""
    Y, P = np.asarray(Y, float), np.asarray(P, float)
    (py, Ly), (pp, Lp) = _contactos(Y), _contactos(P)
    if not len(py) or not len(pp):
        return []
    a = int(np.searchsorted(Ly, Ly[py.max()] + CHICOTE_SUELTO))
    b = int(np.searchsorted(Lp, Lp[pp.max()] + CHICOTE_SUELTO))
    if a >= len(Y) - 2 or b >= len(P) - 2:
        return []
    ds = np.diff(Ly[a:])
    s = Ly[a:-1] - Ly[a] + ds / 2
    t0 = np.diff(Y[a:], axis=0) / ds[:, None]

    def cae(w: float, hasta: float) -> np.ndarray:
        """El chicote a w de la caída, que se empieza a acostar a `hasta` d."""
        baja = w * CHICOTE_BAJA * (_suave(np.clip(s / CHICOTE_DOBLA, 0.0, 1.0))
                                   - _suave(np.clip((s - hasta) / CHICOTE_DOBLA, 0.0, 1.0)))
        d = t0 * np.cos(baja)[:, None] - np.outer(np.sin(baja), [0.0, 0.0, 1.0])
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        return Y[a] + np.vstack([np.zeros(3), np.cumsum(d * ds[:, None], axis=0)])

    # Se acuesta donde llega a la mesa de P (el chicote del motor sale más alto que el de la pausa).
    mesa, corto, largo = float(P[b:, 2].min()), 0.0, float(s[-1])
    for _ in range(30):
        medio = (corto + largo) / 2.0
        corto, largo = (medio, largo) if float(cae(1.0, medio)[:, 2].min()) > mesa else (corto, medio)
    out = []
    for k in range(1, estados + 1):
        Z = Y.copy()
        Z[a:] = cae(float(_suave(k / estados)), corto)
        out.append(Z)
    return out


def _con_chicote(X: list, caida: list) -> list:
    """Los cuadros X del nudo que se cierra, con el chicote que cae después (`caida`, de `_chicote_a_la_mesa`):
    cada uno arranca y frena por su cuenta, y el chicote empieza CHICOTE_ANTES s antes de que el nudo
    termine, cuando ya va frenando. Con un solo arranque y un solo frenado para los dos, el cambio de uno a
    otro caía a la velocidad más alta: el nudo entero se corría 0,4 d en 4 cuadros y paraba en seco (la sesión de
    las escenas, 21 dic)."""
    from .fisica.atar import FPS as _FPS
    if not caida:
        return X
    Y = X[-1]
    C = _repartir_apretado([Y] + caida, CHICOTE_CAE)
    k = max(0, len(X) - 1 - int(round(CHICOTE_ANTES * _FPS)))
    return X[:k] + [X[min(k + i, len(X) - 1)] + (c - Y) for i, c in enumerate(C)]


ENTRE_RONDAS = 4      # formas de una ronda del apretado a la siguiente, en los nudos de dos cuerdas (`_entre_rondas`)


def _entre_rondas(antes: list, ahora: list) -> list[list]:
    """Las formas de una ronda del apretado (`antes`) a la siguiente (`ahora`), con ella al final. Cada una lleva, por
    cuerda, sus puntos y la coordenada de cada uno en el último paso. En línea recta va la forma, que cambia poco, y no la
    cuerda, que en una ronda del pescador doble corre 0,9 d de media y hasta 2,2: así cortaba camino en las curvas, y dos
    tramos se juntaban de más en 46 cuadros (22 dic)."""
    out = []
    for t in np.arange(1, ENTRE_RONDAS) / ENTRE_RONDAS:
        out.append([((1 - t) * np.column_stack([np.interp(u, u_, Y_[:, j]) for j in range(3)]) + t * Y, u)
                    for (Y_, u_), (Y, u) in zip(antes, ahora)])
    return out + [ahora]


def _rondas_como_ficha(spec, final, mapa: list | None = None) -> list[np.ndarray]:
    """Las rondas del apretado sin el motor (las de `apretar.apretar`, hasta la más apretada que cumple la
    secuencia y los límites), cada una con los nodos de la ficha del último paso (`final`): la cuerda
    que el apretado le quita al nudo sale por el firme, derecha, y el chicote queda donde lo deja la
    ronda. Así cada ronda mide lo que la ficha, y `_apretado_en_la_pose` corre el depósito con ella.
    En `mapa`, si se da, agrega dónde queda en la última ronda cada punto de la ficha: (s de la ficha,
    σ en la ronda); con él se buscan los cruces sobre el anfitrión (`_mapa_pose`), que se corren con la
    cuerda: en la presilla de alondra, 5 d."""
    from .apretar import (DISTANCIA_NUDO, RONDAS, _gana, _lleva, _mesa, _partes, _remuestrear, _ronda, _terminada,
                          ajuste_de)
    from .libre import Reparto, _resultado
    paso = spec.pasos[-1]
    if spec.anfitrion is not None and not spec.anfitrion.en_la_mesa:
        # Sobre un poste, como la ficha (`anfitrion.apretar_paso`): los cruces, en sus dos mapas. Con lo de
        # la mesa, vistos desde arriba, la cuerda de encima y la de abajo del poste se cruzaban, y en el
        # constrictor ninguna ronda cumplía la secuencia (17 dic).
        from .anfitrion import para_apretar
        kw = para_apretar(paso, spec.anfitrion, final)
    else:
        kw = _mesa(spec, paso)
    anfitrion, gravedad, buscar, medir = (kw.get(k) for k in ("anfitrion", "gravedad", "buscar", "medir"))
    rep0 = final.reparto or Reparto.una(len(final.puntos))
    h0 = float(final.h)
    F = np.asarray(final.puntos, float)
    Nf, L = len(F), (len(F) - 1) * h0
    u0 = np.arange(Nf) * h0
    cruces0 = encontrar_cruces(F, h0, rep0.seguido) if buscar is None else buscar(F, h0, u0)[0]
    ajuste = ajuste_de(spec)
    partes0 = _partes(F, h0, rep0, cruces0, ajuste.get("cerca", DISTANCIA_NUDO))
    marca = APRETAR_POR_RONDAS.get(spec.slug, {})
    lleva = _lleva(ajuste, F, h0, cruces0, partes0, rep0)
    X, u, rep, h = F.copy(), u0.copy(), rep0, h0
    rondas, mapas, mejor, mejor_largo = [], [], 0, None
    antes = [(F[a:b + 1], u0[a:b + 1]) for a, b in rep0.tramos]
    largo0 = [(b - a) * h0 for a, b in rep0.tramos]
    for ronda in range(1, marca.get("rondas", ajuste.get("rondas", RONDAS)) + 1):
        parte = partes0[np.clip(np.round(u / h0).astype(int), 0, len(partes0) - 1)]
        _ronda(X, h, rep, parte, anfitrion, gravedad, **lleva(ronda, u, X, h, parte, rep))
        X, u, rep, h = _remuestrear(X, u, rep, h)
        P, uu, repP = _terminada(ajuste, X, u, h, rep, largo0, ronda)
        hh = h
        a = _resultado(final.n, P, h, paso.secuencia, None,
                       buscar=None if buscar is None else (lambda Y: buscar(Y, hh, uu)),
                       medir=medir, reparto=None if final.reparto is None else repP, pasadas=paso.pasadas)
        # Con los nodos de la ficha: la cuerda que falta, por el firme, en la dirección de su primer tramo. Con
        # varias cuerdas, cada una por el suyo (su primer nodo), con los nodos que tiene en la ficha.
        ahora = [(np.asarray(P[a:b + 1], float), uu[a:b + 1]) for a, b in repP.tramos]
        for forma in _entre_rondas(antes, ahora) if len(ahora) > 1 else [ahora]:
            partes_y = []
            for k_, ((a0, b0), (Y, uY)) in enumerate(zip(rep0.tramos, forma)):
                falta = max(0.0, (b0 - a0) * h0 - float(np.sum(np.linalg.norm(np.diff(Y, axis=0), axis=1))))
                hacia = Y[0] - Y[1]
                hacia = hacia / max(float(np.linalg.norm(hacia)), 1e-12)
                k = max(2, int(math.ceil(falta / h0)) + 1)
                ext = Y[0] + np.linspace(falta, 0.0, k)[:, None] * hacia
                # Sin meterse en la mesa: en el tensor ajustable, el firme de la ficha baja 2° hacia su punta, y en
                # 20 d la cuerda que salía quedaba 0,3 d bajo ella. La mesa paraba la mano y el apretado se trababa
                # (21 dic).
                ext[:, 2] = np.maximum(ext[:, 2], min(float(Y[0, 2]), 0.5))
                partes_y.append(_uniforme(np.vstack([ext[:-1], Y]), b0 - a0 + 1))
                if k_ == 0:
                    mapas.append((uY.copy(), falta + np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]))
            rondas.append(np.vstack(partes_y))
        antes = ahora
        if not a.fallas and _gana(a.medidas["largo"], mejor_largo, ajuste):
            mejor, mejor_largo = len(rondas), a.medidas["largo"]
    if mejor == 0:
        raise TrazadoError(f"{spec.slug}: ninguna ronda del apretado cumple la secuencia y los límites")
    if mapa is not None:
        mapa.append(mapas[mejor - 1])
    return rondas[:mejor]


def firmes_sujetos(pose) -> list[tuple[int, int]]:
    """El primer nodo de cada cuerda y el primero que ya no gira con su firme (`_firmes_rectos`), en la última pose: lo
    que queda a más de `apretar.DISTANCIA_NUDO` de los cruces, y RECTO_BORDE más. Sin las que no llegan tan lejos."""
    from .apretar import DISTANCIA_NUDO
    X0, h = np.asarray(pose.X, float), float(pose.h)
    varias = hasattr(pose, "cuerdas")
    cruces = np.array([c.xy for c in encontrar_cruces(X0, h, pose.seguido if varias else None)]).reshape(-1, 2)
    cortes = list(pose.cortes) if varias else [0, len(X0)]
    out = []
    for a, b in zip(cortes[:-1], cortes[1:]):
        lejos = np.linalg.norm(X0[a:b, None, :2] - cruces[None], axis=2).min(axis=1) > DISTANCIA_NUDO
        if lejos[0] and not lejos.all():
            out.append((a, a + int(np.argmin(lejos)) + int(round(RECTO_BORDE / h))))
    return out


def _firmes_rectos(X: list, pose) -> list:
    """Los cuadros del apretado con el firme de cada cuerda recto hasta su extremo: lo que el apretado deja sujeto
    (`firmes_sujetos`) gira entero con el tramo que lo une al nudo, lo mismo que ese tramo ha girado desde el primer
    cuadro (que queda igual), y sin tirones (RECTO_SUAVE). Solo sobre la mesa: las alturas no cambian, ni el nudo en
    ningún cuadro."""
    from .fisica.atar import FPS as _FPS
    X0, h = np.asarray(X[0], float), float(pose.h)
    out = [np.array(Y, float) for Y in X]
    w = min(int(round(RECTO_SUAVE * _FPS / 2)), len(X) - 1)
    peso = np.hanning(2 * w + 3)[1:-1]
    for a, i in firmes_sujetos(pose):
        m = i + int(round(RECTO_BRAZO / h))
        u = np.array([Y[i, :2] - Y[m, :2] for Y in out])
        g = np.unwrap(np.arctan2(u[:, 1], u[:, 0]))
        # El reflejo impar deja el primer giro y el último como están.
        g = np.convolve(np.pad(g, w, mode="reflect", reflect_type="odd"), peso / peso.sum(), mode="valid")
        suelta = X0[a:i, :2] - X0[i, :2]
        for Y, gira in zip(out[1:], g[1:] - g[0]):
            c, s = math.cos(gira), math.sin(gira)
            Y[a:i, :2] = Y[i, :2] + suelta @ np.array([[c, s], [-s, c]])
    return out


def animar_apretado(spec, modelo) -> Animado | None:
    """El nudo terminado apretándose, del último paso a `modelo.apretado`, en APRETAR s (T18; unos
    cuadros más si hace falta para que nada salte: en un nudo libre, `_repartir_apretado`; en un
    amarre tallado, para que nada salte ni brinque, `_cuadros_tallado`).

    En un nudo libre son los pasos del modo 2 del motor (`apretar`, el mismo cálculo que da el
    apretado de la ficha), repartidos en el tiempo con arranque y frenado suaves. En un amarre
    tallado (T15e), los estados del tallado (`plantillas.pasos.apretado_con_motor`, el mismo
    cálculo que da el apretado de la ficha), con los nodos del último paso (`_cuadros_tallado`):
    la cuerda corre por el nudo hasta unos 14 d y lo que sobra sale por el chicote, así que una
    recta del último paso al apretado cortaría camino; además, que el largo de la cuerda no cambie
    más de ±0,5 % (`_largo_fijo`). En otra plantilla, el apretado de la ficha se asienta desde el
    trazado con la tensión «apretada», no desde el último paso: el video va en línea recta del
    último paso al apretado, que es poco (la tensión cambia, no el camino). En todos, `comprobar`
    revisa todos los cuadros. En un amarre tallado, las medidas dicen además cómo quedó el reparto
    (`reparto`, de `_cuadros_tallado`), y si un nodo salta porque ni en 2·APRETAR cabe, la falla lo
    dice. Sin apretado (o igual al último paso), None. En un nudo libre, los estados van a la cuerda de
    la última pose del video, con su depósito y su cola (`_apretado_en_la_pose`). El de un anillo (el
    prusik) va aparte: `vueltas_juntas.animar_apretado_junto`."""
    from .fisica.atar import SALTO, comprobar, saltos
    anillo = next((k for k, c in enumerate(spec.cuerdas or ()) if c.dos_firmes), None)
    if anillo is not None and modelo.apretado is not None:
        from .vueltas_juntas import animar_apretado_junto
        return animar_apretado_junto(poses_atado(modelo)[-1], anillo)
    if apretado_quieto(modelo):
        return None
    final, apretado = modelo.pasos[-1], modelo.apretado
    A = np.asarray(final.puntos, float)
    Z = np.asarray(apretado.puntos, float)
    solido, _ = de_plantilla(spec, final.n)
    estados = [A]
    fallas = []
    tray: list = []
    reparto = None
    mapa_ficha: list = []
    como_ficha = aprieta_como_ficha(spec)
    from .apretar import AJUSTES
    # Los que se compararon (`prueba-atar`). En los de AJUSTES, el apretado del modelo no es el del motor: es el de la ficha.
    finales = {} if spec.plantilla is not None or spec.slug in AJUSTES else {"motor": Z}
    if como_ficha:
        # Si desde el último paso del video ninguna ronda cumple la secuencia y los límites, el apretado
        # del motor, como antes. (17 dic: hoy cumplen todos los nudos libres de una cuerda que se aprietan.)
        try:
            rondas = _rondas_como_ficha(spec, final, mapa_ficha)
            finales["ficha"] = rondas[-1]
        except TrazadoError:
            como_ficha, mapa_ficha = False, []
    if como_ficha:
        # Con el motor, el apretado del modelo es el del motor (`apretar.apretado_delante`), desde el
        # mismo último paso: si aprieta más que las rondas, el del motor (18 dic: el más apretado).
        from .fisica import usar_motor
        tramos = list(final.reparto.tramos) if final.reparto is not None else []
        if spec.slug not in APRETAR_POR_RONDAS and spec.slug not in AJUSTES and usar_motor() and (
                aprieta_mas_el_motor(Z, rondas[-1], tramos=tramos) if len(tramos) > 1
                else aprieta_mas_el_motor(Z, rondas[-1])):
            como_ficha, mapa_ficha = False, []
    elige = None if not finales else "ficha" if como_ficha else "motor"
    if como_ficha:
        estados += rondas
        Z = estados[-1]
        if spec.anfitrion is not None and solido is None:
            from .libre import _en_la_mesa
            solido = _en_la_mesa(spec.anfitrion, final.n).get("anfitrion")
    elif spec.plantilla is None:
        from .apretar import _con_motor
        paso = spec.pasos[-1]
        if _con_motor(spec, paso, final, paso.secuencia, trayectoria=tray) is None:
            raise TrazadoError("el apretado del video necesita el motor (NUDOS_MOTOR=1)")
        estados += [np.asarray(x, float) for x in tray]
        if spec.anfitrion is not None and solido is None:
            from .libre import _en_la_mesa
            solido = _en_la_mesa(spec.anfitrion, final.n).get("anfitrion")
    else:
        from .plantillas.pasos import apretado_con_motor
        if apretado_con_motor(spec, trayectoria=tray) is None:
            raise TrazadoError("el apretado del video necesita el motor (NUDOS_MOTOR=1)")
    tallado = spec.plantilla is not None and bool(tray)
    pose = None
    if tallado:
        # Los estados del tallado son las cuerdas del motor, sin remuestrear: la última,
        # remuestreada, es el apretado de la ficha, calculado otra vez.
        from .fisica.asentar import cuerda_tallada
        crudos = [np.asarray(x, float) for x in tray]
        fin = float(np.max(np.linalg.norm(cuerda_tallada(crudos[-1], final.h, len(A))[0] - Z, axis=1)))
        if fin > 1e-6:
            fallas.append(f"Apretado: el tallado del video termina a {fin:.3f} d del de la ficha.")
        X, reparto = _cuadros_tallado(A, crudos, final.h)
        X[-1] = Z.copy()
        estados += crudos
    else:
        estados.append(Z)
        pose = poses_atado(modelo)[-1] if spec.plantilla is None else None
        if pose is not None:
            estados = _apretado_en_la_pose(estados, final, pose)
        if como_ficha and not hasattr(pose, "cuerdas"):
            # El motor sigue los estados: en línea recta de una ronda a la siguiente, la cuerda
            # cortaba camino y dos tramos pasaban a 0,7 d. Con varias cuerdas, en línea recta entre las formas de
            # `_entre_rondas`: `comprobar` revisa todos los cuadros.
            import dataclasses
            sf, sr = mapa_ficha[0]
            B = dataclasses.replace(pose, X=np.asarray(estados[-1], float).copy(), apretar=estados[:-1] + [estados[-1]],
                                    mapa=pose.mapa if pose.mapa is not None else (sf, pose.o + sr))
            a = _animar_largo_paso(spec, pose, B)
            return Animado(final.n + 1, "apretar", a.X, {}, {}, {"apretar": (1, len(a.X) - 1)}, a.fallas,
                           {**a.medidas, "estados": len(estados),
                            "distancia": round(float(np.max(np.linalg.norm(Z - A, axis=1))), 3)},
                           finales=finales, elige=elige)
        X = _repartir_apretado(estados)
        if pose is not None and spec.slug in APRETAR_RECTO:
            X = _firmes_rectos(X, pose)
        if pose is not None and spec.slug in CHICOTE_A_LA_MESA:
            caida = _chicote_a_la_mesa(estados[-1], pose.X)
            estados += caida
            X = _con_chicote(X, caida)
        if como_ficha and hasattr(pose, "cuerdas"):
            X = _apartar(X, float(pose.h), pose.cortes, pose.grosores, solido)
    cuerdas = ({"cortes": pose.cortes, "grosores": list(pose.grosores)} if hasattr(pose, "cuerdas")
               else _cuerdas_de_la_ficha(final))
    fallas += [f"Apretado: {f}" for f in comprobar(X, solido, **cuerdas)]
    sal = saltos(X)
    if max(sal, default=0.0) > SALTO:
        no_cabe = "" if reparto is None or reparto["cabe"] else f"no cabe ni en {reparto['segundos']:.2f} s: "
        fallas.append(f"Apretado: {no_cabe}un nodo salta {max(sal):.2f} d de un cuadro al siguiente; "
                      f"el máximo es {SALTO}.")
    medidas = {"estados": len(estados), "salto_max": round(max(sal, default=0.0), 3),
               "distancia": round(float(np.max(np.linalg.norm(Z - A, axis=1))), 3)}
    if tallado:
        medidas["reparto"] = reparto
        largos, f_largo = _largo_fijo(X, final.h)
        medidas["largo"] = largos
        fallas += [f"Apretado: {f}" for f in f_largo]
    return Animado(final.n + 1, "apretar", X, {}, {}, {"apretar": (1, len(X) - 1)}, fallas, medidas, finales=finales,
                   elige=elige)


TALLADO_FINO = 0.05   # d: al repartir el apretado de un amarre tallado, lo más que avanza un nodo
                      # entre dos de los estados con que se mide cuánto avanza
TALLADO_RESTO = 0.5   # el apretado de un amarre tallado lleva el paso de la punta del chicote (la
                      # mano que tira), salvo donde otro nodo avanzaría más del doble que ella
TALLADO_SUAVE = 0.15  # s: donde un nodo saltaría más de SALTO o daría un brinco (BRINCO), el apretado
                      # va más despacio, y entra y sale de ahí en esto, para que la punta no frene en seco
TALLADO_MARGEN = 0.95  # el apretado de un amarre tallado queda por debajo de esto de SALTO, BRINCO y SECO


def _cuadros_tallado(A, crudos: list, h: float) -> list:
    """Los cuadros del apretado de un amarre tallado (T15e), del último paso A a la última cuerda del
    motor de `crudos` (las del tallado, sin remuestrear: sus nodos son los del trazado, con los largos
    de reposo acortados), en APRETAR s con arranque y frenado suaves.

    Al apretarse, la cuerda corre a lo largo de sí misma hasta unos 14 d, y en un solo paso del
    motor hasta 11 d (en el amarre cuadrado): en línea recta entre dos cuerdas remuestreadas, cada
    nodo cortaría camino por dentro de las curvas, se metería en otro tramo y la cuerda se
    acortaría. Por eso la forma va en línea recta entre dos cuerdas del motor, nodo del trazado a
    nodo del trazado, que se mueven poco, y cada cuadro se remuestrea sobre esa forma
    (`cuerda_tallada`): el nodo j corre por la cuerda hasta quedar a j·h del firme, y lo que sobra
    sale por el chicote. Del último paso a la primera cuerda del motor, los nodos pasan de donde
    están en la forma (al principio, A tal cual) a j·h.

    El chicote alargado dobla enseguida hacia donde queda al final (la dirección de la punta en la
    última cuerda) y sigue por ahí: con la dirección de cada cuadro, que es la de su último 0,6 d,
    la punta barría de un lado a otro al asentarse el nudo, porque a 14 d de ahí un giro de un
    grado son 0,24 d (hasta 150 d/s² en el amarre cuadrado).

    Los cuadros se reparten por lo que avanza la punta del chicote, que es lo que más se mueve y
    lo que tira la mano: repartidos por el nodo que más se mueve, la punta frenaba de golpe donde
    el nudo termina de asentarse, porque ahí el que más se mueve es otro (en el amarre cuadrado,
    de 4,7 a 3,1 d/s en un cuadro). Donde otro nodo avanza más del doble que la punta
    (TALLADO_RESTO), cuenta él. Se mide en estados que avanzan a lo sumo TALLADO_FINO.

    Donde, aun así, un nodo saltaría más de SALTO de un cuadro al siguiente o aceleraría más de
    BRINCO (un brinco de `calidad`), el apretado va más despacio ahí, con un peso que sube y baja
    suave (`_sin_saltos`, medido en los cuadros). Si así la rapidez de la punta cambia más de SECO
    de un cuadro al siguiente, el apretado dura unos cuadros más que APRETAR. Con los ahorcados del
    amarre cuadrado apilados (28 nov), el tercer ahorcado se movía hasta 1,34 veces lo que la punta
    y saltaba 0,355 d; y en las rondas del tallado en que casi nada se mueve, que el apretado pasaba
    en dos cuadros, iba de 8,7 a 15,9 y a 2,3 d/s (un brinco de 821 d/s², 29 nov).

    Da los cuadros y cómo quedó el reparto: lo que dura, si cabe (sin pasar de TALLADO_MARGEN de
    SALTO, BRINCO y SECO) y lo más que salta un nodo, acelera y frena la punta (en d, d/s² y
    d/s²). Si ni en 2·APRETAR cabe, los cuadros son los del último intento, y el reparto lo dice
    (T21e, 29 nov): así una falla del apretado se entiende sin volver a medirlo."""
    from .fisica.asentar import cuerda_tallada, direccion_chicote
    from .fisica.atar import FPS as _FPS, SALTO
    from .fisica.calidad import BRINCO, SECO
    A = np.asarray(A, float)
    N = len(A)
    sigma = np.arange(N) * h
    tramos = [(A, crudos[0])] + list(zip(crudos[:-1], crudos[1:]))
    hacia = direccion_chicote(crudos[-1], h)

    def estado(T: float) -> np.ndarray:
        k = int(min(max(math.floor(T), 0), len(tramos) - 1))
        t = float(np.clip(T - k, 0.0, 1.0))
        a, b = tramos[k]
        C = a + t * (b - a)
        if k > 0:
            return cuerda_tallada(C, h, N, hacia=hacia)[0]
        S = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
        w = t * t * (3 - 2 * t)
        return cuerda_tallada(C, h, N, u=(1 - w) * S + w * sigma, hacia=hacia)[0]

    # Lo que avanza la punta (o el nodo que más se mueve, si avanza más del doble), en estados
    # cada vez más finos de cada tramo, hasta que ningún nodo avanza más de TALLADO_FINO.
    Ts, pasos = [0.0], []
    for k in range(len(tramos)):
        n = 8
        while True:
            t = np.linspace(0.0, 1.0, n + 1)
            antes, d, q = estado(k), [], []
            for v in t[1:]:
                Y = estado(k + v)
                mov = np.linalg.norm(Y - antes, axis=1)
                d.append(max(float(mov[-1]), TALLADO_RESTO * float(mov.max())))
                q.append(float(mov.max()))
                antes = Y
            if max(q) <= TALLADO_FINO or n >= 4096:
                break
            n = min(4096, int(n * math.ceil(max(q) / TALLADO_FINO)))
        Ts += list(k + t[1:])
        pasos += d
    nf0 = max(2, int(round(APRETAR * _FPS)))
    salto, brinco, seco = SALTO * TALLADO_MARGEN, BRINCO * TALLADO_MARGEN / _FPS ** 2, SECO * TALLADO_MARGEN
    for nf in range(nf0, 2 * nf0 + 1, 3):   # unos cuadros más, solo si hace falta
        X = _sin_saltos(estado, Ts, pasos, _suave_t(nf + 1), salto, brinco, TALLADO_SUAVE * _FPS, primero=A)
        mov, acel = _mov_y_acel(X)
        rapidez = np.linalg.norm(np.diff(np.array([x[-1] for x in X]), axis=0), axis=1) * _FPS
        frenada = float(np.max(np.abs(np.diff(rapidez)), initial=0.0)) * _FPS
        cabe = bool(mov.max() <= salto and acel.max(initial=0.0) <= brinco and frenada <= seco)
        if cabe:
            break
    reparto = {"segundos": round(nf / _FPS, 2), "cabe": cabe, "salto": round(float(mov.max()), 3),
               "brinco": round(float(acel.max(initial=0.0)) * _FPS ** 2, 1), "frenada": round(frenada, 1)}
    return X, reparto


def _sin_saltos(estado, Ts, pasos, u, salto: float, brinco: float, suave: float, primero=None) -> list:
    """Los cuadros del apretado de un amarre tallado: los estados finos (`estado(T)` en cada T de
    `Ts`; el de cada uno avanza `pasos` desde el anterior) repartidos en los cuadros, con el avance
    `u` de cada cuadro (de 0 a 1), más despacio donde un nodo avanzaría más de `salto` (d) de un
    cuadro al siguiente o aceleraría más de `brinco` (la diferencia segunda, en d por cuadro²).
    Se mide en los cuadros: un estado que avanza poco pasa rápido, y si en él la cuerda va por otro
    lado que en los de antes y después, la esquina cae en un solo cuadro. Lo que pide cada estado se
    reparte con una campana de ancho `suave` (en cuadros) alrededor de él: así el apretado entra y
    sale despacio de ahí. `primero` es el primer cuadro, si no es el estado del primer T."""
    Ts = np.asarray(Ts, float)
    d = np.asarray(pasos, float).copy()
    marco = np.arange(len(u), dtype=float)
    for _ in range(16):
        avance = np.concatenate([[0.0], np.cumsum(d)]) + 1e-12 * np.arange(len(Ts))   # creciente
        metas = u * avance[-1]
        X = [estado(float(np.interp(m, avance, Ts))) for m in metas]
        if primero is not None:
            X[0] = np.asarray(primero, float).copy()
        mov, acel = _mov_y_acel(X)
        exceso = mov / salto                   # en cada intervalo, de un cuadro al siguiente
        exceso[:-1] = np.maximum(exceso[:-1], acel / brinco)   # un cuadro de en medio cierra un
        exceso[1:] = np.maximum(exceso[1:], acel / brinco)     # intervalo y abre el siguiente
        sube = np.maximum(exceso - 1.0, 0.0)
        if not sube.any():
            break
        f = np.interp(0.5 * (avance[:-1] + avance[1:]), metas, marco)   # en qué cuadro está cada estado
        pide = sube[np.clip(f.astype(int), 0, len(sube) - 1)]
        campana = np.zeros_like(d)
        for j in np.flatnonzero(pide):
            campana = np.maximum(campana, pide[j] * np.exp(-((f - f[j]) / suave) ** 2))
        d = d * (1.0 + campana)
    return X


def _mov_y_acel(X) -> tuple[np.ndarray, np.ndarray]:
    """Lo más que avanza un nodo de cada cuadro al siguiente (d) y lo más que acelera en cada
    cuadro de en medio (la diferencia segunda, en d por cuadro²)."""
    P = np.asarray(X, float)
    mov = np.linalg.norm(np.diff(P, axis=0), axis=2).max(axis=1)
    if len(P) < 3:
        return mov, np.zeros(0)
    return mov, np.linalg.norm(P[2:] - 2 * P[1:-1] + P[:-2], axis=2).max(axis=1)


APRETAR_MARGEN = 0.95  # el apretado de un nudo libre dura más que APRETAR si hace falta para que ningún
                       # nodo pase de esto de SALTO de un cuadro al siguiente (`_repartir_apretado`)


def _repartir_apretado(estados: list, segundos: float = APRETAR) -> list:
    """Los cuadros del apretado: los estados, repartidos en `segundos` por lo que avanzan (lo más
    que se mueve un nodo de uno al siguiente), con arranque y frenado suaves y en línea recta
    entre dos estados seguidos. El primero es el primer estado. Si en APRETAR s un nodo saltaría
    más de APRETAR_MARGEN·SALTO de un cuadro al siguiente, dura lo justo para que no: con el
    arranque y el frenado suaves, en el medio va a 1,5 veces el promedio, y el nudo aguja (0,38 d),
    la media llave (0,36) y la vuelta de braza (0,54) fallaban en el video (14 dic). Un nodo avanza
    de un cuadro al siguiente a lo sumo lo que avanza el que más avanza, por lo que avanzan todos
    juntos, por la parte del recorrido de ese cuadro."""
    from .fisica.atar import FPS as _FPS, SALTO
    d = np.array([0.0] + [float(np.max(np.linalg.norm(b - a, axis=1)))
                          for a, b in zip(estados[:-1], estados[1:])])
    s = np.cumsum(d) / max(float(d.sum()), 1e-12)
    nf = max(2, int(round(segundos * _FPS)))
    while float(d.sum()) * float(np.max(np.diff(_suave_t(nf + 1)))) > APRETAR_MARGEN * SALTO:
        nf += 1
    X = [estados[0]]
    for u in _suave_t(nf + 1)[1:]:
        k = int(np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(estados) - 2))
        t = 0.0 if s[k + 1] <= s[k] else (u - s[k]) / (s[k + 1] - s[k])
        X.append(estados[k] + float(np.clip(t, 0, 1)) * (estados[k + 1] - estados[k]))
    return X


APARTAR_A = 0.965     # de la suma de los radios: a esto se apartan dos tramos que se acercan de más (`_apartar`)
APARTAR_VUELTAS = 20


def _apartar(X: list, h: float, cortes, grosores, solido=None) -> list:
    """Los cuadros X de varias cuerdas, con lo justo apartado donde un par queda a menos de dmin
    (`fisica.atar.comprobar`): en línea recta entre dos rondas del apretado, dos tramos apretados uno contra
    otro bajan unas milésimas (en el pescador doble, 0,005 d en dos cuadros). Cada par se aparta a
    APARTAR_A de la suma de sus radios, y el largo de cada tramo vuelve a h; los firmes no se mueven."""
    from .fisica.atar import _mesa_y_anfitrion
    from .libre import Reparto, _colisiones, _largos
    cortes = np.asarray(cortes, int)
    cuerda = np.concatenate([np.full(b - a, k) for k, (a, b) in enumerate(zip(cortes[:-1], cortes[1:]))])
    rep = Reparto(cuerda, np.asarray(grosores, float)[cuerda])
    salto, radio, seguido = rep.salto(h), rep.radio, rep.seguido
    libre = np.ones(len(cuerda), bool)
    libre[rep.inicios] = False
    malla = None
    out = []
    for x in X:
        x = np.asarray(x, float)
        if malla is None or malla.N != len(x):
            malla = _mesa_y_anfitrion(x, solido, cortes, grosores)
        if malla.margen(x) < 1e-9:
            x = x.copy()
            for _ in range(APARTAR_VUELTAS):
                _colisiones(x, salto, libre, rep, radio * APARTAR_A)
                _largos(x, h, libre, pasadas=4, seguido=seguido)
                if malla.margen(x) >= 1e-9:
                    break
        out.append(x)
    return out


def _largo_fijo(X: list, h: float) -> tuple[tuple[float, float], list[str]]:
    """El largo de la cuerda en cada cuadro, del más corto al más largo, como parte del nominal
    ((N − 1)·h), y la falla si cambia más de ±0,5 %, como al atar una plantilla con largo fijo
    (`animar_plantilla`)."""
    nominal = (len(X[0]) - 1) * h
    largos = np.array([float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) for y in X]) / nominal
    rango = (round(float(largos.min()), 4), round(float(largos.max()), 4))
    fallas = []
    if largos.min() < 0.995 or largos.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} del "
                      "nominal; el máximo es ±0,5 %.")
    return rango, fallas


# ==========================================================================
# El video con largo fijo (T21)
# ==========================================================================
# Una sola cuerda para todo el video: el nodo j es siempre el mismo punto de la cuerda, σ = j·h.
# Cada pausa muestra el nudo que dibuja la ficha con un depósito de firme detrás (fuera del
# encuadre) y la cuerda de más que los pasos que siguen todavía van a usar: acostada sobre la mesa
# después de la punta, o, si ahí no cabe sin cruzar el nudo, esperando en una bolsa (un tramo
# libre de la ficha, inflado). Entre dos pausas, la mano toma la cuerda cerca de la punta y la
# lleva por el aire hasta el camino nuevo, la enhebra por él y tira de la cola; lo que todavía no
# pasó queda suelto y cuelga con su peso. Si la punta ya está en el camino nuevo, la mano tira y
# la bolsa se achica mientras la cuerda pasa (`_Cinta`).
DEPOSITO_FINAL = 0.0   # d de firme fuera del encuadre en el último paso, además de lo que el firme
                       # gana en el nudo (en el as de guía, 16,6 d al formar la gaza pequeña)
COLA_RADIO = 2.0       # d: el radio con que la cola de más dobla hacia su dirección
# La cola de más, en U junto al nudo (`_cola_u`; Gabriel, 16 dic, y el 17: «aplicale lo mismo a todos los
# que consideres»).
COLA_EN_U = {"presilla-de-alondra", "ballestrinque", "constrictor", "vuelta-de-cornamusa",
             "ballestrinque-doble", "nudo-de-liberacion-rapida", "media-llave-y-dos-cotes",
             "tensor-ajustable"}
# Las pausas con la cola en U, si no son todas. Ballestrinque doble, desde la 3: el paso 2, aprobado el 9 dic,
# no cambia. Media llave y dos cotes, desde la 2: con la U en la 1, el motor no ataba el paso 2 (la segunda
# vuelta al poste se zafaba, a 5,9 d de la pose; 16 dic). Liberación rápida, la 1 y la 2: con la U en la 3,
# en el paso 4 la cuerda se estiraba un 1,3 % (18 dic). El fugitivo no va aquí: con la U en la 1 el paso 2
# quedaba a 10 d de la pose (18 dic), en la 2 no cabe, y la de la 3 se acuesta al final (`COLA_U_AL_FINAL`).
# Tensor ajustable, solo la 1 (Gabriel, 21 dic: «A»): el paso 2 traía la punta desde 86 d; ahora, desde 34.
COLA_U_PAUSAS = {"ballestrinque-doble": {3, 4, 5}, "media-llave-y-dos-cotes": {2, 3, 4},
                 "nudo-de-liberacion-rapida": {1, 2}, "tensor-ajustable": {1}}
# Los pasos en que la vuelta de la U se forma quieta, detrás de la punta (`_vuelta_u`, `_doblado`), y no
# corriendo la cuerda por ella. Liberación rápida 2 (Gabriel, 21 dic: «Liberación y fugitivo»): al tirar,
# la punta recorría la horquilla de la cola de la pausa 2 (unos 25 d de ida y otros tantos de vuelta) y se
# doblaba en un gancho al pasar por su vuelta.
COLA_U_DOBLA = {("nudo-de-liberacion-rapida", 2)}
# Los pasos en que la cola acostada dobla más abierta que COLA_RADIO, y con qué radio. Ocho 2: la cola va hacia
# un lado 45° justo donde termina la ficha, y en la roldana, casi de canto, se veía una esquina (21 dic).
COLA_ABIERTA = {("ocho", 2): 8.0}
# Los pasos que terminan acostando la cola en U: el paso, igual que siempre, y después la mano toma la punta y
# dobla la cola junto al nudo (`_acostar_u`). Fugitivo 3 (Gabriel, 21 dic: «Con el fugitivo, sí»): el seno del
# paso 3 no mueve la cola, y en el 4 la punta volvía desde 40 d detrás del palo.
COLA_U_AL_FINAL = {("fugitivo", 3)}
ACOSTAR_VEL = 14.0    # d/s: la mano que dobla la cola (`_acostar_u`), que no enseña nada: la U tarda unos 4,5 s
ACOSTAR_ARRANCA = 0.5 # s: lo que tarda en llegar a esa velocidad, y en parar
ACOSTAR_PUNTA = 3.0   # d: lo que la mano ya lleva de vuelta de la U al terminar de doblarla
# Los pasos en que, ya enhebrado, la cuerda va a su lugar de a poco, en estos s, antes de asentarse. En el
# fugitivo 4, el lazo que queda bajo el palo termina a 4,1 d de la pose, y al empezar a asentar saltaba 1,4 d
# en un cuadro (0,6 en el que aprobó Gabriel). En 0,8 s, 0,26 d; en 1,5 s, 0,17, y va casi a la mitad de la
# velocidad (21 dic).
ACOMODA = {("fugitivo", 4): 1.5}
ACOMODA_ENTRA = 0.2   # s: lo que tarda en entrar el resorte, para no tirar de golpe
# Los pasos que, asentados una vez, van a la pose sin motor en estos s, saliendo y llegando despacio, y no siguen
# asentándose (ASENTAR_MAS). En la eslinga de barril 4, el roce sujeta la cuerda que pasa por debajo del balde a 0,53 d
# de la pose: el motor tardaba 5,4 s en acercarla, casi quieta, y con ACOMODA, 5,9 (23 dic).
ACERCA = {("eslinga-de-barril", 4): 0.6}
ACERCA_HASTA = 0.6    # d: en ellos, lo más lejos que puede quedar la cuerda (en los demás, LIMITE_FIN)
# Los pasos en que el comienzo del lazo donde espera la cuerda de más (la bolsa) baja a su lugar girando,
# tramo por tramo, y no nodo a nodo en línea recta. Tensor ajustable 2: en línea recta, a mitad de camino
# medía 0,82 de la cuerda, y lo que sobraba se arrugaba en una onda (doblaba 59° en 1,6 d; 21 dic).
LAZO_GIRA = {("tensor-ajustable", 2)}
LAZO_GIRA_ANTES = 6.0  # d: desde cuánto antes del lazo
# (nudo, paso): el firme que forma un aro lo hace torciéndose en una espiral que se cierra (`_guia_aro`). En línea
# recta de la cuerda estirada al aro, ese pedazo medía 0,65 de la cuerda a mitad de camino, y los 3,8 d que
# sobraban se arrugaban en tres o cuatro ondas (la margarita en el tendedero, 21 dic).
ARO_ESPIRAL = {("margarita", 3), ("margarita", 5)}
ARO_BAJA = 5.0         # d: en cuánto, después del aro, vuelve a la mesa lo que la espiral sube
DOBLA_DESDE = 0.3     # la U chica que se dobla, en parte de la U entera (`_doblado`)
DOBLA_RECTO = 7.0     # d: lo que sale derecho más allá de donde se dobla, antes de doblar
# Los pasos en que la punta enhebra sin ir más despacio junto a los cruces (VEL_CRUCE). Fugitivo 4 (Gabriel,
# 21 dic: «Liberación y fugitivo»): nueve cruces nuevos en 48 d, y la punta pasaba 6 s dando vueltas sobre el
# palo; enhebrar duraba 12,5 s. La liberación rápida 4 no: así enhebraba en 8 s en vez de 12, pero al empezar
# la cuerda suelta guiada se amontonaba en un rollo 2,5 s (Gabriel, 21 dic: «Sí, vuelve», al del 19 dic).
ENHEBRA_SEGUIDO = {("fugitivo", 4)}
DOBLA_VEL = 4.0       # d/s: la mano que tira mientras se dobla (la punta, que vuelve, va unas 2,5 veces más rápido)
COLA_U_MIN = 10.0      # d: la cola más corta que va en U; la de menos sigue acostada derecha (`_cola`)
COLA_U_MARGEN = 14.0   # d: la U no sale de lo que ocupa el nudo terminado, visto desde arriba, más esto
COLA_U_RADIOS = (3.0, 4.0, 5.0)   # d: el radio de la vuelta de la U
COLA_LIBRE = 1.5       # d: lo más cerca que la cola acostada pasa de la cuerda, vista desde arriba
COLA_JUNTO = 1.05      # d: lo que puede acercarse en su comienzo, junto a la punta de la ficha
COLA_ARRANQUE = 2.0    # d: lo que tarda en apartarse hasta COLA_LIBRE
COLA_AIRE_SOBRE = 2.0  # d: la cola que va por el aire (`_cola_aire`), sobre lo más alto de la cuerda
COLA_AIRE_LIBRE = 1.2  # d: lo más cerca que pasa de la cuerda, en el espacio
CAMARA_AZ = -0.32      # la cámara de los nudos libres (`video.AZ`): mira desde el frente, un poco a la izquierda
COLA_ATRAS = math.radians(45)   # la cola que cae encima prueba al final las que van a menos de esto de alejarse de ella
COLA_ATRAS_ACOSTADA = math.radians(30)   # y la acostada, a menos de esto (`_giros_cola`)
COLA_ENCIMA = 1.05     # d: la cola que cae encima de la cuerda (`_cola_encima`) va a esto de su eje
COLA_CAIDA = 0.15      # 1/d: donde cruza, cae en una parábola z = alto − COLA_CAIDA·u² (radio 3,3 d)
COLA_SUBE = 0.6        # 1/d: y sube a cruzar en una más cerrada (1 d en 1,3 d): la punta la sostiene
SOLIDO_ALTO = 30.0     # d: hasta esta altura se mira si la cola pasa bajo el anfitrión
TOL_FICHA = 0.02       # d: el tramo de la ficha, a esto de la ficha (fuera de la bolsa)
# La bolsa (T21c). Antes, la cola que no cabía en la mesa subía en arco fuera del cuadro: en el
# paso 3 del as de guía, 25 d en diagonal sobre el nudo (Gabriel, 27 nov).
BOLSA_MARGEN = 0.75    # d: la bolsa empieza y termina a esto de un cruce, que no se mueve
BOLSA_PUNTA = 3.0      # d: y a esto de la punta de la ficha, que queda como la dibuja la ficha
BOLSA_RAMPA = 3.0      # d: lo que puede meterse en la cuerda que el paso no movió (la del paso
                       # anterior): la bolsa se llena con la cuerda que la punta trae
BOLSA_MIN = 4.0        # d: el tramo libre más corto que puede hacer de bolsa
BOLSA_VECINOS = 2.0    # d: lo que sigue a la bolsa a lo largo de la cuerda no cuenta para su holgura
COINCIDE = 0.25        # d: los pasos de un grupo comparten la bolsa donde quedan a menos de esto
TOL_CINTA = 0.3        # d: la punta de A está en el camino de B, vista desde arriba,
ALTO_CINTA = 1.0       # y a lo sumo esto más alta o más baja: en el paso 6 del as de guía la punta
                       # descansa en la mesa y el paso 7 pasa por ahí sobre un cruce (0,67 d más
                       # alto sin el motor); la mano la levanta al arrancar
PINZA = 1.5            # d: la mano toma la cuerda a esto de la punta, así que la punta se ve
PUNTA_GUIA = 2.0       # d: lo que lleva la mano, desde la punta
ENTRADA = 2.5          # d: la punta entra al camino nuevo esto antes de su primer cruce nuevo
ENTRADA_MIN = 1.5      # d: y al menos esto después de donde el paso se separa del anterior
ENTRADA_JUSTA = 0.5    # d: con un cruce nuevo cerca, la entrada puede quedar a esto (`_entrada`)
MEZCLA = 2.0           # d: lo que tarda el aire en juntarse con el camino a la entrada
# Con `PoseVideo.gira` (los nudos de dos cuerdas; Gabriel, 19 dic, del pescador doble: «Sí, los tres»): por el aire, la
# mano lleva la punta derecho a la entrada (visto desde arriba; `_aire_derecho`) y gira lo que lleva acostado, de lado,
# de hacia donde miraba la punta a la dirección de la entrada (`_rumbo_girando`): no la da vuelta. La cuerda que la
# sigue se va aflojando y la U queda abierta y acostada en la mesa, detrás. Con el camino de siempre (`_aire`), que
# sale subiendo y da la vuelta por arriba con radio 0,25 a 1,1 d, la mano daba vuelta la punta parada, y la cuerda,
# tirante hasta la mano, le llegaba de lado: hasta 99° en el paso 6 del pescador doble (un gancho). Dar la vuelta de
# lado (851ca3f) o en un arco ancho (a53e328) lo empeoraba (119° y 116°): con la cuerda tirante la U queda en la mano.
GIRA_ACUESTA = 1.0     # d: lo que anda la punta mientras lo que lleva la mano se acuesta
GIRA_JUNTA = 2.0       # d: y antes de la entrada, mientras se junta con el camino
GIRA_LLEGA = 3.0       # d: la punta llega a la entrada por su dirección desde esto antes
ALCANCE = 0.995        # por el aire, con la cola tirante, la punta no se aleja del nudo más que
                       # esto del largo de la cuerda suelta que va entre los dos (`_al_alcance`)
ALCANCE_FRENO = 0.002  # y frena en esto del largo antes de llegar ahí
VEL_AIRE = 10.0       # d/s: la mano que trae la punta por el aire (no enseña nada: rápido)
VEL_TIRAR = 10.0       # d/s: la mano que tira de la cola, ya enhebrada
TIRAR_LENTO = 12.0     # d: si al tirar la cuerda se estira, se repite con estos últimos d a
VEL_TIRAR_LENTO = 2.5  # d/s: esta velocidad. En el paso 3 de la cornamusa, la cuerda que da la
                       # vuelta al cuerno se atrasa por el roce y la pierna que vuelve a su lugar
                       # la estiraba un 2,7 %; con 8 d, un 0,55 %, y con 12, un 0,16 % (8 dic)
SUAVIZAR = 2.5         # d: los cambios de velocidad de la mano se reparten en esto (dos veces);
                       # con 1 d, la punta llegaba a frenar 80 d/s² al pasar de 10 a 2,5 d/s
ARRANQUE_LARGO = 0.5   # s: lo que tardan el arranque y el frenado (de quinto grado)
VISC_LIBRE = 0.0       # N·s/d: el aire casi no frena la cuerda suelta, que cuelga y cae
FLOJO = 3.0            # d: con menos cuerda por pasar, la de la entrada vuelve a su lugar
ENTRA = 1.0            # d: lo que tarda en entrar el resorte de la cuerda que pasa la entrada
ASENTAR = 0.4          # s: al final, los resortes suben hasta RESORTE_FIN
RESORTE_FIN = 50.0     # N/d
ACERCAR_FIN = 0.15     # s: de donde quedó la cuerda a la pose exacta
REBOTE = 1.0           # d: si la punta del motor se aparta más de esto de la de la guía, rebota
LANZA = 2.0            # d: si al tirar la cuerda suelta sube más que esto por encima de donde estaba al
                       # empezar y de donde queda, el motor la lanzó (`animar_largo`)
# Los pasos en que eso se mide, y la cuerda suelta se guía, ya desde el enhebrar. Fugitivo 2 (Gabriel, 19
# dic: «el movimiento se ve poco natural»; «Sí, el B»): al subir la punta sobre el palo para enhebrar, el
# motor lanzaba la cuerda que todavía no pasó (87 d, suelta) a 16,7 d de alto, unos 6 s; con la mano más
# despacio por lo bajo, igual (17,0 d). Liberación rápida 4 (Gabriel, 19 dic: «Sí, con el B»): al enhebrar,
# la cuerda que todavía no pasó subía en un lazo alto, a 7,6 d.
RECOGER_ENHEBRAR = {("fugitivo", 2), ("nudo-de-liberacion-rapida", 4)}
# De ellos, los que lo miden ya desde el aire: en la liberación rápida 4, el lazo empieza a subir mientras
# la punta baja hacia el palo, antes de enhebrar; medido desde el enhebrar, ya iba a 5,6 d y subía solo
# 2,1 d más. Ahí la guía lo toma cuando ya subió RECOGER_SUBIDO desde el valle antes de subir del todo
# (`_desde_el_valle`): tomado desde lo más bajo (0,1 s) o antes de 4,9 s, el lazo pasaba por debajo de la
# cuerda del cruce 3 y terminaba encima de ella, a 1,3 d de la pose; desde 4,9 s, bien.
RECOGER_AIRE = {("nudo-de-liberacion-rapida", 4)}
RECOGER_SUBIDO = 1.5   # d
# Los pasos en que el lazo también se guía al tirar aunque el anfitrión no sea un palo acostado. Cornamusa 4 (Gabriel, 24 dic:
# «Sí, cámbialo», por el que no se enrosca): el motor levantaba el lazo a 7,2 d, y en el aire se doblaba sobre sí mismo 1,9 s y
# se deshacía de golpe. Los demás pasos en que la cuerda sube sin un palo (los 2 y 3 de la cornamusa, el 3 del nudo aguja) están
# aprobados como están.
RECOGER_SIN_PALO = {("vuelta-de-cornamusa", 4)}
LIMITE_FIN = 0.3       # d: lo más lejos de la pose que puede quedar antes de acercarla
ASENTAR_FIRME_HASTA = 1.0  # d: el asentado firme se prueba solo si la cuerda queda a esto o menos (`animar_largo`)
ASENTAR_MAS = (0.6, 1.4, 3.0)   # s: si al asentarse la cuerda queda más lejos que eso, sigue asentándose (la
                               # tercera tanda, por el fugitivo 4: quedaba a 0,31 d, 9 dic)
                       # lo primero más con RESORTE_FIN (la cuerda suelta que se corrió mientras pasaba
                       # la punta, como en el paso 4 de la liberación rápida), y si todavía, lo segundo
                       # (en el paso 2 del fugitivo, la cuerda que baja por detrás del palo se acercaba
                       # despacio y quedaba a 0,39 d con 0,6 s; con 2 s, a 0,03 d, 8 dic)


def _suave5(x):
    """El paso de quinto grado: velocidad y aceleración nulas en las dos puntas."""
    x = np.clip(x, 0.0, 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


def _integral5(x):
    """La integral de `_suave5` desde 0 (vale 1/2 en 1)."""
    x = np.clip(x, 0.0, 1.0)
    return x ** 4 * (x * (x - 3) + 2.5)


@dataclass
class PoseVideo:
    """La pose de un paso en el video con largo fijo (T21b). La cuerda entera X (N, 3) mide lo
    mismo en todos los pasos: el depósito de firme (σ < o), el tramo que dibuja la ficha (de o a
    `fin`, la ficha remuestreada) y la cola de más acostada (después de `fin`). Si la cola no cabe
    en la mesa, no hay cola: la cuerda de más espera en la bolsa, dentro del tramo de la ficha, y
    `mapa` dice dónde queda en el video cada punto de la ficha (T21c)."""
    n: int
    X: np.ndarray
    h: float
    o: float
    largo: float               # el de la ficha
    cola: float                # la cola acostada después de la punta de la ficha
    ficha: np.ndarray
    h_ficha: float
    resaltado: tuple | None    # en σ
    esperada: tuple | None
    modo: str | None = None    # cómo se llega desde la pose anterior: «punta» o «firme»
    r1: int | None = None      # en «punta», el primer nodo de la ficha que cambia
    bolsa: tuple | None = None         # (a, b, sobra): la bolsa en σ y la cuerda de más que guarda
    bolsa_ficha: tuple | None = None   # (a, b): la misma, en σ de la ficha
    enhebra: bool = True               # en «punta», si la punta pasa por algún cruce nuevo
    mapa: tuple | None = None          # (s de la ficha, σ): sin bolsa, σ = o + s
    visible: float | None = None       # en una plantilla (T21d), hasta dónde se ve la cuerda (σ): lo
                                       # de después está todavía en la mano
    paso: object | None = None         # el paso de su trazado, si no es el de la especificación: los
                                       # del nudo terminado con el error (`error.terminado`)
    encima: bool = False               # si la cola de más cae encima de lo que cruza (`_cola_encima`)
    aire: bool = False                 # o, si ni así cabe, va por el aire (`_cola_aire`)
    rehace: bool = False               # en una plantilla, si se llega rehaciendo lo que ya se veía, y no
                                       # tendiendo cuerda nueva desde la mano (`_poses_plantilla_rehace`)
    recoge: bool = False               # y si para eso la mano recoge la cuerda y la vuelve a tender
                                       # (`_tramo_plantilla_recoge`)
    arco: bool = False                 # si la punta que viene de lejos va por el arco de siempre y no
                                       # por lo bajo (`AIRE_ARCO`)
    pegado: bool = False               # si la punta va por el aire lo más baja que puede (`AIRE_PEGADO`)
    recoge_antes: bool = False         # si la cuerda suelta se guía ya desde el enhebrar, y no solo al
                                       # tirar (`RECOGER_ENHEBRAR`)
    recoge_aire: bool = False          # y si ya desde el aire (`RECOGER_AIRE`)
    recoge_sin_palo: bool = False      # si se guía al tirar aunque el anfitrión no sea un palo (`RECOGER_SIN_PALO`)
    dobla_u: bool = False              # si la vuelta de la cola en U se forma quieta (`COLA_U_DOBLA`)
    sin_u: np.ndarray | None = None    # en COLA_U_AL_FINAL, la pose antes de acostar la cola en U
    acomoda: float = 0.0               # s: lo que tarda la cuerda en ir a su lugar antes de asentarse (`ACOMODA`)
    acerca: float = 0.0                # s: lo que tarda en ir a la pose sin motor, en vez de seguir asentándose (`ACERCA`)
    lazo_gira: bool = False            # si el comienzo del lazo baja girando, sin encogerse (`LAZO_GIRA`)
    aro_espiral: bool = False          # si el aro del firme se forma en una espiral que se cierra (`ARO_ESPIRAL`)
    seguido: bool = False              # si enhebra sin ir más despacio junto a los cruces (`ENHEBRA_SEGUIDO`)
    apretar: list | None = None        # el nudo terminado apretándose: los estados que sigue la guía
                                       # (`_tramo_apretar`, `aprieta_como_ficha`)
    doblar: bool = False               # si se llega doblando la cuerda en Z (`DOBLAR`)
    barre: float | None = None         # si la cola gira entera, aunque sea más de media vuelta: su radio (`BARRER`)
    abierto: float = 0.0               # el radio de la curva con que sale la punta por lo bajo (`AIRE_ABIERTO`); 0, la de siempre
    gaza_arco: bool = False            # si la gaza por el chicote cambia también el arco hasta la cola (`GAZA_CON_ARCO`)
    saca: bool = False                 # si salen gazas que crecen con la cuerda del firme (`SACAR_GAZAS`)
    lazo: tuple | None = None          # si un lazo entero da media vuelta: cómo, y su medida (`LAZOS`, nudos/lazos.py)
    intermedia: object | None = None   # la pose por la que se llega a esta (`video.intermedias`, `_pose_intermedia`)
    sigue: object | None = None        # en una plantilla, los estados de `intermedia` (la de la ficha) a esta, que
                                       # sigue apretando (`_pose_que_sigue`)
    al_final: bool = False             # si la cuerda que gana entra por el final, que es otro firme
                                       # (`FIRME_AL_FINAL`)
    corre: bool = False                # si en el modo «firme» va con la cuerda que corre por su camino
                                       # (`FIRME_CORRE`), o en una plantilla, si así rehace lo que ya
                                       # se veía (`REHACE_CORRE`)
    dobla_atras: bool = False          # en una plantilla, si lo que ya se veía se dobla hacia atrás
                                       # (`REHACE_DOBLA`, `_doblez`)
    desliza: bool = False              # en una plantilla, si lo que ya se veía corre por su camino mientras
                                       # se traslada (`REHACE_DESLIZA`, `_deslizado`)
    gira: bool = False                 # si la mano lleva la punta derecho y la gira de lado (`_aire_derecho`): solo en
                                       # los nudos de dos cuerdas

    @property
    def puntos(self) -> np.ndarray:
        return self.X

    def en_video(self, s: float) -> float:
        """El σ del video del punto de la ficha a s de su comienzo."""
        if self.mapa is None:
            return self.o + float(s)
        return float(np.interp(s, self.mapa[0], self.mapa[1]))

    @property
    def fin(self) -> float:
        """El σ de la punta de la ficha."""
        return self.en_video(self.largo)

    def tramo_ficha(self) -> tuple[int, int]:
        """El primer y el último nodo dentro del tramo de la ficha."""
        a = int(math.ceil(self.o / self.h - 1e-9))
        b = min(len(self.X) - 1, int(math.floor(self.fin / self.h + 1e-9)))
        return a, b


def _direccion(X, h, punta: bool, largo: float = 0.6) -> np.ndarray:
    """La dirección (vista desde arriba) con que sale la cuerda por la punta o por el firme."""
    m = max(1, min(len(X) - 1, int(round(largo / h))))
    d = (X[-1] - X[-1 - m]) if punta else (X[0] - X[m])
    d = np.asarray(d[:2], float)
    return d / max(float(np.linalg.norm(d)), 1e-12)


def _atras(t0, g: float, margen: float) -> bool:
    """Si la cola que sale con la dirección t0 y dobla `g` termina a menos de `margen` de alejarse
    derecho de la cámara de los nudos libres (`video.AZ`)."""
    lejos = math.atan2(math.cos(CAMARA_AZ), -math.sin(CAMARA_AZ))
    d = (math.atan2(t0[1], t0[0]) + g - lejos + math.pi) % (2 * math.pi) - math.pi
    return abs(d) < margen


def _giros_cola(t0, margen: float) -> list[float]:
    """Las direcciones en que se prueba una cola (`_cola`, `_cola_encima`): seguir derecho, o
    doblar de a 15° a un lado y al otro, y al final las que terminan a menos de `margen` de alejarse
    derecho de la cámara: así acostada, en el video parece un palo parado (el chicote del paso 3 del
    nudo aguja y el del paso 4 del ballestrinque doble). Gabriel, 9 dic: en la que cae encima, con
    COLA_ATRAS («Sí, apruebo», en el nudo aguja), y en la acostada, con COLA_ATRAS_ACOSTADA («Sí, en
    los 15»: cambian 15 nudos, solo en el video)."""
    giros = [0.0] + [s * math.radians(a) for a in range(15, 181, 15) for s in (1.0, -1.0)]
    if not _atras(t0, 0.0, margen):
        return sorted(giros, key=lambda g: _atras(t0, g, margen))
    # Si seguir derecho se aleja de la cámara, todas las poses salen hacia el mismo lado (a la
    # izquierda, vista desde ella): en el tensor, la cola de la pose 1 salía a 42° y la de la 2 a
    # 108°, y en el paso 2 la mano barría los 111 d de cola por un arco, a 58 d/s.
    lejos = math.atan2(math.cos(CAMARA_AZ), -math.sin(CAMARA_AZ))
    base = math.atan2(t0[1], t0[0])

    def derecha(g):
        return (base + g - lejos + math.pi) % (2 * math.pi) - math.pi < 0

    return sorted(giros, key=lambda g: (_atras(t0, g, margen), derecha(g)))


def _giros_fuera(solido, p0, t0, largo: float, giros, apoyo: float) -> list[float]:
    """Con la punta sobre el anfitrión, la cola acostada prueba primero las direcciones que lo
    dejan antes (vistas desde arriba, de a 1 d); entre ellas, las que salen de costado (doblando
    cerca de 90°) y, al final, la que viene hacia la cámara (hacia quien ata). En el paso 1 del
    ballestrinque doble, la cola seguía el palo y salía por su punta, y en el paso 2 la mano la
    traía de vuelta por todo el palo (Gabriel, 9 dic: «directo alrededor del palo»). Así baja por
    el costado, junto a la punta, y se aleja del palo derecho. Solo en el palo acostado (`Poste`):
    en la eslinga de barril cambiaba la pose 2, que el motor tarda horas en atar."""
    hacia = math.atan2(-math.cos(CAMARA_AZ), math.sin(CAMARA_AZ))
    base = math.atan2(t0[1], t0[0])

    def clave(g):
        # Primero las que dejan el palo antes, después las que no se alejan de la cámara
        # (`_giros_cola`), las que salen de costado y la que viene hacia ella.
        pts, u = _camino_cola(p0, t0, min(largo, 12.0), g, paso=0.25)
        fuera = [_bajo_solido(solido, np.array([[*q, apoyo]])) <= 0.0 for q in pts]
        sale = float(u[fuera.index(True)]) if True in fuera else math.inf
        d = abs((base + g - hacia + math.pi) % (2 * math.pi) - math.pi)
        return (math.ceil(sale) if math.isfinite(sale) else math.inf, _atras(t0, g, COLA_ATRAS_ACOSTADA),
                round(abs(abs(g) - math.pi / 2), 3), d)

    return sorted(giros, key=clave)


def _camino_cola(p0, t0, largo: float, giro: float, radio: float = COLA_RADIO, paso: float = 0.05):
    """Una cola sobre la mesa desde p0 con la dirección t0: dobla `giro` radianes con `radio` y
    sigue recta. Da los puntos (M, 2) y su largo desde p0."""
    u = np.arange(0.0, largo + paso, paso)
    izq = np.array([-t0[1], t0[0]]) * (1.0 if giro >= 0 else -1.0)
    a_fin = abs(giro)
    arco = a_fin * radio
    a = np.minimum(u, arco) / radio
    pts = p0 + radio * (np.sin(a)[:, None] * t0 + (1 - np.cos(a))[:, None] * izq)
    d = math.cos(a_fin) * t0 + math.sin(a_fin) * izq
    recto = u > arco
    pts[recto] += (u[recto] - arco)[:, None] * d
    return pts, u


def _bajo_solido(solido, P) -> float:
    """Cuánto queda P, visto desde arriba, bajo el anfitrión o sobre él: lo más que entraría en él
    a alguna altura, hasta SOLIDO_ALTO (0 si a ninguna)."""
    if solido is None or not len(P):
        return 0.0
    Q = np.array(P, float)
    hondo = 0.0
    for z in np.arange(0.25, SOLIDO_ALTO, 0.25):
        Q[:, 2] = z
        hondo = max(hondo, float(solido.penetracion(Q)))
    return hondo


def _debajo(solido, p):
    """Si el punto p queda bajo el anfitrión (True), sobre él (False) o a su costado o fuera de él
    (None), mirando la altura que el anfitrión ocupa ahí, visto desde arriba: la cuerda que sube
    pegada a la cara del poste queda a su costado."""
    zs = np.arange(0.25, SOLIDO_ALTO, 0.25)
    dentro = [z for z in zs if solido.penetracion(np.array([[p[0], p[1], z]])) > 0]
    if not dentro or max(dentro) - min(dentro) < 1.0:     # fuera, o en el borde
        return None
    medio, ancho = (min(dentro) + max(dentro)) / 2, max(dentro) - min(dentro)
    if p[2] < medio - ancho / 4:
        return True
    if p[2] > medio + ancho / 4:
        return False
    return None


def _primero_debajo(solido, P) -> bool:
    """Si la cuerda P pasa primero por debajo del anfitrión o por encima: en el primer punto que
    queda bajo él o sobre él (`_debajo`)."""
    if solido is None:
        return False
    for p in np.asarray(P, float):
        d = _debajo(solido, p)
        if d is not None:
            return d
    return False


def _cola(Xf, hf, largo: float, otros, solido=None, camara: bool = True, radio: float = COLA_RADIO):
    """La cola de más que sale de la punta de la ficha Xf, con la dirección de su último tramo,
    acostada sobre la mesa en la primera dirección (seguir derecho, o doblar de a 15° a un lado y
    al otro) que, vista desde arriba, no pasa a menos de COLA_LIBRE de la cuerda ni, donde ya está
    sobre la mesa, bajo el anfitrión (`solido`): en el paso 1 del ballestrinque, la cola pasaba
    bajo el poste, y la primera vuelta quedaba enredada en él (el atado de los 33, 6 dic). Da los
    puntos (M, 3) y su largo desde la punta (en el espacio), o None si no cabe en ninguna:
    entonces la cuerda de más espera en una bolsa (`_bolsas`). Sin `camara`, prueba las
    direcciones en orden, sin dejar al final las que se alejan de la cámara (`_giros_cola`): la
    cola que va bajo el poste porque el paso siguiente empieza por ahí (`poses_video`). `radio` es
    el de la curva con que toma su dirección (`COLA_ABIERTA`)."""
    from scipy.spatial import cKDTree
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    # La pendiente con que llega la punta (la que baja de un cruce): la cola la sigue, sin codo.
    pend0 = float((Xf[-1, 2] - Xf[-2, 2]) / max(np.linalg.norm(Xf[-1, :2] - Xf[-2, :2]), 1e-9))
    # La altura a la que descansa la cuerda suelta sobre la mesa (con el motor, unos 0,55 d: el
    # contacto con la mesa equilibra su peso), la de lo que la ficha tiene apoyado. Con 0,5, al
    # soltar la cola el contacto la subía a 0,6 en un cuadro y volvía a bajar.
    sobre_mesa = Xf[Xf[:, 2] < 0.6, 2]
    apoyo = float(np.clip(np.median(sobre_mesa), 0.5, 0.6)) if len(sobre_mesa) else 0.5
    lejos = int(round(3.0 / hf))
    duros = [Xf[:max(0, len(Xf) - 1 - lejos)]] + [np.asarray(o, float) for o in otros if len(o)]
    duros = np.vstack(duros)
    giros = _giros_cola(t0, COLA_ATRAS_ACOSTADA if camara else 0.0)

    def a_la_mesa(u):
        """La altura de la cola acostada: sale con la pendiente de la punta y se apoya en la
        mesa (una cúbica de Hermite)."""
        if abs(z0 - apoyo) < 1e-6 and abs(pend0) < 1e-6:
            return np.full(len(u), apoyo)
        Ld = max(0.4, 2.0 * abs(z0 - apoyo) / max(abs(pend0), 0.5))
        t = np.clip(u / Ld, 0.0, 1.0)
        z = ((2 * t ** 3 - 3 * t ** 2 + 1) * z0 + (t ** 3 - 2 * t ** 2 + t) * pend0 * Ld
             + (-2 * t ** 3 + 3 * t ** 2) * apoyo)
        return np.maximum(z, apoyo)    # nunca más abajo de donde descansa

    plano = cKDTree(duros[:, :2]) if len(duros) else None
    # Lo que ya está sobre la mesa no se mete bajo el anfitrión más que la punta (que puede estar
    # ya bajo su borde), salvo en la vuelta del comienzo, que dobla COLA_RADIO: en el paso 1 del
    # ballestrinque, la punta mira al poste a 0,9 d de él, y la cola vuelve hacia quien ata.
    hondo = _bajo_solido(solido, Xf[-1:]) + 0.05
    from .anfitrion import Poste
    if isinstance(solido, Poste) and _debajo(solido, Xf[-1]) is False:
        giros = _giros_fuera(solido, p0, t0, largo, giros, apoyo)
    for g in giros:
        pts, u = _camino_cola(p0, t0, largo, g, radio)
        pide = COLA_JUNTO + (COLA_LIBRE - COLA_JUNTO) * np.clip(u / COLA_ARRANQUE, 0, 1)
        if plano is None or np.all(plano.query(pts)[0] >= pide):
            P = np.column_stack([pts, a_la_mesa(u)])
            if solido is not None:
                mesa = P[:, 2] <= apoyo + 0.25
                vuelta = u <= abs(g) * radio
                if (_bajo_solido(solido, P[mesa & ~vuelta]) > hondo
                        or _bajo_solido(solido, P[mesa & vuelta]) > hondo + radio):
                    continue
                # Ni al bajar a la mesa entra en él: en el paso 1 del ballestrinque doble, la punta
                # está sobre el poste, y la cola que seguía derecho bajaba por dentro de él (0,82 d).
                if np.any(~mesa) and float(solido.penetracion(P[~mesa])) > 0.05:
                    continue
            return P, _largos_acum(P)
    return None


def _camino_tramos(p0, t0, tramos, paso: float = 0.25):
    """Un camino sobre la mesa desde p0 con la dirección t0, por `tramos`: («giro», radianes, radio)
    o («recto», largo). Da los puntos (M, 2) y su largo desde p0."""
    d = np.asarray(t0, float) / max(float(np.linalg.norm(t0)), 1e-12)
    p = np.asarray(p0, float).copy()
    pts = [p.copy()]
    for t in tramos:
        if t[0] == "recto":
            n = max(1, int(round(t[1] / paso)))
            pts += [p + d * (t[1] * i / n) for i in range(1, n + 1)]
            p = pts[-1].copy()
            continue
        ang, R = t[1], t[2]
        if abs(ang) < 1e-9:
            continue
        izq = np.array([-d[1], d[0]]) * (1.0 if ang > 0 else -1.0)
        c = p + izq * R
        r0 = p - c
        n = max(2, int(round(abs(ang) * R / paso)))
        for i in range(1, n + 1):
            ca, sa = math.cos(ang * i / n), math.sin(ang * i / n)
            pts.append(c + np.array([ca * r0[0] - sa * r0[1], sa * r0[0] + ca * r0[1]]))
        p = pts[-1].copy()
        ca, sa = math.cos(ang), math.sin(ang)
        d = np.array([ca * d[0] - sa * d[1], sa * d[0] + ca * d[1]])
    Q = np.array(pts)
    return Q, _largos_acum(np.column_stack([Q, np.zeros(len(Q))]))


def _cola_u(Xf, hf, largo: float, otros, solido, meta, caja):
    """La cola de más de los nudos de COLA_EN_U, acostada en U junto al nudo (Gabriel, 16 dic, de la
    presilla de alondra: «el movimiento cuando pasa por el poste se ve poco natural»). Acostada
    derecha (`_cola`), la de la presilla salía hasta 43 d del poste, fuera del cuadro, y la mano la
    traía de vuelta por el aire: la punta recorría 95 d en el paso 2. Así queda como la deja una mano
    que la suelta junto al nudo: dobla con COLA_RADIO, sigue derecho, da la vuelta (COLA_U_RADIOS) y
    vuelve, con la punta lo más cerca de `meta` (donde empieza el paso siguiente, vista desde arriba),
    dentro de `caja` (x0, x1, y0, y1), sin pasar a menos de COLA_LIBRE de la cuerda ni de sí misma,
    ni rodear el firme (que sigue más allá de su extremo, fuera del cuadro), ni pasar bajo el
    anfitrión. Da lo mismo que `_cola`, o None si no cabe."""
    from scipy.spatial import cKDTree
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    pend0 = float((Xf[-1, 2] - Xf[-2, 2]) / max(np.linalg.norm(Xf[-1, :2] - Xf[-2, :2]), 1e-9))
    sobre_mesa = Xf[Xf[:, 2] < 0.6, 2]
    apoyo = float(np.clip(np.median(sobre_mesa), 0.5, 0.6)) if len(sobre_mesa) else 0.5
    lejos = int(round(3.0 / hf))
    otros = [np.asarray(o, float) for o in otros if len(o)]
    cuerda = np.vstack(otros + [Xf])
    m = max(1, int(round(3.0 / hf)))
    tf = cuerda[0, :2] - cuerda[min(m, len(cuerda) - 1), :2]
    tf = tf / max(float(np.linalg.norm(tf)), 1e-12)
    firme = cuerda[0, :2] + np.arange(0.5, 40.0, 0.5)[:, None] * tf
    duros = np.vstack([np.vstack(otros + [Xf[:max(0, len(Xf) - 1 - lejos)]])[:, :2], firme])
    plano = cKDTree(duros)
    hondo = _bajo_solido(solido, Xf[-1:]) + 0.05
    meta = np.asarray(meta, float)
    mejor = None
    for g1 in np.radians(np.arange(-180, 181, 15)):
        a1 = abs(g1) * COLA_RADIO
        for r1 in np.arange(0.0, largo, 1.0):
            for g2 in np.radians([-180, -135, -90, 90, 135, 180]):
                for R2 in COLA_U_RADIOS:
                    r2 = largo - a1 - r1 - R2 * abs(g2)
                    if r2 < 0:
                        continue
                    Q, u = _camino_tramos(p0, t0, [("giro", g1, COLA_RADIO), ("recto", r1), ("giro", g2, R2),
                                                   ("recto", r2)])
                    if not np.all((Q[:, 0] >= caja[0]) & (Q[:, 0] <= caja[1])
                                  & (Q[:, 1] >= caja[2]) & (Q[:, 1] <= caja[3])):
                        continue
                    pide = COLA_JUNTO + (COLA_LIBRE - COLA_JUNTO) * np.clip(u / COLA_ARRANQUE, 0, 1)
                    if np.any(plano.query(Q)[0] < pide):
                        continue
                    if solido is not None:
                        vuelta = u <= a1 + 0.5
                        if (_bajo_solido(solido, np.column_stack([Q[~vuelta], np.full((~vuelta).sum(), apoyo)])) > 0.0
                                or _bajo_solido(solido, np.column_stack([Q[vuelta], np.full(vuelta.sum(), apoyo)]))
                                > hondo + COLA_RADIO):
                            continue
                    if any(abs(u[i] - u[j]) > math.pi * COLA_LIBRE
                           for i, j in cKDTree(Q).query_pairs(COLA_LIBRE)):
                        continue
                    costo = (float(np.linalg.norm(Q[-1] - meta)) + 0.05 * float(np.ptp(Q[:, 0]) + np.ptp(Q[:, 1]))
                             + 0.01 * math.degrees(abs(g1) + abs(g2)))
                    if mejor is None or costo < mejor[0]:
                        mejor = (costo, Q, u)
    if mejor is None:
        return None
    _, Q, u = mejor
    # La altura, como en `_cola`: sale con la pendiente de la punta y se apoya en la mesa.
    if abs(z0 - apoyo) < 1e-6 and abs(pend0) < 1e-6:
        z = np.full(len(u), apoyo)
    else:
        Ld = max(0.4, 2.0 * abs(z0 - apoyo) / max(abs(pend0), 0.5))
        t = np.clip(u / Ld, 0.0, 1.0)
        z = np.maximum((2 * t ** 3 - 3 * t ** 2 + 1) * z0 + (t ** 3 - 2 * t ** 2 + t) * pend0 * Ld
                       + (-2 * t ** 3 + 3 * t ** 2) * apoyo, apoyo)
    P = np.column_stack([Q, z])
    return P, _largos_acum(P)


def _cola_encima(Xf, hf, largo: float, otros, solido=None):
    """La cola de más que no cabe acostada ni en una bolsa (el atado de los 33, 8 dic): la mano la
    deja caer (Gabriel, 9 dic: en el paso 3 del nudo aguja, «Que lo deje caer»), y queda acostada
    en la primera dirección que cabe, como `_cola`, pero encima de lo que cruza: de la cuerda, a
    COLA_ENCIMA de su eje, y del anfitrión, apoyada en él. Donde cruza, sube y baja en una
    parábola (COLA_CAIDA), sin codos. En el nudo aguja, la punta queda dentro de un seno cerrado, y
    la cola sale por encima de él; en la vuelta de braza, la eslinga de barril y el ballestrinque
    doble la punta está sobre el palo o el barril, y la cola baja apoyada en él. No pasa a menos de
    dmin de la cuerda (salvo al arrancar, que puede ir tan cerca como la punta) ni entra en el
    anfitrión. Da los puntos (M, 3) y su largo desde la punta, o None."""
    from scipy.spatial import cKDTree

    from .fisica.contacto import DMIN, VECINOS
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    # Sale con la pendiente de la punta: en el paso 2 de la vuelta de braza, la punta baja del palo,
    # y la cola que salía horizontal hacía un codo que apartaba la cuerda 0,04 d de la ficha.
    pend0 = float(np.clip((Xf[-1, 2] - Xf[-2, 2]) / max(np.linalg.norm(Xf[-1, :2] - Xf[-2, :2]), 1e-9),
                          -3.0, 3.0))
    sobre_mesa = Xf[Xf[:, 2] < 0.6, 2]
    apoyo = float(np.clip(np.median(sobre_mesa), 0.5, 0.6)) if len(sobre_mesa) else 0.5
    lejos = int(round(3.0 / hf))
    duros = np.vstack([Xf[:max(0, len(Xf) - 1 - lejos)]] + [np.asarray(o, float) for o in otros if len(o)])
    plano, espacio = cKDTree(duros[:, :2]), cKDTree(duros)
    d0 = float(espacio.query(Xf[-1])[0])
    # Junto a la punta, la cola puede ir tan cerca de lo que tiene al lado como la punta misma (vista
    # desde arriba), y se aparta hasta COLA_ENCIMA en COLA_ARRANQUE, como `_cola`: en el paso 3 del
    # nudo aguja, la punta queda junto al otro tramo del seno, y la cola que subía de una a cruzarlo
    # despegaba la punta 0,2 d de la ficha.
    r0 = min(float(plano.query(Xf[-1, :2])[0]), COLA_ENCIMA)
    giros = _giros_cola(t0, COLA_ATRAS)
    # Lo último de la ficha, para ver que la cola no vuelva sobre ella en horquilla (`horquilla`).
    fin = Xf[max(0, len(Xf) - 1 - int(round(4.0 / hf))):]
    s_fin = _largos_acum(fin)
    fin, s_fin = fin[:-1], s_fin[:-1] - s_fin[-1]
    alturas = np.arange(apoyo, SOLIDO_ALTO, 0.1)

    def horquilla(P, u):
        """Si, junto a la punta, dos puntos a más de VECINOS a lo largo de la cuerda quedan a menos
        de dmin: el contacto los ve chocar. En el paso 2 de la vuelta de braza, la punta baja
        empinada y una cola que subía en 1 d volvía sobre ella a 0,68 d."""
        cerca = u <= COLA_ARRANQUE + 4.0
        Q, s = np.vstack([fin, P[cerca]]), np.concatenate([s_fin, _largos_acum(P[cerca])])
        pares = cKDTree(Q).query_pairs(DMIN, output_type="ndarray")
        return len(pares) and bool(np.any(np.abs(s[pares[:, 0]] - s[pares[:, 1]]) > VECINOS))

    def sobre_solido(q) -> float:
        """La altura más baja, desde la mesa, a la que el punto q (visto desde arriba) no entra en
        el anfitrión: encima de él, o la mesa si no está debajo."""
        if solido is None or _bajo_solido(solido, np.array([[*q, apoyo]])) <= 0.0:
            return apoyo
        Q = np.column_stack([np.repeat(q[None], len(alturas), axis=0), alturas])
        for i in range(len(alturas) - 1, -1, -1):
            if float(solido.penetracion(Q[i:i + 1])) > 0.0:
                return float(alturas[min(i + 1, len(alturas) - 1)])
        return apoyo

    for g in giros:
        pts, u = _camino_cola(p0, t0, largo, g)
        # Lo que pide cada punto (cada 0,25 d): sobre la cuerda que cruza y sobre el anfitrión.
        m = np.arange(0, len(u), 5)
        R = r0 + (COLA_ENCIMA - r0) * np.clip(u[m] / COLA_ARRANQUE, 0.0, 1.0)
        d, j = plano.query(pts[m], k=12, distance_upper_bound=COLA_ENCIMA)
        ok = np.isfinite(d) & (d < R[:, None])
        zc = np.where(ok, duros[np.minimum(j, len(duros) - 1), 2]
                      + np.sqrt(np.maximum(R[:, None] ** 2 - np.where(ok, d, 0.0) ** 2, 0.0)), -np.inf)
        pide = np.maximum(np.max(zc, axis=1), apoyo)
        if solido is not None:
            # Junto a la punta no: puede estar apoyada al costado del anfitrión (en el paso 1 de la
            # eslinga de barril, en el borde de la tapa), y lo de encima pedía despegarla 0,7 d. Que
            # no entre en él lo mira la comprobación de abajo.
            pide = np.maximum(pide, [sobre_solido(pts[i]) if u[i] >= COLA_ARRANQUE else apoyo for i in m])
        # Cae en parábolas desde lo más alto que pide cada punto, y sube a él en otras más cerradas:
        # sin codos.
        pide[0] = max(pide[0], z0)
        alto = pide > apoyo + 1e-9
        z = np.full(len(u), apoyo)
        if alto.any():
            du = u[None, :] - u[m][alto][:, None]
            z = np.maximum(z, np.max(pide[alto][:, None] - np.where(du >= 0, COLA_CAIDA, COLA_SUBE) * du ** 2,
                                     axis=0))
        if z[-1] > apoyo + 1e-6 or z[0] > z0 + 0.05:
            continue                   # no llega a la mesa, o despega la punta
        # Desde la punta sale con su pendiente, y en COLA_ARRANQUE pasa a lo de arriba: con lo más alto
        # de las dos, se juntaban en una V (en el paso 2 de la vuelta de braza, a 0,90 d de sí misma).
        w = _suave5(u / COLA_ARRANQUE)
        z = np.maximum(apoyo, (1 - w) * (z0 + pend0 * u) + w * z)
        P = np.column_stack([pts, z])
        pide_d = np.where(u < COLA_ARRANQUE, min(DMIN, 0.9 * d0), DMIN)
        if np.any(espacio.query(P)[0] < pide_d - 1e-6):
            continue
        if solido is not None and float(solido.penetracion(P)) > 0.05:
            continue
        if horquilla(P, u):
            continue
        return P, _largos_acum(P)
    return None


def _cola_aire(Xf, hf, largo: float, otros, solido=None):
    """La cola de más que no cabe acostada, ni en una bolsa, ni encima (`_cola_encima`; el atado de
    los 33, 8 dic): la mano la lleva por el aire, COLA_AIRE_SOBRE más alto que todo lo que ya está (si no cabe, el doble, o el
    cuádruple), hasta donde, vista desde arriba, ya no pasa a menos de COLA_LIBRE de la cuerda ni
    sobre el anfitrión, y ahí la deja acostada en la mesa, en la primera dirección que cabe, como
    `_cola`. En la vuelta de braza, la eslinga de barril y el ballestrinque doble la punta queda
    alta sobre el palo o el barril; en el nudo aguja, dentro de un seno cerrado, y en el rizo, entre
    sus propios tramos. En el aire no pasa a menos de COLA_AIRE_LIBRE de la cuerda (salvo al
    arrancar, que puede ir tan cerca como la punta) ni entra en el anfitrión. Da los puntos (M, 3)
    y su largo desde la punta, o None."""
    from scipy.spatial import cKDTree
    p0, t0, z0 = Xf[-1, :2], _direccion(Xf, hf, True, largo=hf), float(Xf[-1, 2])
    pend0 = float((Xf[-1, 2] - Xf[-2, 2]) / max(np.linalg.norm(Xf[-1, :2] - Xf[-2, :2]), 1e-9))
    sobre_mesa = Xf[Xf[:, 2] < 0.6, 2]
    apoyo = float(np.clip(np.median(sobre_mesa), 0.5, 0.6)) if len(sobre_mesa) else 0.5
    lejos = int(round(3.0 / hf))
    duros = np.vstack([Xf[:max(0, len(Xf) - 1 - lejos)]] + [np.asarray(o, float) for o in otros if len(o)])
    plano, espacio = cKDTree(duros[:, :2]), cKDTree(duros)
    d0 = float(espacio.query(Xf[-1])[0])
    hondo = _bajo_solido(solido, Xf[-1:]) + 0.05
    giros = [0.0] + [s * math.radians(a) for a in range(15, 181, 15) for s in (1.0, -1.0)]
    # Lo último de la ficha, para ver que la cola no vuelva sobre ella en horquilla (`horquilla`).
    from .fisica.contacto import DMIN, VECINOS
    fin = Xf[max(0, len(Xf) - 1 - int(round(4.0 / hf))):]
    s_fin = _largos_acum(fin)
    fin, s_fin = fin[:-1], s_fin[:-1] - s_fin[-1]

    def horquilla(P, u):
        """Si, junto a la punta, dos puntos a más de VECINOS a lo largo de la cuerda quedan a menos
        de dmin: el contacto los ve chocar. En el paso 2 de la vuelta de braza, la punta baja
        empinada y la cola, que subía en 1 d, volvía sobre ella a 0,68 d."""
        cerca = u <= COLA_ARRANQUE + 4.0
        Q, s = np.vstack([fin, P[cerca]]), np.concatenate([s_fin, _largos_acum(P[cerca])])
        pares = cKDTree(Q).query_pairs(DMIN, output_type="ndarray")
        return len(pares) and bool(np.any(np.abs(s[pares[:, 0]] - s[pares[:, 1]]) > VECINOS))

    for sobre in (COLA_AIRE_SOBRE, 2 * COLA_AIRE_SOBRE, 4 * COLA_AIRE_SOBRE):
        zH = max(float(duros[:, 2].max()), z0) + sobre
        # Sube casi derecho (en el rizo, subiendo en 2 d pasaba a 1,1 d de su propio tramo), o en más
        # si así vuelve sobre la punta, y baja en lo que sube (en el ballestrinque doble, con 1,5
        # veces, sus 11 d no alcanzaban).
        Ld = max(2.0, zH - apoyo)
        for g, Lr in ((g, Lr) for g in giros for Lr in (1.0, 2.0, 3.0)):
            pts, u = _camino_cola(p0, t0, largo, g)
            # Dónde ya puede bajar: de ahí en adelante, nada debajo (cada 0,5 d).
            m = list(range(0, len(u), 10))
            libre = plano.query(pts[m])[0] >= COLA_LIBRE
            if solido is not None:
                libre &= np.array([_bajo_solido(solido, np.array([[*pts[i], apoyo]])) <= hondo for i in m])
            if not libre[-1]:
                continue
            malos = np.flatnonzero(~libre)
            u_baja = float(u[m[malos[-1] + 1]]) if len(malos) else 0.0
            if u_baja + Ld > u[-1]:
                continue
            t = np.clip(u / Lr, 0.0, 1.0)
            sube = (2 * t ** 3 - 3 * t ** 2 + 1) * z0 + (t ** 3 - 2 * t ** 2 + t) * pend0 * Lr + (-2 * t ** 3 + 3 * t ** 2) * zH
            t = np.clip((u - u_baja) / Ld, 0.0, 1.0)
            baja = zH + (apoyo - zH) * (3 * t ** 2 - 2 * t ** 3)
            P = np.column_stack([pts, np.maximum(np.minimum(sube, baja), apoyo)])
            pide = np.where(u < COLA_ARRANQUE, min(COLA_AIRE_LIBRE, 0.9 * d0), COLA_AIRE_LIBRE)
            if np.any(espacio.query(P)[0] < pide):
                continue
            if solido is not None and float(solido.penetracion(P)) > 0.05:
                continue
            if horquilla(P, u):
                continue
            return P, _largos_acum(P)
    return None


def _largos_acum(P) -> np.ndarray:
    """El largo de la polilínea P desde su comienzo hasta cada punto."""
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def _uniforme(P, M: int) -> np.ndarray:
    """La polilínea P en M puntos repartidos igual a lo largo de ella."""
    l = _largos_acum(P)
    u = np.linspace(0.0, l[-1], M)
    return np.column_stack([np.interp(u, l, P[:, i]) for i in range(P.shape[1])])


# --------------------------------------------------------------------------
# La bolsa: la cuerda de más que no cabe acostada después de la punta (T21c)
# --------------------------------------------------------------------------
def _tramos_libres(Xf, hf) -> list[tuple[float, float, bool]]:
    """Los tramos de la ficha entre dos cruces seguidos a lo largo de la cuerda y el del último
    cruce a la punta (en σ de la ficha, y si llega a la punta), del más cercano a la punta al más
    lejano. El firme, antes del primer cruce, no cuenta: la cuerda que esperara ahí tendría que
    pasar por todo el nudo."""
    cruces = encontrar_cruces(np.asarray(Xf, float), hf)
    if not cruces:
        return []
    L = (len(Xf) - 1) * hf
    s = sorted({float(v) for c in cruces for v in (c.sa, c.sb)})
    tramos = [(a, b, False) for a, b in zip(s[:-1], s[1:])] + [(s[-1], L, True)]
    return tramos[::-1]


def _tramo_fino(Xf, hf, a: float, b: float, paso: float):
    """Los puntos de la ficha de a a b (en σ de la ficha), cada `paso` de σ, y su σ."""
    sf = np.append(np.arange(a, b, paso), b)
    return np.array([_en(Xf, hf, s) for s in sf]), sf


def _inflar(P, sobra: float) -> np.ndarray | None:
    """El tramo P (M, 3) de la ficha, inflado para que mida `sobra` más con las mismas puntas y
    la misma dirección en ellas, como queda una cuerda floja: cada trocito se alarga igual (salvo
    junto a las puntas), la cuerda gira lo mismo que en la ficha pero más despacio y un giro de
    más, ψ(t) = Σ a_k sen(kπt), la trae de vuelta a su punta doblando lo menos posible (la suma de
    la curvatura al cuadrado, como una elástica: Newton con la condición de la punta). La gaza
    grande del as de guía sale como una gota más honda y la vuelta del collar, como una lengua.
    La altura de cada punto es la de la ficha. None si no se cierra."""
    P = np.asarray(P, float)
    d = np.diff(P[:, :2], axis=0)
    l = np.linalg.norm(d, axis=1)
    th = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    # P va cada un cuarto de nodo de la ficha, que dobla solo en sus nodos: estirada, la cuerda
    # quedaba con codos cada nodo (y el radio de la lengua del collar, en 1,13 y no en 1,6). El
    # giro, repartido en un tramo de la ficha.
    th = np.convolve(np.pad(th, (2, 1), mode="edge"), np.ones(4) / 4, mode="valid")
    s = np.concatenate([[0.0], np.cumsum(l)])
    medio = (s[:-1] + s[1:]) / 2
    Lp = float(s[-1])
    # Lo que está junto a las puntas (a 1 d) no se alarga: el tramo sale de la ficha como ella.
    w = _suave5(np.minimum(medio, Lp - medio) / min(1.0, Lp / 4))
    if w.sum() <= 1e-12:
        return None
    w = w / w.sum()
    pa, pb = P[0, :2], P[-1, :2]
    K = 8
    k = np.arange(1, K + 1)
    meta = float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))) + sobra
    extra = sobra
    a = np.zeros(K)
    Y = None
    for _ in range(4):          # el largo se mide en el espacio: se corrige lo que suben los cruces
        ell = l + extra * w
        t = (np.cumsum(ell) - ell / 2) / float(ell.sum())
        base = np.sin(np.pi * np.outer(t, k))           # (M − 1, K)
        Bd = np.diff(base, axis=0)
        dth = np.diff(th)
        lm = (ell[:-1] + ell[1:]) / 2
        H = 2 * Bd.T @ (Bd / lm[:, None]) + 1e-9 * np.eye(K)
        for _ in range(100):
            ang = th + base @ a
            c, sn = np.cos(ang), np.sin(ang)
            r = pa + np.array([np.sum(ell * c), np.sum(ell * sn)]) - pb
            g = 2 * Bd.T @ ((dth + Bd @ a) / lm)
            J = np.vstack([-(ell * sn) @ base, (ell * c) @ base])   # (2, K)
            # El paso de Newton de la energía con la punta en su lugar (KKT).
            M = np.block([[H, J.T], [J, np.zeros((2, 2))]])
            try:
                sol = np.linalg.solve(M, np.concatenate([-g, -r]))
            except np.linalg.LinAlgError:
                return None
            paso_a = sol[:K]
            n = float(np.linalg.norm(paso_a))
            if n > 0.5:
                paso_a *= 0.5 / n
            a = a + paso_a
            if float(np.linalg.norm(r)) < 1e-7 and n < 1e-6:
                break
        ang = th + base @ a
        r = pa + np.array([np.sum(ell * np.cos(ang)), np.sum(ell * np.sin(ang))]) - pb
        if float(np.linalg.norm(r)) > 1e-5:
            return None
        Y = np.empty_like(P)
        Y[0, :2] = pa
        Y[1:, :2] = pa + np.cumsum(ell[:, None] * np.column_stack([np.cos(ang), np.sin(ang)]), axis=0)
        Y[:, 2] = P[:, 2]
        Y[-1, :2] = pb
        actual = float(np.sum(np.linalg.norm(np.diff(Y, axis=0), axis=1)))
        if abs(actual - meta) < 1e-4:
            break
        extra += meta - actual
    return Y


def _bolsa_cabe(Y, P, resto, h: float) -> float | None:
    """Si el tramo inflado Y (del tramo P de la ficha) dobla como mucho tan cerrado como P o
    RADIO_GUIA, y si, visto desde arriba, no se acerca al resto de la cuerda ni a sí mismo (lejos
    a lo largo de él) más que COLA_LIBRE o que lo que ya se acercaba P."""
    from scipy.spatial import cKDTree
    if radio_minimo(_por_largo(Y, h)[0]) < min(RADIO_GUIA, radio_minimo(_por_largo(P, h)[0])) - 1e-6:
        return False
    if len(resto):
        arbol = cKDTree(np.asarray(resto, float)[:, :2])
        dY, dP = arbol.query(Y[:, :2])[0], arbol.query(P[:, :2])[0]
        if np.any(dY < np.minimum(COLA_LIBRE, dP) - 0.01):
            return False
    k = max(1, len(Y) // 300)
    Ys, Ps = Y[::k, :2], P[::k, :2]
    l = _largos_acum(Y[::k])
    lejos = np.abs(l[:, None] - l[None, :]) > max(4.0, math.pi * COLA_LIBRE)
    if lejos.any():
        dY = np.linalg.norm(Ys[:, None] - Ys[None], axis=2)[lejos]
        dP = np.linalg.norm(Ps[:, None] - Ps[None], axis=2)[lejos]
        if np.any(dY < np.minimum(COLA_LIBRE, dP) - 0.01):
            return False
    return True


def _en_comun(g, A0: float, B0: float, Xf, hf, o, L) -> tuple[float, float]:
    """El tramo más largo de [A0, B0] (σ del video, sin bolsa) donde todos los pasos del grupo g
    tienen la cuerda en el mismo lugar (a menos de COINCIDE)."""
    if len(g) < 2 or B0 <= A0:
        return A0, B0
    s = np.append(np.arange(A0, B0, 0.1), B0)
    ok = np.ones(len(s), bool)
    for j, k in zip(g[:-1], g[1:]):
        for i, x in enumerate(s):
            sj, sk = x - o[j], x - o[k]
            if not (0.0 <= sj <= L[j] and 0.0 <= sk <= L[k]):
                ok[i] = False
            elif np.linalg.norm(_en(Xf[j], hf[j], sj) - _en(Xf[k], hf[k], sk)) > COINCIDE:
                ok[i] = False
    mejor, i = (A0, A0), 0
    while i < len(s):
        if not ok[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(s) and ok[j + 1]:
            j += 1
        if s[j] - s[i] > mejor[1] - mejor[0]:
            mejor = (float(s[i]), float(s[j]))
        i = j + 1
    return mejor


def _bolsas(g, Xf, hf, o, L, cola, dep, h, desde: float = -math.inf) -> dict:
    """La bolsa del grupo de pasos g, que se siguen sin que la punta pase por un cruce nuevo (así
    que la cuerda de más no puede cambiar de lugar): el mismo tramo de cuerda en todos, el tramo
    libre más cercano a la punta del último paso que todos comparten, que empieza después de
    `desde` (σ del video sin bolsa: la cuerda de más llega con la punta, así que va en lo que el
    primer paso del grupo tiende) y donde la bolsa cabe (`_inflar`, `_bolsa_cabe`). Da, por paso
    con cuerda de más, (a, b, Y, sf): la bolsa en σ de la ficha, el tramo inflado y su σ de la
    ficha."""
    k1 = g[-1]
    con = [k for k in g if cola[k] > 1e-9]
    for a, b, a_punta in _tramos_libres(Xf[k1], hf[k1]):
        A0 = max(o[k1] + a + BOLSA_MARGEN, desde)
        B0 = o[k1] + b - (BOLSA_PUNTA if a_punta else BOLSA_MARGEN)
        A0, B0 = _en_comun(g, A0, B0, Xf, hf, o, L)
        if B0 - A0 < BOLSA_MIN:
            continue
        res = {}
        for k in con:
            a_f, b_f = A0 - o[k], B0 - o[k]
            P, sf = _tramo_fino(Xf[k], hf[k], a_f, b_f, hf[k1] / 4)
            Y = _inflar(P, cola[k])
            if Y is None:
                break
            s_f = np.arange(len(Xf[k])) * hf[k]
            cerca = (s_f >= a_f - BOLSA_VECINOS) & (s_f <= b_f + BOLSA_VECINOS)
            resto = np.vstack([Xf[k][~cerca]] + ([dep[k]] if len(dep[k]) else []))
            if not _bolsa_cabe(Y, P, resto, h):
                break
            res[k] = (a_f, b_f, Y, sf)
        else:
            return res
    raise TrazadoError("la cuerda de más no cabe acostada después de la punta ni en una bolsa")


def _deposito(Xf, hf, o: float, N: int, h: float) -> np.ndarray:
    """El firme que sigue derecho detrás del de la ficha, fuera del encuadre (σ < o)."""
    sig = np.arange(N) * h
    sig = sig[sig < o - 1e-9]
    d = _direccion(Xf, hf, False, largo=hf)
    X = np.empty((len(sig), 3))
    X[:, :2] = Xf[0, :2] + (o - sig)[:, None] * d
    X[:, 2] = Xf[0, 2]
    return X


def _pose_video(Xf, hf, o, largo, cola, N, h, bolsa=None, solido=None, encima=False, aire=False,
                camara=True, u=None, radio=COLA_RADIO):
    """La cuerda del video de una pose: el depósito sigue derecho al firme de la ficha, la ficha
    va remuestreada en la grilla del video y la cola sale de su punta, acostada (`_cola`). Con
    `bolsa` (a, b, Y, sf), no hay cola: el tramo de a a b de la ficha va inflado (Y, en los puntos
    sf de la ficha) y mide `cola` más. Con `encima`, la cola cae encima de lo que cruza
    (`_cola_encima`), y con `aire`, va por el aire (`_cola_aire`). Con `u` (meta, caja), va en U
    (`_cola_u`). `radio` es el de la curva de la cola acostada. Da la cuerda y el mapa σ de la ficha → σ (None sin bolsa)."""
    sig = np.arange(N) * h
    X = np.empty((N, 3))
    dep = sig < o - 1e-9
    X[dep] = _deposito(Xf, hf, o, N, h)
    mapa = None
    fin = o + largo
    if bolsa is not None:
        a, b, Y, sf = bolsa
        l = _largos_acum(Y)
        sv = o + a + (b - a + cola) * l / l[-1]
        mapa = (np.concatenate([[0.0], sf, [largo]]),
                np.concatenate([[o], sv, [o + largo + cola]]))
        fin = o + largo + cola
    co = sig > fin + 1e-9
    for j in np.flatnonzero(~dep & ~co):
        if mapa is None:
            X[j] = _en(Xf, hf, sig[j] - o)
            continue
        s = float(np.interp(sig[j], mapa[1], mapa[0]))
        if a <= s <= b:
            X[j] = [np.interp(s, sf, Y[:, i]) for i in range(3)]
        else:
            X[j] = _en(Xf, hf, s)
    if co.any():
        if encima or aire:
            C = (_cola_encima(Xf, hf, cola + h, [X[dep]], solido) if encima
                 else _cola_aire(Xf, hf, cola + h, [X[dep]], solido))
        else:
            C = None if u is None else _cola_u(Xf, hf, cola + h, [X[dep]], solido, *u)
            if C is None:
                C = _cola(Xf, hf, cola + h, [X[dep]], solido, camara=camara, radio=radio)
        if C is None:
            raise TrazadoError("la cola de más no cabe " + ("encima" if encima else "por el aire" if aire
                                                            else "acostada"))
        C, l = C
        uu = sig[co] - fin
        for i in range(3):
            X[co, i] = np.interp(uu, l, C[:, i])
    return X, mapa


def _enhebra(Xf, hf, r1) -> bool:
    """Si en el paso, que sigue al anterior hasta su nodo r1 de la ficha, la punta pasa por algún
    cruce nuevo."""
    s0 = (r1 - 1) * hf
    return any(max(c.sa, c.sb) >= s0 - hf for c in encontrar_cruces(Xf, hf))


# Los pasos en que la cuerda que gana la ficha entra por el firme del final, y no por el del comienzo (no-atan, 21
# dic). En la silla de bombero 7 («haz lo mismo con el firme de la derecha») los dos firmes quedan como estaban, y
# `alinear` no puede saber por cuál entra: por el del comienzo, los 18,9 d corrían por todo el nudo hasta el otro lado.
# En el 3 («a la derecha, haz otro lazo»), igual: por la izquierda, la cuerda corría 19 d por el primer lazo.
ENTRA_POR_EL_FINAL = {("silla-de-bombero", 3), ("silla-de-bombero", 7)}   # (nudo, paso)
# Los nudos cuyos dos firmes llevan esto de más en todo el video (d). En la silla, el lazo que traba cada gaza se aleja
# 10 d para pasar su punta, y el firme, que lo sigue, se veía de 5 d.
FIRMES_DE_MAS = {"silla-de-bombero": 16.0}


def poses_video(modelo, deposito: float = DEPOSITO_FINAL) -> list[PoseVideo]:
    """Las poses de los pasos en el video con largo fijo (T21b), de un nudo libre (con o sin
    anfitrión). El depósito R es lo que el firme gana en todo el nudo (los pasos «firme» de
    `alinear`), y la cuerda mide lo que el paso más largo necesita con lo que todavía le falta al
    firme: en el as de guía, el último paso, 109,8 d (550 nodos), con 22,1, 22,1, 25,1, 22,9,
    14,8, 7,1 y 0 d de más.

    La cuerda de más va acostada después de la punta si cabe sin cruzar el nudo. Si no, espera en
    una bolsa (T21c), y también en los pasos de antes a los que se llega sin que la punta pase por
    un cruce nuevo: ahí no hay por dónde tirar de ella. En el as de guía, la gaza grande de los
    pasos 1 a 3 (que se achica al subir el chicote por la gaza pequeña en el paso 4) y la vuelta
    del chicote alrededor del firme en el paso 6 (que se aprieta al bajarlo en el 7).

    `deposito` es el firme que queda fuera de la ficha en el último paso: en «En la práctica» del
    as de guía (nudos/practica.py, T21e), el primer tramo de la cumbrera."""
    spec = modelo.spec
    if spec.plantilla is not None:
        raise ValueError("una plantilla ata con `poses_plantilla` (T21d)")
    if spec.en_anillo:
        raise TrazadoError(f"{spec.slug}: el último paso es un anillo (nudos/anillo.py), y el video todavía "
                           "no sabe pasar del nudo plano al anillo.")
    P = modelo.pasos
    slug = getattr(spec, "slug", None)
    de_mas = FIRMES_DE_MAS.get(slug, 0.0)
    deposito += de_mas
    h = float(P[-1].h)
    L = [(len(r.puntos) - 1) * float(r.h) for r in P]
    Xf = [np.asarray(r.puntos, float) for r in P]
    hf = [float(r.h) for r in P]
    modos, r1s, gan, enhebra = [None], [None], [0.0], [True]
    for k in range(1, len(P)):
        r = int(round(P[k].resaltado[0] / P[k].h)) if P[k].resaltado else 0
        modo, valor = alinear(Xf[k - 1], Xf[k], r)
        if (slug, P[k].n) in ENTRA_POR_EL_FINAL:
            n = min(len(Xf[k - 1]), len(Xf[k]))
            modo, valor = "punta", int(np.argmax(np.linalg.norm(Xf[k - 1][:n] - Xf[k][:n], axis=1) > ALINEAR))
        modos.append(modo)
        r1s.append(int(valor) if modo == "punta" else None)
        gan.append(gan[-1] + (L[k] - L[k - 1] if modo == "firme" else 0.0))
        enhebra.append(modo == "punta" and _enhebra(Xf[k], hf[k], int(valor)))
    G = gan[-1]
    falta = deposito + max(L[k] + G - gan[k] for k in range(len(P))) + de_mas
    N = int(round(falta / h)) + 1
    if (N - 1) * h < falta - TOL_FICHA:
        # Redondeada hacia abajo, la cuerda le cortaría la punta a la ficha del paso más largo: en la
        # eslinga, cuyos pasos tienen otro h que el último, 0,045 d en los pasos 1 a 3. Un nodo más.
        N += 1
    total = (N - 1) * h
    o = [deposito + G - gan[k] for k in range(len(P))]
    cola = [max(0.0, total - o[k] - L[k]) for k in range(len(P))]
    dep = [_deposito(Xf[k], hf[k], o[k], N, h) for k in range(len(P))]
    # La cola de más no pasa bajo el anfitrión (`_cola`), salvo que el paso siguiente empiece por
    # ahí: en la presilla de alondra, la media llave y la liberación rápida, el chicote pasa primero
    # por debajo del poste, y la cola que ya va por debajo es la que lo deja hacer.
    sol = [_solido_libre(spec, r.n) for r in P]
    debajo = [k + 1 < len(P) and modos[k + 1] == "punta"
              and _primero_debajo(sol[k], Xf[k + 1][max(0, r1s[k + 1] - 1):]) for k in range(len(P))]
    # En los nudos de COLA_EN_U, la cola larga va en U junto al nudo, con la punta hacia donde empieza
    # el paso siguiente (`_cola_u`), y no bajo el poste: en la presilla, la mano la traía desde 43 d
    # detrás de él (Gabriel, 16 dic).
    en_u = [None] * len(P)
    if spec.slug in COLA_EN_U:
        for k in range(len(P) - 1):
            if (modos[k + 1] == "punta" and cola[k] >= COLA_U_MIN
                    and P[k].n in COLA_U_PAUSAS.get(spec.slug, {P[k].n})):
                en_u[k] = (Xf[k + 1][max(0, r1s[k + 1] - 1), :2], _caja_u(Xf[-1]))
                debajo[k] = False

    def bajo_poste(k):
        """Si la cola, en el orden de siempre, queda acostada bajo el anfitrión."""
        C = _cola(Xf[k], hf[k], cola[k] + h, [dep[k]], None, camara=False)
        return C is not None and _bajo_solido(sol[k], C[0][C[0][:, 2] < 0.8]) > 0.0

    # Esa cola, la que ya va por debajo del poste, sale en el orden de siempre, sin la regla de la
    # cámara (`_giros_cola`): en la presilla de alondra, la media llave y la liberación rápida, la
    # que salía en diagonal no dejaba atar el paso 2 (9 dic). Donde no queda bajo él, la regla sigue.
    camara = [not (debajo[k] and cola[k] > 1e-9 and bajo_poste(k)) for k in range(len(P))]
    sol = [None if debajo[k] else sol[k] for k in range(len(P))]
    radio = [COLA_ABIERTA.get((spec.slug, r.n), COLA_RADIO) for r in P]
    acostada = [cola[k] <= 1e-9
                or (en_u[k] is not None and _cola_u(Xf[k], hf[k], cola[k] + h, [dep[k]], sol[k], *en_u[k]) is not None)
                or _cola(Xf[k], hf[k], cola[k] + h, [dep[k]], sol[k], camara=camara[k], radio=radio[k]) is not None
                for k in range(len(P))]
    grupos, g = [], []
    for k in range(len(P)):
        if enhebra[k] and g:
            grupos.append(g)
            g = []
        g.append(k)
    grupos.append(g)
    bolsas = {}
    encima = [False] * len(P)
    aire = [False] * len(P)
    for g in grupos:
        if all(acostada[k] for k in g):
            continue
        k0 = g[0]
        desde = (o[k0] + (r1s[k0] - 1) * hf[k0] - BOLSA_RAMPA if k0 > 0 and enhebra[k0]
                 else -math.inf)
        try:
            bolsas.update(_bolsas(g, Xf, hf, o, L, cola, dep, h, desde))
        except TrazadoError as e:
            # Ni acostada ni en una bolsa: la mano la deja caer encima de lo que cruza (`_cola_encima`;
            # Gabriel, 9 dic) o, si ni así cabe, la lleva por el aire (`_cola_aire`: en el paso 1 de
            # la eslinga de barril, la punta queda contra el costado del barril, bajo el borde, y
            # mirando hacia él). Solo entonces: los nudos en que cabía no cambian.
            sin = [k for k in g if not acostada[k]]
            if all(_cola_encima(Xf[k], hf[k], cola[k] + h, [dep[k]], sol[k]) is not None for k in sin):
                for k in sin:
                    encima[k] = True
            elif all(_cola_aire(Xf[k], hf[k], cola[k] + h, [dep[k]], sol[k]) is not None for k in sin):
                for k in sin:
                    aire[k] = True
            else:
                raise TrazadoError(f"Pasos {', '.join(str(P[k].n) for k in g)}: {e}") from e
    out = []
    for k, r in enumerate(P):
        b = bolsas.get(k)
        try:
            X, mapa = _pose_video(Xf[k], hf[k], o[k], L[k], cola[k], N, h, b, sol[k], encima[k], aire[k],
                                  camara=camara[k], u=en_u[k], radio=radio[k])
        except TrazadoError as e:
            raise TrazadoError(f"Paso {r.n}: {e}") from e
        p = PoseVideo(r.n, X, h, o[k], L[k], 0.0 if b else cola[k], Xf[k], hf[k], None, r.esperada,
                      modos[k], r1s[k], mapa=mapa, enhebra=enhebra[k], encima=encima[k], aire=aire[k])
        if b:
            p.bolsa = (p.en_video(b[0]), p.en_video(b[1]), cola[k])
            p.bolsa_ficha = (b[0], b[1])
        if r.resaltado:
            # Si la ficha resalta hasta su punta, el video resalta hasta la de la cuerda: la cola
            # acostada es el mismo chicote, y es la punta la que va adelante al enhebrar (en el
            # paso 4 del as de guía, lo resaltado iba detrás, por el fondo de la gaza grande).
            fin = total if r.resaltado[1] >= L[k] - hf[k] else p.en_video(r.resaltado[1])
            p.resaltado = (p.en_video(r.resaltado[0]), fin)
        if (spec.slug, r.n) in COLA_U_AL_FINAL and k + 1 < len(P) and modos[k + 1] == "punta":
            u = (Xf[k + 1][max(0, r1s[k + 1] - 1), :2], _caja_u(Xf[-1]))
            solido = _solido_libre(spec, r.n)
            if _cola_u(Xf[k], hf[k], cola[k] + h, [dep[k]], solido, *u) is not None:
                p.sin_u, p.X = X, _pose_video(Xf[k], hf[k], o[k], L[k], cola[k], N, h, None, solido, u=u)[0]
        out.append(p)
    if spec.anfitrion is not None and spec.anfitrion.tipo == "barril":
        # La cuerda de más, entre las dos puntas, para la guía propia de sus pasos (nudos/barril.py).
        from .barril import repartir
        out = repartir(out, _solido_libre(spec, P[0].n))
    video = getattr(spec, "video", None)
    for x in getattr(video, "intermedias", ()):
        i = next((i for i, p in enumerate(out) if p.n == x.paso and i > 0), None)
        if i is not None:
            out[i].intermedia = _pose_intermedia(spec, x, out[i - 1], out[i])
    return out


def _pose_intermedia(spec, x, previa: PoseVideo, P: PoseVideo) -> PoseVideo:
    """La pose de una intermedia del video (`video.intermedias`, formato v2.1; Gabriel, 21 dic: «Apruebo») entre
    `previa` y P, el paso al que lleva: la ficha de su trazado, construida como un paso, en la cuerda de P. Lo
    que su trazado mide de más o de menos sale por el firme: de ella a P la cuerda corre por su camino, y las
    demás poses no cambian (en el ocho doble 4, la vuelta abierta pide 4,4 d más, que vuelven por el firme al
    cerrarla). Por eso su depósito puede ser negativo: en ella el firme se ve un poco más corto."""
    from .libre import construir_paso
    r = construir_paso(x.como, spec.anfitrion, spec.cuerdas)
    if r.fallas:
        raise TrazadoError(f"Intermedia del paso {x.paso}: {r.fallas[0]}")
    Xf, hf = np.asarray(r.puntos, float), float(r.h)
    L = (len(Xf) - 1) * hf
    N, h = len(P.X), P.h
    o = P.o + P.largo - L
    cola = max(0.0, (N - 1) * h - o - L)
    X, mapa = _pose_video(Xf, hf, o, L, cola, N, h, None, encima=P.encima, aire=P.aire)
    modo, r1, enhebra = _modo_de(previa.ficha, Xf, hf, r.resaltado)
    p = PoseVideo(r.n, X, h, o, L, cola, Xf, hf, None, r.esperada, modo, r1, mapa=mapa, enhebra=enhebra,
                  paso=x.como, encima=P.encima, aire=P.aire)
    if r.resaltado:
        fin = (N - 1) * h if r.resaltado[1] >= L - hf else p.en_video(r.resaltado[1])
        p.resaltado = (p.en_video(r.resaltado[0]), fin)
    return p


def _caja_u(X):
    """Hasta dónde puede ir la cola en U (`_cola_u`): lo que ocupa el nudo terminado X, y COLA_U_MARGEN más."""
    x0, y0 = X[:, :2].min(axis=0) - COLA_U_MARGEN
    x1, y1 = X[:, :2].max(axis=0) + COLA_U_MARGEN
    return x0, x1, y0, y1


def poses_atado(modelo) -> list:
    """Las poses de las pausas del video, entre las que se ata, con largo fijo (T21): las de
    `poses_video` en un nudo libre, las de `poses_plantilla` en una plantilla (T21d) y las de
    `dos_cuerdas.poses_cuerdas` en uno de varias cuerdas."""
    from .dos_cuerdas import es_de_varias, poses_cuerdas
    if es_de_varias(modelo):
        return poses_cuerdas(modelo)
    return poses_plantilla(modelo) if modelo.spec.plantilla is not None else poses_video(modelo)


def _mapa_pose(spec, p: PoseVideo):
    """Cómo se buscan los cruces de la pose p del video, si el nudo va sobre un anfitrión con
    superficie (el poste, el tablón, la cornamusa o el barril, que no van en la mesa): en su mapa
    (`anfitrion._buscar`), como en la ficha. Desde arriba, la cuerda que lo rodea se cruza consigo
    misma donde baja por un costado: en la eslinga, el paso 1 tiene 14 cruces desde arriba y ninguno
    en el mapa, que es lo que declara la especificación. Los nodos del video que van sobre el
    anfitrión son los que la ficha pone sobre él (`anfitrion._curva`), por su lugar en la ficha.

    Da dos funciones que dan los cruces y sus alturas, una para el tramo de la ficha de una cuerda con
    los nodos de p y otra para la ficha, o None si se buscan desde arriba (sin anfitrión, con uno que
    va en la mesa o con una curva de otra cantidad de nodos que la ficha)."""
    a = spec.anfitrion if spec is not None else None
    if a is None or a.en_la_mesa:
        return None
    from .anfitrion import _buscar, _curva, sobre_superficie
    poste = sobre_superficie(a)
    paso = p.paso if p.paso is not None else next((q for q in spec.pasos if q.n == p.n), None)
    if paso is None:
        return None
    sobre_f = np.asarray(_curva(paso, poste)[3])
    if len(sobre_f) != len(p.ficha):
        return None
    i0, i1 = p.tramo_ficha()
    sig = np.arange(i0, i1 + 1) * p.h
    s = sig - p.o if p.mapa is None else np.interp(sig, p.mapa[1], p.mapa[0])
    sobre = sobre_f[np.clip(np.rint(s / p.h_ficha).astype(int), 0, len(sobre_f) - 1)]

    def del_video(xs):
        return _buscar(xs, p.h, sobre, poste)

    def de_la_ficha(F):
        return _buscar(F, p.h_ficha, sobre_f, poste)
    return del_video, de_la_ficha


def _distancia_a(P, Q) -> float:
    """Lo más lejos que queda un punto de P de la polilínea Q."""
    P, Q = np.asarray(P, float), np.asarray(Q, float)
    a, ab = Q[:-1], np.diff(Q, axis=0)
    L2 = np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-18)
    peor = 0.0
    for i in range(0, len(P), 128):
        p = P[i:i + 128]
        t = np.clip(np.einsum("pij,ij->pi", p[:, None, :] - a[None], ab) / L2, 0.0, 1.0)
        d = np.linalg.norm(p[:, None, :] - (a[None] + t[..., None] * ab[None]), axis=2).min(axis=1)
        peor = max(peor, float(d.max()))
    return peor


def comprobar_poses(poses: list[PoseVideo], solido=None, spec=None) -> list[str]:
    """Las fallas de las poses del video: otra cantidad de nodos, el tramo de la ficha (fuera de
    la bolsa) a más de TOL_FICHA de ella, otros cruces que los de la ficha en ese tramo (la bolsa
    no cruza nada), la cola o el depósito que pasan por debajo de la cuerda (lo agregado solo pasa
    por encima) o un par a menos de dmin. Con `spec`, los cruces de un nudo sobre un anfitrión con
    superficie se cuentan en su mapa (`_mapa_pose`), como en la ficha."""
    from .fisica.asentar import contacto
    fallas = []
    N = len(poses[0].X)
    for p in poses:
        X, h = p.X, p.h
        if len(X) != N:
            fallas.append(f"Paso {p.n}: la cuerda tiene {len(X)} nodos y no {N}.")
            continue
        a, b = p.tramo_ficha()
        F = p.ficha
        if p.bolsa_ficha is not None:
            s_f = np.arange(len(F)) * p.h_ficha
            F = F[(s_f < p.bolsa_ficha[0] - 1e-9) | (s_f > p.bolsa_ficha[1] + 1e-9)]
        d = _distancia_a(F, X[max(0, a - 1):b + 2])
        if d > TOL_FICHA:
            fallas.append(f"Paso {p.n}: el tramo de la ficha queda a {d:.3f} d de ella.")
        mapa = _mapa_pose(spec, p)
        if mapa is None:
            n_v = len(encontrar_cruces(X[a:b + 1], h))
            n_f = len(encontrar_cruces(p.ficha, p.h_ficha))
        else:
            n_v, n_f = len(mapa[0](X[a:b + 1])[0]), len(mapa[1](p.ficha)[0])
        if n_v != n_f:
            fallas.append(f"Paso {p.n}: el tramo de la ficha tiene {n_v} cruces en el video y {n_f} "
                          "en la ficha.")
        s = np.arange(N) * h
        lo, hi = p.o - 1e-6, p.fin + 1e-6
        for c in encontrar_cruces(X, h):
            en_a, en_b = lo <= c.sa <= hi, lo <= c.sb <= hi
            if en_a and en_b:
                continue
            za, zb = np.interp(c.sa, s, X[:, 2]), np.interp(c.sb, s, X[:, 2])
            if en_a == en_b or (zb > za) != en_a:
                fallas.append(f"Paso {p.n}: lo agregado a la ficha pasa por debajo en "
                              f"{c.sa:.1f} y {c.sb:.1f} d.")
        malla = contacto(X, np.array([0, N]), [1.0], solido)
        m = malla.margen(X)
        if m < -1e-9:
            fallas.append(f"Paso {p.n}: dos tramos quedan a {m + malla.dmin:.3f} d, menos de dmin.")
    return fallas


# --------------------------------------------------------------------------
# El tiempo de la mano
# --------------------------------------------------------------------------
def _recorrido_largo(u0: float, u1: float, vel) -> np.ndarray:
    """Las posiciones de la mano a lo largo de su camino en cada cuadro, de u0 a u1, con la
    velocidad `vel(u)` suavizada (dos promedios de SUAVIZAR d) y un arranque y un frenado de
    quinto grado: la velocidad y la aceleración son continuas, sin cambios en seco (T21)."""
    if u1 - u0 < 1e-9:
        return np.array([u1])
    paso = 0.02
    u = np.append(np.arange(u0, u1, paso), u1)
    v = np.array([vel(x) for x in u], float)
    k = max(1, int(round(SUAVIZAR / paso)))
    for _ in range(2):
        v = np.convolve(np.pad(v, (k // 2, k - 1 - k // 2), mode="edge"), np.ones(k) / k, mode="valid")
    return _al_tiempo(u, v)


def _al_tiempo(u, v, x=None) -> np.ndarray:
    """Las posiciones de la mano en cada cuadro por los puntos u de su camino, con la velocidad v
    en cada uno, y un arranque y un frenado de quinto grado de ARRANQUE_LARGO. Con `x`, v es la
    velocidad a lo largo de x (el largo de verdad del camino en cada punto) y no de u."""
    x = u if x is None else x
    tau = np.concatenate([[0.0], np.cumsum(np.diff(x) / ((v[:-1] + v[1:]) / 2))])
    Tc = float(tau[-1])
    Ta = min(ARRANQUE_LARGO, Tc)
    T = Tc + Ta
    n = max(2, int(math.ceil(T * FPS - 1e-9)) + 1)
    t = np.linspace(0.0, T, n)
    W = np.empty(n)
    ini, fin = t < Ta, t > T - Ta
    med = ~ini & ~fin
    W[ini] = Ta * _integral5(t[ini] / Ta)
    W[med] = Ta / 2 + (t[med] - Ta)
    W[fin] = Tc - Ta * _integral5((T - t[fin]) / Ta)
    return np.interp(W, tau, u)


# --------------------------------------------------------------------------
# La guía con largo fijo
# --------------------------------------------------------------------------
def _hermite(p0, p1, m0, m1, n: int = 60) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * p0 + (t ** 3 - 2 * t ** 2 + t) * m0
            + (-2 * t ** 3 + 3 * t ** 2) * p1 + (t ** 3 - t ** 2) * m1)


def _por_largo(P, paso: float = 0.05):
    """La curva P remuestreada cada `paso` a lo largo de ella, con su largo en cada punto."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.append(np.arange(0.0, l[-1], paso), l[-1])
    return np.column_stack([np.interp(u, l, P[:, i]) for i in range(3)]), u


def _aire(p0, t0, p1, t1, alto: float) -> np.ndarray:
    """El camino de la punta por el aire: sale de p0 con la dirección t0 y subiendo, pasa a
    `alto` sobre la mesa a mitad de camino y llega a p1 horizontal, con la dirección t1."""
    pm = (np.asarray(p0, float) + p1) / 2
    pm[2] = alto
    escala = max(float(np.linalg.norm((p1 - p0)[:2])), 2.0)
    m0 = np.r_[0.5 * t0[:2], 1.0]
    m0 = m0 / np.linalg.norm(m0) * 0.6 * escala
    horiz = np.r_[(p1 - p0)[:2], 0.0]
    nh = float(np.linalg.norm(horiz))
    horiz = horiz / nh if nh > 1e-9 else np.r_[t1[:2], 0.0]
    mm = horiz * 0.8 * escala
    m1 = np.r_[t1[:2], 0.0] * 0.6 * escala
    a, b = _hermite(p0, pm, m0, mm), _hermite(pm, p1, mm, m1)
    return np.vstack([a, b[1:]])


AIRE_U_SUBE = 0.4       # cuánto sube la punta al salir de la U, contra lo que avanza
AIRE_U_CURVA = 1.1      # y qué tan abierta es la curva (la tangente de las dos puntas, contra la distancia)


def _aire_desde_u(p0, t0, p1, t1) -> np.ndarray:
    """El camino de la punta cuando el paso anterior terminó acostando la cola en U
    (COLA_U_AL_FINAL): la punta ya está junto a la entrada y mirando hacia ella, y va derecho, en una
    sola curva y sin subir. En el fugitivo 4 la entrada está bajo el palo: con el arco de `_aire`, la
    punta pasaba por encima, quedaba montada en el palo y el nudo salía mal (21 dic)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    k = AIRE_U_CURVA * float(np.linalg.norm(p1 - p0))
    m0 = np.r_[np.asarray(t0, float)[:2], AIRE_U_SUBE]
    return _hermite(p0, p1, m0 / np.linalg.norm(m0) * k, np.r_[np.asarray(t1, float)[:2], 0.0] * k)


AIRE_BAJO_DESDE = 25.0  # d: desde esto (visto desde arriba) hasta la entrada, la punta va por el aire bajo
AIRE_BAJO = 3.0         # d: así de alta sobre donde estaba la punta (con 2, la vuelta de la salida se cerraba a 0,7 d)
AIRE_SALE = 6.0         # d: a esto de donde estaba (visto desde arriba, hacia la entrada) ya va a AIRE_BAJO
AIRE_SUBE = 12.0        # d: a lo sumo a esto de la entrada se junta con el arco de siempre, que la lleva a la entrada
AIRE_SUBE_MIN = 5.0     # d: y a lo menos a esto (más cerca, en el fugitivo 2 entraba en el palo 0,4 d más que el arco)
AIRE_JOROBA = 0.3       # d: se junta lo más lejos que pueda sin subir más que esto sobre lo bajo y la entrada
AIRE_TREPA = 12.0       # d: y sube a juntarse en esto (con 6, en dos pasos se doblaba más que el arco)
AIRE_HOLGURA = 1.5      # d: lo bajo pasa por lo menos a esto (de eje a eje) de la cuerda que no se mueve
AIRE_RADIO = 1.0        # d: y no se dobla más cerrado que esto, salvo que el arco se doble más
VEL_AIRE_BAJO = 18.0    # d/s: lo bajo, rápido (a 60 cuadros por segundo, 0,30 d por cuadro: SALTO es 0,35)
AIRE_RECTO = 10.0       # grados: y rápido solo donde va derecho; en las curvas la cuerda que la mano lleva
                        # por delante barre más que la mano (en la cornamusa 5, al salir, 0,45 d por cuadro)


def _radio_min(Q, paso: float = 0.2) -> float:
    """El radio de la curva Q donde más se dobla (d), medido cada `paso` a lo largo de ella."""
    P, _ = _por_largo(np.asarray(Q, float), paso)
    d = np.diff(P, axis=0)
    l = np.linalg.norm(d, axis=1)
    keep = l > 1e-9
    d, l = d[keep], l[keep]
    if len(l) < 2:
        return math.inf
    u = d / l[:, None]
    giro = np.arccos(np.clip(np.einsum("ij,ij->i", u[1:], u[:-1]), -1.0, 1.0))
    return float(np.min(((l[1:] + l[:-1]) / 2) / np.maximum(giro, 1e-12)))


# Los pasos en que la punta sale por lo bajo en una curva abierta de este radio (d; negativo, hacia su
# derecha) y la cuerda que descansa en la mesa no se mueve hasta que le llega la vuelta (`_en_reposo`). En el
# fugitivo 2, la punta vuelve al palo desde 88 d: en el motor, la cuerda que arrastra empujaba a la que
# descansa, que se arrugaba detrás de la punta y hacía un aro que viajaba con ella hasta el palo (24 dic: «la punta en una curva abierta hasta el palo, sin aro ni gancho»). La curva abierta
# sola no lo quitaba: salía hacia el otro lado.
AIRE_ABIERTO = {("fugitivo", 2): -5.0}
REPOSO_ANTES = 6.0      # d: la cuerda en reposo queda suelta desde esto antes de la vuelta. Con 3, al arrancar
                        # la punta la estiraba un 0,6 %
REPOSO_BORDE = 4.0      # d: y en esto pasa de sujeta a suelta


# Los pasos en que la punta que viene de lejos va por el arco de siempre, aunque quepa por lo bajo.
# Liberación rápida 4 (11 dic): con lo bajo, el motor llegó al enhebrado con la cola que la punta
# arrastra corrida 9 d de lado sobre la mesa; el firme del cruce 3, que la guía levanta a 2,9 d para que
# la punta pase por debajo, solo subió a 1,9, la punta chocó con él a 2,0, quedó 1,8 d atrás de la guía,
# y el firme bajó debajo de ella (3U en vez de 3O, 19 fallas). La guía del enhebrado es la misma con el
# arco (solo empieza 23 cuadros antes), y en main ataba entero. Lo bajo pasa sobre la cola arrastrada
# en los 23 pasos que van por ahí (de 0,6 a 3,2 d en 3D; en la liberación, 1,7), así que eso no la separa
# de los que atan.
# Media llave 2 (Gabriel, 14 dic: «Sí, al arco»): por lo bajo, en el motor la cuerda se estiraba un 3,2 %
# y quedaba tirante contra algo, cada vez más con cada tanda de asentar, sin llegar a la pose (150 min sin
# terminar); por el arco, en main, un 0,17 % y ataba entero. La guía casi no cambia: en este paso el arco
# también va bajo, a 2 d desde la mitad (`D:/nudos/atar-33/sesion/aire-nuevo/media-llave-2-aire.png`).
AIRE_ARCO = {("nudo-de-liberacion-rapida", 4), ("media-llave-y-dos-cotes", 2)}

# Los pasos en que la punta va por el aire lo más baja que puede (`_alto_pegado`), y no a AIRE_SOBRE
# por encima de lo más alto del nudo. Ballestrinque 4 (Gabriel, 16 dic, del movimiento alrededor del
# poste): la punta, detrás del palo, subía a 5,4 d (la cuerda sobre el palo, a 4,5, más 1,5) para
# bajar enseguida por detrás de él a la entrada, sin pasar por encima de nada. Constrictor 3 y 4 (Gabriel,
# 16 dic: «Pido el mismo cambio»): la punta subía a 6,0 y 6,4 d; el 2 ya va a lo mínimo, la entrada
# más 0,5 (lo alto de ese paso es la punta dando la vuelta encima del palo, ya enhebrando).
# Vuelta de cornamusa 4 a 6 (Gabriel, 16 dic: «Lo mismo»): con la cola en U, los arcos de los pasos 2 y 3
# ya van a 2,1 y 2,6 d; el del 6 bajaba de 6,1 a 4,6.
# Liberación rápida 3 (Gabriel, 17 dic: «aplicale lo mismo a todos los que consideres»): con la cola en U,
# la punta subía a 7,0 d; pegada, a 2,6. En el 2, lo alto (6,5 d) no es el arco, y el 4 va por el arco.
# Media llave y dos cotes 3 y 5 (Gabriel, 16 dic: «lo mismo que con el ballestrinque»): la punta subía a
# 8 d en los dos cotes; pegada, a 2,8 y 2,9. El 2, que rodea el poste, va por el arco (`AIRE_ARCO`).
# Liberación rápida 4 (Gabriel, 19 dic: «Sí, el 1 y el 3»): la mano subía la punta a 7,3 d y la cola larga
# del paso 3 se arrugaba en S; por el arco (sigue en `AIRE_ARCO`), pegada, a 4,6.
AIRE_PEGADO = {("ballestrinque", 4), ("constrictor", 3), ("constrictor", 4),
               ("vuelta-de-cornamusa", 4), ("vuelta-de-cornamusa", 5), ("vuelta-de-cornamusa", 6),
               ("nudo-de-liberacion-rapida", 3), ("nudo-de-liberacion-rapida", 4),
               ("media-llave-y-dos-cotes", 3), ("media-llave-y-dos-cotes", 5)}
AIRE_SOBRE = 1.5        # d: el arco de siempre pasa esto sobre lo más alto del nudo
AIRE_PEGADO_PASO = 0.25 # d: `_alto_pegado` prueba las alturas de a esto


def _alto_pegado(p0, t0, p1, t1, alto: float, quieta, solido) -> float:
    """La altura más baja del arco (`_aire`, con `_alejar_aire`), de la mínima (la de la punta más 1 d
    y la de la entrada más 0,5) hasta `alto`, de a AIRE_PEGADO_PASO, con la que el camino no entra en
    el anfitrión ni pasa a menos de AIRE_HOLGURA (de eje a eje) de la cuerda que no se mueve (`quieta`),
    salvo en los últimos AIRE_ENTRADA, donde la punta llega a lo que cruza (en el ballestrinque 4, la
    entrada queda contra el costado del palo, 0,15 d dentro de él). Del anfitrión tampoco cuentan los
    primeros AIRE_ENTRADA, donde la punta sale de junto a él (en el constrictor 3, el arco de siempre
    roza el costado del palo 0,04 d, a cualquier altura). Si ninguna sirve, `alto`."""
    from scipy.spatial import cKDTree
    minimo = max(float(p0[2]) + 1.0, float(p1[2]) + 0.5)
    arbol = cKDTree(quieta) if len(quieta) else None
    for a in np.arange(minimo, alto, AIRE_PEGADO_PASO):
        Q = _alejar_aire(_aire(p0, t0, p1, t1, float(a)), quieta, solido)
        Q, l = _por_largo(Q, 0.1)
        lejos = l < l[-1] - AIRE_ENTRADA
        medio = lejos & (l > AIRE_ENTRADA)
        if solido is not None and medio.any() and float(solido.penetracion(Q[medio])) > 0.0:
            continue
        if arbol is not None and lejos.any() and float(arbol.query(Q[lejos])[0].min()) < AIRE_HOLGURA:
            continue
        return float(a)
    return alto


def _sale_abierta(p0, t0, K, radio: float) -> np.ndarray:
    """La salida de la punta con `AIRE_ABIERTO`: un arco de |`radio`| desde p0 y su dirección t0, hacia la
    izquierda (la derecha, si es negativo), hasta mirar a K, y subiendo a su altura en AIRE_SALE."""
    r, lado = abs(radio), math.copysign(1.0, radio)
    th = math.atan2(t0[1], t0[0]) + lado * np.linspace(0.0, 2 * math.pi, 1441)
    c = p0[:2] + lado * r * np.array([-math.sin(th[0]), math.cos(th[0])])
    xy = c + lado * r * np.column_stack([np.sin(th), -np.cos(th)])
    v = K[:2] - xy
    falta = np.abs((np.arctan2(v[:, 1], v[:, 0]) - th + math.pi) % (2 * math.pi) - math.pi)
    n = int(np.argmax(falta < math.radians(0.5))) + 1
    s = r * np.abs(th[:n] - th[0])
    z = p0[2] + (K[2] - p0[2]) * _suave5(np.clip(s / AIRE_SALE, 0.0, 1.0))
    return np.column_stack([xy[:n], z])


def _aire_bajo_juntar(p0, t0, p1, arco, sube: float, abierto: float = 0.0):
    """El camino de `_aire_bajo` que se junta con `arco` a `sube` de la entrada: (camino, lo bajo,
    joroba), con la joroba lo que sube desde que deja lo bajo sobre lo bajo y la entrada; o None. Con
    `abierto`, sale en una curva de ese radio (`_sale_abierta`)."""
    lejos = np.linalg.norm(arco[:, :2] - p1[:2], axis=1)
    j = int(np.argmax(lejos <= sube))
    if j < 2 or j > len(arco) - 2:
        return None
    d = (p1 - p0)[:2]
    d = d / np.linalg.norm(d)
    A = arco[j]
    tA = arco[j + 1] - arco[j - 1]
    tA = tA / max(float(np.linalg.norm(tA)), 1e-12)
    txy = np.r_[tA[:2], 0.0]
    txy = txy / max(float(np.linalg.norm(txy)), 1e-12)
    K = np.r_[A[:2] - AIRE_TREPA * txy[:2], float(p0[2]) + AIRE_BAJO]
    R = np.r_[p0[:2] + AIRE_SALE * d, float(p0[2]) + AIRE_BAJO]
    if abierto:
        sale = _sale_abierta(p0, t0, K, abierto)
        R = np.r_[sale[-1, :2], K[2]]
    hacia = np.r_[(K - R)[:2], 0.0]
    hacia = hacia / max(float(np.linalg.norm(hacia)), 1e-12)
    m0 = np.r_[0.5 * np.asarray(t0, float)[:2], 1.0]
    m0 = m0 / np.linalg.norm(m0)
    l0, l1, l2 = (float(np.linalg.norm(q)) for q in (R - p0, K - R, A - K))
    if not abierto:
        sale = _hermite(p0, R, m0 * 1.2 * l0, hacia * 1.2 * l0)
    bajo = np.vstack([sale, _hermite(R, K, hacia * 0.5 * l1, txy * 0.5 * l1, n=max(60, int(l1 / 0.5)))[1:]])
    llega = np.vstack([_hermite(K, A, txy * 0.8 * l2, tA * 0.8 * l2)[1:], arco[j + 1:]])
    return np.vstack([bajo, llega]), bajo, float(llega[:, 2].max()) - max(float(K[2]), float(p1[2]))


def _aire_bajo(p0, t0, p1, t1, alto: float, quieta, solido=None, abierto: float = 0.0) -> np.ndarray | None:
    """El camino de la punta por el aire cuando viene de lejos (Gabriel, 10 dic: «Después del corte»).
    Con el arco de `_aire`, la punta subía a mitad de camino, lejos del nudo, y salía de cuadro (en el
    fugitivo 4, 5,4 s). Ahora sale dando la vuelta hacia arriba, como el arco (la punta casi siempre
    mira lejos de la entrada: la cola acostada sale derecha del nudo), va baja, AIRE_BAJO sobre donde
    estaba, y sube en AIRE_TREPA a juntarse con el arco cerca de la entrada; desde ahí es el arco,
    que llega a la entrada como siempre (en el fugitivo 4 la entrada está bajo el palo, y bajando por
    otro lado la punta atravesaba el palo 3,2 d). Se junta lo más lejos que puede, entre AIRE_SUBE y
    AIRE_SUBE_MIN, sin subir más de AIRE_JOROBA sobre lo bajo y la entrada (juntándose a 12 d del
    fugitivo 4, donde el arco ya va alto, la punta subía 3,8 d y volvía a bajar: «un movimiento
    raro») y sin doblarse más cerrado que AIRE_RADIO y que el arco. None si no hay dónde; si la punta
    viene de menos de AIRE_BAJO_DESDE; si lo bajo pasa a menos de AIRE_HOLGURA de la cuerda `quieta`,
    o si el camino entra en el anfitrión más que el arco: ahí va el arco entero."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    if float(np.linalg.norm((p1 - p0)[:2])) < AIRE_BAJO_DESDE:
        return None
    arco = _aire(p0, t0, p1, t1, alto)
    radio = min(AIRE_RADIO, _radio_min(arco))
    for sube in np.arange(AIRE_SUBE, AIRE_SUBE_MIN - 1e-9, -1.0):
        c = _aire_bajo_juntar(p0, t0, p1, arco, float(sube), abierto)
        if c is not None and c[2] <= AIRE_JOROBA and _radio_min(c[0]) >= radio:
            break
    else:
        return None
    Q, bajo, _ = c
    # Lo bajo, salvo el arranque: la punta sale de junto a lo que estaba.
    s = _largos_acum(bajo)
    mira, _ = _por_largo(bajo[s >= min(AIRE_SALE + 1.0, 0.5 * float(s[-1]))], 0.25)
    quieta = np.asarray(quieta, float).reshape(-1, 3)
    if len(quieta):
        from scipy.spatial import cKDTree
        if float(cKDTree(quieta).query(mira)[0].min()) < AIRE_HOLGURA:
            return None
    if solido is not None and hasattr(solido, "penetracion") and (
            float(solido.penetracion(mira)) > 0.0
            or float(solido.penetracion(_por_largo(Q, 0.1)[0])) > float(solido.penetracion(_por_largo(arco, 0.1)[0])) + 0.05):
        return None
    return Q


def _tramo_recto(Q, margen: float) -> tuple[float, float]:
    """El tramo más largo de `Q` (en largo desde su comienzo) donde, desde `margen` antes hasta
    `margen` después, la dirección no se aparta más de AIRE_RECTO grados; (0, 0) si no hay."""
    P, l = _por_largo(Q, 0.5)
    T = np.diff(P, axis=0)
    T = T / np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    lt = 0.5 * (l[1:] + l[:-1])
    k = max(1, int(round(margen / 0.5)))
    cmin = math.cos(math.radians(AIRE_RECTO))
    ok = np.array([float((T[max(0, i - k):i + k + 1] @ T[i]).min()) >= cmin for i in range(len(T))])
    mejor, i = (0.0, 0.0), 0
    while i < len(ok):
        if not ok[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(ok) and ok[j + 1]:
            j += 1
        if lt[j] - lt[i] > mejor[1] - mejor[0]:
            mejor = (float(lt[i]), float(lt[j]))
        i = j + 1
    return mejor


AIRE_CERCA = 1.5       # d: si la punta, por el aire, pasa a menos de esto (de eje a eje) de la cuerda que
AIRE_LEJOS = 2.5       # ya está sobre el palo, la mano cruza el palo esto más lejos de esa cuerda, a lo
AIRE_ARRIBA = 1.5      # largo del palo, y esto más alta (Gabriel, 9 dic: «Sí, así»)
AIRE_ENTRADA = 4.0     # d: salvo en esto antes de la entrada, donde la punta llega a la cuerda que cruza


def _alejar_aire(Q, quieta, solido) -> np.ndarray:
    """El camino de la punta por el aire (`_aire`), sin tocar la cuerda que ya está sobre un palo
    acostado (`quieta`: lo que no se mueve en el paso). En el paso 2 del ballestrinque doble, la
    punta pasaba sobre el palo pegada al firme y arrastraba 5 d el comienzo de la cola, que después
    volvía. Si pasa a menos de AIRE_CERCA, el camino sube AIRE_ARRIBA y se corre AIRE_LEJOS a lo
    largo del palo, alejándose de esa cuerda, del todo donde pasaba más cerca y nada en sus dos
    extremos: sale de la punta y llega a la entrada como antes. Si no, o si donde pasa más cerca
    está a menos de AIRE_ENTRADA de la entrada, devuelve el mismo Q."""
    from .anfitrion import Poste
    if not isinstance(solido, Poste) or len(quieta) == 0:
        return Q
    x, _, r = solido.cilindricas(quieta)
    sobre = ((r < solido.rb + 0.3) & (x > solido.desde) & (x < solido.hasta)
             & (quieta[:, 2] > solido.zc))
    P = quieta[sobre]
    if not len(P):
        return Q
    D = np.linalg.norm(Q[:, None, :] - P[None, :, :], axis=2).min(axis=1)
    k = int(np.argmin(D))
    if D[k] >= AIRE_CERCA:
        return Q
    signo = 1.0 if Q[k, 0] >= float(P[:, 0].mean()) else -1.0
    s = _largos_acum(Q)
    sk, L = float(s[k]), float(s[-1])
    if L - sk < AIRE_ENTRADA:
        # Llegando a la entrada, la punta tiene que pasar junto a lo que cruza (13 pasos sobre el
        # palo, 9 dic); en el ballestrinque doble 2, pasaba más cerca 8,7 d antes.
        return Q
    w = np.where(s <= sk, _suave(np.clip(s / max(sk, 1e-9), 0.0, 1.0)),
                 _suave(np.clip((L - s) / max(L - sk, 1e-9), 0.0, 1.0)))
    return Q + w[:, None] * np.array([signo * AIRE_LEJOS, 0.0, AIRE_ARRIBA])


def _al_alcance(r: float, r0: float, largo: float, tirante: bool = False) -> float:
    """La distancia r de lo que lleva la mano a lo último que la guía sostiene antes de la cuerda
    suelta, sin pasar de ALCANCE veces el `largo` de cuerda que hay entre los dos, si la cola sale
    tirante (r0, al salir, ya casi en el límite). Con la cola acostada en línea recta, la mano la
    llevaba hacia fuera, pedía hasta un 6 % más de cuerda de la que hay y la cuerda se estiraba un
    2 % (el tensor ajustable y los pasos 2 sobre el poste, el atado de los 33, 6 dic). Donde se
    pasaría, frena en ALCANCE_FRENO del largo, con la velocidad continua, y el límite es lo que mide
    al salir más el freno. Si sale con holgura, no frena: la cuerda guiada la da (el ballestrinque
    pide hasta un 20 % de más y ata), y frenada, la cola se enredaba (el paso 3 del tensor).
    Con `tirante`, frena aunque salga con holgura (`animar_largo`: el paso se estiró)."""
    w = ALCANCE_FRENO * largo
    if r0 < ALCANCE * largo - w and not tirante:
        return r
    rodilla = r0
    if r <= rodilla:
        return r
    return rodilla + w * (1.0 - math.exp(-(r - rodilla) / w))


def _suelto_y_visc(k, manos):
    """Cuánto va suelto cada nodo (0 a 1) y su viscosidad, según su resorte: lo suelto (sin
    resorte) lleva su propia memoria (`seguir`) y casi no tiene roce con el aire; lo que la guía
    lleva, como en T17. La memoria suelta se extiende un nodo a cada lado de lo suelto, donde la
    curvatura de la guía no sirve."""
    w = np.clip(np.asarray(k, float) / RESORTE, 0.0, 1.0)
    w[np.asarray(manos, int)] = 1.0
    p = 1.0 - w
    p = np.maximum.reduce([p, np.r_[p[1:], 0.0], np.r_[0.0, p[:-1]]])
    return p, VISC_LIBRE + (VISCOSIDAD_GUIA - VISC_LIBRE) * w


def _curvatura_segura(G) -> np.ndarray:
    """`Varilla.curvatura_de`, con cero donde la guía tiene dos puntos juntos (un nodo suelto
    puede tener su lugar de llegada justo donde está el que ya pasó la entrada)."""
    G = np.asarray(G, float)
    e, f = G[1:-1] - G[:-2], G[2:] - G[1:-1]
    D = np.linalg.norm(e, axis=1) * np.linalg.norm(f, axis=1) + np.einsum("ij,ij->i", e, f)
    out = np.zeros((len(G) - 2, 3))
    ok = D > 1e-9
    out[ok] = 2 * np.cross(e[ok], f[ok]) / D[ok, None]
    return out


def _cuadro_largo(G, h, k, manos, suelto=True, largos=None) -> CuadroGuia:
    N = len(G)
    k, curvatura = _aflojar(G, h, np.asarray(k, float), _curvatura_segura(G))
    if suelto:
        p, visc = _suelto_y_visc(k, manos)
    else:
        p, visc = None, None
    largos = np.full(N - 1, float(h)) if largos is None else np.asarray(largos, float)
    return CuadroGuia(G=G, k=k, manos=np.asarray(manos, int), largos=largos,
                      curvatura=curvatura, largo_fijo=True, viscosidad=visc, suelto=p)


def _largos_de(A: PoseVideo, B: PoseVideo, w: float) -> np.ndarray:
    """Los largos de reposo de un cuadro del tramo de A a B: los de cada tramo de A, que van
    hacia los de B. En las fichas del motor la cuerda queda un 0,1 % más corta que h (está
    asentada), y la cola de más mide h: con h de reposo, al soltarse la cola, lo guiado la
    empujaba a lo largo y la cola saltaba 0,33 d en un cuadro."""
    LA = np.linalg.norm(np.diff(A.X, axis=0), axis=1)
    LB = np.linalg.norm(np.diff(B.X, axis=0), axis=1)
    return LA + w * (LB - LA)


def _tramo_apretar(A: PoseVideo, B: PoseVideo, firme: bool = False) -> Tramo:
    """La guía del nudo terminado que se aprieta (`aprieta_como_ficha`): por los estados de `B.apretar`
    (el primero es A), repartidos como en `_repartir_apretado`, pero sin que ningún nodo pase de
    VEL_TIRAR, la mano que tira. El motor la sigue y el contacto separa lo que, en línea recta de un
    estado al siguiente, se cruzaría. Las manos, en el firme (que corre con la cuerda que sale del
    nudo) y en el chicote. Con `firme`, cada cuadro sin aflojar donde dobla cerrado (`_asentado`): los
    estados son cuerdas que el motor puede tomar (`animar_largo`)."""
    estados = [np.asarray(x, float) for x in B.apretar]
    d = np.array([0.0] + [float(np.max(np.linalg.norm(b - a, axis=1))) for a, b in zip(estados[:-1], estados[1:])])
    s = np.cumsum(d) / max(float(d.sum()), 1e-12)
    nf = max(2, int(round(APRETAR * FPS)))
    while float(d.sum()) * float(np.max(np.diff(_suave_t(nf + 1)))) * FPS > VEL_TIRAR:
        nf += 1
    N = len(B.X)
    largos = np.linalg.norm(np.diff(A.X, axis=0), axis=1)
    def cuadro(G):
        c = _cuadro_largo(G, B.h, np.full(N, RESORTE), [0, N - 1], suelto=False, largos=largos)
        if firme:
            c.k = np.full(N, RESORTE)
            c.curvatura = _curvatura_segura(G)
        return c
    guia = [cuadro(A.X.copy())]
    for u in _suave_t(nf + 1)[1:]:
        k = int(np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(estados) - 2))
        t = 0.0 if s[k + 1] <= s[k] else float(np.clip((u - s[k]) / (s[k + 1] - s[k]), 0.0, 1.0))
        G = estados[k] + t * (estados[k + 1] - estados[k])
        guia.append(cuadro(G))
    guia[-1] = cuadro(B.X.copy())
    fases = {"apretar": (0, nf)}
    guia += _asentado(A, B, firme=firme)
    fases["asentar"] = (nf + 1, len(guia) - 1)
    return Tramo(B.n, "apretar", A.X.copy(), B.X.copy(), guia, fases)


def _asentado(A: PoseVideo, B: PoseVideo, firme: bool = False) -> list[CuadroGuia]:
    """El final de cada tramo: la guía en la pose de llegada y los resortes subiendo hasta
    RESORTE_FIN en ASENTAR s (reemplaza a `encajar`). La mano ya soltó. Con `firme`, sin aflojar
    donde la pose dobla cerrado vista desde arriba (`_aflojar`): la pose es una cuerda que el motor
    puede tomar, sin cúspides, así que el resorte entero y la curva de la pose (`animar_largo`)."""
    out = []
    nA = max(1, int(round(ASENTAR * FPS)))
    largos = _largos_de(A, B, 1.0)
    for i in range(1, nA + 1):
        kk = RESORTE + (RESORTE_FIN - RESORTE) * (i / nA) ** 2
        c = _cuadro_largo(B.X.copy(), B.h, np.full(len(B.X), kk), [0], suelto=False, largos=largos)
        if firme:
            c.k = np.full(len(B.X), kk)
            c.curvatura = _curvatura_segura(B.X)
        out.append(c)
    return out


def _acomodar(x, A: PoseVideo, B: PoseVideo, solido=None) -> list[CuadroGuia]:
    """La guía que lleva la cuerda de donde la dejó el motor (x) a la pose de B en `B.acomoda` s, sin meterla
    en la mesa ni en el anfitrión. Va antes de `_asentado`."""
    out, n = [], max(1, int(round(B.acomoda * FPS)))
    largos, todos = _largos_de(A, B, 1.0), np.ones(len(B.X), bool)
    piso = np.minimum(np.minimum(x[:, 2], B.X[:, 2]), 0.5)
    for i in range(1, n + 1):
        G = x + (B.X - x) * float(_suave5(i / n))
        G[:, 2] = np.maximum(G[:, 2], piso)
        if solido is not None and hasattr(solido, "empujar"):
            solido.empujar(G, todos)
        k = np.full(len(G), RESORTE * min(1.0, i / (ACOMODA_ENTRA * FPS)))
        out.append(_cuadro_largo(G, B.h, k, [0], suelto=False, largos=largos))
    return out


CINTA_M = 400          # puntos de la curva que se achica (`_Cinta`)
JUNTA_CINTA = 3.0      # d: lo que tarda la curva en juntarse con el camino en p*


@dataclass
class _Cinta:
    """La bolsa de A que se achica mientras la mano tira de la punta por el camino de B (T21c),
    cuando la punta de A ya está en ese camino (`_cinta`), así que no hay aire: es el chicote que
    sube por la gaza pequeña del as de guía mientras la gaza grande se achica, y el que baja por
    ella mientras se aprieta el collar. Lo que ya pasó por p* sigue el camino; lo de antes, de s1
    a p*, es una curva que va de la forma de A a la de B y mide lo que queda de cuerda de ese
    lado."""
    u_ini: float          # la punta de A, en el camino de B (u = σ − o de B)
    s_ent: float          # p*, en u
    s1: float             # σ donde empieza la curva que se achica
    s2: float             # σ de A que está en p*
    A: np.ndarray         # (CINTA_M, 3): el tramo de A de s1 a s2, repartido igual a lo largo de él
    B: np.ndarray         # el de B, de s1 a p*
    pesos: np.ndarray
    largos: np.ndarray    # lo que mide la mezcla de A y B con cada peso (sin crecer)

    def curva(self, largo: float):
        """La mezcla de A y B que mide `largo` y su largo hasta cada punto."""
        w = float(np.interp(largo, self.largos[::-1], self.pesos[::-1]))
        S = (1 - w) * self.A + w * self.B
        return S, _largos_acum(S)


def _cinta(A: PoseVideo, B: PoseVideo, V) -> _Cinta | None:
    """Si la punta de A ya está en el camino V de B (a menos de TOL_CINTA vista desde arriba y de
    ALTO_CINTA de alto, yendo para el mismo lado) y B la lleva más adelante, la mano tira de ella
    sin levantarla por el aire. Lo que A tiene desde s2 hasta la punta ya está en el camino,
    corrido lo que la punta va a avanzar; la curva que se achica va del comienzo de la bolsa de A
    (s1) hasta p*, donde s2 entra al camino."""
    h, N, o = B.h, len(B.X), B.o
    if A.bolsa is None:
        return None              # sin bolsa no hay cuerda de más de este lado de la punta
    s_tip = (N - 1) * h

    def en_camino(p, q) -> bool:
        return (float(np.linalg.norm((p - q)[:2])) < TOL_CINTA
                and abs(float(p[2] - q[2])) < ALTO_CINTA)

    p = A.X[-1]
    seg = np.diff(V, axis=0)
    L2 = np.maximum(np.einsum("ij,ij->i", seg[:, :2], seg[:, :2]), 1e-18)
    t = np.clip(np.einsum("ij,ij->i", (p - V[:-1])[:, :2], seg[:, :2]) / L2, 0.0, 1.0)
    q = V[:-1] + t[:, None] * seg
    # El más cercano desde arriba, pero entre dos pasadas por el mismo lugar (un cruce), la de la
    # altura más parecida.
    d = np.linalg.norm((q - p)[:, :2], axis=1) + 0.3 * np.abs(q[:, 2] - p[2])
    i = int(np.argmin(d))
    if not en_camino(p, q[i]):
        return None
    u_ini = (i + float(t[i])) * h
    m = max(1, int(round(0.6 / h)))
    ta = (A.X[-1] - A.X[-1 - m])[:2]
    tv = (_en(V, h, min(u_ini + 0.3, (len(V) - 1) * h)) - _en(V, h, max(u_ini - 0.3, 0.0)))[:2]
    if float(np.dot(ta, tv)) < 0.5 * float(np.linalg.norm(ta) * np.linalg.norm(tv)):
        return None
    delta = s_tip - o - u_ini
    if delta < h:
        return None
    j = N - 1
    while j > 0 and (j - 1) * h - o - delta >= 0 and \
            en_camino(A.X[j - 1], _en(V, h, (j - 1) * h - o - delta)):
        j -= 1
    s2 = j * h
    # La curva que se achica empieza donde empieza la bolsa de A. Lo de antes va de A a B nodo a
    # nodo, como en «punta»: las fichas de dos pasos, asentadas cada una por su lado, difieren
    # en todo el nudo (en el paso 4 del as de guía, el chicote que sube empuja la gaza pequeña
    # más de 0,5 d), y la curva no puede tragarse los cruces.
    i1 = int(math.floor(A.bolsa[0] / h + 1e-9))
    return _cinta_de(A, B, u_ini, s2 - o - delta, j, i1)


def _cinta_de(A: PoseVideo, B: PoseVideo, u_ini: float, s_ent: float, j: int, i1: int) -> _Cinta | None:
    """La cinta con la punta de A en u_ini del camino de B, p* en s_ent (u) y la curva que se
    achica de los nodos i1 a j de A (j: el que está en p*) a la cuerda de B de i1 a p*."""
    h, o = B.h, B.o
    s2 = j * h
    sB = o + s_ent
    if i1 * h > min(sB, s2) - 1.0:
        return None
    nB = int(math.floor(sB / h + 1e-9))
    TB = B.X[i1:nB + 1]
    if sB - nB * h > 1e-6:
        TB = np.vstack([TB, _en(B.X, h, sB)])
    TA, TB = _uniforme(A.X[i1:j + 1], CINTA_M), _uniforme(TB, CINTA_M)
    pesos = np.linspace(0.0, 1.0, 201)
    largos = np.array([float(np.sum(np.linalg.norm(np.diff((1 - w) * TA + w * TB, axis=0), axis=1)))
                       for w in pesos])
    return _Cinta(u_ini, s_ent, i1 * h, s2, TA, TB, pesos, np.minimum.accumulate(largos))


LAZO_MIN = 4.0         # d: con menos cuerda de más que esto entre el nudo y la punta, la mano la
                       # lleva por el aire con lo de detrás suelto (`_tramo_largo_punta`)


def _entrada(refs_B, s0: float, u_ficha: float, u_fin: float, h: float, solido=None,
             V=None, resto_A=None, suave: bool = False) -> float:
    """La entrada al camino de B (en u): ENTRADA antes del primer cruce nuevo y al menos
    ENTRADA_JUSTA después de donde B se separa de A (s0); sin cruces nuevos, ENTRADA_MIN después
    de s0. Con ENTRADA_MIN también con un cruce, en el paso 3 del simple (el cruce, 1,8 d después
    de s0) la punta entraba 0,26 d antes de él, bajando del aire, y caía encima del tramo que tenía
    que pasarle por encima (el atado de los 33, 6 dic). Si el camino V pasa bajo el anfitrión
    (`solido`) antes de ahí, la punta entra ENTRADA_JUSTA antes: por el aire pasaba por encima del
    poste, y la cuerda le daba la vuelta por arriba (paso 5 de la presilla de alondra). Si la
    cuerda de A después de s0 (`resto_A`) ya pasa primero por debajo, no hace falta: en el paso 2
    de la media llave, la cola del paso 1 ya está bajo el poste."""
    cerca = [max(a, b) for a, b, _ in refs_B if s0 - h <= max(a, b) <= u_ficha + 1e-6]
    primero = min(cerca, default=None)
    s_ent = s0 + ENTRADA_MIN if primero is None else max(primero - ENTRADA, s0 + ENTRADA_JUSTA)
    s_ent = min(s_ent, u_fin)
    if solido is not None and V is not None and not (
            resto_A is not None and _primero_debajo(solido, resto_A)):
        for i in range(max(0, int(math.ceil(s0 / h))), min(len(V), int(s_ent / h) + 1)):
            if _debajo(solido, V[i]):
                return max(i * h - ENTRADA_JUSTA, min(s0 + ENTRADA_JUSTA, s_ent))
    if suave and solido is not None and V is not None:
        # Con `suave`: si ahí el camino todavía sube por el costado del anfitrión, la punta entra donde deja de
        # subir (hasta ENTRADA_JUSTA antes del cruce, o del final de la ficha): la mano que bajaba
        # del aire a la entrada y volvía a subir por el camino hacía una V que el motor no seguía, y
        # la punta se veía rebotar contra el palo (el paso 5 del ballestrinque doble, Gabriel, 9 dic).
        lim = min(u_fin, (primero if primero is not None else u_ficha) - ENTRADA_JUSTA)
        i = int(round(s_ent / h))
        while i + 1 < len(V) and (i + 1) * h <= lim + 1e-9 and V[i + 1, 2] > V[i, 2] + 1e-3:
            i += 1
        s_ent = max(s_ent, i * h)
    return s_ent


def _lazo(A: PoseVideo, B: PoseVideo, V):
    """El lazo (T21c): la punta de A está lejos, al final de la cola acostada, y vuelve junto
    al nudo para entrar al camino de B (a pasar bajo el firme en el paso 5 del as de guía). Por el
    aire y con la cola suelta, la cola se amontonaba en un rollo junto al nudo (Gabriel, 27 nov).
    La pose intermedia A' guarda toda esa cuerda en una bolsa: el camino de B desde donde se separa
    de A hasta la entrada, inflado (`_inflar`), con la punta en la entrada y levantada por la mano.
    Da (A', la cinta de A' a B), o None si la cuerda de más es poca o la bolsa no cabe."""
    import dataclasses
    h, N, o = B.h, len(B.X), B.o
    s_tip = (N - 1) * h
    u_fin = s_tip - o
    s0 = B.en_video((B.r1 - 1) * B.h_ficha) - o
    refs_B = [(a - o, b - o, e) for a, b, e in _referencia(B.X, h) if min(a, b) >= o - 1e-9]
    s_ent = _entrada(refs_B, s0, B.fin - o, u_fin, h)
    i1 = int(math.ceil((o + s0) / h - 1e-9))
    sa = i1 * h
    if sa > o + s_ent - 1.0:
        return None
    P, _ = _tramo_fino(V, h, sa - o, s_ent, h / 4)
    largo = s_tip - sa
    sobra = largo - float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
    if sobra < LAZO_MIN:
        return None
    Y = _inflar(P, sobra)
    if Y is None:
        return None
    sig = np.arange(N) * h
    uV = np.arange(len(V)) * h
    # Lo que la bolsa no puede pisar: el nudo de B y el camino que la punta va a hacer.
    resto = np.vstack([B.X[sig < sa - BOLSA_VECINOS], V[uV > s_ent + BOLSA_VECINOS]])
    if not _bolsa_cabe(Y, P, resto, h):
        return None
    Xp = B.X.copy()
    l = _largos_acum(Y)
    ell = (sig[i1:] - sa) * l[-1] / largo
    Xp[i1:] = np.column_stack([np.interp(ell, l, Y[:, i]) for i in range(3)])
    # La mano lleva la punta levantada, y lo de detrás baja en DETRAS_MANO.
    uh = s_tip - PINZA
    Xp[:, 2] += ALTO_MANO * np.where(sig >= uh, 1.0, _suave(1 - (uh - sig) / DETRAS_MANO))
    Ap = dataclasses.replace(B, X=Xp, cola=0.0, bolsa=(sa, s_tip, sobra), bolsa_ficha=None)
    cinta = _cinta_de(Ap, B, s_ent, s_ent, N - 1, i1)
    return None if cinta is None else (Ap, cinta)


BARRIDO_RADIO = 15.0   # d: el barrido dura lo que tarda en girar, a VEL_AIRE, la cuerda a esto de
                       # donde empieza a girar (la punta, lejos, va más rápido). Con 10, lo que se
                       # ve de la cola pasaba a 19 d/s en el medio del giro
DOBLAR_RADIO = 10.0    # d: lo mismo para la cola que se dobla en la bolsa del lazo
BARRIDO_MAX = 0.9 * math.pi   # lo que puede girar la cola: más que eso ya no es un barrido
BARRIDO_SUAVE = 9      # cuadros: lo que sube cada tramo sobre un cruce, parejo en este tiempo
BARRIDO_SALTO = 5.0    # d: con la cola casi paralela al firme, el cruce corre por los dos hasta
                       # 1,7 d por cuadro; con el seguimiento de siempre (1 d), cada cuadro era un
                       # cruce nuevo, con la cola encima, y la guía la subía 8 d


def _mezcla_angular(A: PoseVideo, B: PoseVideo, ia: int, maximo: float = math.inf,
                    asentar: bool = True, fase: str = "barrer", modo: str = "barrido",
                    radio: float = BARRIDO_RADIO) -> Tramo | None:
    """La guía de A a B que mezcla los ángulos de la cuerda desde el nodo ia (T21c): cada tramo
    gira de su ángulo en A al de B (visto desde arriba) y se alarga de su largo en A al de B, y la
    cuerda se arma tramo a tramo desde ia, así que no se estira ni se encoge (mezclando los
    lugares nodo a nodo, la cola que se dobla queda más corta que la cuerda a mitad de camino, y
    el motor la arrugaba). Lo de antes de ia va nodo a nodo. Lo que se cruza sube con `alturas`
    (el firme, sobre la cola que pasa por debajo). None si algún tramo gira más que `maximo` o si
    hace nacer dos cruces juntos con el encima distinto (`_par_imposible`).
    Sin `asentar`, no lleva el asentado del final (lo sigue otro tramo)."""
    h, N = B.h, len(B.X)
    dA, dB = np.diff(A.X[ia:, :2], axis=0), np.diff(B.X[ia:, :2], axis=0)
    lA, lB = np.linalg.norm(dA, axis=1), np.linalg.norm(dB, axis=1)
    tA = np.unwrap(np.arctan2(dA[:, 1], dA[:, 0]))
    tB = np.unwrap(np.arctan2(dB[:, 1], dB[:, 0]))
    tB = tB - 2 * math.pi * round((tB[0] - tA[0]) / (2 * math.pi))
    giro = tB - tA
    if float(np.max(np.abs(giro))) > maximo:
        return None
    zA, zB = A.X[ia:, 2], B.X[ia:, 2]
    seg = max(ACOMODAR_MIN, float(np.max(np.abs(giro))) * radio / VEL_AIRE)
    nf = max(int(round(seg * FPS)), 2)
    S, Bx = A.X, B.X
    mov = np.linalg.norm(Bx - S, axis=1)
    refs_A, refs_B = _referencia(S, h), _referencia(Bx, h)
    c = int(round(((N - 1) * h - PINZA) / h))
    manos = [0, c - 1, c, c + 1]
    borr = []
    for f in range(nf + 1):
        w = float(_suave5(f / nf))
        env = math.sin(math.pi * w)
        G = S + w * (Bx - S)
        th = tA + w * giro
        ll = lA + w * (lB - lA)
        G[ia + 1:, :2] = G[ia, :2] + np.cumsum(ll[:, None] * np.column_stack([np.cos(th), np.sin(th)]), axis=0)
        G[ia:, 2] = zA + w * (zB - zA)
        borr.append(_Borrador(G=G, n=N, manos=manos, hasta=(N - 1) * h, mov=mov,
                              holgura=lambda a, b, env=env: (HOLGURA * env, 1.0),
                              exacto=Bx if f == nf else (S if f == 0 else None)))
    nacidos = []
    cruces = _seguir_cruces(borr, h, refs_A, refs_B, True, salto=BARRIDO_SALTO, nacidos=nacidos)
    if _par_imposible(nacidos):
        return None
    # Lo que sube cada tramo, parejo en el tiempo: el máximo de BARRIDO_SUAVE cuadros, promediado.
    # Con la cola casi paralela al firme, el cruce aparecía y desaparecía junto a la punta del
    # firme, que saltaba (un pico de 3300 d/s²).
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    base = np.array([b.G[:, 2] for b in borr])
    sube = np.array([alturas(b.G, h, cr, b.holgura) for b, cr in zip(borr, cruces)]) - base
    sube = uniform_filter1d(maximum_filter1d(sube, BARRIDO_SUAVE, axis=0, mode="nearest"),
                            BARRIDO_SUAVE, axis=0, mode="nearest")
    guia = []
    for f, b in enumerate(borr):
        G = b.G.copy()
        G[:, 2] = base[f] + sube[f]
        if b.exacto is not None:
            G = b.exacto.copy()
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), manos, suelto=False,
                                  largos=_largos_de(A, B, float(_suave5(f / nf)))))
    fases = {fase: (0, nf)}
    if asentar:
        guia += _asentado(A, B)
        fases["asentar"] = (nf + 1, len(guia) - 1)
    return Tramo(B.n, modo, S.copy(), Bx.copy(), guia, fases)


PAR_CERCA = 3.0        # d: dos cruces que nacen a menos de esto (sumado en las dos cuerdas)
PAR_CUADROS = 2        # y a menos de esto en cuadros nacen juntos, de una misma pasada


def _par_imposible(nacidos) -> bool:
    """Si dos cruces nacen juntos en el mismo lugar con el encima distinto. Cuando un tramo pasa
    sobre otro sin que ninguna punta cruce, los cruces nacen de a dos, y el mismo tramo va encima
    en los dos. En el paso 3 del ocho, la cola giraba sobre la vuelta y le pedía ir debajo en uno
    y encima en el otro: el motor no la deja atravesarse, así que terminaba con el cruce al revés
    (el atado de los 33, 6 dic). Ese paso se enhebra: la punta es la que pasa por debajo y por
    encima."""
    for i, (f1, a1, b1, e1) in enumerate(nacidos):
        for f2, a2, b2, e2 in nacidos[i + 1:]:
            if (abs(f1 - f2) <= PAR_CUADROS and abs(a1 - a2) + abs(b1 - b2) < PAR_CERCA
                    and e1 != e2):
                return True
    return False


def _tramo_largo_barrido(A: PoseVideo, B: PoseVideo, maximo: float = BARRIDO_MAX,
                         radio: float = BARRIDO_RADIO) -> Tramo | None:
    """La guía del paso A al B por un barrido (T21c): la cola gira entera, como un
    limpiaparabrisas, hasta su lugar en B (`_mezcla_angular`), y pasa por debajo (o por encima)
    de lo que cruza, que sube mientras pasa. Es pasar el chicote por debajo del firme en el paso
    5 del as de guía: la cola de 23 d está acostada arriba a la izquierda y termina a la derecha.
    Traer la punta junto al nudo la amontonaba en un rollo, y con dos puntas casi paralelas junto
    al nudo la bolsa del lazo se cruzaba a sí misma (Gabriel, 27 nov). None si la cola gira más
    que BARRIDO_MAX (no es un barrido), si A y B no tienen el mismo depósito o si al girar la cola
    pediría atravesarse (`_par_imposible`). Con `maximo`, gira hasta eso, y con `radio`, en ese tiempo (`BARRER`)."""
    h, N, o = B.h, len(B.X), B.o
    if abs(A.o - o) > 1e-9:
        return None
    s0 = B.en_video((B.r1 - 1) * B.h_ficha) - o
    ia = int(math.ceil((o + s0) / h - 1e-9))
    if ia > N - 4:
        return None
    return _mezcla_angular(A, B, ia, maximo=maximo, radio=radio)


def _tramo_largo_enhebrar(A: PoseVideo, B: PoseVideo, solido=None, lento: float = 0.0,
                          tirante: bool = False, suave: bool = False, recoger=None) -> Tramo:
    """La guía de un paso «punta» en que la punta pasa por algún cruce nuevo, por la primera
    manera que sirve: si la punta de A ya está en el camino de B, la cinta (la bolsa de A se achica
    mientras la mano tira); si no, el lazo (la cola se dobla en una bolsa junto a la entrada y
    después se achica), el barrido (la cola gira entera por debajo de lo que cruza) y, si nada de
    eso cabe o hay un anfitrión (que ni la bolsa ni el barrido conocen), por el aire con lo de
    detrás suelto (`_tramo_largo_punta`). Con `lento`, los últimos `lento` d de tirar van a
    VEL_TIRAR_LENTO; con `tirante`, la mano no se aleja del nudo; con `suave`, la mano no rebota
    contra el anfitrión, y con `recoger`, el lazo suelto se achica guiado al tirar
    (`_tramo_largo_punta`)."""
    h, N, o = B.h, len(B.X), B.o
    nV = int(math.floor(((N - 1) * h - o) / h + 1e-9)) + 1
    V = np.array([_en(B.X, h, o + i * h) for i in range(nV)])
    cinta = _cinta(A, B, V)
    if cinta is None and solido is None:
        tr = _tramo_largo_lazo(A, B, lento) or _tramo_largo_barrido(A, B)
        if tr is not None:
            return tr
    return _tramo_largo_punta(A, B, solido, cinta=cinta, lento=lento, tirante=tirante, suave=suave,
                              recoger=recoger)


def _tramo_largo_lazo(A: PoseVideo, B: PoseVideo, lento: float = 0.0) -> Tramo | None:
    """La guía del paso A al B por el lazo (`_lazo`): la mano trae la punta hasta la entrada y la
    cola se dobla, guiada, hasta la bolsa (`_mezcla_angular`, sin estirarse), y después tira por el
    camino y la bolsa se achica, como la gaza grande al subir el chicote por la gaza pequeña (la
    cinta de `_tramo_largo_punta`). Es volver por encima del firme en el paso 6 del as de guía.
    None si no va por el lazo: la punta ya está en el camino (cinta) o la cuerda de más es poca o
    no cabe."""
    h, N, o = B.h, len(B.X), B.o
    nV = int(math.floor(((N - 1) * h - o) / h + 1e-9)) + 1
    V = np.array([_en(B.X, h, o + i * h) for i in range(nV)])
    if _cinta(A, B, V) is not None:
        return None
    lazo = _lazo(A, B, V)
    if lazo is None:
        return None
    Ap, cinta = lazo
    t1 = _mezcla_angular(A, Ap, int(round(Ap.bolsa[0] / h)), asentar=False, fase="aire", modo="lazo",
                         radio=DOBLAR_RADIO)
    if t1 is None:
        return None
    t2 = _tramo_largo_punta(Ap, B, cinta=cinta, lento=lento)
    n1 = len(t1.guia)
    fases = {"aire": (0, n1 - 1)}
    fases.update({k: (a + n1, b + n1) for k, (a, b) in t2.fases.items()})
    return Tramo(B.n, "lazo", A.X.copy(), B.X.copy(), t1.guia + t2.guia, fases)


def _tramo_largo_punta(A: PoseVideo, B: PoseVideo, solido=None, cinta=None,
                       lento: float = 0.0, tirante: bool = False, suave: bool = False,
                       recoger=None) -> Tramo:
    """La guía del paso A al B con largo fijo, cuando B sigue el camino de A desde el firme y
    cambia hacia la punta (T21c). La mano toma la cuerda a PINZA de la punta, la lleva por el aire
    hasta el camino nuevo, la enhebra por él (los tramos de encima suben con `alturas`, como en
    T17) y tira de la cola hasta su lugar. Cada nodo que ya pasó la entrada sigue el camino que
    hizo la punta; lo que todavía no pasó queda suelto (sin resorte, con su peso) y se recoge solo
    al tirar. La pierna que va del nudo a la entrada vuelve a su lugar cuando queda poca cuerda
    por pasar.

    Si la punta de A ya está en el camino de B (`_cinta`, o la que se le da), no hay aire: la
    mano la toma ahí y tira, y la cuerda que todavía no pasó es la bolsa de A, que se achica
    guiada hasta la forma de B (la gaza grande del as de guía al subir el chicote por la gaza
    pequeña). Con `lento`, la mano tira los últimos `lento` d a VEL_TIRAR_LENTO. Con `tirante`, lo
    que lleva la mano no se aleja del nudo más que al salir (`_al_alcance`), aunque salga con
    holgura. Con `suave`, lo que la mano lleva por el aire no entra en el anfitrión y la punta no
    entra al camino donde todavía sube por su costado (`_entrada`): sin eso, la punta rebotaba
    contra el palo (`animar_largo`).

    Con `recoger` (un cuadro f, ya tirando, y la cuerda del motor en él, en un intento anterior con
    la misma guía hasta ahí), lo que todavía no pasó deja de ir suelto desde f: el lazo se achica
    guiado, de donde lo dejó el motor a la pierna de B (`_recogido`), por fuera del anfitrión. Suelto, en el
    paso 2 del ballestrinque doble, el lazo saltaba encima del palo y volvía a caer (Gabriel,
    9 dic: «la cuerda parece que rebota y no se mueve natural»)."""
    h, N, o = B.h, len(B.X), B.o
    s_tip = (N - 1) * h
    u_fin = s_tip - o
    u_ficha = B.fin - o                       # la punta de la ficha de B, en u
    s0 = B.en_video((B.r1 - 1) * B.h_ficha) - o
    sig = np.arange(N) * h
    # El camino de llegada, desde σ = o: la ficha de B y su cola, en u = σ − o.
    nV = int(math.floor(u_fin / h + 1e-9)) + 1
    V = np.array([_en(B.X, h, o + i * h) for i in range(nV)])
    cinta = cinta or _cinta(A, B, V)
    vuelta_u = _vuelta_u(V, h, u_ficha) if B.dobla_u and cinta is None else None
    dobla = (math.inf, -math.inf)
    if vuelta_u is not None:
        vuelta_u = vuelta_u + (u_ficha,)
        dobla = tuple(u_ficha + x for x in _doblado_limites(vuelta_u))
    # Los cruces de A que cuentan son los del tramo que ya está donde va a quedar (hasta s0): lo
    # que sigue (la punta vieja y la cola de más) cambia de lugar, y un cruce suyo por encima
    # puede ser, en B, uno por debajo en el mismo lugar de la cuerda. Lo de B, sin el depósito,
    # que no entra en el camino.
    refs_A = [(a - o, b - o, e) for a, b, e in _referencia(A.X, h)
              if min(a, b) >= o - 1e-9 and max(a, b) - o < s0 - h]
    refs_B = [(a - o, b - o, e) for a, b, e in _referencia(B.X, h) if min(a, b) >= o - 1e-9]
    # Los cruces que la punta tiene que enhebrar: los del camino nuevo de la ficha (con la cinta,
    # los que todavía tiene por delante; por los de atrás la cuerda solo corre).
    umbral = cinta.u_ini if cinta else s0
    nuevos = [c for c in refs_B if umbral - h <= max(c[0], c[1]) <= u_ficha + 1e-6]
    cerca = [max(a, b) for a, b, _ in nuevos]
    if cinta is None:
        s_ent = _entrada(refs_B, s0, u_ficha, u_fin, h, solido, V,
                         A.X[int(math.floor((o + s0) / h)):], suave=suave)
        # El aire: de la punta, donde está, a la entrada, levantada ALTO_MANO.
        m = max(1, int(round(0.6 / h)))
        t_ini = A.X[-1] - A.X[-1 - m]
        t_ini = t_ini / max(float(np.linalg.norm(t_ini)), 1e-12)
        E = _en(V, h, s_ent) + np.array([0.0, 0.0, ALTO_MANO])
        t_ent = _en(V, h, min(s_ent + 0.5, u_fin)) - _en(V, h, max(s_ent - 0.5, 0.0))
        t_ent[2] = 0.0
        t_ent = t_ent / max(float(np.linalg.norm(t_ent)), 1e-12)
        nudo = A.X[sig <= o + s0 + 1e-9]
        alto = max(float(np.max(nudo[:, 2])) + AIRE_SOBRE, float(A.X[-1, 2]) + 1.0, float(E[2]) + 0.5)
        if B.pegado:
            alto = _alto_pegado(A.X[-1], t_ini, E, t_ent, alto, nudo, solido)
        if B.gira:
            bajo = None
            Q, lq = _por_largo(_aire_derecho(A.X[-1], E, t_ent, alto))
        else:
            bajo = None if B.arco or A.sin_u is not None else _aire_bajo(
                A.X[-1], t_ini, E, t_ent, alto, nudo, solido, B.abierto)
            Q, lq = _por_largo(_aire_desde_u(A.X[-1], t_ini, E, t_ent) if A.sin_u is not None
                               else _aire(A.X[-1], t_ini, E, t_ent, alto) if bajo is None else bajo)
        Q2 = _alejar_aire(Q, nudo, solido)
        if Q2 is not Q:
            Q, lq = _por_largo(Q2)
        u_ini = s_ent - float(lq[-1])
        # Por lo bajo, rápido, solo donde va derecho: con margen para la cuerda que la mano lleva por
        # delante (ANTES_CRUCE + RAMPA) y para el reparto de los cambios de velocidad (dos SUAVIZAR).
        # Antes iba rápido hasta 15,6 d de la entrada, y juntándose con el arco a 5 d, ya subía.
        rapido = (0.0, 0.0) if bajo is None else _tramo_recto(Q, ANTES_CRUCE + RAMPA + 2 * SUAVIZAR)
        rapido = (u_ini + rapido[0], u_ini + rapido[1])
        rumbo = _rumbo_girando(A.X, h, t_ent, float(lq[-1])) if B.gira else None
    else:
        s_ent, u_ini = cinta.s_ent, cinta.u_ini
        rapido = (0.0, 0.0)
        rumbo = None

    def vel(u):
        if u < s_ent:
            return VEL_AIRE_BAJO if rapido[0] <= u < rapido[1] else VEL_AIRE
        if u <= u_ficha:
            if B.seguido:
                return VEL
            return VEL_CRUCE if min((abs(u - c) for c in cerca), default=math.inf) < CERCA_CRUCE else VEL
        if dobla[0] <= u <= dobla[1]:
            return DOBLA_VEL
        return VEL_TIRAR_LENTO if u > u_fin - lento else VEL_TIRAR

    U = _recorrido_largo(u_ini, u_fin, vel)
    F = len(U) - 1
    baja = max(1.0, ARRANQUE_LARGO * FPS)
    # Con la cinta, la mano levanta la punta al arrancar (en A está sobre la mesa); sin ella, la
    # punta ya sube por el aire.
    lifts = [float(_suave5((F - f) / baja)) * (float(_suave5(f / baja)) if cinta else 1.0)
             for f in range(F + 1)]
    mira = ANTES_CRUCE + RAMPA
    uV = np.arange(nV) * h
    mueve = min(s0, cinta.s1 - o) if cinta else s0
    borr = []
    for f, ut in enumerate(U):
        n_v = int(math.floor(min(u_fin, max(s_ent, ut) + mira) / h + 1e-9)) + 1
        mv = np.zeros(n_v)
        mv[min(n_v, max(0, int(mueve / h))):] = 1.0
        G = V[:n_v].copy()
        if vuelta_u is not None:
            G = _doblado(G, h, vuelta_u, ut)
        # La mano lleva la punta levantada ALTO_MANO, y lo de detrás baja en DETRAS_MANO: va en
        # la guía antes de las alturas, para que el tramo de encima de un cruce suba por encima
        # de la punta levantada (como en T17). Si no, quedaban tocándose y la punta se trababa.
        # Lo que viene por delante, por donde va a pasar la punta, también va levantado: cortado
        # en la punta, la punta caía entre un nodo levantado y otro no, y su altura iba y venía
        # 1 d cada vez que pasaba un nodo.
        u = uV[:n_v]
        uh = ut - PINZA
        mano = u >= s_ent - 1e-9
        w = np.where(u >= uh, 1.0, _suave(1 - (uh - u) / DETRAS_MANO))
        G[mano, 2] += ALTO_MANO * lifts[f] * w[mano]

        def hol(a, b, um=float(ut), lift=lifts[f]):
            nueva = max(a, b)
            if nueva < umbral - 1e-9:
                return 0.0, 1.0
            d = um - nueva
            antes = _rampa((d + ANTES_CRUCE + RAMPA) / RAMPA)
            despues = _rampa((DESPUES_CRUCE + RAMPA - d) / RAMPA)
            return HOLGURA * lift * antes * despues, (antes if d < 0 else 1.0)

        borr.append(_Borrador(G=G, n=n_v, manos=[], hasta=float(ut), mov=mv,
                              holgura=hol, exacto=V.copy() if f == F else None))
    cruces = _seguir_cruces(borr, h, refs_A, refs_B, True)
    c_pinza = int(round((s_tip - PINZA) / h))
    manos = [0, c_pinza - 1, c_pinza, c_pinza + 1]
    prefijo = sig <= (cinta.s1 if cinta else o + s0) + 1e-9
    de_v = prefijo & (sig >= o - 1e-9)
    punta = sig >= s_tip - PUNTA_GUIA - 1e-9
    pierna_toda = ~prefijo & (sig <= o + s_ent + 1e-9)
    if cinta:
        # Lo que A ya tiene en el camino puede quedar hasta TOL_CINTA de él: esa diferencia se va
        # en el arranque, sin saltar en el primer cuadro.
        en_v = sig >= cinta.s2 - 1e-9
        corrido = np.zeros((N, 3))
        corrido[en_v] = A.X[en_v] - np.array([_en(V, h, u_ini - (s_tip - s)) for s in sig[en_v]])
        junta_A = A.X[int(round(cinta.s2 / h))] - _en(V, h, s_ent)
    # Lo último que la guía sostiene antes de la cuerda suelta, y el primer nodo de lo que lleva
    # la mano: entre los dos, la cuerda que hay (`_al_alcance`).
    i_ancla = int(np.flatnonzero(prefijo)[-1])
    j_lleva = int(np.flatnonzero(punta)[0])
    largo_lleva = float(sig[j_lleva] - sig[i_ancla])
    r0_lleva = float(np.linalg.norm(A.X[j_lleva] - A.X[i_ancla]))
    # Con `recoger`: desde su cuadro, el lazo va de L0 (donde lo dejó el motor) a la pierna de B, LB.
    i_rec, X_rec = recoger if recoger is not None else (F + 1, None)
    L0 = None
    LB = B.X[i_ancla:int(np.flatnonzero(pierna_toda)[-1]) + 2] if pierna_toda.any() else None
    recogidos = []
    # Con `lazo_gira`, los ángulos en A y en B de lo ya puesto, vistos desde arriba, desde el nodo `i_gira`.
    i_gira = None
    if B.lazo_gira and B.bolsa is not None:
        i_gira = max(1, int((B.bolsa[0] - LAZO_GIRA_ANTES) / h))
        gira = [(np.unwrap(np.arctan2(d_[:, 1], d_[:, 0])), np.linalg.norm(d_, axis=1))
                for d_ in (np.diff(Y[i_gira:i_ancla + 1, :2], axis=0) for Y in (A.X, B.X))]
    guia = []
    for f, (b, cr) in enumerate(zip(borr, cruces)):
        ut = float(U[f])
        if b.exacto is not None:
            Vf = b.exacto
        else:
            Vf = b.G.copy()
            Vf[:, 2] = alturas(Vf, h, cr, b.holgura)
        w_f = float(_suave5(f / max(F, 1)))
        G = B.X.copy()
        G[de_v] = [_en(Vf, h, s - o) for s in sig[de_v]]
        G[prefijo] += (A.X[prefijo] - B.X[prefijo]) * (1 - w_f)
        if i_gira is not None and 0 < f < F:
            (th_A, l_A), (th_B, l_B) = gira
            th_, l_ = th_A + (th_B - th_A) * w_f, l_A + (l_B - l_A) * w_f
            G[i_gira + 1:i_ancla + 1, :2] = G[i_gira, :2] + np.cumsum(
                np.column_stack([np.cos(th_), np.sin(th_)]) * l_[:, None], axis=0)
        uj = ut - (s_tip - sig)
        enhebrado = (uj >= s_ent - 1e-9) & ~prefijo
        if cinta:
            queda = 1.0 - float(_suave5(f / baja))
            for j in np.flatnonzero(enhebrado):
                G[j] = _en(Vf, h, uj[j]) + corrido[j] * queda
            # La bolsa que se achica: de s1 a p*, con lo que todavía no pasó: el nodo que está en p*
            # es el que va s_tip − ut detrás de la punta (σ, sin el depósito: con depósito, como en
            # el as de guía en el árbol, la curva se estiraba hasta pasar la punta).
            s2 = s_tip - ut + s_ent
            curva = ~prefijo & ~enhebrado
            if curva.any():
                largo = s2 - cinta.s1
                S, lS = cinta.curva(largo)
                ell = (sig[curva] - cinta.s1) * lS[-1] / largo
                pos = np.column_stack([np.interp(ell, lS, S[:, i]) for i in range(3)])
                # En p* se junta con el camino (levantado por la mano y con lo que A tenía corrido).
                junta = _en(Vf, h, s_ent) + junta_A * queda - S[-1]
                pos += junta * _suave5(1 - (largo - (sig[curva] - cinta.s1)) / JUNTA_CINTA)[:, None]
                G[curva] = pos
            k = np.full(N, RESORTE)
            guia.append(_cuadro_largo(G, h, k, manos, largos=_largos_de(A, B, w_f)))
            continue
        sel = (punta | enhebrado) & ~prefijo
        # El aire llega a la entrada levantado ALTO_MANO sobre la ficha, pero el camino puede ir ahí
        # más alto (sube sobre un cruce): los últimos MEZCLA d del aire se acomodan a él en cada
        # cuadro. Si no, la punta y, 1,5 d después, la mano saltaban al entrar.
        junta = _en(Vf, h, s_ent) - E
        en_aire = np.zeros(N, bool)
        for j in np.flatnonzero(sel):
            u = uj[j]
            if u >= s_ent - 1e-9:
                p = _en(Vf, h, u)          # ya con la punta levantada
            elif u >= u_ini:
                p = np.array([np.interp(u - u_ini, lq, Q[:, i]) for i in range(3)])
                p = p + junta * float(_suave5((u - (s_ent - MEZCLA)) / MEZCLA))
                en_aire[j] = True
            else:
                p = _en(A.X, h, s_tip - (u_ini - u))
            G[j] = p
        if rumbo is not None and en_aire[-1]:
            # Lo que lleva la mano (también lo que todavía no salió del camino de A), acostado, girando de lado hacia
            # la entrada (`_rumbo_girando`).
            l_t = ut - u_ini
            th = rumbo(l_t)
            d_ = np.array([math.cos(th), math.sin(th), 0.0])
            js = np.flatnonzero(punta & ~enhebrado & ~prefijo)
            recta_ = G[-1] + (sig[js] - s_tip)[:, None] * d_
            b_ = float(_suave5(l_t / GIRA_ACUESTA)) * float(_suave5((s_ent - ut) / GIRA_JUNTA))
            G[js] = G[js] + (recta_ - G[js]) * b_
        # Con `suave`, lo que la mano lleva por el aire no entra en el anfitrión: en el paso 5 del ballestrinque
        # doble, al juntarse con el camino, la mano bajaba 0,48 d dentro del palo; el motor no la
        # seguía, la punta resbalaba por encima y volvía, y se veía rebotar contra el palo (Gabriel,
        # 9 dic). Se corre afuera, como el anfitrión aparta a la cuerda (`empujar`).
        if suave and solido is not None and en_aire.any() and hasattr(solido, "empujar"):
            solido.empujar(G, en_aire)
        # Lo que lleva la mano no se aleja del nudo más de lo que da la cuerda suelta
        # (`_al_alcance`): se corre entero hacia el nudo, medido en su primer nodo.
        lleva = sel & punta
        if lleva.any():
            dv = G[j_lleva] - G[i_ancla]
            r = float(np.linalg.norm(dv))
            r2 = _al_alcance(r, r0_lleva, largo_lleva, tirante)
            if r2 < r:
                G[lleva] += dv * ((r2 - r) / r)
        k = np.zeros(N)
        k[prefijo] = RESORTE
        k[sel] = RESORTE
        recien = enhebrado & ~punta
        k[recien] *= _suave(np.clip((uj[recien] - s_ent) / ENTRA, 0.0, 1.0))
        pierna = pierna_toda & ~sel
        libre = ~prefijo & ~sel
        if f >= i_rec and not cinta and libre.any():
            # Lo suelto va de lo último del prefijo al primer nodo que ya entró al camino.
            je = int(np.flatnonzero(sel & (sig > sig[i_ancla]))[0])
            if L0 is None:
                L0 = np.asarray(X_rec, float)[i_ancla:je + 1]
            G[libre] = _recogido(L0, LB, G[i_ancla], G[je], sig[libre] - sig[i_ancla],
                                 (je - i_ancla) * h, h)
            if solido is not None and hasattr(solido, "empujar"):
                solido.empujar(G, libre)
            k[libre] = RESORTE * float(_suave(min(1.0, (f - i_rec) / (RECOGER_ENTRA * FPS))))
            recogidos.append((f, libre))
        elif pierna.any():
            k[pierna] = RESORTE * _rampa((FLOJO - (u_fin - ut)) / FLOJO)
            G[pierna] = [_en(Vf, h, s - o) for s in sig[pierna]]
        if B.abierto and ut < s_ent:
            _en_reposo(G, k, A.X, libre, G[-1], h)
        guia.append(_cuadro_largo(G, h, k, manos, largos=_largos_de(A, B, w_f)))
    _dar_holgura(guia, h, solido)
    # Guiado desde el enhebrar (`recoge_antes`), la holgura corría el lazo hasta 0,5 d dentro del palo
    # (en el fugitivo 2): se vuelve a sacar.
    if B.recoge_antes and solido is not None and hasattr(solido, "empujar"):
        for f, libre in recogidos:
            solido.empujar(guia[f].G, libre)
    i_ent, i_ficha = int(np.searchsorted(U, s_ent)), int(np.searchsorted(U, u_ficha))
    if cinta:
        fases = {"enhebrar": (0, i_ficha), "tirar": (i_ficha, F)}
    else:
        fases = {"aire": (0, i_ent), "enhebrar": (i_ent, i_ficha), "tirar": (i_ficha, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    return Tramo(B.n, "cinta" if cinta else "punta", A.X.copy(), B.X.copy(), guia, fases)


def _vuelta_u(V, h: float, u_desde: float):
    """La vuelta de la cola en U del camino V (`_cola_u`), después de `u_desde`: (u donde empieza, su radio,
    el giro con signo, en radianes, dónde empieza y con qué dirección, vistos desde arriba, y el largo de
    ahí al final del camino), mirando desde la punta hacia atrás: lo recto del final y después lo que
    dobla con el radio de una de COLA_U_RADIOS. None si no hay."""
    P = V[:, :2]
    t = np.diff(P, axis=0)
    th = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    kap = np.abs(np.diff(th)) / h                  # en el nodo i + 1
    i = len(kap) - 1
    i0 = int(math.ceil(u_desde / h)) + 1
    curva = 0.5 / max(COLA_U_RADIOS)
    while i > i0 and kap[i] < curva:
        i -= 1
    fin = i
    while i > i0 and kap[i] >= curva:
        i -= 1
    if fin - i < 3:
        return None
    u0, u1 = (i + 1) * h, (fin + 1) * h
    giro = float(th[fin] - th[i])
    R = (u1 - u0) / max(abs(giro), 1e-9)
    if not (min(COLA_U_RADIOS) - 0.5 <= R <= max(COLA_U_RADIOS) + 0.5) or abs(giro) < math.radians(90):
        return None
    T = _en(V, h, u0)[:2]
    d = _en(V, h, u0 + h)[:2] - _en(V, h, u0 - h)[:2]
    return u0, R, giro, T, d / max(float(np.linalg.norm(d)), 1e-12), (len(V) - 1) * h - u0


def _doblado_limites(vuelta):
    """Entre qué largos de cola, desde la punta de la ficha, se dobla la U chica (`_doblado`)."""
    u0, R, giro, _, _, Lr, uf = vuelta
    A0, arco = u0 - uf, R * abs(giro)
    return DOBLA_DESDE * A0 + DOBLA_RECTO, DOBLA_DESDE * A0 + arco + DOBLA_DESDE * (Lr - arco)


def _doblado(G, h: float, vuelta, ut: float):
    """El camino G (la ficha y la cola, nodo a nodo en u = i·h) con la cola en U a medio formar, con la
    punta en ut (`COLA_U_DOBLA`). La cola sale derecha por su camino hasta DOBLA_RECTO más allá de
    DOBLA_DESDE de la U, ahí su final se dobla en una U chica (la punta vuelve hacia el nudo), y después
    la U se alarga hacia afuera, con la punta casi quieta, como un seno del que tira la mano, hasta la U
    entera. La punta no pasa por la vuelta. `vuelta`, de `_vuelta_u`, con la u de la punta de la ficha.
    Lo que la vuelta medida no da exacto se va sumando mientras la U se alarga, para terminar en G."""
    u0, R, giro, T, d, Lr, uf = vuelta
    n = len(G)
    A0, arco = u0 - uf, R * abs(giro)
    r2 = Lr - arco
    Af = DOBLA_DESDE * A0
    la, lb = _doblado_limites(vuelta)
    ell = ut - uf
    if ell <= la:
        return G
    if ell <= lb:
        A, phi, w = Af, giro * float(_suave5((ell - la) / (lb - la))), 0.0
    else:
        lam = min(1.0, (ell - arco) / (A0 + r2))
        A, phi, w = lam * A0, giro, (lam - DOBLA_DESDE) / (1.0 - DOBLA_DESDE)
    izq = np.array([-d[1], d[0]]) * (1.0 if giro > 0 else -1.0)

    def dobla(A, phi):
        i0 = int(math.floor((uf + A) / h))
        s = np.arange(i0 + 1, n) * h - (uf + A)
        T_A = T - (A0 - A) * d
        c = T_A + izq * R
        r0 = T_A - c
        arco_ = abs(phi) * R
        a = np.sign(giro) * np.minimum(s, arco_) / R
        ca, sa = np.cos(a), np.sin(a)
        pos = c + np.column_stack([ca * r0[0] - sa * r0[1], sa * r0[0] + ca * r0[1]])
        dfin = np.array([math.cos(phi) * d[0] - math.sin(phi) * d[1], math.sin(phi) * d[0] + math.cos(phi) * d[1]])
        return i0, pos + np.maximum(s - arco_, 0.0)[:, None] * dfin

    i0, pos = dobla(A, phi)
    if i0 + 1 >= n:
        return G
    out = G.copy()
    out[i0 + 1:, :2] = pos
    if w > 0:
        j0, fin = dobla(A0, giro)
        out[j0 + 1:, :2] += (G[j0 + 1:, :2] - fin) * w
    return out


def _aire_derecho(p0, p1, t1, alto: float) -> np.ndarray:
    """El camino de la punta por el aire con `PoseVideo.gira`: visto desde arriba, derecho de p0 a GIRA_LLEGA antes de
    p1 por la dirección t1, y de ahí derecho a p1 por ella (la velocidad la pone quien lo recorre). Sube a `alto` en
    el primer tramo y baja a la altura de p1 en el segundo."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    t = np.array([t1[0], t1[1]], float)
    t = t / max(float(np.linalg.norm(t)), 1e-12)
    pa = p1[:2] - GIRA_LLEGA * t
    n0 = max(3, int(math.ceil(float(np.linalg.norm(pa - p0[:2])) / 0.05)) + 1)
    n1 = max(3, int(math.ceil(GIRA_LLEGA / 0.05)) + 1)
    s0, s1 = np.linspace(0.0, 1.0, n0), np.linspace(0.0, 1.0, n1)
    a = np.column_stack([p0[:2] + s0[:, None] * (pa - p0[:2]), p0[2] + (alto - p0[2]) * _suave5(s0)])
    b = np.column_stack([pa + s1[:, None] * (p1[:2] - pa), alto + (p1[2] - alto) * _suave5(s1)])
    return np.vstack([a, b[1:]])


def _en_reposo(G, k, X, suelta, punta, h: float) -> None:
    """Con `AIRE_ABIERTO`, mientras la punta va por el aire: de la cuerda `suelta`, la que todavía descansa en la
    mesa se queda donde estaba, en X, como con el roce de una mesa. Es la que va hasta REPOSO_ANTES de la vuelta en
    U que la une a `punta`: la cuerda que hay de ahí a la punta baja, da media vuelta y sigue hasta ella."""
    i0, s = int(np.flatnonzero(suelta)[0]), np.arange(len(X)) * h
    lejos = np.linalg.norm(X[i0:] - punta, axis=1)
    j = int(np.argmin(lejos))
    frente = float(s[i0 + j])                    # lo que descansa justo al lado de la punta
    vuelta = frente + (float(s[-1]) - frente - math.pi / 2 * float(lejos[j])) / 2
    w = _suave(np.clip((vuelta - REPOSO_ANTES - s) / REPOSO_BORDE, 0.0, 1.0))
    quieta = suelta & (w > 0)
    G[quieta] = X[quieta]
    k[quieta] = RESORTE * w[quieta]


def _rumbo_girando(X, h, t_ent, largo: float):
    """Hacia dónde apunta, en la mesa (radianes), lo que lleva la mano por el aire con `PoseVideo.gira`, según lo que
    anda la punta (de 0 a `largo`): de hacia donde apunta la punta en X a la dirección de la entrada, por el lado
    más corto, arrancando y frenando suave."""
    m = max(1, int(round(PUNTA_GUIA / h)))
    t0 = X[-1] - X[-1 - m]
    th0 = math.atan2(t0[1], t0[0])
    d = (math.atan2(t_ent[1], t_ent[0]) - th0 + math.pi) % (2 * math.pi) - math.pi

    def rumbo(l):
        return th0 + d * float(_suave5(l / max(largo, 1e-9)))
    return rumbo


def _recogido(L0, LB, P0, P1, x, largo: float, h: float) -> np.ndarray:
    """El lazo suelto a medio recoger (`_tramo_largo_punta` con `recoger`): la cuerda de `largo` que
    va de P0 (lo último guiado antes de él) a P1 (donde entra al camino), en los puntos que están a x
    de P0 por ella. Su forma está entre la del lazo L0 y la de la pierna LB (nodos cada h), punto a
    punto a la misma fracción del largo de cada una, corrida para empezar en P0 y terminar en P1, y
    tan cerca de LB como deja su largo: mezclando por el largo, la curva quedaba un 1,5 % más corta
    que la cuerda."""
    def en(L, t):
        c = _largos_acum(L)
        return np.column_stack([np.interp(t * c[-1], c, L[:, i]) for i in range(3)])
    t = np.linspace(0.0, 1.0, 401)
    A0, AB = en(L0, t), en(LB, t)

    def curva(lam):
        P = (1 - lam) * A0 + lam * AB
        return P + (1 - t)[:, None] * (P0 - P[0]) + t[:, None] * (P1 - P[-1])

    lo, hi = 0.0, 1.0
    if float(_largos_acum(curva(1.0))[-1]) < largo:
        for _ in range(40):
            mid = (lo + hi) / 2
            if float(_largos_acum(curva(mid))[-1]) >= largo:
                lo = mid
            else:
                hi = mid
        lam = lo
    else:
        lam = 1.0
    P = curva(lam)
    c = _largos_acum(P)
    xs = np.clip(np.asarray(x, float) * c[-1] / largo, 0.0, c[-1])
    return np.column_stack([np.interp(xs, c, P[:, i]) for i in range(3)])


RECOGER_ENTRA = 0.5    # s: lo que tarda el resorte del lazo en llegar a RESORTE, al empezar a guiarlo
HOLGURA_MIN = 6.0      # d: sobre un palo, si lo que la guía levanta pide más cuerda que esto, se la da.
                       # El constrictor 5 y el fugitivo 4 piden 7,3; otros siete pasos, de 2 a 5, y atan
                       # sin ella (9 dic: no se mueven antes de integrar)
HOLGURA_SUAVE = 20.0   # cuadros: y lo que se corre la cuerda para darla va suavizado así en el tiempo


def _recolocar(P, a: int, hasta: int, h: float) -> np.ndarray:
    """Los nodos de P desde a hacia los dos lados (hacia adelante, hasta `hasta`), sobre la misma
    curva, cada uno a la distancia del anterior que da su tramo sin pasar de h: donde la guía estira
    la cuerda, lo de más allá se corre hacia ahí. Lo que pasa del final de la curva sigue derecho."""
    out = np.array(P, float)
    for idx in (np.arange(a, -1, -1), np.arange(a, hasta + 1)):
        if len(idx) < 2:
            continue
        C = out[idx].copy()
        seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
        acum = np.r_[0.0, np.cumsum(seg)]
        quiere = np.r_[0.0, np.cumsum(np.minimum(seg, h))]
        fin = C[-1] - C[-2]
        fin = fin / max(float(np.linalg.norm(fin)), 1e-12)
        dentro = quiere <= acum[-1]
        out[idx[dentro]] = np.column_stack([np.interp(quiere[dentro], acum, C[:, c]) for c in range(3)])
        out[idx[~dentro]] = C[-1] + fin * (quiere[~dentro] - acum[-1])[:, None]
    return out


def _dar_holgura(guia, h: float, solido) -> None:
    """Sobre un palo acostado, la cuerda que pide lo que la guía levanta para que pase la punta (las
    vueltas apretadas contra el palo, que suben sobre `alturas`) sale de los lados, como la daría una
    mano: lo de antes se corre hacia ahí desde el firme y lo de después, desde la cuerda suelta. Sin
    eso, en el paso 5 del constrictor la guía pedía 6,7 d de más, el motor dejaba las vueltas pegadas
    al palo y la punta pasaba por encima (20 fallas). Se reparte desde el nodo que deja la mitad de
    lo que falta a cada lado, solo si falta más de HOLGURA_MIN, y lo que se corre cada nodo va
    suavizado en el tiempo (HOLGURA_SUAVE): de golpe, el firme se estiraba al entrar."""
    from scipy.ndimage import gaussian_filter1d

    from .anfitrion import Poste
    if not isinstance(solido, Poste) or not guia:
        return
    P = np.array([g.G for g in guia], float)
    K = np.array([g.k for g in guia], float)
    seg = np.linalg.norm(np.diff(P, axis=1), axis=2)
    guiado = (K[:, :-1] > 0.0) & (K[:, 1:] > 0.0)
    falta = np.where(guiado, np.maximum(seg - h, 0.0), 0.0)
    f = int(np.argmax(falta.sum(axis=1)))
    total = float(falta[f].sum())
    if total <= HOLGURA_MIN:
        return
    c = np.cumsum(falta[f])
    a = int(np.argmin(np.abs(2.0 * c - total)))
    sueltos = np.flatnonzero((K[f] <= 0.0) & (np.arange(len(K[f])) > a))
    hasta = int(sueltos[0]) - 1 if len(sueltos) else len(K[f]) - 1
    Q = np.array([_recolocar(p, a, hasta, h) for p in P])
    D = gaussian_filter1d(Q - P, HOLGURA_SUAVE, axis=0, mode="nearest")
    for g, p, d in zip(guia, P, D):
        g.G[:] = p + d


VEL_DESLIZAR = 8.0     # d/s: el firme que corre a lo largo de sí mismo

GAZA_BOCA = 1.3        # d: la bolsa sale entre esto antes y esto después del cruce que se forma
GAZA_BOLSA = 8.0       # d: lo que mide la bolsa cuando se voltea
GAZA_CUELLO = 1.5      # d: desde la boca, en esto la bolsa pasa de no girar a girar entera
GAZA_ARRIBA = 6.0      # d: lo que se rehace empieza esto antes del cruce, en el firme,
GAZA_ABAJO = 3.0       # y termina esto después; lo de más allá va de A a B nodo a nodo
GAZA_QUIETO = 1.0      # d: lo más que puede moverse de A a B lo de más allá
GAZA_FASES = {"bolsa": (0.0, 0.40), "voltear": (0.30, 0.62), "crecer": (0.55, 1.0)}
GAZA_TIEMPO = 1.75     # el paso dura esto por lo que tarda el firme en correr a VEL_DESLIZAR
GAZA_TRAMOS = (0.6, 1.4)   # lo más corto y lo más largo que puede quedar un tramo de la guía, en h
GAZA_HOLGURA = 0.3     # d: el volteo ya separa los dos tramos del cruce; con HOLGURA, el que va
                       # encima subía más sobre el que ya se levantaba, y se estiraba
GAZA_TRAMOS_CHICOTE = (0.6, 1.6)   # con la cuerda que entra por el chicote: el seno de A y el de B
                       # no tienen la misma forma, y al mezclarlos la guía del paso 2 del tensor
                       # estiraba hasta 1,56 h un tramo de la bolsa (8 dic)
GAZA_SIGUE = 2.0       # d: pasado el cruce, la cuerda de B va a menos de esto del camino de A


def _desde_punta(P, n: int, h: float) -> np.ndarray | None:
    """n nodos cada h a lo largo de la polilínea P, desde su último punto hacia el primero."""
    Q = np.asarray(P, float)[::-1]
    c = _largos_acum(Q)
    x = np.arange(n) * h
    if x[-1] > c[-1] + 1e-9:
        return None
    return np.column_stack([np.interp(x, c, Q[:, i]) for i in range(3)])[::-1]


def _voltear(Y, alfa: float, zt: float, primera_encima: bool) -> np.ndarray:
    """La bolsa Y (de la boca del lado del firme a la del chicote, acostada) girada `alfa` sobre su
    eje, que va de la mitad de la boca a su centro. El tramo que en B queda encima sube y pasa por
    arriba del otro, que se corre por la mesa: cada tajada sube lo que bajaría ese otro tramo. Desde
    la boca, en GAZA_CUELLO, el giro va de nada a entero: ahí se forma el cruce."""
    if alfa <= 0:
        return Y.copy()
    Mm = (Y[0, :2] + Y[-1, :2]) / 2
    eje = np.mean(Y[:, :2], axis=0) - Mm
    eje /= np.linalg.norm(eje)
    nrm = np.array([-eje[1], eje[0]])
    arriba = Y[0] if primera_encima else Y[-1]
    lado = 1.0 if float((arriba[:2] - Mm) @ nrm) > 0 else -1.0
    x = (Y[:, :2] - Mm) @ eje
    y = ((Y[:, :2] - Mm) @ nrm) * lado
    giro = alfa * _suave5(np.clip(x / GAZA_CUELLO, 0.0, 1.0))
    sube = y * np.sin(giro)
    L = np.zeros(len(Y))
    abajo = y < 0
    if abajo.any():
        o = np.argsort(x[abajo])
        L = np.interp(x, x[abajo][o], np.maximum(0.0, -sube[abajo][o]))
    out = Y.copy()
    out[:, :2] = Mm + x[:, None] * eje + (y * np.cos(giro) * lado)[:, None] * nrm
    out[:, 2] = zt + sube + L
    return out


def _area(P) -> float:
    """El área con signo de la polilínea P cerrada, vista desde arriba (positiva si gira a la
    izquierda)."""
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


# ==========================================================================
# Enhebrar un seno (el atado de los 33; Gabriel lo aprobó el 7 dic)
# ==========================================================================
# En el ocho doble se ata con la cuerda doblada: lo que la mano lleva y enhebra es la punta del
# seno, con las dos patas juntas detrás. Moviendo cada nodo en línea recta (`_tramo_largo_firme`),
# la cuerda doble se cruzaba consigo misma por todos lados. Aquí la guía es la línea central del
# seno: la mano levanta su punta, la lleva por el aire hasta donde se cierra el lazo y la pasa por
# el camino nuevo, y las dos patas van a cada lado de la línea central, a lo que se separan en la
# ficha. La gota de la punta va derecha y de su largo: donde el camino se curva, la mano la levanta.
# Gabriel aprobó el movimiento en la tercera previa del paso 2 del ocho doble (7 dic).
# La punta del chicote no se mueve (así está en las fichas): la cuerda que el seno gana entra por
# el firme y corre por la vuelta del seno.
SENO_PAR = 2.0         # d: dos nodos de patas distintas a menos de esto van juntos (el doble)
SENO_JUNTOS = 0.6      # de los nodos que cambian, los que tienen pareja: con menos, no es un seno
SENO_PUNTA = 1.6       # d: a menos de esto de la punta del seno, las patas ya no van derechas
SENO_PASO = 0.05       # d: cada cuánto va la línea central
CORRIGE = 0.15         # de los cuadros: lo que tarda en irse lo que la línea central no da de A
                       # (y en llegar lo de B)


@dataclass
class _Seno:
    """Un seno en una pose: la pata de ida va del nodo `p` (donde se separa del firme) a la punta
    `v` (fraccionaria) y la de regreso, de `v` a `q`, que ya no se mueve. `C` es la línea central,
    de entre p y q a la punta (cada SENO_PASO), `O` dónde va la pata de regreso respecto de ella
    en cada punto, a lo largo, a la izquierda y hacia arriba (`_a_local`; la de ida, al revés),
    `sep` lo que se separan las patas, `lado` de qué lado va la de regreso (+1: a la izquierda de
    C) y `gota`, el perfil de su punta (`_gota_de`)."""
    p: int
    q: int
    v: float
    C: np.ndarray
    O: np.ndarray
    sep: float
    lado: float
    gota: tuple = None


def _seno_de(X, h: float, p: int, q: int):
    """El seno de la cuerda X entre los nodos p y q, o None si no es una cuerda doblada."""
    from scipy.spatial import cKDTree
    if q - p < 40:
        return None
    idx = np.arange(p, q + 1)
    arbol = cKDTree(X[idx])
    T = np.gradient(X, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    pares = []
    for i in idx:
        # La pareja va al revés que el nodo (en un cruce del seno consigo mismo, los dos tramos
        # se juntan de costado: no es pareja).
        cerca = [int(idx[j]) for j in arbol.query_ball_point(X[i], SENO_PAR)
                 if abs(int(idx[j]) - i) > 15 and float(np.dot(T[i], T[int(idx[j])])) < -0.8]
        if cerca:
            pares.append((i, min(cerca, key=lambda j: np.linalg.norm(X[j] - X[i]))))
    if len(pares) < SENO_JUNTOS * len(idx):
        return None
    # La punta: donde la pareja pasa de ir después del nodo (la ida) a ir antes (el regreso).
    I = np.array([a for a, _ in pares])
    J = np.array([b for _, b in pares])
    ida = J > I
    malos = [int(np.sum(~ida[I < c]) + np.sum(ida[I >= c])) for c in I]
    c = int(I[int(np.argmin(malos))])
    junto = np.argsort(np.abs(I - c))[:6]
    v = float(np.mean((I[junto] + J[junto]) / 2))
    if not p + 10 < v < q - 10:
        return None
    # De qué lado va el regreso, mirando hacia la punta: lo que dicen más parejas.
    reg = I > v
    d = -T[I[reg], :2]
    izq = np.column_stack([-d[:, 1], d[:, 0]])
    lado = 1.0 if float(np.sum(np.sign(np.sum((X[I[reg], :2] - X[J[reg], :2]) * izq, axis=1)))) > 0 else -1.0
    # La línea central: el punto medio de cada nodo de regreso y el lugar más cercano de la ida,
    # que avanza con él (donde el seno se cruza consigo mismo, el más cercano es el de otro tramo).
    fina, _ = _por_largo(X[p:int(math.floor(v)) + 1], SENO_PASO)
    M, O, anchos = [], [], []
    j = int(np.argmin(np.linalg.norm(fina - X[q], axis=1)))
    atras, adelante = int(0.5 / SENO_PASO), int(2.0 / SENO_PASO)
    for i in range(q, int(math.ceil(v)) - 1, -1):
        if (i - v) * h < SENO_PUNTA:
            break
        a, b = max(0, j - atras), min(len(fina), j + adelante + 1)
        j = a + int(np.argmin(np.linalg.norm(fina[a:b] - X[i], axis=1)))
        M.append((X[i] + fina[j]) / 2)
        O.append(X[i] - M[-1])
        anchos.append(2.0 * float(np.linalg.norm(X[i] - M[-1])))
    if len(M) < 5:
        return None
    sep = float(np.median(anchos))
    M.append(_en(X, h, v * h))
    O.append(np.zeros(3))
    C, O = _por_largo_con(np.array(M), np.array(O), SENO_PASO)
    return _Seno(p, q, v, C, _a_local(C, O), sep, lado, _gota_de(C, O, sep))


SENO_GOTA = 8.0        # d: lo de la punta del seno que lleva la forma de su gota


def _gota_de(C, O, sep):
    """El perfil de la gota de la punta del seno: lo que se aparta cada pata de la línea central C
    (horizontal) a cada distancia de la punta, hasta SENO_GOTA, y donde no hay pareja (a menos de
    SENO_PUNTA de la punta), un cuarto de elipse que cierra. En el ocho doble, la gota mide hasta
    3,7 d de ancho."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    d = l[-1] - l
    a = np.linalg.norm(O[:, :2], axis=1)
    conocido = (d <= SENO_GOTA) & (a > 1e-6)
    if not conocido.any():
        return None
    dd, aa = d[conocido][::-1], a[conocido][::-1]          # de la punta hacia atrás
    d0, a0 = float(dd[0]), float(aa[0])
    x = np.linspace(0.0, d0, 12)[:-1]
    cierre = a0 * np.sqrt(np.clip(1.0 - (1.0 - x / max(d0, 1e-9)) ** 2, 0.0, 1.0))
    return np.concatenate([x, dd]), np.concatenate([cierre, aa])


def _marco(C):
    """En cada punto de la línea central C, hacia dónde va (en planta) y su costado izquierdo."""
    t = np.gradient(C[:, :2], axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-12)
    t3 = np.column_stack([t, np.zeros(len(t))])
    n = np.column_stack([-t[:, 1], t[:, 0], np.zeros(len(t))])
    return t3, n


def _a_local(C, O):
    """El desvío O de la pata de regreso, de la cuerda a la línea central C, en lo que va a lo
    largo de C, a su izquierda y hacia arriba. Mezclando en el mundo, donde la línea central de A y
    la de B van en sentidos distintos, el desvío pasaba por cero y las patas se atravesaban (paso 3
    del ocho doble, en el aire)."""
    t3, n = _marco(C)
    return np.column_stack([np.sum(O * t3, axis=1), np.sum(O * n, axis=1), O[:, 2]])


def _por_largo_con(P, V, paso: float):
    """P remuestreada cada `paso` a lo largo de ella (`_por_largo`) y V (lo que va con cada punto,
    (M,) o (M, k)) en esos mismos lugares."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    Q, u = _por_largo(P, paso)
    V = np.asarray(V, float)
    if V.ndim == 1:
        return Q, np.interp(u, l, V)
    return Q, np.column_stack([np.interp(u, l, V[:, k]) for k in range(V.shape[1])])


def _senos(A: PoseVideo, B: PoseVideo):
    """Los senos de A y B si el paso enhebra un seno (la punta del chicote quieta y el firme que
    se corre por su camino), y cuántos nodos entran por el firme; None si no."""
    h, N = B.h, len(B.X)
    D = int(round((A.o - B.o) / h))
    if D < 0 or len(A.X) != N:
        return None
    # El último nodo de regreso que no cambia (q) y el último del firme que solo se corre (p). Los
    # dos se mueven un poco (hasta ALINEAR: la cuerda se asienta distinto en cada paso).
    dif = np.linalg.norm(A.X[::-1] - B.X[::-1], axis=1) > ALINEAR
    pre = np.linalg.norm(B.X[:N - D] - A.X[D:], axis=1) > ALINEAR
    if not dif.any() or not pre.any():
        return None
    q = N - int(np.argmax(dif))
    p = int(np.argmax(pre)) - 1
    if p < 1 or q > N - 1:
        return None
    sA, sB = _seno_de(A.X, h, p + D, q), _seno_de(B.X, h, p, q)
    if sA is None or sB is None or sA.lado != sB.lado:
        return None
    return sA, sB, D


def _ancho_punta(u, L, sep):
    """Lo que se separa cada pata de la línea central a u de su salida (que mide L): sep/2, y en
    la punta, media vuelta."""
    r = sep / 2
    x = np.clip((u - (L - r)) / max(r, 1e-9), 0.0, 1.0)
    return r * np.sqrt(np.clip(1.0 - x * x, 0.0, 1.0))


SENO_UNION = 3.0       # d: lo que tardan las patas en llegar justo a donde el seno sale
SENO_COMUN = 5.0       # d: lo del comienzo del seno que de A a B se mueve menos que esto va en línea
                       # recta, como la vuelta del ocho doble que se cierra alrededor del seno
SENO_BOLSA = 0.0       # d: lo más que espera en la bolsa; lo demás vuelve por el firme y sale al enhebrar.
                       # Sin bolsa: `_inflar` conserva lo que gira el camino, y la vuelta del paso 2 del
                       # ocho doble, con 2,4 d de más, se enrollaba en un caracol (segunda previa, 7 dic)
SENO_HOLGURA = 0.2     # d: lo que la cuerda que cruza pasa por encima de la otra (HOLGURA, 1 d, en el
                       # ocho doble tallado, a 1 d, subía todo el nudo en cadena)
SENO_CRUCE = 6.0       # d: dos lugares de la cuerda más cerca que esto a lo largo de ella no se cruzan


SENO_VEL_AIRE = 5.0    # d/s: la mano que lleva el seno por el aire (con VEL_AIRE, la punta se quedaba
                       # atrás y se arrugaba al llegar; la primera previa del ocho doble, 7 dic)
SENO_ALTO = 2.5       # d: lo que la mano levanta la punta del seno en el aire («Levantar la punta», 7 dic)
SENO_SUBE = 0.25       # del aire: lo que tarda la mano en levantar la punta
SENO_BAJA = 0.2        # del aire: lo que tarda en bajarla al llegar
SENO_ABRE = 12.0       # d: antes de llegar a su lugar, la punta empieza a abrir la gota
SENO_RESORTE = 25.0    # N/d: los resortes del seno mientras la mano lo lleva
SENO_GOTA_R = 1.0      # d: el radio de la punta del seno (en las poses del ocho doble, la gota mide
                       # hasta 3,7 d de ancho)
SENO_GOTA_T = 2.0      # d: lo que tarda la gota en angostarse hasta el ancho de las patas


def _punta_derecha(C, u, largo: float, alza: float = 1.0):
    """La línea central C (cada SENO_PASO, en u) con sus últimos `largo` derechos, hacia donde
    termina: la gota de la punta va sobre ese eje. Sobre la línea central doblada (la de la gota
    de A, o la que se curva al girar), sus desvíos se doblaban sobre sí mismos y la punta de la
    guía era un bulto arrugado que la cuerda no podía seguir: se quedaba colgando mientras las
    patas se iban (la primera previa del ocho doble, 7 dic)."""
    k = int(np.searchsorted(u, u[-1] - largo))
    if k >= len(C) - 2:
        return C
    d = C[-1, :2] - C[k, :2]
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return C
    C = C.copy()
    s = (u[k:] - u[k]) / max(u[-1] - u[k], 1e-9)
    C[k:, :2] = C[k, :2] + s[:, None] * d
    # Derecha en el espacio y de su largo: donde el camino se curva, la cuerda de lo que se
    # endereza mide menos que la gota, y la mano levanta la punta lo que falta. Acostada en esa
    # cuerda, la gota se apretaba y la cuerda se enrollaba en un caracol sobre la vuelta del lazo
    # (la segunda previa del ocho doble; «Levantar la punta», 7 dic).
    # Con `alza` menos que 1, la punta baja a la mesa y lo que sobra se levanta en medio de la gota,
    # en un arco: la punta tiene que pasar por debajo del cruce, y bajándola entera la gota se
    # volvía a apretar dentro del lazo (v10, 7 dic).
    arc = u[-1] - u[k]
    dz = float(C[-1, 2] - C[k, 2])
    forma = alza * s + (1.0 - alza) * np.sin(np.pi * s)
    def largo_con(H):
        z = s * dz + H * forma
        return float(np.sum(np.sqrt((L * np.diff(s)) ** 2 + np.diff(z) ** 2)))
    lo_, hi_ = 0.0, arc
    if largo_con(0.0) < arc:
        for _ in range(40):
            mid = (lo_ + hi_) / 2
            lo_, hi_ = (mid, hi_) if largo_con(mid) < arc else (lo_, mid)
    else:
        lo_ = 0.0
    C[k:, 2] = C[k, 2] + s * dz + lo_ * forma
    return C


def _patas(C, O, alfa, sep, lado, Xq=None, Xp=None, gota=None, alza=1.0, abre=1.0):
    """El camino de la cuerda alrededor de la línea central C: la pata de regreso, de la salida a
    la punta, y la de ida, de vuelta a la salida (cada SENO_PASO). Cada pata va donde dice O (la
    de regreso; la de ida, al revés), y donde `alfa` es 1, a sep/2 de costado, de su `lado`, con
    media vuelta en la punta: así va la bolsa, que no tiene patas conocidas. Con Xq y Xp, las patas
    salen justo de ahí (el nodo q del regreso y el p de la ida), corridas en sus primeros
    SENO_UNION."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    C, u = _por_largo(C, SENO_PASO)
    O = np.column_stack([np.interp(u, l, O[:, k]) for k in range(3)])
    alfa = np.interp(u, l, alfa)[:, None]
    C = _punta_derecha(C, u, SENO_GOTA if gota is not None else SENO_GOTA_R + SENO_GOTA_T, alza)
    t3, n = _marco(C)
    O = O[:, :1] * t3 + O[:, 1:2] * n + O[:, 2:] * np.array([0.0, 0.0, 1.0])
    w = _ancho_punta(u, u[-1], sep)[:, None]
    off = (1.0 - alfa) * O + alfa * lado * w * n
    # La punta es una gota: media vuelta de SENO_GOTA_R de radio (o del ancho que tienen ahí las
    # patas, si es más: a mitad del camino, la mano va donde en B la gaza está abierta), que se
    # angosta en SENO_GOTA_T hasta el ancho de las patas. Con media vuelta del ancho de las patas
    # (1 d), la punta era más cerrada de lo que se dobla la cuerda, y en el motor se rizaba en un
    # nudito (la primera previa del ocho doble, 7 dic).
    d = u[-1] - u
    # La gota cerrada: media vuelta de SENO_GOTA_R que se angosta en SENO_GOTA_T hasta las patas.
    r = max(SENO_GOTA_R, float(np.linalg.norm(off[max(0, len(u) - 1 - int(sep / SENO_PASO)), :2])))
    if gota is not None:
        r = SENO_GOTA_R
    ancho_c = np.where(d <= r, np.sqrt(np.clip(r * r - (r - d) ** 2, 0.0, None)),
                       sep / 2 + (r - sep / 2) * _suave(np.clip((r + SENO_GOTA_T - d) / SENO_GOTA_T, 0.0, 1.0)))
    g_c = _suave(np.clip((r + SENO_GOTA_T - d) / (SENO_GOTA_T / 2), 0.0, 1.0))[:, None]
    if gota is not None:
        # Con `abre` menos que 1, la gota de la pose se cierra hacia la de las patas juntas: abierta,
        # pasaba por debajo de la cuerda apretada en la esquina del lazo y se doblaba raro («se sigue
        # doblando raro al pasar por debajo», tercera previa, 7 dic).
        gd, ga = gota
        g_a = _suave(np.clip((float(gd[-1]) - d) / (float(gd[-1]) / 2), 0.0, 1.0))[:, None]
        ancho = abre * np.interp(d, gd, ga) + (1.0 - abre) * ancho_c
        g = abre * g_a + (1.0 - abre) * g_c
    else:
        ancho, g = ancho_c, g_c
    off = (1.0 - g) * off + g * lado * ancho[:, None] * n
    reg = C + off
    ida = C - off
    if Xq is not None:
        f = _suave(np.clip(1.0 - u / SENO_UNION, 0.0, 1.0))[:, None]
        reg = reg + f * (np.asarray(Xq, float) - reg[0])
        ida = ida + f * (np.asarray(Xp, float) - ida[0])
    return np.vstack([reg, ida[::-1][1:]])


def _nodos_seno(Lp, h, q, firme, D, pB, N, corre=None):
    """Los nodos de la cuerda con el seno en el camino Lp (de q a donde se separa del firme): de q
    hacia atrás por Lp, a h cada uno, y antes, el firme corrido por su camino (`firme`, A.X: el
    nodo pB de B está donde estaba el pB + D de A), y con `corre`, corrido eso junto al seno (en
    SENO_UNION). Da los nodos y el nodo (fraccionario) donde se separa."""
    G = np.zeros((N, 3))
    L = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Lp, axis=0), axis=1))])
    i_sep = q - float(L[-1]) / h
    ii = np.arange(N, dtype=float)
    dentro = (ii <= q) & (ii >= i_sep)
    lam = (q - ii[dentro]) * h
    for k in range(3):
        G[dentro, k] = np.interp(lam, L, Lp[:, k])
    antes = np.flatnonzero(ii < i_sep)
    j = ii[antes] + (pB - i_sep) + D
    sA = np.arange(len(firme), dtype=float)
    for k in range(3):
        G[antes, k] = np.interp(j, sA, firme[:, k])
    fuera = j < 0                                # antes del comienzo de A: derecho hacia atrás
    if fuera.any():
        t0 = firme[0] - firme[1]
        G[antes[fuera]] = firme[0] + (-j[fuera])[:, None] * t0
    if corre is not None:
        f = _suave(np.clip(1.0 - (i_sep - ii[antes]) * h / SENO_UNION, 0.0, 1.0))
        G[antes] += f[:, None] * np.asarray(corre, float)
    return G, i_sep


def _largo_de(P) -> float:
    return float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))


def _remuestrear(P, m: int, V=None):
    """P repartida en m puntos iguales a lo largo de ella (y con V, V en esos lugares)."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = np.linspace(0.0, l[-1], m)
    Q = np.column_stack([np.interp(s, l, P[:, k]) for k in range(3)])
    if V is None:
        return Q
    return Q, np.column_stack([np.interp(s, l, V[:, k]) for k in range(V.shape[1])])


def _bolsa_de(plano, bolsa, largo: float):
    """Entre el camino `plano` y la `bolsa` (con los mismos puntos a lo largo), la mezcla que
    mide `largo`, y cuánto tiene de la bolsa (de 0 a 1)."""
    if largo <= _largo_de(plano) + 1e-9:
        return plano, 0.0
    if largo >= _largo_de(bolsa) - 1e-9:
        return bolsa, 1.0
    a, b = 0.0, 1.0
    for _ in range(30):
        g = (a + b) / 2
        if _largo_de(plano + g * (bolsa - plano)) < largo:
            a = g
        else:
            b = g
    g = (a + b) / 2
    return plano + g * (bolsa - plano), g


def _ang(v):
    return math.atan2(float(v[1]), float(v[0]))


SENO_EJE = 3.0         # d: hacia dónde sale el seno: la dirección de sus primeros SENO_EJE


def _eje(P) -> float:
    """Hacia dónde sale de su salida la forma P (puntos iguales a lo largo): a su punto a
    SENO_EJE, o a la mitad si es más corta. Con la cuerda de la salida a la punta, en el paso 2 del
    ocho doble la cola que cuelga y el gancho de la bolsa apuntaban casi al revés (168°)."""
    L = _largo_de(P)
    k = int(round(min(SENO_EJE, L / 2) / max(L, 1e-9) * (len(P) - 1)))
    return _ang(P[max(k, 1), :2] - P[0, :2])


def _giro_corto(P, Q) -> float:
    """Lo que gira la salida del seno de la forma P a la Q, por el lado más corto."""
    return (_eje(Q) - _eje(P) + math.pi) % (2 * math.pi) - math.pi


def _cortes_planta(P, R) -> int:
    """Cuántas veces se cortan en planta la polilínea P y los tramos de R (lista de polilíneas)."""
    a, b = P[:-1, :2], P[1:, :2]
    n = 0
    for Q in R:
        c, d = Q[:-1, :2], Q[1:, :2]
        r = (b - a)[:, None, :]
        q = (d - c)[None, :, :]
        den = r[..., 0] * q[..., 1] - r[..., 1] * q[..., 0]
        w = c[None, :, :] - a[:, None, :]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = (w[..., 0] * q[..., 1] - w[..., 1] * q[..., 0]) / den
            u = (w[..., 0] * r[..., 1] - w[..., 1] * r[..., 0]) / den
        n += int(np.sum((np.abs(den) > 1e-12) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)))
    return n


SENO_GIRO_MUESTRAS = (0.2, 0.35, 0.5, 0.65, 0.8)


def _giro_que_menos_cruza(restoA, bolsa_m, base_de, resto) -> float:
    """El giro de la salida del seno, por el lado en que el seno pasa sobre menos cuerda: por el más
    corto, en el paso 3 del ocho doble, el seno barría el lazo del paso 2 y terminaba del otro lado
    del firme, que en la pose cruza por encima (v12, 7 dic)."""
    g = _giro_corto(restoA, bolsa_m)
    mejor = None
    for gi in (g, g - math.copysign(2 * math.pi, g)):
        n = 0
        for w in SENO_GIRO_MUESTRAS:
            c = _girar(restoA, bolsa_m, w, gi)
            b = base_de(w)
            n += _cortes_planta(np.vstack([b, c + (b[-1] - c[0])])[::4], resto)
        if mejor is None or n < mejor[0]:
            mejor = (n, gi)
    return mejor[1]


def _girar(P, Q, w: float, giro: float):
    """Entre las formas P y Q (los mismos puntos a lo largo, de la salida a la punta), la que va a
    `w`: cada una vista desde su salida, de cara a su punta, se mezcla así, y se gira `giro` por
    `w`. Mezclando en línea recta, el seno se doblaba sobre sí mismo encima del nudo."""
    def rot(a):
        c, s = math.cos(a), math.sin(a)
        return np.array([[c, -s], [s, c]])
    a_P, a_Q = _eje(P), _eje(Q)
    qP = (P[:, :2] - P[0, :2]) @ rot(-a_P).T
    qQ = (Q[:, :2] - Q[0, :2]) @ rot(-a_Q).T
    q = qP + w * (qQ - qP)
    R = np.empty_like(P)
    R[:, :2] = P[0, :2] + w * (Q[0, :2] - P[0, :2]) + q @ rot(a_P + w * giro).T
    R[:, 2] = P[:, 2] + w * (Q[:, 2] - P[:, 2])
    return R


SENO_PAR_CRUCES = 3.0  # d: dos cruces más cerca que esto en los dos tramos son el mismo pellizco


def _sin_pares_imposibles(cr):
    """Los cruces sin los pares que se contradicen: dos cruces casi en el mismo lugar de los dos
    tramos, uno encima y el otro debajo. Las patas del seno se pellizcan al pasar (paso 4 del ocho
    doble, cuadro 135), y levantando las dos cosas las alturas subían en cadena hasta 10 d."""
    norm = [(min(c[0], c[1]), max(c[0], c[1]), bool(c[3]) == (c[0] < c[1])) for c in cr]
    fuera = set()
    for i in range(len(cr)):
        for j in range(i + 1, len(cr)):
            a, b = norm[i], norm[j]
            if (abs(a[0] - b[0]) < SENO_PAR_CRUCES and abs(a[1] - b[1]) < SENO_PAR_CRUCES
                    and a[2] != b[2]):
                fuera.update((i, j))
    return [c for k, c in enumerate(cr) if k not in fuera]


CORRE_VENTANA = 6.0     # d: hasta aquí se busca, a lo largo de la cuerda, el lugar de cada nodo (`_corre_al_final`)
CORRE_SUAVE = 15        # nodos: la mediana con que se alisa lo que corre cada nodo


def _corre_al_final(C, X, h: float):
    """Lo que la cuerda C corre por su camino para llegar a X (d, por nodo) y lo que queda después (por
    nodo): en el ocho doble 4, al terminar de pasar el seno, la línea que arma `_tramo_largo_seno` iba hasta
    2,7 d atrasada por su camino entre la vuelta y el rodeo, y sumándole eso en línea recta, la guía se
    estiraba un 29 %. Cada nodo de X busca el punto de C más cerca a menos de CORRE_VENTANA a lo largo de
    la cuerda, en un tramo que va para el mismo lado que el suyo (la otra cuerda del seno, a 1 d, va para el
    otro), y lo que corre se alisa con una mediana."""
    from scipy.ndimage import median_filter
    C, X = np.asarray(C, float), np.asarray(X, float)
    N = len(X)
    w = int(round(CORRE_VENTANA / h))
    tX = np.gradient(X, axis=0)
    d = np.zeros(N)
    for i in range(N):
        a, b = max(0, i - w), min(N - 2, i + w)
        P, Q = C[a:b + 1], C[a + 1:b + 2]
        v = Q - P
        t = np.clip(np.einsum("ij,ij->i", X[i] - P, v) / np.maximum(np.einsum("ij,ij->i", v, v), 1e-12), 0.0, 1.0)
        lejos = np.linalg.norm(P + t[:, None] * v - X[i], axis=1)
        lejos[v @ tX[i] <= 0.0] = np.inf
        k = int(np.argmin(lejos))
        d[i] = (a + k + t[k] - i) * h if np.isfinite(lejos[k]) else 0.0
    d = median_filter(d, size=CORRE_SUAVE, mode="nearest")
    return d, X - _en_v_largo(C, h, np.arange(N) * h + d)


def _tramo_largo_seno(A: PoseVideo, B: PoseVideo):
    """La guía del paso A al B cuando se enhebra un seno (ver arriba), o None si el paso no es
    eso. La mano levanta la punta del seno y la lleva por el aire hasta la entrada al camino nuevo
    de la línea central (ENTRADA antes de su primer cruce nuevo por debajo); ahí la baja, cierra la
    gota para pasar por debajo y la lleva por el camino, y la vuelve a abrir al llegar. La cuerda
    de más vuelve por el firme (SENO_BOLSA)."""
    ss = _senos(A, B)
    if ss is None:
        return None
    sA, sB, D = ss
    h, N = B.h, len(B.X)
    CA, OA, CB, OB = sA.C, sA.O, sB.C, sB.O
    uA = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(CA, axis=0), axis=1))])
    uB = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(CB, axis=0), axis=1))])
    lA, lB = float(uA[-1]), float(uB[-1])
    # Donde se separan las líneas centrales de A y de B.
    m = min(len(CA), len(CB))
    lejos = np.linalg.norm(CA[:m, :2] - CB[:m, :2], axis=1) > SENO_COMUN
    k_dep = int(np.argmax(lejos)) if lejos.any() else m - 1
    u_dep = float(uB[k_dep])

    def u_de(sig):
        i = sig / h
        if sB.v <= i <= sB.q:
            return (sB.q - i) * h
        if sB.p <= i < sB.v:
            return (i - sB.p) * h
        return None
    # La entrada: ENTRADA antes del primer cruce nuevo en que el seno pasa por debajo (por encima
    # lo lleva el aire). En un cruce del seno consigo mismo, cuenta el tramo que llega después.
    primero = math.inf
    for sa, sb, enc in _referencia(B.X, h):
        ua, ub = u_de(sa), u_de(sb)
        if ua is not None and (ub is None or ua >= ub):
            u, arriba = ua, enc
        elif ub is not None:
            u, arriba = ub, not enc
        else:
            continue
        if u > u_dep + h and not arriba:
            primero = min(primero, u)
    u_e = max(min(max(u_dep + ENTRADA_MIN, primero - ENTRADA), lB - 1.0), u_dep)
    k_e = int(min(np.searchsorted(uB, u_e), len(CB) - 1))
    # Las bolsas: el camino de B de la salida a la entrada, plano o inflado con la cuerda de A.
    plano = CB[k_dep:k_e + 1]
    sobra = min(max(lA - u_dep - _largo_de(plano), 0.0), SENO_BOLSA)
    bolsa = _inflar(plano, sobra) if sobra > 0.5 and len(plano) > 3 else None
    M_b = 200
    plano_m, O_plano = _remuestrear(plano, M_b, OB[k_dep:k_e + 1])
    bolsa_m = plano_m if bolsa is None else _remuestrear(bolsa, M_b)
    es_bolsa = 0.0 if bolsa is None else 1.0
    largo_bolsa, largo_plano = _largo_de(bolsa_m), _largo_de(plano_m)
    restoA, O_restoA = _remuestrear(CA[k_dep:], M_b, OA[k_dep:])
    # Lo que no es del seno (el firme hasta donde sale y lo de después del regreso), como está en B.
    resto = [B.X[:max(sB.p - 3, 2)][::2], B.X[min(sB.q + 3, N - 2):][::2]]
    giro = _giro_que_menos_cruza(restoA, bolsa_m,
                                 lambda w: CA[:k_dep + 1] + _suave5(w) * (CB[:k_dep + 1] - CA[:k_dep + 1]), resto)
    # El recorrido de la mano: por el aire (de la punta del seno de A a la entrada) y por el camino.
    la = max(float(np.linalg.norm(CA[-1, :2] - CB[k_e, :2])) * 1.3, 2.0)
    U = _recorrido_largo(0.0, la + (lB - u_e), lambda u: SENO_VEL_AIRE if u < la else VEL)
    F = len(U) - 1
    sube = _suave(np.linspace(0.0, 1.0, M_b))
    constr, prios, cortes = [], [], []
    for f, u in enumerate(U):
        wc = float(_suave5(f / max(F, 1)))
        # Lo común llega a B con la mano: la punta llega a donde se cierra el lazo con el lazo ya
        # abierto (con wc, el lazo seguía chico al llegar y la punta se enrollaba adentro: el
        # caracol de la segunda previa, 7 dic).
        wb = float(_suave5(u / la)) if u < la else 1.0
        base = CA[:k_dep + 1] + wb * (CB[:k_dep + 1] - CA[:k_dep + 1])
        O_base = OA[:k_dep + 1] + wb * (OB[:k_dep + 1] - OA[:k_dep + 1])
        if u < la:
            w = float(_suave5(u / la))
            cuerpo = _girar(restoA, bolsa_m, w, giro)
            # La mano levanta la punta, la lleva arriba y la baja solo al llegar a donde se cierra el
            # lazo: con sin(πw), la punta ya iba por la mesa en la última parte («Levantar la
            # punta», 7 dic).
            r = u / la
            alto = float(_suave(min(r / SENO_SUBE, 1.0)) * _suave(min((1.0 - r) / SENO_BAJA, 1.0)))
            cuerpo[:, 2] += SENO_ALTO * alto * sube
            O_c = O_restoA + w * (O_plano - O_restoA)
            a_c = np.full(M_b, w * es_bolsa)
            alza = abre = 1.0
        else:
            uh = u_e + (u - la)
            # La mano baja la punta mientras llega al cruce por el que pasa por debajo: levantada,
            # se enredaba con lo que pasa por encima (v9, 7 dic).
            alza = float(_suave(np.clip(1.0 - (uh - u_e) / ENTRADA, 0.0, 1.0)))
            # La gota se cierra mientras llega al cruce y se vuelve a abrir al acercarse a su lugar.
            abre = max(float(_suave(np.clip(1.0 - (uh - u_e) / ENTRADA, 0.0, 1.0))),
                       float(_suave(np.clip((uh - (lB - SENO_ABRE)) / (SENO_ABRE - 2.0), 0.0, 1.0))))
            pr = (uh - u_e) / max(lB - u_e, 1e-9)
            cuerpo, g = _bolsa_de(plano_m, bolsa_m, largo_bolsa + (largo_plano - largo_bolsa) * pr)
            O_c, a_c = O_plano, np.full(M_b, g * es_bolsa)
            k_h = int(min(np.searchsorted(uB, uh), len(CB) - 1))
            if k_h > k_e:
                cuerpo = np.vstack([cuerpo, CB[k_e + 1:k_h + 1]])
                O_c = np.vstack([O_c, OB[k_e + 1:k_h + 1]])
                a_c = np.concatenate([a_c, np.zeros(k_h - k_e)])
        # La bolsa sale de donde termina lo común (entre A y B: salen de lugares un poco distintos,
        # por la pareja del primer nodo), corrida en sus primeros SENO_UNION.
        uc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(cuerpo, axis=0), axis=1))])
        cuerpo = cuerpo + _suave(np.clip(1.0 - uc / SENO_UNION, 0.0, 1.0))[:, None] * (base[-1] - cuerpo[0])
        # Lo que el seno deja (el chicote y el borde del firme) va de A a B con el cuadro.
        cola = A.X[sB.q:] + wc * (B.X[sB.q:] - A.X[sB.q:])
        corre = wc * (B.X[sB.p] - A.X[sB.p + D])
        Lp = _patas(np.vstack([base, cuerpo[1:]]), np.vstack([O_base, O_c[1:]]),
                    np.concatenate([np.zeros(len(base)), a_c[1:]]), sB.sep, sB.lado, cola[0],
                    A.X[sB.p + D] + corre, sB.gota, alza, abre)
        G, i_sep = _nodos_seno(Lp, h, sB.q, A.X, D, sB.p, N, corre)
        G[sB.q:] = cola
        constr.append(G)
        # En un cruce que nace en el tramo, va encima lo del seno más cerca de su punta, que es lo
        # que lleva la mano (de una pata o de la otra): sin eso, el seno que se cruza consigo
        # mismo pedía encimas en círculo y las alturas subían sin fin.
        ii = np.arange(N, dtype=float)
        lam = (sB.q - ii) * h
        mitad = (sB.q - i_sep) * h / 2
        pr = np.where(lam <= mitad, lam, 2 * mitad - lam)
        prios.append(np.where((ii >= i_sep) & (ii <= sB.q), 1.0 + pr, 0.0))
        cortes.append(i_sep)
    # Lo que la línea central no da: lo de A se va al empezar y lo de B llega al terminar. Con
    # B.corre, lo de B llega corriendo la cuerda por su camino (`_corre_al_final`).
    dA, dB = A.X - constr[0], B.X - constr[-1]
    al_final = _corre_al_final(constr[-1], B.X, h) if B.corre else None
    sig_n = np.arange(N) * h
    nC = max(1, int(round(CORRIGE * F)))
    borr = []
    for f, G in enumerate(constr):
        a = float(_suave5(1.0 - f / nC)) if f < nC else 0.0
        b = float(_suave5((f - (F - nC)) / nC)) if f > F - nC else 0.0
        env = math.sin(math.pi * f / max(F, 1))
        llega = dB
        if al_final is not None and b > 0.0:
            d, llega = al_final
            G = _en_v_largo(G, h, sig_n + b * d)
        borr.append(_Borrador(G=G + a * dA + b * llega, n=N, manos=[0, N - 1], hasta=(N - 1) * h,
                              mov=prios[f], holgura=lambda a_, b_, env=env: (SENO_HOLGURA * env, 1.0),
                              exacto=B.X if f == F else (A.X if f == 0 else None)))
    cruces = _seguir_cruces(borr, h, _referencia(A.X, h), _referencia(B.X, h), True)
    guia = []
    for f, (b, cr) in enumerate(zip(borr, cruces)):
        G = b.G.copy()
        # Las dos patas del seno a la misma distancia de su salida no se cruzan: se tocan al dar la
        # vuelta en la punta, o donde el seno dobla más cerrado que su ancho.
        s_q, mitad = sB.q * h, (sB.q - cortes[f]) * h / 2

        def u_seno(s):
            lam = s_q - s
            return None if not 0.0 <= lam <= 2 * mitad else min(lam, 2 * mitad - lam)
        # Y sin preparar los cruces antes de que aparezcan (los de peso menor que 1): la cuerda se
        # corre a lo largo del seno, y el mismo cruce, preparado en el σ donde iba a nacer en cada
        # cuadro, se apilaba en una escalera de subidas.
        cr = [c for c in cr if c[4] >= 1.0 and abs(c[0] - c[1]) >= SENO_CRUCE
              and not (u_seno(c[0]) is not None and u_seno(c[1]) is not None
                       and abs(u_seno(c[0]) - u_seno(c[1])) < SENO_CRUCE)]
        cr = _sin_pares_imposibles(cr)
        G[:, 2] = alturas(G, h, cr, b.holgura)
        if b.exacto is not None:
            G = b.exacto.copy()
        # El seno, de su salida al chicote, con resortes más firmes: con RESORTE, el motor se
        # quedaba hasta 10 d atrás de la guía en el aire y la cuerda se enredaba persiguiéndola
        # (la primera previa del ocho doble, 7 dic).
        k = np.full(N, RESORTE)
        if 0 < f < F:
            k[int(math.floor(cortes[f])):] = SENO_RESORTE
        guia.append(_cuadro_largo(G, h, k, [0, N - 1], suelto=False,
                                  largos=_largos_de(A, B, f / max(F, 1))))
    n_aire = int(np.searchsorted(U, la))
    fases = {"aire": (0, n_aire), "enhebrar": (n_aire, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    tr = Tramo(B.n, "seno", A.X.copy(), B.X.copy(), guia, fases)
    tr.seno = dict(giro=math.degrees(giro), u_dep=u_dep, u_e=u_e, lA=lA, lB=lB, sobra=sobra,
                   k_dep=k_dep, k_e=k_e, la=la, bolsa=bolsa is not None)
    return tr


# ==========================================================================
# Pasar una vuelta sobre la punta de un seno (margarita, pasos 4 y 6)
# ==========================================================================
# Una vuelta de la cuerda termina alrededor de las dos patas de un seno, cerca de su punta: un
# lado de la vuelta va sobre las patas y el otro, debajo. Mezclando en línea recta, la vuelta
# cruzaba el seno de costado. Aquí la mano levanta la vuelta, la lleva más allá de la punta del
# seno (a lo largo de él) y la baja deslizándola sobre la punta, para que los cruces nazcan en la
# punta, primero de un lado y después del otro (Gabriel, 7 dic). Los nodos van a lo largo del
# camino desde donde la vuelta se sujeta al resto, para que la cuerda no se estire: lo que sobra
# o falta lo da el extremo libre (la punta o el firme que se corre).
VUELTA_LARGO = (20, 140)  # nodos: lo que puede medir una vuelta (de su cruce consigo misma)
VUELTA_MUEVE = 1.5        # d: lo que se mueve en promedio una vuelta que se lleva
VUELTA_MARGEN = 1.5       # d: la vuelta, llevada, queda esto más allá de la punta del seno
VUELTA_ALTO = 3.0         # d: lo que la mano levanta la vuelta al llevarla
VUELTA_VEL = 5.0          # d/s: la mano que lleva la vuelta
VUELTA_VEL_DESLIZA = 2.5  # d/s: la vuelta que se desliza sobre la punta
VUELTA_ROCE = 3          # cuadros: un cruce que dura esto o menos es un roce
VUELTA_NUDOS = {"margarita"}   # los nudos cuya vuelta sobre el seno vio y aprobó Gabriel (la
                               # margarita, 7 dic); en otro nudo, la vuelta espera su previa
VUELTA_SUJETA = 0.4       # d: lo que se mueve un nodo que ya está sujeto (no se lleva)


def _vuelta_y_seno(A: PoseVideo, B: PoseVideo, firme_quieto: bool = False):
    """La vuelta de B que pasa sobre la punta de un seno, o None: (a, b) los nodos de su cruce
    consigo misma, los nodos de las dos patas que cruza, la punta del seno (nodo), el lado
    libre (0 o N - 1) y D (lo que se corre el firme, en nodos). El lado libre es el más cercano a
    la vuelta; con `firme_quieto` (con un anfitrión, el firme sube a lo que se sujeta), el del
    chicote: en el paso 4 del tensor, el más cercano era el firme, y la mano llevaba con la vuelta
    también el seno, que tenía que quedarse (8 dic)."""
    h, N = B.h, len(B.X)
    if len(A.X) != N:
        return None
    D = int(round((A.o - B.o) / h))
    if D < 0:
        return None
    refs = [(int(round(sa / h)), int(round(sb / h)), enc) for sa, sb, enc in _referencia(B.X, h)]
    for a, b, _ in refs:
        if not VUELTA_LARGO[0] <= b - a <= VUELTA_LARGO[1]:
            continue
        if float(np.mean(_cuanto_se_mueve(A, B, D)[a:b + 1])) < VUELTA_MUEVE:
            continue
        otros = sorted(y if a <= x <= b else x for x, y, _ in refs
                       if (a < x < b) != (a < y < b) and (a <= x <= b or a <= y <= b))
        if len(otros) < 4:
            continue
        cortes = np.diff(otros)
        k = int(np.argmax(cortes))
        pata1, pata2 = otros[:k + 1], otros[k + 1:]
        # Cruza cada pata dos veces (un lado encima, el otro debajo), y en A todavía no las cruza:
        # si ya las cruzaba, la vuelta no pasa sobre la punta sino que se acomoda donde está.
        if len(pata1) != 2 or len(pata2) != 2:
            continue
        if _vuelta_ya_cruza(A, a, b, pata1, pata2):
            continue
        lugares = B.X[[*pata1, *pata2], :2]
        centro = lugares.mean(axis=0)
        entre = np.arange(max(pata1) + 1, min(pata2))
        if len(entre) < 5:
            continue
        punta = int(entre[np.argmax(np.linalg.norm(B.X[entre, :2] - centro, axis=1))])
        libre = N - 1 if firme_quieto or (N - 1 - b) < a else 0
        return a, b, pata1, pata2, punta, libre, D
    return None


def _vuelta_ya_cruza(A: PoseVideo, a: int, b: int, pata1, pata2) -> bool:
    """Si en A la vuelta (nodos a a b de B) ya cruza alguna de las dos patas del seno."""
    h = A.h
    patas = range(min(pata1) - 3, max(pata2) + 4)
    for sa, sb, _ in _referencia(A.X, h):
        x, y = int(round(sa / h)), int(round(sb / h))
        if (x in patas) != (y in patas) and (a - 3 <= x <= b + 3 or a - 3 <= y <= b + 3):
            return True
    return False


def _cuanto_se_mueve(A: PoseVideo, B: PoseVideo, D: int):
    """Lo que se mueve cada nodo de A a B: lo menos entre quedarse y correrse D nodos con el
    firme (lo que entra por el firme se corre; lo del otro lado del nudo, no)."""
    N = len(B.X)
    m = np.linalg.norm(B.X - A.X, axis=1)
    if D:
        m[:N - D] = np.minimum(m[:N - D], np.linalg.norm(B.X[:N - D] - A.X[D:], axis=1))
    return m


def _a_lo_largo(Q, h: float, n: int):
    """n puntos cada h a lo largo de la polilínea Q, desde su primer punto; si Q no alcanza, lo
    que falta sigue derecho en su última dirección."""
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    s = np.arange(n) * h
    P = np.column_stack([np.interp(s, l, Q[:, k]) for k in range(3)])
    mas = s > l[-1]
    if mas.any():
        d = Q[-1] - Q[-2]
        d = d / max(float(np.linalg.norm(d)), 1e-12)
        P[mas] = Q[-1] + (s[mas] - l[-1])[:, None] * d
    return P


def _tramo_largo_vuelta(A: PoseVideo, B: PoseVideo, solido=None):
    """La guía del paso A al B cuando una vuelta pasa sobre la punta de un seno (ver arriba), o
    None si el paso no es eso. Con `solido` (un anfitrión), el firme queda quieto y la guía no
    puede entrar en él."""
    vs = _vuelta_y_seno(A, B, firme_quieto=solido is not None)
    if vs is None:
        return None
    a, b, pata1, pata2, punta, libre, D = vs
    h, N = B.h, len(B.X)
    XA = A.X.copy()
    # A dónde se lleva: a lo largo del seno, de sus patas a su punta, hasta que toda la vuelta de
    # B quede VUELTA_MARGEN más allá de la punta.
    centro = B.X[[*pata1, *pata2], :2].mean(axis=0)
    eje = B.X[punta, :2] - centro
    eje = eje / max(float(np.linalg.norm(eje)), 1e-12)
    proy = (B.X[a:b + 1, :2] - B.X[punta, :2]) @ eje
    lejos = max(0.0, VUELTA_MARGEN - float(proy.min()))
    corre = np.array([eje[0], eje[1], 0.0]) * lejos
    # Primero se lleva a lo largo del seno, de su lado, hasta pasar la punta (lo mismo con la
    # vuelta de A), y solo ahí se cruza al lugar de B corrido: llevándola derecho, pasaba sobre las
    # patas, lo que la une al resto quedaba encima de ellas y un lado de la vuelta terminaba al
    # revés (los cruces 2 y 3 del paso 4 de la margarita, 7 dic).
    proyA = (A.X[a:b + 1, :2] - B.X[punta, :2]) @ eje
    corre_A = np.array([eje[0], eje[1], 0.0]) * max(0.0, VUELTA_MARGEN - float(proyA.min()))
    # Lo que se lleva: de donde la vuelta se sujeta al resto (el primer nodo, yendo de la vuelta
    # hacia el otro lado, que casi no se mueve de A a B) al extremo libre.
    paso = -1 if libre == N - 1 else 1           # del lado sujeto, alejándose de la vuelta
    i0 = a if libre == N - 1 else b
    mov = _cuanto_se_mueve(A, B, D)
    j0 = i0
    while 0 < j0 < N - 1 and mov[j0] > VUELTA_SUJETA:
        j0 += paso
    lleva = np.arange(j0, libre + (1 if libre == N - 1 else -1), -paso)   # de j0 al libre
    # Cuánto se corre cada nodo de lo que se lleva: todo desde la vuelta, y de a poco en lo que la
    # une a lo sujeto.
    c = np.ones(len(lleva))
    n_union = abs(i0 - j0)
    if n_union > 0:
        c[:n_union] = _suave(np.linspace(0.0, 1.0, n_union + 1)[1:])
    # El recorrido: llevar (de A, levantada, a B corrida) y deslizar (de B corrida a B).
    cen_A = XA[a:b + 1].mean(axis=0)
    cen_Bc = B.X[a:b + 1].mean(axis=0) + corre
    l_lleva = (float(np.linalg.norm(corre_A[:2]))
               + max(float(np.linalg.norm((cen_Bc - cen_A - corre_A)[:2])), 1.0))
    F1 = max(2, int(round(l_lleva / VUELTA_VEL * FPS)))
    f_A = max(1, int(round(F1 * float(np.linalg.norm(corre_A[:2])) / l_lleva)))
    F2 = max(2, int(round(max(lejos, 1.0) / VUELTA_VEL_DESLIZA * FPS)))
    F = F1 + F2
    constr, prios = [], []
    for f in range(F + 1):
        G = XA + float(_suave5(f / F)) * (B.X - XA)
        if f <= F1:
            w = float(_suave5(f / F1))
            r = f / F1
            alto = float(_suave(min(r / 0.25, 1.0)) * _suave(min((1.0 - r) / 0.25, 1.0)))
            if f <= f_A:
                Q = XA[lleva] + float(_suave(f / f_A)) * c[:, None] * corre_A
            else:
                w2 = float(_suave((f - f_A) / max(F1 - f_A, 1)))
                Q0 = XA[lleva] + c[:, None] * corre_A
                Q = Q0 + w2 * (B.X[lleva] + c[:, None] * corre - Q0)
            # Las alturas, de A a B (las de B dicen qué lado de la vuelta va sobre las patas), y la
            # vuelta levantada encima.
            Q[:, 2] = XA[lleva, 2] + w * (B.X[lleva, 2] - XA[lleva, 2]) + c * VUELTA_ALTO * alto
        else:
            s = float(_suave5((f - F1) / F2))
            Q = B.X[lleva] + (1.0 - s) * c[:, None] * corre
        G[lleva] = _a_lo_largo(Q, h, len(lleva))
        constr.append(G)
        p = np.zeros(N)
        p[lleva] = c
        prios.append(p)
    borr = [_Borrador(G=G, n=N, manos=[0, N - 1], hasta=(N - 1) * h, mov=prios[f],
                      holgura=lambda a_, b_: (SENO_HOLGURA, 1.0),
                      exacto=B.X if f == F else (A.X if f == 0 else None))
            for f, G in enumerate(constr)]
    # El primer y el último cuadro, exactos: lo que la mezcla no da se va al empezar y llega al
    # terminar.
    nC = max(1, int(round(CORRIGE * F)))
    dA, dB = A.X - constr[0], B.X - constr[-1]
    for f, bo in enumerate(borr):
        aa = float(_suave5(1.0 - f / nC)) if f < nC else 0.0
        bb = float(_suave5((f - (F - nC)) / nC)) if f > F - nC else 0.0
        bo.G = bo.G + aa * dA + bb * dB
    # Sin los roces: donde la punta entra en la vuelta, un cruce de un cuadro con la vuelta encima
    # (la que más se mueve) peleaba con el par de verdad, con la punta encima (paso 6, 7 dic).
    cruces = _seguir_cruces(borr, h, _referencia(A.X, h), _referencia(B.X, h), True,
                            breves=VUELTA_ROCE)
    guia = []
    for f, (bo, cr) in enumerate(zip(borr, cruces)):
        G = bo.G.copy()
        # Con los que nacen al deslizar (peso < 1): el tramo de encima sube antes de que se toquen,
        # y la punta del seno entra sobre el lado de abajo de la vuelta en vez de por debajo.
        G[:, 2] = alturas(G, h, cr, bo.holgura)
        if bo.exacto is not None:
            G = bo.exacto.copy()
        if solido is not None and solido.penetracion(G) > 0.0:
            return None
        k = np.full(N, RESORTE)
        if 0 < f < F:
            k[lleva] = SENO_RESORTE
        guia.append(_cuadro_largo(G, h, k, [0, N - 1], suelto=False,
                                  largos=_largos_de(A, B, f / max(F, 1))))
    fases = {"aire": (0, F1), "enhebrar": (F1, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    tr = Tramo(B.n, "vuelta", A.X.copy(), B.X.copy(), guia, fases)
    tr.vuelta = dict(a=a, b=b, pata1=pata1, pata2=pata2, punta=punta, libre=libre, D=D,
                     lejos=lejos, j0=j0, F1=F1, F2=F2)
    return tr


# ==========================================================================
# Meter la punta de un lazo en otro (tensor, paso 4)
# ==========================================================================
# Es la vuelta de la margarita vista al revés: la punta del lazo (la vuelta de `_vuelta_y_seno`)
# entra en el otro (el seno) por encima de un borde y por debajo del otro. Deslizando la vuelta
# sobre la punta del seno, los dos cruces nacían casi en el mismo punto, uno con la vuelta encima
# y el otro debajo, y `alturas` los daba vuelta de un cuadro al siguiente (8 dic). Aquí la mano
# lleva el lazo, recortado, hasta que su punta queda METE_MARGEN antes del borde que tiene que
# pasar por debajo (por encima del otro pasa ya en el aire), y después lo mete: el lazo crece por
# su camino, con la cuerda que entra por el chicote, y su punta pasa bajo ese borde.
METE_MARGEN = 1.0      # d: en el aire, la punta del lazo queda esto antes del borde de arriba
METE_VEL = 2.5         # d/s: la punta que se mete
METE_VEL_AIRE = 5.0    # d/s: la mano que lleva el lazo
METE_ALTO = 3.0        # d: lo que la mano levanta el lazo en el aire
METE_ALZA = 6.0        # d: lo que tarda en subir la cuerda que llega al lazo
METE_RESORTE = 25.0    # N/d: los resortes de lo que lleva la mano
METE_SUJETA = 0.4      # d: lo que se mueve un nodo que ya está sujeto (no se lleva)


def _tramo_largo_meter(A: PoseVideo, B: PoseVideo, solido) -> Tramo | None:
    """La guía del paso A al B cuando la punta de un lazo entra en otro (ver arriba), con un
    anfitrión (el firme queda quieto y la cuerda entra por el chicote), o None si el paso no es
    eso, si el lazo recortado no cabe o si la guía entra en el anfitrión."""
    if solido is None:
        return None
    vs = _vuelta_y_seno(A, B, firme_quieto=True)
    if vs is None:
        return None
    a, b, pata1, pata2, _, _, _ = vs
    h, N = B.h, len(B.X)
    base = (B.X[a] + B.X[b]) / 2
    t = a + int(np.argmax(np.linalg.norm(B.X[a:b + 1, :2] - base[:2], axis=1)))
    eje = B.X[t, :2] - base[:2]
    eje = eje / max(float(np.linalg.norm(eje)), 1e-12)

    def pr(P):
        return (P[:, :2] - base[:2]) @ eje
    # La pata del seno que en B va encima del lazo: la punta pasa por debajo de ella al meterse.
    refs = [(int(round(x / h)), int(round(y / h)), e) for x, y, e in _referencia(B.X, h)]

    def encima_del_lazo(pata):
        for x, y, e in refs:
            if x in pata and a <= y <= b:
                return e
            if y in pata and a <= x <= b:
                return not e
        return None
    arriba = [pt for pt in (pata1, pata2) if encima_del_lazo(pt)]
    if len(arriba) != 1:
        return None
    borde = float(pr(B.X[min(arriba[0]):max(arriba[0]) + 1]).min()) - METE_MARGEN

    def puesto(delta):
        """B con el lazo recortado `delta` de cada lado de la punta: lo que sobra va a la cola."""
        if delta < 1e-3:
            return B.X.copy()
        s1, s2 = t * h - delta, t * h + delta
        P1, P2 = _en(B.X, h, s1), _en(B.X, h, s2)
        T1 = P1 - _en(B.X, h, s1 - 0.3)
        T2 = _en(B.X, h, s2 + 0.3) - P2
        T1, T2 = T1 / np.linalg.norm(T1), T2 / np.linalg.norm(T2)
        sep = float(np.linalg.norm(P2[:2] - P1[:2]))
        U = _hermite(P1, P2, T1 * sep * 1.6, T2 * sep * 1.6, 40)
        U[:, 2] = np.linspace(P1[2], P2[2], len(U))
        Q = np.vstack([B.X[a:int(math.floor(s1 / h)) + 1], U, B.X[int(math.ceil(s2 / h)):]])
        G = B.X.copy()
        G[a:] = _a_lo_largo(Q, h, N - a)
        return G
    mitad = a + (b - a) // 2
    dmax, L1 = 0.0, (t - a) * h
    while float(pr(puesto(dmax)[a:mitad]).max()) > borde:
        dmax += 0.1
        if dmax >= L1 - 1.0:
            return None
    Ap = puesto(dmax)
    mov = np.linalg.norm(Ap - A.X, axis=1)
    j0 = a
    while j0 > 0 and mov[j0 - 1] > METE_SUJETA:
        j0 -= 1
    c = np.zeros(N)
    c[a:] = 1.0
    if a > j0:
        c[j0:a] = _suave(np.linspace(0.0, 1.0, a - j0 + 1)[1:])
    alza = np.zeros(N)
    alza[a:] = 1.0
    n_alza = min(int(round(METE_ALZA / h)), a)
    alza[a - n_alza:a] = _suave(np.linspace(0.0, 1.0, n_alza + 1)[1:])
    F1 = max(2, int(round(float(np.max(mov[a:b + 1])) / METE_VEL_AIRE * FPS)))
    F2 = max(2, int(round(dmax / METE_VEL * FPS)))
    F = F1 + F2
    borr = []
    for f in range(F + 1):
        if f <= F1:
            w = float(_suave5(f / F1))
            G = A.X + w * (Ap - A.X)
            G[:, 2] += METE_ALTO * math.sin(math.pi * w) * alza
        else:
            G = puesto(dmax * (1.0 - float(_suave5((f - F1) / F2))))
        borr.append(_Borrador(G=G, n=N, manos=[0, N - 1], hasta=(N - 1) * h, mov=c,
                              holgura=lambda a_, b_: (SENO_HOLGURA, 1.0),
                              exacto=B.X if f == F else (A.X if f == 0 else None)))
    cruces = _seguir_cruces(borr, h, _referencia(A.X, h), _referencia(B.X, h), True,
                            breves=VUELTA_ROCE)
    guia = []
    for f, (bo, cr) in enumerate(zip(borr, cruces)):
        G = bo.G.copy()
        G[:, 2] = alturas(G, h, cr, bo.holgura)
        if bo.exacto is not None:
            G = bo.exacto.copy()
        if solido.penetracion(G) > 0.0:
            return None
        k = np.full(N, RESORTE)
        if 0 < f < F:
            k[c > 0] = METE_RESORTE
        guia.append(_cuadro_largo(G, h, k, [0, N - 1], suelto=False,
                                  largos=_largos_de(A, B, f / F)))
    fases = {"aire": (0, F1), "meter": (F1, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    tr = Tramo(B.n, "meter", A.X.copy(), B.X.copy(), guia, fases)
    tr.meter = dict(a=a, b=b, punta=t, recorte=dmax, j0=j0, F1=F1, F2=F2)
    return tr


# ==========================================================================
# Formar un seno sobre el poste (fugitivo, paso 3)
# ==========================================================================
# El firme se dobla en un seno que sube por la cara del poste y entra por debajo de lo que ya
# está sobre él (la punta del primer seno). Mezclando en línea recta, el seno llegaba por fuera,
# levantaba el primero y se trababa en su punta (1,9 d de la pose al terminar, 8 dic). Aquí la
# mano lleva el seno, ya formado pero corto, hasta la cara del poste, más abajo de lo que tiene
# que pasar, y lo sube pegado al poste hasta su lugar: lo que gana el seno entra por el firme.
SP_MUEVE = 1.5         # d: lo que se mueve un nodo del seno que se forma
SP_SUJETA = 0.6        # d: lo que se mueve un nodo que ya está sujeto (en el fugitivo, lo de después
                       # del seno se corre 0,46 d)
SP_SUPERFICIE = 0.6    # d: a menos de esto de la superficie, un nodo va sobre el poste
SP_ENTRA = 15.0        # grados: la punta llega esto antes de donde la rama de ida deja el poste
SP_BASE = 30.0         # grados: desde su base, lo que la rama tarda en ir pegada al poste
SP_LIBRE = 1.5         # d: el seno corto, al llegar, queda a más de esto de la otra cuerda
SP_CERCA = 2.0         # d: hasta esto de la superficie, un nodo va alrededor del poste; desde SP_LEJOS,
SP_LEJOS = 4.0         # en línea recta, y entre los dos, de una manera a la otra
SP_VEL = 5.0           # d/s: la mano que lleva el seno corto
SP_VEL_SUBE = 2.5      # d/s: la punta que sube por el poste


def _seno_en_poste(A: PoseVideo, B: PoseVideo, poste):
    """El seno que se forma sobre el poste del paso A al B, o None: (p, q, base, D), la punta,
    el nodo sujeto del lado de vuelta y el último nodo de la rama de ida sobre el poste."""
    from .anfitrion import Poste
    N, h = len(B.X), B.h
    if not isinstance(poste, Poste) or len(A.X) != N or B.modo != "firme":
        return None
    D = int(round((A.o - B.o) / h))
    if D <= 0:
        return None
    x, th, r = poste.cilindricas(B.X)
    sobre = (r < poste.rb + SP_SUPERFICIE) & (x > poste.desde) & (x < poste.hasta)
    mov = _cuanto_se_mueve(A, B, D)
    # El seno: lo que más se mueve y lo de junto que también se mueve (el chicote, que se corre
    # al tirar, va aparte).
    if float(mov.max()) <= SP_MUEVE:
        return None
    i0 = i1 = int(np.argmax(mov))
    while i0 > 0 and mov[i0 - 1] > SP_MUEVE:
        i0 -= 1
    while i1 < N - 1 and mov[i1 + 1] > SP_MUEVE:
        i1 += 1
    q = i1
    while q < N - 1 and mov[q] > SP_SUJETA:
        q += 1
    if q >= N - 1 or not sobre[q]:
        return None
    ang = np.unwrap(th[:q + 1])
    en = [i for i in range(i0, q) if sobre[i]]
    if not en:
        return None
    p = max(en, key=lambda i: abs(ang[i] - ang[q]))
    base = p
    while base > 0 and sobre[base - 1]:
        base -= 1
    if base == p or base == 0:
        return None
    # La rama de ida y la de vuelta bajan de la punta hacia el mismo lado del poste.
    if np.sign(ang[base] - ang[p]) != np.sign(ang[q] - ang[p]):
        return None
    return p, q, base, D


def _corto(B: PoseVideo, poste, p: int, q: int, base: int, delta: float):
    """El camino del seno de B, más corto: su punta, delta radianes más abajo, hacia las bases de
    sus ramas, y las ramas cortadas en sus bases; de q a la punta y de ahí por el firme de B."""
    x, th, r = poste.cilindricas(B.X)
    ang = np.unwrap(th[:q + 1])
    sg = float(np.sign(ang[q] - ang[p]))
    nuevo, xn, rn = ang.copy(), x[:q + 1].copy(), r[:q + 1].copy()
    queda = np.ones(q + 1, bool)
    tope = math.radians(SP_BASE)
    for lo, hi, ib in ((p, q, q), (base + 1, p + 1, base)):
        sel = np.r_[lo:hi, ib]
        u_sel = sg * (ang[ib] - ang[sel])
        o = np.argsort(u_sel)
        u = sg * (ang[ib] - ang[lo:hi])
        u2 = u - delta
        nuevo[lo:hi] = ang[ib] - sg * u2
        # Cerca de su base, cada rama va por donde va la de B (sube o se aparta del poste como
        # ella); más arriba, cada nodo conserva su lugar a lo largo y su distancia al eje. Lo que
        # cada nodo se aparta de su rama se pierde al llegar a la base, para que nada brinque
        # donde la rama se corta: con un salto de 0,1 d ahí, el firme corría a tirones.
        aparta = _suave(np.clip(u2 / tope, 0.0, 1.0))
        for arr, out in ((x, xn), (r, rn)):
            def perfil(v, arr=arr):
                return np.interp(np.minimum(v, tope), u_sel[o], arr[sel][o])
            out[lo:hi] = perfil(u2) + (arr[lo:hi] - perfil(u)) * aparta
        queda[lo:hi] = u2 > 0.0      # lo que la rama pierde, cortada en su base
    idx = np.array([i for i in range(q, base - 1, -1) if queda[i]])
    P = np.stack([xn[idx], -rn[idx] * np.sin(nuevo[idx]), poste.zc + rn[idx] * np.cos(nuevo[idx])],
                 axis=-1)
    Q = np.vstack([P, B.X[base - 1::-1]])
    paso = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    return Q[np.concatenate([[True], paso > 1e-6])]


def _mezcla_poste(poste, P0, P1, w: float, zmin: float):
    """De P0 a P1 con w: cerca del poste, alrededor de él (a lo largo, ángulo y distancia al eje),
    así que no entra; lejos, en línea recta."""
    x0, t0, r0 = poste.cilindricas(P0)
    x1, t1, r1 = poste.cilindricas(P1)
    dt = (t1 - t0 + np.pi) % (2 * np.pi) - np.pi
    t, rr, xx = t0 + w * dt, r0 + w * (r1 - r0), x0 + w * (x1 - x0)
    C = np.stack([xx, -rr * np.sin(t), poste.zc + rr * np.cos(t)], axis=-1)
    L = P0 + w * (P1 - P0)
    lejos = np.clip((np.minimum(r0, r1) - poste.rb - SP_CERCA) / (SP_LEJOS - SP_CERCA), 0.0, 1.0)
    lejos = _suave(lejos)[:, None]
    G = lejos * L + (1.0 - lejos) * C
    G[:, 2] = np.maximum(G[:, 2], zmin)
    return G


def _tramo_largo_seno_poste(A: PoseVideo, B: PoseVideo, poste):
    """La guía del paso A al B cuando el firme forma un seno sobre el poste (ver arriba), o None."""
    sp = _seno_en_poste(A, B, poste)
    if sp is None:
        return None
    p, q, base, D = sp
    h, N = B.h, len(B.X)
    lleva = np.arange(q, -1, -1)
    ang = np.unwrap(poste.cilindricas(B.X)[1][:q + 1])
    delta0 = abs(ang[base] - ang[p]) - math.radians(SP_ENTRA)
    if delta0 <= 0:
        return None
    S0 = B.X.copy()
    S0[lleva] = _a_lo_largo(_corto(B, poste, p, q, base, delta0), h, len(lleva))
    # El seno corto no toca la otra cuerda (lo que no se lleva), lejos de q a lo largo de la
    # cuerda: junto a q, la cuerda sigue.
    k = int(round(SENO_CRUCE / h))
    S0c = S0[:max(q - k, 1)]
    cerca = min(float(np.min(np.linalg.norm(S0c[:, None] - X[None, q + k::2], axis=2)))
                for X in (A.X, B.X))
    if cerca < SP_LIBRE:
        return None
    dA_aire = A.X[lleva] - _a_lo_largo(A.X[lleva], h, len(lleva))
    dS_aire = S0[lleva] - _a_lo_largo(S0[lleva], h, len(lleva))
    zmin = float(min(A.X[:, 2].min(), B.X[:, 2].min()))
    lejos = float(np.max(np.linalg.norm(S0[lleva] - A.X[lleva], axis=1)))
    F1 = max(2, int(round(lejos / SP_VEL * FPS)))
    F2 = max(2, int(round(poste.rb * delta0 / SP_VEL_SUBE * FPS)))
    F = F1 + F2
    constr = []
    for f in range(F + 1):
        G = A.X.copy()
        if f <= F1:
            w = float(_suave5(f / F1))
            P = _mezcla_poste(poste, A.X[lleva], S0[lleva], w, zmin)
            # Repartida a lo largo, la cuerda pierde un poco en cada esquina: lo que A y el seno
            # corto pierden así se devuelve, para que el aire empiece en A y termine justo en el
            # seno corto (si no, el firme brincaba al empezar a subir).
            G[lleva] = _a_lo_largo(P, h, len(lleva)) + (1.0 - w) * dA_aire + w * dS_aire
            G[q + 1:] = A.X[q + 1:] + w * (B.X[q + 1:] - A.X[q + 1:])
        else:
            s = float(_suave5((f - F1) / F2))
            G[lleva] = _a_lo_largo(_corto(B, poste, p, q, base, (1.0 - s) * delta0), h, len(lleva))
            G[q + 1:] = B.X[q + 1:]
        poste.empujar(G, np.ones(N, bool))
        constr.append(G)
    nC = max(1, int(round(CORRIGE * F)))
    dA, dB = A.X - constr[0], B.X - constr[-1]
    guia = []
    for f, G in enumerate(constr):
        aa = float(_suave5(1.0 - f / nC)) if f < nC else 0.0
        bb = float(_suave5((f - (F - nC)) / nC)) if f > F - nC else 0.0
        G = G + aa * dA + bb * dB
        if f == 0:
            G = A.X.copy()
        elif f == F:
            G = B.X.copy()
        k = np.full(N, RESORTE)
        if 0 < f < F:
            k[lleva] = SENO_RESORTE
        guia.append(_cuadro_largo(G, h, k, [0, N - 1], suelto=False,
                                  largos=_largos_de(A, B, f / max(F, 1))))
    fases = {"aire": (0, F1), "subir": (F1, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    tr = Tramo(B.n, "seno-poste", A.X.copy(), B.X.copy(), guia, fases)
    tr.seno_poste = dict(p=p, q=q, base=base, D=D, delta0=math.degrees(delta0), F1=F1, F2=F2,
                         cerca=round(cerca, 2))
    return tr


def _acostar_u(B: PoseVideo) -> list[CuadroGuia] | None:
    """La mano que acuesta la cola en U, de `B.sin_u` a `B.X` (`COLA_U_AL_FINAL`): dobla la punta hacia atrás y la
    trae de vuelta junto al nudo, y la vuelta de la U corre con ella hacia el nudo; de ahí en adelante, la cola
    sale hacia donde va la U. Lo demás queda quieto, y nada pasa sobre la otra mitad de la cola. None si la cola
    no termina en una U o no salía derecha."""
    A, h, N = B.sin_u, B.h, len(B.X)
    co = np.flatnonzero(np.arange(N) * h > B.fin + 1e-9)
    if len(co) < 10:
        return None
    u = co * h - B.fin
    p0, t0 = B.ficha[-1, :2], _direccion(B.ficha, B.h_ficha, True, largo=B.h_ficha)
    vuelta = _vuelta_u(B.X[co], h, COLA_RADIO)
    if vuelta is None:
        return None
    u0, R, g2, _, d, Lr = vuelta
    fin_A = _direccion(A, h, True, largo=5.0)
    if float(np.max(np.abs(_direccion(A[:co[-1] - int(10.0 / h)], h, True, largo=5.0) - fin_A))) > 0.02:
        return None

    def giro(v):
        return math.atan2(t0[0] * v[1] - t0[1] * v[0], float(t0 @ v))
    gA, gB, largo = giro(fin_A), giro(d), float(u[-1])
    r2 = Lr - R * abs(g2)

    def forma(s):
        """La cola con la U a medio acostar, vista desde arriba."""
        g1 = gA + (gB - gA) * float(_suave5(s))
        ang = g2 * float(_suave5(min(1.0, s / 0.35)))
        vuelve = ACOSTAR_PUNTA + (r2 - ACOSTAR_PUNTA) * float(_suave5(max(0.0, (s - 0.15) / 0.85)))
        r1 = largo - COLA_RADIO * abs(g1) - R * abs(ang) - vuelve
        Q, l = _camino_tramos(p0, t0, [("giro", g1, COLA_RADIO), ("recto", r1), ("giro", ang, R), ("recto", vuelve)],
                              paso=0.05)
        return np.column_stack([np.interp(u, l, Q[:, i]) for i in (0, 1)])
    S = np.linspace(0.0, 1.0, 241)
    formas = np.array([forma(s) for s in S])
    # Lo que la forma no da exacto de las dos poses, repartido entre una y otra.
    w = _suave5(S)[:, None, None]
    formas = formas + (1.0 - w) * (A[co, :2] - formas[0]) + w * (B.X[co, :2] - formas[-1])
    avance = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(formas, axis=0), axis=2).max(axis=1))])
    dura = avance[-1] / ACOSTAR_VEL + ACOSTAR_ARRANCA
    F = max(2, int(math.ceil(dura * FPS)))
    t = np.arange(F + 1) / F * dura
    vel = _suave(np.clip(np.minimum(t, dura - t) / ACOSTAR_ARRANCA, 0.0, 1.0))
    hecho = np.concatenate([[0.0], np.cumsum((vel[1:] + vel[:-1]) / 2)])
    guia, k = [], np.full(N, RESORTE)
    LA, LB = (np.linalg.norm(np.diff(x, axis=0), axis=1) for x in (A, B.X))
    for a in hecho[1:] / hecho[-1] * avance[-1]:
        s = float(np.interp(a, avance, S))
        j = min(int(s * (len(S) - 1)), len(S) - 2)
        f = s * (len(S) - 1) - j
        ws = float(_suave5(s))
        G = A + ws * (B.X - A)
        G[co, :2] = (1.0 - f) * formas[j] + f * formas[j + 1]
        guia.append(_cuadro_largo(G, h, k, [0, N - 1], suelto=False, largos=LA + ws * (LB - LA)))
    return guia


def _entra_por_el_chicote(A: PoseVideo, B: PoseVideo) -> float | None:
    """Lo que entra en la gaza nueva de B por el lado del chicote: lo que su cuerda, pasado el
    cruce nuevo, está corrida por el camino de A (de 2 a 12 d después del cruce). None si B no
    suma un solo cruce o si esa cuerda se aparta del camino de A más de GAZA_SIGUE."""
    from scipy.spatial import cKDTree
    h = B.h
    refs_A, refs_B = _referencia(A.X, h), _referencia(B.X, h)
    nuevos = [r for r in refs_B if _buscar(refs_A, r[0], r[1]) is None]
    if len(nuevos) != 1 or len(refs_B) != len(refs_A) + 1:
        return None
    s_hi = max(nuevos[0][0], nuevos[0][1])
    i0, i1 = int(round((s_hi + 2.0) / h)), int(round((s_hi + 12.0) / h))
    if i1 > len(B.X):
        return None
    d, j = cKDTree(A.X).query(B.X[i0:i1])
    if float(np.max(d)) > GAZA_SIGUE:
        return None
    return float(np.median(np.arange(i0, i1) - j)) * h


def _tramo_largo_gaza(A: PoseVideo, B: PoseVideo, por_chicote: bool = False, solido=None,
                      sin_lazo: bool = False, limites: tuple | None = None) -> Tramo | np.ndarray | None:
    """La guía del paso A al B cuando la cuerda que entra por el firme forma una gaza con un cruce
    nuevo, como la gaza pequeña del as de guía (T21c). Un lazo no sale de una cuerda acostada sin
    levantarla: en línea recta, nodo a nodo, el firme se ondulaba y la gaza nacía de un gancho.
    1. La cuerda que entra sale en una bolsa acostada (`_inflar`) junto al cruce, sin cruzarse.
    2. La bolsa se voltea (`_voltear`): el tramo que en B va encima pasa por arriba del otro, como se
       forma un ojo con la mano, y en su cuello queda el cruce.
    3. La bolsa volteada va hasta el lazo de B mientras el firme sigue corriendo y lo agranda.
    Los nodos van cada h a lo largo de esa curva desde un punto fijo del otro lado del cruce, así
    que el firme corre a lo largo de sí mismo; de ahí en adelante cada nodo va de A a B, y un
    ajuste suave deja el primer cuadro en A y el último en B. None si B no suma una sola gaza con
    la cuerda que entra por el firme, si la bolsa no se infla o no queda del lado del lazo, o si la
    guía estira o encoge algún tramo más de GAZA_TRAMOS.

    Con `por_chicote`, la cuerda de la gaza entra por el lado del chicote (`_entra_por_el_chicote`) y
    el firme queda quieto: el paso 2 del tensor, «haz un lazo en el firme». La mano tuerce el lazo
    en su lugar mientras la cola se corre por su camino; es lo mismo con la cuerda al revés. Antes,
    por «punta», la mano enhebraba el chicote por todo el camino nuevo (unos 145 d) y la cuerda
    suelta le caía encima al lazo (8 dic). Con `solido`, None si la guía entra en él.
    Con `sin_lazo`, solo la cuerda del primer cuadro antes de corregirlo hacia A: la forma de B sin el lazo,
    con la bolsa sin inflar y la cuerda puesta cada h desde el otro lado del cruce (`_tramo_largo_gaza_con_arco`);
    sin medir lo que entra. `limites`: otros en vez de GAZA_TRAMOS (`lazos._formar`)."""
    h, N = B.h, len(B.X)
    A0, B0 = A, B
    if por_chicote:
        import dataclasses
        entra = _entra_por_el_chicote(A, B)
        if entra is None and not sin_lazo:
            return None
        A = dataclasses.replace(A, X=A.X[::-1].copy())
        B = dataclasses.replace(B, X=B.X[::-1].copy())
    else:
        entra = A.o - B.o
    if not sin_lazo and entra < BOLSA_MIN:
        return None
    refs_A, refs_B = _referencia(A.X, h), _referencia(B.X, h)
    nuevos = [r for r in refs_B if _buscar(refs_A, r[0], r[1]) is None]
    if len(nuevos) != 1 or len(refs_B) != len(refs_A) + 1:
        return None
    sa, sb, primera_encima = nuevos[0]
    s_lo, s_hi = min(sa, sb), max(sa, sb)
    if s_lo == sb:
        primera_encima = not primera_encima
    ell = s_hi - s_lo
    j_bot = int(math.ceil((s_hi + GAZA_ABAJO) / h - 1e-9))
    s_top, s_m1, s_m2, s_bot = s_lo - GAZA_ARRIBA, s_lo - GAZA_BOCA, s_hi + GAZA_BOCA, j_bot * h
    if (not sin_lazo and abs(ell - entra) > 3.0) or s_top < h or j_bot >= N - 1:
        return None
    if float(np.max(np.linalg.norm(A.X[j_bot:] - B.X[j_bot:], axis=1))) > GAZA_QUIETO:
        return None
    zt = float(np.median(B.X[:, 2]))

    def tramo_B(a, b, paso=0.05):
        return np.array([_en(B.X, h, s) for s in np.append(np.arange(a, b, paso), b)])

    def tangente(s):
        d = _en(B.X, h, s + 0.3)[:2] - _en(B.X, h, s - 0.3)[:2]
        return np.append(d / np.linalg.norm(d), 0.0)

    firme, chicote, lazo_B = tramo_B(s_top, s_m1), tramo_B(s_m2, s_bot), tramo_B(s_m1, s_m2)
    encima_B = tramo_B(0.0, s_top)[:-1]
    z_firme, z_chicote, z_encima = firme[:, 2].copy(), chicote[:, 2].copy(), encima_B[:, 2].copy()
    M1, M2 = firme[-1].copy(), chicote[0].copy()
    boca = float(np.linalg.norm(M2[:2] - M1[:2]))
    base = _hermite(M1, M2, tangente(s_m1) * boca, tangente(s_m2) * boca, 60)
    base[:, 2] = zt
    base = _uniforme(base, 60)
    sobra = GAZA_BOLSA - float(_largos_acum(base)[-1])
    lejos = (B.X[0] - B.X[3]) / np.linalg.norm(B.X[0] - B.X[3])
    bolsas = {}

    def bolsa(u):
        k = round(u, 3)
        if k not in bolsas:
            Y = _inflar(base, u * sobra) if u > 0 else base.copy()
            bolsas[k] = None if Y is None else _uniforme(Y, 240)
        return bolsas[k]

    def fase(t, nombre):
        a, b = GAZA_FASES[nombre]
        return float(_suave5(min(1.0, max(0.0, (t - a) / (b - a)))))

    def curva(t):
        u3 = fase(t, "crecer")
        Y = bolsa(fase(t, "bolsa"))
        if Y is None:
            return None
        Y = _voltear(Y, math.pi * fase(t, "voltear"), zt, primera_encima)
        if u3 > 0:
            Y = (1 - u3) * _uniforme(Y, 400) + u3 * _uniforme(lazo_B, 400)
        fi, ch, en = firme.copy(), chicote.copy(), encima_B.copy()
        fi[:, 2] = (1 - u3) * zt + u3 * z_firme
        ch[:, 2] = (1 - u3) * zt + u3 * z_chicote
        en[:, 2] = (1 - u3) * zt + u3 * z_encima
        Y[0, 2], Y[-1, 2] = fi[-1, 2], ch[0, 2]
        w = float(_suave5(t))
        G = (1 - w) * A.X + w * B.X
        R = np.vstack([en, fi[:-1], Y, ch[1:]])
        R = R + (G[j_bot] - R[-1]) * np.array([1.0, 1.0, 0.0])
        # Su altura llega a la del nodo de más allá a lo largo del tramo del chicote.
        k = len(ch) - 1
        R[-k:, 2] += (G[j_bot, 2] - R[-1, 2]) * np.linspace(0.0, 1.0, k)
        nodos = _desde_punta(np.vstack([R[0] + lejos * (N * h), R]), j_bot + 1, h)
        if nodos is None:
            return None
        G[:j_bot + 1] = nodos
        return G

    if sin_lazo:
        G0 = curva(0.0)
        return None if G0 is None else (G0[::-1].copy() if por_chicote else G0)
    seg = max(ACOMODAR_MIN, GAZA_TIEMPO * entra / VEL_DESLIZAR)
    nf = max(int(round(seg * FPS)), 2)
    G0, G1 = curva(0.0), curva(1.0)
    if G0 is None or G1 is None:
        return None
    # La bolsa queda del lado del lazo y, volteada, gira hacia donde gira el lazo.
    Mm = (M1[:2] + M2[:2]) / 2
    if float((np.mean(bolsa(1.0)[:, :2], axis=0) - Mm) @ (np.mean(lazo_B[:, :2], axis=0) - Mm)) <= 0:
        return None
    if _area(np.vstack([bolsa(1.0), [M1]])) * _area(lazo_B) >= 0:
        return None
    D0, D1 = A.X - G0, B.X - G1
    mov = np.linalg.norm(B.X - A.X, axis=1)
    manos = [0, N - 1]
    borr = []
    for f in range(nf + 1):
        t = f / nf
        G = curva(t)
        if G is None:
            return None
        w = float(_suave5(t))
        env = math.sin(math.pi * w)
        borr.append(_Borrador(G=G + (1 - w) * D0 + w * D1, n=N, manos=manos, hasta=(N - 1) * h, mov=mov,
                              holgura=lambda a, b, env=env: (GAZA_HOLGURA * env, 1.0),
                              exacto=B.X if f == nf else (A.X if f == 0 else None)))
    cruces = _seguir_cruces(borr, h, refs_A, refs_B, True)
    s = np.arange(N) * h
    guia = []
    for f, (b, cr) in enumerate(zip(borr, cruces)):
        G = b.G.copy()
        # La bolsa levantada se cruza con la cuerda vista desde arriba, ya separada: solo suben los
        # cruces que lo piden, con el encima de la altura que tienen, y si están a la misma altura,
        # el del seguimiento (el de B para la gaza, cuyo cruce corre por la cuerda mientras crece).
        subir = []
        for ca, cb, seno, enc, w in cr:
            za, zb = np.interp(ca, s, G[:, 2]), np.interp(cb, s, G[:, 2])
            if abs(za - zb) >= 1.0 + b.holgura(ca, cb)[0]:
                continue
            subir.append((ca, cb, seno, enc if abs(za - zb) < 0.3 else bool(za > zb), w))
        G[:, 2] = np.maximum(G[:, 2], alturas(G, h, subir, b.holgura))
        if b.exacto is not None:
            G = b.exacto.copy()
        tramos = np.linalg.norm(np.diff(G, axis=0), axis=1) / h
        lim = limites or (GAZA_TRAMOS_CHICOTE if por_chicote else GAZA_TRAMOS)
        if tramos.min() < lim[0] or tramos.max() > lim[1]:
            return None
        if por_chicote:
            G = G[::-1].copy()
        if solido is not None and solido.penetracion(G) > 0.0:
            return None
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), manos, suelto=False,
                                  largos=_largos_de(A0, B0, float(_suave5(f / nf)))))
    a2, a3 = (int(round(GAZA_FASES[k][0] * nf)) for k in ("voltear", "crecer"))
    fases = {"bolsa": (0, a2 - 1), "voltear": (a2, a3 - 1), "crecer": (a3, nf)}
    guia += _asentado(A0, B0)
    fases["asentar"] = (nf + 1, len(guia) - 1)
    return Tramo(B.n, "gaza-chicote" if por_chicote else "gaza", A0.X.copy(), B0.X.copy(), guia, fases)


# La gaza que también cambia el arco hasta la cola (no-atan, 21 dic). En el paso 3 del tensor («Haz un lazo del
# otro lado»), la cuerda del lazo nuevo entra por el chicote, como en el paso 2, pero el arco que va del lazo a la
# cola también cambia: el lazo mide 14 d y la cola corre 25. `_tramo_largo_gaza` no lo toma (pasado el cruce, la
# cuerda de B se aparta 5 d del camino de A) y, sin esas condiciones, estiraba un tramo hasta 12 veces su largo: a la
# bolsa entraban nodos que traían el cambio del arco junto a otros que no. Por la punta, la mano enhebraba el chicote
# por todo el camino nuevo y el motor terminaba a 1,12 d, con un cruce al revés (19 fallas). Partida en dos: primero
# el arco se acomoda y la cola corre, sin el lazo (`_tramo_al_reves`, hasta la pose de donde la guía de la gaza saca
# su bolsa, `sin_lazo`); después, la gaza por el chicote de siempre. Sin fallas, a 0,016 d de la pose.
GAZA_CON_ARCO = {("tensor", 3)}   # (nudo, paso)


def _tramo_largo_gaza_con_arco(A: PoseVideo, B: PoseVideo, solido=None) -> Tramo | None:
    """La guía del paso A al B cuando la gaza por el chicote cambia también el arco hasta la cola
    (`GAZA_CON_ARCO`): hasta la cuerda de B sin el lazo y, de ahí, la gaza por el chicote. None si alguna de
    las dos no se puede, o si la primera entra en `solido`."""
    import dataclasses
    sin = _tramo_largo_gaza(A, B, por_chicote=True, solido=solido, sin_lazo=True)
    if sin is None:
        return None
    P = dataclasses.replace(A, X=sin)
    gaza = _tramo_largo_gaza(P, B, por_chicote=True, solido=solido)
    if gaza is None:
        return None
    try:
        arco = _tramo_al_reves(A, P)
    except TrazadoError:
        return None
    i0 = arco.fases["asentar"][0]
    if solido is not None and any(solido.penetracion(c.G) > 0.0 for c in arco.guia[:i0]):
        return None
    fases = {"arco": (0, i0 - 1)}
    fases.update({k: (a + i0, b + i0) for k, (a, b) in gaza.fases.items()})
    return Tramo(B.n, gaza.modo, A.X.copy(), B.X.copy(), arco.guia[:i0] + gaza.guia, fases)


# Las gazas que salen por un lazo (no-atan, 21 dic). En el paso 4 de la silla de bombero («Saca las gazas»), cada
# gaza gana 32 d de cuerda que entra por el firme, y lo de más allá del firme no se mueve. La cuerda que corre por
# su camino (`_corrimiento`) no agranda un lazo: un pedazo de la guía quedaba entre 0,06 y 10 veces su largo, y
# nodo a nodo la guía cerraba triángulos alternados (`nudos.atraviesa.triangulos`): las alturas se apilaban hasta
# 24 d y la cuerda se atravesaba (20 fallas). Pero B es el camino de A con las gazas metidas: cada gaza de B está
# en lugar de un pedazo corto de A (3,6 y 4,4 d), y sus dos bocas no se mueven. Así que la forma de cada gaza crece
# entre sus bocas (de ese pedazo de A a la gaza de B, punto a punto por la fracción de su largo), una después de la
# otra, y la cuerda va cada h desde el final quieto (`_desde_punta`): lo que gana la gaza entra por el firme, y la
# pata de afuera no corre. Sale primero la gaza más cerca del final quieto (en la silla, la izquierda, como dice
# la ficha). Lo que B se aparta del camino de A sin ser gaza (hasta 1,1 d, donde un tramo sube sobre otro) y lo
# que no da el largo de la curva lo corrige el final, como en la guía de la gaza.
# El paso 6 del as de guía español («Sube los lados por los lazos») tiene la misma forma: dos gazas de 33 y 32 d en lugar
# de pedazos de 6 y 5 d; nodo a nodo, la guía cerraba triángulos alternados en 43 cuadros.
# Y el 7 («tira de las dos puntas»), con las dos gazas que ya asoman: la cuerda que corría por su camino enrollaba la
# de la derecha.
SACAR_GAZAS = {("silla-de-bombero", 4), ("as-de-guia-espanol", 6), ("as-de-guia-espanol", 7)}   # (nudo, paso)
SACAR_LEJOS = 0.5       # d: un nodo de B a más de esto del camino de A está fuera de él
SACAR_GAZA = 3.0        # d: lo que tiene que apartarse del camino de A un pedazo de B para ser una gaza
SACAR_JUNTAR = 5.0      # d: dos pedazos de B fuera del camino, más cerca que esto, son la misma gaza
SACAR_MARGEN = 1.5      # d: cada gaza empieza y termina esto antes y después de salirse del camino
SACAR_PUNTOS = 400      # puntos de la forma de cada gaza


def _sacar_gazas(A: PoseVideo, B: PoseVideo) -> list[dict]:
    """Las gazas de B fuera del camino de A, por a0: cada una de g0 a g1 en B, en lugar del pedazo de a0 a a1
    de A (σ)."""
    from scipy.spatial import cKDTree
    h = B.h
    arbol = cKDTree(A.X)
    d, _ = arbol.query(B.X)
    tramos, ini = [], None
    for i, fuera in enumerate(list(d > SACAR_LEJOS) + [False]):
        if fuera and ini is None:
            ini = i
        elif not fuera and ini is not None:
            if tramos and (ini - tramos[-1][1]) * h < SACAR_JUNTAR:
                tramos[-1][1:] = [i - 1, max(tramos[-1][2], float(d[ini:i].max()))]
            else:
                tramos.append([ini, i - 1, float(d[ini:i].max())])
            ini = None
    gazas = []
    for i0, i1, lejos in tramos:
        if lejos < SACAR_GAZA:
            continue
        g0, g1 = i0 * h - SACAR_MARGEN, i1 * h + SACAR_MARGEN
        k0, k1 = (int(arbol.query(_en(B.X, h, g))[1]) for g in (g0, g1))
        gazas.append(dict(g0=g0, g1=g1, a0=k0 * h, a1=k1 * h))
    return sorted(gazas, key=lambda g: g["a0"])


def _sacar_curva(A: PoseVideo, B: PoseVideo, gazas: list[dict], crece: list[float]) -> np.ndarray:
    """El camino de A con cada gaza crecida lo que dice `crece` (0: el pedazo de A; 1: la gaza de B), y el
    depósito que sigue derecho antes del primer nodo."""
    h = B.h

    def pedazo(X, a, b, n=None):
        return np.array([_en(X, h, s) for s in np.linspace(a, b, n or max(int(round((b - a) / (h / 4))), 2))])
    piezas, s = [], 0.0
    for g, c in zip(gazas, crece):
        piezas.append(pedazo(A.X, s, g["a0"]))
        piezas.append((1 - c) * pedazo(A.X, g["a0"], g["a1"], SACAR_PUNTOS)
                      + c * pedazo(B.X, g["g0"], g["g1"], SACAR_PUNTOS))
        s = g["a1"]
    piezas.append(pedazo(A.X, s, (len(A.X) - 1) * h))
    R = np.vstack(piezas)
    lejos = (A.X[0] - A.X[3]) / np.linalg.norm(A.X[0] - A.X[3])
    return np.vstack([R[0] + lejos * (len(A.X) * h), R])


def _tramo_largo_sacar(A: PoseVideo, B: PoseVideo) -> Tramo | None:
    """La guía del paso A al B cuando salen gazas que crecen con la cuerda del firme (`SACAR_GAZAS`). None si B
    no tiene gazas fuera del camino de A, si alguna no está en lugar de un pedazo de A o si no entra cuerda."""
    h, N = B.h, len(B.X)
    gazas = _sacar_gazas(A, B)
    if not gazas or A.o <= B.o or any(g["a1"] <= g["a0"] for g in gazas):
        return None
    k = len(gazas)
    orden = list(range(k))[::-1]          # primero la más cerca del final quieto
    seg = max(ACOMODAR_MIN, GAZA_TIEMPO * (A.o - B.o) / VEL_DESLIZAR)
    nf = max(int(round(seg * FPS)), 2)
    G0 = _desde_punta(_sacar_curva(A, B, gazas, [0.0] * k), N, h)
    G1 = _desde_punta(_sacar_curva(A, B, gazas, [1.0] * k), N, h)
    if G0 is None or G1 is None:
        return None
    D0, D1 = A.X - G0, B.X - G1
    mov = np.linalg.norm(B.X - A.X, axis=1)
    borr = []
    for f in range(nf + 1):
        u = f / nf
        crece = [0.0] * k
        for r, i in enumerate(orden):
            crece[i] = float(_suave5(min(1.0, max(0.0, u * k - r))))
        G = _desde_punta(_sacar_curva(A, B, gazas, crece), N, h)
        if G is None:
            return None
        w = float(_suave5(u))
        env = math.sin(math.pi * w)
        borr.append(_Borrador(G=G + (1 - w) * D0 + w * D1, n=N, manos=[0, N - 1], hasta=(N - 1) * h, mov=mov,
                              holgura=lambda a, b, env=env: (HOLGURA * env, 1.0),
                              exacto=B.X if f == nf else (A.X if f == 0 else None)))
    cruces = _seguir_cruces(borr, h, _referencia(A.X, h), _referencia(B.X, h), True,
                            salto=DESLIZA_SALTO, breves=VUELTA_ROCE)
    guia = []
    for f, (b, cr) in enumerate(zip(borr, cruces)):
        G = b.G.copy()
        G[:, 2] = alturas(G, h, cr, b.holgura)
        if b.exacto is not None:
            G = b.exacto.copy()
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), [0, N - 1], suelto=False,
                                  largos=_largos_de(A, B, float(_suave5(f / nf)))))
    fases = {"sacar": (0, nf)}
    guia += _asentado(A, B)
    fases["asentar"] = (nf + 1, len(guia) - 1)
    return Tramo(B.n, "firme", A.X.copy(), B.X.copy(), guia, fases)


# Los pasos en que un lazo entero da media vuelta, torcido sobre su eje o doblado como una página (nudos/lazos.py),
# con su medida: en «torcer», lo que el cuello va por encima del pie de la U; en las páginas, la x del eje; en los que
# traban una gaza, lo que baja el lazo para salir por debajo de ella; en el que se monta, lo que se hace a un lado (d).
LAZOS = {("silla-de-bombero", 2): ("torcer", 2.0),
         ("silla-de-bombero", 3): ("montar-al-final", 3.0),
         ("silla-de-bombero", 6): ("trabar", 5.8),
         ("silla-de-bombero", 7): ("trabar-al-final", 5.8),
         ("as-de-guia-espanol", 2): ("torcer-un-eje", 0.0),
         ("as-de-guia-espanol", 3): ("por-debajo", 0.0),
         ("as-de-guia-espanol", 4): ("pagina-crece", 0.0),
         ("as-de-guia-espanol", 5): ("pagina", 1.0)}   # (nudo, paso)


# La cuerda que corre por su camino (no-atan, 21 dic). En la mariposa 5, la silla 4, el arnés 4 y el as de
# guía español 7, la cuerda que gana el paso entra por el firme y corre por todo el nudo hasta lo nuevo (de
# 10,6 a 64,8 d), y lo de después queda quieto. Cada nodo en línea recta arrastraba un cruce hasta el lugar de
# otro (en el arnés, el 3 hasta el 5) y `_seguir_cruces` lo daba al revés en los dos pasos, aunque las
# etiquetas de la especificación están en el mismo lugar y con el mismo encima en A y en B.
DESLIZA_TOL = 0.25     # d: hasta aquí, un nodo de B está donde el de A corrido por su camino (o quieto)


def _en_v_largo(X, h, s) -> np.ndarray:
    """`_en_v`, pero antes del primer nodo y después del último sigue derecho por el primer o el último
    tramo, en vez de quedarse en la punta."""
    X = np.asarray(X, float)
    u = np.asarray(s, float) / h
    i = np.clip(np.floor(u).astype(int), 0, len(X) - 2)
    return X[i] + (u - i)[:, None] * (X[i + 1] - X[i])


DESLIZA_TRAMO = 3.0    # d: lo menos que mide un tramo que corre igual (más corto, es un roce en un cruce)
DESLIZA_SALTO = 2.0    # d: lo que puede correrse un cruce de un cuadro al siguiente (`_seguir_cruces`)


def _corrimiento(A: PoseVideo, B: PoseVideo) -> np.ndarray | None:
    """Cuánto corre cada nodo a lo largo de la cuerda del paso A al B, si el paso es así: desde el firme, la
    cuerda de B está donde la de A corrida D = A.o − B.o por su camino; hacia la punta, donde la de A,
    quieta; y en medio, lo nuevo, que puede dejar tramos que corren igual entre una cosa nueva y otra (en la
    silla 4, entre las dos gazas, la mitad de D). Busca los tramos de DESLIZA_TRAMO o más en los que B es A
    corrida lo mismo (de 0 a D, cada h), toma la cadena que cubre más cuerda, de D en el firme a 0 en la
    punta, y entre un tramo y el siguiente pone una rampa. Da lo que corre cada nodo, o None si el paso no
    es así."""
    h, N = B.h, len(B.X)
    D = A.o - B.o
    if D <= h or len(A.X) != N:
        return None
    sig = np.arange(N) * h
    L = (N - 1) * h
    minimo = int(math.ceil(DESLIZA_TRAMO / h))
    ds = np.unique(np.concatenate([np.arange(0.0, D, h), [D]]))
    tramos = []          # (primer nodo, último, lo que corre)
    for d in ds:
        ok = sig + d <= L
        bien = np.zeros(N, bool)
        bien[ok] = np.linalg.norm(B.X[ok] - _en_v(A.X, h, sig[ok] + d), axis=1) <= DESLIZA_TOL
        cambios = np.flatnonzero(np.diff(np.concatenate([[0], bien.astype(int), [0]])))
        for a, b in zip(cambios[::2], cambios[1::2] - 1):
            if b - a + 1 >= minimo:
                tramos.append((int(a), int(b), float(d)))
    if not tramos:
        return None
    tramos.sort()
    # La cadena de tramos sin pisarse, de la que empieza en el nodo 0 con D a la que termina en el último
    # con 0, que cubre más nodos.
    mejor, previo = [None] * len(tramos), [None] * len(tramos)
    for k, (a, b, d) in enumerate(tramos):
        if a == 0 and d == D:
            mejor[k] = b - a + 1
        for j in range(k):
            if mejor[j] is not None and tramos[j][1] < a and mejor[j] + b - a + 1 > (mejor[k] or 0):
                mejor[k], previo[k] = mejor[j] + b - a + 1, j
    finales = [k for k, (a, b, d) in enumerate(tramos) if b == N - 1 and d == 0.0 and mejor[k] is not None]
    if not finales:
        return None
    k = max(finales, key=lambda k: mejor[k])
    xs, ys = [], []
    while k is not None:
        a, b, d = tramos[k]
        xs[:0], ys[:0] = [a * h, b * h], [d, d]
        k = previo[k]
    # Entre un tramo y el siguiente, los cruces que están en A y en B en el mismo lugar (con el mismo
    # encima) dicen qué cuerda de A es cada una de B: corre lo que va del uno al otro. En el arnés 5, lo
    # nuevo es a la vez el lado de la vuelta que se cierra y la gaza que sale hacia el otro lado, y una
    # sola rampa mezclaba la cuerda del uno con la del otro: la gaza se aplastaba hasta un punto.
    tramos_xs = [(xs[i], xs[i + 1]) for i in range(0, len(xs), 2)]
    for sb, d in _anclas_de_cruces(A, B):
        if not any(a - h <= sb <= b + h for a, b in tramos_xs):
            xs.append(sb)
            ys.append(d)
    orden = np.argsort(xs, kind="stable")
    return np.interp(sig, np.asarray(xs)[orden], np.asarray(ys)[orden])


ANCLA_CERCA = 1.0      # d: dos cruces de A y B, vistos desde arriba, a menos de esto son el mismo


def _anclas_de_cruces(A: PoseVideo, B: PoseVideo) -> list[tuple[float, float]]:
    """(σ en B, lo que corre) de cada pasada de los cruces que están en A y en B en el mismo lugar y con el
    mismo encima: la cuerda que en B pasa por ahí es la que pasaba en A, a lo largo de su camino."""
    h = B.h
    sA, sB = np.arange(len(A.X)) * h, np.arange(len(B.X)) * h
    cA, cB = encontrar_cruces(A.X, h), encontrar_cruces(B.X, h)

    def encima(X, s, c):
        return bool(np.interp(c.sa, s, X[:, 2]) > np.interp(c.sb, s, X[:, 2]))
    out = []
    usados = set()
    for b in cB:
        cerca = [(float(np.hypot(a.xy[0] - b.xy[0], a.xy[1] - b.xy[1])), i) for i, a in enumerate(cA)
                 if i not in usados]
        if not cerca:
            continue
        dist, i = min(cerca)
        a = cA[i]
        if dist > ANCLA_CERCA or encima(A.X, sA, a) != encima(B.X, sB, b):
            continue
        usados.add(i)
        out += [(b.sa, a.sa - b.sa), (b.sb, a.sb - b.sb)]
    return out


def _guia_aro(S, Bx, h):
    """La guía de un aro que se forma en el firme (el lado del nodo 0): una función de u, de S (0) a Bx (1).
    Cada tramo gira alrededor de un eje que va de la propia cuerda a la vertical. Así el aro empieza como una
    onda ancha, se vuelve una espiral y se cierra, y la cuerda mide siempre lo mismo: el firme entra a lo largo.
    La espiral sube, y eso vuelve a bajar desde la mitad del aro hacia el nudo: el firme queda en la mesa."""
    dA, dB = np.diff(S, axis=0), np.diff(Bx, axis=0)
    LA, LB = np.linalg.norm(dA, axis=1), np.linalg.norm(dB, axis=1)
    HA, HB = np.linalg.norm(dA[:, :2], axis=1), np.linalg.norm(dB[:, :2], axis=1)
    a, b = (np.unwrap(np.arctan2(d[:, 1], d[:, 0])) for d in (dA, dB))
    f = b - a
    f -= 2 * np.pi * np.round(f[-1] / (2 * np.pi))
    vuelta = 2 * np.pi * np.round(f[0] / (2 * np.pi))
    if vuelta == 0:
        return None
    t0 = np.column_stack([np.cos(a), np.sin(a), np.zeros(len(a))])
    aro = np.flatnonzero((np.abs(f) > np.radians(30)) & (np.abs(f - vuelta) > np.radians(30)))
    i = np.arange(len(f))
    ancho = ARO_BAJA / h
    baja = _suave(np.clip((ancho - np.maximum(aro.mean() - i, i - aro[-1])) / ancho, 0, 1))

    def curva(u):
        """Con el eje que haga entrar el firme lo mismo que en línea recta: con el eje a velocidad pareja, a
        mitad de camino entraba al doble."""
        def cuerda(X):
            return np.linalg.norm((X[0] - X[-1])[:2])
        lo, hi = 0.0, np.pi / 2
        abierta, cerrada = cuerda(espiral(u, lo)), cuerda(espiral(u, hi))
        meta = abierta + u * (cerrada - abierta)
        for _ in range(24):
            r = (lo + hi) / 2
            lo, hi = (r, hi) if cuerda(espiral(u, r)) > meta else (lo, r)
        return espiral(u, lo + u ** 40 * (np.pi / 2 - lo))      # termina justo en el aro acostado

    def espiral(u, r):
        eje = np.cos(r) * t0 + np.sin(r) * np.array([0.0, 0.0, 1.0])
        c, s = np.cos(f)[:, None], np.sin(f)[:, None]
        t = t0 * c + np.cross(eje, t0) * s + eje * np.cos(r) * (1 - c)
        L, H = LA + u * (LB - LA), HA + u * (HB - HA)
        E = t * H[:, None]
        E[:, 2] += (1 - u) * dA[:, 2] + u * dB[:, 2]
        fin = S[-1] + u * (Bx[-1] - S[-1])
        alto = fin[2] - (S[0, 2] + u * (Bx[0, 2] - S[0, 2]))

        def pone(k):
            F = E.copy()
            F[:, 2] -= k * baja * H
            return F * (L / np.linalg.norm(F, axis=1))[:, None]
        lo, hi = -2.0, 2.0
        for _ in range(50):
            k = (lo + hi) / 2
            lo, hi = (k, hi) if pone(k)[:, 2].sum() > alto else (lo, k)
        X = np.vstack([np.zeros(3), np.cumsum(pone(k), axis=0)])
        return X - X[-1] + fin
    return curva


def _tramo_largo_firme(A: PoseVideo, B: PoseVideo, mano: bool = False, asentar: bool = True,
                       vel: float = VEL, deslizar: np.ndarray | None = None) -> Tramo:
    """La guía del paso A al B con largo fijo cuando B sigue igual hacia la punta y la cuerda que
    gana entra por el firme: cada nodo va en línea recta de su lugar en A al de B, con las alturas
    de los cruces y arranque y frenado de quinto grado. Si esa cuerda forma una gaza, como la gaza
    pequeña del as de guía, va antes por `_tramo_largo_gaza`: aquí la gaza se inflaba, el firme se
    ondulaba al correr y la gaza nacía de un gancho (T21c).

    Con `mano`, es un paso «punta» en el que la punta no pasa por ningún cruce nuevo (acercar el
    chicote a la gaza pequeña del as de guía): la mano toma la cuerda a PINZA de la punta y la
    lleva levantada hasta ALTO_MANO a mitad de camino, y lo de detrás baja en DETRAS_MANO. Por el
    aire y con lo de detrás suelto, el chicote se doblaba en un gancho (T21c). Sin `asentar`, no
    lleva el asentado del final (lo sigue otro tramo, como en `_tramo_largo_lazo`), y `vel` es la
    de lo que más se mueve.

    Con `deslizar` (lo que corre cada nodo, de `_corrimiento`), el nodo de σ va en el cuadro u a
    (1 − u)·A(σ + u·d) + u·B(σ − (1 − u)·d): donde la cuerda corre por su camino, la recorre sin
    salirse de él, y donde queda quieta, va en línea recta como siempre."""
    h, N = B.h, len(B.X)
    S, Bx = A.X, B.X
    sig = np.arange(N) * h
    if mano:
        c = int(round(((N - 1) * h - PINZA) / h))
        manos = [0, c - 1, c, c + 1]
        uh = (N - 1) * h - PINZA
        alza = np.where(sig >= uh, 1.0, _suave(1 - (uh - sig) / DETRAS_MANO))
    else:
        manos = [0, N - 1]
        alza = np.zeros(N)
    mov = np.linalg.norm(Bx - S, axis=1)
    medio = mov[np.linalg.norm(Bx - np.array([_en(S, h, s + A.o - B.o) for s in np.arange(N) * h]),
                               axis=1) > 0.25]
    seg = max(ACOMODAR_MIN, float(medio.max()) / vel if len(medio) else 0.0, (A.o - B.o) / VEL_DESLIZAR)
    nf = max(int(round(seg * FPS)), 2)
    refs_A, refs_B = _referencia(S, h), _referencia(Bx, h)
    borr = []
    aro = _guia_aro(S, Bx, h) if B.aro_espiral else None
    for f in range(nf + 1):
        u = float(_suave5(f / nf))
        env = math.sin(math.pi * u)
        if deslizar is None:
            G = S + u * (Bx - S) if aro is None else aro(u)
        else:
            G = ((1 - u) * _en_v_largo(S, h, sig + u * deslizar)
                 + u * _en_v_largo(Bx, h, sig - (1 - u) * deslizar))
        G[:, 2] += ALTO_MANO * env * alza
        borr.append(_Borrador(G=G, n=N, manos=manos, hasta=(N - 1) * h, mov=mov,
                              holgura=lambda a, b, env=env: (HOLGURA * env, 1.0),
                              exacto=Bx if f == nf else (S if f == 0 else None)))
    # Con la cuerda que corre, un cruce de un cuadro es un roce donde nace un par (mariposa 5: con el encima
    # contrario al de su par, las alturas se apilaban hasta 31 d y la cuerda se estiraba un 2,4 %), y un cruce
    # casi paralelo se corre más de un diámetro por cuadro a lo largo de las cuerdas (silla 4): con el salto
    # de siempre, se perdía y volvía a nacer con el encima contrario.
    if deslizar is None:
        cruces = _seguir_cruces(borr, h, refs_A, refs_B, True)
    else:
        cruces = _seguir_cruces(borr, h, refs_A, refs_B, True, salto=DESLIZA_SALTO, breves=VUELTA_ROCE)
    guia = []
    for f, (b, cr) in enumerate(zip(borr, cruces)):
        G = b.G.copy()
        G[:, 2] = alturas(G, h, cr, b.holgura)
        if b.exacto is not None:
            G = b.exacto.copy()
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), manos, suelto=False,
                                  largos=_largos_de(A, B, float(_suave5(f / nf)))))
    fases = {"acomodar": (0, nf)}
    if asentar:
        guia += _asentado(A, B)
        fases["asentar"] = (nf + 1, len(guia) - 1)
    return Tramo(B.n, "mano" if mano else "firme", S.copy(), Bx.copy(), guia, fases)


# ==========================================================================
# Un nudo en medio de la cuerda: el otro extremo también es un firme
# ==========================================================================
# En un nudo con dos firmes (`dos_firmes`), el final de la cuerda no es un chicote: la cuerda que gana un
# paso del lado del final entra por ese firme. `poses_video` le deja la cuerda de más como cola, igual que a
# un chicote, y `animar_largo` llevaba ese extremo por el aire y lo enhebraba: en el paso 3 de la margarita,
# la punta pasaba sobre el seno y se clavaba junto a él, con un lazo de pie de 9 d (Gabriel, 15 dic: «al
# pasar el seno entra muy violento»). Esos pasos van como el paso «firme» del otro lado, con la cuerda al
# revés: la vuelta se hace en su lugar y la cuerda que pide corre desde el final (`_tramo_al_reves`).
# En el paso 6 de la mariposa alpina («Súbelo por debajo») el seno también sale del firme del final; como
# paso «firme» de punta daba un cruce al revés, y al revés la cuerda corre por su camino (21 dic, no-atan).
FIRME_AL_FINAL = {("margarita", 3),   # (nudo, paso): el paso 3 de la margarita, como su paso 5
                  ("mariposa-alpina", 6)}


def _volteada(p: PoseVideo) -> PoseVideo:
    """La pose con la cuerda recorrida al revés: el depósito de firme es la cola, y la cola, el depósito."""
    import dataclasses
    return dataclasses.replace(p, X=p.X[::-1].copy(), o=p.cola, cola=p.o)


def _guia_al_reves(tr: Tramo) -> Tramo:
    """El tramo de una cuerda recorrida al revés, con los nodos en su orden. La curvatura de la memoria
    cambia de signo: es 2 e × f / (|e| |f| + e · f), y al revés e y f se cambian y se invierten."""
    import dataclasses
    N = len(tr.x0)

    def rev(a):
        return None if a is None else np.asarray(a)[::-1].copy()
    guia = [dataclasses.replace(g, G=rev(g.G), k=rev(g.k), manos=np.sort(N - 1 - np.asarray(g.manos, int)),
                                largos=rev(g.largos),
                                curvatura=None if g.curvatura is None else -rev(g.curvatura),
                                viscosidad=rev(g.viscosidad), suelto=rev(g.suelto))
            for g in tr.guia]
    return Tramo(tr.n, tr.modo, rev(tr.x0), rev(tr.B), guia, dict(tr.fases))


def _tramo_al_reves(A: PoseVideo, B: PoseVideo) -> Tramo:
    """El paso de A a B en que la cuerda que gana entra por el final, que es otro firme: el paso
    «firme» (`_tramo_largo_firme`, o con la cuerda que corre si da un cruce al revés) con la cuerda al
    revés."""
    return _guia_al_reves(_tramo_largo_firme_o_corre(_volteada(A), _volteada(B)))


# ==========================================================================
# Doblar la cuerda en tres, en Z (margarita, paso 2)
# ==========================================================================
# De la cuerda estirada a tres tramos juntos y paralelos con un seno en cada punta. Llevando cada nodo
# en línea recta, la guía medía a mitad de camino un 15 % menos que la cuerda, y el motor metía lo que
# sobraba en ondas y en un acordeón de rollitos (Gabriel, 15 dic: «tiene que doblarse como con la
# mano: un seno y luego el otro, sin rollos»). Aquí la mano toma la cuerda donde va la punta del seno
# del final y la lleva a lo largo de la cuerda, hacia el firme del comienzo: la cuerda dobla donde
# empieza a volver (el otro seno, que corre a la mitad de la velocidad de la mano), y lo que sigue a la
# mano corre detrás, a lo largo de sí mismo. Los dos senos tienen la forma de los de la ficha, y nacen
# chicos: crecen mientras la mano se aleja. En cada cuadro, la guía mide lo que la cuerda.
DOBLAR = {("margarita", 2)}   # (nudo, paso)
# Los pasos en que la cola gira entera, como un limpiaparabrisas (`_tramo_largo_barrido`), aunque gire más de
# BARRIDO_MAX. En el paso 2 de la mariposa alpina («Lleva el otro firme hacia el fondo, dale la vuelta… y
# bájalo en diagonal»), la cola de 69 d da casi una vuelta entera; nodo a nodo, con la mano, la guía medía a
# mitad de camino un 36 % menos que la cuerda, y el motor metía lo que sobraba en ondas y en un rollo
# (la previa del 21 dic, no-atan). Girando, la guía mide lo que la cuerda. En el rizo pasaba lo mismo con la punta que
# la mano acuesta (el grupo 4, 24 dic): en el paso 4 la guía medía un 19 % menos, y la cola se ondulaba 1,05 s; en el 2,
# un 3 % menos y ondas bajas. El radio (como BARRIDO_RADIO) dice cuánto tarda: en el rizo 2, lo mismo que antes; con el
# de los demás, la punta, a 29 d, iba al doble.
BARRER = {("mariposa-alpina", 2): BARRIDO_RADIO, ("rizo", 2): 37.0, ("rizo", 4): BARRIDO_RADIO}   # (nudo, paso): radio, en d
# Los pasos «firme» que van con la cuerda que corre por su camino (`_corrimiento`) aunque en línea recta no den
# un cruce al revés: el arnés 5, «pasa la punta del seno por encima del lado izquierdo de la vuelta y sácala», y
# la mariposa 7, «saca la gaza». Nodo a nodo, la gaza que sale se aplastaba hasta un punto al cruzar lo que tiene
# encima o debajo, y el motor terminaba a 6 y a 7 d de la pose.
FIRME_CORRE = {("arnes-de-hombre", 5), ("mariposa-alpina", 7)}   # (nudo, paso)
DOBLAR_VEL = VEL              # d/s: la mano que lleva la punta del seno
DOBLAR_LINEA = 0.12           # d: un nodo a menos de esto de la línea de su tramo, y paralelo, ya es el tramo
DOBLAR_CRECE = 1.6            # los senos llegan a su tamaño cuando la mano lleva esto por lo que miden


def _doblar_senos(B: PoseVideo, e, n_, Q):
    """Los dos senos de la Z de B: (primer nodo, último nodo) de cada uno, de su forma, sin los tramos
    derechos. Un tramo es la línea paralela a `e` a 0, 1 o 2 separaciones de la de arriba; el seno
    del comienzo dobla entre los tramos 0 y 1, y el del final, entre el 1 y el 2."""
    a, b = B.tramo_ficha()
    X = B.X
    xi = (X[:, :2] - Q[:2]) @ e
    off = (X[:, :2] - Q[:2]) @ n_
    T = np.gradient(X[:, :2], axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    # La cuerda se aleja del firme (T · e < 0), vuelve por el tramo del medio (T · e > 0) y se aleja
    # otra vez: la punta de cada seno es lo más lejos (o lo más cerca) del firme en cada vuelta.
    te = T @ e
    i1 = a + int(np.argmax(te[a:b + 1] > 0.5))
    i2 = i1 + int(np.argmax(te[i1:b + 1] < -0.5))
    if not (a < i1 < i2 <= b):
        raise TrazadoError(f"Paso {B.n}: la cuerda no está doblada en Z")
    iF = a + int(np.argmin(xi[a:i1 + 1]))          # la punta del seno del comienzo
    iP = i1 + int(np.argmax(xi[i1:i2 + 1]))        # la del final
    paralelo = np.abs(T @ e) > 0.99
    arriba = float(np.median(off[a:iF]))
    sep = float(np.median(off[iF:iP])) - arriba

    def en_linea(i, k):
        return paralelo[i] and abs(off[i] - arriba - k * sep) < DOBLAR_LINEA

    def extremos(i, k0, k1):
        p = i
        while p > a and not en_linea(p, k0):
            p -= 1
        q = i
        while q < b and not en_linea(q, k1):
            q += 1
        return p, q
    return extremos(iF, 0, 1), extremos(iP, 1, 2), iF, iP, arriba, sep


def _tramo_largo_doblar(A: PoseVideo, B: PoseVideo) -> Tramo:
    """La guía del paso A (la cuerda estirada) al B (la cuerda doblada en Z), con la mano en la punta
    del seno del final (ver arriba)."""
    h, N = B.h, len(B.X)
    sig = np.arange(N) * h
    # El marco: e, a lo largo de la cuerda estirada hacia el firme del comienzo; n_, hacia donde quedan
    # los tramos que vuelven. Q, donde está en A la punta del seno del final.
    d = A.X[0, :2] - A.X[-1, :2]
    e = d / np.linalg.norm(d)
    n_ = np.array([-e[1], e[0]])
    a, b = B.tramo_ficha()
    if float(np.median((B.X[a:b + 1, :2] - A.X[a:b + 1, :2]) @ n_)) < 0:
        n_ = -n_
    (pF, qF), (pH, qH), iF, iP, _, sep = _doblar_senos(B, e, n_, A.X[0])
    Q = A.X[iP].copy()
    # La forma de cada seno, desde donde deja su primer tramo, y lo que mide.
    DF = B.X[pF:qF + 1, :2] - B.X[pF, :2]
    DH = B.X[pH:qH + 1, :2] - B.X[pH, :2]
    LF, LH = (qF - pF) * h, (qH - pH) * h
    aH = (iP - pH) * h                        # de donde empieza el seno del final a su punta
    dxF = float(DF[-1] @ e)                   # lo que corre el seno del comienzo a lo largo de e
    dxH = float(DH[-1] @ e)
    K = aH + LF - dxF                         # ver abajo: σ_f = σ_P − (ξ + λ K) / 2
    Kmedio = aH + LF + dxF                    # el tramo del medio mide (ξ − λ Kmedio) / 2
    # Hasta dónde va la mano: donde el primer tramo termina como en B.
    xi1 = 2 * (iP * h - pF * h) - K
    z0 = float(A.X[iP, 2])

    def forma(D, u, L, lam):
        """El punto a u (0 a λL) de la forma D, achicada a λ."""
        if lam <= 1e-9:
            return np.zeros((len(np.atleast_1d(u)), 2))
        uu = np.clip(np.atleast_1d(u) / lam, 0.0, L)
        k = uu / h
        i0 = np.minimum(np.floor(k).astype(int), len(D) - 2)
        f = (k - i0)[:, None]
        return lam * (D[i0] * (1 - f) + D[i0 + 1] * f)

    def cuadro(xi):
        lam = float(_suave(min(1.0, xi / (DOBLAR_CRECE * max(Kmedio, 1e-9)))))
        s_f = iP * h - (xi + lam * K) / 2           # donde el primer tramo deja de estar quieto
        xi_f = iP * h - s_f
        G = A.X.copy()
        quieto = sig <= s_f
        pos = np.zeros((N, 2))
        # El seno del comienzo.
        P0 = Q[:2] + xi_f * e
        u = sig - s_f
        m = ~quieto & (u <= lam * LF)
        pos[m] = P0 + forma(DF, u[m], LF, lam)
        # El tramo del medio, desde donde termina el seno.
        xi_m0 = xi_f + lam * dxF
        Lm = max(0.0, (xi - lam * Kmedio) / 2)
        u2 = u - lam * LF
        m2 = ~quieto & (u2 > 0) & (u2 <= Lm)
        pos[m2] = Q[:2] + (xi_m0 + u2[m2])[:, None] * e + lam * sep * n_
        # El seno del final, con la mano en su punta.
        P2 = Q[:2] + (xi_m0 + Lm) * e + lam * sep * n_
        u3 = u2 - Lm
        m3 = ~quieto & (u3 > 0) & (u3 <= lam * LH)
        pos[m3] = P2 + forma(DH, u3[m3], LH, lam)
        # Lo que sigue a la mano, por la línea del tercer tramo.
        P3 = P2 + lam * DH[-1]
        u4 = u3 - lam * LH
        m4 = ~quieto & (u4 > 0)
        pos[m4] = P3 - u4[m4][:, None] * e
        G[~quieto, :2] = pos[~quieto]
        G[~quieto, 2] = z0
        return G
    U = _recorrido_largo(0.0, xi1, lambda u: DOBLAR_VEL)
    F = len(U) - 1
    C = [cuadro(float(x)) for x in U]
    # Lo que la Z no da: lo de A se va al empezar y lo de B llega al terminar.
    dA, dB = A.X - C[0], B.X - C[-1]
    nC = max(1, int(round(CORRIGE * F)))
    manos = [0, iP - 1, iP, iP + 1, N - 1]
    guia = []
    for f, G in enumerate(C):
        wa = float(_suave5(1.0 - f / nC)) if f < nC else 0.0
        wb = float(_suave5((f - (F - nC)) / nC)) if f > F - nC else 0.0
        G = G + wa * dA + wb * dB
        if f == 0:
            G = A.X.copy()
        elif f == F:
            G = B.X.copy()
        guia.append(_cuadro_largo(G, h, np.full(N, RESORTE), manos, suelto=False,
                                  largos=_largos_de(A, B, f / max(F, 1))))
    fases = {"doblar": (0, F)}
    guia += _asentado(A, B)
    fases["asentar"] = (F + 1, len(guia) - 1)
    tr = Tramo(B.n, "doblar", A.X.copy(), B.X.copy(), guia, fases)
    tr.doblar = dict(iF=iF, iP=iP, senos=((pF, qF), (pH, qH)), mano=xi1, sep=sep, corrige_A=float(np.abs(dA).max()),
                     corrige_B=float(np.abs(dB).max()))
    return tr


CRUCE_SEPARACION = 1.0   # d: lo menos que hay de cuerda entre las dos pasadas de un cruce


def _sin_cruces_pegados(cruces, alturas):
    """Sin los cruces cuyas dos pasadas están a menos de CRUCE_SEPARACION de cuerda: una de 1 d de
    grueso no se cruza consigo misma tan cerca. Donde cuelga casi vertical, desde arriba sus
    segmentos miden 0,02 d y un temblor cruzaba dos a 0,2 d de cuerda (el fugitivo 4, 10 dic)."""
    ok = [abs(c.sb - c.sa) >= CRUCE_SEPARACION for c in cruces]
    return ([c for c, k in zip(cruces, ok) if k],
            None if alturas is None else [a for a, k in zip(alturas, ok) if k])


def _huella_guia(tr) -> str:
    """La huella de lo que el motor ata en un tramo: de dónde parte la cuerda, cada cuadro de la guía y
    sus fases. Dos tramos con la misma huella dan los mismos cuadros (`seguir` no tiene azar)."""
    import hashlib
    import pickle
    h = hashlib.sha256(np.ascontiguousarray(np.asarray(tr.x0, float)).tobytes())
    h.update(pickle.dumps(sorted(tr.fases.items()), protocol=5))
    for g in tr.guia:
        h.update(pickle.dumps(g, protocol=5))
    return h.hexdigest()


# La gaza del seno, sin esquinas, en el tramo hasta una posición intermedia (el ocho doble 4, 21 dic). La gota de la
# punta pasa de la gaza chica del paso 3 a la grande de la intermedia, y mezclada iba cuadrada por el aire, salía de la
# vuelta como un rombo, y el motor le sumaba quiebres. Se alisa donde va suelta: por el aire, hasta la mitad, y desde
# que ya salió. La entrada por la vuelta no se toca: alisada también ahí, el seno se enredaba (19 fallas).
GAZA_LISA = 1.5        # d: lo que se suavizan, a lo largo de la gaza, los ángulos de su cuerda
GAZA_CUADROS = 3.0     # cuadros: y, ya afuera, sus lugares en el tiempo (la punta del firme iba y venía 1,9 d)
GAZA_AIRE = 0.5        # del aire: hasta aquí se alisa
GAZA_SALE = 0.55       # del enhebrado: desde aquí la gaza ya está afuera
GAZA_LENTO = 1.8       # y se abre así de más despacio: de golpe, el motor se quedaba atrás y la quebraba
FIRME_SUELTO = 0.03    # y mientras se abre, los resortes del firme derecho van a esto, con su punta suelta: el motor lleva
                       # la gaza un poco más corta que la guía, y lo que sobraba arrugaba el firme y el cuello
GAZA_DOBLA = 75.0      # °: si junto al cuello una pata dobla más que esto en 1 d, se alisa desde después (la rizaba)


def _gaza_del_seno(G, h: float):
    """(i, j, ancho): la gaza de la punta del seno, de un nodo del cuello al otro, y lo más que se abre; None si no
    hay dos patas que vayan juntas y al revés."""
    from scipy.spatial import cKDTree
    T = np.gradient(G, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    pares = cKDTree(G).query_pairs(1.35, output_type="ndarray")
    largo = (pares[:, 1] - pares[:, 0]) * h
    pares = pares[(largo > 5.0) & (largo < 60.0)]
    pares = pares[(T[pares[:, 0]] * T[pares[:, 1]]).sum(1) < -0.8]
    if not len(pares):
        return None
    i, j = pares[np.argmin(pares[:, 1] - pares[:, 0])]
    m = (j - i) // 2
    return int(i), int(j), float(np.linalg.norm(G[i:i + m] - G[j:j - m:-1], axis=1).max())


def _gaza_lisa(G, h: float) -> np.ndarray:
    """G con la gaza del seno sin esquinas: los ángulos de su cuerda, vista desde arriba, suavizados a lo largo. Cada
    tramo mide lo mismo, y lo que no cierra se reparte. Una gaza cerrada (de menos de 2 d) no cambia."""
    from scipy.ndimage import gaussian_filter1d
    g = _gaza_del_seno(G, h)
    if g is None:
        return G
    i, j, ancho = g
    fuerza = float(np.clip((ancho - 2.0) / 1.5, 0.0, 1.0))
    if fuerza <= 0.0:
        return G
    k = int(round(2.0 / h))
    a, b = max(i - k, 0), min(j + k, len(G) - 1)
    d = np.diff(G[a:b + 1, :2], axis=0)
    th = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    m, u = len(th), int(round(1.0 / h))
    fino = gaussian_filter1d(th, 0.6 / h, mode="nearest")       # sin los dientes finos de la guía
    gira = np.degrees(np.abs(fino[u:] - fino[:-u])) > GAZA_DOBLA
    izq, der = np.flatnonzero(gira[:3 * k]), np.flatnonzero(gira[max(len(gira) - 3 * k, 0):])
    a0 = int(izq[-1]) + u if len(izq) else 0
    b0 = max(len(gira) - 3 * k, 0) + int(der[0]) if len(der) else m - 1
    if b0 - a0 < 4 * k:
        return G
    s = th.copy()
    s[a0:b0 + 1] = gaussian_filter1d(th[a0:b0 + 1], GAZA_LISA / h, mode="nearest")
    q = np.arange(m)
    th = th + fuerza * np.clip(np.minimum(q - a0, b0 - q) / k, 0.0, 1.0) * (s - th)
    P = np.vstack([G[a, :2], G[a, :2] + np.cumsum(np.linalg.norm(d, axis=1)[:, None]
                                                  * np.column_stack([np.cos(th), np.sin(th)]), axis=0)])
    H = G.copy()
    H[a:b + 1, :2] = P - np.linspace(0, 1, len(P))[:, None] * (P[-1] - G[b, :2])
    return H


def _seno_sin_esquinas(tr: Tramo, h: float) -> Tramo:
    """La guía del seno `tr` con la gaza lisa por el aire y desde que sale de la vuelta, donde además se abre más
    despacio. Los demás cuadros son los mismos."""
    import dataclasses
    from scipy.ndimage import gaussian_filter1d
    n_aire, F = tr.fases["aire"][1], tr.fases["enhebrar"][1]
    f = np.arange(F + 1.0)

    def rampa(x, x0, x1):
        u = np.clip((x - x0) / (x1 - x0), 0.0, 1.0)
        return u * u * (3 - 2 * u)
    sale = n_aire + GAZA_SALE * (F - n_aire)
    aire = rampa(f, 0, 15) * (1 - rampa(f, GAZA_AIRE * n_aire, GAZA_AIRE * n_aire + 30))
    fuera = rampa(f, sale, sale + 20) * (1 - rampa(f, F - 15, F))
    peso = np.maximum(aire, fuera)
    L = np.array([c.G + w * (_gaza_lisa(c.G, h) - c.G) if w > 0 else c.G for c, w in zip(tr.guia[:F + 1], peso)])
    L = L + fuera[:, None, None] * (gaussian_filter1d(L, GAZA_CUADROS, axis=0, mode="nearest") - L)
    guia = [_cuadro_largo(G, h, c.k, c.manos, suelto=False, largos=c.largos) if w > 0 and 0 < q < F else c
            for q, (G, c, w) in enumerate(zip(L, tr.guia, peso))]
    # Desde que sale, el tiempo corre 1/GAZA_LENTO, y el cambio se reparte en 20 cuadros.
    f0 = int(round(sale))
    x, nueva = float(f0), [guia[f0]]
    while x < F:
        x = min(x + 1.0 - (1.0 - 1.0 / GAZA_LENTO) * float(rampa(np.array(len(nueva) / 20.0), 0.0, 1.0)), F)
        i = min(int(x), F - 1)
        y, c, d = x - i, guia[i], guia[i + 1]
        nueva.append(c if y == 0.0 else d if y == 1.0 else
                     _cuadro_largo((1 - y) * c.G + y * d.G, h, (1 - y) * c.k + y * d.k, c.manos, suelto=False,
                                   largos=(1 - y) * c.largos + y * d.largos))
    # El firme, suelto mientras la gaza se abre; se suelta y se vuelve a sujetar de a poco (30 cuadros).
    n, G = len(nueva), nueva[0].G
    u = (G[10] - G[0]) / np.linalg.norm(G[10] - G[0])
    lado = np.linalg.norm((G - G[0]) - np.outer((G - G[0]) @ u, u), axis=1)
    recto = int(0.9 * np.argmax(lado > 0.5))
    for q in range(1, n - 1):
        afloja = float(rampa(np.array(float(q)), 0, 30) * (1 - rampa(np.array(float(q)), n - 31, n - 1)))
        k = nueva[q].k.copy()
        k[:recto] *= 1.0 - (1.0 - FIRME_SUELTO) * afloja
        manos = [m for m in nueva[q].manos if m != 0 or afloja < 0.05]
        nueva[q] = dataclasses.replace(nueva[q], k=k, manos=np.asarray(manos, int))
    guia = guia[:f0] + nueva
    mas = len(guia) - 1 - F
    fases = {k: (a if a <= f0 else a + mas, b + mas if b >= F else b) for k, (a, b) in tr.fases.items()}
    return dataclasses.replace(tr, guia=guia + tr.guia[F + 1:], fases=fases)


def _tramo_por_intermedia(A: PoseVideo, B: PoseVideo, solido=None, vuelta: bool = False) -> Tramo:
    """La guía del paso A al B por su posición intermedia (`video.intermedias`), en un solo tramo: hasta ella,
    con la guía que le toca y lo último corriendo por su camino (`_corre_al_final`), y de ella a B, «cerrar»,
    con la cuerda que corre entre los cruces, que son los mismos (`_corrimiento_rehace`). En el ocho doble 4,
    el seno pasa por la vuelta todavía abierta, y la vuelta se cierra alrededor de él; de una vez, pasaba por
    una vuelta que se cerraba a la vez, y el motor no lo dejaba (20 fallas)."""
    import dataclasses
    M = B.intermedia
    ida, _ = _tramo_atado(A, dataclasses.replace(M, corre=True), solido, vuelta)
    if ida.modo == "seno":
        ida = _seno_sin_esquinas(ida, B.h)
    d = _corrimiento_rehace(M, B)
    cierre = _tramo_largo_firme_o_corre(M, B) if d is None else _tramo_largo_firme(M, B, deslizar=d)
    n = len(ida.guia)
    fases = {k: v for k, v in ida.fases.items() if k != "asentar"}
    ultima = max(fases, key=lambda k: fases[k][1])
    fases[ultima] = (fases[ultima][0], n - 1)       # lo que se asienta en la intermedia es parte de llegar a ella
    fases.update({"cerrar" if k == "acomodar" else k: (a + n, b + n) for k, (a, b) in cierre.fases.items()})
    return Tramo(B.n, ida.modo, A.X.copy(), B.X.copy(), ida.guia + cierre.guia, fases)


def _tramo_atado(A: PoseVideo, B: PoseVideo, solido=None, vuelta: bool = False) -> tuple[Tramo, bool]:
    """La guía del paso de A a B con largo fijo, la que elige `animar_largo`, y si la mano tira de
    la cola por `_tramo_largo_punta` (entonces, si la cuerda se estira, se repite con TIRAR_LENTO).
    También la de la cuerda que se mueve en un nudo de dos cuerdas (`dos_cuerdas.animar_cuerdas`)."""
    from .anfitrion import Barril, Tablon
    # Sobre el tablón (la eslinga de andamio), la guía va en su mapa, para que ninguna recta lo
    # atraviese (T21e, nudos/guia_mapa.py). En el barril, cada paso tiene la suya (nudos/barril.py).
    # Si la punta no pasa por ningún cruce nuevo, la mano la lleva y todo va guiado nodo a nodo;
    # con un anfitrión no, que la recta lo atravesaría.
    # Si el firme forma una gaza, se forma volteando una bolsa (sin un anfitrión, que la bolsa no
    # conoce); si no, lo que cambia va guiado nodo a nodo.
    tira = False
    lazo = None
    if B.lazo is not None and B.sin_u is None:
        from .lazos import tramo as tramo_de_lazo
        lazo = tramo_de_lazo(A, B)
    if B.sin_u is not None:
        import dataclasses
        tr, tira = _tramo_atado(A, dataclasses.replace(B, X=B.sin_u, sin_u=None), solido, vuelta)
        cola = _acostar_u(B)
        if cola is None:
            raise TrazadoError(f"Paso {B.n}: la cola no se puede acostar en U al final.")
        n = tr.fases["asentar"][0]
        fin = _asentado(A, B)
        tr.guia = tr.guia[:n] + cola + fin
        tr.fases.update(acostar=(n - 1, n + len(cola) - 1), asentar=(n + len(cola), n + len(cola) + len(fin) - 1))
        tr.B = B.X.copy()
    elif lazo is not None:
        tr = lazo
    elif B.intermedia is not None:
        tr = _tramo_por_intermedia(A, B, solido, vuelta)
    elif B.apretar is not None:
        tr = _tramo_apretar(A, B)
    elif isinstance(solido, Barril):
        from .barril import tramo as tramo_barril
        tr = tramo_barril(A, B, solido)
    elif B.doblar:
        tr = _tramo_largo_doblar(A, B)
    elif B.al_final:
        tr = _tramo_al_reves(A, B)
    elif B.barre and (barrido := _tramo_largo_barrido(A, B, maximo=2 * math.pi, radio=B.barre)) is not None:
        tr = barrido
    elif isinstance(solido, Tablon):
        from .guia_mapa import tramo as tramo_mapa
        tr = tramo_mapa(A, B, solido)
    elif B.modo == "punta" and (B.enhebra or solido is not None):
        tr = ((vuelta and _tramo_largo_vuelta(A, B, solido))
              or (B.gaza_arco and _tramo_largo_gaza_con_arco(A, B, solido))
              or _tramo_largo_gaza(A, B, por_chicote=True, solido=solido)
              or _tramo_largo_meter(A, B, solido)
              or _tramo_largo_enhebrar(A, B, solido))
        tira = tr.modo in ("punta", "cinta", "lazo")
    else:
        libre = B.modo == "firme" and solido is None
        tr = ((B.saca and _tramo_largo_sacar(A, B))
              or (libre and ((vuelta and _tramo_largo_vuelta(A, B)) or _tramo_largo_seno(A, B)
                          or _tramo_largo_gaza(A, B)))
              or (B.modo == "firme" and _tramo_largo_seno_poste(A, B, solido))
              or _tramo_largo_firme_o_corre(A, B, mano=B.modo == "punta", corre=B.corre))
    return tr, tira


def _tramo_largo_firme_o_corre(A: PoseVideo, B: PoseVideo, mano: bool = False, corre: bool = False) -> Tramo:
    """`_tramo_largo_firme` y, solo si da un cruce al revés en los dos pasos (o con `corre`, `FIRME_CORRE`) y
    la cuerda corre por su camino (`_corrimiento`), la misma guía con la cuerda que corre: los pasos que
    ataban no cambian."""
    if corre:
        d = _corrimiento(A, B)
        if d is not None:
            return _tramo_largo_firme(A, B, mano=mano, deslizar=d)
    try:
        return _tramo_largo_firme(A, B, mano=mano)
    except TrazadoError:
        d = _corrimiento(A, B)
        if d is None:
            raise
        return _tramo_largo_firme(A, B, mano=mano, deslizar=d)


def animar_largo(A: PoseVideo, B: PoseVideo, solido=None, buscar=None,
                 vuelta: bool = False) -> Animado:
    """El tramo de la pose A a la B con largo fijo (T21): la guía, los cuadros del motor, el
    acercamiento final a la pose exacta y la comprobación de todos los cuadros: nada a menos de
    dmin ni atravesándose, la cantidad de nodos fija, el largo a ±0,5 % y, en un nudo libre, la
    secuencia declarada del tramo de la ficha al terminar: desde arriba o, con `buscar` (la primera
    función de `_mapa_pose`), en el mapa del anfitrión. Con `vuelta`, una vuelta que pasa sobre la
    punta de un seno va por `_tramo_largo_vuelta` (solo en los nudos de VUELTA_NUDOS), y un seno
    del firme que se forma sobre el poste, por `_tramo_largo_seno_poste`. Un lazo en el firme con
    la cuerda que entra por el chicote va por `_tramo_largo_gaza` con `por_chicote`, y la punta de
    un lazo que entra en otro, con un anfitrión, por `_tramo_largo_meter`. Si al tirar de la cola
    la cuerda se estira más del ±0,5 %, se repite con el final de tirar más lento (TIRAR_LENTO)."""
    import time

    from .cruces import secuencia_obtenida
    from .fisica.atar import comprobar, recta, seguir
    t0 = time.time()
    tr, tira = _tramo_atado(A, B, solido, vuelta)
    nominal = (len(B.X) - 1) * B.h
    limite = ACERCA_HASTA if B.acerca else LIMITE_FIN

    # Lo ya atado en este paso, por la huella de su guía: un reintento con la misma guía da lo mismo, y no
    # se vuelve a atar (con la mano por lo bajo, `tirante` no cambia la guía de `lento`: la media llave 2 y
    # el tensor 5 ataban dos veces lo mismo, 14 dic).
    hechos = {}

    def atar(tr):
        clave = _huella_guia(tr)
        if clave in hechos:
            guia, c, fases = hechos[clave]
            tr.guia = list(guia)
            return c, dict(fases)
        fases = dict(tr.fases)
        if B.acomoda and "asentar" in fases:
            # Desde donde el motor dejó la cuerda (`_acomodar`), siguiendo con su estado, como al asentar más.
            i0 = fases["asentar"][0]
            c = seguir(tr.x0, tr.guia[:i0], solido)
            tr.guia = tr.guia[:i0] + _acomodar(c.X[-1], A, B, solido) + tr.guia[i0:]
            c = seguir(tr.x0, tr.guia, solido, desde=c)
            fases["asentar"] = (i0, len(tr.guia) - 1)
        else:
            c = seguir(tr.x0, tr.guia, solido)
        for mas_s in ASENTAR_MAS:
            if np.max(np.linalg.norm(c.X[-1] - B.X, axis=1)) <= limite or "asentar" not in fases:
                break
            # Sigue desde donde quedó el motor, con su estado entero: es lo mismo que atar otra vez la guía
            # alargada (la cuerda sigue sin un tirón en el cuadro donde se juntan), sin repetir lo hecho.
            mas = [tr.guia[-1]] * max(1, int(round(mas_s * FPS)))
            tr.guia = tr.guia + mas
            c = seguir(tr.x0, tr.guia, solido, desde=c)
            fases["asentar"] = (fases["asentar"][0], len(tr.guia) - 1)
        if getattr(c, "estado", None) is not None:
            c.estado = None       # de aquí no se sigue: no se guarda el contacto de cada intento
        hechos[clave] = (list(tr.guia), c, dict(fases))
        return c, fases

    def reintentar(tr):
        """Un reintento con `atar`, o (None, None) si el motor no lo puede seguir (la cuerda llega a una
        energía que no es finita y `seguir` se cae): queda el intento anterior. En el fugitivo 2 y la
        liberación rápida 4 con la cola en U (18 dic), el primer intento ataba y un reintento botaba el paso."""
        try:
            return atar(tr)
        except ValueError:
            return None, None

    def estira(c):
        return max(abs(float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) / nominal - 1)
                   for y in c.X)

    def rebota(tr, c):
        """Lo más que la punta del motor se aparta de la de la guía."""
        n = min(len(tr.guia), len(c.X))
        return max(float(np.linalg.norm(tr.guia[f].G[-1] - c.X[f][-1])) for f in range(n))

    # Desde dónde se mide si el motor lanza la cuerda suelta: al tirar o, en RECOGER_ENHEBRAR, al enhebrar
    # (en RECOGER_AIRE, desde el aire).
    desde = "aire" if B.recoge_aire else "enhebrar" if B.recoge_antes else "tirar"

    def subidas(tr, c):
        """Por cuadro, desde `desde` hasta terminar de tirar: (el cuadro, lo más que sube un nodo
        suelto, sin resorte en la guía, por encima de donde estaba al empezar y de donde queda al
        terminar, y lo más alto que va lo suelto)."""
        if "tirar" not in tr.fases or desde not in tr.fases:
            return []
        i0, i1 = tr.fases[desde][0], tr.fases["tirar"][1]
        i1 = min(i1, len(tr.guia) - 1, len(c.X) - 1)
        tope = np.maximum(c.X[i0][:, 2], c.X[i1][:, 2])
        out = []
        for f in range(i0, i1 + 1):
            k = getattr(tr.guia[f], "k", None)
            libre = None if k is None else np.asarray(k) <= 0.0
            if libre is not None and libre.any():
                z = c.X[f][libre, 2]
                out.append((f, float(np.max(z - tope[libre])), float(np.max(z))))
        return out

    def lanza(tr, c):
        return max((s for _, s, _ in subidas(tr, c)), default=0.0)

    def recoge(tr, c):
        """Desde dónde se guía el lazo: el cuadro, antes de que el motor lo lance más alto, en que lo
        suelto va más bajo (en el paso 2 del ballestrinque doble, el lazo todavía caía del aire al
        empezar a tirar), y la cuerda del motor en él. En el fugitivo 2 (`RECOGER_ENHEBRAR`), uno del
        enhebrar."""
        S = subidas(tr, c)
        pico = max(range(len(S)), key=lambda i: S[i][1])
        if B.recoge_aire:
            f = S[_desde_el_valle([z for _, _, z in S[:pico + 1]], RECOGER_SUBIDO)][0]
        else:
            f = min(S[:pico + 1], key=lambda x: x[2])[0]
        return f, c.X[f].copy()

    c, fases = atar(tr)
    usado = {}
    # Si al tirar la cuerda se estiró, se repite con el final de tirar más lento (TIRAR_LENTO).
    if tira and estira(c) > 0.005:
        tr2 = _tramo_largo_enhebrar(A, B, solido, lento=TIRAR_LENTO)
        c2, fases2 = reintentar(tr2)
        if c2 is not None and estira(c2) < estira(c):
            tr, c, fases, usado = tr2, c2, fases2, {"lento": TIRAR_LENTO}
    # Si todavía se estira y la mano lleva la punta por el aire, se repite con la mano que no se
    # aleja del nudo (`_al_alcance` con `tirante`): en el paso 2 del ballestrinque doble, la cola
    # sale del poste por su borde y sigue derecho en la mesa; la mano la llevaba hacia fuera, el roce
    # con el poste no la dejaba correr y la cuerda se estiraba un 1,4 %. Solo entonces: los pasos que
    # atan no cambian.
    if tira and tr.modo in ("punta", "cinta") and estira(c) > 0.005:
        tr3 = _tramo_largo_enhebrar(A, B, solido, lento=TIRAR_LENTO, tirante=True)
        c3, fases3 = reintentar(tr3)
        if c3 is not None and estira(c3) < estira(c):
            tr, c, fases, usado = tr3, c3, fases3, {"lento": TIRAR_LENTO, "tirante": True}
    # Si la punta del motor se aparta de la guía más de REBOTE, con un anfitrión, se repite con la
    # mano `suave`: en el paso 5 del ballestrinque doble, la guía bajaba la mano por el costado del
    # palo y volvía a subir; el motor no la seguía (hasta 2,3 d), la punta resbalaba por encima y
    # volvía, y se veía rebotar contra el palo (Gabriel, 9 dic). Solo entonces: los pasos que siguen
    # su guía no cambian.
    if tira and solido is not None and tr.modo in ("punta", "cinta") and rebota(tr, c) > REBOTE:
        tr4 = _tramo_largo_enhebrar(A, B, solido, suave=True, **usado)
        c4, fases4 = reintentar(tr4)
        if c4 is not None and rebota(tr4, c4) < rebota(tr, c) and estira(c4) <= max(estira(c), 0.005):
            tr, c, fases, usado = tr4, c4, fases4, {**usado, "suave": True}
    # Si al tirar, sobre el palo acostado, el motor lanza por el aire la cuerda que todavía no pasó, se
    # repite con ella guiada desde que va más baja (`recoger`): en el paso 2 del ballestrinque doble, el
    # lazo saltaba encima del palo y volvía a caer (Gabriel, 9 dic). Hasta ahí, la guía y el motor son
    # los mismos del intento anterior. Solo entonces, y solo con el palo: los pasos que no la lanzan no
    # cambian, ni el paso 3 del nudo aguja (sobre el destorcedor, aprobado, la cola sube 3,2 d). Sin palo, solo
    # en RECOGER_SIN_PALO.
    from .anfitrion import Poste
    if tira and tr.modo == "punta" and (isinstance(solido, Poste) or B.recoge_sin_palo) and lanza(tr, c) > LANZA:
        tr5 = _tramo_largo_enhebrar(A, B, solido, recoger=recoge(tr, c), **usado)
        c5, fases5 = reintentar(tr5)
        # Y solo si llega a la pose: en el paso 3 del tensor, el lazo guiado terminaba a 1,1 d de ella,
        # con un cruce al revés.
        llega = c5 is not None and float(np.max(np.linalg.norm(c5.X[-1] - B.X, axis=1))) <= LIMITE_FIN
        if llega and lanza(tr5, c5) < lanza(tr, c) and estira(c5) <= max(estira(c), 0.005):
            tr, c, fases = tr5, c5, fases5
    # Si en el apretado de la ficha (`aprieta_como_ficha`) un nodo salta más de SALTO, se repite firme
    # (`_tramo_apretar`): en el tensor con el remate por debajo, las vueltas al firme saltaban 0,36 d en
    # el primer cuadro, sueltas de su pose porque el resorte se aflojaba. Solo entonces: la presilla no cambia.
    # También si el nudo se queda sin apretar: el remate del tensor ajustable, que dobla cerrado, paraba a 1,6 d de
    # las vueltas y llegaba a ellas de un salto, en los últimos 9 cuadros (22 dic).
    from .fisica.atar import SALTO, saltos
    lejos = lambda k: float(np.max(np.linalg.norm(k.X[-1] - B.X, axis=1)))
    salta = B.apretar is not None and max(saltos(c.X), default=0.0) > SALTO
    if salta or (B.apretar is not None and lejos(c) > LIMITE_FIN):
        tr7 = _tramo_apretar(A, B, firme=True)
        c7, fases7 = reintentar(tr7)
        if c7 is not None and (max(saltos(c7.X), default=0.0) < max(saltos(c.X), default=0.0) if salta
                               else lejos(c7) < lejos(c) and max(saltos(c7.X), default=0.0) <= SALTO):
            tr, c, fases = tr7, c7, fases7
    # Si al asentarse la cuerda no llega a la pose, se repite con el asentado firme (`_asentado`):
    # en el paso 4 del tensor ajustable con el remate por debajo (16 dic), las vueltas al firme se
    # corren 0,6 d de la pausa 3 a la 4; vistas desde arriba doblan cerrado, el resorte quedaba en
    # 0,84 de 50 y la cuerda paraba a 0,49 d de la pose. Solo entonces: los pasos que llegan no cambian. Y
    # solo cerca (ASENTAR_FIRME_HASTA): más lejos, es otra cosa la que falla, y repetir el paso entero no
    # la arregla (la media llave 2 con la cola en U quedaba a 5,9 d y se ataba dos veces, en 7 horas).
    lejos_fin = float(np.max(np.linalg.norm(c.X[-1] - B.X, axis=1)))
    if "asentar" in tr.fases and limite < lejos_fin <= ASENTAR_FIRME_HASTA:
        i0 = tr.fases["asentar"][0]
        tr6 = Tramo(tr.n, tr.modo, tr.x0, tr.B, tr.guia[:i0] + _asentado(A, B, firme=True),
                    dict(tr.fases), tr.visible)
        tr6.fases["asentar"] = (i0, len(tr6.guia) - 1)
        c6, fases6 = reintentar(tr6)
        if c6 is not None and float(np.max(np.linalg.norm(c6.X[-1] - B.X, axis=1))) < float(np.max(np.linalg.norm(c.X[-1] - B.X, axis=1))):
            tr, c, fases = tr6, c6, fases6
    fallas = []
    medidas = {"cuadros_guia": len(tr.guia), "esperas": c.esperas, "newton": c.newton,
               "segundos_seguir": round(time.time() - t0, 1)}
    x = c.X[-1]
    d = float(np.max(np.linalg.norm(x - B.X, axis=1)))
    medidas["distancia_final"] = round(d, 4)
    if d > limite:
        fallas.append(f"Paso {B.n}: al final la cuerda queda a {d:.2f} d de la pose; el máximo es "
                      f"{limite}.")
    if B.esperada is not None:
        a, b = B.tramo_ficha()
        xs = x[a:b + 1]
        cruces, alturas = (encontrar_cruces(xs, B.h), None) if buscar is None else buscar(xs)
        cruces, alturas = _sin_cruces_pegados(cruces, alturas)
        obtenida = secuencia_obtenida(xs, B.h, cruces, alturas)
        if list(obtenida) != list(B.esperada):
            fallas.append(f"Paso {B.n}: al terminar de atarlo, la secuencia es {' '.join(obtenida)} "
                          f"y la declarada, {' '.join(B.esperada)}.")
    n_motor = len(c.X)
    nf = max(1, int(round((B.acerca or ACERCAR_FIN) * FPS)))
    X = list(c.X) + ([x + (B.X - x) * float(_suave5(i / nf)) for i in range(1, nf + 1)] if B.acerca else recta(x, B.X, nf))
    fallas += [f"Paso {B.n}: {f}" for f in comprobar(X, solido, medio=c.medio)]
    if any(len(y) != len(B.X) for y in X):
        fallas.append(f"Paso {B.n}: la cuerda cambia de cantidad de nodos.")
    largos = np.array([float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) for y in X]) / nominal
    medidas["largo"] = (round(float(largos.min()), 4), round(float(largos.max()), 4))
    if largos.min() < 0.995 or largos.max() > 1.005:
        fallas.append(f"Paso {B.n}: el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} "
                      "del nominal; el máximo es ±0,5 %.")
    fases["acercar"] = (n_motor, len(X) - 1)
    medidas["segundos_motor"] = round(time.time() - t0, 1)
    return Animado(B.n, tr.modo, X, {}, {}, fases, fallas, medidas)


def _desde_el_valle(z, subido: float) -> int:
    """De lo más alto de la cuerda suelta en cada cuadro hasta el pico (el último), el primer cuadro en
    que ya subió `subido` desde el valle de justo antes del pico (`RECOGER_AIRE`)."""
    v = len(z) - 1
    while v > 0 and z[v - 1] <= z[v]:
        v -= 1
    return next((i for i in range(v, len(z)) if z[i] >= z[v] + subido), len(z) - 1)


def _solido_libre(spec, n: int):
    if spec.anfitrion is None:
        return None
    if spec.anfitrion.tipo == "barril":
        from .barril import Ligero
        return Ligero(spec.anfitrion)
    from .libre import _en_la_mesa
    return _en_la_mesa(spec.anfitrion, n).get("anfitrion")


def _animar_largo_paso(spec, A: PoseVideo, B: PoseVideo) -> Animado:
    import dataclasses
    mapa = _mapa_pose(spec, B)
    if (spec.slug, B.n) in AIRE_ARCO:
        B = dataclasses.replace(B, arco=True)
    if (spec.slug, B.n) in AIRE_ABIERTO and B.apretar is None:      # el apretado lleva el número del último paso
        B = dataclasses.replace(B, abierto=AIRE_ABIERTO[spec.slug, B.n])
    if (spec.slug, B.n) in AIRE_PEGADO:
        import dataclasses
        B = dataclasses.replace(B, pegado=True)
    if (spec.slug, B.n) in RECOGER_ENHEBRAR:
        B = dataclasses.replace(B, recoge_antes=True, recoge_aire=(spec.slug, B.n) in RECOGER_AIRE)
    if (spec.slug, B.n) in RECOGER_SIN_PALO and B.apretar is None:      # el apretado lleva el número del último paso
        B = dataclasses.replace(B, recoge_sin_palo=True)
    if (spec.slug, B.n) in COLA_U_DOBLA:
        B = dataclasses.replace(B, dobla_u=True)
    if (spec.slug, B.n) in ACOMODA:
        B = dataclasses.replace(B, acomoda=ACOMODA[spec.slug, B.n])
    if (spec.slug, B.n) in ACERCA and B.apretar is None:      # el apretado lleva el número del último paso
        B = dataclasses.replace(B, acerca=ACERCA[spec.slug, B.n])
    if (spec.slug, B.n) in LAZO_GIRA:
        B = dataclasses.replace(B, lazo_gira=True)
    if (spec.slug, B.n) in ARO_ESPIRAL:
        B = dataclasses.replace(B, aro_espiral=True)
    if (spec.slug, B.n) in ENHEBRA_SEGUIDO:
        B = dataclasses.replace(B, seguido=True)
    if (spec.slug, B.n) in DOBLAR:
        B = dataclasses.replace(B, doblar=True)
    if (spec.slug, B.n) in BARRER:
        B = dataclasses.replace(B, barre=BARRER[spec.slug, B.n])
    if (spec.slug, B.n) in FIRME_AL_FINAL:
        B = dataclasses.replace(B, al_final=True)
    if (spec.slug, B.n) in FIRME_CORRE:
        B = dataclasses.replace(B, corre=True)
    if (spec.slug, B.n) in GAZA_CON_ARCO:
        B = dataclasses.replace(B, gaza_arco=True)
    if (spec.slug, B.n) in SACAR_GAZAS:
        B = dataclasses.replace(B, saca=True)
    if (spec.slug, B.n) in LAZOS:
        B = dataclasses.replace(B, lazo=LAZOS[(spec.slug, B.n)])
    return animar_largo(A, B, _solido_libre(spec, B.n), None if mapa is None else mapa[0],
                        vuelta=spec.slug in VUELTA_NUDOS)


# ==========================================================================
# Las plantillas con largo fijo: la cuerda sale de la mano (T21d)
# ==========================================================================
# En un amarre, la cuerda pasa por debajo de un palo que descansa sobre ella en la mesa, y ahí solo
# cabe la punta: una madeja en la mano no pasa, ni lo que saliera del cuadro por la mano (en las
# vueltas del amarre cuadrado, seis veces, con 2,8 a 3,3 m por atar). Gabriel eligió, el 27 nov, que
# la cuerda salga de la mano: la mano lleva lo que falta sin que se vea, y la cuerda nueva sale de ella
# mientras rodea los palos y queda quieta donde la dibuja el paso, como un cable que se tiende desde
# un carrete. La cuerda del video tiene siempre los mismos nodos, y lo que todavía está en la mano
# espera, sin dibujarse y sin chocar, en el lugar donde va a quedar: nada salta al aparecer, el largo
# de toda la cuerda no cambia y la trenza y el resaltado van pegados a ella. Cada pausa muestra la
# ficha hasta el hito y COLA_MANO de cola en la mano, por el camino del paso siguiente, así que nada
# se recoge ni se acomoda.
UNION_HITO = 12.0      # d: en la pausa, esto antes del hito la ficha pasa al camino del paso siguiente,
UNION_LARGO = 10.0     # en esto. Junto al hito, la ficha dobla hacia lo que cae a la mesa (hasta 1 d y
                       # 39° de diferencia con el paso siguiente), y lo atado se corre a lo largo de la
                       # cuerda de un paso al siguiente (en el amarre, hasta 0,7 d en los 40 d antes del
                       # hito). Con 2,5 d, los tramos de la unión quedaban de 0,8 a 1,2·h
UNION_DIFIERE = 1.0    # d: si el paso siguiente mueve más que esto lo que se ve en la unión, no hay unión
                       # (`_poses_plantilla_rehace`)
VEL_PLANTILLA = 5.0    # d/s: la mano, en los primeros LENTO_PLANTILLA d de cada paso y al llegar
LENTO_PLANTILLA = 6.0  # d
VEL_REHACER = 2.5      # d/s: lo más que se mueve en promedio lo que ya se veía, si el paso lo rehace
                       # (`_tramo_plantilla_rehace`): en el paso 5 del adujado, a 5 un nodo saltaba
                       # 0,24 d de un cuadro al siguiente, y a 2,5, 0,08
VEL_REPETIR = 20.0     # d/s: lo demás de un paso (T21: en vez de la cámara rápida de T18)
VEL_SERIE = 30.0       # d/s: lo demás de un paso que repite el anterior (`hasta: vueltas`, `ahorcados`)
A_LATERAL = 200.0      # d/s²: en una curva, la mano va despacio para no pasar de esto (un brinco: 360)
A_LARGO = 35.0         # d/s²: los cambios de rapidez de la mano (una frenada en seco: 50)


def _en_v(X, h, s) -> np.ndarray:
    """`_en` para varios s a la vez."""
    X = np.asarray(X, float)
    u = np.clip(np.asarray(s, float) / h, 0.0, len(X) - 1)
    i = np.minimum(np.floor(u).astype(int), len(X) - 2)
    return X[i] + (u - i)[:, None] * (X[i + 1] - X[i])


def visibles(visible, h: float, N: int) -> int:
    """Cuántos nodos se ven con la cuerda hasta σ = `visible` (todos sin él)."""
    if visible is None:
        return N
    return min(N, int(math.floor(float(visible) / h + 1e-9)) + 1)


def cuerda_visible(X, h: float, visible) -> tuple[np.ndarray, np.ndarray]:
    """Lo que se ve de la cuerda X (N, 3) hasta σ = `visible`, donde sale de la mano (T21d), y el σ
    de cada punto: los nodos hasta ahí y la punta, entre el último y el siguiente. Si la punta queda
    a menos de 0,3·h del último nodo, lo reemplaza: un tramo tan corto doblaría la malla. Sin
    `visible`, toda la cuerda; y en un anillo (`guia_tramos.visible_de`), todos los nodos: ahí la corta el dibujo
    (`dos_cuerdas_dibujo.piezas`), que pone el pescador doble."""
    X = np.asarray(X, float)
    N = len(X)
    if visible is None or np.ndim(visible):
        return X, np.arange(N) * h
    vis = float(visible)
    n = visibles(vis, h, N)
    s = np.arange(n) * h
    if n >= N or vis - s[-1] <= 1e-6:
        return X[:n], s
    # La punta va por una curva suave (de Catmull-Rom) entre los nodos de alrededor: en línea
    # recta, doblaba de golpe en cada nodo, y en una curva rápida temblaba.
    t = (vis - s[-1]) / h
    a, b = X[max(n - 2, 0)], X[min(n + 1, N - 1)]
    p0, p1 = X[n - 1], X[n]
    p = 0.5 * ((2 * p0) + (-a + p1) * t + (2 * a - 5 * p0 + 4 * p1 - b) * t * t
               + (-a + 3 * p0 - 3 * p1 + b) * t ** 3)
    if vis - s[-1] < 0.3 * h and n >= 2:
        return np.vstack([X[:n - 1], p]), np.append(s[:-1], vis)
    return np.vstack([X[:n], p]), np.append(s, vis)


def _serie(spec, n: int) -> bool:
    """En una plantilla, si el paso n repite el anterior (`vueltas`, `ahorcados`), como en
    `video._es_serie`."""
    if spec.plantilla is None or n > len(spec.pasos):
        return False
    hasta = spec.pasos[n - 1].hasta or ""
    return "-" not in hasta and hasta not in ("inicio", "cierre")


def poses_plantilla(modelo) -> list[PoseVideo]:
    """Las poses de los pasos de una plantilla en el video con largo fijo (T21d). La cuerda es la
    del último paso (en el amarre cuadrado, 462,5 d y 2314 nodos), en su grilla, y σ va desde el
    nodo 0. En la pausa de cada paso se ve la ficha hasta el hito y COLA_MANO de cola en la mano por
    el camino del paso siguiente; desde UNION_HITO d antes del hito, la ficha pasa a ese camino (la
    cola va tensa, y la ficha dobla ahí hacia lo que cae a la mesa). El último paso se ve entero. Lo que todavía está en la mano (después de `visible`)
    espera donde lo va a dejar el paso que lo tiende: lo que no se ve de una pose es lo mismo que en
    la siguiente."""
    P = _sin_corte(modelo)
    K = len(P)
    h = float(P[-1].h)
    Xf = [np.asarray(r.puntos, float) for r in P]
    hf = [float(r.h) for r in P]
    N = len(Xf[-1])
    L = (N - 1) * h
    sig = np.arange(N) * h
    hitos = [float(r.resaltado[1]) if r.resaltado and k < K - 1 else L for k, r in enumerate(P)]
    vis = [min(L, hitos[k] + COLA_MANO) if k < K - 1 else L for k in range(K)]
    if any(not hitos[k] < vis[k] <= hitos[k + 1] - UNION_HITO for k in range(K - 1)):
        # Un paso que no tiende cuerda nueva desde la mano: lo hace otra cuenta, y los nudos en que
        # cada paso avanza siguen como siempre.
        return _poses_plantilla_rehace(P, _aprieta(modelo), _recoge(modelo), _recoge(modelo, REHACE_CORRE),
                                       _recoge(modelo, REHACE_DOBLA), _sigue(modelo, P),
                                       _recoge(modelo, REHACE_DESLIZA))
    VIS = []
    for k in range(K):
        s = sig[:visibles(vis[k], h, N)]
        X = _en_v(Xf[k], hf[k], s)
        if k < K - 1:
            a = hitos[k] - UNION_HITO
            w = _suave5((s - a) / UNION_LARGO)
            X = X + w[:, None] * (_en_v(Xf[k + 1], hf[k + 1], s) - X)
            # Lo que queda de diferencia, repartido igual a lo largo de la curva mezclada: la trenza
            # no se aprieta ni se estira en un lugar.
            i0 = max(1, visibles(a - 0.5, h, N) - 1)
            i1 = min(len(X) - 2, visibles(a + UNION_LARGO + 0.5, h, N))
            X[i0:i1 + 1] = _uniforme(X[i0:i1 + 1], i1 - i0 + 1)
        VIS.append(X)
    out = []
    for k, r in enumerate(P):
        X = np.empty((N, 3))
        X[:len(VIS[k])] = VIS[k]
        for k2 in range(k + 1, K):
            X[len(VIS[k2 - 1]):len(VIS[k2])] = VIS[k2][len(VIS[k2 - 1]):]
        res = (float(r.resaltado[0]), float(r.resaltado[1])) if r.resaltado else None
        X[:len(VIS[k])] = _despegar(X[:len(VIS[k])], h)
        out.append(PoseVideo(r.n, X, h, 0.0, hitos[k], vis[k] - hitos[k], Xf[k], hf[k], res, r.esperada,
                             "mano", visible=vis[k]))
    return out


DESPEGAR_A = 0.97      # d: un par de la pose a menos de dmin se separa hasta esto
DESPEGAR_ANCHO = 1.0   # d: y lo que se mueve se reparte así a lo largo de la cuerda, para no doblarla


def _despegar(X, h: float, vueltas: int = 100) -> np.ndarray:
    """X con los pares a menos de DMIN separados hasta DESPEGAR_A. El motor no puede partir de dos
    tramos a menos de dmin ni llegar a ellos: en la pose 3 del amarre diagonal quedaban dos a 0,941 d
    (10 dic), y el paso 3 terminaba a 0,939 y el 4 no podía empezar. Se mueven solo los nodos de
    cerca del par, unos 0,015 d, sin cambiar el largo. Sin pares tan cerca, X no cambia."""
    from scipy.spatial import cKDTree
    from .fisica.contacto import DMIN, VECINOS
    X = np.asarray(X, float)
    s = np.arange(len(X)) * h
    for _ in range(vueltas):
        pares = cKDTree(X).query_pairs(DMIN, output_type="ndarray")
        pares = pares[np.abs(pares[:, 0] - pares[:, 1]) * h > VECINOS] if len(pares) else pares
        if not len(pares):
            return X
        if _ == 0:
            X = X.copy()
        # Cada nodo, el promedio de lo que le piden los pares de cerca por el peso del más cercano: un
        # par solo se mueve lo justo, y dos tramos paralelos no suman lo de todos sus pares.
        suma, pesos, mayor = np.zeros_like(X), np.zeros(len(X)), np.zeros(len(X))
        for i, j in pares:
            u = X[i] - X[j]
            d = float(np.linalg.norm(u))
            u = u / max(d, 1e-9) * (DESPEGAR_A - d) / 2
            for k, signo in ((i, 1.0), (j, -1.0)):
                w = np.exp(-((s - s[k]) / DESPEGAR_ANCHO) ** 2 / 2)
                suma += w[:, None] * signo * u
                pesos += w
                mayor = np.maximum(mayor, w)
        X += suma / np.maximum(pesos, 1e-12)[:, None] * mayor[:, None]
    return X


def _recta_desde(X, h: float, n: int) -> np.ndarray:
    """n puntos cada h en línea recta después del último de X, en la dirección de su último tramo
    vista desde arriba (a la misma altura): la cuerda que la mano sostiene tensa. Siguiendo la
    pendiente de la punta, la del paso 5 del adujado bajaba a la mesa y quedaba a 0,77 d de ella."""
    d = X[-1] - X[-2]
    d[2] = 0.0
    d = d / max(float(np.linalg.norm(d)), 1e-12)
    return X[-1] + h * np.arange(1, n + 1)[:, None] * d


def _aprieta(modelo):
    """La plantilla, si el último paso de `modelo` aprieta quitando cuerda y lo que sobra sale por el
    firme (`plantillas.puno_apretar.APRIETA`: el puño de mono; Gabriel, 9 dic, «Por el firme»); si no,
    None."""
    from .plantillas.puno_apretar import APRIETA
    pl = getattr(modelo.spec, "plantilla", None)
    hito = APRIETA.get(getattr(pl, "tipo", None))
    pasos = getattr(modelo.spec, "pasos", None)
    if hito is None or not pasos or not modelo.pasos:
        return None
    return pl if pasos[modelo.pasos[-1].n - 1].hasta == hito else None


# Los pasos de una plantilla que rehacen lo que ya se veía por otro camino, por su hito: la mano recoge
# la cuerda y la vuelve a tender (`_tramo_plantilla_recoge`). El paso 6 del adujado («por-encima») tiene
# la guía desde el 10 dic y ata sin fallas con el motor desde el 21 dic (no-atan).
RECOGE: dict = {"adujado": ("por-encima",)}

# Los pasos de una plantilla que rehacen lo que ya se veía con la cuerda que corre por su camino, por su
# hito (`_tramo_plantilla_rehace`). En el paso 3 del adujado («vuelta-1»), la aduja se aprieta y cada seno
# pide más cuerda, que corre desde la mano por debajo del extremo: nodo a nodo, la punta que lleva la mano
# pasaba a través del extremo y dos senos se atravesaban (a 0,04 d), y el motor la hacía saltar 0,67 d.
REHACE_CORRE: dict = {"adujado": ("vuelta-1",)}

# Los pasos de una plantilla en que lo que ya se ve se dobla hacia atrás, por su hito (`_doblez`). En el
# paso 3 del refuerzo de cabo («seno»), el extremo corto, que sale por la punta del cabo, se dobla hacia
# atrás sobre las vueltas: nodo a nodo, pasaba por dentro del cabo y de las vueltas (a 0,014 d de ellas),
# y el motor llegaba al tope de 150 min sin salida.
REHACE_DOBLA: dict = {"refuerzo-de-cabo": ("seno",)}

# Los pasos de una plantilla en que lo que ya se ve corre por su camino mientras se traslada, por su hito
# (`_deslizado`). En el paso 4 del puño de mono («vuelta-3-1»), el puño sube 2,5 d y toda la cuerda corre 4,25 d
# por las vueltas: nodo a nodo, a mitad de camino la guía medía un 7 % menos (22 d) y el motor arrugaba toda la
# cuerda (la gestora, 22 dic). En el paso 2 faltan 1,6 d, no se ve, y sigue como estaba. No va en
# REHACE_CORRE: entre vueltas paralelas, sus anclas emparejan los cruces de una vuelta con los de otra.
REHACE_DESLIZA: dict = {"puno-de-mono": ("vuelta-3-1",)}


def _recoge(modelo, tabla: dict | None = None) -> set:
    """Los números de los pasos de `modelo` que van con `_tramo_plantilla_recoge` (`RECOGE`), o los que
    dice otra tabla por hito, como `REHACE_CORRE`."""
    pl = getattr(modelo.spec, "plantilla", None)
    hitos = (RECOGE if tabla is None else tabla).get(getattr(pl, "tipo", None), ())
    pasos = getattr(modelo.spec, "pasos", None)
    if not hitos or not pasos:
        return set()
    return {r.n for r in modelo.pasos if pasos[r.n - 1].hasta in hitos}


# Las plantillas cuyo último paso corta las puntas, y el hito de ese paso: el atado termina en el paso
# de antes (Gabriel, 9 dic: «Sí, en el 6»). El video lo muestra con un corte de toma, quieto y ya cortado
# (nudos/cortado.py).
CORTA = {"refuerzo-de-cabo": "cortar"}


def _sin_corte(modelo) -> list:
    """Los pasos de `modelo` que se atan: todos, salvo el último si corta las puntas (`CORTA`).
    Con la cuerda de largo fijo, el video no sabe cortar: en el refuerzo de cabo, la del paso 7 es
    24,7 d más corta que lo que ya se vio en el 5."""
    pl = getattr(modelo.spec, "plantilla", None)
    hito = CORTA.get(getattr(pl, "tipo", None))
    pasos = getattr(modelo.spec, "pasos", None)
    if hito is None or not pasos or len(modelo.pasos) < 2 or pasos[modelo.pasos[-1].n - 1].hasta != hito:
        return list(modelo.pasos)
    return list(modelo.pasos[:-1])


def _poses_plantilla_rehace(P, aprieta=None, recoge=(), corre=(), dobla=(), sigue=None,
                            desliza=()) -> list[PoseVideo]:
    """`poses_plantilla` cuando algún paso no tiende cuerda nueva desde la mano (el atado de los 33,
    8 dic): rehace lo que ya está (en el adujado, el seno que pasa por encima de la punta y el
    chicote que se tira), lo hace con el comienzo de la cuerda (en el refuerzo de cabo, el seno con
    el extremo corto, que pide 16,4 d más por ahí) o tiende menos que la cola en la mano y la unión.
    Lo que entra por el comienzo (`alinear`, «firme») espera derecho antes de él desde el paso 1,
    como el depósito de un nudo libre. Lo que se ve llega hasta lo más lejos que llegó un hito y
    COLA_MANO más, salvo antes de un paso que no avanza lo bastante (`rehace`): ahí, hasta el hito, sin
    unión con el paso que sigue, y lo que la mano todavía lleva sigue derecho; al atarlo, lo que se ve y lo que está en la mano van de una pose a la otra
    (`_tramo_plantilla`). Si la cuerda queda más corta que lo que ya se vio (apretar quitando cuerda,
    cortar las puntas), TrazadoError: con la cuerda de largo fijo, el video no lo sabe hacer. Salvo
    con `aprieta` (la plantilla, `_aprieta`): el último paso aprieta quitando cuerda, la cuerda del
    video es la más larga de las fichas, y lo que sobra al apretar sale por el firme, que sigue derecho
    antes del de la ficha (el puño de mono, de 479,8 a 398,7 d: el firme se alarga 81,1 d). Con `sigue`
    (`_sigue`: el refuerzo de cabo), la cuerda lleva COLA_SIGUE de más, acostada después de la punta, y el
    último paso no termina en la pose de la ficha: pasa por ella y sigue apretando (`_pose_que_sigue`)."""
    K = len(P)
    h = float(P[-1].h)
    Xf = [np.asarray(r.puntos, float) for r in P]
    hf = [float(r.h) for r in P]
    Lf = [(len(x) - 1) * hk for x, hk in zip(Xf, hf)]
    N = len(Xf[-1])
    if aprieta is not None:
        N = max(N, int(round(max(Lf) / h)) + 1)
    if sigue is not None:
        N += int(round(COLA_SIGUE / h))
    L = (N - 1) * h
    sig = np.arange(N) * h
    # Solo un paso que trabaja con el comienzo (lo resaltado empieza en él) toma cuerda por ahí: en el
    # adujado y el puño, `alinear` decía «firme» en pasos que trabajan en la punta.
    gan = [0.0]
    for k in range(1, K):
        modo, _ = alinear(Xf[k - 1], Xf[k], 0)
        comienzo = bool(P[k].resaltado) and float(P[k].resaltado[0]) <= hf[k]
        gan.append(gan[-1] + (Lf[k] - Lf[k - 1] if modo == "firme" and comienzo else 0.0))
    o = [gan[-1] - g for g in gan]
    if aprieta is not None:
        o[-1] = L - Lf[-1]
    hitos = [o[k] + (float(r.resaltado[1]) if r.resaltado and k < K - 1 else Lf[k]) for k, r in enumerate(P)]
    frente = list(np.maximum.accumulate(hitos))
    for k in range(K - 1):
        if frente[k] > L - h:
            raise TrazadoError(f"Paso {P[k + 1].n}: la cuerda queda {frente[k] - L:.1f} d más corta que lo "
                               "que ya se vio (aprieta quitando cuerda o corta), y con la cuerda de largo "
                               "fijo el video no lo sabe hacer")
    vis = [min(L, frente[k] + COLA_MANO) for k in range(K - 1)] + [L]

    def cuerda(k, s):
        X = _en_v(Xf[k], hf[k], s - o[k])
        antes = s < o[k] - 1e-9
        if antes.any():
            X[antes] = _deposito(Xf[k], hf[k], o[k], N, h)[:int(antes.sum())]
        mas = s > o[k] + Lf[k] + 1e-9
        if mas.any():
            X[mas] = _recta_desde(X[~mas], h, int(mas.sum()))
        return X

    def igual(k):
        """Si el paso k deja como estaba lo que se ve en la unión del anterior: en el paso 3 del adujado
        (juntar la aduja), toda la cuerda cambia de lugar, y la unión doblaba la del paso 2 hacia ella
        (tramos de 0,85 a 1,15·h, y dos tramos uno sobre otro)."""
        s = sig[(sig >= hitos[k - 1] - UNION_HITO - UNION_LARGO) & (sig <= hitos[k - 1])]
        return not len(s) or float(np.max(np.linalg.norm(cuerda(k, s) - cuerda(k - 1, s), axis=1))) <= UNION_DIFIERE

    avanza = [True] + [hitos[k - 1] < vis[k - 1] <= hitos[k] - UNION_HITO and abs(o[k] - o[k - 1]) < 1e-9
                       and igual(k) for k in range(1, K)]
    # Antes de un paso que rehace, la mano no muestra cola: la que se veía se movía con lo que se
    # rehace (en el adujado, 13 d al juntar la aduja), y se soltaba de golpe (un nodo saltaba 0,6 d).
    # La tiende después, por el camino del paso.
    vis = [frente[k] if k < K - 1 and not avanza[k + 1] else vis[k] for k in range(K)]
    VIS = []
    for k in range(K):
        s = sig[:visibles(vis[k], h, N)]
        X = cuerda(k, s)
        if k < K - 1 and avanza[k + 1]:
            a = hitos[k] - UNION_HITO
            w = _suave5((s - a) / UNION_LARGO)
            X = X + w[:, None] * (cuerda(k + 1, s) - X)
            i0 = max(1, visibles(a - 0.5, h, N) - 1)
            i1 = min(len(X) - 2, visibles(a + UNION_LARGO + 0.5, h, N))
            X[i0:i1 + 1] = _uniforme(X[i0:i1 + 1], i1 - i0 + 1)
        VIS.append(X)
    out = []
    for k, r in enumerate(P):
        X = np.empty((N, 3))
        n = len(VIS[k])
        X[:n] = VIS[k]
        for k2 in range(k + 1, K):
            if not avanza[k2]:
                break
            X[n:len(VIS[k2])] = VIS[k2][n:]
            n = max(n, len(VIS[k2]))
        if n < N:
            X[n:] = _recta_desde(X[:n], h, N - n)
        res = (o[k] + float(r.resaltado[0]), o[k] + float(r.resaltado[1])) if r.resaltado else None
        p = PoseVideo(r.n, X, h, o[k], frente[k] - o[k] if k < K - 1 else Lf[k], vis[k] - frente[k] if k < K - 1
                      else 0.0, Xf[k], hf[k], res, r.esperada, "mano", visible=vis[k])
        p.rehace = not avanza[k]
        if aprieta is not None and k == K - 1:
            p.aprieta = aprieta
        p.recoge = p.rehace and r.n in recoge
        p.corre = p.rehace and r.n in corre
        p.dobla_atras = p.rehace and r.n in dobla
        p.desliza = p.rehace and r.n in desliza
        out.append(p)
    if sigue is not None:
        out[-1].cola = L - o[-1] - Lf[-1]
        out[-1] = _pose_que_sigue(out[-1], *sigue)
    return out


# El último paso que sigue apretando después de la pose de la ficha (no-atan, 21 dic). El refuerzo de cabo
# terminaba en la del paso 6, con la curva del seno afuera y las vueltas separadas, y Gabriel pidió «que quede más
# apretado» (21 dic, y «A»: que la curva entre bajo las vueltas). Es solo del video: la ficha no cambia.
COLA_SIGUE = 12.0      # d: el chicote de más que lleva el video, que entra al apretar (14 d, con lo que suben las vueltas)
SIGUE_ESTADOS = 60     # los estados a medio apretar que se trazan
SIGUE_SUAVE = 1.5      # estados: lo que se suaviza de uno a otro (al pasar la curva bajo una vuelta, la vuelta sube)
VEL_SIGUE = 5.0        # d/s: lo que más se mueve la cuerda al seguir apretando


def _sigue(modelo, P):
    """(plantilla, sólido) si el último paso del video de `modelo` (P[-1]) sigue apretando después de la pose de
    la ficha (`plantillas.refuerzo_apretar.SIGUE`), o None."""
    from .plantillas.refuerzo_apretar import SIGUE
    pl = getattr(modelo.spec, "plantilla", None)
    hito = SIGUE.get(getattr(pl, "tipo", None))
    pasos = getattr(modelo.spec, "pasos", None)
    if hito is None or not pasos or getattr(pasos[P[-1].n - 1], "hasta", None) != hito:
        return None
    return pl, de_plantilla(modelo.spec, P[-1].n)[0]


def _pose_que_sigue(M: PoseVideo, plantilla, cabo) -> PoseVideo:
    """La pose M de la ficha, apretada (`plantillas.refuerzo_apretar.apretando`): la primera vuelta no se corre, y
    cada nodo va cada h desde ella, así que lo que sale por el extremo corto y lo que entra del chicote corren por
    su camino. Lleva los estados por los que pasa (`sigue`) y a M como `intermedia`."""
    import dataclasses
    from scipy.ndimage import gaussian_filter1d
    from .plantillas.refuerzo_apretar import apretando
    h, N, K = M.h, len(M.X), SIGUE_ESTADOS
    P0, s0 = apretando(plantilla, cabo, 0.0)
    k = int(np.argmin(np.linalg.norm(M.X - _en_curva(P0, [s0])[0], axis=1)))
    sig = (np.arange(N) - k) * h
    E = np.empty((K + 1, N, 3))
    for i in range(K + 1):
        P, s0 = apretando(plantilla, cabo, i / K)
        L = float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1)))
        x = s0 + sig
        antes, despues = x < 0.0, x > L
        E[i, antes] = _derecho_antes(P, h, x[antes])
        E[i, ~antes] = _en_curva(P, x[~antes])
        d = P[-1] - P[-4]
        d[2] = 0.0
        E[i, despues] = P[-1] + (x[despues] - L)[:, None] * d / np.linalg.norm(d)
    S = gaussian_filter1d(E, SIGUE_SUAVE, axis=0, mode="nearest")
    w = np.linspace(0.0, 1.0, K + 1)[:, None, None]
    S = S + (1 - w) ** 4 * (E[0] - S[0]) + w ** 4 * (E[-1] - S[-1])
    S = S + (1 - w) ** 2 * (M.X - S[0])            # lo que la ficha, relajada, se aparta de la trazada
    S[-1] = _despegar(S[-1], h)
    return dataclasses.replace(M, X=S[-1].copy(), intermedia=M, sigue=S)


def _tramo_plantilla_sigue(A: PoseVideo, B: PoseVideo, serie: bool = False) -> Tramo:
    """La guía del paso A al B cuando B sigue apretando después de la pose de la ficha (`_pose_que_sigue`): la de
    siempre hasta ella y, de ahí, «apretar», por sus estados, sin que ningún nodo pase de VEL_SIGUE."""
    M, S = B.intermedia, B.sigue
    tr = _tramo_plantilla(A, M, serie)
    t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=2).max(axis=1))]
    F = max(round(LLEGA_MIN * FPS), math.ceil(1.875 * t[-1] / VEL_SIGUE * FPS))
    F0 = len(tr.guia) - 1
    guia, vis = list(tr.guia), list(tr.visible)
    for f in range(1, F + 1):
        w = float(_suave5(f / F))
        q = float(np.interp(w * t[-1], t, np.arange(len(S))))
        i = min(int(q), len(S) - 2)
        guia.append(_cuadro_plantilla(S[i] + (q - i) * (S[i + 1] - S[i]), _largos_de(M, B, w)))
        vis.append(float(B.visible))
    out = Tramo(B.n, tr.modo, tr.x0, B.X.copy(), guia, {**tr.fases, "apretar": (F0, F0 + F)}, visible=vis)
    mezcla = getattr(tr, "mezcla", None)
    if mezcla is not None:
        out.mezcla = list(mezcla) + [1.0] * F
    return out


def comprobar_poses_plantilla(poses: list[PoseVideo], solido=None) -> list[str]:
    """Las fallas de las poses de una plantilla (T21d): otra cantidad de nodos, la ficha (hasta
    UNION_HITO antes del hito) a más de TOL_FICHA, tramos de la cuerda de menos de 0,9·h o de más
    de 1,1·h (un hueco o un amontonamiento en lo que espera en la mano), lo que se ve a menos de
    dmin o metido en la madera, y lo de la mano distinto en la pose siguiente."""
    from .fisica.asentar import contacto
    fallas = []
    N = len(poses[0].X)
    for i, p in enumerate(poses):
        X, h = p.X, p.h
        if len(X) != N:
            fallas.append(f"Paso {p.n}: la cuerda tiene {len(X)} nodos y no {N}.")
            continue
        ultimo = i == len(poses) - 1
        fin = p.largo - (0.0 if ultimo else UNION_HITO)
        F = p.ficha[np.arange(len(p.ficha)) * p.h_ficha <= fin + 1e-9]
        # Un paso que sigue apretando (`_pose_que_sigue`) pasa por la ficha y no termina en ella.
        en_la_ficha = X if p.sigue is None else p.intermedia.X
        d = _distancia_a(F, en_la_ficha[:visibles(p.o + fin, h, N) + 1])
        if d > TOL_FICHA:
            fallas.append(f"Paso {p.n}: la ficha queda a {d:.3f} d de ella.")
        l = np.linalg.norm(np.diff(X, axis=0), axis=1)
        if l.min() < 0.9 * h or l.max() > 1.1 * h:
            fallas.append(f"Paso {p.n}: la cuerda tiene tramos de {l.min() / h:.2f} a {l.max() / h:.2f} h.")
        n = visibles(p.visible, h, N)
        Xv = X[:n]
        malla = contacto(Xv, np.array([0, n]), [1.0], solido)
        m = malla.margen(Xv)
        if m < -1e-9:
            fallas.append(f"Paso {p.n}: dos tramos quedan a {m + malla.dmin:.3f} d, menos de dmin.")
        if solido is not None and hasattr(solido, "penetracion"):
            pen = float(solido.penetracion(Xv))
            if pen > 0.1:
                fallas.append(f"Paso {p.n}: la cuerda entra {pen:.2f} d en la madera.")
        if not ultimo and not poses[i + 1].rehace and np.max(np.abs(X[n:] - poses[i + 1].X[n:])) > 1e-9:
            fallas.append(f"Paso {p.n}: lo que está en la mano no es lo mismo en el paso siguiente.")
    return fallas


def _curvaturas(P) -> np.ndarray:
    """La curvatura de la polilínea P (M, 3) en cada punto, en el espacio (1/d)."""
    d = np.diff(np.asarray(P, float), axis=0)
    l = np.linalg.norm(d, axis=1)
    t = d / np.maximum(l, 1e-12)[:, None]
    giro = np.arccos(np.clip(np.einsum("ij,ij->i", t[:-1], t[1:]), -1.0, 1.0))
    k = giro / np.maximum((l[:-1] + l[1:]) / 2, 1e-12)
    return np.r_[k[0], k, k[-1]]


def _recorrido_plantilla(V, h: float, u0: float, u1: float, rapida: float) -> np.ndarray:
    """Dónde sale la cuerda de la mano (σ) en cada cuadro, de u0 a u1 por la cuerda V de la pose de
    llegada: a VEL_PLANTILLA en los primeros LENTO_PLANTILLA d, a `rapida` en lo demás y otra vez a
    VEL_PLANTILLA al llegar, más despacio en las curvas (para no pasar de A_LATERAL), con los
    cambios de rapidez repartidos (A_LARGO) y un arranque y un frenado de quinto grado, como
    `_recorrido_largo`."""
    if u1 - u0 < 1e-9:
        return np.array([u1])
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    paso = 0.02
    u = np.append(np.arange(u0, u1, paso), u1)
    s = np.arange(len(V)) * h
    w = 2 * max(1, int(round(1.0 / h))) + 1
    k = uniform_filter1d(maximum_filter1d(_curvaturas(V), w, mode="nearest"), w, mode="nearest")
    ku = np.interp(u, s, k)
    # Las rapideces van a lo largo del largo de verdad del camino, y no de σ: los tramos de la
    # unión miden hasta 1,1·h, y en sus bordes la punta cambiaba de rapidez de golpe.
    x = np.interp(u, s, _largos_acum(V))
    # Al llegar, a VEL_PLANTILLA lo que dura el frenado de quinto grado: montado sobre el de
    # A_LARGO, la rapidez cambiaba hasta 46 d/s².
    lento = (u - u0 < LENTO_PLANTILLA) | (u1 - u < VEL_PLANTILLA * ARRANQUE_LARGO)
    v = np.where(lento, VEL_PLANTILLA, rapida)
    v = np.maximum(np.minimum(v, np.sqrt(A_LATERAL / np.maximum(ku, 1e-9))), VEL_CRUCE)
    dx = np.diff(x)
    for i in range(1, len(v)):
        v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * A_LARGO * dx[i - 1]))
    for i in range(len(v) - 2, -1, -1):
        v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * A_LARGO * dx[i]))
    return _al_tiempo(u, v, x)


def _cuadro_plantilla(G, largos, k: float = RESORTE_FIN) -> CuadroGuia:
    """Un cuadro de la guía de una plantilla: todo guiado, sostenido por el nodo 0, con los largos
    de reposo de las poses y la forma de la guía de memoria. Los resortes van firmes (RESORTE_FIN):
    la cuerda queda quieta donde la deja la mano, y con los de siempre, al arrancar cada paso el
    motor la acomodaba unos 0,04 d y la punta frenaba en seco."""
    G = np.asarray(G, float)
    return CuadroGuia(G=G, k=np.full(len(G), float(k)), manos=np.array([0]),
                      largos=np.asarray(largos, float), curvatura=_curvatura_segura(G), largo_fijo=True)


CERCA_NUEVA = 1.0      # d: lo que ya se veía no pasa más cerca que esto de donde sale un nodo nuevo
                       # (dmin, 0,95, y lo que el motor se aparta de la guía)...
ANTES_NUEVA = 0.2      # s: ...y si no, llega a la pose de B esto antes de que ese nodo salga de la mano
LLEGA_MIN = 0.5        # s: lo más rápido que va de A a B lo que ya se veía


def _llega_plantilla(A: PoseVideo, B: PoseVideo, U, h: float) -> int:
    """El cuadro en que lo que ya se veía llega a la pose de B, en el paso de A a B de una plantilla
    (T21d): al final del paso, salvo que así, desde que sale de la mano un nodo nuevo, algo de lo que
    ya se veía pase más cerca que CERCA_NUEVA de él (y más cerca que en B). Entonces llega
    ANTES_NUEVA s antes de que salga ese nodo, y no más rápido que en LLEGA_MIN s. En el paso 4 del
    amarre cuadrado tallado, en el paso 3 la esquina de la primera vuelta detrás a la derecha queda
    a 0,90 d de donde pasa el primer ahorcado, porque en el paso 4 el ahorcado la aprieta hacia el
    cruce: cuando el ahorcado salía de la mano (en el cuadro 93 de 278), la esquina había hecho el
    21 % del camino y estaba a 0,93 d de él, dentro de la barrera, y el motor no podía seguir. `U`
    dice dónde sale la cuerda de la mano en cada cuadro (σ)."""
    from scipy.spatial import cKDTree

    from .fisica.contacto import VECINOS
    N, F = len(B.X), len(U) - 1
    nA, nB = visibles(A.visible, h, N), visibles(B.visible, h, N)
    if nB <= nA or F < 1:
        return max(F, 1)
    # El cuadro en que sale de la mano cada nodo nuevo.
    sale = np.searchsorted(np.array([visibles(u, h, N) for u in U]), np.arange(nA, nB) + 1)
    vecinos = max(2, math.ceil(VECINOS / h))      # a lo largo de la cuerda no chocan (contacto.py)
    Pa, Pb = A.X[:nA], B.X[:nA]
    camino = np.linalg.norm(Pb - Pa, axis=1)
    arbol = cKDTree(B.X[nA:nB])
    llega = F
    for i, cerca in enumerate(arbol.query_ball_point((Pa + Pb) / 2, CERCA_NUEVA + camino / 2)):
        for k in cerca:
            j = nA + k
            if j - i <= vecinos:
                continue
            # Lo que le queda de camino a i cuando sale j, y lo más cerca que pasa de j.
            p = Pa[i] + float(_suave5(sale[k] / F)) * (Pb[i] - Pa[i])
            d = Pb[i] - p
            t = float(np.clip((B.X[j] - p) @ d / max(float(d @ d), 1e-12), 0.0, 1.0))
            cerca_j = float(np.linalg.norm(p + t * d - B.X[j]))
            if cerca_j < min(CERCA_NUEVA, float(np.linalg.norm(Pb[i] - B.X[j])) - 1e-3):
                llega = min(llega, int(sale[k]) - round(ANTES_NUEVA * FPS))
    return int(max(min(llega, F), min(F, round(LLEGA_MIN * FPS)), 1))


def _tramo_plantilla(A: PoseVideo, B: PoseVideo, serie: bool = False) -> Tramo:
    """La guía del paso A al B de una plantilla (T21d): la cuerda sale de la mano por el camino de
    B y queda quieta donde la dibuja B (lo que todavía está en la mano ya espera ahí), y lo que ya
    se veía va de A a B nodo a nodo, en todo el paso o, si en el camino estorba a la cuerda que sale,
    antes de que salga (`_llega_plantilla`). Cada cuadro guía solo lo que se ve, hasta el último nodo
    antes de la mano. Con los resortes firmes, no hace falta asentar al final."""
    h = B.h
    if B.sigue is not None:
        return _tramo_plantilla_sigue(A, B, serie)
    if getattr(B, "aprieta", None) is not None:
        return _tramo_plantilla_aprieta(A, B)
    if getattr(B, "recoge", False):
        return _tramo_plantilla_recoge(A, B, serie)
    if B.rehace:
        return _tramo_plantilla_rehace(A, B, serie)
    U = _recorrido_plantilla(B.X, h, A.visible, B.visible, VEL_SERIE if serie else VEL_REPETIR)
    F = len(U) - 1
    llega = _llega_plantilla(A, B, U, h)
    guia, vis = [], []
    for f, u in enumerate(U):
        w = float(_suave5(f / llega))
        n = visibles(u, h, len(B.X))
        G = A.X[:n] + w * (B.X[:n] - A.X[:n])
        guia.append(_cuadro_plantilla(G, _largos_de(A, B, w)[:n - 1]))
        vis.append(float(u))
    return Tramo(B.n, "mano", A.X[:len(guia[0].G)].copy(), B.X.copy(), guia, {"tender": (0, F)}, visible=vis)


def _tramo_plantilla_rehace(A: PoseVideo, B: PoseVideo, serie: bool = False) -> Tramo:
    """La guía del paso A al B de una plantilla cuando B rehace lo que ya se veía
    (`_poses_plantilla_rehace`), en dos fases. Primero lo que ya se ve, y lo que la mano lleva, va de A
    a B nodo a nodo, con un arranque y un frenado de quinto grado, sin que lo que se mueve pase de
    VEL_REHACER en promedio (y en no menos de LLEGA_MIN s). Después la mano tiende lo que B ve de
    más, por su camino, como en cualquier paso. En el paso 3 del adujado (juntar la aduja y dar la
    primera vuelta), mezclar también la cuerda nueva desde la recta de la mano la hacía atravesar los
    senos. Si B.corre (`REHACE_CORRE`), lo que ya se ve no va en línea recta: corre por su camino,
    como en el paso «firme» (`_corrimiento_rehace`), con los ángulos mezclados (`_corre_por_angulos`), y si B.dobla_atras (`REHACE_DOBLA`), se dobla hacia
    atrás (`_doblez`). Si B.desliza (`REHACE_DESLIZA`), corre por su camino mientras se traslada (`_deslizado`).
    `mezcla` dice cuánto de B lleva cada cuadro."""
    h, N = B.h, len(B.X)
    nA = visibles(A.visible, h, N)
    mov = float(np.max(np.linalg.norm(B.X[:nA] - A.X[:nA], axis=1)))
    F = max(round(LLEGA_MIN * FPS), math.ceil(mov / VEL_REHACER * FPS))
    d = _corrimiento_rehace(A, B) if getattr(B, "corre", False) else None
    doblez = _doblez(A, B, nA) if getattr(B, "dobla_atras", False) else None
    if getattr(B, "desliza", False):
        doblez = _deslizado(A, B, nA)
    Bv = B.X[:visibles(B.visible, h, N)]
    guia, vis, mezcla = [], [], []
    for f in range(F + 1):
        w = float(_suave5(f / F))
        if doblez is not None:
            G = doblez(w)
        elif d is None:
            G = A.X[:nA] + w * (B.X[:nA] - A.X[:nA])
        else:
            G = _corre_por_angulos(A.X[:nA], Bv, h, d, w)
        guia.append(_cuadro_plantilla(G, _largos_de(A, B, w)[:nA - 1]))
        vis.append(float(A.visible))
        mezcla.append(w)
    fases = {"rehacer": (0, F)}
    if float(B.visible) > float(A.visible) + 1e-9:
        U = _recorrido_plantilla(B.X, h, A.visible, B.visible, VEL_SERIE if serie else VEL_REPETIR)
        for u in U[1:]:
            n = visibles(u, h, N)
            guia.append(_cuadro_plantilla(B.X[:n], _largos_de(A, B, 1.0)[:n - 1]))
            vis.append(float(u))
            mezcla.append(1.0)
        fases["tender"] = (F, len(guia) - 1)
    tr = Tramo(B.n, "mano", A.X[:nA].copy(), B.X.copy(), guia, fases, visible=vis)
    tr.mezcla = mezcla
    return tr


def _corrimiento_rehace(A: PoseVideo, B: PoseVideo) -> np.ndarray | None:
    """Lo que corre cada nodo de lo que ya se ve, en el paso A a B de una plantilla que lo rehace: entre
    los cruces que están en A y en B en el mismo lugar y con el mismo encima (`_anclas_de_cruces`), la
    cuerda que en B pasa por ahí es la que pasaba en A, y en el comienzo corre lo que entra por él
    (A.o − B.o; en el adujado, nada). None si no hay ningún cruce así."""
    import dataclasses
    h, N = B.h, len(B.X)
    nA, nB = visibles(A.visible, h, N), visibles(B.visible, h, N)
    anclas = sorted(_anclas_de_cruces(dataclasses.replace(A, X=A.X[:nA]), dataclasses.replace(B, X=B.X[:nB])))
    if not anclas:
        return None
    return np.interp(np.arange(nA) * h, [0.0] + [s for s, _ in anclas], [A.o - B.o] + [d for _, d in anclas])


def _corre_por_angulos(XA, XB, h: float, d: np.ndarray, w: float) -> np.ndarray:
    """La cuerda a w de A a B, corriendo d por su camino (`_corrimiento_rehace`), armada tramo a tramo con
    los ángulos de A y de B mezclados, como en `_mezcla_angular`. Mezclando los lugares, donde la cuerda
    gira mucho de A a B la guía quedaba más corta (en el adujado 3, a mitad de camino, tramos de 0,74 h) y
    el motor metía lo que sobraba en ondas. Se arma desde el comienzo de la cuerda, y lo que no cierra al
    final se reparte a lo largo de ella. En w = 0 es A, y en w = 1, B."""
    s = np.arange(len(d)) * h
    P = _en_v_largo(XA, h, s + w * d)
    Q = _en_v_largo(XB, h, s - (1.0 - w) * d)
    M = (1.0 - w) * P + w * Q
    dP, dQ = np.diff(P[:, :2], axis=0), np.diff(Q[:, :2], axis=0)
    tP = np.unwrap(np.arctan2(dP[:, 1], dP[:, 0]))
    tQ = np.unwrap(np.arctan2(dQ[:, 1], dQ[:, 0]))
    tQ = tQ - 2 * math.pi * np.round((tQ - tP) / (2 * math.pi))      # cada tramo gira por el lado corto
    th = (1.0 - w) * tP + w * tQ
    l3 = (1.0 - w) * np.linalg.norm(np.diff(P, axis=0), axis=1) + w * np.linalg.norm(np.diff(Q, axis=0), axis=1)
    lxy = np.sqrt(np.maximum(l3 ** 2 - np.diff(M[:, 2]) ** 2, 1e-12))
    G = M.copy()
    G[1:, :2] = M[0, :2] + np.cumsum(lxy[:, None] * np.column_stack([np.cos(th), np.sin(th)]), axis=0)
    return G - np.outer(np.linspace(0.0, 1.0, len(G)), G[-1] - M[-1])


DOBLA_QUIETO = 2.0     # d: lo que se mueve menos que esto al rehacer no entra en el doblez...
DOBLA_ANCHO = 20       # nodos: ...y de cada lado de la curva, lo que pasa de girar a ir derecho
# El extremo va liso por el aire (Gabriel, 21 dic: «Pide que la alisen»): doblado tal cual, llevaba desde el
# comienzo los altibajos con que en B se apoya en las vueltas, y lo que le sobraba de largo el motor lo metía en
# ondas (a mitad del doblez giraba de más 140°; ahora, 25°). Más liso (5 y 8 d), volvía a girar más.
DOBLA_LISO = 3.0       # d: lo que se alisa, a lo largo de la cuerda, el extremo en el aire
DOBLA_LEJOS = 3.0      # d: a menos de esto de la curva del seno no se alisa, y en otro tanto se alisa entero
DOBLA_BORDE = 0.15     # del doblez: en esto, al salir de A y al llegar a B, pasa de no alisarse a alisarse


def _alisar_cuerda(P, sigma: float) -> np.ndarray:
    """P alisada a lo largo (gaussiana de `sigma` nodos), con cada punta reflejada por ella misma: no se encoge."""
    from scipy.ndimage import gaussian_filter1d
    n = min(len(P) - 1, int(4 * sigma) + 1)
    Q = np.vstack([2 * P[0] - P[n:0:-1], P, 2 * P[-1] - P[-2:-n - 2:-1]])
    return gaussian_filter1d(Q, sigma, axis=0)[n:n + len(P)]


def _doblez(A: PoseVideo, B: PoseVideo, nA: int):
    """Lo que ya se ve, de A a B, doblado hacia atrás como una página (`REHACE_DOBLA`): lo que va del
    comienzo de la cuerda hasta la curva del seno de B gira media vuelta hacia arriba alrededor de un eje
    horizontal, de través a esa cuerda, que pasa a medio camino entre A y B por el nodo de la curva: A
    girada hacia adelante y B, hacia atrás, mezcladas en el mismo giro, así que cada tramo mide casi lo
    mismo (sumando a A girada lo que le falta para B, a mitad de camino había tramos de 0,64 a 1,52 h); lo
    que sigue hasta el primer nodo que se mueve menos que DOBLA_QUIETO va
    derecho, y alrededor de la curva, en DOBLA_ANCHO nodos de cada lado, pasa de uno a otro. En el aire,
    el extremo se alisa (DOBLA_LISO), y la cuerda va cada h desde ese primer nodo quieto: la punta es
    libre, y nada sobra ni falta. Da la función w ↦ cuadro, o None si el comienzo no se mueve."""
    XA, XB = A.X[:nA], B.X[:nA]
    kq = int(np.argmax(np.linalg.norm(XB - XA, axis=1) < DOBLA_QUIETO))
    if kq == 0:
        return None
    u = XA[0] - XA[kq]
    u[2] = 0.0
    u /= max(float(np.linalg.norm(u)), 1e-9)
    kc = int(np.argmax((XB[:kq + 1] - XB[kq]) @ u))        # la curva del seno: lo más lejos hacia u
    p = (XA[kc] + XB[kc]) / 2
    eje = np.cross(u, [0.0, 0.0, 1.0])                      # gira u hacia arriba

    def girar(V, th):
        return V * np.cos(th) + np.cross(eje, V) * np.sin(th) + np.outer(V @ eje, eje) * (1 - np.cos(th))
    a = np.clip((kc + DOBLA_ANCHO - np.arange(nA)) / (2 * DOBLA_ANCHO), 0.0, 1.0)
    a = (a * a * (3 - 2 * a))[:, None]
    Bd = girar(XB - p, -np.pi)                              # B sin doblar

    def pagina(w):
        return (a * (p + girar((1 - w) * (XA - p) + w * Bd, w * np.pi))
                + (1 - a) * (XA + w * (XB - XA)))
    h = B.h
    liso = np.clip((kc - DOBLA_LEJOS / h - np.arange(nA)) / (DOBLA_LEJOS / h), 0.0, 1.0)
    liso = (liso * liso * (3 - 2 * liso))[:, None]

    def cada_h(G):
        """G con los nodos hasta kq puestos cada h desde él hacia la punta, que sigue derecho si falta."""
        d = (G[0] - G[3]) / np.linalg.norm(G[0] - G[3])
        H = G.copy()
        H[:kq + 1] = _desde_punta(np.vstack([G[0] + d * 10.0, G[:kq + 1]]), kq + 1, h)
        return H
    D0, D1 = XA - cada_h(pagina(0.0)), XB - cada_h(pagina(1.0))

    def cuadro(w):
        if w <= 0.0 or w >= 1.0:
            return pagina(w)
        G = pagina(w)
        fuerza = float(_suave5(min(1.0, w / DOBLA_BORDE)) * _suave5(min(1.0, (1.0 - w) / DOBLA_BORDE)))
        G = G + liso * fuerza * (_alisar_cuerda(G, DOBLA_LISO / h) - G)
        return cada_h(G) + (1 - w) * D0 + w * D1
    return cuadro


DESLIZA_MAX = 9.0      # d: lo más que se busca que corra la cuerda
DESLIZA_CAMBIA = 0.05  # lo que cuesta que un nodo corra h/4 más o menos que el anterior, contra lo que se aparta
                       # la dirección (al cuadrado): en lo derecho, donde da igual, corre como lo de al lado
DESLIZA_MIRA = 0.6     # d: el pedazo de cuerda con que se mide hacia dónde va
DESLIZA_LISO = 1.0     # d: lo que se alisa lo que corre, a lo largo de la cuerda
DESLIZA_IGUAL = 0.05   # d: hasta el último nodo que corre distinto que el final por más que esto, y
DESLIZA_JUNTA = 3.0    # d: esto más allá, los nodos se vuelven a repartir cada h (`_deslizado`)


def _corrimiento_por_giro(XA, XB, h: float) -> np.ndarray:
    """Lo que corre cada nodo a lo largo de la cuerda, de XA a XB: con eso, la cuerda va en XA hacia donde va
    en XB, aunque además se haya trasladado. De un nodo al siguiente cambia a lo sumo h/4."""
    from scipy.ndimage import gaussian_filter1d
    N, medio = len(XB), DESLIZA_MIRA / 2
    s = np.arange(N) * h
    c = np.arange(-DESLIZA_MAX, DESLIZA_MAX + h / 8, h / 4)

    def va(X, x):
        d = _en_v_largo(X, h, x + medio) - _en_v_largo(X, h, x - medio)
        return d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
    tB = va(XB, s)
    aparta = np.array([((va(XA, s + k) - tB) ** 2).sum(axis=1) for k in c]).T
    total = aparta[0] + 1e-6 * np.abs(c)
    viene = np.zeros((N, len(c)), int)
    for i in range(1, N):
        op = np.full((3, len(c)), np.inf)
        op[0, 1:] = total[:-1] + DESLIZA_CAMBIA
        op[1] = total
        op[2, :-1] = total[1:] + DESLIZA_CAMBIA
        k = op.argmin(axis=0)
        viene[i] = np.arange(len(c)) + k - 1
        total = aparta[i] + op[k, np.arange(len(c))]
    j = int(total.argmin())
    d = np.empty(N)
    for i in range(N - 1, -1, -1):
        d[i] = c[j]
        j = int(viene[i][j])
    return gaussian_filter1d(d, DESLIZA_LISO / h, mode="nearest")


def _deslizado(A: PoseVideo, B: PoseVideo, nA: int):
    """Lo que ya se ve, de A a B, corriendo por su camino mientras se traslada (`REHACE_DESLIZA`): A corrida
    w·d y B corrida −(1−w)·d (`_corrimiento_por_giro`) son casi la misma cuerda en otro lugar, y mezclarlas no la
    acorta. Solo cambia de largo el comienzo, donde no corre toda igual: ahí los nodos van cada h desde lo que
    corre parejo hacia la punta, que es libre y sigue derecho si falta (repartidos por toda la cuerda, lo que cada
    vuelta mide de más o de menos se juntaba en la punta, que temblaba 0,05 d de un cuadro a otro). Da la
    función w ↦ cuadro."""
    h = B.h
    XA, XB = A.X[:nA], B.X[:nA]
    s = np.arange(nA) * h
    d = _corrimiento_por_giro(XA, XB, h)
    distinto = np.flatnonzero(np.abs(d - d[-1]) > DESLIZA_IGUAL)
    n = min(nA, (int(distinto[-1]) + 2 if len(distinto) else 0) + round(DESLIZA_JUNTA / h))

    def corrida(w):
        G = (1.0 - w) * _en_v_largo(XA, h, s + w * d) + w * _en_v_largo(XB, h, s - (1.0 - w) * d)
        fuera = (G[0] - G[3]) / np.linalg.norm(G[0] - G[3])
        G[:n] = _desde_punta(np.vstack([G[0] + fuera * DESLIZA_MAX, G[:n]]), n, h)
        return G
    D0, D1 = XA - corrida(0.0), XB - corrida(1.0)

    def cuadro(w):
        if w <= 0.0 or w >= 1.0:
            return (XB if w >= 1.0 else XA).copy()
        return corrida(w) + (1.0 - w) * D0 + w * D1
    return cuadro


RECOGE_MUEVE = 2.0     # d: la mano recoge la cuerda hasta el primer nodo que se mueve más que esto
VEL_RECOGER = 10.0     # d/s: la mano recoge a lo sumo un nodo por cuadro (h · FPS = 12 d/s)


def _tramo_plantilla_recoge(A: PoseVideo, B: PoseVideo, serie: bool = False) -> Tramo:
    """La guía del paso A al B de una plantilla cuando B rehace lo que ya se veía por otro camino, que
    mezclado nodo a nodo atraviesa lo demás (`RECOGE`; en el paso 6 del adujado, el seno que pasa por
    encima de la punta: mezclado, se metía por la aduja, y no hay cómo pasarlo alrededor de ella sin
    apretarla, porque el seno es más corto que la vuelta a la aduja). En tres fases. «recoger»: la
    mano junta la cuerda por donde está, desde la punta hasta el primer nodo que se mueve más de
    RECOGE_MUEVE, a VEL_RECOGER. «rehacer»: lo que queda se acomoda en B, como en
    `_tramo_plantilla_rehace`. «tender»: la mano tiende el resto por el camino de B, como en cualquier
    paso. Lo que recoge y lo que tiende pasa solo por lugares de A y de B, que no se tocan."""
    h, N = B.h, len(B.X)
    nA = visibles(A.visible, h, N)
    d = np.linalg.norm(B.X[:nA] - A.X[:nA], axis=1)
    lejos = np.flatnonzero(d > RECOGE_MUEVE)
    nr = max(2, int(lejos[0])) if len(lejos) else nA
    sr = (nr - 1) * h
    guia, vis, mezcla = [], [], []
    largos_A, largos_B = _largos_de(A, B, 0.0), _largos_de(A, B, 1.0)
    # Recoger: la mano va hacia atrás por la cuerda de A, y cada nodo que alcanza deja de verse.
    U = _recorrido_plantilla(A.X, h, sr, float(A.visible), VEL_RECOGER)[::-1]
    antes = nA
    for u in U:
        n = max(nr, visibles(u, h, N))
        g = _cuadro_plantilla(A.X[:n], largos_A[:n - 1])
        g.cambio = n - antes if guia else 0
        guia.append(g)
        vis.append(float(u))
        mezcla.append(0.0)
        antes = n
    fases = {"recoger": (0, len(guia) - 1)}
    # Rehacer lo que queda.
    F0 = len(guia) - 1
    F = max(round(LLEGA_MIN * FPS), math.ceil(float(d[:nr].max(initial=0.0)) / VEL_REHACER * FPS))
    for f in range(1, F + 1):
        w = float(_suave5(f / F))
        guia.append(_cuadro_plantilla(A.X[:nr] + w * (B.X[:nr] - A.X[:nr]), _largos_de(A, B, w)[:nr - 1]))
        vis.append(sr)
        mezcla.append(w)
    fases["rehacer"] = (F0, len(guia) - 1)
    # Tender lo demás por el camino de B.
    F0 = len(guia) - 1
    U = _recorrido_plantilla(B.X, h, sr, float(B.visible), VEL_SERIE if serie else VEL_REPETIR)
    for u in U[1:]:
        n = visibles(u, h, N)
        guia.append(_cuadro_plantilla(B.X[:n], largos_B[:n - 1]))
        vis.append(float(u))
        mezcla.append(1.0)
    fases["tender"] = (F0, len(guia) - 1)
    tr = Tramo(B.n, "mano", A.X[:nA].copy(), B.X.copy(), guia, fases, visible=vis)
    tr.mezcla = mezcla
    return tr


def _en_curva(P, x) -> np.ndarray:
    """Los puntos de la poligonal P a la distancia x de su primer punto, medida por ella (x entre 0 y
    su largo)."""
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    x = np.clip(np.asarray(x, float), 0.0, s[-1])
    return np.column_stack([np.interp(x, s, P[:, i]) for i in range(3)])


def _largo_de(P) -> float:
    return float(np.sum(np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1)))


def _derecho_antes(P, h: float, x) -> np.ndarray:
    """La cuerda que sigue derecha antes del primer punto de P, a la distancia -x (x < 0), como el
    depósito (`_deposito`): a la misma altura y en la dirección con que sale el firme."""
    d = _direccion(P, h, False, largo=h)
    x = np.asarray(x, float)
    X = np.empty((len(x), 3))
    X[:, :2] = P[0, :2] - x[:, None] * d
    X[:, 2] = P[0, 2]
    return X


VEL_METER = 12.0       # d/s: la punta del chicote que entra al centro del puño, en su punto más rápido. A
                       # VEL_PLANTILLA tardaba 10 s y casi no se ve (Gabriel, 9 dic: «Acortar el meter»)


def _tramo_plantilla_aprieta(A: PoseVideo, B: PoseVideo) -> Tramo:
    """La guía del último paso del puño de mono, que aprieta quitando cuerda (`_aprieta`; Gabriel,
    9 dic, «Por el firme»), en dos fases, con la cuerda corriendo a lo largo de sí misma.

    «meter»: la mano mete el chicote en el centro del puño suelto, por el camino que lleva en la cuerda
    de `apretando(.., 0)` (el arco hacia adentro y el nudo simple, que se va formando al pasar la
    punta), a VEL_METER en su punto más rápido. Ese camino es más corto que lo que la mano tenía
    del chicote: lo que falta (9,6 d) sale a la vez por el firme, que sigue derecho antes de la ficha.

    «apretar»: el puño va de suelto a apretado (`apretando(.., w)`, w de 0 a 1), sin que el chicote se
    mueva a lo largo de la cuerda: todo lo que sobra se corre de él hacia el firme, que se alarga hasta
    el de B, con el firme a VEL_DESLIZAR en su punto más rápido. La cuerda trazada por la plantilla y
    las fichas relajadas difieren a lo sumo 0,08 d; la diferencia se reparte en la fase.

    `mezcla` dice, como en `_tramo_plantilla_rehace`, que mientras la mano lleva cuerda la sostiene
    derecha desde la punta que se ve."""
    from .plantillas.puno_apretar import apretando
    h, N = B.h, len(B.X)
    L = (N - 1) * h
    sig = np.arange(N) * h
    nA = visibles(A.visible, h, N)
    sc = float(A.visible)                       # donde termina el tercer juego y empieza la mano
    R0 = apretando(B.aprieta, 0.0)["P"]
    l0 = _largo_de(R0)
    chicote = l0 - sc                           # el camino del chicote hasta el centro
    d1 = L - l0                                 # lo que sale por el firme al meterlo
    largos = np.linalg.norm(np.diff(B.X, axis=0), axis=1)
    guia, vis, mezcla = [], [], []

    # Meter el chicote: la forma es el puño de A hasta sc y el camino de R0 después; cada nodo σ va
    # en x = σ - δ de esa forma, y lo que queda antes de x = 0 sigue derecho.
    F1 = max(round(LLEGA_MIN * FPS), math.ceil(1.875 * max(chicote, 0.0) / VEL_METER * FPS))
    for f in range(F1 + 1):
        u = float(_suave5(f / F1))
        delta = d1 * u
        v = sc + chicote * u + delta
        n = visibles(v, h, N)
        x = sig[:n] - delta
        G = np.empty((n, 3))
        antes, puno = x < 0.0, (x >= 0.0) & (x <= sc)
        G[antes] = _derecho_antes(A.X, h, x[antes])
        G[puno] = _en_v(A.X, h, x[puno])
        resto = ~(antes | puno)
        G[resto] = _en_curva(R0, x[resto])
        guia.append(_cuadro_plantilla(G, largos[:n - 1]))
        vis.append(float(v))
        mezcla.append(0.0 if f < F1 else 1.0)
    fases = {"meter": (0, F1)}

    # Apretar: cada nodo, a la misma distancia del chicote en la cuerda a medio apretar. Lo que difiere
    # de las fichas relajadas, al principio (A hasta sc) y al final (B), se reparte con w.
    y = L - sig                                 # la distancia de cada nodo a la punta del chicote
    x0 = l0 - y
    c0 = np.zeros((N, 3))
    p = (x0 >= 0.0) & (x0 <= sc)
    c0[p] = _en_v(A.X, h, x0[p]) - _en_curva(R0, x0[p])
    c0[x0 < 0.0] = _en_v(A.X, h, [0.0]) - R0[0]
    R1 = apretando(B.aprieta, 1.0)["P"]
    l1 = _largo_de(R1)
    x1 = l1 - y
    c1 = np.zeros((N, 3))
    q = x1 >= 0.0
    c1[q] = B.X[q] - _en_curva(R1, x1[q])
    c1[~q] = B.X[~q] - _derecho_antes(R1, h, x1[~q])
    F2 = max(round(LLEGA_MIN * FPS), math.ceil(1.875 * max(l0 - l1, 0.0) / VEL_DESLIZAR * FPS))
    for f in range(1, F2 + 1):
        w = float(_suave5(f / F2))
        R = apretando(B.aprieta, w)["P"]
        x = _largo_de(R) - y
        G = np.empty((N, 3))
        G[x >= 0.0] = _en_curva(R, x[x >= 0.0])
        G[x < 0.0] = _derecho_antes(R, h, x[x < 0.0])
        G += (1.0 - w) * c0 + w * c1
        guia.append(_cuadro_plantilla(G, largos))
        vis.append(float(L))
        mezcla.append(1.0)
    fases["apretar"] = (F1, F1 + F2)
    tr = Tramo(B.n, "mano", A.X[:nA].copy(), B.X.copy(), guia, fases, visible=vis)
    tr.mezcla = mezcla
    return tr


def animar_plantilla(A: PoseVideo, B: PoseVideo, solido=None, serie: bool = False) -> Animado:
    """El tramo de la pose A a la B de una plantilla con largo fijo (T21d): la guía, los cuadros del
    motor (solo lo que se ve: la cuerda crece desde la mano), el acercamiento final a la pose exacta
    y la comprobación de todos los cuadros: nada a menos de dmin ni atravesándose y, con lo que la
    mano todavía lleva esperando donde lo deja B, la cantidad de nodos fija y el largo de toda la
    cuerda a ±0,5 %. Da los cuadros con toda la cuerda y hasta dónde se ve en cada uno."""
    import time

    from .fisica.atar import SALTO, comprobar, recta, saltos, seguir
    t0 = time.time()
    tr = _tramo_plantilla(A, B, serie)
    c = seguir(tr.x0, tr.guia, solido)
    medidas = {"cuadros_guia": len(tr.guia), "esperas": c.esperas, "newton": c.newton,
               "segundos_seguir": round(time.time() - t0, 1)}
    tr.guia = None     # unos 70 MB en un paso largo del amarre: no hacen falta más
    fallas = []
    x = c.X[-1]
    n = len(x)
    d = float(np.max(np.linalg.norm(x - B.X[:n], axis=1)))
    medidas["distancia_final"] = round(d, 4)
    if d > LIMITE_FIN:
        fallas.append(f"Paso {B.n}: al final la cuerda queda a {d:.2f} d de la pose; el máximo es "
                      f"{LIMITE_FIN}.")
    n_motor = len(c.X)
    Y = list(c.X) + recta(x, B.X[:n], max(1, int(round(ACERCAR_FIN * FPS))))
    fallas += [f"Paso {B.n}: {f}" for f in comprobar(Y, solido, quitado=c.quitado, medio=c.medio,
                                                       anadido=c.anadido)]
    sal = saltos(Y, quitado=c.quitado, anadido=c.anadido)
    medidas["salto_max"] = round(max(sal, default=0.0), 3)
    if max(sal, default=0.0) > SALTO:
        fallas.append(f"Paso {B.n}: un nodo salta {max(sal):.2f} d de un cuadro al siguiente; el máximo "
                      f"es {SALTO}.")
    # Toda la cuerda: lo que la mano todavía lleva espera donde lo deja B. Si B rehace lo que ya se
    # veía, mientras lo rehace la mano lo sostiene derecho desde lo que se ve: mezclado entre A y B,
    # en el adujado medía hasta un 7 % menos.
    # Un paso que sigue apretando (`_pose_que_sigue`) la tiende por la pose de la ficha, y cuando aprieta ya se ve toda.
    espera = B.X if B.sigue is None else B.intermedia.X
    mezcla = getattr(tr, "mezcla", None)
    if mezcla is None:
        X = [np.vstack([y, espera[len(y):]]) for y in Y]
    else:
        w = list(mezcla) + [1.0] * (len(Y) - len(mezcla))
        X = [np.vstack([y, espera[len(y):] if wf >= 1.0 else _recta_desde(y, B.h, len(B.X) - len(y))])
             for y, wf in zip(Y, w)]
    vis = list(tr.visible) + [float(B.visible)] * (len(Y) - n_motor)
    nominal = (len(B.X) - 1) * B.h
    largos = np.array([float(np.sum(np.linalg.norm(np.diff(y, axis=0), axis=1))) for y in X]) / nominal
    medidas["largo"] = (round(float(largos.min()), 4), round(float(largos.max()), 4))
    if largos.min() < 0.995 or largos.max() > 1.005:
        fallas.append(f"Paso {B.n}: el largo de la cuerda va de {largos.min():.4f} a {largos.max():.4f} "
                      "del nominal; el máximo es ±0,5 %.")
    fases = dict(tr.fases)
    fases["acercar"] = (n_motor, len(X) - 1)
    medidas["segundos_motor"] = round(time.time() - t0, 1)
    return Animado(B.n, tr.modo, X, {}, {}, fases, fallas, medidas, visible=vis)


def _animar_plantilla_paso(spec, A: PoseVideo, B: PoseVideo) -> Animado:
    solido, _ = de_plantilla(spec, B.n)
    return animar_plantilla(A, B, solido, _serie(spec, B.n))


# ==========================================================================
# El error y el nudo terminado con el error (T21e)
# ==========================================================================
# En el capítulo de errores (T22a), el motor ata el error desde la última pose que comparte con el
# nudo bien hecho, el video se queda en él y vuelve atrás con los mismos cuadros al revés (`comprobar`
# y `calidad` miden lo mismo en los dos sentidos). Después se termina el nudo con el error, con los
# mismos cruces al revés en los pasos que siguen, y se usa hasta que falla (nudos/fisica/usar.py).
# Cada pose lleva la cuerda de la pose del paso que reemplaza: los mismos nodos, el mismo depósito y
# la misma cuerda de más, acostada o en la bolsa. Solo cambia el tramo de la ficha. En una plantilla,
# el error es una variante del método, con su propia cuerda (el amarre flojo es más largo que el bien
# hecho): se ata desde la última pose igual con las poses de la variante (`poses_de_variante`), y no
# vuelve atrás, porque se rehace.


def _modo_de(Xa, Xb, hb: float, resaltado) -> tuple[str, int | None, bool]:
    """Cómo se llega de la ficha Xa a la Xb, como en `poses_video`: el modo («punta» o «firme»),
    el primer nodo que cambia y si la punta pasa por algún cruce nuevo."""
    r = int(round(resaltado[0] / hb)) if resaltado else 0
    modo, valor = alinear(Xa, Xb, r)
    r1 = int(valor) if modo == "punta" else None
    return modo, r1, modo == "punta" and _enhebra(Xb, hb, int(valor))


def pose_con_ficha(P: PoseVideo, r, previa=None) -> PoseVideo:
    """La pose P del video con el tramo de la ficha cambiado por el del resultado `r`, del mismo
    trazado con otros cruces: el error, o un paso del nudo terminado con el error. Lleva la cuerda
    de P: los mismos nodos, el mismo depósito y la misma cuerda de más, acostada después de la punta
    o en la bolsa, que se vuelve a inflar sobre la ficha de `r` en el mismo tramo. `previa` es la
    ficha de la pose de la que se llega, para saber cómo se llega; sin ella, como a P."""
    Xf, hf = np.asarray(r.puntos, float), float(r.h)
    L = (len(Xf) - 1) * hf
    if abs(L - P.largo) > 1e-6:
        raise TrazadoError(f"Paso {r.n}: la ficha mide {L:.2f} d, y la del paso que reemplaza, "
                           f"{P.largo:.2f}: no es el mismo trazado")
    N, h = len(P.X), P.h
    cola = (N - 1) * h - P.o - L
    bolsa = None
    if P.bolsa_ficha is not None:
        a_f, b_f = P.bolsa_ficha
        T, sf = _tramo_fino(Xf, hf, a_f, b_f, P.h_ficha / 4)
        Y = _inflar(T, cola)
        s_f = np.arange(len(Xf)) * hf
        cerca = (s_f >= a_f - BOLSA_VECINOS) & (s_f <= b_f + BOLSA_VECINOS)
        dep = _deposito(Xf, hf, P.o, N, h)
        resto = np.vstack([Xf[~cerca]] + ([dep] if len(dep) else []))
        if Y is None or not _bolsa_cabe(Y, T, resto, h):
            raise TrazadoError(f"Paso {r.n}: la cuerda de más no cabe en la bolsa con esta ficha")
        bolsa = (a_f, b_f, Y, sf)
    X, mapa = _pose_video(Xf, hf, P.o, L, cola, N, h, bolsa, encima=P.encima, aire=P.aire)
    if previa is None:
        modo, r1, enhebra = P.modo, P.r1, P.enhebra
    else:
        modo, r1, enhebra = _modo_de(np.asarray(previa, float), Xf, hf, r.resaltado)
    p = PoseVideo(r.n, X, h, P.o, L, 0.0 if bolsa else cola, Xf, hf, None, r.esperada, modo, r1,
                  mapa=mapa, enhebra=enhebra, encima=P.encima, aire=P.aire)
    if bolsa:
        p.bolsa = (p.en_video(bolsa[0]), p.en_video(bolsa[1]), cola)
        p.bolsa_ficha = (bolsa[0], bolsa[1])
    if r.resaltado:
        fin = (N - 1) * h if r.resaltado[1] >= L - hf else p.en_video(r.resaltado[1])
        p.resaltado = (p.en_video(r.resaltado[0]), fin)
    return p


def pose_con_trazado(P: PoseVideo, r, paso, previa=None) -> PoseVideo:
    """La pose P del video con otro trazado en el tramo de la ficha: el de un paso del nudo terminado con
    el error que no es el bien hecho con cruces al revés (`paso`, de `error.terminado`; `r`, construido).
    La cuerda es la de P: los mismos nodos y el mismo depósito; la que la ficha nueva no usa va acostada
    después de la punta."""
    Xf, hf = np.asarray(r.puntos, float), float(r.h)
    L = (len(Xf) - 1) * hf
    N, h = len(P.X), P.h
    cola = (N - 1) * h - P.o - L
    if cola < -TOL_FICHA:
        raise TrazadoError(f"Paso {r.n} con el error: su trazado mide {L:.2f} d y la cuerda del video tiene "
                           f"{(N - 1) * h - P.o:.2f}")
    cola = max(0.0, cola)
    X, mapa = _pose_video(Xf, hf, P.o, L, cola, N, h, None, encima=P.encima, aire=P.aire)
    modo, r1, enhebra = (P.modo, P.r1, P.enhebra) if previa is None else _modo_de(
        np.asarray(previa, float), Xf, hf, r.resaltado)
    p = PoseVideo(r.n, X, h, P.o, L, cola, Xf, hf, None, r.esperada, modo, r1, mapa=mapa, enhebra=enhebra,
                  paso=paso, encima=P.encima, aire=P.aire)
    if r.resaltado:
        fin = (N - 1) * h if r.resaltado[1] >= L - hf else p.en_video(r.resaltado[1])
        p.resaltado = (p.en_video(r.resaltado[0]), fin)
    return p


def primer_paso_de(spec, variante: str) -> int:
    """El primer paso en que se ve una variante de la plantilla."""
    hitos = spec.plantilla.hitos()
    desde = hitos[spec.plantilla.VARIANTES[variante]]
    return next(p.n for p in spec.pasos if hitos[p.hasta] >= desde)


def _paso_de_variante(spec, variante: str, n: int):
    from .plantillas.pasos import construir_variante, geometria
    previo = spec.pasos[n - 2].hasta if n > 1 else None
    return construir_variante(variante, n, geometria(spec), spec.pasos[n - 1].hasta, previo)


def pasos_de_variante(spec) -> list:
    """Los pasos del error de una plantilla (su variante), desde el primero en que se ve hasta el último:
    el nudo terminado con el error. Cada uno, en un proceso."""
    from .procesos import mapa
    v = spec.error.variante
    n0 = primer_paso_de(spec, v)
    out = [f.result() for f in mapa(_paso_de_variante, [(spec, v, p.n) for p in spec.pasos if p.n >= n0])]
    fallas = [f"Paso {r.n} con el error: {f}" for r in out for f in r.fallas]
    if fallas:
        raise TrazadoError("; ".join(fallas))
    return out


def poses_de_variante(modelo, pasos=None) -> list[PoseVideo]:
    """Las poses de todos los pasos de una plantilla con su error (`poses_plantilla`): las del bien hecho
    hasta el paso en que se empieza a ver y las de la variante desde ahí, con la cuerda de la variante."""
    import types
    pasos = pasos_de_variante(modelo.spec) if pasos is None else pasos
    n0 = pasos[0].n
    return poses_plantilla(types.SimpleNamespace(spec=modelo.spec, pasos=[*modelo.pasos[:n0 - 1], *pasos]))


def variante_quieta(spec, variante: str):
    """Una variante como se ve quieta, con la ✗, cuando es «otro error» (`otros[].variante`): el paso en
    que se completa lo que cambia (los ahorcados) o el primero en que se ve."""
    n = primer_paso_de(spec, variante)
    familia = spec.plantilla.VARIANTES[variante].split("-")[0]
    n = next((p.n for p in spec.pasos if p.n >= n and p.hasta == familia + "s"), n)
    return _paso_de_variante(spec, variante, n)


def _de_donde_parte(spec) -> int:
    if spec.error is None:
        raise TrazadoError(f"{spec.slug}: no tiene error con imagen")
    if spec.plantilla is not None:
        raise TrazadoError(f"{spec.slug}: el error de una plantilla va con las poses de su variante")
    if spec.error.paso < 2:
        raise TrazadoError(f"{spec.slug}: el error está en el primer paso y no tiene de dónde partir")
    return spec.error.paso


def pose_error(modelo) -> tuple[PoseVideo, PoseVideo]:
    """La pose de la que parte el error en el video y la del error (T21e), con la cuerda del video.
    En un nudo libre, la del paso anterior al del error y la de ese paso con la ficha del error
    (`modelo.error`). El error se ata entre las dos (`animar_error`). En una plantilla, la última pose
    igual y la del paso del error de la variante, con la cuerda de la variante."""
    if modelo.spec.error is not None and modelo.spec.plantilla is not None:
        P = poses_de_variante(modelo)
        return P[primer_paso_de(modelo.spec, modelo.spec.error.variante) - 2], P[modelo.spec.error.paso - 1]
    n = _de_donde_parte(modelo.spec)
    if modelo.error is None:
        raise TrazadoError(f"{modelo.spec.slug}: el error no se pudo construir")
    PV = {p.n: p for p in poses_video(modelo)}
    A = PV[n - 1]
    return A, pose_con_ficha(PV[n], modelo.error, previa=A.ficha)


def animar_error(spec, modelo) -> Animado:
    """El error atado con el motor, de la pose de la que parte a la suya (`pose_error`), con lo que
    se comprueba en un paso (`animar_largo`): nada a menos de dmin ni atravesándose, la cantidad de
    nodos, el largo y la secuencia declarada del error. Para volver atrás, T22b pasa los mismos
    cuadros al revés."""
    if spec.plantilla is not None:
        P = poses_de_variante(modelo)
        return juntar_tramos(_atar_plantilla(spec, P[primer_paso_de(spec, spec.error.variante) - 2:spec.error.paso]))
    A, B = pose_error(modelo)
    return _animar_largo_paso(spec, A, B)


def _atar_plantilla(spec, poses) -> list[Animado]:
    """Los tramos entre unas poses seguidas de una plantilla, cada uno en un proceso."""
    from .procesos import mapa
    return [f.result() for f in mapa(_animar_plantilla_paso, [(spec, A, B) for A, B in zip(poses[:-1], poses[1:])])]


def juntar_tramos(tramos) -> Animado:
    """Varios tramos seguidos como uno solo, con las fases «paso n»."""
    X, vis, fases, fallas = [], [], {}, []
    for t in tramos:
        f0 = max(0, len(X) - 1)
        X += list(t.X) if not X else list(t.X)[1:]
        if t.visible is not None:
            vis += list(t.visible) if not vis else list(t.visible)[1:]
        fases[f"paso {t.n}"] = (f0, len(X) - 1)
        fallas += t.fallas
    return Animado(tramos[-1].n, tramos[-1].modo, X, {}, {}, fases, fallas,
                   {"pasos": [t.medidas for t in tramos]}, visible=vis or None)


def pasos_con_error(spec) -> list:
    """Los pasos que siguen al del error, con los mismos cruces al revés: el nudo terminado con el
    error. Se construyen como cualquier paso (con el motor, si está la opción), cada uno en un
    proceso. Si la especificación trae su trazado (`error.terminado`), van con él. Falla si no lo trae y
    a un paso no le queda ninguno de esos cruces, como el último de la eslinga de andamio."""
    if spec.plantilla is not None:
        return [r for r in pasos_de_variante(spec) if r.n > spec.error.paso]
    from dataclasses import replace

    from .cruces import etiqueta
    from .errores import invertir
    from .libre import construir_paso
    from .procesos import mapa
    n = _de_donde_parte(spec)
    e = spec.error
    siguientes = [p for p in spec.pasos if p.n > n]
    for p in siguientes if not e.terminado else ():
        if not {etiqueta(t) for t in p.secuencia} & set(e.invierte):
            raise TrazadoError(f"{spec.slug}: el paso {p.n} no tiene los cruces del error "
                               f"({', '.join(e.invierte)}); su terminado con el error necesita su trazado")
    args = [(p if e.terminado else replace(p, secuencia=invertir(p.secuencia, e.invierte)), spec.anfitrion,
             spec.cuerdas) for p in (e.terminado or siguientes)]
    out = [f.result() for f in mapa(construir_paso, args)]
    fallas = [f"Paso {r.n} con el error: {f}" for r in out for f in r.fallas]
    if fallas:
        raise TrazadoError("; ".join(fallas))
    return out


def poses_con_error(modelo, pasos=None) -> list[PoseVideo]:
    """Las poses del nudo terminado con el error, desde la del error: cada una, la pose del paso
    bien hecho con la ficha del paso con el error (`pose_con_ficha`). `pasos` son los de
    `pasos_con_error`, si ya están."""
    if modelo.spec.plantilla is not None:
        return poses_de_variante(modelo)[modelo.spec.error.paso - 1:]
    A, E = pose_error(modelo)
    pasos = pasos_con_error(modelo.spec) if pasos is None else pasos
    PV = {p.n: p for p in poses_video(modelo)}
    out = [E]
    propios = {p.n: p for p in modelo.spec.error.terminado}
    for r in pasos:
        if r.n in propios:
            out.append(pose_con_trazado(PV[r.n], r, propios[r.n], previa=out[-1].ficha))
        else:
            out.append(pose_con_ficha(PV[r.n], r, previa=out[-1].ficha))
    return out


def terminar_con_error(spec, modelo, pasos=None) -> list[Animado]:
    """El nudo terminado con el error, atado con el motor desde la pose del error, paso por paso y
    cada tramo en un proceso, con lo que se comprueba en cada paso (`animar_largo`). El último
    cuadro es el nudo terminado con el error, del que parte su uso (nudos/fisica/usar.py)."""
    from .procesos import mapa
    PE = poses_con_error(modelo, pasos)
    if spec.plantilla is not None:
        return _atar_plantilla(spec, PE)
    args = [(spec, A, B) for A, B in zip(PE[:-1], PE[1:])]
    return [f.result() for f in mapa(_animar_largo_paso, args)]


def falla(spec, modelo, pasos=None, terminado=None):
    """El uso del error (`spec.error.uso`, nudos/fisica/usar.py) con el nudo bien hecho (la última
    pose del video) y con el terminado con el error (la última de `poses_con_error`, o `terminado`),
    con la misma utilería y las mismas manos: (bien, mal), cada uno un `Usado`."""
    from .fisica.usar import usar_error
    if spec.error is None or spec.error.uso is None:
        raise TrazadoError(f"{spec.slug}: el error no dice cómo se usa el nudo (`uso`)")
    bien = poses_video(modelo)[-1]
    mal = poses_con_error(modelo, pasos)[-1].X if terminado is None else terminado
    return usar_error(spec.error.uso, bien.X, np.asarray(mal, float), bien.h)


def aplicacion(spec, modelo):
    """La aplicación del video (`video.aplicacion.escena`) con el motor, desde el nudo apretado
    (nudos/fisica/usar.py): una `Aplicacion`, con sus cuadros y si el lazo abraza la utilería. La de
    «En la práctica», como el toldo del as de guía en el árbol, la da `practica.aplicacion`: va
    aparte, para que la huella del atado del video (el cierre de este módulo) no cambie con ella."""
    from .fisica.usar import aplicar
    ap = spec.video.aplicacion if spec.video is not None else None
    if ap is None:
        raise TrazadoError(f"{spec.slug}: no tiene aplicación (`video.aplicacion`)")
    final = modelo.apretado if modelo.apretado is not None else modelo.pasos[-1]
    return aplicar(ap.escena, np.asarray(final.puntos, float), float(modelo.pasos[-1].h))
