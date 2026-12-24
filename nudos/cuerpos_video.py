"""Los cuerpos que se mueven en las fallas del video (T21e y T22b): la tabla de la eslinga y los palos del
amarre, como los dibuja Blender.

En una falla con cuerpos (nudos/fallas.py), el anfitrión de la ficha no se dibuja: en su lugar van los
cuerpos, cada uno con su malla en el marco de la ficha y, en cada cuadro, con la matriz que le dio el motor
(`Cuadro.cuerpos`). La malla es la misma del anfitrión en render/escena.js (el rollizo, y la tabla con sus
cantos redondos y sus testas más oscuras), para que al cortar de un plano a otro no cambie; la tabla es la
entera, de 1 m, y no la de la ficha. Es lo mismo que hace la previa de T21e (`prueba_falla.previa_escena`),
con la madera del video.

- `mallas`: las de los cuerpos de una especificación.
- `matrices`: dónde está cada cuerpo en un cuadro con decimales del motor.
- `solidos_movidos`: la superficie de cada cuerpo donde está en el cuadro, para aplastar contra ella la
  cuerda apoyada.
- `girado`: el balde de la eslinga de barril, el de la ficha.
- `esquinas`: lo que ocupa un cuerpo, para encuadrarlo.
- `en_su_marco`: la cuerda y la cámara en el marco del cuerpo que se mueve, como las oye el foley.
"""
from __future__ import annotations

import math

import numpy as np

from .anfitrion import solido
from .spec import BASE_BARRIL

COLOR_TESTA = "#9c7650"      # la de la tabla en render/escena.js
COLOR_BALDE, COLOR_TAPA = "#f7d64a", "#f2ecdc"   # y los del barril
CURVA = 12                   # tramos de cada canto redondo de la tabla
PARTE_PALO = 0.75            # del largo de un palo, lo que encuadra un uso: sus puntas igual se ven
CERCA_PUNTA = 32.0           # d: de la tabla, lo que encuadra un uso que se mira en su punta
SIN_CUERDA = 0.99            # d: lo que baja una tabla que se zafa para apoyarse en la mesa (T21e: en el motor sus
                             # esquinas descansan a la altura de la ficha, con lugar para la cuerda por debajo)


# --------------------------------------------------------------------------
# Las mallas
# --------------------------------------------------------------------------
def _malla(nombre: str, P, N, F, rol: str = "madera") -> dict:
    from .fisica.usar import COLOR_MADERA
    return {"nombre": nombre, "cuerpo": nombre, "rol": rol, "color": COLOR_MADERA if rol == "madera" else COLOR_TESTA,
            "rugosidad": 0.62 if rol == "madera" else 0.85, "metal": 0.0, "pos": np.asarray(P, float).ravel().tolist(),
            "nor": np.asarray(N, float).ravel().tolist(), "idx": np.asarray(F, int).ravel().tolist()}


def _ejes(u) -> tuple[np.ndarray, np.ndarray]:
    """Dos ejes unitarios perpendiculares a u, que con él forman un triedro derecho: (v, w), con u = v × w."""
    u = np.asarray(u, float)
    v = np.cross([0.0, 0.0, 1.0] if abs(u[2]) < 0.9 else [1.0, 0.0, 0.0], u)
    v /= np.linalg.norm(v)
    return v, np.cross(u, v)


def _faja(n: int) -> list[tuple]:
    """Los triángulos de la faja entre el contorno de los vértices 0 a n−1 y el de los n a 2n−1. Los dos de cada
    gajo empiezan por su lado corto: `blender._muestras_solidos` reparte los puntos a lo largo de los dos lados
    que salen del primer vértice, y con los dos a lo largo, la tabla de 1 m daba 41 millones de puntos (92 s por
    cuadro) en vez de medio millón (0,5 s)."""
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j), (n + j, n + i, i)]
    return F


