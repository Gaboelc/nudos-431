"""«En la práctica» del ballestrinque: el perímetro de estacas alrededor de la tienda (`perimetro-de-estacas`).

Lo que se ve (los planos aprobados el 8 dic, `tasks/t/planos-33.md`, y su diseño, `tasks/t/practica.md`):
1. **Los pasos y el apretado,** en la estaca 2, la del medio del lado −y (la de las tomas «estaca» y «estaca-cerca»):
   el atado del video puesto en la estaca (`puesto`). La cuerda viene ya tensa desde la estaca 1, donde su principio
   está atado; lo que sigue del chicote está en la mano.
2. **Llevar y tensar:** la mano lleva la cuerda a la estaca 3 (`LLEVAR`), la levanta, todavía floja (`FLOJA`), y tira de
   ella con el motor (`tensar`) hasta que queda tensa (`COMBA`). Todavía no la ata; el ballestrinque de la 2 no se corre.
3. **Las otras estacas,** en cámara rápida: ata la 3 y, en cada una de las que siguen, la mano lleva la cuerda y la va
   dejando en la tierra (`CAMINAR`), la tensa hasta su comba (`LEVANTAR`) y ata el ballestrinque, con los mismos cuadros
   del atado `RAPIDO` veces más rápido, en el orden de la cuerda: 4, 5, 6, 7, 8 y 1. En la 1 quedan dos juntos, el del
   principio y, debajo, el del final, cada uno con su chicote (Gabriel, 21 dic: «A, pero también el perímetro»).

Cada tramo queda tenso antes de cerrar el nudo de su estaca, y con sus dos nudos hechos ya no se mueve (`quietos`): una
vez hechos, en la vida real no se puede tensar la cuerda (Gabriel, 23 dic).

Los ballestrinques quedan como la copia del lugar (`lugares._poner_perimetro`): el poste de la ficha es la estaca, y
el nudo gira alrededor de ella para que sus dos puntas vayan hacia las estacas de al lado. Aquí el firme va siempre
hacia la estaca de antes y el chicote hacia la de después, porque la cuerda corre en ese orden.

La pieza: la cuerda del ballestrinque de la estaca 2 en el mundo (`X`) y las demás en `cuerdas`: «principio» (el nudo
con que empieza, en la estaca 1), «llega» (de la 2 a él), «tramo-<k>-<k+1>» (de cada nudo al siguiente) y «nudo-<k>» (el ballestrinque de cada otra estaca), cada una
desde el cuadro en que aparece, con NaN en los nodos que todavía están en la mano.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "perimetro-de-estacas"
FOCAL = 2                # la estaca de las tomas de cerca
ORDEN = (3, 4, 5, 6, 7, 8, 1)   # las otras, en el orden de la cuerda
CAMINAR = 1.2            # s: la mano lleva la cuerda a la estaca siguiente
LLEVAR = 3.0             # s: y a la 3, que se ve a velocidad real
SUBE_COLA = 0.25         # la parte del caminar en que la mano levanta la cola del nudo hacia la estaca siguiente,
                         # antes de llevarla: así la cuerda sale de la cola derecho hacia la mano
LEVANTAR = 0.4           # s: y la levanta y la tensa hasta su comba
RAPIDO = 12              # los ballestrinques de las otras estacas se atan esto más rápido
LEVANTA_MANO = 30.0      # d: lo que sube la mano a medio camino
MANO_CURVA = 15.0        # d: las asas de la cuerda acostada: dobla enseguida hacia la tierra
ACOSTADA = 0.6           # la comba de la cuerda acostada, por el largo del tramo: llega a la tierra
MANO_TENSA = 10.0        # d: las asas de la cuerda tensa: dobla al salir del nudo y sigue derecha
COMBA = 3.0              # d: la de los demás tramos, igual a la del tensado (Gabriel, 23 dic: «Todos tensos»); la del
                         # lugar, `lugares.PERIMETRO_COMBA`, sigue en 6
FLOJA = 20.0             # d: la comba de la cuerda entre la estaca 2 y la 3 antes de tensarla
TENSA_FUERZA = 9.0       # N: lo que tira la mano
TENSA_AIRE = 3e-6        # N·s/d por nodo: casi sin aire (Gabriel, 22 dic: «El de la derecha»): la cuerda queda tensa en 3,2 s y
                         # con 3,0 d de comba; con el de `usar`, en 6,4 s y con 5,9
TENSA_MAXIMO = 8.0       # s: lo más que dura tensar
H_TRAMO = 1.5            # d: entre nodo y nodo de las cuerdas de un nudo a otro
JUNTOS = 2.2             # d: en la estaca 1, el nudo del principio queda esto más arriba de la cuerda, y el del final, más
                         # abajo: encima, el chicote que cuelga mientras se ata pasaba por el del principio
CHICOTE = 8.0            # d: lo que se alargan los chicotes de esos dos nudos: el de la ficha termina a 7 d de la estaca
SUELTA = 0.6             # el chicote del final sale de la mano en lo que queda de su atado desde esta parte


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def matrices(Xf, i_f: int, i_c: int, zc: float, pies: list, alto: float) -> list[np.ndarray]:
    """La matriz del ballestrinque terminado Xf en cada estaca (con el pie en `pies`, en el orden de la cuerda): el
    eje del poste de la ficha (x) es el de la estaca, el centro del nudo queda a `alto`, el firme sale hacia la
    estaca de antes y el chicote hacia la de después (`lugares._poner_perimetro`, con el reparto fijo)."""
    Z = np.array([0.0, 0.0, 1.0])
    ang = [math.atan2(s[2], s[1]) for s in (P.salida(Xf, i_f, -1), P.salida(Xf, i_c, +1))]
    n = len(pies)
    out = []
    for k, e in enumerate(pies):
        antes, despues = (math.atan2(*(np.asarray(pies[(k + d) % n]) - e)[[1, 0]]) for d in (-1, 1))
        dif = np.array([antes - ang[0], despues - ang[1]])
        phi = math.atan2(np.sin(dif).sum(), np.cos(dif).sum())
        u = np.array([math.cos(phi), math.sin(phi), 0.0])
        R = np.column_stack([Z, u, np.cross(Z, u)])
        out.append(P.matriz(R, np.array([e[0], e[1], alto]) - zc * R[:, 2]))
    return out


def en_la_punta(Xf, i_f: int, zc: float, pie, otra, alto: float) -> np.ndarray:
    """La matriz del ballestrinque Xf en una punta de la cuerda: en la estaca de `pie`, a `alto`, con el firme hacia la
    estaca de `otra`."""
    Z = np.array([0.0, 0.0, 1.0])
    s, v = P.salida(Xf, i_f, -1), np.asarray(otra, float) - np.asarray(pie, float)
    phi = math.atan2(v[1], v[0]) - math.atan2(s[2], s[1])
    u = np.array([math.cos(phi), math.sin(phi), 0.0])
    R = np.column_stack([Z, u, np.cross(Z, u)])
    return P.matriz(R, np.array([pie[0], pie[1], alto]) - zc * R[:, 2])


def con_chicote(W, centro) -> np.ndarray:
    """La cuerda W de un nudo (en el mundo, del firme al chicote) con el chicote `CHICOTE` d más largo, y sus puntas
    cayendo (`puesto.caer`)."""
    W = np.asarray(W, float)
    h = float(np.linalg.norm(W[-1] - W[-2]))
    sigue = np.arange(1, int(CHICOTE / h) + 1)[:, None] * h * P.salida(W, len(W) - 1, +1)
    return P.caer(np.vstack([W, W[-1] + sigue]), centro)


def _acostada(p0, t0, p3, t3) -> np.ndarray:
    """La cuerda que deja la mano: de p0 baja a la tierra, va acostada y sube a p3."""
    L = float(np.linalg.norm(np.asarray(p3, float) - np.asarray(p0, float)))
    return P.curva(p0, t0, p3, t3, ACOSTADA * L, mano=MANO_CURVA)


def _mano(a, b, u: float) -> np.ndarray:
    """Dónde va la mano a la parte u del camino de a a b: sube LEVANTA_MANO a medio camino."""
    s = float(P.suave(u))
    return (1 - s) * np.asarray(a, float) + s * np.asarray(b, float) + [0.0, 0.0, 4 * LEVANTA_MANO * s * (1 - s)]


def armar(Xs: list, fases: dict, fallas: list, pies: list, zc: float, alto: float, comba: float,
          tensar=None, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, con sus fases y fallas), las estacas en
    `pies` (en el orden de la cuerda, la 1 primero), el centro de los nudos a `alto` y la comba del lugar. `tensar`
    es la pieza 1 (`tensar.tensar`); se puede cambiar en las pruebas."""
    from .tensar import comba as comba_de, tensar as tensar_motor
    tensar = tensar or tensar_motor
    Xf = np.asarray(Xs[-1], float)
    i_f, i_c = P.cortes(Xf)
    j_c = i_c - i_f                       # donde termina el nudo en la cuerda de cada copia (desde su firme)
    Ms = matrices(Xf, i_f, i_c, zc, pies, alto)
    Mk = {k + 1: M for k, M in enumerate(Ms)}
    n = len(pies)
    # La estaca 1: el nudo del final, con el firme hacia la última, debajo del del principio, con el suyo hacia la 2.
    ultima = ORDEN[-1]
    Mk[ultima] = en_la_punta(Xf, i_f, zc, pies[0], pies[-1], alto - JUNTOS)
    M1 = en_la_punta(Xf, i_f, zc, pies[0], pies[1], alto + JUNTOS)
    hacia = {k + 1: _horizontal(np.asarray(pies[(k + 1) % n], float) - pies[k]) for k in range(n)}
    from ..lugares import nucleo
    centro = {k: P.en_el_mundo(M, nucleo(Xf)) for k, M in Mk.items()}
    principio = con_chicote(P.en_el_mundo(M1, Xf[i_f:]), P.en_el_mundo(M1, nucleo(Xf)))
    n_atado = len(Xs)

    # Tensar, con el motor: la cuerda floja de la estaca 2, con su cola ya acomodada, a la 3, tirada desde la 3 antes de
    # atarla. Va primero porque lo que dura mueve lo demás.
    primera = ORDEN[0]
    de = _cola_hacia(P.caer(P.en_el_mundo(Mk[FOCAL], Xf[i_f:]), centro[FOCAL]), j_c, hacia[FOCAL], 1.0)
    en = P.caer(P.en_el_mundo(Mk[primera], np.asarray(Xs[0], float)[i_f:]), centro[primera])
    entra_3, llega_3 = en[0], -P.salida(en, 0, -1, nodos=JUNTA_NODOS)
    floja = _tensa(de[-1], P.salida(de, len(de) - 1, +1, nodos=JUNTA_NODOS), entra_3, llega_3, FLOJA)
    floja = P.repartir(floja, H_TRAMO, int(P.largo(floja) / H_TRAMO) + 3)
    floja = floja[np.all(np.isfinite(floja), axis=1)]
    aviso(f"  tensar: {len(floja)} nodos, comba {comba_de(floja):.1f} d")
    ten = tensar(floja, fuerza=TENSA_FUERZA, maximo=TENSA_MAXIMO, aire=TENSA_AIRE)
    tirada = [_hasta(Q, entra_3, llega_3) for Q in ten.X]

    # La línea de tiempo: el atado en la estaca 2 y, en cada otra, caminar, levantar y atar; en la 3, antes de atar, tensar.
    t = {}
    f = n_atado - 1
    rapido = int(math.ceil((n_atado - 1) / RAPIDO)) + 1
    for k in ORDEN:
        t[f"caminar {k}"] = (f, f + _q(LLEVAR if k == primera else CAMINAR)); f = t[f"caminar {k}"][1]
        t[f"levantar {k}"] = (f, f + _q(LEVANTAR)); f = t[f"levantar {k}"][1]
        if k == primera:
            t["tensar"] = (f, f + len(tirada) - 1); f = t["tensar"][1]
        t[f"atar {k}"] = (f, f + rapido - 1); f = t[f"atar {k}"][1]
    F = f + 1

    # Cada nudo: cuándo empieza a atarse y a qué velocidad, y cuándo su cola se acomoda hacia la estaca siguiente
    # (mientras la mano camina hacia ella).
    inicio, rapidez = {FOCAL: 0}, {FOCAL: 1}
    for k in ORDEN:
        inicio[k], rapidez[k] = t[f"atar {k}"][0], RAPIDO
    cadena = (FOCAL, *ORDEN)
    sube = {sig: int(round((t[f"caminar {sig}"][1] - t[f"caminar {sig}"][0]) * SUBE_COLA)) for sig in ORDEN}
    suelta = {k: (t[f"caminar {sig}"][0], t[f"caminar {sig}"][0] + sube[sig]) for k, sig in zip(cadena, cadena[1:])}

    def cuadro(k, fr):
        return min(n_atado - 1, max(0, (fr - inicio[k]) * rapidez[k]))

    caidos = {}
    n_nudo = len(Xf) - i_f                # los nodos de la cuerda de cada copia, sin alargar su chicote

    def caido(k, i):
        """El cuadro i del atado puesto en la estaca k, con sus puntas cayendo (`puesto.caer`)."""
        if (k, i) not in caidos:
            W = P.en_el_mundo(Mk[k], np.asarray(Xs[i], float)[i_f:])
            caidos[k, i] = con_chicote(W, centro[k]) if k == ultima else P.caer(W, centro[k])
        return caidos[k, i]

    def cuerda_nudo(k, fr):
        W = caido(k, cuadro(k, fr))
        if k == ultima:
            # Su chicote sale de la mano al terminar de atarlo.
            u = (cuadro(k, fr) / (n_atado - 1) - SUELTA) / (1.0 - SUELTA)
            queda = int(round((1.0 - float(P.suave(u))) * (len(W) - n_nudo)))
            W = W.copy()
            W[len(W) - queda:] = np.nan
            return W
        a, b = suelta[k]
        if fr > a:
            W = _cola_hacia(W, j_c, hacia[k], float(P.suave((fr - a) / max(b - a, 1))))
        return W

    # Las juntas con las cuerdas que pone la escena: en la punta de cada cuerda de nudo, y con la dirección que trae
    # ahí la cuerda en el mundo (en sus últimos nodos), para que la cuerda siga sin esquina.
    def firme(k, fr):
        """Donde empieza la cuerda del nudo k y la dirección con que sale de él por el firme."""
        W = cuerda_nudo(k, fr)
        return W[0], P.salida(W, 0, -1, nodos=JUNTA_NODOS)

    def punta(k, fr):
        """Donde termina la cuerda del nudo k y con qué dirección sale."""
        W = cuerda_nudo(k, fr)
        return W[-1], P.salida(W, len(W) - 1, +1, nodos=JUNTA_NODOS)

    # Cuántos nodos lleva cada tramo: el más largo de sus formas, acostado.
    def n_de(p0, p3):
        return int(math.ceil(1.6 * float(np.linalg.norm(np.asarray(p3) - p0)) / H_TRAMO)) + 2

    cuerdas = {}
    # La cuerda del nudo del principio a la estaca 2, tensa desde antes del paso 1. Va de la 2 a la 1, y se acomoda a lo que
    # el nudo de la 2 mueve su firme mientras se ata y se aprieta.
    fin_1, hacia_1 = principio[0], -P.salida(principio, 0, -1, nodos=JUNTA_NODOS)
    n_llega = n_de(firme(FOCAL, 0)[0], fin_1)
    llega = [P.repartir(_tensa(*firme(FOCAL, fr), fin_1, hacia_1, comba), H_TRAMO, n_llega) for fr in range(n_atado)]
    cuerdas["llega"] = {"desde": 0, "pos": _seguida(llega, F)}

    prev = FOCAL
    for k in ORDEN:
        a0, a1 = t[f"caminar {k}"]
        l0, l1 = t[f"levantar {k}"]
        x0, x1 = t[f"atar {k}"]
        entra, sale_k = firme(k, a1)      # donde empieza el nudo k: el firme de su paso 1
        n_k = n_de(punta(prev, a0)[0], entra)
        meta = FLOJA if k == primera else comba
        pos = []
        for fr in range(a0, x1 + 1):      # con el nudo k hecho, el tramo ya no se mueve
            p0, s0 = punta(prev, fr)
            if fr <= a1:
                # La mano levanta la cola hacia la estaca siguiente (`suelta`) y después la lleva.
                u = max(0.0, (fr - a0 - sube[k]) / max(a1 - a0 - sube[k], 1))
                # Llega a la mano con la dirección con que sale de la cola (la mano la lleva de la punta) y, al
                # final, con la dirección con que entra al nudo k.
                s = float(P.suave(u))
                t3 = (1 - s) * s0 - s * sale_k
                H = _mano(p0, entra, u)
                t3 = t3 / np.linalg.norm(t3)
                if k == primera:
                    # A velocidad real, la cuerda cuelga de la mano, y llega con la comba con que el motor empieza a tensarla.
                    C = _tensa(p0, s0, H, t3, FLOJA * float(np.linalg.norm(H - p0) / np.linalg.norm(entra - p0)))
                else:
                    C = _acostada(p0, s0, H, t3)
                pos.append(P.repartir(C, H_TRAMO, n_k))
                continue
            p3, t3 = firme(k, fr)
            t3 = -t3
            if k == primera and fr > l1:
                if fr <= x0:
                    pos.append(P.repartir(tirada[fr - l1], H_TRAMO, n_k))
                    continue
                # Mientras se ata, de la forma que dejó el motor, con su punta en el firme del nudo, a la de los demás.
                Q = tirada[-1] + np.linspace(0.0, 1.0, len(tirada[-1]))[:, None] * (p3 - entra)
                pos.append(P.mezcla(Q, _tensa(p0, s0, p3, t3, comba), float(P.suave((fr - x0) / max(x1 - x0, 1))),
                                    H_TRAMO, n_k))
                continue
            tensa = _tensa(p0, s0, p3, t3, meta)
            w = 1.0 if fr >= l1 or k == primera else float(P.suave((fr - l0) / max(l1 - l0, 1)))
            pos.append(P.mezcla(_acostada(p0, s0, p3, t3), tensa, w, H_TRAMO, n_k))
        cuerdas[f"tramo-{prev}-{k}"] = {"desde": a0, "pos": _seguida(pos, F - a0)}
        prev = k

    fases = dict(fases)
    fases["llevar"] = (n_atado - 1, t["tensar"][0])
    fases["tensar"] = t["tensar"]
    fases["las otras estacas"] = (t["tensar"][1], F - 1)
    cuerdas["principio"] = {"desde": 0, "pos": np.repeat(principio[None], F, axis=0)}
    # Los nudos de las otras estacas aparecen con su paso 1 cuando llega la mano, y se atan desde que empieza su
    # «atar».
    for k in ORDEN:
        a1 = t[f"caminar {k}"][1]
        cuerdas[f"nudo-{k}"] = {"desde": a1, "pos": np.asarray([cuerda_nudo(k, fr) for fr in range(a1, F)])}
    X = [cuerda_nudo(FOCAL, fr) for fr in range(F)]

    fallas = list(fallas) + [f"tensar: {x}" for x in ten.fallas]
    fallas += juntas(X, cuerdas, F)
    hechos = {"principio": 0, "X": n_atado - 1, **{f"nudo-{k}": t[f"atar {k}"][1] for k in ORDEN}}
    fallas += quietos(cuerdas, hechos)
    con_quiebre, peor = quiebres(X, cuerdas, F)
    fallas += con_quiebre
    medidas = {"cuadros": F, "segundos": round(F / P.FPS, 2), "cuadros_atado": n_atado,
               "tensar": ten.medidas, "comba_final": round(comba_de(tirada[-1]), 2),
               "quiebre": max(a for a, _ in peor.values()), "quiebres": peor,
               "linea": {k: list(v) for k, v in t.items()}}
    return Escena33(X, fases, fallas, medidas, cuerdas, {}, {"estacas": [list(map(float, p)) for p in pies]})


