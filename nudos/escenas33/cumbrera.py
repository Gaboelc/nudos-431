"""«En la práctica» del tensor: la cumbrera del comedor, que cuelga floja y se tensa en el árbol B (`cumbrera-tensa`).

Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos 1 a 4,** en el aire, junto al árbol, con la cumbrera floja: los dos lazos del atado del video, y el chicote que
   cae a la tierra.
2. **El paso 5:** la mano lleva el chicote por detrás del árbol, mete la punta por el seno y la jala hasta que no queda cuerda
   floja (`EnElArbol.rodear` y `EnElArbol.enhebrar`). La cumbrera sigue floja.
3. **El paso 6,** a velocidad real: la mano tira del chicote, el seno viene hacia el árbol, el nudo se aprieta y la cumbrera sube
   con el toldo; después da vuelta y media al árbol, sube por la cuerda del tensor y la asegura con dos cotes (`Cotes`; Gabriel,
   24 dic: «Sí, con los cotes»). La copia del lugar (`utileria.TensorEnArbol`) termina en las vueltas, sin ellos.
4. **Viento:** el del as de guía. El nudo sigue a la cumbrera y las vueltas del árbol no se mueven.

**La cumbrera** (`tensar`): el motor ya tiene el toldo del as de guía puesto en su cumbrera tensa, y el viento (`toldo.py`,
guardado con su «En la práctica»). Se parte de ese toldo tenso, justo antes del viento: la cuerda, la lona y las cuerdas de los
lados, con sus largos de reposo sacados de su forma y de la tensión que el motor midió. La cumbrera se alarga `cede` d junto al
árbol B, con el aire espeso, hasta que cuelga con el peso de la lona y queda quieta; y se acorta lo mismo, a la velocidad de la
mano que tira del chicote. Como el estado tenso es el del as de guía, el viento que sigue es el suyo.

**El nudo** es el atado del video, que en la ficha va sobre la mesa. Aquí va con la cara de la ficha hacia la cámara (`marco`): la
copia del lugar, la del video del as de guía, lo muestra por detrás, y la voz nombra el seno y los dos lazos mientras se ven.
Del nudo se usan sus cuadros tal cual, hasta donde la cuerda baja al palo y donde sube por el seno; lo que en la ficha rodea un
palo de 4 cm, aquí rodea el árbol. El chicote mide lo mismo en todos los cuadros: lo que la mano todavía no usó cuelga de ella.

La pieza: la cuerda del nudo, de donde empieza su firme a la punta del chicote, en `X`; la cumbrera, del árbol A al firme, en
`cuerdas["cumbrera"]`; el as de guía de A y las cuerdas de los lados del toldo; y la lona en `deformables`.

Unidades: diámetros (8 mm), newtons y segundos, con la tierra en z = 0.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from . import puesto as P
from .pieza import Escena33

ESCENA = "cumbrera-tensa"
CEDE = 8.0              # d: lo que la cumbrera floja mide de más (6,5 cm): el medio baja unos 45 d
AFLOJA_S, QUEDA_S = 2.0, 5.0    # s: lo que tarda en aflojarse y en quedar quieta; no se ven
ASIENTA_S = 1.0         # s: después de tensarla, hasta que se detiene
JUNTO_A_B = 60.0        # d: el pedazo de la cumbrera que se alarga y se acorta, junto al árbol B (lo tapa el tensor)
CADA = 10               # de la cuerda fina del nudo, uno de cada tantos nodos (2 d)
FINA = 600              # los nodos de la cuerda fina que entran: del nodo 0 a unos 25 d más allá del prusik de A
FRENO = 6.0             # 1/s: el aire espeso con que se asienta floja
FRENO_TENSA = 0.3       # 1/s: y mientras sube


@dataclass
class Tensada:
    """La cumbrera (del árbol A al B), la lona y las cuerdas de los lados en cada cuadro, a 60 por segundo: del primero, floja
    y quieta, al último, tensa; y lo que mide de más en cada uno (`cede`)."""
    cumbrera: list          # solo de donde empieza el as de guía de A a la corteza de B
    nudo_a: list            # la cuerda fina del as de guía
    lona: list
    lados: dict
    cede: list
    fallas: list
    medidas: dict


def tensar(ap: dict, segundos: float, cede: float = CEDE, aviso=print) -> Tensada:
    """La cumbrera de `ap` (el «En la práctica» del as de guía) floja, con `cede` d de más, y tensada en `segundos`."""
    from ..fisica import conjunto as C
    from ..fisica.materiales import CUERDA_8MM
    from ..fisica.tela import LADO, Lona, malla
    from ..fisica.varilla import Varilla
    from ..practica import cuerda_en
    from ..toldo import (ANILLO_N, CELDAS, CUERDA_12MM, INTERNO, K_ANILLO, K_OJAL, LADO_N)
    k = int(ap["fases"]["tensar el toldo"][1])
    med = ap["medidas"]
    T = float(med["tensar el toldo"][-1]["tension"][1])                  # la de la cumbrera tensa
    lejos = np.asarray(cuerda_en(ap, "cumbrera", k), float)[::-1]         # de B al nodo 0
    fina = np.asarray(ap["X"][k], float)
    pa, pb = int(ap["prusiks"]["a"]), len(lejos) - 1 - int(ap["prusiks"]["b"])
    van = np.arange(pa % CADA or CADA, FINA, CADA)
    cuerda = np.vstack([lejos, fina[van]])
    reposo = np.r_[np.linalg.norm(np.diff(lejos, axis=0), axis=1),
                   np.array([P.largo(fina[a:b + 1]) for a, b in zip(np.r_[0, van[:-1]], van)])] / (1 + T / CUERDA_8MM.EA)
    a = len(lejos) + int(np.flatnonzero(van == pa)[0])

    m = malla(celdas=CELDAS)
    ojales = [o[0] for o in m.ojales()]
    tela = np.asarray(ap["deformables"]["toldo"]["pos"][k], float)
    pieza = C.PiezaCuerda(Varilla(reposo, CUERDA_8MM))
    c = C.Conjunto([(pieza, cuerda)], fijos=[0, len(cuerda) - 1])
    lona = C.PiezaLona(Lona(m, pliegue=((0.0, 0.0), (LADO, LADO))), interno=INTERNO)
    base = c.agregar(lona, tela).start
    tiran = med["tiran"]
    c.uniones = [C.Union(base + ojales[i], j, k=K_ANILLO, L=float(np.linalg.norm(tela[ojales[i]] - cuerda[j]))
                         - float(tiran.get(f"anillo-{i}", ANILLO_N)) / K_ANILLO) for i, j in ((0, a), (2, pb))]
    lados = {}
    for nombre, i, material, grosor in (("lado-poste", 1, CUERDA_8MM, 1.0), ("lado-arbol", 3, CUERDA_12MM, 1.5)):
        Q = np.asarray(cuerda_en(ap, nombre, k), float)
        t = float(tiran.get(nombre, LADO_N))
        lado = C.PiezaCuerda(Varilla(np.linalg.norm(np.diff(Q, axis=0), axis=1) / (1 + t / material.EA), material), grosor=grosor)
        s = c.agregar(lado, Q)
        c.uniones.append(C.Union(base + ojales[i], s.start, k=K_OJAL, tira=False))
        c.fijos.append(s.stop - 1)
        lados[nombre] = lado
    cerca = np.flatnonzero(np.abs(cuerda[:, 0]) < LADO / np.sqrt(2) + 10.0)
    c.contactos = [C.ContactoTela(c.x, C.separados(c.x, cerca), np.arange(base, base + lona.N), m.idx)]

    junto = np.cumsum(reposo) < JUNTO_A_B
    propio = float(reposo[junto].sum())

    def largo_de_mas(e: float) -> None:
        l = reposo.copy()
        l[junto] *= 1.0 + e / propio
        pieza.reposo(l)

    c.visc = FRENO * c.masa
    t0 = c.t
    r = C.correr(c, AFLOJA_S + QUEDA_S, lambda t, dt: largo_de_mas(cede * float(P.suave((t - t0) / AFLOJA_S))))
    quieta = float(np.linalg.norm(r.X[-1] - r.X[-31], axis=1).max())
    aviso(f"  la cumbrera, floja: el medio baja a {_medio(r.X[-1][:len(cuerda)]):.0f} d; en el último medio segundo se mueve "
          f"{quieta:.2f} d; {c.sin_converger} subpasos sin converger")
    c.parar()
    c.visc = FRENO_TENSA * c.masa
    t0, cedes = c.t, []

    def en(t: float) -> float:
        return cede * (1.0 - float(P.suave((t - t0) / segundos)))
    c.sin_converger = 0
    r = C.correr(c, segundos + ASIENTA_S, lambda t, dt: largo_de_mas(en(t)), registro=lambda q: cedes.append(en(q.t)))
    fallas = [f"la cumbrera, al tensarla: {f}" for f in C.comprobar(r, c.contactos)]
    n = len(cuerda)
    # La cuerda fina, con lo que se movieron los nodos que entraron al motor.
    todos = np.r_[0, van]
    antes = np.vstack([lejos[-1:], fina[van]])

    def fino(x):
        mueve = x[len(lejos) - 1:n] - antes
        q = np.arange(len(fina), dtype=float)
        return (fina + np.column_stack([np.interp(q, todos, mueve[:, j], right=mueve[-1, j]) for j in range(3)])).astype(np.float32)
    medidas = {"medio_floja": round(_medio(r.X[0][:n]), 1), "medio_tensa": round(_medio(r.X[-1][:n]), 1), "quieta": round(quieta, 3),
               "sin_converger": c.sin_converger, "tension": round(float(np.mean(pieza.tension(c.x[:n])[20:40])), 1),
               "se_aparta": round(float(np.linalg.norm(r.X[-1][base:base + lona.N] - tela, axis=1).max()), 2)}
    if c.sin_converger:
        fallas.append(f"la cumbrera, al tensarla: {c.sin_converger} subpasos sin converger")
    aviso(f"  la cumbrera, tensada: {medidas}")
    return Tensada([np.asarray(x[:len(lejos)][::-1], np.float32) for x in r.X], [fino(x) for x in r.X],
                   [np.asarray(x[base:base + lona.N], np.float32) for x in r.X],
                   {q: [np.asarray(x[p.nodos], np.float32) for x in r.X] for q, p in lados.items()}, [cede, *cedes], fallas, medidas)


def _medio(cuerda) -> float:
    """La altura de la cumbrera en x = 0."""
    Q = np.asarray(cuerda, float)
    Q = Q[np.argsort(Q[:, 0])]
    return float(np.interp(0.0, Q[:, 0], Q[:, 2]))


# --------------------------------------------------------------------------
# El nudo, el árbol y el chicote
# --------------------------------------------------------------------------
Z = np.array([0.0, 0.0, 1.0])
CAMARA = np.array([0.0, 1.0, 0.0])      # hacia donde mira la cara de la ficha: el lado del sol y de las tomas
H = 0.2                 # d: los puntos con que se arma la cuerda
FINO, NODO = 130.0, 0.3     # d: hasta aquí, el nudo, `X` va cada H; el chicote, cada NODO
FINA_LA_PUNTA = 60.0    # d: y desde aquí hasta la punta, los cotes, otra vez cada H
POLEA = (0.5, 5.5, 0.6)     # en la ficha, el fondo del seno, que hace de polea: por ahí pasa la línea con que tira la cumbrera
BAJA_Y, SUBE_Y = 10.5, 5.5  # en la ficha: hasta esta altura se usa la cuerda que baja al palo, y desde esta, la que sube por el seno
DISTA = 73.0            # d: del tronco a la polea, ya tenso: la copia del lugar (`utileria.TENSOR_DIST`, que mide desde y = 7,5)
VUELTAS_Z = (232.6, 234.4, 237.0)   # d: la altura de las vueltas en el tronco: la que va, la que vuelve y la segunda
SUBE = 1.3              # d: lo que sube la segunda en cada vuelta
EMPALME = 14.0          # d: lo que dobla la cuerda del nudo a la línea derecha hacia el árbol
REDONDEA = 3.0          # d: el medio ancho con que se redondean las esquinas del chicote, fuera del nudo
JUNTO_AL_NUDO = 5.0     # d: donde se pasa de la cuerda del nudo, tal cual, a la redondeada
CAE_DESDE, CAE_ANCHO = 8.0, 8.0   # d: del centro del nudo, donde el chicote empieza a caer, y lo que tarda
COGE = 14.0             # d: del nudo a donde la mano coge el chicote para llevarlo
ANTES_DEL_SENO = 13.0   # d: del seno a donde la mano deja el chicote para meter la punta
ENTRA_ABAJO = 9.0       # d: la punta sube derecho hasta esto por debajo del seno, y ahí dobla para entrar
TIRA_DE = 45.0          # d: del seno a la mano, cuando ya va a tirar
SEPARA = 3.0            # d: lo que la mano que tira aparta la cuerda de la que va al árbol
CUELGA_FUERA = 1.6      # d: lo que se aparta del tronco la cuerda que cuelga por encima de las otras vueltas
ALCANCE = 150.0         # d: lo más lejos del tronco que la mano lleva la cuerda al enrollarla: así pasa por encima de las líneas
PUNTA_FUERA = 12.0      # d: lo que asoma la punta de la mano
ALZA = 0.13             # lo que sube la cuerda del tronco a la mano, por cada d
TOMA_LA_PUNTA, LA_ESTIRA = (0.0, 0.3), (0.55, 0.85)   # de la vuelta: la mano corre hasta la punta, y después la lleva derecha
SUELO = 0.5             # d: el eje de la cuerda acostada en la tierra
# Los segundos de cada parte. El paso 5 va a 3 veces y el 6, a velocidad real.
LLEVA_S, SUBE_PUNTA_S, METE_S, VOLTEA_S, JALA_S = 7.0, 3.0, 2.5, 2.5, 5.0
TENSA_S, ENROLLA_S = 2.6, 4.2
# Los dos cotes: del atado de la media llave, desde que el chicote deja el poste.
LLAVE_RAPIDO = 5.0      # la mano, tantas veces más rápido que en el atado: a 0,25 d por cuadro, allá va muy despacio
VOLTEA_COTES_S, CAE_S = 0.5, 0.6    # s: de la cuerda estirada al primer cuadro del atado, y la punta que cae al soltarla
COTES_A = 42.0          # d: del tronco al primer cote, por la cuerda: ahí se ven enteros en las tomas de cerca
DEJA_EL_POSTE = 5.6     # d: en la ficha de la media llave, donde el chicote ya va derecho hacia los cotes
ENTRA_AL_COTE = 3.5     # d: donde el chicote, que viene derecho del árbol, empieza a doblar para rodear la cuerda
APARTA = np.hanning(11)[1:-1] / 5.0     # cómo se reparte entre los nodos vecinos lo que se aparta uno
PUNTA_DOBLA = 9.0       # d: lo que tarda en doblar hacia abajo la punta que sale del segundo cote
PUNTA_CAE = 165.0       # grados: lo que dobla
PASOS = ("paso 1", "paso 2", "paso 3", "paso 4")


def _parejo(v: float, q: float = 0.15) -> float:
    """De 0 a 1 a la misma velocidad, menos la parte `q` del principio, en que arranca, y la del final, en que frena."""
    v = min(max(v, 0.0), 1.0)
    return (v * v / (2 * q) if v < q else v - q / 2 if v < 1 - q else 1 - q - (1 - v) ** 2 / (2 * q)) / (1 - q)


def _u(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def marco(p, c, X0) -> tuple[np.ndarray, np.ndarray]:
    """El giro R y el punto o que ponen la ficha en el lugar (x → (x − X0) @ R.T + p): su firme empieza en p, su polea queda en
    la línea de p a c, y la cara de la ficha mira hacia `CAMARA`."""
    def base(y, z):
        y = _u(y)
        z = _u(z - (z @ y) * y)
        return np.column_stack([np.cross(y, z), y, z])
    F = base(np.asarray(X0, float) - np.asarray(POLEA), Z)
    W = base(np.asarray(p, float) - np.asarray(c, float), CAMARA)
    return W @ F.T, np.asarray(p, float)


def redondeada(C, fijos, medio: float = REDONDEA) -> np.ndarray:
    """La curva C (puntos parejos cada H) con las esquinas redondeadas, menos los tramos `fijos` (de un índice a otro), que quedan
    tal cual, y a los que llega de a poco."""
    C = np.asarray(C, float)
    w = max(int(round(medio / H)), 1)
    Q = np.vstack([2 * C[0] - C[2 * w:0:-1], C, 2 * C[-1] - C[-2:-2 * w - 2:-1]])
    for _ in range(2):
        s = np.vstack([np.zeros(3), np.cumsum(Q, axis=0)])
        Q = (s[2 * w + 1:] - s[:-2 * w - 1]) / (2 * w + 1)
    i = np.arange(len(C))
    lejos = np.full(len(C), np.inf)
    for a, b in fijos:
        lejos = np.minimum(lejos, np.maximum(np.maximum(a - i, i - b), 0) * H)
    g = P.suave(lejos / JUNTO_AL_NUDO)[:, None]
    return (1 - g) * C + g * Q


def catenaria(A, B, L: float, paso: float = 0.5) -> np.ndarray:
    """La cuerda de largo L que cuelga de A a B, y derecha si no le sobra."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    d, v = float(np.linalg.norm(B[:2] - A[:2])), float(B[2] - A[2])
    n = max(int(L / paso), 8)
    if L <= math.hypot(d, v) * (1 + 1e-6) or d < 1e-6:
        return A + np.linspace(0, 1, n)[:, None] * (B - A)
    k = math.sqrt(L * L - v * v) / d            # senh(x) / x = k
    lo, hi = 1e-9, 60.0
    for _ in range(80):
        x = 0.5 * (lo + hi)
        lo, hi = (x, hi) if math.sinh(x) / x < k else (lo, x)
    a = d / (2 * x)
    um = a * math.atanh(v / L)
    s = np.linspace(a * math.sinh((um - d / 2) / a), a * math.sinh((um + d / 2) / a), n)
    u = a * np.arcsinh(s / a) - (um - d / 2)
    z = np.hypot(a, s)
    lado = np.array([*((B[:2] - A[:2]) / d), 0.0])
    out = A + u[:, None] * lado + (z - z[0])[:, None] * Z
    out[-1] = B
    # Con las puntas muy juntas, la cuerda no se dobla en pico: baja derecho y da una vuelta redonda.
    w = float(P.suave((x - 1.5) / 1.5))
    if w > 0.0:
        baja = (L - math.pi * d / 2 + v) / 2 - v            # lo que baja desde A; desde B, eso y v
        if baja > 0.0 and baja + v > 0.0:
            q = np.linspace(0.0, math.pi, 40)[:, None]
            fondo = A - baja * Z + d / 2 * lado
            U = np.vstack([A, fondo - d / 2 * (np.cos(q) * lado + np.sin(q) * Z), B])
            out = (1 - w) * _parejos(out, n) + w * _parejos(U, n)
    return out


