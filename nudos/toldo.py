"""El toldo de «En la práctica» del as de guía, con el viento en el motor (`tasks/t/viento.md`).

Desde el nudo atado en el árbol A (`practica.atar_en_el_arbol`), con la cuerda, la lona y el aire en un
solo Newton (`fisica.conjunto`). Cada fase empieza en el estado en que terminó la de antes:

1. **peinar** (`peinar`): una mano sostiene el firme junto al nudo y otra tira del chicote: el collar
   abraza el firme. Con la cumbrera ya tensa no se puede: 100 N en el firme lo traban.
2. **tensar la cumbrera** (`tensar`): la mano del firme se lleva lo flojo y tira con TENSION.
3. **quitar el apoyo** (`quitar_apoyo`): la cumbrera sigue en la cuerda que va hasta el árbol B, y el
   apoyo que no se ve baja despacio: de golpe, la punta del chicote daba un brinco. La cuerda no olvida
   su tensión: el largo de reposo es, en toda la escena, el de la cuerda atada.
4. **colocar el toldo:** las manos levantan la lona doblada, la llevan sobre la cumbrera y la extienden
   (`extender`, la lona sola); y la bajan (`bajar`), con la cuerda que ya la siente.
5. **tensar el toldo** (`tensar_el_toldo`): las cuerdas de los lados toman las esquinas y se acortan
   hasta tirar con LADO_N; los prusiks se corren hasta que sus anillos tiran con ANILLO_N, y las manos
   sueltan.
6. **viento** (`soplar`).

La cuerda simulada fina (la del nudo) va del nodo 0 al chicote; la cumbrera, del árbol B a ese nodo 0,
en tramos que se acortan hacia él, sin contacto consigo misma: es la misma cuerda (una sola varilla).
Los anillos de los prusiks son resortes que solo tiran, del ojal de la esquina al nodo del prusik.

Unidades: d (8 mm), newtons y segundos, con la tierra en z = 0.
"""
from __future__ import annotations

import math
import time
from dataclasses import replace

import numpy as np

from .fisica.calidad import largo, medir
from .fisica.conjunto import (INTERNO, RAYLEIGH_CUERDA, Conjunto, ContactoCuerda, ContactoTela, Corrida, PiezaCuerda,
                              PiezaLona, Suelo, Union, comprobar, correr, separados)
from .fisica.contacto import DHAT, DMIN
from .fisica.materiales import CUERDA_8MM
from .fisica.tela import CELDAS, GROSOR, LADO, Lona, deformable, malla
from .fisica.varilla import Varilla
from .fisica.viento import Campo, Racha
from .libre import TrazadoError
from .practica import CUMBRERA_Z, Arbol, Escena, Practica, _suave, nodo_prusik

FPS = 60
EA = CUERDA_8MM.EA

# El nudo
PEINAR = 30.0                  # N: con lo que la mano tira del chicote
PEINAR_TIEMPOS = (1.5, 0.4, 0.4)   # s: lo que tarda en llegar a esa fuerza, lo que la mantiene y lo que suelta
SOSTIENE = 10.0                # d: la otra mano sostiene el firme a esto del nudo
TENSION = 140.0                # N: la cumbrera tensa
VEL_TENSAR = 8.0               # d/s: la mano que se lleva lo flojo
TENSAR_MAX = 8.0               # s: lo más que tarda
QUIETA = 0.5                   # s: con la tensión ya pareja, lo que espera, con cada vez menos freno
RAYLEIGH_MANO, VISC_MANO = 0.03, 0.01   # s y N·s/d: peinar y tensar van amortiguados, como una mano
K_PUNTA = 1000.0               # N/d: la mano en cada nodo de la punta del firme, y en los de junto al nudo
# El apoyo
BAJA_APOYO = 14.0              # d: lo que baja antes de irse
BAJAR_APOYO = 2.0              # s
COLGAR = 1.0                   # s: lo que se espera a que la cuerda quede quieta
FRENO_COLGAR = 60.0            # 1/s: el aire espeso con que se asienta (no se ve)
H_GRUESA = 4.0                 # d: los tramos de la cumbrera lejos del nodo 0
TRONCO_B = np.array([414.875, 0.0, CUMBRERA_Z])   # la cumbrera, en el tensor del árbol B
# La lona
QUIETO_TOLDO = 0.5             # s: la cumbrera tensa, quieta, antes de que se coloque el toldo
OJAL_Z = 1.2                   # d: el ojal de una esquina de la cumbrera queda esto sobre el eje de la cuerda
ESQUINA_LADO = 240.0           # d: las manos llevan las esquinas de los lados hacia (0, ±240, 140)
ALTO_LADO = 140.0
DOBLADO_Y = 40.0               # d: el toldo doblado espera en la tierra con el doblez en y = esto
ALTO_LLEVAR = 300.0            # d: las manos lo llevan a esta altura, por encima de la cumbrera
TIEMPOS = {"levantar": 3.0, "llevar": 1.5, "extender": 2.5, "posar": 0.5, "bajar": 3.0, "tensar": 2.5, "quieto": 1.5}
K_MANO, MANO_PUNTA, MANO_LADO = 100.0, 60.0, 30.0   # N/d y N: las manos de las puntas del doblez y las de los lados
INTERNO_MANOS, RAYLEIGH_POSAR = 0.020, 0.010   # s: la lona en las manos y la cuerda en que se apoya, con más
                               # amortiguación que en el viento: con menos, al apoyarse alguna parte tiembla