def _seguida(pos: list, n: int) -> np.ndarray:
    """Las formas de una cuerda en sus cuadros, con la última repetida hasta tener n."""
    pos = np.asarray(pos)
    return np.concatenate([pos, np.repeat(pos[-1:], n - len(pos), axis=0)])


def _hasta(Q, p, t) -> np.ndarray:
    """La cuerda Q, tirada más allá de p con la dirección t, hasta p: lo que la mano ya pasó sigue en la cuerda del nudo.
    Lo que se aparta de p al llegar se reparte en sus últimos `REPARTE_FIN` d."""
    Q, p, t = np.asarray(Q, float), np.asarray(p, float), np.asarray(t, float)
    d = (Q - p) @ t
    j = len(Q) - 1
    while j > 0 and d[j - 1] > 0.0:
        j -= 1
    if d[j] > 0.0 and j > 0:
        u = d[j - 1] / (d[j - 1] - d[j])
        Q = np.vstack([Q[:j], Q[j - 1] + u * (Q[j] - Q[j - 1])])
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    return Q + P.suave(1.0 - (s[-1] - s) / REPARTE_FIN)[:, None] * (p - Q[-1])


def _tensa(p0, t0, p3, t3, comba: float) -> np.ndarray:
    """La cuerda tensa de p0 a p3 (`puesto.curva`, con asas de MANO_TENSA), que cuelga `comba` en su medio medida desde
    la recta entre sus puntas: las direcciones con que sale y llega la suben o la bajan, y se corrige."""
    from .tensar import comba as comba_de
    if np.linalg.norm(np.asarray(p3, float) - np.asarray(p0, float)) < 1e-6:      # la mano, todavía en la punta del nudo
        return P.curva(p0, t0, p3, t3, 0.0, mano=MANO_TENSA)
    c = comba
    for _ in range(4):
        C = P.curva(p0, t0, p3, t3, c, mano=MANO_TENSA)
        c += comba - comba_de(C)
    return C


