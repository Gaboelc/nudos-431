"""La utilería de «En la práctica» (T22c): el catálogo de los objetos del campamento, con sus medidas
en d y su forma de choque para el motor (T21e), y los lugares, con dónde va cada objeto. El diseño, que
Gabriel aprobó el 28 nov, está en tasks/plan.md (T22c).

Todo va en diámetros de cuerda (1 d = 8 mm: 1 cm son 1,25 d y 1 m, 125 d), con la tierra en z = 0, la
mesa del motor. Este módulo no toca Blender: arma los datos de cada lugar y lo que sale de numpy (las
cuerdas de utilería con la trenza, la lona quieta y las copias de los nudos apretados), y
render/blender/utileria.py lo dibuja en el campamento, con la tierra del HDRI proyectada. El nombre de
cada objeto es el mismo en `utileria`, `movimientos` y `deformables` del motor.

`python -m nudos prueba-utileria [lugar ...]` arma la página de prueba de cada lugar en
build/utileria/prueba.pdf, con EEVEE a 32 muestras como el video.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import os
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import BUILD, RAIZ

DESTINO = BUILD / "utileria"
RENDER_UTILERIA = RAIZ / "render" / "blender" / "utileria.py"
CM = 1.25                 # d por centímetro
M = 125.0                 # d por metro
H_CUERDA = 0.25           # d: el paso de los nodos de las cuerdas de utilería
FRANJA = 15.0             # d: la mitad de la franja del nudo en un tronco, donde es el cilindro del motor
OJAL_BORDE = 3.5          # d: la distancia del centro de un ojal a cada borde de la lona (T21e)
PILOTOS = ("comedor", "cocina")


class UtileriaError(RuntimeError):
    """Falta algo para armar la utilería, o un lugar no es lo que dice el diseño."""


# --------------------------------------------------------------------------
# Las formas de choque
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Choque:
    """La forma de choque de lo que toca la cuerda, como datos en d: la superficie de la madera o del
    metal. El motor (T21e) la vuelve un sólido con `solido(adentro)`, que la mete `adentro` d, como
    `nudos/fisica/solidos.py`. Los tipos:
    - «cilindro»: centro, eje, radio y largo, como `contacto.cilindro`;
    - «revolucion»: perfil [(radio, posición a lo largo del eje)], origen y eje, como `solidos.revolucion`;
    - «toro»: centro, normal, R (del centro al tubo) y r (el tubo): el ojal y la anilla;
    - «barrido»: un tubo de radio `radio` a lo largo de `puntos`: el gancho, el mosquetón, un asa;
    - «extrusion»: un contorno (n, 2) en el plano (eje_u, eje_v) desde `origen`, de w0 a w1 a lo largo
      de eje_w, como `solidos.extrusion`.
    `metal`: el roce es el del metal y no el de la madera."""
    tipo: str
    datos: dict
    metal: bool = False

    def solido(self, adentro: float = 0.0, lados: int = 64):
        from .fisica.contacto import Solido, cilindro
        from .fisica.materiales import CUERDA_8MM
        from .fisica.solidos import extrusion, revolucion
        d = self.datos
        mu = CUERDA_8MM.mu_metal if self.metal else None
        if self.tipo == "cilindro":
            return cilindro(d["centro"], d["eje"], d["radio"] - adentro, d["largo"], lados=lados, mu=mu)
        if self.tipo == "revolucion":
            perfil = [(max(r - adentro, 0.0), s) for r, s in d["perfil"]]
            return revolucion(perfil, d["origen"], d["eje"], lados=lados, mu=mu)
        if self.tipo == "extrusion":
            C = _contorno_adentro(np.asarray(d["contorno"], float), adentro)
            return extrusion(C, d["origen"], d["eje_u"], d["eje_v"], d["eje_w"], d["w0"], d["w1"], mu=mu)
        if self.tipo == "toro":
            V, F = _toro(d["centro"], d["normal"], d["R"], d["r"] - adentro, lados, max(12, lados // 4))
            return Solido(V, F, mu)
        if self.tipo == "barrido":
            V, F = _tubo(np.asarray(d["puntos"], float), d["radio"] - adentro, max(16, lados // 2))
            return Solido(V, F, mu)
        raise UtileriaError(f"forma de choque desconocida: {self.tipo}")


def _base(n):
    w = np.asarray(n, float)
    w = w / np.linalg.norm(w)
    a = np.cross(w, [0.0, 0.0, 1.0] if abs(w[2]) < 0.9 else [1.0, 0.0, 0.0])
    a /= np.linalg.norm(a)
    return a, np.cross(w, a), w


def _toro(centro, normal, R: float, r: float, lados: int, anillo: int):
    """La malla de un toro cerrado: `lados` alrededor de la normal y `anillo` alrededor del tubo."""
    a, b, w = _base(normal)
    c = np.asarray(centro, float)
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    s = np.linspace(0, 2 * math.pi, anillo, endpoint=False)
    V = np.array([c + (R + r * math.cos(ss)) * (math.cos(tt) * a + math.sin(tt) * b) + r * math.sin(ss) * w
                  for tt in t for ss in s])
    F = []
    for i in range(lados):
        for j in range(anillo):
            p, q = i * anillo + j, ((i + 1) % lados) * anillo + j
            p1, q1 = i * anillo + (j + 1) % anillo, ((i + 1) % lados) * anillo + (j + 1) % anillo
            F += [(p, q, q1), (p, q1, p1)]
    return V, np.array(F, dtype=np.int32)


def _tubo(P: np.ndarray, r: float, lados: int):
    """La malla de un tubo abierto de radio r a lo largo de la polilínea P, con marcos que no giran."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a, _, _ = _base(T[0])
    V = []
    for k in range(len(P)):
        a = a - T[k] * (a @ T[k])
        a /= np.linalg.norm(a)
        b = np.cross(T[k], a)
        for j in range(lados):
            th = 2 * math.pi * j / lados
            V.append(P[k] + r * (math.cos(th) * a + math.sin(th) * b))
    F = []
    for k in range(len(P) - 1):
        for j in range(lados):
            p, q = k * lados + j, k * lados + (j + 1) % lados
            F += [(p, q, q + lados), (p, q + lados, p + lados)]
    return np.array(V), np.array(F, dtype=np.int32)


def _contorno_adentro(C: np.ndarray, adentro: float) -> np.ndarray:
    """Un contorno convexo, metido `adentro` hacia su centro (como un rectángulo con su canto)."""
    if adentro <= 0:
        return C
    c = C.mean(axis=0)
    out = []
    for i in range(len(C)):
        p0, p1, p2 = C[i - 1], C[i], C[(i + 1) % len(C)]
        n1 = np.array([p1[1] - p0[1], p0[0] - p1[0]])
        n2 = np.array([p2[1] - p1[1], p1[0] - p2[0]])
        n1 /= np.linalg.norm(n1)
        n2 /= np.linalg.norm(n2)
        if n1 @ (c - p1) < 0:
            n1, n2 = -n1, -n2
        m = n1 + n2
        out.append(p1 + adentro * m / max(m @ n1, 1e-9))
    return np.array(out)


# --------------------------------------------------------------------------
# El catálogo
# --------------------------------------------------------------------------
@dataclass
class Objeto:
    """Un objeto de un lugar: su nombre (único en el lugar y el mismo que usa el motor), su tipo en
    el catálogo (TIPOS), sus datos en d y, si lo toca la cuerda, su forma de choque."""
    nombre: str
    tipo: str
    datos: dict
    choque: Choque | None = None

    def para_blender(self) -> dict:
        return {"nombre": self.nombre, "tipo": self.tipo, **self.datos}


# Lo que hay en el catálogo: cada tipo, cómo se hace y cómo choca (la tabla del plan, T22c).
TIPOS = {
    "arbol": "eucalipto: el tronco en código con la corteza bark_bluegum; en la franja del nudo, un cilindro",
    "palo": "rollizo pelado gris (el de los palos del video): un cilindro",
    "poste": "poste clavado, con corteza a medias y la tierra removida al pie: un cilindro",
    "tabla": "tabla aserrada: una extrusión",
    "olla": "olla de peltre (el modelo pot_enamel_01), sin choque",
    "taza": "taza de peltre en código, sin choque",
    "lona": "lona de algodón con el tejido book_pattern; si se mueve, es una tela del motor",
    "ojal": "ojal de latón de 16 mm por dentro: un toro",
    "copias": "copias quietas del nudo apretado de una ficha (con el motor), solo con giros",
}


def arbol(nombre: str, en, r: float, semilla: int, nudo: float = 0.0) -> Objeto:
    """Un eucalipto de radio r en el pie del eje `en`. Si lleva un nudo a la altura `nudo`, en la
    franja del nudo (±FRANJA) el tronco es un cilindro vertical de radio r con el eje en `en`: es lo
    que ve el motor."""
    x, y = float(en[0]), float(en[1])
    choque = None
    if nudo > 0:
        choque = Choque("cilindro", {"centro": [x, y, float(nudo)], "eje": [0.0, 0.0, 1.0], "radio": float(r),
                                     "largo": 2 * FRANJA})
    return Objeto(nombre, "arbol", {"en": [x, y], "r": float(r), "semilla": int(semilla), "nudo": float(nudo),
                                    "franja": FRANJA}, choque)


def palo(nombre: str, a, b, r: float) -> Objeto:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return Objeto(nombre, "palo", {"a": a.tolist(), "b": b.tolist(), "r": float(r)},
                  Choque("cilindro", {"centro": ((a + b) / 2).tolist(), "eje": (b - a).tolist(), "radio": float(r),
                                      "largo": float(np.linalg.norm(b - a))}))


def poste(nombre: str, en, r: float, alto: float) -> Objeto:
    x, y = float(en[0]), float(en[1])
    return Objeto(nombre, "poste", {"en": [x, y], "r": float(r), "alto": float(alto)},
                  Choque("cilindro", {"centro": [x, y, alto / 2], "eje": [0.0, 0.0, 1.0], "radio": float(r),
                                      "largo": float(alto)}))


def tabla(nombre: str, centro, largo: float, ancho: float, grueso: float) -> Objeto:
    """Una tabla acostada a lo largo de x."""
    c = [float(v) for v in centro]
    a, g = ancho / 2, grueso / 2
    return Objeto(nombre, "tabla", {"centro": c, "largo": float(largo), "ancho": float(ancho), "grueso": float(grueso)},
                  Choque("extrusion", {"contorno": [[-a, -g], [a, -g], [a, g], [-a, g]], "origen": c,
                                       "eje_u": [0.0, 1.0, 0.0], "eje_v": [0.0, 0.0, 1.0], "eje_w": [1.0, 0.0, 0.0],
                                       "w0": -largo / 2, "w1": largo / 2}))


def olla(nombre: str, en, r: float, alto: float, giro: float | None = None) -> Objeto:
    """Una olla de peltre de radio r en el punto `en` de donde se apoya. Con `giro` (en grados desde x),
    hacia dónde van sus asas, que salen 0,46 r del cuerpo; sin él, al azar."""
    datos = {"en": [float(v) for v in en], "r": float(r), "alto": float(alto)}
    if giro is not None:
        datos["giro"] = math.radians(giro)
    return Objeto(nombre, "olla", datos)


def taza(nombre: str, en, r: float = 4.2) -> Objeto:
    return Objeto(nombre, "taza", {"en": [float(v) for v in en], "r": float(r)})


OJAL_R, OJAL_TUBO = 1.33, 0.33     # d: el toro del ojal (16 mm por dentro y 26 por fuera)


def ojal(nombre: str, pos, nor) -> Objeto:
    return Objeto(nombre, "ojal", {"pos": [float(v) for v in pos], "nor": [float(v) for v in nor]},
                  Choque("toro", {"centro": [float(v) for v in pos], "normal": [float(v) for v in nor], "R": OJAL_R,
                                  "r": OJAL_TUBO}, metal=True))


@dataclass
class Cuerda:
    """Una cuerda de utilería quieta a lo largo de una curva (en d), con la trenza. `provisional`: la
    cambia la cuerda del motor cuando el lugar se arma con sus cuadros (la cumbrera del as de guía)."""
    nombre: str
    puntos: np.ndarray
    grosor: float = 1.0
    estilo: str = "real-claro"
    provisional: bool = False


@dataclass
class Toma:
    """Una toma de la página de prueba: una cámara directa (`camara`: pos, mira y fov) o de cerca,
    con el sol detrás (`cerca`: mira, dist, elev y giro, en grados, desde la dirección del sol)."""
    nombre: str
    titulo: str
    texto: str
    camara: dict | None = None
    cerca: dict | None = None
    fov: float = 36.0


@dataclass
class Lugar:
    """Un lugar del campamento: sus objetos, sus cuerdas de utilería, el foco (el nudo) de cada una de
    sus escenas, dónde van las matas de pasto, la toma de referencia que fija el giro del HDRI (su
    sol queda atrás a la izquierda de ella, en todas las escenas del lugar) y las tomas de la prueba."""
    clave: str
    nombre: str
    objetos: list
    cuerdas: list
    focos: dict
    hierba: list
    referencia: dict
    tomas: list
    lona: dict | None = None        # el toldo quieto: sus esquinas y su cumbrera (`toldo`)
    copias: list = field(default_factory=list)   # [(nombre, slug, estilo, [matrices 4×4])]
    tierra: dict = field(default_factory=lambda: {"cerca": 700.0})
    # Lo que solo sale en la escena de un nudo, porque su cuerda la trae el motor: {nombre: slug}.
    solo: dict = field(default_factory=dict)

    def objeto(self, nombre: str) -> Objeto:
        return next(o for o in self.objetos if o.nombre == nombre)

    def choques(self) -> dict:
        """Las formas de choque de lo que toca la cuerda, por nombre (para el motor)."""
        return {o.nombre: o.choque for o in self.objetos if o.choque is not None}


# --------------------------------------------------------------------------
# Curvas, la lona y las juntas
# --------------------------------------------------------------------------
def remuestrear(P, h: float = H_CUERDA) -> np.ndarray:
    P = np.asarray(P, float)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(2, int(round(s[-1] / h)) + 1)
    t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, P[:, k]) for k in range(3)])


