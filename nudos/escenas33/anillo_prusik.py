"""«En la práctica» del pescador doble: el anillo del prusik (`anillo-del-prusik`).

Un cordino de 5,3 mm agarra la cumbrera con el prusik y pasa por el ojal de la esquina de A del toldo; el pescador doble une sus dos
puntas y lo cierra en anillo. Lo que se ve (los planos aprobados, `planos.PLANOS`):
1. **Los pasos,** delante de la cumbrera, entre el prusik y el ojal: el atado del video, a escala del cordino. La mesa de la ficha
   queda parada, con su cara hacia las tomas. El chicote que espera su turno cuelga; en la ficha está doblado en la mesa.
2. **Apretar:** el prusik se corre hacia el árbol, la esquina del toldo se tensa, y el anillo tira: los dos nudos se juntan y se
   traban. Empieza con los nudos ya acomodados (`EMPIEZA`), en un corte que ningún plano muestra: el cordino pasa de 203 a 154 d.
   Lo que sale de los nudos antes no cabe en el anillo; en la mano se recoge por los chicotes y se recorta.
3. **Viento:** el del as de guía. El ojal se mueve hacia las tomas y el anillo va derecho a él; el nudo va en esa línea.

El toldo, la cumbrera y los dos prusiks son los del as de guía (`comedor`). En ellos el nudo va del otro lado de la cumbrera; aquí
va del lado de las tomas, porque es el que se mira.

La pieza: la cuerda del as de guía en `X`, que es la cumbrera; el cordino entero en `cuerdas["cordino"]`, de un chicote al otro, y el
anillo del prusik de B (`ANILLO_B`), con el grosor del cordino en `datos["grosores"]`.
"""
from __future__ import annotations

import math

import numpy as np

from .. import utileria as U
from . import comedor as Co
from . import puesto as P
from .esquina import ANILLO_B, H, redondo

ESCENA = "anillo-del-prusik"
EMPIEZA = 6.8           # d de la ficha: lo que a cada firme le falta por salir de su nudo cuando se empieza a apretar
TIRA_S, QUIETO_S = 3.0, 1.0     # s: lo que tarda en apretarse, y lo que se queda quieto antes del viento
# Mientras se ata, con las vueltas abiertas, y desde que se aprieta:
DEL_OJAL = (14.6, 10.5) # d: del ojal al medio del nudo. Apretado cabe más cerca, y ahí mira `anillo-cerca`
FIRMES = (9.2, 5.6)     # d: del medio del nudo a donde sus firmes salen hacia el anillo
PASA = 1.9              # d: y lo que tardan en llegar a él
TIRANTE = 5.0           # d: apretado, el que va al prusik llega de a poco: tirante, no hace escalón
ALTO = (0.7, 1.1)       # d: los firmes, arriba del eje de la cumbrera
FRENTE = (0.55, 0.55)   # d: y el plano de la ficha, delante de él
OJAL_QUIETO = (0.65, 0.15)      # d: dónde va el ojal sin viento, desde el eje de la cumbrera: arriba y hacia las tomas
SALE_EN = 6.0           # d: del medio del prusik a donde el anillo sale de él. De ahí al ojal, con carga, va derecho
LEJOS = (14.0, 19.0, 2.2)       # d de la ficha: más allá de los nudos, el chicote que la mano lleva pasa por delante del anillo
CUELGA_EN = 9.0         # d de la ficha: del medio del nudo a donde el chicote que espera empieza a doblar hacia abajo
DOBLA = 2.4             # d de la ficha: con qué radio
CRUZA = 1.15            # d de la ficha: lo que el que cruza el otro firme pasa por delante de él
LEVANTA = {"a": 160, "b": 231}  # cuadros del atado: en cuántos la mano toma el chicote y lo lleva a donde el paso ya lo tiene


def partir(X) -> int:
    """El atado trae las dos puntas seguidas, cada una del firme al chicote: el primer nodo de la segunda."""
    return int(np.linalg.norm(np.diff(np.asarray(X, float), axis=0), axis=1).argmax()) + 1


