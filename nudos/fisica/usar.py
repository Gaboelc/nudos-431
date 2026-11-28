"""El uso de un nudo terminado (T21e): su falla en el video, con el error y bien hecho.

El motor usa el nudo como se usa con cuerda real: una mano tira de la cuerda a una velocidad, pero
con una fuerza máxima, sobre la mesa y con la utilería fija, como el poste parado que pasa por la
gaza. No hay guía. La cuerda lleva su peso, el roce (con la mesa, con la utilería y consigo misma) y
una memoria de su forma que se va olvidando en ENDEREZAR s, como la cuerda suelta de T21c, y lo que
pasa lo decide el motor: si el nudo aguanta, la mano se detiene; si se corre o se deshace, la mano
sigue. El mismo uso, con la misma mano y la misma fuerza, se le da al nudo con el error y al bien
hecho.

- `Mano`: los nodos que toma, hacia dónde tira, a qué velocidad, con cuánta fuerza y hasta dónde.
- `PosteParado`: un cilindro parado sobre la mesa en (x, y), la utilería más simple.
- `usar`: los cuadros del uso a 60 por segundo, comprobados como los del atado (`comprobar`).
- `tirar_del_firme`: el uso `tirar-del-firme` (el as de guía): un poste parado dentro de la gaza
  y una mano que tira del firme, alejándose de él.
- `usar_error`: el uso que pide el error de la especificación, con el nudo bien hecho y con el
  error.

Lo probado antes de diseñarlo (T21e, 28 nov), con el as de guía en pasos cuasiestáticos: el bien
hecho se aprieta (el firme corre 9,9 d) y se detiene con sus 7 cruces; el de la gaza al revés se
vuelca, queda corredizo, se cierra contra el poste y se deshace.

Unidades: diámetros, newtons y segundos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from .asentar import material_de
from .atar import (ENDEREZAR, FPS, RAYLEIGH, RESORTE_MANO, SUBPASOS, Cuadros, _mesa_y_anfitrion,
                   _subpaso, comprobar)
from .contacto import cilindro, rigidez_barrera
from .integrador import Sistema
from .varilla import Varilla

VEL_MANO = 10.0         # d/s: la mano que tira
ARRANQUE = 0.5          # s: lo que tarda la mano en llegar a su velocidad (de quinto grado)
FRENAR = 3.0            # d: la mano frena en esto antes del final de su recorrido
ANTES = 0.3             # s quieto antes de que la mano tire
DETENIDA = 1.0          # s con la mano detenida: el nudo aguantó y el uso termina
LENTA = 0.2             # d/s: más despacio que esto, la mano está detenida
QUIETA = 0.3            # s: con la mano al final de su recorrido y la cuerda quieta tanto tiempo, termina
CUERDA_QUIETA = 0.5     # d/s: más despacio que esto, la cuerda está quieta
DESHECHO = 0.5          # s: sin ningún cruce tanto tiempo, el nudo se deshizo y el uso termina
CONTAR_CADA = 6         # cuadros: cada cuántos se cuentan los cruces
VISC_USO = 0.003        # N·s/d por nodo: el aire (al atar, 0,2), casi nada, para que la cuerda siga a la
                        # mano: con 300 nodos corriendo a 10 d/s frena 9 N, menos que lo que tira la mano.
                        # Lo que se zafa lo frena Rayleigh.
POSTE_RADIO = 3.0       # d: el poste parado de `tirar-del-firme` (2,4 cm con la cuerda de 8 mm)
POSTE_ALTO = 14.0       # d
POSTE_LIBRE = 1.5       # d: lo que queda, como poco, entre el poste y la cuerda al empezar
FUERZA_FIRME = 20.0     # N: con lo que tira la mano en `tirar-del-firme`
RECORRIDO_FIRME = 50.0  # d: lo más que la mano tira del firme
TOMA_FIRME = 3          # nodos del firme que toma la mano, desde su punta
MAXIMO = 8.0            # s: lo más que dura un uso


def _suave5(x):
    x = min(max(float(x), 0.0), 1.0)
    return x ** 3 * (x * (6 * x - 15) + 10)


@dataclass
class Mano:
    """Una mano que tira de unos nodos de la cuerda: hacia `direccion` (unitario), a `velocidad`,
    con `fuerza` como mucho y hasta `recorrido`. Es un resorte de `rigidez` por nodo hacia donde
    está la mano, que no se adelanta más de lo que da esa fuerza: si la cuerda no la sigue, la
    mano se detiene."""
    nodos: np.ndarray
    direccion: np.ndarray
    velocidad: float = VEL_MANO
    fuerza: float = FUERZA_FIRME
    recorrido: float = math.inf
    rigidez: float = RESORTE_MANO

    def __post_init__(self):
        self.nodos = np.asarray(self.nodos, int)
        d = np.asarray(self.direccion, float)
        self.direccion = d / np.linalg.norm(d)

    def rapidez(self, t: float, avance: float, antes: float = ANTES) -> float:
        """Lo que querría avanzar la mano por segundo en el tiempo t, habiendo avanzado `avance`:
        quieta hasta `antes`, arranca de quinto grado en ARRANQUE s y frena en FRENAR d antes del
        final de su recorrido."""
        if t <= antes:
            return 0.0
        v = self.velocidad * _suave5((t - antes) / ARRANQUE)
        falta = self.recorrido - avance
        if falta <= 0:
            return 0.0
        return min(v, self.velocidad * math.sqrt(falta / FRENAR))


@dataclass(frozen=True)
class PosteParado:
    """Un poste parado sobre la mesa, con el eje en (x, y), de `radio` y `alto`: la utilería del
    uso `tirar-del-firme` y del toldo. La cuerda no pasa por encima de él."""
    x: float
    y: float
    radio: float = POSTE_RADIO
    alto: float = POSTE_ALTO

    def mallas_motor(self, adentro: float) -> list:
        return [cilindro((self.x, self.y, self.alto / 2), (0, 0, 1), self.radio - adentro, self.alto)]

    def penetracion(self, X) -> float:
        """Cuánto entra el eje de la cuerda en el poste, más allá de donde lo toca (0 si no entra)."""
        X = np.asarray(X, float)
        d = np.hypot(X[:, 0] - self.x, X[:, 1] - self.y)
        m = X[:, 2] < self.alto
        return float(max(0.0, (self.radio + 0.5 - d[m]).max())) if m.any() else 0.0

    def datos(self) -> dict:
        """Lo que necesita el render para dibujarlo."""
        return {"tipo": "poste-parado", "x": self.x, "y": self.y, "radio": self.radio, "alto": self.alto}

    def malla(self, nombre: str = "poste", lados: int = 48) -> dict:
        """Su malla para dibujarlo, como las del anfitrión (`prueba_atar.mallas_anfitrion`, las de
        escena.js): el costado y la tapa de arriba, de madera, con su `nombre`."""
        t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
        c, sn = np.cos(t), np.sin(t)
        abajo = np.column_stack([self.x + self.radio * c, self.y + self.radio * sn, np.zeros(lados)])
        arriba = abajo + np.array([0.0, 0.0, self.alto])
        P = np.vstack([abajo, arriba, arriba, [[self.x, self.y, self.alto]]])
        N = np.vstack([np.column_stack([c, sn, np.zeros(lados)])] * 2
                      + [np.tile([0.0, 0.0, 1.0], (lados + 1, 1))])
        F = []
        for i in range(lados):
            j = (i + 1) % lados
            F += [(i, j, lados + j), (i, lados + j, lados + i), (2 * lados + i, 2 * lados + j, 3 * lados)]
        return {"nombre": nombre, "rol": "madera", "color": COLOR_MADERA, "rugosidad": 0.62, "metal": 0.0,
                "pos": P.ravel().tolist(), "nor": N.ravel().tolist(), "idx": np.asarray(F).ravel().tolist()}


COLOR_MADERA = "#c8a27a"   # la del anfitrión en render/escena.js


def utileria(solido) -> list[dict]:
    """Las mallas de la utilería de un uso, cada una con su nombre, para dibujarla (T22b)."""
    return [solido.malla()] if hasattr(solido, "malla") else []


class _ConManos(Sistema):
    """El sistema de la cuerda con las manos que tiran con una fuerza máxima. Cada nodo de una mano
    va hacia su meta con un resorte de rigidez k que, a lo largo de la dirección de la mano, no tira
    más que k·e0 (se satura: la energía es la de Huber) y de costado tira siempre: si la cuerda no
    sigue a la mano, la tira con su fuerza máxima y nada más. `manos` son (nodos, metas, dirección,
    k, e0)."""

    def __init__(self, varillas, malla, manos, **kw):
        super().__init__(varillas, malla, **kw)
        self.manos = manos

    def elastica(self, x, orden: int = 2, proyectar: bool = False):
        import scipy.sparse as sp
        r = super().elastica(x, orden, proyectar)
        X = np.asarray(x, float).reshape(self.N, 3)
        E = 0.0
        g = np.zeros((self.N, 3))
        filas, cols, vals = [], [], []
        for nodos, metas, d, k, e0 in self.manos:
            dif = metas - X[nodos]
            e = dif @ d
            p = dif - np.outer(e, d)
            sat = e > e0
            E += 0.5 * k * float(np.sum(p * p)) + float(np.sum(np.where(sat, k * e0 * e - 0.5 * k * e0 * e0,
                                                                         0.5 * k * e * e)))
            if orden == 0:
                continue
            g[nodos] -= k * p + np.where(sat, k * e0, k * e)[:, None] * d
            if orden == 2:
                dd = np.outer(d, d)
                for i, s in zip(nodos, sat):
                    B = k * (np.eye(3) - dd) + (0.0 if s else k) * dd
                    f, c = np.divmod(np.arange(9), 3)
                    filas.append(3 * i + f)
                    cols.append(3 * i + c)
                    vals.append(B.ravel())
        if orden == 0:
            return r + E
        En, gn, Hn = r
        gn = gn + g.ravel()
        if orden == 1:
            return En + E, gn, None
        if filas:
            Hm = sp.csr_matrix((np.concatenate(vals), (np.concatenate(filas), np.concatenate(cols))),
                               shape=Hn.shape)
            Hn = Hn + Hm
        return En + E, gn, Hn


ADELANTE = 1.0          # d: lo más que la meta de una mano se adelanta a la cuerda que toma
# N: Newton termina con las fuerzas por debajo de esto. Con 1e-6, como al atar, y la cuerda casi sin
# amortiguar, la búsqueda en línea se quedaba partiendo el paso por debajo del redondeo: 28 veces
# más evaluaciones para el mismo resultado.
TOL_USO = 1e-5


@dataclass
class Usado:
    """Los cuadros de un uso, comprobados: la cuerda en cada cuadro (el primero es el nudo antes de
    usarlo), dónde está cada mano en cada cuadro, la utilería, las fases, las fallas y las medidas.
    Como un `Animado` de nudos/animar.py, a 60 cuadros por segundo. `utileria` son las mallas para
    dibujarla, cada una con su nombre, y `movimientos`, por nombre, su matriz 4×4 en cada cuadro;
    lo que no está ahí no se mueve (la identidad)."""
    X: list
    manos: list
    solido: object
    fases: dict
    fallas: list
    medidas: dict = field(default_factory=dict)
    utileria: list = field(default_factory=list)
    movimientos: dict = field(default_factory=dict)


def usar(x0, manos: list[Mano], solido=None, maximo: float = MAXIMO, antes: float = ANTES,
         material=None) -> Usado:
    """Los cuadros del nudo x0 usado por las `manos`, sobre la mesa y con la utilería `solido`, a
    60 por segundo. Termina cuando las manos se detienen DETENIDA s (el nudo aguantó), cuando el
    nudo se deshizo (DESHECHO s sin ningún cruce, visto desde arriba), cuando las manos llegan al
    final de su recorrido y la cuerda queda quieta, o a los `maximo` s. Los cuadros se comprueban
    como los del atado (`comprobar`, con los subpasos del motor)."""
    from ..cruces import encontrar_cruces
    material = material or material_de(1.0)
    x = np.array(x0, float)
    N = len(x)
    v = np.zeros_like(x)
    dt = 1.0 / (FPS * SUBPASOS)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1)
    malla = _mesa_y_anfitrion(x, solido)
    kappa = rigidez_barrera(max(1.0, max(m.fuerza for m in manos) * float(largos.mean())))
    memoria = Varilla.curvatura_de(x)
    decae = math.exp(-1.0 / (FPS * ENDEREZAR))
    H = [x[m.nodos].mean(axis=0) for m in manos]
    off = [x[m.nodos] - H[a] for a, m in enumerate(manos)]

    def donde(y):
        """Dónde está cada mano: en lo que toma de la cuerda y."""
        return [(y[m.nodos] - off[a]).mean(axis=0) for a, m in enumerate(manos)]

    avance = [0.0] * len(manos)
    out = Cuadros(X=[x.copy()])
    lugares = [donde(x)]
    fuerza_max = [0.0] * len(manos)
    detenida = quieta = sin_cruces = 0
    h = float(largos.mean())
    cruces = [len(encontrar_cruces(x, h))]
    fin, por = None, "tiempo"
    tira_desde = None
    for i in range(1, int(round(maximo * FPS)) + 1):
        memoria = memoria * decae
        var = Varilla(largos, material, curvatura=memoria)

        def armar(metas, var=var):
            hs = [(m.nodos, metas[m.nodos], m.direccion, m.rigidez, m.fuerza / (m.rigidez * len(m.nodos)))
                  for m in manos]
            return _ConManos([var], malla, hs, fijos=(), kappa=kappa, roce=True, tol_fuerza=TOL_USO)

        antes_C = donde(x)
        for j in range(1, SUBPASOS + 1):
            t = (i - 1 + j / SUBPASOS) / FPS
            m0, m1 = x.copy(), x.copy()
            C = donde(x)
            for a, m in enumerate(manos):
                m0[m.nodos] = H[a] + off[a]
                Hn = H[a] + m.rapidez(t, avance[a], antes) * dt * m.direccion
                # Si la cuerda no la sigue, la meta no se aleja más de ADELANTE: tira con su fuerza
                # máxima igual (el resorte se satura).
                adelante = float((Hn - C[a]) @ m.direccion)
                if adelante > ADELANTE:
                    Hn = Hn - (adelante - ADELANTE) * m.direccion
                avance[a] += float((Hn - H[a]) @ m.direccion)
                H[a] = Hn
                m1[m.nodos] = H[a] + off[a]
            x, v = _subpaso(armar, m0, m1, malla, x, x.copy(), v, dt, out, i, ultimo=j == SUBPASOS,
                            visc=VISC_USO, rayleigh=RAYLEIGH)
            for a, (m, c) in enumerate(zip(manos, donde(x))):
                e0 = m.fuerza / (m.rigidez * len(m.nodos))
                f = m.rigidez * len(m.nodos) * min(max(float((H[a] - c) @ m.direccion), 0.0), e0)
                fuerza_max[a] = max(fuerza_max[a], f)
        out.X.append(x.copy())
        ahora = donde(x)
        lugares.append(ahora)
        t = i / FPS
        if tira_desde is None and any(m.rapidez(t, 0.0, antes) > 0 for m in manos):
            tira_desde = i - 1
        rap_mano = max(float(np.linalg.norm(c - c0)) * FPS for c, c0 in zip(ahora, antes_C))
        rap_cuerda = float(np.max(np.linalg.norm(out.X[-1] - out.X[-2], axis=1))) * FPS
        arrancada = t > antes + ARRANQUE
        detenida = detenida + 1 if arrancada and rap_mano < LENTA and not all(
            av >= m.recorrido - 1e-6 for av, m in zip(avance, manos)) else 0
        al_final = all(av >= m.recorrido - 1e-6 for av, m in zip(avance, manos))
        quieta = quieta + 1 if al_final and rap_cuerda < CUERDA_QUIETA else 0
        if i % CONTAR_CADA == 0:
            cruces.append(len(encontrar_cruces(x, h)))
            sin_cruces = sin_cruces + CONTAR_CADA if cruces[-1] == 0 else 0
        if detenida >= round(DETENIDA * FPS):
            fin, por = i, "detenida"
            break
        if cruces[0] > 0 and sin_cruces >= round(DESHECHO * FPS):
            fin, por = i, "deshecho"
            break
        if quieta >= round(QUIETA * FPS):
            fin, por = i, "recorrido"
            break
    fin = len(out.X) - 1 if fin is None else fin
    fases = {"quieto": (0, tira_desde if tira_desde is not None else fin)}
    if tira_desde is not None:
        fases["usar"] = (tira_desde, fin)
    fallas = comprobar(out.X, solido, medio=out.medio)
    from .calidad import largo as largo_de
    L0 = float(largos.sum())
    Ls = np.array([largo_de(y) for y in out.X]) / L0
    # Lo que avanzó cada mano: lo que se corrió la cuerda que toma, a lo largo de su dirección.
    corrido = [float((c - c0) @ m.direccion) for c, c0, m in zip(lugares[-1], lugares[0], manos)]
    medidas = {"cuadros": len(out.X), "segundos": round((len(out.X) - 1) / FPS, 2), "termina": por,
               "avance": [round(a, 2) for a in corrido], "fuerza_max": [round(f, 1) for f in fuerza_max],
               "cruces": (cruces[0], len(encontrar_cruces(out.X[-1], h))),
               "largo": (round(float(Ls.min()), 4), round(float(Ls.max()), 4)), "newton": out.newton}
    if Ls.min() < 0.995 or Ls.max() > 1.005:
        fallas.append(f"el largo de la cuerda va de {Ls.min():.4f} a {Ls.max():.4f} del de partida; "
                      "el máximo es ±0,5 %")
    return Usado(out.X, lugares, solido, fases, fallas, medidas, utileria(solido))


# --------------------------------------------------------------------------
# Los usos
# --------------------------------------------------------------------------
def _dentro(Q, P) -> np.ndarray:
    """Qué puntos de Q (M, 2) están dentro del polígono cerrado P (n, 2), vistos desde arriba."""
    x, y = Q[:, 0][:, None], Q[:, 1][:, None]
    x1, y1 = P[:, 0][None], P[:, 1][None]
    x2, y2 = np.roll(P[:, 0], -1)[None], np.roll(P[:, 1], -1)[None]
    cruza = (y1 > y) != (y2 > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
    return (np.sum(cruza & (x < xc), axis=1) % 2) == 1


def centro_de_lazo(X, h: float) -> tuple[np.ndarray, float]:
    """El punto que, visto desde arriba, queda más lejos de la cuerda dentro del lazo más grande del
    nudo (la gaza del as de guía), y su distancia a la cuerda: ahí va el poste. El lazo es la cuerda
    entre los dos pasos de un cruce."""
    from scipy.spatial import cKDTree

    from ..cruces import encontrar_cruces
    X = np.asarray(X, float)
    s = np.arange(len(X)) * h
    mejor = None
    for c in encontrar_cruces(X, h):
        a, b = sorted((c.sa, c.sb))
        P = X[(s >= a) & (s <= b), :2]
        if len(P) < 4:
            continue
        area = 0.5 * abs(float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])))
        if mejor is None or area > mejor[0]:
            mejor = (area, P)
    if mejor is None:
        raise ValueError("el nudo no tiene ningún lazo donde poner el poste")
    P = mejor[1]
    (x0, y0), (x1, y1) = P.min(axis=0), P.max(axis=0)
    gx, gy = np.meshgrid(np.arange(x0, x1, 0.25), np.arange(y0, y1, 0.25))
    Q = np.column_stack([gx.ravel(), gy.ravel()])
    Q = Q[_dentro(Q, P)]
    if not len(Q):
        raise ValueError("el lazo más grande no tiene lugar adentro")
    d = cKDTree(X[:, :2]).query(Q)[0]
    j = int(np.argmax(d))
    return Q[j], float(d[j])


def tirar_del_firme(X, h: float, poste: PosteParado | None = None) -> tuple[list[Mano], PosteParado]:
    """El uso `tirar-del-firme`: un poste parado dentro de la gaza (el lazo más grande), de
    POSTE_RADIO o menos si no cabe con POSTE_LIBRE alrededor, y una mano que toma la punta del firme
    (TOMA_FIRME nodos) y tira alejándose del nudo, a VEL_MANO, con FUERZA_FIRME como mucho y hasta
    RECORRIDO_FIRME. Con `poste`, ese (el mismo para el nudo con el error y el bien hecho)."""
    X = np.asarray(X, float)
    if poste is None:
        c, dist = centro_de_lazo(X, h)
        radio = min(POSTE_RADIO, dist - 0.5 - POSTE_LIBRE)
        if radio < 1.0:
            raise ValueError(f"en la gaza no cabe un poste: queda a {dist:.2f} d de la cuerda")
        poste = PosteParado(float(c[0]), float(c[1]), radio)
    lejos = min(len(X) - 1, int(round(5.0 / h)))
    d = X[0, :2] - X[lejos, :2]
    direccion = np.append(d / np.linalg.norm(d), 0.0)
    mano = Mano(np.arange(TOMA_FIRME), direccion, VEL_MANO, FUERZA_FIRME, RECORRIDO_FIRME)
    return [mano], poste


def usar_error(uso: str, bien, mal, h: float) -> tuple[Usado, Usado]:
    """El uso `uso` (el de la especificación del error) con el nudo bien hecho y con el error, con
    la misma utilería y las mismas manos: (bien, mal)."""
    if uso == "tirar-del-firme":
        manos_b, poste = tirar_del_firme(bien, h)
        manos_m, _ = tirar_del_firme(mal, h, poste)
        ub, um = usar(bien, manos_b, poste), usar(mal, manos_m, poste)
        # Lo que dice la falla: el bien hecho aguanta (la mano se detiene, con sus cruces, y la gaza
        # sigue alrededor del poste) y el del error no traba y se deshace.
        if ub.medidas["termina"] != "detenida" or ub.medidas["cruces"][1] != ub.medidas["cruces"][0]:
            ub.fallas.append(f"bien hecho, el nudo no aguantó el tirón ({ub.medidas['termina']}, cruces "
                             f"{ub.medidas['cruces'][0]} → {ub.medidas['cruces'][1]})")
        if not abraza(ub.X[-1], h, poste):
            ub.fallas.append("bien hecho, la gaza no sigue alrededor del poste")
        if um.medidas["termina"] == "detenida":
            um.fallas.append("con el error, el nudo aguantó el tirón: la falla no se ve")
        return ub, um
    raise ValueError(f"el uso «{uso}» todavía no lo arma el motor (T21e, segunda tanda)")


def abraza(X, h: float, poste: PosteParado) -> bool:
    """Si el lazo más grande del nudo (la gaza), visto desde arriba, rodea el eje del poste."""
    from ..cruces import encontrar_cruces
    X = np.asarray(X, float)
    s = np.arange(len(X)) * h
    lazos = []
    for c in encontrar_cruces(X, h):
        a, b = sorted((c.sa, c.sb))
        P = X[(s >= a) & (s <= b), :2]
        if len(P) >= 4:
            lazos.append(P)
    return any(bool(_dentro(np.array([[poste.x, poste.y]]), P)[0]) for P in lazos)


# --------------------------------------------------------------------------
# Las aplicaciones (T22a: el nudo trabaja)
# --------------------------------------------------------------------------
# El nudo apretado se coloca con un giro rígido sobre la utilería, con la madera pasando por su lazo,
# y sus puntas se alargan hasta las anclas. La cuerda empieza floja, se tensa cuando entra la carga y
# el nudo aguanta. No se comprueba la secuencia vista desde arriba (con carga, el nudo se para): que
# nada se atraviese (`comprobar`) y que el lazo abrace la utilería (`abraza`). Lo que queda fuera del
# cuadro (la cuerda hasta la esquina del toldo, el toldo) lo dibuja T22b.
TOLDO_POSTE = (3.5, 40.0)   # d: el radio y el alto del poste clavado (5,6 cm y 32 cm)
TOLDO_CABO = 40.0           # d: lo que se alarga el cabo (el firme) desde la punta de la ficha
TOLDO_FLOJO = 0.75          # la mano del toldo empieza a esta parte del largo del cabo, desde el nudo
TOLDO_SUBE = math.radians(35.0)   # hacia dónde tira el toldo: arriba, a 35° de la tierra
TOLDO_FUERZA = 30.0         # N: lo que tira el toldo
TOLDO_VEL = 8.0             # d/s


@dataclass
class Aplicacion:
    """Lo que da una aplicación: el uso con sus cuadros, la dirección en que sigue la cuerda fuera
    del cuadro desde la última mano (hasta la esquina del toldo, por ejemplo), si el lazo abraza
    la utilería al terminar y cuántos nodos se le agregaron al principio a la cuerda del video
    (`alargado`, el cabo): su nodo j es el j + alargado de la aplicación, en σ = (j − alargado)·h."""
    usado: Usado
    hacia: np.ndarray
    abraza: bool
    alargado: int = 0


def _alargar_firme(X, h: float, largo: float, flojo: float):
    """La cuerda X con el firme alargado `largo` d sobre la mesa, como sigue en la ficha, pero
    flojo: el firme nuevo va de la punta del firme de la ficha hacia afuera hasta `flojo` de su
    largo, con lo demás en una comba acostada (sin(πu)², sin codos en las puntas). Da la cuerda,
    con los nodos nuevos al principio, y cuántos son."""
    X = np.asarray(X, float)
    lejos = min(len(X) - 1, int(round(5.0 / h)))
    d = X[0, :2] - X[lejos, :2]
    d /= np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]])
    n = int(math.ceil(largo / h))
    D = n * h * flojo
    # La comba con el largo que falta: se busca su alto con bisección.
    u = np.linspace(0.0, 1.0, 2001)

    def curva(A):
        return np.column_stack([u * D, A * np.sin(math.pi * u) ** 2])

    lo, hi = 0.0, n * h
    for _ in range(60):
        A = (lo + hi) / 2
        C = curva(A)
        L = float(np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1)))
        lo, hi = (A, hi) if L < n * h else (lo, A)
    C = curva((lo + hi) / 2)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    sig = np.arange(1, n + 1) * h
    px, py = np.interp(sig, s, C[:, 0]), np.interp(sig, s, C[:, 1])
    nuevos = np.column_stack([X[0, 0] + px * d[0] + py * nrm[0], X[0, 1] + px * d[1] + py * nrm[1],
                              np.full(n, X[0, 2])])
    return np.vstack([nuevos[::-1], X]), n


def toldo(X, h: float) -> Aplicacion:
    """La aplicación `toldo` (el as de guía): la gaza alrededor de un poste clavado en la tierra
    (TOLDO_POSTE, en el centro de la gaza) y el cabo, alargado TOLDO_CABO y flojo, hacia la esquina
    del toldo. La mano del toldo lo lleva hacia arriba (TOLDO_SUBE) hasta que tira con TOLDO_FUERZA:
    el cabo se tensa y la gaza no se cierra. `X` es el nudo apretado."""
    X = np.asarray(X, float)
    c, dist = centro_de_lazo(X, h)
    radio, alto = TOLDO_POSTE
    radio = min(radio, dist - 0.5 - POSTE_LIBRE)
    poste = PosteParado(float(c[0]), float(c[1]), radio, alto)
    Y, n = _alargar_firme(X, h, TOLDO_CABO, TOLDO_FLOJO)
    lejos = min(len(X) - 1, int(round(5.0 / h)))
    d = X[0, :2] - X[lejos, :2]
    d /= np.linalg.norm(d)
    hacia = np.array([d[0] * math.cos(TOLDO_SUBE), d[1] * math.cos(TOLDO_SUBE), math.sin(TOLDO_SUBE)])
    # La mano va de la punta del cabo hacia donde quedaría con el cabo estirado hacia la esquina, y
    # más allá: se detiene cuando tira con TOLDO_FUERZA.
    largo_cabo = float(np.sum(np.linalg.norm(np.diff(Y[:n + 1], axis=0), axis=1)))
    meta = Y[n] + (largo_cabo + 15.0) * hacia
    camino = meta - Y[:TOMA_FIRME].mean(axis=0)
    mano = Mano(np.arange(TOMA_FIRME), camino, TOLDO_VEL, TOLDO_FUERZA, float(np.linalg.norm(camino)))
    u = usar(Y, [mano], poste)
    ok = abraza(u.X[-1], h, poste)
    if not ok:
        u.fallas.append("al terminar, la gaza no rodea el poste")
    u.medidas["abraza"] = ok
    return Aplicacion(u, hacia, ok, n)


APLICACIONES = {"toldo": toldo}


def aplicar(escena: str, X, h: float) -> Aplicacion:
    """La aplicación de una escena de `guion.ESCENAS` con el nudo apretado X."""
    if escena not in APLICACIONES:
        raise ValueError(f"la escena «{escena}» todavía no la arma el motor (T21e, segunda tanda)")
    return APLICACIONES[escena](X, h)
