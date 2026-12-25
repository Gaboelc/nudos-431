"""«En la práctica» de la mariposa alpina: el tendedero de argollas (`tendedero-de-argollas`).

En los árboles (`lugares.arboles`), el tendedero va del árbol B al A con tres mariposas, y de cada gaza cuelga algo. Lo que se ve
(los planos aprobados, `planos.PLANOS`):
1. **Los pasos y apretar,** en la del medio, con el atado de la ficha: la cara de la ficha mira a quien mira y la gaza queda
   abajo. El firme quieto va hacia el árbol B; el otro, con lo que sigue de la cuerda, cuelga por delante hasta el árbol A.
2. **Las otras argollas:** la 3 y la 1 se atan con el mismo atado, `RAPIDO` veces más rápido, en la misma cuerda. Cada una se ata
   con su lado libre hacia afuera, hacia su árbol: el lado que trabaja da la vuelta al nudo, y entre dos nudos ya no hay cuerda
   para eso. Por eso la 3 se ve por detrás. La cuerda está atada en B desde el principio, y la que necesita la 3 sale de
   la que cuelga entre B y la del medio: mientras se ata, todo queda más cerca de B (`lugar_de_la_3`).
3. **Tensar el tendedero:** la mano jala la cuerda en A, donde se ata cuando queda tensa (Gabriel, 23 dic: ninguna cuerda se tensa
   entre dos nudos ya hechos). Al tensarse, los firmes de cada mariposa se ponen en línea y sale cuerda
   de sus nudos: lo hace el motor (`enderezar`).
4. **Colgar y el viento:** la bolsa, la taza y el farol suben con la mano, su gancho entra en la gaza y su peso entra. La cuerda,
   los nudos y lo que cuelga son un solo conjunto del motor (`Linea`): la cuerda baja con cada peso, y el viento mueve todo. Las
   argollas no se corren: cada nudo tiene siempre el mismo pedazo de cuerda.

La cuerda es una sola. La pieza: la mariposa del medio en `X`; hacia el árbol A, «argolla-1» y «hacia-a», y hacia el B, «argolla-3» y
«hacia-b», cada una desde el nudo del medio hacia afuera; «nudo-a» y «nudo-b», las de los árboles, desde que se atan (no se ven
en esas tomas). Lo que cuelga va en `movimientos`.

Unidades: diámetros (8 mm), newtons y segundos.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "tendedero-de-argollas"
Z = np.array([0.0, 0.0, 1.0])
MEDIO = (-250.0, 0.0, 191.5)     # d: el centro de la mariposa del medio mientras se ata: en la copia del lugar, 7 d más arriba, pero
                        # flojo el nudo es más alto y se salía del cuadro
ENTRE = 125.0           # d: de una mariposa a la siguiente (`lugares.ARGOLLAS`)
NUDO = 14.0             # d: desde el centro de la mariposa, donde termina el nudo y empieza la cuerda

# Mientras se ata
CUELGA = 130.0          # d: lo que baja la cuerda libre por delante, fuera del cuadro de la toma de cerca
CUELGA_OTRAS = 60.0     # d: y en las otras, que se ven de lejos
SOSTIENE = 45.0         # d: desde el paso 4, la mano tiene el firme libre a esta distancia del nudo
DELANTE = 7.0           # d: por delante del nudo
JUNTA = 5.0             # d: el radio con que dobla la cuerda que cuelga de la punta

CAE_MAS = 40.0          # lo más que cae la cuerda que cuelga entre dos puntos (`entre_dos`)
# Nodos por cuadro que corre, como mucho, el lugar donde la cuerda de la 3 se va del nudo (`hasta_donde`). Con 25 subía 35 d en
# 5 cuadros: en cámara rápida, un salto a la vista (25 dic).
CORRE = 12
MANO_FIRME = 16         # nodos de la punta del firme que la mano dobla en la ficha: la cuerda sigue desde ahí
DOBLA = 2.5             # d: el radio más cerrado con que dobla la cuerda floja

# Las otras argollas
RAPIDO = 6              # veces más rápido que la primera
RECOGE = 1.6            # s: la mano junta la cuerda para empezar cada una (la toma va a 4 veces)
DESFASE = 4.5           # s: lo que empieza la 1 después de la 3
SUELTA = 1.5            # s: y al final suelta todo, y la cuerda cuelga
ESTIRA = 0.02           # la parte de su largo que la escena puede estirar un tramo flojo, por el redondeo
FLOJA = 25.0            # d: la comba de la cuerda de la del medio a la mano
TIRANTE = 0.94          # lo que va de recta la cuerda entre la del medio y la que se está atando
ALTO_OTRAS = 190.0      # d: a qué altura se atan
TIRA_B = 0.8            # lo que va de recta, como mucho, la cuerda de la 3 al árbol B mientras se ata
ALISA = 30              # cuadros de su atado en que se reparte lo que la mano la mueve

# El motor
JALA = 40.0             # N: lo que jala la mano de los dos firmes al enderezar el nudo
PESO_GAZA = 10.0        # N: y lo que cuelga después de la gaza
TOMA = 12               # nodos de cada punta que se dejan fuera del nudo: los que toman las manos y lo que doblan
SEGUNDOS = 2.2          # s: lo que tarda en enderezarse, que es lo que dura tensar
TENSION = 34.0          # N: con lo que queda la cuerda al atarla en A
H_LINEA = 2.5           # d: entre nodo y nodo de la cuerda del conjunto
GAZA = 4.0              # d: por debajo de los firmes, donde empieza la gaza cuando cuelga algo
TRAMOS_NUDO = 8         # los tramos de la cuerda del conjunto que ocupa cada mariposa
FLOJO = 6.0             # d: lo que le sobra a la cuerda antes de tensarla
ASENTAR = 4.0           # s: lo que se deja colgar la cuerda floja antes de empezar
SUBPASOS = 2
QUIETA = 0.6            # s: después de tensar, antes de colgar
TRAE = 1.0              # s: lo que tarda la mano en subir cada cosa a su gaza
CADA = 1.1              # s: entre una y la siguiente
ASIENTA = 0.35          # s: lo que tarda la mano en soltar el peso
REPOSA = 1.2            # s: después de la última
VIENTO_S = 20.0         # s
SUBE = 110.0            # d: de dónde viene cada cosa: abajo del cuadro de la toma, en el horizontal
# d, a lo largo de la cuerda: en el vertical se ve más abajo, y la mano las trae desde los costados del cuadro. Con menos de
# 21 d la taza, o de 41 el farol, aparecían de la nada en los reels.
DE_LADO = {"taza": -30.0, "farol": 50.0, "bolsa": 0.0}
LEJOS = -3000.0         # d: donde espera lo que todavía no se cuelga (bajo la tierra)
# Lo que cuelga: su peso (N), su área para el viento (m²), y del centro de la mariposa a su centro de peso (d).
COSAS = {"bolsa": (6.0, 0.040, 42.0), "taza": (1.8, 0.0075, 27.0), "farol": (8.8, 0.032, 41.0)}
FRENA = 0.6             # N·s/d por cada N: lo que frena el gancho en la gaza (sobre la gravedad): se queda quieto en unos 4 s
ORDEN = ("taza", "farol", "bolsa")       # la bolsa, al final: la toma muestra las otras dos

H_ARGOLLA = 0.2         # d: entre nodo y nodo de las otras dos mariposas, como en la ficha
H_TRAMO = 1.0           # d: y de la cuerda que va a los árboles
N_TRAMO = 420           # sus nodos: de sobra para la que cuelga


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def al_tendedero(X, c, lado: int = 1) -> np.ndarray:
    """La mariposa X de la ficha, con su centro c en el origen: la gaza abajo y la cara de la ficha hacia +y, donde está quien mira.
    Con `lado` −1, media vuelta alrededor de la vertical: su lado libre queda hacia +x."""
    Q = np.asarray(X, float) - np.asarray(c, float)
    return np.column_stack([lado * Q[:, 0], lado * Q[:, 2], -Q[:, 1]])


class Largos:
    """Una cuerda en partes, cada una con lo que mide de cuerda (None, lo que mide su curva): se lee por su largo de cuerda, no por el de
    su curva, que cambia un poco (el motor la estira, y una junta corta por dentro). Así, cada nudo tiene siempre el
    mismo pedazo."""

    def __init__(self, partes: list, largos: list):
        s, C, t0 = [], [], 0.0
        for Q, m in zip(partes, largos):
            Q = np.asarray(Q, float)
            t = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
            m = t[-1] if m is None else m
            s.append(t0 + t * (m / t[-1]))
            C.append(Q)
            t0 += m
        self.s, self.C = np.concatenate(s), np.vstack(C)


def en_largo(C, s) -> np.ndarray:
    """La cuerda C (una curva o `Largos`) a los largos `s` desde su principio."""
    C = C if isinstance(C, Largos) else Largos([C], [None])
    return np.column_stack([np.interp(s, C.s, C.C[:, j]) for j in range(3)])


def colgada(p, d, en, cuelga: float, frente: float, sigue: float = 0.0) -> np.ndarray:
    """La cuerda libre que sale de p hacia d: sigue derecha `sigue` d (hasta la mano), cae por delante del nudo (`frente`, el lado de
    quien mira, en y) y sube hasta la mano de `en`, con `cuelga` d de asas."""
    p, d, en = np.asarray(p, float), _u(d), np.asarray(en, float)
    q = p + sigue * d
    va = (en - q) * [1.0, 1.0, 0.0]
    baja = _u(np.array([0.0, 0.12 * np.sign(frente), -1.0]) + 0.35 * _u(va))
    a, q1, t1 = P.arco(q, d, baja, JUNTA, [0.0, np.sign(frente), 0.0])
    p1 = q1 + cuelga * t1
    p1[1] += frente
    p2 = en - [0.0, 0.0, cuelga]
    u = np.linspace(0.0, 1.0, 240)[:, None]
    B = (1 - u) ** 3 * q1 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u ** 2 * p2 + u ** 3 * en
    recta = p + np.linspace(0.0, 1.0, max(2, int(sigue / 0.5)))[:, None] * (q - p)
    return P.unir(recta, a, B) if sigue > 0 else P.unir(a, B)


def entre_dos(p, d, q, dq, mide: float, frente: float = 0.0, sigue: float = 0.0) -> np.ndarray:
    """La cuerda de `mide` d que cuelga de p, de donde sale hacia d, a q, de donde sale hacia dq: dobla en cada punta y cae lo que le da su
    largo, por delante del nudo (`frente`, en y). Con `sigue`, la mano la tiene derecha los primeros d."""
    p, d, q, dq = np.asarray(p, float), _u(d), np.asarray(q, float), _u(dq)
    p1 = p + sigue * d
    va = _u(q - p1)
    lejos = float(np.linalg.norm(q - p1))
    lado = [0.0, np.sign(frente) or 1.0, 0.0]

    def con(cae, n=240, paso=0.05):
        a, a1, ta = P.arco(p1, d, _u(va - cae * Z), JUNTA, lado, paso)
        b, b1, tb = P.arco(q, dq, _u(-va - cae * Z), JUNTA, lado, paso)
        m = lejos * (0.35 + 0.12 * cae)
        c1, c2 = a1 + m * ta, b1 + m * tb
        c1 = c1 + [0.0, frente * min(1.0, cae), 0.0]
        u = np.linspace(0.0, 1.0, n)[:, None]
        return a, (1 - u) ** 3 * a1 + 3 * (1 - u) ** 2 * u * c1 + 3 * (1 - u) * u ** 2 * c2 + u ** 3 * b1, b[::-1]

    def largo(cae):
        return sigue + sum(P.largo(C) for C in con(cae, 50, 0.5))
    lo, hi = 0.0, CAE_MAS
    if largo(hi) < mide:
        raise ValueError(f"{mide:.0f} d de cuerda no caben colgando en {lejos:.0f} d")
    if largo(lo) < mide:
        for _ in range(12):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if largo(m) < mide else (lo, m)
        lo = 0.5 * (lo + hi)
    return P.unir(*([np.array([p, p1])] if sigue > 0 else []), *con(lo))


def floja(p, d, q, dq, mide: float) -> np.ndarray:
    """La cuerda de `mide` d que cuelga de p, de donde sale hacia d, a q, a donde llega con dq. Cuelga con pendiente cero en sus puntas,
    como en `puesto.curva`, que no la deja colgar tanto."""
    C = P.curva(p, d, q, dq, mano=5.0, n=160)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = s / s[-1]

    def con(comba):
        return C - (16.0 * comba * (u * (1 - u)) ** 2)[:, None] * Z
    lo, hi = 0.0, s[-1] ** 2 / (32 * DOBLA)
    if P.largo(con(hi)) < mide:
        raise ValueError(f"{mide:.0f} d de cuerda no caben colgando en {s[-1]:.0f} d")
    for _ in range(12):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if P.largo(con(m)) < mide else (lo, m)
    return con(0.5 * (lo + hi))


def fuera(X, c) -> int:
    """El primer nodo del nudo: hasta él, la cuerda del firme quieto está a más de NUDO d de su centro."""
    d = np.linalg.norm(np.asarray(X, float) - c, axis=1)
    return int(np.flatnonzero(d < NUDO)[0])


def hasta_donde(Xs: list, c, hasta: int, corre: int = CORRE) -> np.ndarray:
    """En cada cuadro, el nodo (sin pasar de `hasta`) desde donde la cuerda libre se va del nudo: el último que está a menos de NUDO d
    de su centro. Cuando la punta sale o vuelve a entrar, ese nodo salta: aquí llega antes y se va después, `corre` nodos
    por cuadro, así que nunca le falta cuerda al nudo."""
    e = np.array([np.flatnonzero(np.linalg.norm(np.asarray(X, float)[:hasta + 1] - c, axis=1) < NUDO)[-1] for X in Xs])
    for orden in (range(1, len(e)), range(len(e) - 2, -1, -1)):
        paso = orden.step
        for k in orden:
            e[k] = max(e[k], e[k - paso] - corre)
    return e


# --------------------------------------------------------------------------
# El motor: el nudo que se endereza y la línea con lo que cuelga
# --------------------------------------------------------------------------
def enderezar(Xf, c, aviso=print) -> dict:
    """La mariposa apretada `Xf`, colgada y con su cuerda cortada donde termina el nudo: dos manos jalan de los firmes, que se ponen
    en línea, y después un peso cuelga de la gaza. Da sus formas en cada cuadro (`X`, con el centro del nudo en el
    origen), en cuál termina de tensarse (`tensa`), su primer nodo (`i0`) y el de lo más bajo de la gaza (`gaza`)."""
    from ..fisica.usar import Mano, usar
    ALTO = 100.0            # lejos de la mesa del motor
    i0 = fuera(Xf, c)
    W = al_tendedero(Xf, c)[i0:] + [0.0, 0.0, ALTO]
    n = len(W)
    manos = [Mano(np.arange(3), [1, 0, 0], velocidad=5.0, fuerza=JALA, recorrido=9.0),
             Mano(np.arange(n - 3, n), [-1, 0, 0], velocidad=5.0, fuerza=JALA, recorrido=9.0)]
    a = usar(W, manos, solido=None, maximo=SEGUNDOS)
    Y = np.asarray(a.X[-1], float)
    g = int(np.argmin(Y[:, 2]))
    manos = [Mano(np.r_[0:3, n - 3:n], [1, 0, 0], velocidad=0.0, fuerza=400.0),
             Mano(np.arange(g - 4, g + 5), [0, 0, -1], velocidad=5.0, fuerza=PESO_GAZA, recorrido=5.0)]
    b = usar(Y, manos, solido=None, maximo=1.0)
    X = [np.asarray(x, float) - [0.0, 0.0, ALTO] for x in list(a.X) + list(b.X)[1:]]
    # Las manos mueven sus nodos juntos, sin doblarlos, y la cuerda dobla de golpe donde los toman: esa punta no se usa.
    X = [x[TOMA:n - TOMA] for x in X]
    aviso(f"  enderezar: {len(a.X)} y {len(b.X)} cuadros, de {_ancho(X[0]):.1f} a {_ancho(X[len(a.X) - 1]):.1f} d")
    return {"X": X, "tensa": len(a.X) - 1, "i0": i0 + TOMA, "gaza": g - TOMA, "fallas": list(a.fallas) + list(b.fallas)}


def _ancho(S) -> float:
    return float(np.linalg.norm(S[0] - S[-1]))


class Peso:
    """Una pieza del conjunto de un solo nodo: algo que cuelga, con su peso (`carga` N, que la mano suelta de a poco) y su área para
    el viento (m²)."""
    N = 1
    CD = 1.1

    def __init__(self, newtons: float, area: float, carga: float | None = None):
        from ..fisica.conjunto import G
        self.newtons, self.area = newtons, area
        self.carga = newtons if carga is None else carga
        self.masa = np.array([newtons / G])
        self.desde = -1

    @property
    def nodos(self) -> slice:
        return slice(self.desde, self.desde + 1)

    def evaluar(self, x, orden: int, proyectar: bool):
        import scipy.sparse as sp
        E = self.carga * float(x[2])
        if orden == 0:
            return E
        g = np.array([0.0, 0.0, self.carga])
        return E, g, (sp.csr_matrix((3, 3)) if orden > 1 else None)

    def freno(self, x):
        return None

    def aire(self, X, V, campo, t: float, rho: float):
        from ..fisica.viento import D_M
        W = np.zeros((1, 3)) if campo is None else campo.velocidad(X, t)
        k = 0.5 * rho * self.CD * self.area * float(np.linalg.norm(W - V * D_M))
        return k * D_M * np.eye(3)[None], k * W, None


def campo():
    """El viento de la escena: una brisa que cruza el tendedero de lado, con ráfagas."""
    from ..fisica.viento import Campo, Racha
    return Campo(np.array([-0.8, 0.6, 0.0]), media=3.5, desde=0.0, subir=1.2,
                 rachas=(Racha(2.2, 2.2, 4.0), Racha(6.5, 2.5, 5.0), Racha(11.0, 2.2, 4.5), Racha(15.5, 2.5, 5.0)),
                 centro=MEDIO)


class Linea:
    """El tendedero en el motor, de B1 a A1: la cuerda, que en cada mariposa mide lo que mide su nudo de un firme al otro, un peso
    chico en cada gaza y, cuando se cuelgan, las cosas. Los nudos, del 3 (junto a B) al 1."""

    def __init__(self, B1, A1, ancho0: float, ancho1: float, tramo: float):
        from ..fisica.conjunto import Conjunto, PiezaCuerda, Union
        from ..fisica.materiales import CUERDA_8MM
        from ..fisica.varilla import Varilla
        self.B1, self.A1 = np.asarray(B1, float), np.asarray(A1, float)
        self.ancho0, self.ancho1, self.tramo = ancho0, ancho1, tramo
        recto = float(np.linalg.norm(self.A1 - self.B1)) / (1.0 + TENSION / CUERDA_8MM.EA)
        # De B a la 3, lo que la deja en su lugar con la cuerda tensa; de la 1 a A, lo que falta.
        self.en_b = float(abs(self.B1[0] - (MEDIO[0] + ENTRE))) - ancho1 / 2
        self.en_a = recto - self.en_b - 2 * tramo - 3 * ancho1
        partes = [self.en_b, None, tramo, None, tramo, None, self.en_a]
        l, self.nudos, self.largos = [], [], []
        for v in partes:
            n = TRAMOS_NUDO if v is None else max(4, int(round(v / H_LINEA)))
            i = len(l)
            l += [(ancho0 if v is None else v) / n] * n
            self.largos.append(slice(i, i + n))
            if v is None:
                self.nudos.append((i, i + n // 2, i + n))
        self.cuerda = PiezaCuerda(Varilla(np.array(l), CUERDA_8MM))
        self.reposo(ancho0, 0.0)
        # Empieza colgada en una parábola, con sus nodos a sus largos.
        L = self.cuerda.varilla.l
        s = np.r_[0.0, np.cumsum(L)] / L.sum()
        X0 = self.B1 + s[:, None] * (self.A1 - self.B1) - (4 * 30.0 * s * (1 - s))[:, None] * Z
        self.n = len(X0)
        self.c = Conjunto([(self.cuerda, X0)], fijos=[0, self.n - 1])
        self.gazas, self.cosas = [], {}
        for _, m, _ in self.nudos:
            j = self.c.agregar(Peso(0.12, 0.0008), X0[m] - 8.0 * Z).start
            self.c.uniones.append(Union(j, m, L=8.0))
            self.gazas.append(j)
        self.c.visc = 0.05
        for _ in range(_q(ASENTAR)):
            self.c.paso(1.0 / P.FPS)
        self.c.parar()
        self.c.visc = 0.0

    def reposo(self, ancho: float, g: float) -> None:
        """Los largos de la cuerda con los nudos de `ancho` d de firme a firme y la mano de A jalando a la par, en la parte `g` de lo que
        tira."""
        for i, (a, _, b) in enumerate(self.nudos):
            self.cuerda.reposo(ancho / (b - a), slice(a, b))
        a = self.largos[-1]
        # Lo que sale de los tres nudos y lo que le sobraba a la cuerda lo recoge la mano de A.
        self.cuerda.reposo((self.en_a + 3 * (self.ancho1 - ancho) + FLOJO * (1 - g)) / (a.stop - a.start), a)

    def correr(self, segundos: float, antes=None) -> list:
        """Los cuadros que siguen, con `antes(t)` antes de cada subpaso (t, desde el principio de este pedazo). Cada uno: la
        cuerda, la dirección en que cuelga cada gaza y lo que cuelga de ella (0 a 1)."""
        out = []
        for f in range(_q(segundos)):
            for k in range(SUBPASOS):
                if antes is not None:
                    antes((f + (k + 1) / SUBPASOS) / P.FPS)
                self.c.paso(1.0 / (P.FPS * SUBPASOS))
            out.append(self.foto())
        return out

    def foto(self) -> dict:
        x = self.c.x
        baja, carga = [], []
        for k, (j, (_, m, _)) in enumerate(zip(self.gazas, self.nudos)):
            u, w = _u(x[j] - x[m]), 0.0
            if k in self.cosas:
                p, i = self.cosas[k]
                w = p.carga / p.newtons
                u = _u((1 - w) * u + w * _u(x[i] - x[m]))
            baja.append(u)
            carga.append(w)
        return {"X": x[:self.n].copy(), "baja": baja, "carga": carga}

    def colgar(self, k: int, que: str) -> Peso:
        """Cuelga `que` de la gaza k, con su peso todavía en la mano."""
        from ..fisica.conjunto import Union
        newtons, area, largo = COSAS[que]
        p = Peso(newtons, area, carga=0.0)
        m = self.nudos[k][1]
        i = self.c.agregar(p, self.c.x[m] - largo * Z, self.c.v[m]).start
        self.c.uniones.append(Union(i, m, L=largo))
        v = np.zeros(self.c.N)
        for q, j in [*self.cosas.values(), (p, i)]:
            v[j] = FRENA * q.masa[0]
        self.c.visc = v
        self.cosas[k] = (p, i)
        return p


# --------------------------------------------------------------------------
# De la línea a la cuerda
# --------------------------------------------------------------------------
def poner(S, foto: dict, k: int, nudos: list, lado: int) -> tuple[np.ndarray, np.ndarray]:
    """La forma S de la mariposa (con su firme quieto hacia +x) en el nudo k de la línea: sus dos puntas en las de la línea, y la gaza
    hacia donde cuelga. Con `lado` −1, con media vuelta. Da sus nodos y la dirección de lo que cuelga."""
    S = np.asarray(S, float) * [lado, lado, 1.0]
    ib, _, ia = nudos[k]
    pb, pa = foto["X"][ib], foto["X"][ia]
    sb, sa = (S[0], S[-1]) if lado > 0 else (S[-1], S[0])
    baja = foto["baja"][k]

    def marco(eje, abajo):
        e = _u(eje)
        d = _u(abajo - (abajo @ e) * e)
        return np.column_stack([e, np.cross(d, e), d])
    A, B = marco(pb - pa, baja), marco(sb - sa, -Z)
    # La gaza se inclina a lo largo de la cuerda lo que se inclina lo que cuelga, de a poco desde el nudo.
    ang = math.asin(float(np.clip(baja @ A[:, 0], -0.9, 0.9)))
    Q = (S - (sb + sa) / 2) @ B                        # a lo largo, de través, abajo
    a, b = Q[:, 0].copy(), Q[:, 2] - GAZA
    w = ang * P.suave(b / 6.0)
    Q[:, 0], Q[:, 2] = a * np.cos(w) + b * np.sin(w), GAZA + b * np.cos(w) - a * np.sin(w)
    return (pb + pa) / 2 + Q @ A.T, baja


def _sale(Y, punta: int) -> np.ndarray:
    """La dirección con que la cuerda sale del nudo Y por su primera punta (0) o la última (−1)."""
    return _u(Y[0] - Y[6]) if punta == 0 else _u(Y[-1] - Y[-7])


def tramo(p, d, L, q=None, dq=None, llega: float = 12.0) -> np.ndarray:
    """La cuerda de la línea L (los nodos del motor), desde la punta de un nudo, p, de donde sale hacia d, hasta la del siguiente, q,
    por donde ese sale con dq. Sin q, termina donde termina L."""
    L = np.asarray(L, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]
    i = int(np.searchsorted(s, llega))
    partes = [P.curva(p, d, L[i], _u(L[i + 1] - L[i - 1]), mano=4.0, n=60)]
    if q is None:
        partes.append(L[i + 1:])
    else:
        j = int(np.searchsorted(s, s[-1] - llega)) - 1
        partes += [L[i + 1:j], P.curva(q, dq, L[j], _u(L[j - 1] - L[j + 1]), mano=4.0, n=60)[::-1]]
    return P.unir(*partes)


class Cuerda:
    """Los pedazos en que se dibuja la cuerda, cada uno siempre con el mismo pedazo de cuerda: a cada lado de la mariposa del medio,
    `tramo` d hasta la otra y su nudo."""

    def __init__(self, i0: int, cola: int, h: float, entre: float, nudo: float):
        fin = entre + nudo                              # donde termina el nudo de la otra
        # Los nodos de X que no son del nudo: los del firme quieto, hacia B, y los `cola` últimos, hacia A.
        self.firme, self.cola = (i0 - np.arange(i0)) * h, np.arange(1, cola + 1) * h
        # La argolla de cada lado empieza donde termina la cuerda de X.
        self.s = {"3": np.linspace(i0 * h, fin, int((fin - i0 * h) / H_ARGOLLA) + 1),
                  "1": np.linspace(cola * h, fin, int((fin - cola * h) / H_ARGOLLA) + 1)}
        self.fin = fin

    def medio(self, der, M, izq) -> np.ndarray:
        """La cuerda de X: el nudo del medio, M, con los nodos que siguen en cada lado."""
        return np.vstack([en_largo(der, self.firme), M, en_largo(izq, self.cola)])

    def lado(self, cual: str, C) -> tuple[np.ndarray, np.ndarray]:
        """La cuerda C de un lado (desde la punta del nudo del medio hacia afuera): su argolla y lo que va al árbol."""
        C = C if isinstance(C, Largos) else Largos([C], [None])
        t = float(C.s[-1])
        return en_largo(C, self.s[cual]), P.repartir(en_largo(C, np.linspace(self.fin, t, int((t - self.fin) / 0.5) + 2)),
                                                     H_TRAMO, N_TRAMO)


def armar(Xs: list, fases: dict, fallas: list, nudo: dict, c, B1, A1, vb, va, cosas: dict, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), el nudo que se endereza (`enderezar`), su
    centro `c`, las puntas del tendedero y sus nudos en los árboles, y las `cosas`: por cada una, sus objetos del lugar,
    con el punto de su gaza."""
    Xs = [np.asarray(x, float) for x in Xs]
    n_atado = len(Xs)
    fases = {k: tuple(v) for k, v in fases.items()}
    fallas = list(fallas) + [f"enderezar: {f}" for f in nudo["fallas"]]
    i0, S, tensa = nudo["i0"], nudo["X"], nudo["tensa"]
    h = P.largo(Xs[-1]) / (len(Xs[-1]) - 1)
    i1 = i0 + len(S[0]) - 1                              # el nudo son los nodos de i0 a i1
    cola = len(Xs[-1]) - 1 - i1
    mide_nudo = (i1 - i0) * h
    ancho0, ancho1 = _ancho(S[0]), _ancho(S[tensa])
    entre = ENTRE - ancho1                               # la cuerda de un nudo al siguiente
    if entre < i0 * h:
        raise ValueError(f"el firme de la ficha ({i0 * h:.0f} d) no cabe entre dos mariposas ({entre:.0f} d)")
    pedazos = Cuerda(i0, cola, h, entre, mide_nudo)
    P0 = np.asarray(MEDIO, float)

    # Los cuadros: el atado, lo escondido, las otras dos, tensar, colgar y el viento.
    t_otras = n_atado                                    # aquí cambia la toma, y la del medio, de lugar
    pasos = np.unique(np.r_[np.arange(0, n_atado - 1, RAPIDO), n_atado - 1])
    ata = _q(RECOGE) + len(pasos)
    dura = _q(DESFASE) + ata + _q(SUELTA)
    t_tensar = t_otras + dura
    fases["las otras argollas"] = (t_otras, t_tensar)

    # El motor, desde que la cuerda cuelga floja.
    li = Linea(B1, A1, ancho0, ancho1, entre)
    fotos = [li.foto()]
    anchos = [_ancho(x) for x in S[:tensa + 1]]
    fotos += li.correr(tensa / P.FPS, lambda t: li.reposo(float(np.interp(t * P.FPS, np.arange(tensa + 1), anchos)),
                                                          float(P.suave(t * P.FPS / tensa))))
    fases["tensar el tendedero"] = (t_tensar, t_tensar + len(fotos) - 1)
    atada = t_tensar + len(fotos) - 1                    # el nudo de A
    fotos += li.correr(QUIETA)
    t_colgar = t_tensar + len(fotos) - 1
    llegan, m0 = {}, len(fotos) - 1
    for i, que in enumerate(ORDEN):
        k = cosas[que]["nudo"]
        falta = m0 + _q(i * CADA + TRAE) - (len(fotos) - 1)
        fotos += _con_pesos(li, falta / P.FPS)
        li.colgar(k, que)
        llegan[que] = t_tensar + len(fotos) - 1
        li.cosas[k][0].desde_t = 0.0
    fotos += _con_pesos(li, REPOSA)
    fases["colgar"] = (t_colgar, t_tensar + len(fotos) - 1)
    li.c.t, li.c.aire = 0.0, campo()
    fotos += _con_pesos(li, VIENTO_S)
    F = t_tensar + len(fotos)
    fases["viento"] = (fases["colgar"][1], F - 1)
    aviso(f"  la línea: {li.n} nodos, {len(fotos)} cuadros, {li.c.newton} iteraciones")

    en_b = entre + mide_nudo + li.en_b                   # la cuerda de la del medio al nudo de B: siempre la misma
    tb = _u(vb[-1] - vb[-4])                             # y hacia dónde sale de él
    estira = [0.0]

    def cabe(C, mide: float) -> np.ndarray:
        """La cuerda C, que mide `mide`: apunta cuánto la estira la escena."""
        estira.append(P.largo(C) / mide - 1.0)
        return C

    # --- La cuerda en cada cuadro ---
    X, lados = [], {"1": [], "3": []}

    def guarda(Xm, der, izq):
        X.append(Xm)
        lados["3"].append(der)
        lados["1"].append(izq)

    paso4 = fases["paso 4"][0] if "paso 4" in fases else 0
    fin4 = fases["paso 4"][1] if "paso 4" in fases else 1
    c = np.asarray(c, float)

    def libre(i: int, Y, hasta, frente: float, cuelga: float) -> np.ndarray:
        """La cuerda que sigue del lado libre en el cuadro i del atado Y (ya puesto), desde donde termina su nudo: la mano dobla de
        golpe la punta de la ficha, y aquí la cuerda sigue."""
        Y = Y[:i1 + 1]
        g = float(P.suave((i - paso4 - 0.6 * (fin4 - paso4)) / max(0.4 * (fin4 - paso4), 1)))
        return colgada(Y[-1], _sale(Y, -1), hasta, cuelga, frente, SOSTIENE * g)

    # 1. El atado, en la del medio.
    for i, x in enumerate(Xs):
        Y = P0 + al_tendedero(x, c)
        m = min(MANO_FIRME, i0)
        falta = en_b - (i0 - m) * h
        der = Largos([Y[m:i0 + 1][::-1], cabe(entre_dos(Y[m], _sale(Y[m:], 0), B1, tb, falta), falta)], [(i0 - m) * h, falta])
        izq = libre(i, Y, A1, DELANTE, CUELGA)
        guarda(pedazos.medio(der, Y[i0:i1 + 1], izq), pedazos.lado("3", der), pedazos.lado("1", izq))

    # 2. Las otras dos, cada una con su lado libre hacia su árbol. La del medio va donde la deja la cuerda.
    sale3 = hasta_donde([Xs[i] for i in pasos], c, i1)
    x3, x2 = lugar_de_la_3([Xs[i] for i in pasos], c, sale3, i0, i1, h, entre, li.en_b, B1, S[0])

    def M_en(k: int) -> np.ndarray:
        return S[0] + [x2[k], 0.0, MEDIO[2]]

    def suelta_(lado: str, M) -> np.ndarray:
        """Un lado de la del medio (M) antes de atar la otra: cuelga hasta B, o hasta la mano que está en A."""
        if lado == "3":
            return Largos([cabe(entre_dos(M[0], _sale(M, 0), B1, tb, en_b), en_b)], [en_b])
        return P.curva(M[-1], _sale(M, -1), A1, _u((A1 - M[-1]) * [1.0, 1.0, 0.0]), FLOJA, mano=5.0)

    def atando(lado: str, M, k: int):
        """Un lado de la del medio (M) con la otra en el paso k de su atado."""
        s, punta = (-1, 0) if lado == "3" else (1, -1)
        i = int(pasos[k])
        j = fuera(Xs[i], c)
        Y = al_tendedero(Xs[i], c, s) + [0.0, 0.0, ALTO_OTRAS]
        p, d = M[punta], _sale(M, punta)
        mide = entre - (i0 - j) * h                      # la cuerda entre los dos nudos
        Y[:, 0] += x3[k] if lado == "3" else p[0] - _de_lado(mide, Y[j, 2] - p[2]) - Y[j, 0]
        va = cabe(floja(p, d, Y[j], _u(Y[j + 5] - Y[j]), mide), mide)
        if lado == "1":
            return Largos([va, Y[j:i1 + 1], libre(i, Y, A1, DELANTE, CUELGA_OTRAS)], [mide, (i1 - j) * h, None])
        # La de la 3 está atada en B y no alcanza para la vuelta que da la mano en la ficha: desde que sale del nudo, cuelga.
        e = int(sale3[k])
        falta = li.en_b + (i1 - e) * h
        sigue = cabe(entre_dos(Y[e], _sale(Y[:e + 1], -1), B1, tb, falta, -DELANTE), falta)
        return Largos([va, Y[j:e + 1], sigue], [mide, (e - j) * h, falta])

    def de(lado: str, C) -> tuple:
        """Un lado listo: su argolla, lo que va al árbol y los nodos de X que van por él."""
        return (*pedazos.lado(lado, C), en_largo(C, pedazos.firme if lado == "3" else pedazos.cola))

    recoge, desfase, ultimo = _q(RECOGE), _q(DESFASE), len(pasos) - 1
    fin_atar = desfase + ata
    fin_X, der, izq = _de_linea(fotos[0], S[0], li.nudos, entre, mide_nudo, pedazos)
    fin_d, fin_i = pedazos.lado("3", der), pedazos.lado("1", izq)
    for r in range(dura + 1):
        M = M_en(min(max(r - recoge, 0), ultimo))
        lado = {}
        for l, sale in (("3", 0), ("1", desfase)):
            q = r - sale
            k = min(max(q - recoge, 0), ultimo)
            este = de(l, atando(l, M, k)) if q > 0 else None
            if q < recoge:
                antes = de(l, suelta_(l, M))
                g = float(P.suave(q / recoge))
                este = antes if este is None else (*_dos(antes, este, g), _entre(antes[2], este[2], g))
            lado[l] = este
        Xm = np.vstack([lado["3"][2], M, lado["1"][2]])
        g = float(P.suave((r - fin_atar) / max(dura - fin_atar, 1)))
        guarda(_entre(Xm, fin_X, g), _dos(lado["3"], fin_d, g), _dos(lado["1"], fin_i, g))

    # 3. Tensar, colgar y el viento: la línea del motor con sus tres nudos.
    gazas = np.zeros((F, 3, 3))
    bajan = np.tile(-Z, (F, 3, 1))
    for m, fo in enumerate(fotos):
        if m:
            Xm, der, izq = _de_linea(fo, S[min(m, tensa)], li.nudos, entre, mide_nudo, pedazos, S[tensa], S[-1])
            guarda(Xm, pedazos.lado("3", der), pedazos.lado("1", izq))
        for k in range(3):
            forma = _con_peso(S[min(m, tensa)], S[tensa], S[-1], fo["carga"][k])
            Y, baja = poner(forma, fo, k, li.nudos, -1 if k == 0 else 1)
            gazas[t_tensar + m, k], bajan[t_tensar + m, k] = Y[nudo["gaza"]], baja

    F_ = len(X)
    cuerdas = {}
    for l, arbol, desde_nudo, v in (("1", "a", atada, va), ("3", "b", 0, vb)):
        cuerdas[f"argolla-{l}"] = {"desde": 0, "pos": np.asarray([q[0] for q in lados[l]], np.float32)}
        cuerdas[f"hacia-{arbol}"] = {"desde": 0, "pos": _seguida([q[1] for q in lados[l]])}
        cuerdas[f"nudo-{arbol}"] = {"desde": desde_nudo, "pos": np.repeat(np.asarray(v, np.float32)[None], F_ - desde_nudo, axis=0)}
    movimientos = _movimientos(cosas, llegan, gazas, bajan, F_)

    fallas += P.sin_tensar("el tendedero", _entero(cuerdas, X, atada), 0)
    con_quiebre, peor = P.quiebres(X, cuerdas, F_, [("nudo-b", False), ("hacia-b", True), ("argolla-3", True), ("X", False),
                                                    ("argolla-1", False), ("hacia-a", False), ("nudo-a", True)],
                                   atado=t_tensar - _q(SUELTA))
    # Mientras se atan las otras dos, ningún quiebre es más grande que los del atado mismo, que ahí se ven de lejos.
    del_atado = max(P.QUIEBRE, max(P.quiebre(x)[0] for x in Xs)) + 2.0
    for q, (ang, f) in peor.items():
        if q.endswith(P.EN_EL_ATADO) and ang > del_atado:
            con_quiebre.append(f"quiebre de {ang:.0f}° en {q}, en el cuadro {f}")
    if max(estira) > ESTIRA:
        fallas.append(f"la cuerda se estira un {100 * max(estira):.0f} % mientras se atan las otras")
    baja_ = [round(float(B1[2] - gazas[fases["colgar"][1], k, 2]), 1) for k in range(3)]
    tension = [round(float(np.median(li.cuerda.tension(li.c.x))), 1)]
    medidas = {"cuadros": F_, "segundos": round((F_ - 1) / P.FPS, 2), "cuadros_atado": n_atado,
               "ancho_del_nudo": [round(ancho0, 1), round(ancho1, 1)], "entre": round(entre, 1), "estira": round(max(estira), 3),
               "gazas_bajan": baja_, "tension_al_final": tension, "newton": li.c.newton, "sin_converger": li.c.sin_converger,
               "bajo": round(float(min(np.nanmin(q["pos"][..., 2]) for q in cuerdas.values())), 1),
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0), "quiebres": peor}
    if li.c.sin_converger:
        fallas.append(f"{li.c.sin_converger} subpasos de la línea sin converger")
    return Escena33(X, fases, fallas + con_quiebre, medidas, cuerdas, movimientos,
                    {"argollas": {"cosas": {q: v["objetos"] for q, v in cosas.items()}, "llegan": llegan}})