def _angulos(Q) -> tuple[np.ndarray, np.ndarray]:
    """Las direcciones de la cuerda Q en el plano de la ficha (sin saltos) y el largo de cada tramo en él."""
    d = np.diff(np.asarray(Q, float)[:, :2], axis=0)
    return np.unwrap(np.arctan2(d[:, 1], d[:, 0])), np.linalg.norm(d, axis=1)


def _de_angulos(Q, a, z, largo) -> np.ndarray:
    """La cuerda que sale de donde sale Q con las direcciones `a`, con sus alturas `z` y tramos de `largo`."""
    dz = np.diff(z)
    ll = np.sqrt(np.maximum(largo ** 2 - dz ** 2, 0.0))
    xy = np.vstack([[0.0, 0.0], np.cumsum(np.column_stack([ll * np.cos(a), ll * np.sin(a)]), axis=0)])
    return np.column_stack([np.asarray(Q, float)[0, :2] + xy, z])


def colgado(Q, cruza: bool) -> np.ndarray:
    """La cuerda Q de la ficha (del firme al chicote, con el chicote doblado en la mesa) con el chicote colgando desde
    `CUELGA_EN`: dobla con `DOBLA` y baja derecho. El que `cruza` el firme del otro pasa por delante de él."""
    Q = np.asarray(Q, float)
    a, _ = _angulos(Q)
    largo = np.linalg.norm(np.diff(Q, axis=0), axis=1)
    lado = float(np.sign(Q[int(0.3 * len(Q)), 0] - Q[0, 0]))           # hacia dónde va el firme: 1, a la derecha
    i = int(np.argmax(lado * Q[:, 0] > CUELGA_EN))
    s = np.concatenate([[0.0], np.cumsum(largo)])
    medio = (s[1:] + s[:-1]) / 2
    # Hacia abajo: a la derecha, -90° desde 0; a la izquierda, 270° desde 180°.
    abajo = a[i] - lado * math.pi / 2 * np.clip((medio - s[i]) / (DOBLA * math.pi / 2), 0.0, 1.0)
    z = Q[:, 2].copy()
    z[i:] = z[i]
    if cruza:
        z = z + CRUZA * P.suave((s - s[i] + 5.0) / 5.0)
    return _de_angulos(Q, np.where(np.arange(len(a)) < i, a, abajo), z, largo)


def levanta(cuelga, llega, w: float) -> np.ndarray:
    """La cuerda entre `cuelga` y `llega`: cada tramo gira de la dirección que tenía a la que va a tener."""
    if w <= 0.0 or w >= 1.0:
        return np.asarray(cuelga if w <= 0.0 else llega, float)
    (a, _), (b, _) = _angulos(cuelga), _angulos(llega)
    b = b + 2 * math.pi * round((a[0] - b[0]) / (2 * math.pi))
    A, B = np.asarray(cuelga, float), np.asarray(llega, float)
    largo = np.linalg.norm(np.diff(B, axis=0), axis=1)
    return _de_angulos((1 - w) * A[:1] + w * B[:1], (1 - w) * a + w * b, (1 - w) * A[:, 2] + w * B[:, 2], largo)


def con_los_que_esperan(Xs: list, fases: dict) -> list[tuple[np.ndarray, np.ndarray]]:
    """Las dos puntas en cada cuadro del atado, con el chicote que espera su turno colgando: el de A empieza en el paso 2, y el de
    B, en el 5."""
    j = partir(Xs[0])
    A, B = ([np.asarray(x, float)[q] for x in Xs] for q in (slice(0, j), slice(j, None)))
    for lista, paso, nombre in ((A, "paso 2", "a"), (B, "paso 5", "b")):
        k0, n = int(fases[paso][0]), LEVANTA[nombre]
        for k in range(k0 + 1):
            lista[k] = colgado(lista[k], nombre == "b")
        cuelga, llega = lista[k0], lista[k0 + n]
        for k in range(k0 + 1, k0 + n):
            lista[k] = levanta(cuelga, llega, float(P.suave((k - k0) / n)))
    return list(zip(A, B))