def _horizontal(v) -> np.ndarray:
    v = np.array(v, float)
    v[2] = 0.0
    return v / np.linalg.norm(v)


def _cola_hacia(W, j: int, hacia, w: float) -> np.ndarray:
    """La cuerda W de un nudo con su cola (de su nodo j a la punta) acomodada, en la parte w, hacia `hacia`: sale del
    nudo con la dirección que trae y dobla, en lo que mide, hasta seguir derecho hacia la estaca siguiente."""
    W = np.array(W, float)
    if w <= 0.0 or j >= len(W) - 2:
        return W
    cola = W[j:]
    L = P.largo(cola)
    t0 = P.salida(W, j, +1, nodos=min(3, len(W) - 1 - j))
    meta = _bezier(W[j], t0, W[j] + 0.85 * L * np.asarray(hacia), hacia, n=200)
    meta = P.remuestrear(meta, P.largo(meta) / (len(cola) - 1), len(cola))
    meta[~np.all(np.isfinite(meta), axis=1)] = meta[np.all(np.isfinite(meta), axis=1)][-1]
    W[j + 1:] = (1 - w) * cola[1:] + w * meta[1:]
    return W


def _bezier(p0, t0, p3, t3, n: int = 60) -> np.ndarray:
    from ..utileria import _bezier as bez
    return bez(p0, t0, p3, t3, n)


