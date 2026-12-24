"""Las cuatro telas de las escenas de los 33 que mueve el viento, con el motor (Gabriel, 23 dic: «Las cuatro»).

En su lugar (`nudos/lugares.py`) son mallas quietas. Aquí cada una sale de esa misma malla, con las mismas caras y la misma
uv, y la mueve `fisica.conjunto` con el viento de su escena:

- **la bandera** (`bandera`): sujeta de sus dos ojales, con la cinta de la orilla del asta, que va tensa entre ellos;
- **la tienda** (`tienda`): el techo, los aleros y las paredes, cosidos; quietos, las puntas de la cumbrera, los seis
  puntos del alero donde van los vientos, las esquinas, el borde de la puerta y lo cosido al piso;
- **la toalla** (`toalla`): doblada sobre la cuerda del tendedero, con sus dos mitades;
- **la lona de la leña** (`lona_de_la_lena`): apretada por las tres piedras y tirada de su cuarta esquina, con la pila y
  la tierra debajo.

Cada función da una `Tela`, con la posición de sus vértices en cada cuadro, en el orden de su malla. La tienda, la toalla y
la lona empiezan en calma y en la forma aprobada, la que se ve quieta antes del viento; la bandera entra ya volando
(`PREVIO`). Qué escena mueve cuál, y con qué viento, está en `pieza.py`.

En la tienda y en la lona la tela encierra aire, y el viento la infla y la aprieta (`fisica.telas.aire_en_cuerpo`); en las
demás la empuja.

Unidades: diámetros (8 mm), newtons y segundos; el aire, en m/s.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

import ipctk
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree

from .. import lugares as L
from ..fisica.acoplado import MallaAcoplada
from ..fisica.conjunto import Conjunto, Contacto, PiezaLona, Suelo, Union
from ..fisica.tela import Lona, _malla
from ..fisica.telas import Apoyo, Capas, ConApoyos, LonaCosida, Pano, aire_en_cuerpo, isometrica
from ..fisica.viento import Campo, Racha

FPS, SUBPASOS = 60, 2
PREVIO = 4.0            # s: el viento, antes del primer cuadro
Z = np.array([0.0, 0.0, 1.0])

# La bandera: poliéster de 110 g/m².
BANDERA = {"gramaje": 0.11, "k_estirar": 40.0, "k_cortar": 6.0, "flexion": 0.004, "blando": 0.3, "dobladillo": 2.0}
BANDERA_AIRE = {"capa": 0.15, "interno": 0.007}
CINTA_K, CINTA_N = 1500.0, 20.0    # N/d y N: la cinta de la orilla del asta, y lo que tira de ella la driza
CINTA_FLEXION = 0.10    # N·d: lo que esa cinta, doblada y cosida, resiste doblarse
K_OJAL = 400.0          # N/d
# La tienda: lona de algodón de 300 g/m², con la costura de la cumbrera más fuerte.
TIENDA = {"gramaje": 0.30, "k_estirar": 100.0, "k_cortar": 15.0, "flexion": 0.02, "blando": 0.3, "tensa": 0.998}
TIENDA_N = (29, 16, 2, 4, 13, 9)   # las celdas: a lo largo (más una), en la caída del techo, en el alero, en la pared del
                        # costado, y las de las paredes de los extremos (a lo alto y de la puerta a la orilla)
ESCUADRA = 3.0          # N/d: lo que las costuras del techo con las paredes de los extremos resisten cerrarse
COSTURA = 6.0           # lo que la costura de la cumbrera es más rígida que la lona
PALO_AIRE = 0.6         # d: lo que hay en la aprobada entre los palos y las paredes de los extremos (`lugares.tienda`)
PALO_LIBRE = 0.45       # d: a cuánto del palo de atrás se para su pared cuando el viento la empuja
PALO_ANCHO = 15.0       # d: hasta dónde, a cada lado del palo, llega ese tope en el dibujo
PUNTA_PUERTA = 166.0    # d: por encima de aquí, junto a la punta de la puerta y al palo, la lona no se mueve
# La toalla: algodón de 450 g/m².
TOALLA = {"gramaje": 0.45, "k_estirar": 25.0, "k_cortar": 2.5, "flexion": 0.002, "blando": 0.3}
TOALLA_SEPARA = 0.3     # d: lo que se apartan sus dos mitades
TOALLA_FUNDE = 2.0      # s: lo que tarda en pasar de la forma aprobada a la suya: colgada con el motor queda a 6 cm de ella
# La lona de la leña: polietileno de 150 g/m², como el toldo.
LONA = {"gramaje": 0.15, "k_estirar": 50.0, "k_cortar": 5.0, "flexion": 0.02, "blando": 0.3}
LONA_ROCE = 0.4
LONA_PROPIO = {"dmin": 0.3, "dhat": 0.3, "kappa": 0.2}     # d, d y N: a qué distancia de sí misma se para, y con cuánto
LONA_CUELGA = 10.0      # d: el péndulo más corto con que vuelve a su forma, junto al borde de la pila
PIEDRA_R = 5.5          # d: lo que aprieta cada piedra a su alrededor


# --------------------------------------------------------------------------
# Lo común
# --------------------------------------------------------------------------
@dataclass
class Tela:
    """Una tela movida por el motor: la posición de sus vértices en cada cuadro (`X`, (cuadros, n, 3)), a 60 por segundo y
    en el orden de la malla aprobada, con sus caras; y lo que costó y midió."""
    nombre: str
    X: np.ndarray
    caras: np.ndarray
    medidas: dict = field(default_factory=dict)


@dataclass(eq=False)
class PiezaCerrada(PiezaLona):
    """Una tela que encierra aire, con las caras hacia afuera."""

    def aire(self, X, V, campo, t: float, rho: float):
        W = np.zeros_like(X) if campo is None else campo.velocidad(X, t)
        return aire_en_cuerpo(self.lona.normales(X), self.lona.area_m2, V, W, rho, self.cn, self.ct, self.capa)


def ya_sopla(campo):
    """El mismo viento, que ya soplaba mucho antes del primer cuadro. El que cambia de lado (`escenas33.viento.Gira`, en el nudo
    aguja) empieza a girar en su fase, como el destorcedor de la escena; antes sopla de frente."""
    if hasattr(campo, "angulo"):
        return type(campo)(ya_sopla(campo.campo), lambda t: campo.angulo(max(t, 0.0)))
    return replace(campo, desde=-1000.0)


def _guardar(c: Conjunto, ruta, X: list, f: int, dura: float, **mas) -> None:
    ruta = Path(ruta)
    nueva = ruta.with_suffix(".nueva.npz")
    antes = {} if c._x1 is None else {"x1": c._x1, "v1": c._v1, "dt1": c._dt1}
    np.savez(nueva, X=np.asarray(X, np.float32).reshape(len(X), c.N, 3), f=f, dura=dura, x=c.x, v=c.v, t=c.t,
             cuenta=[c.newton, c.sin_converger, c.partidos], **antes, **mas)
    nueva.replace(ruta)


def _retomar(c: Conjunto, ruta):
    """Pone el conjunto como estaba en `ruta`, si hay, y da lo que se llevaba."""
    if ruta is None or not Path(ruta).exists():
        return None
    with np.load(ruta) as z:
        va = {k: z[k] for k in z.files}
    if va["x"].shape != c.x.shape:
        return None
    c.x, c.v = va["x"], va["v"]
    if "x1" in va:
        c._x1, c._v1, c._dt1 = va["x1"], va["v1"], float(va["dt1"])
    return va


def mover(c: Conjunto, campo: Campo, segundos: float, previo: float = PREVIO, antes=None, aviso=print, asienta: float = 0.0,
          nombre: str = "", inicio: float = 0.0, guarda=None) -> tuple[list, dict]:
    """Los cuadros del conjunto en el viento `campo`: primero, si se pide, `asienta` s sin viento y muy frenado, para que
    la malla aprobada encuentre su equilibrio; después, `previo` s de viento que no se ven; y `segundos`, los que se dan.
    `antes(t)` mueve las anclas antes de cada subpaso. El primer cuadro es el del tiempo `inicio` del viento (0: donde
    empieza la fase del viento). Con `guarda` (un .npz), cada segundo deja ahí cómo va, y una corrida que se paró sigue
    desde ahí."""
    dt = 1.0 / (FPS * SUBPASOS)
    t0 = time.time()
    va = _retomar(c, guarda)
    frenos = np.repeat((200.0, 40.0, 10.0), int(round(asienta / 3 / dt)))
    ya = 0 if va is None else int(va.get("asentado", len(frenos)))
    if ya < len(frenos):
        va, c.aire = None, None
        for i in range(ya, len(frenos)):
            c.visc = frenos[i] * c.masa
            c.paso(dt)
            if guarda is not None and i % 15 == 14:
                _guardar(c, guarda, [], 0, 0.0, asentado=i + 1)
        c.visc = 0.0
        c.parar()
        aviso(f"  {nombre}: asentada en {time.time() - t0:.0f} s, {c.sin_converger} sin converger", flush=True)
    c.aire, c.t = campo, inicio - previo
    c.newton = c.sin_converger = c.partidos = 0
    n0, n = int(round(previo * FPS)), int(round(segundos * FPS))
    t0, X, ya, f0 = time.time(), [], 0.0, -n0
    if va is None and guarda is not None and n0:
        _guardar(c, guarda, X, -n0, 0.0)
    if va is not None:
        X, ya, f0 = list(va["X"]), float(va["dura"]), int(va["f"]) + 1
        c.t = float(va["t"])
        c.newton, c.sin_converger, c.partidos = (int(k) for k in va["cuenta"])
        aviso(f"  {nombre}: sigue desde {inicio + (f0 - 1) / FPS:.1f} s", flush=True)
    for f in range(f0, n + 1):
        if f > -n0:
            for _ in range(SUBPASOS):
                if antes is not None:
                    antes(c.t + dt)
                c.paso(dt)
        if f >= 0:
            X.append(c.x.astype(np.float32))
        if not np.all(np.isfinite(c.x)):
            raise RuntimeError(f"{nombre}: la tela se rompió en el cuadro {f}")
        if (f + n0) % FPS == 0 and f > -n0:
            if guarda is not None:
                _guardar(c, guarda, X, f, ya + time.time() - t0)
            aviso(f"  {nombre}: {inicio + f / FPS:.1f} s, {(ya + time.time() - t0) / (f + n0):.2f} s por cuadro, newton {c.newton}, "
                  f"sin converger {c.sin_converger}, partidos {c.partidos}", flush=True)
    dura = ya + time.time() - t0
    return X, {"cuadros": len(X), "nodos": c.N, "s_por_cuadro": round(dura / max(n0 + n, 1), 3),
               "subpasos": SUBPASOS * (n0 + n), "sin_converger": c.sin_converger, "partidos": c.partidos,
               "newton": round(c.newton / max(SUBPASOS * (n0 + n), 1), 2)}


def cilindro(a, b, r: float):
    """La `forma` (`fisica.telas.Apoyo`) de un palo o una cuerda derecha de a a b, de radio r."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = (b - a) / np.linalg.norm(b - a)

    def forma(P):
        q = P - a
        q = q - (q @ w)[:, None] * w
        d = np.maximum(np.linalg.norm(q, axis=1), 1e-9)
        return d - r, q / d[:, None]
    return forma