def el_prusik(ap: dict, k: int, i: float, cumbrera) -> list[list]:
    """Los dos prusiks del as de guía en su cuadro k, con el de A en el nodo i de la cumbrera, con decimales."""
    j = int(i)
    X = np.asarray(ap["X"][k], float)
    X = X[:-1] + (i - j) * (X[1:] - X[:-1])             # corrida, para que ese punto sea su nodo j
    otro = {**ap, "prusiks": {**ap["prusiks"], "a": j}}
    (_, A), (_, B) = U.prusiks_cuadro(otro, k, X, (np.asarray(cumbrera, float), ap["prusiks"]["b"]))
    return [[sin_esquina(q) if m == 0 else q for m, (q, _) in enumerate(p)] for p in (A, B)]


def sin_esquina(Q) -> np.ndarray:
    """El anillo cerrado Q sin la esquina que hacía en su ojal (`esquina.redondo`): dos veces, con sus nodos parejos en cada una."""
    for _ in range(2):
        Q = redondo(_parejos(Q, int(round(P.largo(Q) / H)) + 1))
    return Q


def _parejos(C, n: int) -> np.ndarray:
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    t = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(t, s, np.asarray(C)[:, c]) for c in range(3)])


def cerrar(anillo, a, b, C, G, i: float, aprieta: bool) -> np.ndarray:
    """El cordino entero, de chicote a chicote: el `anillo` del prusik de A (cerrado, de `utileria`), abierto en el tramo de las tomas
    para que ahí vaya el nudo: `a` y `b`, sus dos puntas en la ficha, del firme al chicote. C es la cumbrera, con el prusik en su nodo
    `i`, y G, el ojal."""
    C = np.asarray(C, float)
    O = U.punto_en(C, i)
    t = _u(U.punto_en(C, i - 60) - O)                   # a lo largo de la cumbrera, hacia el toldo
    ojal, e, alto, frente = (x[int(aprieta)] for x in (DEL_OJAL, FIRMES, ALTO, FRENTE))
    centro = float((G - O) @ t) - ojal
    # El medio del nudo: el punto de la cumbrera a su altura, y ahí el marco de la ficha, con su cara hacia las tomas.
    cerca = C[max(int(i) - 400, 0):int(i) + 1]
    u = (cerca - O) @ t
    eje = lambda v: np.array([np.interp(v, u[::-1], cerca[::-1, c]) for c in range(3)])       # noqa: E731
    x = _u(eje(centro - e) - eje(centro + e))
    n = _u(np.cross(x, [0.0, 0.0, 1.0]))
    arriba = np.cross(n, x)
    # El viento lleva el ojal hacia las tomas, y el anillo, tirante, va derecho del prusik a él: el nudo va en esa línea.
    lleva = np.zeros(3)
    if aprieta:
        g = G - eje((G - O) @ t)
        lleva = (g @ arriba - OJAL_QUIETO[0]) * arriba + (g @ n - OJAL_QUIETO[1]) * n
    va = lambda v: eje(v) + (v - SALE_EN) / ((G - O) @ t - SALE_EN) * lleva                  # noqa: E731
    c = va(centro)
    x = _u(va(centro - e) - va(centro + e))
    n = _u(n - (n @ x) * x)
    R = np.column_stack([x, np.cross(n, x), n])

    def en(Q):
        z = LEJOS[2] * P.suave((np.abs(Q[:, 0]) - LEJOS[0]) / (LEJOS[1] - LEJOS[0]))
        return c + (U.CORDINO * (Q + np.outer(z, [0.0, 0.0, 1.0])) + [0.0, alto, frente]) @ R.T
    # Los firmes, hasta donde salen del nudo.
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[int(np.argmax(a[:, 0] > -e / U.CORDINO)):], b[int(np.argmax(b[:, 0] < e / U.CORDINO)):]
    a, b = en(a), en(b)
    # El tramo del anillo que va del lado de las tomas: lo último de él, del ojal al prusik.
    Q = np.asarray(anillo, float)
    v = (Q - O) @ t
    d = int(np.flatnonzero(v > (G - O) @ t - 2.2)[-1])
    j_ojal = d + int(np.argmax(v[d:] < centro + e + PASA))
    j_prusik = d + int(np.argmax(v[d:] < centro - e - (TIRANTE if aprieta else PASA)))
    lejos = np.vstack([Q[j_ojal::-1], Q[-2:j_prusik - 1:-1]])       # del nudo al ojal, al prusik y de vuelta
    une = lambda p, tp, q, tq: P.curva(p, tp, q, tq, n=60)          # noqa: E731
    sale = une(a[0], _u(a[0] - a[3]), lejos[0], _u(lejos[4] - lejos[0]))
    entra = une(lejos[-1], _u(lejos[-1] - lejos[-5]), b[0], _u(b[3] - b[0]))
    return np.vstack([a[::-1], sale[1:-1], lejos, entra[1:-1], b])


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def al_apretar(Xs: list, fases: dict) -> list:
    """Los cuadros del atado mientras se aprieta: de donde a los firmes les falta salir `EMPIEZA`, al final. Salen parejo, y van
    entre dos cuadros del atado."""
    j = partir(Xs[0])
    k0, k1 = (int(v) for v in fases["apretar"])
    sale = np.array([(np.asarray(Xs[k])[j, 0] - np.asarray(Xs[k])[0, 0]) / 2 for k in range(k0, k1 + 1)])
    sale = np.maximum.accumulate(sale)
    n = int(round(TIRA_S * P.FPS))
    va = sale[-1] - EMPIEZA * (1.0 - P.suave(np.arange(n + 1) / n))
    out = []
    for v in va:
        q = float(np.interp(v, sale + 1e-9 * np.arange(len(sale)), np.arange(len(sale))))
        i = min(int(q), len(sale) - 2)
        X0, X1 = (np.asarray(Xs[k0 + m], float) for m in (i, i + 1))
        out.append((X0 + (q - i) * (X1 - X0), float(sale[-1] - v)))
    return out