def cuelga(p, largo: float, lado) -> np.ndarray:
    """La cuerda de largo `largo` que cae de p, derecho; lo que no cabe se acuesta en la tierra hacia `lado`."""
    p = np.asarray(p, float)
    C = [p, np.array([p[0], p[1], SUELO]), np.array([p[0], p[1], SUELO]) + max(largo, 1.0) * _u([lado[0], lado[1], 0.0])]
    return P.prefijo(np.asarray(C), max(largo, 1e-3))


class EnElArbol:
    """El tensor en el árbol B. `Xs`: los cuadros del atado en la ficha, y `fases`, las suyas. `p` es donde empieza el firme (el
    primer nodo del atado): ahí termina la cumbrera, y es un punto de la cuerda que no cambia."""

    def __init__(self, Xs: list, fases: dict, centro, radio: float, alto: float, cotes: "Cotes"):
        self.cotes = cotes
        self.Xs, self.fases = [np.asarray(x, float) for x in Xs], fases
        self.C = np.asarray(centro, float)[:2]
        self.rho = float(radio) + 0.55
        self.c = np.array([self.C[0] - radio - 0.5, self.C[1], alto])       # donde la cumbrera del motor llega a la corteza
        self.k4, self.k5, self.k6 = (fases[n][1] for n in ("paso 4", "paso 5", "paso 6"))
        self.kf = len(Xs) - 1
        # La punta sale por el seno en el paso 5: el primer cuadro en que la cuerda pasa otra vez por SUBE_Y, subiendo.
        self.k_entra = next(k for k in range(self.k4, self.k5) if self._sube(k) is not None)
        self.k_sale = next((k for k in range(self.k_entra, self.k5) if (len(self.Xs[k]) - self._sube(k)) * H > 14.0), self.k5)
        self.L = None                                       # el largo de la cuerda, del firme a la punta: lo pone `mide`

    # --- El nudo de la ficha ---
    def _sube(self, k: int) -> int | None:
        """El nodo donde la cuerda que ya rodeó el palo sube por SUBE_Y a entrar al seno, o None."""
        y = self.Xs[k][:, 1]
        baja = np.flatnonzero((y[:-1] >= SUBE_Y) & (y[1:] < SUBE_Y))
        sube = np.flatnonzero((y[:-1] < SUBE_Y) & (y[1:] >= SUBE_Y) & (self.Xs[k][1:, 0] < 0.5))
        sube = sube[sube > baja[0]] if len(baja) else sube[:0]
        return int(sube[0]) + 1 if len(sube) else None

    def _baja(self, k: int) -> int:
        """El último nodo que se usa de la cuerda que baja del nudo al palo."""
        y = self.Xs[k][:, 1]
        i = np.flatnonzero((y[:-1] >= BAJA_Y) & (y[1:] < BAJA_Y))
        return int(i[i > 330][0]) if (i > 330).any() else int(i[-1])

    def dista(self, k: int) -> float:
        """De donde empieza el firme a la polea, en el cuadro k de la ficha."""
        return float(np.linalg.norm(self.Xs[k][0] - POLEA))

    def _al_mundo(self, k: int, p):
        R, o = marco(p, self.c, self.Xs[k][0])
        X0 = self.Xs[k][0]
        return (lambda Q: (np.asarray(Q, float) - X0) @ R.T + o), R

    # --- Las líneas al árbol ---
    def _en(self, th, z) -> np.ndarray:
        return np.array([self.C[0] + self.rho * math.cos(th), self.C[1] + self.rho * math.sin(th), z])

    def _toca(self, q, sentido: int) -> float:
        """El ángulo donde toca el tronco la línea de q: por −y si la cuerda va (`sentido` 1), por +y si vuelve (−1)."""
        d = np.asarray(q, float)[:2] - self.C
        fi = math.atan2(d[1], d[0]) % (2 * math.pi)
        return fi + sentido * math.acos(self.rho / float(np.linalg.norm(d)))

    def _vuelta(self, th0, th1, z0, z1) -> np.ndarray:
        n = max(int(abs(th1 - th0) * self.rho / 0.4), 8)
        t = np.linspace(th0, th1, n)
        return np.column_stack([self.C[0] + self.rho * np.cos(t), self.C[1] + self.rho * np.sin(t), np.linspace(z0, z1, n)])

    def _empalme(self, q, t, meta) -> np.ndarray:
        """Del nudo, en q con la dirección t, a la línea derecha hacia `meta`, y hasta ella."""
        d = _u(np.asarray(meta) - q)
        ell = min(EMPALME, 0.6 * float(np.linalg.norm(np.asarray(meta) - q)))
        return np.vstack([P.curva(q, t, q + ell * d, d, n=60), np.asarray(meta, float)[None]])

    def ida_y_vuelta(self, a, ta, b, tb) -> tuple[np.ndarray, float]:
        """La cuerda que baja del nudo (de a, con la dirección ta), rodea el tronco por detrás y vuelve al seno (a b, con la
        dirección tb); y el largo hasta donde deja el tronco."""
        z1, z2, _ = VUELTAS_Z
        th1, th2 = self._toca(a, 1), self._toca(b, -1) + 2 * math.pi
        va = np.vstack([self._empalme(a, ta, self._en(th1, z1)), self._vuelta(th1, th2, z1, z2)[1:]])
        return np.vstack([va, self._empalme(b, -np.asarray(tb), self._en(th2, z2))[::-1][1:]]), P.largo(va)

    def segunda(self, q, t) -> tuple[np.ndarray, float]:
        """La cuerda que baja del seno (de q, con la dirección t) y da vuelta y media al tronco, hasta donde lo deja derecho
        hacia el seno, encima de la que vuelve; y el largo hasta que lo toca."""
        th, z = self._toca(q, 1), VUELTAS_Z[2]
        da = self._toca(q, -1) + 4 * math.pi - th
        va = self._empalme(q, t, self._en(th, z))
        return np.vstack([va, self._vuelta(th, th + da, z, z + SUBE * da / (2 * math.pi))[1:]]), P.largo(va)

    def _afuera(self, p) -> np.ndarray:
        """Hacia dónde se aparta del tronco un punto p."""
        d = np.asarray(p, float)[:2] - self.C
        return np.array([*_u(d), 0.0])

    # --- La cuerda entera ---
    def _junta(self, partes, fijos: list) -> np.ndarray:
        """Las cuerdas que da `partes(mas)` en una sola, redondeada menos las de los índices `fijos`, con cada nodo en su lugar de
        la cuerda. `mas` es lo que hay que darle de más a la que cuelga: lo que acorta el redondeo, medido en una primera vuelta."""
        mas = 0.0
        for _ in range(2 if self.L is not None else 1):
            s, tramos, C = 0.0, [], []
            for i, q in enumerate(partes(mas)):
                q = np.asarray(q, float) if not C else np.asarray(q, float)[1:]     # cada una empieza donde termina la de antes
                if not len(q):
                    continue
                largo = P.largo(np.vstack([C[-1][-1:], q]) if C else q)
                if i in fijos:
                    tramos.append((int(s / H), int(math.ceil((s + largo) / H))))
                s += largo
                C.append(q)
            C = redondeada(P.remuestrear(np.vstack(C), H), tramos)
            s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
            if self.L is not None:
                mas += self.L - s[-1]
        L = self.L if self.L is not None else s[-1]
        cotes = L - FINA_LA_PUNTA
        u = np.r_[np.arange(0.0, FINO, H), np.linspace(FINO, cotes, int(round((cotes - FINO) / NODO)) + 1),
                  np.linspace(cotes, L, int(round(FINA_LA_PUNTA / H)) + 1)[1:]]
        out = np.column_stack([np.interp(u, s, C[:, j]) for j in range(3)])
        return out + np.maximum(u - s[-1], 0.0)[:, None] * _u(C[-1] - C[-4])

    def _bajo_el_nudo(self, k: int, p):
        """El nudo en el lugar, hasta donde baja la cuerda al árbol: sus puntos, su última dirección y el mapa de la ficha."""
        en, R = self._al_mundo(k, p)
        j = self._baja(k)
        G = en(self.Xs[k][:j + 1])
        return G, _u(G[-1] - G[-4]), en, R

    def _polea_en(self, k: int, en) -> np.ndarray:
        """La cuerda que sube por el seno, lo dobla y vuelve a bajar hacia el árbol."""
        X = self.Xs[k]
        a = self._sube(k)
        y = X[a:, 1]
        b = a + int(np.flatnonzero((y[:-1] >= SUBE_Y) & (y[1:] < SUBE_Y))[0])
        return en(X[a:b + 1])

    def tenso(self, k: int, p, mano: float = math.inf, aparta: float = 0.0, lleva: float = 0.0, estira: float = 0.0) -> np.ndarray:
        """La cuerda con el chicote ya vuelto hacia el árbol, en el cuadro k de la ficha (desde `k6`), y la mano a `mano` d del
        seno por la segunda vuelta, apartando la cuerda `aparta` d; lo que sigue cuelga de ella. Con `lleva` (de 0 a 1), la mano
        lleva la cuerda extendida, cerca de la punta; y con `estira` (de 0 a 1), hasta la punta."""
        partes, Q, toca, _ = self._vueltas(k, p)
        Q = P.prefijo(Q, min(mano, P.largo(Q)))
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        if aparta > 0.0:
            # La mano aparta la cuerda: del empalme a ella, derecha.
            Q = Q + (aparta * np.clip((s - EMPALME) / max(s[-1] - EMPALME, 1e-6), 0.0, 1.0))[:, None] * np.array([0.0, -1.0, 0.0])
        # En el tronco, la mano la despega para que cuelgue por encima de las otras vueltas.
        lejos = lleva * min(ALCANCE, max(self.L - sum(P.largo(q) for q in (*partes, Q)) - PUNTA_FUERA * (1.0 - estira), 0.0))
        g = float(P.suave((s[-1] - toca + 12.0) / 10.0)) * (1.0 - float(P.suave(lejos / 15.0)))
        fuera = np.column_stack([Q[:, :2] - self.C, np.zeros(len(Q))])
        fuera /= np.linalg.norm(fuera, axis=1)[:, None]
        Q = Q + (CUELGA_FUERA * g * P.suave((s - s[-1] + 9.0) / 6.0))[:, None] * fuera
        resto = self.L - sum(P.largo(q) for q in (*partes, Q))
        if lejos < 0.5:
            return self._junta(lambda mas: [*partes, Q, cuelga(Q[-1], resto + mas, self._afuera(Q[-1]))], [0, 2])
        va, H_ = self._extendida(Q, lejos)
        return self._junta(lambda mas: [*partes, Q, va, cuelga(H_, max(resto - lejos + mas, 1e-3), self._afuera(H_))], [0, 2])

    def _vueltas(self, k: int, p) -> tuple[list, np.ndarray, float, np.ndarray]:
        """Con la cuerda tensa, en el cuadro k de la ficha: el nudo, la cuerda que va al árbol y vuelve, y la del seno; la segunda
        vuelta y el largo hasta que toca el tronco; y donde lo deja la cuerda que vuelve al seno, con la dirección en que va."""
        G, t, en, _ = self._bajo_el_nudo(k, p)
        S = self._polea_en(k, en)
        ida, deja = self.ida_y_vuelta(G[-1], t, S[0], _u(S[3] - S[0]))
        Q, toca = self.segunda(S[-1], _u(S[-1] - S[-4]))
        d = P.prefijo(ida, deja + 1.0)[-1] - (o := P.prefijo(ida, deja)[-1])
        return [G, ida, S], Q, toca, np.array([o, _u(d)])

    def _extendida(self, Q, lejos: float) -> tuple[np.ndarray, np.ndarray]:
        """Del final de Q, en el tronco, a la mano, a `lejos` d: casi derecha y subiendo un poco, en la dirección en que lo deja."""
        u = _u((Q[-1] - Q[-4]) * [1.0, 1.0, 0.0])
        H_ = Q[-1] + 0.998 * lejos * _u(u + [0.0, 0.0, ALZA])
        return catenaria(Q[-1], H_, lejos), H_

    def con_cotes(self, p, i: int, voltea: float = 1.0, suelta: float = 0.0) -> np.ndarray:
        """La cuerda tensa y con las vueltas dadas, y la mano en el cuadro i de los cotes. `voltea` (0 a 1): de la punta que la
        mano trae estirada a ese cuadro; `suelta` (0 a 1): la punta, que cae."""
        partes, Q, _, linea = self._vueltas(self.kf, p)
        resto = self.L - sum(P.largo(q) for q in partes) - P.largo(Q)

        def cola(mas):
            C = self.cotes.en(i, Q[-1], _u(Q[-1] - Q[-4]), linea, resto + mas, suelta)
            if voltea < 1.0:
                va, H_ = self._extendida(Q, resto + mas)
                C = _girando(_parejos(va, len(C)), C, voltea)
            return C
        return self._junta(lambda mas: [*partes, Q, cola(mas)], [0, 2, 4])

    def mide(self, p) -> None:
        """El largo de la cuerda: el que alcanza para las vueltas y los dos cotes, tensa, con la punta que deja su ficha."""
        partes, Q, _, _ = self._vueltas(self.kf, p)
        self.L = sum(P.largo(q) for q in partes) + P.largo(Q) + self.cotes.largo

    def cae(self, k: int, p) -> np.ndarray:
        """Los pasos 1 a 4: el nudo en el aire, con el chicote que cae a la tierra."""
        en, _ = self._al_mundo(k, p)
        W = en(self.Xs[k])
        c = en([2.0, 15.0, 0.5])
        d = np.diff(W, axis=0)
        L = np.linalg.norm(d, axis=1)
        lejos = P.suave((np.linalg.norm(W - c, axis=1) - CAE_DESDE) / CAE_ANCHO)
        w = np.minimum.accumulate(lejos[::-1])[::-1]
        d = L[:, None] * P._hacia_abajo(d / np.maximum(L, 1e-9)[:, None], w[1:])
        W = np.vstack([W[:1], W[0] + np.cumsum(d, axis=0)])
        return self._junta(lambda mas: [W, cuelga(W[-1], self.L - P.largo(W) + mas, self._afuera(W[-1]))], [0])

    def rodear(self, k: int, p, s: float) -> np.ndarray:
        """El paso 5, mientras la mano lleva el chicote por detrás del árbol: va a `s` d del nudo, y lo que sigue cuelga."""
        G, t, ida, _ = self._ida(k, p)
        Q = P.prefijo(ida, s)
        resto = self.L - P.largo(G) - P.largo(Q)
        return self._junta(lambda mas: [G, Q, cuelga(Q[-1], resto + mas, self._afuera(Q[-1]))], [0])

    def _ida(self, k: int, p):
        """Lo que no cambia en el paso 5: el nudo, su dirección, la cuerda que va al árbol y vuelve al seno, y el mapa."""
        G, t, en, R = self._bajo_el_nudo(k, p)
        S = self._polea_en(self.k6, self._al_mundo(self.k6, p)[0])
        ida, deja = self.ida_y_vuelta(G[-1], t, S[0], _u(S[3] - S[0]))
        self._S, self._deja = S, deja
        return G, t, ida, en

    def hasta_el_seno(self, p) -> float:
        """Hasta dónde lleva la mano el chicote en `rodear`."""
        return P.largo(self._ida(self.k4, p)[2]) - ANTES_DEL_SENO

    def enhebrar(self, k: int, p, sube: float, sale: float, voltea: float, jala: float) -> np.ndarray:
        """Lo demás del paso 5, con el chicote puesto por detrás del árbol. `sube` (0 a 1): la punta, de la tierra al seno; `sale`:
        los d de cuerda que ya pasaron por él, con el cuadro k de la ficha; `voltea` (0 a 1): esa cuerda, de como sale a como va hacia
        el árbol; `jala` (0 a 1): la mano la jala hasta que no queda cuerda floja."""
        G, _, ida, en = self._ida(k, p)
        S = self._S
        total = P.largo(ida)
        s_A = (1 - jala) * (total - ANTES_DEL_SENO) + jala * self._deja
        va = P.prefijo(ida, s_A)
        A = va[-1]
        # Cómo sale la punta: como en la ficha, y después volteada hacia el árbol, hasta la mano que va a tirar.
        Q, _ = self.segunda(S[-1], _u(S[-1] - S[-4]))
        Q = P.prefijo(Q, TIRA_DE)
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
        Q = Q + (SEPARA * np.clip((s - EMPALME) / (TIRA_DE - EMPALME), 0.0, 1.0))[:, None] * np.array([0.0, -1.0, 0.0])
        como_sale = en(self.Xs[self.k_sale][self._sube(self.k_sale):])
        m = max(int(round(sale / H)), 2)
        afuera = _girando(self._alargada(como_sale, m), self._alargada(P.unir(S, Q), m), voltea)
        # Por dónde entra: sube derecho por debajo del seno y dobla; mientras se jala, se endereza hasta la línea del árbol.
        en_el_seno = afuera[0]
        largo_ = self._alargada(como_sale, 12), self._alargada(S, 12)
        t_in = _u((1 - voltea) * _u(largo_[0][-1] - largo_[0][0]) + voltea * _u(largo_[1][-1] - largo_[1][0]))
        abajo = en_el_seno - 5.0 * t_in - ENTRA_ABAJO * Z + 0.8 * CAMARA
        entra = np.vstack([abajo, en_el_seno - 5.0 * t_in + 0.8 * CAMARA - 1.0 * Z, en_el_seno - 1.5 * t_in, en_el_seno])
        final = P.prefijo(ida[::-1], P.largo(entra))[::-1]
        entra = (1 - jala) * _parejos(entra, 80) + jala * _parejos(final, 80)
        fijo = P.largo(G) + P.largo(va)
        if sale <= 0.0:
            # La punta todavía no entra: sube desde la tierra, hasta la entrada y por ella.
            e_min = float(np.linalg.norm(abajo[:2] - A[:2]))
            u = min(sube / 0.8, 1.0)
            zB = SUELO + (abajo[2] - SUELO) * float(P.suave(u))
            mete = P.largo(entra) * float(P.suave(max(sube - 0.8, 0.0) / 0.2))
            w = float(P.suave(u))
            hacia = _u((1 - w) * self._afuera(A) + w * _u([*(abajo[:2] - A[:2]), 0.0]))

            def partes(mas):
                libre = self.L - fijo - mete + mas
                e = max(e_min, libre - (A[2] - SUELO) - (zB - SUELO))
                B = np.array([A[0], A[1], zB]) + e * hacia if u < 1.0 else abajo
                if e > e_min + 1e-9:
                    suelta = np.array([A, [A[0], A[1], SUELO], [B[0], B[1], SUELO], B])
                else:
                    suelta = catenaria(A, B, libre)
                return [G, va, suelta] + ([P.prefijo(entra, mete)] if mete > 0.0 else [])
            return self._junta(partes, [0])
        # Lo que queda flojo entre el árbol y el seno, y lo que ya cuelga de la mano.
        recta = float(np.linalg.norm(entra[0] - A))
        seno = min(len(afuera) - 1, int(P.largo(S) / H))

        def partes(mas):
            libre = self.L - fijo - P.largo(entra) - P.largo(afuera) + mas
            if jala <= 0.0:
                floja, cae = libre, 0.0
            else:
                floja = recta + max(libre - recta, 0.0) * (1.0 - jala) ** 2
                cae = libre - floja
            out = [G, va, catenaria(A, entra[0], floja), entra, afuera[:seno + 1], afuera[seno:]]
            return out + ([cuelga(afuera[-1], cae, self._afuera(afuera[-1]))] if cae > 1e-6 else [])
        return self._junta(partes, [0, 4])

    @staticmethod
    def _alargada(C, n: int) -> np.ndarray:
        """n puntos de C cada H, desde su principio; si no le alcanza, sigue derecho."""
        C = np.asarray(C, float)
        s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        u = np.arange(n) * H
        out = np.column_stack([np.interp(u, s, C[:, j]) for j in range(3)])
        return out + np.maximum(u - s[-1], 0.0)[:, None] * _u(C[-1] - C[max(len(C) - 6, 0)])