JUNTA = 0.05             # d: lo más que se separan dos cuerdas donde se tocan
REPARTE_FIN = 25.0       # d: en lo que se reparte lo que la mano se aparta, al tirar, del firme del nudo que sigue
JUNTA_NODOS = 2          # la dirección de una cuerda de nudo en su punta se mide en sus últimos nodos


def quietos(cuerdas: dict, hechos: dict) -> list[str]:
    """Que ningún tramo se mueva cuando ya tiene sus dos nudos hechos (Gabriel, 23 dic). `hechos` dice en qué cuadro termina
    de hacerse cada nudo («X», el de la estaca 2)."""
    nudo = lambda k: "X" if int(k) == FOCAL else f"nudo-{k}"            # noqa: E731
    fallas = []
    for nombre, c in cuerdas.items():
        if nombre == "llega":
            dos = ("principio", "X")
        elif nombre.startswith("tramo-"):
            dos = tuple(nudo(k) for k in nombre.split("-")[1:])
        else:
            continue
        pos = c["pos"][max(0, max(hechos[n] for n in dos) - c["desde"]):]
        for i in range(1, len(pos)):
            if not np.array_equal(pos[i], pos[0], equal_nan=True):
                fallas.append(f"{nombre}: se mueve en el cuadro {len(c['pos']) - len(pos) + i + c['desde']}, con sus dos "
                              "nudos hechos")
                break
    return fallas


