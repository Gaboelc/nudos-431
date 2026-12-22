"""«En la práctica» del puño de mono: por encima de una rama alta (`rama-alta`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** y **apretar** (el paso 6 de la ficha), con la cara de la ficha hacia la toma «puno» y el firme colgando.
2. **Lanzar,** con el motor: el puño sale de la mano, del lado de +y, y la cuerda sale detrás. Pasa por encima de la
   rama, la cuerda cae sobre ella, y el puño baja del otro lado con su peso hasta donde cuelga la copia del lugar.

Quien lanza no se ve, y hace tres cosas: pisa la cuerda donde la del lugar llega a la tierra (`PISA`), que es lo que
detiene al puño; tiene en la mano la cuerda que sube, así que el puño no carga lo que cuelga de la mano a la tierra; y,
cuando la cuerda ya está en la rama, levanta la mano para que corra. Sin eso, el roce con la rama deja al puño arriba.

El puño se ata junto a donde va a colgar y se lanza desde el otro lado: entre «apretar» y «lanzar» hay un corte, y por eso
«lanzar» empieza un cuadro después. En el motor es el peso de su cuerda, repartido en lo que mide (`BOLA`); en la escena,
el nudo ya apretado, que va entero como un cuerpo.

La pieza: la cuerda del atado en `X`, del firme al chicote, con `visible`, y en `cuerdas["larga"]` lo que sigue del firme.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "rama-alta"
Z = np.array([0.0, 0.0, 1.0])
G = 9.81 / 0.008        # d/s²: la gravedad

# El atado, en el aire
CAE_DESDE = 19.0        # d: del centro del puño, donde el firme empieza a colgar: las vueltas flojas llegan a 18
CAE_ANCHO = 12.0
EN_TIERRA = 40.0        # d: lo que se ve del firme en la tierra, mientras se ata

# El tiro
H = 1.25                # d: los tramos de la cuerda en el motor. Más largos que donde empieza el contacto (1,05): si no, cada
                        # tramo roza con el que sigue al de al lado, y la cuerda queda tiesa en el aire (22 dic, con 1 d)
BOLA = 12.0             # d: lo que mide el puño a lo largo de la cuerda, y donde va repartido su peso
DESDE_Y = 95.0          # d: de la rama a donde el puño sale de la mano, y su altura
DESDE_Z = 260.0         # (2,1 m: con el brazo estirado)
MANO_Y = 25.0           # d: del puño a la otra mano, la que da la cuerda
TIRO = (-350.0, 1440.0)  # d/s: hacia la rama y hacia arriba: 11,9 m/s. Todavía no pasa: llega a 460 d
                        # y choca con la rama por debajo (22 dic, corrida 5; `tasks/t/escenas-33.md`)
LLEVA = 60.0            # d: la cuerda junto al puño que ya sale con él
MANO_ALTO = (150.0, 265.0)      # d: la mano al lanzar, y levantada para que la cuerda corra (1,2 y 2,1 m)
LEVANTA = (0.9, 1.5)    # s: cuándo la levanta
BAJA_MANO = 1.0         # s: lo que tarda en bajarla, con el puño ya abajo
PISA = 140.0            # d: de la rama a donde la cuerda del lugar llega a la tierra (`lugares._poner_puno`)
COLA = 80.0             # d: y lo que sigue por la tierra
PIE = 10                # d: lo que la cuerda tarda en curvarse a cada lado de donde se pisa
MAXIMO = 12.0           # s: lo más que dura el tiro
LLEGA = 3.0             # d: el puño llegó: está a esto de donde cuelga, y ya no baja
CALMA = 1.5             # 1/s: lo que se apaga el mecerse, ya abajo (el de `levantar`)
QUIETO = 1.0            # d/s: y termina cuando va más despacio que esto
AIRE = 3e-6             # N·s/d por nodo: el aire, casi nada (`anilla.AIRE`)
RAYLEIGH = 0.0          # s: sin el freno interno del integrador, que no deja girar los tramos: con 0,005, una cuerda que
                        # se suelta cae la mitad de lo que debe (`guiones/freno_que_traba.py`), y el tiro se queda corto
SOSTIENE = 20.0         # N: la rigidez del contacto
AL_PUNO = 9.0           # d: del centro del puño a donde empieza su firme (`lugares.PUNO_ENTRA`)
REPARTE = 6.0           # d: junto al puño, donde se reparte lo que el firme se aparta de la cuerda del motor
RAMA_LARGO = 120.0      # d: el pedazo de la rama que choca, alrededor de donde pasa la cuerda
LIBRA = 6.25 + 0.5      # d: el radio del puño y un poco más: lo que tiene que pasar del centro del puño a la rama


@dataclass(frozen=True)
class Rama:
    """El pedazo de la rama por donde pasa la cuerda, para el motor."""
    centro: tuple
    eje: tuple
    radio: float

    def mallas_motor(self, adentro: float) -> list:
        from ..fisica.contacto import cilindro
        return [cilindro(self.centro, self.eje, self.radio - adentro, RAMA_LARGO, 48)]

    def distancia(self, p) -> np.ndarray:
        """De los puntos p a la corteza."""
        D = np.asarray(p, float) - np.asarray(self.centro, float)
        u = np.asarray(self.eje, float)
        return np.linalg.norm(D - (D @ u)[..., None] * u, axis=-1) - self.radio


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _q(s: float) -> int:
    return int(round(s * P.FPS))


# --------------------------------------------------------------------------
# El tiro, con el motor: el origen, en la tierra debajo de la rama
# --------------------------------------------------------------------------
def largo_total(s: Rama, cuelga: float) -> float:
    """Lo que mide la cuerda de donde se pisa a la punta del puño, con el puño colgado a la altura `cuelga`: así, al
    acabarse la cuerda, el puño queda ahí."""
    alto = s.centro[2]
    toca = math.pi / 2 + math.atan2(alto, PISA)              # lo que la cuerda rodea la rama
    return math.hypot(alto, PISA) + toca * (s.radio + 0.5) + alto - cuelga + BOLA / 2


def en_la_mano(total: float, h: float = H) -> np.ndarray:
    """La cuerda antes de lanzar, del puño a donde se pisa, de `total` d: el puño cuelga de una mano, la cuerda pasa por
    la otra, y lo demás está en la tierra, en idas y vueltas, antes de donde se pisa."""
    a, mano = np.array([0.0, DESDE_Y, DESDE_Z]), DESDE_Y + MANO_Y
    r0, r1 = 0.35 * MANO_Y, 0.15 * MANO_Y                    # el seno entre las dos manos, y la vuelta sobre la segunda
    f = np.linspace(0.0, math.pi, 25)[:, None]
    y = np.array([0.0, 1.0, 0.0])
    p0 = np.array([0.0, DESDE_Y, MANO_ALTO[0] - 10.0])
    seno = p0 + r0 * ((1 - np.cos(f)) * y - np.sin(f) * Z)
    p1 = np.array([0.0, mano - 2 * r1, MANO_ALTO[0]])
    vuelta = p1 + r1 * ((1 - np.cos(f)) * y + np.sin(f) * Z)
    en_mano = P.unir(np.linspace(a, p0, 40), seno, np.linspace(seno[-1], p1, 12), vuelta)
    fin, paso = np.array([0.0, PISA, P.SUELO]), 7.0

    def cuerda(n, medio):
        """Con `n` vueltas en la tierra, cada una hasta `medio` d a cada lado."""
        y0 = PISA - 9.0 - n * paso
        p = [P.curva(en_mano[-1], -Z, [8.0, y0, P.SUELO], [1.0, 0.0, 0.0])]
        lado = 1.0
        for _ in range(n):
            g = np.linspace(0.0, math.pi, 13)
            p.append(np.column_stack([lado * (medio + paso / 2 * np.sin(g)), y0 + paso / 2 * (1 - np.cos(g)),
                                      np.full(13, P.SUELO)]))
            y0, lado = y0 + paso, -lado
        p.append(P.curva(p[-1][-1], [lado, 0.0, 0.0], fin, y))
        return P.unir(en_mano, *p)

    # Angostas: al jalar la cuerda se levanta de a poco, y no arrastra por la tierra una vuelta larga entera.
    for n in range(2, 16):
        lo, hi = 8.0, 20.0
        if not P.largo(cuerda(n, lo)) <= total <= P.largo(cuerda(n, hi)):
            continue
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if P.largo(cuerda(n, m)) < total else (lo, m)
        W = cuerda(n, lo)
        return P.remuestrear(W, P.largo(W) / round(P.largo(W) / h))
    raise ValueError(f"la cuerda de {total:.0f} d no cabe en la tierra, junto a quien la lanza")


@dataclass
class Tiro:
    """Lo que da `tirar`: la cuerda en cada cuadro, de la punta del puño a donde se pisa, sus fallas y sus medidas."""
    X: list
    fallas: list
    medidas: dict


def tirar(s: Rama, cuelga: float, bola: float, tiro=TIRO, h: float = H, maximo: float = MAXIMO,
          aviso=None) -> Tiro:
    """El puño lanzado por encima de la rama `s`, hasta quedar colgado a la altura `cuelga`. `bola`: los d de cuerda que
    lleva el puño, que son su peso."""
    from ..fisica.asentar import material_de
    from ..fisica.atar import SUBPASOS, Cuadros, _mesa_y_anfitrion, _subpaso, comprobar
    from ..fisica.contacto import rigidez_barrera
    from ..fisica.integrador import Sistema
    from ..fisica.usar import TOL_USO
    from ..fisica.varilla import Varilla
    x = en_la_mano(largo_total(s, cuelga), h)
    x[:, 2] = np.maximum(x[:, 2], P.SUELO + 0.02)
    n = len(x)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1)
    mat, dt = material_de(1.0), 1.0 / (P.FPS * SUBPASOS)
    nb = max(2, int(round(BOLA / h)) + 1)
    en_bola = min(nb - 1, int(round(BOLA / 2 / h)))
    # Al peso de la cuerda que ya está en esos nodos se le suma lo que falta para el del puño.
    extra = np.zeros(n)
    extra[:nb] = max(bola - BOLA, 0.0) * mat.peso_por_d / nb
    arco = np.arange(n) * h
    v = np.outer(np.clip(1.0 - (arco - BOLA) / LLEVA, 0.0, 1.0), [0.0, *tiro])
    fijos = np.arange(n - 2, n)
    malla, kappa = _mesa_y_anfitrion(x, s), rigidez_barrera(max(1.0, SOSTIENE * h))
    var = Varilla(largos, mat)
    var.peso_nodo = var.peso_nodo + extra
    masa = mat.peso_por_d * h / G + extra / G
    out = Cuadros(X=[x.copy()])
    llego, por = None, "tiempo"
    for i in range(1, _q(maximo) + 1):
        t = i / P.FPS
        mano = MANO_ALTO[0] + (MANO_ALTO[1] - MANO_ALTO[0]) * float(P.suave((t - LEVANTA[0]) / (LEVANTA[1] - LEVANTA[0])))
        if llego is not None:
            mano *= 1.0 - float(P.suave((t - llego) / BAJA_MANO))
        visc = AIRE + (0.0 if llego is None else 2.0 * CALMA * masa)
        for j in range(1, SUBPASOS + 1):
            # La mano sostiene lo que cuelga debajo de ella, en los últimos nodos que van por encima.
            fuerzas = np.zeros((n, 3))
            arriba = np.flatnonzero((x[:, 2] > mano) & (x[:, 1] > s.radio))
            if len(arriba) and arriba[-1] > nb:
                k = int(arriba[-1])
                toma = np.arange(max(nb, k - int(round(15.0 / h))), k + 1)
                fuerzas[toma, 2] = mat.peso_por_d * h * np.count_nonzero(x[k + 1:, 2] > 1.5) / len(toma)

            def armar(_, fuerzas=fuerzas):
                S = Sistema([var], malla, fijos=fijos, fuerzas=fuerzas, kappa=kappa, roce=True, tol_fuerza=TOL_USO)
                S.masa = S.masa + extra / G
                return S
            x, v = _subpaso(armar, x, x, malla, x, x.copy(), v, dt, out, i, ultimo=j == SUBPASOS, visc=visc,
                            rayleigh=RAYLEIGH)
        out.X.append(x.copy())
        z, rapidez = float(x[en_bola, 2]), float(np.linalg.norm(v[en_bola]))
        if llego is None and t > LEVANTA[1] and abs(z - cuelga) < LLEGA and abs(v[en_bola, 2]) < 5.0:
            llego = t
        if aviso is not None and i % 15 == 0:
            aviso(f"  {t:5.2f} s: el puño en y {x[en_bola, 1]:.0f}, z {z:.0f}, a {rapidez:.0f} d/s")
        if llego is not None and t > llego + BAJA_MANO and rapidez < QUIETO:
            por = "quieto"
            break
    fallas = comprobar(out.X, s, medio=out.medio)
    B = np.array([q[en_bola] for q in out.X])
    fallas += mal_tirado(B, s, cuelga)
    med = {"cuadros": len(out.X), "segundos": round((len(out.X) - 1) / P.FPS, 2), "termina": por,
           "alto": round(float(B[:, 2].max()), 1), "llega": None if llego is None else round(llego, 2),
           "queda": B[-1].round(2).tolist(), "newton": out.newton}
    return Tiro(out.X, fallas, med)


def mal_tirado(B, s: Rama, cuelga: float) -> list[str]:
    """Las fallas del camino B del centro del puño: si no pasa por encima de la rama, si se mete en ella o si no queda
    colgado, del otro lado, a la altura `cuelga`."""
    B = np.asarray(B, float)
    C = np.asarray(s.centro, float)
    fallas = []
    y = B[:, 1] - C[1]
    cruza = [k for k in range(1, len(B)) if y[k - 1] > 0 >= y[k]]
    if not cruza:
        return ["el puño no pasa al otro lado de la rama"]
    if B[cruza[0], 2] < C[2]:
        fallas.append(f"el puño pasa por debajo de la rama, a {B[cruza[0], 2]:.0f} d")
    d = s.distancia(B)
    if d.min() < LIBRA:
        fallas.append(f"el puño se mete en la rama en el cuadro {int(d.argmin())}: su centro pasa a {d.min():.1f} d")
    if abs(B[-1, 2] - cuelga) > LLEGA or y[-1] > 0:
        fallas.append(f"el puño no queda colgado en su lugar: termina a {B[-1, 2]:.0f} d de alto y no a {cuelga:.0f}")
    return fallas


# --------------------------------------------------------------------------
# El nudo de la lección, en su lugar y en el tiro
# --------------------------------------------------------------------------
def centro_del_puno(X) -> tuple[np.ndarray, int]:
    """El centro del puño terminado X (en la ficha) y el nodo donde empieza su firme, a `AL_PUNO` de él."""
    X = np.asarray(X, float)
    Q = X[len(X) // 2:]                                      # la segunda mitad de la cuerda ya es puño
    c = (Q.min(axis=0) + Q.max(axis=0)) / 2
    for _ in range(20):
        i = int(np.flatnonzero(np.linalg.norm(X - c, axis=1) < AL_PUNO)[0])
        Q = X[i:]
        c = (Q.min(axis=0) + Q.max(axis=0)) / 2
    return c, i


def marco_del_atado(c, foco, toma) -> np.ndarray:
    """La matriz que pone la ficha en `foco`, con el centro `c` del puño ahí, su cara hacia la cámara de `toma` y lo de
    arriba de la ficha, arriba."""
    n = _u(np.asarray(toma["pos"], float) - np.asarray(toma["target"], float))
    e = _u(np.cross(Z, n))
    R = np.column_stack([e, np.cross(n, e), n])
    return P.matriz(R, np.asarray(foco, float) - R @ np.asarray(c, float))


def colgado(W, foco) -> np.ndarray:
    """La cuerda W (del firme al chicote) mientras se ata: el firme cuelga, y las vueltas quedan como están."""
    # `caer` deja quieta la punta que ya está en el nudo: con el centro después del chicote, solo cae el firme.
    return P.caer(np.vstack([np.asarray(W, float), foco]), foco, desde=CAE_DESDE, ancho=CAE_ANCHO, peso=1.0)[:-1]


def al_suelo(X) -> np.ndarray:
    """Lo que sigue del firme de X, de su punta a la tierra, donde sigue `EN_TIERRA` d."""
    p, t = X[0], _u(X[0] - X[4])
    lado = np.array([t[0], t[1], 0.0])
    lado = _u(lado) if np.linalg.norm(lado) > 1e-3 else np.array([1.0, 0.0, 0.0])
    q = np.array([p[0], p[1], P.SUELO]) + 12.0 * lado
    return P.unir(P.curva(p, t, q, lado), np.linspace(q, q + EN_TIERRA * lado, 40))


def _gira(a, b) -> np.ndarray:
    """El giro más corto que lleva la dirección a a la b."""
    v, c = np.cross(a, b), float(a @ b)
    if c < -1 + 1e-9:
        w = _u(np.cross(a, [1.0, 0.0, 0.0] if abs(a[0]) < 0.9 else [0.0, 1.0, 0.0]))
        return 2 * np.outer(w, w) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def con_el_nudo(tiro: list, Xf, h: float, mira) -> tuple[list, list]:
    """El nudo terminado Xf (del firme al chicote, sus nodos cada h) en cada cuadro del tiro, y lo que sigue de la
    cuerda. El puño va entero, donde lo lleva la cuerda del motor, y termina con la cara de la ficha hacia `mira`."""
    from ..lugares import giro_que_lleva
    Xf = np.asarray(Xf, float)
    c, i0 = centro_del_puno(Xf)
    sale = _u(Xf[i0] - c)
    nudo = Xf[i0:] - c
    cuerdas = [np.asarray(q, float) for q in tiro]

    def en(q, s):
        a = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        return np.column_stack([np.interp(s, a, q[:, j]) for j in range(3)])

    D = [_u(en(q, [BOLA])[0] - q[0]) for q in cuerdas]
    R = giro_que_lleva([sale, [0.0, 0.0, 1.0]], [D[-1], np.asarray(mira, float)])
    giros = [R]
    for a, b in zip(D[::-1], D[-2::-1]):
        R = _gira(a, b) @ R
        giros.append(R)
    giros = giros[::-1]
    desde = BOLA / 2 + AL_PUNO
    firme = desde + h * np.arange(i0, -1, -1)                # de la punta del firme al puño
    w = np.clip(1.0 - (firme - desde) / REPARTE, 0.0, 1.0)
    w = (w * w * (3 - 2 * w))[:, None]
    X, larga = [], []
    for q, R in zip(cuerdas, giros):
        bola = nudo @ R.T + en(q, [BOLA / 2])[0]
        F = en(q, firme)
        F = F + w * (bola[0] - F[-1])
        W = np.vstack([F[:-1], bola])
        m = int(round(2.0 / h))
        X.append(P.redondear(W, i0 - 2 * m, i0 + m) if i0 > 2 * m else W)
        a = P.largo(q)
        larga.append(np.vstack([X[-1][:1], en(q, np.arange(firme[0] + 1.0, a, 1.0)), q[-1:]]))
    return X, larga


def armar(Xs: list, visible: list, fases: dict, fallas: list, s: Rama, foco, toma, h: float, bola=None, tira=tirar,
          aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, del firme al chicote, con lo `visible`, sus fases
    y fallas), la rama (en el mundo), donde cuelga el puño (`foco`) y la toma en que se ata."""
    foco = np.asarray(foco, float)
    c, i0 = centro_del_puno(Xs[-1])
    M = marco_del_atado(c, foco, toma)
    X = [colgado(P.en_el_mundo(M, Q), foco) for Q in Xs]
    larga = [al_suelo(Q) for Q in X]
    fases = {("apretar" if k == "paso 6" else k): v for k, v in fases.items()}
    # El tiro, con el origen en la tierra debajo de la rama: la mesa del motor llega a 500 d del suyo.
    O = np.array([s.centro[0], s.centro[1], 0.0])
    aqui = Rama(tuple(np.asarray(s.centro, float) - O), s.eje, s.radio)
    t = tira(aqui, float(foco[2]), h * (len(Xs[-1]) - 1 - i0) if bola is None else bola, aviso=aviso)
    cola = np.linspace([0.0, PISA + 1.0, P.SUELO], [0.0, PISA + COLA, P.SUELO], int(COLA))
    nudo, sigue = con_el_nudo([np.asarray(q, float) + O for q in t.X], Xs[-1], h, _u(np.cross(Z, s.eje)))
    corte = len(X)
    fases["lanzar"] = (corte, corte + len(nudo) - 1)
    X += nudo
    # Donde se pisa, la cuerda que baja de la rama se curva hacia la tierra, en `PIE` d a cada lado, como en el lugar.
    larga += [P.redondear(np.vstack([q, cola + O]), len(q) - 1 - PIE, len(q) - 1 + PIE) for q in sigue]
    visible = list(visible) + [visible[-1]] * len(nudo)
    pos = np.full((len(X), max(len(q) for q in larga), 3), np.nan)
    for k, q in enumerate(larga):
        pos[k, :len(q)] = q
    cuerdas = {"larga": {"desde": 0, "pos": pos}}
    malas, peor = P.quiebres(X, cuerdas, len(X), [("larga", True), ("X", False)], atado=corte)
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "tiro": t.medidas,
               "quiebre": max((a for q, (a, _) in peor.items() if not q.endswith(P.EN_EL_ATADO)), default=0.0),
               "quiebres": peor}
    return Escena33(X, fases, list(fallas) + malas + [f"tiro: {f}" for f in t.fallas], medidas, cuerdas=cuerdas,
                    datos={"corte": corte, "centro": foco.tolist()}, visible=visible, h=h)


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del puño de mono con los tramos de su atado."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("arboles")
    p = next(q for _, slug, q in l.nudos if slug == "puno-de-mono")
    C, r, u = L.en_la_rama(l.objeto(p["rama"]).datos, p["en"])
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    return armar(Xs, visible, fases, fallas, Rama(tuple(C), tuple(u), float(r)), p["puno"],
                 PL.tomas(l, None, 16 / 9)["puno"], h, aviso=aviso)
