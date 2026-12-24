"""«En la práctica» de la cabeza de turco: el anillo de la pañoleta, en la entrada de la tienda (`anillo-de-panoleta`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`): la pañoleta enrollada, colgada por el medio de su cuello del
gancho del palo de la entrada, con las dos puntas por dentro del anillo; el anillo quieto; y el anillo que sube por las dos puntas,
se suelta y ahí se queda. El nudo ya está hecho y no se ata: la escena no usa ningún atado (`escenas33.SIN_ATADO`).

- **El anillo** es el del último paso de la ficha (`nudos/anillo.py`), a escala de su cordón: de 4 mm, con 2,8 cm de hueco
  (Gabriel, 30 nov: «La 1»). Es la cuerda de la escena (`X`), que sube sin deformarse.
- **La pañoleta** es la del tendedero de los árboles (`lugares.ROPA`: 80 × 40 cm, roja con su ribete azul), enrollada desde la
  punta de atrás. No va con el motor (Gabriel, 23 dic: la pañoleta, quieta): es un tubo a lo largo de su orilla larga que cae a los
  dos lados del gancho. El anillo la aprieta donde está (`apretada`): ahí las dos puntas llenan el hueco, media cada una, y donde
  él ya pasó, la tela se abre otra vez en `ABRE` s. Donde está el anillo, la tela suelta es más gruesa que el hueco: por eso no se
  corre, y se revisa (`armar`).
- **El lugar:** el anillo sube hasta 30 d por debajo del gancho, el foco del nudo en la tienda, apartado del palo lo que mide el
  anillo. La linterna cuelga en ese mismo sitio, así que en esta escena no va (`dibujo.SIN`).
"""
from __future__ import annotations

import functools
import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "anillo-de-panoleta"
Z = np.array([0.0, 0.0, 1.0])
ESCALA = 0.5             # el cordón del anillo, de 4 mm, en las cuerdas de 8 mm del lugar
GANCHO_ALTO = 162.5      # d: 1,3 m, lo aprobado para el gancho del palo de la entrada (`tasks/t/t22c.md`)
SEPARA = 0.2             # d: del anillo al palo
ALAMBRE = 0.3            # d: el radio del alambre del gancho, el de los del tendedero
ABAJO, ARRIBA = 121.5, 132.5   # d: la altura del anillo al empezar y donde se queda (30 d bajo el gancho, el foco del nudo)
QUIETO, SUBE, QUEDA = 0.5, 1.3, 1.0   # s: antes de subir; lo que tarda en subir (9 cm); y ahí se queda
GIRO = -49.0             # grados: el anillo alrededor de su eje, con sus dos puntas del lado del palo

# La pañoleta enrollada: su radio (d) según lo que hay desde el medio del cuello hasta cada punta.
GRUESA = [(0.0, 1.72), (20.0, 1.68), (33.0, 1.55), (44.0, 1.30), (47.5, 0.95), (50.0, 0.10)]
PLANA = (44.0, 0.45)     # desde dónde la punta, que ya casi no lleva vueltas, va plana, y cuánto queda de su grueso al terminar
HOLGURA = 0.02           # d: entre la tela y lo que toca
AFLOJA = 3.5             # d: lo que tarda la tela en abrirse a cada lado del anillo
ABRE = 0.25              # s: y en volver a su grueso donde el anillo ya pasó
JUNTA = 0.12             # la tela que el anillo va juntando delante de él mientras sube, sobre su radio
PLIEGUES = ((3, 0.045, 0.4), (5, 0.040, 2.1), (8, 0.024, 4.0))   # los pliegues a lo largo: cuántos alrededor, cuánto y desde dónde
TUERCE = 81.0            # d: lo que baja una vuelta entera de la orilla de la tela: así queda el rojo hacia la cámara en las dos puntas
ORILLA = 0.10            # d: el escalón donde termina la última vuelta de la tela
SEPARADAS = 0.9          # d: lo que se abre cada punta debajo del anillo
FILAS, LADOS = 0.4, 48   # d entre dos filas de la malla, y sus lados


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def prenda() -> tuple[float, float, tuple]:
    """El ancho (la orilla larga), el alto y el color de la pañoleta del lugar."""
    from .. import lugares as L
    return next((a, h, c) for n, _, a, h, c in L.ROPA if n == "panoleta")