def caja(centro, mitad, canto: float):
    """La `forma` de una caja de cantos redondos."""
    centro, mitad = np.asarray(centro, float), np.asarray(mitad, float)

    def forma(P):
        d = P - centro
        s = np.where(d < 0, -1.0, 1.0)
        q = np.abs(d) - (mitad - canto)
        fuera = np.maximum(q, 0.0)
        nf = np.linalg.norm(fuera, axis=1)
        n = fuera / np.maximum(nf, 1e-9)[:, None]
        hondo = np.flatnonzero(nf <= 1e-9)
        n[hondo] = 0.0
        n[hondo, q[hondo].argmax(1)] = 1.0
        return nf + np.minimum(q.max(1), 0.0) - canto, n * s
    return forma


# --------------------------------------------------------------------------
# La bandera
# --------------------------------------------------------------------------
def lona_bandera(d: dict, n: tuple = L.BANDERA_REJILLA) -> tuple:
    """La tela de la bandera, con su cinta, y la malla: las columnas, desde la orilla del asta; las filas, desde arriba."""
    nu, nv = n
    s, v = L.rejilla_bandera(float(d["largo"]), float(d["alto"]), float(d["borde"]), n)
    m = _malla(s, v)
    lona = Lona(m, **BANDERA)
    # La cinta de la orilla: tensa de ojal a ojal (la driza tira de los dos destorcedores) y más tiesa que la tela.
    col, fila = lona.pares % nu, lona.pares // nu
    cinta = (col == 1).all(1) & (fila >= 1).all(1) & (fila <= nv - 2).all(1)
    lona.rigidez[cinta] = CINTA_K
    lona.largos = lona.largos.copy()
    lona.largos[cinta] -= CINTA_N / CINTA_K
    de = m.idx[(m.idx % nu <= 1).all(1)]
    X = np.column_stack([m.P, np.zeros(len(m.P))])
    lona.Q = (lona.Q + sp.kron(CINTA_FLEXION * isometrica(X, de), sp.identity(3))).tocsr()
    return lona, m


