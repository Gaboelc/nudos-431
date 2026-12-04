"""Los lugares de T19 (tasks/t/escenas.md, «Los lugares de T19»): los de los pilotos con lo que les falta para las
escenas de los demás nudos. Por ahora, el comedor y la cocina (Gabriel, 3 dic: «Sí, comedor y cocina»).

Va aparte de nudos/utileria.py a propósito. Ese archivo, render/blender/utileria.py y nudos/escenas.py están en la
huella de «En la práctica» de los tres pilotos (`armado.CODIGO_PRACTICA` y `video.CODIGO_PRACTICA`): tocarlos vuelve a
atar la mesa y la repisa con el motor y a dibujar «En la práctica» de los tres, también en el 4K. Aquí cada lugar se
arma sobre el de su piloto (`utileria.comedor()`, `utileria.cocina()`) y usa lo mismo: el catálogo, `utileria.preparar`
y las copias del nudo apretado de cada ficha. Los objetos nuevos los dibuja render/blender/lugares.py, que arma el
lugar con render/blender/utileria.py. Las escenas de los pilotos no cambian: siguen con `utileria.lugar`, sin nada de
lo de aquí. Cuando una escena de T19 se dibuje en el video, su huella tendrá que llevar este archivo y
render/blender/lugares.py.

Lo que se agrega:
- en el comedor, la mesa de palos bajo el toldo, con un amarre cuadrado en cada junta, tazas y el termo encima; el farol,
  colgado de un mosquetón enganchado en la gaza del ocho doble, en la punta del cordel que baja de la cumbrera; la
  cuerda de 12 mm de la esquina del toldo, que no alcanza el árbol C y sigue con un cordel de 8 mm, unida con la vuelta
  de escota; y la cuerda de algodón con el refuerzo de cabo en la punta, atada a una estaca y pasada por el ojal de en
  medio de un borde;
- en la cocina, dos diagonales cruzadas en un lado corto de la mesa, con el amarre diagonal; la tabla de picar en la
  mesa; el balde con su asa de alambre, el bidón y el saco de manta, cerrado con el constrictor.

Las copias son el nudo apretado de su ficha (`utileria.apretado`, con el motor), puesto con giros, nunca con un espejo;
la del refuerzo va además a escala, la de su cabo. Las que se unen con una cuerda del lugar (el ocho doble y la vuelta
de escota) se vuelven parte de esa cuerda; las demás son mallas aparte, como los amarres de la mesa. El farol, el termo,
el bidón y la tabla de picar son modelos de Poly Haven (CC0, en config/recursos.yaml; Gabriel, 3 dic), a su tamaño.

`python -m nudos prueba-lugares [lugar ...]` arma la página de prueba de cada lugar en build/lugares/prueba.pdf.
"""
from __future__ import annotations

import html
import math
import time
from dataclasses import dataclass, field, fields, replace
from pathlib import Path

import numpy as np

from . import BUILD, RAIZ
from . import utileria as U
from .utileria import Choque, Objeto, Toma, palo, taza

DESTINO = BUILD / "lugares"
RENDER_LUGARES = RAIZ / "render" / "blender" / "lugares.py"
CLAVES = ("comedor", "cocina")
Z = np.array([0.0, 0.0, 1.0])

# Lo que se agrega al catálogo de utileria.TIPOS (la tabla de T22c).
TIPOS = {
    **U.TIPOS,
    "farol": "farol de 29 cm colgado de su asa: el modelo Lantern_01; el asa, un barrido",
    "modelo": "un modelo de Poly Haven a su tamaño, apoyado donde va: lo que viste el lugar (el termo, el bidón, la tabla "
              "de picar), sin choque",
    "mosqueton": "mosquetón de aluminio de 10 × 6 cm: un barrido cerrado",
    "balde": "balde de plástico de 28 cm de ancho y 26 de alto: una revolución",
    "asa": "asa de alambre de acero (la del balde): un barrido",
    "saco": "saco de manta de 30 × 45 cm, lleno y cerrado arriba; su boca fruncida, un cilindro",
}


@dataclass
class Lugar(U.Lugar):
    """Un lugar de T19: el de su piloto con lo nuevo, y las copias de los nudos que se ponen al prepararlo
    (`nudos`: [(nombre, slug, datos)]), porque su lugar sale de la copia misma (su gaza, sus firmes) o de lo que arma
    `utileria.preparar` (los ojales del toldo)."""
    nudos: list = field(default_factory=list)


def _de_piloto(l: U.Lugar) -> Lugar:
    return Lugar(**{f.name: getattr(l, f.name) for f in fields(U.Lugar)})


# --------------------------------------------------------------------------
# Los objetos nuevos del catálogo
# --------------------------------------------------------------------------
def _horizontal(giro: float) -> np.ndarray:
    g = math.radians(giro)
    return np.array([math.cos(g), math.sin(g), 0.0])


MOSQ_ALTO, MOSQ_ANCHO, MOSQ_R = 12.5, 7.5, 0.6     # d: 10 × 6 cm por fuera, con la barra de 9,6 mm


def curva_mosqueton(arriba, giro: float = 0.0, n: int = 96) -> np.ndarray:
    """La línea del centro de la barra de un mosquetón colgado: una D redondeada en el plano vertical que va hacia
    `giro` (grados desde x), que empieza en lo más alto (`arriba`, donde cuelga) y termina antes de volver a él."""
    a, b = (MOSQ_ANCHO - 2 * MOSQ_R) / 2, (MOSQ_ALTO - 2 * MOSQ_R) / 2
    t = np.linspace(0, 2 * math.pi, n, endpoint=False) + math.pi / 2
    c, s = np.cos(t), np.sin(t)
    x = a * np.sign(c) * np.abs(c) ** 0.75
    z = b * np.sign(s) * np.abs(s) ** 0.75
    centro = np.asarray(arriba, float) - b * Z
    return centro + x[:, None] * _horizontal(giro) + z[:, None] * Z


