"""Las formas de los lugares de «En la práctica»: el tazón con el suelo y su relieve, el césped, los troncos, los palos y lo
caído (Gabriel, 1 dic: «Sí, entra»; antes, «parecen como si fueran del GTA San Andreas»).

Solo numpy, como nudos/pasto.py: lo llama render/blender/utileria.py, que pone los materiales, y las pruebas lo comprueban
sin Blender. Todo va en diámetros de cuerda (1 d = 8 mm), con la tierra en z = 0. La misma semilla da siempre lo mismo.

- **Nada se sale del motor.** El relieve va siempre hacia adentro: el suelo nunca pasa de 0 y está en 0 debajo de lo que
  se apoya; los troncos, desde 45 d del suelo, y los palos nunca pasan del radio con que choca la cuerda.
- **Nada tapa el nudo.** Las briznas siguen las reglas de pasto.py (`limite` y `tapado`), y las plantas y los arbustos van
  donde no quedan delante de una junta ni detrás de una cuerda.
- **El tazón** es la foto del lugar sobre un suelo plano que se levanta desde R0: así los árboles de la foto quedan
  parados. Donde una cámara se aleja más que eso, va más atrás de ese lado (`ATRAS`).
- **El césped** crece brizna por brizna, más tupido cerca de las cámaras de `MIRAN` y solo donde alguna lo ve: van
  escritas, porque Blender no lee las especificaciones, y las pruebas las comparan con las de planos.py.
- **Los palos** salen de dos palos escaneados de Megascans, desenrollados y sin grietas: ningún palo se ve rajado.

Este archivo está en la huella del dibujo (`armado.CODIGO_PRACTICA`) y no en la del motor.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from . import pasto as P

M = 125.0                             # d por metro
R0, R1 = 9.0 * M, 13.0 * M            # el tazón: plano hasta R0, una curva hasta la pared, a R1
CIELO = 45.0 * M                      # alto de la pared; de ahí se cierra
JUNTA, JUNTA_ATRAS = 1450.0, 60.0     # d: hasta aquí llega el suelo; el fondo empieza un poco antes, sobre la misma curva
# En el comedor, la cámara del reel se aleja hasta 14 m del centro. De ese lado (grados) el tazón va más atrás (d): entero
# hasta ± el primer ángulo, y nada desde el segundo. Ninguna otra cámara mira hacia ahí.
ATRAS = {"comedor": (141.0, 950.0, 12.0, 50.0)}
LEJOS = (875.0, 1250.0)               # d: de 7 a 10 m, la tierra pasa de la que recibe luz a la foto tal cual
FRANJA = (-30.0, 40.0)                # grados: lo que se usa de la foto en 16K, sobre el horizonte
# A más de 8 m del centro, la foto del suelo se ve estirada: del lado del reel se toma otro pedazo, corrido (d) hacia el centro
# en esa dirección (grados). Pasa de uno al otro entre las dos distancias.
CORRIDA = {"comedor": (141.0, 1100.0, 780.0, 1000.0)}
# Desde dónde se mira cada lugar, en el video y en el reel: x, y, z, hacia dónde (grados) y la mitad del ancho (grados).
MIRAN = {
    "comedor": ((-359, 53, 248, -52, 29), (-385, 66, 255, -40, 29), (-432, 79, 267, -30, 29), (-478, 83, 278, -23, 29), (-386, 33, 254, -28, 29),
                (-776, 660, 212, -40, 29), (-822, 665, 214, -39, 29), (-453, 469, 112, -47, 29), (-266, 80, 254, -111, 29), (-843, 706, 217, -40, 29),
                (-881, 736, 221, -40, 29), (-918, 761, 225, -40, 29), (-1299, 1102, 160, -40, 10), (-1344, 1107, 161, -39, 10)),
    "cocina": ((-128, 86, 40, -34, 29), (-121, 62, 22, -16, 29), (-205, 215, 118, -48, 29), (-363, 275, 204, -33, 29), (-98, 118, 102, -58, 29),
               (-129, 151, 108, -53, 29), (-166, 180, 116, -48, 29), (-247, 227, 138, -41, 29), (-290, 246, 152, -38, 29), (-331, 260, 166, -36, 29),
               (-514, 425, 196, -38, 10), (206, 385, 158, -144, 29), (168, 363, 150, -140, 29), (-21, 149, 136, 50, 29), (-12, 187, 140, 37, 29),
               (-13, 205, 140, 24, 29), (-15, 222, 140, 11, 29), (-15, 238, 139, -2, 29), (-12, 257, 138, -19, 29), (-5, 273, 137, -33, 29),
               (6, 287, 136, -48, 29), (22, 299, 134, -64, 29), (39, 307, 132, -79, 29), (58, 309, 130, -94, 29), (74, 307, 129, -107, 29),
               (92, 301, 127, -121, 29), (106, 292, 125, -133, 29), (240, 414, 172, -143, 29), (281, 441, 184, -144, 29), (320, 466, 194, -145, 29),
               (403, 546, 150, -142, 10), (570, 617, 194, -146, 10)),
}


def atras(clave, x, y):
    """Cuánto más atrás va el tazón en la dirección de cada punto."""
    if clave not in ATRAS:
        return np.zeros(np.broadcast(x, y).shape)
    az, mas, a, b = ATRAS[clave]
    d = np.degrees(np.abs((np.arctan2(y, x) - math.radians(az) + math.pi) % (2 * math.pi) - math.pi))
    return mas * (1 - P.suave(d, a, b))


# --------------------------------------------------------------------------
# Los mapas de altura
# --------------------------------------------------------------------------
def altura(x, lado: int = 2048) -> np.ndarray:
    """Un mapa de altura (la fila 0, arriba), reducido a lado × lado y llevado a 0..1 entre sus percentiles 1 y 99."""
    x = np.asarray(x, np.float32)
    k = max(1, x.shape[0] // lado)
    h, w = x.shape[0] // k * k, x.shape[1] // k * k
    x = x[:h, :w].reshape(h // k, k, w // k, k).mean(axis=(1, 3))
    a, b = np.percentile(x, (1, 99))
    return np.clip((x - a) / max(b - a, 1e-9), 0.0, 1.0).astype(np.float32)


def _crestas(h, n: int):
    """Lo más alto en la ventana de n × n de cada punto, dando la vuelta."""
    for eje in (0, 1):
        m, k = h, 1
        while 2 * k <= n:
            m, k = np.maximum(m, np.roll(m, -k, eje)), 2 * k
        h = np.roll(np.maximum(m, np.roll(m, k - n, eje)), n // 2, eje)
    return h


def _borroso(h, sigma: float):
    """Un desenfoque gaussiano que da la vuelta."""
    fy, fx = np.fft.fftfreq(h.shape[0])[:, None], np.fft.rfftfreq(h.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(h) * np.exp(-2 * (math.pi * sigma) ** 2 * (fx ** 2 + fy ** 2)), h.shape)


def hondo(h, ventana: int) -> np.ndarray:
    """Cuánto queda cada punto por debajo de las crestas que lo rodean (de `ventana` px), de 0 (una cresta) a 1. Así, por
    donde pase la cuerda, siempre hay crestas cerca que llegan al radio del motor."""
    d = np.clip(_borroso(_crestas(h, ventana), ventana / 3) - h, 0.0, None)
    return np.clip(d / np.percentile(d, 99), 0.0, 1.0).astype(np.float32)


def tomar(h, u, v):
    """El valor de un mapa que se repite, en la uv de Blender (v hacia arriba)."""
    H, W = h.shape
    x, y = np.asarray(u, float) % 1.0 * W - 0.5, (1.0 - np.asarray(v, float) % 1.0) * H - 0.5
    i0, j0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - i0, x - j0
    a = h[i0 % H, j0 % W] * (1 - fx) + h[i0 % H, (j0 + 1) % W] * fx
    b = h[(i0 + 1) % H, j0 % W] * (1 - fx) + h[(i0 + 1) % H, (j0 + 1) % W] * fx
    return a * (1 - fy) + b * fy


# --------------------------------------------------------------------------
# Mallas de anillos
# --------------------------------------------------------------------------
def anillos(filas: int, lados: int) -> np.ndarray:
    """Las caras de una rejilla de filas × lados vértices, cerrada en los lados."""
    i, j = np.meshgrid(np.arange(filas - 1), np.arange(lados), indexing="ij")
    a, b = i * lados + j, i * lados + (j + 1) % lados
    return np.stack([a, b, b + lados, a + lados], -1).reshape(-1, 4).astype(np.int32)


def uv_anillos(F, lados: int, u, v) -> np.ndarray:
    """La uv por esquina, sin costura: en la cara que cierra, la columna 0 lleva u = 1."""
    uv = np.column_stack([u, v])[F.ravel()].reshape(-1, 4, 2).copy()
    col = F % lados
    cierra = (col.max(1) == lados - 1) & (col.min(1) == 0)
    uv[..., 0][cierra[:, None] & (col == 0)] += 1.0
    return uv.reshape(-1, 2)


# --------------------------------------------------------------------------
# El tazón y el suelo
# --------------------------------------------------------------------------
def alto_tazon(r):
    q = np.clip((np.asarray(r, float) - R0) / (R1 - R0), 0.0, 1.0)
    return (R1 - R0) * (1 - np.sqrt(1 - q * q))


def fondo(clave: str, lados: int = 256):
    """La parte de la curva que sigue al suelo, la pared y el cierre de arriba: (V, F)."""
    q = np.linspace(math.asin((JUNTA - JUNTA_ATRAS - R0) / (R1 - R0)), math.pi / 2, 24)
    r = list(R0 + (R1 - R0) * np.sin(q))
    z = list((R1 - R0) * (1 - np.cos(q)))
    for a in np.linspace(R1 - R0, CIELO, 16)[1:]:
        r.append(R1)
        z.append(a)
    for a in np.linspace(0, math.pi / 2, 12)[1:]:
        r.append(max(R1 * math.cos(a), 1.0))
        z.append(CIELO + 0.6 * R1 * math.sin(a))
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    r, z = np.array(r)[:, None], np.array(z)[:, None]
    r = r + atras(clave, np.cos(th), np.sin(th))[None] * np.where(z > CIELO, r / R1, 1.0)
    V = np.stack([r * np.cos(th), r * np.sin(th), np.repeat(z, lados, 1)], -1).reshape(-1, 3)
    return V, anillos(len(r), lados)


def _ejes(finos, paso_fino: float, lejos: float, medio=340.0, paso_medio=3.0, cerca=750.0, paso_cerca=10.0, paso_lejos=25.0):
    """Las coordenadas de una rejilla que es fina en el tramo `finos` y cada vez más gruesa afuera."""
    x = [0.0]
    while x[-1] < lejos:
        x.append(x[-1] + (paso_medio if x[-1] < medio else paso_cerca if x[-1] < cerca else paso_lejos))
    x = np.array(x)
    x = np.unique(np.r_[-x, x])
    a, b = finos
    return np.unique(np.round(np.r_[x[(x < a - 1e-6) | (x > b + 1e-6)], np.arange(a, b + 1e-6, paso_fino)], 4))


# Lo que pisa la cuerda de la primera junta, la que se mira de cerca, en todos los cuadros del motor: tres rectángulos (x0, y0,
# x1, y1). En el óvalo de debajo de ese nudo el suelo está en 0 solo ahí, y lo demás se llena a ras de hojas, ramitas y
# terrones (Gabriel, 1 dic: «Acepto tu recomendación»). Van escritos porque Blender no lee la pieza del motor, y las pruebas
# los comparan con la cuerda de cada paso.
PISA = {"cocina": ((-71.2, 33.2, -65.2, 37.6), (-71.2, 41.2, -66.8, 44.8), (-71.2, 49.4, -66.8, 52.8))}


def lejos_de_la_junta(clave, x, y):
    """Como pasto.lejos_de_la_junta, pero la junta que se mira de cerca cuenta solo donde la cuerda toca el suelo."""
    if clave not in PISA:
        return P.lejos_de_la_junta(clave, x, y)
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    d = np.full(x.shape, 1e9)
    for x0, y0, x1, y1 in PISA[clave]:
        ex, ey = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2
        d = np.minimum(d, np.hypot(np.maximum(ex, 0), np.maximum(ey, 0)) + np.minimum(np.maximum(ex, ey), 0))
    for cx, cy, _ in P._bolas(clave)[len(P.CUBRE):]:
        d = np.minimum(d, np.hypot(x - cx, y - cy) - P.RADIO)
    return d


def _parado(o: dict) -> bool:
    return o["tipo"] == "palo" and abs(o["a"][2]) < 1 and abs(o["a"][0] - o["b"][0]) < 1e-6 and abs(o["a"][1] - o["b"][1]) < 1e-6


def lejos_de_todo(clave, objetos, x, y):
    """La distancia, en planta, a lo que se apoya en el suelo: las juntas acostadas, los palos, la pila, la lona y los pies."""
    d = np.minimum(np.full(np.broadcast(x, y).shape, 1e9), lejos_de_la_junta(clave, x, y))
    for a, b, r in P.PALOS.get(clave, ()):
        a, b = np.asarray(a), np.asarray(b)
        u = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / float(np.dot(b - a, b - a)), 0.0, 1.0)
        d = np.minimum(d, np.hypot(x - a[0] - u * (b - a)[0], y - a[1] - u * (b - a)[1]) - r)
    for Q in P.TAPADO.get(clave, ()):
        f = np.full(np.shape(x), -1e9)
        for (ax, ay), (bx, by) in zip(Q, Q[1:] + Q[:1]):
            f = np.maximum(f, -((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.hypot(bx - ax, by - ay))
        d = np.minimum(d, f)
    for o in objetos:
        if o["tipo"] in ("arbol", "poste"):
            d = np.minimum(d, np.hypot(x - o["en"][0], y - o["en"][1]) - o["r"])
        elif _parado(o):
            d = np.minimum(d, np.hypot(x - o["a"][0], y - o["a"][1]) - o["r"])
    return d


SUBE, BAJA = 1.3, 2.2        # d: el relieve de la foto y las ondas anchas del suelo, todo hacia abajo


def relieve(clave, objetos, alto, x, y):
    """La altura del suelo, siempre ≤ 0: 0 a menos de 1,5 d de lo que se apoya, y entero a 9 d."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    m = P.suave(lejos_de_todo(clave, objetos, x, y), 1.5, 9.0) * (1 - P.suave(np.hypot(x, y), 600.0, 850.0))
    a = 0.6 * tomar(alto, x / 250.0, y / 250.0) + 0.4 * tomar(alto, y / 250.0 + 0.43, -x / 250.0 + 0.17)
    return -m * (SUBE * (1 - a) + BAJA * (0.5 + 0.5 * P.ondas(x, y, 77, 0.035, 6)))


