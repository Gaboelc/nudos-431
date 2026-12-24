"""«En la práctica» del amarre redondo: el asta de dos palos, que se ata acostada y se para, con sus vientos, y la bandera
que sube (`asta-de-dos-palos`).

En el asta (`lugares.asta`), los dos palos se unen con dos copias del amarre redondo, tres vientos salen del palo de
arriba a sus estacas y la bandera cuelga de su driza. Lo que se ve (los planos aprobados, `tasks/t/planos-33.md`):
1. **Los pasos** («paso 1» a «paso 7»; el 7 lleva el apretar), en el amarre de abajo, con los palos acostados en el
   pasto (`ACUESTA`), como en la ficha. Los tres vientos ya van atados al palo de arriba, sueltos en el pasto
   (Gabriel, 21 dic: «A, atados arriba»).
2. **El otro amarre,** el de arriba, con los mismos cuadros, en cámara rápida.
3. **Parar el asta:** se levanta sobre su pie, gira sobre sí misma hasta quedar como en el lugar y entra en su hoyo. Los
   vientos cuelgan y se arrastran (`Arrastrada`). Ya parada, cada uno va a su estaca (`RECOGE`), se ata con el tensor
   ajustable en cámara rápida (`ATA`) y se tensa (`TENSA`) hasta quedar como en el lugar.
4. **Izar:** la bandera sube con su driza, que corre por la roldana. Empieza a la altura en que la otra punta de la driza
   todavía queda en la mano: nunca toca el suelo (Gabriel, 21 dic). La driza y la bandera aparecen con esta fase, en el
   corte: antes no están.
5. **El viento:** mueve el asta un poco, con todo lo que lleva; los vientos vibran, con el motor, y la bandera gira. La
   tela de la bandera no cambia de forma: es la quieta del lugar.

La cuerda del amarre de abajo va en `X`; la del otro, los vientos y la driza, en `cuerdas`; los palos, la bandera y lo
demás, en `movimientos`. `datos["sigue"]` lleva la cámara de las tomas que siguen a los amarres mientras el asta no está
parada, y `datos["estilos"]`, el de cada cuerda.
"""
from __future__ import annotations

import math

import numpy as np

from . import puesto as P
from .pieza import Escena33
from .tripode import _aplicar, _matriz, _rodrigues, al_suelo, suelo_de_la_ficha

ESCENA = "asta-de-dos-palos"
Z = np.array([0.0, 0.0, 1.0])
ACUESTA = -60.0         # grados desde x: hacia dónde está acostada el asta, entre dos estacas y lejos de las tomas de pie
OTRO = 8.0              # s: el otro amarre (la escena lo pasa además a 4 veces)
QUIETO = 0.3            # s: entre una cosa y otra
LEVANTA = 2.4           # s: el asta, de acostada a parada sobre la orilla de su hoyo
METE = 0.5              # s: y entra en él
RECOGE = 1.4            # s: una mano toma la punta de un viento y la lleva a su estaca, hasta media vuelta al asta
ATA = 2.0               # s: el tensor ajustable de cada viento, en cámara rápida
TURNO = 0.6             # s: cada viento empieza esto después del anterior
TENSA = 0.8             # s: y se tensa
FLOJO = 14.0            # d: lo que cuelga un viento atado y sin tensar
IZA = 3.6               # s: la bandera sube
VIENTO_S = 15.0         # s
LEJOS = -3000.0         # d: dónde espera la bandera hasta que sube (fuera de todo cuadro)
MANO = 190.0            # d: hasta dónde alcanza la mano la otra punta de la driza (1,5 m)
LIBRE_SUELO = 20.0      # d: lo menos que queda la bandera sobre la tierra, aunque cayera derecha
ESTELA = {1: 5.0, 2: -150.0, 3: -125.0}   # grados desde x: cómo quedan los vientos en el pasto, sin cruzarse
ROCE = 0.6              # el de la cuerda con el pasto
H_SUELTA = 3.0          # d: entre nodo y nodo de la cuerda suelta, para calcularla
H_VIENTO = 0.3          # d: cada cuánto lleva un nodo la cuerda de un viento. Con 0,4, la media llave apretada marcaba esquinas de 29° (23 dic)
H_DRIZA = 0.25          # d: y de la driza, que lleva las copias de dos nudos y dobla más cerrado en ellas
H_LINEA = 3.0           # d: la línea de cada viento en el motor
SALE_DEL_NUDO = 25.0    # d: lo que tarda la cuerda suelta en pasar de la dirección con que sale del nudo a la que cuelga
RADIO_SALIDA = 3.0      # d: con lo que dobla un viento al salir de su nudo
MUEVE = 0.8             # d: lo que se corre la punta del asta con el viento medio; con el doble de viento, cuatro veces
LATE = 1.2              # Hz: el vaivén del asta
AMORTIGUA = 0.15
ALTO_PUNTA = 625.0      # d: la punta del asta
SE_IZAN = ("destorcedor", "destorcedor-abajo", "bandera", "ojal-bandera-arriba", "ojal-bandera-abajo")
GIRAN = ("bandera", "ojal-bandera-arriba", "ojal-bandera-abajo")
DEL_ASTA = ("asta-abajo", "asta-arriba", "cancamo", "roldana", "cornamusa")
# Las tomas que siguen a los amarres mientras el asta está acostada: qué sigue (el de abajo o los dos), de dónde mira
# (grados desde x), su altura en grados y a qué distancia. Desde arriba y con la x de la ficha hacia la derecha, para que
# el amarre se vea como en ella; al pararse el asta pasan a la toma aprobada.
SIGUE = {"amarre": (0, ACUESTA - 90.0, 52.0, 56.0), "amarre-cerca": (0, ACUESTA - 90.0, 52.0, 42.0),
         "amarres": (None, 58.6, 35.0, 211.0)}
