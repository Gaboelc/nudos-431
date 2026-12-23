"""Las telas de las escenas de los 33 con el viento del motor (prueba del 22 dic, `tasks/t/prueba-telas.md`).

Hoy, salvo el toldo, son mallas quietas de `nudos/lugares.py`; la bandera, además, gira entera con el viento
(`redondo.vaiven`). Aquí cada una sale de esa misma malla, con las mismas caras y la misma uv, y la mueve
`fisica.conjunto` con el viento de su escena:

- **la bandera** (`bandera`): sujeta de sus dos ojales, con la cinta de la orilla del asta, que va tensa entre ellos;
- **la tienda** (`tienda`): el techo, los aleros y las paredes, cosidos; quietos, las puntas de la cumbrera, los seis
  puntos del alero donde van los vientos, las esquinas, el borde de la puerta y lo cosido al piso;
- **la ropa** (`prenda`): cada prenda desde sus prensas, apoyada en la cuerda, con sus dos capas; las medias, como péndulos;
- **la lona de la leña** (`lona_de_la_lena`): apretada por las tres piedras y tirada de su cuarta esquina, con la pila y
  la tierra debajo.

**Nada de esto está encendido:** ninguna escena ni ningún video lo usa. Cada función da una `Tela`, con la posición de sus
vértices en cada cuadro, en el orden de la malla de hoy.

El viento empieza antes del primer cuadro (`PREVIO`), para que la tela ya venga volando. En la tienda y en la lona de la
leña la tela encierra aire, y el viento la infla y la aprieta (`viento.aire_en_cuerpo`); en las demás la empuja.

Unidades: diámetros (8 mm), newtons y segundos; el aire, en m/s.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

import ipctk
import numpy as np
from scipy.spatial import cKDTree

from .. import lugares as L
from ..fisica.acoplado import MallaAcoplada
from ..fisica.conjunto import Apoyo, Capas, Conjunto, Contacto, PiezaLona, Suelo, Union
from ..fisica.materiales import GRAVEDAD
from ..fisica.tela import D_M, Lona, LonaCosida, Pano, _malla
from ..fisica.viento import RHO, Campo, Racha, aire_en_cuerpo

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
COSTURA = 6.0           # lo que la costura de la cumbrera es más rígida que la lona
PUNTA_PUERTA = 166.0    # d: por encima de aquí, junto a la punta de la puerta y al palo, la lona no se mueve
# La ropa: el gramaje de cada tela (kg/m²).
ROPA_GRAMAJE = {"toalla": 0.45, "camisa": 0.18, "panoleta": 0.18}
ROPA = {"k_estirar": 25.0, "k_cortar": 2.5, "flexion": 0.002, "blando": 0.3}
ROPA_SEPARA = 0.3       # d: lo que se apartan las dos mitades de la toalla
MEDIA_PESO = 0.035      # kg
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
    en el orden de la malla de hoy, con sus caras; y lo que costó y midió."""
    nombre: str
    X: np.ndarray
    caras: np.ndarray
    material: np.ndarray | None = None
    medidas: dict = field(default_factory=dict)
    nodos: np.ndarray | None = None         # los del motor, si su malla es otra


@dataclass(eq=False)
class PiezaCerrada(PiezaLona):
    """Una tela que encierra aire, con las caras hacia afuera."""

    def aire(self, X, V, campo, t: float, rho: float):
        W = np.zeros_like(X) if campo is None else campo.velocidad(X, t)
        return aire_en_cuerpo(self.lona.normales(X), self.lona.area_m2, V, W, rho, self.cn, self.ct, self.capa)


def ya_sopla(campo: Campo) -> Campo:
    """El mismo viento, que ya soplaba mucho antes del primer cuadro."""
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
    la malla de hoy encuentre su equilibrio; después, `previo` s de viento que no se ven; y `segundos`, los que se dan.
    `antes(t)` mueve las anclas antes de cada subpaso. El primer cuadro es el del tiempo `inicio` del viento (0: donde empieza la fase del viento). Con
    `guarda` (un .npz), cada segundo deja ahí cómo va, y una corrida que se paró sigue desde ahí."""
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
    """La `forma` (conjunto.Apoyo) de un palo o una cuerda derecha de a a b, de radio r."""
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
    tri = 0.5 * np.linalg.norm(np.cross(X[de[:, 1]] - X[de[:, 0]], X[de[:, 2]] - X[de[:, 0]]), axis=1)
    import scipy.sparse as sp
    lona.Q = (lona.Q + sp.kron(CINTA_FLEXION * lona._isometrica(X, tri, de), sp.identity(3))).tocsr()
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
    return Tela("bandera", X, np.column_stack([q, q + nv, q + nv + 1, q + 1]), medidas=med)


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
    """Los paños de la tienda en el motor, con sus puntos puestos (los de hoy) y hacia dónde queda afuera."""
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
    matrices (a lo largo de cada lado) que llevan lo que se corre la rejilla del motor a la de hoy."""
    caida = math.hypot(L.TIENDA_A / 2, L.TIENDA_H - L.TIENDA_PARED)
    hasta = caida / (caida + L.TIENDA_ALERO)
    # El techo y el alero, cada uno con su curva: en la costura la lona hace un quiebre.
    u, nf = np.linspace(0, 1, 26), len(k["f"])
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