FINOS = {"cocina": ((-170.0, 60.0), (-30.0, 125.0), 0.6), "comedor": ((-420.0, -120.0), (-260.0, 120.0), 1.5)}


def suelo(clave, objetos, alto) -> dict:
    """El suelo del lugar: plano con relieve y, desde R0, la curva del tazón. `lejos` dice cuánto es ya la foto tal cual."""
    fx, fy, paso = FINOS[clave]
    hasta = JUNTA + ATRAS.get(clave, (0, 0.0))[1]
    X, Y = _ejes(fx, paso, hasta), _ejes(fy, paso, hasta)
    x, y = np.meshgrid(X, Y, indexing="ij")
    r = np.hypot(x, y) - atras(clave, x, y)
    z = relieve(clave, objetos, alto, x, y) + alto_tazon(r)
    n, m = x.shape
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = i * m + j
    F = np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4)
    r = r.ravel()
    F = F[(r[F] < JUNTA).any(1) & (r[F] < R1 - 1).all(1)]
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    return {"V": V, "F": F.astype(np.int32), "uv": V[:, :2] / 250.0, "lejos": np.clip((r - LEJOS[0]) / (LEJOS[1] - LEJOS[0]), 0, 1)}


# --------------------------------------------------------------------------
# El césped
# --------------------------------------------------------------------------
# Por nivel: hasta qué distancia de la cámara (d), cuántas matas por d², cuántas briznas por mata, cuánto se ensancha la
# brizna y dónde van sus cortes (0, la raíz; 1, la punta).
NIVELES = ((190.0, 0.15, 16, 1.0, (0.0, 0.4, 0.75, 1.0)), (520.0, 0.045, 16, 1.5, (0.0, 0.55, 1.0)), (1300.0, 0.013, 15, 2.6, (0.0, 1.0)))
LARGO, ANCHO = (2.6, 6.5), (0.17, 0.36)   # d: de 2 a 5 cm de largo y de 1,4 a 2,9 mm de ancho
ABRE, CORTA = 1.5, 0.3                    # d: lo que se abre una mata, y la brizna más corta que se dibuja
COLORES = np.array([[70, 98, 34], [92, 118, 46], [58, 84, 32], [124, 122, 62], [150, 130, 88]], float) / 255   # sRGB
DENSA, CERCA_ALFOMBRA = 0.9, 150.0        # matas por d² de más donde el césped va corto, y hasta qué distancia de la cámara
CRECE = 1150.0                            # d: hasta dónde crece, del centro
AL_LADO = 14.0                            # grados: lo que se siembra de más a cada lado de lo que ve una cámara


