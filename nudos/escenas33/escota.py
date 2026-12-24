"""«En la práctica» de la vuelta de escota: la cuerda de la esquina del toldo que no alcanza el árbol C (`cuerda-del-toldo`).

La cuerda gruesa, de 12 mm, sale del ojal 3 y termina antes de llegar; el cordel, de 8 mm, sigue hasta el árbol. Lo que se ve
(los planos aprobados, `planos.PLANOS`):
1. **Los pasos,** a media cuerda: la gruesa hace el seno y el cordel lo rodea. La mano tiene el cordel más allá, fuera del cuadro,
   y lo que le sobra cuelga hasta la tierra.
2. **Apretar:** la mano tira del cordel; la lona aguanta la gruesa, que no cambia de largo, y el nudo se cierra.
3. **Al árbol:** el cordel queda atado en el árbol C con la media llave y dos cotes. Ningún plano lo muestra: es un corte.
4. **Viento:** el del as de guía. La cuerda va del ojal al árbol como la midió el motor (la de `ap`), que nunca queda floja, y el
   nudo va con ella.

El nudo va con la cara de la ficha hacia sus tomas, así que se ve de cabeza: los chicotes, que en la ficha van hacia arriba, cuelgan.

La pieza: el cordel entero en `X`, del árbol a su chicote, y la gruesa en `cuerdas["gruesa"]`, del ojal a su chicote; las otras
cuerdas del toldo y la lona, como en `comedor.ConToldo`.
"""
from __future__ import annotations

import numpy as np

from . import comedor as Co
from . import puesto as P
from .roto import Z, _u, cuelga_la_punta, partir

ESCENA = "cuerda-del-toldo"
ENTRA = 7.0             # d: del centro del nudo a donde el firme de la gruesa pasa a su línea
SALE = 1.4              # d: de la gruesa a donde pasa el del cordel: apenas sale del seno, que es donde dobla
ASA = 12.0              # d: el asa con que la gruesa, que es más tiesa, empieza a colgar
FLOJA, TENSA = 5.0, 0.5   # d: lo que cuelga la gruesa mientras se ata y cuando el cordel tira
BAJA = 3.0              # d: lo que la mano tiene el nudo más abajo mientras lo ata
MANO = 100.0            # d: del nudo a la mano que tiene el cordel; así queda fuera del cuadro
ARRIBA = 0.8            # y sube esto por cada d que se aleja: así sale el cordel del nudo abierto
ATRAS, ATRAS_EN = 3.0, 8.0   # d: y cerca del nudo se va hacia atrás, lo más a esta distancia: así el chicote pasa por delante
MARGEN = 14.0           # d: lo que se alejan los cotes de este árbol, que es más grueso: con los 5 d de los otros
                        # (`puntas.MARGEN_ARBOL`), la cuerda dobla a menos de 0,9 d
CAE = 0.9               # el chicote largo del cordel, mientras espera, cuelga casi derecho
LEVANTA_S = 2.5         # s: lo que tarda la mano en llevarlo a su camino (los pasos van a 4 veces)
OTRAS = ("cumbrera", "nudo-a", "lado-poste")


def _entre(v, w, q: float) -> np.ndarray:
    """La dirección que va de v (q = 0) a w (q = 1)."""
    return _u((1.0 - q) * np.asarray(v, float) + q * np.asarray(w, float))


def _cortes(Q, j: int, c) -> list[int]:
    """Donde cada firme pasa a su línea en el atado Q, que tiene la gruesa hasta el nodo j y después el cordel: el primer nodo
    de la gruesa a menos de `ENTRA` d de `c`, y el primero del cordel a menos de `SALE` d de la gruesa."""
    G, D = Q[:j], Q[j:]
    cerca = np.linalg.norm(D[:, None] - G[None, ::3], axis=-1).min(axis=1) < SALE
    return [int(np.flatnonzero(np.linalg.norm(G - c, axis=1) < ENTRA)[0]), int(np.flatnonzero(cerca)[0])]