def abajo_del_mosqueton(arriba) -> np.ndarray:
    """Lo más bajo de la línea del centro de la barra: ahí se engancha lo que cuelga."""
    return np.asarray(arriba, float) - (MOSQ_ALTO - 2 * MOSQ_R) * Z


def mosqueton(nombre: str, arriba, giro: float = 0.0) -> Objeto:
    P = curva_mosqueton(arriba, giro)
    return Objeto(nombre, "mosqueton", {"puntos": P.tolist(), "r": MOSQ_R, "giro": float(giro)},
                  Choque("barrido", {"puntos": np.vstack([P, P[:1]]).tolist(), "radio": MOSQ_R}, metal=True))


# Los modelos de Poly Haven (CC0; Gabriel, 3 dic), con su caja medida en el glTF, en d y ya con z hacia arriba: de
# dónde a dónde van en x y en y alrededor de su origen, que está al pie, y su alto.
LANTERN = "modelos/Lantern_01/Lantern_01_2k.gltf"
TERMO = "modelos/modified_thermos/modified_thermos_2k.gltf"
BIDON = "modelos/plastic_jerrycan/plastic_jerrycan_2k.gltf"
TABLA_DE_PICAR = "modelos/wooden_cutting_board/wooden_cutting_board_2k.gltf"
CAJAS = {LANTERN: ((-7.6, 7.6), (-6.1, 6.1), 36.8), TERMO: ((-6.3, 11.5), (-6.3, 6.3), 38.3),
         BIDON: ((-16.8, 16.7), (-21.8, 20.8), 39.8), TABLA_DE_PICAR: ((-28.0, 28.2), (-15.4, 15.4), 5.2)}

FAROL_ALTO = CAJAS[LANTERN][2]        # d: el farol entero, del pie a lo más alto del asa (29 cm)
FAROL_ASA, FAROL_ALAMBRE = 5.2, 0.16  # d: el asa del modelo, medida en su malla: el radio del arco (4,1 cm) y el del
                                      # alambre (1,3 mm), en el plano de su x
ASA_R = 0.25                          # d: el alambre del asa del balde (4 mm)


def farol(nombre: str, asa, giro: float = 0.0) -> Objeto:
    """Un farol colgado de su asa: el modelo Lantern_01, a su tamaño. `asa` es lo más alto de la línea del centro del
    asa, donde se engancha, y el asa va en el plano vertical que va hacia `giro` (grados desde x): ahí va el x del
    modelo. Choca el asa, un arco de alambre."""
    asa = np.asarray(asa, float)
    h = _horizontal(giro)
    f = np.linspace(0.0, math.pi, 49)
    P = asa - FAROL_ASA * Z + FAROL_ASA * (np.cos(f)[:, None] * h + np.sin(f)[:, None] * Z)
    pie = float(asa[2] + FAROL_ALAMBRE - FAROL_ALTO)
    return Objeto(nombre, "farol", {"asa": asa.tolist(), "giro": float(giro), "pie": pie, "alto": FAROL_ALTO,
                                    "modelo": LANTERN},
                  Choque("barrido", {"puntos": P.tolist(), "radio": FAROL_ALAMBRE}, metal=True))


def modelo(nombre: str, clave: str, en, giro: float = 0.0) -> Objeto:
    """Un modelo de Poly Haven (`clave`, de config/recursos.yaml) a su tamaño, con el pie en `en` y girado `giro`
    grados alrededor de la vertical: lo que viste un lugar y no toca ninguna cuerda."""
    return Objeto(nombre, "modelo", {"modelo": clave, "en": [float(v) for v in en], "giro": float(giro)})



# El perfil del balde, desde el centro de su fondo: (radio, altura). Por fuera hasta el borde, y por dentro de vuelta.
BALDE = ((0.01, 0.0), (13.4, 0.0), (14.0, 0.5), (17.5, 31.6), (18.1, 32.0), (18.2, 32.5), (17.8, 32.8), (17.2, 32.3),
         (13.6, 1.0), (0.01, 1.0))
BALDE_OREJA = 29.5    # d: la altura de donde gira el asa
BALDE_CAIDA = 86.0    # grados: lo que cae el asa hacia un lado, apoyada en el balde


def _radio_balde(z: float) -> float:
    afuera = BALDE[1:4]
    return float(np.interp(z, [p[1] for p in afuera], [p[0] for p in afuera]))


def balde(nombre: str, en, giro: float = 0.0) -> list[Objeto]:
    """Un balde de plástico parado (`en`: el centro de su fondo) y su asa de alambre, caída hacia un lado. Las orejas
    del asa van hacia `giro` (grados desde x), y el asa cae hacia la izquierda de esa dirección."""
    o = np.asarray(en, float)
    h = _horizontal(giro)
    m = np.cross(Z, h)
    R = _radio_balde(BALDE_OREJA) + 0.6
    k = math.radians(BALDE_CAIDA)
    f = np.linspace(0.0, math.pi, 61)
    asa = o + BALDE_OREJA * Z + R * (np.cos(f)[:, None] * h + np.sin(f)[:, None] * (math.cos(k) * Z + math.sin(k) * m))
    cuerpo = Objeto(nombre, "balde", {"en": o.tolist(), "perfil": [list(p) for p in BALDE], "oreja": h.tolist(),
                                      "z_oreja": BALDE_OREJA, "color": [58, 104, 160]},
                    Choque("revolucion", {"perfil": [[r, z] for r, z in BALDE[:6]], "origen": o.tolist(),
                                          "eje": [0.0, 0.0, 1.0]}))
    return [cuerpo, Objeto(f"{nombre}-asa", "asa", {"puntos": asa.tolist(), "r": ASA_R},
                           Choque("barrido", {"puntos": asa.tolist(), "radio": ASA_R}, metal=True))]