def grueso(u) -> np.ndarray:
    """El radio de la pañoleta enrollada y suelta a u d del medio de su cuello."""
    from scipy.interpolate import PchipInterpolator
    s, r = np.array(GRUESA).T
    return PchipInterpolator(s, r)(np.clip(np.abs(u), 0.0, s[-1]))


def anillo_en(puntos, h: float) -> tuple[np.ndarray, float, dict]:
    """El anillo del último paso de la ficha (`puntos`, parado en la mesa con su eje en x = y = 0) a la escala de su cordón, con el
    centro en el origen; la distancia entre sus nodos, y sus medidas: el radio del hueco, el de afuera y la mitad de su alto."""
    X = np.asarray(puntos, float) * ESCALA
    X[:, 2] -= (X[:, 2].min() + X[:, 2].max()) / 2
    g = math.radians(GIRO)
    X = X @ np.array([[math.cos(g), math.sin(g), 0.0], [-math.sin(g), math.cos(g), 0.0], [0.0, 0.0, 1.0]])
    r = np.hypot(X[:, 0], X[:, 1])
    cordon = ESCALA / 2
    return X, h * ESCALA, {"hueco": float(r.min()) - cordon, "afuera": float(r.max()) + cordon, "medio": float(X[:, 2].max()) + cordon}


def donde(palo: dict, medidas: dict) -> np.ndarray:
    """El eje del anillo y de la pañoleta (x, y): del lado de afuera del palo, a SEPARA del anillo."""
    return np.array([palo["a"][0] + palo["r"] + medidas["afuera"] + SEPARA, palo["a"][1]])


def gancho(eje, palo: dict) -> np.ndarray:
    """La línea del centro del alambre del gancho: sale del palo, pasa por debajo del cuello de la pañoleta y termina hacia arriba."""
    x0, x1, r = palo["a"][0] + palo["r"] - 0.6, eje[0] + 1.3, 1.2
    a = np.linspace(-math.pi / 2, 0.0, 10)[1:]
    codo = np.column_stack([x1 + r * np.cos(a), np.full(9, eje[1]), GANCHO_ALTO + r + r * np.sin(a)])
    return np.vstack([np.column_stack([np.linspace(x0, x1, 12), np.full(12, eje[1]), np.full(12, GANCHO_ALTO)]), codo,
                      codo[-1] + [0.0, 0.0, 0.8]])


@functools.lru_cache(maxsize=1)
def gancho_en_la_tienda() -> np.ndarray:
    """El gancho en el palo de la entrada, donde lo pide el anillo de la ficha."""
    from .. import lugares as L
    from ..construir import construir
    from ..spec import cargar
    paso, palo = construir(cargar("cabeza-de-turco")).pasos[-1], L.lugar("tienda").objeto("palo-adelante").datos
    return gancho(donde(palo, anillo_en(paso.puntos, paso.h)[2]), palo)


def apretada(alturas, z, medio: float) -> np.ndarray:
    """Cuánto aprieta el anillo la tela en cada cuadro (su altura, `alturas`) y a cada altura `z`: 1 dentro de él, y 0 donde ya va
    suelta. Donde él ya pasó, se abre de a poco."""
    z = np.asarray(z, float)
    w = np.abs(z[None] - np.asarray(alturas, float)[:, None]) - (medio + 0.15)
    a = 1.0 - P.suave(np.clip(w / AFLOJA, 0.0, 1.0))
    decae = math.exp(-1.0 / (P.FPS * ABRE))
    for k in range(1, len(a)):
        a[k] = np.maximum(a[k], a[k - 1] * decae)
    return a