def bandera(d: dict, campo: Campo, segundos: float, previo: float = PREVIO, anclas=None, n: tuple = L.BANDERA_REJILLA,
            inicio: float = 0.0, aviso=print, guarda=None) -> Tela:
    """La bandera `d` (los datos de su objeto en `lugares.asta`) en el viento `campo`. `anclas(t)` da dónde están sus dos
    ojales en cada tiempo (el asta se mece, la bandera sube): sin ella, quietos."""
    nu, nv = n
    lona, m = lona_bandera(d, n)
    a0, a1, w = (np.asarray(d[k], float) for k in ("arriba", "abajo", "vuela"))
    baja = (a1 - a0) / np.linalg.norm(a1 - a0)
    borde = float(d["borde"])
    if anclas is None:
        def anclas(t):
            return a0, a1
    b0 = anclas(inicio - previo)[0]
    # Sale derecha, con una onda suave: el viento de antes de la toma le da su forma.
    P = (b0 + (m.P[:, :1] - borde) * w + (m.P[:, 1:] - borde) * baja
         + 2.0 * np.sin(np.maximum(m.P[:, :1] - 6.0, 0.0) / 30.0) * np.cross(w, baja))
    ojales = [m.vertice(1, 1), m.vertice(nv - 2, 1)]
    un = [Union(i, -1, k=K_OJAL, ancla=a) for i, a in zip(ojales, anclas(inicio - previo))]
    c = Conjunto([(PiezaLona(lona, **BANDERA_AIRE), P)], un)

    def antes(t):
        for u, a in zip(un, anclas(t)):
            u.ancla = a
    X, med = mover(c, campo, segundos, previo, antes, aviso, nombre="bandera", inicio=inicio, guarda=guarda)
    X = np.asarray(X).reshape(len(X), nv, nu, 3).transpose(0, 2, 1, 3).reshape(len(X), -1, 3)     # como `malla_bandera`
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij")
    q = (i * nv + j).ravel()
    return Tela("bandera", X, np.column_stack([q, q + nv, q + nv + 1, q + 1]), med)