INCLINA_DESDE = 3.0     # d: del eje del palo a donde el firme de la media llave empieza a bajar hacia su estaca
INCLINA_R = 4.0         # d: y el radio con que dobla: termina antes del primer cote
TENSOR_R = 10.0         # d: el radio con que el tensor de cada viento dobla hacia su línea, desde la cara de la estaca
COTES = 12.0            # d: lo que ocupan los dos cotes en el firme, desde donde termina la copia
CHICOTE_LIBRE = 1.5     # d: lo que sigue derecho el chicote de un viento al salir de los cotes, antes de colgar
CHICOTE_DOBLA = 1.5     # d: y el radio con que dobla hacia abajo


def _q(s: float) -> int:
    return int(round(s * P.FPS))


def _u(v) -> np.ndarray:
    return np.asarray(v, float) / np.linalg.norm(v)


def _hacia(grados: float) -> np.ndarray:
    return np.array([math.cos(math.radians(grados)), math.sin(math.radians(grados)), 0.0])


def en_n(C, n: int) -> np.ndarray:
    """La curva C en n puntos parejos, de punta a punta."""
    C = np.asarray(C, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    q = np.linspace(0.0, s[-1], n)
    return np.column_stack([np.interp(q, s, C[:, k]) for k in range(3)])


def postura(s: float, mete: float, alto: float, entierra: float) -> np.ndarray:
    """La matriz del asta sobre su lugar: s = 0, acostada hacia `ACUESTA`, con su eje a `alto` de la tierra y su pie en
    la orilla del hoyo; s = 1, parada ahí; y con `mete` = 1, dentro del hoyo: la identidad. Mientras se levanta gira
    sobre sí misma, para que acostada mire hacia arriba el lado de la cara de la ficha (−x)."""
    D = _hacia(ACUESTA)
    ang = (1.0 - s) * math.pi / 2
    R = _rodrigues(np.cross(Z, D), ang) @ _rodrigues(Z, math.radians(ACUESTA) * (1.0 - s))
    pie = np.array([0.0, 0.0, -entierra])
    return _matriz(R, (alto * math.sin(ang) - mete * entierra) * Z - R @ pie)


class Arrastrada:
    """Una cuerda suelta, con una punta que sube con el asta y el resto acostado en el pasto, sin inercia: lo que cuelga
    es una catenaria que llega acostada a la tierra; lo demás no se mueve mientras el roce lo aguanta, y si no, sigue a
    lo que tira de él."""

    def __init__(self, en, grados: float, largo: float):
        self.n = int(round(largo / H_SUELTA)) + 1
        self.s = np.arange(self.n) * H_SUELTA
        d, lado = _hacia(grados)[:2], _hacia(grados + 90.0)[:2]
        # Una onda suave: una cuerda en el pasto no queda como una regla.
        self.g = np.asarray(en, float)[:2] + self.s[:, None] * d + (6.0 * np.sin(self.s / 45.0))[:, None] * lado

    def _alcanza(self, z: float, s: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """El parámetro de la catenaria de largo s que sube z desde la tierra, y lo que avanza."""
        a = np.maximum((s * s - z * z) / (2 * z), 1e-6)
        return a, a * np.arcsinh(s / a)

    def cuadro(self, p) -> np.ndarray:
        """La cuerda con su punta en p."""
        p = np.asarray(p, float)
        z = max(float(p[2]) - P.SUELO, 0.5)
        k0 = int(np.searchsorted(self.s, z, side="right"))
        if k0 >= self.n - 1:
            raise ValueError(f"la cuerda suelta mide {self.s[-1]:.0f} d y su punta está a {z:.0f} d del suelo")
        s = self.s[k0:]
        a, x = self._alcanza(z, s)
        d = np.linalg.norm(self.g[k0:] - p[:2], axis=1)
        aguanta = a <= ROCE * (self.s[-1] - s)
        ultimo = max(int(np.count_nonzero(aguanta)) - 1, 0)
        llega = np.flatnonzero(x[:ultimo + 1] >= d[:ultimo + 1])
        if len(llega):
            i = int(llega[0])
            if i == 0:
                toca = s[0]
            else:                                   # entre dos nodos, para que no vaya a saltos
                f0, f1 = x[i - 1] - d[i - 1], x[i] - d[i]
                toca = s[i - 1] + H_SUELTA * float(-f0 / (f1 - f0))
        else:
            # El roce no la aguanta: se arrastra hasta donde sí.
            i = k0 + ultimo
            toca = self.s[i]
            v = self.g[i] - p[:2]
            self.g[i] = p[:2] + v / max(np.linalg.norm(v), 1e-9) * x[ultimo]
            for j in range(i + 1, self.n):
                v = self.g[j] - self.g[j - 1]
                largo = float(np.linalg.norm(v))
                if largo <= H_SUELTA:
                    break
                self.g[j] = self.g[j - 1] + v / largo * H_SUELTA
        c = np.array([np.interp(toca, self.s, self.g[:, k]) for k in range(2)])
        a, _ = self._alcanza(z, np.array([toca]))
        cuelga = self.s < toca
        sigma = toca - self.s[cuelga]
        avanza = np.arcsinh(sigma / a[0]) / max(float(np.arcsinh(toca / a[0])), 1e-9)
        self.g[cuelga] = c + avanza[:, None] * (p[:2] - c)
        alto = a[0] * (np.sqrt(1.0 + (sigma / a[0]) ** 2) - 1.0)
        out = np.column_stack([self.g, np.full(self.n, P.SUELO)])
        out[cuelga, 2] += alto * (z / max(float(a[0] * (math.sqrt(1.0 + (toca / a[0]) ** 2) - 1.0)), 1e-9))
        out[0] = p
        return out


def sobre_la_tierra(Q) -> np.ndarray:
    """La cuerda Q sin pasar bajo la tierra: el nudo de un viento que queda debajo del palo acostado se aplasta."""
    Q = np.array(Q, float)
    Q[:, 2] = np.maximum(Q[:, 2], P.SUELO)
    return Q


def desde_el_nudo(Q, p, w) -> np.ndarray:
    """La cuerda suelta Q, que empieza en p, saliendo del nudo con la dirección w: el doblez se reparte en sus primeros
    `SALE_DEL_NUDO` d, sin bajar de la tierra."""
    Q = np.asarray(Q, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    i = min(max(int(np.searchsorted(s, SALE_DEL_NUDO)), 1), len(Q) - 2)
    from ..utileria import _bezier
    # Primero dobla con su radio hacia donde cuelga: una sola curva hacía una esquina cuando cuelga hacia atrás.
    p, w = np.asarray(p, float), _u(w)
    A, q, t = P.arco(p, w, _u(Q[i] - p), RADIO_SALIDA, lado=Z)
    B = _bezier(q, t, Q[i], _u(Q[i + 1] - Q[i - 1]), 60)
    return sobre_la_tierra(P.unir(A, B, Q[i:]))


def linea(p, w, q, t, comba: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Un viento de p, donde sale de su nudo con la dirección w, a q, donde llega al otro con la dirección t: el doblez
    en cada nudo, con su radio, y entre los dos el tramo derecho, que cuelga `comba` d. Da las tres partes. (En el
    lugar va en una sola curva, arqueada 41 d: tensa no se vería así.)"""
    p, q = np.asarray(p, float), np.asarray(q, float)
    a, b = p, q
    for _ in range(8):
        A, a, _ = P.arco(p, w, _u(b - a), RADIO_SALIDA, lado=Z)
        B, b, _ = P.arco(q, -np.asarray(t, float), _u(a - b), RADIO_SALIDA, lado=Z)
    u = np.linspace(0.0, 1.0, 200)[:, None]
    return A, (1 - u) * a + u * b - 4 * comba * u * (1 - u) * Z, B[::-1]


def doblado(Q, o, u, v, desde: float, radio: float, ang: float) -> np.ndarray:
    """La cuerda Q de un nudo con lo que está a más de `desde` de o, en la dirección u, girado `ang` de u hacia v: el
    doblez va en un arco de `radio`, y lo que sigue no cambia de forma."""
    d = np.asarray(Q, float) - o
    x, z = d @ u, d @ v
    lado = d - x[:, None] * u - z[:, None] * v
    x = x - desde
    s = np.clip(x / radio, 0.0, ang)
    pasa = np.maximum(x - radio * ang, 0.0) + np.minimum(x, 0.0)
    a = desde + radio * np.sin(s) + pasa * np.cos(s) - z * np.sin(s)
    b = radio * (1.0 - np.cos(s)) + pasa * np.sin(s) + z * np.cos(s)
    return o + a[:, None] * u + b[:, None] * v + lado


def _hasta(Q, punta: int, q, o, u, v, desde: float, radio: float) -> float:
    """Cuánto hay que doblar Q (`doblado`) para que su `punta` (0 o -1) salga derecho hacia q."""
    ang = 0.0
    for _ in range(6):
        d = np.asarray(q, float) - doblado(np.asarray(Q)[[punta]], o, u, v, desde, radio, ang)[0]
        ang = max(math.atan2(float(d @ v), float(d @ u)), 0.0)
    return ang


def inclinado(nudo, w, eje, q) -> np.ndarray:
    """La media llave y dos cotes `nudo` (del chicote al firme, en un palo parado en `eje`) con los cotes inclinados hacia
    q, a donde va su línea tensa. En la ficha el firme sale derecho del palo; aquí baja, y los cotes van sobre él: si no,
    la línea salía horizontal y doblaba 58° después de los cotes. Dobla con radio `INCLINA_R` desde la cara del palo
    (`INCLINA_DESDE` de su eje): las vueltas del palo no cambian."""
    nudo = np.asarray(nudo, float)
    o, u = np.array([eje[0], eje[1], nudo[-1][2]]), _u([w[0], w[1], 0.0])
    return doblado(nudo, o, u, -Z, INCLINA_DESDE, INCLINA_R, _hasta(nudo, -1, q, o, u, -Z, INCLINA_DESDE, INCLINA_R))


def tensores(Xt: list, M, e: dict, p) -> list:
    """Los cuadros del tensor ajustable en la estaca `e` (con la matriz M), inclinados hacia p, de donde baja su línea. En
    la copia van perpendiculares a la estaca, y la línea tensa doblaba 37° después del nudo."""
    Y = [_aplicar(M, X) for X in Xt]
    M = np.asarray(M, float)
    u, v, o = M[:3, 0], M[:3, 2], M[:3, 3]
    desde = float(e["r"]) + 0.5
    o = o + float((Y[-1][0] - o) @ v) * v
    ang = _hasta(Y[-1], 0, p, o, u, v, desde, TENSOR_R)
    return [doblado(y, o, u, v, desde, TENSOR_R, ang) for y in Y]


def chicote_colgado(nudo, w) -> np.ndarray:
    """El `nudo` ya inclinado, con su chicote colgando desde `CHICOTE_LIBRE` d después de salir de los cotes: en la copia
    sigue derecho 19 cm, tieso, como quedó en la mesa de la ficha. Conserva su largo."""
    nudo = np.asarray(nudo, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(nudo, axis=0), axis=1))]
    firme = nudo[s > s[-1] - COTES][::5]
    cerca = np.linalg.norm(nudo[:, None] - firme[None], axis=2).min(axis=1) < 2.2
    j = int(np.searchsorted(s, s[int(np.argmax(cerca))] - CHICOTE_LIBRE))
    if j < 7:
        return nudo
    A, q, _ = P.arco(nudo[j], _u(nudo[j - 6] - nudo[j]), -Z, CHICOTE_DOBLA, lado=np.array([w[0], w[1], 0.0]))
    baja = np.arange(0.0, max(s[j] - P.largo(A), 0.0), s[-1] / (len(nudo) - 1))[1:, None]
    return np.vstack([(q - baja * Z)[::-1], A[::-1], nudo[j + 1:]])


def _acimut(v) -> float:
    return math.atan2(float(v[1]), float(v[0]))


def rodea(A, B, s: float) -> np.ndarray:
    """De la cuerda A a la B (con los mismos nodos, las dos desde el asta, que está en el origen), a la fracción s: la
    mano lleva la punta alrededor del asta, por el lado más corto, y la cuerda no la atraviesa."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    gira = (_acimut(B[-1]) - _acimut(A[-1]) + math.pi) % (2 * math.pi) - math.pi
    Q = (1 - s) * A @ _rodrigues(Z, gira * s).T + s * B @ _rodrigues(Z, -gira * (1 - s)).T
    # Su principio no se mueve: lo que lo corre el giro se reparte en los primeros nodos.
    k = np.clip(1.0 - np.linspace(0.0, 8.0, len(Q)), 0.0, 1.0)
    return Q + k[:, None] * (((1 - s) * A[0] + s * B[0]) - Q[0])


def tension_de(L0, comba: float) -> float:
    """La tensión (N) con que la cuerda L0, con su peso, cuelga `comba` d."""
    from ..fisica.materiales import CUERDA_8MM
    return CUERDA_8MM.peso_por_d * float(np.linalg.norm(L0[-1] - L0[0])) ** 2 / (8.0 * comba)


def campo():
    """El viento de la escena: hacia donde vuela la bandera (−x), con tres ráfagas."""
    from ..fisica.viento import Campo, Racha
    return Campo(np.array([-1.0, 0.0, 0.0]), media=4.0, desde=0.0, subir=1.5,
                 rachas=(Racha(3.0, 2.5, 3.0), Racha(7.5, 2.5, 4.0), Racha(12.0, 2.0, 3.0)))


def vaiven(aire, n: int) -> tuple[np.ndarray, np.ndarray]:
    """Lo que se corre la punta del asta (x, y) y lo que gira la bandera (radianes) en cada uno de n cuadros del viento
    `aire`: el asta, un resorte amortiguado que el viento empuja; la bandera sigue la dirección del viento."""
    sub, dt = 4, 1.0 / (4 * P.FPS)
    w = 2 * math.pi * LATE
    q, v, gira = np.zeros(2), np.zeros(2), 0.0
    out, giros = [np.zeros(2)], [0.0]
    sopla = np.asarray(aire.w, float)
    medio = max(float(aire.media), 1e-6)
    for f in range(1, n):
        t = f / P.FPS
        a = np.asarray(aire.velocidad(np.array([[0.0, 0.0, 500.0]]), t), float)[0]
        fuerza = MUEVE * float(np.linalg.norm(a[:2])) * a[:2] / medio ** 2
        for _ in range(sub):
            v = v + dt * (w * w * (fuerza - q) - 2 * AMORTIGUA * w * v)
            q = q + dt * v
        # Del viento medio al de ahora, seguido despacio.
        hoy = math.atan2(sopla[0] * a[1] - sopla[1] * a[0], float(sopla[:2] @ a[:2])) if np.linalg.norm(a) > 0.5 else 0.0
        gira += (hoy - gira) / (0.5 * P.FPS)
        out.append(q.copy())
        giros.append(gira)
    return np.array(out), np.array(giros)


def ladeada(q) -> np.ndarray:
    """La matriz del asta con su punta corrida q (x, y): gira sobre su pie, a la altura de la tierra."""
    r = float(np.linalg.norm(q))
    if r < 1e-9:
        return np.eye(4)
    return _matriz(_rodrigues(np.cross(Z, [q[0] / r, q[1] / r, 0.0]), r / ALTO_PUNTA), np.zeros(3))


class Driza:
    """La driza con la bandera a s d de lo alto. Es una sola cuerda: lo que baja la bandera sube la otra punta, que
    mientras tanto cuelga suelta de la última vuelta de los amarres."""

    def __init__(self, d: dict):
        from .roldana import BAJA_K2, LIBRE_X, colgada
        self.lado = P.unir(*(d[k] for k in ("cola", "ocho-abajo", "envuelve", "rabiza", "aguja")))
        # Dónde la rabiza de la bandera entra a la copia del nudo aguja (en el lugar, una esquina de 37°).
        self.junta = P.largo(P.unir(*(d[k] for k in ("cola", "ocho-abajo", "envuelve", "rabiza"))))
        self.sube = np.asarray(d["sube"], float)
        baja, K2 = np.asarray(d["baja"], float), np.asarray(d["K2"], float)
        i = int(np.argmin(np.linalg.norm(baja - K2, axis=1)))
        t = _u(baja[i] - baja[i - 1])
        self.quieta = P.unir(self.lado, self.sube, d["vuelta"], baja, d["cornamusa"], d["cuelga"], d["ocho"])
        self.largo = P.largo(self.quieta)
        self.por = P.unir(self.sube, d["vuelta"], baja[:i + 1],
                          colgada(K2, t, [-LIBRE_X, K2[1], K2[2] - BAJA_K2]))
        self.suelta = self.largo - P.largo(P.unir(self.lado, self.sube, d["vuelta"], baja[:i + 1]))
        self.K2 = K2

    def baja(self, bandera: dict) -> float:
        """Lo que empieza abajo la bandera: hasta donde la mano alcanza la otra punta, y sin que la tela llegue a la
        tierra aunque caiga derecha desde su ojal de abajo."""
        alcanza = self.suelta - (float(self.K2[2]) - MANO)
        return max(min(alcanza, float(bandera["abajo"][2]) - float(bandera["largo"]) - LIBRE_SUELO), 0.0)

    def libre(self, s: float) -> np.ndarray:
        lado = self.lado - s * Z
        n = max(int(s / 2.0), 1) + 1
        return P.prefijo(P.unir(lado, np.linspace(lado[-1], self.sube[0], n), self.por), self.largo)


def nudos_de_arriba(l, p: dict, aviso=print) -> list[dict]:
    """La copia de la media llave y dos cotes de cada viento en el palo de arriba, del chicote al firme, como en
    `lugares._poner_vientos_asta`: la cuerda, hacia dónde sale su firme y su estaca."""
    from .. import lugares as L
    from .. import utileria as U
    from ..anfitrion import Poste
    from ..spec import cargar
    X, _ = U.apretado("media-llave-y-dos-cotes", aviso=aviso)
    X = L._firme_primero(X)
    zc = Poste(cargar("media-llave-y-dos-cotes").anfitrion).zc
    X = X[L.entra(X, L.nucleo(X), L.LLAVE_ENTRA):]
    s = _u(X[0] - X[min(6, len(X) - 1)])
    eje = np.asarray(l.objeto(p["palo"]).datos["a"], float)
    out = []
    for v in p["vientos"]:
        e = l.objeto(v["estaca"]).datos
        hacia = np.asarray(e["pie"], float) - eje
        xz = Z if s[0] <= 0 else -Z
        g = math.atan2(hacia[1], hacia[0]) - float(xz[2]) * math.atan2(s[2], s[1])
        u = np.array([math.cos(g), math.sin(g), 0.0])
        R = L._marco(xz, u, np.cross(xz, u))
        Y = X @ R.T + np.array([eje[0], eje[1], v["alto"]]) - zc * R[:, 2]
        out.append({"nombre": v["nombre"], "nudo": Y[::-1], "sale": _u(Y[0] - Y[min(6, len(Y) - 1)]), "estaca": e,
                    "eje": eje})
    return out


def camaras(T: list, centros, tomas: dict) -> dict:
    """La cámara (posición y mira) de las tomas de `SIGUE` en cada cuadro, con el asta en las matrices T y los amarres en
    `centros` (en el lugar): acostada, desde donde dice `SIGUE`; parada, la toma aprobada; en el medio, de una a otra.
    Con el viento no se mueve: las matrices llegan hasta que el asta queda parada (`armar`)."""
    C = np.asarray(centros, float)
    out = {}
    for toma, (cual, grados, alza, lejos) in SIGUE.items():
        c = C.mean(axis=0) if cual is None else C[cual]
        J = np.array([_aplicar(M, c[None])[0] for M in T])
        u = P.suave((J[:, 2] - J[0, 2]) / max(float(c[2] - J[0, 2]), 1e-9))[:, None]
        acostada = lejos * (math.cos(math.radians(alza)) * _hacia(grados) + math.sin(math.radians(alza)) * Z)
        t = tomas[toma]
        mira = J + u * (np.asarray(t["target"], float) - c)
        pos = J + (1 - u) * acostada + u * (np.asarray(t["pos"], float) - c)
        out[toma] = np.hstack([pos, mira])
    return out


def armar(Xs, visible, fases, fallas, lugar: dict, arriba: list, Xt: list, driza: Driza, h: float,
          aviso=print) -> Escena33:
    """La escena con los cuadros del atado del amarre `Xs` (en la ficha, con lo que se ve de su cuerda en `visible`),
    lo del `lugar` (`del_lugar`), los nudos de los vientos en el palo de arriba (`nudos_de_arriba`), los cuadros del
    atado del tensor ajustable `Xt` (en su ficha, del firme al chicote) y la driza. Los nodos, cada h."""
    from .. import lugares as L
    from ..animar import cuerda_visible
    from .viento import al_viento
    Xs = [np.asarray(x, float) for x in Xs]
    Xt = [np.asarray(x, float) for x in Xt]
    n_atado, Xf = len(Xs), Xs[-1]
    M1, M2 = (np.asarray(M, float) for M in lugar["amarres"])
    zc, entierra = lugar["zc"], lugar["entierra"]
    g = suelo_de_la_ficha(Xf, lugar["ys"], zc, lugar["rb"])
    en_tierra = [al_suelo(x, g) for x in Xs]
    alto = zc - g

    # Las matrices del asta en cada cuadro, sobre su lugar.
    n_otro, n_q, n_lev, n_mete = _q(OTRO), _q(QUIETO), _q(LEVANTA), _q(METE)
    acostada = postura(0.0, 0.0, alto, entierra)
    T = [acostada] * (n_atado + n_otro + n_q)
    sube0 = len(T)
    T += [postura(float(P.suave(f / n_lev)), 0.0, alto, entierra) for f in range(1, n_lev + 1)]
    T += [postura(1.0, float(P.suave(f / n_mete)), alto, entierra) for f in range(1, n_mete + 1)]
    parada = len(T) - 1
    T[parada] = np.eye(4)
    n_estacas = _q(TURNO) * (len(arriba) - 1) + _q(RECOGE) + _q(ATA) + _q(TENSA)
    fin_parar = parada + n_q + n_estacas + n_q
    fin_izar = fin_parar + _q(IZA)
    n_v = _q(VIENTO_S)
    aire = campo()
    corre, gira = vaiven(aire, n_v + 1)
    T += [np.eye(4)] * (fin_izar - parada)
    T += [ladeada(q) for q in corre[1:]]
    F = len(T)

    # Los dos amarres. La cuerda que llegaba a la tierra vuelve a la forma de la copia mientras el asta se levanta.
    X = [_aplicar(acostada @ M1, x) for x in en_tierra]

    def terminado(k: int, M) -> np.ndarray:
        s = float(P.suave((k - sube0) / n_lev))
        return _aplicar(T[k] @ M, (1 - s) * en_tierra[-1] + s * Xf)

    X += [terminado(k, M1) for k in range(n_atado, F)]

    def se_ve(Q, hasta: float) -> np.ndarray:
        """Lo que se ve de la cuerda Q, y NaN en lo que falta: siempre con los mismos nodos."""
        Q = cuerda_visible(Q, h, hasta)[0]
        return np.vstack([Q, np.full((len(Xf) + 1 - len(Q), 3), np.nan)])

    visible = [float(v) for v in visible] + [float(visible[-1])] * (F - n_atado)
    otro = []
    for i in np.rint(np.linspace(0, n_atado - 1, n_otro)).astype(int):
        otro.append(se_ve(_aplicar(acostada @ M2, en_tierra[i]), visible[i]))
    otro += [se_ve(terminado(k, M2), visible[-1]) for k in range(n_atado + n_otro, F)]
    cuerdas = {"amarre-2": {"desde": n_atado, "pos": otro}}

    # Los vientos.
    med_v, fallas_v = {}, []
    idx = np.rint(np.linspace(0, len(Xt) - 1, _q(ATA))).astype(int)
    for k, a in enumerate(arriba):
        nudo, w, e = np.asarray(a["nudo"], float), np.asarray(a["sale"], float), a["estaca"]
        R = nudo
        for _ in range(3):              # los dos nudos se miran: cada uno se inclina hacia donde queda la punta del otro
            Mt = L._en_la_estaca(Xt[-1], e, R[-1])[1]
            R = inclinado(nudo, w, a["eje"], tensores(Xt[-1:], Mt, e, R[-1])[0][0])
        nudo = chicote_colgado(R, w)
        p, w = nudo[-1], _u(nudo[-1] - nudo[-7])
        Yt = tensores(Xt, L._en_la_estaca(Xt[-1], e, p)[1], e, p)

        def tramo(Y, comba) -> np.ndarray:
            return P.unir(*linea(p, w, Y[0], _u(Y[3] - Y[0]), comba))

        Yf = Yt[-1]
        final = tramo(Yf, L.VIENTO_COMBA)
        largo = P.largo(final) + P.largo(Yf)
        n = int(round((P.largo(nudo) + largo) / H_VIENTO)) + 1
        suelta = Arrastrada(sobre_la_tierra(_aplicar(acostada, p[None]))[0], ESTELA[k + 1], largo)
        pos, libre = [], None
        for f in range(parada + 1):
            if f and T[f] is T[f - 1]:
                pos.append(pos[-1])
                continue
            pf = sobre_la_tierra(_aplicar(T[f], p[None]))[0]
            libre = desde_el_nudo(suelta.cuadro(pf), pf, T[f][:3, :3] @ w)
            pos.append(en_n(P.unir(sobre_la_tierra(_aplicar(T[f], nudo)), libre), n))
        pos += [pos[-1]] * (n_q + k * _q(TURNO))
        # A su estaca: la mano lleva la punta alrededor del asta hasta donde empieza el tensor.
        Y0 = Yt[0]
        m = max(int(round(largo / H_VIENTO)), 2)
        A, B = en_n(libre, m), en_n(P.unir(tramo(Y0, FLOJO), Y0), m)
        for f in range(1, _q(RECOGE) + 1):
            pos.append(en_n(P.unir(nudo, rodea(A, B, float(P.suave(f / _q(RECOGE))))), n))
        for i in idx:
            Y = Yt[i]
            pos.append(en_n(P.unir(nudo, tramo(Y, FLOJO), Y), n))
        atado = len(pos) - 1
        for f in range(1, _q(TENSA) + 1):
            s = float(P.suave(f / _q(TENSA)))
            pos.append(en_n(P.unir(nudo, tramo(Yf, (1 - s) * FLOJO + s * L.VIENTO_COMBA), Yf), n))
        pos += [pos[-1]] * (fin_izar + 1 - len(pos))
        # El viento: la línea, con el motor; su punta de arriba va con el asta.
        sale, recto, llega = linea(p, w, Yf[0], _u(Yf[3] - Yf[0]), L.VIENTO_COMBA)
        L0 = en_n(recto, int(round(P.largo(recto) / H_LINEA)) + 1)
        v = al_viento(L0, aire, VIENTO_S, tension=tension_de(L0, L.VIENTO_COMBA))
        baja = np.linspace(1.0, 0.0, len(L0))[:, None]
        for f in range(1, n_v + 1):
            B_ = T[fin_izar + f]
            q = v.X[min(f, len(v.X) - 1)] + baja * (_aplicar(B_, L0[:1])[0] - L0[0])
            pos.append(en_n(P.unir(_aplicar(B_, nudo), _aplicar(B_, sale), q, llega, Yf), n))
        nombre = a["nombre"]
        cuerdas[nombre] = {"desde": 0, "pos": pos}
        largos = [P.largo(q) for q in pos[sube0:fin_izar:10]]
        med_v[nombre] = {"largo": round(P.largo(pos[-1]), 1), "cambia_de_largo": round(max(largos) / min(largos) - 1, 3),
                         "atado": atado, "viento": v.medidas,
                         "lo_mas_bajo": round(min(float(q[:, 2].min()) for q in pos[sube0:parada + 1]), 2)}
        fallas_v += [f"{nombre}: {x}" for x in v.fallas]

    # La bandera y su driza.
    BAJA = driza.baja(lugar["bandera"])
    n_d = int(round(driza.largo / H_DRIZA)) + 1
    n_iza = _q(IZA)
    s_iza = np.array([BAJA * (1.0 - float(P.suave(f / n_iza))) for f in range(n_iza + 1)])
    i_d = int(round(driza.junta / driza.largo * (n_d - 1)))

    def redonda(Q) -> np.ndarray:
        """La driza en n_d nodos, sin la esquina con que la rabiza entra al nudo aguja."""
        m = int(round(2.5 / H_DRIZA))
        return P.redondear(en_n(Q, n_d), i_d - m, i_d + m)

    # Al final, la punta suelta pasa de un cuadro al otro a la cornamusa: queda bajo el cuadro de la toma.
    quieta = redonda(driza.quieta)
    # «izar» empieza un cuadro después de «parar el asta»: así la driza y la bandera aparecen con el corte, y no antes.
    pos = [redonda(driza.libre(b)) for b in s_iza[1:-1]] + [quieta]
    pos += [_aplicar(T[f], quieta) for f in range(fin_izar + 1, F)]
    cuerdas["driza"] = {"desde": fin_parar + 1, "pos": pos}

    movimientos = {nombre: np.array(T) for nombre in DEL_ASTA}
    eje = np.asarray(lugar["bandera"]["arriba"], float)
    for nombre in SE_IZAN:
        M = np.repeat(np.eye(4)[None], F, axis=0)
        M[:fin_parar + 1, 2, 3] = LEJOS
        M[fin_parar + 1:fin_izar + 1, 2, 3] = -s_iza[1:]
        for f in range(1, n_v + 1):
            G = np.eye(4)
            if nombre in GIRAN:
                R = _rodrigues(Z, float(gira[f]))
                G = _matriz(R, eje - R @ eje)
            M[fin_izar + f] = T[fin_izar + f] @ G
        movimientos[nombre] = M

    fases_out = {f"paso {i}": fases[f"paso {i}"] for i in range(1, 7)}
    fases_out["paso 7"] = (fases["paso 7"][0], fases["apretar"][1])
    fases_out["el otro amarre"] = (n_atado - 1, n_atado - 1 + n_otro)
    fases_out["parar el asta"] = (n_atado - 1 + n_otro, fin_parar)
    fases_out["izar"] = (fin_parar + 1, fin_izar)
    fases_out["viento"] = (fin_izar, F - 1)

    centros = [_aplicar(M, np.array([[0.0, 0.0, zc]]))[0] for M in (M1, M2)]
    # Desde que queda parada, la toma aprobada: la cámara no se mueve con el viento.
    sigue = {t: np.vstack([c, np.repeat(c[-1:], F - len(c), axis=0)])
             for t, c in camaras(T[:parada + 1], centros, lugar["tomas"]).items()}
    datos = {"sigue": sigue,
             "estilos": {"driza": L.DRIZA_ESTILO, **{a["nombre"]: L.VIENTO_ASTA_ESTILO for a in arriba}}}
    e = Escena33(X, fases_out, [], {}, cuerdas=cuerdas, movimientos=movimientos, datos=datos, visible=visible, h=h)
    con_quiebre, peor = P.quiebres([e.cuerda(f) for f in range(F)], {}, F, [("X", False)])
    # Los quiebres de los vientos mientras se atan en cámara rápida son del atado del tensor: van aparte.
    for nombre, c in cuerdas.items():
        desde = med_v[nombre]["atado"] if nombre in med_v else 0
        f_, p_ = P.quiebres(X, {nombre: c}, F, [(nombre, False)], atado=desde)
        con_quiebre += f_
        peor.update(p_)
    abajo = float(lugar["bandera"]["abajo"][2]) - BAJA
    e.fallas = list(fallas) + fallas_v + con_quiebre
    e.medidas = {"cuadros": F, "segundos": round((F - 1) / P.FPS, 2), "cuadros_atado": n_atado,
                 "suelo_en_la_ficha": round(g, 2), "bandera_sube": round(BAJA, 1),
                 "ojal_mas_bajo": round(abajo, 1), "vientos": med_v,
                 "punta_se_corre": round(float(np.linalg.norm(corre, axis=1).max()), 2),
                 "bandera_gira": round(math.degrees(float(np.abs(gira).max())), 1),
                 "quiebre": max((ang for nombre, (ang, _) in peor.items() if not nombre.endswith(P.EN_EL_ATADO)),
                                default=0.0),
                 "quiebres": peor}
    return e


def del_lugar(l, spec) -> dict:
    """Lo que la escena toma del lugar del asta y de la ficha del amarre."""
    from .. import lugares as L
    from .. import planos as PL
    from ..anfitrion import Palos
    pa = Palos(spec.anfitrion)
    p = next(q for nombre, slug, q in l.nudos if slug == "amarre-redondo")
    return {"amarres": p["matriz"], "zc": pa.zc, "ys": pa.ys, "rb": pa.rb, "entierra": L.ASTA_ENTIERRA,
            "bandera": l.objeto("bandera").datos, "tomas": PL.tomas(l, None, 16 / 9)}


def tensor_al_dia(carpeta=None, aviso=print) -> list:
    """Los cuadros del atado del tensor ajustable, del firme (que en la ficha llega por +x) al chicote. Si no tiene los
    cruces de la especificación de hoy, no lo usa (`al_dia.AtadoViejo`): el del 14 dic lleva el chicote por encima."""
    from ..construir import construir
    from ..spec import cargar
    from ..video import carpeta_cuadros
    from . import TENSOR
    from .al_dia import exigir, guardados
    spec = cargar("tensor-ajustable")
    tramos = guardados(carpeta or carpeta_cuadros(TENSOR))
    exigir(construir(spec), tramos, aviso)
    Xs, _, _ = P.seguidos(tramos, len(spec.pasos), 0.2, quieto=0.0)
    return [np.asarray(x, float)[::-1] for x in Xs] if Xs[-1][0, 0] < Xs[-1][-1, 0] else Xs


def escena(spec, modelo, tramos, aviso=print, tensor=None) -> Escena33:
    """La escena del amarre redondo con los tramos del atado del video (`video.atar`). `tensor`: la carpeta del atado del
    tensor ajustable de las estacas (sin ella, `TENSOR`)."""
    from .. import lugares as L
    l = L.lugar("asta")
    h = float(modelo.pasos[-1].h)
    Xs, visible, fases, fallas = P.seguidos_creciendo(tramos, len(spec.pasos), h)
    p = next(q for nombre, slug, q in l.nudos if nombre == "vientos")
    pd = next(q for nombre, slug, q in l.nudos if nombre == "driza")
    driza = Driza(L.partes_de_la_driza("vuelta-de-cornamusa", pd, l, aviso))
    return armar(Xs, visible, fases, fallas, del_lugar(l, spec), nudos_de_arriba(l, p, aviso),
                 tensor_al_dia(tensor, aviso), driza, h, aviso=aviso)