class EnLaCuerda:
    """El nudo entre el ojal `E` y el árbol, donde el cordel termina en `T` (la punta del firme de su nudo)."""

    def __init__(self, Xf, j: int, E, T, arbol):
        from ..lugares import nucleo
        self.E, self.T, self.j = np.asarray(E, float), np.asarray(T, float), j
        # La gruesa va derecha en la línea del ojal al árbol, como tira: en la ficha llega a lo largo de x.
        self.c = np.array([nucleo(Xf)[0], *Xf[:j // 3, 1:].mean(axis=0)])
        x = _u(self.T - self.E)
        # A la mitad de la cuerda, del ojal al tronco (`arbol`): ahí miran sus tomas.
        self.K = self.E + 0.5 * float(np.linalg.norm(np.asarray(arbol, float) - self.E)) * x
        self.frente = _u(np.cross(Z, x))        # la cara de la ficha, hacia donde están sus tomas
        self.R = np.column_stack([x, np.cross(self.frente, x), self.frente])

    def pone(self, Q, K) -> np.ndarray:
        return (np.asarray(Q, float) - self.c) @ self.R.T + K


def _suave_entre(k: int, a: int, b: int) -> float:
    return float(P.suave((k - a) / max(b - a, 1)))


def armar(Xs: list, fases: dict, fallas: list, ap: dict, arbol: dict, h: float, aviso=print) -> Co.ConToldo:
    """La escena con los cuadros del atado `Xs` (en la ficha: la gruesa y el cordel, cada uno del firme al chicote, con sus fases
    y sus fallas), el toldo del as de guía `ap` y los datos del árbol C."""
    from .cumbrera import H, _parejos, cuelga, redondeada
    from .. import utileria as U
    from .puntas import media_llave
    from .redondo import linea as recta_con_doblez
    k0 = Co.antes_del_viento(ap)
    ks = list(range(k0, int(ap["fases"]["viento"][1]) + 1))
    esquina = Co.cuerda(ap, "lado-arbol", ks).astype(float)     # del ojal al árbol, como la movió el motor
    E, ancla = esquina[0][0], esquina[0][-1]
    tronco = U.Tronco(arbol)
    eje = tuple(float(v) for v in tronco.eje(float(ancla[2])))
    en_arbol = media_llave(eje, arbol["r"], float(ancla[2]), E, MARGEN, tronco)[::-1]     # de la punta de su firme al chicote
    Xs = [np.asarray(q, float) for q in Xs]
    j = partir(Xs[0])
    N = EnLaCuerda(Xs[-1], j, E, en_arbol[0], ancla)
    n, a1 = len(Xs), int(fases["apretar"][0])
    linea = _u(N.T - N.E)

    # Dónde pasa cada firme a su línea: un nodo fijo de la cuerda mientras se ata, que corre con ella al apretar.
    cortes = [_cortes(Q, j, N.c) for Q in (Xs[a1], Xs[-1])]

    def corta(Q, i: float) -> np.ndarray:
        """La cuerda Q desde su nodo i, que puede quedar entre dos."""
        m = int(i)
        return np.vstack([Q[m] + (i - m) * (Q[m + 1] - Q[m]), Q[m + 1:]])

    def nudo(k: int, K, w: float):
        """Las dos cuerdas del nudo con su centro en K, cada una desde donde entra a él."""
        g, d = (corta(Q, a + (b - a) * w) for Q, a, b in zip((Xs[k][:j], Xs[k][j:]), *cortes))
        espera = CAE * (1.0 - _suave_entre(k, fases["paso 2"][0], fases["paso 2"][0] + int(LEVANTA_S * P.FPS)))
        return N.pone(g, K), cuelga_la_punta(N.pone(d, K), K, espera)

    def del_ojal(g, comba: float) -> np.ndarray:
        return P.curva(E, _u(g[0] - E), g[0], _u(g[3] - g[0]), comba=comba, mano=ASA, n=600)

    def del_cordel(d, b, tb) -> np.ndarray:
        return P.unir(*recta_con_doblez(d[0], _u(d[0] - d[3]), b, tb, 0.0))

    g, d = nudo(n - 1, N.K, 1.0)
    fuera = P.unir(del_cordel(d, N.T, _u(en_arbol[3] - en_arbol[0])), en_arbol)
    largo_g, largo_d = P.largo(del_ojal(g, 0.0)) + P.largo(g), P.largo(fuera) + P.largo(d)
    nx = int(round(largo_d / h)) + 1
    ng = int(round(largo_g / h)) + 1

    def donde_llega(k: int, w: float, comba: float) -> np.ndarray:
        """El centro del nudo cuando la gruesa, que no cambia de largo, cuelga `comba` d."""
        a, b = -5.0, 40.0
        for _ in range(30):
            m = 0.5 * (a + b)
            g, _ = nudo(k, N.K - m * linea - (1.0 - w) * BAJA * Z, w)
            a, b = (m, b) if P.largo(del_ojal(g, comba)) + P.largo(g) > largo_g else (a, m)
        return N.K - m * linea - (1.0 - w) * BAJA * Z

    def cuadro(k: int, atado: bool = False):
        w = _suave_entre(k, a1, n - 1)
        comba = 0.0 if atado else FLOJA + (TENSA - FLOJA) * w
        K = N.K if atado else donde_llega(k, w, comba)
        g, d = nudo(k, K, w)
        if atado:
            B = fuera
        else:
            # La mano tiene el cordel derecho, hacia arriba, como sale del nudo, y al apretar lo lleva a la línea del árbol.
            hacia = _entre(linea + ARRIBA * Z, linea, w)
            mano = d[0] + MANO * hacia
            resto = largo_d - P.largo(d)
            va = P.remuestrear(del_cordel(d, mano, hacia), H)
            s = np.linspace(0.0, P.largo(va), len(va)) / ATRAS_EN
            va -= (ATRAS * (1.0 - w) * s ** 2 * np.exp(2.0 * (1.0 - s)))[:, None] * N.frente
            C = P.remuestrear(P.unir(va, cuelga(mano, resto - MANO + 6.0, linea)), H)
            B = P.prefijo(redondeada(C, [(0, int(0.7 * MANO / H))]), resto)
        return _parejos(np.vstack([B[::-1], d[1:]]), nx), _parejos(np.vstack([del_ojal(g, comba), g[1:]]), ng)

    X, gruesa = map(list, zip(*(cuadro(k) for k in range(n))))
    f = {p: tuple(int(v) for v in fases[p]) for p in ("paso 1", "paso 2", "paso 3", "paso 4", "apretar")}
    for lista, q in zip((X, gruesa), cuadro(n - 1, atado=True)):
        lista.append(q)
    f["al árbol"] = (n - 1, n)

    # El viento: cada nodo va con lo que se mueve la cuerda de la esquina donde él está. En el árbol, nada.
    recta = N.T - N.E
    u = np.linspace(0.0, 1.0, esquina.shape[1])
    # De la cuerda del motor, que llega hasta la corteza, a la que termina en su nudo: lo de cada punto de la recta.
    s = np.clip((esquina[0] - N.E) @ recta / (recta @ recta), 0.0, None)
    donde = [np.clip((q[-1] - N.E) @ recta / (recta @ recta), 0.0, 1.0) for q in (X, gruesa)]
    donde[0][:int(np.ceil(P.largo(en_arbol) / h)) + 1] = 1.0
    quietas = [X[-1], gruesa[-1]]
    for i in range(1, len(ks)):
        D = esquina[i] - esquina[0]
        fin = np.array([np.interp(1.0, s, D[:, c]) for c in range(3)])      # lo poco que se mueve donde empieza el nudo del árbol
        for lista, base, v in zip((X, gruesa), quietas, donde):
            lista.append(base + np.column_stack([np.interp(v, s, D[:, c]) - v * fin[c] for c in range(3)]))
    f["viento"] = (n, len(X) - 1)

    estado = [k0] * n + ks
    X = [np.asarray(x, np.float32) for x in X]
    cuerdas = {"gruesa": {"desde": 0, "pos": np.stack(gruesa).astype(np.float32)},
               **{q: {"desde": 0, "pos": Co.cuerda(ap, q, estado)} for q in OTRAS}}
    q1, peor = P.quiebres(X, cuerdas, len(X), [("X", False)], atado=n - 1)
    q2, peor2 = P.quiebres(X, cuerdas, len(X), [("gruesa", False)], atado=n - 1)
    peor = {**peor, **peor2}
    rectas = np.linalg.norm(esquina[:, 0] - esquina[:, -1], axis=1)
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "cordel": round(largo_d, 1),
               "gruesa": round(largo_g, 1), "esquina": [round(float(rectas.min()), 2), round(float(rectas.max()), 2)],
               "quiebres": peor,
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0)}
    pos = ap["deformables"]["toldo"]["pos"]
    return Co.ConToldo(X, f, list(fallas) + q1 + q2, medidas, cuerdas=cuerdas,
                       datos={"estilos": {"gruesa": "real-claro", "lado-poste": "real", "nudo-a": "real", "cumbrera": "real"},
                              "grosores": {"gruesa": 1.5}},
                       deformables=Co.lona(ap, [pos[e] for e in estado]))


def escena(spec, modelo, tramos, aviso=print) -> Co.ConToldo:
    """La escena de la vuelta de escota con los tramos de su atado."""
    from .. import lugares as L
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    return armar(Xs, fases, fallas, Co.piloto(), L.lugar("comedor").objeto("arbol-c").datos, h, aviso)
