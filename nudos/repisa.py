"""«En la práctica» de la eslinga de andamio (T21e): la repisa colgada en la cocina de T22c.

La escena empieza con la tabla ya colgada y vacía, con una eslinga en cada punta; bajan de arriba, de
fuera del cuadro, dos tazas y una olla, una tras otra, y con cada una las eslingas se tensan y la
tabla sigue horizontal (el diseño, en `tasks/t/t21e.md`, A; Gabriel lo aprobó el 29 nov).

**La cuerda.** Cada eslinga es una sola cuerda: su firme sube por delante de la tabla y su chicote por
detrás, y se unen con un as de guía cerca de la tabla, como en las fotos de Gabriel; de ahí sube una
sola cuerda, y otro as de guía, con su gaza alrededor del palo, la cuelga de él. Los dos as de guía
son el apretado del piloto, en una pose fija (`cuerpo`): un giro rígido, nunca un espejo, con la gaza
cambiada por los dos lados de la eslinga, abajo, y por una vuelta al palo, arriba (`parte_fija`).

**Lo que hace el motor.** Simula una eslinga, la de la punta derecha, en el marco de la ficha, con la
tabla quieta, desde el nudo terminado del video (el paso 4) hasta donde sus dos lados entran al as de
guía (`partida`). Esos nodos los lleva un ancla, que es el as de guía: un cuerpo con un solo grado de
libertad, sube o baja, con la masa y el peso de lo que carga (`_ConAncla`). En el marco de la ficha
el ancla sube hasta que la cuerda la aguanta; en el mundo, la tabla baja eso y el as de guía, la
cuerda de arriba y el palo quedan quietos. La otra eslinga repite los mismos cuadros girada media
vuelta. La tabla queda horizontal porque las dos son iguales: que no gira lo muestra la falla de la
eslinga, donde la tabla es un cuerpo.

La tabla va en el aire: en el marco del motor la ficha está subida ALTO, para que la mesa (z = 0)
quede lejos y la cuerda que pasa por debajo no roce contra ella.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .fisica.atar import (DMIN_MOVIMIENTO, ENDEREZAR, FPS, RAYLEIGH, RESORTE_MANO, SUBDIVIDIR, SUBPASOS,
                          _mesa_y_anfitrion, comprobar)
from .fisica.integrador import GRAVEDAD, Sistema
from .libre import TrazadoError
from .practica import Mesa, _T, _hermite, _Rz, _segmentos, _suave

ALTO = 60.0            # d: lo que la ficha va subida en el marco del motor

# El as de guía, en el plano de su ficha (el firme hacia +y, la gaza hacia −y).
CORTE_Y = 0.0          # d: los lados de la gaza se cortan donde pasan por esta y
CORTE_FIRME = 10.0     # d: y el firme, donde pasa por esta
NODOS_ANCLA = 3        # nodos de cada lado que lleva el ancla: dan la dirección con que salen del nudo

# Las medidas, en el marco de la ficha de la eslinga (la punta en x = 0, el centro del corte en y = 0).
SOBRE_TABLA = 12.0     # d: de la cara de arriba de la tabla a donde los lados entran al as de guía
GIRO_LADO = 1.5        # d: el radio con que cada lado da la vuelta para subir, al salir de la eslinga
AFUERA = 9.0           # d: y dónde empieza a darla, por delante y por detrás
HUECO_PALO = 11.0      # d: del corte de los lados del as de guía de arriba al eje del palo
CHICOTE_ARRIBA = 6.5   # d: lo que el chicote del de arriba pasa del corte: entero, llegaría al palo
PEGADO = 0.02          # d: lo que la gaza de arriba va separada del palo, además de tocarlo

# La carga.
PESO_TABLA = 11.3      # N: la tabla de 9,6 × 2,4 × 100 cm, de pino
PESO_TAZA = 1.5        # N
PESO_OLLA = 8.0        # N: la olla chica, con lo que lleva
FRENO = 0.7            # N·s/d: lo que frena al ancla (con el peso de la tabla, baja a 8 d/s como mucho)
EPS_QUIETO = 1e-4      # d por subpaso: debajo de esto el roce es estático. Con el de siempre (1e-3), la
                       # cuerda cargada y quieta seguía corriendo 0,15 d/s (el roce suavizado deja
                       # correr un poco a cada contacto); con este, 0,02
CUELGA = 1.5           # s: lo que tarda en entrar el peso de la tabla, antes de la escena
ASIENTA = 2.0          # s: y lo que se espera después, hasta que todo queda quieto

# La escena, en s.
QUIETA = 1.0           # la tabla colgada y vacía
COSA = 1.5             # cada cosa que baja
ENTRE = 0.4            # entre una y la siguiente
ENTRA = 0.4            # lo que tarda en entrar su peso, desde que se apoya
FINAL = 2.5            # quieto, después de la última
COSAS = (("taza-2", PESO_TAZA), ("taza-3", PESO_TAZA), ("olla-3", PESO_OLLA))
DELANTE = 20.0         # d: bajan por delante del palo, que está justo encima de la tabla
ARRIBA = 170.0         # d: y salen de esto por encima de la tabla
ENTRA_A = 14.0         # d: por encima de la tabla, a donde entran antes de apoyarse


# --------------------------------------------------------------------------
# El as de guía en una pose fija
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Cuerpo:
    """El as de guía apretado, sin su gaza, en el plano de su ficha: del firme a donde el primer lado
    de la gaza sale del nudo (`baja`), y de donde el segundo vuelve a entrar a la punta del chicote
    (`sube`), cada una con los nodos cada h."""
    baja: np.ndarray
    sube: np.ndarray
    h: float

    @property
    def centro(self) -> np.ndarray:
        """El punto del nudo en el plano x = 0, a media altura de sus dos lados en el corte."""
        return np.array([0.0, 0.0, (self.baja[-1, 2] + self.sube[0, 2]) / 2])


def _remuestrear(P, h: float) -> np.ndarray:
    """La polilínea P cada h (o apenas menos, para que el último tramo mida lo mismo)."""
    P = np.asarray(P, float)
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(1, int(round(l[-1] / h)))
    s = np.linspace(0.0, l[-1], n + 1)
    return np.column_stack([np.interp(s, l, P[:, j]) for j in range(3)])


def cuerpo(A, h: float) -> Cuerpo:
    """El as de guía apretado A (sus puntos, del firme al chicote) sin su gaza: el primer lado se
    corta donde, después del nudo, baja de CORTE_Y, y el segundo donde vuelve a subir de ella antes
    de entrar."""
    A = np.asarray(A, float)
    y = A[:, 1]
    lejos = int(np.argmin(y))                        # el fondo de la gaza
    i = next((k for k in range(lejos, 0, -1) if y[k - 1] > CORTE_Y >= y[k]), None)
    j = next((k for k in range(lejos, len(A) - 1) if y[k] <= CORTE_Y < y[k + 1]), None)
    f = next((k for k in range(1, len(A)) if y[k] <= CORTE_FIRME), None)
    if i is None or j is None or f is None or not f < i < j:
        raise TrazadoError("el as de guía apretado no tiene la gaza donde se esperaba")

    def en(k):
        t = (CORTE_Y - y[k]) / (y[k + 1] - y[k])
        return A[k] + t * (A[k + 1] - A[k])

    return Cuerpo(_remuestrear(np.vstack([A[f:i], en(i - 1)]), h),
                  _remuestrear(np.vstack([en(j), A[j + 1:]]), h), float(h))


# Los ejes del as de guía en el marco de la eslinga, por columnas: hacia dónde van su x, su y y su z.
# Abajo, el primer lado (el del firme, en +x) va hacia delante (−y) y el firme, hacia arriba. Arriba, la
# gaza va hacia arriba y el firme baja. Los dos son giros (determinante 1), nunca espejos.
ABAJO = np.column_stack([(0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (-1.0, 0.0, 0.0)])
ARRIBA_ = np.column_stack([(0.0, 1.0, 0.0), (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0)])


def colocar(P, giro, centro, en) -> np.ndarray:
    """Los puntos P del plano de la ficha, girados, con `centro` llevado a `en`."""
    return (np.asarray(P, float) - np.asarray(centro, float)) @ np.asarray(giro, float).T + np.asarray(en, float)


def _unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _corto(sube, y: float) -> np.ndarray:
    """La vuelta al nudo y el chicote, con la punta cortada donde pasa de −y hacia la gaza."""
    k = int(np.argmax(sube[:, 1]))                   # el chicote, después de rodear el firme
    i = next((j for j in range(k, len(sube)) if sube[j, 1] < -y), len(sube))
    return sube[:i]


def vuelta_al_palo(c: Cuerpo, radio: float, hueco: float = HUECO_PALO) -> np.ndarray:
    """La gaza del as de guía de arriba, en el plano de su ficha: del primer lado al segundo, por fuera
    del palo, que es un círculo de `radio` (con la cuerda) en (0, −hueco)."""
    C = np.array([0.0, -float(hueco)])
    p0, p1 = c.baja[-1], c.sube[0]
    t0, t1 = _unit(c.baja[-1] - c.baja[-4]), _unit(c.sube[3] - c.sube[0])
    a = np.linspace(0.0, -math.pi, 181)              # de la derecha a la izquierda, por abajo
    arco = C + radio * np.column_stack([np.cos(a), np.sin(a)])
    z = np.linspace(p0[2], p1[2], len(arco))
    arco = np.column_stack([arco, z])
    e0, e1 = _unit(arco[1] - arco[0]), _unit(arco[-1] - arco[-2])
    return np.vstack([p0, _hermite(p0, t0, arco[0], e0), arco, _hermite(arco[-1], e1, p1, t1), p1])


# --------------------------------------------------------------------------
# La cuerda
# --------------------------------------------------------------------------
@dataclass
class Colgada:
    """Una eslinga colgada, en el marco de la ficha subido ALTO: dónde está el as de guía de abajo
    (`en`, a donde va el `centro` del cuerpo), cuántos nodos de cada lado lleva el ancla y la cuerda de
    partida del motor, que va de un lado al otro."""
    cuerpo: Cuerpo
    en: np.ndarray
    x0: np.ndarray
    ancla: np.ndarray       # los nodos que lleva el ancla


def _sale(X, k: int, hacia, centro_y: float, radio: float) -> np.ndarray:
    """Un lado de la eslinga, del nodo X[k] (a AFUERA de la tabla, ya lejos del seno) a `hacia`: da la
    vuelta con `radio` alrededor de (centro_y, z) y sube derecho. En el plano (y, z), y la x va pareja."""
    p = X[k]
    s = 1.0 if centro_y > 0 else -1.0
    c = np.array([p[1], p[2] + radio])
    q = np.array([hacia[1], hacia[2]])
    # De abajo del círculo, por fuera, hasta la tangente que va a `hacia`.
    d = q - c
    L, fi = float(np.linalg.norm(d)), math.atan2(d[1], d[0])
    beta = math.acos(min(1.0, radio / L))
    fin = fi - s * beta
    ini = -math.pi / 2
    if s > 0:
        while fin < ini:
            fin += 2 * math.pi
    else:
        while fin > ini:
            fin -= 2 * math.pi
    a = np.linspace(ini, fin, max(8, int(abs(fin - ini) * radio / 0.1)))
    yz = np.vstack([c + radio * np.column_stack([np.cos(a), np.sin(a)]), q])
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(yz, axis=0), axis=1))])
    x = p[0] + (hacia[0] - p[0]) * l / l[-1]
    return np.column_stack([x, yz])


def partida(X, h: float, c: Cuerpo, tab) -> Colgada:
    """La cuerda de partida: la eslinga terminada del video (`X`, en el marco de la ficha) con los
    lados subidos. Cada lado sale de la eslinga por donde sale en la ficha, acostado sobre la mesa, da
    la vuelta a AFUERA de la tabla y sube derecho hasta el as de guía, que va a SOBRE_TABLA de la tabla,
    encima de la 1 y la 3. Va floja: el ancla, al subir, se lleva lo que sobra."""
    X = np.asarray(X, float) + np.array([0.0, 0.0, ALTO])
    fuera = np.abs(X[:, 1])
    i = next(k for k in range(len(X)) if fuera[k] <= AFUERA)
    j = next(k for k in range(len(X) - 1, -1, -1) if fuera[k] <= AFUERA)
    x_medio = (X[i, 0] + X[j, 0]) / 2
    en = np.array([x_medio, 0.0, ALTO + tab.zc + tab.grueso / 2 + SOBRE_TABLA])
    baja = colocar(c.baja, ABAJO, c.centro, en)
    sube = colocar(c.sube, ABAJO, c.centro, en)
    n = NODOS_ANCLA
    lado_f = _sale(X, i, baja[-1], -1.0, GIRO_LADO)[::-1]
    lado_c = _sale(X, j, sube[0], 1.0, GIRO_LADO)
    P = np.vstack([_remuestrear(lado_f, h)[1:], X[i + 1:j], _remuestrear(lado_c, h)[:-1]])
    x0 = np.vstack([baja[-n:], P, sube[:n]])
    return Colgada(c, en, x0, np.concatenate([np.arange(n), np.arange(len(x0) - n, len(x0))]))


def parte_fija(c: Cuerpo, en, palo_z: float, radio_palo: float) -> tuple[np.ndarray, np.ndarray]:
    """Lo que no simula el motor, en el marco de la eslinga, con el as de guía de abajo en `en` y el
    eje del palo a la altura `palo_z`, encima de él: de la punta del chicote del as de guía de arriba
    al primer lado de la eslinga (sin los NODOS_ANCLA del ancla), y del segundo lado a la punta del
    chicote del de abajo."""
    n = NODOS_ANCLA
    baja = colocar(c.baja, ABAJO, c.centro, en)
    sube = colocar(c.sube, ABAJO, c.centro, en)
    arriba = np.array([en[0], en[1], palo_z - HUECO_PALO])
    gaza = vuelta_al_palo(c, radio_palo + 0.5 + PEGADO)
    # El as de guía de arriba se recorre al revés: de la punta de su chicote a su firme, que baja.
    P = np.vstack([_corto(c.sube, CHICOTE_ARRIBA)[::-1], gaza[::-1][1:-1], c.baja[::-1]])
    P = colocar(P, ARRIBA_, c.centro, arriba)
    if P[-1, 2] <= baja[0, 2] + 1.0:
        raise TrazadoError("entre el palo y la tabla no caben los dos as de guía: la tabla tiene que bajar")
    # La cuerda que sube: una cúbica del firme de uno al del otro, que están casi en la misma línea.
    t0, t1 = _unit(P[-1] - P[-4]), _unit(baja[3] - baja[0])
    medio = _hermite(P[-1], t0, baja[0], t1)
    uno = np.vstack([P, medio, baja[:len(baja) - n]])
    return _remuestrear(uno, c.h), sube[n:]


# --------------------------------------------------------------------------
# El motor: el ancla que carga
# --------------------------------------------------------------------------
class _ConAncla(Sistema):
    """La cuerda con un ancla: los `nodos` van con resortes de rigidez k a su lugar en ella (`base`),
    y ella es un cuerpo con un solo grado de libertad, su altura r, con masa, freno y la carga, que la
    sube. r es cuadrática en la energía, así que se despeja: la energía es la de la cuerda con el mejor
    r, y en el Hessiano quedan ligadas las alturas de los nodos."""

    def __init__(self, varillas, malla, nodos, base, k, r, vr, masa, freno, carga, dt, **kw):
        super().__init__(varillas, malla, **kw)
        self.nodos, self.base, self.k = np.asarray(nodos, int), np.asarray(base, float), float(k)
        self.A = masa / dt ** 2 + freno / dt
        self.r0 = (masa / dt ** 2 * (r + dt * vr) + freno / dt * r) / self.A
        self.carga = float(carga)

    def altura(self, x) -> float:
        s = np.asarray(x, float).reshape(self.N, 3)[self.nodos, 2] - self.base[:, 2]
        return float((self.k * s.sum() + self.A * self.r0 + self.carga) / (self.k * len(s) + self.A))

    def fuerza(self, x) -> float:
        """Con cuánto tira la cuerda del ancla, hacia abajo."""
        s = np.asarray(x, float).reshape(self.N, 3)[self.nodos, 2] - self.base[:, 2]
        return float(self.k * (self.altura(x) * len(s) - s.sum()))

    def elastica(self, x, orden: int = 2, proyectar: bool = False):
        import scipy.sparse as sp
        res = super().elastica(x, orden, proyectar)
        X = np.asarray(x, float).reshape(self.N, 3)
        d = X[self.nodos] - self.base
        r = self.altura(x)
        d[:, 2] -= r
        E = 0.5 * self.k * float(np.sum(d * d)) + 0.5 * self.A * (r - self.r0) ** 2 - self.carga * r
        if orden == 0:
            return res + E
        En, gn, Hn = res
        g = np.zeros((self.N, 3))
        g[self.nodos] = self.k * d
        if orden == 1:
            return En + E, gn + g.ravel(), None
        n = len(self.nodos)
        i = (3 * self.nodos[:, None] + np.arange(3)).ravel()
        B = np.zeros((3 * n, 3 * n))
        B[np.arange(3 * n), np.arange(3 * n)] = self.k
        z = 3 * np.arange(n) + 2
        B[np.ix_(z, z)] -= self.k ** 2 / (n * self.k + self.A)
        f, c = np.meshgrid(i, i, indexing="ij")
        H = sp.csr_matrix((B.ravel(), (f.ravel(), c.ravel())), shape=Hn.shape)
        return En + E, gn + g.ravel(), Hn + H


@dataclass
class Tirada:
    """Lo que da `cargar`: la cuerda en cada cuadro, la altura del ancla y con cuánto tira de ella la
    cuerda en cada uno, los estados de en medio (para `comprobar`) y los pasos de Newton."""
    X: list
    r: list
    F: list
    medio: dict
    newton: int = 0


def cargar(x0, ancla, carga, cuadros: int, solido, masa=None, v0=None, r0: float = 0.0, vr0: float = 0.0,
           base=None, memoria=None, largos=None, material=None, registro=None) -> tuple[Tirada, dict]:
    """La cuerda x0 tirada por el ancla (sus nodos `ancla`) con `carga(t)` newtons hacia arriba, en
    `cuadros` cuadros a 60 por segundo, con su peso, el roce y la memoria que se va olvidando. La masa
    del ancla es la de lo que carga (`masa(t)`, por omisión la de la carga). Da los cuadros y el estado
    final, para seguir desde ahí."""
    from .fisica.asentar import material_de
    from .fisica.contacto import rigidez_barrera
    from .fisica.usar import TOL_USO, VISC_USO
    from .fisica.varilla import Varilla
    material = material or material_de(1.0)
    g = GRAVEDAD / material.diametro_m
    x = np.array(x0, float)
    v = np.zeros_like(x) if v0 is None else np.array(v0, float)
    ancla = np.asarray(ancla, int)
    base = x[ancla].copy() if base is None else np.asarray(base, float)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1) if largos is None else np.asarray(largos, float)
    memoria = Varilla.curvatura_de(x) if memoria is None else memoria
    malla = _mesa_y_anfitrion(x, solido)
    f_max = max(carga(i / FPS) for i in range(cuadros + 1))
    kappa = rigidez_barrera(max(1.0, f_max * float(largos.mean())))
    decae = math.exp(-1.0 / (FPS * ENDEREZAR))
    masa = masa or (lambda t: max(carga(t), 1.0) / g)
    r, vr, F = float(r0), float(vr0), 0.0
    out = Tirada([x.copy()], [r], [0.0], {})

    def avanzar(x, v, r, vr, t, dt, var, i, ultimo, nivel=0):
        sis = _ConAncla([var], malla, ancla, base, RESORTE_MANO, r, vr, masa(t + dt), FRENO, carga(t + dt), dt,
                        kappa=kappa, roce=True, eps_roce=EPS_QUIETO, tol_fuerza=TOL_USO)
        p = sis.paso(x, v, dt=dt, viscosidad=VISC_USO, rayleigh=RAYLEIGH)
        out.newton += p.iteraciones
        if nivel < SUBDIVIDIR and malla.paso_libre(x, p.x, malla.dmin * DMIN_MOVIMIENTO) < 1.0:
            x, v, r, vr, _ = avanzar(x, v, r, vr, t, dt / 2, var, i, False, nivel + 1)
            return avanzar(x, v, r, vr, t + dt / 2, dt / 2, var, i, ultimo, nivel + 1)
        r1 = sis.altura(p.x)
        if not ultimo:
            out.medio.setdefault(i, []).append(p.x.copy())
        return p.x, p.v, r1, (r1 - r) / dt, sis.fuerza(p.x)

    dt = 1.0 / (FPS * SUBPASOS)
    for i in range(1, cuadros + 1):
        memoria = memoria * decae
        var = Varilla(largos, material, curvatura=memoria)
        for j in range(SUBPASOS):
            x, v, r, vr, F = avanzar(x, v, r, vr, (i - 1 + j / SUBPASOS) / FPS, dt, var, i, j == SUBPASOS - 1)
        out.X.append(x.copy())
        out.r.append(r)
        out.F.append(F)
        if registro is not None:
            registro(i, x, r, F)
    return out, {"v0": v, "r0": r, "vr0": vr, "base": base, "memoria": memoria, "largos": largos}


def _rampa(t: float, desde: float, dura: float) -> float:
    return float(_suave((t - desde) / dura))


# --------------------------------------------------------------------------
# La escena
# --------------------------------------------------------------------------
def tiempos() -> tuple[dict, int]:
    """Las fases de la escena, en cuadros, y cuántos cuadros tiene."""
    q = lambda s: int(round(s * FPS))   # noqa: E731
    f, fases = q(QUIETA), {"colgada": (0, q(QUIETA))}
    for k, (nombre, _) in enumerate(COSAS):
        fases[nombre] = (f, f + q(COSA))
        f += q(COSA) + (q(ENTRE) if k < len(COSAS) - 1 else 0)
    fases["quieta"] = (f, f + q(ENTRA) + q(FINAL))
    return fases, fases["quieta"][1] + 1


def carga_en(fases: dict, t: float) -> float:
    """Lo que carga cada eslinga en el tiempo t de la escena: la mitad de la tabla y de lo que ya se
    apoyó, cada cosa en ENTRA s desde que se apoya."""
    p = PESO_TABLA
    for nombre, peso in COSAS:
        p += peso * _rampa(t, fases[nombre][1] / FPS, ENTRA)
    return p / 2


def abraza_tabla(X, tab) -> float:
    """Cuántas vueltas da la cuerda alrededor del eje de la tabla (en el marco del motor): lo que no
    puede cambiar mientras no se salga por la punta."""
    X = np.asarray(X, float)
    a = np.unwrap(np.arctan2(X[:, 2] - tab.zc, X[:, 1]))
    return float((a[-1] - a[0]) / (2 * math.pi))


def simular(X, h: float, c: Cuerpo, anfitrion, aviso=print):
    """La eslinga terminada X colgada y cargada: la partida, la espera antes de la escena (sin verse) y
    la escena. Da la partida, el sólido del motor, la tirada de la escena y las fallas."""
    import time

    from .anfitrion import Tablon
    tab = Tablon(anfitrion)
    en_ficha = Tablon(anfitrion)
    tab.zc += ALTO
    col = partida(X, h, c, en_ficha)
    fallas = [f"la partida: {f}" for f in comprobar([col.x0], tab)]
    t = time.time()
    n0 = int(round((CUELGA + ASIENTA) * FPS))
    antes, e = cargar(col.x0, col.ancla, lambda s: PESO_TABLA / 2 * _rampa(s, 0.0, CUELGA), n0, tab)
    aviso(f"  colgar la tabla: el ancla sube {antes.r[-1]:.2f} d y la cuerda tira {antes.F[-1]:.2f} N, "
          f"{time.time() - t:.0f} s")
    fases, n = tiempos()
    t = time.time()
    escena, _ = cargar(antes.X[-1], col.ancla, lambda s: carga_en(fases, s), n - 1, tab, **e)
    aviso(f"  la escena: {n} cuadros, {time.time() - t:.0f} s")
    fallas += [f"colgar: {f}" for f in comprobar(antes.X, tab, medio=antes.medio)]
    fallas += [f"la escena: {f}" for f in comprobar(escena.X, tab, medio=escena.medio)]
    return col, tab, antes, escena, fallas


def juntar(col: Colgada, escena: Tirada, palo_sobre_tabla: float, radio_palo: float, tab):
    """La cuerda entera en cada cuadro de la escena, en el marco de la ficha: lo que simula el motor y
    la parte fija, que en ese marco sube con el ancla. El palo queda a `palo_sobre_tabla` del centro de
    la tabla en el último cuadro. Da los cuadros y lo que baja la tabla en cada uno hasta el final."""
    c = col.cuerpo
    r_fin = escena.r[-1]
    en_fin = col.en + np.array([0.0, 0.0, r_fin])
    uno, dos = parte_fija(c, en_fin, tab.zc + palo_sobre_tabla, radio_palo)
    X = []
    for x, r in zip(escena.X, escena.r):
        z = np.array([0.0, 0.0, r - r_fin])
        X.append(np.vstack([uno + z, x, dos + z]) - np.array([0.0, 0.0, ALTO]))
    return X, [r_fin - r for r in escena.r]


def _camino_de(fin, frac: float) -> np.ndarray:
    """Dónde va una cosa que baja, con el lugar `fin` (donde se apoya): de ARRIBA, por delante del
    palo, hasta ENTRA_A sobre la tabla; entra y se apoya. Con las esquinas redondeadas."""
    fin = np.asarray(fin, float)
    P = np.array([fin + (0.0, -DELANTE, ARRIBA), fin + (0.0, -DELANTE, ENTRA_A + 10.0),
                  fin + (0.0, -DELANTE * 0.8, ENTRA_A + 2.0), fin + (0.0, -DELANTE * 0.35, ENTRA_A - 2.0),
                  fin + (0.0, 0.0, ENTRA_A - 8.0), fin])
    l = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    s = _suave(frac) * l[-1]
    u = np.linspace(0.0, l[-1], 200)
    Q = np.column_stack([np.interp(u, l, P[:, j]) for j in range(3)])
    # Suave: sin codos en las esquinas, y quieto en las dos puntas.
    k = 12
    R = np.vstack([np.repeat(Q[:1], k, axis=0), Q, np.repeat(Q[-1:], k, axis=0)])
    w = np.hanning(2 * k + 1)
    w /= w.sum()
    S = np.column_stack([np.convolve(R[:, j], w, mode="valid") for j in range(3)])
    S[0], S[-1] = Q[0], Q[-1]
    return np.array([np.interp(s, u, S[:, j]) for j in range(3)])


def movimientos(cocina, baja: list) -> dict:
    """La matriz de la tabla y de cada cosa en cada cuadro, sobre su lugar en la cocina (la identidad
    al final): la tabla baja `baja[k]` desde el cuadro k hasta el final, y cada cosa llega y después va
    con ella."""
    fases, n = tiempos()
    out = {"tabla-repisa": np.array([_T((0.0, 0.0, baja[k])) for k in range(n)])}
    for nombre, _ in COSAS:
        fin = np.asarray(cocina.objeto(nombre).datos["en"], float)
        a, b = fases[nombre]
        M = np.empty((n, 4, 4))
        for k in range(n):
            u = float(np.clip((k - a) / max(b - a, 1), 0.0, 1.0))
            z = baja[min(max(k, b), n - 1)] if k >= b else baja[b]
            M[k] = _T(_camino_de(fin + (0.0, 0.0, z), u) - fin)
        out[nombre] = M
    return out


def marcos(cocina) -> list[tuple[str, np.ndarray]]:
    """El marco de la ficha de cada eslinga en el mundo, con la tabla en su lugar (el final): la de la
    punta derecha (+x), como en la ficha, y la de la izquierda, la misma girada media vuelta."""
    from .anfitrion import Tablon
    from .spec import cargar as cargar_spec
    zc = Tablon(cargar_spec("eslinga-de-andamio").anfitrion).zc
    d = cocina.objeto("tabla-repisa").datos
    cx, cy, cz = (float(v) for v in d["centro"])
    medio = float(d["largo"]) / 2
    der = _T((cx + medio, cy, cz)) @ _T((0.0, 0.0, -zc))
    izq = _T((cx - medio, cy, cz)) @ _Rz(math.pi) @ _T((0.0, 0.0, -zc))
    return [("derecha", der), ("izquierda", izq)]


def choques(mov: dict, cocina, X, juntas, cada: int = 2, holgura: float = 0.05) -> list[str]:
    """Lo que se atraviesa en la escena, mirado cada `cada` cuadros: las tazas y la olla (cilindros
    parados) con el palo, los postes, la tabla, las cuerdas y unas con otras. La tabla y una cosa que ya
    está apoyada en ella no cuentan."""
    fases, n = tiempos()
    palo = cocina.objeto("palo-repisa").datos
    pa, pb, pr = np.asarray(palo["a"], float), np.asarray(palo["b"], float), float(palo["r"])
    postes = [o.datos for o in cocina.objetos if o.nombre.startswith("poste-repisa")]
    t = cocina.objeto("tabla-repisa").datos
    tc, tl, ta, tg = np.asarray(t["centro"], float), float(t["largo"]), float(t["ancho"]), float(t["grueso"])
    malas = {}

    def anota(clave, k, cuanto):
        if clave not in malas:
            malas[clave] = (k, round(float(cuanto), 2))

    cosas = {nombre: (np.asarray(cocina.objeto(nombre).datos["en"], float), float(cocina.objeto(nombre).datos["r"]),
                      float(cocina.objeto(nombre).datos.get("alto", 10.0))) for nombre, _ in COSAS}
    for k in range(0, n, cada):
        C = {nm: (mov[nm][k][:3, :3] @ p + mov[nm][k][:3, 3], r, alto) for nm, (p, r, alto) in cosas.items()}
        tabla = tc + mov["tabla-repisa"][k][:3, 3]
        cuerdas = [np.asarray(X[k][::4], float) @ J["matriz"][k][:3, :3].T + J["matriz"][k][:3, 3] for J in juntas]
        for nm, (p, r, alto) in C.items():
            # El palo, acostado a lo largo de x, encima de la tabla.
            z0, z1 = p[2], p[2] + alto
            dy = abs(p[1] - pa[1])
            if z1 > pa[2] - pr + holgura and z0 < pa[2] + pr - holgura and dy < r + pr - holgura:
                anota((nm, "palo-repisa"), k, r + pr - dy)
            for q in postes:
                d = math.hypot(p[0] - q["en"][0], p[1] - q["en"][1])
                if d < r + q["r"] - holgura and z0 < q["alto"]:
                    anota((nm, "poste"), k, r + q["r"] - d)
            if abs(p[0] - tabla[0]) < tl / 2 + r and abs(p[1] - tabla[1]) < ta / 2 + r - holgura:
                arriba = tabla[2] + tg / 2
                if z0 < arriba - holgura and z1 > tabla[2] - tg / 2:
                    anota((nm, "tabla-repisa"), k, arriba - z0)
            for cu in cuerdas:
                m = (cu[:, 2] > z0 - 0.4) & (cu[:, 2] < z1 + 0.4)
                if m.any():
                    d = np.hypot(cu[m, 0] - p[0], cu[m, 1] - p[1]).min()
                    if d < r + 0.5 - holgura:
                        anota((nm, "cuerda"), k, r + 0.5 - d)
        nombres = sorted(C)
        for i, a in enumerate(nombres):
            for b in nombres[i + 1:]:
                (p, r, alto), (q, s, alto2) = C[a], C[b]
                if p[2] < q[2] + alto2 - holgura and q[2] < p[2] + alto - holgura:
                    d = math.hypot(p[0] - q[0], p[1] - q[1])
                    if d < r + s - holgura:
                        anota((a, b), k, r + s - d)
    return [f"{a} y {b} se atraviesan desde el cuadro {k} ({cuanto} d)" for (a, b), (k, cuanto) in malas.items()]


def armar(col: Colgada, tab, antes: Tirada, escena: Tirada, fallas, cocina) -> Mesa:
    """La escena entera, como la mesa del amarre (`practica.Mesa`): la cuerda en cada cuadro, en el
    marco de la ficha; las dos eslingas, con su matriz en cada cuadro; la tabla y las cosas; las fases,
    las fallas y las medidas."""
    from .fisica.calidad import largo, medir
    fallas = list(fallas)
    d = cocina.objeto("tabla-repisa").datos
    palo = cocina.objeto("palo-repisa").datos
    X, baja = juntar(col, escena, float(palo["a"][2]) - float(d["centro"][2]), float(palo["r"]), tab)
    fases, n = tiempos()
    juntas = []
    for nombre, M in marcos(cocina):
        juntas.append({"nombre": f"eslinga-{nombre}", "matriz": np.array([_T((0.0, 0.0, b)) @ M for b in baja]),
                       "atado": np.arange(n, dtype=np.int32)})
    mov = movimientos(cocina, baja)
    fallas += choques(mov, cocina, X, juntas)
    # La cuerda entera contra sí misma, con la parte fija: donde se junta con lo que simula el motor.
    fallas += [f"la cuerda entera: {f}" for f in comprobar([X[0] + (0, 0, ALTO), X[-1] + (0, 0, ALTO)][:1], tab)]
    Ls = np.array([largo(x) for x in X])
    Ls = Ls / Ls[0]
    if Ls.min() < 0.995 or Ls.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {Ls.min():.4f} a {Ls.max():.4f}; el máximo es ±0,5 %")
    giros = [abraza_tabla(x, tab) for x in (col.x0, escena.X[0], escena.X[-1])]
    if max(giros) - min(giros) > 0.25:
        fallas.append(f"la cuerda cambió de vueltas alrededor de la tabla: {[round(g, 2) for g in giros]}")
    q = medir(X, FPS)
    for que in ("brincos", "picos", "temblores"):
        if q[que]:
            fallas.append(f"{que}: {q[que]}")
    f = lambda nombre: fases[nombre][1]   # noqa: E731
    bajo = {}
    for k, (nombre, _) in enumerate(COSAS):
        sig = fases[COSAS[k + 1][0]][1] if k + 1 < len(COSAS) else n - 1
        bajo[nombre] = round(baja[f(nombre)] - baja[sig], 3)
    medidas = {"cuadros": n, "segundos": round(n / FPS, 2), "nodos": len(X[0]), "sube al colgar": round(antes.r[-1], 3),
               "tira": [round(escena.F[k], 2) for k in (1, f("taza-3"), f("olla-3"), n - 1)], "baja con cada una": bajo,
               "largo": (round(float(Ls.min()), 5), round(float(Ls.max()), 5)), "vueltas": [round(g, 3) for g in giros],
               "aceleracion": q["aceleracion"], "newton": antes.newton + escena.newton}
    return Mesa(X, None, juntas, mov, fases, fallas, medidas, n)


def repisa_colgante(spec, modelo, aviso=print) -> Mesa:
    """La escena `repisa-colgante` de la eslinga de andamio: la eslinga terminada del video y los dos as
    de guía del piloto, colgada y cargada con el motor."""
    from .animar import poses_video
    from .construir import construir
    from .spec import cargar as cargar_spec
    from .utileria import lugar
    P = poses_video(modelo)[-1]
    guia = construir(cargar_spec("as-de-guia"))
    final = guia.apretado if guia.apretado is not None else guia.pasos[-1]
    c = cuerpo(final.puntos, float(P.h))
    col, tab, antes, escena, fallas = simular(P.X, float(P.h), c, spec.anfitrion, aviso)
    return armar(col, tab, antes, escena, fallas, lugar("cocina"))


PRACTICAS = {"repisa-colgante": repisa_colgante}   # como practica.PRACTICAS, en su propio módulo: así
                                                   # la del árbol y la mesa no se vuelven a atar por ella
