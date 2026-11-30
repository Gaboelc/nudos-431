"""Dónde va cada mata de pasto y cada hoja seca de los lugares de «En la práctica» (Gabriel, 30 nov: «Sí a las
tres», el pasto y las hojas con las fotos de ambientCG).

Solo numpy: lo llama render/blender/utileria.py, que pone una copia de una plantilla en cada punto con los nodos
de geometría, y las pruebas lo comprueban sin Blender. Todo va en diámetros de cuerda (1 d = 8 mm), con la tierra
en z = 0. La misma semilla da siempre lo mismo.

- **El pasto** va espeso a 1 m de cada punto de `hierba` de su lugar, y por todo lo demás, ralo y en manchas.
- **Las hojas secas** van por todo el lugar, y más al pie de los árboles.
- **Nada tapa el nudo.** Las juntas de los costados de la mesa se atan acostadas en la tierra, y la cámara mira la
  primera desde 50 cm y a 20° del suelo: una mata de 10 cm delante la tapa. Entre cada junta y las cámaras que la miran
  (`ACOSTADAS`) el pasto crece solo hasta donde no la tapa (`limite`), y ahí va más tupido y bajo (`_cortas`), para que
  el suelo no se vea pelado (Gabriel, 30 nov: «El más suave»). En lo demás crece entero. Se comprueba con las cámaras
  del video, de planos.py, en tests/test_pasto.py: si una toma cambia y una brizna tapa, la prueba falla, y hay que
  poner aquí la cámara nueva.

Este archivo está en la huella del dibujo (`armado.CODIGO_PRACTICA`) y no en la del motor: cambiarlo vuelve a
dibujar «En la práctica» y no ata nada.
"""
from __future__ import annotations

import math

import numpy as np

SEMILLA = 431
TOPE = 20.0              # d: ninguna mata pasa de 16 cm, en ningún lado
MINIMA = 0.18            # una mata más chica que esto de su plantilla no se pone
HOJA = 10.0              # d: ninguna hoja seca a menos de esto de una junta acostada: mide 9 d del centro a la punta
AL_LADO = 1.0            # d: lo que se aparta el pasto de un palo acostado
AL_BORDE = 5.0           # d: y del borde de la lona doblada y de la pila, que es más ancho que una brizna que se inclina

# Las juntas que se atan en la tierra: su lugar en planta (el de `practica.armar_mesa` en el primer cuadro) y desde
# dónde las mira la cámara mientras están acostadas. CUBRE son las bolas, en planta, que cubren su cuerda en todos los
# pasos y sus dos palos; las del otro costado van giradas media vuelta. Van escritas porque Blender no lee las
# especificaciones: las pruebas las comparan con las del motor, y lo que tapan, con las cámaras de planos.py.
# De «junta» a «junta-cerca», con lo que deriva; «junta-hueco», al empezar y al terminar, y la misma en el reel.
_PATA = tuple((-127.9 + u * 16.9, 86.2 - u * 5.5, 39.6 - u * 6.5) for u in (0.0, 0.25, 0.5, 0.75, 1.0))
_POR_QUE = ((-121.5, 61.7, 22.3), (-121.6, 59.3, 22.3), (-134.6, 65.3, 23.7), (-134.7, 62.4, 23.7))
_COSTADO = ((-205.0, 215.0, 118.0), (-213.0, 208.0, 118.0))
_MESA = ((-365.0, 275.0, 205.0), (-385.0, 274.0, 208.0), (-400.0, 274.0, 212.0))
ACOSTADAS = {"cocina": ((-69.0, 47.0, _PATA + _POR_QUE + _COSTADO), (69.0, 47.0, _COSTADO),
                        (191.0, -47.0, _MESA), (329.0, -47.0, _MESA))}