def _con_pesos(li: Linea, segundos: float) -> list:
    """`Linea.correr`, con cada cosa que se acaba de colgar soltada de a poco."""
    relojes = {k: getattr(p, "desde_t", ASIENTA) for k, (p, _) in li.cosas.items()}

    def antes(t):
        for k, (p, _) in li.cosas.items():
            p.carga = p.newtons * float(P.suave((relojes[k] + t) / ASIENTA))
    out = li.correr(segundos, antes)
    for k, (p, _) in li.cosas.items():
        p.desde_t = relojes[k] + segundos
    return out


def _con_peso(forma, tensa, cargada, w: float) -> np.ndarray:
    """La forma del nudo con lo que cuelga de su gaza (w, de 0 a 1)."""
    return forma if w <= 0 else (1 - w) * np.asarray(tensa) + w * np.asarray(cargada)


def _de_linea(fo: dict, forma, nudos: list, entre: float, mide_nudo: float, pedazos: Cuerda, tensa=None,
              cargada=None):
    """La mariposa del medio y los dos lados de la cuerda, desde la foto de la línea."""
    Y = [poner(_con_peso(forma, tensa, cargada, fo["carga"][k]), fo, k, nudos, -1 if k == 0 else 1)[0] for k in range(3)]
    L = fo["X"]
    # Hacia B: la 3 va con media vuelta, así que su firme quieto (su primer nodo) mira a la del medio.
    va = tramo(Y[1][0], _sale(Y[1], 0), L[nudos[0][2]:nudos[1][0] + 1][::-1], Y[0][0], _sale(Y[0], 0))
    sigue = tramo(Y[0][-1], _sale(Y[0], -1), L[:nudos[0][0] + 1][::-1])
    der = Largos([va, Y[0], sigue], [entre, mide_nudo, None])
    va = tramo(Y[1][-1], _sale(Y[1], -1), L[nudos[1][2]:nudos[2][0] + 1], Y[2][0], _sale(Y[2], 0))
    sigue = tramo(Y[2][-1], _sale(Y[2], -1), L[nudos[2][2]:])
    izq = Largos([va, Y[2], sigue], [entre, mide_nudo, None])
    return pedazos.medio(der, Y[1], izq), der, izq


