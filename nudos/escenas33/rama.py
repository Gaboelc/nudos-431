"""«En la práctica» del puño de mono: por encima de una rama alta (`rama-alta`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** y **apretar** (el paso 6 de la ficha), con la cara de la ficha hacia la toma «puno» y el firme colgando.
2. **Lanzar,** con el motor: el puño sale de la mano, del lado de +y, y la cuerda sale detrás. Pasa por encima de la
   rama, la cuerda cae sobre ella, y el puño baja del otro lado con su peso hasta donde cuelga la copia del lugar.

Quien lanza no se ve, y hace cinco cosas: pisa la cuerda donde la del lugar llega a la tierra (`PISA`), que es lo que
detiene al puño; tiene la cuerda en adujas en la otra mano, abajo, donde ninguna de las tomas del tiro la ve (`ADUJAS`), y
la suelta vuelta por vuelta; lanza con el brazo estirado; cierra la mano de abajo cuando el puño ya cruzó; y, con la cuerda
en la rama, la toma tensa con la otra, sube la mano por ella y le da cuerda al puño para que baje despacio. Sin eso, el roce con la rama lo deja arriba.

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
CAE_DESDE = 8.0         # d: por debajo del centro del puño, donde el firme ya salió de las vueltas y empieza a colgar. En la ficha
CAE_ANCHO = 5.0         # va acostado en la mesa y dobla de golpe a los 10: en el aire parecía un gancho
EN_TIERRA = 40.0        # d: lo que se ve del firme en la tierra, mientras se ata

# El tiro
H = 1.25                # d: los tramos de la cuerda en el motor. Más largos que donde empieza el contacto (1,05): si no, cada
                        # tramo roza con el que sigue al de al lado, y la cuerda queda tiesa en el aire (22 dic, con 1 d)
BOLA = 12.0             # d: lo que mide el puño a lo largo de la cuerda, y donde va repartido su peso
DESDE_Y = 95.0          # d: de la rama a donde el puño sale de la mano, y su altura (2,1 m: con el brazo estirado)
DESDE_Z = 260.0
DESDE_X = -42.0         # d: a lo largo de la rama. Mientras la cuerda corre, el roce no la detiene de lado, y baja por la
                        # rama, que está inclinada: sale de más arriba para terminar donde cuelga la copia del lugar
TIRO = (-290.0, 1160.0)  # d/s: hacia la rama y hacia arriba: 9,6 m/s. Cruza 28 d por encima de la rama (22 dic, corrida 11)
ADUJAS = (120.0, 90.0)  # d: la otra mano, de la rama y del suelo: las tomas «lanzar» y «rama» no ven tan abajo
ADUJA_R = (14.0, 24.0)  # d: el radio de las adujas
ADUJA_PASO = 1.6        # d: lo que cada vuelta se corre de la de antes
AGARRE = 0.002          # N/d: con qué sujeta la mano cada nodo de las adujas, además de sostener su peso
SUELTA = 1.5            # d: lo que un nodo se aparta de su aduja antes de que la mano lo suelte
FRENA = 0.60            # s: con el puño ya del otro lado, la mano de abajo cierra y la cuerda deja de salir: sin eso sigue
                        # subiendo floja, y de la rama a la mano hace un gancho en el aire
APRIETA = 1.0           # N/d: con qué la tiene
MANO_ALTO = (95.0, 265.0)       # d: después la otra mano toma la cuerda, tensa, donde la tiene la de abajo, y sube por ella
LEVANTA = (0.95, 1.5)    # s: cuándo
BAJA_A = 160.0          # d/s: lo más rápido que deja bajar al puño (1,3 m/s); al llegar, más despacio
EN_CURVA = 5.5          # d: lo que la cuerda gasta en curvarse donde se pisa (medido: sin eso, el puño queda más arriba)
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
RAMA_LARGO = 170.0      # d: el pedazo de la rama que choca, alrededor de donde pasa la cuerda
PUNO_R = 6.25           # d: el radio del puño
EMPUJA = 1.0            # N/d: con qué el puño aparta su propia cuerda, si se topa con ella
CERCA_DEL_PUNO = 16.0   # d: la cuerda que sale del puño, que no cuenta como tope
EN_SU_LUGAR = 10.0      # d: lo más que el puño queda corrido, a lo largo de la rama, de donde cuelga la copia
GANCHO = 3.0            # d: lo más que la cuerda puede volver a subir en su camino de la rama a la mano
ONDULA = 1.3            # veces: lo más que un cuadro va más ondulado que los de antes y los de después
ONDULA_VECINOS = 90     # cuadros: hasta dónde se miran
CORTE = 5.5             # s: del tiro, cuando el puño sale de la toma de la rama y se pasa a verlo colgado
GIRA_DE = (0.2256, 0.856)       # la parte del apretado en que la cámara se acerca y da la vuelta (Gabriel, 22 dic: «Apruebo»)
ACERCA = (1.1 / 1.4, 1.3 / 2.15)        # veces que se acerca, en el horizontal y en el vertical
LADO = (45.0, 30.0)     # grados a la derecha y hacia arriba del frente de la ficha: la esquina del puño donde se cruzan los tres
                        # juegos de vueltas. De frente se le ven los huecos, y apretado parece flojo (la gestora, 22 dic)
LIBRA = PUNO_R + 0.5      # d: el radio del puño y un poco más: lo que tiene que pasar del centro del puño a la rama


@dataclass(frozen=True)
class Rama:
    """El pedazo de la rama por donde pasa la cuerda, para el motor. `perfil`: los radios (d desde `centro` hacia la punta,
    radio) de la rama que se afina; sin él, `radio` en todo el largo."""
    centro: tuple
    eje: tuple
    radio: float
    perfil: tuple = ()

    def radio_en(self, s) -> np.ndarray:
        """El radio a `s` d del centro, hacia la punta."""
        if not self.perfil:
            return np.full(np.shape(s), self.radio, float)
        P_ = np.asarray(self.perfil, float)
        return np.interp(s, P_[:, 0], P_[:, 1])

    def mallas_motor(self, adentro: float) -> list:
        from ..fisica.contacto import Solido, cilindro
        c, u = np.asarray(self.centro, float), np.asarray(self.eje, float)
        S = cilindro(c, u, 1.0, RAMA_LARGO, 48, anillos=18 if self.perfil else 2)
        t = (S.V - c) @ u
        eje = c + t[:, None] * u
        return [Solido(eje + (S.V - eje) * (self.radio_en(t) - adentro)[:, None], S.F, S.mu)]

    def distancia(self, p) -> np.ndarray:
        """De los puntos p a la corteza."""
        D = np.asarray(p, float) - np.asarray(self.centro, float)
        u = np.asarray(self.eje, float)
        t = D @ u
        return np.linalg.norm(D - t[..., None] * u, axis=-1) - self.radio_en(t)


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
    return math.hypot(alto, PISA) + toca * (s.radio + 0.5) + alto - cuelga + BOLA / 2 + EN_CURVA


def en_la_mano(total: float, h: float = H) -> tuple[np.ndarray, int, int]:
    """La cuerda antes de lanzar, del puño a donde se pisa, de `total` d: el puño en una mano, en alto, y la cuerda en
    adujas en la otra. Y los nodos entre los que está en las adujas. La primera vuelta es la del lado de la rama: así cada
    una sale sin pasar por dentro de las demás."""
    y0, alto = ADUJAS
    a, fin = np.array([DESDE_X, DESDE_Y, DESDE_Z]), np.array([0.0, PISA, P.SUELO])

    def partes(n, r):
        f = np.linspace(0.0, 2 * math.pi * n, 60 * n + 1)
        A = np.column_stack([DESDE_X + r * np.cos(f), y0 + ADUJA_PASO * f / (2 * math.pi), alto - r - r * np.sin(f)])
        return (P.curva(a, -Z, A[0], -Z, n=200), A, P.curva(A[-1], -Z, fin, [0.0, 1.0, 0.0], n=200))

    for n in range(1, 12):
        lo, hi = ADUJA_R
        if not sum(map(P.largo, partes(n, lo))) <= total <= sum(map(P.largo, partes(n, hi))):
            continue
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if sum(map(P.largo, partes(n, m))) < total else (lo, m)
        Q = partes(n, lo)
        W = P.unir(*Q)
        X = P.remuestrear(W, P.largo(W) / round(P.largo(W) / h))
        d = P.largo(W) / (len(X) - 1)
        i0 = int(math.ceil(P.largo(Q[0]) / d))
        return X, i0, int((P.largo(Q[0]) + P.largo(Q[1])) / d)
    raise ValueError(f"la cuerda de {total:.0f} d no cabe en las adujas")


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
    x, i0, i1 = en_la_mano(largo_total(s, cuelga), h)
    x[:, 2] = np.maximum(x[:, 2], P.SUELO + 0.02)
    n = len(x)
    largos = np.linalg.norm(np.diff(x, axis=0), axis=1)
    mat, dt = material_de(1.0), 1.0 / (P.FPS * SUBPASOS)
    nb = max(2, int(round(BOLA / h)) + 1)
    en_bola = min(nb - 1, int(round(BOLA / 2 / h)))
    # Al peso de la cuerda que ya está en esos nodos se le suma lo que falta para el del puño.
    extra = np.zeros(n)
    extra[:nb] = max(bola - BOLA, 0.0) * mat.peso_por_d / nb
    # Un supuesto (de acuerdo la gestora, 22 dic): el brazo lleva el puño un buen trecho antes de soltarlo, y la cuerda de una
    # mano a la otra, tensa, ya sube con él. Con ella casi quieta, el tirón le quita más de un cuarto de la velocidad.
    v = np.outer(np.arange(n) < i0, [0.0, *tiro]).astype(float)
    fijos = np.arange(n - 2, n)
    malla, kappa = _mesa_y_anfitrion(x, s), rigidez_barrera(max(1.0, SOSTIENE * h))
    # Las adujas: la mano sostiene su peso y las sujeta un poco; cada nodo que se aparta sale, con todos los de antes. Las
    # últimas las tiene bien agarradas, hasta que no queda otra.
    metas, forma, libre = x.copy(), Varilla.curvatura_de(x), i0
    agarre = np.full(n, AGARRE)
    agarre[max(i0, i1 - int(round(12.0 / h))):] = 50 * AGARRE
    vacias = None
    otra = en_bola + int(round(CERCA_DEL_PUNO / h))          # la cuerda con que el puño se puede topar
    peso = Varilla(largos, mat).peso_nodo
    masa = mat.peso_por_d * h / G + extra / G
    out = Cuadros(X=[x.copy()])
    llego, por, cierra, donde = None, "tiempo", None, None
    for i in range(1, _q(maximo) + 1):
        t = i / P.FPS
        mano = MANO_ALTO[0] + (MANO_ALTO[1] - MANO_ALTO[0]) * float(P.suave((t - LEVANTA[0]) / (LEVANTA[1] - LEVANTA[0])))
        # Le da cuerda al puño para que baje a `BAJA_A`, y más despacio al llegar.
        tope = min(BAJA_A, 15.0 + 1.5 * max(0.0, float(x[en_bola, 2]) - cuelga))
        da = 0.0 if t < LEVANTA[0] else float(np.clip(1.5 + v[en_bola, 2] / (2 * tope), 0.0, 1.0))
        if llego is not None:
            da = 1.0 - float(P.suave((t - llego) / BAJA_MANO))
        visc = AIRE + (0.0 if llego is None else 2.0 * CALMA * masa)
        if t >= FRENA and cierra is None:
            k = int(np.flatnonzero((x[:, 2] > MANO_ALTO[0]) & (x[:, 1] > s.radio))[-1])
            cierra, donde = np.arange(k - 4, k + 1), x[k - 4:k + 1].copy()
        for j in range(1, SUBPASOS + 1):
            aparta = np.linalg.norm(x[libre:i1] - metas[libre:i1], axis=1) > SUELTA
            if aparta.any():
                libre += int(np.flatnonzero(aparta)[-1]) + 1
            if libre >= i1 - int(round(12.0 / h)):
                libre = i1
                vacias = t if vacias is None else vacias
            en_aduja = np.zeros(n, bool)
            en_aduja[libre:i1] = True
            var = Varilla(largos, mat, curvatura=np.where(en_aduja[1:-1, None], forma, 0.0))
            var.peso_nodo = var.peso_nodo + extra
            fuerzas = np.zeros((n, 3))
            fuerzas[en_aduja, 2] = peso[en_aduja]
            # La mano en alto sostiene lo que cuelga debajo de ella, en los últimos nodos que van por encima.
            arriba = np.flatnonzero((x[:, 2] > mano) & (x[:, 1] > s.radio))
            if da > 0 and len(arriba) and arriba[-1] > nb:
                k = int(arriba[-1])
                toma = np.arange(max(nb, k - int(round(15.0 / h))), k + 1)
                cuelgan = (x[:, 2] > 1.5) & ~en_aduja & (np.arange(n) > k)
                fuerzas[toma, 2] += da * float(peso[cuelgan].sum()) / len(toma)

            # El puño, en el motor un pedazo de cuerda, aparta la suya con su tamaño de verdad, y ella lo empuja a él.
            k_nodo, meta = np.where(en_aduja, agarre, 0.0), metas.copy()
            suelta = float(P.suave((t - LEVANTA[0]) / (LEVANTA[1] - LEVANTA[0])))
            if cierra is not None and suelta < 1.0:
                k_nodo[cierra], meta[cierra] = APRIETA * (1.0 - suelta) ** 2, donde
            c = x[en_bola] + v[en_bola] * dt
            D = x[otra:] + v[otra:] * dt - c
            lejos = np.linalg.norm(D, axis=1)
            topa = otra + np.flatnonzero(lejos < LIBRA)
            if len(topa):
                afuera = D[topa - otra] / lejos[topa - otra][:, None]
                k_nodo[topa], meta[topa] = EMPUJA, c + (LIBRA + 0.3) * afuera
                fuerzas[:nb] -= (EMPUJA * (LIBRA - lejos[topa - otra])[:, None] * afuera).sum(axis=0) / nb

            def armar(_, fuerzas=fuerzas, var=var, k=k_nodo, metas=meta):
                S = Sistema([var], malla, fijos=fijos, fuerzas=fuerzas, kappa=kappa, roce=True, tol_fuerza=TOL_USO,
                            resortes=(k, metas))
                S.masa = S.masa + extra / G
                return S
            x, v = _subpaso(armar, x, x, malla, x, x.copy(), v, dt, out, i, ultimo=j == SUBPASOS, visc=visc,
                            rayleigh=RAYLEIGH)
        out.X.append(x.copy())
        z, rapidez = float(x[en_bola, 2]), float(np.linalg.norm(v[en_bola]))
        if llego is None and t > LEVANTA[1] and abs(z - cuelga) < LLEGA and abs(v[en_bola, 2]) < 5.0:
            llego = t
        if aviso is not None and i % 15 == 0:
            aviso(f"  {t:5.2f} s: el puño en y {x[en_bola, 1]:.0f}, z {z:.0f}, a {rapidez:.0f} d/s; en las adujas, {(i1 - libre) * h:.0f} d")
        if llego is not None and t > llego + BAJA_MANO and rapidez < QUIETO:
            por = "quieto"
            break
    fallas = comprobar(out.X, s, medio=out.medio)
    B = np.array([q[en_bola] for q in out.X])
    fallas += mal_tirado(B, s, cuelga) + se_mete(out.X, en_bola, h) + con_gancho(out.X, s)
    med = {"cuadros": len(out.X), "segundos": round((len(out.X) - 1) / P.FPS, 2), "termina": por,
           "alto": round(float(B[:, 2].max()), 1), "llega": None if llego is None else round(llego, 2),
           "vacias": None if vacias is None else round(vacias, 2),
           "gancho": round(float(gancho(out.X, s).max()), 1), "queda": B[-1].round(2).tolist(), "newton": out.newton}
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
    elif abs(B[-1, 0] - C[0]) > EN_SU_LUGAR:
        fallas.append(f"el puño queda corrido {B[-1, 0] - C[0]:.0f} d a lo largo de la rama")
    return fallas


def gancho(X, s: Rama) -> np.ndarray:
    """En cada cuadro, cuántos d vuelve a subir la cuerda en su camino de lo alto a la mano de abajo, del lado de quien
    lanza: una cuerda que cuelga o que va tensa solo baja. Lo que queda más abajo no lo ven las tomas del tiro."""
    out = []
    for x in X:
        x = np.asarray(x, float)
        k = int(x[:, 2].argmax())
        z = x[k:, 2][x[k:, 2] > ADUJAS[1] + 2.0]
        out.append(float((z - np.minimum.accumulate(z)).max()) if len(z) else 0.0)
    return np.array(out)


def con_gancho(X, s: Rama) -> list[str]:
    """La falla si la cuerda hace un gancho en el aire."""
    g = gancho(X, s)
    malos = np.flatnonzero(g > GANCHO)
    return [f"la cuerda hace un gancho en el aire en {len(malos)} cuadros, desde el {malos[0]}: sube {g.max():.0f} d"] if len(malos) else []


def onda(X, h: float) -> float:
    """Lo ondulada que va la cuerda X: cuánto cambia su doblez de un d al siguiente."""
    p = max(int(round(1.0 / h)), 1)
    t = np.asarray(X, float)
    t = t[p:] - t[:-p]
    t = t / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    d = np.diff((t[p:] - t[:-p])[::p], axis=0)
    return float(np.sqrt((d ** 2).sum(1).mean())) if len(d) else 0.0


def con_ondas(Xs, visible, h: float) -> list[str]:
    """La falla si la cuerda se arruga en ondas y vuelve a quedar lisa mientras se ata: ningún cuadro va más ondulado que
    los de antes y los de después. Una cuerda que se va doblando en el nudo no vuelve atrás, y no cuenta."""
    o = np.array([onda(x[:int(round(v / h))] if v else x, h) for x, v in zip(Xs, visible)])
    malos = [k for k in range(1, len(o) - 1)
             if o[k] > ONDULA * max(o[max(k - ONDULA_VECINOS, 0):k].min(), o[k + 1:k + 1 + ONDULA_VECINOS].min())]
    if not malos:
        return []
    k = max(malos, key=lambda q: o[q])
    return [f"la cuerda se ondula en {len(malos)} cuadros, del {malos[0]} al {malos[-1]}; lo más, en el {k}"]


def se_mete(X, en_bola: int, h: float) -> list[str]:
    """La falla si el puño, con su tamaño, se mete en su propia cuerda más de medio grosor."""
    otra = en_bola + int(round(CERCA_DEL_PUNO / h))
    d = np.array([np.linalg.norm(x[otra:] - x[en_bola], axis=1).min() for x in X])
    malos = np.flatnonzero(d < PUNO_R)
    return [f"el puño se mete en su cuerda en {len(malos)} cuadros, desde el {malos[0]}: a {d.min():.1f} d"] if len(malos) else []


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
    """La cuerda W (del firme al chicote) mientras se ata: el firme cuelga a plomo, y las vueltas quedan como están."""
    W = np.asarray(W, float)
    s = np.minimum.accumulate(P.suave((float(foco[2]) - W[:, 2] - CAE_DESDE) / CAE_ANCHO))
    d = W[:-1] - W[1:]
    largo = np.linalg.norm(d, axis=1)
    ok = (largo > 0) & (s[:-1] > 0)
    d[ok] = largo[ok, None] * P._hacia_abajo(d[ok] / largo[ok, None], s[:-1][ok])
    X = W.copy()
    X[:-1] = W[-1] + np.cumsum(d[::-1], axis=0)[::-1]
    X[:, 2] = P.tierra(X[:, 2])
    return X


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


def cara() -> np.ndarray:
    """El lado del puño que se mira (`LADO`), en el marco de la ficha."""
    g, e = np.radians(LADO)
    return np.array([np.sin(g) * np.cos(e), np.sin(e), np.cos(g) * np.cos(e)])


def con_el_nudo(tiro: list, Xf, h: float, mira, cara=(0.0, 0.0, 1.0)) -> tuple[list, list]:
    """El nudo terminado Xf (del firme al chicote, sus nodos cada h) en cada cuadro del tiro, y lo que sigue de la
    cuerda. El puño va entero, donde lo lleva la cuerda del motor, y termina con el lado `cara` de la ficha hacia `mira`."""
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
    R = giro_que_lleva([sale, np.asarray(cara, float)], [D[-1], np.asarray(mira, float)])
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


def _ejes(d) -> np.ndarray:
    """El marco de una cámara que mira desde la dirección d: su derecha, su arriba y d."""
    d = _u(d)
    r = _u(np.cross(Z, d))
    return np.array([r, np.cross(d, r), d])


def al_apretar(foco, toma, lado, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
    """La cámara de «puno-cerca» en cada cuadro hasta el b (posición y mira, en el horizontal): mientras se aprieta el puño
    (de a a b) se acerca a él y da la vuelta hasta mirarlo desde `lado`, donde se cruzan los tres juegos de vueltas, con el
    puño en el mismo punto del cuadro. Y cuánto más se acerca en el vertical."""
    F, c = np.asarray(foco, float), np.r_[np.asarray(toma["pos"], float), np.asarray(toma["target"], float)]
    d = _u(c[:3] - c[3:])
    lado = _u(lado)
    az, el = np.arctan2(d[1], d[0]), np.arcsin(d[2])
    gira, sube = np.arctan2(lado[1], lado[0]) - az, np.arcsin(lado[2]) - el
    p, q = _ejes(d) @ (c[:3] - F), _ejes(d) @ (c[3:] - F)
    t = np.array([float(P.suave((k - a - GIRA_DE[0] * (b - a)) / ((GIRA_DE[1] - GIRA_DE[0]) * max(b - a, 1))))
                  for k in range(b + 1)])
    out = np.empty((b + 1, 6))
    for k, w in enumerate(t):
        m = _ejes([np.cos(az + gira * w) * np.cos(el + sube * w), np.sin(az + gira * w) * np.cos(el + sube * w),
                   np.sin(el + sube * w)])
        out[k] = np.r_[F + ACERCA[0] ** w * p @ m, F + ACERCA[0] ** w * q @ m]
    return out, (ACERCA[1] / ACERCA[0]) ** t


def armar(Xs: list, visible: list, fases: dict, fallas: list, s: Rama, foco, toma, h: float, bola=None, tira=tirar,
          mira=None, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en el marco de la ficha, del firme al chicote, con lo `visible`, sus fases
    y fallas), la rama (en el mundo), donde cuelga el puño (`foco`) y la toma en que se ata. Colgado, el
    puño muestra su lado `LADO` hacia `mira`."""
    foco = np.asarray(foco, float)
    c, i0 = centro_del_puno(Xs[-1])
    M = marco_del_atado(c, foco, toma)
    X = [colgado(P.en_el_mundo(M, Q), foco) for Q in Xs]
    larga = [al_suelo(Q) for Q in X]
    fases = {("apretar" if k == "paso 6" else k): v for k, v in fases.items()}
    # El tiro, con el origen en la tierra debajo de la rama: la mesa del motor llega a 500 d del suyo.
    O = np.array([s.centro[0], s.centro[1], 0.0])
    aqui = Rama(tuple(np.asarray(s.centro, float) - O), s.eje, s.radio, s.perfil)
    t = tira(aqui, float(foco[2]), h * (len(Xs[-1]) - 1 - i0) if bola is None else bola, aviso=aviso)
    cola = np.linspace([0.0, PISA + 1.0, P.SUELO], [0.0, PISA + COLA, P.SUELO], int(COLA))
    nudo, sigue = con_el_nudo([np.asarray(q, float) + O for q in t.X], Xs[-1], h, _u(np.cross(Z, s.eje) if mira is None else np.asarray(mira, float)), cara())
    corte = len(X)
    # El tiro, en dos: hasta que el puño sale de la toma de la rama, y lo que falta para que quede colgando.
    pasa = min(corte + int(round(CORTE * P.FPS)), corte + len(nudo) - 1)
    fases["lanzar"], fases["cuelga"] = (corte, pasa), (pasa, corte + len(nudo) - 1)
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
    return Escena33(X, fases, list(fallas) + con_ondas(Xs, visible[:corte], h) + malas + [f"tiro: {f}" for f in t.fallas], medidas, cuerdas=cuerdas,
                    datos={"corte": corte, "centro": foco.tolist()}, visible=visible, h=h)