def tienda_en_su_malla(X, X0, panos, donde, k: dict) -> tuple[np.ndarray, dict]:
    """De los nodos del motor (cuadros, n, 3) a los vértices de `lugares.malla_tienda`: la malla de hoy, corrida lo que se
    corre la lona. La fila del techo más cercana a la costura del alero va justo en ella: hoy el techo la salta y la pared
    asoma por él, 0,3 d quieta y 1,5 d con el viento."""
    m = L.malla_tienda()
    V = np.repeat(m["V"][None].astype(np.float32), len(X), axis=0)
    mueve = np.asarray(X, float) - X0
    for d, (que, P, _), (s, Bi, Bj) in zip(donde, panos, _a_la_malla(k)):
        D = mueve[:, d].reshape(len(X), *P.shape)
        V[:, s] += np.einsum("ai,fijk,bj->fabk", Bi, D, Bj, optimize=True).reshape(len(X), -1, 3).astype(np.float32)
        if que == "techo":
            c = len(k["f"]) - 1
            cerca = int(np.argmin(np.linalg.norm(m["V"][s].reshape(len(Bi), -1, 3)[0] - P[0, c], axis=1)))
            V[:, s].reshape(len(X), len(Bi), -1, 3)[:, :, cerca] = np.einsum("ai,fik->fak", Bi, P[:, c] + D[:, :, c])
    return V, m


def lona_tienda() -> tuple:
    k = _nudos_tienda()
    panos = panos_tienda(k)
    return k, panos, LonaCosida([Pano(P, afuera=a) for _, P, a in panos], **TIENDA)


def tienda(campo: Campo, segundos: float, previo: float = PREVIO, asienta: float = 1.0, aviso=print, guarda=None) -> Tela:
    """La lona de la tienda en el viento `campo`. Las cuerdas, los palos y el piso no se mueven."""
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
    xp = Lx - L.PALO_TIENDA_R - 0.6
    palos = [Apoyo(np.flatnonzero(np.abs(x - s * Lx) < 1e-6), cilindro([s * xp, 0, 0], [s * xp, 0, 200], L.PALO_TIENDA_R + 0.1))
             for s in (-1, 1)]
    c = Conjunto([(PiezaCerrada(lona), X0)], fijos=np.flatnonzero(fijo), apoyos=palos)
    X, med = mover(c, campo, segundos, previo, None, aviso, asienta, "tienda", guarda=guarda)
    X = np.asarray(X, float)
    V, m = tienda_en_su_malla(X, X0, panos, lona.donde, k)
    med["mueve"] = round(float(np.linalg.norm(X - X0, axis=2).max()), 2)
    med["palo_atras"] = round(float(min(palos[0].forma(q[palos[0].nodos])[0].min() + 0.1 for q in X)), 3)
    return Tela("tienda", V, m["F"], m["material"], med, X.astype(np.float32))


# --------------------------------------------------------------------------
# La ropa del tendedero
# --------------------------------------------------------------------------
def campo_ropa(w) -> Campo:
    """Un viento suave en el tendedero largo, de través (hacia el lado al que hoy la ropa se ladea), con tres ráfagas."""
    n = np.cross(Z, L.U._unitario(np.asarray(w, float) * [1.0, 1.0, 0.0]))
    return Campo(n, media=2.0, desde=0.0, subir=1.5,
                 rachas=(Racha(2.5, 2.5, 1.5, 0.0, 4.0), Racha(6.5, 2.5, 2.0, 1.0, 4.0), Racha(11.0, 2.5, 1.5, -1.0, 4.0)))