def _entre(A, B, g: float) -> np.ndarray:
    return np.asarray(A) if g <= 0 else np.asarray(B) if g >= 1 else (1 - g) * np.asarray(A) + g * np.asarray(B)


def _dos(a, b, g: float) -> tuple[np.ndarray, np.ndarray]:
    """De un lado de la cuerda (su argolla y lo que va al árbol) a otro."""
    if g <= 0 or g >= 1:
        return a if g <= 0 else b
    llenos = [q[1][np.all(np.isfinite(q[1]), axis=1)] for q in (a, b)]
    n = max(len(q) for q in llenos)
    A, B = (P.remuestrear(q, P.largo(q) / (n - 1), n) for q in llenos)
    C = np.full((N_TRAMO, 3), np.nan)
    C[:n] = _entre(A, B, g)
    return _entre(a[0], b[0], g), C


def _seguida(pos: list) -> np.ndarray:
    """Los cuadros de un tramo, sin los nodos que nunca se ven."""
    n = max(int(np.count_nonzero(np.isfinite(q[:, 0]))) for q in pos)
    return np.asarray([q[:n] for q in pos], np.float32)


def _entero(cuerdas: dict, X: list, desde: int) -> list:
    """El tendedero entero, de árbol a árbol, uno de cada 20 cuadros desde `desde`."""
    return [np.vstack([cuerdas["hacia-b"]["pos"][k][::-1], cuerdas["argolla-3"]["pos"][k][::-1], X[k],
                       cuerdas["argolla-1"]["pos"][k], cuerdas["hacia-a"]["pos"][k]]) for k in range(desde, len(X), 20)]