def giro_de_la_orilla(X, n: tuple = L.BANDERA_REJILLA, w=(-1.0, 0.0, 0.0)) -> np.ndarray:
    """Hacia dónde sale la tela de cada ojal, en cada cuadro: el ángulo en planta desde `w`, en radianes (cuadros, 2). Con
    él giran los ojales y las argollas."""
    nu, nv = n
    G = np.asarray(X, float).reshape(len(X), nu, nv, 3)
    out = []
    for j in (1, nv - 2):
        e = G[:, 2, j] - G[:, 0, j]
        out.append(np.arctan2(w[0] * e[:, 1] - w[1] * e[:, 0], e[:, 0] * w[0] + e[:, 1] * w[1]))
    return np.unwrap(np.column_stack(out), axis=0)


# --------------------------------------------------------------------------
# La tienda
# --------------------------------------------------------------------------
def _techo(x, lado: int, f) -> np.ndarray:
    """El techo del costado `lado` como en `lugares.malla_tienda`: en x, a la parte f de la cumbrera a la costura."""
    x, f = np.asarray(x, float)[:, None], np.asarray(f, float)[None, :]
    hw, A = L.TIENDA_PARED, L.TIENDA_A
    zc = L._cumbrera_z(x)
    largo = np.hypot(A / 2, zc - hw)
    panza = L.TIENDA_PANZA * np.sin(np.pi * f) * (1 - (2 * x / L.TIENDA_L) ** 2)
    y = lado * (f * A / 2 - panza * (zc - hw) / largo)
    z = zc + f * (hw - zc) - panza * (A / 2) / largo
    return np.stack([np.broadcast_to(x, y.shape), y, z], -1)


def _nudos_tienda() -> dict:
    """Las coordenadas de las rejillas de los paños en el motor."""
    nx, mf, mg, mw, mv, mc = TIENDA_N
    f = np.linspace(0.0, 1.0, mf + 1)
    zf = L.TIENDA_H + f * (L.TIENDA_PARED - L.TIENDA_H)
    zp = np.r_[np.linspace(0.0, L.TIENDA_PARED, mw + 1)[:-1], zf[zf <= PUNTA_PUERTA][::-1]]
    return {"x": np.linspace(-L.TIENDA_L / 2, L.TIENDA_L / 2, nx), "f": f, "g": np.linspace(0.0, 1.0, mg + 1)[1:],
            "w": np.linspace(0.0, 1.0, mw + 1), "v": np.linspace(0.0, 1.0, mv + 1), "z": zp,
            "c": np.linspace(0.0, 1.0, mc + 1)}


def panos_tienda(k: dict) -> list[tuple[str, np.ndarray, np.ndarray]]:
    """Los paños de la tienda en el motor, con sus puntos puestos (los de la malla) y hacia dónde queda afuera."""
    hw, A, Lx = L.TIENDA_PARED, L.TIENDA_A, L.TIENDA_L
    x, out = k["x"], []
    for lado in (-1, 1):
        T = _techo(x, lado, k["f"])
        E = L.alero(x, lado)
        al = T[:, -1:] + k["g"][None, :, None] * (E[:, None] - T[:, -1:])
        out.append(("techo", np.concatenate([T, al], axis=1), np.array([0.0, lado, 1.0])))
        W = np.stack(np.broadcast_arrays(x[:, None], lado * A / 2, hw * (1 - k["w"][None])), -1)
        out.append(("pared", W, np.array([0.0, lado, 0.0])))
    y = np.r_[-k["f"][:0:-1], k["f"]] * A / 2
    out.append(("atras", np.stack(np.broadcast_arrays(-Lx / 2, y[:, None], k["v"] * L._alto_de_la_pared(y)[:, None]), -1),
                np.array([-1.0, 0.0, 0.0])))
    z = k["z"][:, None]
    for lado in (-1, 1):
        Y = lado * (L._boca(z) + k["c"] * (L._ancho_de_la_pared(z) - L._boca(z)))
        out.append(("frente", np.stack(np.broadcast_arrays(Lx / 2, Y, z), -1), np.array([1.0, 0.0, 0.0])))
    return out


def _cubica(nodos, en) -> np.ndarray:
    """La matriz que da en `en` la curva cúbica (con tres nodos, la parábola) que pasa por los valores en `nodos` (fuera
    de ellos, el de la punta)."""
    from scipy.interpolate import make_interp_spline
    nodos = np.asarray(nodos, float)
    return make_interp_spline(nodos, np.eye(len(nodos)), k=min(3, len(nodos) - 1))(np.clip(en, nodos[0], nodos[-1]))