class Tela:
    """La pañoleta enrollada que cuelga del gancho: una malla con las mismas caras en todos los cuadros. Va de una punta a la otra
    a lo largo de su orilla larga, y la uv dice qué parte de la tela se ve (como `lugares`, «ropa»: a lo largo, y desde la orilla)."""

    def __init__(self, eje, palo: dict, medidas: dict, alturas):
        ancho, alto, self.color = prenda()
        self.eje, self.m, self.alturas = np.asarray(eje, float), medidas, np.asarray(alturas, float)
        self.palo_x = palo["a"][0] + palo["r"] + HOLGURA
        n = int(round(ancho / FILAS)) + 1
        self.v = np.linspace(-ancho / 2, ancho / 2, n)                  # a lo largo: una punta, el cuello y la otra punta
        self.u, self.lado = np.abs(self.v), np.where(self.v < 0, -1.0, 1.0)
        self.r = grueso(self.u)
        # El cuello, por encima del alambre: un arco. De ahí cada mitad cae derecha.
        r0 = float(self.r[n // 2])
        ax, az = r0, ALAMBRE + 0.75 * r0
        t = np.linspace(0.0, math.pi / 2, 200)
        s = np.r_[0.0, np.cumsum(np.hypot(np.diff(ax * np.sin(t)), np.diff(az * np.cos(t))))]
        self.arco = float(s[-1])
        self.a = np.interp(self.u, s, t)
        baja = np.maximum(self.u - self.arco, 0.0)
        self.y = ax * np.sin(self.a)
        self.z = GANCHO_ALTO + az * np.cos(self.a) - baja
        # Alrededor: la vuelta empieza en la orilla de la tela, que baja en espiral.
        j = np.arange(LADOS + 1) / LADOS
        self.fi = 2 * math.pi * (j[None] + self.v[:, None] / TUERCE)
        self.j = j
        self.uv = np.stack([np.repeat((self.v + ancho / 2)[:, None], LADOS + 1, axis=1),
                            j[None] * np.minimum(2 * math.pi * self.r, 0.92 * alto * (1 - self.u / (ancho / 2)))[:, None]], axis=2)
        k = np.arange(n * (LADOS + 1)).reshape(n, LADOS + 1)
        q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], axis=-1).reshape(-1, 4)
        self.F = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        self.aprieta = apretada(self.alturas, self.z, medidas["medio"])
        sube = np.r_[0.0, np.diff(self.alturas)] * P.FPS
        self.junta = JUNTA * sube / max(float(sube.max()), 1e-9)

    def V(self, k: int) -> np.ndarray:
        """Los puntos de la tela en el cuadro k (filas, LADOS + 1, 3)."""
        zr, hueco, medio = float(self.alturas[k]), self.m["hueco"] - HOLGURA, self.m["medio"]
        w = self.z - zr                                                 # lo que hay sobre el medio del anillo
        cos, sen = np.cos(self.fi), np.sin(self.fi)
        pliegue = sum(a * np.cos(n * (self.fi - 0.6 * self.v[:, None] / TUERCE) + f) for n, a, f in PLIEGUES)
        delante = self.junta[k] * np.exp(-((w - medio - 1.6) / 1.4) ** 2)
        r = (self.r * (1 + delante))[:, None] * (1 + pliegue) + ORILLA * (0.5 - self.j[None]) * np.minimum(self.r, 1.0)[:, None]
        # Suelta: las dos mitades, una junto a la otra; en el cuello, aplastada contra el alambre; en la punta, plana.
        plana = 1 - (1 - PLANA[1]) * P.suave(np.clip((self.u - PLANA[0]) / (self.u.max() - PLANA[0]), 0, 1))
        cae = (0.75 + 0.25 * np.sin(self.a))[:, None]
        abre = SEPARADAS * P.suave(np.clip((-w - medio) / 6.0, 0, 1))
        x, n = r * cos * plana[:, None], r * sen * cae                  # hacia afuera del palo y hacia afuera de la otra mitad
        n = n + (np.where(self.u < self.arco, 0.0, self.r - self.y + abre))[:, None]
        # Apretada: media luna del hueco, vista desde su centro.
        c0 = 4 * hueco / (3 * math.pi)
        with np.errstate(divide="ignore"):
            arco = -c0 * sen + np.sqrt(np.maximum(hueco ** 2 - (c0 * cos) ** 2, 0.0))
            recto = np.where(sen < 0, (c0 - HOLGURA) / np.maximum(-sen, 1e-9), np.inf)
        d = np.minimum(arco, recto) * (1 + 0.5 * (pliegue - sum(a for _, a, _ in PLIEGUES)))
        g = self.aprieta[k][:, None]
        x = (1 - g) * x + g * d * cos
        n = (1 - g) * n + g * (d * sen + c0 - self.y[:, None])
        # Al mundo: en el arco del cuello, la sección gira con él.
        y = self.y[:, None] + n * np.sin(self.a)[:, None]
        z = self.z[:, None] + n * np.cos(self.a)[:, None]
        # Las dos mitades se tocan y no se cruzan; el alambre pasa entre ellas, y el palo está detrás.
        libre = np.maximum(np.sqrt(np.maximum((ALAMBRE + HOLGURA) ** 2 - (z - GANCHO_ALTO) ** 2, 0.0)), HOLGURA / 2)
        y = np.where(z < GANCHO_ALTO + ALAMBRE, np.maximum(y, libre), y)
        x = np.maximum(self.eje[0] + x, self.palo_x)
        return np.stack([x, self.eje[1] + self.lado[:, None] * y, z], axis=2)