def _de_lado(mide: float, sube: float) -> float:
    """Lo que va de lado la cuerda de `mide` d entre la del medio y la que se está atando, con lo que `sube`."""
    return math.sqrt(max((TIRANTE * mide) ** 2 - sube * sube, 1.0))


def lugar_de_la_3(Xs: list, c, sale, i0: int, i1: int, h: float, entre: float, en_b: float, B1, S0) -> tuple[np.ndarray, np.ndarray]:
    """Dónde va el centro de la mariposa 3 (x) en cada cuadro de su atado, y el de la del medio. La cuerda ya está atada en B: la 3 va tan
    cerca de B como le pide la cuerda que va de ella (de su nodo `sale`) a B, que no se estira, y solo se aleja; la del medio, a lo que da la
    cuerda que hay entre las dos."""
    B1 = np.asarray(B1, float)
    pide, va = [], []
    for X, e in zip(Xs, sale):
        Y = al_tendedero(X, c, -1) + [0.0, 0.0, ALTO_OTRAS]
        dy, dz = B1[1] - Y[e, 1], B1[2] - Y[e, 2]
        pide.append(B1[0] - math.sqrt(max((TIRA_B * (en_b + (i1 - e) * h)) ** 2 - dy * dy - dz * dz, 1.0)) - Y[e, 0])
        j = fuera(X, c)
        sube = Y[j, 2] - (S0[0, 2] + MEDIO[2])
        va.append(Y[j, 0] - _de_lado(entre - (i0 - j) * h, sube) - S0[0, 0])
    pide = np.maximum.accumulate(np.array(pide)[::-1])[::-1]
    n = ALISA
    # El mayor de los que vienen en 2n cuadros, y después su media: nunca queda más lejos de lo que pide la cuerda.
    x3 = np.convolve(np.r_[np.full(n, pide[0]), pide, np.full(n, pide[-1])], np.full(2 * n + 1, 1 / (2 * n + 1)), "valid")
    x3 = np.maximum(x3, pide)
    return x3, x3 + np.array(va)