RADIO = 6.0              # d: el de las bolas
HOLGURA = 1.5            # d: lo que el pasillo a la cámara es más ancho de cada lado: ella deriva un poco
CORTAS, TUPIDO, BAJA = 70.0, 0.13, 0.7   # hasta dónde van las matas cortas (d), cuántas (por d²) y la más baja (d)
CUBRE = ((0.0, 0.0), (0.0, -9.0), (7.5, -1.0), (-0.5, 4.5), (-7.5, -1.0), (16.0, -5.0), (11.5, -16.0), (1.5, 8.0), (21.0, -5.0),
         (8.5, -10.5), (11.5, -21.0), (1.5, -2.0), (8.5, 0.0), (-12.0, -3.0), (-3.0, 10.5), (-7.5, 0.0))
# Lo que espera en la tierra antes de que el motor lo lleve a su lugar. Los palos (los dos costados y los travesaños
# cortos): de dónde a dónde, en planta, y su radio. Y los pedazos de suelo que tapa lo demás, convexos y en contra del
# reloj: la lona doblada (un triángulo) y la pila del tablero. Sin esto, el pasto atravesaba la lona.
PALOS = {"cocina": (((-69.0, -40.5), (-69.0, 61.5), 2.5), ((69.0, -40.5), (69.0, 61.5), 2.5),
                    ((-98.0, 47.0), (98.0, 47.0), 2.5), ((191.0, 40.5), (191.0, -61.5), 2.5),
                    ((329.0, 40.5), (329.0, -61.5), 2.5), ((162.0, -47.0), (358.0, -47.0), 2.5),
                    ((-150.0, -68.0), (-150.0, 68.0), 2.5), ((150.0, -268.0), (150.0, -132.0), 2.5))}
TAPADO = {"comedor": (((-265.2, 40.0), (265.2, 40.0), (0.0, 305.2)),),
          "cocina": (((-16.1, -248.0), (16.1, -248.0), (16.1, -132.0), (-16.1, -132.0)),)}

# Las briznas de foto: el atlas, cuántas plantillas, cuánto pesan entre todas (las de Poly Haven pesan 1 cada una)
# y sus medidas. Las briznas van cortas: con 20 cm tapaban el palo de abajo.
ATLAS = (("Foliage001", 10, 1.1, {"largo": (5.0, 11.0)}),
         ("Foliage002", 5, 0.12, {"n": (2, 4), "largo": (8.0, 14.0)}))
ATLAS_HOJA = "LeafSet013"
HOJAS = 18               # plantillas de hoja seca


# --------------------------------------------------------------------------
# Lo que se despeja para que se vea el nudo
# --------------------------------------------------------------------------
def _bolas(clave: str) -> list[tuple]:
    """Las bolas, en planta, que cubren las juntas acostadas de un lugar, y las cámaras que las miran: (x, y, cámaras)."""
    return [(x + (dx if y > 0 else -dx), y + (dy if y > 0 else -dy), camaras)
            for x, y, camaras in ACOSTADAS.get(clave, ()) for dx, dy in CUBRE]