def tela_de(e) -> Tela:
    """La pañoleta de una escena ya armada."""
    d = e.datos["panoleta"]
    return Tela(d["eje"], d["palo"], d["medidas"], d["alturas"])


def camino() -> tuple[np.ndarray, dict]:
    """La altura del anillo en cada cuadro y las fases."""
    a, b, c = _q(QUIETO), _q(QUIETO) + _q(SUBE), _q(QUIETO) + _q(SUBE) + _q(QUEDA)
    t = np.clip((np.arange(c + 1) - a) / (b - a), 0.0, 1.0)
    return ABAJO + (ARRIBA - ABAJO) * P.suave(t), {"quieto": (0, a), "subir": (a, b), "quedar": (b, c)}


def armar(puntos, h: float, palo: dict) -> Escena33:
    """La escena con el anillo de la ficha (`puntos`, cada h) y el palo de la entrada (sus datos)."""
    from scipy.spatial import cKDTree
    A, h, m = anillo_en(puntos, h)
    alturas, fases = camino()
    eje = donde(palo, m)
    X = [A + [*eje, z] for z in alturas]
    T, fallas = Tela(eje, palo, m, alturas), []
    # Dónde está el anillo, la tela suelta tiene que ser más gruesa que el hueco: si no, se corre solo.
    llena = [2 * float(np.interp(GANCHO_ALTO - z + T.arco, T.u[T.v >= 0], T.r[T.v >= 0])) ** 2 / m["hueco"] ** 2 for z in alturas]
    if min(llena) < 1.0:
        fallas.append(f"el anillo queda flojo: la tela llena {min(llena):.2f} de su hueco")
    arbol = cKDTree(A)
    aire = min(float(arbol.query(T.V(k).reshape(-1, 3) - [*eje, z])[0].min()) for k, z in list(enumerate(alturas))[::6]) - ESCALA / 2
    if aire < 0.0:
        fallas.append(f"la tela se mete {-aire:.2f} d en el cordón del anillo")
    al_palo = float(np.hypot(A[:, 0] + eje[0] - palo["a"][0], A[:, 1] + eje[1] - palo["a"][1]).min()) - palo["r"] - ESCALA / 2
    if al_palo < 0.0:
        fallas.append(f"el anillo se mete {-al_palo:.2f} d en el palo")
    return Escena33(X=X, fases=fases, fallas=fallas, h=h,
                    medidas={"cuadros": len(X), "sube": round(ARRIBA - ABAJO, 1), "llena": [round(min(llena), 2), round(max(llena), 2)],
                             "aire": round(aire, 3), "al_palo": round(al_palo, 2), **{k: round(v, 2) for k, v in m.items()}},
                    datos={"panoleta": {"eje": eje.tolist(), "palo": {"a": list(map(float, palo["a"])), "r": float(palo["r"])},
                                        "medidas": m, "alturas": alturas.tolist()},
                           "grosores": {"X": ESCALA}})


def escena(spec, modelo, tramos=(), aviso=print) -> Escena33:
    from .. import lugares as L
    paso = modelo.pasos[-1]
    e = armar(paso.puntos, paso.h, L.lugar("tienda").objeto("palo-adelante").datos)
    aviso(f"  {ESCENA}: {e.medidas}")
    return e