def _lleva(t: float, frente, lado: float) -> np.ndarray:
    """De su lugar en la gaza a donde la tiene la mano, con `t` de 0 (nace fuera del cuadro, abajo y a `lado`) a 1 (apoyada)."""
    # Sube hasta un poco más arriba de lo más bajo de la gaza, entra y se apoya.
    sube, entra, apoya = (float(P.suave(v)) for v in (t / 0.7, (t - 0.68) / 0.17, (t - 0.83) / 0.17))
    return np.array([(1 - sube) * lado, 0.0, -(1 - sube) * SUBE + 2.5 * sube * (1 - apoya)]) - (6.0 * (1 - entra)) * np.asarray(frente, float)


def _movimientos(cosas: dict, llegan: dict, gazas, bajan, F: int) -> dict:
    """Cada cosa con su gancho: espera lejos; la mano la sube por detrás de la cuerda, mete el gancho en la gaza y la suelta; después
    va con la gaza, y se inclina con lo que cuelga."""
    out = {}
    trae = _q(TRAE)
    for que, q in cosas.items():
        k, G, frente = q["nudo"], np.asarray(q["gaza"], float), np.asarray(q["frente"], float)
        llega = llegan[que]
        M = np.repeat(np.eye(4)[None], F, axis=0)
        M[:llega - trae + 1, 2, 3] = LEJOS
        for f in range(llega - trae + 1, F):
            lleva = np.zeros(3)
            if f < llega:
                lleva = _lleva(1.0 - (llega - f) / trae, frente, DE_LADO[que])
            g = float(P.suave((f - llega) / _q(ASIENTA)))
            R = _hacia(_u((1 - g) * -Z + g * bajan[f, k]))
            M[f, :3, :3] = R
            M[f, :3, 3] = gazas[f, k] + lleva - R @ G
        for nombre in q["objetos"]:
            out[nombre] = M
    return out