def la_del_lugar(l) -> Rama:
    """La rama de los árboles, que se afina hacia la punta, con el centro donde cuelga la copia."""
    from .. import lugares as L
    p = next(q for _, slug, q in l.nudos if slug == "puno-de-mono")
    d = l.objeto(p["rama"]).datos
    C, r, u = L.en_la_rama(d, p["en"])
    return Rama(tuple(C), tuple(u), float(r), tuple((float(a) - p["en"], float(q)) for a, q in d["perfil"]))


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del puño de mono con los tramos de su atado."""
    from .. import lugares as L
    from .. import planos as PL
    l = L.lugar("arboles")
    p = next(q for _, slug, q in l.nudos if slug == "puno-de-mono")
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    T = PL.tomas(l, None, 16 / 9)
    desde = np.subtract(T["puno-colgado"]["pos"], T["puno-colgado"]["target"])
    e = armar(Xs, visible, fases, fallas, la_del_lugar(l), p["puno"], T["puno"], h, mira=desde, aviso=aviso)
    con_su_camara(e, T)
    return e


def con_su_camara(e: Escena33, tomas: dict) -> None:
    """Le pone a la escena la cámara de «puno-cerca» (`al_apretar`)."""
    lado = marco_del_atado(np.zeros(3), np.zeros(3), tomas["puno"])[:3, :3] @ cara()
    c, alto = al_apretar(e.datos["centro"], tomas["puno-cerca"], lado, *e.fases["apretar"])
    e.datos["sigue"], e.datos["acerca_alto"] = {"puno-cerca": c}, {"puno-cerca": alto}