def juntas(X, cuerdas: dict, F: int) -> list[str]:
    """Que cada tramo empiece donde termina el nudo de antes y termine donde empieza el de después, y que la cuerda
    que llega vaya del firme del nudo de la estaca 2 al del nudo del principio, en cada cuadro en que los dos se ven."""
    def en(nombre, fr):
        if nombre == "X":
            return X[fr]
        c = cuerdas[nombre]
        return None if fr < c["desde"] else c["pos"][fr - c["desde"]]

    def ultimo(T):
        return T[np.flatnonzero(np.all(np.isfinite(T), axis=1))[-1]]

    pares = [("llega", lambda T: T[0], "X", lambda A: A[0]), ("llega", ultimo, "principio", lambda A: A[0])]
    for nombre in cuerdas:
        if nombre.startswith("tramo-"):
            a, b = nombre.split("-")[1:]
            pares.append((nombre, lambda T: T[0], "X" if int(a) == FOCAL else f"nudo-{a}", lambda A: A[-1]))
            pares.append((nombre, ultimo, f"nudo-{b}", lambda A: A[0]))
    fallas = []
    for nombre, de_t, otro, de_o in pares:
        for fr in range(cuerdas[nombre]["desde"], F):
            T, A = en(nombre, fr), en(otro, fr)
            if A is not None and np.linalg.norm(de_t(T) - de_o(A)) > JUNTA:
                fallas.append(f"{nombre}: en el cuadro {fr} no se junta con {otro}")
                break
    return fallas


def quiebres(X, cuerdas: dict, F: int) -> tuple[list[str], dict]:
    """Los quiebres de la escena (`puesto.quiebres`), en el orden de la cuerda: el nudo del principio y la que llega de él,
    los dos al revés, la cuerda del nudo de la estaca 2, el tramo a la 3, su nudo… y el nudo del final."""
    cadena = (FOCAL, *ORDEN)
    piezas = [("principio", True), ("llega", True), ("X", False)]
    for a, b in zip(cadena, cadena[1:]):
        piezas += [(f"tramo-{a}-{b}", False), (f"nudo-{b}", False)]
    return P.quiebres(X, cuerdas, F, piezas)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del ballestrinque con los tramos del atado del video (`video.atar`)."""
    from ..anfitrion import Poste
    from .. import lugares as L
    l = L.lugar("tienda")
    pies = [l.objeto(f"perimetro-{k}").datos["pie"] for k in range(1, 9)]
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), float(modelo.pasos[-1].h))
    return armar(Xs, fases, fallas, pies, Poste(spec.anfitrion).zc, L.PERIMETRO_ALTO, COMBA,
                 aviso=aviso)