def armar(Xs: list, fases: dict, fallas: list, ap: dict, aviso=print) -> Co.ConToldo:
    """La escena con los cuadros del atado `Xs` (las dos puntas del cordino, cada una del firme al chicote, con sus fases y sus fallas)
    y el toldo del as de guía."""
    f_ap = ap["fases"]
    k1, k2, k3 = int(f_ap["tensar el toldo"][0]) + 1, *(int(v) for v in f_ap["viento"])
    a = float(ap["prusiks"]["a"])
    j = partir(Xs[0])
    n_atado = int(fases["paso 6"][1]) + 1
    aprieta = al_apretar(Xs, fases)
    aprieta += [aprieta[-1]] * int(round(QUIETO_S * P.FPS))
    m = len(aprieta)
    # El toldo: quieto mientras se ata, se tensa mientras el nudo se aprieta, y el viento.
    tensa = np.rint(k1 + (k2 - k1) * np.linspace(0.0, 1.0, m)).astype(int).tolist()
    estado = [k1] * n_atado + tensa + list(range(k2 + 1, k3 + 1))
    cumbrera = Co.cuerda(ap, "cumbrera", estado)
    h = float(np.median(np.linalg.norm(np.diff(np.asarray(ap["X"][k1], float), axis=0), axis=1)))

    cordino, partes_b = [], []
    # Los pasos.
    ojal = lambda k: U.ojales_en(ap, k)[0][0]            # noqa: E731
    A, B = el_prusik(ap, k1, a, cumbrera[0])
    G = ojal(k1)
    for qa, qb in con_los_que_esperan(Xs[:n_atado], fases):
        cordino.append(cerrar(A[0], qa, qb, ap["X"][k1], G, a, False))
        partes_b.append(B)
    aviso(f"  los pasos: {n_atado} cuadros")
    # Apretar y el viento. El cordino mide siempre lo mismo: lo que sale del nudo lo toma el prusik al correrse.
    final = None
    for q in range(m - 1, -1, -1):
        k, (X, falta), G = tensa[q], aprieta[q], ojal(tensa[q])
        i = a - U.CORDINO * falta / h
        for _ in range(5):
            A, B = el_prusik(ap, k, i, cumbrera[n_atado + q])
            Q = cerrar(A[0], X[:j], X[j:], ap["X"][k], G, i, True)
            mide = P.largo(Q)
            final = mide if final is None else final
            if falta == 0.0 or abs(mide - final) < 0.05:
                break
            i -= (mide - final) / 2 / h                  # más cerca del toldo, si sobra
        cordino.insert(n_atado, Q)
        partes_b.insert(n_atado, B)
    aviso(f"  apretar: {m} cuadros")
    X = aprieta[-1][0]
    for c, k in zip(cumbrera[n_atado + m:], range(k2 + 1, k3 + 1)):
        A, B = el_prusik(ap, k, a, c)
        cordino.append(cerrar(A[0], X[:j], X[j:], ap["X"][k], ojal(k), a, True))
        partes_b.append(B)
    aviso(f"  el viento: {k3 - k2} cuadros")

    F = len(cordino)
    f = {p: tuple(int(v) for v in fases[p]) for p in (f"paso {q}" for q in range(1, 7))}
    f["apretar"] = (n_atado, n_atado + m - 1)
    f["viento"] = (n_atado + m - 1, F - 1)
    X = [np.asarray(ap["X"][e], np.float32) for e in estado]
    largos = np.array([P.largo(q) for q in cordino])
    nodos = int(round(largos.max() / H)) + 1
    cordino = np.stack([_parejos(q, nodos) for q in cordino])
    cuerdas = {"cumbrera": {"desde": 0, "pos": cumbrera}, "cordino": {"desde": 0, "pos": cordino.astype(np.float32)}}
    for q, nombre in enumerate(ANILLO_B):
        lista = [p[q] for p in partes_b]
        nn = int(round(max(P.largo(p) for p in lista) / H)) + 1
        cuerdas[nombre] = {"desde": 0, "pos": np.stack([_parejos(p, nn) for p in lista]).astype(np.float32)}
    for q in Co.LADOS:
        cuerdas[q] = {"desde": 0, "pos": Co.cuerda(ap, q, estado)}

    con_quiebre, peor = P.quiebres(X, {"cordino": cuerdas["cordino"]}, F, [("cordino", False)], atado=n_atado)
    fallas = list(fallas) + con_quiebre
    # El cordino no entra en la cumbrera, y del apretado en adelante no cambia de largo.
    toca = [de_la_cumbrera(cordino[k], X[k]) for k in range(0, F, 6)]
    toca, donde = min((v, 6 * q) for q, v in enumerate(toca))
    if toca < (1.0 + U.CORDINO) / 2 - ENTRA:
        fallas.append(f"el cordino entra {(1.0 + U.CORDINO) / 2 - toca:.2f} d en la cumbrera en el cuadro {donde}")
    cambia = float(largos[n_atado:].max() / largos[n_atado:].min() - 1.0)
    if cambia > 0.02:
        fallas.append(f"el cordino cambia de largo: {100 * cambia:.1f} %")
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cordino": [round(float(v), 1) for v in largos[[0, n_atado, -1]]],
               "cambia": round(100 * cambia, 2), "de_la_cumbrera": [round(toca, 2), donde], "quiebres": peor,
               "quiebre": max((v for q, (v, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0)}
    fino = {q: U.CORDINO for q in ("cordino", *ANILLO_B)}
    pos = ap["deformables"]["toldo"]["pos"]
    return Co.ConToldo(X, f, fallas, medidas, cuerdas=cuerdas,
                       datos={"estilos": {**dict.fromkeys(fino, "real-claro"), "lado-poste": "real", "lado-arbol": "real"},
                              "grosores": {**fino, "lado-arbol": 1.5}},
                       deformables=Co.lona(ap, [pos[e] for e in estado]))


ENTRA = 0.12            # d: más que esto del cordino dentro de la cumbrera se ve


def de_la_cumbrera(Q, C) -> float:
    """Lo más cerca que está el cordino Q del eje de la cumbrera C."""
    from scipy.spatial import cKDTree
    C = np.asarray(C, float)
    C = C[C[:, 0] < Q[:, 0].max() + 5.0]
    fina = _parejos(C, 6 * len(C))
    return float(cKDTree(fina).query(np.asarray(Q, float))[0].min())


def escena(spec, modelo, tramos, aviso=print) -> Co.ConToldo:
    """La escena del pescador doble con los tramos de su atado."""
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar([np.asarray(x, float) for x in Xs], fases, fallas, Co.piloto(), aviso)