PRUSIK_DIST = 31.25            # d: del ojal de la esquina al prusik, hacia su árbol (25 cm; Gabriel, 29 nov)
K_ANILLO, ANILLO_FLOJO, ANILLO_N = 250.0, 200.0, 30.0   # N/d, d y N
K_OJAL, LADO_N, LADO_FLOJO = 400.0, 26.0, 2.0   # N/d y N: la cuerda de un lado en su ojal, con lo que
                               # termina tirando, y con lo que tira al empezar, colgando con su comba
# Las cuerdas de los lados llegan al poste a 75 cm de la tierra y al árbol C a 70 (Gabriel, 30 nov): con
# la cumbrera que cede, es lo que deja las esquinas a 1,1 m.
POSTE = np.array([0.0, -425.0, 94.0])
ARBOL_C, RADIO_C = np.array([90.0, 470.0, 87.0]), 25.0
CUERDA_12MM = replace(CUERDA_8MM, EA=2.25 * CUERDA_8MM.EA, EI=1.5 ** 4 * CUERDA_8MM.EI,
                      peso_por_d=2.25 * CUERDA_8MM.peso_por_d)   # la del árbol C, en d de 8 mm
# El viento
RUMBO = math.radians(60.0)     # entre el viento y la cumbrera: va del árbol A hacia el B, y de +y a −y
MEDIA = 4.2                    # m/s a 1,9 m
DESDE, SUBIR = 0.1, 1.7        # s
INTENSIDAD = (0.198, 0.154, 0.11)
SEMILLA = 3
VIENTO_DURA = 15.0             # s
# Cinco ráfagas, una o dos para cada plano del viento (tasks/t/practica.md).
RACHAS = (Racha(2.5, 2.6, 2.4, 0.4, 3.0), Racha(5.1, 2.4, 3.2, -0.4, 3.0), Racha(7.8, 2.4, 2.6, 0.2, 3.0),
          Racha(10.9, 2.8, 3.4, -0.2, 3.5), Racha(13.5, 2.6, 2.6, 0.4, 3.0))
# Lo que se acepta
CORRE_LONA = 6.0               # d: lo más que la lona se corre de lado sobre la cumbrera: con más, el
                               # suavizado del render deja ver la cuerda
CAMBIA_NUDO = 0.5              # d: lo más que cambia de forma el nudo con el viento (rms)
LARGO = 0.005                  # lo que cambia el largo de lo simulado en una fase
DE_CERCA = ("peinar", "tensar la cumbrera", "viento")   # las fases en que se mira el nudo: ahí, ni un brinco
DE_LEJOS = ("colocar el toldo", "tensar el toldo")      # y las que se miran de lejos


def viento() -> Campo:
    """El viento de la escena."""
    return Campo(np.array([math.cos(RUMBO), -math.sin(RUMBO), 0.0]), media=MEDIA, desde=DESDE, subir=SUBIR,
                 rachas=RACHAS, intensidad=INTENSIDAD, semilla=SEMILLA)