def recta(a, b, comba: float = 0.0, n: int = 200) -> np.ndarray:
    """De a a b, con una comba hacia abajo en el medio (una parábola, como una catenaria tendida)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    P = a + t * (b - a)
    P[:, 2] -= 4 * comba * (t[:, 0] * (1 - t[:, 0]))
    return P


def vuelta(centro, r: float, z: float, desde, vueltas: float = 1.25, baja: float = 1.4, n: int = 160,
           tronco: "Tronco | None" = None) -> np.ndarray:
    """Una vuelta (y algo) alrededor de un tronco o un poste parado en `centro`, de radio r, a la
    altura z, empezando del lado de `desde`. Con `tronco`, pegada a su corteza, que a esa altura no es un
    cilindro. Es provisional: la cambia la copia de su nudo."""
    cx, cy = centro if tronco is None else (float(v) for v in tronco.eje(z))
    a0 = math.atan2(desde[1] - cy, desde[0] - cx)
    a = a0 + np.linspace(0, 2 * math.pi * vueltas, n)
    rr = r + 0.55
    if tronco is not None:
        rr = tronco.radio(a, z) + (r - tronco.r0) + 0.55
    return np.column_stack([cx + rr * np.cos(a), cy + rr * np.sin(a), z - baja * (a - a0) / (2 * math.pi)])


def toldo(esquinas, lado: float, n: int, cumbrera: dict, ancho: float, pasos: int = 1500):
    """La forma quieta de un toldo cuadrado de `lado` d, con n × n nodos, armado en rombo sobre una
    cumbrera a lo largo de x: sujeto de sus cuatro esquinas (en el orden de la uv: (0, 0), (1, 0),
    (1, 1) y (0, 1), los ojales 0 a 3 de T21e) y apoyado en la cumbrera ({y, z, x0, x1, r}: un
    cilindro). Se relaja con resortes (PBD en numpy), empezando como un techo de dos aguas sobre la
    cumbrera: si empieza por debajo, cuelga como una hamaca. Da los vértices, las caras y la uv."""
    k = lado / (n - 1)
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    u, v = i / (n - 1), j / (n - 1)
    c00, c10 = np.asarray(esquinas[0], float), np.asarray(esquinas[1], float)
    x0, x1 = c00[0], np.asarray(esquinas[2], float)[0]
    z0, z1 = cumbrera["z"] + 1.3, c10[2]
    s, tt = ((u + v) / 2).ravel(), (u - v).ravel()
    X = np.column_stack([x0 + (x1 - x0) * s, -ancho * tt, z0 - (z0 - z1) * np.abs(tt)])
    pares, largos = [], []

    def agregar(di, dj, L):
        a = (i[: n - di if di else n, : n - dj if dj else n] * n + j[: n - di if di else n, : n - dj if dj else n])
        pares.append(np.column_stack([a.ravel(), (a + di * n + dj).ravel()]))
        largos.append(np.full(a.size, L))

    agregar(1, 0, k)
    agregar(0, 1, k)
    agregar(1, 1, k * math.sqrt(2))
    a = (i[1:, :-1] * n + j[1:, :-1]).ravel()
    pares.append(np.column_stack([a, a - n + 1]))
    largos.append(np.full(a.size, k * math.sqrt(2)))
    agregar(2, 0, 2 * k)
    agregar(0, 2, 2 * k)
    E, L0 = np.vstack(pares), np.concatenate(largos)
    nv = n * n
    cnt = np.maximum(np.bincount(E[:, 0], minlength=nv) + np.bincount(E[:, 1], minlength=nv), 1)[:, None]
    fijos = np.array([0, (n - 1) * n, n * n - 1, n - 1])
    fijo_pos = np.asarray(esquinas, float)
    V = np.zeros_like(X)
    g = np.array([0.0, 0.0, -0.02])
    c = cumbrera
    for _ in range(pasos):
        V *= 0.96
        V += g
        Y = X + V
        for _ in range(6):
            d = Y[E[:, 1]] - Y[E[:, 0]]
            dist = np.linalg.norm(d, axis=1)
            corr = ((dist - L0) / np.maximum(dist, 1e-9))[:, None] * d * 0.5
            acc = np.column_stack([np.bincount(E[:, 0], corr[:, k], nv) - np.bincount(E[:, 1], corr[:, k], nv)
                                   for k in range(3)])
            Y += 1.2 * acc / cnt
            # La cumbrera: la tela no baja de ella (una restricción de un solo lado).
            dy = Y[:, 1] - c["y"]
            sobre = (np.abs(dy) < c["r"]) & (Y[:, 0] > c["x0"]) & (Y[:, 0] < c["x1"])
            if sobre.any():
                Y[sobre, 2] = np.maximum(Y[sobre, 2], c["z"] + np.sqrt(np.maximum(c["r"] ** 2 - dy[sobre] ** 2, 0.0)))
            Y[fijos] = fijo_pos
        V = Y - X
        X = Y
    caras = np.array([[p * n + q, (p + 1) * n + q, (p + 1) * n + q + 1, p * n + q + 1]
                      for p in range(n - 1) for q in range(n - 1)], np.int32)
    return X, caras, np.column_stack([u.ravel(), v.ravel()])


def cumbrera_como_arista(caras, uv, tol: float = 1e-6):
    """Las caras de una tela con la cumbrera (la diagonal u = v de su uv, de `ojal-0` a `ojal-2`) como
    una cadena de aristas, y esas aristas, para marcarlas como pliegue al suavizar: la tela queda
    0,65 d sobre el eje de la cuerda, y si el suavizado baja la cumbrera, la cuerda se ve a través de
    ella (T21e lo avisó, y pasaba). Un cuadrilátero que cruza la cumbrera se parte en dos triángulos a
    lo largo de ella; dos triángulos que la cruzan, con su arista común fuera de ella, la voltean."""
    uv = np.asarray(uv, float)
    cumbre = np.abs(uv[:, 0] - uv[:, 1]) < tol
    salida, tris = [], []
    for f in (list(map(int, f)) for f in caras):
        if len(f) == 4:
            a, b, c, d = f
            if cumbre[a] and cumbre[c]:
                salida += [(a, b, c), (a, c, d)]
            elif cumbre[b] and cumbre[d]:
                salida += [(b, c, d), (b, d, a)]
            else:
                salida.append(tuple(f))
        else:
            tris.append(tuple(f))
    # Los triángulos: cada arista (p, q) fuera de la cumbrera cuyos vértices opuestos (r, s) están en
    # ella se voltea a (r, s), sin cambiar el sentido de las caras.
    lado = {}
    for k, (p, q, r) in enumerate(tris):
        for x, y, z in ((p, q, r), (q, r, p), (r, p, q)):
            lado[(x, y)] = (k, z)
    hecho = set()
    for (p, q), (k, r) in list(lado.items()):
        if k in hecho or (q, p) not in lado:
            continue
        j, s = lado[(q, p)]
        if j in hecho or cumbre[p] or cumbre[q] or not (cumbre[r] and cumbre[s]):
            continue
        tris[k], tris[j] = (p, s, r), (s, q, r)
        hecho.update((k, j))
    salida += tris
    aristas = sorted({tuple(sorted((x, y))) for f in salida for x, y in zip(f, f[1:] + f[:1])
                      if cumbre[x] and cumbre[y]})
    return salida, aristas


def punto_uv(X: np.ndarray, n: int, u: float, v: float):
    """El punto y la normal de la tela (n × n nodos en el orden de `toldo`) en la uv (u, v)."""
    G = X.reshape(n, n, 3)
    fu, fv = u * (n - 1), v * (n - 1)
    i0, j0 = min(int(fu), n - 2), min(int(fv), n - 2)
    a, b = fu - i0, fv - j0
    p = ((1 - a) * (1 - b) * G[i0, j0] + a * (1 - b) * G[i0 + 1, j0] + a * b * G[i0 + 1, j0 + 1]
         + (1 - a) * b * G[i0, j0 + 1])
    du = (1 - b) * (G[i0 + 1, j0] - G[i0, j0]) + b * (G[i0 + 1, j0 + 1] - G[i0, j0 + 1])
    dv = (1 - a) * (G[i0, j0 + 1] - G[i0, j0]) + a * (G[i0 + 1, j0 + 1] - G[i0 + 1, j0])
    nor = np.cross(du, dv)
    return p, nor / np.linalg.norm(nor)


def uv_ojales(lado: float = 375.0) -> list[tuple[float, float]]:
    """La uv de los ocho ojales de un toldo, como los pone T21e: a OJAL_BORDE d de cada borde, de
    `ojal-0` a `ojal-3` en las esquinas (0, 0), (1, 0), (1, 1) y (0, 1), y de `ojal-4` a `ojal-7` en el
    medio de los bordes 0-1, 1-2, 2-3 y 3-0."""
    e = OJAL_BORDE / lado
    return [(e, e), (1 - e, e), (1 - e, 1 - e), (e, 1 - e), (0.5, e), (1 - e, 0.5), (0.5, 1 - e), (e, 0.5)]


def matriz_junta(pata, alto: float, giro: float, zb: float) -> np.ndarray:
    """La copia del amarre de la ficha en una junta de la mesa: la pata parada en `pata` (x, y), el
    travesaño acostado a la altura `alto`, del lado que da el giro alrededor de la vertical (0: del
    lado −y, a lo largo de x). T(pata, alto) · Rz(giro) · T(0, zb, 0) · Rx(90°) sobre la cuerda de la
    ficha, con la cruz de la ficha (`zb`): solo giros, nunca un espejo, que cambiaría el nudo."""
    def T(x, y, z):
        Mt = np.eye(4)
        Mt[:3, 3] = (x, y, z)
        return Mt
    Rx = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    c, s = math.cos(giro), math.sin(giro)
    Rz = np.array([[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]], float)
    return T(pata[0], pata[1], alto) @ Rz @ T(0, zb, 0) @ Rx


# --------------------------------------------------------------------------
# La forma de los árboles (la usa render/blender/utileria.py)
# --------------------------------------------------------------------------
def angulo(th, a):
    return (th - a + math.pi) % (2 * math.pi) - math.pi


def ondas(th, z, sem, n=(2, 3, 4, 5, 7)):
    """Un ruido periódico alrededor del tronco (sin costura), que cambia despacio con la altura."""
    r = np.random.default_rng(sem)
    tot, norma = 0.0, 0.0
    for k in n:
        a = r.uniform(0.5, 1.0) / k ** 0.8
        w = r.uniform(1 / 420, 1 / 140)
        ph, ph2 = r.uniform(0, 2 * math.pi, 2)
        tot = tot + a * np.sin(k * th + ph + 1.6 * np.sin(w * z + ph2))
        norma += a
    return tot / norma


class Tronco:
    """La forma de un eucalipto: el eje, apenas inclinado y curvo, y el radio en cada ángulo y altura:
    las raíces que se abren al pie y un tronco que no es redondo y se adelgaza hacia arriba. En la
    franja del nudo (±`franja` d de `nudo`) es el cilindro del motor: el eje vertical por `en` y el
    radio r0; la inclinación, la curva y lo disparejo vuelven de a poco fuera de ella."""

    def __init__(self, o, alto=1500.0):
        self.cx, self.cy = o["en"]
        self.r0 = o["r"]
        self.sem = o["semilla"]
        self.zn = o.get("nudo", 0.0)
        self.franja = o.get("franja", 15.0)
        self.alto = alto
        r = np.random.default_rng(self.sem)
        az = r.uniform(0, 2 * math.pi)
        self.inc = r.uniform(0.012, 0.03) * np.array([math.cos(az), math.sin(az)])
        self.fase = r.uniform(0, 2 * math.pi, 2)
        self.raiz = [(r.uniform(0, 2 * math.pi), r.uniform(0.18, 0.55), r.uniform(0.22, 0.45), r.uniform(16, 34))
                     for _ in range(int(r.integers(4, 7)))]

    def libre(self, z):
        """0 en la franja del nudo y 1 lejos de ella (sin nudo, 1)."""
        if self.zn <= 0:
            return np.ones_like(np.asarray(z, float))
        d = np.abs(np.asarray(z, float) - self.zn)
        t = np.clip((d - self.franja) / 30.0, 0.0, 1.0)
        return t * t * (3 - 2 * t)

    def eje(self, z):
        zz = np.maximum(z, 0.0)
        f1, f2 = self.fase
        w = self.libre(zz)
        ex = self.inc[0] * (zz - self.zn) + 13.0 * (np.sin(zz / 700 + f1) - math.sin(self.zn / 700 + f1))
        ey = self.inc[1] * (zz - self.zn) + 11.0 * (np.sin(zz / 820 + f2) - math.sin(self.zn / 820 + f2))
        return self.cx + w * ex, self.cy + w * ey

    def radio(self, th, z):
        zz = max(float(z), 0.0)
        w = float(self.libre(zz))
        conico = 1 - 0.16 * (zz - self.zn) / self.alto
        base = 1 + 0.3 * math.exp(-zz / 30.0)
        raices = 0.0
        for a, s, ancho, h in self.raiz:
            raices = raices + s * np.exp(-(angulo(th, a) / ancho) ** 2) * math.exp(-zz / h)
        irreg = 0.04 * ondas(th, zz, self.sem) + 0.012 * ondas(th, zz * 3.0, self.sem + 7, (6, 9, 11))
        if w < 1.0:
            conico, base = 1 + w * (conico - 1), 1 + w * (base - 1)
        return self.r0 * conico * base * (1 + w * raices) * (1 + w * irreg)


# --------------------------------------------------------------------------
# Los lugares de los pilotos
# --------------------------------------------------------------------------
def comedor() -> Lugar:
    """El comedor: los árboles A (20 cm) y B (35 cm) a 6,25 m, la cumbrera a 1,9 m, el toldo arena de
    3 × 3 m en rombo sobre ella, con sus esquinas de los lados a 1,1 m y a 1,9 m de la cumbrera (tensas),
    una al poste de 7 cm y otra al árbol C (40 cm). El as de guía ata la cumbrera al árbol A y el tensor,
    al B, a 60 cm del tronco: por eso B está 75 cm más allá que en el diseño (Gabriel, 29 nov). La
    cumbrera llega hasta el firme del tensor; su copia la pone `preparar`, porque sale del motor."""
    A, B, C = (-344.0, 0.0), (-344.0 + 6.25 * M, 0.0), (90.0, 470.0)
    rA, rB, rC = 10 * CM, 17.5 * CM, 20 * CM
    zc = 1.9 * M - 0.5
    poste_ = (0.0, -430.0)
    lona_ = {"esquinas": [(-265.0, 0.0, zc + 1.2), (0.0, -240.0, 140.0), (265.0, 0.0, zc + 1.2), (0.0, 240.0, 140.0)],
             "lado": 3 * M, "n": 31, "cumbrera": {"y": 0.0, "z": zc, "x0": -330.0, "x1": 330.0, "r": 1.3},
             "ancho": 240.0, "color": (172, 152, 112)}
    cumbrera = np.vstack([vuelta(A, rA, zc, (A[0] + 20, 0))[::-1],
                          recta((A[0] + rA + 0.6, 0, zc), punta_tensor(B, rB, zc), comba=1.5)])
    objetos = [arbol("arbol-a", A, rA, 1, zc), arbol("arbol-b", B, rB, 2, zc), arbol("arbol-c", C, rC, 3),
               poste("poste", poste_, 3.5 * CM, 1.2 * M)]
    return Lugar(
        "comedor", "El comedor", objetos, [Cuerda("cumbrera", cumbrera, 1.0, "real", provisional=True)],
        focos={"as-de-guia": [A[0], A[1], zc]}, hierba=[(A[0], A[1] - 30), poste_, (0.0, -235.0)],
        referencia={"pos": (-860.0, -560.0, 205.0), "mira": (20.0, 10.0, 150.0)},
        tomas=[
            Toma("comedor-toldo", "El comedor, de lejos",
                 "Los árboles A (20 cm) y B (35 cm), con la cumbrera a 1,9 m y el toldo arena de 3 × 3 m en rombo "
                 "sobre ella, tenso; su esquina del lado de la cámara va al árbol C y la otra, al poste.",
                 camara={"pos": (-660.0, 560.0, 205.0), "mira": (-30.0, 30.0, 170.0)}, fov=40.0),
            Toma("comedor-arbol", "El árbol A, de cerca: donde va el as de guía",
                 "La corteza fotografiada del eucalipto. En la franja del nudo, el tronco es el cilindro del "
                 "motor; aquí la cumbrera solo da una vuelta al tronco, hasta que T21e ponga el as de guía.",
                 cerca={"mira": (-344.0, 0.0, 234.0), "dist": 150.0, "elev": 8.0, "giro": 35.0}),
            Toma("comedor-esquina", "Una esquina de la lona, de cerca",
                 "La esquina del lado del sol, con su ojal de latón y la cuerda que va al árbol C: el tejido, el "
                 "dobladillo con sus costuras, el refuerzo de la esquina y las arrugas que salen de los ojales.",
                 camara={"pos": (-90.0, 320.0, 175.0), "mira": (5.0, 232.0, 142.0)}, fov=38.0),
            Toma("comedor-tensor", "El tensor en el árbol B, de cerca",
                 "El tensor apretado de la ficha, a 60 cm del tronco: la cuerda baja del seno que hace de polea, "
                 "rodea el tronco por detrás y sube por el seno; vuelve a bajar, da vuelta y media al tronco y el "
                 "chicote cuelga. B quedó 75 cm más allá, para que el nudo no toque el toldo.",
                 cerca={"mira": (B[0] - rB - 35.0, 0.0, zc - 7.0), "dist": 190.0, "elev": 12.0, "giro": 30.0},
                 fov=38.0),
            Toma("comedor-prusik", "El prusik de la esquina de A, de cerca",
                 "El prusik apretado, a 25 cm de la esquina: tres vueltas arriba y tres abajo de los tramos, lado a "
                 "lado. Su anillo de cordino de 5,3 mm, cerrado con un pescador doble, pasa por el ojal con una "
                 "presilla de alondra (Gabriel, 29 nov).",
                 cerca={"mira": (-276.0, 0.0, zc), "dist": 70.0, "elev": 20.0, "giro": 30.0}, fov=34.0),
        ],
        lona=lona_, tierra={"cerca": 700.0})


# Dónde llegan las cuerdas de los lados (Gabriel, 30 nov): a 75 cm de la tierra en el poste y a 70 en el
# árbol C. Son los números del motor (`toldo.POSTE` y `toldo.ARBOL_C`), y una prueba los compara.
ANCLA_POSTE, ANCLA_ARBOL = 94.0, 87.0


def anclas_comedor(l: Lugar) -> tuple[np.ndarray, np.ndarray]:
    """Donde llegan las dos cuerdas de los lados del toldo: a la madera del poste, del lado de la lona, y a
    la corteza del árbol C, del lado de la esquina."""
    p, c = l.objeto("poste").datos, l.objeto("arbol-c").datos
    poste_ = np.array([p["en"][0], p["en"][1] + p["r"] + 0.6, ANCLA_POSTE])
    d = np.array(l.lona["esquinas"][3][:2]) - c["en"]
    d /= np.linalg.norm(d)
    return poste_, np.array([*(np.array(c["en"]) + d * (c["r"] + 0.6)), ANCLA_ARBOL])


def _cuerdas_comedor(l: Lugar, ojales: list, lados: tuple = (None, None)) -> list[Cuerda]:
    """Las cuerdas de las esquinas de los lados del toldo, que salen de sus ojales: una al poste y otra,
    gruesa, al árbol C, con su vuelta. `lados`: su forma, del ojal a su ancla, en el cuadro que da el motor;
    sin ella, van quietas, con una comba chica."""
    anclas = anclas_comedor(l)
    p, C = l.objeto("poste").datos, l.objeto("arbol-c").datos
    cuerdas = []
    for nombre, k, o, ancla, forma, comba, grosor in (("viento-poste", 1, p, anclas[0], lados[0], 4.0, 1.0),
                                                      ("viento-arbol", 3, C, anclas[1], lados[1], 6.0, 1.5)):
        e = np.asarray(ojales[k][0])
        P = np.vstack([e, recta(e, ancla, comba=comba)[1:]]) if forma is None else catmull_rom_puntos(forma)
        fin = vuelta(o["en"], o["r"] + (grosor - 1.0) / 2, ancla[2], tuple(ancla[:2]),
                     tronco=Tronco(o) if o is C else None)
        cuerdas.append(Cuerda(nombre, np.vstack([P, fin]), grosor))
    return cuerdas


def _tensor_comedor(l: Lugar, aviso=print) -> "TensorEnArbol":
    """El tensor del árbol B del comedor, a la altura de la cumbrera, con el firme hacia A."""
    B = l.objeto("arbol-b")
    return TensorEnArbol(Tronco(B.datos), B.datos["nudo"], (-1.0, 0.0), aviso)


COLGADA = 48 * CM        # d: de la tabla de la repisa a su palo: caben los dos as de guía (T21e)


def cocina() -> Lugar:
    """La cocina: la mesa de palos de 1,2 × 0,8 m y 75 cm de alto, con un amarre cuadrado en cada una de
    sus 8 juntas (copias del apretado de la ficha), el tablero, las ollas y la olla grande; y la repisa
    de la eslinga de andamio: dos postes de 8 cm, el palo a 1,4 m y la tabla de la ficha, 48 cm más
    abajo. La cuerda de la repisa la trae el motor, con sus dos as de guía (Gabriel, 29 nov: «Como en mis
    fotos»), así que la tabla y lo que lleva encima solo salen en su escena."""
    from .anfitrion import Cruz
    from .spec import cargar
    cruz = Cruz(cargar("amarre-cuadrado").anfitrion)
    r = cruz.radio
    patas = [(-69.0, -44.0), (69.0, -44.0), (-69.0, 44.0), (69.0, 44.0)]   # pata-1 a pata-4 (T21e)
    largo_h, corto_h = 87.5, 60.0
    juntas = []
    for px, py in patas:
        juntas.append(matriz_junta((px, py), largo_h, 0.0 if py < 0 else math.pi, cruz.zb))
        juntas.append(matriz_junta((px, py), corto_h, math.pi / 2 if px > 0 else -math.pi / 2, cruz.zb))
    sep = cruz.zt - cruz.zb
    objetos = [palo(f"pata-{k + 1}", (px, py, 0.0), (px, py, 102.0), r) for k, (px, py) in enumerate(patas)]
    for k, s in enumerate((-1, 1)):
        objetos.append(palo(f"travesano-largo-{k + 1}", (-98.0, s * (44 + sep), largo_h), (98.0, s * (44 + sep), largo_h), r))
        objetos.append(palo(f"travesano-corto-{k + 1}", (s * (69 + sep), -68.0, corto_h), (s * (69 + sep), 68.0, corto_h), r))
    zt = largo_h + r + 1.875
    for k, x in enumerate(np.arange(-58.5, 58.6, 3.9)):
        objetos.append(palo(f"tablero-{k + 1}", (float(x), -58.0, zt), (float(x), 58.0, zt), 1.875))
    ry, zp = 235.0, 176.0
    zb_tabla = zp - COLGADA
    objetos += [
        palo("palo-repisa", (-108.0, ry, zp), (108.0, ry, zp), 2.5),
        poste("poste-repisa-1", (-87.5, ry), 5.0, 180.0),
        poste("poste-repisa-2", (87.5, ry), 5.0, 180.0),
        tabla("tabla-repisa", (0.0, ry, zb_tabla), 125.0, 12.0, 3.0),
        olla("olla-1", (-28.0, -2.0, zt + 1.875), 12.5, 14.0),
        olla("olla-2", (24.0, 12.0, zt + 1.875), 10.0, 11.0),
        taza("taza-1", (44.0, -24.0, zt + 1.875)),
        taza("taza-2", (-30.0, ry, zb_tabla + 1.5)),
        taza("taza-3", (-14.0, ry, zb_tabla + 1.5)),
        olla("olla-3", (22.0, ry, zb_tabla + 1.5), 7.0, 8.0),
        # La olla grande, de 40 cm, la última que se apoya en la mesa (`tasks/t/practica.md`). Va en el hueco
        # que dejan las otras, hacia el medio de la mesa y la pata 2, y sus asas, en el de en medio.
        olla("olla-4", (8.0, -30.0, zt + 1.875), 25.0, 49.6, giro=105.0),
    ]
    return Lugar(
        "cocina", "La cocina", objetos, [],
        focos={"amarre-cuadrado": [-69.0, -44.0 - sep, largo_h], "eslinga-de-andamio": [56.0, ry, zb_tabla]},
        hierba=[(-69.0, -44.0), (0.0, 235.0), (-40.0, 0.0)],
        referencia={"pos": (-300.0, -470.0, 230.0), "mira": (0.0, 80.0, 85.0)},
        tomas=[
            Toma("cocina-lejos", "La cocina, de lejos",
                 "La mesa de palos (1,2 × 0,8 m y 75 cm de alto), con un amarre cuadrado en cada una de sus 8 juntas, "
                 "las ollas de peltre (la grande, de 40 cm) y la repisa: dos postes de 8 cm, el palo a 1,4 m y la "
                 "tabla, 48 cm más abajo.",
                 camara={"pos": (-300.0, -470.0, 230.0), "mira": (0.0, 80.0, 85.0)}, fov=38.0),
            Toma("cocina-junta", "Una junta de la mesa, de cerca",
                 "La copia del amarre cuadrado apretado con el motor, girada a cada junta y nunca en espejo: el "
                 "motor ata una y repite sus cuadros en las demás.",
                 cerca={"mira": (-69.0, -49.0, 82.0), "dist": 85.0, "elev": 18.0, "giro": 30.0}, fov=34.0),
            Toma("cocina-repisa", "La repisa, de cerca",
                 "La tabla de la ficha de la eslinga de andamio (9,6 × 2,4 cm), con las ollas y las tazas, en su "
                 "lugar y sin cuerda: las dos eslingas, con sus as de guía, las trae el motor.",
                 cerca={"mira": (8.0, 235.0, 142.0), "dist": 230.0, "elev": 8.0, "giro": -45.0}),
        ],
        copias=[("amarres", "amarre-cuadrado", "real", [M_.tolist() for M_ in juntas])],
        tierra={"cerca": 450.0},
        solo={n: "eslinga-de-andamio" for n in ("tabla-repisa", "taza-2", "taza-3", "olla-3")})


LUGARES = {"comedor": comedor, "cocina": cocina}


def lugar(clave: str) -> Lugar:
    if clave not in LUGARES:
        raise UtileriaError(f"no hay un lugar «{clave}»: los que hay son {', '.join(LUGARES)}")
    return LUGARES[clave]()


# --------------------------------------------------------------------------
# El sol y las cámaras
# --------------------------------------------------------------------------
def _az(camara: dict) -> float:
    d = np.subtract(camara["pos"], camara["mira"])
    return math.atan2(d[0], -d[1])


def aspecto_de(l: Lugar) -> dict:
    """El aspecto del campamento con el sol del lugar: el giro del HDRI que pone su sol atrás a la
    izquierda de la toma de referencia. Es el mismo en todas las escenas del lugar."""
    from .aspecto import VIDEO, ajustes_aspecto
    return {**ajustes_aspecto(VIDEO["campamento"], _az(l.referencia)), "hdri_inclinacion": 0.0}


def sol_en_planta(l: Lugar) -> np.ndarray:
    """La dirección del sol en el plano (hacia el sol), unitaria."""
    from .aspecto import SOL_CAMPAMENTO
    az = _az(l.referencia)
    phi = math.radians(SOL_CAMPAMENTO)
    cam = np.array([math.sin(az), -math.cos(az)])
    der = np.array([math.cos(az), math.sin(az)])
    return math.cos(phi) * cam + math.sin(phi) * der


def camara_de(l: Lugar, t: Toma) -> dict:
    """La cámara de una toma: la directa, o la de cerca con el sol detrás, girada `giro` grados."""
    if t.camara is not None:
        return {"pos": [float(x) for x in t.camara["pos"]], "mira": [float(x) for x in t.camara["mira"]], "fov": t.fov}
    c = t.cerca
    sol = sol_en_planta(l)
    g = math.radians(c["giro"])
    hz = np.array([sol[0] * math.cos(g) - sol[1] * math.sin(g), sol[0] * math.sin(g) + sol[1] * math.cos(g)])
    el = math.radians(c["elev"])
    mira = np.asarray(c["mira"], float)
    pos = mira + c["dist"] * np.array([hz[0] * math.cos(el), hz[1] * math.cos(el), math.sin(el)])
    return {"pos": pos.tolist(), "mira": mira.tolist(), "fov": t.fov}


# --------------------------------------------------------------------------
# Lo que sale de numpy: las cuerdas, la lona y las copias
# --------------------------------------------------------------------------
def malla_cuerda(nombre: str, P, carpeta: Path, grosor: float = 1.0, estilo: str = "real-claro",
                 h: float = H_CUERDA, sub: int = 3, lados: int = 64, remates: int = 2) -> dict:
    """La malla con la trenza de una cuerda quieta, en `carpeta`/<nombre>.npz. `remates`: cuántas puntas
    llevan cinta (2; 1, la del final, porque la otra sigue en otra cuerda; 0, en un anillo cerrado)."""
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    X = remuestrear(P, h)
    tramos = [[0, len(X) - 1, 0]] if remates == 0 else _tramos(len(X), h, None, remates == 2)
    m = malla_trenza(X, radio=0.5 * grosor, grosor=grosor, tramos=tramos, sub=sub, lados=lados,
                     mosaico=ESTILOS[estilo].mosaico)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "malla": str(ruta), "estilo": estilo}


CODIGO_APRETADO = ("nudos/apretar.py", "nudos/anfitrion.py", "nudos/construir.py")


def _huella_apretado(slug: str) -> str:
    h = hashlib.sha256()
    h.update((RAIZ / "specs" / f"{slug}.yaml").read_bytes())
    for r in CODIGO_APRETADO:
        h.update((RAIZ / r).read_bytes())
    for carpeta in ("nudos/plantillas", "nudos/fisica"):
        for p in sorted((RAIZ / carpeta).glob("*.py")):
            h.update(p.read_bytes())
    return h.hexdigest()[:16]


def apretado(slug: str, cache: Path = DESTINO / "apretados", aviso=print, cuerdas: bool = False) -> tuple:
    """El nudo apretado de la ficha de `slug`, construido con el motor: sus puntos y su h; con `cuerdas`,
    también de qué cuerda es cada punto (en el orden de la ficha). Se guarda en `cache`, con una huella
    de la especificación y del código que lo arma."""
    huella = _huella_apretado(slug)
    ruta = cache / f"{slug}.npz"
    if ruta.exists():
        with np.load(ruta) as z:
            if str(z["huella"]) == huella and (not cuerdas or "cuerda" in z):
                X, h = z["X"].astype(float), float(z["h"])
                return (X, h, z["cuerda"].astype(int)) if cuerdas else (X, h)
    from .construir import construir
    from .spec import cargar
    aviso(f"{slug}: el nudo apretado con el motor (se construye una vez)")
    antes = os.environ.get("NUDOS_MOTOR")
    os.environ["NUDOS_MOTOR"] = "1"
    try:
        modelo = construir(cargar(slug))
    finally:
        if antes is None:
            os.environ.pop("NUDOS_MOTOR", None)
        else:
            os.environ["NUDOS_MOTOR"] = antes
    if modelo.apretado is None:
        raise UtileriaError(f"{slug}: el nudo no tiene apretado con el motor")
    X, h = np.asarray(modelo.apretado.puntos, float), float(modelo.apretado.h)
    rep = modelo.apretado.reparto
    cuerda = np.zeros(len(X), int) if rep is None else np.asarray(rep.cuerda, int)
    cache.mkdir(parents=True, exist_ok=True)
    np.savez(ruta, X=X, h=h, huella=huella, cuerda=cuerda)
    return (X, h, cuerda) if cuerdas else (X, h)


# --------------------------------------------------------------------------
# El tensor en el árbol B (el comedor)
# --------------------------------------------------------------------------
TENSOR_DIST = 75.0    # d: el fondo del seno que hace de polea queda a 60 cm del tronco
TENSOR_CORTE = 7.5    # d: en la ficha, más cerca del poste la cuerda ya dejó el nudo y va al poste o vuelve de él
TENSOR_FIRME = 30.0   # d: lo que queda del firme de la ficha antes del nudo; ahí empieza la copia
TENSOR_COLA = 35.0    # d: lo que cuelga el chicote, pegado a la corteza, después de la segunda vuelta


def punta_tensor(centro, r: float, z: float, hacia=(-1.0, 0.0)) -> np.ndarray:
    """Donde empieza la copia del tensor de `tensor_en_arbol`, en el firme: ahí llega la cumbrera."""
    u = np.asarray(hacia, float) / math.hypot(hacia[0], hacia[1])
    x, y = np.asarray(centro, float) + u * (r + TENSOR_DIST + TENSOR_FIRME)
    return np.array([x, y, float(z)])


def _bezier(p0, t0, p3, t3, n: int = 40) -> np.ndarray:
    """De p0, saliendo con la dirección t0, a p3, llegando con la dirección t3 (las dos unitarias)."""
    p0, p3 = np.asarray(p0, float), np.asarray(p3, float)
    L = float(np.linalg.norm(p3 - p0))
    p1, p2 = p0 + np.asarray(t0, float) * L / 3, p3 - np.asarray(t3, float) * L / 3
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3


def _unitario(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


class TensorEnArbol:
    """La copia del tensor en un árbol, como en el comedor. El nudo es el apretado de la ficha, con el fondo
    del seno que hace de polea a TENSOR_DIST d del tronco y el firme a la altura z. Lo que en la ficha va al
    poste es el mismo trazado con el radio del árbol: la cuerda baja del nudo, rodea el tronco por detrás y
    sube por el seno; vuelve a bajar, da otra vuelta al tronco y el chicote cuelga pegado a la corteza.

    Sin viento queda quieto (`cuerda()`), a la altura de la cumbrera recta. Con los cuadros del motor, la
    cumbrera cede y se mueve de lado, y el nudo la sigue: gira alrededor de `centro`, donde la cumbrera del
    motor llega a la corteza, hasta que su firme apunta a ella (`cuerda(punta)`). Las vueltas al tronco no se
    mueven: las aprieta el tensor."""

    def __init__(self, tronco: "Tronco", z: float, hacia=(-1.0, 0.0), aviso=print):
        X, _ = apretado("tensor", aviso=aviso)
        lado = np.sign(X[:, 1] - TENSOR_CORTE)
        cortes = [i + 1 for i in range(len(lado) - 1) if lado[i] != lado[i + 1]]
        if len(cortes) != 4:
            raise UtileriaError(f"tensor: la cuerda pasa {len(cortes)} veces por y = {TENSOR_CORTE} de la ficha, y "
                                "se esperaban 4: baja al poste, sube por el seno, vuelve a bajar y sube el chicote")
        baja, sube, vuelve, _ = cortes
        i0 = int(np.argmax(X[:, 1] <= TENSOR_CORTE + TENSOR_FIRME))
        # La ficha: el poste a lo largo de x y el nudo en la mesa, con el firme hacia +y. En la escena, la x de
        # la ficha es la altura (el eje del tronco), la y va hacia el firme (`hacia`) y la z queda de lado.
        u = np.array([hacia[0], hacia[1], 0.0]) / math.hypot(hacia[0], hacia[1])
        arriba = np.array([0.0, 0.0, 1.0])
        R = np.column_stack([arriba, u, np.cross(arriba, u)])
        firme = X[i0:i0 + 10]
        ref = np.array([firme[:, 0].mean(), TENSOR_CORTE, firme[:, 2].mean()])
        self.tronco, self.hacia = tronco, u
        C = np.array([tronco.cx, tronco.cy, 0.0])
        destino = C + u * (tronco.r0 + TENSOR_DIST) + arriba * float(z)
        self.nudo = (X[i0:baja] - ref) @ R.T + destino      # el firme, los dos lazos y el seno, hasta que baja al poste
        self.seno = (X[sube:vuelve] - ref) @ R.T + destino  # la que sube por el seno y vuelve a bajar
        self.rho = tronco.r0 + 0.55
        self.centro = C + u * (tronco.r0 + 0.5) + arriba * float(z)
        self.punta = punta_tensor((tronco.cx, tronco.cy), tronco.r0, z, hacia)
        self.largo = float(np.linalg.norm(self.punta - self.centro))   # d: de ahí a donde empieza la copia
        q1, q2, q3 = self.nudo[-1], self.seno[0], self.seno[-1]
        # Donde la cuerda llega al tronco y lo deja, con el tensor quieto: las vueltas no se mueven.
        self.th = (self._tangente(q1, +1), self._tangente(q2, -1) - 2 * math.pi, self._tangente(q3, -1))
        self.z = (q1[2], q2[2], q3[2])

    def _tangente(self, Q, lado: int) -> float:
        """El ángulo del punto del tronco donde llega, tangente, la cuerda que viene de Q (lado ±1)."""
        d = np.asarray(Q[:2]) - [self.tronco.cx, self.tronco.cy]
        return math.atan2(d[1], d[0]) - lado * math.acos(self.rho / float(np.linalg.norm(d)))

    def _en(self, th, zz) -> np.ndarray:
        return np.array([self.tronco.cx + self.rho * math.cos(th), self.tronco.cy + self.rho * math.sin(th), zz])

    def _arco(self, th0, th1, z0, z1, m0: float = 0.0, m1: float = 0.0) -> np.ndarray:
        """La vuelta al tronco de th0 a th1, de la altura z0 a la z1. La cuerda entra subiendo m0 por d y sale
        subiendo m1: lo pierde en la primera parte y lo toma en la última, para que no se vea un quiebre."""
        s = abs(th1 - th0) * self.rho
        n = max(8, int(s / 0.25))
        t = np.linspace(th0, th1, n)
        x = np.linspace(0.0, s, n)
        entra, sale = np.clip(1 - x / self.rho, 0.0, 1.0), np.clip(1 - (s - x) / self.rho, 0.0, 1.0)
        zz = np.linspace(z0, z1, n) + m0 * x * entra ** 2 - m1 * (s - x) * sale ** 2
        return np.column_stack([self.tronco.cx + self.rho * np.cos(t), self.tronco.cy + self.rho * np.sin(t), zz])

    def _giro(self, punta) -> np.ndarray:
        """El giro, sin torcerse, que lleva el firme quieto hacia `punta`."""
        a, b = self.hacia, _unitario(np.asarray(punta, float) - self.centro)
        v, c = np.cross(a, b), float(a @ b)
        K = np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]])
        return np.eye(3) + K + K @ K / (1.0 + c)

    def cuerda(self, punta=None) -> np.ndarray:
        """La cuerda del tensor, desde donde llega la cumbrera hasta la punta del chicote. `punta`: hacia dónde
        mira su firme desde `centro`; sin ella, quieto."""
        nudo, seno, inicio = self.nudo, self.seno, self.punta
        if punta is not None:
            R = self._giro(punta)
            nudo, seno, inicio = [(P - self.centro) @ R.T + self.centro for P in (nudo, seno, inicio)]
        (th1, th2, th3), (z1, z2, z3) = self.th, self.z

        def llega(q, th, zz, s):
            """La cuerda de q al tronco, con su pendiente: el punto, su dirección al llegar y la pendiente."""
            p = self._en(th, zz)
            m = (zz - q[2]) / float(np.linalg.norm(p[:2] - q[:2]))
            return p, _unitario([-math.sin(th) * s, math.cos(th) * s, m]), m

        # La primera vuelta: del nudo a un lado del tronco, por detrás, y desde el otro lado sube al seno.
        q1, q2, q3 = nudo[-1], seno[0], seno[-1]
        p1, d1, m1 = llega(q1, th1, z1, -1)
        p2, d2, m2 = llega(q2, th2, z2, +1)
        ida = _bezier(q1, _unitario(nudo[-1] - nudo[-2]), p1, d1)
        vuelta1 = self._arco(th1, th2, z1, z2, m1, -m2)
        regreso = _bezier(p2, -d2, q2, _unitario(seno[1] - seno[0]))
        # La segunda: vuelve a bajar del seno, da vuelta y media al tronco, bajando, y el chicote cuelga del
        # lado del primer tramo (en el comedor, el del sol).
        p3, d3, m3 = llega(q3, th3, z3, +1)
        th4, z4 = th3 + 3 * math.pi, z3 - 2.6
        ida2 = _bezier(q3, _unitario(seno[-1] - seno[-2]), p3, d3)
        vuelta2 = self._arco(th3, th4, z3, z4, m3)
        curva = 3.0
        psi = np.linspace(0.0, math.pi / 2, 16)
        adelante = np.concatenate([curva * np.sin(psi), np.full(30, curva)])
        abajo = np.concatenate([curva * (1 - np.cos(psi)), np.linspace(curva, TENSOR_COLA, 31)[1:]])
        cola = []
        for a, b in zip(adelante, abajo):
            zz, th = z4 - b, th4 + a / self.rho
            ex, ey = self.tronco.eje(zz)
            rr = float(np.atleast_1d(self.tronco.radio(np.array([th]), zz))[0]) + 0.55
            cola.append([float(ex) + rr * math.cos(th), float(ey) + rr * math.sin(th), zz])
        P = np.vstack([inicio, nudo, ida[1:], vuelta1[1:], regreso[1:], seno[1:], ida2[1:], vuelta2[1:],
                       np.asarray(cola)[1:]])
        return remuestrear(P, 0.2)


def tensor_en_arbol(tronco: "Tronco", z: float, hacia=(-1.0, 0.0), aviso=print) -> np.ndarray:
    """La cuerda del tensor quieto en un árbol (`TensorEnArbol`), desde `punta_tensor` (en el firme, donde
    llega la cumbrera desde `hacia`) hasta la punta del chicote."""
    return TensorEnArbol(tronco, z, hacia, aviso).cuerda()


# --------------------------------------------------------------------------
# Los prusiks de la cumbrera (el comedor)
# --------------------------------------------------------------------------
PRUSIK_DIST = 25 * CM     # d: del ojal de la esquina al prusik, hacia el árbol (Gabriel, 29 nov)
CORDINO = 2.0 / 3.0       # d: el cordino de 5,3 mm (la gruesa de la ficha es de 12 mm, y la cumbrera, de 8 mm)
ANILLO_COLGADO = 34.0     # d: lo que cuelga el anillo bajo el prusik, antes de pasarlo por el ojal: el mismo
                          # cordino que después va del prusik al ojal y lo abraza
PASAR_ANILLO = 120        # cuadros (2 s): lo que tarda el anillo en ir de colgar al ojal, mientras baja la lona
NUDO_ANILLO = 3 * CORDINO / 2 + 0.04   # d: el radio del pescador doble que cierra el anillo, sin sus puntas
LLEVAR_ANILLO = 0.8       # la parte de ese rato en que va por el aire; en lo que queda, pasa por el ojal


def _marco(t, s) -> tuple:
    """e1: el lado s, perpendicular a t; e2: t; e3 = e1 × e2."""
    e2 = _unitario(t)
    s = np.asarray(s, float)
    e1 = _unitario(s - (s @ e2) * e2)
    return e1, e2, np.cross(e1, e2)


def prusik_apretado(O, t, s, rh: float = 0.5, rc: float = CORDINO / 2, vueltas: int = 3) -> dict:
    """El prusik apretado sobre una cuerda de radio rh, con el trazado de su ficha: tres vueltas arriba y
    tres abajo de los tramos, una el espejo de la otra, la gaza del lado de los tramos y los tramos por
    encima de ella. En la ficha las vueltas van separadas, para que se lean (y así queda su apretado: a
    2/3 mediría 26 cm); aquí van lado a lado, como quedan de verdad. O es el centro, en el eje de la
    cuerda; t, la dirección de la cuerda, y s, el lado de la gaza y los tramos. Da la cuerda, desde donde
    el primer tramo cruza sobre la gaza hasta donde la cruza el segundo, con la dirección en esas puntas."""
    e1, e2, e3 = _marco(t, s)
    O = np.asarray(O, float)

    def pt(R, phi, y):
        return O + R * (math.cos(phi) * e1 + math.sin(phi) * e3) + y * e2

    Rc = rh + rc                  # el eje del cordino en las vueltas
    Rg = Rc + 2 * rc + 0.02       # la gaza, encima de las vueltas
    Rt = Rg + 2 * rc + 0.02       # los tramos, encima de la gaza
    e = rc + 0.03                 # cada tramo, a un lado del medio
    paso = 2 * rc + 0.03          # las vueltas, lado a lado
    phi0, phi_t = 1.2, 0.75       # donde empiezan las vueltas, y por donde bajan los tramos, lejos de la gaza
    y0 = e + 0.5 * rc
    phi = np.linspace(phi0, 2 * math.pi * vueltas, 48 * vueltas)
    y = y0 + paso * (phi - phi0) / (2 * math.pi)
    # En su última media vuelta, la de arriba sube sobre las vueltas: de ahí sale la gaza (y la de abajo,
    # su espejo, baja de la gaza a las vueltas).
    sube = np.clip((phi - (phi[-1] - math.pi)) / math.pi, 0.0, 1.0)
    R = Rc + (Rg - Rc) * sube * sube * (3 - 2 * sube)
    arriba = np.array([pt(r, f, yy) for r, f, yy in zip(R, phi, y)])
    abajo = np.array([pt(r, f, -yy) for r, f, yy in zip(R, phi, y)])[::-1]
    radial = math.cos(phi_t) * e1 + math.sin(phi_t) * e3
    arco_t = np.linspace(0.0, phi_t, 12)
    entra = np.vstack([np.array([pt(Rt, f, e) for f in arco_t]),
                       _bezier(pt(Rt, phi_t, e), -radial, arriba[0], _unitario(arriba[1] - arriba[0]), 16)[1:]])
    sale = np.vstack([_bezier(abajo[-1], _unitario(abajo[-1] - abajo[-2]), pt(Rt, phi_t, -e), radial, 16),
                      np.array([pt(Rt, f, -e) for f in arco_t[::-1]])[1:]])
    # La gaza: de la última vuelta de arriba baja por encima de las vueltas y entra en la de abajo.
    g1, g2 = pt(Rg, 0.0, y[-1] - 0.6), pt(Rg, 0.0, -(y[-1] - 0.6))
    gaza = np.vstack([_bezier(arriba[-1], _unitario(arriba[-1] - arriba[-2]), g1, -e2, 16),
                      recta(g1, g2, n=int(np.linalg.norm(g2 - g1) / 0.2) + 2)[1:-1],
                      _bezier(g2, -e2, abajo[0], _unitario(abajo[1] - abajo[0]), 16)])
    P = np.vstack([entra, arriba[1:], gaza[1:], abajo[1:], sale[1:]])
    return {"cuerda": P, "entra": (P[0], _unitario(P[1] - P[0])), "sale": (P[-1], _unitario(P[-1] - P[-2])),
            "marco": (e1, e2, e3), "centro": O, "radio_tramos": Rt, "rc": rc, "largo": float(y[-1])}


def _pescador_doble(a, d, rc: float = CORDINO / 2) -> list[np.ndarray]:
    """El pescador doble que cierra el anillo, como dos barriles de dos vueltas alrededor del cordino, cada
    uno con su punta afuera: a es el centro del nudo y d, la dirección del cordino allí."""
    d = _unitario(d)
    n = _unitario(np.cross(d, [0.0, 0.0, 1.0]) if abs(d[2]) < 0.9 else np.cross(d, [1.0, 0.0, 0.0]))
    b = np.cross(d, n)
    R = 2 * rc + 0.02
    barriles = []
    for signo in (-1, 1):
        f = np.linspace(0.0, 4 * math.pi, 96)
        x = signo * (0.35 + 0.95 * f / (4 * math.pi) * 2.2)
        r = np.where(f < 1.2, rc + (R - rc) * f / 1.2, R)          # empieza adentro del cordino
        P = a + x[:, None] * d + r[:, None] * (np.cos(signo * f)[:, None] * n + np.sin(signo * f)[:, None] * b)
        fin, tf = P[-1], _unitario(P[-1] - P[-2])
        punta = _bezier(fin, tf, fin + signo * 1.6 * d + 0.9 * _unitario(P[-1] - a - (P[-1] - a) @ d * d),
                        signo * d, 12)
        barriles.append(np.vstack([P, punta[1:]]))
    return barriles


def _anillo_tendido(pr: dict, largo: float = ANILLO_COLGADO, alfa: float = 0.0, meta=None):
    """El anillo tendido desde el prusik: del segundo tramo va, da la vuelta y vuelve por el primero. Con
    alfa = 0 sigue el lado s del prusik (cuelga, si es hacia abajo); con alfa = π/2 va hacia `meta`, sobre la
    cuerda. Da la cuerda (de la salida a la entrada del prusik) y dónde va el pescador doble, en el segundo
    tramo, con su dirección."""
    e1, e2, e3 = pr["marco"]
    (q2, d2), (q1, d1) = pr["sale"], pr["entra"]
    c, s = math.cos(alfa), math.sin(alfa)
    h = e2 if meta is None else _unitario(np.asarray(meta, float) - (q1 + q2) / 2)
    d = e1 if alfa == 0.0 else _unitario(c * e1 + s * h)
    # Los dos tramos se abren un poco: el pescador doble, en el segundo, aparta al primero. Colgando van uno a
    # cada lado del prusik; sobre la cuerda, uno a cada lado de ella.
    abre = 0.72 - float((q1 - q2) @ e2) / 2
    lado = c * e2 + s * e3
    lado = e2 if alfa == 0.0 else _unitario(lado - (lado @ d) * d)
    sale = 2.5 * _unitario(e1 + d)
    b2, b1 = q2 + sale - abre * lado, q1 + sale + abre * lado
    c2, c1 = b2 + (largo - 2.5) * d, b1 + (largo - 2.5) * d
    m, w = (c1 + c2) / 2, c1 - c2
    w = _unitario(w - (w @ d) * d)
    r = float((c1 - c2) @ w) / 2
    th = np.linspace(0.0, math.pi, 24)
    vuelta_ = m + r * (-np.cos(th)[:, None] * w + np.sin(th)[:, None] * d)
    P = np.vstack([_bezier(q2, d2, b2, d, 12), recta(b2, c2, n=60)[1:], vuelta_[1:], recta(c1, b1, n=60)[1:],
                   _bezier(b1, -d, q1, d1, 12)[1:]])
    return P, b2 + 0.45 * (c2 - b2), d


def _anillo_colgado(pr: dict, largo: float = ANILLO_COLGADO) -> tuple[np.ndarray, list]:
    """El anillo que cuelga del prusik, antes de pasarlo por el ojal (el lado s del prusik es hacia abajo):
    la cuerda y el pescador doble."""
    P, a, d = _anillo_tendido(pr, largo)
    return P, _pescador_doble(a, d)


def _borde_del_ojal(P: np.ndarray, uv: np.ndarray, ojal_uv, esquina, lado=(0.0, 1.0, 0.0)):
    """El punto del borde de la tela más cerca de un ojal de esquina, del lado `lado` (de los dos bordes
    que salen de la esquina), y la normal de la tela allí."""
    P, uv = np.asarray(P, float), np.asarray(uv, float)
    puntos = []
    for k in (0, 1):     # el borde con la coordenada k de la uv igual a la de la esquina
        en = np.abs(uv[:, k] - esquina[k]) < 1e-6
        otra = uv[en, 1 - k]
        orden = np.argsort(otra)
        x = [float(np.interp(ojal_uv[1 - k], otra[orden], P[en][orden][:, c])) for c in range(3)]
        puntos.append(np.array(x))
    E = max(puntos, key=lambda p: p @ np.asarray(lado, float))
    cerca = np.argsort(np.linalg.norm(P - E, axis=1))[:9]
    Q = P[cerca] - P[cerca].mean(axis=0)
    nor = np.linalg.svd(Q)[2][-1]
    return E, nor if nor[2] >= 0 else -nor


def _anillo_al_ojal(pr: dict, ojal, nor, borde, nor_borde, tela=None) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """El anillo pasado por el ojal con una presilla de alondra (Gabriel, 29 nov): los dos tramos salen del
    prusik (su lado s es hacia arriba) y van sobre la cumbrera hasta el ojal; allí la vuelta del anillo
    baja por el ojal, pasa bajo la tela hasta su borde, lo rodea y vuelve encima. Da la cuerda (de la
    salida a la entrada del prusik) y dónde va el pescador doble, en el segundo tramo, con su dirección. Con
    `tela` (la altura de la puntita bajo unos puntos, por una normal), los dos tramos pasan por encima de ella."""
    e1, e2, e3 = pr["marco"]
    (q2, d2), (q1, d1) = pr["sale"], pr["entra"]
    O, rc = pr["centro"], pr["rc"]
    G, N = np.asarray(ojal, float), _unitario(nor)
    E, NE = np.asarray(borde, float), _unitario(nor_borde)
    w = _unitario((E - G) - ((E - G) @ N) * N)              # del ojal hacia el borde que rodea
    hacia = _unitario((G - O) - ((G - O) @ e1) * e1)        # del prusik al ojal, sobre la cumbrera
    if hacia @ e2 < 0:
        raise UtileriaError("el prusik que va al ojal tiene que mirar hacia él (su t, hacia el ojal)")
    sep = rc + 0.03
    # Los dos tramos cruzan la gaza hacia el mismo lado (−e3) y doblan juntos hacia el ojal, como una cinta:
    # el primero por dentro y el segundo por fuera. Después van sobre la cumbrera, uno a cada lado.
    giro, e = 0.45, float((q1 - q2) @ e2) / 2
    c = (q1 + q2) / 2 + (e + giro) * e2                      # el centro de las dos vueltas
    th = np.linspace(0.0, math.pi / 2, 14)
    vuelta1 = c + (giro * (-np.cos(th)[:, None] * e2 - np.sin(th)[:, None] * e3))[::-1]   # llega a q1 hacia e3
    vuelta2 = c + (giro + 2 * e) * (-np.cos(th)[:, None] * e2 - np.sin(th)[:, None] * e3)  # sale de q2 hacia −e3
    alto = 0.5 + rc + 0.05                                   # apoyados en la cumbrera
    lat = _unitario(np.cross(e1, hacia))                     # de lado, del lado del borde
    lat = lat if lat @ w > 0 else -lat
    Rt, fin = pr["radio_tramos"], pr["largo"] + 1.2          # sobre las vueltas hasta pasar el prusik
    m1 = vuelta1[0] + (fin - float((vuelta1[0] - O) @ e2)) * e2
    m2 = vuelta2[-1] + (fin + 0.2 - float((vuelta2[-1] - O) @ e2)) * e2
    a1 = O + hacia * (fin + 3.5) + e1 * alto + sep * lat
    a2 = O + hacia * (fin + 4.0) + e1 * alto - sep * lat
    llegada = G - hacia * 3.0                                # antes del ojal, ya sobre la tela
    k2 = llegada + N * (rc + 0.15) - sep * lat
    k1 = llegada + N * (rc + 0.15) + sep * lat
    # Apoyados en la cumbrera hasta la punta de la tela (el ojal está a OJAL_BORDE de los dos bordes, sobre el
    # eje de la cumbrera a 1,2 d), y ahí suben sobre ella.
    antes = G - N * 1.2 - hacia * (OJAL_BORDE * math.sqrt(2) + 1.2) + e1 * alto
    b1, b2 = antes + sep * lat, antes - sep * lat
    # El pescador doble va en el segundo tramo, que se aparta del primero y de la cumbrera donde está.
    nudo = a2 + 0.45 * (b2 - a2) - (1.3 - sep) * lat + (0.9 - alto) * e1
    recto = 3.5 * _unitario(b2 - a2)                         # derecho bajo el nudo, para que no lo atraviese
    tramo2 = np.vstack([vuelta2, recta(vuelta2[-1], m2, n=12)[1:], _bezier(m2, e2, a2, hacia, 30)[1:],
                        catmull_rom_puntos([a2, nudo - recto, nudo, nudo + recto, b2])[1:],
                        _bezier(b2, hacia, k2, hacia, 16)[1:]])
    tramo1 = np.vstack([_bezier(k1, -hacia, b1, -hacia, 16), recta(b1, a1, n=60)[1:],
                        _bezier(a1, -hacia, m1, -e2, 30)[1:], recta(m1, vuelta1[0], n=12)[1:], vuelta1[1:]])
    if tela is not None:
        tramo1, tramo2 = (_por_encima(x, tela(x, N), N, rc + 0.1) for x in (tramo1, tramo2))
        k1, k2 = tramo1[0], tramo2[-1]
    # La vuelta del anillo: baja por el ojal, pasa bajo la tela hasta el borde (apartada de la cumbrera, que
    # va justo debajo del ojal), lo rodea y vuelve encima, al lado del primer tramo.
    vuelta_ = catmull_rom_puntos([k2, G + N * 0.75 - w * 0.2, G - N * 0.55 + w * 0.95,
                                  E - NE * 0.55 - w * 0.3, E + w * 0.8, E + NE * 0.6 - w * 0.1,
                                  G + N * 1.1 + w * 0.75 - hacia * 1.0, k1])
    P = np.vstack([tramo2, vuelta_[1:], tramo1[1:]])
    j = int(np.argmin(np.linalg.norm(tramo2 - nudo, axis=1)))
    return P, tramo2[j], _unitario(tramo2[min(j + 4, len(tramo2) - 1)] - tramo2[max(j - 4, 0)])


def _por_encima(P: np.ndarray, alto: np.ndarray, N: np.ndarray, libre: float) -> np.ndarray:
    """La polilínea P subida por N, sin quiebres, para que quede a `libre` de la altura `alto` que tiene debajo."""
    falta = np.maximum(alto + libre - P @ N, 0.0)
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    i = np.flatnonzero(falta)
    if not len(i):
        return P
    u = np.clip(1.0 - np.abs(s[:, None] - s[i]) / 3.0, 0.0, 1.0)
    return P + (falta[i] * u * u * (3 - 2 * u)).max(axis=1)[:, None] * N


def _suave(x: float) -> float:
    x = min(max(float(x), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def punto_en(C: np.ndarray, i: float) -> np.ndarray:
    """El punto de la polilínea C en el índice i, con decimales."""
    j = min(max(int(i), 0), len(C) - 2)
    return C[j] + (i - j) * (C[j + 1] - C[j])


def prusik_en_cumbrera(C: np.ndarray, i: float, hacia_x: float, ojal: dict | None = None, pasa: float = 1.0) -> list[tuple]:
    """El prusik de una esquina del toldo sobre la cumbrera C (una polilínea por su eje), en su punto i (con
    decimales: redondeado, de un cuadro al siguiente daría saltos de medio paso de C), mirando hacia su ojal (hacia_x, ±1), con su anillo: colgado si `ojal` es None (o `pasa` es 0), o pasado
    por el ojal ({"pos", "nor", "borde"}: `borde(lado)` da el punto del borde de ese lado y su normal). Con
    `pasa` entre 0 y 1 va de colgar al ojal, como lo llevaría una mano: mientras el prusik gira media vuelta,
    sale por el lado de +y y sube hacia el ojal (LLEVAR_ANILLO), y al final pasa por él. Da las cuerdas de
    cordino, cada una con cuántas puntas llevan cinta: el anillo, cerrado, ninguna, y las dos mitades del
    pescador doble, una."""
    i = min(max(float(i), 1.0), len(C) - 2.0)
    O = punto_en(C, i)
    t = _unitario(punto_en(C, i + 1) - punto_en(C, i - 1))
    if t[0] * hacia_x < 0:
        t = -t
    v = 0.0 if ojal is None else _suave(pasa / LLEVAR_ANILLO)
    fi = math.pi * v                             # el prusik gira: sus tramos salen de abajo y terminan arriba
    pr = prusik_apretado(O, t, (0.0, math.sin(fi), -math.cos(fi)))
    if ojal is None or pasa <= 0.0:
        cola, a, d = _anillo_tendido(pr)
    else:
        N = _unitario(ojal["nor"])
        N = N if N[2] > 0 else -N
        m = _suave((pasa - LLEVAR_ANILLO) / (1 - LLEVAR_ANILLO))
        if m < 1.0:
            cola, a, d = _anillo_tendido(pr, alfa=math.pi / 2 * v, meta=np.asarray(ojal["pos"], float) + 1.2 * N)
        if m > 0.0:
            E, NE = ojal["borde"](pr["marco"][2])
            final, a1, d1 = _anillo_al_ojal(pr, ojal["pos"], N, E, NE, ojal.get("tela"))
            if m < 1.0:
                A, B = _parejos(cola), _parejos(final)
                cola, a, d = A + m * (B - A), a + m * (a1 - a), _unitario(d + m * (d1 - d))
            else:
                cola, a, d = final, a1, d1
        # La cumbrera cede y la lona se corre: del prusik al ojal no van derecho, y el anillo la bordea. Primero
        # sube el pescador doble, con el tramo en que está, y después sale lo que entraba en ella.
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(cola, axis=0), axis=1))])
        x = np.abs(s - s[int(np.argmin(np.linalg.norm(cola - a, axis=1)))])
        e1 = pr["marco"][0]
        eje = a + np.linspace(-3.6, 3.6, 13)[:, None] * d
        v = eje - _cerca(eje, C)
        arriba = v @ e1
        libre = np.sqrt(np.maximum((0.5 + NUDO_ANILLO) ** 2 - ((v ** 2).sum(axis=1) - arriba ** 2), 0.0))
        sube = max(float((libre - arriba).max()), 0.0) * e1
        a, cola = a + sube, cola + np.array([_suave((9.0 - q) / 5.0) for q in x])[:, None] * sube
        cola = np.vstack([cola[:1], _afuera(cola[1:-1], C, CORDINO / 2), cola[-1:]])
    return [(np.vstack([pr["cuerda"], cola[1:]]), 0)] + [(b, 1) for b in _pescador_doble(a, d)]


def _cerca(P: np.ndarray, C: np.ndarray) -> np.ndarray:
    """El punto del eje de la cuerda C más cercano a cada punto de P."""
    P, C = np.asarray(P, float), np.asarray(C, float)
    centro = P.mean(axis=0)
    i = np.flatnonzero(np.linalg.norm(C - centro, axis=1) < np.linalg.norm(P - centro, axis=1).max() + 5.0)
    Q = C[i[0]:i[-1] + 1] if len(i) > 1 else C
    D = np.diff(Q, axis=0)
    t = np.clip(np.einsum("psk,sk->ps", P[:, None] - Q[:-1], D) / np.einsum("sk,sk->s", D, D), 0.0, 1.0)
    cerca = Q[:-1] + t[..., None] * D
    return cerca[np.arange(len(P)), np.argmin(np.linalg.norm(P[:, None] - cerca, axis=2), axis=1)]


def _afuera(P: np.ndarray, C: np.ndarray, r: float) -> np.ndarray:
    """Los puntos P, de algo de radio r, llevados afuera de la cuerda C (de radio 0,5) si entraban en ella."""
    q = _cerca(P, C)
    d = np.linalg.norm(P - q, axis=1)
    return q + np.maximum((0.5 + r) / np.maximum(d, 1e-9), 1.0)[:, None] * (P - q)


def _parejos(P, n: int = 400) -> np.ndarray:
    """n puntos parejos a lo largo de P."""
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(t, s, P[:, k]) for k in range(3)])


def _mallas_prusik(nombre: str, cuerdas: list[tuple], carpeta: Path, sufijo: str = "") -> list[dict]:
    """Las mallas del cordino de un prusik (con el cuadro al final del nombre, `sufijo`, si va en uno)."""
    return [malla_cuerda(f"{nombre}-{j}{sufijo}", P, carpeta, CORDINO, "real-claro", h=0.12, sub=2, lados=24,
                         remates=r) for j, (P, r) in enumerate(cuerdas)]


def _ojales_cumbrera(lona: dict, ojales: list) -> list:
    """Los ojales del toldo quieto, con los de las esquinas de la cumbrera sobre ella, a OJAL_BORDE d de los
    dos bordes y 1,2 d sobre su eje, como los pone T21e: la malla quieta, de 12,5 d, los hundía en ella."""
    ojales = list(ojales)
    for k in (0, 2):
        esquina = np.asarray(lona["esquinas"][k], float)
        ojales[k] = (esquina - np.sign(esquina[0]) * OJAL_BORDE * math.sqrt(2) * np.array([1.0, 0.0, 0.0]),
                     np.array([0.0, 0.0, 1.0]))
    return ojales


def _prusiks_quietos(l: Lugar, X: np.ndarray, uv: np.ndarray, ojales: list, carpeta: Path) -> list[dict]:
    """Los dos prusiks de la cumbrera del comedor quieto, con su anillo pasado por el ojal de su esquina."""
    C = next(c for c in l.cuerdas if c.nombre == "cumbrera").puntos
    mallas = []
    for k, esquina, hacia_x in ((0, (0.0, 0.0), 1.0), (2, (1.0, 1.0), -1.0)):
        G, N = ojales[k]
        ou = uv_ojales(l.lona["lado"])[k]
        i = int(np.argmin(np.abs(C[:, 0] - (G[0] - hacia_x * PRUSIK_DIST))))
        ojal_ = {"pos": G, "nor": N,
                 "borde": lambda lado, ou=ou, esquina=esquina: _borde_del_ojal(X, uv, ou, esquina, lado)}
        mallas += _mallas_prusik(f"prusik-{k}", prusik_en_cumbrera(C, i, hacia_x, ojal_), carpeta)
    return mallas


# La malla de las cuerdas de utilería que cambian en cada cuadro (el tensor y las de los lados): se ven de
# lejos, y con la de las quietas cada cuadro pesaría 150 MB en el disco.
POR_CUADRO = {"h": 0.36, "sub": 2, "lados": 36}


def anillo_pasa(ap: dict, k: int) -> float:
    """Por dónde va el anillo de los prusiks en el cuadro k: 0, cuelga; 1, pasó por el ojal. Llega con la
    esquina de la lona, que está en su lugar cuando termina «colocar el toldo» (ahí el motor empieza a tirar
    de él), y de ahí no vuelve a colgar, aunque el viento aparte al ojal de la cumbrera."""
    f = ap["fases"].get("colocar el toldo")
    return 0.0 if f is None else min(max((k - f[1]) / PASAR_ANILLO + 1.0, 0.0), 1.0)


def prusiks_cuadro(ap: dict, k: int, X: np.ndarray, cumbrera: tuple) -> list[tuple]:
    """Las cuerdas de cordino de los prusiks de las esquinas de la cumbrera en el cuadro k: [(nombre, cuerdas)].
    El de A va en su nodo de la cuerda del motor y el de B, en el suyo de la cumbrera (`cumbrera`: su polilínea
    y su punto). El anillo cuelga hasta que la esquina de la lona llega a la cumbrera (`anillo_pasa`). Los dos
    aparecen con el corte al toldo: antes, el anillo colgaba delante del nudo mientras se ataba y se tensaba
    (Gabriel, 30 nov: «Sí a las tres»)."""
    if k < ap["fases"].get("colocar el toldo", [0])[0]:
        return []
    tela = (ap.get("deformables") or {}).get("toldo")
    h = float(np.mean(np.linalg.norm(np.diff(X, axis=0), axis=1)))
    a = (ap.get("prusiks") or {}).get("a")
    a = int(ap["prusik"]) + int(round(PRUSIK_DIST / h)) if a is None else int(a)
    pasa = anillo_pasa(ap, k)
    salida = []
    for j, C, i, esquina, hacia_x in ((0, X, a, (0.0, 0.0), 1.0), (2, *cumbrera, (1.0, 1.0), -1.0)):
        ojal_ = None
        if tela is not None and pasa > 0.0:
            P, uv = lona_en(ap, k), np.asarray(tela["uv"], float)
            G, N = ojales_en(ap, k)[j]
            ou = uv[tela["ojales"][j][0]]
            ojal_ = {"pos": G, "nor": N, "borde": lambda lado, P=P, uv=uv, ou=ou, esquina=esquina:
                     _borde_del_ojal(P, uv, ou, esquina, lado),
                     "tela": lambda X, N, P=P, j=j: _alto_de_la_punta(P, X, N, j == 0)}
        salida.append((f"prusik-{j}", prusik_en_cumbrera(C, i, hacia_x, ojal_, pasa)))
    return salida


def catmull_rom_puntos(Q) -> np.ndarray:
    """Una curva suave (Catmull-Rom centrípeta) que pasa por los puntos Q."""
    from .libre import catmull_rom
    D, _ = catmull_rom(np.asarray(Q, float))
    return np.asarray(D, float)


def preparar(l: Lugar, carpeta: Path, aviso=print, dinamico: bool = False, slug: str | None = None) -> dict:
    """El lugar como lo lee render/blender/utileria.py (`armar`): sus objetos, las mallas que salen de
    numpy en `carpeta` (las cuerdas de utilería, la lona quieta y las copias de los nudos), el aspecto
    con el sol del lugar, dónde van las matas y la carpeta de recursos/. Con `dinamico`, sin lo que
    mueve el motor (la lona con sus ojales y sus cuerdas, y las cuerdas provisionales): eso va con los
    cuadros (`preparar_cuadros`). `slug` es el nudo de esos cuadros: de las copias faltan solo las suyas,
    que las trae el motor, y de los objetos, los que son de la escena de otro (`Lugar.solo`)."""
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .recursos import carpeta as carpeta_recursos, recurso, registro
    from .trenza import ESTILOS
    # Las descargas de Poly Haven que usa la utilería: si falta una, falla aquí y dice de dónde bajarla.
    for clave in registro():
        if clave.startswith(("texturas/", "modelos/")):
            recurso(clave)
    carpeta.mkdir(parents=True, exist_ok=True)
    de_otro = lambda nombre: dinamico and slug is not None and l.solo.get(nombre, slug) != slug   # noqa: E731
    objetos = [o.para_blender() for o in l.objetos if not de_otro(o.nombre)]
    lista = [c for c in l.cuerdas if not (dinamico and c.provisional)]
    extra = []        # las mallas que no salen de una `Cuerda`: el cordino de los prusiks
    if l.lona is not None and not dinamico:
        z = l.lona
        X, caras, uv = toldo(z["esquinas"], z["lado"], z["n"], z["cumbrera"], z["ancho"])
        ruta = carpeta / "toldo.npz"
        np.savez(ruta, vertices=X.astype(np.float32), caras=caras, uv=uv.astype(np.float32))
        objetos.append({"nombre": "toldo", "tipo": "lona", "malla": str(ruta), "color": list(z["color"]),
                        "lado": z["lado"], "ojal_borde": OJAL_BORDE})
        ojales = [punto_uv(X, z["n"], u, v) for u, v in uv_ojales(z["lado"])]
        if l.clave == "comedor":
            ojales = _ojales_cumbrera(z, ojales)
        objetos += [ojal(f"ojal-{k}", p, nor).para_blender() for k, (p, nor) in enumerate(ojales)]
        if l.clave == "comedor":
            lista += _cuerdas_comedor(l, ojales)
            extra += _prusiks_quietos(l, X, uv, ojales, carpeta)
    if l.clave == "comedor":
        # El tensor en B: la cumbrera quieta sigue en él. Con los cuadros del motor, cada cuadro trae la suya
        # y su tensor, que gira con ella (`preparar_cuadros`).
        if not dinamico:
            tensor = _tensor_comedor(l, aviso).cuerda()
            lista = [Cuerda(c.nombre, np.vstack([c.puntos, tensor[1:]]), c.grosor, c.estilo, c.provisional)
                     if c.nombre == "cumbrera" else c for c in lista]
    cuerdas = [malla_cuerda(c.nombre, c.puntos, carpeta, c.grosor, c.estilo) for c in lista] + extra
    for nombre, copia, estilo, matrices in l.copias:
        if dinamico and slug in (None, copia):
            continue
        X, h = apretado(copia, aviso=aviso)
        m = malla_trenza(X, tramos=_tramos(len(X), h, None, True), sub=4, lados=72, mosaico=ESTILOS[estilo].mosaico)
        ruta = carpeta / f"{nombre}.npz"
        guardar_trenza(m, ruta)
        objetos.append({"nombre": nombre, "tipo": "copias", "malla": str(ruta), "estilo": estilo, "matrices": matrices})
    return {"clave": l.clave, "aspecto": aspecto_de(l), "sol": sol_en_planta(l).tolist(), "objetos": objetos,
            "cuerdas": cuerdas, "hierba": [list(map(float, p)) for p in l.hierba], "tierra": dict(l.tierra),
            "recursos": str(carpeta_recursos())}


# --------------------------------------------------------------------------
# Con los cuadros del motor: la aplicación de un nudo en su lugar
# --------------------------------------------------------------------------
# El lugar de la aplicación de cada nudo (los pilotos).
LUGAR_DE = {"as-de-guia": "comedor", "amarre-cuadrado": "cocina", "eslinga-de-andamio": "cocina"}
COMBA_FLOJA = 25.0       # d: lo que cuelga la cumbrera hasta B mientras se ata el nudo
COMBA_TENSA = 1.5        # d: y ya tensa


def cargar_aplicacion(carpeta: Path, nombre: str = "aplicacion") -> dict:
    """Lo que entrega el motor (T21e) de la aplicación de un nudo en su lugar, como lo guarda
    `prueba-falla` en `carpeta` (build/falla/<slug>): la cuerda en cada cuadro (`X`, en el mundo, en d,
    a 60 por segundo), las fases, `hacia`, el nodo del prusik y `deformables`, con la posición de sus
    vértices en cada cuadro (`pos`). En la mesa y la repisa, también `juntas` (su matriz y su cuadro de
    `X` en cada cuadro de la escena) y `movimientos` (la matriz de cada objeto). Lo lee
    `prueba_falla.cargar`, el lector de T21e: así el formato se lee en un solo lugar."""
    from .prueba_falla import cargar
    carpeta = Path(carpeta)
    return cargar(carpeta.name, carpeta.parent)[nombre]


def comba_cumbrera(ap: dict, k: int) -> float:
    """Lo que cuelga la cumbrera quieta, del nodo 0 al árbol B, en el cuadro k: floja mientras se ata
    y tensa desde que termina «tensar la cumbrera»."""
    a, b = ap["fases"]["tensar la cumbrera"]
    t = min(max((k - a) / max(b - a, 1), 0.0), 1.0)
    t = t * t * (3 - 2 * t)
    return COMBA_FLOJA + (COMBA_TENSA - COMBA_FLOJA) * t


MANGO_FLOJA = 6.0        # d: lo que la cumbrera floja sigue la dirección de la punta de la cuerda del motor


def tramo_quieto(X: np.ndarray, fin, comba: float, mango: float = MANGO_FLOJA, n: int = 240,
                 llega=None) -> np.ndarray:
    """La cumbrera quieta, de la punta de la cuerda del motor (su nodo 0) a `fin`: sale un poco adentro
    de esa punta, para que no se vea la unión, y sigue su dirección `mango` d, para que no se vea un
    quiebre donde la sostiene la mano (la punta sube hasta 70° mientras se ata). Tensa, `mango` es 0 y
    va recta, por debajo de la lona. Entra recta a `fin` (con la dirección `llega`, si se da: la del firme
    del tensor) y cuelga `comba` d en el medio, con la pendiente en cero en las dos puntas."""
    t0 = X[0] - X[1]
    t0 = t0 / np.linalg.norm(t0)
    p0 = X[0] - 0.4 * t0
    p3 = np.asarray(fin, float)
    d = p3 - p0
    L = float(np.linalg.norm(d))
    t3 = d / L if llega is None else _unitario(llega)
    p1, p2 = p0 + t0 * min(mango, L / 3), p3 - t3 * L / 3
    s = np.linspace(0, 1, n)[:, None]
    P = (1 - s) ** 3 * p0 + 3 * (1 - s) ** 2 * s * p1 + 3 * (1 - s) * s ** 2 * p2 + s ** 3 * p3
    P[:, 2] -= comba * 16 * (s[:, 0] * (1 - s[:, 0])) ** 2
    return P


class Cumbrera:
    """La cumbrera de «En la práctica» del as de guía, del nodo 0 de la cuerda del motor al firme del tensor
    de B, en cada cuadro.

    Desde que el motor la mueve (`cuerdas["cumbrera"]`, con «quitar el apoyo»), es la del motor, cortada donde
    empieza la copia del tensor, que gira para seguirla. Antes va quieta, como siempre: floja mientras se ata
    (`tramo_quieto`) y, mientras se tensa, toma de a poco la forma del primer cuadro del motor, para que no se
    note el paso. Sin esa cuerda del motor, la quieta llega siempre al tensor quieto."""

    def __init__(self, l: Lugar, ap: dict, tensor: TensorEnArbol):
        self.ap, self.tensor = ap, tensor
        c = (ap.get("cuerdas") or {}).get("cumbrera")
        self.desde = None if c is None else int(c["desde"])
        self.b = (ap.get("prusiks") or {}).get("b")
        if self.desde is not None:
            E, self.punta0, self.parte_b = self._del_motor(self.desde)
            Q = self._quieta(self.desde, ap["X"][self.desde], self.punta0)
            self.falta = _parejos(E) - _parejos(Q)   # lo que le falta a la quieta, ya tensa, para ser la del motor

    def _del_motor(self, k: int):
        """La del motor en el cuadro k, desde un poco adentro de la punta de su cuerda hasta donde empieza la
        copia del tensor; ese punto; y por dónde va el nodo del prusik de B (0 a 1, a lo largo)."""
        from .practica import cuerda_en
        N = cuerda_en(self.ap, "cumbrera", k)
        P = catmull_rom_puntos(N)
        r = np.linalg.norm(P - self.tensor.centro, axis=1)
        i = int(np.flatnonzero(r >= self.tensor.largo)[-1])          # el último afuera de la copia
        u = float((r[i] - self.tensor.largo) / (r[i] - r[i + 1]))
        punta = P[i] + u * (P[i + 1] - P[i])
        punta = self.tensor.centro + self.tensor.largo * _unitario(punta - self.tensor.centro)
        X = np.asarray(self.ap["X"][k][:2], float)
        P = np.vstack([X[0] - 0.4 * _unitario(X[0] - X[1]), P[1:i + 1], punta])
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        b = 1.0 if self.b is None else float(s[int(np.argmin(np.linalg.norm(P - N[int(self.b)], axis=1)))] / s[-1])
        return P, punta, b

    def _quieta(self, k: int, X, punta) -> np.ndarray:
        comba = comba_cumbrera(self.ap, k)
        flojo = (comba - COMBA_TENSA) / (COMBA_FLOJA - COMBA_TENSA)
        return tramo_quieto(X, punta, comba, MANGO_FLOJA * flojo, llega=self.tensor.centro - punta)

    def en(self, k: int) -> tuple[np.ndarray, np.ndarray | None, float]:
        """La cumbrera en el cuadro k, hacia dónde mira el tensor (None, quieto) y en qué punto de ella va el
        prusik de B (su índice, con decimales)."""
        if self.desde is not None and k >= self.desde:
            P, punta, b = self._del_motor(k)
        elif self.desde is not None:
            w = (comba_cumbrera(self.ap, k) - COMBA_FLOJA) / (COMBA_TENSA - COMBA_FLOJA)
            T = self.tensor
            punta = T.centro + T.largo * _unitario((1 - w) * T.punta + w * self.punta0 - T.centro)
            P, b = _parejos(self._quieta(k, self.ap["X"][k], punta)) + w * self.falta, self.parte_b
            punta = punta if w > 0 else None
        else:
            P, punta, b = self._quieta(k, self.ap["X"][k], self.tensor.punta), None, None
        P = remuestrear(P, 0.4)
        if b is None:                                # sin la cumbrera del motor: por la esquina de la lona
            tela = (self.ap.get("deformables") or {}).get("toldo")
            x = float(tela["pos"][-1][tela["ojales"][2][0]][0]) if tela is not None else 260.0
            return P, punta, float(np.argmin(np.abs(P[:, 0] - (x + PRUSIK_DIST))))
        return P, punta, b * (len(P) - 1)


def ojal_de(P: np.ndarray, indices) -> tuple[np.ndarray, np.ndarray]:
    """La posición y la normal de un ojal de la tela del motor: su vértice y sus cuatro vecinos
    (izquierda, abajo, derecha y arriba en la malla)."""
    v, izq, abajo, der, arriba = indices
    nor = np.cross(P[der] - P[izq], P[arriba] - P[abajo])
    return P[v], nor / max(np.linalg.norm(nor), 1e-12)


BORDE_LISO = 8                # celdas desde el ojal de una esquina: hasta ahí se endereza la franja del borde
MONTA, MONTA_MAS = 0.65, 0.4  # d: lo que la tela queda sobre el eje de la cuerda, y lo que se suma en la orilla (el
MONTA_TOPE = 2.0              # suavizado del render la baja); y lo más que sube la orilla para lograrlo


def ojales_en(ap: dict, k: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """La posición y la normal de cada ojal de la lona en el cuadro k. La normal es la de la tela derecha, sin lo
    que la orilla sube para que pase la cuerda: con ella, el aro se inclinaba y se hundía por adentro."""
    P = lona_en(ap, k, monta=False)
    return [ojal_de(P, ind) for ind in ap["deformables"]["toldo"]["ojales"]]


def lona_en(ap: dict, k: int, monta: bool = True) -> np.ndarray:
    """La lona en el cuadro k, como se dibuja: la del motor, con sus cuatro puntitas (lo que queda más allá del
    ojal de cada esquina) derechas. En el motor, el anillo y las cuerdas tiran solo del vértice del ojal, y la
    puntita, que nada sostiene, se para: el suavizado del render apartaba la tela del ojal hasta 1,5 d, y el aro
    se veía suelto (Gabriel, 30 nov: «Sí a las tres»). Aquí sigue el plano de la tela hacia afuera, y la franja
    del borde, que se paraba con ella, se endereza de a poco. Donde por debajo pasa la cuerda, la orilla sube lo
    justo para que no la atraviese (`_monta`): con el viento, la esquina se corre hasta 5 d y la cuerda sale por
    la franja, que en el motor iba parada."""
    tela = ap["deformables"]["toldo"]
    P = np.array(tela["pos"][k], float)
    n = int(round(math.sqrt(len(P))))
    if n * n != len(P) or n < 2 * BORDE_LISO:
        return P
    G = P.reshape(n, n, 3)                           # G[j, i]: i a lo largo de u, j a lo largo de v
    uv = np.asarray(tela["uv"], float).reshape(n, n, 2)
    b = float(uv[1, 1, 0]) * _lado_de(tela)          # d: del ojal a cada borde
    for ci, cj in ((0, 0), (n - 1, 0), (n - 1, n - 1), (0, n - 1)):
        si, sj = (1 if ci == 0 else -1), (1 if cj == 0 else -1)

        def p(i, j, ci=ci, cj=cj, si=si, sj=sj):
            return cj + sj * j, ci + si * i
        v = G[p(1, 1)]
        r = _unitario(G[p(2, 2)] - v)                # hacia adentro, por la diagonal (en dos esquinas, la cumbrera)
        u, w = _unitario(G[p(2, 1)] - v), _unitario(G[p(1, 2)] - v)
        # Los dos bordes, por su segunda fila hacia afuera; cada vez menos, hasta BORDE_LISO celdas.
        for a in range(2, BORDE_LISO + 1):
            f = 1.0 - _suave((a - 1) / BORDE_LISO)
            for x, y, z in ((p(a, 0), p(a, 1), p(a, 2)), (p(0, a), p(1, a), p(2, a))):
                G[x] += f * (G[y] + b * _unitario(G[y] - G[z]) - G[x])
        G[p(1, 0)] = v + b * (u - math.sqrt(2) * r)
        G[p(0, 1)] = v + b * (w - math.sqrt(2) * r)
        G[p(0, 0)] = v - b * math.sqrt(2) * r
        if monta and ci == cj:
            _monta(G, p, _bajo_la_esquina(ap, k, v, ci == 0))
    return P


def _bajo_la_esquina(ap: dict, k: int, ojal_, en_a: bool) -> np.ndarray:
    """Los puntos de la cuerda que pasa bajo una esquina de la cumbrera, a menos de 15 d de su ojal: en A, la del
    nudo; en B, la cumbrera del motor."""
    from .practica import cuerda_en
    X = ap["X"][k] if en_a and "X" in ap else None if en_a else cuerda_en(ap, "cumbrera", k)
    X = np.zeros((0, 3)) if X is None else np.asarray(X, float)
    X = X[np.linalg.norm(X - ojal_, axis=1) < 15.0]
    return remuestrear(X, 0.2) if len(X) > 1 else X


_ORILLA = [(0, 0)] + [c for i in range(1, 5) for c in ((i, 0), (0, i))]
_TRIS = [t for i, j in _ORILLA for t in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1)))]


def _bajo_la_tela(G: np.ndarray, p, X: np.ndarray, N: np.ndarray) -> tuple:
    """Por cada punto de X y cada triángulo de la orilla de una esquina, mirando por N: lo que hay de uno a otro, las
    tres partes del punto del triángulo, y si lo tapa."""
    a, b, c = (np.array([G[p(*t[m])] for t in _TRIS]) for m in range(3))
    det = np.cross(b - a, c - a) @ N
    Q = X[:, None] - a[None]
    s = np.cross(Q, (c - a)[None]) @ N / det
    t = np.cross((b - a)[None], Q) @ N / det
    hay = s * ((b - a) @ N) + t * ((c - a) @ N) - Q @ N
    return hay, (1 - s - t, s, t), (s >= 0) & (t >= 0) & (s + t <= 1)


def _alto_de_la_punta(P: np.ndarray, X: np.ndarray, N: np.ndarray, en_a: bool) -> np.ndarray:
    """La altura de la orilla de la esquina de A (o de B) bajo cada punto de X, por N; −1e9 donde no hay."""
    n = int(round(math.sqrt(len(P))))
    if n < 6:
        return np.full(len(X), -1e9)
    G = P.reshape(n, n, 3)
    hay, _, tapa = _bajo_la_tela(G, (lambda i, j: (j, i)) if en_a else (lambda i, j: (n - 1 - j, n - 1 - i)), X, N)
    return np.where(tapa & (np.abs(hay) < 4.0), hay + (X @ N)[:, None], -1e9).max(axis=1)


def _monta(G: np.ndarray, p, X: np.ndarray) -> None:
    """Sube la orilla de una esquina (la puntita y la franja del borde), por la normal de la tela en su ojal, lo justo
    para que quede a MONTA del eje de la cuerda `X` que pasa por debajo: lo menos que se mueve, y solo por donde
    pasa (la puntita, si no es por ella, se queda en la tela). Cambia `G`."""
    v = G[p(1, 1)]
    N = _unitario(np.cross(G[p(2, 1)] - v, G[p(1, 2)] - v))
    N = N if N[2] > 0 else -N
    orilla = sorted({q for t in _TRIS for q in t if 0 in q})
    hay, partes, tapa = _bajo_la_tela(G, p, X, N)
    # Más abajo que 3 d, la cuerda pasa por encima de la lona: no es esta.
    x, f = np.nonzero(tapa & (hay > -3.0) & (hay < MONTA + MONTA_MAS))
    A = np.zeros((len(x), len(orilla)))
    for m, parte in enumerate(partes):
        for k in range(len(x)):
            if 0 in _TRIS[f[k]][m]:
                A[k, orilla.index(_TRIS[f[k]][m])] = parte[x[k], f[k]]
    w = A.sum(1)
    pide = (MONTA + MONTA_MAS * w - hay[x, f]) * np.minimum(1.0, w / 0.25)
    sube = _lo_menos(A[w > 0.02], pide[w > 0.02])
    for q, h in zip(orilla, np.clip(sube, 0.0, MONTA_TOPE)):
        G[p(*q)] += h * N


def _lo_menos(A: np.ndarray, pide: np.ndarray, vueltas: int = 80) -> np.ndarray:
    """El vector más chico con A·h ≥ pide (Hildreth: proyecciones, una fila cada vez)."""
    h, y = np.zeros(A.shape[1]), np.zeros(len(A))
    n2 = np.maximum((A * A).sum(1), 1e-9)
    for _ in range(vueltas):
        antes = h.copy()
        for k in range(len(A)):
            d = max((pide[k] - A[k] @ h) / n2[k], -y[k])
            y[k] += d
            h = h + d * A[k]
        if np.abs(h - antes).max(initial=0.0) < 1e-4:
            break
    return h


def _lado_de(tela: dict) -> float:
    """El lado de la lona (d), por lo que mide el ojal de una esquina a su borde (OJAL_BORDE)."""
    u = np.asarray(tela["uv"], float)[tela["ojales"][0][0]]
    return OJAL_BORDE / float(min(u[0], 1 - u[0]))


def cuadros_clave(ap: dict) -> list[tuple[int, str, str]]:
    """Los cuadros de la página de prueba de la aplicación: (cuadro, toma, título), al final de cada
    fase que se ve, y uno a la mitad de «colocar el toldo» y del viento."""
    f = ap["fases"]
    n = ap.get("cuadros_escena") or ap["cuadros"]
    if "pata explicada" in f:     # la mesa del amarre cuadrado, en la cámara rápida
        # «junta-j»: la toma de cerca de la junta j (en el orden de `cocina()`: la 0 es la pata explicada
        # con su travesaño largo, la 2, la otra pata del mismo costado).
        lista = [((f["pata explicada"][0] + f["pata explicada"][1]) // 2, "junta-0", "Se ata la pata que se explica"),
                 (f["pata explicada"][1], "junta-0", "La pata explicada, atada"),
                 ((f["la otra pata"][0] + f["la otra pata"][1]) // 2, "junta-2", "La otra pata, en cámara rápida"),
                 (f["parar el costado"][1], "mesa", "Un costado, parado"),
                 (f["el otro costado"][1], "mesa", "El otro costado, atado acostado"),
                 (f["parar el otro costado"][1], "mesa", "Los dos costados, parados"),
                 (f["travesano-corto-2"][1], "mesa", "Los travesaños cortos"),
                 ((f["tablero"][0] + f["tablero"][1]) // 2, "mesa", "Se pone el tablero"),
                 (n - 1, "mesa", "La mesa armada, con las ollas")]
        return [(min(k, n - 1), t, titulo) for k, t, titulo in lista]
    if "colgada" in f:            # la repisa de la eslinga de andamio
        lista = [(f["colgada"][1], "repisa", "La repisa colgada y vacía"),
                 (f["colgada"][1], "eslinga", "La eslinga, por delante"),
                 (f["colgada"][1], "eslinga-atras", "La eslinga, por detrás"),
                 (f["colgada"][1], "guia-abajo", "El as de guía que une los dos extremos"),
                 (f["colgada"][1], "guia-arriba", "El as de guía de arriba, alrededor del palo"),
                 (f["taza-2"][1], "repisa", "La primera taza"),
                 (f["taza-3"][1], "repisa", "La segunda taza"),
                 ((f["olla-3"][0] + f["olla-3"][1]) // 2, "repisa", "La olla baja"),
                 (f["quieta"][1], "repisa", "La repisa cargada, horizontal"),
                 (f["quieta"][1], "eslinga", "La eslinga, con toda la carga")]
        return [(min(k, n - 1), t, titulo) for k, t, titulo in lista]
    fin = ap["cuadros"] - 1
    lista = [(f["rodear el tronco"][1], "nudo", "Rodeó el tronco"),
             (f["paso 4"][1], "nudo", "El paso 4"),
             (f["paso 7"][1], "nudo", "El as de guía atado"),
             (f["tensar la cumbrera"][1], "cumbrera", "La cumbrera tensa"),
             (f["colocar el toldo"][0], "prusik", "El anillo cuelga del prusik, a 25 cm de la esquina"),
             ((f["colocar el toldo"][0] + f["colocar el toldo"][1]) // 2, "toldo", "Se coloca el toldo"),
             (f["tensar el toldo"][1], "toldo", "El toldo tenso"),
             (f["tensar el toldo"][1], "nudo", "El nudo aguanta el toldo"),
             ((f["viento"][0] + f["viento"][1]) // 2, "toldo", "El viento"),
             (fin, "prusik", "El anillo, pasado por el ojal con una presilla de alondra"),
             (fin, "tensor", "El tensor en el árbol B")]
    return [(min(k, fin), t, titulo) for k, t, titulo in lista]


TOMAS_APLICACION = {
    "comedor": {
        "nudo": Toma("nudo", "", "", cerca={"mira": (-318.0, 0.0, 236.0), "dist": 95.0, "elev": 10.0, "giro": 40.0},
                     fov=34.0),
        "cumbrera": Toma("cumbrera", "", "", cerca={"mira": (-280.0, 0.0, 234.0), "dist": 230.0, "elev": 12.0,
                                                    "giro": 70.0}, fov=38.0),
        "toldo": Toma("toldo", "", "", camara={"pos": (-660.0, 560.0, 205.0), "mira": (-30.0, 30.0, 170.0)}, fov=40.0),
        # El prusik de la esquina de A, con su anillo (que cuelga hasta 37 d por debajo), y el tensor de B (35 d
        # antes de su corteza).
        "prusik": Toma("prusik", "", "", cerca={"mira": (-276.0, 0.0, 228.0), "dist": 95.0, "elev": 20.0, "giro": 30.0},
                       fov=34.0),
        "tensor": Toma("tensor", "", "", cerca={"mira": (380.0, 0.0, 230.0), "dist": 190.0, "elev": 12.0, "giro": 30.0},
                       fov=38.0),
    },
    "cocina": {
        # La junta que se está atando (su `mira` la da cada cuadro) y la mesa entera, con el costado que se
        # ata acostado 260 d más allá en x.
        "junta": Toma("junta", "", "", cerca={"mira": (0.0, 0.0, 0.0), "dist": 95.0, "elev": 28.0, "giro": 30.0},
                      fov=34.0),
        "mesa": Toma("mesa", "", "", camara={"pos": (-120.0, -520.0, 260.0), "mira": (90.0, 0.0, 40.0)}, fov=40.0),
        # La repisa, desde delante, y su punta derecha, donde va el foco: la eslinga por delante (−y, por donde
        # sube el firme) y por detrás, el as de guía que une los extremos y el que rodea el palo.
        "repisa": Toma("repisa", "", "", camara={"pos": (90.0, 5.0, 156.0), "mira": (2.0, 235.0, 152.0)}, fov=34.0),
        "eslinga": Toma("eslinga", "", "", camara={"pos": (78.0, 170.0, 140.0), "mira": (55.0, 235.0, 122.0)}, fov=34.0),
        "eslinga-atras": Toma("eslinga-atras", "", "", camara={"pos": (110.0, 276.0, 138.0), "mira": (55.0, 235.0, 123.0)},
                              fov=34.0),
        "guia-abajo": Toma("guia-abajo", "", "", camara={"pos": (96.0, 202.0, 146.0), "mira": (56.0, 235.0, 134.5)},
                           fov=34.0),
        "guia-arriba": Toma("guia-arriba", "", "", camara={"pos": (100.0, 305.0, 158.0), "mira": (56.0, 235.0, 169.0)},
                            fov=34.0),
    },
}


def _tramos_mano(n: int, h: float) -> list:
    """Los tramos de una cuerda que todavía sale de la mano: la cinta solo en la punta de partida."""
    from .prueba_atar import REMATE
    T = n - 1
    w0 = min(T, int(round(REMATE / h)))
    return [t for t in ([0, w0, 2], [w0, T, 0]) if t[1] > t[0]]


def _junta_activa(ap: dict, k: int, ventana: int = 30):
    """La junta que se está atando en el cuadro k (su cuadro del amarre cambia), o None."""
    ultimo = len(ap["X"]) - 1
    for j, J in enumerate(ap["juntas"]):
        a = J["atado"]
        if 0 <= a[k] < ultimo and a[max(k - ventana, 0)] != a[k]:
            return j
    return None


def _preparar_cuadros_mesa(l: Lugar, ap: dict, cuadros, carpeta: Path) -> dict:
    """Los cuadros de la mesa en la cámara rápida y de la repisa (T21e): la matriz de cada objeto que se
    mueve y, en cada junta, su matriz y el cuadro de la cuerda que le toca. En la mesa son 8, con el amarre
    de la pata explicada (cortado donde sale de la mano, `visible`); en la repisa, las dos eslingas, con la
    cuerda entera, que trae dentro sus dos as de guía. La malla de cada cuadro de la cuerda se arma una
    sola vez."""
    from .animar import cuerda_visible
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    X, vis = ap["X"], ap.get("visible")
    h = float(np.mean(np.linalg.norm(np.diff(np.asarray(X[-1], float), axis=0), axis=1)))
    mallas = {}

    def malla_de(i: int) -> str:
        if i not in mallas:
            Xi = np.asarray(X[i], float)
            Xv, _ = cuerda_visible(Xi, h, None if vis is None else vis[i])
            tramos = _tramos(len(Xv), h, None, True) if len(Xv) >= len(Xi) else _tramos_mano(len(Xv), h)
            m = malla_trenza(Xv, tramos=tramos, sub=3, lados=64, mosaico=ESTILOS["real"].mosaico)
            ruta = carpeta / f"junta-{i:05d}.npz"
            guardar_trenza(m, ruta)
            mallas[i] = str(ruta)
        return mallas[i]

    trabajos = []
    for k, toma, titulo in cuadros:
        juntas = []
        for J in ap["juntas"]:
            i = int(J["atado"][k])
            juntas.append(None if i < 0 else {"malla": malla_de(i), "matriz": np.asarray(J["matriz"][k], float).tolist()})
        t = {"k": k, "toma": toma, "titulo": titulo, "cuerdas": [], "juntas": juntas,
             "movimientos": {n: np.asarray(M[k], float).tolist() for n, M in ap["movimientos"].items()}}
        if toma.startswith("junta"):
            j = int(toma.split("-")[1]) if "-" in toma else _junta_activa(ap, k)
            t["toma"] = "junta" if j is not None else "mesa"
            if j is not None:
                t["mira"] = (np.asarray(ap["juntas"][j]["matriz"][k], float)[:3, 3] + [0.0, 0.0, 2.0]).tolist()
        trabajos.append(t)
    return {"toldo": None, "trabajos": trabajos}


def preparar_cuadros(l: Lugar, ap: dict, cuadros, carpeta: Path) -> dict:
    """Lo que cambia en cada cuadro de la aplicación, para render/blender/utileria.py (`cuadros`): la
    cuerda del motor, la cumbrera que sigue de su nodo 0 hacia el árbol B (`Cumbrera`) con el tensor que la
    sigue, los prusiks, la lona del motor con sus ojales y, desde que se tensa el toldo, las cuerdas de las
    esquinas de los lados (las del motor, si las trae). `cuadros`: [(cuadro, toma, título)]. La mesa del
    amarre cuadrado y la repisa de la eslinga, con sus juntas y sus movimientos, van en
    `_preparar_cuadros_mesa`."""
    if ap.get("juntas"):
        carpeta.mkdir(parents=True, exist_ok=True)
        return _preparar_cuadros_mesa(l, ap, cuadros, carpeta)
    from .blender import guardar_trenza, malla_trenza
    from .practica import cuerda_en
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    carpeta.mkdir(parents=True, exist_ok=True)
    tensor = _tensor_comedor(l)
    cumbrera = Cumbrera(l, ap, tensor)
    tensor_quieto = None

    def malla_tensor(nombre: str, punta) -> dict:
        return malla_cuerda(nombre, tensor.cuerda(punta), carpeta, 1.0, "real", remates=1, **POR_CUADRO)
    tela = (ap.get("deformables") or {}).get("toldo")
    base = None
    if tela is not None:
        base = carpeta / "toldo-malla.npz"
        np.savez(base, vertices=tela["pos"][0].astype(np.float32), caras=np.asarray(tela["idx"], np.int32),
                 uv=np.asarray(tela["uv"], np.float32))
    desde_lineas = ap["fases"].get("tensar el toldo", [10 ** 9])[0]
    trabajos = []
    for k, toma, titulo in cuadros:
        X = ap["X"][k]
        h = float(np.mean(np.linalg.norm(np.diff(X, axis=0), axis=1)))
        m = malla_trenza(X, tramos=_tramos(len(X), h, None, False), sub=3, lados=64, mosaico=ESTILOS["real"].mosaico)
        r_cuerda = carpeta / f"cuerda-{k:05d}.npz"
        guardar_trenza(m, r_cuerda)
        cuerdas = [{"nombre": "cuerda", "malla": str(r_cuerda), "estilo": "real"}]
        # La cumbrera, sin cinta en ninguna punta: una sigue a la cuerda del motor y la otra, en el tensor.
        P, punta, b = cumbrera.en(k)
        m2 = malla_trenza(P, tramos=[[0, len(P) - 1, 0]], sub=2, lados=48, mosaico=ESTILOS["real"].mosaico)
        r_cumbrera = carpeta / f"cumbrera-{k:05d}.npz"
        guardar_trenza(m2, r_cumbrera)
        cuerdas.append({"nombre": "cumbrera", "malla": str(r_cumbrera), "estilo": "real"})
        # El tensor, quieto o siguiéndola.
        if punta is None:
            tensor_quieto = tensor_quieto or malla_tensor("tensor", None)
            cuerdas.append(tensor_quieto)
        else:
            cuerdas.append(malla_tensor(f"tensor-{k:05d}", punta))
        for nombre, cordino in prusiks_cuadro(ap, k, X, (P, b)):
            cuerdas += _mallas_prusik(nombre, cordino, carpeta, f"-{k:05d}")
        trabajo = {"k": k, "toma": toma, "titulo": titulo, "cuerdas": cuerdas}
        if tela is not None:
            Pk = lona_en(ap, k)
            r_pos = carpeta / f"toldo-{k:05d}.npy"
            np.save(r_pos, Pk.astype(np.float32))
            ojales = ojales_en(ap, k)
            trabajo["toldo"] = str(r_pos)
            trabajo["ojales"] = [{"pos": p.tolist(), "nor": n.tolist()} for p, n in ojales]
            if k >= desde_lineas:
                for c in _cuerdas_comedor(l, ojales, tuple(cuerda_en(ap, n, k) for n in ("lado-poste", "lado-arbol"))):
                    cuerdas.append(malla_cuerda(f"{c.nombre}-{k:05d}", c.puntos, carpeta, c.grosor, c.estilo, **POR_CUADRO))
        trabajos.append(trabajo)
    return {"toldo": None if base is None else {"malla": str(base), "color": list(l.lona["color"]),
                                                  "lado": l.lona["lado"], "ojal_borde": OJAL_BORDE},
            "trabajos": trabajos}


# --------------------------------------------------------------------------
# La página de prueba
# --------------------------------------------------------------------------
def prueba(claves=PILOTOS, destino: Path = DESTINO, rapido: bool = False, aviso=print) -> Path:
    """La página de prueba de la utilería de cada lugar, en `destino`/prueba.pdf: sus tomas de lejos y
    de cerca en el campamento, con EEVEE a 32 muestras y en 1920 × 1080, como el video (con `rapido`,
    8 muestras y 640 × 360)."""
    t0 = time.time()
    lugares = [lugar(c) for c in claves]
    datos = []
    for l in lugares:
        d = preparar(l, destino / l.clave / "mallas", aviso)
        d["tomas"] = [{"nombre": t.nombre, "camara": camara_de(l, t)} for t in l.tomas]
        datos.append(d)
    aviso(f"mallas listas en {time.time() - t0:.0f} s")
    _dibujar(datos, destino, rapido, aviso)
    return pagina(lugares, destino, rapido)


def _dibujar(datos: list[dict], destino: Path, rapido: bool, aviso=print) -> None:
    """Llama a Blender (render/blender/utileria.py) con los lugares preparados: sus tomas o sus
    cuadros, con EEVEE a 32 muestras y en 1920 × 1080 (con `rapido`, 8 muestras y 640 × 360)."""
    from .aspecto import AJUSTES_MOTOR, MOTOR_VIDEO, motor_y_muestras
    from .blender import BlenderError, ejecutable
    motor, muestras = motor_y_muestras(MOTOR_VIDEO)
    ajustes = dict(AJUSTES_MOTOR[motor])
    ajustes["muestras"] = 8 if rapido else muestras
    ancho, alto = (640, 360) if rapido else (1920, 1080)
    lote = {"motor": motor, "ajustes": ajustes, "ancho": ancho, "alto": alto, "salida": str(destino),
            "lugares": datos}
    ruta = destino / "lote.json"
    ruta.write_text(json.dumps(lote, indent=1), encoding="utf-8")
    orden = [ejecutable(), "--background", "--factory-startup", "--python-exit-code", "1", "--python",
             str(RENDER_UTILERIA), "--", "--lote", str(ruta)]
    t1 = time.time()
    r = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8", errors="replace")
    (destino / "blender.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if r.returncode:
        raise BlenderError(f"Blender falló con la utilería ({r.returncode}); ver {destino / 'blender.log'}:\n"
                           + "\n".join((r.stderr or r.stdout).splitlines()[-12:]))
    for linea in r.stdout.splitlines():
        if linea.startswith(("listo:", "tierra", "matas", "modelo")):
            aviso(linea)
    aviso(f"Blender en {time.time() - t1:.0f} s")


def prueba_aplicacion(carpeta_motor: Path, slug: str | None = None, destino: Path | None = None,
                      rapido: bool = False, aviso=print) -> Path:
    """La página de prueba de la aplicación de un nudo en su lugar, con los cuadros del motor (T21e,
    la pieza «aplicacion» de `prueba-falla` en `carpeta_motor`): sus cuadros clave (`cuadros_clave`)
    dibujados en el campamento con la utilería, en `destino` (por omisión build/utileria/<slug>/)."""
    slug = slug or Path(carpeta_motor).name
    if slug not in LUGAR_DE:
        raise UtileriaError(f"{slug}: todavía no tiene lugar con utilería ({', '.join(LUGAR_DE)})")
    l = lugar(LUGAR_DE[slug])
    destino = destino or DESTINO / slug
    t0 = time.time()
    ap = cargar_aplicacion(Path(carpeta_motor))
    claves = cuadros_clave(ap)
    datos = preparar(l, destino / "mallas", aviso, dinamico=True, slug=slug)
    cuad = preparar_cuadros(l, ap, claves, destino / "cuadros")
    tomas = TOMAS_APLICACION[l.clave]
    vistos = set()
    for t in cuad["trabajos"]:
        toma = tomas[t["toma"]]
        if "mira" in t and toma.cerca is not None:
            toma = Toma(toma.nombre, "", "", cerca={**toma.cerca, "mira": tuple(t["mira"])}, fov=toma.fov)
        t["camara"] = camara_de(l, toma)
        # Un cuadro que sale en dos tomas (el anillo del prusik y el tensor, al final) lleva la toma en el nombre.
        t["salida"] = str(destino / f"cuadro-{t['k']:05d}{'-' + t['toma'] if t['k'] in vistos else ''}.png")
        vistos.add(t["k"])
    datos["tomas"] = []
    datos["cuadros"] = cuad
    aviso(f"{slug}: {len(claves)} cuadros listos en {time.time() - t0:.0f} s")
    _dibujar([datos], destino, rapido, aviso)
    return pagina_aplicacion(slug, l, ap, cuad["trabajos"], destino, rapido)


def pagina_aplicacion(slug: str, l: Lugar, ap: dict, trabajos: list[dict], destino: Path, rapido: bool) -> Path:
    """La página de prueba de la aplicación: un cuadro clave por hoja, con su fase y su segundo."""
    from PIL import Image

    from .aspecto import _pdf_horizontal
    hojas = ["<style>.toma img { display: block; width: 100%; max-height: 165mm; object-fit: contain; }"
             ".toma p { margin-top: 1mm; }</style>"]
    for i, t in enumerate(trabajos):
        png = Path(t["salida"])
        if not png.exists():
            continue
        jpg = png.with_suffix(".jpg")
        Image.open(png).convert("RGB").save(jpg, quality=90)
        fase = next((f for f, (a, b) in ap["fases"].items() if a <= t["k"] <= b), "")
        cabeza = (f"<h1>T22c · {html.escape(slug)} en {html.escape(l.nombre.lower())}, con los cuadros del motor"
                  f"{' (prueba rápida)' if rapido else ''}</h1>") if i == 0 else ""
        hojas.append(f"<div class='hoja'>{cabeza}<div class='toma'><img src='{jpg.name}'>"
                     f"<h2>{html.escape(t['titulo'])}</h2><p>Cuadro {t['k']} ({t['k'] / 60:.1f} s), en «{html.escape(fase)}».</p>"
                     "</div></div>")
    return _pdf_horizontal("\n".join(hojas), destino, "prueba")


def pagina(lugares: list[Lugar], destino: Path, rapido: bool = False) -> Path:
    """La página de prueba: cada toma de cada lugar en su hoja, con su título y lo que muestra."""
    from PIL import Image

    from .aspecto import _pdf_horizontal
    hojas = ["<style>.toma img { display: block; width: 100%; max-height: 165mm; object-fit: contain; }"
             ".toma p { margin-top: 1mm; }</style>"]
    for l in lugares:
        primera = True
        for t in l.tomas:
            png = destino / f"{t.nombre}.png"
            if not png.exists():
                continue
            jpg = destino / f"{t.nombre}.jpg"
            Image.open(png).convert("RGB").save(jpg, quality=90)
            cabeza = (f"<h1>T22c · La utilería: {html.escape(l.nombre.lower())}"
                      f"{' (prueba rápida)' if rapido else ''}</h1>") if primera else ""
            primera = False
            hojas.append(f"<div class='hoja'>{cabeza}<div class='toma'><img src='{jpg.name}'>"
                         f"<h2>{html.escape(t.titulo)}</h2><p>{html.escape(t.texto)}</p></div></div>")
    return _pdf_horizontal("\n".join(hojas), destino, "prueba")