class Cotes:
    """Los dos cotes con que se asegura el tensor, atados alrededor de la cuerda que vuelve del árbol al seno. Son los del atado
    de la media llave y dos cotes (`Xs`, con sus `fases`), desde que el chicote deja el poste: los mismos cuadros, con el firme
    de la ficha derecho en la línea del tensor, que está tensa y no se mueve.

    El chicote deja el árbol por encima de esa cuerda, y en la ficha, por la izquierda de su firme: la escena la muestra como
    la ficha en un espejo, con la cara hacia la cámara. Los cruces, vistos desde ella, son los mismos: por encima del firme,
    por debajo, y por encima de su propio tramo, las dos veces hacia el mismo lado."""

    def __init__(self, Xs: list, fases: dict):
        from .arbol import firme_quieto
        a = fases["paso 3"][0]
        Q = [np.asarray(x, float) for x in firme_quieto([np.asarray(x, float) for x in Xs], fases)[a:]]
        self.aprieta = fases["apretar"][0] - a             # en qué cuadro empieza a apretarlos
        y = Q[0][:, 1]
        poste = int(np.argmax(y > 0.0))                     # el firme llega al poste antes de este nodo
        self.j = poste + int(np.flatnonzero(y[poste:] < -DEJA_EL_POSTE)[0])
        # A lo largo de la línea hacia el seno, hacia arriba y hacia la cámara.
        self.q = [self._con_el_firme_derecho(x[:int(np.argmax(x[:, 1] > -3.0))], x[self.j:]) * [-1.0, -1.0, 1.0] for x in Q]
        self.q = [q[:, [1, 0, 2]] for q in self.q]
        self.largo = COTES_A + P.largo(self.q[0])
        # La punta: lo que en el último cuadro ya no toca los cotes.
        U = self.q[-1]
        lejos = np.linalg.norm(U[:, None] - U[None], axis=-1) + 9.0 * (np.abs(np.subtract.outer(np.arange(len(U)), np.arange(len(U)))) < 12)
        self.sale = int(np.flatnonzero(lejos.min(axis=1) < 1.3)[-1])

    def __len__(self) -> int:
        return len(self.q)

    @staticmethod
    def _con_el_firme_derecho(F, C) -> np.ndarray:
        """El chicote C con su firme F derecho en x = z = 0. En el atado, los cotes doblan un poco el firme, y en la escena la
        cuerda está tensa: el chicote se corre lo mismo que él, y lo que con eso se encima se aparta."""
        from scipy.spatial import cKDTree
        C = C - np.column_stack([np.interp(C[:, 1], F[:, 1], F[:, 0]), np.zeros(len(C)), np.interp(C[:, 1], F[:, 1], F[:, 2])])
        for _ in range(25):
            par = cKDTree(C).query_pairs(1.0, output_type="ndarray")
            i, j = par[np.abs(par[:, 0] - par[:, 1]) > 12].T
            mueve, r = np.zeros_like(C), np.hypot(C[:, 0], C[:, 2])
            if len(i):
                d = C[i] - C[j]
                l = np.linalg.norm(d, axis=1)[:, None]
                d *= (1.0 - l) / (2.0 * l)
                veces = np.maximum(np.bincount(np.r_[i, j], minlength=len(C)), 1)[:, None]
                np.add.at(mueve, i, d)
                np.add.at(mueve, j, -d)
                mueve /= veces
            mueve += np.where(r < 1.0, 1.0 / r - 1.0, 0.0)[:, None] * C * [1.0, 0.0, 1.0]
            # Lo que se aparta un nodo se reparte entre sus vecinos: la cuerda no hace esquinas.
            C = C + np.column_stack([np.convolve(np.pad(m, 4, mode="edge"), APARTA, "valid") for m in mueve.T])
        return C

    def _punta(self, C, suelta: float) -> np.ndarray:
        """El cuadro C con la punta, que la mano jala hacia arriba, cayendo del lado de la cámara y del seno."""
        d = np.diff(C[self.sale:], axis=0)
        s = np.cumsum(np.linalg.norm(d, axis=1))
        eje = np.cross([0.0, 1.0, 0.0], _u([0.85, 0.0, 0.5]))
        g = np.radians(PUNTA_CAE) * suelta * P.suave(s / PUNTA_DOBLA)[:, None]
        d = d * np.cos(g) + np.cross(eje, d) * np.sin(g) + (d @ eje)[:, None] * eje * (1 - np.cos(g))
        return np.vstack([C[:self.sale + 1], C[self.sale] + np.cumsum(d, axis=0)])

    def en(self, i: int, sale, t, linea, largo: float, suelta: float = 0.0) -> np.ndarray:
        """El chicote en el cuadro i, de donde deja el tronco (`sale`, con la dirección t) a la punta, con `largo` d. `linea`: un
        punto de la cuerda del tensor y su dirección hacia el seno. Del tronco a los cotes mide siempre lo mismo: lo que `largo` se
        aparta del suyo va ahí, y no en la punta, que pasa rozando la cuerda."""
        o, w = linea
        arriba = _u(Z - (Z @ w) * w)
        fuera = np.cross(arriba, w)
        fuera = fuera * np.sign(fuera @ CAMARA)
        C = self.q[i] if suelta <= 0.0 else self._punta(self.q[i], suelta)
        W = o + C @ np.array([w, arriba, fuera])
        llega = _u(W[3] - W[0])
        W = W - ((W[0] - np.asarray(sale)) @ w) * w
        lejos = tramo = COTES_A + largo - self.largo
        for _ in range(4):
            va = _tirante(np.asarray(sale, float), t, W[0] + lejos * w, llega)
            lejos += tramo - P.largo(va)
        W = np.vstack([_tirante(np.asarray(sale, float), t, W[0] + lejos * w, llega), (W + lejos * w)[1:]])
        W, mide = P.prefijo(W, largo), P.largo(W)
        return np.vstack([W, W[-1] + (largo - mide) * _u(W[-1] - W[-4])]) if largo > mide + 1e-6 else W


