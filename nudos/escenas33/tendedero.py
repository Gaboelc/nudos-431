"""«En la práctica» de la margarita: el tendedero largo, que se acorta hasta quedar tenso, con la ropa (`tendedero-largo`).

En los árboles (`lugares.arboles`), el tendedero largo va del árbol B al C, atado a cada uno con una media llave y dos
cotes (`puntas.en_el_arbol`; Gabriel, 21 dic: las cuerdas de las escenas terminan en un nudo), con la copia de la margarita en medio (`lugares._poner_largo`). Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos,** en medio del tendedero, con las manos que tienen el nudo a la altura de la copia del lugar (las
   tomas de cerca miran ahí). La cuerda no se estira: la margarita toma la que le sobra al tendedero, y sus dos
   lados, que empiezan flojos, se van templando mientras se ata.
2. **Apretar:** nadie jala en los árboles, donde la cuerda ya está atada (Gabriel, 23 dic: «Sí, cámbialo»): la margarita
   recoge lo que sobra. Sus vueltas, al cerrarse, devuelven cuerda, y su cuerpo, los tres tramos del medio, se alarga
   hasta que el tendedero queda tenso (`recoger`).
3. **La ropa** (pieza 2): la toalla, la camisa, la pañoleta y las medias, una por una, a velocidad real: cada una
   sube desde abajo del cuadro, como la trae una mano, y se cuelga en su lugar; con cada una, el tendedero baja lo
   que le toca a su peso, hasta la comba del lugar (`lugares.LARGO_COMBA`), donde termina: la copia del lugar.

La forma del tendedero es la del lugar (`utileria.recta`, con el nudo en su medio), con su comba; mientras está
flojo, cada lado lleva además una comba propia (la de `puesto.curva`: no cambia la dirección en sus puntas), la
que le da su largo. La pieza: el tendedero entero en `X`; la ropa y sus prensas, en `movimientos`.
"""
from __future__ import annotations

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "tendedero-largo"
Z = np.array([0.0, 0.0, 1.0])
SOBRA = 1.4             # d: lo que le sobra a cada lado al empezar a apretar: una comba propia de unos 10 d
CUERPO = 2.0            # d: a cada lado del medio de la margarita, lo que se alarga
TENSA = 1.0             # d: la comba del tendedero tenso, sin la ropa
TRAE = 0.8              # s: lo que tarda la mano en subir una prenda a la cuerda
ENTRE = 0.8             # s: entre una prenda y la siguiente
ASIENTA = 0.4           # s: lo que tarda el tendedero en bajar con el peso de una prenda
SUBE = 160.0            # d: de dónde viene cada prenda: abajo del cuadro de la toma de la ropa
DE_LADO = 40.0          # d: y hacia afuera del nudo: en el reel, por donde sube se ve la tierra, y aparecía dentro del cuadro
DELANTE = 15.0          # d: y hacia quien mira, que la mano la cuelga por delante
QUIETO = 1.0            # s: al final
ESTIRA = 0.2            # d: lo que un lado puede pedir de más, por el redondeo
LEJOS = -3000.0         # d: donde espera la ropa que todavía no se cuelga (bajo la tierra)
PESOS = {"toalla": 0.8, "camisa": 0.4, "panoleta": 0.1, "media": 0.05}   # kg: lo que pesa cada prenda, húmeda
MARGEN = 8.0            # d: de lo que ocupa el nudo a donde empieza la recta (`lugares._poner_largo`)
JUNTA = 3.0             # d: el radio con que dobla la cuerda que sale del nudo hacia atrás, para ir hacia afuera
VUELVE = 20.0           # d: lo más que se aleja la recta del nudo cuando una punta del nudo mira hacia atrás
VUELTA = 15             # nodos a cada lado de donde termina el nudo de un árbol, en que se reparte lo que dobla ahí


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def _bulto(C, comba: float) -> np.ndarray:
    """La curva C con `comba` d más hacia abajo en su medio, con pendiente cero en sus puntas (como `puesto.curva`)."""
    C = np.array(C, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = s / max(s[-1], 1e-9)
    C[:, 2] -= 16.0 * comba * (u * (1 - u)) ** 2
    return C


class Tendedero:
    """El tendedero de B1 a C1 (donde terminan los nudos de los árboles), con esos nudos, `vb` (que termina en B1) y `vc` (que
    empieza en C1), y el nudo en su medio. `forma` lo arma para unos cuadros del nudo, con su comba y la propia de cada
    lado; sus piezas tienen siempre los mismos nodos."""

    def __init__(self, B1, C1, vb, vc, h: float):
        self.B1, self.C1 = np.asarray(B1, float), np.asarray(C1, float)
        self.vb, self.vc, self.h = np.asarray(vb, float), np.asarray(vc, float), h
        self.wl = (self.C1 - self.B1) / np.linalg.norm(self.C1 - self.B1)
        self.n = None                   # los nodos de cada pieza, del primer `forma`

    def medio(self, comba: float) -> np.ndarray:
        from ..utileria import recta
        return recta(self.B1, self.C1, comba, 400)[200]

    def piezas(self, Y, comba: float, bultos=(0.0, 0.0)) -> list:
        """Las piezas sin remuestrear: el nudo en B, el lado de B (con su bulto), la junta a la margarita, ella, la junta, el
        lado de C y el nudo en C."""
        from .. import lugares as L
        from ..utileria import recta
        linea = recta(self.B1, self.C1, comba, 400)
        M = linea[200]
        a = (linea - M) @ self.wl
        # Si una punta del nudo mira hacia atrás (mientras se ata), la cuerda necesita lugar para dar la vuelta.
        sale0, sale1 = L._hacia(Y, 3, 0) @ -self.wl, L._hacia(Y, -4, -1) @ self.wl
        izq = float(np.max((M - Y) @ self.wl)) + MARGEN + VUELVE * (1 - sale0) / 2
        der = float(np.max((Y - M) @ self.wl)) + MARGEN + VUELVE * (1 - sale1) / 2
        j0 = int(np.flatnonzero(a < -izq)[-1])
        j1 = int(np.flatnonzero(a > der)[0])
        # Las juntas al nudo, como las del lugar (`lugares._tramo`), con `puesto.curva`: mientras se ata, la punta del
        # nudo puede mirar hacia atrás, y la de `_tramo` hacía una punta.
        antes = self.junta(Y[0], L._hacia(Y, 3, 0), linea[j0], L._hacia(linea, j0, j0 - 3), -self.wl)[::-1]
        despues = self.junta(Y[-1], L._hacia(Y, -4, -1), linea[j1], L._hacia(linea, j1, j1 + 3), self.wl)
        return [self.vb, _bulto(linea[:j0 + 1], bultos[0]), antes, Y, despues, _bulto(linea[j1:], bultos[1]), self.vc]

    def junta(self, p, d, q, tq, afuera) -> np.ndarray:
        """De la punta del nudo p, que sale hacia d, a la recta en q, a la que llega con tq: primero dobla con radio
        `JUNTA` hasta ir hacia `afuera` (si d mira hacia atrás, por un lado: los puntos de una sola curva quedarían en
        línea y la cuerda volvería sobre sí misma); con el nudo apretado, d ya va hacia afuera y no dobla."""
        d = np.asarray(d, float) / np.linalg.norm(d)
        frente = np.cross(Z, self.wl)
        lado = d - (d @ afuera) * afuera + 0.3 * frente / np.linalg.norm(frente)
        a, p1, t1 = P.arco(p, d, afuera, JUNTA, lado)
        return P.unir(a, P.curva(p1, t1, q, tq, mano=3.0, n=60))

    def largos(self, Y, comba: float, bultos=(0.0, 0.0)) -> tuple[float, float]:
        """Lo que mide cada lado: de su vuelta (sin ella) al nudo."""
        p = self.piezas(Y, comba, bultos)
        return P.largo(p[1]) + P.largo(p[2]), P.largo(p[4]) + P.largo(p[5])

    def bultos_para(self, Y, comba: float, largos) -> tuple[float, float]:
        """Los bultos que le dan a cada lado su largo (0 si ya lo pasa: la cuerda no se encoge)."""
        out = []
        for k in range(2):
            def mide(b):
                bb = [0.0, 0.0]
                bb[k] = b
                return self.largos(Y, comba, bb)[k]
            if mide(0.0) >= largos[k]:
                out.append(0.0)
                continue
            lo, hi = 0.0, 20.0
            while mide(hi) < largos[k] and hi < 2000.0:
                lo, hi = hi, 2 * hi
            for _ in range(30):
                m = 0.5 * (lo + hi)
                lo, hi = (m, hi) if mide(m) < largos[k] else (lo, m)
            out.append(0.5 * (lo + hi))
        return out[0], out[1]

    def forma(self, Y, comba: float, bultos=(0.0, 0.0)) -> np.ndarray:
        """El tendedero entero: el nudo con sus nodos y cada lado (con su vuelta y su junta al nudo) remuestreado
        siempre en los mismos nodos (los del primero): lo que cambia el largo de una junta se reparte en todo el lado."""
        vb, lb, antes, Y, despues, lc, vc = self.piezas(Y, comba, bultos)
        A = P.unir(vb, lb, antes)
        B = P.unir(despues, lc, vc)
        if self.n is None:
            self.n = [int(round(P.largo(C) / self.h)) + 1 for C in (A, B)]
        sa, sb = P.largo(A) / (self.n[0] - 1), P.largo(B) / (self.n[1] - 1)
        Ar = P.remuestrear(A, sa, self.n[0])
        Br = P.remuestrear(B, sb, self.n[1])
        X = np.vstack([Ar[:-1], Y, Br[1:]])
        # Donde cada nudo se une con su lado, la cuerda baja con su comba: se redondea.
        b = int(round(P.largo(vb) / sa))
        c = len(Ar) - 1 + len(Y) - 1 + int(round(P.largo(P.unir(despues, lc)) / sb))
        X = P.redondear(X, b - VUELTA, b + VUELTA)
        return P.redondear(X, c - VUELTA, c + VUELTA)


def medio_del_cuerpo(Xs: list, e) -> tuple[float, float]:
    """Donde la margarita son solo sus tres tramos en todos los cuadros `Xs`: el medio de ese pedazo, a lo largo de e, y lo que
    mide a cada lado."""
    A = [np.asarray(X, float) @ e for X in Xs]
    u = np.arange(max(a.min() for a in A), min(a.max() for a in A), 0.1)
    tres = np.all([[np.count_nonzero(np.diff(a > v)) == 3 for v in u] for a in A], axis=0)
    borde = np.flatnonzero(np.diff(np.r_[False, tres, False].astype(int)))
    if not len(borde):
        raise ValueError("la margarita no tiene un pedazo con solo sus tres tramos")
    i, j = max(zip(borde[::2], borde[1::2]), key=lambda q: q[1] - q[0])
    return float(u[i] + u[j - 1]) / 2, float(u[j - 1] - u[i]) / 2


def alargada(X, e, medio: float, ancho: float, crece: float) -> np.ndarray:
    """La margarita X con su cuerpo `crece` d más largo: sus dos mitades se apartan a lo largo de e, y los tres tramos del medio
    se alargan en `ancho` d a cada lado."""
    X = np.asarray(X, float)
    return X + crece * (P.suave(((X @ e - medio) / ancho + 1) / 2) - 0.5)[:, None] * e


def cortada(X, antes: float, h: float, n: int) -> np.ndarray:
    """La cuerda X sin sus primeros `antes` d, en n nodos cada h: lo que se corta queda en los lados."""
    X = np.asarray(X, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    q = np.clip(antes + h * np.arange(n), 0.0, s[-1])
    return np.column_stack([np.interp(q, s, X[:, j]) for j in range(3)])


def recoger(Xs: list, fases: dict, ten: Tendedero, nudo) -> tuple[list, list, tuple, float]:
    """Los cuadros del nudo ya en el tendedero (`nudo(Q, comba)` lo pone), con el cuerpo que se alarga al apretar; la comba de
    cada uno, lo que mide la cuerda de cada lado, que no cambia, y lo que se alargó. Cada lado mide lo que pide el cuadro del
    atado que más le pide, más `SOBRA`; al apretar, eso que sobra y lo que devuelven las vueltas lo toma el cuerpo."""
    from ..lugares import LARGO_COMBA
    a, b = fases["apretar"]
    Ys = [nudo(Q, LARGO_COMBA) for Q in Xs[:a + 1]]
    pide = np.array([ten.largos(Y, LARGO_COMBA) for Y in Ys])
    lados = pide.max(axis=0) + SOBRA
    combas = [LARGO_COMBA] * (a + 1)
    e = ten.wl
    M = ten.medio(0.0)
    medio, ancho = medio_del_cuerpo([nudo(Xs[k], 0.0) - M for k in np.linspace(a, b, 7).astype(int)], e)
    ancho = min(ancho, CUERPO)
    sobra0 = lados - pide[a]
    n, h = len(Ys[a]), P.largo(Ys[a]) / (len(Ys[a]) - 1)
    crece = 0.0
    for k in range(a + 1, b + 1):
        g = float(P.suave((k - a) / (b - a)))
        c = LARGO_COMBA + (TENSA - LARGO_COMBA) * g
        Y = nudo(Xs[k], c)
        pide_k = np.array(ten.largos(Y, c))
        queda = (1 - g) * sobra0
        # Cada d que crece el cuerpo toma tres de cuerda y acorta uno lo que falta hasta los árboles.
        crece = max(0.0, float((lados - pide_k - queda).sum()) / 2)
        entra = lados - pide_k + crece / 2 - queda
        Y = alargada(Y, e, float(ten.medio(c) @ e) + medio, ancho, crece)
        Ys.append(cortada(Y, max(0.0, float(entra[0])), h, n))
        combas.append(c)
    return Ys, combas, (float(lados[0]), float(lados[1])), crece


def armar(Xs: list, fases: dict, fallas: list, ten: Tendedero, R, centro, ropa: list, h: float,
          aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el tendedero `ten`, el giro `R`
    y el centro de la margarita de la ficha (`lugares.margarita_en`, la copia del lugar) y la ropa: por cada prenda,
    {"nombre", "prenda", "medio", "prensas": [(nombre, en)]} como en el lugar."""
    from ..lugares import LARGO_COMBA
    R, centro = np.asarray(R, float), np.asarray(centro, float)

    # La cuerda del atado entera, con sus dos puntas: las manos las llevan hacia afuera mientras atan (la copia del
    # lugar la recorta cerca de los senos, pero mientras se ata, ahí la cuerda puede ir hacia atrás).
    def nudo(Q, comba: float) -> np.ndarray:
        return (np.asarray(Q, float) - centro) @ R.T + ten.medio(comba)

    # Mientras se ata, las manos tienen el nudo donde está la copia (comba del lugar) y cada lado mide siempre lo mismo.
    # Al apretar, la margarita recoge lo que sobra y el tendedero sube a TENSA.
    Ys, combas_atado, largos, crece = recoger(Xs, fases, ten, nudo)
    pasa = max(float((np.array(ten.largos(Y, c)) - largos).max()) for Y, c in zip(Ys, combas_atado))
    X = [ten.forma(Y, c, ten.bultos_para(Y, c, largos)) for Y, c in zip(Ys, combas_atado)]
    n_atado = len(X)
    fases = dict(fases)
    fallas = list(fallas)
    if pasa > ESTIRA:
        fallas.append(f"la cuerda del tendedero se estira {pasa:.1f} d mientras se ata")
    Yf = Ys[-1] - ten.medio(TENSA)            # la margarita apretada, desde el medio del tendedero
    queda = np.array(ten.bultos_para(Ys[-1], TENSA, largos))    # lo poco que todavía cuelga cada lado: se va con el peso

    # La ropa, prenda por prenda: sube, se cuelga y el tendedero baja con su peso.
    total = sum(PESOS[r["prenda"]] for r in ropa)
    combas = [TENSA]
    for r in ropa:
        combas.append(combas[-1] + (LARGO_COMBA - TENSA) * PESOS[r["prenda"]] / total)
    combas[-1] = LARGO_COMBA
    t0 = len(X) - 1
    trae, entre, asienta = _q(TRAE), _q(ENTRE), _q(ASIENTA)
    paso = trae + entre
    F = t0 + 1 + paso * len(ropa) + _q(QUIETO)
    comba_en = np.full(F, TENSA)
    comba_en[:t0 + 1] = np.nan
    for k, r in enumerate(ropa):
        llega = t0 + k * paso + trae
        f = np.arange(llega, F)
        comba_en[f] = np.where(f < llega + asienta,
                               combas[k] + (combas[k + 1] - combas[k]) * P.suave((f - llega) / asienta),
                               combas[k + 1])
    for f in range(t0 + 1, F):
        falta = (LARGO_COMBA - comba_en[f]) / (LARGO_COMBA - TENSA)
        X.append(ten.forma(Yf + ten.medio(comba_en[f]), comba_en[f], tuple(falta * queda)))
    fases["ropa"] = (t0, F - 1)

    # Cada prenda y sus prensas: lejos hasta que le toca; después suben con la mano y siguen al tendedero, que baja
    # (en su punto, lo que baja la recta del lugar de la comba de cada cuadro a la del lugar).
    frente = np.cross(Z, ten.wl)
    frente /= np.linalg.norm(frente)
    L = np.linalg.norm(ten.C1 - ten.B1)

    def baja(en, comba: float) -> float:
        t = float(np.clip((np.asarray(en, float) - ten.B1) @ ten.wl / L, 0.0, 1.0))
        return -4.0 * (comba - LARGO_COMBA) * t * (1 - t)

    movimientos = {}
    for k, r in enumerate(ropa):
        sale = t0 + k * paso
        afuera = np.sign((np.asarray(r["medio"], float) - ten.medio(TENSA)) @ ten.wl) * ten.wl
        for nombre, en in [(r["nombre"], r["medio"])] + list(r["prensas"]):
            m = np.repeat(np.eye(4)[None], F, axis=0)
            m[:sale + 1, 2, 3] = LEJOS
            for f in range(sale + 1, F):
                cuelga = np.array([0.0, 0.0, baja(en, comba_en[f])])
                if f < sale + trae:
                    g = float(P.suave((f - sale) / trae))
                    m[f, :3, 3] = (1 - g) * (-SUBE * Z + DELANTE * frente + DE_LADO * afuera) + cuelga
                else:
                    m[f, :3, 3] = cuelga
            movimientos[nombre] = m
    fallas += P.sin_tensar("tendedero", X, 0)          # sus dos puntas están atadas desde el principio
    con_quiebre, peor = P.quiebres(X, {}, F, [("X", False)], atado=n_atado - 1)
    medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "largos": [round(v, 1) for v in largos], "crece_el_cuerpo": round(crece, 2), "se_estira": round(pasa, 3),
               "combas": [round(c, 2) for c in combas],
               "flojo_al_empezar": [round(v, 1) for v in ten.bultos_para(nudo(Xs[0], LARGO_COMBA), LARGO_COMBA,
                                                                          largos)],
               "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                              default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, list(fallas) + con_quiebre, medidas, movimientos=movimientos)


def en_linea(Xf, centro, wl) -> tuple[np.ndarray, np.ndarray]:
    """El giro y el centro con que las dos puntas de la margarita apretada `Xf` quedan en la línea del tendedero (hacia
    `wl`), con la z de la ficha hacia adelante: tensa, gira hasta que sus dos firmes van en línea. El giro de la copia del
    lugar (`lugares._poner_largo`) es para una cuerda recortada junto al nudo; con la cuerda entera, un firme salía 1,3 d
    más abajo que la línea y el otro 1,9 d más arriba, con un quiebre a cada lado."""
    from .. import lugares as L
    from .. import utileria as U
    Xf = np.asarray(Xf, float)
    e = U._unitario(Xf[-1] - Xf[0])
    centro = Xf[0] + ((np.asarray(centro, float) - Xf[0]) @ e) * e
    return L.giro_que_lleva([-e, e, Z], [-wl, wl, U._unitario(np.cross(Z, wl))]), centro


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la margarita con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .. import utileria as U
    from .puntas import en_el_arbol, tendido
    l = L.lugar("arboles")
    p = next(q for nombre, slug, q in l.nudos if slug == "margarita")
    b, c_ = (l.objeto(n).datos for n in p["arboles"])
    B1, C1 = tendido(b, c_, p["alto"])
    vb, vc = en_el_arbol(b, p["alto"], C1), en_el_arbol(c_, p["alto"], B1)[::-1]
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    Xs = [np.asarray(x, float) for x in Xs]
    Xf = Xs[-1]
    wl = U._unitario(C1 - B1)
    R, centro = en_linea(Xf, L.margarita_en(Xf)[0], wl)
    ropa = []
    for nombre in p["ropa"]:
        o = l.objeto(nombre).datos
        k = nombre.rsplit("-", 1)[1]
        prensas = [(q.nombre, q.datos["en"]) for q in l.objetos if q.nombre.startswith(f"prensa-{k}-")]
        ropa.append({"nombre": nombre, "prenda": o["prenda"], "medio": o["medio"], "prensas": prensas})
    return armar(Xs, fases, fallas, Tendedero(B1, C1, vb, vc, h), R, centro, ropa, h, aviso=aviso)