# El perfil del saco lleno, desde el centro de su fondo: (radio, altura). La boca fruncida es un cilindro del radio del
# poste de la ficha del constrictor (1,5 d), donde va su copia; arriba, lo que sobra de la tela.
SACO = ((0.01, 0.0), (10.5, 0.0), (12.0, 1.2), (12.6, 6.0), (12.4, 26.0), (11.0, 33.0), (7.5, 37.5), (3.5, 41.0),
        (1.5, 43.0), (1.5, 50.0), (2.6, 51.5), (4.6, 54.0), (5.2, 56.5), (3.4, 58.0), (0.01, 57.5))
SACO_HOMBRO, SACO_BOCA = 26.0, (43.0, 50.0)   # d: donde empieza a fruncirse y la boca


def saco(nombre: str, en, semilla: int = 7) -> Objeto:
    """Un saco de manta lleno, parado (`en`: el centro de su fondo), con la boca fruncida: ahí choca, un cilindro."""
    o = np.asarray(en, float)
    z0, z1 = SACO_BOCA
    return Objeto(nombre, "saco", {"en": o.tolist(), "perfil": [list(p) for p in SACO], "hombro": SACO_HOMBRO,
                                   "boca": [z0, z1], "semilla": int(semilla)},
                  Choque("cilindro", {"centro": (o + (z0 + z1) / 2 * Z).tolist(), "eje": [0.0, 0.0, 1.0],
                                      "radio": SACO[8][0], "largo": z1 - z0}))


