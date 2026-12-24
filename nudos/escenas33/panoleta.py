"""«En la práctica» de la cabeza de turco: el anillo de la pañoleta, en la entrada de la tienda (`anillo-de-panoleta`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`): la pañoleta torcida, colgada de una percha en el gancho del palo
de la entrada como iría en el cuello, con las dos puntas por dentro del anillo; el anillo quieto; y el anillo que sube por los dos
brazos, se suelta y ahí se queda. El nudo ya está hecho y no se ata: la escena no usa ningún atado (`escenas33.SIN_ATADO`).

- **El anillo** es el del último paso de la ficha (`nudos/anillo.py`), a escala de su cordón: de 4 mm, con 2,8 cm de hueco
  (Gabriel, 30 nov: «La 1»). Es la cuerda de la escena (`X`), que sube sin deformarse.
- **La pañoleta** va torcida (Gabriel, 24 dic: «se sostiene cada punta y se gira la punta sobre si misma hasta que quede solo un
  pedazo»). La tela se enrolla desde su orilla larga y atrás queda un triángulo (`ATRAS`). Hacia las puntas hay menos tela que
  enrollar: la orilla inclinada, con su ribete, da la vuelta a cada brazo, en espejo. La malla sigue esa orilla, con su escalón y los
  surcos de la torcedura, y la uv dice qué parte de la tela se ve. Sus medidas son las del escaneo de la del grupo; el largo, 110 cm,
  es el de una pañoleta juvenil corriente.
- **No va con el motor** (Gabriel, 23 dic: la pañoleta, quieta). El rollo sigue una línea que cambia con la altura del anillo: la
  percha, los dos brazos que bajan en V y las dos puntas. El triángulo es una tela que cae con su peso, cosida al rollo, con el anillo
  abajo y con el anillo arriba; en medio, va de una a la otra.
- **El anillo aprieta** los dos brazos donde está (`apretada`): juntos son más anchos que su hueco, y en él cada uno es media luna,
  con la misma tela que afuera. Donde él ya pasó, se abren otra vez en `ABRE` s. Arriba los brazos son más gruesos: ahí llenan el
  hueco, y el anillo se queda.
- **El lugar:** el anillo sube hasta 30 d por debajo de la percha, a la altura del foco del nudo en la tienda, y apartado del palo para
  que el triángulo cuelgue entre los dos. Todo va a la altura en que las hojas enrolladas de la puerta le dejan lugar. La linterna
  cuelga en ese mismo sitio, así que en esta escena no va (`dibujo.SIN`).
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "anillo-de-panoleta"
ESCALA = 0.5             # el cordón del anillo, de 4 mm, en las cuerdas de 8 mm del lugar
ABAJO, ARRIBA = 91.5, 102.5   # d: la altura del anillo al empezar y donde se queda (30 d bajo la percha, el foco del nudo)
QUIETO, SUBE, QUEDA = 0.5, 1.3, 1.0   # s: antes de subir; lo que tarda en subir (9 cm); y ahí se queda
GIRO = -49.0             # grados: el anillo alrededor de su eje, con sus dos puntas del lado del palo

# La tela, extendida: `a` va a lo largo de su orilla larga, desde el medio, y `y`, de esa orilla hacia la punta de atrás.
ATRAS = 18.75            # d: el pedazo que queda sin enrollar, 15 cm. Con 12.5 (10 cm) es la «B» de la lámina: no cambia nada más
ESQUINA = 0.2            # y lo que el rollo toma de más en las dos esquinas de ese pedazo, de su alto: si no, cuelgan como dos tiras
ANCHO, ALTO = 137.5, 50.7   # d: 110 cm, y el alto que da la punta del escaneo (107°)
RIBETE = 3.0             # d: el ancho del ribete, en los dos lados cortos (escaneo)
CUADRO = ((0.0, 3.73), (7.85, 9.51), (0.0, 17.2), (-7.85, 9.51))   # d: el cuadro blanco, desde la punta: a lo largo y hacia la orilla

# Torcida.
GRUESO, TELA, CEDE = 1.52, 32.0, 0.25   # el radio (d) con TELA d de tela enrollada, y cómo adelgaza con menos
DE_MAS = 1.1             # las vueltas que cada punta gira de más sobre el medio, hasta donde se queda el anillo
SURCOS = ((2.15, 0.42, 0.085), (4.25, 0.48, 0.10), (5.4, 0.25, 0.05))   # a qué ángulo de la orilla va cada uno, su ancho y su hondo
ORILLA = 0.24            # d: el escalón de la orilla, con su ribete doblado
SUELTA = 0.10            # lo que se abre la tela debajo del anillo, sobre su radio
ABREN = 7.0              # grados: lo que se separa cada punta debajo del anillo
FILAS, LADOS = 0.3, 84   # d entre dos filas de la malla, y sus lados

# El anillo que aprieta.
HOLGURA = 0.03           # d: entre la tela y lo que toca
AFLOJA = 3.0             # d: lo que tarda la tela en abrirse a cada lado del anillo
ABRE = 0.25              # s: y en volver a su grueso donde el anillo ya pasó
JUNTA = 0.08             # la tela que el anillo va juntando delante de él mientras sube, sobre su radio

# La percha, en el gancho del palo.
SEPARA = 5.6             # d: del palo a la pañoleta
PERCHA_ALTO = 132.5      # d: 1,06 m; ahí se apoya la tela. A 1,3 m, lo aprobado para ese gancho (`tasks/t/t22c.md`), la percha y los
#                          brazos atravesaban las hojas enrolladas de la puerta (la gestora, 24 dic; falta Gabriel)
PERCHA, FLECHA, MADERA = 14.5, 3.6, 1.35   # d: la mitad de su ancho, lo que baja en las puntas y su radio, con la holgura
ALAMBRE = 0.3            # d: el radio del alambre del gancho, el de los del tendedero
CUELGA = 10.5            # d: el gancho del palo, sobre la percha

# El triángulo: su rejilla, los pasos que cae, las vueltas de sus resortes y cuántas veces más fina es la que se dibuja.
REJILLA, PASOS, VUELTAS, FINA = 28, (700, 300), 14, 4
PESO, DOBLEZ = 0.010, (0.03, 0.008)   # d por paso²; y lo que resiste el doblez, a dos y a cuatro cuadros


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def alto_en(a):
    """Lo que mide la tela de su orilla larga a la inclinada, a `a` d de su medio."""
    return ALTO * (1.0 - np.abs(a) / (ANCHO / 2))


def hasta_el_triangulo() -> float:
    """Hasta dónde llega el triángulo a cada lado del medio (d)."""
    return ANCHO / 2 * ATRAS / ALTO * (1 - ESQUINA)


def enrollada(a):
    """Cuánta de esa tela lleva el rollo: en el medio, toda menos el triángulo."""
    esquina = ESQUINA * ATRAS * P.suave((np.abs(a) / hasta_el_triangulo() - 0.4) / 0.6)
    return np.minimum(alto_en(a), ALTO - ATRAS + esquina)


def una_vuelta(t):
    """El radio que da una sola vuelta de t d de tela: al final, lo que abulta el ribete doblado."""
    return 0.25 + 0.9 * t / (2 * math.pi)


def grueso(a) -> np.ndarray:
    """El radio de la pañoleta torcida y suelta a `a` d del medio: según su tela, y en las puntas, el de una sola vuelta."""
    t = np.maximum(enrollada(a), 1e-3)
    return ((GRUESO * (t / TELA) ** CEDE) ** -8.0 + una_vuelta(t) ** -8.0) ** (-1 / 8)


def que_color(uv) -> np.ndarray:
    """De qué color es la tela en cada punto (a lo largo, desde una punta; y desde la orilla larga): 0, roja; 1, el ribete; 2, el
    cuadro blanco."""
    uv = np.asarray(uv, float)
    a, y = uv[..., 0] - ANCHO / 2, uv[..., 1]
    ribete = (alto_en(a) - y) * (ANCHO / 2) / math.hypot(ANCHO / 2, ALTO) < RIBETE
    q, t, dentro = np.array(CUADRO), ALTO - y, np.ones(a.shape, bool)
    for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, axis=0)):
        dentro &= (x1 - x0) * (t - y0) - (y1 - y0) * (a - x0) >= 0
    return np.where(ribete, 1, np.where(dentro, 2, 0))


def _al_hilo(psi, gira, lados: int) -> np.ndarray:
    """Las caras del rollo, entre cada dos filas de `lados` puntos: cada punto va con el que tiene al lado en el lugar, y no con el
    que tiene el mismo número. La orilla gira con el brazo (`gira`, por fila) y los puntos con ella, pero el filo donde se tocan los
    dos brazos va derecho: con las caras a lo largo de la tela salía dentado (24 dic, con luz)."""
    n, F = len(psi), []
    for i in range(len(gira) - 1):
        a, b, p, q = (psi + gira[i]).tolist(), (psi + gira[i + 1]).tolist(), 0, 0
        while p < n - 1 or q < n - 1:                                   # de las dos caras que siguen, la de la diagonal más corta
            de_b = p == n - 1 or (q < n - 1 and abs(b[q + 1] - a[p]) <= abs(a[p + 1] - b[q]) + 1e-9)
            F.append((i * lados + p, (i + 1) * lados + q, (i + 1) * lados + q + 1 if de_b else i * lados + p + 1))
            p, q = (p, q + 1) if de_b else (p + 1, q)
    return np.array(F)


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


def donde(palo: dict) -> np.ndarray:
    """El eje del anillo y de la pañoleta (x, y): del lado de afuera del palo, a SEPARA."""
    return np.array([palo["a"][0] + palo["r"] + SEPARA, palo["a"][1]])


def _curva() -> tuple[float, float]:
    """El radio de la percha por arriba, y el ángulo de su medio a cada punta."""
    R = (PERCHA ** 2 + FLECHA ** 2) / (2 * FLECHA)
    return R, math.asin(PERCHA / R)


def _doblado(P, veces: int = 3) -> np.ndarray:
    """Un alambre con sus dobleces redondos: en cada vuelta se corta cada esquina."""
    for _ in range(veces):
        P = np.vstack([P[:1], np.stack([0.75 * P[:-1] + 0.25 * P[1:], 0.25 * P[:-1] + 0.75 * P[1:]], axis=1).reshape(-1, 3), P[-1:]])
    return P


def percha(palo: dict) -> dict:
    """La percha y su gancho, cada uno con la línea de su centro y su radio: la madera, el alambre que la cuelga y el gancho del palo."""
    x, y = donde(palo)
    R, a1 = _curva()
    t = np.linspace(-a1, a1, 25)
    madera = np.column_stack([np.full(25, x), y + (R - MADERA) * np.sin(t), PERCHA_ALTO - R + (R - MADERA) * np.cos(t)])
    z, afuera = PERCHA_ALTO + CUELGA, float(grueso(0.0)) + 0.55      # el alambre pasa por delante del cuello
    u = np.linspace(0.2, 4.5, 18)
    alambre = np.vstack([[[x + 0.9, y, PERCHA_ALTO - 0.9], [x + afuera, y, PERCHA_ALTO + 0.4], [x + afuera, y, PERCHA_ALTO + 3.6],
                          [x + 0.5, y, PERCHA_ALTO + 5.6], [x + 0.2, y, z - 2.9]],
                         np.column_stack([np.full(18, x + 0.2), y + 1.7 * np.sin(u), z - 1.15 - 1.7 * np.cos(u)])])
    gancho = np.array([[palo["a"][0] + palo["r"] - 0.5, y, z], [x + 1.0, y, z], [x + 1.6, y, z + 0.4], [x + 1.8, y, z + 1.1]])
    return {"madera": (madera, MADERA - 0.25), "alambre": (_doblado(alambre), 0.24), "gancho": (_doblado(gancho), ALAMBRE)}


def percha_en_la_tienda() -> dict:
    """La percha en el palo de la entrada."""
    from .. import lugares as L
    return percha(L.lugar("tienda").objeto("palo-adelante").datos)


def prenda() -> tuple[float, float, tuple]:
    """El largo, el alto y el color de la pañoleta; el color, el de la del tendedero (`lugares.ROPA`)."""
    from .. import lugares as L
    return ANCHO, ALTO, next(c for n, *_, c in L.ROPA if n == "panoleta")


def linea(zr: float, m: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """La línea del medio del rollo con el anillo (`m`, sus medidas) a la altura `zr`, del medio del cuello a una punta: lo recorrido,
    sus puntos (hacia afuera, y la altura), su normal hacia afuera, y a cuánto del medio está el anillo."""
    R, a1 = _curva()
    r = float(grueso(hasta_el_triangulo()))                             # donde el rollo es más grueso: en las puntas de la percha
    rc = MADERA + r + 0.15                                              # lo que se pierde al alisar la línea en esa vuelta
    t = np.linspace(0.0, a1, 60)
    arco = np.column_stack([(R + r) * np.sin(t), PERCHA_ALTO - R + (R + r) * np.cos(t)])
    # Da la vuelta a la punta redonda de la percha hasta que mira al anillo, y baja a él apenas curva, por su peso.
    c = arco[-1] - rc * np.array([math.sin(a1), math.cos(a1)])
    fin = np.array([4 * m["hueco"] / (3 * math.pi), zr + m["medio"] + 1.2])
    b = math.atan2(*(fin - c)) % (2 * math.pi) - math.acos(rc / float(np.linalg.norm(fin - c)))
    t = np.linspace(a1, b, 40)[1:]
    vuelta = c + rc * np.column_stack([np.sin(t), np.cos(t)])
    baja, w = fin - vuelta[-1], np.linspace(0.0, 1.0, 80)[1:, None]
    brazo = vuelta[-1] + w * baja + 0.022 * np.sin(math.pi * w) * np.array([-baja[1], baja[0]])
    dentro = np.column_stack([np.full(30, fin[0]), np.linspace(fin[1], zr - m["medio"] + 0.5, 31)[1:]])
    # Debajo del anillo, la punta cuelga un poco abierta.
    q = np.arange(0.0, 45.0, 0.25)
    abre = math.radians(ABREN) * P.suave(np.clip(q / 7.0, 0.0, 1.0))
    punta = dentro[-1] + np.column_stack([np.cumsum(np.sin(abre)), -np.cumsum(np.cos(abre))])[:-1] * 0.25
    C = np.vstack([arco, vuelta, brazo, dentro, punta])
    # Con puntos parejos, y sin esquinas donde se juntan los pedazos.
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.linspace(0.0, s[-1], 280)
    C = np.column_stack([np.interp(u, s, C[:, k]) for k in (0, 1)])
    g = np.exp(-0.5 * (np.arange(-9, 10) * u[1] / 1.2) ** 2)
    E = np.vstack([C[9:0:-1] * [-1.0, 1.0], C, 2 * C[-1] - C[-2:-11:-1]])
    C = np.column_stack([np.convolve(E[:, k], g / g.sum(), "valid") for k in (0, 1)])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    return s, C, np.column_stack([-T[:, 1], T[:, 0]]), float(np.interp(-zr, -C[70:, 1], s[70:]))


def en_la_linea(l: tuple, a) -> tuple[np.ndarray, np.ndarray]:
    """Los puntos de la línea `l` y su normal a `a` d del medio del cuello, a los dos lados."""
    s, C, N, _ = l
    espejo = np.column_stack([np.where(np.asarray(a) < 0, -1.0, 1.0), np.ones(len(a))])
    return tuple(espejo * np.column_stack([np.interp(np.abs(a), s, Q[:, k]) for k in (0, 1)]) for Q in (C, N))


def apretada(w, medio: float) -> np.ndarray:
    """Cuánto aprieta el anillo la tela en cada cuadro y en cada fila (`w`, la altura de cada una sobre el medio del anillo): 1 dentro
    de él, y 0 donde ya va suelta. Donde él ya pasó, se abre de a poco."""
    a = 1.0 - P.suave(np.clip((np.abs(w) - medio - 0.1) / AFLOJA, 0.0, 1.0))
    decae = math.exp(-1.0 / (P.FPS * ABRE))
    for k in range(1, len(a)):
        a[k] = np.maximum(a[k], a[k - 1] * decae)
    return a


def _rejilla(n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """El pedazo de atrás partido en n por lado: cada nudo (i, j), su lugar en un triángulo derecho, su tela (a, y) y las caras."""
    ij = np.array([(i, j) for j in range(n + 1) for i in range(n + 1 - j)])
    num = -np.ones((n + 2, n + 2), int)
    num[ij[:, 0], ij[:, 1]] = np.arange(len(ij))
    i, j = ij.T
    F = np.vstack([np.column_stack([num[i, j], num[i + 1, j], num[i, j + 1]]),
                   np.column_stack([num[i + 1, j], num[i + 1, j + 1], num[i, j + 1]])])
    a = (2 * i + j) / n - 1.0
    sube = (j / n) / np.maximum(1.0 - np.abs(a), 1e-9)                  # de la orilla del rollo (0) a la del ribete (1)
    x = a * hasta_el_triangulo()
    y = enrollada(x)
    return ij, np.column_stack([a, j / n]), np.column_stack([x, y + np.minimum(sube, 1.0) * (alto_en(x) - y)]), F[(F >= 0).all(axis=1)]


def triangulo(lineas: tuple, eje, palo: dict) -> tuple[np.ndarray, dict]:
    """El pedazo de atrás, colgado del rollo por su orilla: una tela que cae con su peso con la primera de las `lineas`, y que sigue
    desde ahí con la otra. Da sus puntos con cada una, y cuánto se estira y cuánto se mueve todavía al terminar."""
    n = REJILLA
    ij, _, tela, _ = _rejilla(n)
    num = {tuple(q): k for k, q in enumerate(ij.tolist())}
    a, y = tela[:, 0], tela[:, 1] - enrollada(tela[:, 0])
    cosida = ij[:, 1] == 0
    libre = 1.0 - cosida
    # Los resortes, en grupos que no comparten nudo: los de la tela, y los que resisten el doblez, que solo empujan.
    resortes = []
    for salto, k in ((1, 1.0), (2, DOBLEZ[0]), (4, DOBLEZ[1])):
        for di, dj in ((salto, 0), (0, salto), (-salto, salto)):
            grupos = {}
            for (i, j), p in num.items():
                if (i + di, j + dj) in num:
                    grupos.setdefault((i if di else j) // salto % 2, []).append((p, num[i + di, j + dj]))
            for g in grupos.values():
                I, J = np.array(g).T
                resortes.append((I, J, k, np.linalg.norm(tela[I] - tela[J], axis=1), 1.0 / np.maximum(libre[I] + libre[J], 1.0)))
    def orilla(l):
        c, _ = en_la_linea(l, a)
        return np.column_stack([eje[0] - grueso(a) - 0.10, eje[1] + c[:, 0], c[:, 1]])
    B = orilla(lineas[0])
    # Extendida detrás, un poco abierta y con una onda, que decide hacia dónde va cada pliegue.
    th = math.radians(20.0) * P.suave(np.clip((np.abs(a) - 8) / 22, 0, 1)) * np.sign(a)
    X = B + np.column_stack([-0.10 * y - 0.25 * np.sin(a / 3.1 + 0.7) * P.suave(np.clip(y / 6, 0, 1)), y * np.sin(th), -y * np.cos(th)])
    X += np.random.default_rng((431, 4)).normal(0.0, 0.02, X.shape) * libre[:, None]
    al_palo, frente = palo["r"] + 0.15, eje[0] - float(grueso(0.0)) - 0.10
    out, antes = [], X.copy()
    for vez, (l, pasos) in enumerate(zip(lineas, PASOS)):
        B0, B = X[cosida].copy(), orilla(l)[cosida]
        for paso in range(pasos):
            v, antes = X - antes, X.copy()
            X = X + (0.975 * v - [0.0, 0.0, PESO]) * libre[:, None]
            X[cosida] = B0 + P.suave(min(1.0, (paso + 1) / (0.4 * pasos))) * (B - B0)
            for _ in range(VUELTAS):
                for I, J, k, largo, reparte in resortes:
                    d = X[J] - X[I]
                    mide = np.maximum(np.linalg.norm(d, axis=1), 1e-9)
                    q = k * (mide - largo) / mide * reparte
                    if k < 1.0:
                        q = np.where(mide > largo, 0.0, q)
                    X[I] += (q * libre[I])[:, None] * d
                    X[J] -= (q * libre[J])[:, None] * d
                # Por detrás del rollo y de la percha; al principio una mano la aplana, y después queda suelta. Y no entra en el palo.
                tope = frente - 2.3 if vez == 0 and paso < 0.55 * pasos else -np.inf
                X[:, 0] = np.where(libre > 0, np.clip(X[:, 0], tope, frente), X[:, 0])
                e = X[:, :2] - palo["a"][:2]
                lejos = np.maximum(np.linalg.norm(e, axis=1), 1e-9)
                X[:, :2] += (np.maximum(al_palo - lejos, 0.0) / lejos * libre)[:, None] * e
        out.append(X.copy())
    estira = max(float((np.linalg.norm(Y[J] - Y[I], axis=1) / largo).max()) for Y in out for I, J, k, largo, _ in resortes if k == 1.0)
    return np.stack(out), {"estira": estira, "quieta": float(np.linalg.norm(X - antes, axis=1).max())}


def _fina(X) -> np.ndarray:
    """Los puntos del triángulo en la rejilla que se dibuja, FINA veces más fina, por una superficie lisa."""
    from scipy.interpolate import CloughTocher2DInterpolator
    p, q = _rejilla(REJILLA)[1], _rejilla(REJILLA * FINA)[1]
    c = p.mean(axis=0)
    return CloughTocher2DInterpolator(p, X)(c + (q - c) * (1 - 1e-6))


class Tela:
    """La pañoleta torcida que cuelga de la percha: una malla con las mismas caras en todos los cuadros, el rollo (de una punta a la
    otra) y el triángulo de atrás. La uv dice qué parte de la tela se ve (como `lugares`, «ropa»: a lo largo, y desde la orilla)."""

    def __init__(self, eje, medidas: dict, alturas, atras):
        self.eje, self.m, self.alturas = np.asarray(eje, float), medidas, np.asarray(alturas, float)
        u = np.r_[np.arange(0.0, ANCHO / 2 - 0.7, FILAS), ANCHO / 2 - np.array([0.6, 0.4, 0.2, 0.1, 0.03, 0.0])]
        self.a = np.r_[-u[:0:-1], u]
        self.u, self.lado = np.abs(self.a), np.where(self.a < 0, -1.0, 1.0)
        self.r, self.una = grueso(self.a), una_vuelta(enrollada(self.a))
        lineas = {z: linea(z, medidas) for z in {*self.alturas.tolist(), ARRIBA}}
        self.lineas = [lineas[z] for z in self.alturas.tolist()]
        # La orilla de la tela: por detrás donde cuelga el triángulo; de ahí da la vuelta al brazo, porque la tela se va acabando y
        # porque las puntas giran más que el medio.
        S, q = hasta_el_triangulo(), np.arange(0.0, ANCHO / 2 + 0.1, 0.05)
        gira = np.r_[0.0, np.cumsum(np.where(q[1:] > S, 0.05 * ALTO / (ANCHO / 2) / np.maximum(grueso(q[1:]), 0.05), 0.0))]
        gira += 2 * math.pi * DE_MAS * np.clip((q - S) / (lineas[ARRIBA][3] - S), 0.0, 1.0)
        self.vueltas = gira[-1] / (2 * math.pi)
        psi = np.r_[0.0, np.linspace(0.02, 2 * math.pi - 0.02, LADOS), 2 * math.pi][None]      # alrededor, desde la orilla
        gira = np.interp(self.u, q, gira)
        fi = math.pi - gira[:, None] - psi
        self.cos, self.sen = np.cos(fi), np.sin(fi)
        lejos = lambda d: (d + math.pi) % (2 * math.pi) - math.pi
        u = self.u[:, None]
        self.surco = -sum(h * np.exp(-(lejos(psi - x - 0.25 * np.sin(u / 6.1 + x)) / w) ** 2) for x, w, h in SURCOS)
        self.surco = self.surco * (0.35 + 0.65 * P.suave(np.clip((u - S + 4) / 9, 0, 1))) + 0.025 * np.cos(2 * psi + u / 9)
        self.canto = np.minimum(ORILLA, 0.35 * self.r)[:, None] * (0.5 - psi / (2 * math.pi))
        self.cierra = np.sqrt(np.maximum(1 - np.maximum((self.u - ANCHO / 2 + 0.6) / 0.6, 0.0) ** 2, 1e-4))[:, None]
        self.plana = 1 - 0.45 * P.suave(np.clip((u - ANCHO / 2 + 9) / 8, 0, 1))                # la punta, con poca tela, se aplana
        y = np.maximum(enrollada(self.a)[:, None] - self.r[:, None] * psi, 0.0)
        # Lo que aprieta el anillo en cada cuadro, y lo que va juntando.
        w = np.stack([en_la_linea(l, self.a)[0][:, 1] - z for l, z in zip(self.lineas, self.alturas)])
        self.aprieta = apretada(np.where(self.u > 20.0, w, np.inf), medidas["medio"])
        sube = np.r_[0.0, np.diff(self.alturas)]
        self.junta = JUNTA * sube / max(float(sube.max()), 1e-9)
        self.lleno = np.minimum(1.0, 2 * self.r ** 2 / medidas["hueco"] ** 2)[:, None]
        # Las caras: las del rollo, las del canto de su orilla, del color de ella, y las del triángulo.
        n, lados = len(self.a), psi.shape[1] + 2
        k = np.arange(n * lados).reshape(n, lados)
        canto = np.stack([k[:-1, -2], k[1:, -2], k[1:, -1], k[:-1, -1]], axis=-1)
        _, _, tela, F = _rejilla(REJILLA * FINA)
        self.F = np.vstack([_al_hilo(psi[0], gira, lados), canto[:, [0, 1, 2]], canto[:, [0, 2, 3]], F + k.size])
        self.del_rollo = k.shape
        uv = np.stack([np.repeat(self.a[:, None] + ANCHO / 2, lados, axis=1), np.hstack([y, y[:, :1], y[:, :1]])], axis=2)
        self.uv = np.vstack([uv.reshape(-1, 2), tela + [ANCHO / 2, 0.0]])
        self.atras = np.stack([_fina(X) for X in np.asarray(atras, float)])

    def orillas(self) -> list[np.ndarray]:
        """Las dos orillas del triángulo, de cada esquina a la punta: sus puntos en `atras`, uno de cada FINA."""
        ij = _rejilla(REJILLA * FINA)[0]
        i, j = ij.T
        return [np.flatnonzero(m & (j % FINA == 0)) for m in (i == 0, i + j == REJILLA * FINA)]

    def rollo(self, k: int) -> np.ndarray:
        """Los puntos del rollo en el cuadro k (filas, lados, 3)."""
        zr, hueco, medio, l = float(self.alturas[k]), self.m["hueco"] - HOLGURA, self.m["medio"], self.lineas[k]
        c, n = en_la_linea(l, self.a)
        w = np.where(self.u > 20.0, c[:, 1] - zr, np.inf)
        r = self.r * (1 + self.junta[k] * np.exp(-((w - medio - 1.6) / 1.4) ** 2))
        r = np.minimum(r * (1 + SUELTA * P.suave(np.clip((self.u - l[3] - 1.5) / 4, 0, 1))), self.una)[:, None]
        r = (r * (1 + self.surco) + self.canto) * self.cierra
        x, y = r * self.cos * self.plana, r * self.sen / np.sqrt(self.plana)
        # Dentro del anillo, media luna de su hueco, vista desde su centro; de adelante a atrás, solo lo que da su tela.
        c0 = 4 * self.m["hueco"] / (3 * math.pi)
        with np.errstate(divide="ignore"):
            recto = np.where(self.sen < 0, (c0 - HOLGURA) / np.maximum(-self.sen, 1e-9), np.inf)
        d = np.minimum(-c0 * self.sen + np.sqrt(np.maximum(hueco ** 2 - (c0 * self.cos) ** 2, 0.0)), recto)
        d, g = d * (1 + 0.8 * np.minimum(self.surco, 0.0)), self.aprieta[k][:, None]
        x, y = (1 - g) * x + g * d * self.cos * self.lleno, (1 - g) * y + g * d * self.sen
        Y, Z = (c[:, i, None] + y * n[:, i, None] for i in (0, 1))
        lado = self.lado[:, None]                                       # los dos brazos se tocan y no se cruzan
        Y = np.where(self.u[:, None] > 30.0, lado * (lado * Y + np.hypot(Y, 0.12)) / 2, Y)
        V = np.stack([self.eje[0] + x, self.eje[1] + Y, Z], axis=2)
        return np.concatenate([V, V[:, -1:], V[:, :1]], axis=1)

    def V(self, k: int) -> np.ndarray:
        """Los puntos de la tela en el cuadro k (n, 3): el rollo y el triángulo, que va con el anillo."""
        t = (self.alturas[k] - ABAJO) / (ARRIBA - ABAJO)
        return np.vstack([self.rollo(k).reshape(-1, 3), (1 - t) * self.atras[0] + t * self.atras[1]])


def tela_de(e) -> Tela:
    """La pañoleta de una escena ya armada."""
    d = e.datos["panoleta"]
    return Tela(d["eje"], d["medidas"], d["alturas"], d["atras"])


def camino() -> tuple[np.ndarray, dict]:
    """La altura del anillo en cada cuadro y las fases."""
    a, b, c = _q(QUIETO), _q(QUIETO) + _q(SUBE), _q(QUIETO) + _q(SUBE) + _q(QUEDA)
    t = np.clip((np.arange(c + 1) - a) / (b - a), 0.0, 1.0)
    return ABAJO + (ARRIBA - ABAJO) * P.suave(t), {"quieto": (0, a), "subir": (a, b), "quedar": (b, c)}


def a_la_barra(V, Q) -> float:
    """Lo más cerca que está un punto de V de la línea quebrada Q."""
    mejor = np.inf
    for a, b in zip(Q[:-1], Q[1:]):
        t = np.clip((V - a) @ (b - a) / float((b - a) @ (b - a)), 0.0, 1.0)
        mejor = min(mejor, float(np.linalg.norm(V - a - t[:, None] * (b - a), axis=1).min()))
    return mejor


def armar(puntos, h: float, palo: dict) -> Escena33:
    """La escena con el anillo de la ficha (`puntos`, cada h) y el palo de la entrada (sus datos)."""
    from scipy.spatial import cKDTree

    from .. import lugares as L
    A, h, m = anillo_en(puntos, h)
    alturas, fases = camino()
    eje, fallas = donde(palo), []
    X = [A + [*eje, z] for z in alturas]
    atras, tela = triangulo((linea(ABAJO, m), linea(ARRIBA, m)), eje, palo)
    T = Tela(eje, m, alturas, atras)
    # Donde está el anillo, los dos brazos, uno junto al otro, tienen que ser más anchos que su hueco: si no, se corre solo.
    r = [float(grueso(l[3])) for l in T.lineas]
    ancho = [2 * x / m["hueco"] for x in r]
    if min(ancho) < 1.0:
        fallas.append(f"el anillo queda flojo: los dos brazos juntos miden {min(ancho):.2f} de su hueco")
    arbol, cuadros = cKDTree(A), [*range(0, len(X), 6), len(X) - 1]
    aire = min(float(arbol.query(T.rollo(k).reshape(-1, 3) - [*eje, alturas[k]])[0].min()) for k in cuadros) - ESCALA / 2
    if aire < 0.0:
        fallas.append(f"la tela se mete {-aire:.2f} d en el cordón del anillo")
    V = np.vstack([T.V(k) for k in (0, len(X) - 1)])
    al_palo = min(float(np.hypot(*(Q[:, :2] - palo["a"][:2]).T).min()) - palo["r"] - g for Q, g in ((V, 0.0), (X[0], ESCALA / 2)))
    if al_palo < 0.0:
        fallas.append(f"la pañoleta o el anillo se meten {-al_palo:.2f} d en el palo")
    a_la_percha = min(a_la_barra(V, Q) - g for Q, g in percha(palo).values())
    if a_la_percha < 0.0:
        fallas.append(f"la tela se mete {-a_la_percha:.2f} d en la percha")
    hojas = L.malla_tienda()["rollos"]                                  # las de la puerta, enrolladas a los lados de la boca
    a_las_hojas = min(a_la_barra(Q, np.asarray(hoja)) - g for hoja in hojas
                      for Q, g in ((V, 0.0), *((x, ESCALA / 2) for x in (X[0], X[-1])), *percha(palo).values())) - L.ROLLO_R
    if a_las_hojas < 0.0:
        fallas.append(f"la pañoleta se mete {-a_las_hojas:.2f} d en las hojas de la puerta")
    return Escena33(X=X, fases=fases, fallas=fallas, h=h,
                    medidas={"cuadros": len(X), "sube": round(ARRIBA - ABAJO, 1), "brazos": [round(min(ancho), 2), round(max(ancho), 2)],
                             "llena": round(2 * r[-1] ** 2 / m["hueco"] ** 2, 2), "aire": round(aire, 3), "al_palo": round(al_palo, 2),
                             "a_la_percha": round(a_la_percha, 2), "a_las_hojas": round(a_las_hojas, 2),
                             "vueltas": round(float(T.vueltas), 1),
                             "puntas": [round(ANCHO / 2 - T.lineas[k][3], 1) for k in (0, -1)],
                             **{k: round(v, 4) for k, v in tela.items()}, **{k: round(v, 2) for k, v in m.items()}},
                    datos={"panoleta": {"eje": eje.tolist(), "medidas": m, "alturas": alturas.tolist(),
                                        "atras": np.round(atras, 4).tolist()},
                           "grosores": {"X": ESCALA}})


def escena(spec, modelo, tramos=(), aviso=print) -> Escena33:
    from .. import lugares as L
    paso = modelo.pasos[-1]
    e = armar(paso.puntos, paso.h, L.lugar("tienda").objeto("palo-adelante").datos)
    aviso(f"  {ESCENA}: {e.medidas}")
    return e