def lineal(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def estorbos(objetos) -> list:
    """Donde no crece césped: los troncos (con sus raíces), los postes y las patas paradas."""
    out = []
    for o in objetos:
        if o["tipo"] == "arbol":
            out.append((*o["en"], o["r"] * 1.35))
        elif o["tipo"] == "poste":
            out.append((*o["en"], o["r"] + 0.2))
        elif _parado(o):
            out.append((o["a"][0], o["a"][1], o["r"] + 0.3))
    return out


def distancia(miran, x, y) -> np.ndarray:
    """Lo lejos que queda cada punto del suelo de la cámara más cercana de las que lo ven (1e9, si no lo ve ninguna): lo que
    cae en su ancho, con AL_LADO de más, o debajo de ella."""
    d = np.full(len(x), 1e9, np.float32)
    for cx, cy, cz, az, medio in miran:
        vx, vy = x - cx, y - cy
        h = np.hypot(vx, vy)
        a = np.abs((np.degrees(np.arctan2(vy, vx)) - az + 180.0) % 360.0 - 180.0)
        ve = (a < medio + AL_LADO) | (h < 1.5 * cz)
        d[ve] = np.minimum(d[ve], np.hypot(h[ve], cz))
    return d


def matas(clave, miran, excluir, semilla: int = 431) -> list:
    """El pie, el tamaño y el nivel de cada mata: más tupidas cerca de las cámaras, en manchas, y con las reglas de
    nudos/pasto.py: ninguna en lo que se apoya, y ninguna más alta que `limite`. Todo el azar se saca antes de apartar
    ninguna."""
    cam = np.asarray(miran, float)
    lejos = float(np.hypot(cam[:, 0], cam[:, 1]).max())
    tope = CRECE + float(atras(clave, cam[:, 0], cam[:, 1]).max())
    partes, desde = [], 0.0
    for nivel, (hasta, dens, nb, ancho, cortes) in enumerate(NIVELES):
        rng = np.random.default_rng((semilla, 7, nivel))
        R = min(tope, lejos + hasta)
        n = int(dens * math.pi * R ** 2)
        r, t = R * np.sqrt(rng.uniform(0, 1, n)), rng.uniform(0, 2 * math.pi, n)
        azar, tam = rng.uniform(0, 1, n), rng.uniform(0.55, 1.0, n)
        x, y = r * np.cos(t), r * np.sin(t)
        d = distancia(miran, x, y)
        ok = (d >= desde) & (d < hasta) & (r - atras(clave, x, y) < CRECE)
        x, y, azar, tam = x[ok], y[ok], azar[ok], tam[ok]
        manchas = 0.45 + 0.55 * P.suave(P.ondas(x, y, 11, 0.03, 6), -0.6, 0.5)
        seca = P.suave(P.ondas(x, y, 29, 0.02, 6), 0.1, 0.8)
        ok = (azar < manchas * (1 - 0.45 * seca)) & P.libres(x, y, excluir) & ~P.tapado(clave, x, y)
        x, y, tam, seca = x[ok], y[ok], tam[ok], seca[ok]
        # En las manchas tupidas, más altas.
        tam = tam * (0.75 + 0.5 * P.suave(P.ondas(x, y, 53, 0.05, 6), -0.5, 0.8))
        # Las que pueden tapar un nudo: ahí se acorta cada brizna (`briznas`).
        ojo = P.limite(clave, x, y, np.full(len(x), LARGO[1]), np.full(len(x), ABRE * 2.2 + LARGO[1])) < 1.0
        partes.append((nivel, x, y, tam, seca, ojo))
        desde = hasta
    return partes + [p for p in [_alfombra(clave, miran, excluir, semilla)] if len(p[1])]


def _alfombra(clave, miran, excluir, semilla: int):
    """Donde las reglas casi no dejan crecer el césped (delante de las juntas acostadas), más matas, finas y cortas: un
    césped pisado."""
    rng = np.random.default_rng((semilla, 9))
    cam = np.asarray(miran, float)
    a, b = cam[:, :2].min(0) - CERCA_ALFOMBRA, cam[:, :2].max(0) + CERCA_ALFOMBRA
    n = int(DENSA * np.prod(b - a)) if clave in P.ACOSTADAS else 0
    x, y, azar, tam = rng.uniform(a[0], b[0], n), rng.uniform(a[1], b[1], n), rng.uniform(0, 1, n), rng.uniform(0.4, 0.8, n)
    ok = (distancia(miran, x, y) < CERCA_ALFOMBRA) & (P.lejos_de_la_junta(clave, x, y) < 60.0)
    x, y, azar, tam = x[ok], y[ok], azar[ok], tam[ok]
    ok = P.libres(x, y, excluir) & ~P.tapado(clave, x, y, 0.4) & (P.limite(clave, x, y, np.ones(len(x)), np.full(len(x), 0.95)) < 3.2)
    ok &= azar < 0.35 + 0.65 * P.suave(P.ondas(x, y, 61, 0.06, 6), -0.7, 0.4)
    return 0, x[ok], y[ok], tam[ok], P.suave(P.ondas(x[ok], y[ok], 29, 0.02, 6), 0.1, 0.8), np.ones(int(ok.sum()), bool)


def briznas(clave, partes, alto_en, semilla: int = 431):
    """Los vértices, los triángulos y el color de cada brizna, por nivel."""
    for nivel, x, y, tam, seca, ojo in partes:
        _, _, nb, ens, cortes = NIVELES[nivel]
        rng = np.random.default_rng((semilla, 8, nivel))
        n = len(x) * nb
        if not n:
            continue
        mx, my, mt, ms = np.repeat(x, nb), np.repeat(y, nb), np.repeat(tam, nb), np.repeat(seca, nb)
        fi = rng.uniform(0, 2 * math.pi, n)
        ro = ABRE * np.abs(rng.normal(0, 0.7, n)).clip(0, 2.2) * np.sqrt(mt)
        bx, by = mx + ro * np.cos(fi), my + ro * np.sin(fi)
        sale = fi + rng.normal(0, 0.7, n)
        L = mt * rng.uniform(*LARGO, n)
        # Cerca de los nudos, cada brizna crece hasta donde no los tapa: ahí el césped es una alfombra corta. La altura que
        # deja `limite` es sobre z = 0: lo que el suelo está hundido se le suma.
        m = np.repeat(ojo, nb)
        z0 = alto_en(bx, by)
        for q in np.array_split(np.flatnonzero(m), max(1, int(m.sum() // 40000))):
            L[q] = np.minimum(L[q], P.limite(clave, bx[q], by[q], np.ones(len(q)), np.full(len(q), 0.95)) + 0.9 * np.maximum(-z0[q], 0.0))
        L = np.where(m & P.tapado(clave, bx, by, 0.3), 0.0, L)
        # Hacia donde ya no deja crecer, cada vez menos briznas: el borde no se corta de golpe.
        vive = (L > CORTA) & (~m | (rng.uniform(0, 1, n) < 0.15 + 0.85 * P.suave(L, 0.3, 1.8)))
        w = ens * rng.uniform(*ANCHO, n) * np.sqrt(mt.clip(0.3, 1.0)) * np.sqrt((L / 2.5).clip(0.35, 1.0)) / 2
        b0, k = rng.uniform(0.05, 0.55, n), rng.uniform(0.2, 1.15, n)
        cara = sale + math.pi / 2 + rng.normal(0, 0.5, n)
        # La brizna: sube inclinada b0 y se dobla k hasta la punta (12 pasos de integración).
        t = np.linspace(0, 1, 13)
        ang = b0[:, None] + k[:, None] * t[None, :] ** 2
        dr, dz = np.sin(ang), np.cos(ang)
        r = np.concatenate([np.zeros((n, 1)), np.cumsum((dr[:, 1:] + dr[:, :-1]) / 2, 1)], 1) / 12 * L[:, None]
        z = np.concatenate([np.zeros((n, 1)), np.cumsum((dz[:, 1:] + dz[:, :-1]) / 2, 1)], 1) / 12 * L[:, None]
        base = lineal(COLORES)[np.where(rng.uniform(0, 1, n) < 0.10 + 0.45 * ms, rng.integers(3, 5, n), rng.integers(0, 3, n))]
        base = base * rng.uniform(0.75, 1.25, n)[:, None]
        V, tono = [], []
        for c in cortes:
            q = int(round(c * 12))
            px, py, pz = bx + r[:, q] * np.cos(sale), by + r[:, q] * np.sin(sale), z0 - 0.15 + z[:, q]
            luz = 0.45 + 0.75 * c
            if c >= 1.0:
                V.append(np.stack([px, py, pz], -1)[:, None])
                tono.append((base * luz)[:, None])
            else:
                a = w * (1.0 if c == 0 else 1.0 - 0.45 * c)
                ex, ey = a * np.cos(cara), a * np.sin(cara)
                V.append(np.stack([np.stack([px - ex, py - ey, pz], -1), np.stack([px + ex, py + ey, pz], -1)], 1))
                tono.append(np.repeat((base * luz)[:, None], 2, 1))
        V, tono = np.concatenate(V, 1)[vive], np.concatenate(tono, 1)[vive]
        n, nv, pares = int(vive.sum()), V.shape[1], len(cortes) - 1
        f = [t_ for s in range(pares - 1) for t_ in ((2 * s, 2 * s + 1, 2 * s + 3), (2 * s, 2 * s + 3, 2 * s + 2))] + [(nv - 3, nv - 2, nv - 1)]
        F = (np.arange(n)[:, None, None] * nv + np.array(f)[None]).reshape(-1, 3)
        yield nivel, V.reshape(-1, 3).astype(np.float32), F.astype(np.int32), tono.reshape(-1, 3).astype(np.float32)


def en_celdas(V, F, tono, lado: float = 160.0):
    """La malla del césped, partida en celdas: cada una es un objeto, y la tarjeta salta las que no se ven."""
    c = np.floor(V[F[:, 0], :2] / lado).astype(int)
    _, ig = np.unique(c, axis=0, return_inverse=True)
    ig = ig.ravel()
    orden = np.argsort(ig, kind="stable")
    for q in np.split(orden, np.flatnonzero(np.diff(ig[orden])) + 1):
        usa, inv = np.unique(F[q], return_inverse=True)
        yield V[usa], inv.reshape(F[q].shape).astype(np.int32), tono[usa]


def cesped(clave, objetos, alto):
    """El césped de un lugar, por celdas: (nivel, V, F, tono)."""
    partes = matas(clave, MIRAN[clave], estorbos(objetos))
    for nivel, V, F, tono in briznas(clave, partes, lambda x, y: relieve(clave, objetos, alto, x, y)):
        for v, f, t in en_celdas(V, F, tono):
            yield nivel, v, f, t


# --------------------------------------------------------------------------
# Lo caído, las plantas y los arbustos
# --------------------------------------------------------------------------
def sitios(clave, objetos, excluir, n: int, R: float, rng, alto: float, alcance: float, dens_arbol: float = 0.0):
    """Puntos del lugar donde cabe algo de `alto` y `alcance` d sin tapar ningún nudo, sin atravesar lo que hay y sin quedar
    pegado a una cámara."""
    x, y = P.disco(n, R, rng)
    p = 0.2 + 0.8 * P.suave(P.ondas(x, y, 61, 0.02), -0.2, 0.7)
    for o in objetos:
        if o["tipo"] == "arbol":
            p = np.maximum(p, dens_arbol * np.exp(-((np.hypot(x - o["en"][0], y - o["en"][1]) - o["r"]) / 45.0) ** 2))
    ok = (rng.uniform(0, 1, n) < p) & P.libres(x, y, excluir, 1.0 + 0.3 * alcance) & ~P.tapado(clave, x, y, 2.0 + 0.5 * alcance)
    ok &= P.limite(clave, x, y, np.full(n, float(alto)), np.full(n, float(alcance))) >= 1.0
    ok &= P.lejos_de_la_junta(clave, x, y) > 8.0 + 0.6 * alcance
    for c in MIRAN[clave]:
        ok &= np.hypot(x - c[0], y - c[1]) > 25.0 + alcance
    return x[ok], y[ok]


def regados(n_plantillas: int, x, y, z, tam, rng, inclina: float = 0.05) -> dict:
    """Las copias, una por punto, como las pone Blender."""
    n = len(x)
    giro = np.column_stack([rng.uniform(-inclina, inclina, n), rng.uniform(-inclina, inclina, n), rng.uniform(0, 2 * math.pi, n)])
    return {"pos": np.column_stack([x, y, z]).astype(np.float32), "giro": giro.astype(np.float32),
            "tam": np.asarray(tam, np.float32), "cual": rng.integers(0, n_plantillas, n).astype(np.int32)}


# Arbustos de media distancia: (cuál, ángulo en grados, distancia del centro en d, escala, giro). Nunca detrás de una cuerda,
# en ningún cuadro del video ni del reel: el que iba a −12° en el comedor quedaba detrás del firme y de la cumbrera. En la
# cocina, todos quedaban detrás de una junta o de una eslinga.
ARBUSTOS = {"comedor": ((1, 8.0, 1080.0, 1.0, 75.0), (2, 28.0, 1040.0, 1.1, 20.0)), "cocina": ()}


# --------------------------------------------------------------------------
# El óvalo de debajo del nudo acostado
# --------------------------------------------------------------------------
RAS = -0.03                  # d: nada de lo que llena el óvalo sube de ahí, así que no puede tapar nada


def relleno(clave, objetos, alto, hojas: tuple | None = None) -> dict:
    """Lo que llena el óvalo de debajo de la primera junta: terrones de 1 a 2 mm (más grandes parecían piedras), ramitas y,
    si se dan las de la foto (V, F, uv, cortes), hojas, todo por debajo de RAS: {nombre: {V, F, tono | uv}}."""
    if clave not in PISA:
        return {}
    cx, cy, _ = P.ACOSTADAS[clave][0]
    x0, x1, y0, y1 = cx - 43.0, cx + 43.0, cy - 45.0, cy + 41.0
    rng = np.random.default_rng((431, 71))
    suelo_ = lambda x, y: relieve(clave, objetos, alto, x, y)     # noqa: E731

    def lugares(dens, minimo, libre):
        n = int(dens * (x1 - x0) * (y1 - y0))
        x, y, azar = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n), rng.uniform(0, 1, n)
        z, d = suelo_(x, y), P.lejos_de_la_junta(clave, x, y)
        ok = (z < -minimo) & (d < 9.0) & (lejos_de_todo(clave, objetos, x, y) > libre) & ~P.tapado(clave, x, y, 0.3)
        ok &= azar < 1 - P.suave(d, 2.0, 9.0)
        return x[ok], y[ok], z[ok]

    out = {}
    # Terrones: 12 vértices y 20 caras, medio enterrados.
    t = (1 + 5 ** 0.5) / 2
    Vi = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
                   (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    Vi /= np.linalg.norm(Vi[0])
    Ci = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
                   (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    x, y, z = lugares(5.0, 0.12, 0.6)
    r = 0.05 + 0.16 * rng.beta(1.2, 3.5, len(x))
    V = Vi[None] * (1 + rng.normal(0, 0.12, (len(x), 12)))[..., None] * (r[:, None] * rng.uniform(0.6, 1.4, (len(x), 3)))[:, None]
    a = rng.uniform(0, 2 * math.pi, len(x))[:, None]
    V = np.stack([np.cos(a) * V[..., 0] - np.sin(a) * V[..., 1], np.sin(a) * V[..., 0] + np.cos(a) * V[..., 1], V[..., 2]], -1)
    V += np.stack([x, y, z + 0.15 * r], -1)[:, None]
    out["terrones"] = {"V": V.reshape(-1, 3), "F": (np.arange(len(x))[:, None, None] * 12 + Ci[None]).reshape(-1, 3),
                       "tono": np.repeat(rng.uniform(0.35, 1.5, len(x)), 12)}
    # Ramitas: prismas de seis lados, torcidos. Una rama no se dobla: va apoyada en lo más alto del suelo debajo de ella.
    x, y, z = lugares(0.16, 0.25, 1.0)
    n, m = 9, 6
    L, rr, a = (rng.uniform(*q, len(x))[:, None] for q in ((2.0, 6.0), (0.05, 0.13), (0, 2 * math.pi)))
    t = np.linspace(-0.5, 0.5, n)
    px = x[:, None] + L * t * np.cos(a) + 0.25 * np.sin(6 * t + a) * np.sin(a)
    py = y[:, None] + L * t * np.sin(a) - 0.25 * np.sin(6 * t + a) * np.cos(a)
    pz = suelo_(px, py)
    pz = pz.max(1, keepdims=True) * 0.6 + pz * 0.4 + rr * 0.6
    f, gr = np.arange(m) * 2 * math.pi / m, (rr * (1 - 0.5 * np.abs(t)))[..., None]
    V = np.stack([px[..., None] - gr * np.cos(f) * np.sin(a)[..., None], py[..., None] + gr * np.cos(f) * np.cos(a)[..., None],
                  pz[..., None] + gr * np.sin(f)], -1)
    Q = anillos(n, m)
    T = np.vstack([Q[:, (0, 1, 2)], Q[:, (0, 2, 3)]])
    out["ramitas"] = {"V": V.reshape(-1, 3), "F": (np.arange(len(x))[:, None, None] * n * m + T[None]).reshape(-1, 3),
                      "tono": np.repeat(rng.uniform(0.6, 1.3, len(x)), n * m)}
    if hojas is not None:
        # Hojas de 3 a 5 cm, aplastadas sobre el suelo.
        hV, hF, huv, cortes = hojas
        VV, CC, UU, nv = [], [], [], 0
        for X, Y, _ in zip(*lugares(0.34, 0.14, 1.6)):
            v0, v1, f0, f1 = cortes[rng.integers(0, len(cortes))]
            e, g = rng.uniform(0.28, 0.48), rng.uniform(0, 2 * math.pi)
            v = hV[v0:v1] * [e, e, 0.35 * e]
            w = np.column_stack([math.cos(g) * v[:, 0] - math.sin(g) * v[:, 1] + X, math.sin(g) * v[:, 0] + math.cos(g) * v[:, 1] + Y])
            VV.append(np.column_stack([w, suelo_(w[:, 0], w[:, 1]) + 0.05 + v[:, 2]]))
            CC.append(hF[f0:f1] + nv)
            UU.append(huv[v0:v1])
            nv += v1 - v0
        out["hojas"] = {"V": np.vstack(VV), "F": np.vstack(CC), "uv": np.vstack(UU)}
    for d in out.values():
        d["V"][:, 2] = np.minimum(d["V"][:, 2], RAS)
    return out


# --------------------------------------------------------------------------
# Los troncos
# --------------------------------------------------------------------------
CORTEZA_LADO = 227.5         # d: el cuadro de bark_bluegum mide 1,82 m
SUBE_CORTEZA = (0.26, 0.16)  # qué parte de la foto queda a la altura de los nudos: la de las placas, en los dos lugares
HONDO_TRONCO, HONDO_CUERDA = 0.9, 0.4   # d: 7 mm, lo que se hunde la corteza entre las crestas, y 3 mm donde va la cuerda
LIBRE = 45.0                 # d: hasta aquí llegan las raíces; más arriba nada pasa del radio del motor


def dos_lugares(th, z, semilla: int):
    """Cuánto pesa el segundo lugar de la foto. Cada lugar tiene su costura en un ángulo distinto (0 y π), y ahí no pesa: con
    la foto a su medida, la vuelta no es un número entero de cuadros."""
    r = np.random.default_rng(semilla)
    n = np.zeros(np.broadcast(th, z).shape)
    for k in (1, 2, 3):
        p, q = r.uniform(0, 2 * math.pi, 2)
        n = n + np.sin(k * th + p + 0.05 * z * k) * np.sin(0.04 * z + q) / 3
    return P.suave(np.cos(th) + 0.5 * n, -0.35, 0.35)


def de_la_foto(h, th, z, r: float, lado: float, mez, sube):
    """El mapa en la vuelta de radio r, a su medida (`lado` d por cuadro): lo mismo que hace el material con su color."""
    u, k = th / (2 * math.pi), 2 * math.pi * r / lado
    return (1 - mez) * tomar(h, u * k, z / lado + sube[0]) + mez * tomar(h, (u + 0.5) % 1.0 * k + 0.37, z / lado + sube[1])


def _filas_tronco(zn: float):
    if zn > 0:
        return np.concatenate([np.arange(-6, 40, 0.7), np.arange(40, zn - 45, 1.6), np.arange(zn - 45, zn + 45, 0.28), np.arange(zn + 45, 420, 2.0),
                               np.arange(420, 700, 8.0), np.arange(700, 1501, 20.0)])
    return np.concatenate([np.arange(-6, 40, 0.7), np.arange(40, 60, 1.6), np.arange(60, 118, 0.4), np.arange(118, 420, 2.0), np.arange(420, 700, 8.0),
                           np.arange(700, 1501, 20.0)])


def tronco(o: dict, corteza, fina, lados: int = 560) -> dict:
    """El tronco de un árbol con la corteza hundida entre las crestas, más raíces al pie (por debajo de LIBRE, donde no llega
    ninguna cuerda) y el zócalo oscuro: V, F, uv, `mez` y `zocalo` y, por fila, el radio del motor y el suyo."""
    from .utileria import Tronco, angulo
    T = Tronco(o)
    rng = np.random.default_rng(T.sem + 900)
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    zs = _filas_tronco(o.get("nudo", 0.0))
    raiz = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.35, 0.85), rng.uniform(0.13, 0.26), rng.uniform(6.0, 11.0)) for _ in range(int(rng.integers(6, 10)))]
    V, motor = np.empty((len(zs), lados, 3)), np.empty((len(zs), lados))
    for i, z in enumerate(zs):
        ex, ey = T.eje(z)
        motor[i] = T.radio(th, z)
        V[i] = np.column_stack([np.full(lados, ex), np.full(lados, ey), np.full(lados, z)])
    TH, Z = np.meshgrid(th, zs)
    mez = dos_lugares(TH, Z, T.sem)
    extra = np.zeros_like(TH)
    for a, s, ancho, h in raiz:
        extra += s * np.exp(-(angulo(TH, a) / (ancho * (1 + np.maximum(Z, 0) / 60))) ** 2) * np.exp(-np.maximum(Z, 0) / h)
    extra *= 1 - P.suave(Z, LIBRE - 20.0, LIBRE)
    sube = min(0.42 * T.zn, 100.0) if T.zn > 0 else 52.0
    borde = sum(np.sin(q * TH + rng.uniform(0, 6.28)) / q for q in (1, 2, 3, 5, 8)) * 6.0
    zoc = 1 - P.suave(Z - borde, sube - 8.0, sube + 8.0)
    h = de_la_foto(corteza, TH, Z, T.r0, CORTEZA_LADO, mez, SUBE_CORTEZA)
    # Donde va la cuerda, la corteza es más pareja: crestas cada centímetro, para que no parezca que flota.
    toca = 1 - P.suave(np.abs(Z - T.zn), T.franja, T.franja + 14.0) if T.zn > 0 else 1 - P.suave(np.abs(Z - 87.0), 6.0, 16.0)
    R = motor * (1 + extra) - (1 - toca) * HONDO_TRONCO * (1 + 0.8 * zoc) * h - toca * HONDO_CUERDA * de_la_foto(fina, TH, Z, T.r0, CORTEZA_LADO, mez, SUBE_CORTEZA)
    V[..., 0] += R * np.cos(TH)
    V[..., 1] += R * np.sin(TH)
    F = anillos(len(zs), lados)
    return {"V": V.reshape(-1, 3), "F": F, "uv": uv_anillos(F, lados, (TH / (2 * math.pi)).ravel(), (Z / (2 * math.pi * T.r0)).ravel()),
            "mez": mez.ravel(), "zocalo": zoc.ravel(), "motor": motor, "R": R, "Z": zs}


# --------------------------------------------------------------------------
# Los palos
# --------------------------------------------------------------------------
ESCANEO = "texturas/megascans/{}-liso.npz"   # los dos escaneados, desenrollados y sin grietas: el mapa de alturas y sus fotos
ESCANEOS = ("vara", "pino")
SUBE_SAUCE, BAJO_TIERRA = (0.0, 0.61), 3.0   # dónde se toma la corteza de sauce, y lo que entra un poste en la tierra (d)
SIN_GRIETAS = 0.9                        # lo más hundido que puede estar un palo, en partes de su radio: más sería una grieta


def escaneo(carpeta, cual: str) -> dict:
    """Un palo desenrollado: la altura de su superficie (a lo largo × alrededor, en partes del radio), su largo y su radio."""
    with np.load(Path(carpeta) / ESCANEO.format(cual)) as z:
        return {"H": z["H"].astype(float), "largo": float(z["largo"]), "rad": float(z["rad"])}


def palo(o: dict, m: dict, semilla: int, fino: bool = True) -> dict:
    """Un palo de a a b, en sus coordenadas (el eje, z; la base en 0), con el escaneado `m`: un pedazo de su largo (los que no
    alcanzan, con otro en espejo) y las dos puntas aserradas, con la médula corrida del centro. Nunca pasa del radio del
    motor. `punta` es 1 en las puntas, que llevan su propio material."""
    r = float(o["r"])
    L = float(np.linalg.norm(np.subtract(o["b"], o["a"])))
    rng = np.random.default_rng((431, 51, semilla))
    esc = r / m["rad"]
    n = max(1, math.ceil(L / (m["largo"] * esc)))
    largo = L / esc / n
    s0 = rng.uniform(0.0, m["largo"] - largo)
    lados, paso = (120, 0.4) if fino else (40, 2.0)
    z = np.unique(np.r_[np.linspace(0, 0.5, 6), np.linspace(0.5, L - 0.5, max(3, int(L / paso))), np.linspace(L - 0.5, L, 6), np.arange(n + 1) * L / n].round(6))
    k = np.minimum((z / L * n + 1e-9).astype(int), n - 1)
    f = z / L * n - k
    s = s0 + np.where(k % 2 == 0, f, 1 - f) * largo
    th = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    h = _al_largo(m["H"], s / m["largo"], th / (2 * math.pi)).clip(0, 1)
    R = r * (1 - 0.9 * (1 - h))
    R = np.minimum(R - 0.17 * np.clip(1 - np.minimum(z, L - z) / 0.5, 0, 1)[:, None] ** 2, r)
    gira = rng.uniform(0, 2 * math.pi)
    V = [np.stack([R * np.cos(th + gira), R * np.sin(th + gira), np.repeat(z[:, None], lados, 1)], -1).reshape(-1, 3)]
    Q = anillos(len(z), lados)
    F, uv = [Q], [uv_anillos(Q, lados, np.tile(th / (2 * math.pi), len(z)), np.repeat(s / m["largo"], lados))]
    return {**_con_puntas(V, F, uv, len(z), lados, L, r, rng), "R": R, "r": r, "hundido": float(h.min())}


def _con_puntas(V: list, F: list, uv: list, filas: int, lados: int, L: float, r: float, rng) -> dict:
    """La malla de un palo con sus dos puntas: anillos del borde del costado a la médula, con su uv de plano."""
    q = np.r_[np.linspace(1.0, 0.1, 14), 0.02][:, None, None]
    for fila, zz in ((0, 0.0), (filas - 1, L)):
        med = r * 0.16 * np.array([math.cos(rng.uniform(0, 6.28)), math.sin(rng.uniform(0, 6.28))])
        borde = V[0][fila * lados:(fila + 1) * lados, :2]
        xy = (med + q * (borde[None] - med)).reshape(-1, 2)
        Fp = anillos(len(q), lados) + sum(map(len, V))
        Fp = Fp if zz else Fp[:, ::-1]
        V.append(np.column_stack([xy, np.full(len(xy), zz)]))
        uv.append((xy[Fp.ravel() - Fp.min()] - med) / (2 * r))
        F.append(Fp)
    return {"V": np.vstack(V), "F": np.vstack(F), "uv": np.vstack(uv), "punta": np.r_[np.zeros(len(F[0]), np.int32), np.ones(len(F[1]) + len(F[2]), np.int32)]}


SAUCE_LADO, HONDO_SAUCE = 275.0, 0.3     # d: el cuadro de bark_willow_02 mide 2,2 m, y lo que se hunde entre las crestas


def poste(o: dict, sauce, semilla: int, paso: float = 0.45, lados: int = 180) -> dict:
    """Un poste clavado, con la corteza de sauce hundida entre las crestas y sus dos puntas (Gabriel, 1 dic: «Sí, la de
    sauce»): como un palo, en sus coordenadas, y sin pasar del radio del motor. `mez` es cuánto pesa el segundo lugar de la
    foto."""
    r, L = float(o["r"]), float(o["alto"]) + BAJO_TIERRA
    rng = np.random.default_rng((431, 21, semilla))
    z = np.unique(np.r_[np.linspace(0, 0.5, 6), np.linspace(0.5, L - 0.5, max(3, int(L / paso))), np.linspace(L - 0.5, L, 6)])
    TH, Z = np.meshgrid(np.linspace(0, 2 * math.pi, lados, endpoint=False), z)
    mez = dos_lugares(TH, Z, semilla + 3)
    zf = Z + 41.0 * (semilla % 97)
    baja = HONDO_SAUCE * de_la_foto(sauce, TH, zf, r, SAUCE_LADO, mez, SUBE_SAUCE)
    for k in (1, 2, 3):          # lo disparejo, hacia adentro
        a, b = rng.uniform(0, 2 * math.pi, 2)
        baja = baja + 0.03 * r * (0.5 + 0.5 * np.sin(k * TH + a + 0.9 * np.sin(Z * 0.05 + b))) / k
    canto = 0.16 * np.clip(1 - np.minimum(Z, L - Z) / 0.4, 0, 1) ** 2 * (0.7 + 0.3 * np.sin(3 * TH + semilla))
    Rr = r - np.minimum(baja, 0.32 * r) - canto
    V = [np.stack([Rr * np.cos(TH), Rr * np.sin(TH), Z], -1).reshape(-1, 3)]
    Q = anillos(len(z), lados)
    d = _con_puntas(V, [Q], [uv_anillos(Q, lados, (TH / (2 * math.pi)).ravel(), (zf / (2 * math.pi * r)).ravel())], len(z), lados, L, r, rng)
    return {**d, "mez": np.r_[mez.ravel(), np.zeros(len(d["V"]) - mez.size)], "R": Rr, "r": r}


def _al_largo(H, s, u):
    """El mapa de un palo desenrollado en las alturas s (de 0 a 1, sin dar la vuelta) por los ángulos u (de 0 a 1, en vuelta)."""
    n, m = H.shape
    fi = np.clip(np.asarray(s) * n - 0.5, 0, n - 1)
    i = np.minimum(fi.astype(int), n - 2)
    a = (fi - i)[:, None]
    co = np.asarray(u) * m
    j = co.astype(int) % m
    b = co - np.floor(co)
    f = lambda i_: H[i_][:, j] * (1 - b) + H[i_][:, (j + 1) % m] * b     # noqa: E731
    return f(i) * (1 - a) + f(i + 1) * a


# --------------------------------------------------------------------------
# El lente
# --------------------------------------------------------------------------
NITIDO, ANCHO_4K = 200.0, 2160           # d: lo que queda a 1,6 m del foco se desenfoca a lo más 1 px de 4K


def abertura(foco: float, fov: float, f: float = 11.0, mayor: float = 2.8) -> float:
    """La abertura para una distancia de foco (d): la de siempre de cerca y, de lejos, donde casi todo queda nítido, más
    grande, hasta `mayor`: lo que está a NITIDO del foco se desenfoca a lo más 1 px de 4K. Cambia poco a poco con el foco."""
    lente = 12.0 / math.tan(math.radians(fov) / 2)       # mm: el sensor de Blender, de 24 mm de alto
    a, b = foco * 8.0, (foco + NITIDO) * 8.0
    px = lente ** 2 / f * (b - a) / (b * max(a - lente, 1.0)) / 24.0 * ANCHO_4K
    return float(min(max(f * px, mayor), f))