def mesa(px: float, py: float, largo_h: float, corto_h: float, cruz) -> tuple[list, list, float]:
    """Una mesa de palos como la de la cocina (`utileria.cocina`), de otro tamaño: las patas en (±px, ±py), en el orden
    de T21e; los travesaños largos por fuera a `largo_h` y los cortos a `corto_h`, con un amarre cuadrado en cada junta
    (sus matrices, `utileria.matriz_junta`), y el tablero de palos de 3 cm sobre los largos. Da los objetos, las
    matrices y la altura donde se apoya lo que va en el tablero."""
    r, sep = cruz.radio, cruz.zt - cruz.zb
    patas = [(-px, -py), (px, -py), (-px, py), (px, py)]
    juntas = []
    for x, y in patas:
        juntas.append(U.matriz_junta((x, y), largo_h, 0.0 if y < 0 else math.pi, cruz.zb))
        juntas.append(U.matriz_junta((x, y), corto_h, math.pi / 2 if x > 0 else -math.pi / 2, cruz.zb))
    objetos = [palo(f"pata-{k + 1}", (x, y, 0.0), (x, y, largo_h + 14.5), r) for k, (x, y) in enumerate(patas)]
    for k, s in enumerate((-1, 1)):
        objetos.append(palo(f"travesano-largo-{k + 1}", (-(px + 29.0), s * (py + sep), largo_h),
                            (px + 29.0, s * (py + sep), largo_h), r))
        objetos.append(palo(f"travesano-corto-{k + 1}", (s * (px + sep), -(py + 24.0), corto_h),
                            (s * (px + sep), py + 24.0, corto_h), r))
    zt = largo_h + r + 1.875
    n = int((2 * px - 21.0) // 3.9) + 1
    for k in range(n):
        x = (k - (n - 1) / 2) * 3.9
        objetos.append(palo(f"tablero-{k + 1}", (x, -(py + 14.0), zt), (x, py + 14.0, zt), 1.875))
    return objetos, juntas, zt + 1.875


# --------------------------------------------------------------------------
# Las copias de los nudos
# --------------------------------------------------------------------------
def _matriz(R, t, s: float = 1.0) -> np.ndarray:
    M = np.eye(4)
    M[:3, :3] = np.asarray(R, float) * s
    M[:3, 3] = t
    return M


def giro_que_lleva(A, B) -> np.ndarray:
    """La rotación sin espejo que mejor lleva los vectores A (filas) a los B, R @ a ≈ b (Kabsch)."""
    u, _, vt = np.linalg.svd(np.asarray(A, float).T @ np.asarray(B, float))
    d = float(np.sign(np.linalg.det(vt.T @ u.T))) or 1.0
    return vt.T @ np.diag([1.0, 1.0, d]) @ u.T


def nucleo(X, radio: float = 3.0) -> np.ndarray:
    """El centro de un nudo: donde más se junta la cuerda (el punto con más vecinos a menos de `radio` d), afinado
    con el promedio de lo que lo rodea."""
    X = np.asarray(X, float)
    Y = X[::max(1, len(X) // 600)]
    D = np.linalg.norm(Y[:, None] - Y[None], axis=-1)
    c = Y[int(np.argmax((D < radio).sum(axis=1)))]
    return X[np.linalg.norm(X - c, axis=1) < 2 * radio].mean(axis=0)


def entra(X, c, R: float) -> int:
    """Desde el principio de X (el firme), el primer punto a menos de R del centro del nudo: ahí empieza la copia."""
    i = np.flatnonzero(np.linalg.norm(np.asarray(X, float) - c, axis=1) < R)
    return int(i[0]) if len(i) else 0


def recortar(X, c, R: float) -> np.ndarray:
    """La cuerda de una copia sin lo que sobra en sus puntas: de donde entra a menos de R de `c` a donde sale."""
    X = np.asarray(X, float)
    i = np.flatnonzero(np.linalg.norm(X - c, axis=1) < R)
    return X[i[0]:i[-1] + 1] if len(i) else X


def _unir(*tramos) -> np.ndarray:
    """Los tramos de una cuerda, uno detrás de otro, sin repetir el punto donde se tocan."""
    out = [np.asarray(tramos[0], float)]
    for T in tramos[1:]:
        T = np.asarray(T, float)
        out.append(T[1:] if np.linalg.norm(T[0] - out[-1][-1]) < 1e-6 else T)
    return np.vstack(out)


def _hacia(P, i: int, j: int) -> np.ndarray:
    return U._unitario(np.asarray(P[j], float) - np.asarray(P[i], float))


def _copia(nombre: str, X, h: float, carpeta: Path, estilo: str, M) -> dict:
    """La malla de una copia quieta con su matriz, como las de `utileria.preparar`."""
    from .blender import guardar_trenza, malla_trenza
    from .prueba_atar import _tramos
    from .trenza import ESTILOS
    X = np.asarray(X, float)
    m = malla_trenza(X, tramos=_tramos(len(X), h, None, True), sub=4, lados=72, mosaico=ESTILOS[estilo].mosaico)
    ruta = carpeta / f"{nombre}.npz"
    guardar_trenza(m, ruta)
    return {"nombre": nombre, "tipo": "copias", "malla": str(ruta), "estilo": estilo,
            "matrices": [np.asarray(M, float).tolist()]}


def _ojal(datos: dict, k: int) -> tuple[np.ndarray, np.ndarray]:
    """La posición y la normal (hacia arriba) del ojal k del toldo quieto, como lo armó `utileria.preparar`."""
    o = next(o for o in datos["objetos"] if o["nombre"] == f"ojal-{k}")
    N = np.asarray(o["nor"], float)
    return np.asarray(o["pos"], float), (N if N[2] >= 0 else -N)


def _malla(nombre: str, P, carpeta: Path, grosor: float, estilo: str, h: float, remates: int = 2) -> dict:
    return U.malla_cuerda(nombre, P, carpeta, grosor, estilo, h=min(h, U.H_CUERDA), remates=remates)


# --- El ocho doble del farol
OCHO_ENTRA = 6.0       # d: del centro del ocho doble a donde empieza su copia, en el firme
VUELTA_CORDEL = 1.0    # d: del eje de la cumbrera al del cordel que la rodea


def vuelta_a_la_cumbrera(C, x0: float, tope: float, vueltas: float = 1.5, paso: float = 1.1, n: int = 90):
    """Vuelta y media de un cordel alrededor de la cumbrera quieta (C, tendida a lo largo de x), en x0: empieza arriba
    y termina abajo, de donde baja. Nunca pasa de `tope`, donde se apoya la lona."""
    C = np.asarray(C, float)
    cerca = np.abs(C[:, 0] - x0) < 50.0
    orden = np.argsort(C[cerca, 0])
    yc, zc = (float(np.interp(x0, C[cerca, 0][orden], C[cerca, k][orden])) for k in (1, 2))
    th = np.linspace(0.0, 2 * math.pi * vueltas, n)
    x = x0 - paso * vueltas / 2 + paso * th / (2 * math.pi)
    z = np.minimum(zc + VUELTA_CORDEL * np.cos(th), tope)
    return np.column_stack([x, yc + VUELTA_CORDEL * np.sin(th), z])


def _poner_ocho_doble(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """El cordel del farol: da vuelta y media a la cumbrera, baja derecho y termina en el ocho doble, con el firme
    hacia arriba y la gaza abajo, en el plano que atraviesa la barra del mosquetón; el mosquetón cuelga de lo más
    bajo de la gaza."""
    X, h = U.apretado(slug, aviso=aviso)
    c = nucleo(X)
    i = entra(X, c, OCHO_ENTRA)
    e = U._unitario(X[i] - c)
    g = X[i + int(np.argmin((X[i:] - c) @ e))]
    R = giro_que_lleva([e, U._unitario(g - c), Z], [Z, -Z, _horizontal(p["giro"])])
    Y = X @ R.T + (np.asarray(p["gaza"], float) - R @ g)
    lona = l.lona["cumbrera"]
    cumbrera = next(c_ for c_ in l.cuerdas if c_.nombre == "cumbrera").puntos
    arriba = vuelta_a_la_cumbrera(cumbrera, p["x"], lona["z"] + lona["r"] - 0.55)
    baja = U._bezier(arriba[-1], -Z, Y[i], _hacia(Y, i, i + 3), 60)
    datos["cuerdas"].append(_malla(nombre, _unir(arriba, baja, Y[i:]), carpeta, 1.0, "real", h))


# --- La vuelta de escota de la esquina del árbol C
ESCOTA_ENTRA = 7.0     # d: del centro de la vuelta de escota a donde empiezan las copias de sus dos firmes
ESCOTA_COMBA = 4.0     # d: lo que cuelga la unión bajo la recta del ojal al árbol


def _poner_escota(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda de 12 mm de la esquina del toldo (la del ojal 3) no alcanza el árbol C: llega a la vuelta de escota,
    donde hace el seno, y el cordel de 8 mm sigue hasta el árbol y le da una vuelta. Reemplazan a la cuerda gruesa de
    `utileria` («viento-arbol»), que iba entera del ojal al árbol."""
    X, h, cu = U.apretado(slug, aviso=aviso, cuerdas=True)
    G, D = X[cu == 0], X[cu == 1]
    c = nucleo(X)
    ig, id_ = entra(G, c, ESCOTA_ENTRA), entra(D, c, ESCOTA_ENTRA)
    E, _ = _ojal(datos, 3)
    A = np.asarray(p["ancla"], float)
    K = (E + A) / 2 - ESCOTA_COMBA * Z
    wg, wd = U._unitario(E - K), U._unitario(A - K)
    # La cara del nudo, de lado: su normal (la de la mesa de la ficha) queda horizontal, de través a la cuerda.
    R = giro_que_lleva([U._unitario(G[ig] - c), U._unitario(D[id_] - c), Z], [wg, wd, U._unitario(np.cross(wd - wg, Z))])
    t = K - R @ c
    G, D = G @ R.T + t, D @ R.T + t
    gruesa = _unir(U._bezier(E, U._unitario(G[ig] - E), G[ig], _hacia(G, ig, ig + 3), 80), G[ig:])
    o = l.objeto("arbol-c").datos
    fin = U.vuelta(o["en"], o["r"], A[2], tuple(A[:2]), tronco=U.Tronco(o))
    cordel = _unir(D[id_:][::-1], U._bezier(D[id_], _hacia(D, id_ + 3, id_), A, U._unitario(A - K), 80), fin)
    datos["cuerdas"] = [m for m in datos["cuerdas"] if m["nombre"] != "viento-arbol"]
    datos["cuerdas"] += [_malla(f"{nombre}-gruesa", gruesa, carpeta, 1.5, "real-claro", h),
                         _malla(f"{nombre}-cordel", cordel, carpeta, 1.0, "real", h)]


# --- La cuerda de algodón con su refuerzo
ALGODON = 1.5          # d: la cuerda de algodón, de 12 mm: el cabo de la ficha del refuerzo
ESTACA_R = 1.5         # d: la estaca, de 2,4 cm


def cuerda_de_algodon(G, N, estaca: dict) -> np.ndarray:
    """La cuerda de algodón, de la estaca a su punta: le da una vuelta a la estaca, sube al ojal (G, con su normal N)
    por debajo de la lona, pasa por él, sale por encima hacia el borde y cuelga del otro lado. Los últimos 8 d van
    derechos hacia abajo: ahí va el refuerzo."""
    G, N = np.asarray(G, float), np.asarray(N, float)
    fuera = np.array([G[0], G[1], 0.0])
    fuera = U._unitario(fuera - (fuera @ N) * N)          # hacia el borde, en el plano de la lona
    a, b = np.asarray(estaca["a"], float), np.asarray(estaca["b"], float)
    z = b[2] - 4.0
    eje = a + (b - a) * (z - a[2]) / (b[2] - a[2])
    ata = U.vuelta(tuple(eje[:2]), ESTACA_R + (ALGODON - 1.0) / 2, z, tuple(G[:2]))
    borde = U.OJAL_BORDE
    Q = [G - 6.0 * N, G - 2.5 * N, G, G + 1.1 * N, G + 1.2 * N + 2.2 * fuera,
         G + 1.0 * N + (borde + 1.1) * fuera - 0.8 * Z, G + 0.6 * N + (borde + 1.9) * fuera - 3.0 * Z]
    pie = Q[-1] - 4.0 * Z
    Q += [pie, pie - 4.0 * Z, pie - 8.0 * Z, pie - 12.0 * Z]
    sube = U._bezier(ata[-1], _hacia(ata, -4, -1), Q[0], N, 80)
    return _unir(ata, sube, U.catmull_rom_puntos(np.array(Q)))


def _poner_refuerzo(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """La cuerda de algodón y, en su punta, la copia del refuerzo de cabo, a la escala de su cabo: el cabo de la ficha
    (`anfitrion.Cabo`) es la punta de esta cuerda. La cuerda va desde la punta, para que solo la otra lleve cinta."""
    from .anfitrion import Cabo
    from .spec import cargar
    G, N = _ojal(datos, p["ojal"])
    P = cuerda_de_algodon(G, N, l.objeto("estaca").datos)
    datos["cuerdas"].append(_malla(nombre, P[::-1], carpeta, ALGODON, "real-claro", U.H_CUERDA, remates=1))
    X, h = U.apretado(slug, aviso=aviso)
    cabo = Cabo(cargar(slug).anfitrion)
    s = ALGODON / 2 / cabo.radio
    punta, te = P[-1], _hacia(P, -6, -1)
    lado = U._unitario(np.cross(te, [1.0, 0.0, 0.0] if abs(te[0]) < 0.9 else [0.0, 1.0, 0.0]))
    # x de la ficha va hacia la punta cortada del cabo, y su eje (en z = zc) es el de la cuerda.
    R = np.column_stack([te, np.cross(lado, te), lado])
    datos["objetos"].append(_copia(f"{nombre}-refuerzo", X, h, carpeta, "real", _matriz(R, punta - s * (R @ [0, 0, cabo.zc]), s)))
    # El toldo relajado cuelga unos 40 d más abajo que el de las esquinas, con el que se armó el lugar: el foco y la
    # toma de cerca van a la punta de verdad.
    l.focos["refuerzo-de-cabo"] = punta.tolist()
    _mirar(l, "lugares-comedor-algodon", (G + punta) / 2)


def _mirar(l: Lugar, nombre: str, mira) -> None:
    """Apunta la toma de cerca `nombre` a `mira`, que sale al preparar el lugar."""
    l.tomas = [replace(t, cerca={**t.cerca, "mira": tuple(float(v) for v in mira)}) if t.nombre == nombre else t
               for t in l.tomas]


# --- Las copias que no se unen con nada
def _poner_copia(nombre: str, slug: str, p: dict, l: Lugar, datos: dict, carpeta: Path, aviso) -> None:
    """Una copia con su matriz; con `recorte`, sin lo que sobra de sus puntas más allá de ese radio de `centro` (en el
    marco de la ficha)."""
    X, h = U.apretado(slug, aviso=aviso)
    if p.get("recorte"):
        X = recortar(X, np.asarray(p["centro"], float), p["recorte"])
    datos["objetos"].append(_copia(nombre, X, h, carpeta, p.get("estilo", "real"), p["matriz"]))


PONER = {"ocho-doble": _poner_ocho_doble, "vuelta-de-escota": _poner_escota, "refuerzo-de-cabo": _poner_refuerzo,
         "amarre-diagonal": _poner_copia, "constrictor": _poner_copia}


# --------------------------------------------------------------------------
# Los lugares
# --------------------------------------------------------------------------
MESA_COMEDOR = (56.0, 38.0, 75.0, 50.0)   # d: las patas en (±56, ±38) y los travesaños a 60 y 40 cm: más chica y baja
FAROL_X = 0.0          # d: el farol cuelga sobre el medio de la mesa
MOSQ_ARRIBA = 144.0    # d: lo más alto del mosquetón: el ocho doble queda cerca de 1,2 m (T22c)
OJAL_ALGODON = 7       # el ojal de en medio del borde de la esquina del árbol C a la de A, del lado del sol


def comedor() -> Lugar:
    """El comedor del as de guía (`utileria.comedor`) con lo de T19, todo agregado después de lo que ya tenía (así cada
    palo conserva su escaneado): la mesa bajo el toldo, más chica y baja que la de la cocina, con sus amarres, tres
    tazas y el termo; el farol en el mosquetón de la gaza del ocho doble; la vuelta de escota de la cuerda del árbol C,
    y la cuerda de algodón del ojal de en medio del borde, atada a su estaca."""
    from .anfitrion import Cruz
    from .spec import cargar
    l = _de_piloto(U.comedor())
    px, py, largo_h, corto_h = MESA_COMEDOR
    objetos, juntas, arriba = mesa(px, py, largo_h, corto_h, Cruz(cargar("amarre-cuadrado").anfitrion))
    objetos += [taza("taza-1", (-26.0, -20.0, arriba)), taza("taza-2", (30.0, 18.0, arriba)),
                taza("taza-3", (-12.0, 24.0, arriba)), modelo("termo", TERMO, (28.0, -22.0, arriba), giro=200.0)]
    # El mosquetón cuelga de la gaza en el plano de la cumbrera, y el farol, de él, con el asa de través.
    giro = 0.0
    tope = (FAROL_X, 0.0, MOSQ_ARRIBA)
    objetos += [mosqueton("mosqueton", tope, giro),
                farol("farol", abajo_del_mosqueton(tope) - (MOSQ_R + FAROL_ALAMBRE) * Z, giro + 90.0)]
    gaza = np.asarray(tope) - (0.5 + MOSQ_R) * Z
    # La estaca de la cuerda de algodón: 80 d hacia afuera del ojal (el del toldo sin relajar), inclinada hacia afuera.
    u, v = U.uv_ojales(l.lona["lado"])[OJAL_ALGODON]
    e = [np.asarray(x, float) for x in l.lona["esquinas"]]
    ojal_ = (1 - u) * (1 - v) * e[0] + u * (1 - v) * e[1] + u * v * e[2] + (1 - u) * v * e[3]
    fuera = U._unitario(np.array([ojal_[0], ojal_[1], 0.0]))
    S = ojal_ * [1.0, 1.0, 0.0] + 80.0 * fuera
    objetos.append(palo("estaca", S - 2.0 * fuera - 10.0 * Z, S + 5.0 * fuera + 38.0 * Z, ESTACA_R))
    l.objetos = l.objetos + objetos
    l.copias = l.copias + [("amarres", "amarre-cuadrado", "real", [M.tolist() for M in juntas])]
    ancla = U.anclas_comedor(l)[1]
    union = (np.asarray(l.lona["esquinas"][3]) + ancla) / 2 - ESCOTA_COMBA * Z
    l.nudos = [("farol", "ocho-doble", {"gaza": gaza.tolist(), "giro": giro, "x": FAROL_X}),
               ("escota", "vuelta-de-escota", {"ancla": ancla.tolist()}),
               ("algodon", "refuerzo-de-cabo", {"ojal": OJAL_ALGODON})]
    punta = ojal_ + 5.0 * fuera - 14.0 * Z
    l.focos = {**l.focos, "ocho-doble": [FAROL_X, 0.0, MOSQ_ARRIBA + 9.0], "vuelta-de-escota": union.tolist(),
               "refuerzo-de-cabo": punta.tolist()}
    l.hierba = l.hierba + [(float(S[0]), float(S[1])), (px, -py)]
    l.tomas = [
        Toma("lugares-comedor", "El comedor de T19, de lejos",
             "El toldo con todo lo de las escenas: la mesa de palos bajo el toldo, con un amarre cuadrado en cada junta, "
             "tazas y el termo encima; el farol, colgado sobre la mesa; a la derecha, la cuerda del árbol C con la "
             "vuelta de escota, y a la izquierda, la cuerda de algodón del ojal de en medio del borde, atada a su estaca.",
             camara={"pos": (-300.0, 700.0, 190.0), "mira": (-20.0, 60.0, 115.0)}, fov=42.0),
        Toma("lugares-comedor-mesa", "La mesa y el farol",
             "La mesa de palos, más chica y baja que la de la cocina (0,9 × 0,6 m y 65 cm de alto), con sus ocho amarres "
             "cuadrados, tres tazas y el termo (31 cm). El farol cuelga sobre ella, 11 cm arriba del tablero. Se ve "
             "desde la punta del árbol B, donde la lona no tapa.",
             cerca={"mira": (0.0, 0.0, 100.0), "dist": 260.0, "elev": 12.0, "giro": -70.0}, fov=36.0),
        Toma("lugares-comedor-farol", "El ocho doble, el mosquetón y el farol, de cerca",
             "El cordel baja de la cumbrera y termina en la copia del ocho doble apretado, con la gaza abajo; en ella, el "
             "mosquetón de aluminio (10 × 6 cm), y en él, el asa del farol (Lantern_01, de 29 cm con el asa), de través: "
             "la barra pasa por adentro de la punta del asa. El farol entero sale en la toma de la mesa.",
             cerca={"mira": (FAROL_X, 0.0, 149.0), "dist": 105.0, "elev": 8.0, "giro": -55.0}, fov=34.0),
        Toma("lugares-comedor-escota", "La vuelta de escota, de cerca",
             "La cuerda de 12 mm de la esquina no alcanza el árbol C: hace el seno de la vuelta de escota, y el cordel de "
             "8 mm la rodea y sigue hasta el árbol, donde da una vuelta. La copia es la vuelta de escota apretada de la "
             "ficha, con la cara hacia un lado.",
             cerca={"mira": tuple(union), "dist": 95.0, "elev": 8.0, "giro": 71.0}, fov=34.0),
        Toma("lugares-comedor-algodon", "La cuerda de algodón y su refuerzo, de cerca",
             "La cuerda de algodón de 12 mm sube de su estaca, pasa por el ojal de en medio del borde de abajo arriba y "
             "cuelga del otro lado, con la copia del refuerzo de cabo en la punta (el cordel de 2 mm).",
             cerca={"mira": tuple(punta), "dist": 75.0, "elev": 8.0, "giro": -10.0}, fov=34.0),
    ]
    return l


DIAGONAL_Z = 38.0      # d: la altura del cruce de las diagonales
DIAGONAL_LARGO = (46.0, 37.0)   # d: hasta dónde llega cada diagonal, en y desde el cruce: abajo, enterrada junto a la
                                # pata; arriba, antes de los amarres de los travesaños largos


def cocina() -> Lugar:
    """La cocina de los pilotos (`utileria.cocina`) con lo de T19, todo agregado después de lo que ya tenía:
    - las dos diagonales, en el lado corto de las patas 1 y 3 y por dentro de ellas, cruzadas en ángulo recto, como
      los palos de la ficha del amarre diagonal, con su copia en el cruce. En un lado largo (1,2 × 0,75 m) se cruzarían
      a unos 60°, y la copia es la de la ficha, a 90°;
    - la tabla de picar en la mesa, en el hueco que dejan las ollas;
    - el balde, junto al poste de la repisa, con el asa caída, y el bidón, del otro lado del saco;
    - el saco de manta lleno, con la copia del constrictor en la boca, con su cara hacia el sol."""
    from .anfitrion import Cruz, Poste
    from .spec import cargar
    l = _de_piloto(U.cocina())
    cruz = Cruz(cargar("amarre-diagonal").anfitrion)
    r = cruz.radio
    pata = l.objeto("pata-1").datos
    x1 = pata["a"][0] + pata["r"] + r          # la primera diagonal toca las patas por dentro
    abajo, arriba = DIAGONAL_LARGO
    d1, d2 = np.array([0.0, 1.0, 1.0]) / math.sqrt(2), np.array([0.0, 1.0, -1.0]) / math.sqrt(2)
    c1, c2 = np.array([x1, 0.0, DIAGONAL_Z]), np.array([x1 + cruz.zt - cruz.zb, 0.0, DIAGONAL_Z])
    k = math.sqrt(2)
    objetos = [palo("diagonal-1", c1 - abajo * k * d1, c1 + arriba * k * d1, r),
               palo("diagonal-2", c2 + abajo * k * d2, c2 - arriba * k * d2, r)]
    # El palo de abajo de la ficha (a lo largo de y, en z = zb) es la diagonal 1 y el de arriba (a lo largo de x, en
    # z = zt), la 2; z de la ficha va de una a otra, hacia adentro de la mesa.
    R = np.column_stack([d2, d1, [1.0, 0.0, 0.0]])
    diagonal = _matriz(R, c1 - R @ [0.0, 0.0, cruz.zb])
    tablero = l.objeto("tablero-1").datos
    objetos.append(modelo("tabla-de-picar", TABLA_DE_PICAR, (-22.0, 36.0, tablero["a"][2] + tablero["r"])))
    objetos += balde("balde", (-115.0, 215.0, -2.0), giro=46.0)
    # El bidón, del otro lado del saco: así entra entero en las dos tomas y no tapa nada.
    objetos += [modelo("bidon", BIDON, (-150.0, 110.0, -2.0), giro=30.0), saco("saco", (-140.0, 160.0, -2.5))]
    poste = Poste(cargar("constrictor").anfitrion)
    sol = U.sol_en_planta(l)
    frente = np.array([sol[0], sol[1], 0.0])
    h = np.cross(frente, Z)
    # x de la ficha (el poste) va a lo largo de la boca, hacia arriba; quien ata (-y) mira al sol.
    Rc = np.column_stack([Z, np.cross(h, Z), h])
    boca = np.array([-140.0, 160.0, -2.5 + sum(SACO_BOCA) / 2])
    constrictor = _matriz(Rc, boca - Rc @ [0.0, 0.0, poste.zc])
    l.objetos = l.objetos + objetos
    l.nudos = [("diagonal", "amarre-diagonal", {"matriz": diagonal.tolist()}),
               ("constrictor", "constrictor", {"matriz": constrictor.tolist(), "centro": [0.0, 0.0, poste.zc],
                                               "recorte": 9.0})]
    l.focos = {**l.focos, "amarre-diagonal": ((c1 + c2) / 2).tolist(), "constrictor": boca.tolist()}
    l.hierba = l.hierba + [(-115.0, 215.0), (-140.0, 160.0)]
    l.tomas = [
        Toma("lugares-cocina", "La cocina de T19, de lejos",
             "La mesa con las dos diagonales en su lado corto y la tabla de picar; el balde junto al poste de la repisa, "
             "el saco de manta y el bidón, con todo lo de los pilotos: la repisa con su tabla y la mesa con sus amarres.",
             camara={"pos": (-380.0, 230.0, 170.0), "mira": (-40.0, 60.0, 50.0)}, fov=42.0),
        Toma("lugares-cocina-diagonales", "Las diagonales y el amarre diagonal",
             "Dos palos de 4,8 cm por dentro de las patas del lado corto, cruzados en ángulo recto, como los de la ficha, "
             "con la copia del amarre diagonal apretado en el cruce (la de hoy: los ahorcados todavía van en banda).",
             cerca={"mira": tuple((c1 + c2) / 2), "dist": 165.0, "elev": 6.0, "giro": 60.0}, fov=34.0),
        Toma("lugares-cocina-balde", "El balde, el bidón y el saco",
             "El balde de plástico (28 × 26 cm) con el asa caída, junto al poste de la repisa; el saco de manta lleno, "
             "y del otro lado del saco, el bidón (32 cm de alto).",
             cerca={"mira": (-138.0, 195.0, 22.0), "dist": 175.0, "elev": 12.0, "giro": 20.0}, fov=34.0),
        Toma("lugares-cocina-saco", "La boca del saco, de cerca",
             "La boca del saco fruncida, del grosor del poste de la ficha, y la copia del constrictor apretado alrededor. "
             "La tela es la manta fotografiada (hessian_230), con su tejido de unos 27 cm por cuadro.",
             cerca={"mira": tuple(boca), "dist": 48.0, "elev": 10.0, "giro": 0.0}, fov=34.0),
    ]
    return l


LUGARES = {"comedor": comedor, "cocina": cocina}


def lugar(clave: str) -> Lugar:
    if clave not in LUGARES:
        raise U.UtileriaError(f"no hay un lugar de T19 «{clave}»: los que hay son {', '.join(LUGARES)}")
    return LUGARES[clave]()


def preparar(l: Lugar, carpeta: Path, aviso=print) -> dict:
    """El lugar quieto, como lo lee render/blender/lugares.py: lo de `utileria.preparar` y las copias de `Lugar.nudos`,
    con las cuerdas que salen de ellas. Todavía sin los cuadros de ninguna escena (T21e)."""
    datos = U.preparar(l, carpeta, aviso)
    for nombre, slug, p in l.nudos:
        PONER[slug](nombre, slug, p, l, datos, carpeta, aviso)
    return datos


# --------------------------------------------------------------------------
# La página de prueba
# --------------------------------------------------------------------------
def prueba(claves=CLAVES, destino: Path = DESTINO, rapido: bool = False, aviso=print) -> Path:
    """La página de prueba de los lugares de T19, en `destino`/prueba.pdf: sus tomas, como las de `utileria.prueba`,
    con EEVEE a 32 muestras y en 1920 × 1080 (con `rapido`, 8 muestras y 640 × 360)."""
    t0 = time.time()
    lugares = [lugar(c) for c in claves]
    datos = []
    for l in lugares:
        d = preparar(l, destino / l.clave / "mallas", aviso)
        d["tomas"] = [{"nombre": t.nombre, "camara": U.camara_de(l, t)} for t in l.tomas]
        datos.append(d)
    aviso(f"mallas listas en {time.time() - t0:.0f} s")
    _dibujar(datos, destino, rapido, aviso)
    return pagina(lugares, destino, rapido)


def _dibujar(datos: list[dict], destino: Path, rapido: bool, aviso=print) -> None:
    """`utileria._dibujar` con render/blender/lugares.py en lugar de render/blender/utileria.py: así nudos/utileria.py,
    que está en la huella de los pilotos, no cambia."""
    antes = U.RENDER_UTILERIA
    U.RENDER_UTILERIA = RENDER_LUGARES
    try:
        U._dibujar(datos, destino, rapido, aviso)
    finally:
        U.RENDER_UTILERIA = antes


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
            jpg = png.with_suffix(".jpg")
            Image.open(png).convert("RGB").save(jpg, quality=90)
            cabeza = (f"<h1>T19 · Los lugares: {html.escape(l.nombre.lower())}"
                      f"{' (prueba rápida)' if rapido else ''}</h1>") if primera else ""
            primera = False
            hojas.append(f"<div class='hoja'>{cabeza}<div class='toma'><img src='{jpg.name}'>"
                         f"<h2>{html.escape(t.titulo)}</h2><p>{html.escape(t.texto)}</p></div></div>")
    return _pdf_horizontal("\n".join(hojas), destino, "prueba")