def _tirante(a, ta, b, tb) -> np.ndarray:
    """De a, saliendo con la dirección ta, a b, llegando con tb: derecha, y dobla solo en las puntas."""
    u, m = _u(b - a), ENTRA_AL_COTE
    q = np.linspace(0.0, 1.0, 30)[:, None]

    def dobla(p0, t0, p3, t3):
        return (1 - q) ** 3 * p0 + 3 * (1 - q) ** 2 * q * (p0 + m / 3 * t0) + 3 * (1 - q) * q ** 2 * (p3 - m / 3 * t3) + q ** 3 * p3
    return np.vstack([dobla(a, ta, a + m * u, u), dobla(b - m * u, u, b, tb)])


def _parejos(C, n: int) -> np.ndarray:
    """La curva C en n puntos parejos, de punta a punta."""
    C = np.asarray(C, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    u = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(u, s, C[:, j]) for j in range(3)])


def _girando(A, B, w: float) -> np.ndarray:
    """Entre las curvas A y B, de los mismos nodos parejos: cada tramo gira la parte w del ángulo de uno al otro, y la cuerda no
    cambia de largo."""
    if w <= 0.0:
        return A
    if w >= 1.0:
        return B
    a, b = np.diff(A, axis=0), np.diff(B, axis=0)
    la, lb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
    a, b = a / la[:, None], b / lb[:, None]
    th = np.arccos(np.clip((a * b).sum(axis=1), -1.0, 1.0))
    s = np.maximum(np.sin(th), 1e-6)
    d = np.where(th[:, None] < 1e-3, a, (np.sin((1 - w) * th) / s)[:, None] * a + (np.sin(w * th) / s)[:, None] * b)
    p0 = (1 - w) * A[0] + w * B[0]
    return np.vstack([p0, p0 + np.cumsum(((1 - w) * la + w * lb)[:, None] * d, axis=0)])