def lejos_de_la_junta(clave: str, x, y) -> np.ndarray:
    """La distancia en planta de cada punto a la cuerda acostada más cercana de su lugar (negativa adentro)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = np.full(x.shape, 1e9)
    for cx, cy, _ in _bolas(clave):
        d = np.minimum(d, np.hypot(x - cx, y - cy) - RADIO)
    return d


def limite(clave: str, x, y, alto, alcance) -> np.ndarray:
    """Lo más grande que puede ser una mata en cada punto, en veces su plantilla (de `alto` d de alto y que llega a
    `alcance` d de su pie), para que ninguna de sus briznas, inclinada hasta INCLINA, pase por delante de una junta
    acostada. Para cada bola y cada cámara basta con una de estas cosas: que no pase de la línea que sube del pie de la
    bola a la cámara, que no llegue de lado al pasillo que va de la bola a la cámara (que se angosta hacia ella) o que
    quede detrás. En lo demás, el pasto crece entero."""
    x, y, alto = np.asarray(x, float), np.asarray(y, float), np.asarray(alto, float)
    llega = np.maximum(np.asarray(alcance, float) + 2 * INCLINA * alto, 1e-3)
    t = np.broadcast_to(TOPE / alto, np.broadcast_shapes(x.shape, alto.shape)).copy()
    for bx, by, camaras in _bolas(clave):
        vx, vy = x - bx, y - by
        # Detrás: el pie no llega a la bola.
        atras = (np.hypot(vx, vy) - RADIO) / llega
        for cx, cy, cz in camaras:
            ux, uy = cx - bx, cy - by
            L = math.hypot(ux, uy)
            a, lado = (vx * ux + vy * uy) / L, np.abs(vx * uy - vy * ux) / L
            k = cz / (L - RADIO)
            sube = np.maximum(a - RADIO, 0.0) * k / (alto + k * llega)
            fuera = (lado - RADIO * np.clip(1 - a / L, 0.0, 1.0) - HOLGURA) / (llega * (1 + RADIO / L))
            t = np.minimum(t, np.maximum(np.maximum(sube, fuera), np.where(a < 0.0, atras, 0.0)))
    return np.maximum(t, 0.0)


def tapado(clave: str, x, y, margen: float = AL_LADO) -> np.ndarray:
    """Los puntos que quedan debajo de algo que espera en la tierra, o a menos de `margen` de un palo o de AL_BORDE de lo
    demás: ahí no crece pasto ni hay hojas, que lo atravesarían."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    dentro = np.zeros(x.shape, bool)
    for a, b, r in PALOS.get(clave, ()):
        a, b = np.asarray(a), np.asarray(b)
        u = np.clip(((x - a[0]) * (b - a)[0] + (y - a[1]) * (b - a)[1]) / float(np.dot(b - a, b - a)), 0.0, 1.0)
        dentro |= np.hypot(x - a[0] - u * (b - a)[0], y - a[1] - u * (b - a)[1]) < r + margen
    for P in TAPADO.get(clave, ()):
        adentro = np.ones(x.shape, bool)
        for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
            adentro &= ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.hypot(bx - ax, by - ay) > -max(margen, AL_BORDE)
        dentro |= adentro
    return dentro


# --------------------------------------------------------------------------
# Dónde va cada cosa
# --------------------------------------------------------------------------
INCLINA = 0.12           # rad: lo que se inclina una mata, en x y en y


def ondas(x, y, semilla: int, f: float = 0.02, n: int = 5) -> np.ndarray:
    """Un ruido suave hecho de senos, de −1 a 1: las manchas del pasto."""
    r = np.random.default_rng(semilla)
    t = np.zeros(np.shape(x), float)
    for _ in range(n):
        a, b, p = r.normal(0, f), r.normal(0, f), r.uniform(0, 2 * math.pi)
        t += np.sin(a * x + b * y + p)
    return np.clip(t / math.sqrt(n), -1.0, 1.0)


def suave(x, a: float, b: float) -> np.ndarray:
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def disco(n: int, R: float, rng) -> tuple[np.ndarray, np.ndarray]:
    r, th = R * np.sqrt(rng.uniform(0, 1, n)), rng.uniform(0, 2 * math.pi, n)
    return r * np.cos(th), r * np.sin(th)


def libres(x, y, excluir, margen: float = 0.4) -> np.ndarray:
    """Los puntos que no caen en lo que ya hay en el lugar: [(x, y, radio)]."""
    ok = np.ones(len(x), bool)
    for cx, cy, r in excluir:
        ok &= np.hypot(x - cx, y - cy) > r + margen
    return ok


def _giros(n: int, rng, cae: float) -> np.ndarray:
    return np.column_stack([rng.uniform(-cae, cae, n), rng.uniform(-cae, cae, n), rng.uniform(0, 2 * math.pi, n)])


def _puntos(ok, x, y, z, giro, tam, cual) -> dict:
    return {"pos": np.column_stack([x, y, z])[ok].astype(np.float32), "giro": giro[ok].astype(np.float32),
            "tam": np.asarray(tam)[ok].astype(np.float32), "cual": np.asarray(cual)[ok].astype(np.int32)}