def media(d: dict, campo: Campo, segundos: float, previo: float = PREVIO) -> Tela:
    """Una media, que no cambia de forma: un péndulo que cuelga de su prensa y el viento empuja."""
    m = L.malla_ropa(d)
    medio, w = np.asarray(d["medio"], float), L.U._unitario(np.asarray(d["w"], float))
    n = L.U._unitario(np.cross(Z, w))
    q = m["V"] - medio
    brazo = float(-q[:, 2].mean())                                      # d: de la prensa a su centro
    largo, ancho = float(-q[:, 2].min()), float(np.ptp(q @ w))
    area = 0.7 * largo * ancho * D_M ** 2
    I = MEDIA_PESO * (largo * D_M) ** 2 / 3
    a, v, dt = 0.0, 0.0, 1.0 / (FPS * 8)
    X = []
    for f in range(-int(previo * FPS), int(round(segundos * FPS)) + 1):
        for i in range(8):
            t = f / FPS + i * dt
            c, s = math.cos(a), math.sin(a)
            P = medio + brazo * (s * n - c * Z)
            u = float(campo.velocidad(P[None], t)[0] @ (c * n + s * Z)) - v * brazo * D_M
            par = 0.5 * RHO * 1.2 * area * abs(u) * u * brazo * D_M - MEDIA_PESO * GRAVEDAD * brazo * D_M * s
            v += dt * (par / I - 1.0 * v)
            a += dt * v
        if f >= 0:
            c, s = math.cos(a), math.sin(a)
            lado, alto = q @ n, q[:, 2]
            X.append((medio + np.outer(q @ w, w) + np.outer(lado * c - alto * s, n)
                      + np.outer(alto * c + lado * s, Z)).astype(np.float32))
    return Tela("media", np.asarray(X), m["F"], medidas={"cuadros": len(X), "sin_converger": 0})


def prenda(d: dict, campo: Campo, segundos: float, previo: float = PREVIO, asienta: float = 1.0, aviso=print,
           guarda=None) -> Tela:
    """Una prenda del tendedero largo (los datos de su objeto en `lugares.arboles`) en el viento `campo`. La camisa va en
    una sola capa con el peso de las dos: el motor mueve el frente y la espalda lo sigue. Con las dos capas cosidas por los
    costados se arrugaba como un trapo."""
    if d["prenda"] == "media":
        return media(d, campo, segundos, previo)
    que, ancho = d["prenda"], float(d["ancho"])
    m = L.malla_ropa(d)
    medio, w = np.asarray(d["medio"], float), L.U._unitario(np.asarray(d["w"], float))
    n_ = L.U._unitario(np.cross(Z, w))
    # Su lugar en la rejilla de `_tela_de_prenda`, por su uv.
    doblada = que in L.ROPA_DOBLADAS
    largo = float(d["alto"]) * (2 if doblada else 1)
    nu, nv = int(round(ancho / L.ROPA_REJILLA)) + 1, int(round(largo / L.ROPA_REJILLA)) + 1
    v = np.linspace(0.0, largo, nv)
    i = np.rint(m["uv"][:, 0] / ancho * (nu - 1)).astype(int)
    j = np.rint(m["uv"][:, 1] / largo * (nv - 1)).astype(int)
    P = np.full((nu, nv, 3), 0.0)
    P[i, j] = m["V"]
    dentro = np.zeros((nu, nv), bool)
    dentro[i, j] = True
    f = int(np.argmin(np.abs(v - (L.TOALLA_DOBLEZ * largo if que == "toalla" else float(d["alto"])))))
    una = que == "camisa"
    lona = LonaCosida([Pano(P, dentro & (np.arange(nv) <= f) if una else dentro)], gramaje=ROPA_GRAMAJE[que] * (1 + una),
                      **{q: x * (1 + una) if q != "blando" else x for q, x in ROPA.items()})
    D = lona.donde[0].reshape(nu, nv)
    u = np.linspace(-ancho / 2, ancho / 2, nu)
    prensa = np.unique(np.concatenate([np.flatnonzero(np.abs(u - x) <= 1.6) for x in L.prensas_de(que, ancho)]))
    apoyos = [Apoyo(np.arange(lona.n), cilindro(medio, medio + w, L.DRIZA_R + 0.15), mu=0.3)]
    if una:
        fijos = D[prensa, f]
    elif doblada:
        fijos = D[:, f]
        jj = np.arange(f)
        jj = jj[2 * f - jj < nv]
        a, b = D[:, jj].ravel(), D[:, 2 * f - jj].ravel()
        ok = (a >= 0) & (b >= 0)
        a, b = a[ok], b[ok]
        separa = np.minimum(ROPA_SEPARA, np.maximum((lona.X0[a] - lona.X0[b]) @ n_, 0.02))
        N0 = lona.normales(lona.X0)
        sa, sb = np.sign(N0[a] @ n_), np.sign(N0[b] @ n_)

        def normal(X):
            N = lona.normales(X)
            e = sa[:, None] * N[a] + sb[:, None] * N[b]
            return e / np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]
        apoyos.append(Capas(a, b, separa, normal, k=10.0, pega=0.05))
    else:
        fijos = D[prensa, 0]
    # Las dos capas juntas reciben el viento de una.
    dos = doblada and not una
    pieza = PiezaLona(lona, cn=0.6 if dos else 1.2, capa=0.1 if dos else 0.2, interno=0.02)
    c = Conjunto([(pieza, lona.X0)], fijos=np.unique(fijos[fijos >= 0]), apoyos=apoyos)
    X, med = mover(c, campo, segundos, previo, None, aviso, asienta, que, guarda=guarda)
    X = np.asarray(X)
    if una:
        return Tela(que, _con_su_espalda(X, lona, D, P, i, j, f), m["F"], medidas=med)
    return Tela(que, X[:, D[i, j]], m["F"], medidas=med)