def cilindro(nombre: str, a, b, r: float, lados: int = 64) -> dict:
    """Un palo: un cilindro de a a b, con sus dos tapas."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    v, w = _ejes(u)
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    n = np.outer(np.cos(t), v) + np.outer(np.sin(t), w)
    P = np.vstack([a + r * n, b + r * n, a + r * n, b + r * n, [a, b]])
    N = np.vstack([n, n, np.tile(-u, (lados, 1)), np.tile(u, (lados, 1)), [-u, u]])
    F = _faja(lados)
    for i in range(lados):
        j = (i + 1) % lados
        F += [(2 * lados + j, 2 * lados + i, 4 * lados), (3 * lados + i, 3 * lados + j, 4 * lados + 1)]
    return _malla(nombre, P, N, F)


def tabla(nombre: str, tab, largo: float, x: float = 0.0) -> list[dict]:
    """La tabla entera: el perfil del tablón de la ficha, con los cantos redondos, de `x` − largo a `x`, y
    sus dos testas."""
    from .anfitrion import CANTO
    # El perfil, en (y, z), dando la vuelta de y a z: cada canto, con su normal.
    Y, Z, NY, NZ = [], [], [], []
    for cy, cz, t0 in ((tab.ay, -tab.az, -0.5), (tab.ay, tab.az, 0.0), (-tab.ay, tab.az, 0.5), (-tab.ay, -tab.az, 1.0)):
        for t in (t0 + 0.5 * np.arange(CURVA + 1) / CURVA) * math.pi:
            Y.append(cy + CANTO * math.cos(t))
            Z.append(cz + CANTO * math.sin(t))
            NY.append(math.cos(t))
            NZ.append(math.sin(t))
    n = len(Y)
    borde = np.column_stack([np.full(n, float(x)), Y, np.asarray(Z) + tab.zc])
    nor = np.column_stack([np.zeros(n), NY, NZ])
    atras = np.array([-float(largo), 0.0, 0.0])
    costado = _malla(nombre, np.vstack([atras + borde, borde]), np.vstack([nor, nor]), _faja(n))
    ex, medio = np.array([1.0, 0.0, 0.0]), np.array([[float(x), 0.0, tab.zc]])
    P = np.vstack([borde, medio, atras + borde, atras + medio])
    N = np.vstack([np.tile(ex, (n + 1, 1)), np.tile(-ex, (n + 1, 1))])
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n), (n + 1 + j, n + 1 + i, 2 * n + 1)]
    return [costado, _malla(nombre, P, N, F, "testa")]


def girado(nombre: str, perfil, color: str, lados: int = 96) -> dict:
    """Un perfil [distancia al eje, altura] girado alrededor del eje vertical, de plástico: como la LatheGeometry de
    render/escena.js, con la normal de cada punto entre las de sus dos lados."""
    P = np.asarray(perfil, float)
    d = np.diff(P, axis=0)
    n = np.column_stack([d[:, 1], -d[:, 0]])
    n = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]])
    n /= np.linalg.norm(n, axis=1)[:, None]
    t = np.linspace(0, 2 * math.pi, lados, endpoint=False)
    gira = lambda q: np.stack([np.outer(q[:, 0], np.cos(t)), np.outer(q[:, 0], np.sin(t)), np.outer(q[:, 1], np.ones(lados))], axis=2)   # noqa: E731
    F = np.vstack([np.array(_faja(lados)) + k * lados for k in range(len(P) - 1)])
    V = gira(P).reshape(-1, 3)
    F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-9]     # en el eje, la mitad no tiene área
    return {**_malla(nombre, V, gira(n), F), "rol": "plastico", "color": color, "rugosidad": 0.42}


def balde(nombre: str, a) -> list[dict]:
    """El barril de la ficha, con forma de cubeta: el cuerpo y la tapa, cortados donde los corta render/escena.js."""
    d = solido(a).datos()
    P, z = np.array(d["perfil"]), d["tapa"]
    k = int(np.argmax(P[:, 1] >= z))
    corte = P[k - 1] + (z - P[k - 1, 1]) / (P[k, 1] - P[k - 1, 1]) * (P[k] - P[k - 1])
    return [girado(nombre, np.vstack([P[:k], corte]), COLOR_BALDE), girado(nombre, np.vstack([corte, P[k:]]), COLOR_TAPA)]


def cuerpos_de(spec, mueve=()) -> list[dict]:
    """Los cuerpos de las fallas de una especificación: el balde de la eslinga de barril, de `otros_en_uso`; los palos
    paralelos, de `palos_en_uso`; los demás, de `fallas`. `mueve`, los nombres de los que se mueven: con los palos largos
    del redondo, van esos (`otros_en_uso.palos_largos`) y no los de la ficha."""
    from . import fallas, palos_en_uso
    if any(str(n).startswith("palo-largo") for n in mueve):
        from .otros_en_uso import palos_largos
        return palos_largos(spec.anfitrion)
    if spec.anfitrion.tipo == "barril":
        a = spec.anfitrion
        return [{"nombre": "balde", "a": [0.0, 0.0, BASE_BARRIL], "b": [0.0, 0.0, BASE_BARRIL + a.alto], "r": a.radio, "entero": True}]
    return (palos_en_uso if palos_en_uso.va_aqui(spec) else fallas).cuerpos_de(spec)


def mallas(spec, mueve=()) -> list[dict]:
    """Las mallas de los cuerpos de las fallas de una especificación, en el marco de la ficha: los de
    `cuerpos_de`, cada una con el nombre del `cuerpo` que es."""
    from . import fallas
    out = []
    for c in cuerpos_de(spec, mueve):
        if spec.anfitrion.tipo == "barril":
            out += balde(c["nombre"], spec.anfitrion)
        elif "r" in c:
            out.append(cilindro(c["nombre"], c["a"], c["b"], c["r"]))
        else:
            out += tabla(c["nombre"], fallas.tabla(spec.anfitrion).tab, 2 * c["medio"][0])
    return out


# --------------------------------------------------------------------------
# Dónde están
# --------------------------------------------------------------------------
def matrices(movimientos: dict | None, q: float) -> dict | None:
    """La matriz de cada cuerpo en el cuadro q (con decimales) del motor, entre dos cuadros en línea recta,
    como la cuerda; antes y después, quieto. None si no se mueve nada."""
    if not movimientos:
        return None
    out = {}
    for nombre, M in movimientos.items():
        M = np.asarray(M, float)
        x = float(np.clip(q, 0.0, len(M) - 1))
        j = min(int(x), max(len(M) - 2, 0))
        out[nombre] = M[j] if len(M) == 1 else M[j] + (x - j) * (M[j + 1] - M[j])
    return out


def movida(malla: dict, M) -> dict:
    """La malla de un cuerpo donde lo deja la matriz M, para un cuadro quieto."""
    M = np.asarray(M, float)
    P, N = (np.reshape(malla[k], (-1, 3)) @ M[:3, :3].T for k in ("pos", "nor"))
    return {**malla, "pos": (P + M[:3, 3]).ravel().tolist(), "nor": N.ravel().tolist()}


def al_zafarse(spec, X, M, cae: int, toca: int) -> np.ndarray:
    """Las matrices M de una tabla que se zafa, como se ven: desde que la cuerda X ya no la abraza
    (`fallas.ZAFADA`, a partir del cuadro `cae`) baja SIN_CUERDA, de a poco hasta el golpe (`toca`), y se queda
    ahí. Sin eso, al caer quedaba a 8 mm de la mesa, con su sombra por debajo (T21e, 30 nov)."""
    from . import fallas
    M = np.array(M, float)
    tab = fallas.tabla(spec.anfitrion).tab
    sale = next((j for j in range(cae, toca) if abs(fallas.abraza(X[j], M[j], tab)) < fallas.ZAFADA), None)
    if sale is not None:
        M[:, 2, 3] -= SIN_CUERDA * np.clip((np.arange(len(M)) - sale) / (toca - sale), 0.0, 1.0)
    return M


def solidos_movidos(solidos: list, nombres: list, cuerpos: dict | None) -> list:
    """Las muestras de cada sólido (`blender._muestras_solidos`) donde está su cuerpo en el cuadro; las de
    un sólido que no se mueve, tal cual."""
    if not cuerpos:
        return solidos
    out = []
    for (P, N), nombre in zip(solidos, nombres):
        M = cuerpos.get(nombre)
        if M is not None:
            R, t = np.asarray(M, float)[:3, :3], np.asarray(M, float)[:3, 3]
            P, N = P @ R.T + t, N @ R.T
        out.append((P, N))
    return out


def esquinas(spec, M: np.ndarray | None = None, nombre: str | None = None, cerca: float | None = None,
             parte: float = 1.0) -> np.ndarray:
    """Lo que ocupa un cuerpo con la matriz M: las ocho esquinas de una tabla (con `cerca`, solo las de ese
    tramo de su punta) o las dos puntas de un palo, con su radio (con `parte`, las de esa parte de su largo; el balde y los
    palos largos se ven siempre enteros)."""
    c = next(x for x in cuerpos_de(spec, (nombre,)) if nombre in (None, x["nombre"]))
    if "r" in c:
        parte = 1.0 if c.get("entero") else parte
        a, b = np.asarray(c["a"], float), np.asarray(c["b"], float)
        a, b = (a + b) / 2 + (a - b) / 2 * parte, (a + b) / 2 + (b - a) / 2 * parte
        v, w = _ejes((b - a) / np.linalg.norm(b - a))
        P = np.array([p + s * c["r"] * e for p in (a, b) for e in (v, w) for s in (-1, 1)])
    else:
        (x, y, z), (mx, my, mz) = c["centro"], c["medio"]
        x0 = max(x - mx, x + mx - cerca) if cerca else x - mx
        P = np.array([(a, y + s * my, z + t * mz) for a in (x0, x + mx) for s in (-1, 1) for t in (-1, 1)])
    if M is not None:
        M = np.asarray(M, float)
        P = P @ M[:3, :3].T + M[:3, 3]
    return P


def en_su_marco(X, camara: dict, cuerpos: dict) -> tuple[np.ndarray, dict]:
    """La cuerda y la cámara en el marco del cuerpo que se mueve: si la cuerda va con él, no se desliza
    sobre su madera."""
    M = np.asarray(next(iter(cuerpos.values())), float)
    local = lambda p: (np.asarray(p, float) - M[:3, 3]) @ M[:3, :3]   # noqa: E731
    return local(X), {**camara, "pos": local(camara["pos"]), "target": local(camara["target"])}