def pasto(clave: str, hierba, R: float, excluir, pesos, medidas, cerca: float = 0.055, lejos: float = 0.0075,
          largo: tuple[float, float] = (0.45, 0.85)) -> dict:
    """Las matas de un lugar: su pie, su giro, su tamaño y cuál plantilla (`pesos`, y en `medidas` el alto y el
    alcance de cada una). Cerca de cada punto de `hierba`, espesas hasta 1 m; y por todo el lugar, ralas y en
    manchas, hasta R. Lejos de ahí van más grandes, para que pocas se vean. Todo el azar se saca antes de apartar
    ninguna: quitar un estorbo no mueve a las demás."""
    rng = np.random.default_rng((SEMILLA, 1))
    n = int(cerca * math.pi * R ** 2)
    x, y = disco(n, R, rng)
    azar, giro, chico = rng.uniform(0, cerca, n), _giros(n, rng, INCLINA), rng.uniform(*largo, n)
    cual = rng.choice(len(pesos), size=n, p=np.asarray(pesos, float) / np.sum(pesos))
    d = np.full(n, 1e9)
    for fx, fy in hierba:
        d = np.minimum(d, np.hypot(x - fx, y - fy))
    foco = cerca * (0.12 + 0.88 * np.exp(-(d / 85.0) ** 2)) * (1 - suave(d, 120.0, 190.0))
    borde = 1 - suave(np.hypot(x, y), 0.6 * R, R)
    manchas = 0.35 + 0.65 * suave(ondas(x, y, 11), -0.4, 0.6)
    tam = chico * (1 + 0.5 * suave(d, 150.0, 500.0))
    M = np.asarray(medidas, float)[cual]
    tam = np.minimum(tam, limite(clave, x, y, M[:, 0], M[:, 1]))
    ok = (azar < np.maximum(foco, lejos * borde * manchas)) & libres(x, y, excluir) & ~tapado(clave, x, y)
    matas = _puntos(ok & (tam > MINIMA), x, y, np.zeros(n), giro, tam, cual)
    for k, (cx, cy, _) in enumerate(ACOSTADAS.get(clave, ())):
        c = _cortas(clave, cx, cy, excluir, medidas, np.random.default_rng((SEMILLA, 5, k)))
        matas = {q: np.concatenate([matas[q], c[q]]) for q in matas}
    return matas


def _cortas(clave: str, cx: float, cy: float, excluir, medidas, rng) -> dict:
    """Las matas cortas de alrededor de una junta acostada: donde el pasto no puede crecer entero, va más tupido y con
    las plantillas más bajas, hasta CORTAS d de ella, cada vez más ralo."""
    M = np.asarray(medidas, float)
    bajas = np.where(M[:, 0] <= np.percentile(M[:, 0], 45))[0]
    n = int(TUPIDO * math.pi * CORTAS ** 2)
    x, y = disco(n, CORTAS, rng)
    x, y, d = x + cx, y + cy, np.hypot(x, y)
    azar, giro, chico = rng.uniform(0, 1, n), _giros(n, rng, INCLINA), rng.uniform(0.35, 0.8, n)
    cual = bajas[rng.integers(0, len(bajas), n)]
    lim = limite(clave, x, y, M[cual, 0], M[cual, 1])
    ok = (azar < 1 - suave(d, 0.4 * CORTAS, CORTAS)) & (lim < 0.8) & libres(x, y, excluir) & ~tapado(clave, x, y)
    tam = np.minimum(chico, lim)
    return _puntos(ok & (tam * M[cual, 0] > BAJA), x, y, np.zeros(n), giro, tam, cual)