def _a_la_malla(k: dict) -> list[tuple]:
    """De cada paño del motor a su parte de `lugares.malla_tienda`, en su orden: los vértices de esa parte y las dos
    matrices (a lo largo de cada lado) que llevan lo que se corre la rejilla del motor a la de la malla."""
    caida = math.hypot(L.TIENDA_A / 2, L.TIENDA_H - L.TIENDA_PARED)
    hasta = caida / (caida + L.TIENDA_ALERO)
    # El techo y el alero, cada uno con su curva: en la costura la lona hace un quiebre.
    u, nf = np.linspace(0, 1, 26), len(k["f"])
    u[int(hasta * 25)] = hasta
    baja = np.zeros((26, nf + len(k["g"])))
    baja[u <= hasta, :nf] = _cubica(k["f"] * hasta, u[u <= hasta])
    baja[u > hasta, nf - 1:] = _cubica(hasta + np.r_[0.0, k["g"]] * (1 - hasta), u[u > hasta])
    x = np.linspace(-L.TIENDA_L / 2, L.TIENDA_L / 2, 45)
    Bx = _cubica(k["x"], x)
    techo, pared = (Bx, baja), (Bx, _cubica(k["w"], np.linspace(0, 1, 7)))
    y = np.r_[-k["f"][:0:-1], k["f"]]
    atras = (_cubica(y, np.linspace(-1, 1, 31)), _cubica(k["v"], np.linspace(0, 1, 25)))
    frente = (_cubica(k["z"], np.linspace(0, L.PUERTA[1], 25)), _cubica(k["c"], np.linspace(0, 1, 14)))
    out, base = [], 0
    for Bi, Bj in (techo, pared, techo, pared, atras, frente, frente):
        n = len(Bi) * len(Bj)
        out.append((slice(base, base + n), Bi, Bj))
        base += n
    return out