def _con_su_espalda(X, lona, D, P, i, j, f: int) -> np.ndarray:
    """Los vértices (i, j) de una prenda doblada en la fila `f`, con el motor solo en el frente: cada uno de la espalda
    guarda, sobre el nodo del frente que tiene delante (o el más cercano), la distancia que tenía."""
    hay = np.argwhere(D >= 0)
    con = hay[cKDTree(hay).query(np.column_stack([i, np.where(j > f, 2 * f - j, j)]))[1]]
    n, lejos = D[con[:, 0], con[:, 1]], P[i, j] - P[con[:, 0], con[:, 1]]
    N0 = lona.normales(lona.X0)[n]
    fuera = np.einsum("ni,ni->n", lejos, N0)[:, None]
    return np.stack([x[n] + fuera * lona.normales(x)[n] + (lejos - fuera * N0) for x in X.astype(float)]).astype(np.float32)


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


def lona_de_la_lena(d: dict, campo: Campo, segundos: float, previo: float = 0.0, aviso=print, guarda=None,
                    propio: bool = True) -> Tela:
    """La lona café (los datos de su objeto en `lugares.lena`) en el viento `campo`: el primer cuadro es la lona de hoy, y
    con `propio` choca consigo misma. La cuerda del fugitivo no se mueve."""
    m = L.lona_sobre_la_pila(d["pila"], d["esquina"])
    nx, ny = 41, 31
    lona = LonaCosida([Pano(m["V"].reshape(nx, ny, 3), afuera=Z)], **LONA)
    donde = lona.donde[0]
    fijo = np.zeros(lona.n, bool)
    for p in m["piedras"]:
        fijo |= np.linalg.norm(lona.X0 - p, axis=1) < PIEDRA_R
    fijo[donde[-1]] = True
    Lp, A, H = d["pila"]["medidas"]
    cx, cy = d["pila"]["centro"]
    pila = caja([cx, cy, H / 2], np.array([Lp / 2, A / 2, H / 2]) + 0.5, L.CANTO)       # la de hoy va a 0,6
    todos = np.arange(lona.n)
    # Con el peso de lo de arriba, la tela no se corre: el roce.
    choca = [Contacto(MallaPropia(lona.X0, donde[triangulos(m["F"])], mu=LONA_ROCE,
                                  **{q: LONA_PROPIO[q] for q in ("dmin", "dhat")}), todos, kappa=LONA_PROPIO["kappa"])]
    c = Conjunto([(PiezaCerrada(lona), lona.X0)], fijos=np.flatnonzero(fijo), apoyos=[Apoyo(todos, pila, mu=LONA_ROCE)],
                 suelos=[Suelo(todos, 0.4, k=40.0)], contactos=choca if propio else ())
    quita = c._propia(lona.X0.ravel(), 1, False)[1].reshape(-1, 3)
    cuelga = np.maximum(lona.X0[:, 2].max() - lona.X0[:, 2], LONA_CUELGA)
    c.apoyos.append(Vuelve(lona.X0, quita, lona.peso / cuelga))
    X, med = mover(c, campo, segundos, previo, None, aviso, 0.0, "lona de la leña", guarda=guarda)
    X = np.asarray(X)[:, donde]
    med["en_la_pila"] = round(float(min(pila(np.asarray(q, float))[0].min() for q in X)), 3)
    return Tela("lona-pila", X, m["F"], medidas=med)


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


def cambia_de_forma(X, cada: int = 3) -> dict:
    """Cuánto se mueve la tela (la punta que más, de extremo a extremo) y cuánto cambia de forma, en su propio marco (rms),
    en d."""
    from ..toldo import alinear
    X = np.asarray(X[::cada], float)
    ref = X[len(X) // 2]
    rms = []
    for q in X:
        R, t = alinear(q, ref)
        rms.append(float(np.sqrt(np.mean(np.sum((q @ R.T + t - ref) ** 2, axis=1)))))
    return {"mueve_d": round(float(np.linalg.norm(np.ptp(X, axis=0), axis=1).max()), 1), "forma_rms_d": round(float(np.mean(rms)), 2)}