def hojas(clave: str, R: float, arboles, excluir, n_plantillas: int, dens: float = 1 / 900, junto: float = 1 / 130) -> dict:
    """Las hojas secas: pocas por todo el lugar, y más al pie de los árboles [(x, y, radio)], del lado de afuera."""
    rng = np.random.default_rng((SEMILLA, 2))
    n = int(junto * math.pi * R ** 2)
    x, y = disco(n, R, rng)
    azar, z, giro = rng.uniform(0, junto, n), rng.uniform(0.1, 0.9, n), _giros(n, rng, 0.22)
    tam, cual = rng.uniform(0.7, 1.25, n), rng.integers(0, n_plantillas, n)
    p = np.full(n, dens) * (0.4 + 0.6 * suave(ondas(x, y, 23, 0.012), -0.3, 0.5))
    for ax, ay, ar in arboles:
        d = np.hypot(x - ax, y - ay)
        p = np.maximum(p, junto * np.exp(-((d - ar) / 70.0) ** 2)) * (d > ar)
    p = p * (1 - suave(np.hypot(x, y), 0.65 * R, R))
    ok = (azar < p) & libres(x, y, excluir, 1.0) & (lejos_de_la_junta(clave, x, y) > HOJA) & ~tapado(clave, x, y, HOJA)
    return _puntos(ok, x, y, z, giro, tam, cual)