def graduada(p0, p1, h0: float, h1: float, crece: float = 1.2) -> np.ndarray:
    """Puntos de p0 a p1, en tramos que crecen de h0 a h1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = float(np.linalg.norm(p1 - p0))
    s, h = [0.0], h0
    while s[-1] < L:
        h = min(h * crece, h1)
        s.append(s[-1] + h)
    u = np.array(s) / s[-1]
    return p0 + u[:, None] * (p1 - p0)


def en_el_toldo(m, doblado: bool) -> np.ndarray:
    """Los vértices del toldo en el mundo: en rombo, con la diagonal del ojal 0 al 2 a lo largo de
    x (sobre la cumbrera) y el ojal 1 hacia −y. Doblado, la mitad del ojal 1 va sobre la otra, en
    la tierra, con el doblez en y = DOBLADO_Y."""
    c = LADO / 2
    u, v = m.P[:, 0] - c, m.P[:, 1] - c
    x, y = (u + v) / math.sqrt(2), (v - u) / math.sqrt(2)
    z = np.full(len(x), CUMBRERA_Z + OJAL_Z)
    if doblado:
        arriba = y < -1e-9
        y = np.abs(y) + DOBLADO_Y
        z = np.where(arriba, 3 * GROSOR, GROSOR)
    return np.column_stack([x, y, z])


def ancla_del_arbol_c() -> np.ndarray:
    """Donde la cuerda del lado +y llega a la corteza del árbol C, del lado de la esquina."""
    d = np.array([0.0, ESQUINA_LADO]) - ARBOL_C[:2]
    return np.array([*(ARBOL_C[:2] + d / np.linalg.norm(d) * (RADIO_C + 0.6)), ARBOL_C[2]])


def _primer_cruce(esc: Escena, x) -> float:
    """El largo de la cuerda hasta donde el firme entra al nudo: su primer cruce en el plano del apoyo."""
    from .cruces import encontrar_cruces
    h = float(np.mean(np.linalg.norm(np.diff(x, axis=0), axis=1)))
    cruces = encontrar_cruces(esc.local(x), h)
    if not cruces:
        raise TrazadoError("la cuerda que llega al toldo no tiene nudo")
    return min(min(c.sa, c.sb) for c in cruces)


def alinear(P, Q):
    """El giro R y la traslación t que llevan los puntos P a los Q lo mejor que se puede."""
    cp, cq = P.mean(axis=0), Q.mean(axis=0)
    U, _, Vt = np.linalg.svd((P - cp).T @ (Q - cq))
    D = np.diag([1.0, 1.0, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return R, cq - R @ cp


class Toldo:
    """La escena, desde el nudo atado `x` (los nodos de la cuerda, en el mundo). Guarda cada cuadro de la
    cuerda fina (`X`; el primero es `x`), de la lona (`lonas`) y de las demás cuerdas (`cuerdas`: desde qué
    cuadro y sus puntos), las fases (en cuadros de `X`), las fallas y las medidas."""

    def __init__(self, esc: Escena, x, celdas: int = CELDAS, aviso=print):
        self.esc, self.aviso = esc, aviso
        x = np.asarray(x, float)
        self.N = len(x)
        self.l0 = np.linalg.norm(np.diff(x, axis=0), axis=1)     # el largo de reposo de toda la escena
        self.h = float(self.l0.mean())
        self.entra = _primer_cruce(esc, x)                       # dónde empieza el nudo
        self.atado = x
        self.X, self.lonas = [x], [None]
        self.cuerdas: dict = {}
        self.fases, self.fallas, self.medidas = {}, [], {}
        self.m = malla(celdas=celdas)
        self.ojales = [o[0] for o in self.m.ojales()]
        self.apoyo = True
        # La cuerda fina sola, para peinar y tensar.
        self.g = 0                                                # los nodos de la cumbrera, antes de ella
        self.cuerda = PiezaCuerda(Varilla(self.l0, CUERDA_8MM), rayleigh=RAYLEIGH_MANO)
        self.c = Conjunto([(self.cuerda, x)], visc=VISC_MANO)
        self.c.contactos = [self._contacto()]
        self.mano = [Union(i, -1, k=K_PUNTA, tira=False, ancla=x[i].copy()) for i in range(3)]
        self.c.uniones = list(self.mano)
        self.lona = None
        self.lados: dict = {}

    # --- Lo que se guarda ---
    @property
    def fina(self) -> slice:
        """Los nodos de la cuerda fina en el conjunto."""
        return slice(self.g, self.g + self.N)

    def _contacto(self):
        sol = Arbol(apoyo=self.apoyo).mallas_motor(DMIN + DHAT / 2 - 0.5)
        return ContactoCuerda(self.c.x, np.arange(self.g, self.g + self.N), solidos=sol)

    def _cuadro(self, x) -> None:
        """Suma un cuadro: los nodos del conjunto en x."""
        self.X.append(x[self.fina].copy())
        if self.g:
            self._guardar("cumbrera", x[self.g::-1])
        if self.lona is not None and self.lona in self.c.piezas:
            self.lonas.append(x[self.lona.nodos].astype(np.float32))
        else:
            self.lonas.append(self.lonas[-1])
        for nombre, (pieza, _) in self.lados.items():
            self._guardar(nombre, x[pieza.nodos])

    def _guardar(self, nombre: str, P) -> None:
        desde, pos = self.cuerdas.setdefault(nombre, (len(self.X) - 1, []))
        pos.append(P.astype(np.float32))

    def _correr(self, nombre: str, segundos: float, antes=None, fuerzas=None, parar=None, contactos=None) -> Corrida:
        """Corre el conjunto y suma sus cuadros a la escena, comprobados. Con un nombre que ya está, la
        fase sigue."""
        t0, c = time.time(), self.c
        c.newton = c.partidos = c.sin_converger = 0
        tension = []

        def registro(_):
            tension.append(self.tension_nudo())
        r = correr(c, segundos, antes, registro, fuerzas=fuerzas, parar=parar)
        f0 = len(self.X) - 1
        for x in r.X[1:]:
            self._cuadro(x)
        for f in comprobar(r, c.contactos if contactos is None else contactos):
            i = int(f.split(":")[0].split()[-1])
            self.fallas.append(f"{nombre}: cuadro {f0 + i}:{f.split(':', 1)[1]}")
        self._fase(nombre, f0)
        n = len(r.X) - 1
        self.medidas.setdefault(nombre, []).append(
            {"cuadros": n, "newton": round(c.newton / max(1, 2 * n), 2), "partidos": c.partidos,
             "sin_converger": c.sin_converger, "tension": [round(min(tension), 1), round(max(tension), 1)],
             "segundos": round(time.time() - t0, 1)})
        m = self.medidas[nombre][-1]
        self.aviso(f"  {nombre}: {n} cuadros en {m['segundos']:.0f} s, {m['newton']} iteraciones por subpaso, "
                   f"{m['partidos']} partidos, al nudo le llegan de {m['tension'][0]} a {m['tension'][1]} N")
        return r

    def _fase(self, nombre: str, desde: int) -> None:
        self.fases[nombre] = (self.fases.get(nombre, (desde,))[0], len(self.X) - 1)

    def tension(self) -> float:
        """La tensión (N) del firme, del nodo 0 a 20 d más adelante: la de la cumbrera bajo la lona."""
        return float(np.mean(self.cuerda.tension(self.c.x)[self.g:self.g + 100]))

    def tension_nudo(self) -> float:
        """La del firme junto al nudo, entre el prusik y su entrada: la que aguanta el nudo."""
        b = self.g + int(self.entra / self.h)
        return float(np.mean(self.cuerda.tension(self.c.x)[b - 20:b - 2]))

    def cerca(self) -> slice:
        """Los nodos que se ven de cerca: del prusik al chicote."""
        return slice(self.nodo_prusik, self.N)

    # --- El nudo ---
    def peinar(self) -> None:
        c, x = self.c, self.c.x
        a = int(round((self.entra - SOSTIENE) / self.h))
        self.sostiene = [Union(i, -1, k=K_PUNTA, tira=False, ancla=x[i].copy()) for i in range(a - 5, a + 5)]
        c.uniones = [*self.mano, *self.sostiene]
        sube, queda, suelta = PEINAR_TIEMPOS
        t0, chicote = c.t, np.arange(self.N - 3, self.N)

        def fuerzas(t):
            F = np.zeros((self.N, 3))
            u = _suave((t - t0) / sube) * (1 - _suave((t - t0 - sube - queda) / suelta))
            F[chicote] = -PEINAR * u / 3 * self.esc.firme
            return F
        self._correr("peinar", sum(PEINAR_TIEMPOS), fuerzas=fuerzas)

    def tensar(self) -> None:
        c, t0 = self.c, self.c.t
        base = [u.ancla.copy() for u in self.mano]
        estado = {"corre": 0.0, "pareja": 0}

        def antes(t, dt):
            # La mano de junto al nudo suelta de a poco.
            for u in self.sostiene:
                u.k = K_PUNTA * 10.0 ** (-6.0 * (t - t0) / 0.3)
                u.activa = t - t0 < 0.3
            falta = float(np.clip((TENSION - self.tension()) / 25.0, 0.0, 1.0))
            estado["corre"] += VEL_TENSAR * _suave((t - t0) / 0.5) * falta * dt
            for u, b in zip(self.mano, base):
                u.ancla = b + estado["corre"] * self.esc.firme
            # Tensa, el firme llega a su comba con el freno que se va: con el de la mano, no llega a tiempo.
            u = min(1.0, estado["pareja"] / (QUIETA * FPS))
            c.visc = np.maximum(VISC_MANO * 10.0 ** (-4.0 * u), FRENO_COLGAR * c.masa)

        def parar(_):
            estado["pareja"] = estado["pareja"] + 1 if self.tension() > 0.99 * TENSION else 0
            return estado["pareja"] >= 2 * QUIETA * FPS
        self._correr("tensar la cumbrera", TENSAR_MAX, antes, parar=parar)
        c.uniones = list(self.mano)
        if estado["pareja"] < 2 * QUIETA * FPS:
            self.fallas.append(f"tensar la cumbrera: llega a {self.tension():.0f} N; la cumbrera lleva {TENSION:.0f}")
        a, b = largo(self.atado), largo(self.X[-1])
        self.medidas["tensar la cumbrera"][-1]["estira"] = round(b / a - 1, 5)

    # --- El apoyo ---
    def poner_la_cumbrera(self) -> None:
        """La cuerda que va del nodo 0 al árbol B entra al conjunto, con la tensión del firme y la comba de
        su peso. Desde acá la cuerda es una sola varilla, de B al chicote."""
        x, v, T = self.c.x, self.c.v, self.tension()
        P = graduada(x[0], TRONCO_B, 0.2, H_GRUESA)
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        P[:, 2] -= CUERDA_8MM.peso_por_d * s * (s[-1] - s) / (2 * T)
        P = P[::-1]                                               # de B al nodo 0
        l = np.linalg.norm(np.diff(P, axis=0), axis=1) / (1 + T / EA)
        self.g = len(P) - 1
        self.cuerda = PiezaCuerda(Varilla(np.concatenate([l, self.l0]), CUERDA_8MM))
        self.c = Conjunto([(self.cuerda, np.vstack([P[:-1], x]))], fijos=[0])
        self.c.v[self.fina] = v
        self.c.contactos = [self._contacto()]
        for u in self.mano:
            u.i += self.g
        self.c.uniones = list(self.mano)

    def quitar_apoyo(self) -> None:
        self.poner_la_cumbrera()
        c, t0 = self.c, self.c.t
        con = c.contactos[0]
        V = con.solido(1).copy()
        self.apoyo = False
        sin = self._contacto()
        c.visc = FRENO_COLGAR * c.masa

        def antes(t, dt):
            u = (t - t0) / BAJAR_APOYO
            con.mover(1, V - [0.0, 0.0, BAJA_APOYO * _suave(u)])
            for m in self.mano:                                   # la mano suelta la cumbrera de a poco
                m.k = K_PUNTA * 10.0 ** (-6.0 * u)
                m.activa = u < 1.0
        self._correr("quitar el apoyo", BAJAR_APOYO, antes, contactos=[sin])
        c.uniones, c.contactos = [], [sin]
        self._correr("quitar el apoyo", COLGAR)
        self.nodo_prusik = nodo_prusik(self.X[-1])
        self._quieto("quitar el apoyo", QUIETO_TOLDO)
        c.visc = 0.0
        c.parar()

    def _quieto(self, nombre: str, segundos: float) -> None:
        """La cuerda quieta, unos cuadros más."""
        f0 = len(self.X) - 1
        for _ in range(int(round(segundos * FPS))):
            self._cuadro(self.c.x)
        self._fase(nombre, f0)

    # --- La lona ---
    def doblar(self) -> np.ndarray:
        """La lona doblada en la tierra, asentada (1 s que no se ve). Da sus vértices."""
        X0 = en_el_toldo(self.m, doblado=True)
        arriba = X0[:, 2] > 2 * GROSOR
        self.lona = PiezaLona(Lona(self.m, pliegue=((0.0, 0.0), (LADO, LADO))), interno=INTERNO_MANOS)
        self.sola = Conjunto([(self.lona, X0)], suelos=[Suelo(np.flatnonzero(~arriba), GROSOR),
                                                        Suelo(np.flatnonzero(arriba), 3 * GROSOR)])
        for freno in (2000.0, 500.0, 100.0, 40.0):
            self.sola.visc = freno * self.sola.masa
            correr(self.sola, 0.25)
        self.sola.parar()
        self.sola.visc = 0.0
        x = self.sola.x.astype(np.float32)
        self.lonas = [x if l is None else l for l in self.lonas]
        return x

    def _mano(self, k: int, p0):
        """Dónde tiene la mano la esquina k (que estaba en p0) al levantar, llevar y extender la lona."""
        T = TIEMPOS
        t1, t2 = T["levantar"], T["levantar"] + T["llevar"]

        def meta(t):
            p = p0 + _suave(t / t1) * np.array([0.0, 0.0, ALTO_LLEVAR - p0[2]])
            p = p + _suave((t - t1) / T["llevar"]) * np.array([0.0, -DOBLADO_Y, 0.0])
            if k == 1:
                # La mitad del ojal 1 pasa sobre el doblez, en un arco, hacia −y.
                a = math.pi * _suave((t - t2) / T["extender"])
                p = np.array([p[0], p[1] * math.cos(a), p[2] + 0.5 * p[1] * math.sin(a)])
            return p
        return meta

    def extender(self) -> None:
        """Las manos levantan la lona doblada por las puntas del doblez y por la punta del triángulo, la
        llevan sobre la cumbrera y la extienden. La cuerda, que todavía no la toca, está quieta."""
        t_0 = time.time()
        c = self.sola
        c.t = 0.0
        metas = {k: self._mano(k, c.x[self.ojales[k]].copy()) for k in range(4)}
        self.manos = {k: Union(self.ojales[k], -1, k=K_MANO, tira=False, ancla=metas[k](0.0),
                               maximo=MANO_PUNTA if k in (0, 2) else MANO_LADO) for k in range(4)}
        c.uniones = list(self.manos.values())

        def antes(t, dt):
            for k, u in self.manos.items():
                u.ancla = metas[k](t)
        dura = sum(TIEMPOS[k] for k in ("levantar", "llevar", "extender", "posar"))
        r = correr(c, dura, antes)
        f0 = len(self.X) - 1
        for x in r.X[1:]:
            self._cuadro(self.c.x)
            self.lonas[-1] = x.astype(np.float32)
        self._fase("colocar el toldo", f0)
        self.medidas["colocar el toldo"] = [{"cuadros": len(r.X) - 1, "newton": round(c.newton / (2 * len(r.X)), 2),
                                             "partidos": c.partidos, "segundos": round(time.time() - t_0, 1)}]
        self.aviso(f"  extender el toldo: {len(r.X) - 1} cuadros en {time.time() - t_0:.0f} s, "
                   f"{c.newton / (2 * len(r.X)):.1f} iteraciones por subpaso")

    def _punto_cumbrera(self, x) -> np.ndarray:
        """El punto de la cumbrera a la altura x."""
        P = self.c.x[:self.g + self.nodo_prusik + 400]
        P = P[np.argsort(P[:, 0])]
        return np.array([x, np.interp(x, P[:, 0], P[:, 1]), np.interp(x, P[:, 0], P[:, 2])])

    def bajar(self) -> None:
        """Las manos bajan la lona sobre la cumbrera, con la cuerda que ya la siente: las puntas del doblez,
        cada una a PRUSIK_DIST de su prusik, y las esquinas de los lados, hacia (0, ±ESQUINA_LADO, ALTO_LADO)."""
        c = self.c
        self.cuerda.rayleigh = RAYLEIGH_POSAR
        base = c.agregar(self.lona, self.sola.x, self.sola.v).start
        for u in self.manos.values():
            u.i += base
        # Los anillos de los prusiks, flojos hasta que las esquinas bajan: el de A, en la cuerda fina, y el
        # de B, en la cumbrera.
        a = self.g + self.nodo_prusik + int(round(PRUSIK_DIST / self.h))
        x2 = float(en_el_toldo(self.m, False)[self.ojales[2], 0]) + PRUSIK_DIST
        b = int(np.argmin(np.abs(c.x[:self.g + 1, 0] - x2)))
        self.anillos = {0: Union(base + self.ojales[0], a, k=K_ANILLO, L=ANILLO_FLOJO),
                        2: Union(base + self.ojales[2], b, k=K_ANILLO, L=ANILLO_FLOJO)}
        c.uniones = [*self.manos.values(), *self.anillos.values()]
        # La lona toca la cumbrera donde está sobre ella, y un poco más allá.
        cerca = np.flatnonzero(np.abs(c.x[:self.g + self.nodo_prusik + 100, 0]) < LADO / math.sqrt(2) + 10.0)
        self.contacto_lona = ContactoTela(c.x, separados(c.x, cerca), np.arange(base, base + self.lona.N), self.m.idx)
        c.contactos = [c.contactos[0], self.contacto_lona]
        t0, de = c.t, {k: u.ancla.copy() for k, u in self.manos.items()}

        def antes(t, dt):
            u = _suave((t - t0) / TIEMPOS["bajar"])
            for k, mano in self.manos.items():
                if k in (0, 2):
                    n = self.anillos[k].j
                    hacia = 1.0 if k == 0 else -1.0
                    a = self._punto_cumbrera(c.x[n, 0] + hacia * PRUSIK_DIST) + [0.0, 0.0, OJAL_Z]
                else:
                    a = np.array([0.0, -ESQUINA_LADO if k == 1 else ESQUINA_LADO, ALTO_LADO])
                mano.ancla = de[k] + u * (a - de[k])
        self._correr("colocar el toldo", TIEMPOS["bajar"], antes)
        for u in self.anillos.values():                           # las esquinas están en su lugar
            u.L = float(np.linalg.norm(c.x[u.i] - c.x[u.j]))

    def _lado(self, nombre: str, k: int, ancla, material, grosor: float) -> None:
        """La cuerda de un lado, del ojal k a su ancla."""
        c = self.c
        P = graduada(c.x[self.lona.nodos][self.ojales[k]], ancla, 2.0, 12.0)
        s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        P[:, 2] -= material.peso_por_d * s * (s[-1] - s) / (2 * LADO_FLOJO)
        l = np.linalg.norm(np.diff(P, axis=0), axis=1) / (1 + LADO_FLOJO / material.EA)
        pieza = PiezaCuerda(Varilla(l, material), grosor=grosor)
        s = c.agregar(pieza, P)
        u = Union(self.lona.desde + self.ojales[k], s.start, k=K_OJAL, tira=False)
        c.fijos.append(s.stop - 1)
        c.uniones.append(u)
        self.lados[nombre] = (pieza, u)

    def tensar_el_toldo(self) -> None:
        c = self.c
        self._lado("lado-poste", 1, POSTE, CUERDA_8MM, 1.0)
        self._lado("lado-arbol", 3, ancla_del_arbol_c(), CUERDA_12MM, 1.5)
        t0, dura = c.t, TIEMPOS["tensar"]
        maximo = {k: u.maximo for k, u in self.manos.items()}

        def antes(t, dt):
            u = t - t0
            suelta = _suave((u - 0.3) / (0.6 * dura))
            for k, mano in self.manos.items():
                mano.maximo = max(1e-3, maximo[k] * (1 - suelta))
                mano.activa = suelta < 1.0
            jala = _suave(u / (0.5 * dura))
            for pieza, un in self.lados.values():
                r = float(np.clip(1 - un.fuerza(c.x) / LADO_N, -1, 1)) * jala
                pieza.reposo(pieza.varilla.l * (1 - 0.10 * r * dt))
            for un in self.anillos.values():
                un.L -= 5.0 * float(np.clip(1 - un.fuerza(c.x) / ANILLO_N, -1, 1)) * jala * dt
        self._correr("tensar el toldo", dura, antes)
        c.uniones = [u for u in c.uniones if u not in self.manos.values()]
        self.lona.interno, self.cuerda.rayleigh = INTERNO, RAYLEIGH_CUERDA
        self._correr("tensar el toldo", TIEMPOS["quieto"])
        x = c.x[self.lona.nodos]
        self.medidas["esquinas"] = {f"ojal-{k}": [round(float(v), 1) for v in x[self.ojales[k]]] for k in range(4)}
        self.medidas["tiran"] = {n: round(u.fuerza(c.x), 1) for n, (_, u) in self.lados.items()} | {
            f"anillo-{k}": round(u.fuerza(c.x), 1) for k, u in self.anillos.items()}

    def soplar(self, segundos: float = VIENTO_DURA) -> None:
        c = self.c
        c.t, c.aire = 0.0, viento()
        tiran: dict = {n: [] for n in self.lados}

        def antes(t, dt):
            for n, (_, u) in self.lados.items():
                tiran[n].append(u.fuerza(c.x))
        self._correr("viento", segundos, antes)
        self.medidas["viento"][-1]["lados"] = {n: [round(min(f), 1), round(max(f), 1)] for n, f in tiran.items()}

    # --- Lo que se comprueba ---
    def comprobar(self) -> None:
        """Las fallas y las medidas de la escena entera: la calidad de la cuerda y de la lona, el largo, el
        nudo y lo que se corre la lona."""
        med = self.medidas
        calidad = {}
        for nombre, (a, b) in self.fases.items():
            X = np.array(self.X[a:b + 1])
            q = {"cuerda": medir(X, FPS)}
            if nombre in (*DE_LEJOS, "viento"):
                q["lona"] = medir(np.array(self.lonas[a:b + 1], float), FPS)
            if nombre in DE_CERCA:
                q["cerca"] = medir(X[:, self.cerca()], FPS)
                if q["cerca"]["brincos"]:
                    self.fallas.append(f"{nombre}: {q['cerca']['brincos']} brincos en lo que se ve de cerca "
                                       f"({q['cerca']['aceleracion']['max']} d/s²)")
            for cual in ("cuerda", "lona"):
                for que in ("picos", "temblores"):
                    if cual in q and q[cual][que]:
                        self.fallas.append(f"{nombre}: {q[cual][que]} {que} en la {cual}")
            calidad[nombre] = {k: {"brincos": m["brincos"], "picos": m["picos"], "temblores": m["temblores"],
                                   "aceleracion": m["aceleracion"]["max"]} for k, m in q.items()}
            # El largo de lo simulado: el de reposo no cambia en toda la escena, y lo que se estira con su
            # tensión, poco.
            L = np.array([largo(x) for x in X])
            calidad[nombre]["largo"] = [round(float(L.min() / L[0] - 1), 5), round(float(L.max() / L[0] - 1), 5)]
            if max(L.max() / L[0] - 1, 1 - L.min() / L[0]) > LARGO:
                self.fallas.append(f"{nombre}: el largo de la cuerda cambia de {L.min() / L[0]:.4f} a {L.max() / L[0]:.4f}; "
                                   f"el máximo es ±{100 * LARGO} %")
        med["calidad"] = calidad
        if not np.array_equal(self.cuerda.varilla.l[self.g:], self.l0):
            self.fallas.append("el largo de reposo de la cuerda cambió")
        if "viento" in self.fases:
            a, b = self.fases["viento"]
            # El nudo: lo que se mueve entero y lo que cambia de forma, en su propio marco.
            cuerpo = np.r_[int(self.entra / self.h) + 30:int(self.entra / self.h) + 135, self.N - 150:self.N - 40]
            ref = self.X[a][cuerpo]
            cambia, centro = [], []
            for i in range(a, b + 1, 3):
                P = self.X[i][cuerpo]
                R, t = alinear(P, ref)
                cambia.append(float(np.sqrt(np.mean(np.sum((P @ R.T + t - ref) ** 2, axis=1)))))
                centro.append(P.mean(axis=0))
            med["nudo"] = {"se mueve": [round(float(v), 2) for v in np.ptp(centro, axis=0)], "cambia": round(max(cambia), 3)}
            if max(cambia) > CAMBIA_NUDO:
                self.fallas.append(f"viento: el nudo cambia de forma {max(cambia):.2f} d; el máximo es {CAMBIA_NUDO}")
            # La lona: lo que la fila del doblez se corre de lado respecto de la cumbrera (sin las dos puntas).
            fila = np.array([self.m.vertice(i, i) for i in range(2, self.m.n - 2)])
            desde, cumbrera = self.cuerdas["cumbrera"]
            corre = 0.0
            for i in range(a, b + 1):
                C = np.vstack([self.X[i][:self.nodo_prusik + 300:10], cumbrera[i - desde]])
                C, d = C[np.argsort(C[:, 0])], self.lonas[i][fila]
                corre = max(corre, float(np.abs(d[:, 1] - np.interp(d[:, 0], C[:, 0], C[:, 1])).max()))
            med["lona"] = {"corre": round(corre, 2)}
            if corre > CORRE_LONA:
                self.fallas.append(f"viento: la lona se corre {corre:.1f} d sobre la cumbrera; el máximo es {CORRE_LONA}")
        med["cuadros"], med["nodos"] = len(self.X), self.N


def hacer(esc: Escena, x, celdas: int = CELDAS, viento_dura: float = VIENTO_DURA, aviso=print) -> Toldo:
    """La escena entera, desde el nudo atado `x`."""
    s = Toldo(esc, x, celdas, aviso)
    s.peinar()
    s.tensar()
    s.quitar_apoyo()
    s.doblar()
    s.extender()
    s.bajar()
    s.tensar_el_toldo()
    s.soplar(viento_dura)
    s.comprobar()
    return s


def practica(esc: Escena, X, fases, fallas, medidas, s: Toldo) -> Practica:
    """La escena de «En la práctica»: lo atado (`X`, con sus fases, fallas y medidas) y, desde su último
    cuadro, el toldo."""
    f0 = len(X) - 1
    X = list(X) + s.X[1:]
    fases = dict(fases) | {n: (f0 + a, f0 + b) for n, (a, b) in s.fases.items()}
    lonas = [s.lonas[0]] * (f0 + 1) + s.lonas[1:]
    cuerdas = {n: {"desde": f0 + desde, "pos": np.array(pos, np.float32)} for n, (desde, pos) in s.cuerdas.items()}
    return Practica(X, fases, [*fallas, *s.fallas], dict(medidas) | s.medidas, Arbol(apoyo=False),
                    {"toldo": deformable(s.m, lonas)}, s.nodo_prusik, np.asarray(esc.firme, float), cuerdas,
                    {"a": s.nodo_prusik + int(round(PRUSIK_DIST / s.h)), "b": s.g - s.anillos[2].j})