def _hacia(baja) -> np.ndarray:
    """El giro más corto que lleva la vertical hacia `baja`."""
    v = np.cross(-Z, baja)
    c = float(-Z @ baja)
    K = np.array([[0.0, -v[2], v[1]], [v[2], 0.0, -v[0]], [-v[1], v[0], 0.0]])
    return np.eye(3) + K + K @ K / (1.0 + c)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena de la mariposa alpina con los tramos del atado del video (`video.atar`)."""
    from .. import lugares as L
    from .puntas import en_el_arbol, tendido
    l = L.lugar("arboles")
    p = next(q for nombre, slug, q in l.nudos if slug == "mariposa-alpina")
    a, b = (l.objeto(n).datos for n in p["arboles"])
    B1, A1 = tendido(b, a, p["alto"])
    vb, va = en_el_arbol(b, p["alto"], A1), en_el_arbol(a, p["alto"], B1)
    h = float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    Xf = np.asarray(Xs[-1], float)
    c = L.nucleo(Xf)
    cosas = {}
    for k, q in enumerate(p["argollas"], 1):
        # Los nudos de la línea van de B a A: el 3, el 2 y el 1.
        cosas[q["que"]] = {"nudo": 3 - k, "gaza": q["gaza"], "frente": np.cross(Z, _u((B1 - A1) * [1.0, 1.0, 0.0])),
                           "objetos": [f"gancho-{k}", q["que"]] + ([f"{q['que']}-cordel"] if q["que"] == "bolsa" else [])}
    return armar(Xs, fases, fallas, enderezar(Xf, c, aviso), c, B1, A1, vb, va, cosas, aviso=aviso)