# --------------------------------------------------------------------------
# Las plantillas
# --------------------------------------------------------------------------
def componentes(op: np.ndarray, lado: int = 256, minimo: float = 0.0008, parte: float = 0.15) -> list[tuple]:
    """Las cajas (u0, v0, u1, v1) de cada hoja o brizna de un atlas, sacadas de su mapa de opacidad (h, w), con la
    fila 0 abajo, como las da Blender. De mayor a menor, sin los pedacitos sueltos."""
    h, w = op.shape
    ph, pw = max(1, h // lado), max(1, w // lado)
    a = op[:h // ph * ph, :w // pw * pw].reshape(h // ph, ph, w // pw, pw).mean(axis=(1, 3)) > 0.08
    H, W = a.shape
    visto = np.zeros_like(a)
    cajas = []
    for i in range(H):
        for j in range(W):
            if not a[i, j] or visto[i, j]:
                continue
            pila, celdas = [(i, j)], 0
            visto[i, j] = True
            i0 = i1 = i
            j0 = j1 = j
            while pila:
                p, q = pila.pop()
                celdas += 1
                i0, i1, j0, j1 = min(i0, p), max(i1, p), min(j0, q), max(j1, q)
                for dp in (-1, 0, 1):
                    for dq in (-1, 0, 1):
                        r, s = p + dp, q + dq
                        if 0 <= r < H and 0 <= s < W and a[r, s] and not visto[r, s]:
                            visto[r, s] = True
                            pila.append((r, s))
            if celdas >= minimo * H * W:
                cajas.append((celdas, (j0 / W, i0 / H, (j1 + 1) / W, (i1 + 1) / H)))
    if not cajas:
        raise ValueError("el mapa de opacidad del atlas no tiene ninguna brizna")
    cajas.sort(reverse=True)
    return [c for n, c in cajas if n >= parte * cajas[0][0]]


def cinta(caja, largo: float, ancho: float, sube: float, cae: float, giro: float, raiz=(0.0, 0.0), nt: int = 7,
          ns: int = 3, curva: float = 0.12) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Una brizna o una hoja: una tira de nt × ns vértices con la uv de `caja`, con su lado largo a lo largo.
    `sube`: la inclinación en la raíz (rad); `cae`: cuánto se dobla de ahí a la punta."""
    u0, v0, u1, v1 = caja
    alta = (v1 - v0) >= (u1 - u0)
    t = np.linspace(0, 1, nt)
    ang = sube - cae * t
    r = np.r_[0, np.cumsum(np.cos(ang[:-1]) * largo / (nt - 1))]
    z = np.r_[0, np.cumsum(np.sin(ang[:-1]) * largo / (nt - 1))]
    s = np.linspace(-1, 1, ns)
    V, uv = [], []
    for i in range(nt):
        for k in range(ns):
            V.append((r[i], s[k] * ancho / 2, z[i] + curva * ancho * s[k] ** 2))
            p, q = t[i], (s[k] + 1) / 2
            uv.append((u0 + (u1 - u0) * q, v0 + (v1 - v0) * p) if alta else (u0 + (u1 - u0) * p, v0 + (v1 - v0) * q))
    V = np.array(V, float)
    c, si = math.cos(giro), math.sin(giro)
    V = np.column_stack([c * V[:, 0] - si * V[:, 1] + raiz[0], si * V[:, 0] + c * V[:, 1] + raiz[1], V[:, 2]])
    F = [(i * ns + k, (i + 1) * ns + k, (i + 1) * ns + k + 1, i * ns + k + 1) for i in range(nt - 1) for k in range(ns - 1)]
    return V, np.array(F, np.int32), np.array(uv, float)


def _juntar(partes):
    V, F, UV, base = [], [], [], 0
    for v, f, u in partes:
        V.append(v)
        F.append(f + base)
        UV.append(u)
        base += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(UV)


def forma(caja, prop: float) -> float:
    """El ancho de una caja entre su largo, en la foto y no en la uv: `prop` es el ancho de la foto entre su alto."""
    du, dv = (caja[2] - caja[0]) * prop, caja[3] - caja[1]
    return min(du, dv) / max(du, dv)


def mata(cajas, rng, n=(9, 16), largo=(8.0, 19.0), prop: float = 1.0):
    """Una mata de briznas del atlas, abiertas en abanico."""
    partes = []
    for _ in range(int(rng.integers(*n))):
        c = cajas[int(rng.integers(0, len(cajas)))]
        L = rng.uniform(*largo)
        w = max(0.25, L * forma(c, prop))
        partes.append(cinta(c, L, min(w, 0.2 * L), rng.uniform(0.95, 1.5), rng.uniform(0.2, 1.1), rng.uniform(0, 2 * math.pi),
                            (rng.normal(0, 0.8), rng.normal(0, 0.8)), nt=6, ns=2, curva=0.0))
    return _juntar(partes)


def hoja(caja, rng, largo=(8.0, 14.0), prop: float = 1.0):
    """Una hoja seca del atlas, acostada y algo enroscada."""
    L = rng.uniform(*largo)
    return cinta(caja, L, L * forma(caja, prop), rng.uniform(-0.05, 0.22), rng.uniform(-0.22, 0.42), 0.0, (-L / 2, 0.0),
                 nt=8, ns=5, curva=rng.uniform(-0.15, 0.35))


def plantillas_mata(k: int, cajas, prop: float) -> list[tuple]:
    """Las plantillas (V, F, uv) del atlas k de ATLAS."""
    _, n, _, opciones = ATLAS[k]
    rng = np.random.default_rng((SEMILLA, 3, k))
    return [mata(cajas, rng, prop=prop, **opciones) for _ in range(n)]


def plantillas_hoja(cajas, prop: float) -> list[tuple]:
    rng = np.random.default_rng((SEMILLA, 4))
    return [hoja(cajas[i % len(cajas)], rng, prop=prop) for i in range(HOJAS)]


def medidas(V) -> tuple[float, float]:
    """El alto de una mata y lo más lejos que llega de su pie, en planta."""
    V = np.asarray(V, float)
    return float(V[:, 2].max()), float(np.hypot(V[:, 0], V[:, 1]).max())


def vertices(puntos: dict, plantillas) -> np.ndarray:
    """Los vértices de todas las copias, como las pone Blender: la plantilla por su tamaño, girada (los ángulos de
    Euler xyz) y llevada a su pie. Para comprobar lo que tapa."""
    out = []
    for p, (a, b, c), s, k in zip(puntos["pos"].astype(float), puntos["giro"].astype(float), puntos["tam"].astype(float), puntos["cual"]):
        ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
        M = (np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
             @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]))
        out.append(np.asarray(plantillas[k], float) * s @ M.T + p)
    return np.vstack(out) if out else np.zeros((0, 3))