# --------------------------------------------------------------------------
# La escena
# --------------------------------------------------------------------------
def donde_empieza(cumbrera, S: float) -> tuple[np.ndarray, np.ndarray]:
    """La cumbrera (de A a la corteza de B) hasta S d antes de su final, con sus puntos cada d o un poco menos, y ese punto."""
    from ..utileria import catmull_rom_puntos
    Q = catmull_rom_puntos(np.asarray(cumbrera, float))[::-1]
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    p = np.array([np.interp(S, s, Q[:, j]) for j in range(3)])
    C = np.vstack([p, Q[s > S + 0.05]])[::-1]
    return _parejos(C, int(math.ceil(P.largo(C))) + 1), p


def pasos_del_chicote(T: EnElArbol, p, k0: int) -> list[np.ndarray]:
    """Los cuadros del paso 5 (sin el primero, que es el último del 4), con la cumbrera quieta y floja y el firme en p."""
    antes = T.cae(k0, p)
    fin = T.hasta_el_seno(p)
    n1, n2, n3, n4, n5 = (_q(s) for s in (LLEVA_S, SUBE_PUNTA_S, METE_S, VOLTEA_S, JALA_S))
    out = []
    ka = n1 + n2
    cuadro = lambda i: int(round(k0 + (T.k_entra - 1 - k0) * i / ka))       # noqa: E731
    for i in range(1, n1 + 1):
        W = T.rodear(cuadro(i), p, COGE + (fin - COGE) * float(P.suave(max(i / n1 - 0.06, 0.0) / 0.94)))
        w = float(P.suave(i / _q(0.8)))                 # lo coge: del chicote que cae al que lleva la mano
        out.append(W if w >= 1.0 else (1 - w) * antes + w * W)
    for i in range(1, n2 + 1):
        out.append(T.enhebrar(cuadro(n1 + i), p, i / n2, 0.0, 0.0, 0.0))
    for i in range(1, n3 + 1):
        k = int(round(T.k_entra + (T.k_sale - T.k_entra) * i / n3))
        out.append(T.enhebrar(k, p, 1.0, max((len(T.Xs[k]) - T._sube(k)) * H, 2 * H), 0.0, 0.0))
    sale = (len(T.Xs[T.k_sale]) - T._sube(T.k_sale)) * H
    todo = P.largo(T._S) + TIRA_DE
    for i in range(1, n4 + 1):
        g = float(P.suave(i / n4))
        out.append(T.enhebrar(int(round(T.k_sale + (T.k6 - T.k_sale) * i / n4)), p, 1.0, sale + (todo - sale) * g, g, 0.0))
    for i in range(1, n5 + 1):
        out.append(T.enhebrar(T.k6, p, 1.0, todo, 1.0, float(P.suave(i / n5))))
    return out


