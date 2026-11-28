"""La cámara del video completo (T22b): una ruta continua por capítulo, sin paradas.

Cada capítulo da, cuadro por cuadro, las metas de la cámara (`Metas`): el blanco (adonde mira),
la distancia, el acimut (alrededor de la mesa) y el ángulo desde la vertical. Cada una sigue a su
meta con un resorte críticamente amortiguado (RETRASO s de retraso) y al final pasa por un filtro
suave en los dos sentidos (`ruta`), así que no hay tramos en línea recta ni paradas en seco.

Para que nunca se congele, las metas de las pausas siguen moviéndose: el acimut gira DERIVA
grados por segundo y, al final de cada paso con pausa larga, la cámara se aleja despacio (el
alejamiento que revela, como en el paso 4 del as de guía, que le encantó a Gabriel). `calidad`
cuenta las paradas: la meta es cero.

Las tomas salen del catálogo de video-shotcraft (Apache-2.0, solo como referencia): el giro lento
de la apertura (`orbita`), el acercamiento al detalle de un cruce nuevo, el alejamiento que revela
al final de un paso y en el cierre, y el plano cenital de la revisión.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# Una cámara más quieta (Gabriel, 28 nov, al ver las previas: «se mueve demasiado»): el resorte y el
# filtro previo más lentos, y la deriva y el alejamiento de las pausas a la mitad. Nunca se para.
RETRASO = 0.4           # s: el retraso del resorte que sigue a cada meta (con una meta que corre parejo)
SUAVE = 0.15            # s: el filtro en los dos sentidos, después del resorte
PREVIO = 0.4            # s: el mismo filtro en las metas, antes del resorte: un cambio de toma no es un
                        # escalón, y la cámara sale un poco antes, como quien ya sabe adónde va
DERIVA = math.radians(0.3)   # rad/s: lo que gira el acimut en las pausas
ALEJA = 0.012           # por segundo: lo que se aleja la cámara en una pausa larga (en el logaritmo)
ALEJA_MAX = 0.07        # lo más que se aleja en una pausa (en el logaritmo: unos 7 %)
ALEJA_DESDE = 1.2       # s de pausa antes de empezar a alejarse
QUIETA = 0.02           # d/s: más lento que esto, la cámara está quieta (fisica/calidad.QUIETO)


def direccion(polar: float, az: float) -> np.ndarray:
    """De dónde mira la cámara, como `video.toma`: el ángulo desde la vertical y el acimut."""
    return np.array([math.sin(polar) * math.sin(az), -math.sin(polar) * math.cos(az), math.cos(polar)])


def angulos(camara: dict) -> tuple[float, float, float]:
    """(distancia, ángulo desde la vertical, acimut) de una cámara {pos, target}."""
    d = np.asarray(camara["pos"], float) - np.asarray(camara["target"], float)
    r = float(np.linalg.norm(d))
    return r, math.acos(float(np.clip(d[2] / max(r, 1e-12), -1, 1))), math.atan2(d[0], -d[1])


@dataclass
class Metas:
    """Las metas de la cámara en cada cuadro: el blanco (n, 3), la distancia, el ángulo desde la
    vertical y el acimut (n,), con el campo de visión y la proporción del cuadro."""
    blanco: np.ndarray
    distancia: np.ndarray
    polar: np.ndarray
    az: np.ndarray
    fov: float = 30.0
    aspecto: float = 16 / 9
    extra: dict = field(default_factory=dict)

    def __len__(self) -> int:
        return len(self.distancia)

    @classmethod
    def de_camara(cls, camara: dict, n: int) -> "Metas":
        """Metas quietas en una cámara {pos, target, fov, aspecto}, para n cuadros."""
        r, polar, az = angulos(camara)
        return cls(np.tile(np.asarray(camara["target"], float), (n, 1)), np.full(n, r), np.full(n, polar),
                   np.full(n, az), float(camara["fov"]), float(camara["aspecto"]))

    @classmethod
    def unir(cls, partes: list["Metas"]) -> "Metas":
        a = partes[0]
        return cls(np.vstack([p.blanco for p in partes]), np.concatenate([p.distancia for p in partes]),
                   np.concatenate([p.polar for p in partes]), np.concatenate([p.az for p in partes]),
                   a.fov, a.aspecto)


def seguir(metas: np.ndarray, fps: float, retraso: float = RETRASO, sub: int = 4) -> np.ndarray:
    """Un resorte críticamente amortiguado que sigue a `metas` (n, k), cuadro por cuadro. Con una
    meta que corre parejo, queda `retraso` s atrás. Empieza como si ya viniera siguiéndola: con su
    velocidad y `retraso` s atrás, así que el primer cuadro de un capítulo no arranca quieto ni da
    un tirón."""
    g = np.asarray(metas, float)
    if g.ndim == 1:
        return seguir(g[:, None], fps, retraso, sub)[:, 0]
    n = len(g)
    if n < 2:
        return g.copy()
    w = 2.0 / retraso                      # con un rampa, el retraso de este resorte es 2/w
    dt = 1.0 / (fps * sub)
    v = _velocidad_inicial(g, fps, 0.25)
    x = g[0] - v * retraso
    out = np.empty_like(g)
    out[0] = x
    for i in range(1, n):
        for _ in range(sub):
            # Semi-implícito: estable para cualquier w razonable a 60 cuadros por segundo.
            a = w * w * (g[i] - x) - 2 * w * v
            v = v + a * dt
            x = x + v * dt
        out[i] = x
    return out


def _velocidad_inicial(g: np.ndarray, fps: float, ventana: float) -> np.ndarray:
    """La velocidad con que corre la meta al empezar: la mediana de sus diferencias en los primeros
    `ventana` s. Un cambio de toma en esos cuadros (un salto aislado) no la mueve; con la diferencia
    de punta a punta, el resorte arrancaba lejísimos (la revisión empezaba a 190 d del nudo)."""
    m = min(len(g) - 1, max(1, int(round(ventana * fps))))
    return np.median(np.diff(g[:m + 1], axis=0), axis=0) * fps


def suavizar(x: np.ndarray, fps: float, sigma: float = SUAVE) -> np.ndarray:
    """Un filtro gaussiano en los dos sentidos (sin retraso). En los bordes, la curva se alarga en
    línea recta con su velocidad, para que la cámara no frene al empezar ni al terminar."""
    from scipy.ndimage import gaussian_filter1d
    x = np.asarray(x, float)
    if x.ndim == 1:
        return suavizar(x[:, None], fps, sigma)[:, 0]
    n = len(x)
    s = sigma * fps
    if n < 3 or s < 0.5:
        return x.copy()
    k = int(math.ceil(4 * s))
    v0 = _velocidad_inicial(x, fps, 0.2) / fps
    v1 = _velocidad_inicial(x[::-1], fps, 0.2) / -fps
    antes = x[0] - v0 * np.arange(k, 0, -1)[:, None]
    despues = x[-1] + v1 * np.arange(1, k + 1)[:, None]
    y = gaussian_filter1d(np.vstack([antes, x, despues]), s, axis=0, mode="nearest")
    return y[k:k + n]


@dataclass
class Ruta:
    """La cámara de cada cuadro de un capítulo, ya suavizada."""
    blanco: np.ndarray
    distancia: np.ndarray
    polar: np.ndarray
    az: np.ndarray
    fov: float
    aspecto: float

    def camara(self, i: int) -> dict:
        t = self.blanco[i]
        d = float(self.distancia[i])
        return {"pos": t + d * direccion(float(self.polar[i]), float(self.az[i])), "target": t.copy(),
                "fov": self.fov, "aspecto": self.aspecto, "d": d,
                "centro": [float(t[0]), float(t[1])], "extension": d * math.tan(math.radians(self.fov) / 2)}

    def camaras(self) -> list[dict]:
        return [self.camara(i) for i in range(len(self.distancia))]

    def posiciones(self) -> np.ndarray:
        dirs = np.column_stack([np.sin(self.polar) * np.sin(self.az), -np.sin(self.polar) * np.cos(self.az),
                                np.cos(self.polar)])
        return self.blanco + self.distancia[:, None] * dirs


def ruta(metas: Metas, fps: float, retraso: float = RETRASO, sigma: float = SUAVE,
         previo: float = PREVIO) -> Ruta:
    """La ruta de la cámara: las metas filtradas (`previo`), cada una seguida por su resorte y
    filtrada otra vez en los dos sentidos. La distancia va en el logaritmo (acercarse un 15 % pesa
    lo mismo cerca que lejos) y el acimut, sin saltos de 2π."""
    az = np.unwrap(np.asarray(metas.az, float))
    k = np.column_stack([metas.blanco, np.log(np.maximum(metas.distancia, 1e-6)), metas.polar, az])
    y = suavizar(seguir(suavizar(k, fps, previo), fps, retraso), fps, sigma)
    return Ruta(y[:, :3], np.exp(y[:, 3]), y[:, 4], y[:, 5], metas.fov, metas.aspecto)


def deriva(metas: Metas, quieto: np.ndarray, fps: float, signo: float = 1.0, aleja: bool = True) -> None:
    """En los cuadros `quieto` (las pausas), el acimut sigue girando DERIVA rad/s, y lo girado se
    queda: el giro de cada pausa empieza donde terminó el de la anterior. Así la cámara nunca se
    congela, y con `aleja`, en una pausa larga se aleja un poco (ALEJA, desde ALEJA_DESDE s)."""
    q = np.asarray(quieto, bool)
    paso = np.where(q, signo * DERIVA / fps, 0.0)
    metas.az = metas.az + np.cumsum(paso)
    if not aleja:
        return
    # El alejamiento: por cada tramo seguido de pausa, crece despacio desde ALEJA_DESDE s y vuelve
    # con el resorte en cuanto termina la pausa.
    extra = np.zeros(len(q))
    i = 0
    while i < len(q):
        if not q[i]:
            i += 1
            continue
        j = i
        while j < len(q) and q[j]:
            j += 1
        t = (np.arange(j - i) / fps) - ALEJA_DESDE
        extra[i:j] = np.clip(ALEJA * np.maximum(t, 0.0), 0.0, ALEJA_MAX)
        i = j
    metas.distancia = metas.distancia * np.exp(extra)


def acercar(metas: Metas, t0: float, fps: float, punto=None, cuanto: float = 0.15, dura: float = 1.5) -> None:
    """El acercamiento al detalle (un cruce nuevo): la distancia baja `cuanto` durante `dura` s
    desde t0 (s del capítulo) y vuelve, y el blanco se corre hacia `punto` a la mitad."""
    n = len(metas)
    t = np.arange(n) / fps
    u = np.clip((t - t0) / dura, 0.0, 1.0)
    campana = np.sin(np.pi * u) ** 2
    metas.distancia = metas.distancia * (1.0 - cuanto * campana)
    if punto is not None:
        p = np.asarray(punto, float)
        metas.blanco = metas.blanco + 0.5 * campana[:, None] * (p - metas.blanco)


def orbita(blanco, distancia: float, polar: float, az0: float, giro: float, n: int, fov: float,
           aspecto: float) -> Metas:
    """El giro lento alrededor de un punto (la apertura): el acimut va de az0 a az0 + giro, parejo."""
    az = az0 + giro * np.linspace(0.0, 1.0, n)
    return Metas(np.tile(np.asarray(blanco, float), (n, 1)), np.full(n, float(distancia)), np.full(n, float(polar)),
                 az, fov, aspecto)


def alejar(metas: Metas, tasa: float, fps: float) -> None:
    """El alejamiento que revela: la distancia crece parejo `tasa` por segundo en el logaritmo."""
    metas.distancia = metas.distancia * np.exp(tasa * np.arange(len(metas)) / fps)


def girar_alrededor(metas: Metas, punto, giro: float) -> None:
    """Gira toda la cámara, de 0 a `giro` radianes y parejo, alrededor de la vertical que pasa por
    `punto`: el blanco gira con ella, así que `punto` no se mueve en el cuadro y lo de atrás pasa
    por detrás de él."""
    p = np.asarray(punto, float)
    fi = giro * np.linspace(0.0, 1.0, len(metas))
    c, s = np.cos(fi), np.sin(fi)
    d = metas.blanco - p
    metas.blanco = np.column_stack([p[0] + c * d[:, 0] - s * d[:, 1], p[1] + s * d[:, 0] + c * d[:, 1],
                                    metas.blanco[:, 2]])
    metas.az = metas.az + fi


def retroceder(metas: Metas, punto, tasa: float, fps: float) -> None:
    """El alejamiento que deja `punto` en su lugar del cuadro (el cierre): la cámara retrocede, sin
    girar, por la recta que va de `punto` a ella, `tasa` por segundo en el logaritmo de su distancia
    a `punto`. El blanco retrocede con ella; lo de atrás se abre alrededor de `punto`."""
    p = np.asarray(punto, float)
    s = np.exp(tasa * np.arange(len(metas)) / fps) - 1.0
    u = np.array([direccion(po, az) for po, az in zip(metas.polar, metas.az)])
    camara = metas.blanco + metas.distancia[:, None] * u
    metas.blanco = metas.blanco + s[:, None] * (camara - p)


def rapidez(posiciones: np.ndarray, fps: float) -> np.ndarray:
    """La rapidez de la cámara entre cada par de cuadros seguidos, en d/s."""
    p = np.asarray(posiciones, float)
    return np.linalg.norm(np.diff(p, axis=0), axis=1) * fps if len(p) > 1 else np.zeros(0)


def paradas(posiciones: np.ndarray, fps: float) -> int:
    """Cuántas veces la cámara se queda quieta (más lenta que QUIETA)."""
    from .fisica.calidad import episodios
    return episodios(rapidez(posiciones, fps) < QUIETA)