def tienda_en_su_malla(X, panos, donde, k: dict) -> tuple[np.ndarray, dict]:
    """De los nodos del motor (cuadros, n, 3) a los vértices de `lugares.malla_tienda`: la malla aprobada, corrida lo que la
    lona se corre desde su primer cuadro."""
    m = L.malla_tienda()
    V = np.repeat(m["V"][None].astype(np.float32), len(X), axis=0)
    mueve = np.asarray(X, float) - X[0]
    for d, (_, P, _), (s, Bi, Bj) in zip(donde, panos, _a_la_malla(k)):
        D = mueve[:, d].reshape(len(X), *P.shape)
        V[:, s] += np.einsum("ai,fijk,bj->fabk", Bi, D, Bj, optimize=True).reshape(len(X), -1, 3).astype(np.float32)
    # El tope del palo de atrás, también aquí: al empezar, la lona del motor ya va un poco corrida de la aprobada. Lo que
    # la tira del medio se pasa se le quita, y a los lados cada vez menos.
    s, Bi, Bj = _a_la_malla(k)[4]
    pared = V[:, s].reshape(len(X), len(Bi), len(Bj), 3)
    pasa = np.maximum(pared[:, len(Bi) // 2, :, 0] + _tope_de_atras(), 0.0)
    y = np.abs(m["V"][s, 1]).reshape(len(Bi), len(Bj))
    pared[..., 0] -= pasa[:, None] * np.maximum(1.0 - y / PALO_ANCHO, 0.0)
    V[:, s] = pared.reshape(len(X), -1, 3)
    return V, m


def _tope_de_atras() -> float:
    """El |x| en que la pared de atrás se para contra su palo."""
    return L.TIENDA_L / 2 - PALO_AIRE + PALO_LIBRE


def libra_los_palos(X) -> np.ndarray:
    """Lo más cerca que las paredes de los extremos, ya en su malla (cuadros, n, 3), pasan de los dos palos en cada cuadro;
    negativo, el palo asoma por la lona."""
    m = L.malla_tienda()
    V, Lx, F = m["V"], L.TIENDA_L / 2, m["F"][m["material"] == 0]
    u = np.linspace(0.0, 1.0, 7)
    W = np.array([[(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b] for a in u for b in u])
    libre = []
    for s in (-1, 1):
        f = F[(np.abs(V[F][:, :, 0] - s * Lx) < 1e-6).all(1) & (np.abs(V[F][:, :, 1]).min(1) < 4.0)]
        libre += [[np.hypot(q[..., 0] - s * (Lx - L.PALO_TIENDA_R - PALO_AIRE), q[..., 1]).min() - L.PALO_TIENDA_R
                   for q in (np.einsum("wk,fkc->fwc", W, x[f]) for x in np.asarray(X, float))]]
    return np.min(libre, axis=0)


def _escuadras(donde, k: dict) -> np.ndarray:
    """Los pares de nodos a cada lado de la costura del techo con la pared de atrás y con la de la puerta: el que sigue a la
    costura en el techo y el que sigue en la pared."""
    zf = L.TIENDA_H + k["f"] * (L.TIENDA_PARED - L.TIENDA_H)
    mf, out = len(zf) - 1, []
    for lado, techo, frente in ((-1, 0, 5), (1, 2, 6)):
        for i in range(1, mf):
            out.append((donde[techo][1, i], donde[4][mf + lado * i, -2]))
            out += [(donde[techo][-2, i], donde[frente][j, -2]) for j in np.flatnonzero(np.isclose(k["z"], zf[i]))]
    return np.array(out)


def lona_tienda() -> tuple:
    k = _nudos_tienda()
    panos = panos_tienda(k)
    lona = LonaCosida([Pano(P, afuera=a) for _, P, a in panos], **TIENDA)
    # La costura va doblada y cosida: resiste cerrarse. Sin esto, con una ráfaga fuerte el techo y la pared de atrás quedaban
    # uno contra el otro como un libro, y al dibujarlos se cruzaban.
    e = _escuadras([d.reshape(P.shape[:2]) for d, (_, P, _) in zip(lona.donde, panos)], k)
    lona.pares = np.vstack([lona.pares, e])
    lona.rigidez = np.r_[lona.rigidez, np.full(len(e), ESCUADRA)]
    lona.largos = np.r_[lona.largos, np.linalg.norm(lona.X0[e[:, 1]] - lona.X0[e[:, 0]], axis=1)]
    lona._patron()
    return k, panos, lona


def tienda(campo: Campo, segundos: float, asienta: float = 1.0, aviso=print, guarda=None) -> Tela:
    """La lona de la tienda en el viento `campo`, desde la aprobada. Las cuerdas, los palos y el piso no se mueven."""
    k, panos, lona = lona_tienda()
    X0 = lona.X0
    x, y, z = X0.T
    Lx, A = L.TIENDA_L / 2, L.TIENDA_A / 2
    en_punta = np.abs(np.abs(x) - Lx) < 1e-6
    cumbre = np.abs(y) < 1e-6
    fijo = (z < 1e-6) | (en_punta & (np.abs(np.abs(y) - A) < 1e-6) & (z < L.TIENDA_PARED + 1e-6)) | (
        en_punta & cumbre & (z > L.TIENDA_H - 1e-3))
    for lado in (-1, 1):
        for q in L.alero([-Lx, 0.0, Lx], lado):
            fijo |= np.linalg.norm(X0 - q, axis=1) < 1e-6
    # La orilla de la puerta, que lleva las hojas enrolladas, y su punta.
    for (que, P, _), d in zip(panos, lona.donde):
        if que == "frente":
            D = d.reshape(P.shape[:2])
            fijo[np.r_[D[:, 0], D[-1]]] = True
    # Y lo que queda arriba de ella, que va pegado al palo.
    fijo |= (np.abs(x - Lx) < 1e-6) & (z > PUNTA_PUERTA)
    # La costura de la cumbrera.
    a, b = lona.pares.T
    costura = cumbre[a] & cumbre[b] & (z[a] > 150) & (z[b] > 150) & ~(en_punta[a] & en_punta[b])
    lona.rigidez[costura] *= COSTURA
    # La pared de atrás se apoya en su palo por la tira del medio. El tope es plano y va apartado: en uno redondo la tira se
    # resbalaba hacia un lado, y la lona, al doblarse entre un nodo y otro, dejaba asomar el palo.
    tope = _tope_de_atras()
    palo = Apoyo(np.flatnonzero((np.abs(x + Lx) < 1e-6) & cumbre),
                 lambda P: (-P[:, 0] - tope, np.repeat([[-1.0, 0.0, 0.0]], len(P), axis=0)))
    c = ConApoyos([(PiezaCerrada(lona), X0)], fijos=np.flatnonzero(fijo), apoyos=[palo])
    X, med = mover(c, campo, segundos, 0.0, None, aviso, asienta, "tienda", guarda=guarda)
    V, m = tienda_en_su_malla(np.asarray(X, float), panos, lona.donde, k)
    return Tela("tienda", V, m["F"], med)


# --------------------------------------------------------------------------
# La toalla
# --------------------------------------------------------------------------
def campo_toalla(w) -> Campo:
    """El viento de la toalla en el tendedero largo, de través (hacia el lado al que se ladea quieta), con tres ráfagas."""
    n = np.cross(Z, L.U._unitario(np.asarray(w, float) * [1.0, 1.0, 0.0]))
    return Campo(n, media=2.0, desde=0.0, subir=1.5,
                 rachas=(Racha(2.5, 2.5, 1.5, 0.0, 4.0), Racha(6.5, 2.5, 2.0, 1.0, 4.0), Racha(11.0, 2.5, 1.5, -1.0, 4.0)))


def toalla(d: dict, campo: Campo, segundos: float, asienta: float = 1.0, aviso=print, guarda=None) -> Tela:
    """La toalla del tendedero largo (los datos de su objeto en `lugares.arboles`) en el viento `campo`, desde la aprobada."""
    m = L.malla_ropa(d)
    medio, w = np.asarray(d["medio"], float), L.U._unitario(np.asarray(d["w"], float))
    n_ = L.U._unitario(np.cross(Z, w))
    # Su lugar en la rejilla de `lugares._tela_de_prenda`, por su uv.
    ancho, largo = float(d["ancho"]), 2.0 * float(d["alto"])
    nu, nv = int(round(ancho / L.ROPA_REJILLA)) + 1, int(round(largo / L.ROPA_REJILLA)) + 1
    i = np.rint(m["uv"][:, 0] / ancho * (nu - 1)).astype(int)
    j = np.rint(m["uv"][:, 1] / largo * (nv - 1)).astype(int)
    P = np.zeros((nu, nv, 3))
    P[i, j] = m["V"]
    lona = LonaCosida([Pano(P)], **TOALLA)
    D = lona.donde[0].reshape(nu, nv)
    f = int(np.argmin(np.abs(np.linspace(0.0, 1.0, nv) - L.TOALLA_DOBLEZ)))       # la fila que va sobre la cuerda
    # Las dos mitades, un nodo delante del otro.
    jj = np.arange(f)
    jj = jj[2 * f - jj < nv]
    a, b = D[:, jj].ravel(), D[:, 2 * f - jj].ravel()
    separa = np.minimum(TOALLA_SEPARA, np.maximum((lona.X0[a] - lona.X0[b]) @ n_, 0.02))
    N0 = lona.normales(lona.X0)
    sa, sb = np.sign(N0[a] @ n_), np.sign(N0[b] @ n_)

    def normal(X):
        N = lona.normales(X)
        e = sa[:, None] * N[a] + sb[:, None] * N[b]
        return e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
    apoyos = [Apoyo(np.arange(lona.n), cilindro(medio, medio + w, L.DRIZA_R + 0.15), mu=0.3),
              Capas(a, b, separa, normal, k=10.0, pega=0.05)]
    # Las dos mitades juntas reciben el viento de una.
    c = ConApoyos([(PiezaLona(lona, cn=0.6, capa=0.1, interno=0.02), lona.X0)], fijos=D[:, f], apoyos=apoyos)
    X, med = mover(c, campo, segundos, 0.0, None, aviso, asienta, "toalla", guarda=guarda)
    X = np.asarray(X)[:, D[i, j]]
    va = np.clip(np.arange(len(X)) / (TOALLA_FUNDE * FPS), 0.0, 1.0)
    X = X + (1.0 - va * va * (3.0 - 2.0 * va))[:, None, None] * (m["V"] - X[0])
    return Tela("toalla", X.astype(np.float32), m["F"], med)


# --------------------------------------------------------------------------
# La lona de la leña
# --------------------------------------------------------------------------
def campo_lena() -> Campo:
    """El viento de la lona de la leña, hacia el poste del fugitivo: una brisa de 0,6 m/s que llega a 1,1 en las ráfagas,
    porque en la escena el pasto y los árboles están quietos (gestora, 23 dic). Empieza en calma."""
    return Campo(np.array([0.45, 0.9, 0.0]), media=0.6, desde=0.0, subir=1.5,
                 rachas=(Racha(3.0, 3.0, 0.5, 0.0, 4.0), Racha(7.5, 3.0, 0.5, 0.0, 4.0)))


class MallaPropia(MallaAcoplada):
    """Una tela que choca consigo misma: sus nodos `X` y sus triángulos `idx`, a `dmin` d o más. Los pedazos que se tocan
    por un nodo no chocan; los demás van en la malla más separados que `dmin` + `dhat`."""

    def __init__(self, X, idx, dmin: float, dhat: float, mu: float):
        X, idx = np.asarray(X, float), np.asarray(idx, np.int32)
        self.N, self.dmin, self.dhat = len(X), dmin, dhat
        self.V_fijos, self.bloques, self.rangos = np.zeros((0, 3)), [], []
        self.mu = np.full(self.N, float(mu))
        self.malla = ipctk.CollisionMesh(np.asfortranarray(X), ipctk.edges(idx), np.asfortranarray(idx))
        self._bp, self._ccd = ipctk.LBVH(), ipctk.AdditiveCCD()
        self._donde = self._col = self._desde = None
        self._cand = ipctk.Candidates()


@dataclass(eq=False)
class Vuelve:
    """La forma aprobada de una tela, `X0`, como la que busca en calma: en vez del peso, que la llevaría a otra, cada nodo
    vuelve a su lugar como un péndulo de largo `cuelga` (d). `quita` es la fuerza que le falta a cada nodo en `X0`."""
    X0: np.ndarray
    quita: np.ndarray
    k: np.ndarray

    def empezar(self, X, V):
        return None

    def evaluar(self, X, orden: int):
        u = X - self.X0
        E = float(np.sum(0.5 * self.k[:, None] * u * u - self.quita * u))
        if orden == 0:
            return E, [], []
        i = np.arange(len(X))
        return E, [(i, self.k[:, None] * u - self.quita)], [(i, i, self.k[:, None, None] * np.eye(3))]


def lona_de_la_lena(d: dict, campo: Campo, segundos: float, aviso=print, guarda=None, esquina=None) -> Tela:
    """La lona café (los datos de su objeto en `lugares.lena`) en el viento `campo`, desde la aprobada; choca consigo misma.
    `esquina(t)` dice dónde está en cada tiempo la esquina que sostiene la cuerda del fugitivo: sin ella, quieta."""
    m = L.lona_sobre_la_pila(d["pila"], d["esquina"])
    nx, ny = 41, 31
    lona = LonaCosida([Pano(m["V"].reshape(nx, ny, 3), afuera=Z)], **LONA)
    donde = lona.donde[0]
    fijo = np.zeros(lona.n, bool)
    for p in m["piedras"]:
        fijo |= np.linalg.norm(lona.X0 - p, axis=1) < PIEDRA_R
    un = [] if esquina is None else [Union(int(donde[-1]), -1, k=K_OJAL, ancla=esquina(0.0))]
    fijo[donde[-1]] = esquina is None
    Lp, A, H = d["pila"]["medidas"]
    cx, cy = d["pila"]["centro"]
    pila = caja([cx, cy, H / 2], np.array([Lp / 2, A / 2, H / 2]) + 0.5, L.CANTO)       # la aprobada va a 0,6
    todos = np.arange(lona.n)
    # Con el peso de lo de arriba, la tela no se corre: el roce.
    choca = [Contacto(MallaPropia(lona.X0, donde[triangulos(m["F"])], mu=LONA_ROCE,
                                  **{q: LONA_PROPIO[q] for q in ("dmin", "dhat")}), todos, kappa=LONA_PROPIO["kappa"])]
    c = ConApoyos([(PiezaCerrada(lona), lona.X0)], un, fijos=np.flatnonzero(fijo), apoyos=[Apoyo(todos, pila, mu=LONA_ROCE)],
                  suelos=[Suelo(todos, 0.4, k=40.0)], contactos=choca)
    quita = c._propia(lona.X0.ravel(), 1, False)[1].reshape(-1, 3)
    cuelga = np.maximum(lona.X0[:, 2].max() - lona.X0[:, 2], LONA_CUELGA)
    c.apoyos.append(Vuelve(lona.X0, quita, lona.peso / cuelga))

    def antes(t):
        for u in un:
            u.ancla = esquina(t)
    X, med = mover(c, campo, segundos, 0.0, antes, aviso, 0.0, "lona de la leña", guarda=guarda)
    return Tela("lona-pila", np.asarray(X)[:, donde], m["F"], med)


# --------------------------------------------------------------------------
# Lo que se mide
# --------------------------------------------------------------------------
def triangulos(caras) -> np.ndarray:
    F = np.asarray(caras, int)
    return F if F.shape[1] == 3 else np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])


class Cruces:
    """Dónde una tela se atraviesa a sí misma: sus lados que cruzan una cara que no los toca. `en(X)` da cuántos hay en un
    cuadro y cuánto habría que correr el que más para que no cruzara (d): hasta su punta, o hasta la orilla de la cara."""

    def __init__(self, caras, n: int):
        self.T = triangulos(caras)
        E = np.sort(np.vstack([self.T[:, [0, 1]], self.T[:, [1, 2]], self.T[:, [2, 0]]]), axis=1)
        self.E = np.unique(E, axis=0)
        self.n = n

    def en(self, X) -> tuple[int, float]:
        X = np.asarray(X, float)
        A, B = X[self.E[:, 0]], X[self.E[:, 1]]
        P, Q, R = (X[self.T[:, k]] for k in range(3))
        m, g = (A + B) / 2, (P + Q + R) / 3
        r = float(np.linalg.norm(B - A, axis=1).max()) / 2 + float(np.sqrt(((P - g) ** 2).sum(1)).max())
        lados, cs = cKDTree(m), cKDTree(g)
        if lados.count_neighbors(cs, r) > 2e7:
            raise ValueError("una cara mucho más grande que las demás: mídela sin ella")
        pares = lados.sparse_distance_matrix(cs, r, output_type="coo_matrix")
        i, j = pares.row, pares.col
        toca = (self.E[i][:, :, None] == self.T[j][:, None, :]).any((1, 2))
        i, j = i[~toca], j[~toca]
        u, v, o, d = Q[j] - P[j], R[j] - P[j], A[i] - P[j], B[i] - A[i]
        N = np.cross(u, v)
        den = np.einsum("ni,ni->n", N, d)
        ok = np.abs(den) > 1e-12
        s = np.where(ok, -np.einsum("ni,ni->n", N, o) / np.where(ok, den, 1.0), -1.0)
        q = o + s[:, None] * d
        uu, vv, uv = (np.einsum("ni,ni->n", *p) for p in ((u, u), (v, v), (u, v)))
        qu, qv = np.einsum("ni,ni->n", q, u), np.einsum("ni,ni->n", q, v)
        D = np.maximum(uu * vv - uv * uv, 1e-18)
        a, b = (vv * qu - uv * qv) / D, (uu * qv - uv * qu) / D
        cruza = ok & (s > 0) & (s < 1) & (a > 0) & (b > 0) & (a + b < 1)
        if not cruza.any():
            return 0, 0.0
        nl = np.linalg.norm(N[cruza], axis=1)
        h0 = np.abs(np.einsum("ni,ni->n", N[cruza], o[cruza])) / nl
        h1 = np.abs(np.einsum("ni,ni->n", N[cruza], (o + d)[cruza])) / nl
        hondo = np.minimum(h0, h1)
        q, u, v = q[cruza], u[cruza], v[cruza]
        for p0, e in ((0.0 * u, u), (0.0 * u, v), (u, v - u)):
            hondo = np.minimum(hondo, np.linalg.norm(np.cross(q - p0, e), axis=1) / np.linalg.norm(e, axis=1))
        return int(cruza.sum()), float(hondo.max())


def se_atraviesa(X, caras, cada: int = 2) -> dict:
    """En qué cuadros la tela se atraviesa a sí misma y cuánto, mirando uno de cada `cada`."""
    c = Cruces(caras, len(X[0]))
    r = [(k, *c.en(X[k])) for k in range(0, len(X), cada)]
    mal = [(k, n, h) for k, n, h in r if n]
    peor = max(mal, key=lambda t: t[2], default=(None, 0, 0.0))
    return {"mirados": len(r), "cuadros": len(mal), "primeros": [k for k, _, _ in mal[:12]], "peor_cuadro": peor[0],
            "peor_d": round(peor[2], 2), "mas_cruces": max((n for _, n, _ in mal), default=0)}