def armar(Xs: list, fases: dict, fallas: list, ap: dict, t: Tensada, arbol: dict, cotes: Cotes, aviso=print) -> Escena33:
    """La escena con los cuadros del atado `Xs` (en la ficha, con sus fases y fallas), la «En la práctica» del as de guía `ap`, la
    cumbrera que se tensa `t`, los datos del árbol B y los cotes del final."""
    from . import comedor as Co
    v0, v1 = (int(k) for k in ap["fases"]["viento"])
    n_t = len(t.cede) - 1
    # Al terminar de subir, la cumbrera es la del as de guía: lo que le falta se le suma mientras sube.
    g = [1.0 - c / t.cede[0] for c in t.cede]

    def hasta_el_piloto(cuadros, final):
        falta = np.asarray(final, float) - cuadros[-1]
        return [np.asarray(x + w * falta, np.float32) for x, w in zip(cuadros, g)]
    ks = list(range(v0 + 1, v1 + 1))
    estados = {n: hasta_el_piloto(q, f) + list(Co.cuerda(ap, n, ks)) for n, q, f in (
        ("cumbrera", t.cumbrera, Co.cuerda(ap, "cumbrera", [v0])[0]), ("nudo-a", t.nudo_a, Co.cuerda(ap, "nudo-a", [v0])[0]),
        *((n, t.lados[n], Co.cuerda(ap, n, [v0])[0]) for n in Co.LADOS))}
    lonas = hasta_el_piloto(t.lona, ap["deformables"]["toldo"]["pos"][v0]) + [ap["deformables"]["toldo"]["pos"][k] for k in ks]

    T = EnElArbol(Xs, fases, arbol["en"], float(arbol["r"]), float(arbol["nudo"]), cotes)
    S = DISTA - 0.5 + T.dista(T.kf)
    cortadas = [donde_empieza(Q, S + (t.cede[i] if i <= n_t else 0.0)) for i, Q in enumerate(estados["cumbrera"])]
    T.mide(cortadas[n_t][1])

    p0 = cortadas[0][1]
    X, estado, f = [], [], {}
    for k in range(T.k4 + 1):
        X.append(T.cae(k, p0))
    for n in PASOS:
        f[n] = tuple(int(q) for q in fases[n])
    a = len(X) - 1
    X += pasos_del_chicote(T, p0, T.k4)
    f["paso 5"] = (a, len(X) - 1)
    estado = [0] * len(X)

    # El paso 6: la mano tira, a la velocidad con que sube la cumbrera, enrolla lo que queda y hace los dos cotes.
    n_tira, n_enrolla, n_voltea = _q(TENSA_S), _q(ENROLLA_S), _q(VOLTEA_COTES_S)
    pf = cortadas[n_t][1]
    _, entera, toca, _ = T._vueltas(T.kf, pf)
    entera, junto = P.largo(entera), toca - 4.0
    a = len(X) - 1
    for i in range(1, n_tira + n_enrolla + 1):
        e = min(i, n_t)
        sube = g[e]
        k = int(round(T.k6 + (T.kf - T.k6) * sube))
        if i <= n_tira:
            mano, aparta = TIRA_DE + (junto - TIRA_DE) * sube, SEPARA * (1.0 - float(P.suave((sube - 0.7) / 0.3)))
            lleva = estira = 0.0
        else:
            v = (i - n_tira) / n_enrolla
            mano, aparta = junto + (entera - junto) * _parejo(v), 0.0
            lleva, estira = (float(P.suave((v - a0) / (a1 - a0))) for a0, a1 in (TOMA_LA_PUNTA, LA_ESTIRA))
        X.append(T.tenso(k, cortadas[e][1], mano, aparta, lleva, estira))
        estado.append(e)
    # Los cotes, con la cumbrera ya tensa y quieta: solo se mueve el chicote.
    n_ata = int(round((len(cotes) - 1) / LLAVE_RAPIDO))
    X += [T.con_cotes(pf, 0, voltea=float(P.suave(i / n_voltea))) for i in range(1, n_voltea + 1)]
    X += [T.con_cotes(pf, int(round((len(cotes) - 1) * _parejo(i / n_ata, 0.05)))) for i in range(1, n_ata + 1)]
    X += [T.con_cotes(pf, len(cotes) - 1, suelta=float(P.suave(i / _q(CAE_S)))) for i in range(1, _q(CAE_S) + 1)]
    estado += [n_t] * (len(X) - len(estado))
    f["paso 6"] = (a, len(X) - 1)
    a = len(X) - 1
    for i in range(1, len(ks) + 1):
        X.append(T.con_cotes(cortadas[n_t + i][1], len(cotes) - 1, suelta=1.0))
        estado.append(n_t + i)
    f["viento"] = (a, len(X) - 1)

    n = max(len(q) for q, _ in cortadas)
    cum = np.stack([_parejos(q, n) for q, _ in cortadas]).astype(np.float32)
    cum[:, -1] = [p for _, p in cortadas]
    X = [np.asarray(x, np.float32) for x in X]
    cuerdas = {"cumbrera": {"desde": 0, "pos": cum[estado]},
               **{q: {"desde": 0, "pos": np.stack([estados[q][e] for e in estado])} for q in ("nudo-a", *Co.LADOS)}}
    con_quiebre, peor = P.quiebres(X, {"cumbrera": cuerdas["cumbrera"]}, len(X), [("cumbrera", False), ("X", False)],
                                   atado=f["paso 5"][0])
    medidas = {"cuadros": len(X), "segundos": round((len(X) - 1) / P.FPS, 2), "largo": round(T.L, 1), "cumbrera": t.medidas,
               "cede": t.cede[0], "corre": round(t.cede[0] + T.dista(T.kf) - T.dista(T.k6), 1), "quiebres": peor,
               "quiebre": max((q for n, (q, _) in peor.items() if not n.endswith(P.EN_EL_ATADO)), default=0.0)}
    return Co.ConToldo(X, f, list(fallas) + list(t.fallas) + con_quiebre, medidas, cuerdas=cuerdas,
                       datos={"arbol": {"en": [float(v) for v in arbol["en"]], "r": float(arbol["r"])},
                              "estilos": {"lado-poste": "real", "lado-arbol": "real", "nudo-a": "real"},
                              "grosores": {"lado-arbol": 1.5}},
                       deformables=Co.lona(ap, [lonas[e] for e in estado]))


def escena(spec, modelo, tramos, aviso=print) -> Escena33:
    """La escena del tensor con los tramos del atado del video, los de la media llave (los cotes) y el toldo del as de guía."""
    from .. import lugares as L
    from ..construir import construir
    from ..spec import cargar
    from ..video import carpeta_cuadros
    from .al_dia import exigir, guardados
    from .comedor import piloto
    from .puntas import LLAVE
    ap, h = piloto(), float(modelo.pasos[-1].h)
    Xs, fases, fallas = P.seguidos(tramos, len(spec.pasos), h)
    llave, tl = cargar(LLAVE), guardados(carpeta_cuadros(LLAVE))
    exigir(construir(llave), tl, aviso)
    Ls, fl, fallas_l = P.seguidos(tl, len(llave.pasos), h)
    return armar(Xs, fases, list(fallas) + [f"cotes: {x}" for x in fallas_l], ap, tensar(ap, TENSA_S, aviso=aviso),
                 L.lugar("comedor").objeto("arbol-b").datos, Cotes(Ls, fl), aviso)
